"""Kedalaman tiap ruangan T_Ruang.webp, disimpan di alfa: shader menelusuri sinar sampai perabot, jadi meja dan tanaman tidak lagi
tertarik di lantai bila jendela dilihat serong.

python -I ruang_dalam.py <folder kerja> <T_Ruang.webp> [nomor,...]    alfa = kedalaman / kedalaman ruangan (0 jendela, 1 dinding belakang)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from PIL import Image

import ruang as R

folder, berkas = sys.argv[1:3]
pilih = [int(q) for q in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(24)
S = R.S
for no in pilih:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R._bahan.clear()
    R.rng = np.random.default_rng(100 + no)
    W, H, D = R.rumah(no) if no < 8 else R.kantor(no - 8) if no < 12 else R.toko(no - 12) if no < 23 else R.lobi()
    sc = bpy.context.scene
    m = bpy.data.materials.new("Dalam")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    z, e, o = t.nodes.new("ShaderNodeCameraData"), t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
    k = t.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY_ADD"
    k.inputs[1].default_value, k.inputs[2].default_value = 1.0 / D, -1.0
    t.links.new(z.outputs["View Z Depth"], k.inputs[0])
    t.links.new(k.outputs[0], e.inputs[0])
    t.links.new(e.outputs[0], o.inputs[0])
    sc.view_layers[0].material_override = m
    cd = bpy.data.cameras.new("K")
    co = bpy.data.objects.new("K", cd)
    co.location = (0, -D, H / 2)
    co.rotation_euler = (math.pi / 2, 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    cd.sensor_fit, cd.sensor_width, cd.lens, cd.clip_start = "HORIZONTAL", 36.0, 36.0 * D / W, D * 0.985
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = "CPU", 1, False, 0
    sc.cycles.pixel_filter_type = "BOX"
    sc.cycles.filter_width = 0.01
    sc.render.resolution_x = sc.render.resolution_y = S
    sc.render.pixel_aspect_x, sc.render.pixel_aspect_y = (W / H, 1.0) if W > H else (1.0, H / W)
    sc.view_settings.view_transform = "Raw"
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode, sc.render.image_settings.color_depth = "PNG", "BW", "16"
    sc.render.filepath = os.path.join(folder, f"_dalam{no:02d}.png")
    bpy.ops.render.render(write_still=True)
    print("dalam", no, flush=True)
A = Image.open(berkas).convert("RGB")
al = np.full((4 * S, 6 * S), 255, np.uint8)
for no in range(24):
    p = os.path.join(folder, f"_dalam{no:02d}.png")
    if os.path.exists(p):
        d = np.asarray(Image.open(p)).astype(float) / 65535
        al[no // 6 * S:(no // 6 + 1) * S, no % 6 * S:(no % 6 + 1) * S] = np.clip(np.round(d * 254) + 1, 1, 255).astype(np.uint8)
print("rentang", al.min(), al.max(), np.percentile(al, [5, 50, 95]))
A.putalpha(Image.fromarray(al))
A.save(berkas, quality=95, exact=True)

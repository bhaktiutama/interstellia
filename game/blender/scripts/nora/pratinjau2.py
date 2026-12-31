"""Pratinjau kepala Nora lengkap di Blender: kulit, mata, bulu mata, gigi, rambut. python pratinjau2.py folder keluar.png tatanan ekspresi sudut,sudut"""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
from PIL import Image
K_, keluar, tat, eks, sud = sys.argv[1:6]; eks = dict((a.split('=')[0], float(a.split('=')[1])) for a in eks.split(',') if '=' in a); D = pickle.load(open(K_ + '/kepala.pkl', 'rb')); R = pickle.load(open(K_ + '/rambut.pkl', 'rb'))
ke = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene


def bahan(n, gambar=None, warna=(0.5, 0.5, 0.5), kasar=0.5, sss=0.0, nrm=None, alfa=False):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*warna, 1); b.inputs['Roughness'].default_value = kasar; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (0.9, 0.32, 0.18); b.inputs['Subsurface Scale'].default_value = 0.006
    if gambar:
        i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(gambar); i.image.alpha_mode = 'CHANNEL_PACKED'
        if alfa:
            x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*[c * 0.45 for c in warna], 1); x.inputs[7].default_value = (*[c * 1.8 for c in warna], 1); t.links.new(i.outputs[0], x.inputs[0]); t.links.new(x.outputs[2], b.inputs['Base Color']); t.links.new(i.outputs[1], b.inputs['Alpha'])
        else:
            t.links.new(i.outputs[0], b.inputs['Base Color'])
    if nrm:
        i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(nrm); i.image.colorspace_settings.name = 'Non-Color'; s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(i.outputs[0], s.inputs[0]); t.links.new(s.outputs[2], b.inputs['Roughness']); c = t.nodes.new('ShaderNodeCombineColor'); t.links.new(s.outputs[0], c.inputs[0]); t.links.new(s.outputs[1], c.inputs[1]); c.inputs[2].default_value = 1.0; n_ = t.nodes.new('ShaderNodeNormalMap'); t.links.new(c.outputs[0], n_.inputs[1]); t.links.new(n_.outputs[0], b.inputs['Normal'])
    return m


def benda(n, v, f, m, uv=None):
    d = bpy.data.meshes.new(n); d.from_pydata(ke(v).tolist(), [], f.tolist()); o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); d.materials.append(m); d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    if uv is not None:
        u = d.uv_layers.new(name='u'); u.data.foreach_set('uv', uv[f].reshape(-1, 2).astype(np.float32).ravel())
    return o


ger = lambda q: q['v'] + sum(w * q['d'][n] for n, w in eks.items()); H, B, T = D['H'], D['B'], D['T']; kul = bahan('kulit', K_ + '/T_Nora_Wajah_warna.png', sss=0.35, nrm=K_ + '/T_Nora_Wajah_normal.png'); benda('wajah', ger(H), H['f'], kul, H['uv']); benda('bulu', ger(B), B['f'], bahan('b', warna=(0.012, 0.009, 0.008), kasar=0.5))
tv = ger(T); g = T['uv'][T['f'][:, 0], 0] < 0.6; benda('gigi', tv, T['f'][g], bahan('g', warna=(0.72, 0.66, 0.55), kasar=0.2, sss=0.2)); benda('gusi', tv, T['f'][~g], bahan('gu', warna=(0.45, 0.14, 0.12), kasar=0.25, sss=0.3))
for c, r in D['mata']:
    t = np.linspace(0, 2 * np.pi, 65)[:-1]
    for a0, a1, w, l in ((0.0, 0.17, (0.0, 0.0, 0.0), 1.002), (0.16, 0.47, (0.17, 0.115, 0.045), 1.001), (0.455, 0.50, (0.05, 0.04, 0.03), 1.0006), (0.485, 1.0, (0.72, 0.68, 0.64), 1.0)):
        q = np.linspace(np.arcsin(a0), np.arcsin(a1) if a1 < 1 else 2.2, 10 if a1 < 1 else 30); P = c + r * l * np.stack([np.sin(q)[:, None] * np.cos(t), np.sin(q)[:, None] * np.sin(t), np.cos(q)[:, None] * np.ones(64)], -1).reshape(-1, 3); k = np.arange(len(q) - 1)[:, None] * 64; j = np.arange(64); n1 = (j + 1) % 64; benda('mata', P, np.stack([k + j, k + 64 + j, k + 64 + n1, k + n1], -1).reshape(-1, 4), bahan('m', warna=w, kasar=0.04))
if tat in R:
    benda('rambut', R[tat]['v'], R[tat]['f'], bahan('r', K_ + '/T_Nora_Rambut.png', warna=(0.060, 0.028, 0.014), kasar=0.38, alfa=True), R[tat]['uv'])
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.30, 0.32, 0.36, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8; my = D['K']['mata']; mz = D['mata'][0][0][2]
for p, e, u in (((-0.8, -1.2, 0.9), 20, 0.6), ((1.2, -0.7, 0.3), 8, 0.8), ((0.3, 1.2, 0.8), 22, 0.4)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = u; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); c = Vector((0, -mz, my - 0.03)); o.location = c + Vector(p); o.rotation_euler = (c - o.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPEL', '24')); sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24; sc.cycles.max_bounces = 4; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('UTAS', '3')); b = float(os.environ.get('BESAR', '1')); sc.render.resolution_x = int(480 * b); sc.render.resolution_y = int(600 * b); sc.view_settings.view_transform = 'AgX'
cam = bpy.data.cameras.new('c'); cam.lens = 100; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; gb = []; dy = float(os.environ.get('NAIK', '-0.035'))
for a in sud.split(','):
    t = np.radians(float(a)); c = Vector((0.0, -(mz - 0.055), my + dy)); j = float(os.environ.get('JARAK', '0.95')); co.location = c + Vector((np.sin(t) * j, -np.cos(t) * j, 0.02)); co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler(); pf = f'/tmp/nora/_{os.getpid()}.png'; sc.render.filepath = pf; bpy.ops.render.render(write_still=True); gb.append(np.asarray(Image.open(pf).convert('RGB'))); os.remove(pf)
Image.fromarray(np.hstack(gb)).save(keluar)

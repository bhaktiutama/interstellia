"""Gambar cepat bentuk kepala Nora di Blender (Cycles, bahan polos) untuk menilai raut dan ekspresi. python pratinjau.py keluar.png [ekspresi=kuat,...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
from bentuk_nora import *

keluar = sys.argv[1]; eks = dict((a.split('=')[0], float(a.split('=')[1])) for a in (sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != '-' else [])); pandang = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '0,32,88').split(',')]
_, V = tubuh_nora(); V0 = V.copy()
for n, w in eks.items():
    V = V + geser(V, GERAK_MUKA[n], w)
F, G = dasar()[2], dasar()[4]; mata = (V0[14598:14670].mean(0) + V0[14670:14742].mean(0)) / 2
def bola(E):
    """Pusat dan jari-jari bola mata: bola yang pas pada titik penolong, tanpa tonjolan kornea."""
    A = np.c_[2 * E, np.ones(len(E))]; m = np.ones(len(E), bool)
    for _ in range(6):
        x = np.linalg.lstsq(A[m], (E[m] ** 2).sum(1), rcond=None)[0]; c = x[:3]; r = np.sqrt(x[3] + c @ c); m = np.abs(np.linalg.norm(E - c, axis=1) - r) < 0.0005
    return c, r


ke = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene


def bahan(n, c, r, sss=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (0.9, 0.35, 0.2); b.inputs['Subsurface Scale'].default_value = 0.012; return m


def benda(n, v, f, m, sub=0):
    d = bpy.data.meshes.new(n); d.from_pydata(ke(v).tolist(), [], f.tolist()); o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); d.materials.append(m); d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    if sub:
        s = o.modifiers.new('s', 'SUBSURF'); s.levels = sub; s.render_levels = sub
    return o


pil = (G == 'body') & (V[F].mean(1)[:, 1] > mata[1] - 0.36) & (np.abs(V[F].mean(1)[:, 0]) < 0.24); benda('kulit', V, F[pil], bahan('k', (0.62, 0.40, 0.30), 0.45, 0.3), 1)
for nm in ('helper-l-eye', 'helper-r-eye'):
    i = np.unique(F[G == nm]); c, r = bola(V[i]); t = np.linspace(0, 2 * np.pi, 49)[:-1]
    for a0, a1, w, l in ((0.0, 0.19, (0.0, 0.0, 0.0), 1.003), (0.18, 0.485, (0.16, 0.10, 0.035), 1.002), (0.47, 1.0, (0.75, 0.72, 0.68), 1.0)):
        q = np.linspace(np.arcsin(a0), np.arcsin(a1) if a1 < 1 else np.pi, 14 if a1 < 1 else 30); P = c + r * l * np.stack([np.sin(q)[:, None] * np.cos(t), np.sin(q)[:, None] * np.sin(t), np.cos(q)[:, None] * np.ones(48)], -1).reshape(-1, 3)
        k = np.arange(len(q) - 1)[:, None] * 48; j = np.arange(48); n1 = (j + 1) % 48; benda('mata', P, np.stack([k + j, k + 48 + j, k + 48 + n1, k + n1], -1).reshape(-1, 4), bahan('m', w, 0.06))
for nm in ('helper-upper-teeth', 'helper-lower-teeth'):
    benda(nm, V, F[G == nm], bahan('g', (0.75, 0.70, 0.62), 0.3), 1)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.30, 0.32, 0.36, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.7
for p, e, u in (((-0.9, -1.3, 0.9), 22, 0.6), ((1.2, -0.7, 0.3), 7, 0.8), ((0.3, 1.2, 0.8), 16, 0.4)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = u; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); c = Vector((0, -mata[2], mata[1] - 0.03)); o.location = c + Vector(p); o.rotation_euler = (c - o.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPEL', '40')); sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('UTAS', '3')); sc.render.resolution_x = int(420 * float(os.environ.get('BESAR', '1'))); sc.render.resolution_y = int(540 * float(os.environ.get('BESAR', '1'))); sc.view_settings.view_transform = 'AgX'
cam = bpy.data.cameras.new('c'); cam.lens = 105; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; gb = []
from PIL import Image
for a in pandang:
    t = np.radians(a); c = Vector((0.0 + 0.02 * np.sin(t), -(mata[2] - 0.055), mata[1] - 0.035)); j = float(os.environ.get('JARAK', '1.05')); co.location = c + Vector((np.sin(t) * j, -np.cos(t) * j, 0.02)); co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = '/tmp/nora/_p.png'; bpy.ops.render.render(write_still=True); gb.append(np.asarray(Image.open('/tmp/nora/_p.png').convert('RGB')))
Image.fromarray(np.hstack(gb)).save(keluar)

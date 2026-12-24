"""Bola bisbol garis tengah 7,4 cm dengan jahitan merah 108 pasang."""
import bpy, math, os, numpy as np
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=22, radius=.037); b = bpy.context.object; b.data.shade_smooth()
def jalur(t): a, c = .4, .0; x = math.cos(t) + a * math.cos(3 * t); y = math.sin(t) - a * math.sin(3 * t); z = 2 * math.sqrt(a) * math.sin(2 * t); v = np.array([x, y, z]); return v / np.linalg.norm(v)
V, F = [], []
def tabung(p, q, r, n=5):
    p, q = np.array(p), np.array(q); d = q - p; d /= np.linalg.norm(d); u = np.cross(d, p); u /= np.linalg.norm(u); w = np.cross(d, u); k = len(V)
    for c in (p, q):
        for i in range(n): V.append(tuple(c + (u * math.cos(i * 2 * math.pi / n) + w * math.sin(i * 2 * math.pi / n)) * r))
    for i in range(n): F.append((k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i))
N = 108
for i in range(N):
    t0, t1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N; p, q = jalur(t0), jalur(t1); d = q - p; d /= np.linalg.norm(d); s = np.cross(p, d)
    for e in (-1, 1): m = (p + q) / 2; tabung(m * .0371, (m + s * e * .115 + d * .05) / np.linalg.norm(m + s * e * .115 + d * .05) * .0373, .0006, 4)
me = bpy.data.meshes.new('jahit'); me.from_pydata(V, [], F); o = bpy.data.objects.new('jahit', me); bpy.context.collection.objects.link(o); me.shade_smooth()
for m, w in ((b.data, 0), (me, 1)): c = m.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.tile([w, 0, 0, 1], (len(m.loops), 1)).astype('f4').ravel())
for x in (o, b): x.select_set(True)
bpy.context.view_layer.objects.active = b; bpy.ops.object.join(); b.name = 'SM_bola'
bpy.ops.export_scene.gltf(filepath=G + '/godot/assets/luar/Bola.glb', export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_materials='NONE'); bpy.ops.wm.save_as_mainfile(filepath=G + '/blender/luar/Bola.blend', compress=True)

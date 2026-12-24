"""Tangan bersarung kerja untuk mode VR: tangan dari tubuh dasar (tubuh.py), jari melengkung seperti memegang gagang, dilapisi sarung
kulit dan rajut dengan jahitan, manset, dan kerutan. Hasil: Sarung.glb (SarungKiri, SarungKanan) dan teksturnya.
   python -I sarung.py KELUAR
Kerangka tiap tangan = pose genggam OpenXR: -Z dari kelingking ke ibu jari, +X tegak lurus telapak."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, math
import tubuh
K = sys.argv[-1]
TEKUK = {'index': (24, 34, 18), 'middle': (46, 58, 30), 'ring': (52, 62, 32), 'pinky': (56, 62, 32), 'thumb': (6, 20, 24)}


def genggam(v):
    W, n = tubuh.bobot(); S = tubuh.sendi(v); out = v.copy(); s = 'r'; sg = -1.0
    tg = S['hand_r']; arah = S['middle_01_r'][0] - tg[0]; arah /= np.linalg.norm(arah)
    lebar = S['index_01_r'][0] - S['pinky_01_r'][0]; lebar /= np.linalg.norm(lebar)
    for jari, sud in TEKUK.items():
        T = np.eye(4)
        for i, a in enumerate(sud):
            b = f'{jari}_0{i + 1}_{s}'; p = S[b][0]
            ax = lebar * sg if jari != 'thumb' else np.cross(arah, lebar) * -1.0
            ax = T[:3, :3] @ ax
            A = np.eye(4); A[:3, :3] = tubuh.putar(ax, np.radians(a) * (-1 if jari != 'thumb' else 1)); q = (T @ np.r_[p, 1])[:3]; A[:3, 3] = q - A[:3, :3] @ q
            T = A @ T
            w = W[:, n.index(b)][:, None]
            out += w * ((v @ T[:3, :3].T + T[:3, 3]) - v)
    return out, S, arah, lebar


v0 = tubuh.bentuk(1.0, 0.45, 0.62, 0.5, 0.5); v, S, A, L = genggam(v0)
_, _, f, _, g = tubuh.dasar(); W, n = tubuh.bobot()
P = np.cross(A, L); P /= np.linalg.norm(P)
uj = v[np.argmax(W[:, n.index('middle_03_r')])]
if np.dot(uj - S['middle_01_r'][0], P) < 0: P = -P                                   # P = keluar dari telapak, ke arah jari menekuk
asal = S['middle_01_r'][0] * 0.62 + S['hand_r'][0] * 0.38 + P * 0.030
X = -P; Z = -L - X * np.dot(-L, X); Z /= np.linalg.norm(Z); Y = np.cross(Z, X); R = np.stack([X, Y, Z])
print('kaki tangan', np.linalg.det(R), 'arah jari', (R @ A).round(2))
jt = (v - S['hand_r'][0]) @ A                                                       # jarak sepanjang lengan dari pergelangan
kena = (W[:, [i for i, k in enumerate(n) if k.endswith('_r') and any(q in k for q in ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))]].sum(1) > 0.02) | ((np.linalg.norm(v - S['hand_r'][0], axis=1) < 0.10) & (jt < 0.02))
F = f[(g == 'body') & kena[f].all(1)]
idx = np.unique(F); peta = -np.ones(len(v), int); peta[idx] = np.arange(len(idx))
vv = (v[idx] - asal) @ R.T; ww = {j: W[idx][:, [i for i, k in enumerate(n) if k.startswith(j) and k.endswith('_r')]].sum(1) for j in ('index', 'middle', 'ring', 'pinky', 'thumb')}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
m = bpy.data.meshes.new('SarungKanan'); m.from_pydata(vv.tolist(), [], [list(dict.fromkeys(q)) for q in peta[F].tolist()]); m.validate(); o = bpy.data.objects.new('SarungKanan', m); sc.collection.objects.link(o)
bpy.context.view_layer.objects.active = o; o.select_set(True)
at = m.attributes.new('telapak', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.clip(((v0[idx] - S['middle_01_r'][0]) @ P) * 60 + 0.45, 0, 1).astype(np.float32))
ujung = np.zeros(len(idx), np.float32)
for j in ('index', 'middle', 'ring', 'pinky', 'thumb'):
    a, b = S[f'{j}_03_r'][0], S[f'{j}_02_r'][0]; d = (a - b) / np.linalg.norm(a - b); ujung = np.maximum(ujung, np.clip(((v0[idx] - a) @ d) * 220 + 0.6, 0, 1) * (ww[j] > 0.5))
at = m.attributes.new('ujung', 'FLOAT', 'POINT'); at.data.foreach_set('value', ujung.astype(np.float32))
at = m.attributes.new('lengan', 'FLOAT', 'POINT'); at.data.foreach_set('value', jt[idx].astype(np.float32))
for p_ in m.polygons: p_.use_smooth = True


def pasang(tipe, **k):
    q = o.modifiers.new(tipe, tipe)
    for a, b in k.items(): setattr(q, a, b)
    bpy.ops.object.modifier_apply(modifier=q.name)


pasang('SMOOTH', factor=0.5, iterations=6)
pasang('DISPLACE', strength=0.0052, mid_level=0.0)                                   # tebal sarung dan jari yang mengecil oleh perataan
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.mesh.select_non_manifold(); bpy.ops.mesh.extrude_region_shrink_fatten(TRANSFORM_OT_shrink_fatten={'value': -0.004})
bpy.ops.mesh.extrude_region_shrink_fatten(TRANSFORM_OT_shrink_fatten={'value': 0.007}); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=1.25, island_margin=0.012); bpy.ops.object.mode_set(mode='OBJECT')
def luar(ob):
    """Pastikan sisi muka jaring menghadap ke luar (isi bertanda positif), karena jaring yang terbuka di manset bisa terbaca terbalik."""
    m = ob.data; m.calc_loop_triangles(); p = np.array([v.co[:] for v in m.vertices]); t = p[np.array([q.vertices[:] for q in m.loop_triangles])]
    if (t[:, 0] * np.cross(t[:, 1], t[:, 2])).sum() < 0: m.flip_normals()


luar(o)
rendah = o; tinggi = o.copy(); tinggi.data = o.data.copy(); sc.collection.objects.link(tinggi)
pasang('SUBSURF', levels=1, render_levels=1)
o.select_set(False); tinggi.select_set(True); bpy.context.view_layer.objects.active = tinggi; o = tinggi; pasang('SUBSURF', levels=4, render_levels=4)

# ---- bahan: telapak dan ujung jari kulit, punggung rajut, jahitan di batasnya, manset karet
b = bpy.data.materials.new('sarung'); b.use_nodes = True; nt = b.node_tree; N = nt.nodes; N.clear(); H = nt.links.new


def nd(t, **k):
    q = N.new(t)
    for a, c in k.items(): setattr(q, a, c)
    return q


def mt(op, a, c, d=None):
    q = nd('ShaderNodeMath', operation=op)
    for i, x in enumerate((a, c, d)):
        if x is None: continue
        if isinstance(x, (int, float)): q.inputs[i].default_value = x
        else: H(x, q.inputs[i])
    return q.outputs[0]


def campur(f_, a, c):
    q = nd('ShaderNodeMix', data_type='RGBA'); H(f_, q.inputs[0])
    for i, x in ((6, a), (7, c)):
        if isinstance(x, tuple): q.inputs[i].default_value = (*x, 1)
        else: H(x, q.inputs[i])
    return q.outputs[2]


def der(sk, dt=4.0, vec=None):
    q = nd('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sk; q.inputs['Detail'].default_value = dt; H(vec or ko, q.inputs['Vector']); return q.outputs['Fac']


ko = nd('ShaderNodeTexCoord').outputs['Object']
def atr(k): return nd('ShaderNodeAttribute', attribute_name=k).outputs['Fac']
tel, uju, lgn = atr('telapak'), atr('ujung'), atr('lengan')
def langkah(x, a, c):
    q = nd('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); H(x, q.inputs[0]); q.inputs[1].default_value = a; q.inputs[2].default_value = c; return q.outputs[0]
tepi = mt('ADD', tel, mt('MULTIPLY', mt('SUBTRACT', der(35), 0.5), 0.10)); kulit = mt('MAXIMUM', langkah(tepi, 0.46, 0.50), langkah(uju, 0.45, 0.55)); manset = langkah(lgn, -0.012, -0.018); kulit = mt('MULTIPLY', kulit, mt('SUBTRACT', 1.0, manset))
garis = mt('MULTIPLY', langkah(tepi, 0.40, 0.44), mt('SUBTRACT', 1.0, langkah(tepi, 0.50, 0.54))); garis = mt('MULTIPLY', garis, mt('SUBTRACT', 1.0, manset))
vo = nd('ShaderNodeTexVoronoi', feature='F1'); vo.inputs['Scale'].default_value = 900; H(ko, vo.inputs['Vector'])
pori = nd('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); pori.inputs['Scale'].default_value = 420; H(ko, pori.inputs['Vector'])
gw = nd('ShaderNodeTexWave', wave_type='BANDS', bands_direction='X'); gw.inputs['Scale'].default_value = 160; gw.inputs['Distortion'].default_value = 0.6; H(ko, gw.inputs['Vector'])
gr = nd('ShaderNodeTexWave', wave_type='BANDS', bands_direction='Y'); gr.inputs['Scale'].default_value = 60; H(ko, gr.inputs['Vector'])
lusuh = langkah(der(28, 8), 0.42, 0.70); noda = langkah(der(14, 6), 0.50, 0.72)
wk = campur(lusuh, (0.235, 0.120, 0.048), (0.40, 0.245, 0.120)); wk = campur(mt('MULTIPLY', noda, 0.55), wk, (0.085, 0.055, 0.032))
wr = campur(vo.outputs['Distance'], (0.060, 0.072, 0.080), (0.135, 0.150, 0.160)); wr = campur(mt('MULTIPLY', noda, 0.4), wr, (0.075, 0.058, 0.040))
wm = campur(gr.outputs['Fac'], (0.018, 0.021, 0.024), (0.045, 0.050, 0.056))
jh = langkah(gw.outputs['Fac'], 0.35, 0.6)
w = campur(kulit, wr, wk); w = campur(mt('MULTIPLY', garis, jh), w, (0.62, 0.30, 0.060)); w = campur(manset, w, wm)
kas = campur(kulit, (0.92,) * 3, (0.58,) * 3); kas = campur(manset, kas, (0.80,) * 3)
tg = mt('ADD', mt('MULTIPLY', mt('SUBTRACT', 1.0, kulit), mt('MULTIPLY', vo.outputs['Distance'], -0.00035)), mt('MULTIPLY', kulit, mt('MULTIPLY', langkah(pori.outputs['Distance'], 0.0, 0.12), 0.00012)))
tg = mt('ADD', tg, mt('MULTIPLY', garis, mt('ADD', -0.0007, mt('MULTIPLY', jh, 0.0009)))); tg = mt('ADD', tg, mt('MULTIPLY', kulit, 0.0006)); tg = mt('ADD', tg, mt('MULTIPLY', manset, mt('MULTIPLY', gr.outputs['Fac'], 0.0011)))
ker = nd('ShaderNodeTexNoise'); ker.inputs['Scale'].default_value = 70; ker.inputs['Detail'].default_value = 3; ker.inputs['Distortion'].default_value = 1.2; H(ko, ker.inputs['Vector']); tg = mt('ADD', tg, mt('MULTIPLY', mt('ABSOLUTE', mt('SUBTRACT', ker.outputs['Fac'], 0.5), 0), 0.006))
bu = nd('ShaderNodeBump'); bu.inputs['Distance'].default_value = 1.0; bu.inputs['Strength'].default_value = 1.0; H(tg, bu.inputs['Height'])
bs = nd('ShaderNodeBsdfPrincipled'); ou = nd('ShaderNodeOutputMaterial'); H(w, bs.inputs['Base Color']); H(kas, bs.inputs['Roughness']); H(bu.outputs[0], bs.inputs['Normal']); H(bs.outputs[0], ou.inputs[0])
tinggi.data.materials.clear(); tinggi.data.materials.append(b)

# ---- panggang ke jaring ringan
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.bake.use_selected_to_active = True; sc.render.bake.cage_extrusion = 0.004; sc.render.bake.max_ray_distance = 0.01; sc.render.bake.margin = 10
bk = bpy.data.materials.new('SarungBake'); bk.use_nodes = True; rendah.data.materials.clear(); rendah.data.materials.append(bk); im = {}
rendah.select_set(True); bpy.context.view_layer.objects.active = rendah
for nm, jns, sm, ruang in (('Warna', 'DIFFUSE', 4, 'sRGB'), ('Kasar', 'ROUGHNESS', 4, 'Non-Color'), ('Normal', 'NORMAL', 8, 'Non-Color'), ('Teduh', 'AO', 24, 'Non-Color')):
    i = bpy.data.images.new('T_Sarung_' + nm, 1024, 1024); i.colorspace_settings.name = ruang; t = bk.node_tree.nodes.new('ShaderNodeTexImage'); t.image = i; bk.node_tree.nodes.active = t; sc.cycles.samples = sm
    bpy.ops.object.bake(type=jns, pass_filter={'COLOR'} if jns == 'DIFFUSE' else set()); im[nm] = i; print(nm, flush=True)
from PIL import Image
def ar(i): return np.flipud(np.array(i.pixels[:]).reshape(1024, 1024, 4))
def simpan(a, p): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p)
wa = ar(im['Warna'])[..., :3]; simpan(wa, f'{K}/T_Sarung_Warna.png'); simpan(ar(im['Normal'])[..., :3], f'{K}/T_Sarung_Normal.png')
simpan(np.dstack([ar(im['Teduh'])[..., 0], ar(im['Kasar'])[..., 0], np.zeros((1024, 1024))]), f'{K}/T_Sarung_Orm.png')
bersih = bpy.data.materials.new('Sarung'); rendah.data.materials.clear(); rendah.data.materials.append(bersih)
kiri = rendah.copy(); kiri.data = rendah.data.copy(); kiri.name = 'SarungKiri'; sc.collection.objects.link(kiri); kiri.scale.x = -1
bpy.ops.object.select_all(action='DESELECT'); kiri.select_set(True); bpy.context.view_layer.objects.active = kiri; bpy.ops.object.transform_apply(scale=True); luar(kiri)
bpy.data.objects.remove(tinggi); rendah.select_set(True); print('segitiga', sum(len(p.vertices) - 2 for p in rendah.data.polygons))
bpy.ops.export_scene.gltf(filepath=f'{K}/Sarung.glb', export_format='GLB', use_selection=True, export_yup=False, export_tangents=True, export_materials='EXPORT', export_image_format='NONE'); bpy.ops.wm.save_as_mainfile(filepath=f'{K}/Sarung.blend', compress=True); print('selesai')

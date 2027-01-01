"""Rakit Nora: satukan wajah, mata, bulu mata, gigi, tiga baju, dan dua tatanan rambut di satu rangka 22 tulang, lalu simpan Nora.blend dan Nora.glb.
python -E -s rakit_nora.py folder_kerja folder_blender folder_aset"""
import json
import os
import pickle
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kepala_nora import *
import rambut_nora as RN
import perangkat_nora as PN
from alat import segi3
import gerak as GK
import bpy
from mathutils import Matrix

t0 = time.time(); K_, KB, KA = sys.argv[1:4]; D = pickle.load(open(K_ + '/kepala.pkl', 'rb')); s = Kepala(); H, B, T = D['H'], D['B'], D['T']; BAJU = [n for n in ('kerja', 'harian', 'kencan') if os.path.exists(f'{K_}/baju_{n}.pkl')]; KPL = np.eye(22)[5]
ke = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30
SM = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])          # ruang game (Y atas) ke ruang Blender (Z atas)
# ---------- rangka ----------
arm = bpy.data.armatures.new('Rangka'); ao = bpy.data.objects.new('Rangka', arm); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
for i, n in enumerate(TULANG):
    a, b = np.array(s.S[n][0]), np.array(s.S[n][1]); e = arm.edit_bones.new(n); e.head = ke(a[None])[0]; e.tail = ke((a + (b - a) / max(np.linalg.norm(b - a), 1e-6) * max(np.linalg.norm(b - a), 0.03))[None])[0]
    if GK.INDUK[i] >= 0:
        e.parent = arm.edit_bones[TULANG[GK.INDUK[i]]]
bpy.ops.object.mode_set(mode='OBJECT')


def bahan(n, warna=(0.8, 0.8, 0.8)):
    m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*warna, 1)
    return m


def benda(nama, q, mat, w, d=None, warna=None, uk=None):
    """q = v, n, uv, f; w bobot 22 tulang per titik; d = bentuk kunci (geser)."""
    v, f = q['v'], q['f']; m = bpy.data.meshes.new(nama); m.from_pydata(ke(v).tolist(), [], f.tolist()); o = bpy.data.objects.new(nama, m); sc.collection.objects.link(o); m.materials.append(mat); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); li = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', li)
    u = m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', q['uv'][li].astype(np.float32).ravel())
    if uk is not None:                                    # koordinat kain dalam meter, sudut demi sudut
        u2 = m.uv_layers.new(name='UVKain'); u2.data.foreach_set('uv', uk.astype(np.float32).ravel())
    if warna is not None:
        c = m.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', warna[li].astype(np.float32).ravel())
    m.normals_split_custom_set_from_vertices(ke(q['n']).tolist())
    for j, n in enumerate(TULANG):
        x = np.round(w[:, j], 2)
        if x.max() > 0.01:
            g = o.vertex_groups.new(name=n)
            for k in np.unique(x[x > 0.01]):
                g.add(np.flatnonzero(x == k).tolist(), float(k), 'REPLACE')
    if d:
        o.shape_key_add(name='Basis')
        for n, x in d.items():
            k = o.shape_key_add(name=n, from_mix=False); k.data.foreach_set('co', ke(v + x).astype(np.float32).ravel()); k.value = 0
    o.parent = ao; md = o.modifiers.new('Rangka', 'ARMATURE'); md.object = ao; return o


satu = lambda L: dict(v=np.vstack([q['v'] for q in L]), n=np.vstack([q['n'] for q in L]), uv=np.vstack([q['uv'] for q in L]), w=np.vstack([q['w'] for q in L]), f=np.vstack([q['f'] + o for q, o in zip(L, np.cumsum([0] + [len(q['v']) for q in L]))]))
kepala_w = lambda n: np.tile(KPL, (n, 1)); benda('Wajah', H, bahan('Wajah'), H['w'], H['d']); benda('Bulu', B, bahan('Bulu'), kepala_w(len(B['v'])), {n: x for n, x in B['d'].items() if np.abs(x).max() > 1e-5}); benda('Gigi', T, bahan('Gigi'), kepala_w(len(T['v'])), {n: x for n, x in T['d'].items() if np.abs(x).max() > 1e-5})
# ---------- mata: bola dengan UV = arah pandang; iris dan tatapan dihitung di shader ----------
for sisi, (c, r) in zip('LR', s.mata):
    a = np.linspace(0, np.pi * 0.62, 26); t = np.linspace(0, 2 * np.pi, 49); dr = np.stack([np.sin(a)[:, None] * np.cos(t), np.sin(a)[:, None] * np.sin(t), np.cos(a)[:, None] * np.ones(49)], -1).reshape(-1, 3); g = np.arange(26 * 49).reshape(26, 49); f = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4)
    kor = 1 + 0.050 * np.clip(1 - (np.arccos(np.clip(dr[:, 2], -1, 1)) / 0.56) ** 2, 0, 1); benda('Mata_' + sisi, dict(v=c + dr * r * kor[:, None], n=dr, uv=dr[:, :2] * 0.5 + 0.5, f=f), bahan('Mata_' + sisi), kepala_w(len(dr)))
# ---------- baju, kulit badan, rambut ----------
info = {'naik': {}, 'mata': [[*map(float, c), float(r)] for c, r in s.mata], 'tinggi_mata': float(s.K['mata'])}; pg = s.S['pelvis'][0][1]; ys = s.V0[s.FB].mean(1); wl = s.W[:, [7, 8, 9, 11, 12, 13]].sum(1)[s.FB].mean(1)
for n in BAJU:
    q = pickle.load(open(f'{K_}/baju_{n}.pkl', 'rb')); info['naik'][n] = float(q['naik']); NM = n.capitalize(); kn = satu(q['kain']); benda('Kain_' + NM, kn, bahan('Kain_' + NM), kn['w'], uk=np.vstack([x['uk'] for x in q['kain']])); kr = list(q['keras']) + PN.pasang(n, np.vstack([s.V[:13380], kn['v']]), np.vstack([normal(s.V, s.FB)[:13380], kn['n']]), np.vstack([s.W[:13380], kn['w']]), s.K, s.S); k = satu([dict(v=x['v'], n=x['n'], uv=np.zeros((len(x['v']), 2)), w=x['w'], f=segi3(x['f'])) for x in kr]); benda('Keras_' + NM, k, bahan('Keras'), k['w'], None, np.vstack([x['c'] for x in kr]))
    tut = q['pasang'].copy(); sp_ = {'kerja': 0.150, 'harian': 0.080, 'kencan': 0.058}[n]; tut |= (s.W[:, [16, 17, 20, 21]].sum(1)[s.FB].mean(1) > 0.5) & (ys[:, 1] < sp_ + 0.004)
    tut &= ~((s.W[:, [4, 5]].sum(1)[s.FB].mean(1) > 0.35) & (ys[:, 1] > s.S['neck_01'][0][1] - 0.012))      # leher tetap utuh di balik kerah
    if n == 'kencan':
        hem = np.percentile(kn['v'][:, 1], 0.5) + 0.05;      # betis di balik rok tidak ikut, supaya tidak menembus kainnya saat berjalan
        tut |= (ys[:, 1] > hem + 0.02) & (ys[:, 1] < pg + 0.12) & (wl < 0.4)
    seg = ~np.tile(tut | s.kp, 4); i, b = s.jaring(seg, s.V1, {}, s.W1); benda('Badan_' + NM, b, bahan('Badan'), b['w'])
    lap_v = np.vstack([s.V[:13380], kn['v']]); lap_n = np.vstack([normal(s.V, s.FB)[:13380], kn['n']]); G = RN.Penumbuh(s.V[:13380], s.FB, lap_n[:13380], s.K, 0.003); from scipy.spatial import cKDTree; G.V, G.N, G.T = lap_v, lap_n, cKDTree(lap_v); ly = s.S['neck_01'][0][1]; R = RN.ikat(G, ly, 0.85) if n == 'kerja' else RN.urai(G, ly, 0.85)
    w = np.zeros((len(R['v']), 22)); bh = np.clip((ly + 0.055 - R['v'][:, 1]) / 0.13, 0, 1); w[:, 5] = 1 - bh; w[:, 4] = bh * 0.35; w[:, 3] = bh * 0.65; benda('Rambut_' + NM, R, bahan('Rambut'), w, None, np.stack([R['t'], R['id'], 0 * R['t'], 1 + 0 * R['t']], 1)); print(n, 'kain', len(kn['f']) * 2, 'badan', len(b['f']) * 2, 'rambut', len(R['f']) * 2, round(time.time() - t0, 1), flush=True)
# ---------- gerak ----------
import tubuh as TB
v = sendi(bentuk(**TUBUH)); ibu = {k: v['index_01_' + k][0] - v['pinky_01_' + k][0] for k in 'lr'}; tl = np.array([[s.S[k][0], s.S[k][1]] for k in TULANG]); M, L = GK.tokoh(tl, dict(nama='nora', jk=0.0, langkah=0.95, condong=2.0, lebar=0.15), ibu); info['langkah'] = float(L); rest = {b.name: np.array(b.matrix_local) for b in arm.bones}; ao.animation_data_create(); awal = 0; iSM = np.linalg.inv(SM)
for n, N in GK.KLIP:
    if n.startswith('payung'):
        awal += N; continue
    act = bpy.data.actions.new(n); ao.animation_data.action = act; lama = {}
    for fr in range(N + 1):
        m = np.concatenate([M[awal + fr % N], np.tile([0, 0, 0, 1.0], (22, 1, 1))], 1); W = {b: SM @ m[i] @ iSM @ rest[b] for i, b in enumerate(TULANG)}
        for i, b in enumerate(TULANG):
            pb = ao.pose.bones[b]; p = GK.INDUK[i]; bs = np.linalg.inv(rest[b]) @ W[b] if p < 0 else np.linalg.inv(np.linalg.inv(rest[TULANG[p]]) @ rest[b]) @ np.linalg.inv(W[TULANG[p]]) @ W[b]; lo, ro, _ = Matrix(bs).decompose(); pb.rotation_mode = 'QUATERNION'
            if b in lama and lama[b].dot(ro) < 0:
                ro.negate()
            lama[b] = ro.copy(); pb.rotation_quaternion = ro; pb.keyframe_insert('rotation_quaternion', frame=fr)
            if p < 0:
                pb.location = lo; pb.keyframe_insert('location', frame=fr)
    act.use_fake_user = True; tr = ao.animation_data.nla_tracks.new(); tr.name = n; tr.strips.new(n, 0, act); ao.animation_data.action = None; awal += N; print(n, round(time.time() - t0, 1), flush=True)
for pb in ao.pose.bones:
    pb.matrix_basis = Matrix()
os.makedirs(KB, exist_ok=True); os.makedirs(KA, exist_ok=True); json.dump(info, open(KA + '/Nora.json', 'w')); bpy.ops.wm.save_as_mainfile(filepath=KB + '/Nora.blend', compress=True)
bpy.ops.export_scene.gltf(filepath=KA + '/Nora.glb', export_format='GLB', export_tangents=True, export_morph=True, export_morph_normal=True, export_skins=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_materials='EXPORT', export_image_format='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_influence_nb=4, export_yup=True, export_optimize_animation_size=True); print('jadi', os.path.getsize(KA + '/Nora.glb') // 1024, 'KB', round(time.time() - t0, 1))

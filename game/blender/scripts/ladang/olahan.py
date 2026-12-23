"""Tanah olahan satu petak (3 baris jagung): guludan rendah, bongkah, retakan kering, dan sisa batang musim lalu.

python -I olahan.py <folder keluaran>
Olahan.glb: SM_Olahan_LOD0..1, 3,0 m (x, melintang baris) x 1,9 m (z, searah baris), y ke atas, y 0 = tanah ladang. T_Olahan_Warna (A = tinggi), T_Olahan_Rinci (RG normal, B kasar, A rongga).
Bongkah besar ikut di geometri; yang di bawah 1,5 cm di normal.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa
import numpy as np
from scipy import ndimage as nd

from tekstur_jagung import der, mix, normal, simpan, ss, w3

KELUAR = sys.argv[1]
LX, LZ = 3.0, 1.9
W, H = 3072, 1944
px = LX / W
rng = np.random.default_rng(41)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
X, Z = (x + 0.5) * px - LX / 2, (y + 0.5) * px - LZ / 2
D = lambda b, **k: der(rng, H, W, b, **k).astype(np.float32)
# guludan rendah di tiga baris, sela baris sedikit terinjak
bar = np.minimum(np.minimum(np.abs(X + 0.76), np.abs(X)), np.abs(X - 0.76))
gul = np.exp(-(bar / 0.19) ** 2)
t = 0.040 * gul + 0.007 * D(3.0, lo=1, hi=14) + 0.0035 * D(2.2, lo=10, hi=90) * (1 - 0.35 * gul) + 0.0008 * D(1.2, lo=80)
sela = ss(0.24, 0.34, bar)
# bongkah: dari 6 cm sampai 4 mm, sebaran ukuran seperti tanah lempung yang digaru
no = np.full((H, W), -1, np.int32)
n = 9000
r = 0.0028 * (0.034 / 0.0028) ** (rng.random(n) ** 3.1)
ac = rng.random((n, 8))
ben = [nd.zoom(rng.standard_normal((9, 9)), 11, order=3) for _ in range(12)]
for i in np.argsort(-r):
    cx, cz = ac[i, 0] * W, ac[i, 1] * H
    b0 = min(abs(cx * px - LX / 2 + 0.76), abs(cx * px - LX / 2), abs(cx * px - LX / 2 - 0.76))
    if r[i] > 0.012 and b0 < 0.07:                        # jalur benih sudah dihaluskan
        continue
    a = r[i] / px
    m = int(a * 1.5) + 2
    yy, xx = np.mgrid[-m:m + 1, -m:m + 1].astype(np.float32)
    ix, iy = int(cx) + xx.astype(int), int(cz) + yy.astype(int)
    ok = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H)
    th = ac[i, 2] * np.pi
    u, v = (xx * np.cos(th) + yy * np.sin(th)) / a, (-xx * np.sin(th) + yy * np.cos(th)) / (a * (0.62 + 0.38 * ac[i, 3]))
    bb = ben[int(ac[i, 4] * 12)]
    q1 = nd.map_coordinates(bb, [np.clip((v + 1.6) / 3.2, 0, 1) * 98, np.clip((u + 1.6) / 3.2, 0, 1) * 98], order=1)
    d = np.sqrt(u * u + v * v) * (1 + 0.09 * q1)
    hh = (np.clip(1 - d ** 2.4, 0, 1) ** 0.62) * r[i] * (0.62 + 0.4 * ac[i, 5]) * (1 + 0.14 * q1) + r[i] * 0.30 * (u * (ac[i, 6] - 0.5) + v * (ac[i, 7] - 0.5))
    ds = np.median(t[np.clip(iy, 0, H - 1), np.clip(ix, 0, W - 1)]) - r[i] * 0.22
    ats = ok & (d < 1) & (ds + hh > t[np.clip(iy, 0, H - 1), np.clip(ix, 0, W - 1)])
    t[iy[ats], ix[ats]] = (ds + hh)[ats]
    no[iy[ats], ix[ats]] = i
t += 0.00045 * D(1.0, lo=150)
# retakan kering di kerak
rt = np.abs(D(2.4, lo=9, hi=160))
retak = (1 - ss(0.010, 0.05, rt)) * ss(0.1, 0.9, D(2.8, lo=1, hi=10)) * (no < 0)
t -= retak * 0.0035
# sisa tanaman musim lalu: serpih batang dan daun kering setengah terkubur
sisa = np.zeros((H, W), np.float32)
sac = np.zeros((H, W), np.float32)
for i in range(210):
    cx, cz, th = rng.random() * LX - LX / 2, rng.random() * LZ - LZ / 2, rng.random() * np.pi
    L, lb = rng.uniform(0.012, 0.085), rng.uniform(0.0012, 0.0055)
    m = int(L / px / 2) + 6
    ci, cj = int((cx + LX / 2) / px), int((cz + LZ / 2) / px)
    y0, y1, x0, x1 = max(cj - m, 0), min(cj + m, H), max(ci - m, 0), min(ci + m, W)
    if y1 - y0 < 4 or x1 - x0 < 4:
        continue
    dx, dz = X[y0:y1, x0:x1] - cx, Z[y0:y1, x0:x1] - cz
    u, v = dx * np.cos(th) + dz * np.sin(th), -dx * np.sin(th) + dz * np.cos(th)
    v = v + 0.10 * u * u / L * rng.normal()
    k = (np.abs(u) < L / 2) & (np.abs(v) < lb * (1 - 0.5 * (np.abs(u) / L * 2) ** 3))
    tt = np.maximum(t[y0:y1, x0:x1], nd.uniform_filter(t[y0:y1, x0:x1], 25) + 0.0012 + 0.0018 * np.sqrt(np.clip(1 - (v / lb) ** 2, 0, 1)))
    k &= tt - t[y0:y1, x0:x1] < 0.006
    t[y0:y1, x0:x1][k] = tt[k]
    sisa[y0:y1, x0:x1][k] = 1
    sac[y0:y1, x0:x1][k] = rng.random()
# warna: lempung cokelat, kerak kering lebih pucat, celah gelap, bongkah beragam
g = D(2.0, lo=3)
hl = D(0.9, lo=120)
c = mix(w3(84, 62, 43), w3(122, 95, 68), ss(-1.3, 1.5, g + 0.3 * hl))
cb = mix(w3(92, 69, 48), w3(140, 112, 82), ac[np.maximum(no, 0), 5] * 0.9 + 0.1 * ss(-1, 1, hl))
c = np.where((no >= 0)[..., None], cb, c)
lok = t - nd.gaussian_filter(t, 14)
lok2 = t - nd.gaussian_filter(t, 70)
c = mix(c, w3(158, 130, 98), ss(0.001, 0.007, lok) * 0.45)
c = mix(c, w3(48, 34, 24), ss(0.0004, 0.005, -lok) * 0.75)
c = mix(c, w3(42, 30, 21), retak * 0.8)
c = mix(c, mix(w3(176, 150, 104), w3(126, 100, 66), sac), sisa * 0.92) * (1 + 0.05 * hl)[..., None]
kasar = np.clip(0.94 - 0.05 * sisa + 0.01 * hl, 0, 1)
rongga = np.clip(1 - ss(0.0, 0.010, -lok) * 0.65 - ss(0.0, 0.03, -lok2) * 0.35, 0.15, 1)
nx, ny = normal(nd.gaussian_filter(t, 0.9), px, px)
tepi = np.minimum(np.minimum(X + LX / 2, LX / 2 - X), np.minimum(Z + LZ / 2, LZ / 2 - Z)) + 0.05 * D(2.6, lo=2, hi=30)
A = np.dstack([c, np.clip((t + 0.02) / 0.10, 0, 1)])
Bk = np.dstack([nx, ny, kasar, rongga])
simpan(os.path.join(KELUAR, "T_Olahan_Warna.webp"), A)
simpan(os.path.join(KELUAR, "T_Olahan_Rinci.webp"), Bk, 95)
np.save(os.path.join(KELUAR, "_olahan_t.npy"), t[::4, ::4])

bpy.ops.wm.read_factory_settings(use_empty=True)
mt = bpy.data.materials.new("M_Olahan")
tb = nd.gaussian_filter(t, 3.0)
for lod, (nx_, nz_) in enumerate([(132, 84), (44, 28)]):
    gx, gz = np.meshgrid(np.linspace(0, 1, nx_ + 1), np.linspace(0, 1, nz_ + 1))
    P = [gz * (H - 1), gx * (W - 1)]
    h = nd.map_coordinates(tb if lod == 0 else nd.gaussian_filter(t, 14), P, order=1)
    e = nd.map_coordinates(tepi, P, order=1)
    pinggir = np.minimum(np.minimum(gx, 1 - gx) * LX, np.minimum(gz, 1 - gz) * LZ)
    h = h * ss(0.0, 0.22, e) + 0.004 - 0.05 * (1 - ss(0.0, 0.12, np.minimum(e, pinggir + 0.02)))   # tepi masuk ke tanah ladang
    V = np.stack([gx * LX - LX / 2, -(gz * LZ - LZ / 2), h], -1).reshape(-1, 3)
    i = (np.arange(nz_)[:, None] * (nx_ + 1) + np.arange(nx_)).ravel()
    F = np.concatenate([np.stack([i, i + nx_ + 1, i + nx_ + 2], 1), np.stack([i, i + nx_ + 2, i + 1], 1)]).astype(np.int32)
    me = bpy.data.meshes.new(f"SM_Olahan_LOD{lod}")
    me.vertices.add(len(V)), me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(F) * 3), me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F)), me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * 3), me.polygons.foreach_set("loop_total", np.full(len(F), 3, np.int32))
    l = me.uv_layers.new(name="UV")
    uv = np.stack([gx, 1 - gz], -1).reshape(-1, 2)[F.ravel()]
    l.data.foreach_set("uv", uv.astype(np.float32).ravel())
    me.update()
    me.validate()
    me.shade_smooth()
    me.materials.append(mt)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(me.name, me))
    print(me.name, len(F))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(KELUAR, "Olahan.blend"), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(KELUAR, "Olahan.glb"), export_format="GLB", export_yup=True)
n_ = Bk[..., :2] * 2 - 1
from PIL import Image
v = A[..., :3] * np.clip(0.7 + 0.7 * n_[..., 1] - 0.7 * n_[..., 0], 0.1, 1.6)[..., None] * rongga[..., None]
Image.fromarray((np.clip(v * 1.5, 0, 1) * 255).astype(np.uint8)).resize((1800, 1139), 3).save(os.path.join(KELUAR, "lihat_olahan.jpg"), quality=90)

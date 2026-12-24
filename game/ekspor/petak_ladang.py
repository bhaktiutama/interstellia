"""Daftar petak ladang (s0, s1, za0, za1, jenis, fase) dari gambar ladang di data/peta.bin, untuk mesin ladang (mesin_ladang.gd)."""
import io, json, os, struct, zlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'godot', 'data')
f = open(os.path.join(G, 'peta.bin'), 'rb'); f.read(4); n = struct.unpack('<I', f.read(4))[0]; h = json.loads(f.read(n)); d = f.tell()
b = h['blok']['ladang']; f.seek(d + b['o']); A = np.array(Image.open(io.BytesIO(zlib.decompress(f.read(b['z'])))).convert('RGB')).astype(int)
H, W, _ = A.shape; KEL = 2000 * np.pi; k = (A[..., 0] << 16) | (A[..., 1] << 8) | A[..., 2]
r = []
for v in np.unique(k):
    if (v & 255) < 100: continue
    L, m = nd.label(k == v)
    for i, q in enumerate(nd.find_objects(L)):
        y, x = q; luas = (L[q] == i + 1).mean()
        s0, s1 = x.start * KEL / W, x.stop * KEL / W; z0, z1 = 3200 + (1 - y.stop / H) * 4650, 3200 + (1 - y.start / H) * 4650
        if s1 - s0 >= 50 and z1 - z0 >= 40 and luas > .9: r.append([round(s0, 1), round(s1, 1), round(z0, 1), round(z1, 1), int(v & 255), int(v >> 8 & 255)])
from collections import Counter; print(A.shape, len(r), Counter(q[4] for q in r)); json.dump(r, open(os.path.join(G, 'petak.json'), 'w'), separators=(',', ':'))

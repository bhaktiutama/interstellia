"""Peta petak 16 m yang berisi rumput, supaya lapisan rumput tidak diproses di tempat yang tidak punya rumput (misalnya pusat kota).
Pakai: python3 peta_hijau.py <game/godot/data/peta.bin> <game/godot/data/hijau.bin>. Rumus hijau sama dengan rumput.gdshader."""
import io, json, struct, sys, zlib
import numpy as np
from PIL import Image

KEL = 2 * np.pi * 1000.0
f = open(sys.argv[1], 'rb'); f.read(4); n = struct.unpack('<I', f.read(4))[0]; h = json.loads(f.read(n)); d = f.tell()
b = h['blok']['lahan']; f.seek(d + b['o'])
a = np.asarray(Image.open(io.BytesIO(zlib.decompress(f.read(b['z'])))).convert('RGB')).astype(float) / 255.0
a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
mx, mn = a.max(2), a.min(2)
ss = lambda p, q, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - p) / (q - p), 0, 1))
veg = ss(0.15, 0.3, (mx - mn) / np.maximum(mx, 1e-3)) * (a[..., 0] <= 1.10 * a[..., 1]) * (1 - ss(0.7, 0.9, a[..., 2] / np.maximum(a[..., 1], 1e-3)))
H, W = veg.shape
y, x = np.nonzero(veg > 0.35)
g = np.zeros((500, 393), np.uint8)
g[np.clip(((1 - (y + 0.5) / H) * 8000 / 16).astype(int), 0, 499), np.clip(((x + 0.5) / W * KEL / 16).astype(int), 0, 392)] = 1
g[200:491] |= (np.arange(393)[None, :] % 1 == 0).astype(np.uint8)      # daerah tani: punggung jalan tanah juga berumput
open(sys.argv[2], 'wb').write(g.tobytes())
print('petak berumput', int(g.sum()), 'dari', g.size)

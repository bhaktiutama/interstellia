"""Atlas 4 bendera distrik stasiun (desain asli versi web: biru cincin jingga, tosca bukit, krem berbingkai, kuning segitiga) pada 1024 x 2048, dengan tenunan dan jahitan tepi.
Pakai: python bendera.py <keluaran.webp>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 8; W, H = 256 * S, 512 * S; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); k = lambda *a: [x * S for x in a]
def cincin(x, y, r, c, w): d.ellipse(k(x - r - w / 2, y - r - w / 2, x + r + w / 2, y + r + w / 2), outline=c, width=w * S)
d.rectangle(k(0, 0, 256, 128), '#1b2f4a'); cincin(84, 64, 30, '#e08a2c', 10); d.rectangle(k(150, 58, 240, 70), '#e08a2c')
d.rectangle(k(0, 128, 256, 256), '#1f6b6b'); d.polygon(k(0, 256, 70, 256, 256, 150, 256, 128, 190, 128), '#e3d3a8'); cincin(60, 170, 20, '#e3d3a8', 7)
d.rectangle(k(0, 256, 256, 384), '#e9e2cf'); d.rectangle(k(0, 256, 256, 384), outline='#7a2a34', width=14 * S); cincin(128, 320, 26, '#23406b', 9)
d.rectangle(k(0, 384, 256, 512), '#d8a93a'); d.polygon(k(0, 384, 110, 448, 0, 512), '#26305c'); cincin(180, 448, 24, '#26305c', 8)
im = im.resize((1024, 2048), Image.LANCZOS); a = np.asarray(im).astype(float); y, x = np.mgrid[0:2048, 0:1024]; rn = np.random.default_rng(3)
t = 1 + .035 * np.sin(x * np.pi / 1.5) * np.sin(y * np.pi / 1.5) + .02 * rn.standard_normal((2048, 1024)); yy = y % 512
for q in (np.minimum(x, 1023 - x), np.minimum(yy, 511 - yy)): t *= 1 - .22 * np.exp(-((q - 14) / 1.6) ** 2) * (np.sin((x + y) * .5) > -.3)      # jahitan keliman
Image.fromarray(np.clip(a * t[..., None], 0, 255).astype(np.uint8)).save(sys.argv[1], quality=92)

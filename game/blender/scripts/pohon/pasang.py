"""Pindahkan hasil bangun.py dan kulit.py ke game/godot/assets/pohon: PNG menjadi WebP, gambar jauh semua model digabung satu larik lapis.

python -I pasang.py <folder kulit> <folder hasil bangun.py> <folder assets/pohon>"""
import os
import shutil
import sys

import numpy as np
from PIL import Image

KULIT, HASIL, TUJUAN = sys.argv[1:4]
JENIS = "oak oak_b elm elm_b poplar maple birch birch_b pine pine_b willow bunga aspen beech basswood chestnut ash walnut hickory blacklocust honeylocust fir fir_b hemlock hemlock_b arborvitae redcedar".split()
KOL, BRS = 4, 8
os.makedirs(TUJUAN, exist_ok=True)


def impor(nama, larik, bc7, tutup=False):
    f = os.path.join(TUJUAN, nama + ".import")
    if os.path.exists(f):
        return
    t = '[remap]\n\nimporter="%s"\n\n[deps]\n\nsource_file="res://assets/pohon/%s"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=%s\ncompress/lossy_quality=0.7\ncompress/hdr_compression=1\ncompress/channel_pack=0\nmipmaps/generate=true\nmipmaps/limit=-1\n' % (
        "2d_array_texture" if larik else "texture", nama, "true" if bc7 else "false")
    if larik:
        t += "slices/horizontal=%d\nslices/vertical=%d\n" % larik
    else:
        t += "compress/normal_map=2\nmipmaps/preserve_alpha_test_coverage=%s\nmipmaps/alpha_test_threshold=0.45\nroughness/mode=0\nprocess/fix_alpha_border=false\nprocess/premult_alpha=false\ndetect_3d/compress_to=0\n" % ("true" if tutup else "false")
    open(f, "w").write(t)


def webp(dari, nama, larik=None, bc7=False, tutup=False, q=90):
    im = dari if isinstance(dari, Image.Image) else Image.open(dari)
    f = os.path.join(TUJUAN, nama)
    if isinstance(dari, str) and os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(dari):
        return
    im.save(f, quality=q, method=4, exact=True)
    impor(nama, larik, bc7, tutup)


webp(os.path.join(KULIT, "T_Kulit_Warna.png"), "T_Kulit_Warna.webp", (4, 4))
webp(os.path.join(KULIT, "T_Kulit_Rinci.png"), "T_Kulit_Rinci.webp", (4, 4), True)
P = 1024
A, B = np.zeros((BRS * P, KOL * P, 4), np.uint8), np.zeros((BRS * P, KOL * P, 4), np.uint8)
ada = []
for i, j in enumerate(JENIS):
    f = os.path.join(HASIL, j)
    if not os.path.exists(f + ".bin"):
        continue
    ada.append(j)
    shutil.copyfile(f + ".bin", os.path.join(TUJUAN, j + ".bin"))
    webp(f + "_warna.png", j + "_warna.webp", None, False, True)
    webp(f + "_rinci.png", j + "_rinci.webp", None, True)
    r, c = divmod(i, KOL)
    t = np.s_[r * P:(r + 1) * P, c * P:(c + 1) * P]
    A[t], B[t] = np.asarray(Image.open(f + "_jauh_warna.png")), np.asarray(Image.open(f + "_jauh_normal.png"))
webp(Image.fromarray(A), "T_Jauh_Warna.webp", (KOL, BRS))
webp(Image.fromarray(B), "T_Jauh_Normal.webp", (KOL, BRS))
print(len(ada), "dari", len(JENIS), "model:", *ada)

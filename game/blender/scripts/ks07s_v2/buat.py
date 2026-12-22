"""KS-07S v2: jalankan seluruh pipa dari nol sampai .glb.

    python -I game/blender/scripts/ks07s_v2/buat.py --keluar game/blender/ks07s_v2 [--kerja /tmp/ks07s] [--cepat] [--mulai uv|bake|lukis|akhir]

Butuh: Python 3.13, bpy 5.3.1, numpy, scipy, Pillow (semua dari PyPI), font Liberation dan DejaVu.
--cepat memakai tekstur setengah resolusi. Langkah bake dan lukis berjalan paralel per set tekstur.
"""
import argparse
import os
import subprocess
import sys
import time

SINI = os.path.dirname(os.path.abspath(__file__))
RES = {"Badan": 4096, "Mekanik": 4096, "Kokpit": 2048}
URUT = ["uv", "bake", "lukis", "akhir"]
p = argparse.ArgumentParser()
p.add_argument("--keluar", required=True)
p.add_argument("--kerja", default="/tmp/ks07s")
p.add_argument("--cepat", action="store_true")
p.add_argument("--mulai", default="uv", choices=URUT)
a = p.parse_args()
keluar, kerja = os.path.abspath(a.keluar), os.path.abspath(a.kerja)
tek = os.path.join(kerja, "tekstur_cepat" if a.cepat else "tekstur")
os.makedirs(keluar, exist_ok=True)
os.makedirs(tek, exist_ok=True)


def jalan(*daftar):
    """Jalankan beberapa langkah bersamaan; berhenti bila ada yang gagal."""
    t = time.time()
    P = []
    for nama, arg in daftar:
        log = open(os.path.join(kerja, f"log_{nama}.txt"), "w")
        P.append((nama, log.name, subprocess.Popen([sys.executable, "-I", os.path.join(SINI, arg[0]), *map(str, arg[1:])], stdout=log, stderr=subprocess.STDOUT)))
    for nama, log, q in P:
        if q.wait():
            sys.exit(f"GAGAL {nama}:\n" + "".join(open(log).readlines()[-15:]))
    print(f"{' + '.join(n for n, _ in daftar)}: {time.time() - t:.0f} s", flush=True)


mulai = URUT.index(a.mulai)
if mulai <= 0:
    jalan(("uv", ["uv_bake.py", "uv", kerja]))
if mulai <= 1:
    jalan(*[(f"bake_{s}", ["uv_bake.py", "bake", kerja, s, r]) for s, r in RES.items()])
if mulai <= 2:
    jalan(*[(f"lukis_{s}", ["lukis.py", kerja, s, tek, 2 if a.cepat else 1]) for s in RES], ("gambar", ["gambar.py", tek]))
jalan(("akhir", ["akhir.py", kerja, tek, os.path.join(keluar, "KS07S_v2.glb")]))

"""Ganti gambar stiker dan layar kokpit di dalam KS07S_v2.glb tanpa membangun ulang kapalnya.

python3 gambar.py <folder>; python3 -I pasang_gambar.py <folder> <KS07S_v2.glb>"""
import json
import os
import struct
import sys

fol, glb = sys.argv[1], sys.argv[2]
b = open(glb, "rb").read()
n = struct.unpack("<I", b[12:16])[0]
J = json.loads(b[20:20 + n])
isi = b[28 + n:]
baru = {}
for im in J["images"]:
    p = os.path.join(fol, im["name"] + ".png")
    if im["name"] in ("T_KS07S_Stiker", "T_KS07S_Layar") and os.path.exists(p):
        baru[im["bufferView"]] = open(p, "rb").read()
        open(os.path.join(os.path.dirname(glb), "KS07S_v2_" + im["name"] + ".png"), "wb").write(baru[im["bufferView"]])
o = b""
for i, v in enumerate(J["bufferViews"]):
    d = baru.get(i, isi[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])
    v["byteOffset"], v["byteLength"] = len(o), len(d)
    o += d + b"\0" * (-len(d) % 4)
J["buffers"][0]["byteLength"] = len(o)
j = json.dumps(J, separators=(",", ":"), ensure_ascii=False).encode()
j += b" " * (-len(j) % 4)
open(glb, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(o)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(o), b"BIN\0") + o)
print("diganti", len(baru), "gambar")

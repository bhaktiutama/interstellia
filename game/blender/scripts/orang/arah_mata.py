"""Bola mata tokoh menatap lurus dari tengah celah kelopak: di sebagian raut, celahnya terbuka di bawah pusat bola mata, jadi iris tertutup kelopak atas dan yang terlihat hanya putihnya.
Mengukur celah tiap tokoh dengan sinar ke depan dari bola mata, lalu menggeser UV bola mata di Orang.bin. Aman dijalankan ulang (geseran diukur dari letak UV sekarang).

python3 arah_mata.py game/godot/assets/orang"""
import json
import sys

import numpy as np

D = sys.argv[1]
S, CX, CY, R = 1024, 72, 1024 - 490, 66                             # sama dengan MATA_PX di muka.py; v menghadap ke atas
J = json.load(open(D + "/Orang.json"))
B = bytearray(open(D + "/Orang.bin", "rb").read())


def kena(P, A, E1, E2):
    """Sinar +z dari P mengenai segitiga (A, A+E1, A+E2) di depannya?"""
    d = E1[:, 0] * E2[:, 1] - E1[:, 1] * E2[:, 0]
    d = np.where(abs(d) < 1e-14, 1e-14, d)
    T = P[None, :2] - A[:, :2]
    u = (T[:, 0] * E2[:, 1] - T[:, 1] * E2[:, 0]) / d
    v = (E1[:, 0] * T[:, 1] - E1[:, 1] * T[:, 0]) / d
    z = A[:, 2] + u * E1[:, 2] + v * E2[:, 2]
    return bool(((u >= 0) & (v >= 0) & (u + v <= 1) & (z > P[2] + 2e-4)).any())


for t in J["tokoh"]:
    lapor = []
    for b in t["badan"]:
        n, o = b["v"], b["o"]
        V = np.frombuffer(B, "<f4", n * 3, o).reshape(-1, 3)
        UV = np.frombuffer(B, "<f4", n * 2, o + n * 24).reshape(-1, 2).copy()
        F = np.frombuffer(B, "<i4", b["i"], o + n * 44).reshape(-1, 3)
        px = np.stack([(UV[:, 0] - 2) * S, UV[:, 1] * S], 1)
        if UV[:, 0].max() < 2:
            continue
        BALIK = np.hypot(px[:, 0] - CX, px[:, 1] - CY) < R * 1.35         # titik bola mata: UV di lukisan mata
        for sg in (1, -1):
            m = BALIK & (V[:, 0] * sg > 0)
            if m.sum() < 20:
                continue
            E = V[m]
            c = (E.max(0) + E.min(0)) / 2
            r = np.ptp(E[:, 1]) / 2
            f = F[~m[F].any(1)]
            f = f[(abs(V[f].mean(1) - c) < 0.03).all(1)]
            A, E1, E2 = V[f[:, 0]], V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]
            q = np.linspace(-0.9, 0.9, 61)
            buka = [y for y in q if sum(not kena(c + [x * r, y * r, r * np.sqrt(max(1 - x * x - y * y, 0)) * 0.98], A, E1, E2) for x in (-0.12, 0.0, 0.12)) >= 2]
            if len(buka) < 3:
                continue
            tengah = (buka[0] + buka[-1]) / 2
            kini = np.median((px[m][:, 1] - CY) / R - (E[:, 1] - c[1]) / r * 0.985)          # geseran yang sudah ada
            mau = -(tengah - 0.02) * 0.985                                 # lukisan bergeser berlawanan dengan UV-nya: iris di tengah celah
            UV[m, 1] += (mau - kini) * R / S
            lapor.append("%.2f..%.2f geser %.2f" % (buka[0], buka[-1], mau - kini))
        B[o + n * 24:o + n * 32] = UV.astype("<f4").tobytes()
    print(t["nama"], lapor)
if "--ukur" not in sys.argv:
    open(D + "/Orang.bin", "wb").write(B)

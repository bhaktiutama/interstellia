"""Dua rumah pemain (apartemen lantai 7 dan rumah tapak) beserta isinya, dari geometri versi web (ekspor/rumah_pemain.js) yang dibuat ulang rinci.

python -I pemain.py <web.npz> <web.json> <folder> <apt|tapak>      menulis rumah_<id>.glb dan .blend

Letak dan ukuran tiap benda sama dengan web. Yang ditambah: tepi serong, lipatan tirai dan selimut, jendela berkusen, daun tanaman, genteng per keping,
lalu cahaya terpanggang per titik. COLOR = (akar warna linear, bahan x 16 / 255), UV = (AO, keterbukaan ke garis cahaya), UV2 = (lampu ruangan, cahaya langit yang masuk).
Bahan (shaders/rumah_pemain.gdshader): 0 plester luar, 1 cat dinding dalam, 2 lantai kayu, 3 keramik, 4 teraso, 5 genteng, 6 kayu perabot, 7 kain, 8 logam cat, 9 baja, 10 mengilap (keramik,
kabinet), 11 batu, 12 daun, 13 lampu rumah, 14 kaca gelap dan cermin, 15 lampu umum. Simpul: statis, kaca, dan tiap bagian bergerak (pintuN, liftN, kabin, garasi, tiraiN, kulkas, makanan, panci, tv).
"""
import json
import math
import os
import sys

_D = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(_D, "..", "kota"), os.path.join(_D, "..", "monumen")]
import bpy
import numpy as np
from benda import Benda, lin
from modul import bl
from sinar import Sinar

PLES, CATD, LKAYU, KERAMIK, TERASO, GENTENG, KAYU, KAIN, LOGAM, BAJA, KILAP, BATU, DAUN, LAMPU, KACA, UMUM = range(16)
H = lambda x: ((x >> 16) & 255, (x >> 8) & 255, x & 255)
BAHAN = {
    "H_panel": (PLES, (226, 222, 212)), "H_clad": (BATU, (196, 190, 178)), "H_frame": (LOGAM, (43, 46, 51)), "H_win": (PLES, (209, 202, 188)), "H_render": (PLES, (236, 226, 205)), "H_cedar": (KAYU, (178, 124, 82)),
    "H_garage": (LOGAM, (93, 97, 102)), "H_garageIn": (LOGAM, (200, 198, 192)), "H_roofEdge": (PLES, (214, 209, 198)), "H_pave": (BATU, (169, 164, 154)), "H_frameO": (LOGAM, (154, 157, 161)), "H_roof": (GENTENG, (165, 97, 74)),
    "H_floor": (LKAYU, (206, 164, 118)), "H_wall": (CATD, (232, 229, 221)), "H_ceil": (CATD, (240, 239, 234)), "H_tile": (KERAMIK, (214, 215, 211)), "H_terr": (TERASO, (205, 200, 190)), "H_door": (KAYU, (176, 134, 96)),
    "H_steel": (BAJA, (169, 175, 182)), "H_lampOn": (LAMPU, (255, 243, 220)), "H_liftLamp": (UMUM, (255, 243, 220)),
    "F_fabric": (KAIN, (100, 112, 124)), "F_fabric2": (KAIN, (180, 138, 80)), "F_linen": (KAIN, (232, 228, 218)), "F_blanket": (KAIN, (86, 105, 123)), "F_oak": (KAYU, (206, 166, 120)), "F_walnut": (KAYU, (134, 92, 62)),
    "F_black": (LOGAM, (35, 36, 39)), "F_white": (KILAP, (236, 235, 230)), "F_stone": (BATU, (214, 210, 202)), "F_ceramic": (KILAP, (246, 246, 243)), "F_rug": (KAIN, (150, 137, 118)), "F_leaf": (DAUN, (62, 98, 48)),
    "F_pot": (PLES, (203, 194, 180)), "F_book1": (KAIN, (139, 79, 69)), "F_book2": (KAIN, (63, 95, 110)), "F_book3": (KAIN, (201, 180, 138)), "F_box": (KAIN, (179, 148, 112)), "F_mirror": (KACA, (250, 250, 250)), "F_glossy": (KACA, (8, 9, 10)),
    "?4f7344": (DAUN, (72, 108, 60)), "?55585c": (LOGAM, (85, 88, 92)), "?6f8b78": (KAIN, (111, 139, 120)), "?d9d3c7": (KAIN, (217, 211, 199)), "S_surya": (KACA, (24, 34, 62)),
}
BENING = {"H_glass", "H_clear", "H_frost"}
LEWATI = {"F_tv2"}


class Rumah(Benda):
    def __init__(s, nama):
        super().__init__(nama, True)

    def papan(s, lo, hi, k, sel=0.6, muka="xXyYzZ"):
        """Balok besar (dinding, lantai) dengan muka berpetak supaya cahaya terpanggang halus."""
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        for ax in range(3):
            for sg in (0, 1):
                if ("xyz"[ax] if sg == 0 else "XYZ"[ax]) not in muka:
                    continue
                a1, a2 = ((ax + 1) % 3, (ax + 2) % 3) if sg else ((ax + 2) % 3, (ax + 1) % 3)
                n1, n2 = max(1, int(math.ceil((hi[a1] - lo[a1]) / sel))), max(1, int(math.ceil((hi[a2] - lo[a2]) / sel)))
                P = np.zeros((n2 + 1, n1 + 1, 3))
                P[..., ax] = hi[ax] if sg else lo[ax]
                P[..., a1] = np.linspace(lo[a1], hi[a1], n1 + 1)[None, :]
                P[..., a2] = np.linspace(lo[a2], hi[a2], n2 + 1)[:, None]
                n = np.zeros(3)
                n[ax] = 1 if sg else -1
                s.grid(P, k, np.broadcast_to(n, P.shape))

    def mentah(s, P, N, F, k, geser=None):
        """Segitiga apa adanya dengan normal sumbernya."""
        o = len(s.V)
        s.V += list(np.asarray(P, float))
        s.N += list(np.asarray(N, float))
        s.K += [k] * len(P)
        s.F += [tuple(int(i) + o for i in f) for f in F]
        s.W_ += [lin(s.warna)] * len(P)


def daun(m, rng, c, r, n, uk):
    """Rumpun daun: helai melengkung dari pusat ke permukaan bola."""
    dasar = np.array(m.warna, float)
    for _ in range(n):
        a, b = rng.uniform(0, 2 * math.pi), math.acos(rng.uniform(-0.5, 1))
        d = np.array([math.sin(b) * math.sin(a), math.cos(b), math.sin(b) * math.cos(a)])
        p = np.asarray(c) + d * r * rng.uniform(0.35, 0.95)
        t = d * 0.7 + rng.normal(0, 0.45, 3)
        t /= np.linalg.norm(t)
        e = np.cross(t, [0, 1, 0.01])
        e /= np.linalg.norm(e) + 1e-9
        nn = np.cross(e, t)
        nn *= 1 if nn[1] > 0 else -1
        L = uk * rng.uniform(0.7, 1.3)
        m.warna = tuple(np.clip(dasar * rng.uniform(0.75, 1.3) + rng.normal(0, 5, 3), 0, 255))
        q = [(0, 0.05), (0.28, 0.42), (0.62, 0.40), (1.0, 0.03)]
        tengah = [p + t * L * u - np.array([0, 1, 0]) * L * 0.35 * u * u for u, _w in q]
        ki = np.array([x + e * L * 0.5 * w + nn * L * 0.06 * w for x, (_u, w) in zip(tengah, q)])
        ka = np.array([x - e * L * 0.5 * w + nn * L * 0.06 * w for x, (_u, w) in zip(tengah, q)])
        te = np.array(tengah)
        no = nn * 0.7 + d * 0.5
        no /= np.linalg.norm(no)
        for A, B in ((ki, te), (te, ka)):
            for sg in (0, 1):
                G = np.stack([A, B], 1) if sg == 0 else np.stack([B, A], 1)
                m.grid(G, DAUN, np.broadcast_to(no if sg == 0 else no * 0.6 + np.array([0, 0.2, 0]), G.shape))
    m.warna = tuple(dasar)


def tirai(m, x1, y0, y1):
    """Kain berlipit sepanjang x, dari 0 ke x1; dua sisi."""
    n, nv = int(x1 / 0.0234), 5
    P = np.zeros((nv + 1, n + 1, 3))
    x = np.linspace(0, x1, n + 1)
    for j in range(nv + 1):
        t = j / nv
        am = 0.030 * (1.0 - 0.35 * t) + 0.006
        P[j, :, 0] = x
        P[j, :, 1] = y0 + (y1 - y0) * t
        P[j, :, 2] = am * np.sin(x * 2 * math.pi / 0.14 + 0.5 * np.sin(x * 3.1 + t * 1.7)) + 0.008 * np.sin(x * 9.0 + 2.0 * t)
    m.grid(P, KAIN)
    m.grid(P - np.array([0, 0, 0.003]), KAIN, balik=True)
    for i in range(int(x1 / 0.28) + 1):                     # cincin gantungan
        m.bubut([(0.016, -0.004), (0.022, -0.004), (0.022, 0.004), (0.016, 0.004)], LOGAM, 10, c=(min(i * 0.28 + 0.07, x1 - 0.02), y1 + 0.02, 0.0), sumbu="x")


def genteng(m, x0, x1, z0, z1, y0, tn):
    """Atap limas dengan genteng berombak per baris 0,32 m."""
    dz, zc = (z1 - z0) / 2, (z0 + z1) / 2
    for sisi in range(4):
        lebar = (x1 - x0) if sisi < 2 else (z1 - z0)
        nb = int(round(dz / 0.30))
        for j in range(nb):
            v0, v1 = j / nb * dz, (j + 1) / nb * dz + 0.03
            a, b = v0, lebar - v0
            nu = max(2, int((b - a) / 0.055))
            u = np.linspace(a, b, nu + 1)
            P = np.zeros((3, nu + 1, 3))
            for q, (v, naik) in enumerate(((v0, 0.0), (v0, 0.030), (min(v1, dz), 0.004))):
                uu = np.clip(u, v, lebar - v) if q == 2 else u
                om = 0.022 * np.abs(np.sin(uu * math.pi / 0.22 + (j % 2) * 0.0)) if q else 0 * u
                yy = y0 + v * tn + naik + om
                if sisi == 0:
                    P[q] = np.stack([x1 - uu, yy, np.full_like(u, z0 + v)], 1)
                elif sisi == 1:
                    P[q] = np.stack([x0 + uu, yy, np.full_like(u, z1 - v)], 1)
                elif sisi == 2:
                    P[q] = np.stack([np.full_like(u, x0 + v), yy, z0 + uu], 1)
                else:
                    P[q] = np.stack([np.full_like(u, x1 - v), yy, z1 - uu], 1)
            m.grid(P[:2], GENTENG, halus=False)
            m.grid(P[1:], GENTENG)


def jendela(m, kc, lo, hi):
    """Dinding lantai lain (balok tipis web, bahan H_win) menjadi plester dengan jendela berkusen per 3 m; lo, hi balok."""
    ax = 0 if hi[0] - lo[0] > hi[2] - lo[2] else 2
    lain = 2 - ax
    luar = 1 if (lo[lain] + hi[lain]) / 2 > 0 else -1
    L, T = hi[ax] - lo[ax], hi[1] - lo[1]
    n = max(1, int(round(L / 3.0)))
    muka = hi[lain] if luar > 0 else lo[lain]
    # kerangka lokal: x sepanjang dinding, y atas, z keluar
    if ax == 0:
        R = np.array([[luar, 0, 0], [0, 1, 0], [0, 0, luar]], float)
        o = np.array([(lo[0] + hi[0]) / 2, lo[1], muka])
    else:
        R = np.array([[0, 0, luar], [0, 1, 0], [-luar, 0, 0]], float)
        o = np.array([muka, lo[1], (lo[2] + hi[2]) / 2])
    sR, so, sw = m.R, m.o, m.warna
    m.R, m.o = R, o
    w = L / n
    for i in range(n):
        c = -L / 2 + (i + 0.5) * w
        a, b, y0, y1 = c - w * 0.30, c + w * 0.30, 0.90, min(2.42, T - 0.25)
        m.warna = sw
        for q in ((c - w / 2, a, 0, T), (b, c + w / 2, 0, T), (a, b, 0, y0), (a, b, y1, T)):
            m.papan((q[0], q[2], -0.1), (q[1], q[3], 0.0), PLES, 1.0, "Z")
        for q in ((a, b, y0, y0, "Y"), (a, b, y1, y1, "y"), (a, a, y0, y1, "X"), (b, b, y0, y1, "x")):   # pipi bukaan 14 cm
            m.papan((q[0], q[2], -0.14), (q[1], q[3], 0.0), PLES, 1.0, q[4])
        m.warna = (190, 183, 168)
        m.kotak(a - 0.08, b + 0.08, y0 - 0.07, y0, -0.12, 0.06, BATU, 0.008, "")
        m.warna = (232, 229, 222)
        for q in ((a, a + 0.06, y0, y1), (b - 0.06, b, y0, y1), (a, b, y0, y0 + 0.06), (a, b, y1 - 0.06, y1), (c - 0.03, c + 0.03, y0, y1)):
            m.kotak(q[0], q[1], q[2], q[3], -0.14, -0.08, LOGAM, 0.006, "z")
        m.warna = (18, 22, 26)
        m.segi([(a, y0, -0.12), (b, y0, -0.12), (b, y1, -0.12), (a, y1, -0.12)], KACA)
    m.R, m.o, m.warna = sR, so, sw


def potong_balok(P, N, F):
    """Aliran titik three.js: (True, lo, hi) untuk tiap BoxGeometry (36 titik lepas), (False, P, N, F) untuk selebihnya; benda dipisah lewat keterhubungan indeks dan letak."""
    n = len(P)
    kunci = np.unique(np.round(P, 3), axis=0, return_inverse=True)[1].reshape(-1)
    awal = 0
    F = F.reshape(-1, 3)
    pem = F.min(1)
    urut = np.argsort(pem, kind="stable")
    F, pem = F[urut], pem[urut]
    sisa = []
    while awal < n:
        if awal + 36 <= n:
            Q = P[awal:awal + 36]
            lo, hi = Q.min(0), Q.max(0)
            atas = np.abs(Q - hi) < np.abs(Q - lo)
            if np.abs(Q - np.where(atas, hi, lo)).max() < 1e-3 and len(np.unique(atas @ [1, 2, 4])) == 8:
                yield True, lo, hi
                awal += 36
                continue
        sisa.append(awal)
        awal += 1
    if not sisa:
        return
    ada = np.zeros(n, bool)
    ada[sisa] = True
    f = F[ada[F].all(1)]
    induk = np.arange(kunci.max() + 1)                 # gabung menurut letak

    def cari(i):
        while induk[i] != i:
            induk[i] = induk[induk[i]]
            i = induk[i]
        return i
    for a, b, c in kunci[f]:
        ra = cari(a)
        induk[cari(b)] = ra
        induk[cari(c)] = ra
    g = np.array([cari(kunci[i]) for i in f[:, 0]])
    for u in np.unique(g):
        ff = f[g == u]
        v, inv = np.unique(ff, return_inverse=True)
        yield False, P[v], N[v], inv.reshape(-1, 3)


def bangun(web, meta, rid):
    P, N, I, U = web["P"].astype(float), web["N"].astype(float), web["I"].astype(int), web["U"].astype(float)
    rng = np.random.default_rng(38)
    S = {}
    lampu = []
    nm = lambda p: S.setdefault(p or "statis", Rumah(p or "statis"))
    kaca = nm("kaca")
    tabung_tirai = {}
    for q in meta["daftar"]:
        if q["r"] != rid or q["m"] in LEWATI:
            continue
        p, n, f = P[q["op"]:q["op"] + q["n"]], N[q["op"]:q["op"] + q["n"]], I[q["oi"]:q["oi"] + q["i"]]
        if q["m"] == "F_tv":
            m = nm("tv")
            lo, hi = p.min(0), p.max(0)
            m.warna = (255, 255, 255)
            m.papan(lo, hi, UMUM, 9)
            arah = 1 if rid == "apt" else -1
            m.uv = [((hi[2] - v[2]) / (hi[2] - lo[2]) if arah > 0 else (v[2] - lo[2]) / (hi[2] - lo[2]), (hi[1] - v[1]) / (hi[1] - lo[1])) for v in m.V]
            continue
        if q["m"] in ("S_seni", "S_nomor"):          # lukisan dan papan nomor: gambar di T_Seni.webp (atas lukisan, kiri bawah nomor)
            m = nm("seni")
            m.warna = (255, 255, 255)
            m.mentah(p, n, f.reshape(-1, 3), KAIN)
            u = U[q["op"]:q["op"] + q["n"]]
            m.uv = getattr(m, "uv", []) + [(a, 0.5 - 0.5 * b) if q["m"] == "S_seni" else (0.5 * a, 0.75 - 0.25 * b) for a, b in u]
            continue
        if q["m"] in BENING:                          # kaca bening: benda sendiri, satu muka per lembar
            for x in potong_balok(p, n, f):
                if x[0]:
                    lo, hi = x[1], x[2]
                    ax = int(np.argmin(hi - lo))
                    tg = (lo[ax] + hi[ax]) / 2
                    lo[ax] = hi[ax] = tg
                    a, b = (ax + 1) % 3, (ax + 2) % 3
                    c = [lo.copy() for _ in range(4)]
                    c[1][a] = c[2][a] = hi[a]
                    c[2][b] = c[3][b] = hi[b]
                    if q["m"] == "H_frost":           # kaca es: tembus cahaya tetapi tidak tembus pandang
                        c = np.array(c)
                        e = np.zeros(3)
                        e[ax] = 0.004
                        nm(q["p"]).warna = (214, 222, 222)
                        nm(q["p"]).segi(c + e, KILAP)
                        nm(q["p"]).segi((c - e)[::-1], KILAP)
                        continue
                    t = kaca if not q["p"] else nm(q["p"] + "_kaca")
                    if ax == 1 or a == 1:             # u mendatar, v tegak
                        c = [c[0], c[3], c[2], c[1]]
                    t.segi(c, 0)
            continue
        k, w = BAHAN[q["m"]]
        m = nm(q["p"])
        for x in potong_balok(p, n, f):
            m.warna = w
            if not x[0]:
                _, pp, nn, ff = x
                lo, hi = pp.min(0), pp.max(0)
                if k == DAUN and len(ff) in (20, 80, 320):
                    r = (hi - lo).max() / 2
                    besar = q["m"] == "F_leaf"
                    daun(m, rng, (lo + hi) / 2, r * 1.15, int((26 if besar else 46) * max(1.0, r / 0.14) ** 1.6), (0.13 if r > 0.1 else 0.05) if besar else 0.085)
                    continue
                if k == GENTENG:
                    continue
                if k in (LAMPU, UMUM):
                    lampu.append(((lo + hi) / 2, max(hi[0] - lo[0], 0.06) * max(hi[2] - lo[2], 0.06), k))
                if k == KAIN and (hi - lo)[1] > 0.05 and (hi - lo)[[0, 2]].min() > 0.3:      # selimut, kasur, bantal: kerut halus
                    pp = pp + nn * (0.006 * np.sin(pp[:, :1] * 19 + pp[:, 2:] * 7) * np.sin(pp[:, 2:] * 23 + 1.0))
                m.mentah(pp, nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9), ff, k)
                continue
            _, lo, hi = x
            d = hi - lo
            if q["p"].startswith("tirai") and q["m"] == "F_linen":
                t = tabung_tirai.setdefault(q["p"], [1e9, -1e9, 1e9, -1e9])
                t[0], t[1], t[2], t[3] = min(t[0], lo[0]), max(t[1], hi[0]), min(t[2], lo[1]), max(t[3], hi[1])
                continue
            if q["m"] == "H_win":
                jendela(m, kaca, lo, hi)
                continue
            if k in (LAMPU, UMUM):
                lampu.append(((lo + hi) / 2, max(d[0], 0.06) * max(d[2], 0.06) if d[1] < 0.2 else max(d[0], d[2]) * d[1], k))
                m.papan(lo, hi, k, 9)
                continue
            besar = sorted(d)[1] > 0.55 and k in (PLES, CATD, LKAYU, KERAMIK, TERASO, BATU, KAYU)
            if q["m"] == "H_garage":                    # pintu garasi: lima panel berlekuk
                for i in range(5):
                    a, b = lo[1] + d[1] * i / 5, lo[1] + d[1] * (i + 1) / 5
                    m.kotak(lo[0], hi[0], a + 0.004, b - 0.004, lo[2], hi[2], k, 0.012, "")
                    for j in range(6):
                        c = lo[0] + d[0] * (j + 0.5) / 6
                        m.kotak(c - 0.33, c + 0.33, a + 0.10, b - 0.10, lo[2] - 0.008, lo[2] + 0.01, k, 0.006, "Z")
                continue
            if q["m"] == "H_door" and d[1] > 1.9:       # daun pintu berpanel dan gagang
                m.kotak(*np.stack([lo, hi], 1).ravel(), k, 0.004, "")
                ax = 0 if d[0] > d[2] else 2
                tt = 2 - ax
                for sg in (-1, 1):
                    for a, b in ((0.18, 0.95), (1.10, 1.95)):
                        l2, h2 = lo.copy(), hi.copy()
                        l2[ax] += 0.14
                        h2[ax] -= 0.14
                        l2[1], h2[1] = lo[1] + a, lo[1] + b
                        mk = hi[tt] if sg > 0 else lo[tt]
                        l2[tt], h2[tt] = mk - 0.006, mk + 0.006
                        m.kotak(*np.stack([l2, h2], 1).ravel(), k, 0.005, "")
                    m.warna = (150, 152, 155)
                    c = (lo + hi) / 2
                    c[ax] = hi[ax] - 0.07
                    c[1] = lo[1] + 1.0
                    e = np.zeros(3)
                    e[tt] = sg * (d[tt] / 2 + 0.03)
                    m.batang(c + e - np.array([0, 0.09, 0]), c + e + np.array([0, 0.09, 0]), 0.009, BAJA, 10)
                    m.warna = w
                continue
            if q["m"] == "H_cedar":                     # papan cedar tegak 12 cm bercelah
                n = int(round(d[0] / 0.12))
                for i in range(n):
                    m.warna = tuple(np.clip(np.array(w) * rng.uniform(0.82, 1.14), 0, 255))
                    m.kotak(lo[0] + d[0] * i / n + 0.003, lo[0] + d[0] * (i + 1) / n - 0.003, lo[1], hi[1], lo[2], hi[2], k, 0.004, "")
                continue
            if besar:
                m.papan(lo, hi, k, 0.26 if k != PLES else 0.9)
                if k == CATD and d[1] > 1.5:             # lis lantai
                    ax = 0 if d[0] > d[2] else 2
                    if d[ax] > 0.4 and d[2 - ax] < 0.4:
                        m.warna = (238, 236, 230)
                        l2, h2 = lo.copy(), hi.copy()
                        l2[2 - ax] -= 0.012
                        h2[2 - ax] += 0.012
                        l2[1] += 0.02
                        h2[1] = lo[1] + 0.11
                        m.kotak(*np.stack([l2, h2], 1).ravel(), CATD, 0.004, "y")
                continue
            m.kotak(*np.stack([lo, hi], 1).ravel(), k, 0.003 if d.min() < 0.05 else 0.006, "")
    for nmT, (x0, x1, y0, y1) in tabung_tirai.items():
        m = nm(nmT)
        m.warna = BAHAN["F_linen"][1]
        tirai(m, x1, y0, y1)
    if rid == "tapak":
        nm("statis").warna = BAHAN["H_roof"][1]
        genteng(nm("statis"), -7.95, 7.65, -6.55, 6.55, 3.2 + 0.45, math.tan(math.radians(20)))
    return S, lampu


def panggang(S, simpul, lampu, nr=72):
    """AO, keterbukaan ke garis cahaya, lampu ruangan (langsung + satu pantulan), dan cahaya langit lewat jendela, per titik."""
    M = {}
    for a, m in S.items():
        T = np.array(simpul[a.replace("_kaca", "")]).reshape(4, 4).T if a.replace("_kaca", "") in simpul else np.eye(4)
        M[a] = T
    VV, FF, WW, o = [], [], [], 0
    for a, m in S.items():
        if a == "kaca" or a.endswith("_kaca") or not m.V or a.startswith("tirai"):
            continue
        V = np.array(m.V) @ M[a][:3, :3].T + M[a][:3, 3]
        VV.append(V)
        FF.append(np.array(m.F) + o)
        WW.append(np.array(m.W_))
        o += len(V)
    V, F, W = np.concatenate(VV), np.concatenate(FF), np.concatenate(WW)
    V = np.concatenate([V, [(-60, -0.02, 60), (60, -0.02, 60), (60, -0.02, -60), (-60, -0.02, -60)]])
    F = np.concatenate([F, [(o, o + 1, o + 2), (o, o + 2, o + 3)]])
    W = np.concatenate([W, np.full((4, 3), 0.12)])
    sn = Sinar(V, F)
    A = V[F]
    NF = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    NF /= np.maximum(np.linalg.norm(NF, axis=1, keepdims=True), 1e-12)
    PF, WF = A.mean(1), W[F].mean((1, 2))
    LP = np.array([l[0] - np.array([0, 0.05, 0]) for l in lampu])
    LA = np.array([l[1] for l in lampu])

    def langsung(p, n):
        """Cahaya langsung lima lampu terkuat."""
        e = np.zeros(len(p))
        d = LP[None] - p[:, None]
        r2 = np.maximum((d * d).sum(2), 0.02)
        j = np.sqrt(r2)
        d /= j[..., None]
        c = np.clip((d * n[:, None]).sum(2), 0, None) * np.clip(d[..., 1] * 0.8 + 0.35, 0.05, None) * LA / r2
        u = np.argsort(-c, axis=1)[:, :5]
        for q in range(u.shape[1]):
            i = np.nonzero(c[np.arange(len(p)), u[:, q]] > 2e-3)[0]
            if len(i):
                l = u[i, q]
                h, _ = sn.lacak(p[i], d[i, l], np.maximum(j[i, l] - 0.09, 0.01), True)
                e[i[h < 0]] += c[i, l][h < 0]
        return np.minimum(e, 3.0)
    def berkas(f, p, n, m=200000):
        return np.concatenate([f(p[i:i + m], n[i:i + m]) for i in range(0, len(p), m)])
    EF = np.maximum(berkas(langsung, PF + NF * 0.01, NF), berkas(langsung, PF - NF * 0.01, -NF)) * WF
    rng = np.random.default_rng(5)
    D = rng.normal(size=(nr, 3))
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    th = np.linspace(0.05, math.pi - 0.05, 14)
    G = np.concatenate([np.stack([np.cos(th), np.sin(th), 0 * th], 1), np.stack([0 * th, np.sin(th), np.cos(th)], 1)])
    hasil = {}
    for a, m in S.items():
        if a == "kaca" or a.endswith("_kaca") or not m.V:
            continue
        T = M[a]
        P0, N0, FA = np.array(m.V), np.array(m.N), np.array(m.F)
        C, nc = np.zeros_like(P0), np.zeros(len(P0))
        for k in range(3):
            np.add.at(C, FA[:, k], P0[FA].mean(1))
            np.add.at(nc, FA[:, k], 1)
        d = C / np.maximum(nc, 1)[:, None] - P0
        j = np.linalg.norm(d, axis=1, keepdims=True)
        N1 = N0 @ T[:3, :3].T
        N1 /= np.maximum(np.linalg.norm(N1, axis=1, keepdims=True), 1e-9)
        dunia = lambda q: q @ T[:3, :3].T + T[:3, 3]
        PA = dunia(P0 + d * np.minimum(0.004 / np.maximum(j, 1e-9), 0.3))      # titik asli, sedikit ke dalam mukanya
        tutup = np.zeros(len(PA), bool)                                       # titik yang tertanam di benda lain memakai tempat yang lebih ke tengah muka
        for e in (np.array([0.0, 0.0, 0.0]), np.array([0.5, 0.3, 0.4]), np.array([-0.5, 0.2, -0.4])):
            q = N1 + e
            tutup |= sn.lacak(PA + N1 * 0.003, q / np.linalg.norm(q, axis=1, keepdims=True), 0.03, True)[0] >= 0
        P1 = np.where(tutup[:, None], dunia(P0 + d * np.minimum(0.14 / np.maximum(j, 1e-9), 0.7)), PA)
        _, satu, balik = np.unique(np.concatenate([np.round(P1, 2), np.round(N1, 1)], 1), axis=0, return_index=True, return_inverse=True)
        p, n = P1[satu] + N1[satu] * 0.006, N1[satu]
        ao, la, si, wt = (np.zeros(len(p)) for _ in range(4))
        for e in D:
            c = n @ e
            dd = np.where(c < 0, -1.0, 1.0)[:, None] * e
            c = np.abs(c)
            h, t = sn.lacak(p, dd, 40.0)
            lolos = h < 0
            ao += c * np.where(lolos, 1.0, np.minimum(t / 1.6, 1.0) ** 0.6)
            si += c * lolos * (0.55 + 0.45 * np.maximum(dd[:, 1], 0))
            la += c * np.where(lolos | (t > 14), 0.0, EF[h])
            wt += c
        bk, bw = np.zeros(len(p)), np.zeros(len(p))
        for e in G:
            c = n @ e
            i = np.nonzero(c > 0)[0]
            h, _ = sn.lacak(p[i], np.broadcast_to(e, (len(i), 3)), 60.0, True)
            bk[i] += (c[i] + 0.1) * (h < 0)
            bw[i] += c[i] + 0.1
        R = np.stack([np.minimum(ao / wt * 1.1, 1), bk / np.maximum(bw, 1e-6), np.minimum((berkas(langsung, p, n) + la / wt * 2.6) / 3.0, 1.0), si / wt], 1)
        hasil[a] = R[balik.reshape(-1)]
    return hasil


def tulis(S, H4, simpul, folder, rid):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = bpy.data.materials.new("M_rumah_pemain")
    ringkas = {}
    for a, m in S.items():
        if not m.V:
            continue
        V, N, F, K = np.array(m.V), np.array(m.N), np.array(m.F), np.array(m.K)
        R, WW = H4.get(a, np.ones((len(V), 4))), np.array(m.W_)
        if not a.endswith("kaca") and not hasattr(m, "uv"):       # titik kembar digabung supaya berkas kecil
            _, satu, balik = np.unique(np.concatenate([np.round(V, 4), np.round(N, 2), np.round(R, 2), np.round(WW, 3), K[:, None]], 1), axis=0, return_index=True, return_inverse=True)
            V, N, K, R, WW, F = V[satu], N[satu], K[satu], R[satu], WW[satu], balik.reshape(-1)[F]
            F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        me = bpy.data.meshes.new("SM_" + a)
        me.from_pydata(bl(V).tolist(), [], F.tolist())
        at = me.color_attributes.new("Warna", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", np.concatenate([np.sqrt(np.clip(WW, 0, 1)), K[:, None] * 16 / 255], 1).astype(np.float32).ravel())
        for u, (i, j) in (("UVMap", (0, 1)), ("UV2", (2, 3))):
            uv = me.uv_layers.new(name=u)
            idx = np.zeros(len(me.loops), int)
            me.loops.foreach_get("vertex_index", idx)
            q = R[idx][:, [i, j]].copy()
            if u == "UVMap" and a.endswith("kaca"):   # letak di dalam lembar + nomor lembar (kaca_jendela.gdshader)
                sd = np.array([(0.002, 0.002), (0.998, 0.002), (0.998, 0.998), (0.002, 0.998)])
                q = sd[idx % 4] + np.stack([idx // 4 % 16, idx // 64], 1)
            elif u == "UVMap" and hasattr(m, "uv"):
                q = np.array(m.uv)[idx]
            if u == "UV2":
                q = np.sqrt(np.clip(q, 0, 1))
            q[:, 1] = 1 - q[:, 1]
            uv.data.foreach_set("uv", q.astype(np.float32).ravel())
        me.materials.append(mat)
        me.normals_split_custom_set_from_vertices(bl(N).tolist())
        ob = bpy.data.objects.new("SM_" + a, me)
        bpy.context.collection.objects.link(ob)
        ringkas[a] = (len(V), len(F))
    f = os.path.join(folder, "rumah_" + rid)
    bpy.ops.wm.save_as_mainfile(filepath=f + ".blend", compress=True)
    bpy.ops.export_scene.gltf(filepath=f + ".glb", export_format="GLB", export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT", export_apply=False)
    print(rid, ringkas, sum(x[1] for x in ringkas.values()), flush=True)


if __name__ == "__main__":
    web, meta = np.load(sys.argv[1]), json.load(open(sys.argv[2]))
    rid = sys.argv[4]
    S, lampu = bangun(web, meta, rid)
    sp = next(r["simpul"] for r in meta["rumah"] if r["id"] == rid)
    print(rid, {a: (len(m.V), len(m.F)) for a, m in S.items()}, "lampu", len(lampu), flush=True)
    tulis(S, panggang(S, sp, lampu, int(sys.argv[5]) if len(sys.argv) > 5 else 72), sp, sys.argv[3], rid)

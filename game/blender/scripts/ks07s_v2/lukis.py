"""Langkah 3: lukis tekstur PBR KS-07S dari peta bantu dan bidang gambar.

python -I lukis.py <kerja> <Set> <keluar> [sub]    sub=2: setengah resolusi untuk pratinjau
Hasil: T_KS07S_<Set>_BaseColor / _Normal (OpenGL, +Y) / _ORM (AO, Roughness, Metallic) .png
Logika tiap lapisan: apa bahannya, di mana ia tergores, di mana kotoran berhenti, di mana panas mengenainya.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: util memerlukannya
import numpy as np
from PIL import Image
from scipy import ndimage

import bidang
import mekanik
from util import MID

KERJA, SET, KELUAR = sys.argv[1:4]
SUB = int(sys.argv[4]) if len(sys.argv) > 4 else 1
t0 = time.time()


def lapor(s):
    print(f"{SET} {time.time() - t0:5.0f} s  {s}", flush=True)


def muat(n):
    return np.load(os.path.join(KERJA, f"{SET}_{n}.npy"), mmap_mode="r")[::SUB, ::SUB]


ID = muat("id")
cov = np.asarray(ID[..., 2] > .5)
H, W = cov.shape
P = np.asarray(muat("pos")[cov]).T.astype(np.float32)
N = np.asarray(muat("nor")[cov]).T.astype(np.float32)
mid = np.rint(ID[..., 0][cov]).astype(np.int16)
bag = np.rint(ID[..., 1][cov]).astype(np.int16)
E = np.asarray(muat("tepi"))


def halus(a, s):
    """Gaussian yang hanya merata-ratakan teksel terisi."""
    w = ndimage.gaussian_filter(cov.astype(np.float32), s)
    return (ndimage.gaussian_filter(np.where(cov, a, 0).astype(np.float32), s) / np.maximum(w, 1e-3))[cov]


tepi_ = np.clip((1 - halus(E[..., 0], .8)) * 5, 0, 1)
rongga = 1 - np.clip(halus(E[..., 1], 2.0 / SUB + .4), 0, 1)
ao = np.clip(halus(E[..., 2], 3.0 / SUB + .4), 0, 1)
del E
x, y, z = P
ay = np.abs(y)
n = x.size
lapor(f"{n / 1e6:.1f} juta teksel")

# ---------- derau 3D ----------
_r = np.random.default_rng(11)
_K = _r.random((64, 64, 64)).astype(np.float32)


def derau(sk, geser=0.0, ani=(1, 1, 1)):
    c = np.stack([x * ani[0], y * ani[1], z * ani[2]]) * sk + geser + 100.0
    i = np.floor(c)
    f = c - i
    c = i + f * f * (3 - 2 * f)
    return ndimage.map_coordinates(_K, c % 64, order=1, mode="grid-wrap")


def fbm(sk, okt=4, geser=0.0, ani=(1, 1, 1)):
    a = np.zeros(n, np.float32)
    s, w = 0, 1.0
    for o in range(okt):
        a += w * derau(sk * 2 ** o, geser + 17.3 * o, ani)
        s += w
        w *= .5
    return a / s


def ramp(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def srgb(*c):
    return np.array(c, np.float32)[:, None]


def campur(C, warna, m):
    return C + (warna - C) * m


n1 = fbm(1.6, 4)
n2 = fbm(9, 4, 5)
n3 = fbm(42, 3, 9)
lapor("derau")

C = np.zeros((3, n), np.float32)          # warna dalam sRGB
R = np.full(n, .5, np.float32)
M = np.zeros(n, np.float32)
h = np.zeros(n, np.float32)               # tinggi (meter)
tx = np.zeros(n, np.float32)              # miring kecil per panel
ty = np.zeros(n, np.float32)
kav = np.zeros(n, np.float32)
leleh = np.zeros(n, np.float32)
acak = np.random.default_rng(4)

# bahan dasar: warna sRGB, kasar, logam
DASAR = {
    "cat": ((.735, .725, .69), .42, 0), "gelap": ((.165, .172, .18), .55, 0), "jingga": ((.80, .335, .07), .42, 0), "logam": ((.66, .655, .64), .36, 1),
    "baja": ((.33, .335, .345), .46, 1), "krom": ((.86, .86, .86), .11, 1), "nosel": ((.50, .455, .41), .34, 1), "karet": ((.085, .085, .088), .82, 0),
    "komposit": ((.150, .154, .162), .62, 0), "kain": ((.215, .205, .185), .93, 0), "interior": ((.42, .445, .45), .60, 0), "sabuk": ((.62, .27, .07), .85, 0),
    "tombol": ((.42, .42, .40), .5, 0),
}
for k, (c, r, m) in DASAR.items():
    q = mid == MID[k]
    if q.any():
        C[:, q] = srgb(*c)
        R[q], M[q] = r, m
cat = mid == MID["cat"]


def pakai_bidang(B, q, u, v, dalam=.0026):
    """Terapkan satu bidang gambar pada teksel q dengan koordinat (u, v)."""
    if not q.any():
        return
    u, v = u[q], v[q]
    a = lambda k: B.ambil(k, u, v)
    alur, baut, kisi, ubin = a("alur"), a("baut"), a("kisi"), a("ubin")
    lab = B.ambil("panel", u, v, 0).astype(int)
    k = lab.max() + 1
    rn = acak.normal(size=(5, k)).astype(np.float32)
    ru = acak.random((3, k)).astype(np.float32)
    rn[:, 0] = 0
    ct = cat[q].astype(np.float32)
    # beda nada antar panel: sebagian besar halus, beberapa panel pengganti lebih abu
    nada = 1 + rn[0][lab] * .022
    c = C[:, q] * (1 + (nada - 1) * ct)
    pengganti = ((ru[0] < .13)[lab] & (lab > 0)) * ct
    c = campur(c, srgb(.60, .605, .60), pengganti * .75)
    c = campur(c, srgb(.565, .57, .565), a("abu") * ct * .9)
    r = R[q] + rn[1][lab] * .035
    jg = a("jingga") * ct
    c = campur(c, srgb(.80, .335, .07) * (1 + rn[2][lab] * .03), jg)
    gl = np.maximum(a("gelap"), 0) * ct
    c = campur(c, srgb(.150, .157, .167) * (1 + rn[0][lab] * .07), gl)
    r = r + gl * .14
    inj = a("injak") * ct
    c = campur(c, srgb(.215, .22, .225), inj)
    r = r + (.90 - r) * inj
    hh = -dalam * alur - .0011 * baut - .012 * kisi - .0020 * ubin + .0016 * a("naik")
    hh += inj * (n3[q] - .5) * .0022
    c = c * (1 - .72 * kisi)
    c = c * (1 - .58 * np.clip(alur * 1.2 - .1, 0, 1)) * (1 - .35 * ubin)
    c = c * (1 - .28 * baut)
    C[:, q], R[q] = c, r
    h[q] += hh
    tx[q] += rn[3][lab] * .0050
    ty[q] += rn[4][lab] * .0050
    kav[q] = np.maximum(kav[q], np.clip(B.ambil("rongga", u, v) * 1.6 + ubin * .3, 0, 1))
    leleh[q] = a("leleh")


pec = np.zeros(n, np.float32)             # goresan: 0 utuh, 1 primer, 2 logam
if SET == "Badan":
    A_, B_ = bidang.atas(), bidang.bawah()
    lapor("bidang gambar")
    qb = (bag == 1) & (mid != MID["interior"]) & (mid != MID["baja"])
    # batas kulit atas dan perut mengikuti tepi strake (longeron P8), bukan arah normal, supaya garisnya bersih
    xk = np.linspace(-4.55, 5.3, 160)
    zk = np.array([bidang.badan.penampang(bidang.badan.DEPAN if a > bidang.badan.X_BIBIR else bidang.badan.BELAKANG, a)[8][1] for a in xk])
    at = z > np.interp(x, xk, zk) + .004
    bw = qb & ~at
    # perut: cat gelap pelindung panas
    C[:, bw & cat] = srgb(.205, .212, .222)
    R[bw & cat] = .62
    ct_simpan = cat.copy()
    pakai_bidang(A_, qb & at, x, ay)
    cat[bw] = False
    pakai_bidang(B_, bw, x, ay, .0030)
    lb = B_.ambil("panel", x[bw], ay[bw], 0).astype(int)
    rb = acak.normal(size=(2, lb.max() + 1)).astype(np.float32)
    C[:, bw] *= 1 + rb[0][lb] * .17                # tiap ubin sedikit beda umur
    R[bw] += rb[1][lb] * .05
    cat = ct_simpan
    pakai_bidang(bidang.sayap(), bag == 2, x, ay)
    pakai_bidang(bidang.sirip(), bag == 3, x, z)
    # batang lipat: pita gelap di ujung depan, garis jingga, cincin sambungan
    q = (bag == 4) & cat
    C[:, q] = campur(C[:, q], srgb(.15, .157, .167), ramp(x[q], -.46, -.45))
    R[q] += .14 * ramp(x[q], -.46, -.45)
    j = ((x[q] < -.60) & (x[q] > -.70)).astype(np.float32)
    C[:, q] = campur(C[:, q], srgb(.80, .335, .07), j)
    for xc in (-1.62, -2.42, -2.78, -3.55, -3.9):
        s = np.exp(-((x[q] - xc) / .0045) ** 2)
        h[q] -= .0024 * s
        C[:, q] *= 1 - .45 * s
        kav[q] = np.maximum(kav[q], np.exp(-((x[q] - xc) / .012) ** 2) * .6)
    del A_, B_
    lapor("panel")
elif SET == "Mekanik":
    # nosel: warna temper logam menurut jarak dari ujung (panas) ke pangkal
    q = (bag == 9) & (mid == MID["nosel"])
    s = np.clip((-4.46 - x[q]) / .72, 0, 1) + (n2[q] - .5) * .22
    kunci = [(-.2, (.46, .44, .42)), (.20, (.52, .47, .40)), (.42, (.56, .44, .29)), (.58, (.43, .31, .33)), (.72, (.31, .34, .44)), (.88, (.27, .25, .25)), (1.1, (.17, .16, .16))]
    for i in range(3):
        C[i, q] = np.interp(s, [k[0] for k in kunci], [k[1][i] for k in kunci])
    R[q] = .30 + .22 * np.clip(s, 0, 1) + (n3[q] - .5) * .12
    rr = np.hypot(ay[q] - mekanik.MESIN[0], z[q] - mekanik.MESIN[1])
    dlm = ramp(.41 - rr, 0, .03) * (N[0][q] > -2)
    C[:, q] = campur(C[:, q], srgb(.13, .12, .115), dlm * .60)
    R[q] = np.where(dlm > .5, .72, R[q])
    a = np.arctan2(z[q] - mekanik.MESIN[1], ay[q] - mekanik.MESIN[0])
    h[q] += .0006 * np.sin(x[q] * 2 * np.pi / .055) * (s > .05)       # gelombang pelat tipis
    # saluran masuk makin dalam makin gelap
    q = (mid == MID["baja"]) & (x < .5) & (x > -1.1) & (bag == 6)
    C[:, q] = campur(srgb(.30, .305, .315), srgb(.42, .42, .41), ramp(-x[q], -.3, 1.0))
    # garis panel di pelat bercat (pintu, kaki)
    q = (bag == 7) & cat
    C[:, q] *= 1 + (n1[q] - .5) * .05
elif SET == "Kokpit":
    q = mid == MID["kain"]
    # jahitan dan anyaman
    an = np.sin(x[q] * 2 * np.pi / .011) * np.sin((y[q] + z[q]) * 2 * np.pi / .011)
    h[q] += .0005 * an + (n3[q] - .5) * .0006
    C[:, q] *= 1 + an * .05 + (n1[q] - .5) * .25
    q = mid == MID["sabuk"]
    h[q] += .0004 * np.sin(z[q] * 2 * np.pi / .010)
    q = mid == MID["komposit"]
    h[q] += (n3[q] - .5) * .0007
    q = mid == MID["interior"]
    h[q] += (n3[q] - .5) * .0005

# ---------- lembar logam tidak pernah benar-benar rata ----------
q = np.isin(mid, [MID["cat"], MID["gelap"], MID["jingga"]])
if SET == "Badan":
    h[q] += (derau(2.6, 3)[q] - .5) * .0032 + (derau(6.5, 8)[q] - .5) * .0009
h += (n3 - .5) * .00012

# ---------- keausan: cat terkelupas di tepi yang menonjol dan di sisi depan ----------
lapis_cat = np.isin(mid, [MID["cat"], MID["gelap"], MID["jingga"], MID["interior"], MID["komposit"]]).astype(np.float32)
depan = np.clip(N[0], 0, 1) if SET == "Badan" else 0
kikis = tepi_ * (1 - ramp(rongga, .25, .6)) * 1.0 + kav * .30 + depan * .30
kikis = kikis + (n2 - .5) * 1.0 + (n3 - .5) * .9
if SET == "Badan":
    amb = .93
elif SET == "Mekanik":
    amb = .90
else:
    amb = 1.02
primer = ramp(kikis, amb, amb + .05) * lapis_cat
logam = ramp(kikis, amb + .16, amb + .20) * np.isin(mid, [MID["cat"], MID["jingga"]])
C0 = C.copy()
C = campur(C, srgb(.40, .405, .40) if SET != "Kokpit" else srgb(.42, .43, .43), primer)
C = campur(C, srgb(.63, .625, .61), logam)
# permukaan gelap (komposit, pelindung panas) tidak punya logam di bawahnya: tepinya hanya memudar abu
gl_ = C0.mean(0) < .30
C[:, gl_] = campur(C0[:, gl_], srgb(.33, .335, .34), (primer * .55)[gl_])
primer = np.where(gl_, primer * .3, primer)
logam = np.where(gl_, 0, logam)
M = np.maximum(M * (1 - primer), logam)
R = R + (.55 - R) * primer
R = R + (.33 - R) * logam
h -= primer * .00025
# logam polos: tepi mengilap
lg = (M > .5) & (primer < .5)
C[:, lg] = np.clip(C[:, lg] * (1 + tepi_[lg] * .30), 0, .95)
R[lg] = np.clip(R[lg] - tepi_[lg] * .10 + (n2[lg] - .5) * .20, .08, 1)
lapor("keausan")

# ---------- kotoran ----------
kotor = np.clip(ramp(rongga, .10, .75) * .75 + kav * .34, 0, 1) * (.40 + .9 * n2)
C = campur(C, C * srgb(.42, .39, .35), np.clip(kotor, 0, 1) * .85)
R = R + (.78 - R) * np.clip(kotor, 0, 1) * .6 * (mid != MID["krom"])
if SET == "Badan":
    l = np.clip(leleh * (.35 + 1.1 * n2), 0, 1)
    C = campur(C, C * srgb(.55, .50, .45), l * .62)
    R += l * .14
    # debu dan noda air kering di permukaan yang menghadap ke atas
    atas_ = ramp(N[2], .35, .95)
    debu = atas_ * ramp(n1 + (n2 - .5) * .35, .47, .72)
    C = campur(C, srgb(.56, .51, .44), debu * .17)
    R += debu * .13
    # jelaga di belakang mesin, sekitar pendorong RCS, dan di sekeliling kipas
    d = np.hypot(ay - mekanik.MESIN[0], z - mekanik.MESIN[1])
    jl = np.exp(-np.clip(x + 4.62, 0, 9) / .42) * np.exp(-(np.clip(d - .45, 0, 9) / .35) ** 2) * (bag == 1)
    for c, r in (((4.45, .60, 1.955), .15), ((-.86, 3.02 + .165, 2.05), .16), ((-3.72, 3.04, 1.845), .16)):
        jl = np.maximum(jl, .85 * np.exp(-(((x - c[0]) * .75) ** 2 + (ay - c[1]) ** 2 + (z - c[2]) ** 2) / r ** 2))
    dk = np.hypot(x - mekanik.KIPAS[0], ay - mekanik.KIPAS[1])
    jl = np.maximum(jl, .50 * np.exp(-((dk - .60) / .07) ** 2) * (bag == 1))
    jl = np.clip(jl * (.55 + .9 * n2), 0, 1)
    C = campur(C, srgb(.105, .098, .092), jl * .80)
    R = R + (.80 - R) * jl * .7
    M = M * (1 - jl * .7)
    # jejak pijakan di daerah naik kokpit
    pij = ramp(n3 * .6 + n2 * .6, .66, .82) * np.exp(-(((x - 1.75) / .7) ** 2 + ((ay - 1.15) / .45) ** 2) * 1.2) * (y > 0) * atas_
    C = campur(C, srgb(.34, .31, .27), pij * .45)
    R += pij * .15
    # pudar matahari sangat lembut
    C *= 1 + (n1 - .5) * .055
elif SET == "Mekanik":
    # debu landasan naik dari telapak, oli di sekitar piston
    q = bag == 7
    db = ramp(.55 - z, 0, .5) * (.35 + n2) * q
    C = campur(C, srgb(.46, .41, .34), np.clip(db * .34, 0, .8))
    R = np.clip(R + db * .30, .08, 1)
    M = M * (1 - np.clip(db * .5, 0, .8))
    oli = ramp(rongga, .3, .8) * ramp(n1, .4, .7) * q
    C = C * (1 - oli * .45)
    R = R - oli * .18
    q = bag == 10
    C[:, q] *= 1 - .18 * n1[q]
else:
    C *= 1 + (n1 - .5) * .10
# goresan halus searah aliran udara, hanya di kekasaran
g = derau(3.0, 40, (1, 40, 40)) * derau(2.2, 71, (1, 9, 9))
R += (ramp(g, .52, .70) * .09 - .02) * (SET == "Badan")
C = np.clip(C, .02, .95)
R = np.clip(R, .08, .96)
lapor("kotoran")

# ---------- normal dari tinggi ----------
Hm = np.zeros((H, W), np.float32)
Hm[cov] = h
Pm = np.zeros((3, H, W), np.float32)
Pm[:, cov] = P


def turunan(sumbu):
    """dh/ds sepanjang sumbu tekstur; hanya antar teksel tetangga di pulau UV yang sama."""
    g = np.zeros((H, W), np.float32)
    s = [slice(None)] * 2
    a, b = s.copy(), s.copy()
    a[sumbu], b[sumbu] = slice(0, -1), slice(1, None)
    a, b = tuple(a), tuple(b)
    d = np.sqrt(((Pm[:, b[0], b[1]] - Pm[:, a[0], a[1]]) ** 2).sum(0))
    ok = cov[a] & cov[b]
    med = np.median(d[ok][::97])
    ok &= (d < med * 3.5) & (d > med * .15)
    q = np.where(ok, (Hm[b] - Hm[a]) / np.maximum(d, 1e-6), 0)
    k = ok.astype(np.float32)
    g[a] += q
    g[b] += q
    j = np.zeros((H, W), np.float32)
    j[a] += k
    j[b] += k
    return g / np.maximum(j, 1)


gu, gv = turunan(1)[cov], turunan(0)[cov]
gu, gv = np.clip(gu, -1.2, 1.2), np.clip(gv, -1.2, 1.2)
nx, ny = -gu + tx, -gv + ty
nz = 1 / np.sqrt(nx * nx + ny * ny + 1)
NM = np.stack([nx * nz, ny * nz, nz]) * .5 + .5
AO = np.clip(ao ** 1.15 * (1 - .45 * kav), 0, 1)
lapor("normal")

# ---------- simpan, dengan tepi UV dilebarkan ----------
_, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
lapor("margin")


def simpan(nama, data):
    im = np.zeros((H, W, 3), np.uint8)
    im[cov] = np.clip(data.T * 255 + .5, 0, 255).astype(np.uint8)
    im = Image.fromarray(im[iy, ix][::-1])
    p = os.path.join(KELUAR, f"T_KS07S_{SET}_{nama}")
    if SUB == 1 and nama != "Normal":
        im.save(p + ".jpg", quality=92, subsampling=0)       # normal tetap PNG supaya tidak berbintik
    else:
        im.save(p + ".png", compress_level=6)


os.makedirs(KELUAR, exist_ok=True)
simpan("BaseColor", C)
simpan("Normal", NM)
simpan("ORM", np.stack([AO, R, M]))
lapor("selesai")

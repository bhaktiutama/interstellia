"""Gerak tokoh: jalan dari kurva sudut sendi manusia dewasa, lalu diam, bicara, duduk, melambai, dan tiga gerak berpayung.
Keluaran per tokoh: matriks kulit 22 tulang per bingkai (3 baris x 4), dan panjang langkah penuh. python gerak.py folder_npz keluar.bin keluar.json"""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from tubuh import bentuk, sendi
from scipy.interpolate import CubicSpline
TULANG = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', 'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r', 'thigh_l', 'calf_l', 'foot_l', 'ball_l', 'thigh_r', 'calf_r', 'foot_r', 'ball_r']
INDUK = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 3, 10, 11, 12, 0, 14, 15, 16, 0, 18, 19, 20]; T = {k: i for i, k in enumerate(TULANG)}
GAYA = dict(raka='saku', tomo='lipat', surya='saku', adrian='saku1', bagas='pinggang', harun='lipat', joko='pinggang1', dewi='genggam', sari='saku1', lena='saku1', amina='genggam', marta='genggam', nadia='lipat', rosa='genggam')
KLIP = [('jalan', 32), ('diam', 48), ('bicara', 48), ('duduk', 32), ('lambai', 32), ('payung_jalan', 32), ('payung_diam', 32), ('payung_duduk', 32)]
KLIP += [('gitar', 48), ('joget', 64), ('taichi', 96), ('makan', 48), ('ketik', 48), ('tepuk', 32), ('lukis', 48), ('layan', 48)]      # kegiatan di plaza dan kantor; semua 16 klip muat di 4 bit INSTANCE_CUSTOM

GIAT = [k for k, _ in KLIP[8:]]


def lengkung(x, y):
    return CubicSpline(np.array(x) / 100, y, bc_type='periodic')


PINGGUL = lengkung([0, 10, 20, 30, 40, 50, 56, 62, 72, 82, 90, 100], [29, 25, 17, 7, -3, -10.5, -9, -2, 15, 28, 32, 29]); LUTUT = lengkung([0, 8, 15, 25, 38, 48, 58, 68, 75, 85, 94, 100], [4, 14, 17, 11, 5, 10, 32, 57, 58, 30, 6, 4])
TUMIT = lengkung([0, 6, 15, 30, 45, 52, 61, 70, 80, 90, 100], [1, -6, 1, 7, 10, 3, -17, -7, 1, 2, 1]); JARI = lengkung([0, 5, 35, 48, 58, 64, 75, 90, 100], [8, 0, 0, 14, 30, 16, 0, 5, 8])


def Rx(a):
    c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a):
    c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a):
    c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def sudut(x):
    return np.radians(x)


def bidik(a, b, putar=0.0):
    """Putaran terkecil dari arah a ke b, lalu putar mengelilingi b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + K + K @ K / (1 + c)
    if putar:
        K = np.array([[0, -b[2], b[1]], [b[2], 0, -b[0]], [-b[1], b[0], 0]]); R = (np.eye(3) + np.sin(putar) * K + (1 - np.cos(putar)) * K @ K) @ R
    return R


class Badan:
    def __init__(s, S, ibu=None):
        s.ibu = ibu
        s.A = S[:, 0]; s.B = S[:, 1]; s.d = s.B - s.A; q = lambda a, b: s.A[T[b]] - s.A[T[a]]
        s.pj_paha = np.linalg.norm(q('thigh_l', 'calf_l')); s.pj_betis = np.linalg.norm(q('calf_l', 'foot_l')); s.lengan = np.linalg.norm(q('upperarm_l', 'lowerarm_l')); s.bawah = np.linalg.norm(q('lowerarm_l', 'hand_l')); s.tinggi = s.B[T['head']][1]
        s.kaki = s.pj_paha + s.pj_betis; s.h_tumit = s.A[T['foot_l']][1]

    def baru(s):
        s.G = [np.eye(3) for _ in TULANG]; s.pos = np.zeros((22, 3)); s.pin = s.A[0].copy()

    def susun(s, urut=range(22)):
        for i in urut:
            p = INDUK[i]; s.pos[i] = s.pin if p < 0 else s.pos[p] + s.G[p] @ (s.A[i] - s.A[p])

    def badan(s, pel, s1, s2, s3, leher, kepala):
        s.G[0] = pel; g = pel
        for k, r in (('spine_01', s1), ('spine_02', s2), ('spine_03', s3), ('neck_01', leher), ('head', kepala)):
            g = g @ r; s.G[T[k]] = g

    def _palem(s, sd, G, arah, putar):
        """Sudut puntir lengan bawah supaya ibu jari menghadap ke arah 'putar' (vektor dunia)."""
        j = G @ s.ibu[sd]; b = arah / np.linalg.norm(arah); j = j - b * (j @ b); m = np.asarray(putar, float); m = m - b * (m @ b); j /= np.linalg.norm(j); m /= np.linalg.norm(m); return np.arctan2(np.cross(j, m) @ b, j @ m)

    def _pasang(s, sd, d1, d2, putar, tangan):
        a, b, c = T['upperarm_' + sd], T['lowerarm_' + sd], T['hand_' + sd]; r2 = s.A[c] - s.A[b]; w = s._palem(sd, bidik(r2, d2), d2, putar)
        s.G[a] = bidik(s.A[b] - s.A[a], d1, w * 0.25); s.G[b] = bidik(r2, d2, w * 0.75); G = bidik(r2, d2, w); s.G[c] = G @ (tangan if tangan is not None else np.eye(3))

    def lengan_arah(s, sd, atas, bawah, putar=0.0, tangan=None, bahu=0.0):
        """atas dan bawah = arah lengan di kerangka dada."""
        g3 = s.G[3]; cl = g3 @ Rz(bahu * (1 if sd == 'l' else -1)); s.G[T['clavicle_' + sd]] = cl; a, b, c = T['upperarm_' + sd], T['lowerarm_' + sd], T['hand_' + sd]
        s._pasang(sd, cl @ np.array(atas, float), cl @ np.array(bawah, float), putar, tangan)

    def tangan_ke(s, sd, tuju, siku, putar=0.0, tangan=None):
        """Dua ruas lengan ke titik tuju (dunia); siku = arah siku menonjol."""
        s.G[T['clavicle_' + sd]] = s.G[3]; s.susun(); a, b, c = T['upperarm_' + sd], T['lowerarm_' + sd], T['hand_' + sd]; p = s.pos[a]; d = np.asarray(tuju, float) - p; L = min(np.linalg.norm(d), (s.lengan + s.bawah) * 0.995); u = d / np.linalg.norm(d); x = (s.lengan ** 2 - s.bawah ** 2 + L * L) / (2 * L); h = np.sqrt(max(s.lengan ** 2 - x * x, 0)); e = np.asarray(siku, float); e = e - u * (e @ u); e /= np.linalg.norm(e); m = p + u * x + e * h; q = p + u * L
        s._pasang(sd, m - p, q - m, putar, tangan)

    def kaki_ke(s, sd, tumit, lutut=(0, 0, 1), jari=0.0, buka=0.06):
        """Pergelangan ke titik tumit (dunia), telapak rata dengan sudut angkat jari."""
        s.susun(); a, b, c, d = [T[k + sd] for k in ('thigh_', 'calf_', 'foot_', 'ball_')]; p = s.pos[a]; v = np.asarray(tumit, float) - p; L = min(np.linalg.norm(v), s.kaki * 0.9995); u = v / np.linalg.norm(v); x = (s.pj_paha ** 2 - s.pj_betis ** 2 + L * L) / (2 * L); h = np.sqrt(max(s.pj_paha ** 2 - x * x, 0)); e = np.asarray(lutut, float); e = e - u * (e @ u); e /= np.linalg.norm(e); m = p + u * x + e * h
        s.G[a] = bidik(s.A[b] - s.A[a], m - p); s.G[b] = bidik(s.A[c] - s.A[b], p + u * L - m); s.G[c] = s._telapak(sd, buka) @ np.eye(3); s.G[c] = Rx(-jari) @ s.G[c] if jari else s.G[c]; s.G[d] = s.G[c]

    def _telapak(s, sd, buka):
        """Kaki dasar MakeHuman sudah datar; putar sumbu tegak supaya jari menghadap depan dengan bukaan kecil."""
        f = s.A[T['ball_' + sd]] - s.A[T['foot_' + sd]]; a = np.arctan2(f[0], f[2]); mau = buka * (1 if sd == 'l' else -1); return Ry(mau - a)

    def matriks(s):
        s.susun(); M = np.zeros((22, 3, 4))
        for i in range(22):
            M[i, :, :3] = s.G[i]; M[i, :, 3] = s.pos[i] - s.G[i] @ s.A[i]
        return M


def telapak_bawah(b, sd):
    """Titik terbawah telapak (tumit, bola kaki, ujung jari) di pose sekarang."""
    c, d = T['foot_' + sd], T['ball_' + sd]; f = b.A[c]; al = b.A[d] - f; al = al * [1, 0, 1]; al /= np.linalg.norm(al); p = [(c, f * [1, 0, 1] - al * 0.045), (c, b.A[d] * [1, 0, 1]), (d, b.B[d] * [1, 0, 1] + al * 0.01)]
    return np.array([b.pos[i] + b.G[i] @ (q - b.A[i]) for i, q in p])


ANGKAT = lengkung([0, 4, 9, 20, 38, 46, 54, 62, 70, 80, 90, 96, 100], [20, 9, 0, 0, 0, -7, -26, -52, -44, -12, 14, 21, 20]); TAPAK = 0.62


def jejak(b, sd, f, L, w):
    """Pergelangan kaki (y, z), sudut angkat jari, dan tekuk jari sepanjang satu langkah penuh; saat menapak telapak diam terhadap tanah."""
    A = b.A[T['foot_' + sd]] * [0, 1, 1]; d = b.A[T['ball_' + sd]] - b.A[T['foot_' + sd]]; pj = np.hypot(d[0], d[2]); h = A[1]; tumit = np.array([0, 0, -0.045]); bola = np.array([0, 0.0, pj])
    def tapak(f):
        an = np.radians(float(ANGKAT(f))) * w ** 0.7; z0 = L * (TAPAK / 2 - f) - 0.02; pv = tumit if f < 0.25 else bola; q = np.array([0, h, 0.0]) - pv; q = Rx(-an) @ q; jr = max(0.0, -an) if f >= 0.25 else 0.0; return np.array([0, pv[1], pv[2] + z0]) + q, an, jr
    if f <= TAPAK:
        return tapak(f)
    u = (f - TAPAK) / (1 - TAPAK); e = 0.004; p0, a0, j0 = tapak(TAPAK); p1, _, _ = tapak(0.0); v0 = (p0 - tapak(TAPAK - e)[0]) / e * (1 - TAPAK); v1 = (tapak(e)[0] - p1) / e * (1 - TAPAK); h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    q = p0 * h00 + v0 * h10 + p1 * h01 + v1 * h11; an = np.radians(float(ANGKAT(f))) * w ** 0.7; q[1] = max(q[1], h + 0.012 + max(0, -np.sin(an)) * (pj + 0.05)) if u > 0.12 else q[1]; return q, an, j0 * max(0.0, 1 - u * 4)


def pose_jalan(b, p, K):
    b.baru(); w = K['langkah']; W = 0.5 + 0.5 * w; g = K['jk']; a = 2 * np.pi * p; cd = K['condong']
    yaw = sudut(5.0 * w) * np.cos(a); list_ = sudut((4.0 + 1.5 * (1 - g)) * w) * np.sin(a); pel = Ry(-yaw) @ Rz(list_) @ Rx(sudut(3 + cd * 0.3))
    ayun = np.cos(a); b.badan(pel, Rx(sudut(cd * 0.25 - 2)) @ Rz(-list_ * 0.4), Ry(yaw * 0.7) @ Rz(-list_ * 0.4), Ry(yaw * 1.1) @ Rx(sudut(cd * 0.5)), Rx(sudut(4 - cd * 0.35 + 0.8 * np.cos(2 * a))) @ Ry(-yaw * 0.5), Rx(sudut(-3 - cd * 0.35)) @ Ry(-yaw * 0.3))
    L = K['stride']; b.pin = b.A[0].copy(); b.pin[0] = 0.018 * w * np.sin(a); b.pin[2] = 0; b.pin[1] = b.pin[1] - b.A[T['thigh_l']][1] + b.h_tumit + b.kaki * (0.972 - 0.022 * w) + 0.016 * w * np.cos(2 * a - 2 * np.pi * 0.62)
    for sd, f, sg in (('l', p, 1), ('r', (p + 0.5) % 1, -1)):
        tm, an, jr = jejak(b, sd, f, L, w); b.G[T['ball_' + sd]] = np.eye(3); b.kaki_ke(sd, tm + [sg * (0.052 + 0.014 * g) * b.tinggi / 1.75, 0, 0], (0.03 * sg, 0.15, 1), 0.0, 0.10); fk = b.G[T['foot_' + sd]]; b.G[T['foot_' + sd]] = Rx(-an) @ fk; b.G[T['ball_' + sd]] = Rx(-an - jr) @ fk
        # lengan berlawanan dengan kaki sisi yang sama
        ay = -np.cos(2 * np.pi * f) * (20 + 4 * g) * w; sk = 16 + 13 * max(0, ay / 24) + 4; pt = K.get('payung') and sd == 'r'
        if not pt:
            up = Rx(-sudut(ay + 3)) @ np.array([(0.10 + 0.05 * K['lebar']) * sg, -1, 0.0]); lo = Rx(-sudut(ay + 3 + sk)) @ np.array([0.02 * sg, -1, 0.0]); b.lengan_arah(sd, up, lo, (-0.35 * sg, 0.3, 1), None, 0.0)
    if K.get('payung'):
        payung(b, K)
    return b


def payung(b, K, duduk=False):
    h = b.tinggi / 1.75; H = np.array([-0.22, 0.68, 0.30]) if duduk else np.array([-0.215, 1.14, 0.35]); H = H * [1, h, h]; b.susun(); b.tangan_ke('r', H + [0, 0, 0], (-0.5, -1.0, -0.3), (0.2, 1, -0.2))


def pose_diam(b, t, K, ragam='diam'):
    b.baru(); a = 2 * np.pi * t; g = K['jk']; cd = K['condong']; gs = 0.022 * np.sin(a); nf = np.sin(a * 3) if ragam != 'duduk' else np.sin(a * 2); q = 1 if g > 0.5 else -1
    list_ = sudut(2.5) * np.sin(a) + sudut(3.0 * (1 - g)); pel = Rz(list_) @ Rx(sudut(3)) @ Ry(sudut(3 * np.sin(a + 1)))
    bicara = ragam == 'bicara'; tl = 14 * np.sin(a) * (0.6 if bicara else 1.0) + 6 * np.sin(2 * a + 1); ang = 3 * np.sin(2 * a + 0.6) + (4 * np.sin(4 * a) if bicara else 0)
    b.badan(pel, Rx(sudut(cd * 0.25 - 2)) @ Rz(-list_ * 0.5), Rz(-list_ * 0.5) @ Rx(sudut(0.6 * nf)), Rx(sudut(cd * 0.5 - 0.6 * nf)) @ Ry(sudut(tl * 0.15)), Rx(sudut(5 - cd * 0.4)) @ Ry(sudut(tl * 0.4)), Rx(sudut(-3 - cd * 0.3 + ang)) @ Ry(sudut(tl * 0.5)))
    b.pin = b.A[0].copy(); b.pin[1] -= 0.012 * b.tinggi / 1.75; b.pin[0] = gs; b.pin[2] = -0.01; h = b.h_tumit
    for sd, sg in (('l', 1), ('r', -1)):
        b.kaki_ke(sd, [sg * (0.095 + 0.03 * g) * b.tinggi / 1.75, h, -0.045 + (0.05 if sg == q else -0.03)], (0.10 * sg, 0, 1), 0.0, 0.22)
    for sd, sg in (('l', 1), ('r', -1)):
        if bicara:
            m = np.sin(2 * a + (0 if sg > 0 else 2.1)); m2 = np.sin(3 * a + sg); b.susun(); c = b.pos[3]; hh = b.tinggi / 1.75; b.tangan_ke(sd, c + np.array([sg * (0.17 + 0.05 * m2), -0.10 + 0.07 * m, 0.30 + 0.05 * m2]) * hh, (sg * 0.30, -1, -0.5), (0.25 * sg, 1, 0.1 + 0.3 * m), None)
        else:
            b.lengan_arah(sd, np.array([(0.13 + 0.06 * K['lebar']) * sg, -1, 0.02 + 0.01 * nf]), np.array([0.04 * sg, -1, 0.20]), (-0.45 * sg, 0.2, 1), None)
    if ragam == 'diam' and K.get('gaya'):                       # sikap berdiri khas tiap tokoh
        b.susun(); hh = b.tinggi / 1.75; c = b.pos[3]; o = b.pos[0]; lb = K['lebar']; gy = K['gaya']; sis = ('l', 'r') if gy in ('pinggang', 'saku') else (K.get('sisi', 'r'),)
        if gy == 'lipat':                                    # tangan dilipat di dada
            b.tangan_ke('l', c + np.array([-0.035, 0.000 + 0.004 * nf, 0.205 + 0.03 * lb]) * hh, (0.9, -1.0, 0.1), (0, 1, 0.2), None); b.susun(); b.tangan_ke('r', c + np.array([0.050, -0.045 + 0.004 * nf, 0.165 + 0.03 * lb]) * hh, (-0.9, -1.0, 0.1), (0, 1, 0.2), None)
        elif gy == 'telepon':                                # menatap layar di satu tangan
            b.tangan_ke('r', c + np.array([-0.075, 0.02 + 0.006 * nf, 0.31]) * hh, (-0.5, -1, -0.2), (0.2, 1, -0.3), None)
        elif gy == 'genggam':                                # kedua tangan bertemu di depan
            for sd, sg in (('l', 1), ('r', -1)):
                b.susun(); b.tangan_ke(sd, o + np.array([0.030 * sg, 0.045 + 0.02 * (sg > 0), 0.20 + 0.03 * lb]) * hh, (0.9 * sg, -0.6, -0.5), (-0.2 * sg, 1, 0.5), None)
        elif gy in ('pinggang', 'pinggang1', 'saku', 'saku1'):
            for sd in sis:
                sg = 1 if sd == 'l' else -1; b.susun(); pg = gy.startswith('pinggang')
                b.tangan_ke(sd, o + np.array([(0.185 if pg else 0.175) * sg, 0.115 if pg else 0.015, 0.045 if pg else 0.065]) * hh, (1.0 * sg, -0.1, -0.7) if pg else (0.75 * sg, -0.6, -1.0), (0.1 * sg, 0.2, 1), None)
    if ragam == 'lambai':
        b.susun(); hh = b.tinggi / 1.75; m = np.sin(3 * a); b.tangan_ke('r', b.pos[T['upperarm_r']] + np.array([-0.24 - 0.07 * m, 0.24, 0.20]) * hh, (-1, -0.6, -0.1), (1, 0.3, 0), None)
    if ragam == 'payung':
        payung(b, K)
    return b


def pose_duduk(b, t, K, pay=False, tinggi=0.45):
    b.baru(); a = 2 * np.pi * t; cd = K['condong']; tl = 16 * np.sin(a) + 7 * np.sin(2 * a + 1); nf = np.sin(2 * a); hh = b.tinggi / 1.75
    b.badan(Rx(sudut(-10)), Rx(sudut(6)), Rx(sudut(5 + 0.6 * nf)), Rx(sudut(5 + cd * 0.4 - 0.6 * nf)) @ Ry(sudut(tl * 0.15)), Rx(sudut(4)) @ Ry(sudut(tl * 0.4)), Rx(sudut(-6 + 2 * np.sin(2 * a + 1))) @ Ry(sudut(tl * 0.45)))
    b.pin = np.array([0, tinggi + 0.115 * hh, -0.02 * hh]); h = b.h_tumit
    for sd, sg in (('l', 1), ('r', -1)):
        x = sg * (0.10 + 0.04 * K['jk']) * hh; b.susun(); p = b.pos[T['thigh_' + sd]]; z = p[2] + b.pj_paha * 0.985; y = max(p[1] - 0.02 - b.pj_betis, h); y = h if p[1] - b.pj_betis < h + 0.09 else y; b.kaki_ke(sd, [x * 1.05, y, z + (0.05 if sg > 0 else -0.03)], (0.12 * sg, 0.9, 0.7), 0.0, 0.18)
    for sd, sg in (('l', 1), ('r', -1)):
        b.susun(); k = b.pos[T['calf_' + sd]]; p = b.pos[T['thigh_' + sd]]; tg = p + (k - p) * 0.72 + np.array([-0.01 * sg, 0.085 * hh + 0.035, 0.0]); b.tangan_ke(sd, tg, (sg * 0.8, -0.35, -0.8), (-sg, 0.3, 0.3), None)
    if pay:
        payung(b, K, True)
    return b


def _halus(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


def _puncak(t, a, b, c, d):
    """0 sebelum a, naik sampai b, tetap 1 sampai c, turun sampai d."""
    return _halus((t - a) / (b - a)) * (1 - _halus((t - c) / (d - c)))


def _tegak(b, K, pel, s1, s2, s3, leher, kepala, geser=0.0, turun=0.0, lebar=0.0, tumpu=0.0):
    b.badan(pel, s1, s2, s3, leher, kepala); h = b.tinggi / 1.75; b.pin = b.A[0].copy(); b.pin[1] -= (0.012 + turun) * h; b.pin[0] = geser * h; b.pin[2] = -0.01
    for sd, sg in (('l', 1), ('r', -1)):
        angkat = max(0.0, tumpu * sg) * 0.5; b.kaki_ke(sd, [sg * (0.105 + lebar + 0.02 * K['jk']) * h, b.h_tumit + 0.05 * angkat * h, -0.03 + 0.03 * sg], (0.16 * sg + lebar * sg, 0, 1), -angkat * 0.6, 0.20 + lebar * 0.5)


def pose_giat(b, t, K, n):
    """Gerak kegiatan: memetik gitar, menari, tai chi, makan, mengetik, bertepuk, melukis, melayani pembeli. +x = kiri tokoh."""
    a = 2 * np.pi * t; h = b.tinggi / 1.75; s, c = np.sin, np.cos; b.baru(); cd = K['condong']
    if n == 'gitar':
        _tegak(b, K, Rz(sudut(1.2 * s(a))) @ Rx(sudut(2)), Rx(sudut(1)), Rx(sudut(1)), Rx(sudut(3)), Rx(sudut(9 + 2.5 * s(4 * a))) @ Ry(sudut(12 + 5 * s(a))), Rx(sudut(4 + 3 * s(4 * a))) @ Ry(sudut(8)), turun=0.012)
        g = 1.0 + 0.0 * t; b.susun(); geser = 0.05 * s(a) + (0.06 if (t * 4) % 2 > 1 else 0.0)
        b.tangan_ke('l', np.array([0.43 - geser, 1.235, 0.235]) * h * g, (0.5, -1, 0.1), (0.1, 1, -0.2), None); b.susun(); b.tangan_ke('r', np.array([-0.060, 1.02 + 0.045 * s(8 * a), 0.235]) * h, (-1, -0.1, -0.4), (0.3, 1, 0.3), None)
    elif n == 'joget':
        q = s(2 * a); q2 = s(4 * a); r = s(a); _tegak(b, K, Rz(sudut(7 * q)) @ Ry(sudut(9 * r)), Rz(sudut(-5 * q)), Rz(sudut(-4 * q)) @ Rx(sudut(2 * q2)), Ry(sudut(-10 * r)) @ Rx(sudut(2 * q2)), Rz(sudut(-2 * q)) @ Rx(sudut(3)), Rx(sudut(4 * q2)) @ Ry(sudut(12 * r)), geser=0.05 * q, turun=0.035 + 0.025 * c(4 * a), lebar=0.05, tumpu=-q)
        for sd, sg in (('l', 1), ('r', -1)):
            b.susun(); z = 0.5 + 0.5 * s(a + (0 if sg > 0 else np.pi)); o = b.pos[3]; b.tangan_ke(sd, o + np.array([sg * (0.30 + 0.05 * q2), -0.06 + 0.42 * z + 0.05 * q2, 0.24 + 0.05 * q * sg]) * h, (sg * 1.0, -0.7, -0.3), (-0.3 * sg, 1, 0.1), None)
    elif n == 'taichi':
        q = s(a); _tegak(b, K, Ry(sudut(22 * q)), Rx(sudut(1)), Ry(sudut(4 * q)), Ry(sudut(8 * q)) @ Rx(sudut(1)), Rx(sudut(2)), Ry(sudut(8 * q)), geser=0.16 * q, turun=0.135 + 0.02 * c(2 * a), lebar=0.19)
        for sd, sg in (('l', 1), ('r', -1)):                       # kedua telapak bergantian mendorong ke depan dan menarik di samping pinggul
            b.susun(); z = 0.5 + 0.5 * sg * s(a + 0.5); o = b.pos[3]; R = b.G[3]; b.tangan_ke(sd, o + R @ (np.array([sg * (0.24 - 0.14 * z), -0.20 + 0.24 * z + 0.05 * c(2 * a), 0.24 + 0.24 * z]) * h), (sg * 1.0, -0.9, -0.2), (-0.9 * sg, 0.7, 0.1 + 0.3 * z), None)
    elif n in ('makan', 'ketik'):
        mk = n == 'makan'; m = _puncak(t, 0.16, 0.32, 0.44, 0.62) if mk else 0.0; lihat = _puncak(t, 0.60, 0.68, 0.84, 0.92) if mk else _puncak(t, 0.55, 0.62, 0.80, 0.88)
        pose_duduk(b, t * 0, K); b.badan(Rx(sudut(-3)), Rx(sudut(4)), Rx(sudut(4)), Rx(sudut(6 + cd * 0.3 + 2 * m)) @ Ry(sudut(3 * s(a))), Rx(sudut(7 - 3 * lihat + 2 * m)) @ Ry(sudut(16 * lihat)), Rx(sudut(7 * (1 - lihat) + 2 * m)) @ Ry(sudut(18 * lihat)))
        b.susun(); mulut = b.pos[T['head']] + b.G[T['head']] @ (np.array([-0.035, 0.030, 0.150]) * h); meja = 0.79
        if mk:
            p0 = np.array([-0.13, meja, 0.40]); b.tangan_ke('r', p0 * (1 - m) + mulut * m + np.array([0, 0.05 * s(np.pi * m), 0.0]), (-0.9, -0.9, -0.1), (0.4, 1, -0.2), None); b.susun(); b.tangan_ke('l', np.array([0.15, meja, 0.37 + 0.02 * s(a)]), (1, -0.8, -0.5), (-0.5, 0.8, 0.3), None)
        else:
            for sd, sg in (('l', 1), ('r', -1)):
                b.susun(); j = 0.010 * s(9 * a + sg) * (1 - lihat); b.tangan_ke(sd, np.array([sg * 0.115 + 0.02 * s(3 * a + sg), 0.80 + j, 0.39 + 0.012 * s(5 * a - sg)]), (sg * 0.9, -1, -0.5), (-1.0 * sg, 0.5, 0.3), Rx(sudut(8 * s(9 * a + sg) * (1 - lihat))))
    elif n == 'tepuk':
        j = 0.5 + 0.5 * c(4 * a); _tegak(b, K, Rx(sudut(2)) @ Rz(sudut(2 * s(a))), Rx(sudut(0)), Rx(sudut(1)), Rx(sudut(cd * 0.4)) @ Ry(sudut(3 * s(a))), Rx(sudut(3)) @ Ry(sudut(5 * s(a))), Rx(sudut(-3 + 2 * s(2 * a))), geser=0.015 * s(a))
        for sd, sg in (('l', 1), ('r', -1)):
            b.susun(); b.tangan_ke(sd, b.pos[3] + np.array([sg * (0.030 + 0.13 * j), 0.02 + 0.02 * sg, 0.30 - 0.02 * j]) * h, (sg * 1.0, -0.9, -0.2), (-0.15 * sg, 1, 0.35), None)
    elif n == 'lukis':
        u = _puncak(t, 0.05, 0.16, 0.62, 0.74); _tegak(b, K, Rx(sudut(2)) @ Rz(sudut(2)), Rx(sudut(1)), Ry(sudut(4 * u)), Rx(sudut(4 + cd * 0.3)) @ Ry(sudut(4 * u)), Rx(sudut(4 + 8 * (1 - u))) @ Ry(sudut(4 * s(a))), Rx(sudut(1 + 8 * (1 - u))), geser=0.02 * s(a))
        b.susun(); k = np.array([-0.12 + 0.09 * s(5 * a), 1.34 + 0.07 * c(4 * a), 0.47]) * h; pal = np.array([0.10, 1.10, 0.30]) * h; b.tangan_ke('r', k * u + pal * (1 - u), (-0.9, -0.9, -0.2), (0.4, 1, -0.2), None); b.susun(); b.tangan_ke('l', np.array([0.19, 1.05, 0.26]) * h, (1, -1, -0.5), (0.6, 0.8, 0.3), None)
    else:                                                          # layan: bekerja di meja lapak, sesekali menatap pembeli
        u = _puncak(t, 0.55, 0.64, 0.88, 0.97); _tegak(b, K, Rx(sudut(4)) @ Ry(sudut(4 * s(a))), Rx(sudut(3)), Rx(sudut(3)), Rx(sudut(5 + cd * 0.3)) @ Ry(sudut(6 * s(a))), Rx(sudut(12 - 10 * u)) @ Ry(sudut(6 * s(a))), Rx(sudut(10 - 12 * u)), geser=0.03 * s(a), turun=0.005)
        for sd, sg in (('l', 1), ('r', -1)):
            b.susun(); g = s(4 * a + (0 if sg > 0 else 1.9)) * (1 - 0.7 * u); b.tangan_ke(sd, np.array([sg * 0.14 + 0.07 * g, 1.05 + 0.035 * abs(g), 0.38 + 0.05 * s(3 * a + sg)]) * [1, 1, 1], (sg * 1.0, -0.8, -0.5), (-0.8 * sg, 0.7, 0.3), None)
    return b


def tokoh(S, K, ibu):
    b = Badan(S, ibu); out = []; w = K['langkah']; K = dict(K, gaya=GAYA.get(K.get('nama'), '')); K = dict(K, stride=b.kaki * 1.62 * w ** 0.8)
    for n, N in KLIP:
        for i in range(N):
            t = i / N; Kp = dict(K, payung=n.startswith('payung'))
            if n in ('jalan', 'payung_jalan'):
                pose_jalan(b, t, Kp)
            elif n in ('duduk', 'payung_duduk'):
                pose_duduk(b, t, Kp, n != 'duduk')
            elif n in GIAT:
                pose_giat(b, t, Kp, n)
            else:
                pose_diam(b, t, Kp, {'diam': 'diam', 'bicara': 'bicara', 'lambai': 'lambai', 'payung_diam': 'payung'}[n])
            out.append(b.matriks())
    return np.array(out), K['stride']


if __name__ == '__main__':
    from daftar import DAFTAR
    M, info = [], {}
    for n in DAFTAR:
        p = f'{sys.argv[1]}/{n}.npz'
        if not os.path.exists(p):
            continue
        D = DAFTAR[n]['tubuh']; tua = max(0, (D['umur'] - 0.8) / 0.2); anak = D['umur'] < 0.3; K = dict(nama=n, jk=D['jk'], langkah=0.95 - 0.28 * tua, condong=3 + 14 * tua, lebar=max(0, D['berat'] - 0.5) * 2 + 0.4 * D['otot']); v = sendi(bentuk(**D)); ibu = {k: v['index_01_' + k][0] - v['pinky_01_' + k][0] for k in 'lr'}; m, L = tokoh(np.load(p)['tulang'], K, ibu); info[n] = {'baris': len(M) and sum(len(x) for x in M), 'langkah': round(L, 4), 'jk': D['jk'], 'anak': bool(anak), 'tinggi': round(float(np.load(p)['tulang'][5][1][1]), 3)}; M.append(m); print(n, 'langkah %.2f m' % L)
    A = np.concatenate(M).astype(np.float32).reshape(-1, 22 * 3, 4); A.astype('<f2').tofile(sys.argv[2]); json.dump({'klip': KLIP, 'lebar': 66, 'baris': len(A), 'tokoh': info}, open(sys.argv[3], 'w'))

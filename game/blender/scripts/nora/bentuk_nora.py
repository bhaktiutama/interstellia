"""Bentuk Nora Vale: tubuh dan wajah dari jaring dasar CC0 yang sama dengan warga kota (orang/tubuh.py), tetapi raut, ekspresi, dan kerapatannya milik sendiri.
Rancangan sendiri: dewasa 28 tahun, wajah oval dengan rahang tegas, hidung lurus agak bertulang, mata hazel agak sipit di ujung, bibir bawah lebih penuh,
bekas luka kecil di alis kiri. Tidak meniru orang sungguhan. Satuan meter, Y ke atas, depan +Z, +X = sisi kiri Nora."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'orang'))
import numpy as np
import scipy.sparse as sp
from tubuh import dasar, target, bentuk, tekuk_jari, sendi, bobot22, TULANG

TUBUH = dict(jk=0.0, umur=0.475, otot=0.56, berat=0.44, tinggi=0.56, ras=(0.62, 0.10, 0.28), proporsi=0.72, dada=0.44)
RAUT = {
    'head/head-oval': 0.62, 'head/head-fat-decr': 0.10, 'head/head-back-scale-depth-incr': 0.15,
    'forehead/forehead-scale-vert-decr': 0.30, 'head/head-scale-vert-decr': 0.12, 'forehead/forehead-nubian-incr': 0.12,
    'eyebrows/eyebrows-trans-up': 0.10, 'eyebrows/eyebrows-angle-up': 0.10,
    'eyes/@eye-scale-incr': 0.30, 'eyes/@eye-corner2-up': 0.28, 'eyes/@eye-height2-incr': 0.12, 'eyes/@eye-bag-decr': 0.35, 'eyes/@eye-eyefold-concave': 0.45, 'eyes/@eye-eyefold-up': 0.15,
    'nose/nose-width1-decr': 0.18, 'nose/nose-width2-decr': 0.40, 'nose/nose-width3-decr': 0.42, 'nose/nose-hump-incr': 0.12, 'nose/nose-point-up': 0.10, 'nose/nose-volume-decr': 0.48, 'nose/nose-point-width-decr': 0.60, 'nose/nose-scale-depth-decr': 0.10,
    'mouth/mouth-lowerlip-volume-incr': 0.42, 'mouth/mouth-upperlip-volume-incr': 0.42, 'mouth/mouth-cupidsbow-incr': 0.25, 'mouth/mouth-scale-horiz-incr': 0.10, 'mouth/mouth-angles-up': 0.22, 'mouth/mouth-philtrum-volume-incr': 0.15,
    'cheek/@cheek-bones-incr': 0.50, 'cheek/@cheek-inner-decr': 0.35, 'cheek/@cheek-volume-decr': 0.12, 'chin/chin-prominent-incr': 0.25, 'chin/chin-width-decr': 0.34, 'chin/chin-bones-incr': 0.12, 'chin/chin-height-incr': 0.10,
    'neck/neck-scale-horiz-decr': 0.25, 'neck/neck-scale-vert-incr': 0.12,
    'expression/units/caucasian/eye-#-opened-up': 0.30, 'expression/units/caucasian/eyebrows-#-inner-up': 0.08,
}
E_ = 'expression/units/caucasian/'
GERAK_MUKA = {                                              # bentuk kunci: gabungan gerak otot wajah
    'kedip_l': {E_ + 'eye-left-closure': 1.0}, 'kedip_r': {E_ + 'eye-right-closure': 1.0},
    'sipit': {E_ + 'eye-#-slit': 0.8}, 'lebar': {E_ + 'eye-#-opened-up': 0.75},
    'alis_naik': {E_ + 'eyebrows-#-up': 0.75, E_ + 'eyebrows-#-extern-up': 0.25}, 'alis_turun': {E_ + 'eyebrows-#-down': 0.85}, 'alis_dalam': {E_ + 'eyebrows-#-inner-up': 0.95},
    'senyum': {E_ + 'mouth-corner-puller': 0.62, E_ + 'mouth-elevation': 0.12, E_ + 'eye-#-slit': 0.12}, 'senyum_lebar': {E_ + 'mouth-corner-puller': 0.66, E_ + 'mouth-parling': 0.60, E_ + 'mouth-upward-retraction': 0.18, E_ + 'eye-#-slit': 0.35},
    'sedih': {E_ + 'mouth-depression': 0.75}, 'manyun': {E_ + 'mouth-pursing': 0.75}, 'buka': {E_ + 'mouth-open': 0.85}, 'katup': {E_ + 'mouth-compression': 0.7}, 'tarik': {E_ + 'mouth-retraction': 0.7, E_ + 'mouth-parling': 0.35},
    'hidung': {E_ + 'nose-#-elevation': 0.6}, }


def geser(V0, K, k=1.0):
    """Jumlah target (meter) sebagai geseran penuh 19158 titik. @ = l-/r-, # = left/right."""
    D = np.zeros_like(V0)
    for n, w in K.items():
        for q in ([n.replace('@', 'l-'), n.replace('@', 'r-')] if '@' in n else [n.replace('#', 'left'), n.replace('#', 'right')] if '#' in n else [n]):
            i, d = target(q)
            if len(i):
                D[i] += d * w * 0.1 * k
    return D


def tubuh_nora():
    """Titik tubuh (tanpa raut) dan dengan raut."""
    V = tekuk_jari(bentuk(**TUBUH)); return V, V + geser(V, RAUT)


def belah(F, n):
    """Satu tingkat Catmull-Clark untuk segi empat F (indeks 0..n-1): (matriks jarang, segi baru). Tepi terbuka mengikuti aturan garis."""
    e = np.sort(np.vstack([np.stack([F[:, i], F[:, (i + 1) % 4]], 1) for i in range(4)]), 1); u, inv, jm = np.unique(e, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(4, -1).T; m = len(u); k = len(F)
    fi = np.repeat(np.arange(k), 4); Pf = sp.csr_matrix((np.full(k * 4, 0.25), (fi, F.ravel())), (k, n))
    Pm = sp.csr_matrix((np.full(m * 2, 0.5), (np.repeat(np.arange(m), 2), u.ravel())), (m, n)); Ef = sp.csr_matrix((np.ones(k * 4), (inv.ravel(), fi)), (m, k)); tp = jm == 1
    d = sp.diags(np.where(tp, 0.0, 0.25)); Pe = sp.diags(np.where(tp, 1.0, 0.5)) @ Pm + d @ Ef @ Pf                                     # titik sisi: rata-rata ujung dan pusat dua segi
    val = np.bincount(F.ravel(), minlength=n).astype(float); Vf = sp.csr_matrix((np.ones(k * 4), (F.ravel(), fi)), (n, k)); Ve = sp.csr_matrix((np.ones(m * 2), (u.ravel(), np.repeat(np.arange(m), 2))), (n, m)); ne = np.bincount(u.ravel(), minlength=n).astype(float)
    bt = np.zeros(n, bool); bt[u[tp].ravel()] = True; iv = 1 / np.maximum(val, 1); ie = 1 / np.maximum(ne, 1)
    dalam = sp.diags(iv * iv) @ Vf @ Pf + sp.diags(2 * iv * ie) @ Ve @ Pm + sp.diags((val - 3) * iv); ub = u[tp]; Nb = sp.csr_matrix((np.ones(len(ub) * 2), (np.r_[ub[:, 0], ub[:, 1]], np.r_[ub[:, 1], ub[:, 0]])), (n, n)); luar = sp.identity(n) * 0.75 + Nb * 0.125
    Pv = sp.diags((~bt & (val > 0)).astype(float)) @ dalam + sp.diags(bt.astype(float)) @ luar + sp.diags((val == 0).astype(float))
    S = sp.vstack([Pv, Pe, Pf]).tocsr(); a = n + inv; c = n + m + np.arange(k); G = np.vstack([np.stack([F[:, i], a[:, i], c, a[:, (i + 3) % 4]], 1) for i in range(4)]); return S, G, u


def belah_uv(T, F_uv, u_uv):
    """UV untuk tingkat yang sama: titik tengah lurus."""
    return np.vstack([T, T[u_uv].mean(1), T[F_uv].mean(1)])


def normal(v, f):
    k = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3 % f.shape[1]]] - v[f[:, 1]]) if f.shape[1] == 4 else np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(v)
    for i in range(f.shape[1]):
        np.add.at(n, f[:, i], k)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)

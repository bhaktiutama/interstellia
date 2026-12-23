"""Bentuk bersama daun jagung, dipakai pembuat tekstur dan pembuat model supaya tepi daun jatuh di piksel yang benar."""
import numpy as np

KOLOM = 8                          # lembar T_Jagung_*: 8 kolom x 512 piksel, tinggi 2048
DAUN_A, DAUN_B, DAUN_TUA, DAUN_KERING, KULIT, MALAI, RAMBUT, DAUN_SOBEK = range(8)
BARIS_KULIT = {"batang": 0, "batang_kering": 1, "kelobot": 2, "kelobot_kering": 3}      # kolom KULIT dibagi 4 baris
BARIS_RAMBUT = {"segar": 0, "cokelat": 1, "akar": 2, "pelepah": 3}


def lebar(t):
    """Separuh lebar helai (0..1) sepanjang daun: sempit di pangkal, paling lebar di sepertiga, runcing di ujung."""
    t = np.clip(np.asarray(t, float), 0, 1)
    pangkal = 0.62 + 0.38 * np.sin(np.clip(t / 0.34, 0, 1) * np.pi / 2)
    ujung = np.where(t > 0.34, np.clip(1 - (np.maximum(t - 0.34, 0) / 0.66) ** 2.15, 0, 1) ** 0.92, 1.0)
    return pangkal * ujung


def uv_daun(kolom, x, t):
    """x = -1..1 terhadap lebar TERBESAR (bukan lebar di t), t = 0 pangkal, 1 ujung."""
    return np.stack([(kolom + 0.5 + np.asarray(x) * 0.47) / KOLOM, 0.004 + np.asarray(t) * 0.992], -1)

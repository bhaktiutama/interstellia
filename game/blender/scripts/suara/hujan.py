"""Suara hujan, sungai, dan air mancur: tanpa nada sama sekali. Tiap tetes adalah letupan derau 0,3 sampai 4 ms, bukan gelombang sinus; sinus yang
meluruh (versi lama) terdengar seperti air mengalir di pipa. Stereo, menyambung, dan tiap lapisan panjangnya berbeda supaya ulangannya tidak terdengar.

python -I hujan.py            membuat berkas di game/godot/assets/suara
python -I hujan.py periksa    mengukur semua gelung: puncak sempit di spektrum dan pola yang berulang"""
import os
import sys
import wave

import numpy as np

S = 32000
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/suara"))
rn = np.random.default_rng(77)


def simpan(n, x, rms):
    """x = (2, n). Keras diatur menurut tenaga rata-rata, puncak yang lewat dilunakkan."""
    x = x / np.sqrt((x ** 2).mean()) * rms
    x = np.tanh(x * 1.1) / 1.1
    w = wave.open(f"{G}/{n}.wav", "wb")
    w.setnchannels(2), w.setsampwidth(2), w.setframerate(S)
    w.writeframes((np.clip(x.T, -1, 1) * 32767).astype("<i2").tobytes())
    w.close()


def lengkung(n, titik):
    """Tanggapan frekuensi halus dari titik (Hz, dB), dengan spline monoton di sumbu log supaya tidak ada siku."""
    from scipy.interpolate import PchipInterpolator
    f = np.maximum(np.fft.rfftfreq(n, 1 / S), 10)
    t = np.array(titik, float)
    return 10 ** (PchipInterpolator(np.log2(t[:, 0]), t[:, 1])(np.clip(np.log2(f), np.log2(t[0, 0]), np.log2(t[-1, 0]))) / 20)


def bentuk(x, titik):
    return np.fft.irfft(np.fft.rfft(x) * lengkung(x.shape[-1], titik), x.shape[-1])


def derau(n):
    return rn.normal(size=(2, n))


def tetes(n, per_detik, lama, ekor=2.2, jenis=48):
    """Tetes jatuh acak (Poisson) dengan keras berekor berat; tiap tetes memakai satu dari `jenis` letupan derau pendek. Hasil stereo."""
    out = np.zeros((2, n))
    m = int(per_detik * n / S / jenis)
    for _ in range(jenis):
        k = int(S * rn.uniform(*lama) * 5) + 8
        t = np.arange(k) / S
        tau = k / S / 5
        y = rn.normal(size=k) * np.exp(-t / tau) * (1 - np.exp(-t / 0.00012))
        y = y - y.mean()
        # warna tiap tetes: yang jatuh di daun lebih tumpul daripada di batu
        a = rn.uniform(0.0, 0.75)
        for i in range(1, k):
            y[i] += a * y[i - 1]
        y /= np.sqrt((y ** 2).sum())
        keras = np.minimum((1 - rn.random(m)) ** (-1 / ekor), 14)
        pan = rn.uniform(0.12, 0.88, m)
        im = np.zeros((2, n))
        p = rn.integers(0, n, m)
        np.add.at(im[0], p, keras * np.sqrt(1 - pan) * rn.choice([-1, 1], m))
        np.add.at(im[1], p, keras * np.sqrt(pan) * rn.choice([-1, 1], m))
        out += np.fft.irfft(np.fft.rfft(im) * np.fft.rfft(y, n), n)
    return out / np.sqrt((out ** 2).mean())


def ayun(n, detik, dalam):
    """Naik turun lambat yang acak dan menyambung (dB kecil), berbeda kiri dan kanan."""
    f = np.fft.rfftfreq(n, 1 / S)
    a = np.where((f > 0) & (f < 1 / detik), 1.0, 0.0) * np.exp(2j * np.pi * rn.random((2, len(f))))
    y = np.fft.irfft(a, n)
    y /= np.abs(y).max()
    return 10 ** (y * dalam / 20)


def buat():
    # jatuh di rumput, daun, aspal: tubuh hujan yang lembut dan lebar, desis di atas, tanpa dengung rendah
    tubuh = [(60, -34), (200, -20), (500, -11), (1200, -4), (2500, 0), (5000, -1), (9000, -5), (15000, -13)]
    n = 17 * S
    x = bentuk(derau(n), tubuh) * 1.0
    x = x / x.std() * 0.55 + bentuk(tetes(n, 5200, (0.0004, 0.0016)), [(60, -30), (300, -12), (1500, 0), (6000, 0), (15000, -9)]) * 0.60 + bentuk(tetes(n, 260, (0.0006, 0.003), 2.0), [(80, -24), (400, -6), (1500, 0), (5000, -2), (15000, -12)]) * 0.16
    simpan("hujan", x * ayun(n, 3.0, 1.2), 0.11)
    # hujan deras: lapisan kedua, lebih rapat dan lebih berat di tengah
    n = 23 * S
    x = bentuk(derau(n), [(60, -26), (150, -14), (400, -5), (900, -1), (2200, 0), (5000, -4), (10000, -10), (15000, -17)])
    x = x / x.std() * 0.85 + bentuk(tetes(n, 9000, (0.0005, 0.0025)), [(60, -26), (300, -8), (1000, 0), (5000, -3), (15000, -14)]) * 0.45
    simpan("hujan_deras", x * ayun(n, 4.0, 1.6), 0.13)
    # di bawah atap rumah: ketukan tumpul di genteng dan papan, desis luar teredam dinding
    n = 19 * S
    x = bentuk(tetes(n, 1500, (0.002, 0.006), 2.4), [(50, -16), (120, -5), (300, 0), (700, -3), (1600, -11), (4000, -24), (15000, -46)]) * 0.62
    q = bentuk(derau(n), [(50, -20), (150, -7), (400, 0), (900, -5), (2500, -16), (6000, -30), (15000, -50)])
    simpan("hujan_teduh", (x + q / q.std() * 0.62) * ayun(n, 3.5, 1.0), 0.10)
    # di dalam mobil dan aula logam: ketukan pendek dan rapat di pelat tipis
    n = 21 * S
    x = bentuk(tetes(n, 1900, (0.0010, 0.0035), 2.0, 64), [(60, -18), (180, -4), (500, 0), (1400, -1), (3000, -5), (7000, -15), (15000, -30)]) * 0.80
    q = bentuk(derau(n), [(60, -16), (200, -5), (600, 0), (1800, -5), (5000, -14), (15000, -32)])
    simpan("hujan_logam", (x + q / q.std() * 0.42) * ayun(n, 3.0, 1.0), 0.10)
    # tetes di permukaan air: desis halus yang terang
    n = 13 * S
    x = bentuk(tetes(n, 7000, (0.0003, 0.0009)), [(200, -34), (1000, -14), (3000, -3), (8000, 0), (15000, -3)])
    simpan("hujan_air", x * ayun(n, 3.0, 1.0), 0.08)
    # sungai: arus lebar yang bergolak pelan, riak kecil sebagai derau, tidak ada gelembung bernada
    n = 20 * S
    x = bentuk(derau(n), [(50, -20), (150, -7), (400, 0), (900, -2), (2000, -7), (5000, -15), (15000, -30)])
    q = bentuk(derau(n), [(200, -30), (700, -8), (1500, 0), (3500, -3), (8000, -14), (15000, -26)])
    simpan("sungai", x / x.std() * ayun(n, 0.9, 2.5) + q / q.std() * 0.45 * ayun(n, 0.28, 5.0), 0.12)
    # air mancur: air jatuh ke kolam
    n = 15 * S
    x = bentuk(derau(n), [(60, -22), (200, -9), (600, -2), (1500, 0), (4000, -2), (9000, -8), (15000, -16)])
    simpan("air_mancur", x / x.std() * ayun(n, 0.5, 1.8) + bentuk(tetes(n, 2500, (0.0008, 0.003)), [(100, -20), (500, -5), (1500, 0), (6000, -3), (15000, -14)]) * 0.55, 0.12)


def periksa():
    from scipy.ndimage import median_filter
    print("%-14s %5s %6s %28s %22s %s" % ("gelung", "detik", "rms dB", "puncak sempit terkuat (dB, Hz)", "ulangan di dalam gelung", "gumpal"))
    for f in sorted(os.listdir(G)):
        if not f.endswith(".wav"):
            continue
        w = wave.open(os.path.join(G, f))
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1) / 32768
        s = w.getframerate()
        if len(x) < 2.9 * s:
            continue
        k = 4096
        L = [np.abs(np.fft.rfft(x[i:i + k] * np.hanning(k))) ** 2 for i in range(0, len(x) - k, k // 2)]
        P = 10 * np.log10(np.mean(L, 0) + 1e-14)
        b = P - median_filter(P, 61)
        m = np.fft.rfftfreq(k, 1 / s) > 40
        i = int(np.argmax(np.where(m, b, -99)))
        # butir bernada: berapa sering satu petak waktu pendek dikuasai satu frekuensi (bunyi gelembung)
        q = 512
        Z = np.array([np.abs(np.fft.rfft(x[i0:i0 + q] * np.hanning(q)))[4:] ** 2 for i0 in range(0, len(x) - q, q)])
        g = (Z.max(1) / (Z.sum(1) + 1e-14) > 0.35).mean()
        e = np.sqrt(np.convolve(x ** 2, np.ones(320) / 320, "same")[::160])
        e = e - e.mean()
        F = np.abs(np.fft.rfft(e, 2 * len(e))) ** 2
        ac = np.fft.irfft(F)[:len(e)] / max((e ** 2).sum(), 1e-12)
        a0 = int(0.25 * s / 160)
        j = a0 + int(np.argmax(ac[a0:len(e) * 3 // 4]))
        print("%-14s %5.1f %6.1f %18.1f @ %6.0f %14.2f @ %5.2f d %8.1f%%" % (f[:-4], len(x) / s, 20 * np.log10(x.std() + 1e-9), b[i], i * s / k, ac[j], j * 160 / s, g * 100))


if __name__ == "__main__":
    periksa() if sys.argv[1:] == ["periksa"] else buat()

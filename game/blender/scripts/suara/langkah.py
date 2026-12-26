"""Langkah kaki, dibuat dari gerak kaki yang sebenarnya: tumit menapak, telapak menggulir, ujung kaki mendorong. Pengganti total resep lama di suasana.py.
Tiap tapak = berat badan (derau rendah, tanpa nada) + sentuhan sol (kumpulan getaran pendek yang teredam berat) + gesekan + butiran kecil yang bergeser acak.
Tidak ada nada tetap dan tidak ada dua berkas yang sama. Keluaran: langkah_<permukaan>_<jalan|lari>_<0..9>.wav, 32 kHz mono, kerasnya disamakan (bobot A).
Jalankan: python3 -I game/blender/scripts/suara/langkah.py [folder keluaran]"""
import numpy as np, os, sys, wave
from scipy.signal import butter, sosfilt, fftconvolve
S = 32000; rn = np.random.default_rng(26)
G = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../godot/assets/suara'))
N = int(.62 * S); T = np.arange(N) / S; U = rn.uniform


def fil(x, jn, f, o=2): return sosfilt(butter(o, np.array(f) / (S / 2), jn, output='sos'), x)


def merah(n, k):                                             # derau 1/f^k
    f = np.fft.rfftfreq(n, 1 / S); a = np.zeros_like(f); a[1:] = f[1:] ** (-k / 2); a[f < 30] = 0
    y = np.fft.irfft(a * np.exp(2j * np.pi * rn.random(len(f))), n); return y / y.std()


def denyut(t0, naik, turun):                                 # selubung gaya: naik halus, luruh halus
    x = np.maximum(T - t0, 0); return (1 - np.exp(-x / naik)) ** 2 * np.exp(-x / turun)


def getar(f0, f1, d0, d1, n):                                # sekumpulan getaran teredam berat: warna benda tanpa nada
    m = int(.12 * S); t = np.arange(m) / S; h = np.zeros(m)
    for f in np.exp(U(np.log(f0), np.log(f1), n)): h += np.sin(2 * np.pi * f * t + U(0, 6.28)) * np.exp(-t / U(d0, d1)) * (f0 / f) ** .35 * U(.4, 1)
    return h / np.sqrt((h ** 2).sum())


def butir(kerap, env, f0, f1, lama0, lama1, sebar=1.0):      # butiran lepas, kerapatannya mengikuti gaya
    x = np.zeros(N); p = env / max(env.max(), 1e-9)
    for i in np.nonzero(rn.random(N) < kerap / S * p)[0]:
        m = int(U(lama0, lama1) * S); f = np.exp(U(np.log(f0), np.log(f1))); t = np.arange(m) / S
        y = np.sin(2 * np.pi * f * t + U(0, 6.28) + 1.5 * np.cumsum(rn.normal(size=m)) / np.sqrt(m) * 3) * np.exp(-t / (m / S * .3)) * (1 - np.exp(-t / .0003))
        j = min(N, i + m); x[i:j] += y[:j - i] * rn.lognormal(0, sebar) * p[i] ** .5
    return x


def tapak(nm, lari):
    g = U(.90, 1.10); t0 = .012; jt = U(.085, .115) if lari else U(.125, .165)     # jarak tumit ke ujung kaki
    tumit = denyut(t0, .0030 * g, .026) * U(.8, 1.1); ujung = denyut(t0 + jt * .8, .016, .040) * U(.30, .55) * (1.3 if lari else 1)
    gulir = denyut(t0 + .012, .030, jt * .55); gaya = tumit + ujung; x = np.zeros(N)
    if nm in ('keras', 'ubin'):
        k = nm == 'ubin'; hk = denyut(t0, .0012, .010) * U(.7, 1.1) + denyut(t0 + jt, .006, .020) * U(.15, .35)
        x += fil(merah(N, 1), 'lowpass', 230 * g) * gaya * .22
        x += fftconvolve(merah(N, .8) * hk, getar(*((420, 2600, .0025, .008) if k else (260, 1500, .002, .006)), 16))[:N] * (1.0 if k else .85) * .13
        x += fil(merah(N, 1), 'bandpass', [450, 2600]) * gulir * (.10 if k else .20) * (.6 + .4 * np.abs(fil(rn.normal(size=N), 'lowpass', 60) * 12))
        x += butir(60 if k else 240, gulir + .4 * ujung, 1300, 4800, .0010, .0035) * (.05 if k else .11)
    elif nm == 'kayu':
        hk = denyut(t0, .0020, .012) * U(.7, 1.1) + denyut(t0 + jt, .008, .022) * U(.25, .5)
        x += fil(merah(N, 1), 'lowpass', 230 * g) * gaya * .22
        x += fftconvolve(merah(N, 1) * hk, getar(150, 850, .007, .018, 18))[:N] * .15
        x += fftconvolve(merah(N, .8) * hk, getar(700, 2100, .002, .005, 10))[:N] * .05
        x += fil(merah(N, 1), 'bandpass', [400, 1900]) * gulir * .09
        if rn.random() < .25:                                # sesekali papan berderit lirih
            m = int(.10 * S); f = U(330, 520) * (1 + .05 * np.cumsum(rn.normal(size=m)) / np.sqrt(m)); y = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / S)) * np.hanning(m) * .035; i = int((t0 + jt * .5) * S); x[i:i + m] += fil(y, 'lowpass', 1500)
    elif nm == 'tanah':
        lunak = denyut(t0, .008, .040) + ujung
        x += fil(merah(N, 1), 'lowpass', 180 * g) * lunak * .30
        x += fil(merah(N, 1.2), 'bandpass', [180, 900]) * lunak * .42
        x += butir(420, gulir + .7 * ujung + .5 * tumit, 700, 3600, .0015, .0055, .9) * .15
        x += fil(merah(N, 1), 'bandpass', [700, 3000]) * gulir * .13
    elif nm == 'rumput':
        tekan = denyut(t0, .022, .060) * U(.8, 1.1); angkat = denyut(t0 + jt + .05, .030, .060) * U(.35, .7)
        x += fil(merah(N, 1), 'lowpass', 160 * g) * (denyut(t0, .012, .042) + .4 * ujung) * .26
        x += fil(merah(N, 1.3), 'bandpass', [160, 700]) * tekan * .22
        x += butir(1500, tekan + angkat, 900, 5200, .0015, .0060, .8) * .062
        x += fil(merah(N, .8), 'bandpass', [900, 4200]) * (tekan + angkat) * .12 * (.5 + .5 * np.abs(fil(rn.normal(size=N), 'lowpass', 45) * 14))
    elif nm == 'air':
        ciprat = denyut(t0, .016, .075) + denyut(t0 + jt + .06, .035, .085) * U(.4, .8)
        x += fil(merah(N, 1), 'lowpass', 230) * denyut(t0, .010, .05) * .45
        x += fil(merah(N, 1), 'bandpass', [350, 3200]) * ciprat * .50
        for _ in range(rn.integers(16, 30)):                 # gelembung: nada pendek yang naik, letak dan ukurannya acak
            m = int(U(.012, .045) * S); t = np.arange(m) / S; f = np.exp(U(np.log(380), np.log(1900))); i = int(U(t0 + .02, .42) * S)
            x[i:i + m] += (np.sin(2 * np.pi * (f * t + f * U(1, 5) * t * t)) * np.exp(-t / (m / S * .3)) * np.minimum(t / .002, 1))[:max(0, N - i)] * U(.02, .10)
    x = fil(x, 'lowpass', 5200 if nm != 'rumput' else 6500, 1); x = fil(x, 'highpass', 45)
    return x * np.interp(T, [0, .004, .50, .62], [0, 1, 1, 0])


def bobot_a(x):
    f = np.fft.rfftfreq(len(x), 1 / S); q = f ** 2; A = 12194 ** 2 * q ** 2 / ((q + 20.6 ** 2) * np.sqrt((q + 107.7 ** 2) * (q + 737.9 ** 2)) * (q + 12194 ** 2) + 1e-30) * 1.2589
    return np.fft.irfft(np.fft.rfft(x) * A, len(x))


def keras_a(x):                                              # RMS bobot A tertinggi dalam jendela 125 ms
    y = bobot_a(x) ** 2; m = int(.125 * S); return np.sqrt(np.convolve(y, np.ones(m) / m, 'same').max())


if __name__ == '__main__':
    for nm in ('keras', 'ubin', 'kayu', 'tanah', 'rumput', 'air'):
        for gaya in ('jalan', 'lari'):
            for i in range(10):
                x = tapak(nm, gaya == 'lari'); x *= .035 / keras_a(x); pk = np.abs(x).max()
                x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .35 * np.tanh((np.abs(x) - .6) / .35)), x)
                w = wave.open('%s/langkah_%s_%s_%d.wav' % (G, nm, gaya, i), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(S); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
            f = np.fft.rfftfreq(N, 1 / S); P = np.abs(np.fft.rfft(x)) ** 2; c = np.cumsum(P) / P.sum()
            e = np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, 'same')); print('%-7s %-5s puncak %.2f  tengah %4.0f Hz  90%% di bawah %5.0f Hz  terdengar %3.0f ms  naik %3.0f ms' % (nm, gaya, pk, f[c.searchsorted(.5)], f[c.searchsorted(.9)], 1000 * (e > e.max() * .1).sum() / S, 1000 * (e.argmax() - (e > e.max() * .1).argmax()) / S))

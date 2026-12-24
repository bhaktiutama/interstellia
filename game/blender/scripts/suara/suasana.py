"""Suara suasana, langkah kaki, bel, dan wahana, disintesis dari derau dan nada (tanpa rekaman). Resep dari versi web (copper5.md 2.9).
Keluaran: game/godot/assets/suara/*.wav 32 kHz mono (gelung menyambung) dan *.ogg tidak dipakai."""
import numpy as np, os, wave
from scipy.signal import butter, sosfilt, sosfiltfilt
S = 32000; rn = np.random.default_rng(9); G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../godot/assets/suara'))
def simpan(n, x, puncak=.8):
    x = x / max(np.abs(x).max(), 1e-9) * puncak; w = wave.open(f'{G}/{n}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(S); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
def fil(x, jn, f, o=2): return sosfilt(butter(o, np.array(f) / (S / 2), jn, output='sos'), x)
def putih(t): return rn.normal(size=int(t * S))
def warna(t, k):                                                        # derau 1/f^k menyambung (dibuat di ranah frekuensi)
    n = int(t * S); f = np.fft.rfftfreq(n, 1 / S); a = np.zeros_like(f); a[1:] = f[1:] ** (-k / 2); a[f < 25] = 0
    return np.fft.irfft(a * np.exp(2j * np.pi * rn.random(len(f))), n)
def pita(t, k, f0, f1, lembut=.25):                                       # derau berpita, menyambung
    n = int(t * S); f = np.fft.rfftfreq(n, 1 / S); a = np.zeros_like(f); m = f > 5; lf = np.log2(np.maximum(f, 5)); a[m] = f[m] ** (-k / 2) * np.exp(-.5 * np.maximum(0, np.maximum(np.log2(f0) - lf, lf - np.log2(f1)))[m] ** 2 / lembut ** 2); x = np.fft.irfft(a * np.exp(2j * np.pi * rn.random(len(f))), n); return x / x.std()
def ayun(t, periode, lo, hi):                                            # selubung lambat yang menyambung
    n = int(t * S); k = np.arange(1, int(t / periode) + 2); a = sum(np.cos(2 * np.pi * (j * np.arange(n) / n + rn.random())) / j ** .5 for j in k); a = (a - a.min()) / (a.max() - a.min()); return lo + (hi - lo) * a
def nada(f, t, turun, fase=0): x = np.arange(int(t * S)) / S; return np.sin(2 * np.pi * f * x + fase) * np.exp(-x / turun)
def ke(x, t0, y): i = int(t0 * S); j = min(len(x), i + len(y)); x[i:j] += y[:j - i]; return x
# gelung suasana
T = 16
simpan('angin', pita(T, 1, 180, 420, .5) * ayun(T, 3, .35, 1) + .35 * pita(T, .6, 700, 1500, .4) * ayun(T, 2, 0, 1) ** 2, .7)
daun = pita(T, 0, 2500, 7000, .5) * ayun(T, 1.1, .1, 1) ** 2; simpan('daun', daun + .3 * pita(T, 0, 900, 2200, .4) * ayun(T, .8, 0, 1), .5)
kota = pita(T, 2, 40, 230, .4) + .10 * pita(T, 1, 400, 900, .3) * ayun(T, 3, .3, 1)
for i in range(7):                                                      # mobil lewat di kejauhan
    t0 = rn.random() * T; n = int(5 * S); e = np.sin(np.linspace(0, np.pi, n)) ** 3; y = fil(putih(5), 'bandpass', [180, 620]) * e * rn.uniform(.5, 1.3); kota = np.roll(ke(np.roll(kota, -int(t0 * S)), 0, y), int(t0 * S))
simpan('kota', kota, .7)
x = np.arange(4 * S) / S; dg = .6 * np.sin(2 * np.pi * 50 * x) + .3 * np.sin(2 * np.pi * 100 * x + .4) + .12 * np.sin(2 * np.pi * 150 * x) + .06 * np.sin(2 * np.pi * 300 * x) * (1 + .3 * np.sin(2 * np.pi * .5 * x)); simpan('dengung', dg + .05 * pita(4, 1, 200, 900), .5)
hj = pita(12, .3, 1500, 6000, .8) + .5 * pita(12, 1, 200, 700, .5)
for i in range(1400): t0 = rn.random() * 11.9; ke(hj, t0, nada(rn.uniform(900, 4200), .03, rn.uniform(.003, .009)) * rn.uniform(.5, 2.6))
simpan('hujan', hj, .7); simpan('hujan_teduh', fil(np.tile(hj, 2), 'lowpass', 900)[len(hj):], .6)
rm = np.zeros(int(14 * S))                                              # keramaian: suku kata bergumam tanpa kata
for i in range(420):
    f0 = rn.choice([110, 125, 140, 190, 210, 230]) * rn.uniform(.92, 1.1); d = rn.uniform(.09, .26); n = int(d * S); tt = np.arange(n) / S; src = sum(np.sin(2 * np.pi * f0 * h * (1 + .03 * np.sin(2 * np.pi * 3 * tt)) * tt + rn.random() * 6) / h for h in range(1, 14)); F1, F2 = rn.uniform(300, 750), rn.uniform(900, 2200)
    y = (fil(src, 'bandpass', [F1 * .8, F1 * 1.25]) + .6 * fil(src, 'bandpass', [F2 * .88, F2 * 1.12])) * np.hanning(n); ke(rm, rn.random() * 13.7, y * rn.uniform(.3, 1))
simpan('ramai', fil(rm, 'lowpass', 2600) + .03 * rm.std() * pita(14, 1, 300, 1200), .6)
sg = pita(T, .8, 300, 2600, .7) * ayun(T, .7, .55, 1); 
for i in range(900): ke(sg, rn.random() * 15.8, nada(rn.uniform(350, 1500), .06, .015) * rn.uniform(.2, .9))
simpan('sungai', sg, .6)
jk = np.zeros(int(8 * S))                                                # jangkrik: rentetan empat denyut
for ek in range(9):
    f, v, t0, jeda = rn.uniform(4100, 4900), rn.uniform(.2, 1), rn.random() * .5, rn.uniform(.42, .78)
    while t0 < 7.75:
        for q in range(4): n = int(.022 * S); ke(jk, t0 + q * .045, np.sin(2 * np.pi * f * np.arange(n) / S) * np.hanning(n) * v)
        t0 += jeda * rn.uniform(.96, 1.05)
simpan('jangkrik', jk, .5); simpan('air_mancur', pita(8, .2, 1200, 7000, .8) + .7 * pita(8, .8, 250, 900, .5) * ayun(8, .5, .7, 1), .6)
# burung: 10 kicauan
for i in range(10):
    x = np.zeros(int(1.6 * S)); t0 = .02; d0 = rn.uniform(2600, 4800); gaya = i % 5
    for k in range(rn.integers(2, 6)):
        n = int(rn.uniform(.05, .16) * S); u = np.linspace(0, 1, n); f = d0 * {0: 1 + .45 * u, 1: 1.4 - .5 * u, 2: 1 + .3 * np.sin(u * np.pi), 3: 1 + .12 * np.sin(u * np.pi * 14), 4: 1 + .5 * (u - .5) ** 2}[gaya] * rn.uniform(.94, 1.06)
        ph = 2 * np.pi * np.cumsum(f) / S; ke(x, t0, (np.sin(ph) + .18 * np.sin(2 * ph)) * np.hanning(n) ** .7 * rn.uniform(.6, 1)); t0 += n / S + rn.uniform(.03, .13)
    simpan('burung_%d' % i, x, .5)
w = np.zeros(int(1.2 * S)); [ke(w, t0, fil(putih(.09), 'bandpass', [300, 1800]) * np.hanning(int(.09 * S)) * a) for t0, a in zip(np.arange(0, 1.0, .085), np.linspace(1, .15, 12))]; simpan('kepak', w, .6)
# langkah kaki: [tumit Hz, vol, berat Hz, vol, gulir Hz, vol, lama, butir Hz, vol, jumlah]
LK = {'keras': [1700, .07, 240, .05, 1100, .03, .08, 0, 0, 0], 'rumput': [0, 0, 200, .035, 700, .03, .16, 3200, .012, 6], 'tanah': [900, .03, 220, .045, 900, .035, .12, 2200, .016, 8], 'kayu': [800, .06, 320, .07, 900, .025, .08, 0, 0, 0], 'ubin': [2400, .065, 260, .04, 1500, .025, .06, 0, 0, 0], 'air': [500, .03, 180, .05, 900, .07, .30, 2600, .03, 14]}
for nm, (a, va, b, vb, c, vc, lm, d, vd, nd) in LK.items():
    for i in range(4):
        x = np.zeros(int(.5 * S)); e = lambda t, tau: np.exp(-np.arange(int(t * S)) / S / tau); m = rn.uniform(.9, 1.1)
        if a: y = fil(putih(.05), 'bandpass', [a * m * .55, min(a * m * 1.6, 15000)]); ke(x, .004, y / y.std() * e(.05, .010)[:len(y)] * va)
        y = fil(putih(.12), 'lowpass', b * m); ke(x, .004, y / y.std() * e(.12, .024)[:len(y)] * vb); y = fil(putih(lm), 'bandpass', [c * .5, c * 1.8]); ke(x, .05, y / y.std() * np.hanning(len(y)) * vc)
        for k in range(nd): y = fil(putih(.02), 'bandpass', [d * .7, min(d * 1.5, 15000)]); ke(x, rn.uniform(.02, .02 + lm), y / y.std() * e(.02, .004)[:len(y)] * vd * rn.uniform(.5, 1.5))
        simpan('langkah_%s_%d' % (nm, i), x, .7)
# bel dan penanda
ding = lambda f, t, tu: nada(f, t, tu) + .45 * nada(f * 2.76, t, tu * .5) + .2 * nada(f * 5.4, t, tu * .25)
x = np.zeros(int(1.6 * S)); ke(x, 0, ding(1320, 1.3, .32)); ke(x, .28, ding(1320, 1.3, .32)); simpan('bel_trem', x, .7); simpan('bel_palang', ding(1850, .55, .13), .6)
simpan('sinyal_jalan', nada(2900, .06, .02), .5); simpan('sinyal_tunggu', nada(1700, .07, .022), .5); x = np.zeros(int(1.4 * S)); ke(x, 0, ding(784, 1.2, .3)); ke(x, .22, ding(1047, 1.1, .3)); simpan('pintu_kereta', x, .5)
x = fil(putih(.7), 'bandpass', [180, 900]) * np.interp(np.linspace(0, 1, int(.7 * S)), [0, .1, .7, 1], [0, 1, .5, 0]); ke(x, .55, fil(putih(.1), 'lowpass', 300) * 3 * np.exp(-np.arange(int(.1 * S)) / S / .02)); simpan('pintu_geser', x, .5)
# rana kamera, bola, cipratan
x = np.zeros(int(.22 * S)); [ke(x, t0, fil(putih(.02), 'bandpass', [f, f * 2.2]) * np.exp(-np.arange(int(.02 * S)) / S / .0035) * a) for t0, f, a in ((.002, 2200, 1), (.012, 900, .8), (.05, 3000, .5), (.085, 1500, .9))]; simpan('rana', x, .6)
x = np.zeros(int(.25 * S)); ke(x, 0, fil(putih(.05), 'bandpass', [250, 1400]) * np.exp(-np.arange(int(.05 * S)) / S / .009)); ke(x, 0, .5 * nada(185, .12, .02)); simpan('bola', x, .7)
x = fil(putih(.9), 'bandpass', [350, 3800]) * np.exp(-np.arange(int(.9 * S)) / S / .16); [ke(x, rn.uniform(.05, .6), nada(rn.uniform(400, 1400), .07, .018) * .5) for _ in range(26)]; simpan('ceblung', x, .7)
# wahana: mesin, RCS, kabin, penjepit, desis
t = 6; x = np.arange(t * S) / S; saw = lambda f: 2 * ((f * x) % 1) - 1; simpan('mesin_wahana', pita(t, 2, 40, 260, .5) + .35 * fil(np.tile(saw(38), 2), 'lowpass', 240)[t * S:] + .2 * (2 * np.abs(saw(57 + 1 / 3)) - 1) + .12 * pita(t, 1, 700, 2400, .6), .8)
simpan('rcs', pita(3, -.2, 2600, 9000, .5), .5); simpan('kabin', pita(8, 1.2, 120, 700, .5) + .15 * np.sin(2 * np.pi * 120 * np.arange(8 * S) / S), .4)
def jepit(): 
    y = np.zeros(int(1.5 * S)); n = int(.25 * S); f = np.geomspace(90, 38, n); ke(y, 0, np.sin(2 * np.pi * np.cumsum(f) / S) * np.exp(-np.arange(n) / S / .1) * 1.4)
    for f, a in ((430, .35), (1127, .22), (2310, .12)): ke(y, 0, a * nada(f, 1.2, .28))
    return ke(y, 0, .5 * fil(putih(.12), 'lowpass', 1400) * np.exp(-np.arange(int(.12 * S)) / S / .02))
y = np.zeros(int(3 * S)); ke(y, 0, jepit()); n = int(1.3 * S); ke(y, .12, .28 * fil(putih(1.3), 'highpass', 1800) * np.interp(np.linspace(0, 1, n), [0, .06, .5, 1], [0, 1, .5, 0])); simpan('lepas', y, .8); y = np.zeros(int(2 * S)); ke(y, 0, jepit()); ke(y, .22, .8 * jepit()); simpan('sandar', y, .8)
# diesel mesin ladang: 6 silinder 1.700 rpm (85 letupan per detik), kipas, dan turbin
t = 4; x = np.arange(t * S) / S; lt = np.zeros(t * S)
for i in range(85 * t):
    n = int(.03 * S); y = np.sin(2 * np.pi * rn.uniform(68, 76) * np.arange(n) / S) * np.exp(-np.arange(n) / S / .008) * (1 + .22 * ((i % 6) == 0) + rn.normal() * .07); j = int(i * S / 85); lt[j:j + n] += y[:max(0, min(n, t * S - j))]
simpan('mesin_ladang', lt + .10 * pita(t, 1, 250, 1100, .5) * (1 + .5 * np.sin(2 * np.pi * 85 * x)) + .05 * np.sin(2 * np.pi * 510 * x) + .03 * np.sin(2 * np.pi * 1870 * x) + .05 * pita(t, 0, 1800, 5000, .5), .7)

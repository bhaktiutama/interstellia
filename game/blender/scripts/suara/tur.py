"""Dua bunyi lemparan bola 80 m/s di tur (resep versi web: tourBatSound dan tourGlassSound), disintesis tanpa rekaman: pukul_kayu dan kaca_pecah."""
import numpy as np, os, wave
from scipy.signal import butter, sosfilt
S = 32000; rn = np.random.default_rng(12); G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../godot/assets/suara'))
def simpan(n, x, puncak=.85):
    x = x / np.abs(x).max() * puncak; w = wave.open(f'{G}/{n}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(S); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
def derau(x, t0, jn, f, a, turun):                                      # letupan derau bersaring, turun eksponensial
    n = int((turun + .05) * S); t = np.arange(n) / S; y = sosfilt(butter(2, np.array(f) / (S / 2), jn, output='sos'), rn.normal(size=n)) * np.minimum(t / .002, 1) * np.exp(-t / (turun / 6.8)) * a; i = int(t0 * S); j = min(len(x), i + n); x[i:j] += y[:j - i]
def ragam(x, t0, f, a, turun):
    n = int(turun * 1.4 * S); t = np.arange(n) / S; i = int(t0 * S); j = min(len(x), i + n); x[i:j] += (np.sin(2 * np.pi * f * t) * a * np.exp(-t / (turun / 6.6)))[:j - i]
x = np.zeros(int(.8 * S))
for t0, k in ((.004, 1), (.214, .12), (.33, .05)):                       # pukulan, lalu gema dari tribun dan gedung
    derau(x, t0, 'highpass', 1400, .45 * k, .05)
    for f, a, d in ((185, .22, .09), (540, .20, .10), (1270, .12, .06), (2380, .07, .035)):
        ragam(x, t0, f * rn.uniform(.97, 1.03), a * k * 1.6, d)
simpan('pukul_kayu', x)
x = np.zeros(int(2.6 * S)); derau(x, .004, 'lowpass', 900, .9, .09); derau(x, .004, 'bandpass', (2200, 9000), .8, .22)
for i in range(120):                                                    # derai pecahan: dentingan tak harmonis, makin jarang
    t0 = .02 + min(rn.exponential(.32), 2.0); f = rn.uniform(2100, 9800); a = .16 * np.exp(-t0 * 1.5) * rn.uniform(.3, 1)
    for m in (1, 1.52, 2.31):
        if f * m < 14500:
            ragam(x, t0, f * m, a / m, rn.uniform(.05, .22))
derau(x, .05, 'highpass', 5200, .22, 1.3); simpan('kaca_pecah', x)

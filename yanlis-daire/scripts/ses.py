"""Bölümün bütün sesini sentezler (kayıt/telif yok). Zamanları src/zaman.ts'ten okur."""
import re, wave, pathlib
import numpy as np
K = pathlib.Path(__file__).parent.parent
z = (K / "src/zaman.ts").read_text(encoding="utf-8")
T = {a: float(b) for a, b in re.findall(r"^\s+(\w+): ([\d.]+),", z, re.M)}
SURE = float(re.search(r"SURE = ([\d.]+)", z)[1])
SR = 44100; N = int(SR * SURE); rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def suz(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (np.maximum(lo, 1) / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(F * g, len(x))
gur = lambda s, lo, hi: (lambda y: y / np.abs(y).max())(suz(rng.standard_normal(int(s * SR)), lo, hi))
zmn = lambda s: np.arange(int(s * SR)) / SR
def koy(x, t, g=1.0, pan=0.0):
    i = int(t * SR); x = x[: max(0, N - i)]
    L[i:i + len(x)] += x * g * np.sqrt((1 - pan) / 2) * 1.4; R[i:i + len(x)] += x * g * np.sqrt((1 + pan) / 2) * 1.4
def rampa(x, a, b):
    n = len(x); e = np.ones(n); na, nb = int(a * SR), int(b * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nb: e[-nb:] *= np.linspace(1, 0, nb)
    return x * e
def cin(f, s, sonum): t = zmn(s); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * sonum * (1 + i)) / (i + 1) for i, k in enumerate((1, 1.58, 2.41, 3.3)))
def vur(f, s, sonum): t = zmn(s); return np.sin(2 * np.pi * (f * t + f * 0.04 * (1 - np.exp(-t * 40)))) * np.exp(-t * sonum)

# Oda uğultusu, gerilim zemini
t = zmn(T["karanlik"]); u = np.sin(2*np.pi*49*t) + .6*np.sin(2*np.pi*51.3*t) + .35*np.sin(2*np.pi*98.5*t)
koy(rampa(u * (0.35 + 0.65 * np.clip((t - 14) / 14, 0, 1) ** 2), 1, .02), 0, .10)
koy(rampa(gur(T["karanlik"], 60, 500), .5, .02), 0, .045)
# Anahtar
for i in range(7): koy(cin(rng.uniform(2600, 5200), .25, 26), .35 + i * .085 + rng.uniform(0, .03), .05, .25)
for i in range(5): koy(gur(.018, 1500, 7000) * np.exp(-zmn(.018) * 180), T["anahtarGir"] + .1 + i * .035, .25, .2)
for d, g in ((.0, .3), (.4, .6)): koy(gur(.06, 300, 5000) * np.exp(-zmn(.06) * 90), T["anahtarCevir"] + d, g, .2); koy(vur(150, .15, 35), T["anahtarCevir"] + d, g * .8, .2)
# Gıcırtılar
def gicirti(s, f0, f1):
    t = zmn(s); f = np.interp(t, [0, s*.4, s], [f0, f1, f0*.8]) * (1 + .05*np.sin(2*np.pi*5.3*t)); faz = np.cumsum(f) / SR
    pat = (faz * 0.5 % 1) ** 8 + .4 * (faz % 1); return rampa(suz(pat - pat.mean(), 350, 3500), .15, .3)
koy(gicirti(1.4, 95, 170), T["kapiAc"], .5, -.1)
koy(gicirti(1.2, 60, 105), T["kapiAral"], .9, -.15)
# Adımlar: kamera sallanmasıyla aynı ritim (pi/5.6 sn)
for a, b in ((4.3, 6.6), (8.8, 9.7), (12.6, 14.8), (21.4, 25.2)):
    p = np.pi / 5.6; k = np.ceil(a / p)
    while k * p < b:
        g = .5 if b < 20 else .28; koy(vur(78, .16, 32), k * p, g); koy(gur(.07, 200, 1800) * np.exp(-zmn(.07) * 60), k * p, g * .3); k += 1
# Çaydanlık: fokurtu + ince ıslık, ocağa bakınca yükselir
s = T["banyo"] - T["kapiAc"]; t = zmn(s) + T["kapiAc"]; e = np.interp(t, [2.9, 5, 9, 10.2, 12.3, 13.6, 21.2], [0, .25, .4, 1, 1, .35, .1])
koy(gur(s, 900, 6000) * e, T["kapiAc"], .08, -.5)
b = np.zeros(len(t))
for i in rng.integers(0, len(b) - 3000, int(s * 16)): q = zmn(.05); b[i:i+len(q)] += np.sin(2*np.pi*(rng.uniform(220, 520)*q + 1800*q*q)) * np.exp(-q * 70) * rng.uniform(.3, 1)
koy(b * e, T["kapiAc"], .13, -.5)
# Fotoğraf: çerçeve sesi ve alçak darbe
koy(gur(.12, 400, 4000) * np.exp(-zmn(.12) * 40), T["fotoAl"] + .3, .22, .2)
koy(vur(44, 2.4, 1.7), 17.9, .85); koy(rampa(gur(1.4, 200, 1400), 1.35, .02), 16.5, .11)
koy(vur(110, .2, 25), T["fotoBirak"], .5, .3)
# Su: kapı arkasından boğuk, birden kesilir
s = T["suDur"] - T["suBasla"]; koy(rampa(gur(s, 250, 1700), .5, .05), T["suBasla"], .30, -.15); koy(rampa(gur(s, 1700, 5000), .5, .05), T["suBasla"], .05, -.15)
for d in (.35, .85, 1.5): q = zmn(.09); koy(np.sin(2*np.pi*(900*q + 3500*q*q)) * np.exp(-q*50), T["suDur"] + d, .16, -.15)
# Kalp
x = 23.5; ar = .95
while x < T["karanlik"] - .1: koy(vur(52, .22, 18), x, .75); koy(vur(46, .2, 20), x + .2, .5); x += ar; ar = max(.5, ar * .91)
# Kol ve son
koy(gur(.3, 700, 3500) * np.interp(zmn(.3), [0, .1, .3], [.2, 1, .1]), T["kolDon"] + .1, .13, -.1); koy(gur(.05, 400, 5000) * np.exp(-zmn(.05) * 90), T["kolDon"] + .65, .55, -.1)
koy(rampa(gur(1.1, 300, 3000), 1.08, .01) ** 1, T["karanlik"] - 1.1, .16)
koy(vur(38, 2.6, 1.6), T["karanlik"] + .02, 1.1); koy(gur(.5, 80, 900) * np.exp(-zmn(.5) * 9), T["karanlik"] + .02, .5)

# Küçük oda yankısı
n = int(.5 * SR)
def oda(x): h = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 11); h /= np.sqrt((h**2).sum()); F = np.fft.rfft(x, 2**21); return np.fft.irfft(F * np.fft.rfft(h, 2**21))[:N]
L, R = L + .22 * oda(L), R + .22 * oda(R)
m = np.stack([L, R], 1); m = np.tanh(m * 2.6); m *= .89 / np.abs(m).max(); m[-2000:] *= np.linspace(1, 0, 2000)[:, None]
(K / "public").mkdir(exist_ok=True)
with wave.open(str(K / "public/ses.wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype("<i2").tobytes())
print("tepe", np.abs(m).max().round(2), "rms dB", (20*np.log10(np.sqrt((m**2).mean()))).round(1))

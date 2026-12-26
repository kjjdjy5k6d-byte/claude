"""8 saniyelik planın sesi: yağmur, çaydanlık, kâğıt hışırtısı, arkadaki kapı. plan_ses.py <çıktı.wav>"""
import numpy as np, wave, sys
SR = 44100; S = 8.0; N = int(SR*S); g = np.random.default_rng(3); t = np.arange(N)/SR
def suz(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(F/(1+(lo/np.maximum(f, 1))**4)/(1+(f/hi)**4), len(x))
def gur(s, lo, hi): y = suz(g.standard_normal(int(s*SR)), lo, hi); return y/np.abs(y).max()
L, R = np.zeros(N), np.zeros(N)
def koy(x, a, k=1, pan=0.): i = int(a*SR); x = x[:N-i]; L[i:i+len(x)] += x*k*(1-pan); R[i:i+len(x)] += x*k*(1+pan)
z = lambda s: np.arange(int(s*SR))/SR
L += gur(S, 300, 5000)*.16; R += gur(S, 300, 5000)*.16; koy(gur(S, 60, 400)*.12, 0)       # yağmur
for a in g.uniform(0, S-.1, 150): q = z(.03); koy(np.sin(2*np.pi*g.uniform(1200, 4200)*q)*np.exp(-q*220), a, g.uniform(.01, .07), g.uniform(-.8, .8))
ug = (np.sin(2*np.pi*49*t)+.6*np.sin(2*np.pi*51.4*t)+.3*np.sin(2*np.pi*98*t))*np.interp(t, [0, 3, 6, 8], [.05, .09, .22, .34]); koy(ug, 0)
for a, s, k in ((1.1, .35, .12), (1.7, .25, .09), (5.2, .4, .10)): koy(gur(s, 1500, 8000)*np.hanning(int(s*SR))*(1+.6*np.sin(2*np.pi*23*z(s))), a, k, .2)   # kumaş, kâğıt
def vur(f, s, d): q = z(s); return np.sin(2*np.pi*f*q)*np.exp(-q*d)
koy(vur(46, 1.8, 2.2), 2.7, .5)
for a in (5.75, 5.92): koy(gur(.05, 2000, 9000)*np.exp(-z(.05)*70), a, .22, -.4)                      # lamba cızırtısı
q = z(1.1); f = np.interp(q, [0, .5, 1.1], [62, 118, 84])*(1+.05*np.sin(2*np.pi*5*q)); p = np.cumsum(f)/SR; x = (p*.5 % 1)**8+.4*(p % 1); koy(suz(x-x.mean(), 300, 2600)*np.hanning(len(q)), 5.55, .55, -.1)   # arkadaki kapı
for i, a in enumerate((6.35, 6.95)): koy(vur(70, .2, 28), a, .5+.2*i); koy(gur(.08, 200, 1500)*np.exp(-z(.08)*50), a, .14)     # iki adım
q = z(.75); koy(gur(.75, 500, 3500)*np.sin(np.pi*q/.75)**2, 7.1, .16, .55)                            # kulağının dibinde nefes
n = int(.7*SR); 
def oda(x): h = g.standard_normal(n)*np.exp(-np.arange(n)/SR*8); h /= np.sqrt((h**2).sum()); return np.fft.irfft(np.fft.rfft(x, 2**19)*np.fft.rfft(h, 2**19))[:N]
m = np.stack([L+.18*oda(L), R+.18*oda(R)], 1); m = np.tanh(m*1.8); m *= .89/np.abs(m).max(); m[:4000] *= np.linspace(0, 1, 4000)[:, None]; m[-1500:] *= np.linspace(1, 0, 1500)[:, None]
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype("<i2").tobytes())
a = m.mean(1); print([round(20*np.log10(np.sqrt((a[int(i*SR):int((i+1)*SR)]**2).mean()))) for i in range(8)])

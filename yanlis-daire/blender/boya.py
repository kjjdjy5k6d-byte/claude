"""Render karelerini anime görünümüne çevirir: ışıma, renk, yağlıboya yumuşatma. boya.py <giriş.hdr> <çıktı.png> [foto]"""

import cv2, numpy as np, sys
def isle(a, foto=False):
    h, w = a.shape[:2]; s = w/1080
    a = np.clip(a[..., :3], 0, 40); par = np.maximum(a-.75, 0); par = par/(1+par*.25)
    isima = sum(cv2.GaussianBlur(par, (0, 0), max(1, r*s))*g for r, g in ((8, .35), (30, .30), (110, .30)))
    sis = cv2.GaussianBlur(a, (0, 0), max(1, 45*s)); a = a + isima + np.minimum(sis, 1.5)*.05
    a = a*(1.0 if not foto else 1.25); a = (a*(2.51*a+.03))/(a*(2.43*a+.59)+.14); a = np.clip(a, 0, 1)**(1/2.2)
    l = a@np.array([.114, .587, .299], np.float32); l = l[..., None]
    golge = np.array([.30, .16, .10], np.float32); isikr = np.array([.80, .95, 1.06], np.float32)
    a = a + golge*.22*(1-l)**3; a = a*(1-l*.35) + a*isikr*l*.35; a = l + (a-l)*1.08
    a = np.clip(a, 0, 1).astype(np.float32)
    y = kuwahara(a, max(2, round(3.2*s))); a = y*.8 + a*.2
    a = np.clip(a + (a-cv2.GaussianBlur(a, (0, 0), 1.6*s+.4))*.45, 0, 1)
    yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx/w-.5)*.9, yy/h-.5); a = a*(1-.45*np.clip((r-.32)/.4, 0, 1)**1.5)[..., None]
    return (np.clip(a, 0, 1)*255+.5).astype(np.uint8)
def kuwahara(a, r):
    g = a@np.array([.114, .587, .299], np.float32); top = 0; ag = 0; k = r+1
    for i in range(8):  # yumuşak ağırlıklı, 8 dilim: titremeyi azaltır
        t = i*np.pi/4; m = np.float32([[1, 0, np.cos(t)*r*.9], [0, 1, np.sin(t)*r*.9]]); sz = (a.shape[1], a.shape[0])
        o = cv2.GaussianBlur(a, (0, 0), r*.5); v = cv2.GaussianBlur(g*g, (0, 0), r*.5)-cv2.GaussianBlur(g, (0, 0), r*.5)**2
        o = cv2.warpAffine(o, m, sz, borderMode=cv2.BORDER_REPLICATE); v = cv2.warpAffine(v, m, sz, borderMode=cv2.BORDER_REPLICATE)
        w = 1/(1+np.maximum(v, 0)*2.5e4)**2; top = top+o*w[..., None]; ag = ag+w
    return top/ag[..., None]
if __name__ == "__main__":
    f = sys.argv[1:]; foto = f[-1] == "foto"; f = f[:-1] if foto else f
    for i in range(0, len(f), 2): cv2.imwrite(f[i+1], isle(cv2.imread(f[i], cv2.IMREAD_UNCHANGED), foto))

"""Kareleri boyar, 12 -> 24 kareye çıkarır, 1080x1920 kaydeder. birlestir.py <hdr klasörü> <png klasörü>"""
import cv2, glob, os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from boya import isle
G, C = sys.argv[1:3]
def boya(p):
    if os.path.exists(f"{C}/b_{os.path.basename(p)[:4]}.png"): return
    cv2.setNumThreads(1); a = cv2.imread(p, -1); a = cv2.resize(a, (1080, 1920), interpolation=cv2.INTER_CUBIC); cv2.imwrite(f"{C}/b_{os.path.basename(p)[:4]}.png", isle(np.maximum(a, 0)))
def ara(i):
    cv2.setNumThreads(1); a, b = (cv2.imread(f"{C}/b_{k:04d}.png") for k in (i, i+2)); cv2.imwrite(f"{C}/k{i:04d}.png", a)
    tek = cv2.imread(f"{C}/b_{i+1:04d}.png")  # hızlı bölümlerde ara kare gerçekten render edildi
    if tek is not None: cv2.imwrite(f"{C}/k{i+1:04d}.png", tek)
    if b is None or tek is not None: return
    ga, gb = (cv2.cvtColor(cv2.resize(x, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for x in (a, b)); d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    y, x = np.mgrid[0:1920, 0:1080].astype(np.float32)
    def it(im, u, v): f = cv2.resize(cv2.GaussianBlur(d.calc(u, v, None), (0, 0), 2), (1080, 1920))*2; return cv2.remap(im, x-f[..., 0]*.5, y-f[..., 1]*.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    cv2.imwrite(f"{C}/k{i+1:04d}.png", (it(a, ga, gb)*.5+it(b, gb, ga)*.5+.5).astype(np.uint8))
if __name__ == "__main__":
    os.makedirs(C, exist_ok=True); f = sorted(glob.glob(G+"/*.hdr"))
    with ProcessPoolExecutor(4) as e: list(e.map(boya, f)); list(e.map(ara, [int(os.path.basename(p)[:4]) for p in f if int(os.path.basename(p)[:4]) % 2 == 0]))

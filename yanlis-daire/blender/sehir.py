"""Camın dışındaki gece şehri: tek büyük doku."""

import numpy as np, cv2, sys
rng = np.random.default_rng(11); W, H = 2400, 2400
y = np.linspace(0, 1, H)[:, None, None]
def renk(h): return np.array([int(h[i:i+2], 16) for i in (4, 2, 0)], np.float32) / 255
img = (renk("050b1f") * (1 - y) + renk("1c3a66") * y) * np.ones((H, W, 1), np.float32)
n = np.zeros((H, W), np.float32)
for k in range(2, 8): n += cv2.resize(rng.random((2**k, 2**k * 1), np.float32), (W, H), interpolation=cv2.INTER_CUBIC) / 1.8**k
n = (n - n.min()) / (n.max() - n.min()); b = np.clip((n - .45) * 2.4, 0, 1)[..., None]
img = img * (1 - b * .6) + renk("33446e") * b * .6 * (0.35 + y)
for kat, (taban, tepe, c) in enumerate([(1300, 700, "142744"), (1500, 800, "0d1a33"), (1800, 900, "060d1e")]):
    x = -40
    while x < W:
        w = int(rng.integers(110, 260)); h = int(taban - rng.random() * tepe * .6); cv2.rectangle(img, (x, h), (x + w, H), renk(c).tolist(), -1)
        if rng.random() < .3: cv2.line(img, (x + w//2, h), (x + w//2, h - 90), renk(c).tolist(), 5); cv2.circle(img, (x + w//2, h - 90), 7, (.2, .2, 3.5), -1)
        a = 13 + kat * 4; dolu = rng.random() ** 1.6 * .42 + .04
        for yy in range(h + 24, H, int(a * 1.7)):
            for xx in range(x + 14, x + w - a, int(a * 1.35)):
                if rng.random() < dolu:
                    r = renk(["ffc26b", "ffdf9f", "ff9d4d", "a8d8ff", "ffd07a"][rng.integers(5)]) * rng.uniform(.4, 3.2); cv2.rectangle(img, (xx, yy), (xx + a//2 + 3, yy + a - 4), r.tolist(), -1)
        x += w + int(rng.integers(-10, 26))
for _ in range(16):  # tabelalar, sokak ışıkları
    x, yy = rng.integers(0, W), rng.integers(1500, 2250); r = renk(["ff4f7a", "42e0d8", "ffb03a", "7a6bff", "ff6a3a"][rng.integers(5)]) * 4
    cv2.rectangle(img, (int(x), int(yy)), (int(x + rng.integers(20, 60)), int(yy + rng.integers(40, 130))), r.tolist(), -1)
parla = cv2.GaussianBlur(img, (0, 0), 40); img = img + parla * .22
cv2.imwrite(sys.argv[1], img.astype(np.float32))

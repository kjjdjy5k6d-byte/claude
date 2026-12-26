"""Yansımayı camdaki gibi yumuşatır: çift görüntü, eriyen kenarlar."""
import cv2, numpy as np, sys
a = cv2.imread(sys.argv[1], -1); h, w = a.shape[:2]; a = cv2.GaussianBlur(a, (0, 0), 3) + .35*np.roll(cv2.GaussianBlur(a, (0, 0), 5), 11, 1)
y, x = np.mgrid[0:h, 0:w]; a = a*(np.clip((h*.97-y)/(h*.45), 0, 1)**.8*np.clip((y/h-.09)/.16, 0, 1)*np.clip((np.minimum(x, w-x)/w-.17)/.16, 0, 1))[..., None]
cv2.imwrite(sys.argv[2], a.astype(np.float32))

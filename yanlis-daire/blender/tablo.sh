#!/bin/bash
# tablo.sh <python> <kare...>: deneme karelerini boyayıp yan yana koyar
O=../out/blender; PY=$1; shift; a=(); for k in "$@"; do a+=($O/${DEN:-deneme}/$k.hdr $O/${DEN:-deneme}/$k.png); done; $PY boya.py "${a[@]}"
$PY - ${DEN:-deneme} "$@" <<'P'
import cv2,numpy as np,sys
O='../out/blender/';f=[O+'foto_islenmis.png',O+'y.png']+[O+f'{sys.argv[1]}/{k}.png' for k in sys.argv[2:]]
cv2.imwrite(O+'t.jpg',np.hstack([cv2.resize(i,(int(i.shape[1]*960/i.shape[0]),960)) for i in map(cv2.imread,f)]))
P

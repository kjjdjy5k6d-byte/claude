#!/bin/bash
# Kontrol için kareler ve temas tablosu: scripts/kare.sh <saniye> ...
mkdir -p out/kare
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c 'npx remotion still out/bundle Bolum1 out/kare/{}.jpeg --image-format=jpeg --frame=$(python3 -c "print(int({}*30))") --scale=0.5 --gl=angle >out/kare/{}.log 2>&1 || tail -5 out/kare/{}.log'
python3 - "$@" <<'P'
import sys
from PIL import Image
f=sys.argv[1:];k=min(6,len(f));o=Image.new('RGB',(k*360,-(-len(f)//k)*640))
for i,p in enumerate(f):o.paste(Image.open(f'out/kare/{p}.jpeg').resize((360,640)),(i%k*360,i//k*640))
o.save('out/tablo.jpg',quality=88)
P

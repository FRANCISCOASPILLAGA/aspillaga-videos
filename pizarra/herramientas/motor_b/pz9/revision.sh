#!/bin/bash
# Material para el tribunal: hojas de contacto cada 3 s y cuadros clave a resolución completa
V=$1; O=/tmp/claude-0/trib; mkdir -p $O/c $O/k; rm -f $O/c/*.jpg $O/k/*.jpg
for i in $(seq 0 29); do t=$(python3 -c "print(f'{$i*3+0.2:.1f}')"); ffmpeg -v error -y -ss $t -i $V -frames:v 1 -q:v 3 $O/c/$(printf 't%05.1f' $t).jpg; done
python3 - << 'PY'
import glob
from PIL import Image,ImageDraw,ImageFont
fs=sorted(glob.glob('/tmp/claude-0/trib/c/*.jpg'));f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
for part,chunk in enumerate([fs[:15],fs[15:]]):
    w,h=300,533;cols=5;rows=3;S=Image.new('RGB',(cols*w,rows*(h+28)),'#222');d=ImageDraw.Draw(S)
    for i,p in enumerate(chunk):
        x=(i%cols)*w;y=(i//cols)*(h+28);S.paste(Image.open(p).resize((w,h)),(x,y+28));d.text((x+6,y+2),p.split('/')[-1][1:-4]+' s',fill='#ff0',font=f)
    S.save(f'/tmp/claude-0/trib/hoja_{part+1}.jpg',quality=85)
PY
for t in 0.2 3.3 52.2 53.7 59.8 64.6 71.0 77.8 88.9; do ffmpeg -v error -y -ss $t -i $V -frames:v 1 -q:v 2 $O/k/clave_$t.jpg; done
ls $O

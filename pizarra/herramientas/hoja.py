"""Une cuadros de vista previa en una hoja de contacto: python3 hoja.py <carpeta_prev> <salida> [columnas]"""
import sys, glob
from PIL import Image, ImageDraw
fs = sorted(glob.glob(sys.argv[1] + '/p_*.jpg'))
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
ims = [Image.open(f) for f in fs]
w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols
s = Image.new('RGB', (w * cols, h * rows), 'black')
for i, im in enumerate(ims):
    x, y = (i % cols) * w, (i // cols) * h
    s.paste(im, (x, y)); ImageDraw.Draw(s).text((x + 8, y + 8), fs[i].split('/')[-1], fill='white')
s.save(sys.argv[2], quality=82)
print(s.size)

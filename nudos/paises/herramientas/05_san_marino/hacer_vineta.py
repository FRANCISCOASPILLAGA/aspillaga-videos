"""Historieta de 4 viñetas con cuadros limpios del propio video (San Marino) + versión 3:4 para TikTok."""
import sys, os
from PIL import Image, ImageDraw
AQ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQ); sys.path.insert(0, '/home/claude/comun')
import render_molde7 as R
import vineta_reel as V

def vineta_lima():
    """Viñeta 4: San Juan de Lurigancho y San Marino a la misma escala, con rótulos grandes en la mitad que no tapa la placa."""
    im = R.fondo_rejilla().crop((0, 0, 1080, 1107)).convert('RGBA')
    sj = R.silueta('sjl', 11.0, (246, 160, 40)); sm = R.silueta('sm', 11.0, (94, 178, 236))
    im.alpha_composite(sj, (int(250 - sj.width / 2), int(170 - sj.height / 2)))
    for k in range(2):
        im.alpha_composite(sm, (int(690 + k * 190 - sm.width / 2), int(150 - sm.height / 2)))
    d = ImageDraw.Draw(im)
    def txt(x, y, t, size, col):
        d.text((x, y), t, font=R.font('mont', size, 'ExtraBold'), fill=col, anchor='mm', stroke_width=5, stroke_fill=(8, 10, 20))
    txt(250, 322, 'San Juan de', 44, (255, 220, 150))
    txt(250, 368, 'Lurigancho', 44, (255, 220, 150))
    txt(250, 420, '131,25 km²', 52, (255, 255, 255))
    txt(785, 296, 'San Marino × 2', 46, (190, 230, 255))
    txt(785, 352, '61 + 61 = 122 km²', 44, (255, 255, 255))
    txt(540, 24, 'A LA MISMA ESCALA · INEI · ONU', 30, (200, 214, 240))
    return im.convert('RGB')

ts = [16.4, 22.95, 35.6]
cuadros = [R.cuadro_limpio(t) for t in ts] + [vineta_lima()]
pies = ['Un cantero se refugia', 'Le dice no a Napoleón', 'Refugio en la guerra', 'Cabe 2 veces en SJL']
recortes = [(190, 650, 830, 1290), (150, 600, 950, 1360), (150, 800, 1010, 1330), (0, 0, 1080, 1107)]
salida = sys.argv[1] if len(sys.argv) > 1 else f'{AQ}/vineta_05_san_marino.jpg'
print(V.hacer(cuadros, pies, 'Un país encerrado dentro de otro', salida, recortes))

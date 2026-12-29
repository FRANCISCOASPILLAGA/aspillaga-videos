# -*- coding: utf-8 -*-
"""Imagen 1080x1350 (y 3:4 1080x1440): Jugada 04 «La presión tras pérdida» en la pizarra 2D.
Cancha bajo la LLUVIA. Fucsia (ataca hacia ARRIBA) pierde el balón; el azul marino lo recupera y quiere salir hacia ABAJO
(hacia el arco del fucsia): regla de dirección del 29-dic-2026."""
import random
from PIL import Image, ImageDraw, ImageFilter
from pz2d import *
from pz2d import _trazo

S = 2
W, H = 1080 * S, 1350 * S
FUC, FUC_B = '#FF2E88', '#FFFFFF'      # fucsia: atacaba hacia arriba y perdió el balón
AZU, AZU_B = '#1F3FA8', '#FFFFFF'      # azul marino: defendía el arco de arriba y recuperó
AMA = (255, 212, 0, 255)
BLANCO = (255, 255, 255, 240)
CEL = (120, 200, 255, 200)


def lluvia(im, caja, n=900, seed=7):
    x1, y1, x2, y2 = caja
    capa = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, 'RGBA')
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(x1, x2)
        y = rnd.uniform(y1, y2)
        L = rnd.uniform(18, 46) * S
        a = rnd.randint(28, 70)
        d.line([(x, y), (x - L * 0.28, y + L)], fill=(220, 235, 255, a), width=max(1, int(1.2 * S)))
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle(caja, radius=26 * S, fill=255)
    capa.putalpha(Image.composite(capa.getchannel('A'), Image.new('L', im.size, 0), m))
    im.alpha_composite(capa)


def charcos(im, c, lista):
    d = ImageDraw.Draw(im, 'RGBA')
    for (mx, my, rw, rh) in lista:
        x, y = c.p(mx, my)
        d.ellipse([x - rw * c.ppm, y - rh * c.ppm, x + rw * c.ppm, y + rh * c.ppm], fill=(160, 190, 210, 38))


def pieza():
    im = grad_v(W, H, '#0B1620', '#16283A')
    d = ImageDraw.Draw(im, 'RGBA')
    pildora(im, W / 2, 92 * S, 'GUARDA ESTA PIZARRA · JUGADA 04', F(POP_B, 34 * S), (16, 28, 70, 255),
            (255, 255, 255, 255), pad_x=46 * S, pad_y=14 * S)
    texto_contorno(im, (W / 2, 150 * S), 'EL ERROR QUE CUESTA GOLES:', F(ANTON, 82 * S), (255, 255, 255, 255), stroke=7 * S)
    texto_contorno(im, (W / 2, 248 * S), 'PERDERLA Y QUEDARTE MIRANDO', F(ANTON, 82 * S), AMA, stroke=7 * S)
    d.text((W / 2, 360 * S), 'La presión tras pérdida, en 3 pasos · tú eres el fucsia', font=F(POP_M, 34 * S),
           fill=(225, 236, 245, 255), anchor='mt')

    # cancha (x 5..63 m, y -2.6..36.0 m)
    ppm = 16.0 * S
    bx1, by1 = 76 * S, 428 * S
    bx2, by2 = bx1 + 58 * ppm, by1 + 38.6 * ppm
    x0, y0 = bx1 - 5 * ppm, by1 + 2.6 * ppm
    c = Cancha(x0, y0, ppm, largo=36.2)
    capa = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c.dibujar(capa, 'lluvia')
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([bx1, by1, bx2, by2], radius=26 * S, fill=255)
    fondo = Image.new('RGBA', (W, H), hexc('#1A5233'))
    fondo.alpha_composite(capa)
    im.paste(fondo, (0, 0), m)
    charcos(im, c, [(10, 17, 3.0, 1.0), (58.5, 33.2, 3.2, 1.0), (57, 9, 2.4, 0.8)])
    d = ImageDraw.Draw(im, 'RGBA')

    ball = (41.4, 19.9)
    # salida que quiere el azul (hacia ABAJO = arco del fucsia)
    sal = bezier(c.p(42.2, 21.4), c.p(44.5, 26.5), c.p(45.2, 31.4))
    flecha(im, sal, CEL, 6 * S, discontinua=True, sombra=False)
    # 1) presión inmediata del más cercano (8 fucsia)
    a1 = bezier(c.p(37.6, 26.0), c.p(38.6, 23.2), c.p(40.2, 21.6))
    # 2) tapan los pases cortos (10 al 4 azul; 7 al 2 azul)
    a2 = bezier(c.p(26.6, 22.2), c.p(29.0, 19.2), c.p(33.2, 17.4))
    a3 = bezier(c.p(55.6, 24.2), c.p(53.2, 20.6), c.p(49.4, 18.0))
    # 3) cuida la espalda (5 fucsia se pega al 9 azul, del lado de su arco)
    flecha(im, a2, BLANCO, 7 * S, discontinua=True)
    flecha(im, a3, BLANCO, 7 * S, discontinua=True)
    flecha(im, a1, AMA, 9 * S)
    # 3) vigilar: línea de puntos sin punta (del 5 fucsia al 9 azul)
    va, vb = c.p(31.9, 33.0), c.p(34.6, 32.0)
    for k in range(6):
        t = k / 5.0
        xx, yy = va[0] + (vb[0] - va[0]) * t, va[1] + (vb[1] - va[1]) * t
        ImageDraw.Draw(im, 'RGBA').ellipse([xx - 4 * S, yy - 4 * S, xx + 4 * S, yy + 4 * S], fill=(255, 235, 120, 240))
    # pases cortos que se cierran (líneas tachadas)
    for (px_, py_) in ((29.0, 14.0), (53.2, 15.0)):
        pa, pb = c.p(*ball), c.p(px_, py_)
        _trazo(d, [pa, pb], (120, 200, 255, 70), 3 * S, True)

    R = 1.6
    jugador(im, c, 34.0, 2.4, '#B6F23A', '#10220A', 1, num_col='#10220A', r_m=R)
    jugador(im, c, 18.0, 9.0, AZU, AZU_B, 3, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 46.5, 7.4, AZU, AZU_B, 5, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 29.0, 14.0, AZU, AZU_B, 4, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 53.2, 15.0, AZU, AZU_B, 2, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 36.2, 31.2, AZU, AZU_B, 9, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 41.0, 18.6, AZU, AZU_B, 6, num_col='#FFFFFF', r_m=R, halo='#78C8FF')
    jugador(im, c, 31.5, 7.2, FUC, FUC_B, 9, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 20.5, 14.8, FUC, FUC_B, 11, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 26.0, 23.0, FUC, FUC_B, 10, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 56.2, 25.2, FUC, FUC_B, 7, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 37.2, 27.0, FUC, FUC_B, 8, num_col='#FFFFFF', r_m=R, halo='#FFD400')
    jugador(im, c, 30.6, 33.6, FUC, FUC_B, 5, num_col='#FFFFFF', r_m=R)
    balon(im, c, ball[0], ball[1], escala=1.15)

    lluvia(im, [bx1, by1, bx2, by2])
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle([bx1, by1, bx2, by2], radius=26 * S, outline=(255, 46, 136, 210), width=3 * S)

    fl = F(POP_B, 24 * S)
    negro = (17, 17, 17, 255)
    # cronómetro junto al balón
    xs, ys = c.p(47.2, 21.4)
    rr = 34 * S
    d.ellipse([xs - rr - 4 * S, ys - rr - 4 * S, xs + rr + 4 * S, ys + rr + 4 * S], fill=(0, 0, 0, 170))
    d.ellipse([xs - rr, ys - rr, xs + rr, ys + rr], fill=(255, 255, 255, 250), outline=AMA, width=5 * S)
    d.arc([xs - rr + 8 * S, ys - rr + 8 * S, xs + rr - 8 * S, ys + rr - 8 * S], start=-90, end=0, fill=(255, 46, 136, 255), width=8 * S)
    d.rectangle([xs - 6 * S, ys - rr - 12 * S, xs + 6 * S, ys - rr - 2 * S], fill=AMA)
    d.text((xs, ys + 2 * S), '5 s', font=F(ANTON, 30 * S), fill=(17, 17, 17, 255), anchor='mm')

    xa, ya = c.p(32.2, 26.4)
    circulo_num(im, xa, ya, 1, 22 * S)
    pildora(im, xa - 28 * S, ya, 'PRESIONA YA', fl, negro, AMA, pad_x=13 * S, pad_y=7 * S, ancla='r')
    xb, yb = c.p(22.4, 23.0)
    circulo_num(im, xb, yb, 2, 22 * S)
    pildora(im, xb - 28 * S, yb, 'TAPA EL PASE', fl, negro, (255, 255, 255, 245), pad_x=13 * S, pad_y=7 * S, ancla='r')
    xb2, yb2 = c.p(57.6, 20.4)
    circulo_num(im, xb2, yb2, 2, 22 * S)
    xc, yc = c.p(26.2, 30.0)
    circulo_num(im, xc, yc, 3, 22 * S)
    pildora(im, xc - 28 * S, yc, 'CUIDA LA ESPALDA', fl, negro, AMA, pad_x=13 * S, pad_y=7 * S, ancla='r')
    xq, yq = c.p(46.6, 28.8)
    pildora(im, xq + 8 * S, yq, 'EL AZUL QUIERE SALIR', F(POP_B, 19 * S), (8, 20, 40, 255), (150, 215, 255, 235),
            pad_x=10 * S, pad_y=6 * S, ancla='l')
    xr, yr = c.p(41.0, 15.2)
    pildora(im, xr, yr, 'RECUPERÓ', F(POP_B, 19 * S), (255, 255, 255, 255), (31, 63, 168, 245),
            pad_x=10 * S, pad_y=5 * S, borde=(255, 255, 255, 200))

    # leyenda (arriba a la izquierda, en dos filas, fuera del arco)
    lx, ly = bx1 + 16 * S, by1 + 30 * S
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle([lx, ly - 21 * S, lx + 366 * S, ly + 21 * S + 42 * S], radius=20 * S, fill=(0, 0, 0, 175))
    d.line([(lx + 16 * S, ly), (lx + 60 * S, ly)], fill=AMA, width=6 * S)
    d.text((lx + 68 * S, ly), 'presión', font=F(POP_SB, 21 * S), fill=(255, 255, 255, 255), anchor='lm')
    _trazo(d, [(lx + 168 * S, ly), (lx + 212 * S, ly)], (255, 255, 255, 255), 6 * S, True)
    d.text((lx + 220 * S, ly), 'tapar pase', font=F(POP_SB, 21 * S), fill=(255, 255, 255, 255), anchor='lm')
    ly2 = ly + 40 * S
    for k in range(4):
        d.ellipse([lx + 22 * S + k * 12 * S - 3 * S, ly2 - 3 * S, lx + 22 * S + k * 12 * S + 3 * S, ly2 + 3 * S], fill=(255, 235, 120, 255))
    d.text((lx + 68 * S, ly2), 'vigilar', font=F(POP_SB, 21 * S), fill=(255, 255, 255, 255), anchor='lm')

    # caja de claves
    k1, k2 = 1062 * S, 1238 * S
    d.rounded_rectangle([40 * S, k1, W - 40 * S, k2], radius=26 * S, fill=(6, 10, 18, 240), outline=hexc(FUC), width=4 * S)
    claves = [('1', 'El más cercano presiona YA, de frente al que la recuperó.'),
              ('2', 'Los dos de al lado tapan sus pases cortos.'),
              ('3', 'Atrás, el 5 vigila al 9 rival y el pase largo.'),
              ('!', '¿No la recuperas en 5 segundos? Todos atrás.')]
    for i, (n, t) in enumerate(claves):
        yy = k1 + 30 * S + i * 39 * S
        circulo_num(im, 86 * S, yy, n, 17 * S, bg='#FFD400' if n != '!' else '#FF2E88',
                    fg='#111111' if n != '!' else '#FFFFFF')
        d.text((118 * S, yy), t, font=F(POP_SB, 27 * S), fill=(255, 255, 255, 255), anchor='lm')
    d.text((W / 2, 1250 * S), 'LA PIZARRA DEL HINCHA', font=F(ANTON, 44 * S), fill=AMA, anchor='mt')
    d.text((W / 2, 1326 * S), 'Ilustración: pizarra táctica · el fucsia ataca hacia arriba; el azul recuperó y sale hacia abajo',
           font=F(POP_M, 17 * S), fill=(170, 190, 205, 255), anchor='mb')
    return im


if __name__ == '__main__':
    import os
    os.makedirs('/home/claude/sim3d/img', exist_ok=True)
    im = pieza()
    out = im.resize((1080, 1350), Image.LANCZOS).convert('RGB')
    out.save('/home/claude/sim3d/img/pz_presion.jpg', quality=93)
    big = Image.new('RGB', (1080, 1440), (11, 22, 32))
    big.paste(out, (0, 45))
    big.save('/home/claude/sim3d/img/pz_presion_tiktok.jpg', quality=93)
    print('ok')

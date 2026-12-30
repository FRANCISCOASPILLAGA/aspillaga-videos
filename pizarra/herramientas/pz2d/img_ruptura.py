# -*- coding: utf-8 -*-
"""Imagen 1080x1350 (+3:4): Jugada 05 «El desmarque de ruptura». Cancha de día, con sol.
Limón ataca hacia ARRIBA (arco de arriba); violeta defiende ese arco (regla de dirección)."""
from PIL import Image, ImageDraw, ImageFilter
from pz2d import *
from pz2d import _trazo

S = 2
W, H = 1080 * S, 1350 * S
LIM, VIO = '#D7F23A', '#6B3FA0'
AMA = (255, 212, 0, 255)
BLANCO = (255, 255, 255, 240)
CEL = (120, 200, 255, 230)


def pieza():
    im = grad_v(W, H, '#10241A', '#1D3B2A')
    d = ImageDraw.Draw(im, 'RGBA')
    pildora(im, W / 2, 92 * S, 'GUARDA ESTA PIZARRA · JUGADA 05', F(POP_B, 34 * S), (20, 30, 10, 255), (215, 242, 58, 255),
            pad_x=46 * S, pad_y=14 * S)
    texto_contorno(im, (W / 2, 150 * S), 'EL TRUCO DEL 9 PARA', F(ANTON, 82 * S), (255, 255, 255, 255), stroke=7 * S)
    texto_contorno(im, (W / 2, 248 * S), 'GANARLE LA ESPALDA AL DEFENSA', F(ANTON, 78 * S), AMA, stroke=7 * S)
    d.text((W / 2, 360 * S), 'El desmarque de ruptura, en 3 pasos · tú eres el limón', font=F(POP_M, 34 * S),
           fill=(230, 240, 230, 255), anchor='mt')
    ppm = 16.0 * S
    bx1, by1 = 76 * S, 428 * S
    bx2, by2 = bx1 + 58 * ppm, by1 + 38.6 * ppm
    x0, y0 = bx1 - 5 * ppm, by1 + 2.6 * ppm
    c = Cancha(x0, y0, ppm, largo=36.2)
    capa = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c.dibujar(capa, 'dia')
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([bx1, by1, bx2, by2], radius=26 * S, fill=255)
    fondo = Image.new('RGBA', (W, H), hexc('#2E8B3E'))
    fondo.alpha_composite(capa)
    im.paste(fondo, (0, 0), m)
    d = ImageDraw.Draw(im, 'RGBA')
    # línea de la defensa (penúltimo defensor) en y = 18
    a, b = c.p(6, 18.0), c.p(62, 18.0)
    _trazo(d, [a, b], (255, 235, 120, 200), 4 * S, True)
    ball = (30.5, 31.0)
    # 1) amague hacia el balón
    flecha(im, bezier(c.p(39.0, 20.6), c.p(38.4, 22.4), c.p(37.6, 23.6)), BLANCO, 6 * S, discontinua=True)
    # 2) ruptura en diagonal a la espalda
    flecha(im, bezier(c.p(37.4, 23.0), c.p(37.0, 15.0), c.p(32.0, 9.0)), AMA, 9 * S)
    # 3) pase al espacio
    flecha(im, bezier(c.p(31.0, 29.6), c.p(30.0, 18.0), c.p(31.4, 10.2)), CEL, 6 * S, discontinua=True)
    # destino del pase (zona)
    zx, zy = c.p(31.6, 9.4)
    rr = 2.4 * ppm
    zl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(zl).ellipse([zx - rr, zy - rr, zx + rr, zy + rr], fill=(255, 212, 0, 55), outline=(255, 212, 0, 220), width=3 * S)
    im.alpha_composite(zl)
    R = 1.6
    jugador(im, c, 34.0, 1.8, '#C9CED6', '#222222', 1, num_col='#222222', r_m=R)
    for (x, y, n) in [(17.0, 17.6, 3), (28.0, 18.0, 4), (41.0, 18.4, 2), (52.0, 17.4, 5), (34.0, 25.0, 6), (45.0, 28.5, 15)]:
        jugador(im, c, x, y, VIO, '#FFFFFF', n, num_col='#FFFFFF', r_m=R)
    for (x, y, n) in [(58.0, 27.5, 7), (10.0, 30.0, 11), (19.0, 34.2, 10)]:
        jugador(im, c, x, y, LIM, '#1A2A05', n, num_col='#1A2A05', r_m=R)
    jugador(im, c, 29.4, 33.4, LIM, '#1A2A05', 8, num_col='#1A2A05', r_m=R)
    jugador(im, c, 39.0, 20.6, LIM, '#1A2A05', 9, num_col='#1A2A05', r_m=R, halo='#FFD400')
    balon(im, c, ball[0], ball[1], escala=1.15)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle([bx1, by1, bx2, by2], radius=26 * S, outline=(215, 242, 58, 210), width=3 * S)
    fl = F(POP_B, 24 * S)
    negro = (17, 17, 17, 255)
    xa, ya = c.p(44.2, 22.6)
    circulo_num(im, xa, ya, 1, 22 * S)
    pildora(im, xa + 28 * S, ya, 'AMAGA', fl, negro, (255, 255, 255, 245), pad_x=13 * S, pad_y=7 * S, ancla='l')
    xb, yb = c.p(41.6, 11.0)
    circulo_num(im, xb, yb, 2, 22 * S)
    pildora(im, xb + 28 * S, yb, 'ARRANCA A SU ESPALDA', fl, negro, AMA, pad_x=13 * S, pad_y=7 * S, ancla='l')
    xc, yc = c.p(24.6, 24.2)
    circulo_num(im, xc, yc, 3, 22 * S)
    pildora(im, xc - 28 * S, yc, 'PASE AL ESPACIO', fl, negro, CEL, pad_x=13 * S, pad_y=7 * S, ancla='r')
    xl, yl = c.p(6.5, 19.8)
    pildora(im, xl, yl, 'línea de la defensa', F(POP_B, 19 * S), negro, (255, 235, 120, 235), pad_x=10 * S, pad_y=5 * S, ancla='l')
    # leyenda
    lx, ly = bx1 + 16 * S, by1 + 34 * S
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle([lx, ly - 21 * S, lx + 370 * S, ly + 21 * S], radius=20 * S, fill=(0, 0, 0, 175))
    d.line([(lx + 16 * S, ly), (lx + 60 * S, ly)], fill=AMA, width=6 * S)
    d.text((lx + 68 * S, ly), 'carrera', font=F(POP_SB, 21 * S), fill=(255, 255, 255, 255), anchor='lm')
    _trazo(d, [(lx + 168 * S, ly), (lx + 212 * S, ly)], CEL, 6 * S, True)
    d.text((lx + 220 * S, ly), 'pase', font=F(POP_SB, 21 * S), fill=(255, 255, 255, 255), anchor='lm')
    k1, k2 = 1062 * S, 1238 * S
    d.rounded_rectangle([40 * S, k1, W - 40 * S, k2], radius=26 * S, fill=(6, 14, 8, 240), outline=hexc(LIM), width=4 * S)
    claves = [('1', 'Amaga: acércate 2 pasos al balón y tu marca te sigue.'),
              ('2', 'Arranca en diagonal a su espalda cuando el 8 alza la vista.'),
              ('3', 'Pide el pase al espacio, no al pie.'),
              ('!', 'Arranca desde atrás de la línea: si sales adelantado, es offside.')]
    for i, (n, t) in enumerate(claves):
        yy = k1 + 30 * S + i * 39 * S
        circulo_num(im, 86 * S, yy, n, 17 * S, bg='#FFD400' if n != '!' else '#6B3FA0', fg='#111111' if n != '!' else '#FFFFFF')
        d.text((118 * S, yy), t, font=F(POP_SB, 26 * S), fill=(255, 255, 255, 255), anchor='lm')
    d.text((W / 2, 1250 * S), 'LA PIZARRA DEL HINCHA', font=F(ANTON, 44 * S), fill=AMA, anchor='mt')
    d.text((W / 2, 1326 * S), 'Ilustración: pizarra táctica · el limón ataca hacia arriba; el violeta defiende ese arco',
           font=F(POP_M, 17 * S), fill=(180, 200, 185, 255), anchor='mb')
    return im


if __name__ == '__main__':
    import os
    os.makedirs('/home/claude/sim3d/img', exist_ok=True)
    out = pieza().resize((1080, 1350), Image.LANCZOS).convert('RGB')
    out.save('/home/claude/sim3d/img/pz_ruptura.jpg', quality=93)
    big = Image.new('RGB', (1080, 1440), (16, 36, 26))
    big.paste(out, (0, 45))
    big.save('/home/claude/sim3d/img/pz_ruptura_tiktok.jpg', quality=93)
    print('ok')

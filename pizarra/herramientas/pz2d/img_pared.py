# -*- coding: utf-8 -*-
"""Imagen 1080x1350 (y 3:4 1080x1440): «La pared» en la pizarra 2D, cancha de noche, celeste vs. granate."""
import sys
from PIL import Image, ImageDraw, ImageFilter
from pz2d import *
from pz2d import _trazo

S = 2
W, H = 1080 * S, 1350 * S
CEL, CEL_B = '#3EC5FF', '#062033'      # celeste ataca hacia ARRIBA
GRA, GRA_B = '#8E1B3A', '#FFFFFF'      # granate defiende el arco de arriba
AMA = (255, 212, 0, 255)


def pieza():
    im = grad_v(W, H, '#04161C', '#0A2B2E')
    d = ImageDraw.Draw(im, 'RGBA')
    # píldora superior
    pildora(im, W / 2, 92 * S, 'GUARDA ESTA PIZARRA · JUGADA 03', F(POP_B, 34 * S), (6, 26, 30, 255),
            hexc('#2EE6D6'), pad_x=46 * S, pad_y=14 * S)
    # título
    texto_contorno(im, (W / 2, 150 * S), '¿SABÍAS QUE CON 2 TOQUES', F(ANTON, 84 * S), (255, 255, 255, 255), stroke=7 * S)
    texto_contorno(im, (W / 2, 250 * S), 'TU MARCA SE QUEDA ATRÁS?', F(ANTON, 84 * S), AMA, stroke=7 * S)
    d.text((W / 2, 362 * S), 'La pared (o «uno-dos»), explicada en 3 pasos', font=F(POP_M, 33 * S),
           fill=(225, 240, 240, 255), anchor='mt')
    # cancha (zoom: x 6..62 m, y -2.6..32 m)
    ppm = 16.8 * S
    bx1, by1 = 70 * S, 430 * S
    bx2, by2 = bx1 + 56 * ppm, by1 + 34.6 * ppm
    x0, y0 = bx1 - 6 * ppm, by1 + 2.6 * ppm
    c = Cancha(x0, y0, ppm, largo=32.5)
    capa = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c.dibujar(capa, 'noche')
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([bx1, by1, bx2, by2], radius=26 * S, fill=255)
    fondo = Image.new('RGBA', (W, H), hexc('#0C3D1E'))
    fondo.alpha_composite(capa)
    im.paste(fondo, (0, 0), m)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle([bx1, by1, bx2, by2], radius=26 * S, outline=(46, 230, 214, 200), width=3 * S)

    p8, p4, p9 = (27.0, 28.4), (28.6, 23.4), (40.5, 19.5)
    hueco = (30.3, 12.6)
    a1 = bezier(c.p(28.3, 27.4), c.p(34.0, 25.6), c.p(38.6, 20.6))
    a2 = bezier(c.p(25.8, 27.6), c.p(19.0, 20.5), c.p(29.0, 13.8))
    a3 = bezier(c.p(39.2, 18.2), c.p(35.5, 14.2), c.p(31.4, 12.9))
    a4 = bezier(c.p(30.6, 11.4), c.p(31.4, 6.0), c.p(32.0, 0.5))
    flecha(im, a2, (255, 255, 255, 240), 7 * S, discontinua=True)
    flecha(im, a1, AMA, 8 * S)
    flecha(im, a3, AMA, 8 * S)
    flecha(im, a4, (255, 120, 40, 235), 7 * S)
    R = 1.6
    jugador(im, c, 36.6, 2.0, '#5B2A86', '#FFFFFF', 1, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 22.8, 9.4, GRA, GRA_B, 2, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 45.0, 16.6, GRA, GRA_B, 6, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 12.5, 9.8, GRA, GRA_B, 3, num_col='#FFFFFF', r_m=R)
    jugador(im, c, 55.0, 11.5, GRA, GRA_B, 5, num_col='#FFFFFF', r_m=R)
    jugador(im, c, p4[0], p4[1], GRA, GRA_B, 4, num_col='#FFFFFF', r_m=R, halo='#FF5A5A')
    jugador(im, c, 9.6, 17.0, CEL, CEL_B, 11, num_col='#062033', r_m=R)
    jugador(im, c, 56.0, 21.5, CEL, CEL_B, 7, num_col='#062033', r_m=R)
    jugador(im, c, p9[0], p9[1], CEL, CEL_B, 9, num_col='#062033', r_m=R)
    jugador(im, c, p8[0], p8[1], CEL, CEL_B, 8, num_col='#062033', r_m=R, halo='#FFD400')
    balon(im, c, 28.4, 27.1, escala=1.15)
    x, y = c.p(*hueco)
    r = 0.7 * ppm
    d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, 220), width=3 * S)

    fl = F(POP_B, 25 * S)
    negro = (17, 17, 17, 255)
    xa, ya = c.p(35.6, 26.8)
    circulo_num(im, xa, ya, 1, 23 * S)
    pildora(im, xa + 30 * S, ya, 'PASA', fl, negro, AMA, pad_x=14 * S, pad_y=7 * S, ancla='l')
    xb, yb = c.p(18.0, 22.6)
    circulo_num(im, xb, yb, 2, 23 * S)
    pildora(im, xb - 30 * S, yb, 'ARRANCA', fl, negro, (255, 255, 255, 245), pad_x=14 * S, pad_y=7 * S, ancla='r')
    xc, yc = c.p(37.0, 12.4)
    circulo_num(im, xc, yc, 3, 23 * S)
    pildora(im, xc + 30 * S, yc, 'DEVUELVE', fl, negro, AMA, pad_x=14 * S, pad_y=7 * S, ancla='l')
    x4, y4 = c.p(29.2, 19.9)
    d = ImageDraw.Draw(im, 'RGBA')
    f4 = F(POP_B, 19 * S)
    d.rounded_rectangle([x4 - 62 * S, y4 - 27 * S, x4 + 62 * S, y4 + 27 * S], radius=12 * S,
                        fill=(142, 27, 58, 240), outline=(255, 255, 255, 210), width=2 * S)
    d.text((x4, y4 - 12 * S), 'SE QUEDA', font=f4, fill=(255, 255, 255, 255), anchor='mm')
    d.text((x4, y4 + 12 * S), 'MIRANDO', font=f4, fill=(255, 255, 255, 255), anchor='mm')
    xg, yg = c.p(29.4, 5.8)
    pildora(im, xg, yg, '¡SOLO ANTE EL ARQUERO!', F(POP_B, 21 * S), (255, 255, 255, 255),
            (255, 110, 30, 240), pad_x=12 * S, pad_y=6 * S, ancla='r')
    # leyenda (abajo a la derecha)
    lx, ly = bx2 - 452 * S, by2 - 34 * S
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle([lx, ly - 22 * S, lx + 436 * S, ly + 22 * S], radius=20 * S, fill=(0, 0, 0, 170))
    d.line([(lx + 18 * S, ly), (lx + 70 * S, ly)], fill=AMA, width=6 * S)
    d.text((lx + 80 * S, ly), 'pase', font=F(POP_SB, 22 * S), fill=(255, 255, 255, 255), anchor='lm')
    _trazo(d, [(lx + 160 * S, ly), (lx + 214 * S, ly)], (255, 255, 255, 255), 6 * S, True)
    d.text((lx + 222 * S, ly), 'carrera', font=F(POP_SB, 22 * S), fill=(255, 255, 255, 255), anchor='lm')
    d.line([(lx + 326 * S, ly), (lx + 364 * S, ly)], fill=(255, 120, 40, 255), width=6 * S)
    d.text((lx + 372 * S, ly), 'tiro', font=F(POP_SB, 22 * S), fill=(255, 255, 255, 255), anchor='lm')

    # caja de claves
    by1, by2 = 1030 * S, 1236 * S
    d.rounded_rectangle([40 * S, by1, W - 40 * S, by2], radius=26 * S, fill=(5, 10, 14, 240), outline=AMA, width=4 * S)
    claves = [('1', 'Pase firme y al pie: si el 9 controla, el hueco se cierra.'),
              ('2', 'Arranca en el mismo instante en que sueltas el balón.'),
              ('3', 'El 9 la devuelve de primera, al espacio y no a tus pies.')]
    for i, (n, t) in enumerate(claves):
        yy = by1 + 40 * S + i * 63 * S
        circulo_num(im, 88 * S, yy, n, 21 * S)
        d.text((124 * S, yy), t, font=F(POP_SB, 29 * S), fill=(255, 255, 255, 255), anchor='lm')
    # marca
    d.text((W / 2, 1250 * S), 'LA PIZARRA DEL HINCHA', font=F(ANTON, 50 * S), fill=AMA, anchor='mt')
    d.text((W / 2, 1336 * S), 'Ilustración: pizarra táctica · el celeste ataca hacia arriba', font=F(POP_M, 20 * S),
           fill=(170, 190, 190, 255), anchor='mb')
    return im


if __name__ == '__main__':
    im = pieza()
    out = im.resize((1080, 1350), Image.LANCZOS).convert('RGB')
    out.save('/home/claude/sim3d/img/pz_pared.jpg', quality=93)
    # 3:4 para TikTok: 1080x1440 con bandas del mismo fondo
    big = Image.new('RGB', (1080, 1440), (4, 18, 24))
    big.paste(out, (0, 45))
    big.save('/home/claude/sim3d/img/pz_pared_tiktok.jpg', quality=93)
    print('ok')

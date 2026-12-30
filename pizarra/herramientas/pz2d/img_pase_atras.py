# -*- coding: utf-8 -*-
"""Imagen 1080x1350 (+3:4): Jugada 06 «El pase atrás (el pase de la muerte)».
Estilo nuevo: pizarra de tiza con imanes (pizarra magnética del DT).
El MORADO ataca hacia ARRIBA (arco de arriba); el BLANCO defiende ese arco (regla de dirección)."""
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from pz2d import F, hexc, grad_v, bezier, punta, pildora, texto_contorno, circulo_num, ANTON, POP_B, POP_M, POP_SB
from pz2d import _trazo

S = 2
W, H = 1080 * S, 1350 * S
MOR, MOR_B = '#8B5CF6', '#F4EFFF'
BLA, BLA_B = '#F1ECE2', '#2B2B2B'
ARQ = '#38BDF8'
AMA = (255, 224, 102, 255)      # tiza amarilla (carreras y conducción)
TIZA = (245, 245, 238, 255)     # tiza blanca (pase)
ROSA = (255, 128, 191, 255)     # tiza rosada (remate)
COMIC = '/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf'
random.seed(6)
np.random.seed(6)


class Pz:
    def __init__(self, x0, y0, ppm):
        self.x0, self.y0, self.ppm = x0, y0, ppm

    def p(self, mx, my):
        return (self.x0 + mx * self.ppm, self.y0 + my * self.ppm)


def tiza(capa, fuerza=0.62):
    """Textura de tiza: multiplica el alfa de la capa por un ruido granulado."""
    a = np.asarray(capa.split()[3]).astype(np.float32)
    ruido = np.random.uniform(fuerza, 1.0, a.shape).astype(np.float32)
    huecos = (np.random.uniform(0, 1, a.shape) < 0.06).astype(np.float32) * 0.55
    m = np.clip(ruido - huecos, 0, 1)
    m_img = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    m = np.asarray(m_img).astype(np.float32) / 255.0
    capa.putalpha(Image.fromarray(np.clip(a * m, 0, 255).astype(np.uint8)))
    return capa


def linea_tiza(d, pts, col, ancho, temblor=0.9):
    q = []
    for (x, y) in pts:
        q.append((x + random.uniform(-temblor, temblor) * S, y + random.uniform(-temblor, temblor) * S))
    d.line(q, fill=col, width=int(ancho), joint='curve')


def segmentar(a, b, n=24):
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def pizarra_fondo(w, h):
    base = grad_v(w, h, '#26392F', '#1B2B23')
    # manchas de borrador (más claras, muy suaves)
    man = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    dm = ImageDraw.Draw(man)
    for _ in range(26):
        cx, cy = random.uniform(0, w), random.uniform(0, h)
        rx, ry = random.uniform(80, 260) * S, random.uniform(30, 90) * S
        dm.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(220, 235, 225, random.randint(6, 16)))
    man = man.filter(ImageFilter.GaussianBlur(28 * S))
    base.alpha_composite(man)
    # polvo de tiza fino
    n = np.random.uniform(0, 1, (h, w)).astype(np.float32)
    polvo = (n > 0.985).astype(np.uint8) * 28
    pimg = Image.new('RGBA', (w, h), (230, 240, 230, 0))
    pimg.putalpha(Image.fromarray(polvo).filter(ImageFilter.GaussianBlur(0.6)))
    base.alpha_composite(pimg)
    return base


def cancha_tiza(im, c, bx1, by1, bx2, by2):
    capa = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, 'RGBA')
    lw = 0.22 * c.ppm
    col = (240, 244, 236, 235)
    # línea de meta y bandas (recortadas al recuadro)
    for seg in [((0, 0), (68, 0)), ((68, 0), (68, 40)), ((0, 0), (0, 40))]:
        a, b = c.p(*seg[0]), c.p(*seg[1])
        linea_tiza(d, segmentar(a, b), col, lw)
    # área grande y chica
    for (x1, x2, y2) in [(34 - 20.16, 34 + 20.16, 16.5), (34 - 9.16, 34 + 9.16, 5.5)]:
        pts = [c.p(x1, 0), c.p(x1, y2), c.p(x2, y2), c.p(x2, 0)]
        for i in range(3):
            linea_tiza(d, segmentar(pts[i], pts[i + 1]), col, lw)
    # punto penal y medialuna
    px, py = c.p(34, 11)
    r = 0.38 * c.ppm
    d.ellipse([px - r, py - r, px + r, py + r], fill=col)
    R = 9.15 * c.ppm
    ang = math.degrees(math.acos(5.5 / 9.15))
    d.arc([px - R, py - R, px + R, py + R], start=90 - ang, end=90 + ang, fill=col, width=int(lw))
    # arco del córner derecho
    x, y = c.p(68, 0)
    d.arc([x - 1 * c.ppm, y - 1 * c.ppm, x + 1 * c.ppm, y + 1 * c.ppm], start=90, end=180, fill=col, width=int(lw))
    # arco con red (encima de la línea de meta)
    gx1, gy = c.p(34 - 3.66, 0)
    gx2, _ = c.p(34 + 3.66, 0)
    prof = 2.1 * c.ppm
    paso = 0.6 * c.ppm
    xx = gx1
    while xx <= gx2 + 1:
        d.line([(xx, gy - prof), (xx, gy)], fill=(240, 244, 236, 120), width=max(1, S))
        xx += paso
    yy = gy - prof
    while yy <= gy + 1:
        d.line([(gx1, yy), (gx2, yy)], fill=(240, 244, 236, 120), width=max(1, S))
        yy += paso
    linea_tiza(d, [(gx1, gy), (gx1, gy - prof), (gx2, gy - prof), (gx2, gy)], (255, 255, 255, 250), lw * 1.5, 0.4)
    tiza(capa, 0.55)
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([bx1, by1, bx2, by2], radius=22 * S, fill=255)
    im.paste(capa, (0, 0), Image.fromarray(np.minimum(np.asarray(m), np.asarray(capa.split()[3]))))


def flecha_tiza(im, pts, col, ancho, discontinua=False, tam=None):
    capa = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, 'RGBA')
    tam = tam or ancho * 3.0
    fin = pts[-1]
    k = len(pts) - 2
    while k > 0 and math.dist(pts[k], fin) < tam * 0.9:
        k -= 1
    cuerpo = pts[:k + 1]
    if discontinua:
        _trazo(d, cuerpo, col, ancho, True)
    else:
        linea_tiza(d, cuerpo, col, ancho, 0.5)
    punta(d, pts[k], fin, col, tam)
    tiza(capa, 0.7)
    im.alpha_composite(capa)


def iman(im, c, mx, my, color, borde, num, num_col, r_m=1.55, halo=None):
    x, y = c.p(mx, my)
    r = r_m * c.ppm
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([x - r + r * 0.18, y - r + r * 0.32, x + r + r * 0.18, y + r + r * 0.32], fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(r * 0.22)))
    d = ImageDraw.Draw(im, 'RGBA')
    if halo:
        hr = r * 1.5
        d.ellipse([x - hr, y - hr, x + hr, y + hr], outline=halo, width=int(r * 0.17))
    d.ellipse([x - r, y - r, x + r, y + r], fill=hexc(color), outline=hexc(borde), width=max(3, int(r * 0.14)))
    # brillo del imán (arriba a la izquierda)
    br = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(br).ellipse([x - r * 0.72, y - r * 0.80, x + r * 0.15, y - r * 0.12], fill=(255, 255, 255, 70))
    im.alpha_composite(br.filter(ImageFilter.GaussianBlur(r * 0.12)))
    d = ImageDraw.Draw(im, 'RGBA')
    f = F(ANTON, r * 1.12)
    d.text((x, y + r * 0.03), str(num), font=f, fill=hexc(num_col), anchor='mm')


def balon(im, c, mx, my, esc=1.0):
    d = ImageDraw.Draw(im, 'RGBA')
    x, y = c.p(mx, my)
    r = 0.70 * c.ppm * esc
    d.ellipse([x - r + r * 0.3, y - r + r * 0.45, x + r + r * 0.3, y + r + r * 0.45], fill=(0, 0, 0, 130))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=max(2, int(r * 0.18)))
    d.regular_polygon((x, y, r * 0.38), 5, fill=(25, 25, 25, 255))


def ajustar(texto, ruta, tam, ancho_max):
    t = tam
    while t > 20:
        f = F(ruta, t)
        bb = f.getbbox(texto)
        if bb[2] - bb[0] <= ancho_max:
            return f
        t -= 2
    return F(ruta, t)


def nota_tiza(im, xy, texto, tam, col, ancla='lm'):
    capa = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, 'RGBA')
    d.text(xy, texto, font=F(COMIC, tam), fill=col, anchor=ancla)
    tiza(capa, 0.78)
    im.alpha_composite(capa)


def pieza():
    im = pizarra_fondo(W, H)
    d = ImageDraw.Draw(im, 'RGBA')
    pildora(im, W / 2, 86 * S, 'GUARDA ESTA PIZARRA · JUGADA 06', F(POP_B, 34 * S), (255, 255, 255, 255), hexc(MOR),
            pad_x=46 * S, pad_y=14 * S)
    t1 = '¿LLEGASTE A LA LÍNEA DE FONDO?'
    t2 = 'NO LA TIRES ALTA: PONLA ATRÁS'
    texto_contorno(im, (W / 2, 140 * S), t1, ajustar(t1, ANTON, 80 * S, 990 * S), (255, 255, 255, 255), stroke=7 * S)
    texto_contorno(im, (W / 2, 238 * S), t2, ajustar(t2, ANTON, 84 * S, 990 * S), AMA, stroke=7 * S)
    d = ImageDraw.Draw(im, 'RGBA')
    d.text((W / 2, 352 * S), 'El pase de la muerte, en 3 pasos · tú eres el morado', font=F(POP_M, 34 * S),
           fill=(232, 240, 232, 255), anchor='mt')
    # recuadro de la pizarra (marco de madera)
    ppm = 16.0 * S
    bx1, by1 = 70 * S, 424 * S
    bx2, by2 = bx1 + 58.5 * ppm, by1 + 38.6 * ppm
    marco = 14 * S
    d.rounded_rectangle([bx1 - marco, by1 - marco, bx2 + marco, by2 + marco], radius=30 * S, fill=(120, 82, 46, 255))
    for i in range(9):
        yy = by1 - marco + 4 * S + i * (by2 - by1 + 2 * marco) / 9
        d.line([(bx1 - marco + 3 * S, yy), (bx1 - 3 * S, yy + 30 * S)], fill=(96, 64, 34, 140), width=2 * S)
        d.line([(bx2 + 3 * S, yy), (bx2 + marco - 3 * S, yy + 30 * S)], fill=(96, 64, 34, 140), width=2 * S)
    tab = grad_v(int(bx2 - bx1), int(by2 - by1), '#2A4034', '#1E3127')
    mt = Image.new('L', tab.size, 0)
    ImageDraw.Draw(mt).rounded_rectangle([0, 0, tab.size[0] - 1, tab.size[1] - 1], radius=22 * S, fill=255)
    im.paste(tab, (int(bx1), int(by1)), mt)
    x0, y0 = bx1 - 8.0 * ppm, by1 + 2.6 * ppm
    c = Pz(x0, y0, ppm)
    cancha_tiza(im, c, bx1, by1, bx2, by2)

    # ---- flechas ----
    # 1) el 7 conduce por la banda hasta el fondo
    flecha_tiza(im, bezier(c.p(61.4, 27.0), c.p(63.2, 12.0), c.p(55.6, 4.2)), AMA, 9 * S)
    # el 9 ataca el primer palo
    flecha_tiza(im, bezier(c.p(40.4, 14.6), c.p(40.6, 9.6), c.p(41.4, 7.4)), AMA, 6 * S)
    # los defensas se hunden hacia su arco
    flecha_tiza(im, bezier(c.p(30.2, 23.4), c.p(30.5, 21.8), c.p(30.8, 20.6)), (235, 235, 228, 230), 5 * S)
    flecha_tiza(im, bezier(c.p(25.8, 11.6), c.p(26.3, 9.6), c.p(26.9, 8.4)), (235, 235, 228, 230), 5 * S)
    # 2) pase atrás, raso, al punto penal
    flecha_tiza(im, bezier(c.p(51.0, 3.9), c.p(44.0, 6.5), c.p(36.4, 10.9)), TIZA, 7 * S, discontinua=True)
    # 3) el 8 llega de frente y remata
    flecha_tiza(im, bezier(c.p(36.8, 24.0), c.p(36.3, 18.0), c.p(35.6, 13.3)), AMA, 9 * S)
    flecha_tiza(im, bezier(c.p(35.0, 10.4), c.p(33.4, 5.6), c.p(31.6, 0.6)), ROSA, 8 * S)
    # zona de llegada (punto penal)
    zx, zy = c.p(35.4, 11.4)
    rr = 2.5 * ppm
    zl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(zl).ellipse([zx - rr, zy - rr, zx + rr, zy + rr], fill=(255, 224, 102, 40), outline=(255, 224, 102, 210), width=3 * S)
    tiza(zl, 0.7)
    im.alpha_composite(zl)

    # ---- imanes ----
    iman(im, c, 37.0, 1.7, ARQ, '#0B2A3A', 1, '#0B2A3A')
    for (x, y, n) in [(57.2, 13.6, 3), (45.2, 2.9, 2), (37.8, 5.0, 4), (27.2, 7.2, 6), (31.0, 18.6, 5), (47.6, 16.4, 8)]:
        iman(im, c, x, y, BLA, BLA_B, n, BLA_B)
    for (x, y, n) in [(22.0, 9.2, 11), (46.4, 23.6, 10)]:
        iman(im, c, x, y, MOR, MOR_B, n, '#FFFFFF')
    iman(im, c, 41.6, 5.8, MOR, MOR_B, 9, '#FFFFFF')
    iman(im, c, 36.9, 25.4, MOR, MOR_B, 8, '#FFFFFF', halo=(255, 224, 102, 255))
    iman(im, c, 53.4, 3.0, MOR, MOR_B, 7, '#FFFFFF')
    balon(im, c, 51.8, 3.9, 1.05)

    # ---- rótulos ----
    fl = F(POP_B, 24 * S)
    negro = (17, 17, 17, 255)
    xa, ya = c.p(57.6, 19.6)
    circulo_num(im, xa, ya, 1, 22 * S)
    pildora(im, xa - 28 * S, ya, 'LLEGA AL FONDO', fl, negro, AMA, pad_x=13 * S, pad_y=7 * S, ancla='r')
    xb, yb = c.p(44.6, 9.6)
    circulo_num(im, xb, yb, 2, 22 * S)
    pildora(im, xb + 28 * S, yb, 'ATRÁS Y RASO', fl, negro, TIZA, pad_x=13 * S, pad_y=7 * S, ancla='l')
    xc, yc = c.p(31.4, 23.4)
    circulo_num(im, xc, yc, 3, 22 * S)
    pildora(im, xc - 28 * S, yc, 'LLEGA DE FRENTE Y DEFINE', fl, negro, ROSA, pad_x=13 * S, pad_y=7 * S, ancla='r')
    # notas de tiza
    nx, ny = c.p(9.8, 14.6)
    nota_tiza(im, (nx, ny), 'los defensas corren', 25 * S, (245, 245, 238, 255))
    nota_tiza(im, (nx, ny + 32 * S), 'hacia su arco...', 25 * S, (245, 245, 238, 255))
    nota_tiza(im, (nx, ny + 64 * S), '¡y no pueden girar!', 25 * S, AMA)
    # leyenda
    d = ImageDraw.Draw(im, 'RGBA')
    lx, ly = bx1 + 16 * S, by2 - 34 * S
    d.rounded_rectangle([lx, ly - 21 * S, lx + 470 * S, ly + 21 * S], radius=20 * S, fill=(0, 0, 0, 165))
    d.line([(lx + 16 * S, ly), (lx + 56 * S, ly)], fill=AMA, width=6 * S)
    d.text((lx + 64 * S, ly), 'carrera', font=F(POP_SB, 21 * S), fill=(255, 255, 255, 255), anchor='lm')
    _trazo(d, [(lx + 160 * S, ly), (lx + 200 * S, ly)], TIZA, 6 * S, True)
    d.text((lx + 208 * S, ly), 'pase', font=F(POP_SB, 21 * S), fill=(255, 255, 255, 255), anchor='lm')
    d.line([(lx + 280 * S, ly), (lx + 320 * S, ly)], fill=ROSA, width=6 * S)
    d.text((lx + 328 * S, ly), 'remate', font=F(POP_SB, 21 * S), fill=(255, 255, 255, 255), anchor='lm')

    # ---- claves ----
    k1, k2 = 1062 * S, 1238 * S
    d.rounded_rectangle([40 * S, k1, W - 40 * S, k2], radius=26 * S, fill=(8, 12, 10, 240), outline=hexc(MOR), width=4 * S)
    claves = [('1', 'Llega hasta el fondo: los defensas se hunden hacia su arco.'),
              ('2', 'Levanta la vista y ponla atrás, raso, al punto penal.'),
              ('3', 'El 8 llega de frente, desde atrás, y define de primera.'),
              ('!', 'No es offside: el que recibe está detrás del balón.')]
    for i, (n, t) in enumerate(claves):
        yy = k1 + 30 * S + i * 39 * S
        circulo_num(im, 86 * S, yy, n, 17 * S, bg='#FFE066' if n != '!' else MOR, fg='#111111' if n != '!' else '#FFFFFF')
        d.text((118 * S, yy), t, font=ajustar(t, POP_SB, 26 * S, 880 * S), fill=(255, 255, 255, 255), anchor='lm')
    d.text((W / 2, 1250 * S), 'LA PIZARRA DEL HINCHA', font=F(ANTON, 44 * S), fill=AMA, anchor='mt')
    d.text((W / 2, 1326 * S), 'Ilustración: pizarra táctica · el morado ataca hacia arriba; el blanco defiende ese arco',
           font=F(POP_M, 17 * S), fill=(185, 205, 190, 255), anchor='mb')
    return im


if __name__ == '__main__':
    import os
    os.makedirs('/home/claude/sim3d/img', exist_ok=True)
    out = pieza().resize((1080, 1350), Image.LANCZOS).convert('RGB')
    out.save('/home/claude/sim3d/img/pz_pase_atras.jpg', quality=93)
    big = Image.new('RGB', (1080, 1440), (27, 43, 35))
    big.paste(out, (0, 45))
    big.save('/home/claude/sim3d/img/pz_pase_atras_tiktok.jpg', quality=93)
    print('ok')

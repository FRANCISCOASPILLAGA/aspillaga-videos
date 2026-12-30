# -*- coding: utf-8 -*-
"""Video 2D (molde infografía) «Los 8 peruanos en las copas 2027» — La Pizarra del Hincha.
1080x1920, 30 fps, 90 s. Uso: python3 render.py preview t1,t2,... | portada | parte k n"""
import sys, os, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/sim3d')
sys.path.insert(0, '/home/claude/sim3d/pz2d')
sys.path.insert(0, '/home/claude/sim3d/pz14')
from pz2d import F, ANTON, POP_B, POP_M, POP_SB, hexc, grad_v
from base14 import (W, H, FPS, TOTAL, S, E, wt, clamp, eo, back, cached, texto_img, pill_img, icono_guardar, icono_avion,
                    icono_mas, copa, subtitulo, pegar, pop, btn_seguir, icono_txt, AMA, BLANCO)

CARP = '/home/claude/sim3d/pz14'
ORO = '#F5C542'    # Libertadores
ESM = '#19C27A'    # Sudamericana (esmeralda)
ROJO = '#FF4D4D'
TINTA = (10, 14, 24, 255)
GRIS = (190, 205, 220, 255)


# ---------------------------------------------------------------- piezas
def balon(s=64):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([1, 1, s - 2, s - 2], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=max(2, s // 22))
    c = s / 2

    def pent(cx, cy, r, rot=0):
        return [(cx + r * math.cos(rot + -math.pi / 2 + k * 2 * math.pi / 5), cy + r * math.sin(rot + -math.pi / 2 + k * 2 * math.pi / 5)) for k in range(5)]
    d.polygon(pent(c, c, s * 0.17), fill=(20, 20, 20, 255))
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        px, py = c + s * 0.39 * math.cos(a), c + s * 0.39 * math.sin(a)
        d.polygon(pent(px, py, s * 0.1, rot=math.pi / 5), fill=(20, 20, 20, 255))
    m = Image.new('L', (s, s), 0)
    ImageDraw.Draw(m).ellipse([1, 1, s - 2, s - 2], fill=255)
    out = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    return out


def ajusta(d, txt, font_path, sz, ancho):
    while sz > 26 and d.textlength(txt, font=F(font_path, sz)) > ancho:
        sz -= 2
    return sz


def ficha(nombre, ciudad, col, w=470, h=128):
    im = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 10, w + 8, h + 8], radius=26, fill=(0, 0, 0, 120))
    d.rounded_rectangle([0, 0, w, h], radius=26, fill=(9, 20, 34, 245), outline=hexc(col), width=5)
    im.alpha_composite(balon(64), (22, h // 2 - 32))
    sz = ajusta(d, nombre, ANTON, 54, w - 130)
    d.text((104, h * 0.40), nombre, font=F(ANTON, sz), fill=BLANCO, anchor='lm')
    d.text((106, h * 0.78), ciudad, font=F(POP_SB, 26), fill=hexc(col), anchor='lm')
    return im


def tag(txt, col):
    return pill_img(txt, F(ANTON, 46), TINTA, hexc(col), padx=34, pady=10)


def chip(txt, col, size=36, fg=BLANCO):
    return pill_img(txt, F(POP_B, size), fg, (0, 0, 0, 200), padx=26, pady=12, borde=hexc(col) if isinstance(col, str) else col)


def fuente(txt):
    return pill_img(txt, F(POP_M, 25), (225, 232, 240, 255), (0, 0, 0, 150), padx=20, pady=8)


def vs_card(a, sa, b, sb, col, w=980, h=290):
    im = Image.new('RGBA', (w + 14, h + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 12, w + 10, h + 10], radius=34, fill=(0, 0, 0, 130))
    d.rounded_rectangle([0, 0, w, h], radius=34, fill=(8, 18, 30, 248), outline=hexc(col), width=6)
    cx = w / 2
    for nom, sub, xc in [(a, sa, w * 0.25 - 12), (b, sb, w * 0.75 + 12)]:
        lin = nom.split('\n')
        sz = 74 if len(lin) == 1 else 62
        for l in lin:
            sz = min(sz, ajusta(d, l, ANTON, sz, w / 2 - 110))
        alto = sz * 1.12 * len(lin)
        y0 = h * 0.43 - alto / 2
        for k, l in enumerate(lin):
            d.text((xc, y0 + k * sz * 1.12 + sz * 0.56), l, font=F(ANTON, sz), fill=BLANCO, anchor='mm')
        d.text((xc, h * 0.84), sub, font=F(POP_SB, 30), fill=hexc(col), anchor='mm')
    d.ellipse([cx - 60, h / 2 - 60, cx + 60, h / 2 + 60], fill=hexc(col), outline=(255, 255, 255, 255), width=4)
    d.text((cx, h / 2 + 3), 'VS', font=F(ANTON, 62), fill=TINTA, anchor='mm')
    return im


def envuelve(d, txt, font, ancho):
    pal, lineas, cur = txt.split(), [], ''
    for p in pal:
        prueba = (cur + ' ' + p).strip()
        if d.textlength(prueba, font=font) > ancho and cur:
            lineas.append(cur); cur = p
        else:
            cur = prueba
    if cur:
        lineas.append(cur)
    return lineas


def calend(mes, grande, pie, col, w=800):
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    fpie = F(POP_SB, 32)
    lp = envuelve(d0, pie, fpie, w - 80)
    h = 96 + 170 + 46 * len(lp) + 34
    im = Image.new('RGBA', (w + 14, h + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 12, w + 10, h + 10], radius=30, fill=(0, 0, 0, 130))
    d.rounded_rectangle([0, 0, w, h], radius=30, fill=(245, 247, 250, 255))
    d.rounded_rectangle([0, 0, w, 96], radius=30, fill=hexc(col))
    d.rectangle([0, 60, w, 96], fill=hexc(col))
    for x in (w * 0.25, w * 0.75):
        d.rounded_rectangle([x - 12, -16, x + 12, 30], radius=10, fill=(40, 48, 60, 255))
    d.text((w / 2, 52), mes, font=F(ANTON, 50), fill=TINTA, anchor='mm')
    sz = ajusta(d, grande, ANTON, 150, w - 80)
    d.text((w / 2, 96 + 88), grande, font=F(ANTON, sz), fill=(16, 22, 34, 255), anchor='mm')
    for k, l in enumerate(lp):
        d.text((w / 2, 96 + 170 + 20 + k * 46), l, font=fpie, fill=(55, 66, 82, 255), anchor='mm')
    return im


def sello(txt, col, size=64, rot=-7):
    f = F(ANTON, size)
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    tw = d0.textlength(txt, font=f)
    w, h = int(tw + 60), int(size * 1.5)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([3, 3, w - 4, h - 4], radius=14, fill=(0, 0, 0, 170), outline=hexc(col), width=6)
    d.text((w / 2, h / 2 + 2), txt, font=f, fill=hexc(col), anchor='mm')
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)


def trofeo(titulo, fecha, col, w=470, h=470):
    im = Image.new('RGBA', (w + 14, h + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 12, w + 10, h + 10], radius=30, fill=(0, 0, 0, 130))
    d.rounded_rectangle([0, 0, w, h], radius=30, fill=(8, 18, 30, 248), outline=hexc(col), width=6)
    im.alpha_composite(copa(170, col), (int(w / 2 - 85), 34))
    d.text((w / 2, 250), 'FINAL', font=F(ANTON, 50), fill=BLANCO, anchor='mm')
    d.text((w / 2, 304), titulo, font=F(ANTON, ajusta(d, titulo, ANTON, 52, w - 40)), fill=hexc(col), anchor='mm')
    for k, l in enumerate(fecha.split('\n')):
        d.text((w / 2, 372 + k * 44), l, font=F(POP_B, 34), fill=BLANCO, anchor='mm')
    return im


def caja_txt(txt, col, size=40, w=330, h=110, fg=BLANCO):
    im = Image.new('RGBA', (w + 10, h + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 8, w + 6, h + 6], radius=22, fill=(0, 0, 0, 120))
    d.rounded_rectangle([0, 0, w, h], radius=22, fill=(8, 18, 30, 245), outline=hexc(col), width=5)
    lin = txt.split('\n')
    for k, l in enumerate(lin):
        sz = ajusta(d, l, ANTON, size, w - 30)
        d.text((w / 2, h / 2 + (k - (len(lin) - 1) / 2) * size * 1.08), l, font=F(ANTON, sz), fill=fg, anchor='mm')
    return im


# ---------------------------------------------------------------- fondo y capas fijas
def fondo_copas():
    im = grad_v(W, H, '#04232B', '#0A1626')
    rnd = random.Random(11)
    luz = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(luz)
    for i in range(30):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H * 0.8), rnd.uniform(18, 64)
        ld.ellipse([x - r, y - r, x + r, y + r], fill=hexc(ESM if i % 2 else ORO, rnd.randint(14, 30)))
    im.alpha_composite(luz.filter(ImageFilter.GaussianBlur(16)))
    lin = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lin)
    c = (255, 255, 255, 20)
    dl.ellipse([W / 2 - 300, 780 - 300, W / 2 + 300, 780 + 300], outline=c, width=6)
    dl.line([(40, 780), (W - 40, 780)], fill=c, width=6)
    dl.rectangle([40, 215, W - 40, 1340], outline=c, width=6)
    im.alpha_composite(lin)
    cancha = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cancha)
    y0 = 1610
    for i in range(8):
        ya = y0 + i * 40
        cd.rectangle([0, ya, W, ya + 40], fill=(36, 120, 58, 255) if i % 2 == 0 else (31, 106, 51, 255))
    cd.line([(0, y0 + 2), (W, y0 + 2)], fill=(255, 255, 255, 120), width=3)
    im.alpha_composite(cancha)
    sombra = Image.new('RGBA', (W, 330), (0, 0, 0, 0))
    a = np.linspace(0, 200, 330).astype(np.uint8)
    sombra.putalpha(Image.fromarray(np.tile(a[:, None], (1, W))))
    im.alpha_composite(sombra, (0, H - 330))
    return im


FONDO = None


def fondo():
    global FONDO
    if FONDO is None:
        FONDO = fondo_copas()
    return FONDO


def cabecera(im, t):
    marca = cached('marca', lambda: texto_img('LA PIZARRA DEL HINCHA', F(ANTON, 44), AMA, stroke=3))
    im.alpha_composite(marca, (40, 50))
    ch = cached('chip', lambda: pill_img('COPAS 2027', F(POP_B, 28), BLANCO, (255, 255, 255, 40), padx=22, pady=10,
                                        borde=(255, 255, 255, 120)))
    im.alpha_composite(ch, (W - 40 - ch.width, 52))


MESES = ['FEB', 'MAR', 'ABR', 'NOV']


def calendario(im, t, activo, aparece=None):
    d = ImageDraw.Draw(im, 'RGBA')
    y = 150
    xs = [360 + i * 130 for i in range(4)]
    lab = cached('cal2027', lambda: texto_img('2027', F(ANTON, 36), BLANCO, stroke=2, pad=4))
    im.alpha_composite(lab, (232, y - lab.height // 2 + 12))
    d.line([(xs[0], y), (xs[-1], y)], fill=(255, 255, 255, 80), width=5)
    for i, m in enumerate(MESES):
        k = 1.0
        if aparece is not None:
            k = clamp((t - aparece[i]) / 0.25)
            if k <= 0:
                continue
        on = activo is not None and i == activo
        r = (15 if on else 11) * back(k)
        if on:
            pr = 23 + 3 * math.sin(t * 6)
            d.ellipse([xs[i] - pr, y - pr, xs[i] + pr, y + pr], fill=hexc(ORO, 90))
        hecho = aparece is not None or (activo is not None and i < activo)
        fill = hexc(ORO) if on else ((255, 255, 255, 255) if hecho else (40, 60, 80, 255))
        d.ellipse([xs[i] - r, y - r, xs[i] + r, y + r], fill=fill, outline=(255, 255, 255, 255), width=3)
        tx = cached(('mes', m, on), lambda m=m, on=on: texto_img(m, F(ANTON, 30), hexc(ORO) if on else BLANCO, stroke=2, pad=4))
        im.alpha_composite(tx, (int(xs[i] - tx.width / 2), y + 18))


def pie_fuente(im, t, t0, txt):
    el = cached(('fte', txt), lambda: fuente(txt))
    a = clamp((t - t0) / 0.4)
    pegar(im, el, W / 2, 1305, alpha=a)


# ---------------------------------------------------------------- escenas
CLUBES = [  # (nombre, ciudad, copa)
    ('UNIVERSITARIO', 'Lima', ORO), ('SPORTING CRISTAL', 'Lima', ESM),
    ('ALIANZA LIMA', 'Lima', ORO), ('CIENCIANO', 'Cusco', ESM),
    ('MELGAR', 'Arequipa', ORO), ('CUSCO FC', 'Cusco', ESM),
    ('SPORT HUANCAYO', 'Huancayo', ORO), ('DEP. GARCILASO', 'Cusco', ESM),
]
GX = [285, 795]
GY = [560, 715, 870, 1025]


def grilla(im, t, t_ap, t_vs=None, alpha=1.0, tags=True, dy=0):
    for k, (n, c, col) in enumerate(CLUBES):
        el = cached(('ficha', n), lambda n=n, c=c, col=col: ficha(n, c, col))
        x, y = GX[k % 2], GY[k // 2] + dy
        if t_ap is None:
            pegar(im, el, x, y, alpha=alpha)
        else:
            t0 = t_ap + (k // 2) * 0.22 + (k % 2) * 0.1
            if t < t0:
                continue
            u = eo((t - t0) / 0.35)
            pegar(im, el, x, y - (1 - u) * 160, alpha=clamp((t - t0) / 0.2) * alpha)
    for k, nombre in ([(0, 'LIBERTADORES'), (1, 'SUDAMERICANA')] if tags else []):
        col = ORO if k == 0 else ESM
        el = cached(('cab', nombre), lambda nombre=nombre, col=col: tag(nombre, col))
        if t_ap is None or t >= t_ap:
            pegar(im, el, GX[k], 445, alpha=alpha if t_ap is None else clamp((t - t_ap) / 0.3) * alpha)
    if t_vs is not None and t >= t_vs:
        d = ImageDraw.Draw(im, 'RGBA')
        pulso = 0.5 + 0.5 * math.sin((t - t_vs) * 7)
        for k in (1, 3, 5, 7):
            x, y = GX[1], GY[k // 2] - 40
            d.rounded_rectangle([x - 241, y - 66, x + 241, y + 66], radius=28, outline=hexc(ROJO, int(150 + 105 * pulso)), width=6)
        vs = cached('vsr', lambda: sello('VS', ROJO, size=54, rot=0))
        for (ka, kb) in [(1, 3), (5, 7)]:
            ym = (GY[ka // 2] + GY[kb // 2]) / 2
            pop(im, vs, GX[1] + 235, ym, t, t_vs + (0 if ka == 1 else 0.25))


def escena_portada(im):
    pegar(im, cached('p8', lambda: texto_img('8 PERUANOS', F(ANTON, 190), hexc(ORO), stroke=8)), W / 2, 260)
    pegar(im, cached('p8b', lambda: texto_img('EN LAS COPAS 2027', F(ANTON, 104), BLANCO, stroke=6)), W / 2, 410)
    grilla(im, 99, None, tags=False, dy=70)
    pegar(im, cached('p8c', lambda: sello('¡Y 4 SE ELIMINAN ENTRE SÍ!', ROJO, size=62, rot=-4)), W / 2, 1215)


def guarda_grande():
    a = texto_img('GUARDA', F(ANTON, 190), AMA, stroke=8)
    b = texto_img('ESTE VIDEO', F(ANTON, 150), BLANCO, stroke=7)
    ic = icono_guardar(150, AMA)
    w = max(a.width, b.width)
    im = Image.new('RGBA', (w, ic.height + a.height + b.height - 20), (0, 0, 0, 0))
    im.alpha_composite(ic, ((w - ic.width) // 2, 0))
    im.alpha_composite(a, ((w - a.width) // 2, ic.height - 10))
    im.alpha_composite(b, ((w - b.width) // 2, ic.height + a.height - 20))
    return im


def escena_gancho(im, t):
    t8 = wt('L01', 'ocho') - 0.1
    tg = wt('L01', 'clubes') - 0.15
    if t < tg + 0.3:
        el = cached('guarda', guarda_grande)
        a = 1.0 if t < tg else clamp(1 - (t - tg) / 0.3)
        k = back((t - 0.4) / 0.35)
        pegar(im, el, W / 2, 780, k=(0.6 + 0.4 * k) * (1 + 0.02 * math.sin(t * 5)), alpha=a)
        pop(im, cached('g27', lambda: chip('el camino de los peruanos en 2027', ORO, 38)), W / 2, 1195, t, 1.0, fin=tg)
    if t >= t8:
        pop(im, cached('g8', lambda: texto_img('8', F(ANTON, 200), hexc(ORO), stroke=8)), 250, 300, t, t8)
        pop(im, cached('g8b', lambda: texto_img('CLUBES PERUANOS', F(ANTON, 76), BLANCO, stroke=5)), 640, 270, t, t8 + 0.1)
        pop(im, cached('g8c', lambda: texto_img('EN LAS COPAS 2027', F(POP_B, 40), hexc(ORO), stroke=3)), 640, 350, t, t8 + 0.2)
    grilla(im, t, wt('L01', 'clubes') - 0.15, t_vs=wt('L01', 'cuatro') - 0.05)
    tc = wt('L01', 'eliminar') - 0.1
    if t >= tc:
        pop(im, cached('g4', lambda: sello('4 SE ELIMINAN ENTRE SÍ', ROJO, size=60, rot=-3)), W / 2, 1195, t, tc)


def escena_promesa(im, t):
    t0 = S['L02'] - 0.2
    pop(im, cached('pr0', lambda: balon(150)), W / 2, 380, t, t0)
    pop(im, cached('pr1', lambda: texto_img('EL CAMINO', F(ANTON, 150), BLANCO, stroke=7)), W / 2, 560, t, t0 + 0.1)
    pop(im, cached('pr2', lambda: texto_img('DE CADA UNO', F(ANTON, 150), hexc(ORO), stroke=7)), W / 2, 720, t, t0 + 0.25)
    tf = wt('L02', 'fechas') - 0.1
    if t >= tf:
        pop(im, cached('pr3', lambda: chip('con las fechas base de la Conmebol', ESM, 38)), W / 2, 880, t, tf)
        pop(im, cached('pr4', lambda: chip('día y hora: por confirmar', ORO, 32)), W / 2, 985, t, tf + 0.3)
    pie_fuente(im, t, t0, 'Fuente: sorteos de la Conmebol del jueves 17 de diciembre de 2026')


def escena_suda1(im, t):
    t0 = S['L03'] - 0.3
    pop(im, cached('tg_s', lambda: tag('COPA SUDAMERICANA · 1.ª FASE', ESM)), W / 2, 285, t, t0)
    tc = wt('L03', 'cienciano') - 0.15
    if t >= tc:
        el = cached('vs1', lambda: vs_card('CIENCIANO', 'Cusco', 'SPORTING\nCRISTAL', 'Lima', ESM))
        pop(im, el, W / 2, 560, t, tc)
    ti = wt('L03', 'ida') - 0.1
    if t >= ti:
        pop(im, cached('ida1', lambda: chip('IDA: CUSCO', ESM, 40)), 300, 790, t, ti)
    tv = wt('L03', 'vuelta') - 0.1
    if t >= tv:
        pop(im, cached('vta1', lambda: chip('VUELTA: LIMA', ESM, 40)), 780, 790, t, tv)
    pie_fuente(im, t, t0, 'Fuentes: TUDN y Caretas (jueves 17 de diciembre de 2026), Winsports')


def escena_suda2(im, t):
    t0 = S['L04'] - 0.3
    pegar(im, cached('tg_s', lambda: tag('COPA SUDAMERICANA · 1.ª FASE', ESM)), W / 2, 285)
    u = eo((t - t0) / 0.5)
    el = cached('vs1', lambda: vs_card('CIENCIANO', 'Cusco', 'SPORTING\nCRISTAL', 'Lima', ESM))
    pegar(im, el, W / 2, 560 - 80 * u, k=1 - 0.18 * u, alpha=1 - 0.45 * u)
    tc = wt('L04', 'cusco') - 0.15
    if t >= tc:
        el2 = cached('vs2', lambda: vs_card('CUSCO FC', 'Cusco', 'DEPORTIVO\nGARCILASO', 'Cusco', ESM))
        pop(im, el2, W / 2, 830, t, tc)
    td = wt('L04', 'duelo') - 0.1
    if t >= td:
        pop(im, cached('dcus', lambda: sello('DUELO CUSQUEÑO', ORO, size=58, rot=-5)), W / 2, 1060, t, td)
    pie_fuente(im, t, t0, 'Fuentes: TUDN y Caretas (jueves 17 de diciembre de 2026)')


def escena_suda3(im, t):
    t0 = S['L05'] - 0.3
    pegar(im, cached('tg_s', lambda: tag('COPA SUDAMERICANA · 1.ª FASE', ESM)), W / 2, 285)
    el = cached('cal_m', lambda: calend('MARZO 2027', '2 AL 11', 'del martes 2 al jueves 11 de marzo de 2027 · ida y vuelta', ESM))
    pop_resp(im, el, W / 2, 560, t, t0)
    d = ImageDraw.Draw(im, 'RGBA')
    fg = F(ANTON, 150)
    tw = d.textlength('2 AL 11', font=fg)
    x0 = W / 2 - tw / 2
    pos = [('martes', x0 + d.textlength('2', font=fg) / 2, d.textlength('2', font=fg)),
           ('jueves', x0 + d.textlength('2 AL ', font=fg) + d.textlength('11', font=fg) / 2, d.textlength('11', font=fg))]
    for pal, cx, ancho in pos:
        tq = wt('L05', pal) - 0.05
        if t >= tq:
            k = eo((t - tq) / 0.35)
            cy, rx, ry = 503, ancho / 2 + 26, 80
            d.arc([cx - rx, cy - ry, cx + rx, cy + ry], start=-100, end=-100 + 360 * k, fill=hexc(ROJO), width=8)
    pop(im, cached('mini1', lambda: chip('Cienciano vs. Sporting Cristal', ESM, 34)), W / 2, 850, t, S['L05'] + 0.2)
    pop(im, cached('mini2', lambda: chip('Cusco FC vs. Deportivo Garcilaso', ESM, 34)), W / 2, 945, t, S['L05'] + 0.5)
    tp = wt('L05', 'pierde') - 0.12
    if t >= tp:
        pop(im, cached('fuera', lambda: sello('EL QUE PIERDE: FUERA', ROJO, size=60, rot=-4)), W / 2, 1075, t, tp)
        pop(im, cached('gana', lambda: chip('El que gana: fase de grupos', ESM, 34)), W / 2, 1190, t, tp + 0.5)
    pie_fuente(im, t, t0, 'Fuentes: calendario Conmebol 2027 (TUDN, Flashscore)')


def escena_melgar(im, t):
    t0 = S['L06'] - 0.3
    pop(im, cached('tg_l1', lambda: tag('COPA LIBERTADORES · FASE 1', ORO)), W / 2, 285, t, t0)
    tm = wt('L06', 'melgar') - 0.15
    if t >= tm:
        pop(im, cached('pri', lambda: sello('EL PRIMERO EN SALIR', ORO, size=54, rot=-4)), W / 2, 400, t, tm)
    tr = wt('L06', 'real') - 0.15
    if t >= tr:
        el = cached('vs3', lambda: vs_card('REAL\nPOTOSÍ', 'Bolivia', 'MELGAR', 'Arequipa', ORO))
        pop(im, el, W / 2, 616, t, tr)
        pop(im, cached('ida3', lambda: chip('IDA: BOLIVIA', ORO, 36)), 300, 800, t, tr + 0.6)
        pop(im, cached('vta3', lambda: chip('VUELTA: AREQUIPA', ORO, 36)), 770, 800, t, tr + 1.0)
    ts = wt('L06', 'semanas') - 0.15
    if t >= ts:
        el = cached('cal_f1', lambda: calend('FEBRERO 2027', '3 Y 10', 'semanas del miércoles 3 y del miércoles 10 de febrero de 2027', ORO, w=760))
        pop_resp(im, el, W / 2, 1066, t, ts)
    pie_fuente(im, t, t0, 'Fuentes: Caretas y América TV (jueves 17 de diciembre de 2026), TUDN')


def escena_paranaense(im, t):
    t0 = S['L07'] - 0.3
    pegar(im, cached('tg_l1', lambda: tag('COPA LIBERTADORES · FASE 1', ORO)), W / 2, 285)
    el = cached('vs3', lambda: vs_card('REAL\nPOTOSÍ', 'Bolivia', 'MELGAR', 'Arequipa', ORO))
    u = eo((t - t0) / 0.45)
    pegar(im, el, W / 2, 616 - 136 * u, k=1 - 0.2 * u)
    d = ImageDraw.Draw(im, 'RGBA')
    tf = wt('L07', 'pasa') - 0.1
    if t >= tf:
        k = eo((t - tf) / 0.45)
        x = 760
        d.line([(x, 640), (x, 640 + 210 * k)], fill=hexc(ORO), width=10)
        if k > 0.95:
            d.polygon([(x - 26, 850), (x + 26, 850), (x, 885)], fill=hexc(ORO))
        pop(im, cached('ganador', lambda: chip('si gana', ORO, 32)), 540, 740, t, tf + 0.1)
    ta = wt('L07', 'espera') - 0.1
    if t >= ta:
        el2 = cached('vs4', lambda: vs_card('MELGAR', 'si pasa', 'ATHLETICO\nPARANAENSE', 'Brasil', ORO))
        pop(im, el2, W / 2, 1060, t, ta)
        pop(im, cached('f2', lambda: tag('FASE 2', ORO)), W / 2, 885, t, ta + 0.2)
    pie_fuente(im, t, t0, 'Fuentes: TUDN y La Nación (diciembre de 2026)')


def escena_huancayo(im, t):
    t0 = S['L08'] - 0.3
    pop(im, cached('tg_l2', lambda: tag('COPA LIBERTADORES · FASE 2', ORO)), W / 2, 285, t, t0)
    tr = wt('L08', 'huancayo') - 0.2
    if t >= tr:
        el = cached('vs5', lambda: vs_card('SPORT\nHUANCAYO', 'Huancayo', 'ATLÉTICO\nNACIONAL', 'Colombia', ORO))
        pop(im, el, W / 2, 520, t, tr)
    ti = wt('L08', 'ida') - 0.1
    if t >= ti:
        pop(im, cached('ida5', lambda: chip('IDA: HUANCAYO', ORO, 36)), 300, 750, t, ti)
    tv = wt('L08', 'vuelta') - 0.1
    if t >= tv:
        pop(im, cached('vta5', lambda: chip('VUELTA: MEDELLÍN', ORO, 36)), 770, 750, t, tv)
    ts = wt('L08', 'semanas') - 0.15
    if t >= ts:
        el = cached('cal_f2', lambda: calend('FEBRERO 2027', '17 Y 24', 'semanas del miércoles 17 y del miércoles 24 de febrero de 2027', ORO, w=760))
        pop_resp(im, el, W / 2, 1010, t, ts)
    pie_fuente(im, t, t0, 'Fuentes: Caretas y TUDN (jueves 17 de diciembre de 2026)')


def escena_cruce(im, t):
    t0 = S['L09'] - 0.3
    pop(im, cached('tg_l3', lambda: tag('COPA LIBERTADORES · FASE 3', ORO)), W / 2, 285, t, t0)
    pop(im, cached('ojo', lambda: sello('¡OJO!', ROJO, size=70, rot=-6)), 170, 420, t, t0 + 0.1)
    d = ImageDraw.Draw(im, 'RGBA')
    tm = wt('L09', 'melgar') - 0.15
    th = wt('L09', 'huancayo') - 0.15
    if t >= tm:
        pop(im, cached('bm', lambda: caja_txt('MELGAR', ORO, 54, w=360, h=110)), 270, 560, t, tm)
        pop(im, cached('bm2', lambda: caja_txt('gana Fase 1\ny Fase 2', ORO, 38, w=360, h=120, fg=GRIS)), 270, 720, t, tm + 0.25)
    if t >= th:
        pop(im, cached('bh', lambda: caja_txt('SPORT\nHUANCAYO', ORO, 46, w=360, h=130)), 810, 570, t, th)
        pop(im, cached('bh2', lambda: caja_txt('gana Fase 2', ORO, 38, w=360, h=110, fg=GRIS)), 810, 720, t, th + 0.25)
    tc = wt('L09', 'cruzan') - 0.15
    if t >= tc:
        k = eo((t - tc) / 0.5)
        for xa in (270, 810):
            xe = xa + (540 - xa) * k
            d.line([(xa, 780), (xa, 830), (xe, 830)], fill=hexc(ORO), width=10)
        if k > 0.9:
            d.line([(540, 830), (540, 900)], fill=hexc(ORO), width=10)
        pop(im, cached('f3', lambda: caja_txt('FASE 3', ORO, 70, w=420, h=130, fg=hexc(ORO))), W / 2, 1000, t, tc + 0.45)
        pop(im, cached('dp', lambda: sello('¿DUELO PERUANO?', ROJO, size=66, rot=-3)), W / 2, 1175, t, tc + 0.8)
    pie_fuente(im, t, t0, 'Fuentes: La Nación (martes 22 de diciembre de 2026) y TUDN')


def escena_grupos(im, t):
    t0 = S['L10'] - 0.3
    pop(im, cached('tg_g', lambda: tag('COPA LIBERTADORES · FASE DE GRUPOS', ORO)), W / 2, 285, t, t0)
    tu = wt('L10', 'universitario') - 0.15
    ta = wt('L10', 'alianza') - 0.15
    if t >= tu:
        pop(im, cached(('ficha', 'UNIVERSITARIO'), lambda: ficha('UNIVERSITARIO', 'Lima', ORO)), 285, 560, t, tu)
    if t >= ta:
        pop(im, cached(('ficha', 'ALIANZA LIMA'), lambda: ficha('ALIANZA LIMA', 'Lima', ORO)), 795, 560, t, ta)
    td = wt('L10', 'directo') - 0.1
    if t >= td:
        pop(im, cached('dir', lambda: sello('DIRECTO A GRUPOS', ESM, size=70, rot=-4)), W / 2, 780, t, td)
        pop(im, cached('b2', lambda: chip('los dos, en el bombo 2', ORO, 36)), W / 2, 930, t, td + 0.4)
    tg = S['L10'] + 1.2
    if t >= tg:
        pop(im, cached('toast', toast_guardar), W / 2, 1110, t, tg, fin=E['L10'] + 0.2)
    pie_fuente(im, t, t0, 'Fuentes: TUDN (jueves 17 de diciembre de 2026) y La Nación')


def pop_resp(im, el, x, y, t, t0):
    if t < t0 + 0.4:
        pop(im, el, x, y, t, t0)
    elif t >= t0:
        pegar(im, el, x, y, k=1 + 0.012 * math.sin((t - t0 - 0.4) * 3.2))


def toast_guardar():
    p = pill_img('       Esto guárdalo', F(POP_B, 40), TINTA, AMA, padx=34, pady=16)
    p.alpha_composite(icono_guardar(52, TINTA), (28, (p.height - 52) // 2))
    return p


def escena_sorteo(im, t):
    t0 = S['L11'] - 0.3
    pegar(im, cached('tg_g', lambda: tag('COPA LIBERTADORES · FASE DE GRUPOS', ORO)), W / 2, 285)
    pop(im, cached('sort', lambda: texto_img('SORTEO DE GRUPOS', F(ANTON, 96), BLANCO, stroke=6)), W / 2, 420, t, t0)
    tm = wt('L11', 'miércoles') - 0.15
    if t >= tm:
        el = cached('cal_s', lambda: calend('MARZO 2027', '17', 'miércoles 17 de marzo de 2027', ORO, w=640))
        pop_resp(im, el, W / 2, 720, t, tm)
    tl = wt('L11', 'luque') - 0.15
    if t >= tl:
        pin = cached('pin', lambda: chip('📍 Luque, Paraguay (sede de la Conmebol)'.replace('📍 ', ''), ESM, 36))
        pop(im, pin, W / 2, 1010, t, tl)
        d = ImageDraw.Draw(im, 'RGBA')
        k = back((t - tl) / 0.35)
        x0 = W / 2 - pin.width / 2 + 10
        cy = 1010 - 40
        r = 22 * k
        d.ellipse([x0 - 30 - r, cy - r - 8, x0 - 30 + r, cy + r - 8], fill=hexc(ROJO))
        d.polygon([(x0 - 30 - r * 0.8, cy - 2), (x0 - 30 + r * 0.8, cy - 2), (x0 - 30, cy + 30 * k)], fill=hexc(ROJO))
        d.ellipse([x0 - 38, cy - 16, x0 - 22, cy], fill=(255, 255, 255, 255))
    pie_fuente(im, t, t0, 'Fuentes: La Nación (martes 22 de diciembre de 2026) y Flashscore')


def escena_finales(im, t):
    t0 = S['L12'] - 0.3
    pop(im, cached('anota', lambda: texto_img('ANOTA LAS FINALES', F(ANTON, 104), hexc(ORO), stroke=6)), W / 2, 330, t, t0)
    ts = wt('L12', 'sudamericana') - 0.15
    if t >= ts:
        el = cached('tro_s', lambda: trofeo('SUDAMERICANA', 'sábado 20 de\nnoviembre de 2027', ESM))
        pop(im, el, 290, 720, t, ts)
    tl = wt('L12', 'libertadores') - 0.15
    if t >= tl:
        el = cached('tro_l', lambda: trofeo('LIBERTADORES', 'sábado 27 de\nnoviembre de 2027', ORO))
        pop(im, el, 790, 720, t, tl)
        pop(im, cached('sedes', lambda: chip('sedes: por definir', BLANCO, 32)), W / 2, 1060, t, tl + 0.8)
    pie_fuente(im, t, t0, 'Fuentes: calendario Conmebol 2027 (Flashscore, TUDN, La Nación)')


def escena_pregunta(im, t):
    t0 = S['L13'] - 0.3
    grilla(im, t, None, alpha=0.9, tags=False, dy=75)
    pop(im, cached('q1', lambda: texto_img('¿CUÁL DE LOS 8', F(ANTON, 118), BLANCO, stroke=7)), W / 2, 285, t, t0)
    pop(im, cached('q2', lambda: texto_img('LLEGA MÁS LEJOS?', F(ANTON, 118), hexc(ORO), stroke=7)), W / 2, 425, t, t0 + 0.15)
    te = wt('L14', 'mándaselo') - 0.12
    if t >= te:
        pop(im, cached('env', env_pill), W / 2, 1218, t, te)


def env_pill():
    p = pill_img('      Mándaselo a ese pata que ya saca cuentas', F(POP_B, 36), BLANCO, (0, 0, 0, 215), padx=26, pady=16, borde=AMA)
    p.alpha_composite(icono_avion(48), (24, (p.height - 48) // 2))
    return p


def escena_placa(im, t):
    t0 = S['L15'] - 0.2
    u = eo((t - t0) / 0.5)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([0, 0, W, H], fill=(4, 14, 22, int(205 * u)))
    pop(im, cached('bal_pl', lambda: balon(130)), W / 2, 420, t, t0)
    pop(im, cached('pl1', lambda: texto_img('LA PIZARRA', F(ANTON, 150), AMA, stroke=7)), W / 2, 630, t, t0 + 0.1)
    pop(im, cached('pl2', lambda: texto_img('DEL HINCHA', F(ANTON, 150), AMA, stroke=7)), W / 2, 790, t, t0 + 0.2)
    ts = wt('L15', 'síguenos') - 0.1
    if t >= ts:
        b = cached('btn', btn_seguir)
        if t > ts + 0.4:
            pegar(im, b, W / 2, 980, k=1 + 0.04 * math.sin((t - ts) * 7))
        else:
            pop(im, b, W / 2, 980, t, ts)
    tq = wt('L15', 'quizá') - 0.1
    if t >= tq:
        pop(im, cached('t_quiza', lambda: texto_img('quizá no te volvamos a aparecer', F(POP_B, 40), BLANCO, stroke=2)), W / 2, 1110, t, tq)
    tr = E['L15'] + 0.1
    for i, (ic, tx) in enumerate([('g', 'Guárdalo'), ('e', 'Envíalo'), ('s', 'Síguenos')]):
        el = cached(('ic', ic), lambda ic=ic, tx=tx: icono_txt(ic, tx))
        pop(im, el, 240 + i * 300, 1270, t, tr + i * 0.12)
    tz = E['L16'] + 0.1
    if t > tz:
        uu = clamp((t - tz) / 3.0)
        pegar(im, cached('bal_rueda', lambda: balon(70)).rotate(-uu * 720, resample=Image.BICUBIC), -80 + uu * 1240, 1520)


# ---------------------------------------------------------------- composición por tiempo
ESC = [  # (inicio, función, mes activo, color del barrido)
    (0.0, escena_gancho, None, None),
    (S['L02'] - 0.2, escena_promesa, -1, ORO),
    (S['L03'] - 0.3, escena_suda1, 1, ESM),
    (S['L04'] - 0.3, escena_suda2, 1, None),
    (S['L05'] - 0.3, escena_suda3, 1, ESM),
    (S['L06'] - 0.3, escena_melgar, 0, ORO),
    (S['L07'] - 0.3, escena_paranaense, 0, None),
    (S['L08'] - 0.3, escena_huancayo, 0, ORO),
    (S['L09'] - 0.3, escena_cruce, 1, ROJO),
    (S['L10'] - 0.3, escena_grupos, 2, ESM),
    (S['L11'] - 0.3, escena_sorteo, 1, ORO),
    (S['L12'] - 0.3, escena_finales, 3, ORO),
    (S['L13'] - 0.3, escena_pregunta, 3, ESM),
]


def cuadro(t):
    im = fondo().copy()
    cabecera(im, t)
    if t < 0.4:
        escena_portada(im)
        return im
    idx = 0
    for i, (t0, _, _, _) in enumerate(ESC):
        if t >= t0:
            idx = i
    t0, fn, act, colb = ESC[idx]
    if t < S['L15'] + 0.6:
        fn(im, t)
    if idx == 1:
        ap = [wt('L02', 'fechas') + 0.1 + i * 0.2 for i in range(4)]
        calendario(im, t, None, aparece=ap)
    elif idx >= 2 and fn is not escena_pregunta:
        calendario(im, t, act)
    if t >= S['L15'] - 0.2:
        escena_placa(im, t)
    dt = t - t0
    if idx >= 1 and colb and dt < 0.3:
        u = dt / 0.3
        d = ImageDraw.Draw(im, 'RGBA')
        x = int(W * (1 - eo(u)) * 1.2) - 100
        d.polygon([(x, 0), (x + 160, 0), (x + 60, H), (x - 100, H)], fill=hexc(colb, int(200 * (1 - u))))
    subtitulo(im, t)
    return im


def render_rango(i0, i1, out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(cuadro(i / FPS).convert('RGB').tobytes())
    p.stdin.close()
    p.wait()


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'preview':
        ts = [float(x) for x in sys.argv[2].split(',')]
        os.makedirs(CARP + '/prev', exist_ok=True)
        for t in ts:
            cuadro(t).convert('RGB').resize((540, 960), Image.LANCZOS).save(f'{CARP}/prev/p_{t:06.2f}.jpg', quality=85)
        print('ok')
    elif cmd == 'portada':
        cuadro(0.0).convert('RGB').save(CARP + '/portada.jpg', quality=93)
    elif cmd == 'parte':
        k, n = int(sys.argv[2]), int(sys.argv[3])
        N = int(TOTAL * FPS)
        a, b = k * N // n, (k + 1) * N // n
        render_rango(a, b, f'{CARP}/parte{k}.mp4')
        print('parte', k, 'lista')

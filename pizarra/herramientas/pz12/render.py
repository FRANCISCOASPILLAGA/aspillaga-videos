# -*- coding: utf-8 -*-
"""La Promesa de CocoGol, cap. 1 «La promesa» — La Pizarra del Hincha. 1080x1920, 30 fps, 90 s. Ficción.
Uso: python3 render.py preview t1,t2,... | portada | parte k n"""
import sys, os, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/sim3d/pz12')
from base12 import *  # noqa
from base12 import _cache

CARP = '/home/claude/sim3d/pz12'
TURQ = '#19C2B8'    # Coco
MOST = '#E0A526'    # rivales de la final
PAPA = '#3A2A22'
CREMA = '#F3E6C8'
NOCHE1, NOCHE2 = '#0B1026', '#1B1440'


def wtx(lid, pref, n=0, d=0.0):
    try:
        return wt(lid, pref, n) + d
    except KeyError:
        return S[lid] + d


# ---------------------------------------------------------------- fondos (más anchos para paneos)
WB = 1400


def skyline(d, y0, col, rnd, alto=(140, 300)):
    x = -20
    while x < WB:
        w = rnd.randint(110, 220)
        h = rnd.randint(*alto)
        d.rectangle([x, y0 - h, x + w, y0], fill=col)
        # calamina (techo inclinado)
        d.polygon([(x - 8, y0 - h), (x + w + 8, y0 - h - rnd.randint(-10, 22)), (x + w + 8, y0 - h + 10), (x - 8, y0 - h + 12)], fill=col)
        if rnd.random() < 0.5:  # ventana
            wx = x + rnd.randint(20, max(21, w - 60))
            d.rectangle([wx, y0 - h + 50, wx + 36, y0 - h + 92], fill=(255, 196, 110, 120))
        x += w + rnd.randint(-6, 10)


def fondo_tarde():
    def f():
        im = grad_v(WB, H, '#3B1E5A', '#F29B4C')
        d = ImageDraw.Draw(im, 'RGBA')
        # sol
        for r, a in [(260, 40), (190, 70), (130, 255)]:
            d.ellipse([WB * 0.62 - r, 900 - r, WB * 0.62 + r, 900 + r], fill=(255, 214, 120, a))
        rnd = random.Random(5)
        skyline(d, 1180, (74, 40, 60, 255), rnd, (160, 330))
        skyline(d, 1240, (48, 26, 40, 255), random.Random(9), (90, 220))
        # cancha de tierra
        g = grad_v(WB, H - 1240, '#B9814E', '#8A5A34')
        im.alpha_composite(g, (0, 1240))
        rnd = random.Random(2)
        for _ in range(900):
            x, y = rnd.uniform(0, WB), rnd.uniform(1245, H)
            d.point((x, y), fill=(70, 44, 24, 160))
        d.line([(0, 1300), (WB, 1300)], fill=(255, 245, 225, 110), width=4)
        return im
    return cached('f_tarde', f)


def fondo_noche():
    def f():
        im = grad_v(WB, H, NOCHE1, NOCHE2)
        d = ImageDraw.Draw(im, 'RGBA')
        rnd = random.Random(11)
        for _ in range(140):
            x, y = rnd.uniform(0, WB), rnd.uniform(0, 900)
            r = rnd.choice([1, 1, 2])
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(90, 220)))
        skyline(d, 1240, (16, 14, 34, 255), random.Random(9), (160, 360))
        g = grad_v(WB, H - 1240, '#2A2036', '#120E1C')
        im.alpha_composite(g, (0, 1240))
        return im
    return cached('f_noche', f)


def fondo_recuerdo():
    def f():
        im = fondo_tarde().copy()
        a = np.array(im).astype(np.float32)
        lum = a[..., :3].mean(axis=2, keepdims=True)
        a[..., :3] = np.clip(lum * np.array([1.15, 0.98, 0.78]) * 0.9, 0, 255)
        return Image.fromarray(a.astype(np.uint8), 'RGBA')
    return cached('f_rec', f)


class Capa:
    def __init__(self, im):
        self.im = im; self.l = Image.new('RGBA', im.size, (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.l)
    def __enter__(self):
        return self.d
    def __exit__(self, *a):
        self.im.alpha_composite(self.l)


def fondo_pan(base, t, t0, dur, desde=0.0, hasta=1.0):
    u = clamp((t - t0) / dur)
    x = int((WB - W) * (desde + (hasta - desde) * u))
    return base.crop((x, 0, x + W, H)).copy()


def polvo(im, t, n=40, y0=1180, y1=1500, col=(240, 210, 170)):
    with Capa(im) as d:
        rnd = random.Random(4)
        for i in range(n):
            x0, y, v, r = rnd.uniform(0, W), rnd.uniform(y0, y1), rnd.uniform(20, 60), rnd.uniform(2, 6)
            x = (x0 + t * v) % (W + 40) - 20
            yy = y + 10 * math.sin(t * 1.3 + i)
            d.ellipse([x - r, yy - r, x + r, yy + r], fill=col + (70,))


# ---------------------------------------------------------------- piezas
def pelota_parchada(r=70):
    def f():
        s = int(r * 2 + 8)
        im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = s / 2
        d.ellipse([c - r, c - r, c + r, c + r], fill=(238, 232, 220, 255), outline=(40, 30, 25, 255), width=4)
        for k in range(5):
            a = k * 2 * math.pi / 5 - math.pi / 2
            px, py = c + r * 0.55 * math.cos(a), c + r * 0.55 * math.sin(a)
            d.regular_polygon((px, py, r * 0.2), 5, fill=(40, 30, 25, 255))
        d.regular_polygon((c, c, r * 0.24), 5, fill=(40, 30, 25, 255))
        # cinta (parche)
        cinta = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cinta)
        cd.rectangle([c - r * 0.9, c - r * 0.16, c + r * 0.9, c + r * 0.16], fill=(170, 170, 178, 235))
        cinta = cinta.rotate(28, resample=Image.BICUBIC)
        mask = Image.new('L', (s, s), 0)
        ImageDraw.Draw(mask).ellipse([c - r, c - r, c + r, c + r], fill=255)
        im.paste(cinta, (0, 0), Image.composite(cinta.getchannel('A'), Image.new('L', (s, s), 0), mask))
        return im
    return cached(('pelota', r), f)


def nino(tipo='pie', h=460, col=TURQ):
    """Coco: silueta sin rostro; camiseta turquesa y short oscuro."""
    def f():
        base = silueta(tipo, '#1C1424', h)
        camis = silueta(tipo, col, h)
        m = Image.new('L', base.size, 0)
        ImageDraw.Draw(m).rectangle([0, int(h * 0.21), base.width, int(h * 0.56)], fill=255)
        base.paste(camis, (0, 0), Image.composite(camis.getchannel('A'), Image.new('L', base.size, 0), m))
        return base
    return cached(('nino', tipo, h, col), f)


def papa_sentado(h=520):
    def f():
        w = int(h * 0.9)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = hexc(PAPA)
        g = int(h * 0.075)
        # piedra
        d.ellipse([w * 0.12, h * 0.72, w * 0.88, h * 1.0], fill=(120, 112, 104, 255))
        d.ellipse([w * 0.18, h * 0.74, w * 0.6, h * 0.86], fill=(150, 142, 132, 255))

        def L(p, q, ww=g):
            d.line([p, q], fill=c, width=int(ww))
            for x, y in (p, q):
                d.ellipse([x - ww / 2, y - ww / 2, x + ww / 2, y + ww / 2], fill=c)
        cx = w * 0.45
        L((cx, h * 0.3), (cx + 6, h * 0.62), g * 1.8)               # torso
        L((cx + 6, h * 0.64), (cx + w * 0.26, h * 0.66))              # muslo
        L((cx + w * 0.26, h * 0.66), (cx + w * 0.28, h * 0.95))       # pierna
        L((cx, h * 0.34), (cx + w * 0.2, h * 0.2))                    # brazo que grita/llama
        L((cx + w * 0.2, h * 0.2), (cx + w * 0.26, h * 0.08))
        L((cx, h * 0.36), (cx + w * 0.16, h * 0.58))
        r = h * 0.075
        d.ellipse([cx - r, h * 0.2 - r, cx + r, h * 0.2 + r], fill=c)
        # gorra de trabajo
        d.chord([cx - r * 1.05, h * 0.2 - r * 1.25, cx + r * 1.05, h * 0.2 + r * 0.6], 180, 360, fill=(30, 70, 120, 255))
        return im
    return cached(('papa', h), f)


def piedra_vacia():
    def f():
        im = Image.new('RGBA', (520, 300), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([60, 120, 460, 290], fill=(120, 112, 104, 255))
        d.ellipse([100, 130, 330, 200], fill=(150, 142, 132, 255))
        return im
    return cached('piedra', f)


def camiseta(w=520, num=True, col=CREMA):
    def f():
        h = int(w * 1.0)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = hexc(col)
        pts = [(w * 0.3, 0), (w * 0.7, 0), (w, h * 0.18), (w * 0.86, h * 0.36), (w * 0.76, h * 0.3), (w * 0.76, h),
               (w * 0.24, h), (w * 0.24, h * 0.3), (w * 0.14, h * 0.36), (0, h * 0.18)]
        d.polygon(pts, fill=c, outline=(90, 70, 50, 255))
        d.arc([w * 0.36, -h * 0.1, w * 0.64, h * 0.12], 0, 180, fill=(90, 70, 50, 255), width=8)
        # manchas de vieja
        rnd = random.Random(3)
        for _ in range(14):
            x, y, r = rnd.uniform(w * 0.3, w * 0.7), rnd.uniform(h * 0.2, h * 0.9), rnd.uniform(8, 24)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 180, 140, 90))
        if num:
            f10 = F(ANTON, int(w * 0.42))
            d.text((w / 2, h * 0.58), '10', font=f10, fill=(30, 110, 110, 255), anchor='mm')
            bb = d.textbbox((w / 2, h * 0.58), '10', font=f10, anchor='mm')
            # puntadas (cosido a mano)
            for x in range(int(bb[0]) - 10, int(bb[2]) + 10, 22):
                d.line([(x, bb[1] - 14), (x + 11, bb[1] - 14)], fill=(150, 60, 40, 255), width=4)
                d.line([(x, bb[3] + 12), (x + 11, bb[3] + 12)], fill=(150, 60, 40, 255), width=4)
        return im
    return cached(('camiseta', w, num, col), f)


def foco(t):
    def f():
        im = Image.new('RGBA', (420, 900), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([196, 120, 214, 900], fill=(40, 40, 52, 255))
        d.line([(205, 130), (300, 110)], fill=(40, 40, 52, 255), width=10)
        d.polygon([(270, 112), (330, 112), (318, 136), (282, 136)], fill=(40, 40, 52, 255))
        return im
    return cached('foco', f)


def halo(im, cx, cy, r, t, col=(255, 210, 120)):
    k = 1 + 0.03 * math.sin(t * 9) + 0.02 * math.sin(t * 23)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for rr, a in [(r * 1.6, 30), (r * 1.1, 50), (r * 0.6, 90)]:
        rr *= k
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (a,))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(30)))


def zapatilla():
    def f():
        im = Image.new('RGBA', (300, 170), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(20, 60), (120, 40), (180, 80), (280, 100), (285, 140), (15, 140)], fill=(225, 225, 230, 255), outline=(40, 40, 50, 255))
        d.rectangle([15, 140, 286, 160], fill=(60, 60, 70, 255))
        d.ellipse([200, 100, 240, 130], fill=(40, 30, 25, 255))  # el hueco
        for x in range(70, 150, 22):
            d.line([(x, 52), (x + 16, 70)], fill=(40, 40, 50, 255), width=4)
        return im
    return cached('zapa', f)


def burbuja(txt, size=64, w=820):
    def f():
        fnt = F(ANTON, size)
        d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        lines = txt.split('\n')
        tw = max(d0.textlength(l, font=fnt) for l in lines)
        lh = size * 1.25
        bw, bh = int(tw + 90), int(lh * len(lines) + 60)
        im = Image.new('RGBA', (bw + 10, bh + 70), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([4, 4, bw, bh], radius=40, fill=(255, 255, 255, 255), outline=(17, 17, 17, 255), width=6)
        d.polygon([(bw * 0.25, bh - 3), (bw * 0.2, bh + 60), (bw * 0.4, bh - 3)], fill=(255, 255, 255, 255))
        d.line([(bw * 0.25, bh), (bw * 0.2, bh + 60), (bw * 0.4, bh)], fill=(17, 17, 17, 255), width=6)
        for i, l in enumerate(lines):
            d.text((bw / 2 + 2, 34 + lh * i + lh / 2), l, font=fnt, fill=(17, 17, 17, 255), anchor='mm')
        return im
    return cached(('burb', txt, size), f)


def cajon(abierto):
    def f():
        im = Image.new('RGBA', (640, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([20, 60, 620, 400], fill=(110, 70, 40, 255), outline=(60, 36, 20, 255), width=8)
        d.rectangle([60, 110, 580, 360], fill=(140, 92, 54, 255), outline=(60, 36, 20, 255), width=6)
        d.rounded_rectangle([270, 210, 370, 250], radius=14, fill=(220, 180, 90, 255))
        return im
    return cached(('cajon', abierto), f)


def estrella(r=60, col=(255, 212, 0, 255)):
    def f():
        s = r * 2 + 4
        im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r * 0.45
            pts.append((s / 2 + rr * math.cos(a), s / 2 + rr * math.sin(a)))
        d.polygon(pts, fill=col)
        return im
    return cached(('estr', r), f)


def muro_ladrillo():
    def f():
        im = Image.new('RGBA', (W, 760), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for fila in range(0, 760, 56):
            off = 0 if (fila // 56) % 2 == 0 else 60
            for x in range(-120 + off, W + 120, 120):
                tono = random.Random(x * 7 + fila).randint(-14, 14)
                d.rectangle([x + 3, fila + 3, x + 117, fila + 53], fill=(150 + tono, 72 + tono // 2, 52, 255))
        return im
    return cached('muro', f)


def spray(txt, col, size=230):
    def f():
        fnt = F(ANTON, size)
        a = texto_img(txt, fnt, hexc(col) if isinstance(col, str) else col, stroke=0, pad=30)
        g = a.filter(ImageFilter.GaussianBlur(6))
        im = Image.new('RGBA', (a.width, a.height + 90), (0, 0, 0, 0))
        im.alpha_composite(g)
        im.alpha_composite(a)
        d = ImageDraw.Draw(im)
        rnd = random.Random(len(txt))
        c = hexc(col) if isinstance(col, str) else col
        for _ in range(6):  # chorreados
            x = rnd.uniform(a.width * 0.1, a.width * 0.9)
            y = a.height * rnd.uniform(0.7, 0.85)
            d.line([(x, y), (x, y + rnd.uniform(30, 80))], fill=c, width=8)
        return im
    return cached(('spray', txt, col, size), f)


def pizarra_marcador():
    def f():
        im = Image.new('RGBA', (860, 520), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 859, 519], radius=30, fill=(28, 48, 40, 255), outline=(120, 84, 50, 255), width=18)
        d.text((430, 90), 'FINAL DEL BARRIO', font=F(ANTON, 64), fill=(240, 240, 230, 255), anchor='mm')
        d.text((430, 155), 'SÁBADO', font=F(POP_B, 38), fill=(240, 240, 230, 200), anchor='mm')
        d.text((430, 320), '1  –  1', font=F(ANTON, 170), fill=(255, 255, 255, 255), anchor='mm')
        return im
    return cached('marcador_tiza', f)


def hombre_gorra(h=380):
    def f():
        im = silueta('pie', '#15151C', h)
        d = ImageDraw.Draw(im)
        cx, cy, r = im.width / 2, h * 0.12, h * 0.085
        d.chord([cx - r * 1.1, cy - r * 1.3, cx + r * 1.1, cy + r * 0.5], 180, 360, fill=(15, 15, 22, 255))
        d.rectangle([cx, cy - r * 0.2, cx + r * 1.9, cy + r * 0.1], fill=(15, 15, 22, 255))  # visera
        # libreta
        d.rectangle([cx + h * 0.06, h * 0.42, cx + h * 0.2, h * 0.55], fill=(240, 236, 220, 255))
        return im
    return cached(('hombre', h), f)


def arco_frente(w=760):
    def f():
        h = int(w * 0.42)
        im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for x in range(20, w, 30):
            d.line([(x, 20), (x, h)], fill=(255, 255, 255, 70), width=2)
        for y in range(30, h, 30):
            d.line([(20, y), (w, y)], fill=(255, 255, 255, 70), width=2)
        d.rectangle([10, 10, w + 10, 24], fill=(245, 245, 245, 255))
        d.rectangle([10, 10, 24, h + 10], fill=(245, 245, 245, 255))
        d.rectangle([w - 4, 10, w + 10, h + 10], fill=(245, 245, 245, 255))
        return im
    return cached(('arco', w), f)


def icono_reloj(s=110):
    def f():
        im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([8, 16, s - 8, s - 4], fill=(255, 255, 255, 255), outline=(17, 17, 17, 255), width=6)
        d.rectangle([s / 2 - 8, 0, s / 2 + 8, 16], fill=(17, 17, 17, 255))
        d.line([(s / 2, s / 2 + 6), (s / 2, s * 0.32)], fill=(214, 64, 43, 255), width=6)
        d.line([(s / 2, s / 2 + 6), (s * 0.68, s / 2 + 6)], fill=(17, 17, 17, 255), width=6)
        return im
    return cached(('reloj', s), f)


def etiqueta(txt, size=44, fg=(17, 17, 17, 255), bg=AMA, borde=None):
    return cached(('etq', txt, size, fg, bg), lambda: pill_img(txt, F(ANTON, size), fg, bg, padx=26, pady=12, borde=borde))


def titulo(txt, size=120, col=BLANCO, stroke=7):
    return cached(('tit', txt, size, col), lambda: texto_img(txt, F(ANTON, size), hexc(col) if isinstance(col, str) else col, stroke=stroke))


# ---------------------------------------------------------------- cabecera propia
def cabecera_cg(im, t):
    marca = cached('marca', lambda: texto_img('LA PIZARRA DEL HINCHA', F(ANTON, 44), AMA, stroke=3))
    im.alpha_composite(marca, (40, 50))
    chip = cached('chip_cg', lambda: pill_img('FICCIÓN · CAP. 1', F(POP_B, 28), BLANCO, (0, 0, 0, 90), padx=22, pady=10,
                                             borde=(255, 255, 255, 140)))
    im.alpha_composite(chip, (W - 40 - chip.width, 52))


def banner_guarda(im, t):
    """«Guarda este video» desde el primer segundo, arriba."""
    if t > S['L02'] - 0.2:
        return
    el = cached('guarda', lambda: _guarda())
    a = 1.0 if t < S['L02'] - 0.5 else clamp((S['L02'] - 0.2 - t) / 0.3)
    k = 1 + 0.03 * math.sin(t * 6)
    pegar(im, el, W / 2, 230, k=k, alpha=a)


def _guarda():
    p = pill_img('      GUARDA ESTE VIDEO', F(ANTON, 58), (17, 17, 17, 255), AMA, padx=34, pady=14)
    p.alpha_composite(icono_guardar(58, (17, 17, 17, 255)), (30, (p.height - 58) // 2))
    return p


# ---------------------------------------------------------------- escenas
def esc_portada(im, t):
    im.alpha_composite(fondo_pan(fondo_tarde(), 0, 0, 1, 0.3, 0.3))
    pegar(im, nino('patea', 620), 430, 1060)
    pegar(im, pelota_parchada(62), 700, 1140)
    pegar(im, titulo('LA PROMESA', 150, BLANCO), W / 2, 430)
    pegar(im, titulo('DE COCOGOL', 168, TURQ, 8), W / 2, 600)
    pegar(im, etiqueta('CAPÍTULO 1 · LA PROMESA', 48), W / 2, 760)
    pegar(im, _guarda_c(), W / 2, 250)


def _guarda_c():
    return cached('guarda', _guarda)


def esc_gancho(im, t):
    im.alpha_composite(fondo_pan(fondo_tarde(), t, 0, S['L02'], 0.0, 0.5))
    polvo(im, t)
    # Coco amaga y patea hacia la derecha (hacia el arco del fondo)
    x = 260 + 300 * eo((t - 0.4) / 5.5)
    tipo = 'patea' if (t - 0.4) % 1.2 < 0.5 else 'pie'
    pegar(im, nino(tipo, 560), x, 1020)
    pegar(im, pelota_parchada(55).rotate(-t * 300, resample=Image.BICUBIC), x + 190, 1150 - 30 * abs(math.sin(t * 3)))
    tp = wtx('L01', 'promesa', d=-0.1)
    pop(im, titulo('UNA PROMESA…', 120, AMA), W / 2, 470, t, tp)
    tn = wtx('L01', 'nadie', d=-0.1)
    pop(im, titulo('NADIE LO ESPERABA', 96, BLANCO), W / 2, 620, t, tn)


def esc_titulo(im, t):
    im.alpha_composite(fondo_pan(fondo_noche(), t, S['L02'], 6, 0.6, 0.4))
    halo(im, W / 2, 620, 300, t, (25, 194, 184))
    t0 = S['L02'] - 0.15
    pop(im, titulo('LA PROMESA', 150, BLANCO), W / 2, 420, t, t0)
    pop(im, titulo('DE COCOGOL', 176, TURQ, 8), W / 2, 600, t, t0 + 0.15)
    tc = wtx('L02', 'capítulo', d=-0.1)
    pop(im, etiqueta('CAPÍTULO 1 · LA PROMESA', 50), W / 2, 780, t, tc)
    tf = wtx('L02', 'ficción', d=-0.1)
    pop(im, cached('ficc', lambda: pill_img('Ficción inspirada en un sueño de verdad', F(POP_B, 36), BLANCO, (0, 0, 0, 160), padx=26, pady=12,
                                             borde=(255, 255, 255, 150))), W / 2, 900, t, tf)
    pegar(im, pelota_parchada(60).rotate(t * 90, resample=Image.BICUBIC), W / 2, 1120 + 12 * math.sin(t * 3))


def esc_barrio(im, t):
    t0 = S['L03'] - 0.3
    im.alpha_composite(fondo_pan(fondo_tarde(), t, t0, E['L03'] - t0, 1.0, 0.2))
    polvo(im, t, 60)
    # Coco conduce de izquierda a derecha (ataca el arco de la derecha)
    u = clamp((t - wtx('L03', 'juega')) / 4.0)
    x = -120 + 900 * u
    if t >= wtx('L03', 'juega', d=-0.3):
        tipo = 'pie' if int(t * 4) % 2 else 'camina'
        pegar(im, nino(tipo, 520), x, 1040)
        pegar(im, pelota_parchada(50).rotate(-t * 400, resample=Image.BICUBIC), x + 150, 1185)
    # arco de palos al fondo a la derecha
    pegar(im, cached('arquito', lambda: _arquito()), 930, 1110)
    desliza(im, etiqueta('📍 JOSÉ LEONARDO ORTIZ · CHICLAYO'.replace('📍 ', ''), 46), W / 2, 330, t, t0 + 0.1)
    tc = wtx('L03', 'canchita', d=-0.1)
    pop(im, cached('tierra', lambda: pill_img('canchita de tierra, polvo y calaminas', F(POP_B, 36), BLANCO, (0, 0, 0, 170), padx=24, pady=12)),
        W / 2, 430, t, tc)
    tj = wtx('L03', 'jorge', d=-0.1)
    pop(im, titulo('JORGE VALDERRAMA MUÑOZ', 84, BLANCO, 5), W / 2, 560, t, tj)
    tco = wtx('L03', 'coco', d=-0.1)
    pop(im, titulo('«COCO»', 150, TURQ, 8), W / 2, 710, t, tco)


def _arquito():
    im = Image.new('RGBA', (260, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(20, 190), (20, 20), (240, 20), (240, 190)], fill=(230, 220, 200, 255), width=10)
    return im


def esc_detalles(im, t):
    im.alpha_composite(fondo_pan(fondo_tarde(), t, S['L04'] - 0.3, 5, 0.2, 0.35))
    polvo(im, t, 30)
    with Capa(im) as d:
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, 90))
    pop(im, titulo('10 AÑOS', 160, AMA), W / 2, 340, t, wtx('L04', 'diez', d=-0.1))
    tz = wtx('L04', 'zapatillas', d=-0.1)
    pop(im, zapatilla(), 290, 660, t, tz)
    pop(im, etiqueta('ZAPATILLAS ROTAS', 44, BLANCO, (0, 0, 0, 200), AMA), 290, 820, t, tz + 0.1)
    tp = wtx('L04', 'pelota', d=-0.1)
    if t >= tp:
        pop(im, pelota_parchada(110).rotate(math.sin(t * 2) * 12, resample=Image.BICUBIC), 790, 650, t, tp)
    pop(im, etiqueta('PELOTA CON CINTA', 44, BLANCO, (0, 0, 0, 200), AMA), 790, 820, t, tp + 0.1)


def esc_papa(im, t):
    t0 = S['L05'] - 0.3
    im.alpha_composite(fondo_pan(fondo_tarde(), t, t0, E['L05'] - t0, 0.75, 0.55))
    polvo(im, t, 30)
    # papá a la izquierda en su piedra; Coco al fondo a la derecha
    ent = eo((t - t0) / 0.6)
    pegar(im, papa_sentado(560), 300 - 200 * (1 - ent), 1010)
    levanta = t > wtx('L05', 'cabeza', d=0.1)
    pegar(im, nino('celebra' if levanta else 'camina', 380), 820, 1030)
    pegar(im, pelota_parchada(36), 900, 1200)
    pop(im, etiqueta('CADA TARDE', 50), W / 2, 330, t, t0 + 0.1)
    tg = wtx('L05', 'coco', d=-0.15)
    if t >= tg:
        pop(im, burbuja('¡COCO, LEVANTA\nLA CABEZA!', 72), 560, 560, t, tg)


def esc_sueno(im, t):
    t0 = S['L06'] - 0.3
    im.alpha_composite(fondo_pan(fondo_recuerdo(), t, t0, 8, 0.1, 0.25))
    with Capa(im) as d:
        d.rectangle([0, 0, W, H], fill=(30, 18, 8, 110))
    pop(im, etiqueta('EL SUEÑO DEL PAPÁ', 52, (17, 17, 17, 255), CREMA), W / 2, 320, t, t0 + 0.1)
    ts = wtx('L06', 'soñó', d=-0.1)
    tt = wtx('L06', 'trabajar', d=-0.1)
    tc = wtx('L06', 'cajón', d=-0.6)
    # el papá de joven (silueta) con la pelota, luego se va a trabajar
    if t < tt + 0.3:
        pop(im, cached('papa_joven', lambda: silueta('patea', PAPA, 520)), W / 2, 800, t, t0 + 0.2)
    else:
        u = eo((t - tt - 0.3) / 1.2)
        pegar(im, cached('papa_camina', lambda: silueta('camina', PAPA, 520)), W / 2 - 500 * u, 800, alpha=1 - u)
    if t >= tt:
        pop(im, etiqueta('A TRABAJAR DESDE CHICO', 46, BLANCO, (0, 0, 0, 200), CREMA), W / 2, 440, t, tt)
    # estrella (el sueño) que baja al cajón
    if t >= ts:
        u = eo((t - tc) / 0.8) if t >= tc else 0
        y = 640 + 360 * u
        pop(im, estrella(70), W / 2 + 260 * (1 - u), y, t, ts)
    if t >= tc - 0.4:
        pop(im, cajon(False), W / 2, 1120, t, tc - 0.4)
        if t > tc + 0.8:
            d = ImageDraw.Draw(im)
            # tapa que se cierra
            v = eo((t - tc - 0.8) / 0.4)
            d.rectangle([W / 2 - 300, 1020 + DY, W / 2 - 300 + 600 * v, 1080 + DY], fill=(90, 56, 30, 255))


def esc_camiseta(im, t):
    t0 = S['L07'] - 0.3
    im.alpha_composite(fondo_pan(fondo_noche(), t, t0, 6.5, 0.2, 0.32))
    halo(im, 880, 330, 220, t)
    pegar(im, foco(t), 820, 780)
    pop(im, etiqueta('UNA NOCHE, BAJO EL FOCO DEL PASAJE', 42, BLANCO, (0, 0, 0, 180), (255, 210, 120, 255)), W / 2, 300, t, t0 + 0.1)
    tc = wtx('L07', 'camiseta', d=-0.1)
    if t >= tc:
        num = t >= wtx('L07', 'diez', d=-0.1)
        k = 1 + 0.02 * math.sin(t * 2)
        pop(im, camiseta(560, num), 470, 820, t, tc)
        if num:
            pegar(im, camiseta(560, True), 470, 820, k=k)
    th = wtx('L07', 'cosido', d=-0.1)
    pop(im, etiqueta('COSIDO A MANO', 46), 470, 1200, t, th)


def esc_frase(im, t):
    t0 = S['L08'] - 0.3
    im.alpha_composite(fondo_pan(fondo_noche(), t, t0, 5.5, 0.32, 0.4))
    halo(im, W / 2, 900, 260, t)
    pegar(im, camiseta(400, True), W / 2, 980 + 8 * math.sin(t * 2))
    pop(im, burbuja('«ESTA CAMISETA NUNCA\nPISÓ UN ESTADIO»', 66), W / 2, 450, t, t0 + 0.1)
    tq = wtx('L08', 'quizá', d=-0.1)
    pop(im, titulo('QUIZÁ TÚ LA LLEVES', 96, AMA), W / 2, 1250, t, tq)


def esc_promesa(im, t):
    t0 = S['L09'] - 0.3
    im.alpha_composite(fondo_pan(fondo_noche(), t, t0, 6, 0.45, 0.6))
    # estadio a lo lejos con luces (silueta genérica)
    te = wtx('L09', 'estadio', d=-0.2)
    if t >= te:
        a = int(220 * clamp((t - te) / 0.5))
        with Capa(im) as d:
            d.polygon([(560, 1180), (1080, 1180), (1060, 1060), (580, 1060)], fill=(60, 60, 90, a))
            for x in (600, 1040):
                d.rectangle([x - 6, 880, x + 6, 1070], fill=(80, 80, 110, a))
        for x in (600, 1040):
            halo(im, x, 880, 80, t, (255, 255, 230))
    # Coco abraza la camiseta
    halo(im, 380, 900, 260, t, (255, 210, 120))
    pegar(im, nino('pie', 600), 380, 960)
    pegar(im, camiseta(240, True), 380, 900)
    tp = wtx('L09', 'promete', d=-0.1)
    pop(im, burbuja('PAPÁ, UN DÍA VAS A\nGRITAR MI GOL', 62), 600, 420, t, tp)
    tl = wtx('L09', 'prometo', d=-0.15)
    if t >= tl:
        k = 1 + 0.05 * math.sin((t - tl) * 8)
        pop(im, titulo('TE LO PROMETO', 140, TURQ, 8), W / 2, 1240, t, tl)
        if t > tl + 0.4:
            pegar(im, titulo('TE LO PROMETO', 140, TURQ, 8), W / 2, 1240, k=k)


def esc_apodo(im, t):
    t0 = S['L10'] - 0.3
    im.alpha_composite(fondo_pan(fondo_tarde(), t, t0, 5, 0.5, 0.6))
    muro = muro_ladrillo()
    im.alpha_composite(muro, (0, 380))
    tc = wtx('L10', 'coco', d=-0.1)
    pop(im, spray('COCO', '#FFFFFF', 190), W / 2 - 215, 700, t, tc)
    tg = wtx('L10', 'cocogol', d=-0.1)
    if t >= tg:
        # «GOL» con spray amarillo, se va «pintando»
        el = spray('GOL', AMA, 190)
        u = clamp((t - tg) / 0.5)
        part = el.crop((0, 0, max(1, int(el.width * u)), el.height))
        im.alpha_composite(part, (int(W / 2 + 235 - el.width / 2), int(700 + DY - el.height / 2 + 20)))
        pop(im, etiqueta('DESDE ESE DÍA', 46), W / 2, 330, t, t0 + 0.1)
    else:
        pop(im, etiqueta('DESDE ESE DÍA', 46), W / 2, 330, t, t0 + 0.1)


def esc_final(im, t):
    t0 = S['L11'] - 0.3
    im.alpha_composite(fondo_pan(fondo_tarde(), t, t0, 3.5, 0.8, 0.7))
    with Capa(im) as d:
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, 80))
    pop(im, pizarra_marcador(), W / 2, 720, t, t0 + 0.1)
    tt = wtx('L11', 'todo', d=-0.1)
    pop(im, titulo('TODO CAMBIÓ', 130, AMA), W / 2, 1150, t, tt)


def esc_arco(im, t):
    t0 = S['L12'] - 0.3
    # vista desde atrás de Coco, que ataca el arco del fondo (hacia arriba en pantalla)
    im.alpha_composite(fondo_pan(fondo_tarde(), t, t0, 9, 0.4, 0.45))
    ImageDraw.Draw(im).polygon([(0, 1240), (W, 1240), (W, H), (0, H)], fill=(150, 100, 60, 255))
    z = 1 + 0.12 * clamp((t - t0) / 9)
    pegar(im, arco_frente(int(620 * z)), W / 2, 1000)
    # rival de mostaza tirado, el arquero de mostaza oscuro
    pegar(im, cached('arquero', lambda: silueta('pie', '#8C5A12', 230)), W / 2 + 40, 1060)
    u = clamp((t - t0) / 6)
    pegar(im, nino('pie', int(470 + 40 * u)), W / 2 - 60, 1330 - 60 * u)
    pegar(im, pelota_parchada(36), W / 2 + 30, 1420 - 140 * u)
    pop(im, etiqueta('ÚLTIMO MINUTO', 50), W / 2, 310, t, t0 + 0.1)
    pop(im, icono_reloj(120), 200, 310, t, t0 + 0.2)
    tl = wtx('L12', 'ladrillos', d=-0.4)
    if t >= tl:
        v = eo((t - tl) / 0.5)
        # tribuna de ladrillos a la derecha con el hombre de gorra
        tri = cached('tri', lambda: muro_ladrillo().crop((0, 0, 360, 260)))
        im.alpha_composite(tri, (int(W - 360 * v), 560))
        pegar(im, hombre_gorra(330), W - 180 * v, 520)
    th = wtx('L12', 'hombre', d=-0.1)
    pop(im, etiqueta('¿QUIÉN ES?', 46, BLANCO, (0, 0, 0, 210), AMA), W - 200, 780, t, th)
    tcr = wtx('L12', 'cronómetro', d=-0.1)
    pop(im, icono_reloj(90), W - 300, 400, t, tcr)
    tlb = wtx('L12', 'libreta', d=-0.1)
    pop(im, cached('libreta', lambda: pill_img('anota algo…', F(POP_B, 36), (17, 17, 17, 255), CREMA, padx=22, pady=10)), W - 210, 880, t, tlb)


def esc_misterio(im, t):
    t0 = S['L13'] - 0.3
    im.alpha_composite(fondo_pan(fondo_noche(), t, t0, 5, 0.6, 0.66))
    tq = wtx('L13', 'quién', d=-0.15)
    if t >= tq:
        halo(im, 300, 780, 230, t, (120, 160, 255))
    pop(im, hombre_gorra(420), 300, 820, t, tq)
    pop(im, titulo('?', 220, AMA), 300, 470, t, tq + 0.1)
    tp = wtx('L13', 'piedra', d=-0.2)
    if t >= tp:
        halo(im, 780, 1000, 220, t, (255, 236, 200))
        pop(im, piedra_vacia(), 780, 1060, t, tp)
        pop(im, titulo('¿Y SU PAPÁ?', 110, BLANCO), 760, 760, t, wtx('L13', 'vacía', d=-0.2))


def esc_placa(im, t):
    t0 = S['L14'] - 0.3
    im.alpha_composite(fondo_pan(fondo_noche(), t, t0, 8, 0.66, 0.8))
    with Capa(im) as d:
        d.rectangle([0, 0, W, H], fill=(5, 10, 25, 120))
    pop(im, titulo('MAÑANA:', 96, BLANCO), W / 2, 300, t, t0 + 0.1)
    pop(im, titulo('CAPÍTULO 2', 140, TURQ, 8), W / 2, 430, t, t0 + 0.25)
    tr = t0 + 0.4
    for i, (ic, tx) in enumerate([('g', 'Guárdalo'), ('e', 'Envíalo'), ('s', 'Síguenos')]):
        el = cached(('ic', ic), lambda ic=ic, tx=tx: icono_txt(ic, tx))
        pop(im, el, 240 + i * 300, 640, t, tr + i * 0.15)
    pop(im, cached('pata', lambda: pill_img('al pata que también tuvo un sueño', F(POP_B, 38), BLANCO, (0, 0, 0, 200), padx=24, pady=12, borde=AMA)),
        W / 2, 800, t, wtx('L14', 'pata', d=-0.1))
    tm = S['L15'] - 0.4
    pop(im, titulo('LA PIZARRA', 150, AMA), W / 2, 960, t, tm)
    pop(im, titulo('DEL HINCHA', 150, AMA), W / 2, 1110, t, tm + 0.12)
    ts = wtx('L14', 'síguenos', d=-0.1)
    if t >= ts:
        b = cached('btn', btn_seguir)
        pop(im, b, W / 2, 1290, t, ts)
        if t > ts + 0.4:
            pegar(im, b, W / 2, 1290, k=1 + 0.04 * math.sin((t - ts) * 7))
    pegar(im, pelota_parchada(44).rotate(-t * 200, resample=Image.BICUBIC), -60 + (t - t0) * 150, 1530)


ESC = [
    (0.0, esc_gancho),
    (S['L02'] - 0.15, esc_titulo),
    (S['L03'] - 0.3, esc_barrio),
    (S['L04'] - 0.3, esc_detalles),
    (S['L05'] - 0.3, esc_papa),
    (S['L06'] - 0.3, esc_sueno),
    (S['L07'] - 0.3, esc_camiseta),
    (S['L08'] - 0.3, esc_frase),
    (S['L09'] - 0.3, esc_promesa),
    (S['L10'] - 0.3, esc_apodo),
    (S['L11'] - 0.3, esc_final),
    (S['L12'] - 0.3, esc_arco),
    (S['L13'] - 0.3, esc_misterio),
    (S['L14'] - 0.3, esc_placa),
]
BARRIDO = [TURQ, '#FFD400', CREMA]


def cuadro(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    if t < 0.4:
        esc_portada(im, t)
        cabecera_cg(im, t)
        return im
    idx = max(i for i, (t0, _) in enumerate(ESC) if t >= t0)
    t0, fn = ESC[idx]
    fn(im, t)
    cabecera_cg(im, t)
    banner_guarda(im, t)
    dt = t - t0
    if idx >= 1 and dt < 0.3:
        u = dt / 0.3
        x = int(W * (1 - eo(u)) * 1.2) - 100
        with Capa(im) as d:
            d.polygon([(x, 0), (x + 160, 0), (x + 60, H), (x - 100, H)], fill=hexc(BARRIDO[idx % 3], int(200 * (1 - u))))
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
        os.makedirs(CARP + '/prev', exist_ok=True)
        for t in [float(x) for x in sys.argv[2].split(',')]:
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

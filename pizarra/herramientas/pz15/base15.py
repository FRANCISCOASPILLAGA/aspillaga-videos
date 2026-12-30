# -*- coding: utf-8 -*-
"""Video 2D (molde infografía) «Los 5 Mundiales del Perú» — La Pizarra del Hincha. 1080x1920, 30 fps, 90 s.
Uso: python3 render.py preview t1,t2,...  |  python3 render.py video"""
import sys, os, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/sim3d')
sys.path.insert(0, '/home/claude/sim3d/pz2d')
from pz2d import F, ANTON, POP_B, POP_M, POP_SB, hexc, grad_v

W, H, FPS, TOTAL = 1080, 1920, 30, 90.0
CARP = '/home/claude/sim3d/pz15'
TM = json.load(open(CARP + '/tiempos.json'))
S, E, WTS, SUBS = TM['T'], TM['TE'], TM['WT'], TM['SUBS']
AMA = (255, 212, 0, 255)
BLANCO = (255, 255, 255, 255)
ORO = '#FFC83D'
PIZ = '#8FA3B8'
ERA = {'1930': '#D9A55B', '1970': '#FF7A2F', '1978': '#47B8FF', '1982': '#3DDC97', '2018': '#FF4FA3'}
ANIOS = ['1930', '1970', '1978', '1982', '2018']


def wt(lid, pref, n=0):
    k = 0
    for w, t in WTS[lid]:
        if w.lower().strip('¿?¡!.,:;«»').startswith(pref.lower()):
            if k == n:
                return t
            k += 1
    raise KeyError((lid, pref))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def eo(x):  # ease out cubic
    x = clamp(x)
    return 1 - (1 - x) ** 3


def back(x):  # ease out back (pop)
    x = clamp(x)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


# ---------------------------------------------------------------- dibujo de piezas (se cachean)
_cache = {}


def cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def texto_img(t, font, fill, stroke=0, stroke_fill=(0, 0, 0, 255), pad=10):
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bb = d0.textbbox((0, 0), t, font=font, stroke_width=stroke)
    im = Image.new('RGBA', (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), t, font=font, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


def pill_img(t, font, fg, bg, padx=28, pady=14, borde=None):
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bb = d0.textbbox((0, 0), t, font=font)
    w, h = bb[2] - bb[0] + 2 * padx, bb[3] - bb[1] + 2 * pady
    im = Image.new('RGBA', (w + 6, h + 6), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([3, 3, w + 2, h + 2], radius=h / 2, fill=bg, outline=borde, width=3 if borde else 0)
    d.text((3 + padx - bb[0], 3 + pady - bb[1]), t, font=font, fill=fg)
    return im


def bandera(nombre, w=132, h=88):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def vert(cols):
        k = len(cols)
        for i, c in enumerate(cols):
            d.rectangle([i * w / k, 0, (i + 1) * w / k, h], fill=c)

    def hor(cols):
        k = len(cols)
        for i, c in enumerate(cols):
            d.rectangle([0, i * h / k, w, (i + 1) * h / k], fill=c)

    def estrella(cx, cy, r, col, puntas=5, outline=False, ancho=3):
        pts = []
        for i in range(puntas * 2):
            a = -math.pi / 2 + i * math.pi / puntas
            rr = r if i % 2 == 0 else r * 0.42
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        if outline:
            d.line(pts + [pts[0]], fill=col, width=ancho)
        else:
            d.polygon(pts, fill=col)

    if nombre == 'peru':
        vert(['#D91023', '#FFFFFF', '#D91023'])
    elif nombre == 'rumania':
        vert(['#002B7F', '#FCD116', '#CE1126'])
    elif nombre == 'uruguay':
        for i in range(9):
            d.rectangle([0, i * h / 9, w, (i + 1) * h / 9], fill='#FFFFFF' if i % 2 == 0 else '#0038A8')
        cs = h * 5 / 9
        d.rectangle([0, 0, cs, cs], fill='#FFFFFF')
        r = cs * 0.3
        d.ellipse([cs / 2 - r, cs / 2 - r, cs / 2 + r, cs / 2 + r], fill='#FCD116', outline='#7B3F00', width=1)
    elif nombre == 'bulgaria':
        hor(['#FFFFFF', '#00966E', '#D62612'])
    elif nombre == 'marruecos':
        d.rectangle([0, 0, w, h], fill='#C1272D')
        estrella(w / 2, h / 2 + 2, h * 0.3, '#006233', outline=True, ancho=max(2, int(h * 0.05)))
    elif nombre == 'brasil':
        d.rectangle([0, 0, w, h], fill='#009C3B')
        m = h * 0.12
        d.polygon([(w / 2, m), (w - m, h / 2), (w / 2, h - m), (m, h / 2)], fill='#FFDF00')
        r = h * 0.24
        d.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill='#002776')
    elif nombre == 'holanda':
        hor(['#AE1C28', '#FFFFFF', '#21468B'])
    elif nombre == 'escocia':
        d.rectangle([0, 0, w, h], fill='#0065BD')
        a = max(4, int(h * 0.17))
        d.line([(0, 0), (w, h)], fill='#FFFFFF', width=a)
        d.line([(0, h), (w, 0)], fill='#FFFFFF', width=a)
    elif nombre == 'iran':
        hor(['#239F40', '#FFFFFF', '#DA0000'])
    elif nombre == 'camerun':
        vert(['#007A5E', '#CE1126', '#FCD116'])
        estrella(w / 2, h / 2, h * 0.17, '#FCD116')
    elif nombre == 'italia':
        vert(['#009246', '#FFFFFF', '#CE2B37'])
    elif nombre == 'polonia':
        hor(['#FFFFFF', '#DC143C'])
    elif nombre == 'australia':
        d.rectangle([0, 0, w, h], fill='#012169')
        cw, ch = w / 2, h / 2
        d.line([(0, 0), (cw, ch)], fill='#FFFFFF', width=max(3, int(h * 0.09)))
        d.line([(0, ch), (cw, 0)], fill='#FFFFFF', width=max(3, int(h * 0.09)))
        d.line([(0, 0), (cw, ch)], fill='#C8102E', width=max(1, int(h * 0.03)))
        d.line([(0, ch), (cw, 0)], fill='#C8102E', width=max(1, int(h * 0.03)))
        d.rectangle([cw / 2 - h * 0.06, 0, cw / 2 + h * 0.06, ch], fill='#FFFFFF')
        d.rectangle([0, ch / 2 - h * 0.06, cw, ch / 2 + h * 0.06], fill='#FFFFFF')
        d.rectangle([cw / 2 - h * 0.035, 0, cw / 2 + h * 0.035, ch], fill='#C8102E')
        d.rectangle([0, ch / 2 - h * 0.035, cw, ch / 2 + h * 0.035], fill='#C8102E')
        estrella(cw / 2, h * 0.76, h * 0.13, '#FFFFFF', puntas=7)
        for (fx, fy, fr) in [(0.75, 0.22, 0.06), (0.62, 0.48, 0.06), (0.88, 0.42, 0.06), (0.75, 0.82, 0.07), (0.81, 0.56, 0.035)]:
            estrella(w * fx, h * fy, h * fr, '#FFFFFF', puntas=7 if fr > 0.04 else 5)
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=10, fill=255)
    out = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0))
    sh = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([6, 6, w + 6, h + 6], radius=10, fill=(0, 0, 0, 140))
    out.alpha_composite(sh)
    im.putalpha(m)
    out.alpha_composite(im, (2, 2))
    ImageDraw.Draw(out).rounded_rectangle([2, 2, w + 1, h + 1], radius=10, outline=(255, 255, 255, 230), width=3)
    return out


NOMBRE = {'rumania': 'RUMANIA', 'uruguay': 'URUGUAY', 'bulgaria': 'BULGARIA', 'marruecos': 'MARRUECOS', 'brasil': 'BRASIL',
          'holanda': 'HOLANDA', 'escocia': 'ESCOCIA', 'iran': 'IRÁN', 'camerun': 'CAMERÚN', 'italia': 'ITALIA',
          'polonia': 'POLONIA', 'australia': 'AUSTRALIA'}


def marcador(rival, gp, gr, acento, ancho=960, alto=150, nota=None):
    """Placa de marcador: [bandera] PERÚ  gp – gr  RIVAL [bandera] (el nombre se ajusta al espacio)"""
    im = Image.new('RGBA', (ancho, alto + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    aw = ancho - 7
    d.rounded_rectangle([6, 10, ancho - 1, alto + 11], radius=28, fill=(0, 0, 0, 120))
    d.rounded_rectangle([0, 0, aw, alto], radius=28, fill=(8, 14, 34, 240), outline=hexc(acento), width=5)
    fw, fh = (108, 72) if alto >= 140 else (96, 64)
    im.alpha_composite(bandera('peru', fw, fh), (22, int(alto / 2 - fh / 2 - 4)))
    im.alpha_composite(bandera(rival, fw, fh), (aw - 22 - fw - 8, int(alto / 2 - fh / 2 - 4)))
    cx = aw / 2
    bw = 100 if alto < 160 else 118
    caja = [cx - bw, 16, cx + bw, alto - 16]
    d.rounded_rectangle(caja, radius=18, fill=hexc(acento))
    d.text((cx, alto / 2 + 2), f'{gp} – {gr}', font=F(ANTON, int(alto * 0.5)), fill=(10, 10, 20, 255), anchor='mm')
    x_izq = 22 + fw + 18
    x_der = aw - 22 - fw - 8 - 16
    disp_izq = caja[0] - 14 - x_izq
    disp_der = x_der - (caja[2] + 14)
    for nom, xa, disp, anc in [('PERÚ', x_izq, disp_izq, 'lm'), (NOMBRE[rival], x_der, disp_der, 'rm')]:
        sz = 56
        while sz > 30 and d.textlength(nom, font=F(ANTON, sz)) > disp:
            sz -= 2
        d.text((xa, alto / 2), nom, font=F(ANTON, sz), fill=BLANCO, anchor=anc)
    return im


def silueta(tipo, col, h=420):
    """Siluetas genéricas (sin rostro): 'camina', 'arbitro', 'celebra', 'patea', 'pie'."""
    w = int(h * 0.8)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = hexc(col) if isinstance(col, str) else col
    g = h * 0.085

    def L(p, q, ww=g):
        d.line([p, q], fill=c, width=int(ww))
        for x, y in (p, q):
            d.ellipse([x - ww / 2, y - ww / 2, x + ww / 2, y + ww / 2], fill=c)

    cx = w / 2
    cab = (cx, h * 0.12)
    hom = (cx, h * 0.27)
    cad = (cx, h * 0.55)
    if tipo == 'camina':  # cabizbajo, se va
        cab = (cx + h * 0.03, h * 0.15)
        L((cx, h * 0.28), (cx - h * 0.02, h * 0.55), g * 1.5)
        L((cx, h * 0.3), (cx - h * 0.1, h * 0.47)); L((cx, h * 0.3), (cx + h * 0.08, h * 0.46))
        L((cx - h * 0.02, h * 0.55), (cx - h * 0.13, h * 0.95)); L((cx - h * 0.02, h * 0.55), (cx + h * 0.1, h * 0.94))
    elif tipo == 'arbitro':  # brazo extendido señalando
        L(hom, cad, g * 1.6)
        L((cx, h * 0.29), (cx + h * 0.36, h * 0.2))
        L((cx, h * 0.3), (cx - h * 0.07, h * 0.5))
        L(cad, (cx - h * 0.09, h * 0.95)); L(cad, (cx + h * 0.08, h * 0.95))
    elif tipo == 'celebra':
        L(hom, cad, g * 1.6)
        L((cx, h * 0.29), (cx - h * 0.2, h * 0.06)); L((cx, h * 0.29), (cx + h * 0.2, h * 0.06))
        L(cad, (cx - h * 0.12, h * 0.95)); L(cad, (cx + h * 0.12, h * 0.95))
    elif tipo == 'patea':
        L(hom, cad, g * 1.6)
        L((cx, h * 0.3), (cx - h * 0.2, h * 0.4)); L((cx, h * 0.3), (cx + h * 0.18, h * 0.22))
        L(cad, (cx - h * 0.06, h * 0.95)); L(cad, (cx + h * 0.24, h * 0.7))
    else:
        L(hom, cad, g * 1.6)
        L((cx, h * 0.3), (cx - h * 0.1, h * 0.52)); L((cx, h * 0.3), (cx + h * 0.1, h * 0.52))
        L(cad, (cx - h * 0.07, h * 0.95)); L(cad, (cx + h * 0.07, h * 0.95))
    r = h * 0.085
    d.ellipse([cab[0] - r, cab[1] - r, cab[0] + r, cab[1] + r], fill=c)
    return im


def balon_antiguo(r):
    s = int(r * 2 + 8)
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    for k in range(18, 0, -1):
        f = k / 18
        col = (int(92 + 70 * (1 - f)), int(52 + 40 * (1 - f)), int(22 + 18 * (1 - f)), 255)
        rr = r * f
        d.ellipse([c - rr - r * 0.1 * (1 - f), c - rr - r * 0.12 * (1 - f), c + rr - r * 0.1 * (1 - f), c + rr - r * 0.12 * (1 - f)], fill=col)
    lw = max(2, int(r * 0.03))
    for a0, a1, k in [(200, 340, 0.62), (20, 160, 0.62)]:
        d.arc([c - r * k, c - r * 1.6, c + r * k, c + r * 0.4], start=a0, end=a1, fill=(50, 26, 10, 255), width=lw)
    d.arc([c - r * 1.4, c - r * 0.55, c + r * 0.2, c + r * 1.05], start=280, end=80, fill=(50, 26, 10, 255), width=lw)
    d.arc([c - r * 0.2, c - r * 0.55, c + r * 1.4, c + r * 1.05], start=100, end=260, fill=(50, 26, 10, 255), width=lw)
    # cordón (pelota de tiento)
    lx, ly = c + r * 0.05, c - r * 0.55
    d.rounded_rectangle([lx - r * 0.05, ly - r * 0.2, lx + r * 0.05, ly + r * 0.22], radius=r * 0.04, fill=(40, 20, 8, 255))
    for i in range(5):
        yy = ly - r * 0.16 + i * r * 0.085
        d.line([(lx - r * 0.1, yy), (lx + r * 0.1, yy + r * 0.03)], fill=(240, 225, 190, 255), width=max(2, int(r * 0.025)))
    # brillo
    br = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(br).ellipse([c - r * 0.6, c - r * 0.75, c - r * 0.05, c - r * 0.3], fill=(255, 240, 210, 70))
    im.alpha_composite(br.filter(ImageFilter.GaussianBlur(r * 0.08)))
    return im


def candado(abierto, col=ORO, s=150):
    im = Image.new('RGBA', (s, int(s * 1.25)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    by = s * 0.5
    dx = s * 0.0
    dy = -s * 0.22 * abierto
    d.arc([s * 0.22 + dx, s * 0.12 + dy, s * 0.78 + dx, s * 0.78 + dy], start=180, end=360, fill=(200, 210, 225, 255), width=int(s * 0.1))
    if abierto < 0.5:
        d.line([(s * 0.27, s * 0.45 + dy), (s * 0.27, by + 6)], fill=(200, 210, 225, 255), width=int(s * 0.1))
    d.line([(s * 0.73, s * 0.45 + dy), (s * 0.73, by + 6)], fill=(200, 210, 225, 255), width=int(s * 0.1))
    d.rounded_rectangle([s * 0.1, by, s * 0.9, s * 1.15], radius=s * 0.12, fill=hexc(col), outline=(40, 30, 0, 255), width=4)
    d.ellipse([s * 0.44, by + s * 0.2, s * 0.56, by + s * 0.32], fill=(40, 30, 0, 255))
    d.rectangle([s * 0.475, by + s * 0.3, s * 0.525, by + s * 0.46], fill=(40, 30, 0, 255))
    return im


def icono_guardar(s=70, col=AMA):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(s * 0.2, s * 0.08), (s * 0.8, s * 0.08), (s * 0.8, s * 0.92), (s * 0.5, s * 0.7), (s * 0.2, s * 0.92)], fill=col)
    return im


def icono_avion(s=70, col=BLANCO):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(s * 0.06, s * 0.45), (s * 0.94, s * 0.1), (s * 0.62, s * 0.92), (s * 0.46, s * 0.58)], fill=col)
    d.polygon([(s * 0.46, s * 0.58), (s * 0.94, s * 0.1), (s * 0.4, s * 0.82)], fill=(200, 200, 200, 255))
    return im


def icono_mas(s=70, col=(17, 17, 17, 255)):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([s * 0.42, s * 0.15, s * 0.58, s * 0.85], fill=col)
    d.rectangle([s * 0.15, s * 0.42, s * 0.85, s * 0.58], fill=col)
    return im


def copa(s=110, col=ORO):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = hexc(col)
    d.pieslice([s * 0.2, s * -0.15, s * 0.8, s * 0.6], start=0, end=180, fill=c)
    d.arc([s * 0.04, s * 0.08, s * 0.34, s * 0.42], start=90, end=270, fill=c, width=int(s * 0.07))
    d.arc([s * 0.66, s * 0.08, s * 0.96, s * 0.42], start=270, end=90, fill=c, width=int(s * 0.07))
    d.rectangle([s * 0.45, s * 0.58, s * 0.55, s * 0.78], fill=c)
    d.rounded_rectangle([s * 0.28, s * 0.78, s * 0.72, s * 0.92], radius=s * 0.03, fill=c)
    return im


def tarjeta_tachada(s=150):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([s * 0.28, s * 0.12, s * 0.72, s * 0.88], radius=10, fill=(230, 40, 50, 255), outline=(255, 255, 255, 255), width=4)
    d.line([(s * 0.1, s * 0.9), (s * 0.9, s * 0.1)], fill=(255, 255, 255, 255), width=int(s * 0.1))
    d.line([(s * 0.1, s * 0.9), (s * 0.9, s * 0.1)], fill=(20, 20, 20, 255), width=int(s * 0.05))
    return im


# ---------------------------------------------------------------- fondo y capas fijas
def fondo_base(acento=None, sepia=False):
    im = grad_v(W, H, '#0A1230' if not sepia else '#1E140A', '#06202B' if not sepia else '#2A1D0E')
    d = ImageDraw.Draw(im, 'RGBA')
    rnd = random.Random(7)
    luz = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(luz)
    for _ in range(26):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H * 0.75), rnd.uniform(20, 70)
        col = hexc(acento or '#3E7BFF', rnd.randint(18, 40))
        ld.ellipse([x - r, y - r, x + r, y + r], fill=col)
    im.alpha_composite(luz.filter(ImageFilter.GaussianBlur(14)))
    # cancha en perspectiva al pie (franja), de día/atardecer
    cancha = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cancha)
    y0 = 1610
    for i in range(8):
        ya = y0 + i * 40
        cd.rectangle([0, ya, W, ya + 40], fill=(36, 120, 58, 255) if i % 2 == 0 else (31, 106, 51, 255))
    cd.line([(0, y0 + 2), (W, y0 + 2)], fill=(255, 255, 255, 120), width=3)
    if sepia:
        g = np.array(cancha).astype(np.float32)
        lum = g[..., :3].mean(axis=2, keepdims=True)
        g[..., :3] = np.clip(lum * np.array([1.25, 1.0, 0.7]), 0, 255)
        cancha = Image.fromarray(g.astype(np.uint8), 'RGBA')
    im.alpha_composite(cancha)
    sombra = grad_v(W, 330, '#000000', '#000000')
    a = np.linspace(0, 200, 330).astype(np.uint8)
    sombra.putalpha(Image.fromarray(np.tile(a[:, None], (1, W))))
    im.alpha_composite(sombra, (0, H - 330))
    return im


GRANOS = None


def granos():
    global GRANOS
    if GRANOS is None:
        GRANOS = []
        rs = np.random.default_rng(3)
        for k in range(4):
            n = rs.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
            a = np.clip(np.abs(n) * 18, 0, 40).astype(np.uint8)
            g = Image.new('RGBA', (W // 2, H // 2), (255, 236, 200, 0))
            g.putalpha(Image.fromarray(a))
            g = g.resize((W, H), Image.NEAREST)
            dd = ImageDraw.Draw(g)
            for _ in range(3):
                x = rs.uniform(0, W)
                dd.line([(x, 0), (x + rs.uniform(-20, 20), H)], fill=(255, 240, 210, 50), width=2)
            GRANOS.append(g)
    return GRANOS


def cabecera(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    marca = cached('marca', lambda: texto_img('LA PIZARRA DEL HINCHA', F(ANTON, 44), AMA, stroke=3))
    im.alpha_composite(marca, (40, 50))
    chip = cached('chip', lambda: pill_img('PERÚ EN LOS MUNDIALES', F(POP_B, 28), BLANCO, (255, 255, 255, 40), padx=22, pady=10,
                                          borde=(255, 255, 255, 120)))
    im.alpha_composite(chip, (W - 40 - chip.width, 52))


def linea_tiempo(im, t, activo, aparece=None):
    """Progreso compacto de los 5 Mundiales, arriba (bajo la cabecera), fuera de la zona de textos de Reels."""
    d = ImageDraw.Draw(im, 'RGBA')
    y = 136
    xs = [300 + i * 120 for i in range(5)]
    d.line([(xs[0], y), (xs[-1], y)], fill=(255, 255, 255, 80), width=5)
    if activo is not None and activo >= 0:
        d.line([(xs[0], y), (xs[min(activo, 4)], y)], fill=(255, 212, 0, 255), width=5)
    for i, a in enumerate(ANIOS):
        if aparece is not None:
            k = clamp((t - aparece[i]) / 0.25)
            if k <= 0:
                continue
        else:
            k = 1.0
        col = hexc(ERA[a])
        r = 11 * back(k)
        if activo is not None and i == activo:
            pr = 19 + 3 * math.sin(t * 6)
            d.ellipse([xs[i] - pr, y - pr, xs[i] + pr, y + pr], fill=hexc(ERA[a], 90))
            r = 14 * back(k)
        fill = col if (activo is not None and i <= activo) or aparece is not None else (30, 40, 60, 255)
        d.ellipse([xs[i] - r, y - r, xs[i] + r, y + r], fill=fill, outline=(255, 255, 255, 255), width=3)
        tx = cached(('anio_s', a), lambda a=a: texto_img(a, F(ANTON, 30), BLANCO, stroke=2, pad=4))
        im.alpha_composite(tx, (int(xs[i] - tx.width / 2), y + 15))


def subtitulo(im, t):
    cur = None
    for k, s in enumerate(SUBS):
        if s['t0'] - 0.05 <= t < s['t1']:
            cur = (k, s)
    if cur is None:
        return
    k, s = cur
    ws = s['w']
    lid = None
    # palabra activa
    act = -1
    # tiempos de cada palabra del trozo
    tws = []
    for lid_, lst in WTS.items():
        for j in range(len(lst)):
            pass
    # buscar las palabras por tiempo en WTS
    plano = [x for lst in WTS.values() for x in lst]
    i0 = next((j for j, x in enumerate(plano) if abs(x[1] - s['t0']) < 1e-3), None)
    if i0 is not None:
        tws = [plano[i0 + j][1] for j in range(len(ws)) if i0 + j < len(plano)]
        for j, tw in enumerate(tws):
            if t >= tw - 0.03:
                act = j

    def hacer():
        return None
    key = ('sub', k, act)
    if key not in _cache:
        f = F(POP_B, 54)
        d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        esp = d0.textlength(' ', font=f)
        anchos = [d0.textlength(w, font=f) for w in ws]
        lineas, cur_l, cur_w = [], [], 0
        for j, w in enumerate(ws):
            if cur_l and cur_w + esp + anchos[j] > 900:
                lineas.append(cur_l); cur_l, cur_w = [], 0
            cur_l.append(j); cur_w += (esp if cur_w else 0) + anchos[j]
        if cur_l:
            lineas.append(cur_l)
        alto_l = 74
        img = Image.new('RGBA', (W, alto_l * len(lineas) + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        anchos_l = [sum(anchos[j] for j in ln) + esp * (len(ln) - 1) for ln in lineas]
        mx = max(anchos_l)
        d.rounded_rectangle([W / 2 - mx / 2 - 34, 0, W / 2 + mx / 2 + 34, alto_l * len(lineas) + 30], radius=26, fill=(0, 0, 0, 175))
        for li, ln in enumerate(lineas):
            x = W / 2 - anchos_l[li] / 2
            for j in ln:
                col = AMA if j == act else BLANCO
                d.text((x, 18 + li * alto_l), ws[j], font=f, fill=col, stroke_width=3, stroke_fill=(0, 0, 0, 255))
                x += anchos[j] + esp
        _cache[key] = img
    img = _cache[key]
    im.alpha_composite(img, (0, 1370))


DY = -40


def pegar(im, el, cx, cy, k=1.0, alpha=1.0, ancla='c'):
    """Pega el elemento centrado en (cx, cy), con escala k y opacidad alpha."""
    if alpha <= 0.01 or k <= 0.01:
        return
    e = el
    if abs(k - 1) > 0.01:
        e = el.resize((max(1, int(el.width * k)), max(1, int(el.height * k))), Image.BILINEAR)
    if alpha < 0.99:
        e = e.copy()
        a = e.getchannel('A').point(lambda v: int(v * alpha))
        e.putalpha(a)
    x = int(cx - e.width / 2) if ancla == 'c' else int(cx)
    y = int(cy + DY - e.height / 2)
    im.alpha_composite(e, (x, y))


def pop(im, el, cx, cy, t, t0, dur=0.35, fin=None):
    if t < t0:
        return
    k = back((t - t0) / dur)
    a = clamp((t - t0) / (dur * 0.6))
    if fin is not None and t > fin:
        a *= clamp(1 - (t - fin) / 0.25)
    pegar(im, el, cx, cy, k=0.6 + 0.4 * k, alpha=a)


def desliza(im, el, cx, cy, t, t0, dur=0.4, desde=1):
    if t < t0:
        return
    u = eo((t - t0) / dur)
    pegar(im, el, cx + desde * (1 - u) * 700, cy, alpha=clamp((t - t0) / 0.2))


def titulo_era(anio, pais, extra=None):
    def f():
        a = texto_img(f'{pais} {anio}', F(ANTON, 128), hexc(ERA[anio]), stroke=6)
        if extra:
            b = texto_img(extra, F(POP_B, 36), BLANCO, stroke=2)
            im = Image.new('RGBA', (max(a.width, b.width), a.height + b.height - 6), (0, 0, 0, 0))
            im.alpha_composite(a, ((im.width - a.width) // 2, 0))
            im.alpha_composite(b, ((im.width - b.width) // 2, a.height - 10))
            return im
        return a
    return cached(('era', anio, extra), f)


# ---------------------------------------------------------------- escenas
def escena_portada(im):
    d = ImageDraw.Draw(im, 'RGBA')
    pegar(im, cached('pill_guarda', lambda: pill_img('GUARDA ESTE VIDEO', F(POP_B, 40), (17, 17, 17, 255), AMA, padx=40, pady=16)), W / 2, 250)
    for i, (txt, col, y) in enumerate([('EL PRIMER EXPULSADO', BLANCO, 420), ('DE LA HISTORIA', BLANCO, 560), ('DE LOS MUNDIALES', BLANCO, 700)]):
        pegar(im, cached(('port', i), lambda txt=txt, col=col: texto_img(txt, F(ANTON, 112), col, stroke=7)), W / 2, y)
    sello = cached('sello', sello_peruano)
    pegar(im, sello, W / 2, 900)
    pegar(im, cached('bal_port', lambda: balon_antiguo(150)), W / 2 + 250, 1250)
    pegar(im, cached('fl_peru_big', lambda: bandera('peru', 210, 140)), W / 2 - 230, 1250)
    pegar(im, cached('port_sub', lambda: texto_img('Los 5 Mundiales del Perú, en 90 segundos', F(POP_B, 42), BLANCO, stroke=2)), W / 2, 1420)


def sello_peruano():
    a = texto_img('¡FUE PERUANO!', F(ANTON, 150), AMA, stroke=8)
    im = Image.new('RGBA', (a.width + 60, a.height + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, im.width - 6, im.height - 6], radius=24, outline=hexc('#FF5A4F'), width=10)
    im.alpha_composite(a, (30, 20))
    return im.rotate(-5, expand=True, resample=Image.BICUBIC)


def escena_gancho(im, t):
    # «primer plano del balón»: el balón llena la pantalla y se aleja
    u = eo((t - 0.0) / 1.5)
    r = 900 * (1 - u) + 150 * u
    cx = W / 2 + (250 * u)
    cy = 960 * (1 - u) + 1250 * u
    bal = cached('bal_big', lambda: balon_antiguo(450))
    pegar(im, bal, cx, cy + 10 * math.sin(t * 5) * u, k=r / 450, alpha=1.0)
    pop(im, cached('pill_guarda', lambda: pill_img('GUARDA ESTE VIDEO', F(POP_B, 40), (17, 17, 17, 255), AMA, padx=40, pady=16)), W / 2, 250, t, 0.05, 0.3)
    tl = [('EL PRIMER EXPULSADO', 0.5), ('DE LA HISTORIA', 0.8), ('DE LOS MUNDIALES', 1.1)]
    for i, (txt, t0) in enumerate(tl):
        pop(im, cached(('port', i), lambda txt=txt: texto_img(txt, F(ANTON, 112), BLANCO, stroke=7)), W / 2, 420 + i * 140, t, t0)
    tp = 1.6
    if t >= tp:
        k = 1.6 - 0.6 * eo((t - tp) / 0.25)
        pegar(im, cached('sello', sello_peruano), W / 2, 900, k=k, alpha=clamp((t - tp) / 0.12))
        pop(im, cached('fl_peru_big', lambda: bandera('peru', 210, 140)), W / 2 - 230, 1250, t, tp + 0.2)


def escena_lista(im, t):
    t0 = S['L02']
    pop(im, cached('t_l2', lambda: texto_img('LOS 5 MUNDIALES', F(ANTON, 120), BLANCO, stroke=6)), W / 2, 300, t, t0)
    pop(im, cached('t_l2b', lambda: texto_img('DEL PERÚ', F(ANTON, 120), AMA, stroke=6)), W / 2, 430, t, t0 + 0.25)
    tc = wt('L02', 'cinco') - 0.1
    filas = [('1930', 'URUGUAY'), ('1970', 'MÉXICO'), ('1978', 'ARGENTINA'), ('1982', 'ESPAÑA'), ('2018', 'RUSIA')]
    for i, (a, p) in enumerate(filas):
        el = cached(('fila', a), lambda a=a, p=p: fila_mundial(a, p))
        desliza(im, el, W / 2, 590 + i * 130, t, tc + i * 0.22, desde=1 if i % 2 == 0 else -1)
    tf = wt('L02', 'final') - 0.2
    if t >= tf:
        ab = 0.0
        pop(im, cached('cand_txt', lambda: pill_img('MÁXIMO GOLEADOR: AL FINAL', F(POP_B, 40), (17, 17, 17, 255), hexc(ORO), padx=30, pady=14)),
            W / 2 + 60, 1300, t, tf)
        pop(im, cached(('cand', 0), lambda: candado(0.0, s=120)), W / 2 - 330, 1290, t, tf + 0.1)


def fila_mundial(a, p):
    im = Image.new('RGBA', (760, 112), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 755, 106], radius=24, fill=(8, 14, 34, 235), outline=hexc(ERA[a]), width=5)
    d.rounded_rectangle([12, 12, 220, 94], radius=18, fill=hexc(ERA[a]))
    d.text((116, 54), a, font=F(ANTON, 64), fill=(10, 10, 20, 255), anchor='mm')
    d.text((250, 54), p, font=F(ANTON, 62), fill=BLANCO, anchor='lm')
    return im


def escena_1930(im, t):
    t0 = S['L03']
    desliza(im, titulo_era('1930', 'URUGUAY', 'EL PRIMER MUNDIAL DE LA HISTORIA'), W / 2, 330, t, t0 - 0.1)
    pop(im, cached('f1930', lambda: pill_img('Lunes 14 de julio de 1930', F(POP_B, 42), (17, 17, 17, 255), hexc(ERA['1930']), padx=30, pady=12)),
        W / 2, 500, t, wt('L03', 'lunes') - 0.1)
    tp = wt('L03', 'perú') - 0.1
    pop(im, cached('m_rum', lambda: marcador('rumania', 1, 3, ERA['1930'])), W / 2, 650, t, tp)
    tc = wt('L03', 'capitán') - 0.2
    if t >= tc:
        u = eo((t - tc) / 0.5)
        arb = cached('arb', lambda: silueta('arbitro', '#D8DEE6', 290))
        jug = cached('jug_cam', lambda: silueta('camina', ORO, 290))
        pegar(im, arb, 190 - (1 - u) * 200, 1040, alpha=u)
        pegar(im, jug, 890 + (1 - u) * 150, 1045, alpha=u)
        pop(im, cached('nom_gal', lambda: texto_img('Plácido Galindo, capitán de Perú', F(POP_B, 42), BLANCO, stroke=3)), W / 2, 878, t, tc + 0.2)
    te = wt('L03', 'echan') - 0.1
    pop(im, cached('t_exp', lambda: texto_img('EXPULSADO DE PALABRA', F(ANTON, 82), hexc('#FF6A5A'), stroke=6)), W / 2, 800, t, te)
    tn = wt('L03', 'existían') - 0.25
    if t >= tn:
        pop(im, cached('tarj', lambda: tarjeta_tachada(130)), 540, 985, t, tn)
        pop(im, cached('t_notar', lambda: dos_lineas('NO EXISTÍAN', 'LAS TARJETAS')), 540, 1125, t, tn + 0.15)
    tl = wt('L03', 'luego') - 0.15
    pop(im, cached('m_uru', lambda: marcador('uruguay', 0, 1, ERA['1930'])), W / 2, 1315, t, tl)


def escena_1970(im, t):
    t0 = S['L04']
    desliza(im, titulo_era('1970', 'MÉXICO'), W / 2, 330, t, t0 - 0.1)
    pop(im, cached('m_bul', lambda: marcador('bulgaria', 3, 2, ERA['1970'], ancho=900, alto=130)), W / 2, 520, t, wt('L04', 'bulgaria') - 0.15)
    pop(im, cached('m_mar', lambda: marcador('marruecos', 3, 0, ERA['1970'], ancho=900, alto=130)), W / 2, 670, t, wt('L04', 'marruecos') - 0.15)
    tq = wt('L04', 'cuartos') - 0.15
    pop(im, cached('cuartos', lambda: pill_img('CUARTOS DE FINAL', F(ANTON, 64), (17, 17, 17, 255), hexc(ERA['1970']), padx=40, pady=10)),
        W / 2, 850, t, tq)
    pop(im, cached('m_bra', lambda: marcador('brasil', 2, 4, ERA['1970'], ancho=980, alto=170)), W / 2, 1030, t, wt('L04', 'cae') - 0.1)
    tcamp = wt('L04', 'sería') - 0.15
    if t >= tcamp:
        pop(im, cached('copa', lambda: copa(130)), 300, 1235, t, tcamp)
        pop(im, cached('t_bcamp', lambda: texto_img('BRASIL SERÍA CAMPEÓN', F(ANTON, 60), BLANCO, stroke=4)), 610, 1235, t, tcamp + 0.1)


def escena_1978(im, t):
    t0 = S['L05']
    desliza(im, titulo_era('1978', 'ARGENTINA'), W / 2, 330, t, t0 - 0.1)
    tg = wt('L05', 'gana') - 0.15
    pop(im, cached('tabla78', tabla_78), W / 2, 640, t, tg)
    th = wt('L05', 'finalista') - 0.1
    pop(im, cached('t_fin74', lambda: pill_img('Holanda: finalista en 1974', F(POP_B, 42), (17, 17, 17, 255), hexc(ERA['1978']), padx=22, pady=10)),
        W / 2, 860, t, th)
    pop(im, cached('m_esc', lambda: marcador('escocia', 3, 1, ERA['1978'], ancho=900, alto=130)), W / 2, 1010, t, wt('L05', 'escocia') - 0.55)
    pop(im, cached('m_ira', lambda: marcador('iran', 4, 1, ERA['1978'], ancho=900, alto=130)), W / 2, 1160, t, wt('L05', 'irán') - 0.55)
    # «guárdalo» a mitad del video
    tg2 = wt('L05', 'escocia') + 0.2
    if tg2 <= t <= tg2 + 2.6:
        el = cached('guardalo', lambda: toast_guardar())
        pop(im, el, W / 2, 1290, t, tg2, fin=tg2 + 2.35)


def toast_guardar():
    p = pill_img('      GUÁRDALO PARA LA PRÓXIMA SOBREMESA', F(POP_B, 32), BLANCO, (0, 0, 0, 215), padx=26, pady=14, borde=AMA)
    p.alpha_composite(icono_guardar(46), (26, (p.height - 46) // 2))
    return p


def tabla_78():
    im = Image.new('RGBA', (900, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 895, 295], radius=28, fill=(8, 14, 34, 240), outline=hexc(ERA['1978']), width=5)
    d.text((448, 44), 'PRIMERA FASE · GRUPO 4', font=F(POP_B, 36), fill=hexc(ERA['1978']), anchor='mm')
    filas = [('1', 'peru', 'PERÚ', '5 pts', True), ('2', 'holanda', 'HOLANDA', '3 pts', False)]
    for i, (n, fl, nom, pts, top) in enumerate(filas):
        y = 120 + i * 105
        if top:
            d.rounded_rectangle([20, y - 44, 875, y + 44], radius=20, fill=hexc(ORO, 60), outline=hexc(ORO), width=3)
        d.text((60, y), n, font=F(ANTON, 64), fill=AMA if top else BLANCO, anchor='mm')
        im.alpha_composite(bandera(fl, 96, 64), (110, y - 34))
        d.text((240, y), nom, font=F(ANTON, 62), fill=BLANCO, anchor='lm')
        d.text((850, y), pts, font=F(ANTON, 62), fill=AMA if top else BLANCO, anchor='rm')
    return im


def escena_1982(im, t):
    t0 = S['L06']
    desliza(im, titulo_era('1982', 'ESPAÑA'), W / 2, 330, t, t0 - 0.1)
    pop(im, cached('m_cam', lambda: marcador('camerun', 0, 0, ERA['1982'], ancho=900, alto=130)), W / 2, 560, t, wt('L06', 'camerún') - 0.2)
    pop(im, cached('m_ita', lambda: marcador('italia', 1, 1, ERA['1982'], ancho=900, alto=130)), W / 2, 720, t, wt('L06', 'italia') - 0.2)
    tc = wt('L06', 'terminaría') - 0.1
    if t >= tc:
        pop(im, cached('copa2', lambda: copa(110)), 330, 860, t, tc)
        pop(im, cached('t_icamp', lambda: texto_img('ITALIA SERÍA CAMPEONA', F(ANTON, 56), BLANCO, stroke=4)), 620, 860, t, tc + 0.1)
    pop(im, cached('m_pol', lambda: marcador('polonia', 1, 5, ERA['1982'], ancho=900, alto=130)), W / 2, 1020, t, wt('L06', 'polonia') - 0.2)
    tp = wt('L06', 'gana') - 0.1
    pop(im, cached('t_fase', lambda: pill_img('FUERA EN LA PRIMERA FASE', F(POP_B, 44), BLANCO, (0, 0, 0, 190), padx=24, pady=12, borde=hexc(ERA['1982']))),
        W / 2, 1180, t, tp + 0.4)


def escena_2018(im, t):
    t0 = S['L07']
    desliza(im, titulo_era('2018', 'RUSIA'), W / 2, 330, t, t0 - 0.1)
    tv = wt('L07', 'vuelve') - 0.1
    if t >= tv:
        n = int(round(36 * eo((t - tv) / 1.2)))
        num = cached(('n36', n), lambda n=n: texto_img(f'{n} AÑOS', F(ANTON, 170), AMA, stroke=8))
        pegar(im, num, W / 2, 560, k=0.8 + 0.2 * back((t - tv) / 0.35), alpha=clamp((t - tv) / 0.15))
        pop(im, cached('t_8218', lambda: pill_img('DE 1982 A 2018', F(POP_B, 40), (17, 17, 17, 255), hexc(ERA['2018']), padx=30, pady=10)),
            W / 2, 700, t, tv + 0.4)
    ta = wt('L07', 'despide') - 0.1
    pop(im, cached('m_aus', lambda: marcador('australia', 2, 0, ERA['2018'], ancho=980, alto=170)), W / 2, 880, t, ta)
    tm = wt('L07', 'martes') - 0.1
    pop(im, cached('f2018', lambda: pill_img('Martes 26 de junio de 2018', F(POP_B, 40), (17, 17, 17, 255), hexc(ERA['2018']), padx=28, pady=12)),
        W / 2, 1040, t, tm)
    tg = wt('L07', 'goles') - 0.1
    if t >= tg:
        pop(im, cached('cel1', lambda: silueta('celebra', ORO, 240)), 105, 1225, t, tg)
        pop(im, cached('cel2', lambda: silueta('celebra', ORO, 240)), 975, 1225, t, tg + 0.1)
        pop(im, cached('t_gol', lambda: pill_img('GOLES: CARRILLO Y GUERRERO', F(POP_B, 40), BLANCO, (0, 0, 0, 200), padx=22, pady=12, borde=hexc(ORO))),
            W / 2, 1200, t, tg + 0.2)


def escena_cubillas(im, t):
    t0 = S['L08']
    ab = clamp((t - t0 - 0.2) / 0.5)
    k = int(ab * 10)
    pegar(im, cached(('cand', k), lambda k=k: candado(k / 10, s=150)), W / 2, 820 - 40 * eo(ab), k=1.6, alpha=1 - clamp((t - t0 - 1.2) / 0.4))
    pop(im, cached('t_maxg', lambda: texto_img('MÁXIMO GOLEADOR PERUANO', F(ANTON, 76), BLANCO, stroke=5)), W / 2, 300, t, t0 + 1.0)
    pop(im, cached('t_maxg2', lambda: texto_img('EN MUNDIALES', F(ANTON, 76), AMA, stroke=5)), W / 2, 395, t, t0 + 1.2)
    tn = wt('L08', 'teófilo') - 0.1
    pop(im, cached('t_cubi', lambda: texto_img('TEÓFILO CUBILLAS', F(ANTON, 104), hexc(ORO), stroke=6)), W / 2, 530, t, tn)
    t10 = wt('L08', '10') - 0.25
    if t >= t10:
        n = int(round(10 * eo((t - t10) / 0.6)))
        num = cached(('n10', n), lambda n=n: texto_img(str(n), F(ANTON, 380), AMA, stroke=10))
        pegar(im, num, 380, 785, k=0.85 + 0.15 * back((t - t10) / 0.4), alpha=clamp((t - t10) / 0.12))
        pop(im, cached('t_goles', lambda: texto_img('GOLES', F(ANTON, 110), BLANCO, stroke=6)), 380, 1065, t, t10 + 0.2)
        pop(im, cached('pat', lambda: silueta('patea', ORO, 420)), 790, 860, t, t10 + 0.1)
    pop(im, cached('c70', lambda: pill_img('5 en México 1970', F(POP_B, 44), (17, 17, 17, 255), hexc(ERA['1970']), padx=28, pady=12)),
        W / 2, 1180, t, wt('L08', '1970') - 0.3)
    pop(im, cached('c78', lambda: pill_img('5 en Argentina 1978', F(POP_B, 44), (17, 17, 17, 255), hexc(ERA['1978']), padx=28, pady=12)),
        W / 2, 1300, t, wt('L08', '1978') - 0.3)


def escena_cierre(im, t):
    t0 = S['L09']
    pop(im, cached('t_q1', lambda: texto_img('¿QUÉ MUNDIAL', F(ANTON, 132), BLANCO, stroke=7)), W / 2, 330, t, t0)
    pop(im, cached('t_q2', lambda: texto_img('TE CONTARON', F(ANTON, 132), BLANCO, stroke=7)), W / 2, 480, t, t0 + 0.15)
    pop(im, cached('t_q3', lambda: texto_img('EN CASA?', F(ANTON, 132), AMA, stroke=7)), W / 2, 630, t, t0 + 0.3)
    te = wt('L09', 'envíaselo') - 0.1
    if t >= te:
        el = cached('env', lambda: env_pill())
        pop(im, el, W / 2, 860, t, te)
    for i, a in enumerate(ANIOS):
        el = cached(('mini', a), lambda a=a: pill_img(a, F(ANTON, 50), (17, 17, 17, 255), hexc(ERA[a]), padx=20, pady=8))
        pop(im, el, 140 + i * 200, 1060, t, t0 + 0.6 + i * 0.12)


def env_pill():
    p = pill_img('      Envíaselo a ese tío que vio jugar a Cubillas', F(POP_B, 36), BLANCO, (0, 0, 0, 210), padx=26, pady=16, borde=AMA)
    p.alpha_composite(icono_avion(48), (24, (p.height - 48) // 2))
    return p


def escena_placa(im, t):
    t0 = S['L10'] - 0.15
    u = eo((t - t0) / 0.5)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([0, 0, W, H], fill=(5, 10, 25, int(200 * u)))
    pop(im, cached('bal_pl', lambda: balon_antiguo(120)), W / 2, 430, t, t0)
    pop(im, cached('pl1', lambda: texto_img('LA PIZARRA', F(ANTON, 150), AMA, stroke=7)), W / 2, 640, t, t0 + 0.1)
    pop(im, cached('pl2', lambda: texto_img('DEL HINCHA', F(ANTON, 150), AMA, stroke=7)), W / 2, 800, t, t0 + 0.2)
    ts = wt('L10', 'síguenos') - 0.1
    if t >= ts:
        b = cached('btn', btn_seguir)
        k = 1 + 0.04 * math.sin((t - ts) * 7)
        pop(im, b, W / 2, 990, t, ts)
        if t > ts + 0.4:
            pegar(im, b, W / 2, 990, k=k)
    pop(im, cached('t_quiza', lambda: texto_img('quizá no te volvamos a aparecer', F(POP_B, 40), BLANCO, stroke=2)), W / 2, 1120, t, wt('L10', 'quizá'))
    tr = wt('L10', 'aparecer') + 0.2
    for i, (ic, tx) in enumerate([('g', 'Guárdalo'), ('e', 'Envíalo'), ('s', 'Síguenos')]):
        el = cached(('ic', ic), lambda ic=ic, tx=tx: icono_txt(ic, tx))
        pop(im, el, 240 + i * 300, 1290, t, tr + i * 0.12)
    tz = E['L10'] + 0.2
    for i, a in enumerate(ANIOS):
        el = cached(('mini', a), lambda a=a: pill_img(a, F(ANTON, 50), (17, 17, 17, 255), hexc(ERA[a]), padx=20, pady=8))
        pop(im, el, 140 + i * 200, 1420 + 8 * math.sin((t - tz) * 4 + i), t, tz + i * 0.15)
    if t > tz + 0.8:
        u = clamp((t - tz - 0.8) / 2.6)
        pegar(im, cached('bal_rueda', lambda: balon_antiguo(60)).rotate(-u * 720, resample=Image.BICUBIC), -80 + u * 1240, 1540)


def dos_lineas(a, b):
    f = F(POP_B, 40)
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    w = int(max(d0.textlength(a, font=f), d0.textlength(b, font=f))) + 48
    im = Image.new('RGBA', (w, 124), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 123], radius=24, fill=AMA)
    d.text((w / 2, 36), a, font=f, fill=(17, 17, 17, 255), anchor='mm')
    d.text((w / 2, 88), b, font=f, fill=(17, 17, 17, 255), anchor='mm')
    return im


def btn_seguir():
    p = pill_img('      SÍGUENOS', F(ANTON, 76), (17, 17, 17, 255), AMA, padx=46, pady=16)
    p.alpha_composite(icono_mas(64), (34, (p.height - 64) // 2))
    return p


def icono_txt(ic, tx):
    im = Image.new('RGBA', (240, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([75, 0, 165, 90], fill=(255, 255, 255, 30), outline=(255, 255, 255, 160), width=3)
    icon = icono_guardar(56) if ic == 'g' else (icono_avion(56) if ic == 'e' else icono_mas(56, AMA))
    im.alpha_composite(icon, (92, 17))
    d.text((120, 130), tx, font=F(POP_B, 34), fill=BLANCO, anchor='mm')
    return im


# ---------------------------------------------------------------- composición por tiempo
FONDOS = {}


def fondo(clave):
    if clave not in FONDOS:
        if clave == '1930':
            FONDOS[clave] = fondo_base(ERA['1930'], sepia=True)
        elif clave == 'oro':
            FONDOS[clave] = fondo_base(ORO)
        else:
            FONDOS[clave] = fondo_base(ERA.get(clave))
    return FONDOS[clave]


ESC = [  # (inicio, clave de fondo, función, índice activo de la línea de tiempo)
    (0.0, None, escena_gancho, None),
    (S['L02'] - 0.15, None, escena_lista, -1),
    (S['L03'] - 0.3, '1930', escena_1930, 0),
    (S['L04'] - 0.3, '1970', escena_1970, 1),
    (S['L05'] - 0.3, '1978', escena_1978, 2),
    (S['L06'] - 0.3, '1982', escena_1982, 3),
    (S['L07'] - 0.3, '2018', escena_2018, 4),
    (S['L08'] - 0.3, 'oro', escena_cubillas, 4),
    (S['L09'] - 0.3, None, escena_cierre, 4),
]


def cuadro(t):
    if t < 0.4:
        im = fondo('base').copy()
        cabecera(im, t)
        escena_portada(im)
        return im
    idx = 0
    for i, (t0, _, _, _) in enumerate(ESC):
        if t >= t0:
            idx = i
    t0, fk, fn, act = ESC[idx]
    im = fondo(fk or 'base').copy()
    if fk == '1930':
        g = granos()[int(t * 12) % 4]
        im.alpha_composite(g)
    # transición: barrido de color al cambiar de escena
    cabecera(im, t)
    fn(im, t)
    if idx == 1:
        ap = [wt('L02', 'cinco') - 0.1 + i * 0.22 for i in range(5)]
        linea_tiempo(im, t, None, aparece=ap)
    elif idx >= 2:
        linea_tiempo(im, t, act)
    if t >= S['L10'] - 0.15:
        escena_placa(im, t)
    elif t < S['L02'] - 0.15 or True:
        pass
    # barrido
    dt = t - t0
    if idx >= 1 and dt < 0.3:
        u = dt / 0.3
        d = ImageDraw.Draw(im, 'RGBA')
        x = int(W * (1 - eo(u)) * 1.2) - 100
        col = hexc(ERA.get(fk, '#FFD400') if fk not in (None, 'oro') else '#FFD400', int(200 * (1 - u)))
        d.polygon([(x, 0), (x + 160, 0), (x + 60, H), (x - 100, H)], fill=col)
    subtitulo(im, t)
    return im


def render_rango(i0, i1, out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for i in range(i0, i1):
        im = cuadro(i / FPS)
        p.stdin.write(im.convert('RGB').tobytes())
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

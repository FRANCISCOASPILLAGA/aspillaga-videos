# -*- coding: utf-8 -*-
"""Video 2D (molde infografía) «La Historia del Fútbol · Capítulo 1: los orígenes» — La Pizarra del Hincha.
1080x1920, 30 fps, 90 s. Fondo de pergamino; colores de época; toma inicial «dron que baja» sobre el arco de bambú.
Uso: python3 render.py preview t1,t2,...  |  portada  |  parte k n"""
import sys, os, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/sim3d')
sys.path.insert(0, '/home/claude/sim3d/pz11')
sys.path.insert(0, '/home/claude/sim3d/pz2d')
from pz2d import F, ANTON, POP_B, POP_M, POP_SB, hexc, grad_v
import base10 as B
from base10 import (W, H, FPS, TOTAL, CARP, S, E, WTS, SUBS, AMA, BLANCO, wt, clamp, eo, back, cached, texto_img, pill_img,
                    silueta, balon_antiguo, candado, icono_guardar, icono_avion, icono_mas, pegar, pop, desliza, subtitulo)

TINTA = (43, 26, 14, 255)
VERM = '#D6402B'   # China
JADE = '#138F6A'   # equipo jade
NARA = '#F07A1A'   # equipo naranja
ROSA = '#D93A6A'   # Japón
MORA = '#7B3FA0'   # Roma
MUSG = '#2E6B4F'   # 1314 (musgo)
AZUL = '#1F5FA8'   # 1863
PARADAS = [('CHINA', VERM), ('JAPÓN', ROSA), ('ROMA', MORA), ('1314', MUSG), ('1863', AZUL)]


def T(txt, size=110, col=TINTA, font=ANTON, stroke=0, sf=(255, 255, 255, 255)):
    return cached(('T', txt, size, col, font, stroke), lambda: texto_img(txt, F(font, size), col if isinstance(col, tuple) else hexc(col),
                                                                        stroke=stroke, stroke_fill=sf))


def P(txt, size=40, fg=BLANCO, bg=TINTA, padx=28, pady=14, borde=None):
    return cached(('P', txt, size, fg, bg, borde), lambda: pill_img(txt, F(POP_B, size), fg, bg if isinstance(bg, tuple) else hexc(bg),
                                                                   padx=padx, pady=pady, borde=borde))


# ---------------------------------------------------------------- piezas dibujadas
def porteria_bambu(w=620, h=560):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    caña = (92, 132, 52, 255)
    for x in (60, w - 60):
        d.rounded_rectangle([x - 16, 10, x + 16, h - 10], radius=12, fill=caña, outline=(50, 80, 24, 255), width=3)
        for y in range(70, h - 20, 90):
            d.line([(x - 16, y), (x + 16, y)], fill=(50, 80, 24, 255), width=5)
    # red entre las cañas, con abertura redonda arriba
    x1, x2, y1, y2 = 76, w - 76, 40, 330
    for x in range(x1, x2 + 1, 22):
        d.line([(x, y1), (x, y2)], fill=(120, 90, 60, 200), width=2)
    for y in range(y1, y2 + 1, 22):
        d.line([(x1, y), (x2, y)], fill=(120, 90, 60, 200), width=2)
    cx, cy, r = w / 2, 150, 62
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0, 0))
    hueco = Image.new('L', (w, h), 255)
    ImageDraw.Draw(hueco).ellipse([cx - r, cy - r, cx + r, cy + r], fill=0)
    a = im.getchannel('A')
    im.putalpha(Image.fromarray(np.minimum(np.array(a), np.array(hueco)).astype(np.uint8)))
    d = ImageDraw.Draw(im)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=hexc(VERM), width=8)
    d.line([(x1, y1), (x2, y1)], fill=(70, 50, 30, 255), width=6)
    d.line([(x1, y2), (x2, y2)], fill=(70, 50, 30, 255), width=6)
    return im


def bandera_ing(w=180, h=120):
    im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([4, 4, w + 4, h + 4], fill=(255, 255, 255, 255), outline=(60, 60, 60, 255), width=3)
    d.rectangle([4 + w * 0.42, 4, 4 + w * 0.58, h + 4], fill=(206, 17, 36, 255))
    d.rectangle([4, 4 + h * 0.38, w + 4, 4 + h * 0.62], fill=(206, 17, 36, 255))
    return im


def bandera_jap(w=170, h=113):
    im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([4, 4, w + 4, h + 4], fill=(255, 255, 255, 255), outline=(60, 60, 60, 255), width=3)
    r = h * 0.3
    d.ellipse([4 + w / 2 - r, 4 + h / 2 - r, 4 + w / 2 + r, 4 + h / 2 + r], fill=(188, 0, 45, 255))
    return im


def sello(txt, col=VERM, size=96, rot=-6, sub=None):
    def f():
        a = texto_img(txt, F(ANTON, size), hexc(col), stroke=0)
        b = texto_img(sub, F(POP_B, int(size * 0.36)), hexc(col)) if sub else None
        w = max(a.width, b.width if b else 0) + 60
        h = a.height + (b.height - 8 if b else 0) + 40
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([5, 5, w - 5, h - 5], radius=22, outline=hexc(col), width=10, fill=(255, 250, 238, 230))
        im.alpha_composite(a, ((w - a.width) // 2, 20))
        if b:
            im.alpha_composite(b, ((w - b.width) // 2, 20 + a.height - 14))
        return im.rotate(rot, expand=True, resample=Image.BICUBIC)
    return cached(('sello', txt, col, size, rot, sub), f)


def tarjeta_fecha(l1, l2, col, w=760):
    def f():
        a = texto_img(l1, F(ANTON, 76), BLANCO)
        b = texto_img(l2, F(ANTON, 76), AMA)
        h = a.height + b.height + 20
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=28, fill=hexc(col), outline=TINTA, width=5)
        d.rounded_rectangle([0, 0, 90, h - 1], radius=28, fill=TINTA)
        # calendario
        d.rectangle([22, h / 2 - 26, 68, h / 2 + 26], fill=BLANCO)
        d.rectangle([22, h / 2 - 26, 68, h / 2 - 12], fill=hexc(VERM))
        im.alpha_composite(a, (90 + (w - 90 - a.width) // 2, 8))
        im.alpha_composite(b, (90 + (w - 90 - b.width) // 2, a.height - 2))
        return im
    return cached(('fecha', l1, l2, col), f)


def corona(s=120):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = hexc('#E8B021')
    d.polygon([(s * .1, s * .78), (s * .1, s * .3), (s * .3, s * .55), (s * .5, s * .18), (s * .7, s * .55), (s * .9, s * .3), (s * .9, s * .78)],
              fill=c, outline=TINTA)
    d.rectangle([s * .1, s * .74, s * .9, s * .88], fill=c, outline=TINTA)
    for x in (s * .1, s * .5, s * .9):
        d.ellipse([x - s * .06, s * .12 if x == s * .5 else s * .24, x + s * .06, (s * .24 if x == s * .5 else s * .36)], fill=hexc(VERM))
    return im


def taberna(w=760, h=640):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(30, 170), (w / 2, 40), (w - 30, 170)], fill=(70, 40, 28, 255))
    d.rectangle([60, 170, w - 60, h - 20], fill=(120, 74, 48, 255), outline=TINTA, width=5)
    for i in range(7):
        y = 190 + i * 62
        d.line([(60, y), (w - 60, y)], fill=(100, 60, 38, 255), width=3)
    for x in (130, w - 270):
        d.rectangle([x, 230, x + 140, 380], fill=(255, 205, 90, 255), outline=TINTA, width=6)
        d.line([(x + 70, 230), (x + 70, 380)], fill=TINTA, width=5)
        d.line([(x, 305), (x + 140, 305)], fill=TINTA, width=5)
    d.rectangle([w / 2 - 70, h - 240, w / 2 + 70, h - 20], fill=(60, 34, 20, 255), outline=TINTA, width=5)
    d.ellipse([w / 2 + 38, h - 140, w / 2 + 52, h - 126], fill=AMA)
    # letrero
    d.rectangle([w / 2 - 230, 400, w / 2 + 230, 470], fill=(30, 60, 110, 255), outline=AMA, width=4)
    f = F(POP_B, 34)
    d.text((w / 2, 435), "FREEMASONS' TAVERN", font=f, fill=AMA, anchor='mm')
    return im


def regla_x(txt, col):
    def f():
        a = texto_img(txt, F(POP_B, 46), TINTA)
        w = a.width + 170
        h = max(a.height + 40, 120)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(255, 250, 238, 245), outline=hexc(col), width=6)
        im.alpha_composite(a, (130, (h - a.height) // 2))
        cx, cy, r = 66, h / 2, 40
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hexc('#D61F2C'))
        d.line([(cx - 18, cy - 18), (cx + 18, cy + 18)], fill=BLANCO, width=9)
        d.line([(cx - 18, cy + 18), (cx + 18, cy - 18)], fill=BLANCO, width=9)
        return im
    return cached(('rx', txt, col), f)


def balon_rugby(s=150):
    im = Image.new('RGBA', (s, int(s * .7)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 4, s - 4, s * .7 - 4], fill=(150, 82, 40, 255), outline=TINTA, width=5)
    d.line([(s * .3, s * .35), (s * .7, s * .35)], fill=BLANCO, width=5)
    for x in range(int(s * .36), int(s * .66), 14):
        d.line([(x, s * .29), (x, s * .41)], fill=BLANCO, width=4)
    return im


def casas(w=W, h=300):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(4)
    x = -20
    while x < w:
        cw = rnd.randint(130, 200); ch = rnd.randint(150, 230)
        col = rnd.choice([(92, 70, 52, 255), (110, 84, 60, 255), (80, 62, 48, 255)])
        d.rectangle([x, h - ch, x + cw, h], fill=col, outline=TINTA, width=3)
        d.polygon([(x - 10, h - ch), (x + cw / 2, h - ch - 70), (x + cw + 10, h - ch)], fill=(60, 40, 30, 255))
        d.rectangle([x + cw * .3, h - ch + 40, x + cw * .5, h - ch + 80], fill=(240, 200, 110, 255))
        x += cw + 6
    return im


def mano_balon(col, h=360):
    im = silueta('pie', col, h).copy()
    d = ImageDraw.Draw(im)
    # pelota en los brazos
    cx, cy, r = im.width / 2, h * .47, h * .11
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 90, 45, 255), outline=TINTA, width=4)
    return im


# ---------------------------------------------------------------- fondo
FONDOS = {}


def fondo(clave):
    if clave in FONDOS:
        return FONDOS[clave]
    acento = dict(PARADAS).get(clave, '#C98A2E') if clave not in ('base', 'lluvia', 'oro') else ('#C98A2E' if clave != 'lluvia' else MUSG)
    im = grad_v(W, H, '#F7ECD4', '#E7CFA0')
    rnd = random.Random(11)
    luz = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(luz)
    for _ in range(18):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H * .8), rnd.uniform(60, 160)
        ld.ellipse([x - r, y - r, x + r, y + r], fill=hexc(acento, rnd.randint(14, 30)))
    im.alpha_composite(luz.filter(ImageFilter.GaussianBlur(40)))
    fib = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fib)
    for _ in range(500):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        L = rnd.uniform(10, 40)
        fd.line([(x, y), (x + L, y + rnd.uniform(-4, 4))], fill=(150, 110, 60, rnd.randint(10, 30)), width=1)
    im.alpha_composite(fib)
    if clave == 'lluvia':
        g = Image.new('RGBA', (W, H), (40, 60, 50, 110))
        im.alpha_composite(g)
    # viñeta
    v = Image.new('L', (W, H), 0)
    vd = ImageDraw.Draw(v)
    for k in range(40):
        a = int(150 * (1 - k / 40) ** 2)
        vd.rectangle([k * 6, k * 6, W - k * 6, H - k * 6], outline=a, width=6)
    vv = Image.new('RGBA', (W, H), (90, 55, 20, 0))
    vv.putalpha(v.filter(ImageFilter.GaussianBlur(30)))
    im.alpha_composite(vv)
    # franja de césped al pie (con rayas), bajo los subtítulos
    cz = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cz)
    for i in range(8):
        ya = 1600 + i * 40
        cd.rectangle([0, ya, W, ya + 40], fill=(52, 128, 66, 255) if i % 2 == 0 else (45, 114, 58, 255))
    cd.line([(0, 1602), (W, 1602)], fill=(255, 255, 255, 150), width=3)
    im.alpha_composite(cz)
    FONDOS[clave] = im
    return im


def lluvia(im, t, n=160, alpha=90):
    d = ImageDraw.Draw(im, 'RGBA')
    rnd = random.Random(5)
    for _ in range(n):
        x0, y0, sp = rnd.uniform(-200, W), rnd.uniform(0, H), rnd.uniform(1400, 2000)
        y = (y0 + t * sp) % (H + 200) - 100
        x = x0 + (y * 0.25)
        d.line([(x, y), (x - 10, y + 40)], fill=(220, 235, 255, alpha), width=2)


def cabecera(im, t):
    marca = cached('marca', lambda: texto_img('LA PIZARRA DEL HINCHA', F(ANTON, 44), AMA, stroke=3))
    im.alpha_composite(marca, (40, 50))
    chip = P('HISTORIA DEL FÚTBOL · CAP. 1', 26, BLANCO, TINTA, padx=20, pady=10)
    im.alpha_composite(chip, (W - 40 - chip.width, 54))


def linea_tiempo(im, t, activo, aparece=None):
    d = ImageDraw.Draw(im, 'RGBA')
    y = 140
    xs = [260 + i * 140 for i in range(5)]
    d.line([(xs[0], y), (xs[-1], y)], fill=(43, 26, 14, 90), width=5)
    if activo is not None and activo >= 0:
        d.line([(xs[0], y), (xs[min(activo, 4)], y)], fill=hexc(VERM), width=6)
    for i, (nom, col) in enumerate(PARADAS):
        k = 1.0
        if aparece is not None:
            k = clamp((t - aparece[i]) / 0.25)
            if k <= 0:
                continue
        r = 11 * back(k)
        if activo is not None and i == activo:
            pr = 19 + 3 * math.sin(t * 6)
            d.ellipse([xs[i] - pr, y - pr, xs[i] + pr, y + pr], fill=hexc(col, 90))
            r = 14 * back(k)
        fill = hexc(col) if (aparece is not None or (activo is not None and i <= activo)) else (200, 180, 150, 255)
        d.ellipse([xs[i] - r, y - r, xs[i] + r, y + r], fill=fill, outline=TINTA, width=3)
        tx = cached(('lt', nom), lambda nom=nom: texto_img(nom, F(ANTON, 28), TINTA, pad=4))
        im.alpha_composite(tx, (int(xs[i] - tx.width / 2), y + 15))


def toast_guardar(im, t, t0):
    if not (t0 <= t < t0 + 2.0):
        return
    el = cached('toast_g', lambda: _toast())
    u = eo((t - t0) / .35) if t < t0 + 1.6 else 1 - eo((t - t0 - 1.6) / .4)
    pegar(im, el, W - 40 - el.width / 2 + (1 - u) * 400, 300)


def _toast():
    p = pill_img('      GUÁRDALO', F(POP_B, 36), (17, 17, 17, 255), AMA, padx=24, pady=12, borde=TINTA)
    p.alpha_composite(icono_guardar(44, TINTA), (22, (p.height - 44) // 2))
    return p


# ---------------------------------------------------------------- escenas
def escena_portada(im):
    pegar(im, P('GUARDA ESTE VIDEO', 40, (17, 17, 17, 255), AMA, padx=40, pady=16), W / 2, 250)
    pegar(im, T('¿DÓNDE NACIÓ', 150), W / 2, 420)
    pegar(im, T('EL FÚTBOL?', 170, VERM), W / 2, 590)
    pegar(im, cached('porteria', porteria_bambu), W / 2, 1010, k=0.9)
    pegar(im, cached('bal_port', lambda: balon_antiguo(80)), W / 2, 870)
    pegar(im, P('LA HISTORIA DEL FÚTBOL · CAPÍTULO 1', 36, BLANCO, VERM, padx=26, pady=12), W / 2, 1330)


def escena_gancho(im, t):
    # «dron que baja»: el arco de bambú se acerca desde muy arriba
    u = eo(t / 1.8)
    k = 0.3 + 0.62 * u
    pegar(im, cached('porteria', porteria_bambu), W / 2, 760 + 250 * u, k=k)
    bal = cached('bal_g', lambda: balon_antiguo(80))
    pegar(im, bal, W / 2 + 6 * math.sin(t * 4), 760 + 250 * u - 140 * k, k=k / 0.9)
    pop(im, P('GUARDA ESTE VIDEO', 40, (17, 17, 17, 255), AMA, padx=40, pady=16), W / 2, 250, t, 0.05, 0.3)
    pop(im, T('¿DÓNDE NACIÓ', 150), W / 2, 420, t, 0.35)
    pop(im, T('EL FÚTBOL?', 170, VERM), W / 2, 590, t, 0.6)
    ti = wt('L01', 'inglaterra') - 0.15
    pop(im, cached('ing', bandera_ing), W / 2 - 240, 1240, t, ti)
    pop(im, P('¿INGLATERRA?', 40, BLANCO, TINTA), W / 2 - 240, 1340, t, ti + 0.1)
    tm = wt('L01', 'media') - 0.1
    pop(im, sello('SOLO MEDIA', VERM, 70, -6, 'RAZÓN'), W / 2 + 230, 1260, t, tm)


def escena_adelanto(im, t):
    t0 = S['L02']
    pop(im, T('LA HISTORIA', 130), W / 2, 300, t, t0)
    pop(im, T('DEL FÚTBOL', 130, VERM), W / 2, 440, t, t0 + 0.2)
    pop(im, P('CAPÍTULO 1 · LOS ORÍGENES', 44, BLANCO, TINTA, padx=34, pady=14), W / 2, 580, t, t0 + 0.45)
    filas = [('CHINA', 'tsu chu'), ('JAPÓN', 'kemari'), ('ROMA', 'harpastum'), ('1314', 'Londres lo prohíbe'), ('1863', 'nace la FA')]
    for i, (a, b) in enumerate(filas):
        col = PARADAS[i][1]
        el = cached(('fila', a), lambda a=a, b=b, col=col: _fila(a, b, col))
        desliza(im, el, W / 2, 720 + i * 104, t, t0 + 0.7 + i * 0.22, desde=1 if i % 2 == 0 else -1)
    tf = wt('L02', 'final') - 0.2
    pop(im, P('AL FINAL: ¿POR QUÉ «SOCCER»?', 40, TINTA, AMA, padx=30, pady=14, borde=TINTA), W / 2 + 60, 1290, t, tf)
    pop(im, cached(('cand', 0), lambda: candado(0.0, s=110)), W / 2 - 330, 1280, t, tf + 0.1)


def _fila(a, b, col):
    im = Image.new('RGBA', (760, 92), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 755, 88], radius=22, fill=(255, 250, 238, 240), outline=hexc(col), width=5)
    d.rounded_rectangle([0, 0, 250, 88], radius=22, fill=hexc(col))
    d.text((125, 44), a, font=F(ANTON, 52), fill=BLANCO, anchor='mm')
    d.text((280, 44), b, font=F(POP_B, 40), fill=TINTA, anchor='lm')
    return im


def escena_cuju(im, t):
    t0 = S['L03']
    pop(im, P('CHINA · HACE MÁS DE 2000 AÑOS', 40, BLANCO, VERM), W / 2, 250, t, t0)
    tn = wt('L03', '2000') - 0.2
    if t >= tn:
        n = int(2000 * eo((t - tn) / 1.1))
        el = texto_img(f'+{n}', F(ANTON, 150), hexc(VERM))
        pegar(im, el, W / 2 - 120, 420)
        pop(im, T('AÑOS', 70), W / 2 + 200, 440, t, tn)
    # arco de bambú a la derecha
    gx, gy = 760, 860
    pop(im, cached('port_s', lambda: porteria_bambu(460, 420)), gx, gy, t, t0 + 0.3)
    ts = wt('L03', 'soldados') - 0.1
    for i in range(2):
        pop(im, cached(('sold', i), lambda i=i: silueta('patea' if i == 0 else 'pie', JADE, 300)), 170 + i * 150, 940, t, ts + i * 0.12)
    pop(im, P('TSU CHU (cuju)', 36, BLANCO, JADE, padx=22, pady=10), 250, 1130, t, wt('L03', 'tsu') - 0.1)
    # pelota y materiales
    tp = wt('L03', 'pelota') - 0.1
    ta = wt('L03', 'abertura') - 0.1
    bal = cached('bal_c', lambda: balon_antiguo(56))
    if t >= tp:
        if t < ta:
            pop(im, bal, 430, 720, t, tp)
        else:
            u = eo((t - ta) / 0.8)
            x = 430 + (gx - 430) * u
            y = 720 + (gy - 210 * (460 / 620) * 0 - 75 - 720) * u - 120 * math.sin(math.pi * u)
            pegar(im, bal, x, y, k=1 - 0.25 * u)
    for i, (w_, lab) in enumerate([('cuero', 'CUERO'), ('plumas', 'PLUMAS'), ('pelo', 'PELO')]):
        pop(im, P(lab, 32, BLANCO, TINTA, padx=18, pady=8), 230 + i * 190, 590, t, wt('L03', w_) - 0.1, fin=ta + 0.3)
    if t >= ta:
        # cota de la abertura (30–40 cm)
        u = eo((t - ta - 0.2) / 0.5)
        d = ImageDraw.Draw(im, 'RGBA')
        cx, cy = gx, gy - 210 + 150 * (460 / 620) + 30 + B.DY
        half = 46 * u
        d.line([(cx - half, cy - 70), (cx + half, cy - 70)], fill=hexc(VERM), width=6)
        for s_ in (-1, 1):
            d.line([(cx + s_ * half, cy - 82), (cx + s_ * half, cy - 58)], fill=hexc(VERM), width=6)
        pop(im, P('30–40 cm', 44, BLANCO, VERM, padx=22, pady=10), cx, cy - 150 - B.DY, t, ta + 0.3)


def escena_fifa(im, t):
    t0 = S['L04']
    pegar(im, cached('port_s', lambda: porteria_bambu(460, 420)), 760, 860, alpha=0.35)
    pop(im, P('FUENTE: FIFA', 40, BLANCO, TINTA), W / 2, 260, t, t0 - 0.2)
    pop(im, sello('LA FORMA MÁS ANTIGUA', VERM, 92, -5, 'DEL JUEGO CON PRUEBAS'), W / 2, 620, t, wt('L04', 'forma') - 0.15)
    pop(im, P('manual militar · siglos III y II a. C.', 38, TINTA, AMA, padx=26, pady=12, borde=TINTA), W / 2, 1000, t, wt('L04', 'juego') - 0.1)


def escena_kemari(im, t):
    t0 = S['L05']
    pop(im, cached('jap', bandera_jap), 230, 300, t, t0)
    pop(im, T('JAPÓN · KEMARI', 96, ROSA), W / 2 + 90, 300, t, t0 + 0.1)
    pop(im, P('SIGLOS DESPUÉS', 44, BLANCO, ROSA, padx=30, pady=12), W / 2, 440, t, wt('L05', 'siglos') - 0.15)
    cx, cy, R = W / 2, 860, 300
    for i in range(6):
        a = -math.pi / 2 + i * 2 * math.pi / 6
        x, y = cx + R * math.cos(a), cy + R * 0.55 * math.sin(a)
        pop(im, cached(('kem', i % 2), lambda i=i: silueta('pie' if i % 2 else 'celebra', ROSA, 230)), x, y, t, t0 + 0.2 + i * 0.08)
    # el balón salta de uno a otro sin caer
    if t >= t0 + 0.7:
        tt = (t - t0 - 0.7) / 0.6
        i0 = int(tt) % 6; u = tt - int(tt)
        a0 = -math.pi / 2 + i0 * 2 * math.pi / 6
        a1 = a0 + 2 * math.pi / 6
        x = cx + R * math.cos(a0 + (a1 - a0) * u)
        y = cy + R * .55 * math.sin(a0 + (a1 - a0) * u) - 150 - 90 * math.sin(math.pi * u)
        pegar(im, cached('bal_k', lambda: balon_antiguo(40)), x, y)
    pop(im, sello('¡TODAVÍA SE JUEGA!', ROSA, 76, 4), W / 2, 1220, t, wt('L05', 'todavía') - 0.1)


def escena_roma(im, t):
    t0 = S['L06']
    pop(im, T('ROMA · HARPASTUM', 100, MORA), W / 2, 300, t, t0)
    d = ImageDraw.Draw(im, 'RGBA')
    x1, y1, x2, y2 = 160, 560 + B.DY, 920, 1030 + B.DY
    tc = wt('L06', 'cancha') - 0.15
    tl = wt('L06', 'línea') - 0.1
    if t >= t0 + 0.2:
        d.rectangle([x1, y1, x2, y2], fill=(200, 175, 120, 120))
    if t >= tc:
        u = eo((t - tc) / 0.8)
        per = 2 * (x2 - x1) + 2 * (y2 - y1)
        L = per * u
        pts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)]
        acc = 0
        for a, b in zip(pts, pts[1:]):
            seg = math.dist(a, b)
            if acc + seg <= L:
                d.line([a, b], fill=hexc(MORA), width=10)
            elif acc < L:
                f = (L - acc) / seg
                d.line([a, (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)], fill=hexc(MORA), width=10)
            acc += seg
        pop(im, P('LÍNEAS DE BORDE', 36, BLANCO, MORA, padx=20, pady=10), W / 2, y2 - B.DY + 70, t, tc + 0.3)
    if t >= tl:
        u = eo((t - tl) / 0.5)
        xm = (x1 + x2) / 2
        d.line([(xm, y1), (xm, y1 + (y2 - y1) * u)], fill=hexc(AMA[:3] if False else '#E8B021'), width=10)
        pop(im, P('LÍNEA CENTRAL', 36, TINTA, '#E8B021', padx=20, pady=10), xm, y1 - B.DY - 60, t, tl + 0.2)
    for i in range(3):
        pop(im, cached(('rom_a', i), lambda: silueta('pie', MORA, 170)), 280 + i * 70, 760 + (i % 2) * 120, t, t0 + 0.4 + i * 0.1)
        pop(im, cached(('rom_b', i), lambda: silueta('pie', '#E8B021', 170)), 800 - i * 70, 760 + ((i + 1) % 2) * 120, t, t0 + 0.5 + i * 0.1)
    if t >= t0 + 0.6:
        pegar(im, cached('bal_r', lambda: balon_antiguo(30)), (x1 + x2) / 2 + 60 * math.sin(t * 2.2), 800 + 20 * math.cos(t * 3))
    pop(im, P('FUENTE: FIFA', 32, BLANCO, TINTA, padx=20, pady=8), W / 2, 1230, t, t0 + 0.8)


def escena_medieval(im, t):
    t0 = S['L07']
    im.alpha_composite(cached('casas', casas), (0, 560))
    pop(im, T('INGLATERRA MEDIEVAL', 92, BLANCO, stroke=5, sf=TINTA), W / 2, 300, t, t0)
    tp = wt('L07', 'pueblos') - 0.1
    pop(im, P('PUEBLO  vs.  PUEBLO', 46, BLANCO, TINTA, padx=30, pady=12), W / 2, 430, t, tp)
    # dos multitudes que empujan hacia la pelota (barro)
    d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse([60, 1080 + B.DY, W - 60, 1260 + B.DY], fill=(90, 66, 40, 200))
    rnd = random.Random(9)
    pos = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(16)]
    u = eo((t - tp) / 1.2) if t >= tp else 0
    for i, (a, b) in enumerate(pos):
        lado = -1 if i < 8 else 1
        col = JADE if lado < 0 else NARA
        x = W / 2 + lado * (520 - 300 * u) + a * 90 + 8 * math.sin(t * 9 + i)
        y = 1040 + b * 70
        pegar(im, cached(('mob', col, i % 3), lambda col=col, i=i: silueta(['patea', 'pie', 'celebra'][i % 3], col, 230)), x, y)
    if t >= tp:
        pegar(im, cached('bal_m', lambda: balon_antiguo(42)), W / 2 + 30 * math.sin(t * 5), 1130 + 10 * math.cos(t * 7))
    lluvia(im, t)


def escena_1314(im, t):
    t0 = S['L08']
    im.alpha_composite(cached('casas', casas), (0, 560))
    lluvia(im, t, n=120, alpha=70)
    ts = wt('L08', 'sábado') - 0.15
    pop(im, tarjeta_fecha('SÁBADO 13 DE ABRIL', 'DE 1314', MUSG), W / 2, 330, t, ts)
    pop(im, P('LONDRES', 44, BLANCO, TINTA, padx=30, pady=12), W / 2 - 250, 1180, t, wt('L08', 'londres') - 0.1)
    tr = wt('L08', 'rey') - 0.1
    pop(im, cached('corona', corona), W / 2 + 120, 1160, t, tr)
    pop(im, P('EDUARDO II', 44, BLANCO, '#8A5A12', padx=26, pady=12), W / 2 + 300, 1180, t, tr + 0.1)
    tp = wt('L08', 'prohibieron') - 0.12
    if t >= tp:
        k = 1.7 - 0.7 * eo((t - tp) / 0.22)
        pegar(im, sello('¡PROHIBIDO!', '#C81E2A', 140, -8), W / 2, 760, k=k, alpha=clamp((t - tp) / 0.12))


def escena_colegios(im, t):
    t0 = S['L09']
    pop(im, T('Y LUEGO:', 70, TINTA), W / 2, 270, t, t0)
    pop(im, T('CADA COLEGIO, SUS REGLAS', 82, AZUL), W / 2, 370, t, t0 + 0.15)
    d = ImageDraw.Draw(im, 'RGBA')
    tm = wt('L09', 'manos') - 0.15
    tpi = wt('L09', 'pies') - 0.15
    if t >= tm:
        u = eo((t - tm) / 0.35)
        d.rounded_rectangle([60 - (1 - u) * 500, 470 + B.DY, 520 - (1 - u) * 500, 1180 + B.DY], radius=30, fill=hexc(JADE, 230))
        pegar(im, cached('manob', lambda: mano_balon(BLANCO[:3] and '#FFFFFF', 420)), 290 - (1 - u) * 500, 840)
        pegar(im, T('CON LAS MANOS', 54, BLANCO), 290 - (1 - u) * 500, 560)
    if t >= tpi:
        u = eo((t - tpi) / 0.35)
        d.rounded_rectangle([560 + (1 - u) * 500, 470 + B.DY, 1020 + (1 - u) * 500, 1180 + B.DY], radius=30, fill=hexc(NARA, 235))
        pegar(im, cached('pieb', lambda: silueta('patea', '#FFFFFF', 420)), 790 + (1 - u) * 500, 840)
        pegar(im, cached('bal_pie', lambda: balon_antiguo(34)), 900 + (1 - u) * 500, 930)
        pegar(im, T('SOLO LOS PIES', 54, BLANCO), 790 + (1 - u) * 500, 560)
    if t >= tpi + 0.3:
        pop(im, cached('vs', lambda: texto_img('VS', F(ANTON, 90), AMA, stroke=6)), W / 2, 820, t, tpi + 0.3)


def escena_taberna(im, t):
    t0 = S['L10']
    tl = wt('L10', 'lunes') - 0.15
    pop(im, tarjeta_fecha('LUNES 26 DE OCTUBRE', 'DE 1863', AZUL), W / 2, 330, t, tl)
    tt = wt('L10', 'taberna') - 0.15
    if t >= tt:
        u = eo((t - tt) / 0.6)
        pegar(im, cached('taberna', taberna), W / 2, 900 + (1 - u) * 80, k=0.85 + 0.15 * u, alpha=clamp((t - tt) / 0.3))
        pop(im, P('LONDRES', 36, BLANCO, TINTA, padx=22, pady=10), W / 2 - 300, 620, t, tt + 0.3)
    tn = wt('L10', 'nació') - 0.1
    pop(im, P('NACE LA FOOTBALL ASSOCIATION (FA)', 40, TINTA, AMA, padx=26, pady=14, borde=TINTA), W / 2, 1270, t, tn)


def escena_reglas(im, t):
    t0 = S['L11']
    pop(im, T('LAS REGLAS DE LA FA', 96, AZUL), W / 2, 280, t, t0)
    pop(im, P('aprobadas el martes 8 de diciembre de 1863', 32, BLANCO, TINTA, padx=22, pady=10), W / 2, 380, t, t0 + 0.3)
    pop(im, regla_x('Correr con la pelota en las manos', AZUL), W / 2, 540, t, wt('L11', 'correr') - 0.15)
    pop(im, regla_x('Patear al rival', AZUL), W / 2, 690, t, wt('L11', 'patear') - 0.15)
    tb = wt('L11', 'blackheath') - 0.15
    pop(im, P('BLACKHEATH SE VA', 44, BLANCO, '#8A2A1A', padx=28, pady=12), W / 2, 880, t, tb)
    tr = wt('L11', 'rugby') - 0.25
    if t >= tb + 0.2:
        pegar(im, cached('bal_f', lambda: balon_antiguo(60)), 300, 1080)
        pegar(im, T('FÚTBOL', 56, AZUL), 300, 1190)
    if t >= tr:
        u = eo((t - tr) / 0.5)
        pegar(im, cached('rugby', balon_rugby), 600 + 180 * u, 1080, alpha=clamp(u * 2))
        pegar(im, T('RUGBY (RFU, 1871)', 50, '#8A2A1A'), 780, 1190, alpha=clamp(u * 2))
        d = ImageDraw.Draw(im, 'RGBA')
        d.line([(420, 1080 + B.DY), (420 + 140 * u, 1080 + B.DY)], fill=hexc('#8A2A1A'), width=8)


def escena_soccer(im, t):
    t0 = S['L12']
    pop(im, T('¿Y SOCCER?', 120, VERM), W / 2, 290, t, t0)
    pop(im, P('Inglaterra · años 1880', 40, BLANCO, TINTA, padx=26, pady=12), W / 2, 420, t, wt('L12', 'años') - 0.1)
    ta = wt('L12', 'acortaron') - 0.15
    ts = wt('L12', 'association') - 0.15
    if t >= ts:
        f = F(ANTON, 128)
        palabra = 'ASSOCIATION'
        d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        wtot = d0.textlength(palabra, font=f)
        x = W / 2 - wtot / 2
        y = 640 + B.DY
        u = clamp((t - ta) / 0.4) if t >= ta else 0
        d = ImageDraw.Draw(im, 'RGBA')
        for i, ch in enumerate(palabra):
            resalta = 2 <= i <= 4
            col = hexc(VERM) if resalta and u > 0 else (43, 26, 14, int(255 * (1 - 0.7 * u)) if not resalta else 255)
            d.text((x, y), ch, font=f, fill=col, anchor='lm')
            if resalta and u > 0:
                d.line([(x, y + 70), (x + d0.textlength(ch, font=f), y + 70)], fill=hexc(VERM), width=8)
            x += d0.textlength(ch, font=f)
    tp = wt('L12', 'palabra') - 0.1
    if t >= ta + 0.5:
        pop(im, P('de ASSOC sale SOC + CER', 46, BLANCO, TINTA, padx=30, pady=12), W / 2, 820, t, ta + 0.5)
    if t >= tp:
        k = 1.6 - 0.6 * eo((t - tp) / 0.25)
        pegar(im, T('SOCCER', 200, VERM, stroke=8, sf=(255, 250, 238, 255)), W / 2, 1060, k=k, alpha=clamp((t - tp) / 0.12))


def escena_cierre(im, t):
    t0 = S['L13']
    pop(im, T('¿TÚ QUÉ', 150), W / 2, 330, t, t0)
    pop(im, T('CREÍAS?', 150, VERM), W / 2, 500, t, t0 + 0.15)
    te = wt('L13', 'mándaselo') - 0.1
    el = cached('env', lambda: _env())
    pop(im, el, W / 2, 720, t, te)
    for i, (nom, col) in enumerate(PARADAS):
        pop(im, P(nom, 40, BLANCO, col, padx=18, pady=8), 150 + i * 195, 1000, t, t0 + 0.5 + i * 0.12)


def _env():
    p = pill_img('      Mándaselo al pata que jura que el fútbol es inglés', F(POP_B, 32), BLANCO, TINTA, padx=24, pady=16, borde=AMA)
    p.alpha_composite(icono_avion(44), (22, (p.height - 44) // 2))
    return p


def escena_placa(im, t):
    t0 = S['L14'] - 0.15
    u = eo((t - t0) / 0.5)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([0, 0, W, H], fill=(20, 12, 6, int(215 * u)))
    pop(im, cached('bal_pl', lambda: balon_antiguo(100)), W / 2, 360, t, t0)
    pop(im, cached('pl1', lambda: texto_img('LA PIZARRA', F(ANTON, 150), AMA, stroke=7)), W / 2, 560, t, t0 + 0.1)
    pop(im, cached('pl2', lambda: texto_img('DEL HINCHA', F(ANTON, 150), AMA, stroke=7)), W / 2, 720, t, t0 + 0.2)
    ts = wt('L14', 'síguenos') - 0.1
    if t >= ts:
        b = cached('btn', B.btn_seguir)
        pop(im, b, W / 2, 900, t, ts)
        if t > ts + 0.4:
            pegar(im, b, W / 2, 900, k=1 + 0.04 * math.sin((t - ts) * 7))
    pop(im, cached('t_quiza', lambda: texto_img('quizá no te volvamos a aparecer', F(POP_B, 40), BLANCO, stroke=2)), W / 2, 1020, t, wt('L14', 'quizá'))
    tc = wt('L14', 'capítulo') - 0.15
    if t >= tc:
        pop(im, cached('cap2', _cap2), W / 2 + 40, 1180, t, tc)
        pop(im, cached(('cand', 1), lambda: candado(0.0, s=96)), 150, 1175, t, tc + 0.1)
    tz = E['L14'] + 0.1
    for i, (ic, tx) in enumerate([('g', 'Guárdalo'), ('e', 'Envíalo'), ('s', 'Síguenos')]):
        el = cached(('ic', ic), lambda ic=ic, tx=tx: B.icono_txt(ic, tx))
        pop(im, el, 240 + i * 300, 1340, t, tz + i * 0.12)
    if t > tz + 0.5:
        uu = clamp((t - tz - 0.5) / 3.0)
        pegar(im, cached('bal_rueda', lambda: balon_antiguo(50)).rotate(-uu * 720, resample=Image.BICUBIC), -80 + uu * 1240, 1560)


def _cap2():
    a = texto_img('EN EL CAPÍTULO 2:', F(POP_B, 36), TINTA)
    b = texto_img('EL PRIMER PARTIDO OFICIAL ENTRE SELECCIONES', F(ANTON, 50), TINTA)
    w = max(a.width, b.width) + 50
    h = a.height + b.height + 24
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=24, fill=AMA, outline=TINTA, width=4)
    im.alpha_composite(a, ((w - a.width) // 2, 8))
    im.alpha_composite(b, ((w - b.width) // 2, a.height))
    return im


# ---------------------------------------------------------------- composición por tiempo
ESC = [  # (inicio, fondo, función, parada activa)
    (0.0, 'base', escena_gancho, None),
    (S['L02'] - 0.15, 'base', escena_adelanto, -1),
    (S['L03'] - 0.3, 'CHINA', escena_cuju, 0),
    (S['L04'] - 0.25, 'CHINA', escena_fifa, 0),
    (S['L05'] - 0.3, 'JAPÓN', escena_kemari, 1),
    (S['L06'] - 0.3, 'ROMA', escena_roma, 2),
    (S['L07'] - 0.3, 'lluvia', escena_medieval, 3),
    (S['L08'] - 0.25, 'lluvia', escena_1314, 3),
    (S['L09'] - 0.3, '1863', escena_colegios, 4),
    (S['L10'] - 0.3, '1863', escena_taberna, 4),
    (S['L11'] - 0.3, '1863', escena_reglas, 4),
    (S['L12'] - 0.3, 'base', escena_soccer, 4),
    (S['L13'] - 0.3, 'base', escena_cierre, 4),
]
COLB = {'CHINA': VERM, 'JAPÓN': ROSA, 'ROMA': MORA, 'lluvia': MUSG, '1863': AZUL, 'base': '#E8B021'}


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
    im = fondo(fk).copy()
    cabecera(im, t)
    fn(im, t)
    if idx == 1:
        ap = [S['L02'] + 0.7 + i * 0.22 for i in range(5)]
        linea_tiempo(im, t, None, aparece=ap)
    elif idx >= 2:
        linea_tiempo(im, t, act)
    toast_guardar(im, t, S['L09'] + 0.6)
    if t >= S['L14'] - 0.15:
        escena_placa(im, t)
    dt = t - t0
    if idx >= 1 and dt < 0.3:
        u = dt / 0.3
        d = ImageDraw.Draw(im, 'RGBA')
        x = int(W * (1 - eo(u)) * 1.2) - 100
        d.polygon([(x, 0), (x + 160, 0), (x + 60, H), (x - 100, H)], fill=hexc(COLB[fk], int(200 * (1 - u))))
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

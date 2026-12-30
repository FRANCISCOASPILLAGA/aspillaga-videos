# -*- coding: utf-8 -*-
"""REGLA 1 DE 17 · «El terreno de juego» — La Pizarra del Hincha. 1080x1920, 30 fps, 90 s.
Molde rápido 2D (PIL): cancha de día con césped en damero, vista cenital, cotas y fichas.
Dirección: el AMARILLO ataca hacia ARRIBA (arco de arriba); el AZUL defiende ese arco.
Fuente única: Regla 1, Reglas de Juego IFAB 2026/27 (theifab.com)."""
import sys, os, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/sim3d/pz15')
sys.path.insert(0, '/home/claude/sim3d/pz2d')
from base15 import *  # noqa
from base15 import _cache
import pz2d
from pz2d import punta, _trazo

CARP = '/home/claude/sim3d/pz15'
AMAR = '#FFD400'
AZUL = '#1F4FD8'
VERDE = (46, 204, 113, 255)
ROJO = (235, 60, 60, 255)
CIAN = (90, 220, 255, 255)
NEGRO = (17, 17, 17, 255)
ZY, ZH, ZW = 380, 950, 1080


def wtx(lid, pref, n=0, d=0.0):
    try:
        return wt(lid, pref, n) + d
    except KeyError:
        return S[lid] + d


def tramo(t, t0, t1):
    return eo(clamp((t - t0) / max(1e-6, t1 - t0)))


def lerp(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


def T(txt, size, col=BLANCO, stroke=7, font=None):
    f = font or ANTON
    return cached(('T', txt, size, str(col), stroke, f), lambda: texto_img(txt, F(f, size), col, stroke=stroke))


def P(txt, size, fg=NEGRO, bg=AMA, font=None, padx=26, pady=12, borde=None):
    f = font or ANTON
    return cached(('P', txt, size, str(fg), str(bg), f, str(borde)),
                  lambda: pill_img(txt, F(f, size), fg, bg, padx=padx, pady=pady, borde=borde))


# ---------------------------------------------------------------- césped y cancha
def textura():
    def f():
        rng = np.random.default_rng(7)
        n = rng.normal(0, 1, (ZH, ZW)).astype(np.float32)
        img = Image.fromarray(np.clip(128 + n * 34, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9))
        v = np.asarray(img).astype(np.float32) - 128
        lay = np.zeros((ZH, ZW, 4), np.uint8)
        lay[..., 0] = np.where(v > 0, 255, 0)
        lay[..., 1] = np.where(v > 0, 255, 40)
        lay[..., 2] = np.where(v > 0, 230, 0)
        lay[..., 3] = np.clip(np.abs(v) * 1.1, 0, 46).astype(np.uint8)
        return Image.fromarray(lay, 'RGBA')
    return cached('tex', f)


class Cam:
    def __init__(self, cx, cy, ppm):
        self.cx, self.cy, self.ppm = cx, cy, ppm

    def s(self, mx, my):
        return (ZW / 2 + (mx - self.cx) * self.ppm, ZH / 2 + (my - self.cy) * self.ppm)

    def g(self, mx, my):
        x, y = self.s(mx, my)
        return (x, y + ZY)


class Adapt:
    """Para usar pz2d.jugador y pz2d.balon (que llaman a c.p y c.ppm) en coordenadas de pantalla."""
    def __init__(self, cam):
        self.cam, self.ppm = cam, cam.ppm

    def p(self, mx, my):
        return self.cam.g(mx, my)


def lineas(d, cam, largo, ancho, lw, col):
    s = cam.s
    d.line([s(0, 0), s(ancho, 0), s(ancho, largo), s(0, largo), s(0, 0)], fill=col, width=lw, joint='curve')
    d.line([s(0, largo / 2), s(ancho, largo / 2)], fill=col, width=lw)
    cx, cy = s(ancho / 2, largo / 2)
    R = 9.15 * cam.ppm
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=col, width=lw)
    r = max(lw * 0.9, 0.22 * cam.ppm)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    m = ancho / 2
    for top in (True, False):
        y0 = 0 if top else largo
        sg = 1 if top else -1
        for hw, dep in [(20.16, 16.5), (9.16, 5.5)]:
            d.line([s(m - hw, y0), s(m - hw, y0 + sg * dep), s(m + hw, y0 + sg * dep), s(m + hw, y0)], fill=col, width=lw, joint='curve')
        px, py = s(m, y0 + sg * 11)
        d.ellipse([px - r, py - r, px + r, py + r], fill=col)
        R = 9.15 * cam.ppm
        ang = math.degrees(math.acos(5.5 / 9.15))
        a0 = 90 if top else 270
        d.arc([px - R, py - R, px + R, py + R], start=a0 - ang, end=a0 + ang, fill=col, width=lw)
        gx1, gy = s(m - 3.66, y0)
        gx2, _ = s(m + 3.66, y0)
        prof = 2.0 * cam.ppm * (-1 if top else 1)
        ya, yb = min(gy, gy + prof), max(gy, gy + prof)
        d.rectangle([gx1, ya, gx2, yb], fill=(235, 245, 255, 45))
        paso = max(4, 0.45 * cam.ppm)
        xx = gx1
        while xx <= gx2:
            d.line([(xx, ya), (xx, yb)], fill=(255, 255, 255, 80), width=1)
            xx += paso
        yy = ya
        while yy <= yb:
            d.line([(gx1, yy), (gx2, yy)], fill=(255, 255, 255, 80), width=1)
            yy += paso
        d.line([(gx1, gy), (gx1, gy + prof), (gx2, gy + prof), (gx2, gy)], fill=(255, 255, 255, 255), width=max(lw, 3), joint='curve')
    for (x, y, st) in [(0, 0, 0), (ancho, 0, 90), (ancho, largo, 180), (0, largo, 270)]:
        cx_, cy_ = s(x, y)
        R1 = 1.0 * cam.ppm
        d.arc([cx_ - R1, cy_ - R1, cx_ + R1, cy_ + R1], start=st, end=st + 90, fill=col, width=max(2, lw - 1))


def zona(cam, largo=105.0, ancho=68.0, alfa_lineas=1.0, banda=None, resalta=None):
    z = Image.new('RGBA', (ZW, ZH), hexc('#2C7D3A'))
    d = ImageDraw.Draw(z)
    cw, ch = ancho / 8, largo / 12
    c1, c2 = hexc('#46AC52'), hexc('#3B9A47')
    for i in range(-4, 12):
        for j in range(-4, 16):
            x1, y1 = cam.s(i * cw, j * ch)
            x2, y2 = cam.s((i + 1) * cw, (j + 1) * ch)
            if x2 < 0 or y2 < 0 or x1 > ZW or y1 > ZH:
                continue
            fuera = i < 0 or i > 7 or j < 0 or j > 11
            col = (c1 if (i + j) % 2 == 0 else c2)
            if fuera:
                col = tuple(int(c * 0.82) for c in col[:3]) + (255,)
            d.rectangle([x1, y1, x2 + 1, y2 + 1], fill=col)
    z.alpha_composite(textura())
    lay = Image.new('RGBA', (ZW, ZH), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    lw = max(3, int(round(0.12 * cam.ppm)))
    if banda is not None:
        dl.line([cam.s(0, banda[0]), cam.s(0, banda[1])], fill=(255, 255, 255, 245), width=lw)
    if alfa_lineas > 0:
        lineas(dl, cam, largo, ancho, lw, (255, 255, 255, int(235 * alfa_lineas)))
    if resalta:
        resalta(dl, cam, lw)
    z.alpha_composite(lay)
    return z


def poner(im, z):
    im.alpha_composite(z, (0, ZY))


def velo(im, a):
    lay = Image.new('RGBA', (ZW, ZH), (6, 14, 10, int(255 * a)))
    im.alpha_composite(lay, (0, ZY))


def ficha(im, cam, mx, my, color, num, borde='#FFFFFF', numc='#111111', halo=None, r_px=26):
    esc = r_px / (1.35 * cam.ppm)
    pz2d.jugador(im, Adapt(cam), mx, my, color, borde, num, num_col=numc, r_m=1.35, escala=esc, halo=halo)


def bal(im, cam, mx, my, r_px=13):
    pz2d.balon(im, Adapt(cam), mx, my, escala=r_px / (0.62 * cam.ppm))


def cota(im, p1, p2, txt, col=AMA, prog=1.0, off=(0, 0), size=50, fg=NEGRO):
    if prog <= 0:
        return
    d = ImageDraw.Draw(im)
    x1, y1 = p1
    x2, y2 = p2
    xe, ye = x1 + (x2 - x1) * prog, y1 + (y2 - y1) * prog
    ang = math.atan2(y2 - y1, x2 - x1)
    nx, ny = -math.sin(ang), math.cos(ang)
    d.line([(x1 + 1, y1 + 2), (xe + 1, ye + 2)], fill=(0, 0, 0, 150), width=8)
    d.line([(x1, y1), (xe, ye)], fill=col, width=6)
    for (px, py) in [(x1, y1)] + ([(x2, y2)] if prog >= 0.999 else []):
        d.line([(px - nx * 18, py - ny * 18), (px + nx * 18, py + ny * 18)], fill=col, width=5)
    if prog >= 0.999:
        L = math.hypot(x2 - x1, y2 - y1)
        k = min(26, L * 0.3)
        punta(d, (x2 - math.cos(ang) * k * 2, y2 - math.sin(ang) * k * 2), (x2 - math.cos(ang) * 3, y2 - math.sin(ang) * 3), col, k)
        punta(d, (x1 + math.cos(ang) * k * 2, y1 + math.sin(ang) * k * 2), (x1 + math.cos(ang) * 3, y1 + math.sin(ang) * 3), col, k)
        el = P(txt, size, fg, col, padx=20, pady=8)
        pegar(im, el, (x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1] - DY)


def tarjeta(color, s=230, rot=-12):
    def f():
        im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([s * 0.27 + 6, s * 0.08 + 8, s * 0.73 + 6, s * 0.92 + 8], radius=s * 0.06, fill=(0, 0, 0, 120))
        d.rounded_rectangle([s * 0.27, s * 0.08, s * 0.73, s * 0.92], radius=s * 0.06, fill=color, outline=(255, 255, 255, 255), width=7)
        return im.rotate(rot, expand=True, resample=Image.BICUBIC)
    return cached(('tarj', str(color), s, rot), f)


def check(s=90, col=VERDE):
    def f():
        im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([0, 0, s - 1, s - 1], fill=col, outline=(255, 255, 255, 255), width=5)
        d.line([(s * 0.26, s * 0.52), (s * 0.43, s * 0.7), (s * 0.75, s * 0.32)], fill=(255, 255, 255, 255), width=int(s * 0.12), joint='curve')
        return im
    return cached(('check', s), f)


def con_icono(icono, pill):
    im = Image.new('RGBA', (pill.width, pill.height), (0, 0, 0, 0))
    im.alpha_composite(pill)
    im.alpha_composite(icono, (30, (pill.height - icono.height) // 2))
    return im


def fondo15():
    def f():
        im = grad_v(W, H, '#0B1F2E', '#123321')
        return im
    return cached('f15', f)


def cabecera(im, t):
    marca = cached('marca', lambda: texto_img('LA PIZARRA DEL HINCHA', F(ANTON, 44), AMA, stroke=3))
    im.alpha_composite(marca, (40, 46))
    chip = cached('chip15', lambda: pill_img('REGLA 1 DE 17', F(POP_B, 30), BLANCO, hexc(AZUL), padx=22, pady=10,
                                            borde=(255, 255, 255, 160)))
    im.alpha_composite(chip, (W - 40 - chip.width, 48))
    fu = cached('fuente', lambda: texto_img('Fuente: Regla 1, Reglas de Juego IFAB 2026/27', F(POP_M, 26), (220, 230, 225, 255), stroke=2))
    im.alpha_composite(fu, (W - 40 - fu.width, 112))


def guarda():
    def f():
        p = pill_img('      GUARDA ESTE VIDEO', F(ANTON, 60), NEGRO, AMA, padx=34, pady=14)
        p.alpha_composite(icono_guardar(60, NEGRO), (30, (p.height - 60) // 2))
        return p
    return cached('guarda', f)


# ---------------------------------------------------------------- escenas
def esc_portada(im, t):
    cam = Cam(34, 52.5, 7.6)
    poner(im, zona(cam))
    velo(im, 0.5)
    pegar(im, guarda(), W / 2, 250)
    pegar(im, T('REGLA 1 DE 17', 150, AMA, 9), W / 2, 520)
    pegar(im, T('¿CUÁNTO MIDE', 118, BLANCO, 8), W / 2, 760)
    pegar(im, T('UNA CANCHA?', 118, BLANCO, 8), W / 2, 900)
    pegar(im, P('90 O 120 METROS: LAS DOS VALEN', 58, NEGRO, AMA), W / 2, 1110)
    pegar(im, P('EL TERRENO DE JUEGO · IFAB 2026/27', 40, BLANCO, (0, 0, 0, 200), font=POP_B, borde=AMA), W / 2, 1240)


def esc_gancho(im, t):
    t_120 = wtx('L01', '120', d=-0.15)
    L = 90 + 30 * tramo(t, t_120, t_120 + 1.1)
    u = tramo(t, 1.55, 3.2)
    ppm = 150 * (6.9 / 150) ** u
    cam = Cam(34 * u ** 2.5, 51.0 + (L / 2 - 51.0) * u, ppm)
    pinta = clamp((t - 0.4) / 1.1)
    lin = clamp((t - 1.9) / 0.7)
    z = zona(cam, L, 68, alfa_lineas=lin, banda=(47.6, 47.6 + 6.8 * pinta) if lin < 1 else None)
    poner(im, z)
    if t < 1.6:
        rng = random.Random(int(t * 30))
        x, y = cam.g(0, 47.6 + 6.8 * pinta)
        d = ImageDraw.Draw(im)
        for _ in range(40):
            rx, ry = rng.gauss(0, 26), rng.gauss(-8, 18)
            r = rng.uniform(2, 6)
            if ZY + 8 < y + ry < ZY + ZH - 8:
                d.ellipse([x + rx - r, y + ry - r, x + rx + r, y + ry + r], fill=(255, 255, 255, rng.randint(120, 230)))
        pegar(im, P('LÍNEA DE CAL', 44, NEGRO, BLANCO, font=POP_B), W / 2 + 230, 1180)
    if t < 2.1:
        a = 1.0 if t < 1.8 else clamp((2.1 - t) / 0.3)
        pegar(im, T('¿CUÁNTO MIDE', 120, BLANCO, 9), W / 2, 640, k=1 + 0.02 * math.sin(t * 5), alpha=a)
        pegar(im, T('UNA CANCHA?', 120, AMA, 9), W / 2, 790, k=1 + 0.02 * math.sin(t * 5), alpha=a)
    t90 = wtx('L01', '90', d=-0.1)
    if t >= max(t90, 2.4):
        p1, p2 = cam.g(68 + 5.5, 0), cam.g(68 + 5.5, L)
        cota(im, p1, p2, f'{int(round(L))} m', AMA, prog=tramo(t, max(t90, 2.4), max(t90, 2.4) + 0.5), off=(0, 0), size=62)
    tv = wtx('L01', 'valen', d=-0.15)
    if t < tv:
        a = 1.0 if t < tv - 0.25 else clamp((tv - t) / 0.25)
        pegar(im, guarda(), W / 2, 250, k=1 + 0.03 * math.sin(t * 6), alpha=a)
    if t >= tv:
        pop(im, P('90 m', 60, NEGRO, AMA), 115, 780, t, tv)
        pop(im, check(70), 245, 780, t, tv + 0.1)
        pop(im, P('120 m', 60, NEGRO, AMA), 125, 920, t, tv + 0.2)
        pop(im, check(70), 265, 920, t, tv + 0.3)
        pop(im, T('¡LAS DOS VALEN!', 104, VERDE, 8), W / 2, 300, t, tv)


def esc_titulo(im, t):
    t0 = S['L02'] - 0.15
    cam = Cam(34, 52.5, 7.0 + 0.8 * tramo(t, t0, E['L02']))
    poner(im, zona(cam))
    velo(im, 0.6)
    pop(im, T('REGLA 1 DE 17', 160, AMA, 9), W / 2, 600, t, t0 + 0.05)
    pop(im, T('EL TERRENO', 120, BLANCO, 8), W / 2, 790, t, wtx('L02', 'terreno', d=-0.15))
    pop(im, T('DE JUEGO', 120, BLANCO, 8), W / 2, 920, t, wtx('L02', 'juego', d=-0.15))
    pop(im, P('Reglas de Juego IFAB 2026/27', 44, BLANCO, hexc(AZUL), font=POP_B, borde=(255, 255, 255, 200)), W / 2, 1080, t,
        wtx('L02B', 'ifab', d=-0.15))
    pop(im, P('Vigentes desde el miércoles 1 de julio de 2026', 38, NEGRO, AMA, font=POP_B), W / 2, 1185, t,
        wtx('L02B', 'vigentes', d=-0.1))
    pop(im, P('EN VIGOR', 40, BLANCO, (30, 150, 80, 255), font=POP_B), W / 2, 1290, t, wtx('L02B', '2026', d=-0.05))


def baldosa(tipo, s=290):
    def f():
        rng = random.Random({'natural': 1, 'artificial': 2, 'hibrido': 3}[tipo])
        base = Image.new('RGBA', (s, s), hexc('#3E9E4A' if tipo != 'artificial' else '#22B14C'))
        d = ImageDraw.Draw(base)
        if tipo in ('natural', 'hibrido'):
            for _ in range(1300):
                x, y = rng.uniform(0, s), rng.uniform(0, s)
                L = rng.uniform(9, 24)
                a = rng.uniform(-0.6, 0.6)
                c = rng.choice([(40, 120, 50, 255), (70, 160, 70, 255), (100, 185, 85, 255), (30, 100, 40, 255)])
                d.line([(x, y), (x + math.sin(a) * L, y - math.cos(a) * L)], fill=c, width=3)
        if tipo in ('artificial', 'hibrido'):
            capa = Image.new('RGBA', (s, s), (0, 0, 0, 0))
            dc = ImageDraw.Draw(capa)
            for k in range(0, s, 11):
                dc.line([(k, 0), (k, s)], fill=(70, 220, 105, 255), width=4)
                dc.line([(k + 5, 0), (k + 5, s)], fill=(28, 160, 70, 255), width=2)
            for _ in range(520):
                x, y = rng.uniform(0, s), rng.uniform(0, s)
                r = rng.uniform(1.6, 3.6)
                dc.ellipse([x - r, y - r, x + r, y + r], fill=(22, 22, 22, 255))
            if tipo == 'hibrido':
                m = Image.new('L', (s, s), 0)
                ImageDraw.Draw(m).polygon([(s, 0), (s, s), (0, s)], fill=255)
                base.paste(capa, (0, 0), m)
            else:
                base.alpha_composite(capa)
        im = Image.new('RGBA', (s + 12, s + 12), (0, 0, 0, 0))
        mask = Image.new('L', (s, s), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, s - 1, s - 1], radius=36, fill=255)
        sh = Image.new('RGBA', (s + 12, s + 12), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([10, 12, s + 10, s + 11], radius=36, fill=(0, 0, 0, 140))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
        im.paste(base, (0, 0), mask)
        ImageDraw.Draw(im).rounded_rectangle([0, 0, s - 1, s - 1], radius=36, outline=(255, 255, 255, 255), width=6)
        return im
    return cached(('bald', tipo, s), f)


def esc_piso(im, t):
    t0 = S['L03'] - 0.15
    cam = Cam(34, 52.5, 9.0 + 1.0 * tramo(t, t0, E['L03']))
    poner(im, zona(cam, alfa_lineas=0.6))
    velo(im, 0.62)
    pop(im, T('EL PISO', 120, AMA, 8), W / 2, 330, t, t0 + 0.05)
    for i, (tipo, pal, nom) in enumerate([('natural', 'natural', 'NATURAL'), ('artificial', 'artificial', 'ARTIFICIAL'),
                                          ('hibrido', 'híbrido', 'HÍBRIDO')]):
        tt = wtx('L03', pal, d=-0.15)
        x = 190 + i * 350
        pop(im, baldosa(tipo), x, 700, t, tt)
        pop(im, T(nom, 58, BLANCO, 5), x, 905, t, tt + 0.08)
    tcomp = wtx('L03', 'competición', d=-0.2)
    if t >= tcomp:
        d = ImageDraw.Draw(im)
        u = tramo(t, tcomp, tcomp + 0.35)
        xa, xb, yb = 190 + 350 - 140, 190 + 700 + 140, 985
        xm = xa + (xb - xa) * u
        d.line([(xa, yb - 22), (xa, yb), (xm, yb)], fill=AMA, width=6)
        if u >= 0.999:
            d.line([(xb, yb), (xb, yb - 22)], fill=AMA, width=6)
        pop(im, P('SI LA COMPETICIÓN LO PERMITE', 44, BLANCO, (0, 0, 0, 220), borde=AMA), (xa + xb) / 2, 1060, t, tcomp + 0.1)
    ts = wtx('L03', 'siempre', d=-0.15)
    if t >= ts:
        sello = cached('verde', lambda: T('SIEMPRE VERDE', 78, VERDE, 7).rotate(-8, expand=True, resample=Image.BICUBIC))
        pop(im, sello, 540, 1195, t, ts)


def cancha_resalta_bandas(dl, cam, lw):
    for x in (0, 68):
        dl.line([cam.s(x, 0), cam.s(x, 105)], fill=AMA, width=lw + 7)


def esc_medidas(im, t):
    t0 = S['L04'] - 0.15
    tb = wtx('L04', 'banda', d=-0.15)
    cam = Cam(34, 53.0, 7.0 + 0.45 * tramo(t, t0, E['L04']))
    poner(im, zona(cam, resalta=cancha_resalta_bandas if t >= tb else None))
    tl = wtx('L04', 'largo', d=-0.15)
    cota(im, cam.g(68 + 6, 0), cam.g(68 + 6, 105), '90 a 120 m', AMA, prog=tramo(t, tl, tl + 0.5), size=52)
    ta = wtx('L04', 'ancho', d=-0.15)
    cota(im, cam.g(0, 105 + 5.5), cam.g(68, 105 + 5.5), '45 a 90 m', CIAN, prog=tramo(t, ta, ta + 0.5), size=52)
    if t < tb:
        pop(im, T('LAS MEDIDAS', 110, AMA, 8), W / 2, 330, t, t0 + 0.05)
    else:
        pop(im, P('LA BANDA, SIEMPRE MÁS LARGA', 60, NEGRO, AMA), W / 2, 330, t, tb)


def barra(im, y, etq, lo, hi, ilo, ihi, vmin, vmax, prog_i, col):
    d = ImageDraw.Draw(im)
    x0, x1 = 90, W - 90

    def X(v):
        return x0 + (v - vmin) / (vmax - vmin) * (x1 - x0)
    pegar(im, T(etq, 66, BLANCO, 5), x0 + 120, y - 120 - DY)
    d.rounded_rectangle([x0, y - 22, x1, y + 22], radius=22, fill=(255, 255, 255, 40))
    d.rounded_rectangle([X(lo), y - 22, X(hi), y + 22], radius=22, fill=(240, 240, 240, 255))
    for v in (lo, hi):
        e = T(f'{v}', 46, BLANCO, 4)
        pegar(im, e, X(v), y + 66 - DY)
    pegar(im, T('GENERAL', 30, (200, 210, 205, 255), 3, font=POP_B), X(lo) + 90, y - 54 - DY)
    if prog_i > 0:
        xa, xb = X(ilo), X(ilo) + (X(ihi) - X(ilo)) * prog_i
        d.rounded_rectangle([xa, y - 30, max(xa + 44, xb), y + 30], radius=30, fill=col, outline=(17, 17, 17, 255), width=4)
        if prog_i > 0.95:
            for v in (ilo, ihi):
                pegar(im, P(f'{v}', 44, NEGRO, col, padx=14, pady=6), X(v), y - 78 - DY)


def esc_internacional(im, t):
    t0 = S['L05'] - 0.15
    cam = Cam(34, 52.5, 7.4)
    poner(im, zona(cam, alfa_lineas=0.7))
    velo(im, 0.72)
    ti = wtx('L05', 'internacionales', d=-0.2)
    pop(im, P('PARTIDOS INTERNACIONALES', 62, NEGRO, AMA), W / 2, 330, t, ti)
    barra(im, 690, 'LARGO (m)', 90, 120, 100, 110, 85, 125, tramo(t, wtx('L05', '100', d=-0.15), wtx('L05', '110', d=0.2)), AMA)
    barra(im, 1010, 'ANCHO (m)', 45, 90, 64, 75, 40, 95, tramo(t, wtx('L05', '64', d=-0.15), wtx('L05', '75', d=0.2)), CIAN)


def macro_linea(im, t, t0):
    """Primer plano de la línea con una regla: 12 cm como máximo."""
    k = 15.0 + 2.0 * tramo(t, t0, t0 + 2.5)      # píxeles por centímetro
    z = Image.new('RGBA', (ZW, ZH), hexc('#3FA34C'))
    rng = random.Random(5)
    d = ImageDraw.Draw(z)
    for _ in range(2600):
        x, y = rng.uniform(0, ZW), rng.uniform(0, ZH)
        L = rng.uniform(10, 30)
        a = rng.uniform(-0.5, 0.5)
        c = rng.choice([(40, 120, 50, 255), (70, 160, 70, 255), (100, 185, 85, 255), (30, 100, 40, 255)])
        d.line([(x, y), (x + math.sin(a) * L, y - math.cos(a) * L)], fill=c, width=3)
    cx = ZW / 2
    d.rectangle([cx - 6 * k, 0, cx + 6 * k, ZH], fill=(248, 248, 244, 255))
    for _ in range(500):
        x, y = rng.uniform(cx - 6 * k, cx + 6 * k), rng.uniform(0, ZH)
        d.line([(x, y), (x + rng.uniform(-3, 3), y - rng.uniform(6, 16))], fill=(222, 236, 222, 255), width=2)
    # regla
    ry = ZH * 0.42
    x0 = cx - 6 * k
    d.rounded_rectangle([x0 - 20, ry - 70, x0 + 14 * k + 20, ry + 34], radius=10, fill=(255, 214, 64, 255), outline=(17, 17, 17, 255), width=4)
    f = F(POP_B, 26)
    for c in range(0, 15):
        x = x0 + c * k
        h = 40 if c % 5 == 0 else 24
        d.line([(x, ry - 70), (x, ry - 70 + h)], fill=(17, 17, 17, 255), width=3)
        if c % 2 == 0:
            d.text((x, ry - 2), str(c), font=f, fill=(17, 17, 17, 255), anchor='mm')
    poner(im, z)
    d = ImageDraw.Draw(im)
    # cota de 12 cm sobre la línea
    a, b = (cx - 6 * k, ZY + ZH * 0.62), (cx + 6 * k, ZY + ZH * 0.62)
    cota(im, a, b, '12 cm MÁX.', ROJO, prog=tramo(t, t0 + 0.4, t0 + 0.9), size=56, fg=BLANCO)


def resalta_area(dl, cam, lw, alfa=70):
    a, b = cam.s(34 - 20.16, 0), cam.s(34 + 20.16, 16.5)
    dl.rectangle([a[0] - lw / 2, a[1], b[0] + lw / 2, b[1] + lw / 2], fill=(255, 212, 0, alfa))
    dl.line([cam.s(34 - 20.16, 0), cam.s(34 - 20.16, 16.5), cam.s(34 + 20.16, 16.5), cam.s(34 + 20.16, 0)], fill=AMA, width=lw + 4, joint='curve')


def esc_lineas(im, t):
    t0 = S['L06'] - 0.15
    tson = wtx('L06', 'son', d=-0.2)
    tfal = wtx('L06', 'una', d=-0.2)
    if t < tson:
        macro_linea(im, t, t0)
        pop(im, T('LAS LÍNEAS', 110, AMA, 8), W / 2, 330, t, t0 + 0.05)
        return
    if t < tfal:
        cam = Cam(36.5, 13.5, 21.0 + 2.0 * tramo(t, tson, tfal))
    else:
        cam = Cam(38.6, 12.8, 23.0 + 3.0 * tramo(t, tfal, E['L06']))
    poner(im, zona(cam, resalta=resalta_area))
    if t < tfal:
        pop(im, P('LA LÍNEA ES PARTE DEL ÁREA', 60, NEGRO, AMA), W / 2, 330, t, tson)
        return
    # falta sobre la línea: el amarillo ataca hacia arriba, el azul defiende el arco de arriba
    tc = wtx('L06', 'línea', n=1, d=0.0)
    u = tramo(t, tfal, tc)
    p9 = lerp((40.0, 27.5), (39.2, 17.6), u)
    p4 = lerp((47.5, 18.6), (40.9, 16.2), tramo(t, tfal + 0.2, tc))
    pb = (p9[0] - 0.2, p9[1] - 1.5)
    if t >= tc:
        p9 = (39.2, 17.6 - 0.3 * tramo(t, tc, tc + 0.3))
    pz_ = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ficha(im, cam, p4[0], p4[1], AZUL, 4, '#FFFFFF', '#FFFFFF', r_px=36)
    ficha(im, cam, p9[0], p9[1], AMAR, 9, '#2A2200', '#2A2200', halo='#FFFFFF', r_px=36)
    bal(im, cam, pb[0], pb[1], r_px=17)
    if t >= tc:
        x, y = cam.g(39.6, 16.5)
        k = back((t - tc) / 0.3)
        d = ImageDraw.Draw(im)
        r = 46 * k
        d.ellipse([x - r, y - r, x + r, y + r], outline=ROJO, width=7)
        for i in range(8):
            a = i * math.pi / 4
            d.line([(x + math.cos(a) * r * 1.15, y + math.sin(a) * r * 1.15), (x + math.cos(a) * r * 1.6, y + math.sin(a) * r * 1.6)], fill=BLANCO, width=6)
        pop(im, P('FALTA SOBRE LA LÍNEA', 50, BLANCO, ROJO), W / 2, 330, t, tc)
    tp = wtx('L06', 'penal', d=-0.15)
    pop(im, T('¡PENAL!', 170, BLANCO, 10), W / 2, 1180, t, tp)
    pop(im, P('Reglas 1 y 12 · IFAB 2026/27', 34, BLANCO, (0, 0, 0, 210), font=POP_B, borde=AMA), W / 2, 1305, t, tp + 0.2)


def esc_circulo(im, t):
    t0 = S['L07'] - 0.15
    cam = Cam(34, 52.5, 27.0 + 4.0 * tramo(t, t0, E['L07']))

    def res(dl, cam_, lw):
        cx, cy = cam_.s(34, 52.5)
        R = 9.15 * cam_.ppm
        dl.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 212, 0, 40), outline=AMA, width=lw + 5)
    poner(im, zona(cam, resalta=res))
    pop(im, T('CÍRCULO CENTRAL', 104, AMA, 8), W / 2, 330, t, t0 + 0.05)
    tr = wtx('L07', '9,15', d=-0.2)
    cota(im, cam.g(34, 52.5), cam.g(34 + 9.15, 52.5), '9,15 m', AMA, prog=tramo(t, tr, tr + 0.5), off=(0, -58), size=56)
    ty = wtx('L07', 'yardas', d=-0.25)
    pop(im, P('= 10 YARDAS', 80, NEGRO, AMA), W / 2, 1150, t, ty)
    pop(im, P('las reglas nacieron en Inglaterra', 42, BLANCO, (0, 0, 0, 215), font=POP_B, borde=AMA), W / 2, 1270, t,
        wtx('L07', 'reglas', d=-0.15))


def esc_areas(im, t):
    t0 = S['L08'] - 0.15
    tg = wtx('L08', 'grande', d=-0.25)
    tc = wtx('L08', 'chica', d=-0.25)
    tp = wtx('L08', 'penal', d=-0.25)
    cam = Cam(34, 10.5, 18.5 + 1.0 * tramo(t, t0, E['L08']))

    def res(dl, cam_, lw):
        if t >= tg:
            resalta_area(dl, cam_, lw, 45)
        if t >= tc:
            a, b = cam_.s(34 - 9.16, 0), cam_.s(34 + 9.16, 5.5)
            dl.rectangle([a[0], a[1], b[0], b[1]], fill=(90, 220, 255, 70))
            dl.line([cam_.s(34 - 9.16, 0), cam_.s(34 - 9.16, 5.5), cam_.s(34 + 9.16, 5.5), cam_.s(34 + 9.16, 0)], fill=CIAN, width=lw + 4, joint='curve')
    poner(im, zona(cam, resalta=res))
    pop(im, T('LAS ÁREAS', 110, AMA, 8), W / 2, 330, t, t0 + 0.05)
    cota(im, cam.g(37.66, -1.6), cam.g(54.16, -1.6), '16,5 m', AMA, prog=tramo(t, tg, tg + 0.45), off=(0, -52), size=46)
    cota(im, cam.g(56.6, 0), cam.g(56.6, 16.5), '16,5 m', AMA, prog=tramo(t, tg + 0.3, tg + 0.75), off=(-6, 0), size=46)
    cota(im, cam.g(45.2, 0), cam.g(45.2, 5.5), '5,5 m', CIAN, prog=tramo(t, tc, tc + 0.4), off=(70, 0), size=42)
    if t >= tp:
        cota(im, cam.g(32.2, 0), cam.g(32.2, 11), '11 m', BLANCO, prog=tramo(t, tp, tp + 0.4), off=(-80, 0), size=46)
        x, y = cam.g(34, 11)
        r = 14 + 6 * math.sin((t - tp) * 9)
        ImageDraw.Draw(im).ellipse([x - r, y - r, x + r, y + r], outline=ROJO, width=5)
        pop(im, P('PUNTO PENAL', 46, BLANCO, ROJO), W / 2, 1270, t, tp + 0.1)


def esc_medialuna(im, t):
    t0 = S['L09'] - 0.15
    cam = Cam(34, 16.5, 23.0 + 2.0 * tramo(t, t0, E['L09']))
    ang = math.degrees(math.acos(5.5 / 9.15))

    def res(dl, cam_, lw):
        px, py = cam_.s(34, 11)
        R = 9.15 * cam_.ppm
        dl.arc([px - R, py - R, px + R, py + R], start=90 - ang, end=90 + ang, fill=AMA, width=lw + 7)
    poner(im, zona(cam, resalta=res))
    pop(im, T('LA MEDIALUNA', 110, AMA, 8), W / 2, 330, t, t0 + 0.05)
    tr = wtx('L09', '9,15', d=-0.2)
    a = math.radians(62)
    cota(im, cam.g(34, 11), cam.g(34 + 9.15 * math.cos(a), 11 + 9.15 * math.sin(a)), '9,15 m', AMA, prog=tramo(t, tr, tr + 0.5),
         off=(70, -30), size=52)
    tq = wtx('L09', 'sirve', d=-0.25)
    pop(im, P('¿PARA QUÉ SIRVE?', 62, BLANCO, hexc(AZUL), borde=(255, 255, 255, 200)), W / 2, 1150, t, tq)
    pop(im, P('LO VERÁS EN LA REGLA 14', 54, NEGRO, AMA), W / 2, 1270, t, wtx('L09', 'regla', d=-0.15))


def esc_arco(im, t):
    t0 = S['L10'] - 0.15
    d = ImageDraw.Draw(im)
    k = 100 + 5 * tramo(t, t0, E['L10'])         # px por metro
    base_y, cx = 1130, W / 2
    # cielo de estadio y césped
    lay = cached('arco_fondo', lambda: _arco_fondo())
    im.alpha_composite(lay, (0, ZY))
    gw, gh = 7.32 * k, 2.44 * k
    x1, x2, ytop = cx - gw / 2, cx + gw / 2, base_y - gh
    po = max(12, 0.12 * k)
    # red
    for i in range(0, int(gw) + 1, 26):
        d.line([(x1 + i, ytop), (x1 + i + 18, base_y - 6)], fill=(255, 255, 255, 70), width=2)
    for j in range(0, int(gh) + 1, 26):
        d.line([(x1, ytop + j), (x2, ytop + j)], fill=(255, 255, 255, 70), width=2)
    d.rectangle([x1 - po, ytop - po, x2 + po, ytop], fill=(255, 255, 255, 255))
    d.rectangle([x1 - po, ytop - po, x1, base_y], fill=(255, 255, 255, 255))
    d.rectangle([x2, ytop - po, x2 + po, base_y], fill=(255, 255, 255, 255))
    pop(im, T('EL ARCO', 120, AMA, 8), W / 2, 330, t, t0 + 0.05)
    ta = wtx('L10', '7,32', d=-0.2)
    cota(im, (x1, ytop - 70), (x2, ytop - 70), '7,32 m', AMA, prog=tramo(t, ta, ta + 0.5), off=(0, -50), size=58)
    tb = wtx('L10', '2,44', d=-0.2)
    cota(im, (x2 + 52, ytop), (x2 + 52, base_y), '2,44 m', CIAN, prog=tramo(t, tb, tb + 0.4), off=(-10, 0), size=48)
    ty = wtx('L10', 'yardas', d=-0.3)
    pop(im, P('8 YARDAS × 8 PIES', 70, NEGRO, AMA), W / 2, 1255, t, ty)
    tg = wtx('L10', 'guárdalo', d=-0.2)
    if t >= tg:
        el = cached('toastg', lambda: con_icono(icono_guardar(54, NEGRO), pill_img('      GUÁRDALO', F(ANTON, 54), NEGRO, AMA, padx=30, pady=12)))
        pop(im, el, W / 2, 470, t, tg)


def _arco_fondo():
    im = grad_v(ZW, ZH, '#0E2A44', '#1C4F3A')
    d = ImageDraw.Draw(im)
    for i in range(6):
        x = 80 + i * 190
        d.ellipse([x - 30, 40, x + 30, 100], fill=(255, 255, 230, 50))
    g = grad_v(ZW, ZH - 750, '#3FA34C', '#2C7D3A')
    im.alpha_composite(g, (0, 750))
    d.line([(0, 750), (ZW, 750)], fill=(255, 255, 255, 235), width=8)
    return im


def bota(s=260):
    """Botín de perfil (propio, sin marca): punta a la izquierda, tapones abajo."""
    def f():
        w, h = s, int(s * 0.62)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cuerpo = [(w * 0.04, h * 0.70), (w * 0.10, h * 0.52), (w * 0.30, h * 0.44), (w * 0.52, h * 0.30), (w * 0.62, h * 0.06),
                  (w * 0.86, h * 0.04), (w * 0.95, h * 0.30), (w * 0.96, h * 0.70)]
        d.polygon([(x + 6, y + 8) for x, y in cuerpo], fill=(0, 0, 0, 110))
        d.polygon(cuerpo, fill=(28, 30, 40, 255), outline=(255, 255, 255, 255))
        d.rounded_rectangle([w * 0.02, h * 0.66, w * 0.97, h * 0.80], radius=8, fill=(255, 212, 0, 255), outline=(17, 17, 17, 255), width=3)
        for x in (0.12, 0.30, 0.55, 0.80, 0.90):
            d.polygon([(w * x - 10, h * 0.80), (w * x + 10, h * 0.80), (w * x + 6, h * 0.95), (w * x - 6, h * 0.95)], fill=(230, 230, 235, 255))
        d.line([(w * 0.56, h * 0.20), (w * 0.84, h * 0.20)], fill=(255, 255, 255, 220), width=4)
        d.line([(w * 0.52, h * 0.32), (w * 0.86, h * 0.32)], fill=(255, 255, 255, 220), width=4)
        return im
    return cached(('bota', s), f)


def esc_marcas(im, t):
    t0 = S['L11'] - 0.15
    cam = Cam(34, 6.0, 40.0 + 3.0 * tramo(t, t0, E['L11']))
    tm = wtx('L11', 'marcas', d=-0.2)
    tb = wtx('L11', 'botín', d=0.3)
    u = tramo(t, tm, tb)
    y_fin = 1.0 + 6.0 * u

    def res(dl, cam_, lw):
        if u > 0:
            pts = [cam_.s(34 + 0.12 * math.sin(k * 1.7), 1.0 + (y_fin - 1.0) * k / 20) for k in range(21)]
            dl.line(pts, fill=(120, 84, 50, 255), width=int(0.34 * cam_.ppm))
            dl.line(pts, fill=(214, 186, 140, 255), width=int(0.14 * cam_.ppm))
    poner(im, zona(cam, resalta=res))
    pop(im, T('LO PROMETIDO', 110, AMA, 8), W / 2, 330, t, t0 + 0.05)
    if tm <= t:
        x, y = cam.g(34.0, y_fin)
        pegar(im, bota(260), x + 70, y - 52 - DY)
        pop(im, P('MARCAS NO AUTORIZADAS', 48, BLANCO, (0, 0, 0, 215), borde=AMA), W / 2, 470, t, tm)
    ta = wtx('L11', 'amarilla', d=-0.2)
    if t >= ta:
        pop(im, tarjeta((255, 212, 0, 255), 300), W / 2 + 200, 980, t, ta)
        pop(im, P('AMARILLA · conducta antideportiva', 44, NEGRO, AMA, font=POP_B), W / 2, 1270, t, ta + 0.15)


def monitor(s=170):
    def f():
        im = Image.new('RGBA', (s, int(s * 1.25)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([s * 0.46, s * 0.55, s * 0.54, s * 1.2], fill=(200, 200, 205, 255))
        d.rectangle([s * 0.3, s * 1.15, s * 0.7, s * 1.23], fill=(200, 200, 205, 255))
        d.rounded_rectangle([0, 0, s - 1, s * 0.62], radius=10, fill=(20, 24, 30, 255), outline=(255, 255, 255, 255), width=5)
        d.rectangle([s * 0.08, s * 0.08, s * 0.92, s * 0.54], fill=(60, 150, 90, 255))
        d.ellipse([s * 0.45, s * 0.24, s * 0.55, s * 0.34], fill=(255, 255, 255, 255))
        return im
    return cached(('monitor', s), f)


def sala(w=520, h=270):
    def f():
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=(18, 22, 36, 240), outline=(255, 255, 255, 220), width=5)
        for i in range(3):
            x = 40 + i * 155
            d.rounded_rectangle([x, 40, x + 130, 125], radius=8, fill=(40, 120, 200, 255), outline=(255, 255, 255, 200), width=3)
            d.rectangle([x + 10, 50, x + 120, 115], fill=(60, 150, 90, 255))
        d.text((w / 2, 200), 'SALA DEL VAR', font=F(ANTON, 58), fill=BLANCO, anchor='mm')
        return im
    return cached(('sala', w, h), f)


def esc_var(im, t):
    t0 = S['L12'] - 0.15
    cam = Cam(72.0, 52.5, 30.0)          # banda derecha (x = 68 m) en x = 420 px; a su derecha, AFUERA
    poner(im, zona(cam))
    d = ImageDraw.Draw(im)
    rx1, ry1, rx2, ry2 = 520, ZY + 120, 1010, ZY + 430
    _trazo(d, [(rx1, ry1), (rx2, ry1), (rx2, ry2), (rx1, ry2), (rx1, ry1)], (255, 255, 255, 230), 6, True)
    pegar(im, monitor(150), (rx1 + rx2) / 2 + 90, (ry1 + ry2) / 2 + 10 - DY)
    pegar(im, P('ZONA DEL MONITOR', 40, NEGRO, BLANCO, font=POP_B), (rx1 + rx2) / 2, ry1 - 34 - DY)
    pop(im, T('EL VAR', 120, AMA, 8), W / 2, 330, t, t0 + 0.05)
    ts = wtx('L12', 'sala', d=-0.3)
    sx, sy = 780, ZY + 700
    if t >= ts:
        pop(im, sala(), sx, sy, t, ts)
    # el jugador amarillo sale de la cancha (izquierda) y entra a la zona; luego a la sala
    te = wtx('L12', 'entra', d=-0.1)
    ta = wtx('L12', 'amarilla', d=-0.2)
    tr = wtx('L12', 'roja', d=-0.2)
    p = lerp((240, ZY + 290), (680, ZY + 290), tramo(t, te, ta))
    if t >= ts:
        p = lerp((680, ZY + 290), (sx - 200, sy + 2), tramo(t, ts + 0.1, tr))
    d = ImageDraw.Draw(im)
    r = 34
    d.ellipse([p[0] - r + 6, p[1] - r + 10, p[0] + r + 6, p[1] + r + 10], fill=(0, 0, 0, 120))
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=hexc(AMAR), outline=(42, 34, 0, 255), width=6)
    d.text((p[0], p[1] + 1), '10', font=F(ANTON, 38), fill=(42, 34, 0, 255), anchor='mm')
    if ta <= t < ts:
        pop(im, tarjeta((255, 212, 0, 255), 230), 220, ZY + 600, t, ta)
        pop(im, P('AMARILLA', 56, NEGRO, AMA), 220, 1275, t, ta + 0.1)
    if t >= tr:
        pop(im, tarjeta((230, 40, 50, 255), 240, 10), 220, ZY + 600, t, tr)
        pop(im, P('ROJA', 64, BLANCO, ROJO), 220, 1275, t, tr + 0.1)


def barrio():
    def f():
        z = Image.new('RGBA', (ZW, ZH), hexc('#9C6B3F'))
        rng = random.Random(11)
        d = ImageDraw.Draw(z)
        for _ in range(2400):
            x, y = rng.uniform(0, ZW), rng.uniform(0, ZH)
            r = rng.uniform(1, 5)
            c = rng.choice([(176, 128, 82, 255), (130, 88, 52, 255), (190, 150, 105, 255), (115, 80, 50, 255)])
            d.ellipse([x - r, y - r, x + r, y + r], fill=c)
        for _ in range(14):
            x, y = rng.uniform(60, ZW - 60), rng.uniform(60, ZH - 60)
            d.ellipse([x - 9, y - 6, x + 9, y + 6], fill=(150, 150, 150, 255))
        col = (245, 240, 225, 170)
        d.line([(120, 90), (960, 104), (952, 860), (126, 850), (120, 90)], fill=col, width=6)
        d.line([(123, 470), (956, 482)], fill=col, width=6)
        d.ellipse([440, 380, 640, 570], outline=col, width=6)
        for y in (98, 855):
            d.rectangle([470, y - 16, 610, y + 16], outline=(255, 255, 255, 255), width=7)
        return z
    return cached('barrio', f)


def esc_barrio(im, t):
    t0 = S['L13'] - 0.15
    z = barrio()
    k = 1.0 + 0.06 * tramo(t, t0, E['L13'])
    zz = z.resize((int(ZW * k), int(ZH * k)), Image.BILINEAR).crop((int(ZW * (k - 1) / 2), int(ZH * (k - 1) / 2),
                                                                    int(ZW * (k - 1) / 2) + ZW, int(ZH * (k - 1) / 2) + ZH))
    im.alpha_composite(zz, (0, ZY))
    velo(im, 0.35)
    pop(im, T('¿TU CANCHA DEL BARRIO', 92, BLANCO, 8), W / 2, 560, t, t0 + 0.05)
    pop(im, T('PASARÍA LA REGLA 1?', 104, AMA, 8), W / 2, 690, t, t0 + 0.25)
    tm = wtx('L13', 'mándaselo', d=-0.2)
    if t >= tm:
        el = cached('mandalo', lambda: _mandalo())
        pop(im, el, W / 2, 1000, t, tm)


def _mandalo():
    a = 'Mándaselo al pata que dice'
    b = 'que la cancha es chica'
    f = F(POP_B, 46)
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    w = int(max(d0.textlength(a, font=f), d0.textlength(b, font=f))) + 170
    im = Image.new('RGBA', (w, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 159], radius=30, fill=AMA)
    im.alpha_composite(icono_avion(70, NEGRO), (36, 45))
    d.text((w / 2 + 50, 50), a, font=f, fill=NEGRO, anchor='mm')
    d.text((w / 2 + 50, 110), b, font=f, fill=NEGRO, anchor='mm')
    return im


def esc_sigue(im, t):
    t0 = S['L14'] - 0.15
    cam = Cam(34, 52.5, 7.4)
    poner(im, zona(cam, alfa_lineas=0.6))
    velo(im, 0.66)
    ts = wtx('L14', 'síguenos', d=-0.2)
    b = cached('btn', btn_seguir)
    pop(im, b, W / 2, 560, t, ts)
    if t > ts + 0.4:
        pegar(im, b, W / 2, 560, k=1 + 0.035 * math.sin((t - ts) * 7))
    tj = wtx('L14', 'jueves', d=-0.2)
    pop(im, P('JUEVES 31 DE DICIEMBRE DE 2026', 46, BLANCO, hexc(AZUL), font=POP_B, borde=(255, 255, 255, 200)), W / 2, 790, t, tj)
    pop(im, T('REGLA 2 DE 17', 120, AMA, 8), W / 2, 950, t, wtx('L14', 'regla', d=-0.15))
    pop(im, T('EL BALÓN', 120, BLANCO, 8), W / 2, 1090, t, wtx('L14', 'balón', d=-0.2))
    pop(im, P('quizá no te volvamos a aparecer', 40, BLANCO, (0, 0, 0, 210), font=POP_B, borde=AMA), W / 2, 1255, t,
        wtx('L14', 'quizá', d=-0.15))


def esc_placa(im, t):
    t0 = S['L15'] - 0.3
    cam = Cam(34, 52.5, 7.2 + 0.4 * tramo(t, t0, TOTAL))
    poner(im, zona(cam, alfa_lineas=0.7))
    velo(im, 0.7)
    pop(im, T('LA PIZARRA', 150, AMA, 9), W / 2, 640, t, t0 + 0.05)
    pop(im, T('DEL HINCHA', 150, AMA, 9), W / 2, 800, t, t0 + 0.18)
    tb = t0 + 0.35
    b = cached('btn', btn_seguir)
    if t >= tb:
        pop(im, b, W / 2, 990, t, tb)
        if t > tb + 0.4:
            pegar(im, b, W / 2, 990, k=1 + 0.04 * math.sin((t - tb) * 7))
    for i, (ic, tx) in enumerate([('g', 'Guárdalo'), ('e', 'Envíalo'), ('s', 'Síguenos')]):
        el = cached(('ic', ic), lambda ic=ic, tx=tx: icono_txt(ic, tx))
        pop(im, el, 240 + i * 300, 1190, t, tb + 0.2 + i * 0.12)


ESC = [
    (0.0, esc_gancho),
    (S['L02'] - 0.15, esc_titulo),
    (S['L03'] - 0.15, esc_piso),
    (S['L04'] - 0.15, esc_medidas),
    (S['L05'] - 0.15, esc_internacional),
    (S['L06'] - 0.15, esc_lineas),
    (S['L07'] - 0.15, esc_circulo),
    (S['L08'] - 0.15, esc_areas),
    (S['L09'] - 0.15, esc_medialuna),
    (S['L10'] - 0.15, esc_arco),
    (S['L11'] - 0.15, esc_marcas),
    (S['L12'] - 0.15, esc_var),
    (S['L13'] - 0.15, esc_barrio),
    (S['L14'] - 0.15, esc_sigue),
    (S['L15'] - 0.3, esc_placa),
]


def marco_zona(im):
    d = ImageDraw.Draw(im)
    d.rectangle([0, ZY - 4, W, ZY], fill=hexc(AMAR))
    d.rectangle([0, ZY + ZH, W, ZY + ZH + 4], fill=hexc(AMAR))


def cuadro(t):
    im = fondo15().copy()
    if t < 0.4:
        esc_portada(im, t)
        marco_zona(im)
        cabecera(im, t)
        return im
    idx = max(i for i, (t0, _) in enumerate(ESC) if t >= t0)
    t0, fn = ESC[idx]
    fn(im, t)
    marco_zona(im)
    cabecera(im, t)
    dt = t - t0
    if idx >= 1 and dt < 0.3:
        u = dt / 0.3
        x = int(W * (1 - eo(u)) * 1.2) - 100
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon([(x, 0), (x + 160, 0), (x + 60, H), (x - 100, H)], fill=hexc(AZUL if idx % 2 else AMAR, int(200 * (1 - u))))
        im.alpha_composite(lay)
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

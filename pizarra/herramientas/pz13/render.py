# -*- coding: utf-8 -*-
"""Jugada 03 en video: «La pared (1-2)» — pizarra 2D animada. 1080x1920, 30 fps, 90 s.
Coral ataca hacia ARRIBA (arco de arriba); gris defiende ese arco. Quien recupera (gris) sale hacia ABAJO."""
import sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/sim3d/pz13')
sys.path.insert(0, '/home/claude/sim3d/pz2d')
from base12 import *  # noqa
from base12 import _cache
import pz2d
from pz2d import Cancha, jugador, balon, bezier, flecha, _trazo

CARP = '/home/claude/sim3d/pz13'
COR, GRI = '#FF6F59', '#4A4F5A'
CEL = (120, 200, 255, 235)
ROJO = (235, 60, 60, 255)

# ---------------------------------------------------------------- cancha
PW, PH, PY = 1080, 800, 400       # lienzo de la pizarra y su posición
PPM = 17.0
X0 = 47 - 5 * PPM
Y0 = 40


def wtx(lid, pref, n=0, d=0.0):
    try:
        return wt(lid, pref, n) + d
    except KeyError:
        return S[lid] + d


def cancha_base():
    def f():
        c = Cancha(X0, Y0, PPM, largo=44.0)
        im = Image.new('RGBA', (PW, PH), hexc('#2E8B3E'))
        c.dibujar(im, 'dia')
        return im
    return cached('cancha', f)


C = Cancha(X0, Y0, PPM, largo=44.0)


def lerp(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


def tramo(t, t0, t1):
    return eo(clamp((t - t0) / max(1e-6, t1 - t0)))


def bez(p0, p1, p2, u):
    return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
            (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])


P8, G6, P9 = (30.0, 38.0), (30.5, 33.2), (40.0, 30.5)
G4, G3, G2, GK = (39.0, 23.0), (22.0, 22.0), (50.0, 22.0), (34.0, 2.6)
P10, P7 = (17.0, 35.0), (55.0, 33.0)
ESP = (35.0, 21.5)          # espacio a la espalda de la marca
RUN_C = (33.6, 29.5)        # control de la curva del arranque


def pared(u):
    """Jugada correcta, u de 0 a 1: pase (0–0.25), arranque (0.15–0.6), devolución (0.55–0.8), conducción (0.8–1)."""
    st = base_pos()
    up = tramo(u, 0.0, 0.25)
    ur = tramo(u, 0.15, 0.7)
    ud = tramo(u, 0.55, 0.78)
    uc = tramo(u, 0.8, 1.0)
    p8 = bez(P8, RUN_C, ESP, ur)
    if uc > 0:
        p8 = lerp(ESP, (34.2, 12.5), uc)
    st['8'] = p8
    st['6'] = lerp(G6, (31.6, 31.8), tramo(u, 0.2, 0.6))     # gira hacia el balón, se queda
    if up < 1:
        st['b'] = lerp((P8[0] + 0.9, P8[1] - 0.9), (P9[0] - 0.8, P9[1] + 0.4), up)
    elif ud <= 0:
        st['b'] = (P9[0] - 0.8, P9[1] + 0.4)
    elif ud < 1:
        st['b'] = lerp((P9[0] - 0.8, P9[1] + 0.4), (ESP[0] + 0.3, ESP[1] - 1.2), ud)
    else:
        st['b'] = (p8[0] + 0.6, p8[1] - 1.1)
    st['4'] = lerp(G4, (37.5, 20.5), tramo(u, 0.6, 1.0))
    st['1'] = lerp(GK, (34.0, 4.6), tramo(u, 0.75, 1.0))
    return st


def base_pos():
    return {'8': P8, '6': G6, '9': P9, '4': G4, '3': G3, '2': G2, '1': GK, '10': P10, '7': P7,
            'b': (P8[0] + 0.9, P8[1] - 0.9)}


def dibujar_jugadores(im, st, halo8=False, alpha_otros=255):
    R = 2.1
    for k, col, bord, nc in [('1', '#C9CED6', '#222222', '#222222'), ('3', GRI, '#FFFFFF', '#FFFFFF'), ('2', GRI, '#FFFFFF', '#FFFFFF'),
                             ('4', GRI, '#FFFFFF', '#FFFFFF'), ('10', COR, '#2A0E08', '#2A0E08'), ('7', COR, '#2A0E08', '#2A0E08'),
                             ('9', COR, '#2A0E08', '#2A0E08'), ('6', GRI, '#FFFFFF', '#FFFFFF'), ('8', COR, '#2A0E08', '#2A0E08')]:
        x, y = st[k]
        jugador(im, C, x, y, col, bord, int(k), num_col=nc, r_m=R, halo='#FFD400' if (k == '8' and halo8) else None)
    balon(im, C, st['b'][0], st['b'][1], escala=1.4)


def lienzo(t, st, extras=None, halo8=False):
    im = cancha_base().copy()
    if extras:
        extras(im)
    dibujar_jugadores(im, st, halo8)
    return im


def con_camara(lz, z=1.0, foco=(34, 28)):
    if abs(z - 1) < 0.005:
        return lz
    fx, fy = C.p(*foco)
    w, h = PW / z, PH / z
    x0 = clamp(fx - w / 2, 0, PW - w)
    y0 = clamp(fy - h / 2, 0, PH - h)
    return lz.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((PW, PH), Image.BILINEAR)


def poner_pizarra(im, lz, alpha=1.0):
    m = cached('mask', lambda: _mask())
    if alpha < 0.99:
        lz = lz.copy()
        lz.putalpha(m.point(lambda v: int(v * alpha)))
        im.alpha_composite(lz, (0, PY))
    else:
        im.paste(lz, (0, PY), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, PY, PW - 30, PY + PH], radius=30, outline=hexc(COR), width=4)


def _mask():
    m = Image.new('L', (PW, PH), 0)
    ImageDraw.Draw(m).rounded_rectangle([30, 0, PW - 30, PH], radius=30, fill=255)
    return m


def chip_paso(im, t, t0, txt, col=AMA, fg=(17, 17, 17, 255)):
    el = cached(('chip', txt), lambda: pill_img(txt, F(ANTON, 50), fg, col, padx=30, pady=12))
    pop(im, el, W / 2, 330, t, t0)


def xroja(im, cx, cy, t, t0, s=150):
    if t < t0:
        return
    k = back((t - t0) / 0.3)
    d = ImageDraw.Draw(im)
    r = s / 2 * k
    d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=ROJO, width=22)
    d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=ROJO, width=22)


def etq_campo(im, txt, m, t, t0, col=AMA, fg=(17, 17, 17, 255), dx=0, dy=-70, z=1.0, foco=(34, 28)):
    if t < t0:
        return
    x, y = pos_pantalla(m, z, foco)
    el = cached(('etq', txt, col), lambda: pill_img(txt, F(POP_B, 32), fg, col, padx=18, pady=8))
    pop(im, el, x + dx, y + dy - DY, t, t0)


def pos_pantalla(m, z=1.0, foco=(34, 28)):
    x, y = C.p(*m)
    if abs(z - 1) >= 0.005:
        fx, fy = C.p(*foco)
        w, h = PW / z, PH / z
        x0 = clamp(fx - w / 2, 0, PW - w)
        y0 = clamp(fy - h / 2, 0, PH - h)
        x, y = (x - x0) * z, (y - y0) * z
    return x, y + PY


def flecha_m(im, pts_m, col, ancho, prog=1.0, disc=False):
    pts = [C.p(*p) for p in pts_m]
    if len(pts) == 3:
        pts = bezier(*pts)
    flecha(im, pts, col, ancho, discontinua=disc, prog=prog, sombra=False)


# ---------------------------------------------------------------- cabecera y textos
def cabecera13(im, t):
    marca = cached('marca', lambda: texto_img('LA PIZARRA DEL HINCHA', F(ANTON, 44), AMA, stroke=3))
    im.alpha_composite(marca, (40, 50))
    chip = cached('chip13', lambda: pill_img('JUGADA 03 · LA PARED', F(POP_B, 28), BLANCO, (0, 0, 0, 90), padx=22, pady=10,
                                            borde=(255, 255, 255, 140)))
    im.alpha_composite(chip, (W - 40 - chip.width, 52))


def _guarda():
    p = pill_img('      GUARDA ESTE VIDEO', F(ANTON, 58), (17, 17, 17, 255), AMA, padx=34, pady=14)
    p.alpha_composite(icono_guardar(58, (17, 17, 17, 255)), (30, (p.height - 58) // 2))
    return p


def fondo13():
    def f():
        im = grad_v(W, H, '#0E1B2A', '#1A2D24')
        return im
    return cached('f13', f)


# ---------------------------------------------------------------- escenas
def esc_portada(im, t):
    lz = con_camara(lienzo(t, base_pos(), lambda x: flecha_m(x, [P8, RUN_C, ESP], AMA, 9), True), 1.1, (34, 30))
    poner_pizarra(im, lz)
    pegar(im, cached('g', _guarda), W / 2, 210)
    pegar(im, titulo13('LA PARED', 140, AMA), W / 2, 350)
    pegar(im, titulo13('2 TOQUES Y LO PASASTE', 80, BLANCO), W / 2, 1262)


def titulo13(txt, size, col, stroke=7):
    return cached(('t13', txt, size), lambda: texto_img(txt, F(ANTON, size), hexc(col) if isinstance(col, str) else col, stroke=stroke))


def esc_gancho(im, t):
    u = clamp((t - 0.8) / 4.6)
    z = 1.2 + 0.35 * eo(clamp((t - 0.4) / 6))
    lz = con_camara(lienzo(t, pared(u), lambda x: flecha_m(x, [P8, RUN_C, ESP], AMA, 9, prog=tramo(u, 0.15, 0.7)), True), z, lerp((34, 31), (34, 17), tramo(u, 0.55, 1.0)))
    poner_pizarra(im, lz)
    if t < S['L02'] - 0.2:
        a = 1.0 if t < S['L02'] - 0.5 else clamp((S['L02'] - 0.2 - t) / 0.3)
        pegar(im, cached('g', _guarda), W / 2, 210, k=1 + 0.03 * math.sin(t * 6), alpha=a)
    pop(im, titulo13('2 TOQUES', 130, AMA), W / 2, 1262, t, wtx('L01', 'dos', d=-0.1))
    pop(im, titulo13('Y YA LO PASASTE', 70, BLANCO), W / 2, 330, t, wtx('L01', 'pasaste', d=-0.2))


def esc_titulo(im, t):
    t0 = S['L02'] - 0.15
    lz = lienzo(t, base_pos())
    poner_pizarra(im, lz, 0.35)
    pop(im, titulo13('JUGADA 03', 110, BLANCO), W / 2, 600, t, t0)
    pop(im, titulo13('LA PARED', 190, AMA, 9), W / 2, 780, t, t0 + 0.15)
    pop(im, titulo13('(EL UNO-DOS)', 80, BLANCO), W / 2, 930, t, wtx('L02', 'uno', d=-0.1))
    te = wtx('L02', 'errores', d=-0.2)
    pop(im, cached('err2', lambda: pill_img('+ LOS 2 ERRORES QUE LA ARRUINAN', F(ANTON, 50), BLANCO, ROJO, padx=26, pady=12)),
        W / 2, 1110, t, te)


def esc_setup(im, t):
    t0 = S['L03'] - 0.3
    z = 1.25 + 0.2 * tramo(t, t0, E['L03'])
    foco = (33, 30)
    tc = wtx('L03', 'coral', d=-0.1)

    def ex(x):
        ta = wtx('L03', 'arriba', d=-0.2)
        if t >= ta:
            flecha_m(x, [(24.5, 40.0), (24.5, 27.0)], AMA, 10, prog=tramo(t, ta, ta + 0.6))
    lz = con_camara(lienzo(t, base_pos(), ex, halo8=t >= tc), z, foco)
    poner_pizarra(im, lz)
    etq_campo(im, 'TÚ', P8, t, tc, AMA, dy=80, z=z, foco=foco)
    ta = wtx('L03', 'arriba', d=-0.1)
    pop(im, cached('ataca', lambda: pill_img('ATACAS HACIA ARRIBA ↑'.replace(' ↑', ''), F(ANTON, 50), (17, 17, 17, 255), AMA, padx=26, pady=12)),
        W / 2, 330, t, ta)
    etq_campo(im, 'TU MARCA', G6, t, wtx('L03', 'gris', d=-0.1), (230, 232, 236, 255), dx=-150, dy=-10, z=z, foco=foco)


def esc_solo(im, t):
    t0 = S['L04'] - 0.3
    st = base_pos()
    u = tramo(t, wtx('L04', 'intentas'), wtx('L04', 'espera') + 0.2)
    st['8'] = lerp(P8, (30.3, 35.0), u)
    st['b'] = lerp(st['b'], (30.6, 34.2), u)
    ur = tramo(t, wtx('L04', 'quita', d=-0.1), E['L04'] + 0.6)
    if ur > 0:  # el gris recupera y sale hacia ABAJO (hacia el arco del coral)
        st['6'] = lerp(G6, (29.0, 39.5), ur)
        st['b'] = lerp((30.6, 34.2), (29.2, 40.6), ur)
        st['8'] = lerp((30.3, 35.0), (31.5, 35.5), ur)
    z, foco = 1.7, (31, 34)
    poner_pizarra(im, con_camara(lienzo(t, st), z, foco))
    chip_paso(im, t, t0 + 0.1, 'SI VAS SOLO…', (255, 255, 255, 255))
    xroja(im, W / 2, 800, t, wtx('L04', 'quita', d=0.1))


def esc_paso1(im, t):
    t0 = S['L05'] - 0.3
    ta, tb = wtx('L05', 'pasa', d=-0.1), wtx('L05', 'pie')
    st = base_pos()
    up = tramo(t, ta, tb)
    st['b'] = lerp((P8[0] + 0.9, P8[1] - 0.9), (P9[0] - 0.8, P9[1] + 0.4), up)
    z, foco = 1.55, (35, 33)

    def ex(x):
        flecha_m(x, [(P8[0] + 0.9, P8[1] - 0.9), (P9[0] - 0.8, P9[1] + 0.4)], (255, 255, 255, 235), 7, prog=up, disc=True)
    poner_pizarra(im, con_camara(lienzo(t, st, ex, True), z, foco))
    chip_paso(im, t, t0 + 0.1, 'PASO 1 · PASE FIRME AL PIE')
    etq_campo(im, 'EL 9', P9, t, wtx('L05', 'nueve', d=-0.1), AMA, dx=90, dy=-20, z=z, foco=foco)


def esc_paso2(im, t):
    t0 = S['L06'] - 0.3
    ta = wtx('L06', 'arranca', d=-0.1)
    st = base_pos()
    st['b'] = (P9[0] - 0.8, P9[1] + 0.4)
    ur = tramo(t, ta, E['L06'] + 0.3)
    st['8'] = bez(P8, RUN_C, ESP, ur)
    st['6'] = lerp(G6, (31.6, 31.8), tramo(t, ta, ta + 1.5))
    z, foco = 1.55, (33, 29)

    def ex(x):
        flecha_m(x, [P8, RUN_C, ESP], AMA, 10, prog=ur)
    poner_pizarra(im, con_camara(lienzo(t, st, ex, True), z, foco))
    chip_paso(im, t, t0 + 0.1, 'PASO 2 · ¡ARRANCA YA!')
    etq_campo(im, 'POR SU ESPALDA', ESP, t, wtx('L06', 'espalda', d=-0.1), AMA, dx=0, dy=-70, z=z, foco=foco)


def esc_mira(im, t):
    t0 = S['L07'] - 0.3
    st = base_pos()
    st['b'] = (P9[0] - 0.8, P9[1] + 0.4)
    st['8'] = bez(P8, RUN_C, ESP, 0.82)
    st['6'] = (31.6, 31.8)
    z, foco = 1.75, (34, 29)

    def ex(x):
        a, b = C.p(31.6, 31.8), C.p(P9[0] - 0.8, P9[1] + 0.4)
        _trazo(ImageDraw.Draw(x), [a, b], (255, 255, 255, 200), 4, True)
    poner_pizarra(im, con_camara(lienzo(t, st, ex, True), z, foco))
    chip_paso(im, t, t0 + 0.1, 'ÉL MIRA EL BALÓN 👀'.replace(' 👀', ''), (230, 232, 236, 255))
    tm = wtx('L07', 'medio', d=-0.1)
    if t >= tm:
        pop(im, icono_reloj13(), 230, 1262, t, tm)
        pop(im, titulo13('0,5 S ES TUYO', 96, AMA), 640, 1262, t, tm + 0.1)


def icono_reloj13(s=120):
    def f():
        im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([8, 16, s - 8, s - 4], fill=(255, 255, 255, 255), outline=(17, 17, 17, 255), width=6)
        d.rectangle([s / 2 - 8, 0, s / 2 + 8, 16], fill=(17, 17, 17, 255))
        d.pieslice([20, 28, s - 20, s - 16], -90, 0, fill=hexc(COR))
        return im
    return cached(('reloj13', s), f)


def esc_paso3(im, t):
    t0 = S['L08'] - 0.3
    ta = wtx('L08', 'devuelve', d=-0.1)
    st = base_pos()
    st['6'] = (31.6, 31.8)
    ud = tramo(t, ta, ta + 1.2)
    st['b'] = lerp((P9[0] - 0.8, P9[1] + 0.4), (ESP[0] + 0.3, ESP[1] - 1.2), ud)
    st['8'] = bez(P8, RUN_C, ESP, 0.82 + 0.18 * ud)
    z, foco = 1.6, (35, 26)

    def ex(x):
        flecha_m(x, [(P9[0] - 0.8, P9[1] + 0.4), (ESP[0] + 0.3, ESP[1] - 1.2)], CEL, 7, prog=ud, disc=True)
        tn = wtx('L08', 'pies', d=-0.2)
        if t >= tn:
            cx, cy = C.p(*P8)
    poner_pizarra(im, con_camara(lienzo(t, st, ex, True), z, foco))
    chip_paso(im, t, t0 + 0.1, 'PASO 3 · DE PRIMERA, AL ESPACIO')
    tn = wtx('L08', 'pies', d=-0.15)
    pop(im, cached('nopies', lambda: pill_img('NO A TUS PIES', F(ANTON, 60), BLANCO, ROJO, padx=26, pady=10)), W / 2, 1262, t, tn)


def esc_solo_arquero(im, t):
    t0 = S['L09'] - 0.3
    st = pared(0.8 + 0.2 * tramo(t, t0, E['L09'] + 0.6))
    z = 1.45 + 0.2 * tramo(t, t0, E['L09'] + 0.6)
    foco = (34, 14)
    poner_pizarra(im, con_camara(lienzo(t, st, None, True), z, foco))
    pop(im, titulo13('SOLO FRENTE AL ARQUERO', 84, AMA), W / 2, 330, t, t0 + 0.1)


def esc_lenta(im, t):
    t0 = S['L09B'] - 0.3
    u = clamp((t - t0 - 0.2) / 5.8)
    st = pared(u)

    def ex(x):
        flecha_m(x, [(P8[0] + 0.9, P8[1] - 0.9), (P9[0] - 0.8, P9[1] + 0.4)], (255, 255, 255, 235), 7, prog=tramo(u, 0, 0.25), disc=True)
        flecha_m(x, [P8, RUN_C, ESP], AMA, 10, prog=tramo(u, 0.15, 0.7))
        flecha_m(x, [(P9[0] - 0.8, P9[1] + 0.4), (ESP[0] + 0.3, ESP[1] - 1.2)], CEL, 7, prog=tramo(u, 0.55, 0.78), disc=True)
    z = 1.3 + 0.1 * u
    poner_pizarra(im, con_camara(lienzo(t, st, ex, True), z, (34, 27)))
    with_tinte(im, t)
    chip_paso(im, t, t0 + 0.1, '◀◀ CÁMARA LENTA'.replace('◀◀ ', ''), (255, 255, 255, 255))
    for i, (pal, txt) in enumerate([('pase', '1 PASE'), ('arranque', '2 ARRANQUE'), ('devolución', '3 DEVOLUCIÓN')]):
        tt = wtx('L09B', pal, d=-0.1)
        el = cached(('lab', txt), lambda txt=txt: pill_img(txt, F(ANTON, 46), (17, 17, 17, 255), AMA if i != 2 else CEL, padx=20, pady=8))
        pop(im, el, 200 + i * 340, 1262, t, tt)


def with_tinte(im, t):
    lay = cached('tinte', lambda: Image.new('RGBA', (W, PH), (40, 80, 160, 40)))
    im.alpha_composite(lay, (0, PY))


def esc_error1(im, t):
    t0 = S['L10'] - 0.3
    ta = t0 + 0.4
    st = base_pos()
    up = tramo(t, ta, ta + 0.8)
    st['b'] = lerp((P8[0] + 0.9, P8[1] - 0.9), (P9[0] - 0.8, P9[1] + 0.4), up)
    # el 8 se queda quieto; su marca se mete en el espacio
    st['6'] = lerp(G6, (33.0, 29.0), tramo(t, ta + 0.8, ta + 2.2))
    z, foco = 1.55, (34, 30)

    def ex(x):
        tx = wtx('L10', 'arranque', d=-0.2)
        if t >= tx:
            flecha_m(x, [(P9[0] - 0.8, P9[1] + 0.4), (ESP[0] + 0.3, ESP[1] - 1.2)], (235, 60, 60, 200), 7, disc=True)
    poner_pizarra(im, con_camara(lienzo(t, st, ex), z, foco))
    chip_paso(im, t, t0 + 0.1, 'ERROR 1 · PASAR Y QUEDARTE', ROJO, BLANCO)
    tq = wtx('L10', 'quieto', d=-0.1)
    etq_campo(im, 'QUIETO', P8, t, tq, ROJO, BLANCO, dx=0, dy=80, z=z, foco=foco)
    xroja(im, W / 2, 800, t, wtx('L10', 'existe', d=-0.2), 130)


def esc_error2(im, t):
    t0 = S['L11'] - 0.3
    ta = t0 + 0.4
    st = base_pos()
    up = tramo(t, ta, ta + 0.8)
    st['b'] = lerp((P8[0] + 0.9, P8[1] - 0.9), (P9[0] - 0.4, P9[1] + 0.1), up)
    st['8'] = bez(P8, RUN_C, ESP, tramo(t, ta + 0.3, ta + 2.6))
    st['6'] = lerp(G6, (31.6, 31.8), tramo(t, ta, ta + 1.4))
    # el 9 la para: el 4 y el 6 le caen encima
    tp = wtx('L11', 'toque', d=-0.4)
    st['4'] = lerp(G4, (40.6, 28.6), tramo(t, ta + 0.8, tp + 0.6))
    z, foco = 1.6, (37, 29)
    poner_pizarra(im, con_camara(lienzo(t, st), z, foco))
    chip_paso(im, t, t0 + 0.1, 'ERROR 2 · UN TOQUE DE MÁS', ROJO, BLANCO)
    etq_campo(im, 'LA PARÓ', P9, t, wtx('L11', 'pare', d=-0.1), ROJO, BLANCO, dx=110, dy=0, z=z, foco=foco)
    xroja(im, W / 2, 800, t, wtx('L11', 'llegó', d=-0.3), 130)


def esc_tip(im, t):
    t0 = S['L11B'] - 0.3
    z, foco = 1.5, (33, 30)
    te = wtx('L11B', 'espacio', d=-0.2)

    def ex(x):
        if t >= te:
            cx, cy = C.p(*ESP)
            r = (2.6 + 0.3 * math.sin(t * 5)) * PPM
            lay = Image.new('RGBA', x.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 212, 0, 70), outline=(255, 212, 0, 230), width=5)
            x.alpha_composite(lay)
            _trazo(ImageDraw.Draw(x), [C.p(P8[0], P8[1] - 1.2), C.p(ESP[0], ESP[1] + 2.2)], (255, 235, 120, 220), 4, True)
    poner_pizarra(im, con_camara(lienzo(t, base_pos(), ex, True), z, foco))
    chip_paso(im, t, t0 + 0.1, 'TIP DE PROFE', CEL)
    etq_campo(im, 'AHÍ VAS', ESP, t, wtx('L11B', 'ahí', d=-0.1), AMA, dy=-80, z=z, foco=foco)


def esc_reto(im, t):
    t0 = S['L12'] - 0.3
    poner_pizarra(im, lienzo(t, base_pos()), 0.25)
    pop(im, titulo13('TU RETO', 150, AMA), W / 2, 560, t, t0 + 0.1)
    tn = wtx('L12', 'paredes', d=-0.4)
    n = int(clamp((t - tn) / 2.6) * 10)
    pop(im, titulo13('10 PAREDES SEGUIDAS', 92, BLANCO), W / 2, 720, t, tn)
    for i in range(10):
        if i < n:
            x = W / 2 - 4.5 * 92 + i * 92
            el = cached('bal_m', lambda: _bal_mini())
            pop(im, el, x, 860, t, tn + i * 0.26)
    pop(im, cached('2toques', lambda: pill_img('A 2 TOQUES', F(ANTON, 60), (17, 17, 17, 255), AMA, padx=30, pady=10)), W / 2, 1000, t,
        wtx('L12', 'toques', d=-0.2))
    pop(im, cached('cero', lambda: pill_img('¿FALLAS UNA? DE CERO', F(ANTON, 54), BLANCO, ROJO, padx=26, pady=10)), W / 2, 1130, t,
        wtx('L12', 'fallas', d=-0.2))


def _bal_mini():
    im = Image.new('RGBA', (80, 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 4, 76, 76], fill=(255, 255, 255, 255), outline=(17, 17, 17, 255), width=4)
    d.regular_polygon((40, 40, 14), 5, fill=(17, 17, 17, 255))
    return im


def esc_placa(im, t):
    t0 = S['L13'] - 0.3
    poner_pizarra(im, lienzo(t, pared(1.0)), 0.2)
    pop(im, titulo13('¿CON QUIÉN TE SALE', 92, BLANCO), W / 2, 300, t, t0 + 0.1)
    pop(im, titulo13('MEJOR LA PARED?', 110, AMA), W / 2, 420, t, t0 + 0.25)
    for i, (ic, tx) in enumerate([('g', 'Guárdalo'), ('e', 'Envíalo'), ('s', 'Síguenos')]):
        el = cached(('ic', ic), lambda ic=ic, tx=tx: icono_txt(ic, tx))
        pop(im, el, 240 + i * 300, 620, t, wtx('L13', 'mándaselo', d=-0.2) + i * 0.15)
    tm = S['L15'] - 0.4
    ts = wtx('L14', 'síguenos', d=-0.1)
    pop(im, titulo13('LA PIZARRA', 150, AMA), W / 2, 860, t, ts)
    pop(im, titulo13('DEL HINCHA', 150, AMA), W / 2, 1010, t, ts + 0.12)
    tb = ts + 0.3
    if t >= tb:
        b = cached('btn', btn_seguir)
        pop(im, b, W / 2, 1180, t, tb)
        if t > tb + 0.4:
            pegar(im, b, W / 2, 1180, k=1 + 0.04 * math.sin((t - tb) * 7))
    pop(im, cached('manana', lambda: pill_img('mañana: otra jugada en la pizarra', F(POP_B, 36), BLANCO, (0, 0, 0, 200), padx=24, pady=12,
                                              borde=AMA)), W / 2, 1290, t, wtx('L14', 'mañana', d=-0.1))


ESC = [
    (0.0, esc_gancho),
    (S['L02'] - 0.15, esc_titulo),
    (S['L03'] - 0.3, esc_setup),
    (S['L04'] - 0.3, esc_solo),
    (S['L05'] - 0.3, esc_paso1),
    (S['L06'] - 0.3, esc_paso2),
    (S['L07'] - 0.3, esc_mira),
    (S['L08'] - 0.3, esc_paso3),
    (S['L09'] - 0.3, esc_solo_arquero),
    (S['L09B'] - 0.3, esc_lenta),
    (S['L10'] - 0.3, esc_error1),
    (S['L11'] - 0.3, esc_error2),
    (S['L11B'] - 0.3, esc_tip),
    (S['L12'] - 0.3, esc_reto),
    (S['L13'] - 0.3, esc_placa),
]


def cuadro(t):
    im = fondo13().copy()
    if t < 0.4:
        esc_portada(im, t)
        cabecera13(im, t)
        return im
    idx = max(i for i, (t0, _) in enumerate(ESC) if t >= t0)
    t0, fn = ESC[idx]
    fn(im, t)
    cabecera13(im, t)
    dt = t - t0
    if idx >= 1 and dt < 0.3:
        u = dt / 0.3
        x = int(W * (1 - eo(u)) * 1.2) - 100
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon([(x, 0), (x + 160, 0), (x + 60, H), (x - 100, H)], fill=hexc(COR if idx % 2 else '#FFD400', int(200 * (1 - u))))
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

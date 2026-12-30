#!/usr/bin/env python3
"""Mapa «Temperaturas en el Perú» — Nudos de la Historia (molde RPP: mapa del Perú
con las ciudades y sus fichas de mínima y máxima).

Uso:
  python3 mapa_temp.py datos_AAAAMMDD.json "salidas/Nudos - Temperaturas AAAA-MM-DD" \
      "Hoy, miércoles 30 de diciembre de 2026" "Fuente: SENAMHI · Pronóstico meteorológico"

datos: {"Tumbes": [tmin, tmax, "cond"], ...}   cond: sol | solnube | nube | lluvia | tormenta | llovizna
Salida: <base>.jpg (1080x1350, 4:5), <base>_tiktok.jpg (1080x1440, 3:4) y <base>_layout.json.
Las ciudades que falten en los datos no se dibujan (el mapa admite de 1 a 25).
"""
import html
import json
import math
import os
import sys
import tempfile

from PIL import Image, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from ciudades import CIUDADES, COND_VALIDAS  # noqa: E402

FUENTE_B = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"

# Punto de dibujo de Lima Este: distritos del este (Ate–Huaycán), para que no se monte con Callao.
PUNTO_DIBUJO = {"Lima Este": (-11.93, -76.66), "Lima Oeste y Callao": (-12.056, -77.135)}

ESCALA = [  # (límite superior, color, texto oscuro?)
    (15, "#4a86e8", False), (20, "#3cc7a7", True), (25, "#f4c542", True),
    (30, "#f5902f", False), (33, "#ec5a2b", False), (99, "#d8282f", False),
]
ESCALA_TXT = ["<15", "15–19", "20–24", "25–29", "30–32", "33+"]
AZUL_MIN = "#2f74d8"

# mizq/mder: márgenes libres. En TikTok (3:4) el borde derecho queda bajo los botones de la app.
FORMATOS = {
    "4x5": dict(W=1080, H=1350, sufijo="", hdr=28, banda=(108, 168), destac=178, top=230, bottom=1228,
                card_h=64, gap=6, foot=1238, mizq=22, mder=22, cta=None, col_w=230, vpos=0.38),
    "3x4": dict(W=1080, H=1440, sufijo="_tiktok", hdr=36, banda=(122, 186), destac=198, top=250,
                bottom=1176, card_h=62, gap=6, foot=1188, mizq=22, mder=130, cta=None, col_w=216, vpos=0.14),
}
COL_W = 230  # ancho por defecto; cada formato usa f["col_w"]
SEP = 14                             # aire entre la ficha y la costa o la frontera


def mapa_x(f):
    return (f["mizq"] + f["col_w"] + SEP, f["W"] - f["mder"] - f["col_w"] - SEP)
BBOX = (-81.45, -18.45, -68.55, 0.05)  # lon_min, lat_min, lon_max, lat_max del Perú
LAT0 = math.radians(-9.2)


def color_max(t):
    for lim, col, osc in ESCALA:
        if t < lim:
            return col, osc
    return ESCALA[-1][1], ESCALA[-1][2]


# ----------------------------------------------------------------------------- geometría
class Proy:
    def __init__(self, top, bottom, f):
        MAPA_X = mapa_x(f)
        ancho = MAPA_X[1] - MAPA_X[0]
        alto = bottom - top
        lon_span = (BBOX[2] - BBOX[0]) * math.cos(LAT0)
        lat_span = BBOX[3] - BBOX[1]
        self.s = min(ancho / lon_span, alto / lat_span)
        self.cx = (MAPA_X[0] + MAPA_X[1]) / 2
        self.lonc = (BBOX[0] + BBOX[2]) / 2
        h = lat_span * self.s
        self.y0 = top + (alto - h) * f.get("vpos", 0.38)  # un poco hacia arriba: deja sitio a las fichas del sur

    def __call__(self, lat, lon):
        x = self.cx + (lon - self.lonc) * math.cos(LAT0) * self.s
        y = self.y0 + (BBOX[3] - lat) * self.s
        return x, y


def cargar_geo():
    return json.load(open(os.path.join(AQUI, "peru_geo.json"), encoding="utf-8"))["paises"]


def path_svg(poligonos, proy):
    partes = []
    for poly in poligonos:
        for ring in poly:
            pts = [proy(lat, lon) for lon, lat in ring]
            partes.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z")
    return "".join(partes)


def extension_peru(peru_polys, proy, y):
    """x mínima y máxima del Perú a la altura y (en píxeles)."""
    xs = []
    for poly in peru_polys:
        ring = [proy(lat, lon) for lon, lat in poly[0]]
        for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    if not xs:
        return None
    return min(xs), max(xs)


# ----------------------------------------------------------------------------- diseño de fichas
def colocar(objetivos, h, top, bottom):
    """Posiciones (centros) lo más cerca posible de los objetivos, sin montarse (PAV)."""
    n = len(objetivos)
    if n == 0:
        return []
    vals = [t - i * h for i, t in enumerate(objetivos)]
    bloques = []  # [suma, cuenta]
    for v in vals:
        bloques.append([v, 1])
        while len(bloques) > 1 and bloques[-2][0] / bloques[-2][1] > bloques[-1][0] / bloques[-1][1]:
            s, c = bloques.pop()
            bloques[-1][0] += s
            bloques[-1][1] += c
    q = []
    for s, c in bloques:
        q += [s / c] * c
    lo = top + h / 2
    hi = bottom - h / 2 - (n - 1) * h
    return [min(max(v, lo), hi) + i * h for i, v in enumerate(q)]


def dist_punto_seg(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def se_cruzan(a, b, c, d):
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    return (o1 * o2 < 0) and (o3 * o4 < 0)


class Terreno:
    """Bordes oeste/este del Perú por fila y máscara de tierra para medir solapes."""
    def __init__(self, peru_polys, proy, W, H):
        import numpy as np
        from PIL import ImageDraw
        self.oeste, self.este = {}, {}
        for y in range(0, H + 1, 2):
            ext = extension_peru(peru_polys, proy, y)
            if ext:
                self.oeste[y], self.este[y] = ext
        m = Image.new("L", (W, H), 0)
        dr = ImageDraw.Draw(m)
        for poly in peru_polys:
            dr.polygon([proy(lat, lon) for lon, lat in poly[0]], fill=1)
            for hueco in poly[1:]:
                dr.polygon([proy(lat, lon) for lon, lat in hueco], fill=0)
        a = np.asarray(m, dtype=np.int32)
        self.I = np.zeros((H + 1, W + 1), dtype=np.int64)
        self.I[1:, 1:] = a.cumsum(0).cumsum(1)
        self.W, self.H = W, H

    def tierra(self, x0, y0, x1, y1):
        x0, x1 = int(max(0, min(self.W, x0))), int(max(0, min(self.W, x1)))
        y0, y1 = int(max(0, min(self.H, y0))), int(max(0, min(self.H, y1)))
        if x1 <= x0 or y1 <= y0:
            return 0
        I = self.I
        return int(I[y1, x1] - I[y0, x1] - I[y1, x0] + I[y0, x0])

    def borde(self, y0, y1, lado):
        tabla = self.oeste if lado == 0 else self.este
        vals = [tabla[y] for y in range(int(y0) - int(y0) % 2, int(y1) + 2, 2) if y in tabla]
        if not vals:
            return None
        return min(vals) if lado == 0 else max(vals)


def disenar(puntos, lado, sesgo, f, ter):
    """{nombre: (x0_ficha, cy_ficha, ancla_x, ancla_y)}: fichas apiladas por lado y pegadas a la costa
    (izquierda) o a la frontera oriental (derecha)."""
    paso = f["card_h"] + f["gap"]
    W = f["W"]
    res = {}
    for col in (0, 1):
        nombres = [n for n in puntos if lado[n] == col]
        nombres.sort(key=lambda n: puntos[n][1] + sesgo[n])
        objetivos = [puntos[n][1] + sesgo[n] for n in nombres]
        ys = colocar(objetivos, paso, f["top"], f["bottom"] + f["gap"])
        for n, y in zip(nombres, ys):
            y0, y1 = y - f["card_h"] / 2 - 10, y + f["card_h"] / 2 + 10
            px = puntos[n][0]
            b = ter.borde(y0, y1, col)
            if col == 0:
                xr = (b - SEP) if b is not None else (px - 30)
                xr = min(xr, px - 26)
                x0 = max(f["mizq"], xr - f["col_w"])
                res[n] = (x0, y, x0 + f["col_w"], y)
            else:
                xl = (b + SEP) if b is not None else (px + 30)
                xl = max(xl, px + 26)
                x0 = min(W - f["mder"] - f["col_w"], xl)
                res[n] = (x0, y, x0, y)
    return res


def seg_rect(a, b, r):
    """¿El segmento a-b toca el rectángulo r=(x0,y0,x1,y1)?"""
    x0, y0, x1, y1 = r
    (ax, ay), (bx, by) = a, b
    t0, t1 = 0.0, 1.0
    dx, dy = bx - ax, by - ay
    for p, q in ((-dx, ax - x0), (dx, x1 - ax), (-dy, ay - y0), (dy, y1 - ay)):
        if p == 0:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                if t > t1:
                    return False
                t0 = max(t0, t)
            else:
                if t < t0:
                    return False
                t1 = min(t1, t)
    return t0 <= t1


def costo(puntos, dis, f, ter):
    ch = f["card_h"]
    rects = {n: (d[0], d[1] - ch / 2, d[0] + f["col_w"], d[1] + ch / 2) for n, d in dis.items()}
    segs = {n: ((d[2], d[3]), puntos[n]) for n, d in dis.items()}
    c = 0.0
    nombres = list(segs)
    for i, a in enumerate(nombres):
        sa = segs[a]
        dx = abs(sa[1][0] - sa[0][0])
        dy = abs(sa[1][1] - sa[0][1])
        c += 0.55 * math.hypot(dx, dy) + 0.08 * dy + 1.2 * max(0.0, dy - 1.4 * dx)
        r = rects[a]
        c += 0.6 * ter.tierra(*r)
        for b in nombres:
            if b == a:
                continue
            par_lima = {a, b} == {"Lima Este", "Lima Oeste y Callao"}
            d = 99 if par_lima else dist_punto_seg(puntos[b], *sa)
            if d < 22:
                c += (22 - d) ** 2 * 20
            px, py = puntos[b]
            if r[0] - 8 <= px <= r[2] + 8 and r[1] - 8 <= py <= r[3] + 8:
                c += 3000
            rb = rects[b]
            if seg_rect(sa[0], sa[1], (rb[0] - 3, rb[1] - 3, rb[2] + 3, rb[3] + 3)):
                c += 8000  # una línea que pasa bajo otra ficha queda oculta: tan grave como un cruce
        for b in nombres[i + 1:]:
            if se_cruzan(*sa, *segs[b]):
                c += 8000
            mismo_lado = (dis[a][0] < f["W"] / 2) == (dis[b][0] < f["W"] / 2)
            if mismo_lado:
                ya, yb = puntos[a][1], puntos[b][1]
                if (ya + 25 < yb and dis[a][1] > dis[b][1]) or (yb + 25 < ya and dis[b][1] > dis[a][1]):
                    c += 60 * (abs(ya - yb) - 25)  # ficha fuera del orden norte-sur: más grave cuanto más lejos
    return c


def optimizar(puntos, peru_polys, proy, f):
    """Reparte las ciudades entre la costa (izquierda) y la frontera oriental (derecha) y busca,
    por recocido simulado, la posición de cada ficha con líneas cortas, sin cruces ni roces."""
    import random
    ter = Terreno(peru_polys, proy, f["W"], f["H"])
    nombres = list(puntos)
    n = len(nombres)
    cupo = int((f["bottom"] - f["top"] + f["gap"]) // (f["card_h"] + f["gap"]))
    max_col = min(max(math.ceil(n / 2) + 2, 1), cupo)
    # distancia a la costa (px) a la altura de cada ciudad
    dcosta = {}
    for k in nombres:
        x, y = puntos[k]
        ext = extension_peru(peru_polys, proy, y)
        dcosta[k] = 999 if ext is None else x - ext[0]
    lado = {k: (0 if dcosta[k] <= 1.75 * proy.s else 1) for k in nombres}  # ~1,75° de la costa
    while sum(1 for v in lado.values() if v == 0) > max_col:
        k = max((k for k in nombres if lado[k] == 0), key=lambda k: dcosta[k])
        lado[k] = 1
    while sum(1 for v in lado.values() if v == 1) > max_col:
        k = min((k for k in nombres if lado[k] == 1), key=lambda k: dcosta[k])
        lado[k] = 0
    sesgo = {k: 0.0 for k in nombres}
    dudosas = {k for k in nombres if 1.45 * proy.s <= dcosta[k] <= 2.8 * proy.s}

    def evaluar(l, s):
        return costo(puntos, disenar(puntos, l, s, f, ter), f, ter)

    lado0, sesgo0 = dict(lado), dict(sesgo)
    mejor, mejor_estado = evaluar(lado0, sesgo0), (dict(lado0), dict(sesgo0))
    for semilla in (30, 31, 32, 33):
      rnd = random.Random(semilla)
      lado, sesgo = dict(lado0), dict(sesgo0)
      actual = evaluar(lado, sesgo)
      pasos = 2500
      for i in range(pasos):
          T = 400 * (0.004 ** (i / pasos))
          l2, s2 = dict(lado), dict(sesgo)
          k = rnd.choice(nombres)
          if k in dudosas and rnd.random() < 0.15:
              l2[k] = 1 - l2[k]
              if sum(1 for v in l2.values() if v == l2[k]) > max_col:
                  continue
          else:
              s2[k] = max(-170, min(170, s2[k] + rnd.choice((-1, 1)) * rnd.uniform(8, 70)))
          c = evaluar(l2, s2)
          if c < actual or rnd.random() < math.exp((actual - c) / T):
              lado, sesgo, actual = l2, s2, c
              if c < mejor:
                  mejor, mejor_estado = c, (dict(l2), dict(s2))
    lado, sesgo = mejor_estado
    # pulido final: pequeños empujes
    for _ in range(4):
        mejora = False
        for k in nombres:
            for d in (-30, -15, -6, 6, 15, 30):
                s2 = dict(sesgo)
                s2[k] += d
                c = evaluar(lado, s2)
                if c < mejor - 1e-6:
                    sesgo, mejor, mejora = s2, c, True
        if not mejora:
            break
    return disenar(puntos, lado, sesgo, f, ter), mejor, ter


# ----------------------------------------------------------------------------- íconos
def icono(cond):
    nube = ("M8.5 22.5h14.2a5.2 5.2 0 0 0 .6-10.4 7.2 7.2 0 0 0-13.6-1.4 "
            "5.6 5.6 0 0 0-1.2 11.8z")
    sol_rayos = "".join(
        f'<line x1="{11 + 8.6 * math.cos(a):.1f}" y1="{10 + 8.6 * math.sin(a):.1f}" '
        f'x2="{11 + 11.2 * math.cos(a):.1f}" y2="{10 + 11.2 * math.sin(a):.1f}" '
        f'stroke="#ffc83d" stroke-width="2" stroke-linecap="round"/>'
        for a in [i * math.pi / 4 for i in range(8)])
    if cond == "sol":
        rayos = "".join(
            f'<line x1="{16 + 9.5 * math.cos(a):.1f}" y1="{16 + 9.5 * math.sin(a):.1f}" '
            f'x2="{16 + 13.5 * math.cos(a):.1f}" y2="{16 + 13.5 * math.sin(a):.1f}" '
            f'stroke="#ffc83d" stroke-width="2.4" stroke-linecap="round"/>'
            for a in [i * math.pi / 4 for i in range(8)])
        return f'<circle cx="16" cy="16" r="7" fill="#ffc83d"/>{rayos}'
    if cond == "solnube":
        return (f'<circle cx="11" cy="10" r="5.6" fill="#ffc83d"/>{sol_rayos}'
                f'<path d="{nube}" transform="translate(4 5) scale(0.95)" fill="#eef3fa"/>')
    if cond == "nube":
        return f'<path d="{nube}" transform="translate(0 1)" fill="#e6edf7"/>'
    gotas = ""
    color_nube = "#e6edf7"
    if cond == "lluvia":
        gotas = "".join(f'<line x1="{x}" y1="25" x2="{x - 2.2}" y2="31" stroke="#58b4ff" '
                        f'stroke-width="2.4" stroke-linecap="round"/>' for x in (11, 17, 23))
    elif cond == "llovizna":
        gotas = "".join(f'<circle cx="{x}" cy="{y}" r="1.5" fill="#7cc6ff"/>'
                        for x, y in ((10, 27), (16, 29.5), (22, 27), (13, 31.5), (19, 31.5)))
    elif cond == "tormenta":
        color_nube = "#aeb9cc"
        gotas = '<path d="M17 22 l-4.5 6.5h4l-2 5.5 6.5-8h-4.2l2.4-4z" fill="#ffd23f"/>'
    return f'<path d="{nube}" transform="translate(0 -3)" fill="{color_nube}"/>{gotas}'


# ----------------------------------------------------------------------------- HTML
def tam_nombre(nombre, ancho_max):
    for t in range(22, 14, -1):
        f = ImageFont.truetype(FUENTE_B, t)
        if f.getlength(nombre) <= ancho_max:
            return t
    return 15


def construir_html(datos, fecha_txt, fuente_txt, f, geo):
    W, H = f["W"], f["H"]
    proy = Proy(f["top"], f["bottom"], f)
    peru = next(p for p in geo if p["id"] == "604")
    puntos = {}
    for n in datos:
        lat, lon = PUNTO_DIBUJO.get(n, CIUDADES[n])
        puntos[n] = proy(lat, lon)
    dis, cst, ter = optimizar(puntos, peru["poligonos"], proy, f)

    # --- mapa
    vecinos = "".join(
        f'<path d="{path_svg(p["poligonos"], proy)}" fill="#172a52" stroke="#3a5687" '
        f'stroke-width="1.1" stroke-linejoin="round"/>' for p in geo if p["id"] != "604")
    d_peru = path_svg(peru["poligonos"], proy)
    lineas, puntos_svg = [], []
    for n, (cx, cy, ax, ay) in dis.items():
        px, py = puntos[n]
        lineas.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{px:.1f}" y2="{py:.1f}" '
                      f'stroke="#ffffff" stroke-opacity="0.82" stroke-width="2"/>'
                      f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="3.2" fill="#ffffff"/>')
        col, _ = color_max(datos[n][1])
        puntos_svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7.5" fill="#0d1730" '
                          f'stroke="#ffffff" stroke-width="2.6"/>'
                          f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="{col}"/>')

    # «Océano Pacífico» donde no lo cruce ninguna línea
    oceano = ""
    for (lat, lon) in ((-19.4, -79.6), (-18.9, -80.6), (-20.1, -78.2), (-17.4, -80.9), (-15.2, -79.2), (-14.4, -78.6), (-11.0, -80.6)):
        ox, oy = proy(lat, lon)
        caja = (ox - 70, oy - 30, ox + 70, oy + 30)
        if caja[0] < mapa_x(f)[0] - 30:
            continue
        libre = all(not (caja[0] - 8 < cx + f["col_w"] and cx < caja[2] + 8 and
                             caja[1] - 8 < cy + f["card_h"] / 2 and cy - f["card_h"] / 2 < caja[3] + 8)
                    for cx, cy, _, _ in dis.values())
        for n, (cx, cy, ax, ay) in dis.items():
            a, b = (ax, ay), puntos[n]
            for t in range(0, 41):
                x = a[0] + (b[0] - a[0]) * t / 40
                y = a[1] + (b[1] - a[1]) * t / 40
                if caja[0] - 6 <= x <= caja[2] + 6 and caja[1] - 6 <= y <= caja[3] + 6:
                    libre = False
                    break
            if not libre:
                break
        if ter.tierra(*caja) > 0:
            libre = False
        if libre:
            oceano = (f'<text x="{ox:.0f}" y="{oy - 4:.0f}" text-anchor="middle" class="oceano">OCÉANO</text>'
                      f'<text x="{ox:.0f}" y="{oy + 20:.0f}" text-anchor="middle" class="oceano">PACÍFICO</text>')
            break

    # --- fichas
    fichas = []
    ch = f["card_h"]
    for n, (cx, cy, ax, ay) in dis.items():
        tmin, tmax, cond = datos[n]
        col, osc = color_max(tmax)
        x0 = cx
        y0 = cy - ch / 2
        tn = tam_nombre(n, f["col_w"] - 22 - 32 - 12)
        fichas.append(f'''
<div class="ficha" style="left:{x0:.1f}px;top:{y0:.1f}px;height:{ch}px">
  <div class="barra" style="background:{col}"></div>
  <div class="fila1"><span class="nombre" style="font-size:{tn}px">{html.escape(n)}</span>
    <svg class="ico" viewBox="0 0 32 34" width="32" height="34">{icono(cond)}</svg></div>
  <div class="fila2">
    <div class="pill" style="background:{AZUL_MIN};color:#fff"><span class="lab">mín</span><span class="val">{tmin}°</span></div>
    <div class="pill" style="background:{col};color:{'#14181f' if osc else '#fff'}"><span class="lab">máx</span><span class="val">{tmax}°</span></div>
  </div>
</div>''')

    tmax_alta = max(v[1] for v in datos.values())
    tmin_baja = min(v[0] for v in datos.values())

    def quienes(val, idx):
        ns = [n for n in CIUDADES if n in datos and datos[n][idx] == val]
        return " y ".join(ns[:2]) + (" y otras" if len(ns) > 2 else "")
    destac = (f'<span>🔥 Más calor: <b>{html.escape(quienes(tmax_alta, 1))} {tmax_alta}°</b></span>'
              f'<span class="pt">·</span>'
              f'<span>🥶 Más frío: <b>{html.escape(quienes(tmin_baja, 0))} {tmin_baja}°</b></span>')
    faltan = [n for n in CIUDADES if n not in datos]
    if faltan:
        lista = ", ".join(faltan[:-1]) + (" y " if len(faltan) > 1 else "") + faltan[-1]
        nota_faltan = f" · Hoy sin pronóstico confirmado: {lista}"
    else:
        nota_faltan = ""
    cta = ""
    if f.get("cta"):
        cta = (f'<div class="cta" style="top:{f["cta"]}px">📲 Guárdalo y envíaselo a quien vive en estas ciudades</div>')
    leyenda = "".join(
        f'<div class="sw" style="background:{c};color:{"#14181f" if o else "#fff"}">{t}</div>'
        for (lim, c, o), t in zip(ESCALA, ESCALA_TXT))

    b0, b1 = f["banda"]
    hdr = f["hdr"]
    foot = f["foot"]
    pie_extra = 10 if H > 1400 else 0
    doc = f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;overflow:hidden}}
body{{font-family:'Poppins',sans-serif;color:#fff;position:relative;
 background:radial-gradient(ellipse 900px 1100px at 50% 52%,#13254a 0%,#0e1b38 55%,#0a1429 100%)}}
svg.mapa{{position:absolute;left:0;top:0}}
.oceano{{font:italic 600 17px 'Poppins';letter-spacing:5px;fill:rgba(190,210,240,.42)}}
.logo{{position:absolute;left:44px;top:{hdr}px;width:66px;height:66px;border-radius:50%;background:#ffd23f;
 border:3px solid #15151c;box-shadow:0 0 0 3px #ffd23f;display:flex;align-items:center;justify-content:center;
 font:700 40px 'Poppins';color:#15151c;line-height:1}}
.serie{{position:absolute;left:128px;top:{hdr - 2}px;font:700 25px 'Poppins';color:#ffd23f;letter-spacing:.3px}}
.fecha{{position:absolute;left:128px;top:{hdr + 32}px;font:500 23px 'Poppins';color:#fff}}
.guarda{{position:absolute;right:{max(44, f["mder"] + 22) if False else 44}px;top:{hdr + 8}px;height:50px;padding:0 20px;border-radius:25px;
 background:rgba(255,210,63,.12);border:2.5px solid #ffd23f;display:flex;align-items:center;gap:8px;font:700 19px 'Poppins';color:#ffd23f;letter-spacing:.6px}}
.destac{{position:absolute;left:50%;transform:translateX(-50%);top:{f["destac"]}px;height:42px;padding:0 22px;border-radius:21px;
 background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);display:flex;align-items:center;gap:12px;
 font:500 21px 'Poppins';color:#fff;white-space:nowrap}}
.destac b{{font-weight:700;color:#ffd23f}}
.destac .pt{{opacity:.6}}
.cta{{position:absolute;left:0;right:0;text-align:center;font:700 22px 'Poppins';color:#ffd23f}}
.banda{{position:absolute;left:44px;right:44px;top:{b0}px;height:{b1 - b0}px;border-radius:{(b1 - b0) // 2}px;background:#ffd23f;
 display:flex;align-items:center;justify-content:center;font:700 40px 'Poppins';color:#121a2e}}
.ficha{{position:absolute;width:{f["col_w"]}px;border-radius:12px;background:#162a51;border:1px solid rgba(255,255,255,.16);
 box-shadow:0 6px 14px rgba(0,0,0,.38);overflow:hidden;padding:6px 11px 0 11px}}
.barra{{position:absolute;left:0;right:0;top:0;height:4px}}
.fila1{{display:flex;align-items:center;justify-content:space-between;height:{ch // 2 - 7}px;margin-top:0px}}
.nombre{{font-weight:700;color:#fff;white-space:nowrap;line-height:1}}
.ico{{flex:none;margin-right:-3px;margin-top:2px}}
.fila2{{display:flex;gap:8px;margin-top:{1 if ch < 66 else 3}px}}
.pill{{flex:1;height:26px;border-radius:8px;display:flex;align-items:center;justify-content:center;gap:6px}}
.pill .lab{{font:600 13px 'Poppins';opacity:.92}}
.pill .val{{font:700 21px 'Poppins';line-height:1}}
.pie{{position:absolute;left:44px;right:{44 if f['mder'] < 60 else f['mder'] + 22}px;top:{foot}px}}
.ley{{display:flex;align-items:center;gap:6px;height:26px}}
.ley .t{{font:500 15px 'Poppins';color:#c4cde0;margin-right:6px}}
.ley .sw{{width:60px;height:24px;border-radius:6px;font:700 13px 'Poppins';display:flex;align-items:center;justify-content:center}}
.ley .min{{margin-left:auto;display:flex;align-items:center;gap:8px;font:500 15px 'Poppins';color:#c4cde0}}
.ley .min div{{width:42px;height:24px;border-radius:6px;background:{AZUL_MIN}}}
.div{{height:1px;background:rgba(255,255,255,.16);margin:{11 + pie_extra}px 0 9px 0}}
.firma{{font:700 22px 'Poppins';color:#fff}}
.fuente{{font:400 16px 'Poppins';color:#b8c2d8;margin-top:1px}}
</style></head><body>
<svg class="mapa" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
 <defs>
  <clipPath id="zona"><rect x="0" y="{f["top"] - 8}" width="{W}" height="{f["bottom"] - f["top"] + 16}"/></clipPath>
  <linearGradient id="gperu" x1="0" y1="0" x2="1" y2="1">
   <stop offset="0" stop-color="#3a69b4"/><stop offset="1" stop-color="#2a4f8f"/></linearGradient>
  <filter id="sombra" x="-10%" y="-10%" width="120%" height="120%">
   <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#000" flood-opacity=".45"/></filter>
 </defs>
 <g clip-path="url(#zona)">
  {vecinos}
  <path d="{d_peru}" fill="url(#gperu)" stroke="#ffd23f" stroke-width="2.4" stroke-linejoin="round" filter="url(#sombra)"/>
  {oceano}
 </g>
 {"".join(lineas)}
 {"".join(puntos_svg)}
</svg>
<div class="logo">N</div>
<div class="serie">NUDOS DE LA HISTORIA · EL TIEMPO</div>
<div class="fecha">{html.escape(fecha_txt)}</div>
<div class="guarda">📌 GUARDA ESTE MAPA</div>
<div class="banda">Temperaturas en el Perú</div>
<div class="destac">{destac}</div>
{"".join(fichas)}
<div class="pie">
 <div class="ley"><span class="t">Máxima (°C)</span>{leyenda}<span class="min"><div></div>Mínima</span></div>
 <div class="div"></div>
 <div class="firma">@nudosdelahistoria · Nudos de la Historia</div>
 <div class="fuente">{html.escape(fuente_txt + nota_faltan)}</div>
</div>
{cta}
</body></html>'''
    layout = {
        "formato": f"{W}x{H}", "costo": round(cst, 1),
        "fichas": {n: {"x": round(d[0], 1), "y": round(d[1] - ch / 2, 1),
                       "w": f["col_w"], "h": ch, "punto": [round(puntos[n][0], 1), round(puntos[n][1], 1)]}
                   for n, d in dis.items()},
    }
    return doc, layout


def render(doc, W, H, salida_jpg):
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as tmp:
        ruta_html = os.path.join(tmp, "mapa.html")
        with open(ruta_html, "w", encoding="utf-8") as fh:
            fh.write(doc)
        png = os.path.join(tmp, "mapa.png")
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
            pg.goto("file://" + ruta_html)
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(250)
            pg.screenshot(path=png, full_page=False)
            b.close()
        im = Image.open(png).convert("RGB").resize((W, H), Image.LANCZOS)
        im.save(salida_jpg, quality=93, subsampling=0, optimize=True)


def validar(datos):
    problemas = []
    for n, v in datos.items():
        if n not in CIUDADES:
            problemas.append(f"ciudad desconocida: {n}")
            continue
        if len(v) != 3:
            problemas.append(f"{n}: formato [tmin, tmax, cond]")
            continue
        tmin, tmax, cond = v
        if not (isinstance(tmin, (int, float)) and isinstance(tmax, (int, float))):
            problemas.append(f"{n}: temperaturas no numéricas")
        elif tmin >= tmax:
            problemas.append(f"{n}: mínima {tmin} >= máxima {tmax}")
        if cond not in COND_VALIDAS:
            problemas.append(f"{n}: condición «{cond}» no válida")
    return problemas


def main():
    if len(sys.argv) < 5:
        print(__doc__)
        sys.exit(1)
    datos_path, base, fecha_txt, fuente_txt = sys.argv[1:5]
    datos = json.load(open(datos_path, encoding="utf-8"))
    datos = {n: datos[n] for n in CIUDADES if n in datos}  # orden del molde
    prob = validar(datos)
    if prob:
        print("DATOS CON PROBLEMAS:\n  " + "\n  ".join(prob))
        sys.exit(2)
    geo = cargar_geo()
    os.makedirs(os.path.dirname(os.path.abspath(base)), exist_ok=True)
    layouts = {}
    for clave, f in FORMATOS.items():
        doc, layout = construir_html(datos, fecha_txt, fuente_txt, f, geo)
        salida = base + f["sufijo"] + ".jpg"
        render(doc, f["W"], f["H"], salida)
        with open(base + f["sufijo"] + ".html", "w", encoding="utf-8") as fh:
            fh.write(doc)
        layouts[clave] = layout
        print(f"{salida}  ({f['W']}x{f['H']}, costo de diseño {layout['costo']})")
    with open(base + "_layout.json", "w", encoding="utf-8") as fh:
        json.dump(layouts, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

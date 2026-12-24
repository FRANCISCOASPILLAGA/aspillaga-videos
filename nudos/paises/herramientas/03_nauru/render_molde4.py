"""Nudos de la Historia · Serie 30 países · 03 Nauru (molde 4: relato con cronómetro).
python3 render_molde4.py prueba t1,t2,...   → PNG de esos segundos
python3 render_molde4.py tiempos            → línea de tiempo
python3 render_molde4.py video              → video.mp4 (1080×1920, 30 fps) + portada.jpg
Cronómetro arriba («Nauru en 60 segundos») que corre con la voz y se detiene al llegar a la firma.
"""
import json, math, os, re, subprocess, sys, functools, random
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, '/home/claude/comun')
from infog import font, tam, clamp, ease_out, ease_in_out, ease_back, prog, simbolo, pildora_marca, GOLD, CREAM, BROWN, W, H
from infog import _mix

AQ = os.path.dirname(os.path.abspath(__file__))
FPS = 30; T_VOZ = 0.33; COLA = 1.0; GAP = 0.20
GAPS = {'reserva': 0.20, 'tamano': 0.28, 'bebe': 0.40, 'pregunta': 0.28, 'envia': 0.18, 'siguenos': 0.2, 'firma': 0.22}
G = json.load(open(f'{AQ}/guion.json'))
DUR = json.load(open(f'{AQ}/voz/duraciones.json'))
SUB = json.load(open(f'{AQ}/sub.json'))
IDS = [g['id'] for g in G]

INI = {}; _t = T_VOZ
for _k, _i in enumerate(IDS):
    if _k:
        _t += GAPS.get(_i, GAP)
    INI[_i] = _t; _t += DUR[_i]
FIN = {i: INI[i] + DUR[i] for i in IDS}
TOTAL = FIN['firma'] + COLA
NFR = int(round(TOTAL * FPS))
LEAD = 0.12
T_STOP = INI['firma'] - 0.12          # el cronómetro se detiene aquí
LIMPIO = [False]
SS = 2
NAVY = (14, 18, 34); TURQ = (64, 196, 196); AMAR = (255, 212, 0); ROJO = (206, 40, 48)

def eb(x):
    return ease_back(x) if x > 1e-6 else 0.0

# ================= tiempos de palabra (voz → subtítulos) =================
HABLADO = {'3': 'tres', '21': 'veintiún', 'km²': 'kilómetros cuadrados', '22': 'veintidós', '1906': 'mil novecientos seis',
           '80': 'ochenta', '%': 'por ciento', '1': 'mil', '500': 'quinientos', '26': 'veintiséis',
           '1932': 'mil novecientos treinta y dos', '11': 'once mil', '680': 'seiscientas ochenta', '4': 'cuatro',
           '70': 'setenta', '2021': 'dos mil veintiuno'}

def silabas(tok):
    tot = 0
    for parte in tok.split('\u00a0'):
        w = re.sub(r'[¿?¡!.,:;«»]', '', parte)
        w = HABLADO.get(w, w)
        tot += max(1, len(re.findall(r'[aeiouáéíóúü]+', w.lower())))
    return tot

def pausas(wav):
    a, sr = sf.read(wav, dtype='float32')
    hop = int(sr * 0.01); n = len(a) // hop
    rms = np.array([np.sqrt(np.mean(a[k * hop:(k + 1) * hop] ** 2) + 1e-12) for k in range(n)])
    db = 20 * np.log10(rms + 1e-9); thr = db.max() - 38
    sil = db < thr; out = []; k = 0
    while k < n:
        if sil[k]:
            j = k
            while j < n and sil[j]:
                j += 1
            if (j - k) >= 9 and k > 5 and j < n - 5:
                out.append((k * 0.01, j * 0.01))
            k = j
        else:
            k += 1
    return out, len(a) / sr

@functools.lru_cache(maxsize=None)
def palabras(idl):
    toks = [x for x in SUB[idl].split(' ') if x]
    segs = [[]]
    for k, tk in enumerate(toks):
        segs[-1].append(tk)
        if re.search(r'[,:;?.]$', tk) and k < len(toks) - 1:
            segs.append([])
    ps, dur = pausas(f'{AQ}/voz/{idl}.wav')
    tot = sum(silabas(tk) for s_ in segs for tk in s_)
    esperados, acc = [], 0
    for s_ in segs[:-1]:
        acc += sum(silabas(tk) for tk in s_); esperados.append(acc / tot * dur)
    usados, bordes = set(), [0.0]
    for e in esperados:
        mejor = None
        for j, (a, b) in enumerate(ps):
            if j in usados or a < bordes[-1]:
                continue
            dist = abs((a + b) / 2 - e)
            if dist <= 0.6 and (mejor is None or dist < mejor[0]):
                mejor = (dist, j)
        if mejor:
            usados.add(mejor[1]); a, b = ps[mejor[1]]; bordes += [a, b]
        else:
            e = max(e, bordes[-1]); bordes += [e, e]
    bordes.append(dur)
    regiones = [(bordes[2 * k], bordes[2 * k + 1]) for k in range(len(segs))]
    out = []
    for n, (s_, (a, b)) in enumerate(zip(segs, regiones)):
        tot_s = sum(silabas(tk) for tk in s_); acc = 0
        for tk in s_:
            w = silabas(tk)
            out.append((tk, a + (b - a) * acc / tot_s, a + (b - a) * (acc + w) / tot_s, n)); acc += w
    return out

def t_pal(idl, prefijo, n=0):
    limpio = lambda tk: re.sub(r'[¿?¡!.,:;«»]', '', tk.split('\u00a0')[0]).lower()
    P = palabras(idl); hits = [a for tk, a, b, s in P if limpio(tk) == prefijo.lower()]
    if not hits:
        hits = [a for tk, a, b, s in P if limpio(tk).startswith(prefijo.lower())]
    if not hits:
        raise KeyError(f'{idl}:{prefijo}')
    return hits[min(n, len(hits) - 1)]

def T(idl, prefijo, n=0):
    return t_pal(idl, prefijo, n) + LEAD

@functools.lru_cache(maxsize=None)
def trozos(idl):
    P = palabras(idl); seg = {}
    for i, p in enumerate(P):
        seg.setdefault(p[3], []).append(i)
    res = []
    for n in sorted(seg):
        idx = seg[n]
        k = max(1, math.ceil(len(idx) / 6))
        tam_g = math.ceil(len(idx) / k)
        res += [idx[j:j + tam_g] for j in range(0, len(idx), tam_g)]
    return res

def dos_lineas(pal, f, maxw):
    if len(pal) == 1:
        return [pal], [0]
    mejor = None
    for k in range(1, len(pal)):
        l1, l2 = ' '.join(pal[:k]), ' '.join(pal[k:])
        w1, w2 = tam(l1, f)[0], tam(l2, f)[0]
        sc = max(w1, w2) + (0 if w1 <= w2 * 1.6 + 40 else 30)
        if mejor is None or sc < mejor[0]:
            mejor = (sc, k)
    k = mejor[1]
    return [pal[:k], pal[k:]], [0, k]

SUB_Y = (1322, 1404)
def subtitulos(fr, t):
    if t < T_VOZ - 0.05:
        return
    act = None
    for i in IDS:
        if t >= INI[i] - 0.05:
            act = i
    if act is None or act == 'firma':
        return
    P = palabras(act); lt = t - INI[act]
    trz = trozos(act); cur = trz[0]
    for g in trz:
        if lt >= P[g[0]][1] - 0.06:
            cur = g
    pal = [P[gi][0].replace('\u00a0', ' ') for gi in cur]
    tiempos = [P[gi][1] for gi in cur]
    f = font('mont', 62, 'ExtraBold')
    lineas, inicios = dos_lineas(pal, f, 840)
    while max(tam(' '.join(l), f)[0] for l in lineas) > 860 and f.size > 40:
        f = font('mont', f.size - 4, 'ExtraBold')
        lineas, inicios = dos_lineas(pal, f, 840)
    lay = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for li, (lin, i0) in enumerate(zip(lineas, inicios)):
        txt = ' '.join(lin); tw = tam(txt, f)[0]
        x = 510 - tw / 2; y = 70 + li * 82
        col = (255, 255, 255) if li == 0 else (246, 196, 84)
        for j, p in enumerate(lin):
            dicha = lt >= tiempos[i0 + j] - 0.05
            a = 255 if dicha else 92
            d.text((x, y), p, font=f, fill=col + (a,), anchor='lm', stroke_width=4, stroke_fill=(8, 8, 14, a))
            x += tam(p + ' ', f)[0]
    fr.alpha_composite(lay, (0, SUB_Y[0] - 70))

@functools.lru_cache(maxsize=1)
def banda_img():
    h = 560; a = np.zeros((h, W), dtype=np.uint8)
    for y in range(h):
        k = y / h
        v = 190 * k / 0.2 if k < 0.2 else (190 if k < 0.5 else 190 * (1 - (k - 0.5) / 0.5) ** 1.5)
        a[y, :] = int(v)
    im = Image.new('RGBA', (W, h), (6, 8, 16, 0)); im.putalpha(Image.fromarray(a))
    return im

@functools.lru_cache(maxsize=1)
def banda_sup():
    h = 760; a = np.zeros((h, W), dtype=np.uint8)
    for y in range(h):
        k = y / h
        a[y, :] = int(175 * (1 - k) ** 1.5)
    im = Image.new('RGBA', (W, h), (6, 8, 16, 0)); im.putalpha(Image.fromarray(a))
    return im

# ================= utilidades de texto y dibujo =================
def espaciado(d, cx, y, texto, f, fill, track=6):
    ws = [tam(c, f)[0] if c != ' ' else f.size * 0.32 for c in texto]
    total = sum(ws) + track * (len(texto) - 1)
    x = cx - total / 2
    for c, w in zip(texto, ws):
        if c != ' ':
            d.text((x, y), c, font=f, fill=fill, anchor='lm')
        x += w + track

def titulo(fr, lt, etiqueta, texto, t0=0.05, size=112, col=CREAM, acento=None, y1=598):
    """Etiqueta dorada espaciada (y=508) + título con serifa (línea 1 centrada en y1) bajo el cronómetro."""
    if LIMPIO[0]:
        return
    Y0 = 470
    lay = Image.new('RGBA', (W, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a1 = ease_out(prog(lt, t0, 0.35))
    if etiqueta and a1 > 0:
        fe = font('mont', 29, 'ExtraBold')
        while tam(etiqueta, fe)[0] + 5 * len(etiqueta) > 1000 and fe.size > 20:
            fe = font('mont', fe.size - 1, 'ExtraBold')
        espaciado(d, W / 2, 38 + (1 - a1) * 10, etiqueta, fe, GOLD + (int(255 * a1),), track=5)
    p = prog(lt, t0 + 0.12, 0.45)
    if texto and p > 0:
        partes = texto if isinstance(texto, list) else [texto]
        yy = y1 - Y0
        for k, tx in enumerate(partes):
            sz = size if k == 0 else int(size * 0.80)
            f = font('lora', sz, 'Bold')
            while tam(tx, f)[0] > 980 and sz > 40:
                sz -= 4; f = font('lora', sz, 'Bold')
            if k == 1:
                yy += int(size * 0.52 + sz * 0.52 + 4)
            sc = 0.84 + 0.16 * ease_back(p)
            img = Image.new('RGBA', (W, sz + 70), (0, 0, 0, 0)); di = ImageDraw.Draw(img)
            c = acento if (acento and k == 1) else col
            di.text((W / 2, (sz + 70) / 2), tx, font=f, fill=c + (255,), anchor='mm', stroke_width=5, stroke_fill=(8, 8, 14, 255))
            if sc < 0.999:
                img = img.resize((int(W * sc), int((sz + 70) * sc)), Image.BILINEAR)
            if p < 1:
                img.putalpha(img.getchannel('A').point(lambda v: int(v * min(1, p * 2))))
            lay.alpha_composite(img, (int(W / 2 - img.width / 2), int(yy - img.height / 2)))
    fr.alpha_composite(lay, (0, Y0))

def etiqueta_sola(fr, lt, texto, t0=0.0):
    if LIMPIO[0]:
        return
    a = ease_out(prog(lt, t0, 0.35))
    if a > 0:
        d = ImageDraw.Draw(fr)
        espaciado(d, W / 2, 508 + (1 - a) * 10, texto, font('mont', 29, 'ExtraBold'), GOLD + (int(255 * a),), track=5)

DIFERIR = [False]; DIFERIDOS = []
def fuente(fr, texto, lt, t0=0.4, y=1228, x=510, hasta=None):
    if LIMPIO[0]:
        return
    if DIFERIR[0]:
        DIFERIDOS.append(lambda f_: _fuente(f_, texto, lt, t0, y, x, hasta)); return
    _fuente(fr, texto, lt, t0, y, x, hasta)

def _fuente(fr, texto, lt, t0=0.4, y=1228, x=510, hasta=None):
    a = ease_out(prog(lt, t0, 0.35))
    if hasta is not None:
        a = min(a, 1 - prog(lt, hasta, 0.25))
    if a <= 0:
        return
    f = font('pop_m', 30); tw = tam(texto, f)[0]
    w, h = tw + 44, 52
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 26, fill=(0, 0, 0, 190), outline=(255, 255, 255, 60))
    d.text((w / 2, h / 2 + 1), texto, font=f, fill=(240, 237, 230), anchor='mm')
    im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(x - w / 2), int(y - h / 2)))

def chip(fr, cx, cy, texto, lt, t0, fondo=ROJO, size=40, col=(255, 255, 255)):
    if LIMPIO[0]:
        return
    if DIFERIR[0]:
        DIFERIDOS.append(lambda f_: _chip(f_, cx, cy, texto, lt, t0, fondo, size, col)); return
    _chip(fr, cx, cy, texto, lt, t0, fondo, size, col)

def _chip(fr, cx, cy, texto, lt, t0, fondo=ROJO, size=40, col=(255, 255, 255)):
    a = prog(lt, t0, 0.3)
    if a <= 0:
        return
    f = font('mont', size, 'ExtraBold'); tw = tam(texto, f)[0]
    w, h = tw + 64, size + 40
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=fondo + (240,))
    d.text((w / 2, h / 2 + 1), texto, font=f, fill=col, anchor='mm')
    sc = 0.7 + 0.3 * ease_back(a)
    im = im.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.BILINEAR)
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def deg_v(w, h, stops):
    pos = [s[0] for s in stops]; y = np.linspace(0, 1, h)
    cols = np.stack([np.interp(y, pos, [s[1][c] for s in stops]) for c in range(3)], 1)
    col = Image.fromarray(cols[:, None, :].astype(np.uint8), 'RGB')
    return col.resize((w, h), Image.NEAREST).convert('RGBA')

def brillo(im, cx, cy, r, color, alfa=0.6):
    g = Image.new('RGBA', (int(r * 4), int(r * 4)), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse([r, r, 3 * r, 3 * r], fill=color + (int(255 * alfa),))
    g = g.filter(ImageFilter.GaussianBlur(r * 0.5))
    im.alpha_composite(g, (int(cx - 2 * r), int(cy - 2 * r)))

def camara(im, cx, cy, z):
    w, h = W / z, H / z
    x0 = clamp(cx - w / 2, 0, im.width - w); y0 = clamp(cy - h / 2, 0, im.height - h)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))

def sombra_de(im, r=14, a=150):
    s = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0))
    m = im.getchannel('A').point(lambda v: int(v * a / 255))
    s.paste((0, 0, 0, 255), (2 * r, 2 * r), m)
    return s.filter(ImageFilter.GaussianBlur(r))

def pega(fr, im, cx, cy, sc=1.0, a=1.0, sombra=True):
    if sc != 1.0:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    if a < 1:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    if sombra:
        s = sombra_de(im, 12, int(140 * a))
        fr.alpha_composite(s, (int(cx - s.width / 2 + 8), int(cy - s.height / 2 + 14)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def pin(d, x, y, s, color=(226, 50, 50)):
    d.ellipse([x - s, y - 2.6 * s, x + s, y - 0.6 * s], fill=color, outline=(255, 255, 255), width=3)
    d.polygon([(x - 0.86 * s, y - 1.3 * s), (x + 0.86 * s, y - 1.3 * s), (x, y)], fill=color)
    d.ellipse([x - 0.4 * s, y - 2.0 * s, x + 0.4 * s, y - 1.2 * s], fill=(255, 255, 255))

def check(d, x, y, s, color):
    d.line([(x - s * 0.5, y), (x - s * 0.12, y + s * 0.4), (x + s * 0.55, y - s * 0.45)], fill=color, width=max(3, int(s * 0.18)), joint='curve')

def con_alfa(im, a):
    if a >= 0.999:
        return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return im

# ================= fondos =================
@functools.lru_cache(maxsize=1)
def fondo_rejilla():
    im = deg_v(W, H, [(0, (18, 26, 52)), (0.55, (30, 44, 78)), (1, (10, 14, 28))])
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for k in range(0, W, 60):
        d.line([(k, 0), (k, H)], fill=(255, 255, 255, 13), width=2)
    for k in range(0, H, 60):
        d.line([(0, k), (W, k)], fill=(255, 255, 255, 13), width=2)
    im.alpha_composite(g)
    return im

@functools.lru_cache(maxsize=1)
def mar_base():
    im = deg_v(W, H + 200, [(0, (10, 46, 84)), (0.45, (16, 78, 118)), (1, (8, 36, 66))])
    rng = random.Random(11); d = ImageDraw.Draw(im)
    for _ in range(260):
        x = rng.uniform(0, W); y = rng.uniform(0, H + 200); l = rng.uniform(18, 60)
        d.arc([x - l, y - l * 0.25, x + l, y + l * 0.25], 200, 340, fill=(120, 190, 220, 40), width=3)
    return im

def fondo_mar(fr, t):
    """Mar visto desde arriba, con olas que avanzan despacio (movimiento constante)."""
    off = int((t * 26) % 200)
    fr.alpha_composite(mar_base().crop((0, off, W, off + H)))

@functools.lru_cache(maxsize=1)
def fondo_sepia():
    im = deg_v(W, H, [(0, (52, 34, 20)), (0.5, (86, 58, 34)), (1, (34, 22, 14))])
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse([W / 2 - 460, 520, W / 2 + 460, 1360], fill=(255, 196, 120, 60))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    rng = random.Random(5); d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y = rng.uniform(0, W), rng.uniform(0, H); v = rng.randint(0, 30)
        d.point((x, y), fill=(255, 230, 190, v))
    return im

def polvo(fr, t, n=36, col=(255, 226, 170), seed=3, a=90):
    rng = random.Random(seed); d = ImageDraw.Draw(fr)
    for k in range(n):
        x = (rng.uniform(0, W) + t * rng.uniform(6, 22)) % W
        y = (rng.uniform(0, H) - t * rng.uniform(10, 30)) % H
        r = rng.uniform(1.5, 4)
        al = int(a * (0.5 + 0.5 * math.sin(t * rng.uniform(1, 3) + k)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (max(0, al),))

# ================= Nauru: isla vista desde arriba =================
def _chaikin(pts, it=4):
    for _ in range(it):
        nv = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            nv += [(0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]), (0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1])]
        pts = nv
    return pts

def _area(pts):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2

@functools.lru_cache(maxsize=1)
def isla_km():
    """Silueta de Nauru (Natural Earth 10m, suavizada) en km, escalada a 21 km² (ONU)."""
    ring = json.load(open(f'{AQ}/nauru_10m.json'))[0]['rings'][0]
    if ring[0] == ring[-1]:
        ring = ring[:-1]
    lat0 = sum(p[1] for p in ring) / len(ring); lon0 = sum(p[0] for p in ring) / len(ring)
    kx = 111.32 * math.cos(math.radians(lat0)); ky = 110.574
    pts = [((x - lon0) * kx, (y - lat0) * ky) for x, y in ring]
    pts = _chaikin(pts, 4)
    k = math.sqrt(21.0 / _area(pts))
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    return [((x - cx) * k, (y - cy) * k) for x, y in pts]

def _encoge(pts, f):
    return [(x * f, y * f) for x, y in pts]

@functools.lru_cache(maxsize=8)
def isla_capas(ppk):
    """Devuelve (verde, minada, mascara_meseta, tam) de la isla a ppk píxeles por km."""
    P = isla_km()
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    m = 1.2  # margen en km para el arrecife
    w = int((max(xs) - min(xs) + 2 * m) * ppk); h = int((max(ys) - min(ys) + 2 * m) * ppk)
    S = 2
    def tr(pts):
        return [((x - min(xs) + m) * ppk * S, (max(ys) - y + m) * ppk * S) for x, y in pts]
    base = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(base)
    # arrecife (halo turquesa)
    halo = Image.new('RGBA', base.size, (0, 0, 0, 0)); hd = ImageDraw.Draw(halo)
    hd.polygon(tr(_encoge(P, 1.10)), fill=(96, 214, 206, 190))
    halo = halo.filter(ImageFilter.GaussianBlur(10 * S))
    base.alpha_composite(halo)
    d = ImageDraw.Draw(base)
    d.polygon(tr(_encoge(P, 1.035)), fill=(236, 220, 172, 255))          # playa
    d.polygon(tr(P), fill=(70, 146, 86, 255))                             # franja costera verde
    rng = random.Random(7)
    # casitas y palmeras en la franja costera
    meseta = _encoge(P, math.sqrt(0.80))                                   # el 80 % interior
    for k in range(0, len(P), 3):
        x, y = P[k]; xi, yi = meseta[k]
        for _ in range(2):
            u = rng.uniform(0.15, 0.85)
            px, py = x + (xi - x) * u, y + (yi - y) * u
            X, Y = tr([(px, py)])[0]
            if rng.random() < 0.5:
                r = rng.uniform(0.05, 0.08) * ppk * S
                d.ellipse([X - r, Y - r, X + r, Y + r], fill=(46, 112, 60, 255))
                d.ellipse([X - r * 0.5, Y - r * 0.9, X + r * 0.3, Y - r * 0.1], fill=(96, 168, 96, 255))
            else:
                s = rng.uniform(0.04, 0.07) * ppk * S
                d.rectangle([X - s, Y - s * 0.7, X + s, Y + s * 0.7], fill=rng.choice([(236, 228, 214), (214, 120, 90), (240, 206, 140)]))
    verde = base.copy(); dv = ImageDraw.Draw(verde)
    dv.polygon(tr(meseta), fill=(86, 160, 92, 255))                       # meseta antes de la minería
    rng = random.Random(9)
    xm = [p[0] for p in meseta]; ym = [p[1] for p in meseta]
    for _ in range(int(140 * ppk / 60)):
        px, py = rng.uniform(min(xm), max(xm)), rng.uniform(min(ym), max(ym))
        X, Y = tr([(px, py)])[0]; r = rng.uniform(0.07, 0.15) * ppk * S
        dv.ellipse([X - r, Y - r, X + r, Y + r], fill=rng.choice([(64, 132, 72, 255), (104, 172, 100, 255), (78, 150, 84, 255)]))
    # meseta minada: pináculos de caliza grises
    minada = base.copy(); dm = ImageDraw.Draw(minada)
    dm.polygon(tr(meseta), fill=(152, 146, 136, 255))
    rng = random.Random(13)
    for _ in range(int(900 * (ppk / 60) ** 2) + 200):
        px, py = rng.uniform(min(xm), max(xm)), rng.uniform(min(ym), max(ym))
        X, Y = tr([(px, py)])[0]; r = rng.uniform(0.03, 0.07) * ppk * S
        c = rng.choice([(196, 190, 178), (122, 116, 108), (176, 170, 160), (98, 92, 86)])
        dm.polygon([(X - r, Y + r), (X + r, Y + r), (X + r * 0.2, Y - r * 1.4)], fill=c + (255,))
    mask = Image.new('L', base.size, 0); ImageDraw.Draw(mask).polygon(tr(meseta), fill=255)
    minada = Image.composite(minada, verde, mask)
    # laguna Buada (suroeste del interior)
    for im_ in (verde, minada):
        di = ImageDraw.Draw(im_)
        X, Y = tr([(-0.95, -0.85)])[0]; r = 0.30 * ppk * S
        di.ellipse([X - r * 1.25, Y - r, X + r * 1.25, Y + r], fill=(60, 150, 96, 255))
        di.ellipse([X - r, Y - r * 0.72, X + r, Y + r * 0.72], fill=(40, 126, 132, 255))
    out = [im_.resize((w, h), Image.LANCZOS) for im_ in (verde, minada)]
    mk = mask.resize((w, h), Image.LANCZOS)
    cen = tr([(0, 0)])[0]
    return out[0], out[1], mk, (cen[0] / S, cen[1] / S)

def isla(ppk, minado=0.0, cx_cy=None):
    """Isla con la minería avanzando desde el centro (minado 0→1 = toda la meseta del 80 %)."""
    v, mi, mk, cen = isla_capas(ppk)
    if minado <= 0:
        return v
    if minado >= 1:
        return mi
    r = minado * max(v.size) * 0.62
    cm = Image.new('L', v.size, 0); ImageDraw.Draw(cm).ellipse([cen[0] - r, cen[1] - r, cen[0] + r, cen[1] + r], fill=255)
    cm = ImageChops.multiply(cm.filter(ImageFilter.GaussianBlur(6)), mk)
    return Image.composite(mi, v, cm)

@functools.lru_cache(maxsize=4)
def cercado(ppk):
    """Cercado de Lima como placa de 21,98 km² (cuadrado de igual área), con calles y plaza."""
    lado = int(math.sqrt(21.98) * ppk); S = 2
    im = Image.new('RGBA', (lado * S, lado * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, lado * S - 1, lado * S - 1], 18 * S, fill=(224, 214, 192))
    paso = lado / 9
    rng = random.Random(4)
    for i in range(9):
        for j in range(9):
            x0, y0 = (i * paso + 6) * S, (j * paso + 6) * S
            c = rng.choice([(206, 192, 166), (214, 200, 176), (198, 182, 156), (222, 208, 182)])
            d.rounded_rectangle([x0, y0, x0 + (paso - 12) * S, y0 + (paso - 12) * S], 4 * S, fill=c)
    # plaza mayor al centro
    c0 = 4 * paso
    d.rounded_rectangle([(c0 + 6) * S, (c0 + 6) * S, (c0 + paso - 6) * S, (c0 + paso - 6) * S], 6 * S, fill=(120, 176, 104))
    d.ellipse([(c0 + paso / 2 - 9) * S, (c0 + paso / 2 - 9) * S, (c0 + paso / 2 + 9) * S, (c0 + paso / 2 + 9) * S], fill=(150, 200, 230))
    # río Rímac por el borde norte
    pts = [(x * S, (10 + 8 * math.sin(x / 40)) * S) for x in range(0, lado + 1, 6)]
    d.line(pts, fill=(110, 170, 210), width=10 * S)
    d.rounded_rectangle([0, 0, lado * S - 1, lado * S - 1], 18 * S, outline=(255, 255, 255), width=5 * S)
    return im.resize((lado, lado), Image.LANCZOS)

# ================= mapas =================
CAJA_PAC = (100.0, -52.0, 298.0, 32.0)   # lon (0..360), lat: Pacífico completo (Nauru → Lima)
@functools.lru_cache(maxsize=2)
def mapa_pac(ppd, caja=CAJA_PAC):
    """Pacífico en proyección equirectangular a ppd píxeles por grado."""
    P = json.load(open(f'{AQ}/pacifico_50m.json'))
    lo0, la0, lo1, la1 = caja
    w = int((lo1 - lo0) * ppd); h = int((la1 - la0) * ppd); S = 2
    im = deg_v(w * S, h * S, [(0, (20, 62, 104)), (0.5, (26, 84, 132)), (1, (16, 54, 92))])
    d = ImageDraw.Draw(im)
    for p in P:
        col = {'Peru': (214, 64, 64), 'Nauru': (255, 212, 0)}.get(p['name'], (206, 186, 140))
        for ring in p['rings']:
            pts = [((lo - lo0) * ppd * S, (la1 - la) * ppd * S) for lo, la in ring]
            if len(pts) > 2:
                d.polygon(pts, fill=col, outline=(150, 128, 92))
    return im.resize((w, h), Image.LANCZOS)

def pac_xy(lo, la, ppd, caja=CAJA_PAC):
    lo0, la0, lo1, la1 = caja
    if lo < 0:
        lo += 360
    return (lo - lo0) * ppd, (la1 - la) * ppd

NAURU_LL = (166.93, -0.53); LIMA_LL = (-77.04, -12.05)
CAJA_ENVIA = (100.0, -52.0, 330.0, 32.0)
CAJA_CERCA = (118.0, -48.0, 214.0, 42.0)

# ================= cronómetro (molde 4) =================
CAPS = ['tamano', 'fosfato', 'fe', 'bebe', 'hoy']
def hud(fr, t):
    if LIMPIO[0] or t < 0.30 or t >= INI['firma'] - 0.1:
        return
    el = clamp(t - T_VOZ, 0, T_STOP - T_VOZ)
    seg = int(el)
    lay = Image.new('RGBA', (W, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, x1, y0, y1 = W / 2 - 214, W / 2 + 214, 4, 90
    d.rounded_rectangle([x0, y0, x1, y1], 43, fill=(10, 14, 28, 235), outline=GOLD, width=3)
    cx, cy, r = x0 + 58, (y0 + y1) / 2 + 4, 27
    d.rectangle([cx - 8, cy - r - 13, cx + 8, cy - r - 4], fill=CREAM)
    d.line([(cx + r * 0.70, cy - r * 0.70), (cx + r * 0.98, cy - r * 0.98)], fill=CREAM, width=6)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CREAM, width=5)
    fr_ = el / 60.0
    if fr_ > 0:
        d.pieslice([cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7], -90, -90 + 360 * fr_, fill=GOLD + (170,))
    ang = -math.pi / 2 + 2 * math.pi * fr_
    d.line([(cx, cy), (cx + math.cos(ang) * r * 0.78, cy + math.sin(ang) * r * 0.78)], fill=(255, 255, 255), width=4)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255))
    fd = font('anton', 70); txt = '01:00' if seg >= 60 else f'00:{seg:02d}'
    d.text((x0 + 104, (y0 + y1) / 2 + 2), txt, font=fd, fill=(255, 255, 255), anchor='lm')
    d.text((x0 + 104 + tam(txt, fd)[0] + 12, (y0 + y1) / 2 + 14), '/ 60 s', font=font('mont', 27, 'ExtraBold'), fill=(196, 192, 182), anchor='lm')
    espaciado(d, W / 2, 110, 'NAURU EN 60 SEGUNDOS', font('mont', 21, 'ExtraBold'), GOLD + (235,), track=5)
    by = 130; bx0, bx1 = 150, W - 150
    d.rounded_rectangle([bx0, by, bx1, by + 10], 5, fill=(255, 255, 255, 55))
    d.rounded_rectangle([bx0, by, bx0 + max(10, (bx1 - bx0) * fr_), by + 10], 5, fill=GOLD + (255,))
    for c in CAPS:
        x = bx0 + (bx1 - bx0) * clamp((INI[c] - T_VOZ) / 60.0)
        pasado = el >= INI[c] - T_VOZ
        d.ellipse([x - 8, by - 3, x + 8, by + 13], fill=(GOLD if pasado else (70, 74, 96)) + (255,), outline=(255, 255, 255, 200), width=2)
    fr.alpha_composite(lay, (0, 326))

# ================= escenas =================
PPK_G = 84   # píxeles por km en el gancho y la portada

def contorno_punteado(d, x0, y0, x1, y1, col=(255, 255, 255, 230), w=5, seg=22, hueco=14):
    for (a, b) in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = int(L // (seg + hueco)) + 1
        for k in range(n):
            u0 = k * (seg + hueco) / L; u1 = min(1, (k * (seg + hueco) + seg) / L)
            if u0 >= 1:
                break
            d.line([(a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0), (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)], fill=col, width=w)

def comparacion(fr, lt, cx=W / 2, cy=975, ppk=PPK_G, t_caida=0.45, rotulos=True, t_rot=1.2, alfa_isla=0.80, salto=None):
    """La isla sobre la placa del Cercado (misma escala): casi la cubre. salto: la isla rebota sin desaparecer."""
    pl = cercado(ppk)
    pega(fr, pl, cx, cy)
    d = ImageDraw.Draw(fr)
    im = isla(ppk)
    if salto is not None:
        p = 1.0
        u = prog(lt, salto, 0.7); v = math.sin(math.pi * u) if 0 < u < 1 else 0.0
        pega(fr, im, cx, cy - 70 * v, 1.0 + 0.07 * v, a=alfa_isla)
        w_ = (lt - salto - 0.7) * 1.6
        if 0 < w_ < 1:
            r = 260 + 140 * w_
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, int(150 * (1 - w_))), width=6)
    else:
        p = 1.0 if t_caida < 0 else prog(lt, t_caida, 0.6)
        if p > 0:
            yoff = (1 - ease_out(p)) * -170
            sc = 1.16 - 0.16 * ease_back(p)
            pega(fr, im, cx, cy + yoff, sc, a=min(1.0, p * 2.2) * alfa_isla)
    h = pl.width / 2
    contorno_punteado(d, cx - h, cy - h, cx + h, cy + h, (255, 236, 190, 235), 5)
    if rotulos and not LIMPIO[0]:
        q = 1.0 if t_rot < 0 else ease_out(prog(lt, t_rot, 0.35))
        if q > 0:
            if p > 0.9:
                d.text((cx, cy - 10), 'NAURU ≈ 21 km²', font=font('mont', 44, 'ExtraBold'), fill=(255, 255, 255, int(255 * q)), anchor='mm', stroke_width=5, stroke_fill=(10, 40, 30, int(255 * q)))
            d.text((cx, cy + h + 42), 'CERCADO DE LIMA · 21,98 km²', font=font('mont', 36, 'ExtraBold'), fill=(255, 236, 190, int(255 * q)), anchor='mm', stroke_width=4, stroke_fill=(8, 8, 14, int(255 * q)))

@functools.lru_cache(maxsize=2)
def mini_isla_minada():
    im = isla(34, 1.0)
    return im

def tarjeta_adelanto(img, texto, w=250, h=250, fondo=(14, 18, 34)):
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 26, fill=fondo + (236,), outline=GOLD, width=3)
    k = min((w - 40) / img.width, (h - 86) / img.height)
    im2 = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.LANCZOS)
    t.alpha_composite(im2, (int(w / 2 - im2.width / 2), int(18 + (h - 86 - im2.height) / 2)))
    d.text((w / 2, h - 36), texto, font=font('mont', 30, 'ExtraBold'), fill=CREAM, anchor='mm')
    return t

def s_gancho(fr, lt, D):
    fr.alpha_composite(fondo_rejilla())
    z = 1.0 + 0.05 * ease_in_out(lt / D)
    tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    comparacion(tmp, lt, cy=975, t_caida=-1, t_rot=-1, salto=0.30)
    tmp = tmp.resize((int(W * z), int(H * z)), Image.BILINEAR).crop((int((W * z - W) / 2), int((975 * z - 975)), int((W * z - W) / 2) + W, int((975 * z - 975)) + H))
    fr.alpha_composite(tmp)
    if not LIMPIO[0]:
        d = ImageDraw.Draw(fr)
        f1 = font('anton', 84)
        d.text((W / 2, 540), '¿QUÉ PAÍS ES DEL TAMAÑO', font=f1, fill=AMAR, anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0))
        d.text((W / 2, 634), 'DEL CERCADO DE LIMA?', font=f1, fill=AMAR, anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0))
        # adelantos de lo que viene (se muestran, no solo se dicen)
        for k, (img, tx, xc, t0) in enumerate([(mini_isla_minada(), '80 % excavada', 165, 1.35), (cuna_img(), 'la bebé de 1932', 915, 1.85)]):
            q = eb(prog(lt, t0, 0.45))
            if q > 0:
                tj = tarjeta_adelanto(img, tx)
                pega(fr, tj, xc, 845 + 4 * math.sin(lt * 3 + k), 0.55 + 0.45 * q, sombra=True)

CAJA_CERCA = (118.0, -48.0, 214.0, 42.0)
def s_promesa(fr, lt, D):
    tf = D + 0.4
    ppd = 24
    base = mapa_pac(ppd, CAJA_CERCA)
    nx, ny = pac_xy(*NAURU_LL, ppd, CAJA_CERCA)
    z = 1.0 + 0.30 * ease_in_out(prog(lt, 0.0, tf + 0.3))
    vis_w, vis_h = W / z, H / z
    sx, sy = 560, 930
    x0 = clamp(nx - sx / z, 0, base.width - vis_w); y0 = clamp(ny - sy / z, 0, base.height - vis_h)
    fr.alpha_composite(base.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + vis_w, y0 + vis_h)))
    px, py = (nx - x0) * z, (ny - y0) * z
    d = ImageDraw.Draw(fr)
    ey = (pac_xy(150, 0.0, ppd, CAJA_CERCA)[1] - y0) * z
    for x in range(0, W, 40):
        d.line([(x, ey), (x + 22, ey)], fill=(255, 255, 255, 120), width=3)
    if not LIMPIO[0]:
        d.text((W - 40, ey - 22), 'LÍNEA ECUATORIAL', font=font('mont', 24, 'ExtraBold'), fill=(255, 255, 255, 170), anchor='rm')
    def lab(lo, la, tx, sz=30):
        x, y = pac_xy(lo, la, ppd, CAJA_CERCA); X, Y = (x - x0) * z, (y - y0) * z
        if -150 < X < W + 150 and 700 < Y < 1280 and not LIMPIO[0]:
            d.text((X, Y), tx, font=font('mont', sz, 'ExtraBold'), fill=(255, 250, 236), anchor='mm', stroke_width=5, stroke_fill=(30, 30, 40))
    lab(134, -24, 'AUSTRALIA', 36); lab(170.5, 9.5, 'ISLAS MARSHALL', 26); lab(178.5, -17.5, 'FIYI', 26); lab(176.5, 3.2, 'KIRIBATI', 24)
    k = (lt * 1.1) % 1.0
    r = 18 + 40 * k
    d.ellipse([px - r, py - r, px + r, py + r], outline=(255, 230, 120, int(230 * (1 - k))), width=5)
    pin(d, px, py, 22, (255, 196, 0))
    tn = T('promesa', 'nauru')
    q = ease_out(prog(lt, tn - 0.1, 0.35))
    if q > 0 and not LIMPIO[0]:
        d.text((px + 34, py + 30), 'NAURU', font=font('mont', 46, 'ExtraBold'), fill=(255, 255, 255, int(255 * q)), anchor='lm', stroke_width=5, stroke_fill=(20, 20, 30))
    titulo(fr, lt, 'SERIE · LOS 30 PAÍSES MÁS PEQUEÑOS', 'NAURU', t0=max(0.0, tn - 0.25), size=150)
    p = eb(prog(lt, tn + 0.15, 0.4))
    if p > 0 and not LIMPIO[0]:
        f1 = font('anton', int(150 * (0.6 + 0.4 * p))); f2 = font('anton', 70)
        w1 = tam('03', f1)[0]; x = W / 2 - (w1 + 10 + tam('/30', f2)[0]) / 2
        d.text((x, 1150), '03', font=f1, fill=AMAR, anchor='lm', stroke_width=5, stroke_fill=(10, 8, 6))
        d.text((x + w1 + 10, 1172), '/30', font=f2, fill=(230, 226, 220), anchor='lm', stroke_width=4, stroke_fill=(10, 8, 6))

@functools.lru_cache(maxsize=1)
def cuna_img():
    """Moisés con una bebé dormida (dibujo propio)."""
    S = 2; w, h = 560, 420
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(x, y):
        return (x * S, y * S)
    d.ellipse([*P(60, 150), *P(500, 400)], fill=(232, 210, 170))
    for k in range(9):
        d.arc([*P(60 + k * 4, 150 + k * 6), *P(500 - k * 4, 400 - k * 2)], 10, 170, fill=(196, 160, 110), width=3 * S)
    d.ellipse([*P(110, 190), *P(450, 330)], fill=(250, 240, 222))
    d.ellipse([*P(150, 160), *P(290, 290)], fill=(246, 206, 170))
    d.pieslice([*P(150, 150), *P(290, 280)], 180, 360, fill=(236, 186, 200))
    d.arc([*P(185, 220), *P(215, 236)], 20, 160, fill=(90, 60, 50), width=3 * S)
    d.arc([*P(228, 220), *P(258, 236)], 20, 160, fill=(90, 60, 50), width=3 * S)
    d.ellipse([*P(172, 238), *P(194, 254)], fill=(244, 170, 160))
    d.ellipse([*P(246, 238), *P(268, 254)], fill=(244, 170, 160))
    d.arc([*P(210, 246), *P(232, 262)], 20, 160, fill=(150, 80, 70), width=3 * S)
    d.rounded_rectangle([*P(250, 210), *P(470, 330)], 60 * S, fill=(244, 196, 210))
    for k in range(4):
        d.line([P(290 + k * 40, 222), P(270 + k * 40, 322)], fill=(250, 220, 230), width=4 * S)
    d.arc([*P(62, 130), *P(338, 420)], 182, 300, fill=(222, 196, 150), width=18 * S)   # toldo unido al borde
    d.arc([*P(70, 138), *P(330, 412)], 184, 298, fill=(240, 222, 186), width=6 * S)
    return im.resize((w, h), Image.LANCZOS)

def candado(d, cx, cy, s, col=GOLD):
    d.arc([cx - s * 0.55, cy - s * 1.25, cx + s * 0.55, cy - s * 0.15], 180, 360, fill=col, width=int(s * 0.22))
    d.line([(cx - s * 0.55, cy - s * 0.7), (cx - s * 0.55, cy - s * 0.2)], fill=col, width=int(s * 0.22))
    d.line([(cx + s * 0.55, cy - s * 0.7), (cx + s * 0.55, cy - s * 0.2)], fill=col, width=int(s * 0.22))
    d.rounded_rectangle([cx - s * 0.85, cy - s * 0.25, cx + s * 0.85, cy + s * 0.9], int(s * 0.18), fill=col)
    d.ellipse([cx - s * 0.14, cy + s * 0.12, cx + s * 0.14, cy + s * 0.4], fill=(40, 26, 12))

def s_reserva(fr, lt, D):
    fr.alpha_composite(fondo_sepia())
    polvo(fr, lt, 40)
    c = cuna_img()
    bl = 6 * (1 - ease_out(prog(lt, 0.3, 1.2))) + 3
    ci = c.filter(ImageFilter.GaussianBlur(bl))
    sc = 1.0 + 0.06 * ease_in_out(lt / D)
    brillo(fr, W / 2, 990, 230, (255, 210, 150), 0.35)
    pega(fr, ci, W / 2, 1000 + 6 * math.sin(lt * 2), sc, sombra=False)
    if not LIMPIO[0]:
        d = ImageDraw.Draw(fr)
        q = eb(prog(lt, 0.45, 0.4))
        if q > 0:
            candado(d, W / 2 + 250, 860, 58 * q)
        chip(fr, W / 2, 1236, 'TE LO CUENTO AL FINAL', lt, 0.7, fondo=ROJO, size=36)
    titulo(fr, lt, 'LO GUARDAMOS PARA EL FINAL', ['La bebé que', 'todo un pueblo celebró'], t0=0.05, size=96, acento=AMAR)

def s_tamano(fr, lt, D):
    fr.alpha_composite(fondo_rejilla())
    tc = T('tamano', 'cercado'); t21 = T('tamano', '21')
    ppk = 60
    z = 1.0 + 0.03 * ease_in_out(lt / D)
    a = ease_out(prog(lt, 0.05, 0.45))
    isl = isla(ppk); pl = cercado(ppk)
    yv = 870
    pega(fr, isl, 300, yv + (1 - a) * 40, z, a=a)
    b = ease_out(prog(lt, tc - 0.3, 0.45))
    if b > 0:
        pega(fr, pl, 760, yv + (1 - b) * 40, z, a=b)
    if not LIMPIO[0]:
        d = ImageDraw.Draw(fr)
        g1 = ease_out(prog(lt, t21 - 0.2, 0.35))
        if g1 > 0:
            d.text((300, 1095), 'NAURU', font=font('mont', 36, 'ExtraBold'), fill=(255, 255, 255, int(255 * g1)), anchor='mm')
            d.text((300, 1160), '≈ 21 km²', font=font('anton', 76), fill=(120, 226, 216, int(255 * g1)), anchor='mm', stroke_width=4, stroke_fill=(8, 8, 14, int(255 * g1)))
        if b > 0:
            d.text((760, 1095), 'CERCADO DE LIMA', font=font('mont', 36, 'ExtraBold'), fill=(255, 255, 255, int(255 * b)), anchor='mm')
            g2 = ease_out(prog(lt, tc + 0.4, 0.35))
            if g2 > 0:
                d.text((760, 1160), '21,98 km²', font=font('anton', 76), fill=(246, 206, 120, int(255 * g2)), anchor='mm', stroke_width=4, stroke_fill=(8, 8, 14, int(255 * g2)))
        d.text((530, yv), '≈', font=font('anton', 110), fill=(255, 255, 255, int(255 * b)), anchor='mm')
    titulo(fr, lt, 'A LA MISMA ESCALA', 'Casi iguales', t0=0.05, size=110)
    fuente(fr, 'ONU (Anuario Demográfico 2024): 21 km² · INEI: 21,98 km²', lt, 0.6, y=1240)

@functools.lru_cache(maxsize=1)
def escena_fosfato():
    """Costa de Nauru hacia 1906: meseta con pináculos, montones de fosfato, vagoneta y el mar."""
    S = 2; w, h = W, 760
    im = deg_v(w * S, h * S, [(0, (26, 54, 96)), (0.55, (92, 142, 186)), (1, (150, 190, 214))])
    d = ImageDraw.Draw(im)
    def P(x, y):
        return (x * S, y * S)
    d.rectangle([*P(0, 520), *P(w, h)], fill=(30, 110, 150))
    for k in range(10):
        d.line([P(0, 540 + k * 22), P(w, 540 + k * 22)], fill=(60, 140, 176), width=2 * S)
    d.polygon([P(0, 420), P(300, 400), P(520, 410), P(640, 430), P(700, 520), P(0, 520)], fill=(74, 120, 70))
    d.polygon([P(0, 470), P(600, 480), P(680, 520), P(0, 520)], fill=(236, 220, 172))
    rng = random.Random(3)
    for _ in range(90):                                                    # en 1906 la meseta era bosque
        x = rng.uniform(10, 640); y = rng.uniform(398, 452)
        r = rng.uniform(10, 20)
        d.ellipse([*P(x - r, y - r * 0.8), *P(x + r, y + r * 0.8)], fill=rng.choice([(52, 110, 58), (70, 136, 70), (60, 124, 64), (86, 150, 80)]))
    for x in (60, 150, 250, 470):
        d.line([P(x, 470), P(x + 8, 400)], fill=(110, 80, 50), width=6 * S)
        for a_ in range(0, 360, 60):
            d.line([P(x + 8, 400), P(x + 8 + 40 * math.cos(math.radians(a_)), 400 + 18 * math.sin(math.radians(a_)))], fill=(46, 120, 60), width=6 * S)
    for (x, r) in ((330, 46), (395, 34), (560, 40)):                      # montones de fosfato
        d.polygon([P(x - r * 1.4, 496), P(x + r * 1.4, 496), P(x, 496 - r)], fill=(226, 220, 204))
    d.line([P(300, 506), P(660, 506)], fill=(90, 70, 50), width=4 * S)    # rieles
    d.rectangle([*P(430, 474), *P(500, 500)], fill=(110, 86, 60))         # vagoneta
    d.ellipse([*P(436, 496), *P(452, 512)], fill=(50, 40, 30)); d.ellipse([*P(478, 496), *P(494, 512)], fill=(50, 40, 30))
    d.polygon([P(432, 474), P(498, 474), P(465, 456)], fill=(226, 220, 204))
    return im.resize((w, h), Image.LANCZOS)

def vapor(d, x, y, s=1.0):
    """Vapor de comienzos del siglo XX fondeado mar adentro: casco oscuro, una chimenea y dos mástiles."""
    d.polygon([(x - 180 * s, y), (x + 170 * s, y), (x + 140 * s, y + 46 * s), (x - 160 * s, y + 46 * s)], fill=(40, 38, 44))
    d.rectangle([x - 60 * s, y - 34 * s, x + 50 * s, y], fill=(232, 226, 212))
    d.rectangle([x - 12 * s, y - 92 * s, x + 12 * s, y - 34 * s], fill=(30, 30, 34))
    d.rectangle([x - 12 * s, y - 80 * s, x + 12 * s, y - 70 * s], fill=(200, 60, 50))
    for mx in (-130, 120):
        d.line([(x + mx * s, y), (x + mx * s, y - 130 * s)], fill=(60, 50, 40), width=max(2, int(5 * s)))

def barcaza(d, x, y, s=1.0):
    d.polygon([(x - 70 * s, y), (x + 70 * s, y), (x + 56 * s, y + 22 * s), (x - 56 * s, y + 22 * s)], fill=(96, 70, 46))
    d.polygon([(x - 50 * s, y), (x + 50 * s, y), (x, y - 30 * s)], fill=(226, 220, 204))

def s_fosfato(fr, lt, D):
    fr.alpha_composite(deg_v(W, H, [(0, (12, 22, 46)), (0.32, (22, 46, 84)), (0.6, (60, 110, 160)), (1, (16, 70, 104))]))
    esc = escena_fosfato()
    z = 1.0 + 0.05 * ease_in_out(lt / D)
    e2 = esc.resize((int(W * z), int(esc.height * z)), Image.BILINEAR)
    ox = int((W - e2.width) / 2 - 30 * lt / D); oy = 560
    fr.alpha_composite(e2, (ox, oy))
    d = ImageDraw.Draw(fr)
    vx = ox + 880 * z + 6 * math.sin(lt * 1.1); vy = oy + 500 * z + 5 * math.sin(lt * 1.7)
    vapor(d, vx, vy, 0.9)
    u = clamp(lt / (D + 0.5))
    barcaza(d, ox + (640 + 150 * u) * z, oy + 548 * z + 4 * math.sin(lt * 2.3), 0.9)
    fr.alpha_composite(banda_sup(), (0, 0))
    t19 = T('fosfato', '1906'); tf = T('fosfato', 'fosfato'); ta = T('fosfato', 'abono')
    if not LIMPIO[0]:
        etiqueta_sola(fr, lt, 'EMPIEZA LA MINERÍA DE FOSFATO', tf - 0.15)
        p = eb(prog(lt, t19 - 0.15, 0.45))
        if p > 0:
            f = font('anton', int(180 * (0.6 + 0.4 * p)))
            d.text((W / 2, 620), '1906', font=f, fill=AMAR, anchor='mm', stroke_width=7, stroke_fill=(10, 8, 6))
        chip(fr, W / 2, 1238, 'FOSFATO: MATERIA PRIMA DE ABONOS', lt, ta - 0.35, fondo=(46, 120, 70), size=34)
    fuente(fr, 'Oficina de Estadística de Nauru · RNZ', lt, 0.9, y=1160, hasta=ta - 0.45)

@functools.lru_cache(maxsize=1)
def moneda_img():
    S = 2; r = 40
    im = Image.new('RGBA', (r * 2 * S, r * 2 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, r * 2 * S - 1, r * 2 * S - 1], fill=(222, 168, 52), outline=(150, 104, 24), width=4 * S)
    d.ellipse([10 * S, 10 * S, (2 * r - 10) * S, (2 * r - 10) * S], outline=(250, 212, 120), width=3 * S)
    return im.resize((r * 2, r * 2), Image.LANCZOS)

def s_rico(fr, lt, D):
    fr.alpha_composite(fondo_rejilla())
    ppk = 60
    isl = isla(ppk)
    pega(fr, isl, W / 2, 925, 1.0 + 0.04 * lt / D)
    m = moneda_img(); rng = random.Random(8)
    for k in range(26):
        t0 = rng.uniform(-0.2, D)
        u = (lt - t0) / 1.3
        if 0 <= u <= 1:
            x = W / 2 + rng.uniform(-240, 240); y = 760 + 300 * ease_in_out(u)
            mm = m.rotate(rng.uniform(-30, 30) + 200 * u, resample=Image.BILINEAR)
            fr.alpha_composite(con_alfa(mm, 1 - max(0, u - 0.85) / 0.15), (int(x - 40), int(y - 40)))
    tr_ = T('rico', 'ricos')
    titulo(fr, lt, 'YA INDEPENDIENTE · AÑOS 70', ['Entre los más', 'ricos por habitante'], t0=0.05, size=100, acento=AMAR)
    fuente(fr, 'MIT Press Reader · Bibl. del Congreso de EE. UU.', lt, 0.5, y=1215, x=W / 2)

def s_hueco(fr, lt, D):
    fondo_mar(fr, lt + 20)
    ppk = 70
    t80 = T('hueco', '80'); tex = T('hueco', 'excavaron')
    mi = ease_in_out(prog(lt, t80 - 0.5, 1.5))
    isl = isla(ppk, mi)
    pega(fr, isl, W / 2, 925, 1.0 + 0.05 * ease_in_out(lt / D))
    if not LIMPIO[0]:
        d = ImageDraw.Draw(fr)
        v = int(round(80 * mi))
        p = ease_out(prog(lt, t80 - 0.5, 0.3))
        if p > 0:
            etiqueta_sola(fr, lt, 'DE LA ISLA, EXCAVADA', t80 - 0.5)
            d.text((W / 2, 625), f'{v} %', font=font('anton', 160), fill=(255, 255, 255), anchor='mm', stroke_width=8, stroke_fill=(10, 8, 6))
        chip(fr, W / 2, 1215, 'QUEDARON PINÁCULOS DE CALIZA', lt, t80 + 0.3, fondo=(90, 86, 80), size=34)
    if prog(lt, t80 - 0.5, 0.3) <= 0:
        titulo(fr, lt, 'EL PRECIO', 'La isla, excavada', t0=0.05, size=104)
    fuente(fr, 'Fuente: Te Ara (Nueva Zelanda)', lt, 0.05, y=1215, x=W / 2, hasta=t80 + 0.05)

@functools.lru_cache(maxsize=1)
def pergamino():
    S = 2; w, h = 820, 500
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], 26 * S, fill=(244, 232, 202), outline=(176, 140, 80), width=5 * S)
    rng = random.Random(2)
    for _ in range(500):
        x, y = rng.uniform(0, w * S), rng.uniform(0, h * S)
        d.point((x, y), fill=(220, 200, 160))
    return im.resize((w, h), Image.LANCZOS)

LINEAS_PREAMBULO = ['«Nosotros, el pueblo de Nauru,', 'reconocemos a Dios como el Señor', 'todopoderoso y eterno,', 'dador de todo bien…»']
def pergamino_con(h):
    im = pergamino().copy(); d = ImageDraw.Draw(im); w = im.width
    d.text((w / 2, 60), 'CONSTITUCIÓN DE NAURU', font=font('lora', 40, 'Bold'), fill=(70, 46, 20), anchor='mm')
    d.text((w / 2, 108), 'Preámbulo · 1968', font=font('lora', 30, 'SemiBold'), fill=(140, 100, 50), anchor='mm')
    d.line([(90, 140), (w - 90, 140)], fill=(176, 140, 80), width=2)
    if h > 0:                                   # resaltador bajo «reconocemos a Dios…»
        fL = font('lora', 40, 'SemiBold'); tw = tam(LINEAS_PREAMBULO[1], fL)[0]
        x0 = w / 2 - tw / 2 - 10
        d.rounded_rectangle([x0, 196 + 60 - 28, x0 + (tw + 20) * h, 196 + 60 + 28], 10, fill=(255, 214, 80))
    for k, l in enumerate(LINEAS_PREAMBULO):
        d.text((w / 2, 196 + k * 60), l, font=font('lora', 40, 'SemiBold'), fill=(56, 36, 16), anchor='mm')
    d.text((w / 2, 452), 'Constitución de Nauru (1968, rev. 2025) · Constitute Project', font=font('pop_m', 22), fill=(130, 100, 60), anchor='mm')
    d.text((w / 2, 478), 'traducción propia del original en inglés', font=font('pop_m', 20), fill=(150, 120, 80), anchor='mm')
    return im

def s_fe(fr, lt, D):
    fr.alpha_composite(fondo_sepia())
    brillo(fr, W / 2, 900, 380, (255, 224, 160), 0.30)
    polvo(fr, lt, 50, seed=9)
    a = ease_out(prog(lt, 0.0, 0.45))
    sc = 0.97 + 0.06 * ease_in_out(lt / D)
    tc = T('fe', 'constitución'); td = T('fe', 'dios')
    h = ease_out(prog(lt, td - 0.55, 0.6))
    pega(fr, pergamino_con(h), W / 2, 925 + (1 - a) * 40, sc, a=a)
    titulo(fr, lt, 'PREÁMBULO · CONSTITUCIÓN DE 1968', 'Reconoce a Dios', t0=max(0.05, tc - 0.5), size=104, col=CREAM)

def persona(d, x, y, s, col, brazos=0.0):
    """Figura simple de pie (y = pies). brazos: 0 abajo, 1 arriba."""
    w = max(2, int(9 * s))
    d.ellipse([x - 12 * s, y - 94 * s, x + 12 * s, y - 70 * s], fill=col)
    d.rounded_rectangle([x - 15 * s, y - 66 * s, x + 15 * s, y - 28 * s], int(9 * s), fill=col)
    for sg in (-1, 1):
        d.line([(x + sg * 7 * s, y - 32 * s), (x + sg * 8 * s, y - 4 * s)], fill=col, width=w)
        d.ellipse([x + sg * 8 * s - w / 2, y - 4 * s - w / 2, x + sg * 8 * s + w / 2, y - 4 * s + w / 2], fill=col)
        th = math.radians(18 + 140 * brazos)
        sx, sy = x + sg * 13 * s, y - 60 * s
        ex, ey = sx + sg * math.sin(th) * 32 * s, sy + math.cos(th) * 32 * s
        d.line([(sx, sy), (ex, ey)], fill=col, width=w)
        d.ellipse([ex - w / 2, ey - w / 2, ex + w / 2, ey + w / 2], fill=col)

def s_bebe(fr, lt, D):
    fr.alpha_composite(fondo_sepia())
    polvo(fr, lt, 40, seed=4)
    te = T('bebe', 'epidemias'); tm = T('bebe', 'menos'); tmin = T('bebe', 'mínimo')
    sal = ease_in_out(prog(lt, te - 0.6, 0.5))
    if sal < 1:
        brillo(fr, W / 2, 990, 230, (255, 210, 150), 0.32 * (1 - sal))
        pega(fr, cuna_img().filter(ImageFilter.GaussianBlur(2)), W / 2, 990 + 6 * math.sin(lt * 2), 1.0 + 0.05 * lt / D, a=1 - sal, sombra=False)
    d = ImageDraw.Draw(fr)
    # 15 figuras: cada una = 100 personas; la última, vacía (eran «menos de 1 500»)
    cols, x0, y0, px, py = 5, 220, 860, 160, 122
    for k in range(15):
        i, j = k % cols, k // cols
        x = x0 + i * px; y = y0 + j * py
        a = ease_out(prog(lt, te - 0.3 + k * 0.05, 0.3))
        if a <= 0:
            continue
        if k == 14:
            lat = 0.5 + 0.5 * math.sin(lt * 5.0)
            brillo(fr, x, y - 48, 46, (255, 214, 120), 0.18 + 0.22 * lat * a)
            persona(d, x, y + (1 - a) * 20, 1.0, (84, 70, 56))
            d.rounded_rectangle([x - 26 - 3 * lat, y - 100 - 3 * lat, x + 26 + 3 * lat, y + 6 + 3 * lat], 10, outline=(255, 214, 120, int(220 * a)), width=3)
            d.text((x, y - 48), '?', font=font('lora', 44, 'Bold'), fill=(255, 214, 120, int(255 * a)), anchor='mm')
        else:
            persona(d, x, y + (1 - a) * 20, 1.0, GOLD)
    if not LIMPIO[0]:
        q = ease_out(prog(lt, tmin - 0.25, 0.4))
        if q > 0:
            yl = 1132
            for x in range(110, 980, 34):
                d.line([(x, yl), (x + 18, yl)], fill=(255, 214, 0, int(255 * q)), width=5)
            d.text((W / 2, yl + 36), 'MÍNIMO PARA SOBREVIVIR, SEGÚN CREÍAN: 1 500', font=font('mont', 30, 'ExtraBold'), fill=(255, 226, 120, int(255 * q)), anchor='mm', stroke_width=3, stroke_fill=(20, 12, 6))
        chip(fr, W / 2, 1238, 'cada figura = 100 personas', lt, te - 0.1, fondo=(70, 50, 30), size=28)
    if lt < tm - 0.2:
        titulo(fr, lt, 'AHORA SÍ', 'La bebé', t0=0.02, size=122)
    else:
        titulo(fr, lt - tm + 0.2, 'TRAS VARIAS EPIDEMIAS', ['Menos de', '1 500 nauruanos'], t0=0.0, size=100, acento=AMAR)

@functools.lru_cache(maxsize=1)
def calendario_img():
    S = 2; w, h = 360, 380
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 20 * S, w * S - 1, h * S - 1], 26 * S, fill=(250, 246, 236), outline=(180, 160, 130), width=4 * S)
    d.rounded_rectangle([0, 20 * S, w * S - 1, 110 * S], 26 * S, fill=(200, 48, 48))
    d.rectangle([0, 80 * S, w * S - 1, 110 * S], fill=(200, 48, 48))
    for x in (90, 270):
        d.rounded_rectangle([(x - 10) * S, 0, (x + 10) * S, 46 * S], 8 * S, fill=(120, 110, 100))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((w / 2, 72), 'OCTUBRE', font=font('mont', 40, 'ExtraBold'), fill=(255, 255, 255), anchor='mm')
    d.text((w / 2, 222), '26', font=font('anton', 170), fill=(60, 40, 30), anchor='mm')
    d.text((w / 2, 336), '1932', font=font('mont', 44, 'ExtraBold'), fill=(150, 60, 50), anchor='mm')
    return im

def s_nace(fr, lt, D):
    fr.alpha_composite(fondo_sepia())
    polvo(fr, lt + 7, 46, seed=6)
    t26 = T('nace', '26'); tn = T('nace', 'nació'); tei = T('nace', 'eidagaruwo'); tv = T('nace', 'llegaron')
    a = eb(prog(lt, t26 - 0.25, 0.45))
    salida = ease_in_out(prog(lt, tn - 0.3, 0.5))
    if a > 0:
        cal = calendario_img()
        x = W / 2 - 270 * salida; y = 930 - 110 * salida; sc = (0.7 + 0.3 * a) * (1 - 0.40 * salida) * (1 + 0.08 * ease_in_out(prog(lt, t26, tn - t26)))
        pega(fr, cal, x, y, sc)
    b = ease_out(prog(lt, tn - 0.1, 0.5))
    if b > 0:
        brillo(fr, W / 2 + 110, 960, 220, (255, 214, 140), 0.35 * b)
        cu = cuna_img()
        pega(fr, cu, W / 2 + 110, 955 + (1 - b) * 40 + 5 * math.sin(lt * 2.2), 0.9, a=b)
        if not LIMPIO[0]:
            q = ease_out(prog(lt, tei - 0.1, 0.35))
            if q > 0:
                d = ImageDraw.Draw(fr)
                d.text((W / 2 + 110, 1180), 'EIDAGARUWO', font=font('lora', 60, 'Bold'), fill=AMAR + (int(255 * q),), anchor='mm', stroke_width=4, stroke_fill=(20, 12, 6, int(255 * q)))
    if not LIMPIO[0]:
        g = prog(lt, tv - 0.2, 0.9)
        if g > 0:
            v = 1499 if g < 0.6 else 1500
            col = (255, 255, 255) if v == 1499 else AMAR
            sc_ = 1.0 + (0.16 * math.sin(math.pi * clamp((g - 0.6) / 0.4)) if v == 1500 else 0)
            etiqueta_sola(fr, 1, 'LLEGARON A 1 500 NAURUANOS', 0)
            ImageDraw.Draw(fr).text((W / 2, 625), f'{v // 1000} {v % 1000:03d}', font=font('anton', int(150 * sc_)), fill=col, anchor='mm', stroke_width=7, stroke_fill=(10, 8, 6))
        else:
            titulo(fr, lt, 'EL DÍA QUE NACIÓ', '26 de octubre de 1932', t0=max(0.05, t26 - 0.4), size=86)
    fuente(fr, 'PINA (2025) · Nauru Bulletin (2017)', lt, t26, y=1160, hasta=tn - 0.2)

def bandera_nauru(d, x, y, w, h):
    """Bandera de Nauru: azul, franja amarilla (el ecuador) y estrella blanca de 12 puntas (las 12 tribus)."""
    d.rectangle([x, y, x + w, y + h], fill=(0, 43, 127))
    d.rectangle([x, y + h * 0.455, x + w, y + h * 0.545], fill=(255, 196, 0))
    cx, cy, R, r = x + w * 0.25, y + h * 0.77, h * 0.16, h * 0.085
    pts = []
    for k in range(24):
        a = math.pi / 2 + k * math.pi / 12
        rr = R if k % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy - rr * math.sin(a)))
    d.polygon(pts, fill=(255, 255, 255))

def s_angam(fr, lt, D):
    fr.alpha_composite(deg_v(W, H, [(0, (30, 30, 70)), (0.45, (190, 104, 80)), (0.7, (240, 170, 100)), (1, (60, 40, 40))]))
    d = ImageDraw.Draw(fr)
    d.line([(0, 772), (W, 772)], fill=(90, 60, 40), width=4)
    for k in range(9):
        x = 40 + k * 122; y = 776 + 18 * math.sin(k * 0.9)
        sw = 6 * math.sin(lt * 3 + k)
        if k % 3 == 1:
            bandera_nauru(d, x - 46, y, 92, 56)
        else:
            col = [(255, 196, 0), (255, 255, 255), (0, 43, 127)][k % 3]
            d.polygon([(x - 34, y), (x + 34, y), (x + sw, y + 70)], fill=col)
    d.rectangle([0, 1150, W, H], fill=(70, 44, 30))
    for x in (90, 990):
        d.line([(x, 1150), (x + 12, 900)], fill=(70, 46, 26), width=16)
        for a_ in range(0, 360, 45):
            d.line([(x + 12, 900), (x + 12 + 110 * math.cos(math.radians(a_ + 8 * math.sin(lt * 2))), 900 + 46 * math.sin(math.radians(a_)))], fill=(30, 86, 46), width=14)
    rng = random.Random(21)
    for k in range(11):
        x = 140 + k * 82 + rng.uniform(-10, 10)
        salto = abs(math.sin(lt * 3.2 + k * 0.7)) * 24
        persona(d, x, 1140 - salto, 1.25 + rng.uniform(-0.1, 0.1), (28, 20, 18), brazos=0.55 + 0.45 * math.sin(lt * 3.2 + k))
    for k in range(60):
        u = (lt * 0.4 + rng.random()) % 1.0
        x = rng.uniform(0, W) + 30 * math.sin(lt * 2 + k); y = 790 + u * 600
        c = rng.choice([(255, 196, 0), (255, 255, 255), (60, 110, 220)])
        d.rectangle([x, y, x + 10, y + 16], fill=c)
    tfe = T('angam', 'festejan'); tf = T('angam', 'feriado')
    titulo(fr, lt, 'FERIADO NACIONAL · 26 DE OCTUBRE', 'Día Angam', t0=0.05, size=128, col=CREAM)
    if not LIMPIO[0]:
        chip(fr, W / 2, 1238, 'ANGAM: JÚBILO, TRIUNFO, VOLVER A CASA', lt, tfe - 0.1, fondo=(0, 43, 127), size=30)
    fuente(fr, 'PINA, 28-10-2025 · Gaceta de Nauru', lt, 0.3, y=1160, hasta=tfe - 0.3)

def s_hoy(fr, lt, D):
    fr.alpha_composite(fondo_rejilla())
    t11 = T('hoy', '11'); tp = T('hoy', 'personas'); tc_ = T('hoy', '2021')
    n_tot = 117                                          # 11 680 / 100 ≈ 117 figuras
    cols = 13; s = 0.48; paso = (70, 52)
    x0 = W / 2 - (cols - 1) * paso[0] / 2; y0 = 756
    g = ease_in_out(prog(lt, tc_ - 0.1, t11 + 0.6 - tc_))
    n_vis = 15 + int(round((n_tot - 15) * g))
    d = ImageDraw.Draw(fr)
    for k in range(n_vis):
        i, j = k % cols, k // cols
        persona(d, x0 + i * paso[0], y0 + j * paso[1], s, GOLD if k < 15 else CREAM)
    if not LIMPIO[0]:
        v = int(round(1500 + (11680 - 1500) * g))
        etiqueta_sola(fr, lt, 'CENSO 2021 · ESTADÍSTICA DE NAURU', 0.05)
        d.text((W / 2, 625), f'{v // 1000} {v % 1000:03d}', font=font('anton', 160), fill=(255, 255, 255), anchor='mm', stroke_width=7, stroke_fill=(10, 8, 6))
        chip(fr, W / 2, 1222, 'en dorado, los 1 500 de 1932 · cada figura = 100', lt, 0.15, fondo=(70, 50, 30), size=26)

def cara(d, x, y, s, piel=(246, 214, 180)):
    d.ellipse([x - 3.4 * s, y - 1.5 * s, x - 1.0 * s, y + 0.9 * s], fill=(60, 40, 30))
    d.ellipse([x + 1.0 * s, y - 1.5 * s, x + 3.4 * s, y + 0.9 * s], fill=(60, 40, 30))
    d.arc([x - 3.2 * s, y + 0.2 * s, x + 3.2 * s, y + 4.6 * s], 20, 160, fill=(150, 70, 60), width=max(2, int(0.9 * s)))

def familia(d, x, y, s, t):
    """Papá y mamá (con la bebé en brazos), con caras amables, y un corazón que late."""
    piel = (238, 196, 160)
    # papá
    px = x - 90 * s
    d.ellipse([px - 13 * s, y - 96 * s, px + 13 * s, y - 70 * s], fill=piel)
    d.chord([px - 14 * s, y - 100 * s, px + 14 * s, y - 80 * s], 180, 360, fill=(70, 50, 36))
    d.rounded_rectangle([px - 17 * s, y - 68 * s, px + 17 * s, y - 26 * s], int(9 * s), fill=(54, 84, 140))
    for sg in (-1, 1):
        d.line([(px + sg * 7 * s, y - 30 * s), (px + sg * 8 * s, y - 2 * s)], fill=(50, 50, 60), width=int(9 * s))
        d.line([(px + sg * 15 * s, y - 62 * s), (px + sg * 22 * s, y - 34 * s)], fill=(54, 84, 140), width=int(8 * s))
    cara(d, px, y - 84 * s, 2.0 * s / 1.6 * 1.6)
    # mamá con vestido y pelo largo
    mx = x + 60 * s
    d.ellipse([mx - 16 * s, y - 100 * s, mx + 16 * s, y - 56 * s], fill=(90, 56, 36))
    d.ellipse([mx - 12 * s, y - 94 * s, mx + 12 * s, y - 70 * s], fill=piel)
    d.polygon([(mx - 14 * s, y - 66 * s), (mx + 14 * s, y - 66 * s), (mx + 26 * s, y - 6 * s), (mx - 26 * s, y - 6 * s)], fill=(196, 90, 110))
    for sg in (-1, 1):
        d.line([(mx + sg * 7 * s, y - 8 * s), (mx + sg * 8 * s, y - 1 * s)], fill=piel, width=int(7 * s))
    cara(d, mx, y - 83 * s, 2.0 * s)
    # bebé en brazos
    bx, by = mx - 4 * s, y - 50 * s
    d.ellipse([bx - 22 * s, by - 11 * s, bx + 20 * s, by + 12 * s], fill=(250, 226, 236))
    d.ellipse([bx - 24 * s, by - 13 * s, bx - 6 * s, by + 5 * s], fill=(246, 214, 180))
    d.line([(mx - 14 * s, y - 60 * s), (bx + 14 * s, by + 8 * s)], fill=(196, 90, 110), width=int(7 * s))
    # corazón que late y sube
    for k in range(3):
        u = ((t * 0.45) + k / 3) % 1.0
        hs = (14 + 8 * (1 - u)) * s * (1 + 0.08 * math.sin(t * 5 + k)); hx = x - 20 * s + 30 * s * math.sin(k * 2.1 + t); hy = y - 140 * s - 90 * s * u
        col = (230, 70, 90)
        d.ellipse([hx - hs, hy - hs * 0.8, hx, hy + hs * 0.2], fill=col)
        d.ellipse([hx, hy - hs * 0.8, hx + hs, hy + hs * 0.2], fill=col)
        d.polygon([(hx - hs * 0.98, hy - hs * 0.1), (hx + hs * 0.98, hy - hs * 0.1), (hx, hy + hs * 1.05)], fill=col)

def s_pregunta(fr, lt, D):
    fr.alpha_composite(fondo_sepia())
    polvo(fr, lt, 40, seed=12)
    d = ImageDraw.Draw(fr)
    a = ease_out(prog(lt, 0.1, 0.4))
    brillo(fr, W / 2, 960, 260, (255, 214, 150), 0.30)
    sway = 3 * math.sin(lt * 2.0)
    familia(d, W / 2 + sway, 1110 + (1 - a) * 30, 2.3, lt)
    q = eb(prog(lt, 0.35, 0.45))
    if q > 0 and not LIMPIO[0]:
        wig = 1 + 0.06 * math.sin(lt * 6) * prog(lt, 1.6, 0.3)
        bx, by, bw, bh = W / 2 + 270, 800, 190 * q * wig, 130 * q * wig
        d.rounded_rectangle([bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2], int(30 * q), fill=(255, 255, 255))
        d.polygon([(bx - 40 * q, by + bh / 2 - 4), (bx - 10 * q, by + bh / 2 - 4), (bx - 60 * q, by + bh / 2 + 40 * q)], fill=(255, 255, 255))
        d.text((bx, by), '?', font=font('lora', max(10, int(110 * q)), 'Bold'), fill=(200, 60, 60), anchor='mm')
    titulo(fr, lt, 'CUÉNTANOS EN LOS COMENTARIOS', ['¿Qué nacimiento', 'celebrarías tú?'], t0=0.05, size=96, acento=AMAR)

def avion(d, x, y, s, ang, col=(255, 255, 255)):
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py):
        return (x + px * ca - py * sa, y + px * sa + py * ca)
    d.polygon([R(40 * s, 0), R(-30 * s, -26 * s), R(-14 * s, 0)], fill=col)
    d.polygon([R(40 * s, 0), R(-30 * s, 26 * s), R(-14 * s, 0)], fill=_mix(col, (180, 190, 210), 0.5))

def s_envia(fr, lt, D):
    ppd = 6.4
    base = mapa_pac(ppd, CAJA_ENVIA)
    sc = W / base.width
    mp = base.resize((W, int(base.height * sc)), Image.LANCZOS)
    fr.alpha_composite(deg_v(W, H, [(0, (16, 54, 92)), (1, (12, 40, 70))]))
    y_map = 740
    fr.alpha_composite(mp, (0, y_map))
    nx, ny = pac_xy(*NAURU_LL, ppd, CAJA_ENVIA); lx, ly = pac_xy(*LIMA_LL, ppd, CAJA_ENVIA)
    nx, ny, lx, ly = nx * sc, ny * sc + y_map, lx * sc, ly * sc + y_map
    d = ImageDraw.Draw(fr)
    pin(d, nx, ny, 16, (255, 196, 0)); pin(d, lx, ly, 16, (226, 50, 50))
    if not LIMPIO[0]:
        d.text((nx, ny + 34), 'NAURU', font=font('mont', 32, 'ExtraBold'), fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(20, 20, 30))
        d.text((lx - 10, ly + 34), 'LIMA', font=font('mont', 32, 'ExtraBold'), fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(20, 20, 30))
    u = ease_in_out(prog(lt, 0.2, D - 0.2))
    def curva(v):
        x = nx + (lx - nx) * v; y = ny + (ly - ny) * v - 240 * math.sin(math.pi * v)
        return x, y
    for k in range(int(u * 60)):
        x, y = curva(k / 60)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 255, 255, 200))
    x, y = curva(u); x2, y2 = curva(min(1, u + 0.01))
    avion(d, x, y, 1.3, math.atan2(y2 - y, x2 - x + 1e-6))
    titulo(fr, lt, 'A QUIEN ESTÁ ESPERANDO UN BEBÉ', 'Envíaselo', t0=0.05, size=150, col=AMAR)

def s_siguenos(fr, lt, D):
    fr.alpha_composite(fondo_rejilla())
    d = ImageDraw.Draw(fr)
    x0, y0, sw = 75, 840, 31
    for k in range(30):
        x = x0 + k * sw
        if k < 3:
            col = GOLD
        elif k == 3:
            col = _mix((70, 66, 76), (240, 232, 214), 0.5 + 0.5 * math.sin(lt * 8))
        else:
            col = (70, 66, 76)
        d.rounded_rectangle([x, y0, x + sw - 6, y0 + 70], 7, fill=col)
    for k, nom in enumerate(['01 · Vaticano', '02 · Mónaco', '03 · Nauru']):
        a = ease_out(prog(lt, 0.1 + k * 0.25, 0.3))
        check(d, x0 + 30, y0 + 130 + k * 70, 26, GOLD)
        d.text((x0 + 64, y0 + 130 + k * 70), nom, font=font('mont', 40, 'ExtraBold'), fill=CREAM + (int(255 * a),), anchor='lm')
    tn = T('siguenos', 'número')
    q = ease_out(prog(lt, tn - 0.25, 0.35))
    if q > 0:
        d.text((x0 + 64, y0 + 340), '04 · ¿Cuál será?', font=font('mont', 40, 'ExtraBold'), fill=AMAR + (int(255 * q),), anchor='lm')
    pul = 1 + 0.04 * max(0, math.sin(lt * 5.2))
    titulo(fr, lt, 'NO TE PIERDAS EL N.° 4', 'Síguenos', t0=0.05, size=int(146 * pul), col=CREAM)

ESC = {'gancho': s_gancho, 'promesa': s_promesa, 'reserva': s_reserva, 'tamano': s_tamano, 'fosfato': s_fosfato, 'rico': s_rico,
       'hueco': s_hueco, 'fe': s_fe, 'bebe': s_bebe, 'nace': s_nace, 'angam': s_angam, 'hoy': s_hoy, 'pregunta': s_pregunta,
       'envia': s_envia, 'siguenos': s_siguenos}


# ================= placa final =================
CARICATURA = '/root/.claude/skills/synced/82406a01-eb10-4cd4-bc26-3ab3e8498ce7_53d1d713-efba-4c7a-b572-31294ca2ecb9/videos-3d-nudos/motor/fran.png'
@functools.lru_cache(maxsize=2)
def caricatura(alto):
    im = Image.open(CARICATURA).convert('RGBA'); im = im.crop(im.getbbox())
    k = alto / im.height
    return im.resize((int(im.width * k), alto), Image.LANCZOS)

@functools.lru_cache(maxsize=1)
def placa_base():
    im = Image.new('RGBA', (W, H), BROWN + (255,))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse([W / 2 - 420, 420, W / 2 + 420, 1240], fill=(120, 78, 34, 70))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    d = ImageDraw.Draw(im)
    d.text((W / 2, 400), '¿Quieres más historias así?', font=font('mont', 54, 'ExtraBold'), fill=CREAM, anchor='mm')
    s_ = simbolo(230)
    im.alpha_composite(s_, (int(W / 2 - 150 - s_.width / 2), 520))
    fr_ = caricatura(330)
    sh = sombra_de(fr_, 10, 120); im.alpha_composite(sh, (int(W / 2 + 150 - sh.width / 2 + 6), 452 - 20 + 10))
    im.alpha_composite(fr_, (int(W / 2 + 150 - fr_.width / 2), 452))
    d.text((W / 2, 850), 'Nudos de la Historia', font=font('lora', 84, 'SemiBold'), fill=CREAM, anchor='mm')
    d.text((W / 2, 1030), 'Síguenos en', font=font('pop_m', 38), fill=CREAM, anchor='mm')
    d.text((W / 2, 1090), 'Facebook: Nudos de la Historia', font=font('pop_b', 36), fill=CREAM, anchor='mm')
    d.text((W / 2, 1145), 'Instagram y TikTok: @nudosdelahistoria', font=font('pop_b', 36), fill=GOLD, anchor='mm')
    d.text((W / 2, 1200), 'YouTube: @nudosdelahistoria.oficial', font=font('pop_b', 36), fill=GOLD, anchor='mm')
    return im

def placa(fr, lt):
    z = 1.0 + 0.04 * ease_in_out(lt / 5.0)
    b = placa_base().copy()
    tf = INI['firma'] + t_pal('firma', 'con') - (INI['firma'] - 0.1)
    q = ease_out(prog(lt, tf - 0.1, 0.4))
    if q > 0:
        ImageDraw.Draw(b).text((W / 2, 945), 'con Francisco Aspillaga', font=font('lora', 56, 'SemiBold'), fill=(246, 196, 84, int(255 * q)), anchor='mm')
    b2 = b.resize((int(W * z), int(H * z)), Image.BILINEAR)
    b = b2.crop(((b2.width - W) // 2, (b2.height - H) // 2, (b2.width - W) // 2 + W, (b2.height - H) // 2 + H))
    a = ease_out(prog(lt, 0, 0.3))
    if a < 1:
        b.putalpha(int(255 * a))
    fr.alpha_composite(b)

# ================= portada =================
@functools.lru_cache(maxsize=1)
def sello():
    pm = pildora_marca(); k = 430 / pm.width
    return pm.resize((430, int(pm.height * k)), Image.LANCZOS)

@functools.lru_cache(maxsize=1)
def chip_serie():
    f = font('mont', 28, 'ExtraBold'); tx = 'SERIE · 03/30'; tw = tam(tx, f)[0]
    im = Image.new('RGBA', (tw + 44, 58), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, tw + 43, 57], 29, fill=(22, 18, 16, 205), outline=GOLD, width=2)
    d.text(((tw + 44) / 2, 30), tx, font=f, fill=CREAM, anchor='mm')
    return im

@functools.lru_cache(maxsize=1)
def portada():
    fr = fondo_rejilla().copy()
    comparacion(fr, 10, cy=1000, t_rot=-1, rotulos=False)
    d = ImageDraw.Draw(fr)
    f1 = font('anton', 100)
    d.text((W / 2, 452), '¿QUÉ PAÍS ES DEL TAMAÑO', font=f1, fill=AMAR, anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
    d.text((W / 2, 562), 'DEL CERCADO DE LIMA?', font=f1, fill=AMAR, anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
    # píldora del cronómetro (molde 4)
    x0, x1, y0, y1 = W / 2 - 290, W / 2 + 290, 628, 704
    d.rounded_rectangle([x0, y0, x1, y1], 38, fill=(10, 14, 28, 240), outline=GOLD, width=3)
    cx, cy, r = x0 + 50, (y0 + y1) / 2 + 3, 22
    d.rectangle([cx - 7, cy - r - 11, cx + 7, cy - r - 3], fill=CREAM)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CREAM, width=5)
    d.line([(cx, cy), (cx + 12, cy - 10)], fill=(255, 255, 255), width=4)
    d.text((x0 + 96, (y0 + y1) / 2 + 2), 'NAURU EN 60 SEGUNDOS', font=font('mont', 34, 'ExtraBold'), fill=CREAM, anchor='lm')
    d.text((W / 2, 1000 - 10), 'NAURU ≈ 21 km²', font=font('mont', 44, 'ExtraBold'), fill=(255, 255, 255), anchor='mm', stroke_width=5, stroke_fill=(10, 40, 30))
    h = cercado(PPK_G).width / 2
    d.text((W / 2, 1000 + h + 42), 'CERCADO DE LIMA · 21,98 km²', font=font('mont', 36, 'ExtraBold'), fill=(255, 236, 190), anchor='mm', stroke_width=4, stroke_fill=(8, 8, 14))
    d.text((W / 2, 1376), 'NAURU, UN PAÍS ENTERO', font=font('mont', 52, 'ExtraBold'), fill=CREAM, anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    d.rounded_rectangle([W / 2 - 170, 1436, W / 2 + 170, 1502], 33, fill=(200, 40, 48))
    d.text((W / 2, 1470), 'SERIE · 03/30', font=font('mont', 38, 'ExtraBold'), fill=(255, 255, 255), anchor='mm')
    fr.alpha_composite(sello(), (48, 262))
    return fr

# ================= cuadro =================
def escena_en(t):
    act = None
    for i in IDS:
        if i in ESC and t >= INI[i] - LEAD:
            act = i
    return act

def dibuja_escena(fr, act, t):
    ESC[act](fr, t - (INI[act] - LEAD), DUR[act] + LEAD)

def guardalo(fr, t):
    tg = INI['fe'] + 0.5; tf = FIN['fe'] + 0.1
    if tg <= t <= tf:
        a = min(ease_out(prog(t, tg, 0.3)), 1 - prog(t, tf - 0.25, 0.25))
        lay = Image.new('RGBA', (W, 140), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        tx = 'Guárdalo para tu próxima trivia de países'
        f = font('mont', 34, 'ExtraBold'); tw = tam(tx, f)[0]
        x0 = 510 - (tw + 104) / 2
        ld.rounded_rectangle([x0, 30, x0 + tw + 104, 108], 39, fill=(52, 40, 22, 242), outline=GOLD, width=3)
        s_ = 28; mx, my = x0 + 30, 47
        ld.polygon([(mx, my), (mx + s_, my), (mx + s_, my + 1.3 * s_), (mx + s_ / 2, my + 0.95 * s_), (mx, my + 1.3 * s_)], fill=GOLD)
        ld.text((x0 + 76, 69), tx, font=f, fill=CREAM, anchor='lm')
        lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
        fr.alpha_composite(lay, (0, 1168))

def cuadro(n, limpio=False):
    t = n / FPS
    if t < 0.30 and not limpio:
        return portada().convert('RGB')
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    if t >= INI['firma'] - 0.1:
        prev = escena_en(INI['firma'] - 0.2)
        dibuja_escena(fr, prev, INI['firma'] - 0.2)
        placa(fr, t - (INI['firma'] - 0.1))
        return fr.convert('RGB')
    act = escena_en(t)
    DIFERIDOS.clear(); DIFERIR[0] = not limpio
    dibuja_escena(fr, act, t)
    DIFERIR[0] = False
    k = IDS.index(act)
    lt = t - (INI[act] - LEAD)
    if k > 0 and lt < 0.22:
        prev = IDS[k - 1]
        f2 = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        dibuja_escena(f2, prev, INI[act] - LEAD - 0.01)
        a = 1 - ease_in_out(lt / 0.22)
        f2.putalpha(int(255 * a))
        fr.alpha_composite(f2)
    if not limpio:
        fr.alpha_composite(banda_img(), (0, 1160))
        for fn in DIFERIDOS:
            fn(fr)
        DIFERIDOS.clear()
        guardalo(fr, t)
        fr.alpha_composite(sello(), (48, 240))
        cs = chip_serie(); fr.alpha_composite(cs, (W - cs.width - 48, 250))
        hud(fr, t)
        subtitulos(fr, t)
    return fr.convert('RGB')

def cuadro_limpio(t):
    LIMPIO[0] = True
    try:
        return cuadro(int(round(t * FPS)), limpio=True)
    finally:
        LIMPIO[0] = False

# ================= audio =================
SR = 48000
def tono(f, dur, vol, dec=6.0, arm=(1, 0.35, 0.12)):
    t = np.arange(int(dur * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(arm))
    env = np.minimum(1, t / 0.008) * np.exp(-dec * t)
    return (vol * s * env).astype(np.float32)

def whoosh(vol=0.12, dur=0.45):
    rng = np.random.default_rng(7); n = int(dur * SR)
    x = rng.standard_normal(n).astype(np.float32)
    x = np.convolve(x, np.ones(40) / 40, mode='same')
    env = np.sin(np.pi * np.arange(n) / n) ** 2
    return (vol * 4 * x * env).astype(np.float32)

def pop(vol=0.16):
    t = np.arange(int(0.12 * SR)) / SR; f = 500 + 1400 * t / 0.12
    return (vol * np.exp(-28 * t) * np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32)

def ding(vol=0.13):
    return tono(1318.5, 1.1, vol, 4.5, (1, 0.5, 0.2)) + tono(1975.5, 1.1, vol * 0.5, 5.0)

def tic(vol=0.05):
    t = np.arange(int(0.05 * SR)) / SR
    return (vol * np.sin(2 * np.pi * 2400 * t) * np.exp(-90 * t)).astype(np.float32)

def musica(n):
    """Colchón cálido en La mayor (I–V–vi–IV) con punteo suave tipo ukelele, 96 bpm."""
    t_ = np.arange(n) / SR; out = np.zeros(n, dtype=np.float32)
    acordes = [[57, 61, 64, 69], [52, 56, 59, 64], [54, 57, 61, 66], [50, 54, 57, 62]]
    lc = 60 / 96 * 4
    for k in range(int(n / SR / lc) + 2):
        s0 = int(k * lc * SR); s1 = min(n, int((k + 1) * lc * SR + 1.2 * SR))
        if s0 >= n:
            break
        tt = np.arange(s1 - s0) / SR
        env = np.minimum(1, tt / 0.9) * np.clip((lc + 1.2 - tt) / 1.2, 0, 1)
        for midi in acordes[k % 4]:
            f = 440 * 2 ** ((midi - 69) / 12)
            out[s0:s1] += (0.042 * env * (np.sin(2 * np.pi * f * tt) + 0.22 * np.sin(2 * np.pi * 2.003 * f * tt))).astype(np.float32)
        notas = [acordes[k % 4][0] + 12, acordes[k % 4][2] + 12, acordes[k % 4][3] + 12, acordes[k % 4][1] + 12,
                 acordes[k % 4][2] + 12, acordes[k % 4][3] + 12, acordes[k % 4][1] + 24, acordes[k % 4][2] + 12]
        paso = 60 / 96 / 2
        for j in range(int(lc / paso)):
            ts = s0 + int(j * paso * SR)
            if ts >= n:
                break
            nota = tono(440 * 2 ** ((notas[j % 8] - 69) / 12), 0.45, 0.055 if j % 2 == 0 else 0.035, 9.5, (1, 0.42, 0.18, 0.06))
            e = min(n, ts + len(nota)); out[ts:e] += nota[:e - ts]
    y = np.zeros_like(out); a = 0.14
    for i in range(1, len(out)):
        y[i] = y[i - 1] + a * (out[i] - y[i - 1])
    return y

def mezcla(dst):
    n = int(TOTAL * SR) + SR // 2
    voz = np.zeros(n, dtype=np.float32)
    for i in IDS:
        a, sr = sf.read(f'{AQ}/voz/{i}.wav', dtype='float32')
        s = int(INI[i] * SR); voz[s:s + len(a)] += a[:n - s]
    m = musica(n)
    hop = 480; env = np.array([np.sqrt(np.mean(voz[k:k + hop] ** 2)) for k in range(0, n, hop)])
    env = env / (env.max() + 1e-9)
    act = np.clip(env * 6, 0, 1)
    sm = np.zeros_like(act)
    for k in range(1, len(act)):
        c = 0.35 if act[k] > sm[k - 1] else 0.012
        sm[k] = sm[k - 1] + c * (act[k] - sm[k - 1])
    g = np.repeat(1 - 0.68 * sm, hop)[:n]
    m = m / (np.abs(m).max() + 1e-9) * 0.12 * g
    fx = np.zeros(n, dtype=np.float32)
    def pon(snd, tt):
        s = int(tt * SR); e = min(n, s + len(snd)); fx[s:e] += snd[:e - s]
    for i in ['promesa', 'reserva', 'tamano', 'fosfato', 'rico', 'hueco', 'fe', 'bebe', 'nace', 'angam', 'hoy', 'pregunta', 'envia', 'siguenos']:
        prev = IDS[IDS.index(i) - 1]
        hueco_ = INI[i] - FIN[prev]
        pon(whoosh(0.04, max(0.12, min(0.35, hueco_ - 0.04))), FIN[prev] + 0.01)   # termina antes de la frase siguiente
    pon(pop(0.045), INI['gancho'] - LEAD + 0.30 + 0.70)
    pon(pop(0.035), INI['gancho'] - LEAD + 1.35); pon(pop(0.035), INI['gancho'] - LEAD + 1.85)
    pon(ding(0.04), INI['promesa'] + t_pal('promesa', 'nauru') + 0.2)
    pon(pop(0.04), INI['tamano'] + t_pal('tamano', 'cercado') - 0.25)
    pon(pop(0.04), INI['fosfato'] + t_pal('fosfato', '1906') - 0.1)
    pon(pop(0.035), INI['hueco'] + t_pal('hueco', '80') - 0.35)
    pon(ding(0.035), INI['nace'] + t_pal('nace', 'llegaron') + 0.38)
    pon(pop(0.035), INI['angam'] + t_pal('angam', 'festejan') - 0.05)
    for k in (10, 20, 30, 40, 50):                         # tic suave cada 10 s del cronómetro
        pon(tic(0.05), T_VOZ + k)
    pon(ding(0.03), T_STOP)
    fin = int(TOTAL * SR); f = int(1.0 * SR)
    total = voz + m + fx
    total[fin - f:fin] *= np.linspace(1, 0, f)
    total = total[:fin]
    sf.write(dst + '.pre.wav', np.stack([total, total], 1), SR)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', dst + '.pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', dst + '.pre.wav', '-af', af, '-ar', '48000', dst], check=True)
    return dst

# ================= main =================
def _cuadro_bytes(n):
    return cuadro(n).tobytes()

if __name__ == '__main__':
    modo = sys.argv[1]
    print(f'TOTAL {TOTAL:.2f} s · {NFR} cuadros · cronómetro se detiene en {T_STOP - T_VOZ:.1f} s')
    if modo == 'prueba':
        os.makedirs(f'{AQ}/prueba', exist_ok=True)
        for ts in sys.argv[2].split(','):
            cuadro(int(float(ts) * FPS)).save(f'{AQ}/prueba/t{float(ts):05.2f}.png')
    elif modo == 'audio':
        aud = mezcla(f'{AQ}/audio.wav')
        print('audio listo')
    elif modo == 'tiempos':
        for i in IDS:
            print(f'{i:10s} {INI[i]:6.2f} → {FIN[i]:6.2f}  ({DUR[i]:.2f})')
    elif modo == 'video':
        portada().convert('RGB').save(f'{AQ}/portada.jpg', quality=92)
        aud = mezcla(f'{AQ}/audio.wav')
        from multiprocessing import Pool
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
               '-i', aud, '-c:v', 'libx264', '-preset', 'medium', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
               '-b:v', '10M', '-maxrate', '12M', '-bufsize', '24M', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
               '-shortest', '-movflags', '+faststart', f'{AQ}/video.mp4']
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        with Pool(2) as pool:
            for k, b in enumerate(pool.imap(_cuadro_bytes, range(NFR), chunksize=6)):
                p.stdin.write(b)
                if k % 300 == 0:
                    print('cuadro', k, flush=True)
        p.stdin.close(); p.wait()
        print('listo', p.returncode)

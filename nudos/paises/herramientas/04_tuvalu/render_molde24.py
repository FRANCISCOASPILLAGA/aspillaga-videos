"""Nudos de la Historia · Serie 30 países · 04 Tuvalu (molde 24: «¿Y si vivieras en…?», contado en «tú»).
python3 render_molde24.py prueba t1,t2,...   → PNG de esos segundos (carpeta prueba/)
python3 render_molde24.py tiempos            → línea de tiempo
python3 render_molde24.py audio              → audio.wav
python3 render_molde24.py video              → video.mp4 (1080×1920, 30 fps) + portada.jpg
Personajes 2D simples (cabeza redonda, ojos de línea), fondos ilustrados cálidos y el espectador («tú», camiseta roja)
como protagonista que vive un día en Tuvalu. Todo con PIL, gratis.
"""
import json, math, os, re, subprocess, sys, functools, random
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/comun')
from infog import font, tam, clamp, ease_out, ease_in_out, ease_back, prog, simbolo, pildora_marca, GOLD, CREAM, BROWN, W, H
from infog import _mix

AQ = os.path.dirname(os.path.abspath(__file__))
FPS = 30; T_VOZ = 0.33; COLA = 0.8; GAP = 0.16
GAPS = {'promesa': 0.22, 'firma': 0.22, 'envia': 0.26, 'familia': 0.18}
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
LIMPIO = [False]
NAVY = (14, 18, 34); TURQ = (64, 196, 196); AMAR = (255, 212, 0); ROJO = (206, 40, 48)
PIEL_TU = (226, 176, 136); ROJO_TU = (212, 46, 52)
PIELES = [(168, 112, 76), (150, 96, 64), (190, 132, 92), (138, 88, 58), (176, 118, 80), (160, 104, 70)]

def eb(x):
    return ease_back(x) if x > 1e-6 else 0.0

def capa():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))

# ================= tiempos de palabra (voz → subtítulos) =================
HABLADO = {'4º': 'cuarto', '26': 'veintiséis', 'km²': 'kilómetros cuadrados', '100': 'cien', '10': 'diez mil',
           '600': 'seiscientas', '9': 'nueve', '1': 'un', '15': 'quince', '280': 'doscientas ochenta',
           '8': 'ocho mil', '700': 'setecientas', '4': 'cuatro', '5': 'cinco'}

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
        if re.search(r'[,:;?.»]$', tk) and re.search(r'[,:;?.]', tk) and k < len(toks) - 1:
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
            a = 255 if dicha else 128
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
    h = 720; a = np.zeros((h, W), dtype=np.uint8)
    for y in range(h):
        k = y / h
        a[y, :] = int(150 * (1 - k) ** 1.6)
    im = Image.new('RGBA', (W, h), (6, 8, 16, 0)); im.putalpha(Image.fromarray(a))
    return im

# ================= utilidades de texto =================
def espaciado(d, cx, y, texto, f, fill, track=6, stroke=0):
    ws = [tam(c, f)[0] if c != ' ' else f.size * 0.32 for c in texto]
    total = sum(ws) + track * (len(texto) - 1)
    x = cx - total / 2
    sf_ = (8, 8, 14, fill[3] if len(fill) > 3 else 255)
    for c, w in zip(texto, ws):
        if c != ' ':
            d.text((x, y), c, font=f, fill=fill, anchor='lm', stroke_width=stroke, stroke_fill=sf_)
        x += w + track

def titulo(fr, lt, etiqueta, texto, t0=0.05, size=112, col=CREAM, acento=None, y1=598):
    """Etiqueta dorada espaciada (y=508) + título con serifa (línea 1 en y1); segunda línea opcional."""
    if LIMPIO[0]:
        return
    Y0 = 470
    lay = Image.new('RGBA', (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a1 = ease_out(prog(lt, t0, 0.35))
    if etiqueta and a1 > 0:
        fe = font('mont', 29, 'ExtraBold')
        while tam(etiqueta, fe)[0] + 5 * len(etiqueta) > 1000 and fe.size > 20:
            fe = font('mont', fe.size - 1, 'ExtraBold')
        espaciado(d, W / 2, 38 + (1 - a1) * 10, etiqueta, fe, (255, 196, 70) + (int(255 * a1),), track=5, stroke=3)
    p = prog(lt, t0 + 0.12, 0.45)
    if texto and p > 0:
        partes = texto if isinstance(texto, list) else [texto]
        yy = y1 - Y0
        for k, tx in enumerate(partes):
            if tx is None:
                continue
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

def rotulo(fr, x, y, texto, size=34, col=(255, 255, 255), a=1.0, anchor='mm', stroke=(10, 14, 28)):
    """Texto con borde, con transparencia real (en capa)."""
    if LIMPIO[0] or a <= 0:
        return
    f = font('mont', size, 'ExtraBold')
    tw, th = tam(texto, f)[:2]
    im = Image.new('RGBA', (tw + 60, th + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((im.width / 2, im.height / 2), texto, font=f, fill=col + (255,), anchor='mm', stroke_width=max(3, size // 9), stroke_fill=stroke + (255,))
    if a < 1:
        im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    if anchor == 'lm':
        fr.alpha_composite(im, (int(x - 30), int(y - im.height / 2)))
    elif anchor == 'rm':
        fr.alpha_composite(im, (int(x - im.width + 30), int(y - im.height / 2)))
    else:
        fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

# ================= utilidades de dibujo =================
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

def con_alfa(im, a):
    if a >= 0.999:
        return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return im

def zoom(fr, z, cx=W / 2, cy=H / 2):
    """Acercamiento de cámara sobre el cuadro ya dibujado (movimiento continuo)."""
    if z <= 1.0005:
        return fr
    w, h = W / z, H / z
    x0 = clamp(cx - w / 2, 0, W - w); y0 = clamp(cy - h / 2, 0, H - h)
    return fr.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))

def pin(d, x, y, s, color=(226, 50, 50)):
    d.ellipse([x - s, y - 2.6 * s, x + s, y - 0.6 * s], fill=color, outline=(255, 255, 255), width=3)
    d.polygon([(x - 0.86 * s, y - 1.3 * s), (x + 0.86 * s, y - 1.3 * s), (x, y)], fill=color)
    d.ellipse([x - 0.4 * s, y - 2.0 * s, x + 0.4 * s, y - 1.2 * s], fill=(255, 255, 255))

def check(d, x, y, s, color):
    d.line([(x - s * 0.5, y), (x - s * 0.12, y + s * 0.4), (x + s * 0.55, y - s * 0.45)], fill=color, width=max(3, int(s * 0.18)), joint='curve')

def corazon(d, hx, hy, hs, col=(230, 70, 90)):
    d.ellipse([hx - hs, hy - hs * 0.8, hx, hy + hs * 0.2], fill=col)
    d.ellipse([hx, hy - hs * 0.8, hx + hs, hy + hs * 0.2], fill=col)
    d.polygon([(hx - hs * 0.98, hy - hs * 0.1), (hx + hs * 0.98, hy - hs * 0.1), (hx, hy + hs * 1.05)], fill=col)

def estrella(d, x, y, r, col):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    d.polygon(pts, fill=col)

# ================= personajes (molde 24: cabeza redonda, ojos de línea) =================
def persona(d, x, y, s, piel, camisa, short=(46, 56, 92), pelo=(34, 24, 20), bi=0.22, bd=0.22, pi=0.0, pd=0.0,
            nina=False, falda=None, mira=0.0, boca='sonrisa', gorra=None):
    """Personaje de pie (y = suelo). Brazos: 0 abajo, + hacia afuera/arriba. Piernas: 0 rectas, + hacia la derecha."""
    lw = max(2, int(8 * s))
    hip_y = y - 30 * s; sh_y = y - 62 * s
    for sg, a in ((-1, pi), (1, pd)):
        hx = x + sg * 6 * s
        fx = hx + math.sin(a) * 28 * s; fy = hip_y + math.cos(a) * 28 * s
        d.line([(hx, hip_y), (fx, fy)], fill=piel, width=lw)
        d.ellipse([fx - 7 * s, fy - 4 * s, fx + 9 * s, fy + 4 * s], fill=(40, 34, 30))
    if falda:
        d.polygon([(x - 13 * s, sh_y - 5 * s), (x + 13 * s, sh_y - 5 * s), (x + 21 * s, hip_y + 9 * s), (x - 21 * s, hip_y + 9 * s)], fill=falda)
    else:
        d.rounded_rectangle([x - 12 * s, hip_y - 7 * s, x + 12 * s, hip_y + 7 * s], int(4 * s), fill=short)
        d.rounded_rectangle([x - 14 * s, sh_y - 6 * s, x + 14 * s, hip_y], int(8 * s), fill=camisa)
    manga = falda if falda else camisa
    for sg, a in ((-1, bi), (1, bd)):
        sx = x + sg * 12 * s
        ux, uy = math.sin(a) * sg, math.cos(a)
        mx, my = sx + ux * 11 * s, sh_y + uy * 11 * s
        ex, ey = sx + ux * 27 * s, sh_y + uy * 27 * s
        d.line([(mx, my), (ex, ey)], fill=piel, width=lw)
        d.line([(sx, sh_y), (mx, my)], fill=manga, width=lw + 2)
        d.ellipse([ex - 4.6 * s, ey - 4.6 * s, ex + 4.6 * s, ey + 4.6 * s], fill=piel)
    hy = y - 82 * s
    if nina:
        d.rounded_rectangle([x - 18 * s, hy - 10 * s, x - 8 * s, hy + 17 * s], int(4 * s), fill=pelo)
        d.rounded_rectangle([x + 8 * s, hy - 10 * s, x + 18 * s, hy + 17 * s], int(4 * s), fill=pelo)
    d.ellipse([x - 14 * s, hy - 14 * s, x + 14 * s, hy + 14 * s], fill=piel)
    if nina:
        d.ellipse([x + 9 * s, hy - 19 * s, x + 17 * s, hy - 11 * s], fill=(236, 80, 120))
    d.chord([x - 15 * s, hy - 16 * s, x + 15 * s, hy + 5 * s], 180, 360, fill=pelo)
    if gorra:
        d.chord([x - 15 * s, hy - 17 * s, x + 15 * s, hy + 3 * s], 180, 360, fill=gorra)
        d.rounded_rectangle([x + (2 if mira >= 0 else -24) * s, hy - 9 * s, x + (24 if mira >= 0 else -2) * s, hy - 5 * s], int(2 * s), fill=gorra)
    ox = mira * 3 * s
    for sg in (-1, 1):
        ex = x + sg * 5 * s + ox
        d.line([(ex, hy - 1.5 * s), (ex, hy + 3 * s)], fill=(30, 22, 20), width=max(2, int(2.4 * s)))
    if boca == 'sonrisa':
        d.arc([x - 5 * s + ox, hy + 2 * s, x + 5 * s + ox, hy + 9 * s], 20, 160, fill=(120, 50, 44), width=max(1, int(1.7 * s)))
    elif boca == 'o':
        d.ellipse([x - 2.6 * s + ox, hy + 4 * s, x + 2.6 * s + ox, hy + 9.5 * s], fill=(120, 50, 44))
    elif boca == 'feliz':
        d.chord([x - 5.5 * s + ox, hy + 1 * s, x + 5.5 * s + ox, hy + 10 * s], 0, 180, fill=(120, 50, 44))

def tu(d, x, y, s, t=0.0, **kw):
    """El espectador: camiseta roja y gorra blanca."""
    base = dict(piel=PIEL_TU, camisa=ROJO_TU, short=(240, 240, 236), pelo=(40, 28, 22), gorra=(250, 250, 250))
    base.update(kw)
    persona(d, x, y, s, **base)

def etiqueta_tu(fr, x, y, a=1.0, t=0.0):
    """Píldora «TÚ» con flecha, sobre la cabeza del protagonista."""
    if LIMPIO[0] or a <= 0:
        return
    im = Image.new('RGBA', (140, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 4, 130, 70], 33, fill=AMAR + (255,), outline=(20, 20, 30, 255), width=4)
    d.text((70, 38), 'TÚ', font=font('mont', 40, 'ExtraBold'), fill=(20, 20, 30), anchor='mm')
    d.polygon([(56, 68), (84, 68), (70, 96)], fill=AMAR + (255,), outline=(20, 20, 30, 255))
    im = con_alfa(im, a)
    fr.alpha_composite(im, (int(x - 70), int(y - 100 + 6 * math.sin(t * 4))))

def balon(d, x, y, r, rot=0.0):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 250, 250), outline=(40, 40, 40), width=max(1, int(r * 0.14)))
    for k in range(3):
        a = rot + k * 2.094
        px, py = x + math.cos(a) * r * 0.48, y + math.sin(a) * r * 0.48
        d.ellipse([px - r * 0.27, py - r * 0.27, px + r * 0.27, py + r * 0.27], fill=(40, 40, 40))

def palmera(d, x, y, s, t=0.0, seed=0, lado=1, tronco=(124, 86, 54), hoja=(44, 138, 74)):
    sway = math.sin(t * 1.2 + seed * 1.7) * 0.07
    pts = []
    for k in range(13):
        u = k / 12
        pts.append((x + lado * 46 * s * u * u + sway * 50 * s * u * u, y - 240 * s * u))
    for k in range(12):
        w = (17 - 8 * k / 12) * s
        d.line([pts[k], pts[k + 1]], fill=tronco, width=max(2, int(w)))
        if k % 2 == 0:
            px, py = pts[k]
            d.line([(px - w * 0.5, py), (px + w * 0.5, py - 2 * s)], fill=_mix(tronco, (60, 40, 24), 0.4), width=max(1, int(2 * s)))
    tx, ty = pts[-1]
    for j in range(8):
        ang = math.radians(-175 + j * 24.5) + sway * 1.5
        L = 100 * s * (0.82 + 0.18 * math.cos(j * 1.3))
        ex, ey = tx + math.cos(ang) * L, ty + math.sin(ang) * L * 0.5 + 40 * s
        mx, my = tx + math.cos(ang) * L * 0.55, ty + math.sin(ang) * L * 0.45 - 8 * s
        nx, ny = -math.sin(ang) * 13 * s, math.cos(ang) * 13 * s
        c = hoja if j % 2 == 0 else _mix(hoja, (20, 90, 50), 0.35)
        d.polygon([(tx, ty), (mx + nx, my + ny), (ex, ey), (mx - nx, my - ny)], fill=c)
    for k in range(3):
        d.ellipse([tx - 12 * s + k * 7 * s, ty + 2 * s, tx - 2 * s + k * 7 * s, ty + 12 * s], fill=(110, 76, 40))

def nube(d, x, y, s, col=(255, 255, 255)):
    for (dx, dy, r) in [(-52, 8, 32), (-16, -12, 42), (28, -4, 38), (62, 10, 28), (0, 14, 40)]:
        d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=col)

def avion_lateral(d, x, y, s, col=(246, 246, 250), franja=(30, 110, 190)):
    """Avión de pasajeros de perfil, mirando a la izquierda (x, y = centro del fuselaje)."""
    d.rounded_rectangle([x - 150 * s, y - 20 * s, x + 150 * s, y + 20 * s], int(20 * s), fill=col)
    d.polygon([(x + 120 * s, y - 18 * s), (x + 165 * s, y - 70 * s), (x + 182 * s, y - 70 * s), (x + 165 * s, y - 10 * s)], fill=franja)
    d.polygon([(x - 20 * s, y + 4 * s), (x + 60 * s, y + 4 * s), (x + 10 * s, y + 52 * s), (x - 20 * s, y + 52 * s)], fill=_mix(col, (150, 160, 180), 0.35))
    d.rectangle([x - 150 * s, y + 2 * s, x + 150 * s, y + 7 * s], fill=franja)
    for k in range(9):
        wx = x - 105 * s + k * 26 * s
        d.ellipse([wx - 5 * s, y - 10 * s, wx + 5 * s, y - 1 * s], fill=(70, 110, 150))
    d.chord([x - 162 * s, y - 20 * s, x - 118 * s, y + 20 * s], 90, 270, fill=col)
    d.polygon([(x - 150 * s, y - 14 * s), (x - 132 * s, y - 14 * s), (x - 138 * s, y - 4 * s), (x - 154 * s, y - 4 * s)], fill=(60, 90, 130))

def avion_mapa(d, x, y, s, ang, col=(255, 255, 255)):
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py):
        return (x + px * ca - py * sa, y + px * sa + py * ca)
    d.polygon([R(40 * s, 0), R(-30 * s, -26 * s), R(-14 * s, 0)], fill=col)
    d.polygon([R(40 * s, 0), R(-30 * s, 26 * s), R(-14 * s, 0)], fill=_mix(col, (180, 190, 210), 0.5))

def maleta(d, x, y, s, col):
    d.rounded_rectangle([x - 12 * s, y - 30 * s, x + 12 * s, y], int(4 * s), fill=col, outline=_mix(col, (0, 0, 0), 0.3), width=max(1, int(2 * s)))
    d.rounded_rectangle([x - 5 * s, y - 37 * s, x + 5 * s, y - 29 * s], int(2 * s), outline=(60, 60, 60), width=max(1, int(2 * s)))

# ================= fondos =================
@functools.lru_cache(maxsize=4)
def cielo(modo='dia'):
    if modo == 'dia':
        stops = [(0, (60, 140, 214)), (0.40, (128, 192, 238)), (0.60, (206, 234, 248)), (1, (206, 234, 248))]
    elif modo == 'tarde':
        stops = [(0, (58, 48, 112)), (0.28, (178, 88, 112)), (0.46, (246, 150, 92)), (0.60, (255, 206, 140)), (1, (255, 206, 140))]
    else:
        stops = [(0, (8, 14, 36)), (0.5, (22, 36, 80)), (1, (28, 48, 96))]
    im = deg_v(W, H, stops)
    if modo == 'noche':
        rng = random.Random(9); d = ImageDraw.Draw(im)
        for _ in range(160):
            x, y = rng.uniform(0, W), rng.uniform(0, H * 0.6); r = rng.uniform(0.8, 2.2)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240))
    return im

def sol(fr, x, y, r=70, col=(255, 236, 150)):
    brillo(fr, x, y, r * 1.6, col, 0.45)
    lay = capa(); d = ImageDraw.Draw(lay)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (255,))
    fr.alpha_composite(lay)

def nubes(fr, t, y0=330, n=4, seed=2, vel=10, a=220, esc=1.0):
    lay = capa(); d = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(n):
        x = (rng.uniform(-100, W + 100) + t * vel * rng.uniform(0.6, 1.4)) % (W + 400) - 200
        y = y0 + rng.uniform(-50, 120)
        nube(d, x, y, esc * rng.uniform(0.7, 1.15), (255, 255, 255, a))
    fr.alpha_composite(lay)

@functools.lru_cache(maxsize=1)
def mar_base():
    im = deg_v(W, H + 200, [(0, (16, 104, 150)), (0.45, (24, 132, 170)), (1, (12, 84, 128))])
    rng = random.Random(11); d = ImageDraw.Draw(im)
    for _ in range(260):
        x = rng.uniform(0, W); y = rng.uniform(0, H + 200); l = rng.uniform(18, 60)
        d.arc([x - l, y - l * 0.25, x + l, y + l * 0.25], 200, 340, fill=(150, 220, 236), width=3)
    return im

def fondo_mar(fr, t):
    off = int((t * 26) % 200)
    fr.alpha_composite(mar_base().crop((0, off, W, off + H)))

@functools.lru_cache(maxsize=1)
def fondo_noche_mapa():
    im = deg_v(W, H, [(0, (12, 22, 44)), (0.55, (18, 40, 72)), (1, (8, 16, 32))])
    return im

@functools.lru_cache(maxsize=1)
def fondo_calido():
    im = deg_v(W, H, [(0, (52, 30, 22)), (0.5, (92, 54, 32)), (1, (34, 20, 14))])
    g = capa(); d = ImageDraw.Draw(g)
    d.ellipse([W / 2 - 460, 560, W / 2 + 460, 1380], fill=(255, 190, 110, 70))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    return im

def polvo(fr, t, n=36, col=(255, 226, 170), seed=3, a=90):
    lay = capa(); d = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(n):
        x = (rng.uniform(0, W) + t * rng.uniform(6, 22)) % W
        y = (rng.uniform(0, H) - t * rng.uniform(10, 30)) % H
        r = rng.uniform(1.5, 4)
        al = int(a * (0.5 + 0.5 * math.sin(t * rng.uniform(1, 3) + k)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (max(0, al),))
    fr.alpha_composite(lay)

# ================= escenario: la pista de Funafuti, vista de costado =================
PAN = 1700   # ancho del panorama
@functools.lru_cache(maxsize=2)
def pista_fondo(modo='dia'):
    """Panorama estático: laguna con islote al fondo, pasto y la pista (sin personajes)."""
    im = Image.new('RGBA', (PAN, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # laguna
    lag = deg_v(PAN, 130, [(0, (110, 214, 222)), (1, (40, 170, 196))])
    im.alpha_composite(lag, (0, 770))
    for k in range(70):
        x = (k * 97) % PAN; y = 790 + (k * 37) % 100
        d.line([(x, y), (x + 34, y)], fill=(210, 250, 250), width=2)
    # islote lejano con palmeras pequeñas
    d.rounded_rectangle([140, 778, 620, 796], 9, fill=(236, 220, 170))
    d.rounded_rectangle([980, 782, 1500, 798], 9, fill=(236, 220, 170))
    for x0 in list(range(170, 600, 46)) + list(range(1010, 1480, 52)):
        palmera(d, x0, 786, 0.20, 0.0, seed=x0, lado=1 if x0 % 2 else -1)
    # pasto del fondo
    d.rectangle([0, 896, PAN, 930], fill=(98, 168, 86))
    for x in range(0, PAN, 14):
        d.line([(x, 898), (x + 5, 890)], fill=(120, 186, 96), width=3)
    # pista
    asf = deg_v(PAN, 330, [(0, (104, 108, 116)), (1, (84, 88, 96))])
    im.alpha_composite(asf, (0, 928))
    d.rectangle([0, 940, PAN, 948], fill=(240, 240, 236))
    d.rectangle([0, 1238, PAN, 1246], fill=(240, 240, 236))
    for x in range(0, PAN, 120):
        d.rounded_rectangle([x, 1086, x + 70, 1096], 4, fill=(238, 238, 232))
    rng = random.Random(4)
    for _ in range(700):
        x, y = rng.uniform(0, PAN), rng.uniform(930, 1256)
        d.point((x, y), fill=(120, 124, 132))
    # pasto cercano
    d.rectangle([0, 1256, PAN, H], fill=(84, 154, 74))
    # avión estacionado en la cabecera, sobre el pasto del fondo
    avion_lateral(d, 760, 868, 0.7)
    for wx in (722, 788):
        d.ellipse([wx - 7, 881, wx + 7, 895], fill=(40, 40, 44))
    # manga de viento
    d.line([(1320, 930), (1320, 846)], fill=(220, 220, 220), width=5)
    d.polygon([(1322, 846), (1390, 856), (1390, 872), (1322, 868)], fill=(240, 110, 40))
    d.polygon([(1345, 849), (1360, 851), (1360, 869), (1345, 868)], fill=(250, 250, 250))
    return im

def arco(d, x, y, s):
    """Arco de fútbol hecho con palos (de frente)."""
    c = (248, 248, 244)
    d.line([(x - 70 * s, y), (x - 70 * s, y - 120 * s)], fill=c, width=max(3, int(8 * s)))
    d.line([(x + 70 * s, y), (x + 70 * s, y - 120 * s)], fill=c, width=max(3, int(8 * s)))
    d.line([(x - 74 * s, y - 120 * s), (x + 74 * s, y - 120 * s)], fill=c, width=max(3, int(8 * s)))
    for k in range(1, 7):
        xx = x - 70 * s + k * 20 * s
        d.line([(xx, y - 118 * s), (xx, y)], fill=(220, 220, 214), width=1)
    for k in range(1, 6):
        yy = y - 120 * s + k * 20 * s
        d.line([(x - 70 * s, yy), (x + 70 * s, yy)], fill=(220, 220, 214), width=1)

def red_voley(d, x, y, s):
    c = (240, 240, 236)
    d.line([(x - 120 * s, y), (x - 120 * s, y - 150 * s)], fill=(90, 70, 50), width=max(3, int(7 * s)))
    d.line([(x + 120 * s, y), (x + 120 * s, y - 150 * s)], fill=(90, 70, 50), width=max(3, int(7 * s)))
    d.rectangle([x - 120 * s, y - 150 * s, x + 120 * s, y - 100 * s], outline=c, width=max(2, int(4 * s)))
    for k in range(1, 12):
        xx = x - 120 * s + k * 20 * s
        d.line([(xx, y - 150 * s), (xx, y - 100 * s)], fill=(220, 220, 214), width=1)

def moto(d, x, y, s, col=(30, 120, 200)):
    for dx in (-30, 30):
        d.ellipse([x + dx * s - 14 * s, y - 28 * s, x + dx * s + 14 * s, y], outline=(30, 30, 30), width=max(2, int(6 * s)))
    d.polygon([(x - 34 * s, y - 18 * s), (x + 20 * s, y - 18 * s), (x + 30 * s, y - 40 * s), (x - 10 * s, y - 40 * s)], fill=col)
    d.line([(x + 26 * s, y - 40 * s), (x + 34 * s, y - 58 * s)], fill=(40, 40, 40), width=max(2, int(4 * s)))

def escena_pista(fr, t, cam, jugada=0.0, voley=False, motos=False, gol=None, modo='dia', limpio_tu=False):
    """La pista de Funafuti con niños jugando fútbol. cam: desplazamiento horizontal (0..1)."""
    fr.alpha_composite(cielo(modo))
    sol(fr, 950, 330, 60)
    nubes(fr, t, y0=200, n=5, seed=3, vel=8)
    off = int(cam * (PAN - W))
    fr.alpha_composite(pista_fondo(modo).crop((off, 0, off + W, H)))
    d = ImageDraw.Draw(fr)
    # palmeras de los costados (parallax mayor)
    for (px, lado, sd) in [(-30, 1, 1), (1110, -1, 2)]:
        palmera(d, px - off * 0.25, 930, 1.05, t, seed=sd, lado=lado)
    if voley:
        red_voley(d, 1220 - off, 1110, 1.0)
        for k, (vx, pc) in enumerate([(1120, (240, 200, 40)), (1320, (60, 170, 110))]):
            persona(d, vx - off, 1120, 1.7, PIELES[k + 2], pc, bi=2.6 + 0.3 * math.sin(t * 5 + k), bd=2.6 + 0.3 * math.sin(t * 5 + k + 1))
        bx = 1220 - off + 110 * math.sin(t * 2.2); by = 930 - 40 * abs(math.cos(t * 2.2))
        d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=(250, 236, 120), outline=(120, 100, 40), width=2)
    if motos:
        mx = 1700 - ((t * 260) % 2200) - off * 0.2
        persona(d, mx + 4, 1138, 1.25, PIELES[1], (240, 240, 236), bi=1.2, bd=1.2, pi=0.9, pd=0.9)
        moto(d, mx, 1160, 1.4)
    # arco y jugadores
    gx = 230 - off
    arco(d, gx, 1132, 1.05)
    ciclo = t * 3.0
    jug = [(560, PIELES[0], (40, 120, 200), (30, 40, 70)), (820, PIELES[3], (250, 196, 40), (40, 40, 60))]
    for k, (jx, pl, cam_, sh) in enumerate(jug):
        ph = ciclo + k * 1.7
        persona(d, jx - off + 18 * math.sin(ph * 0.5), 1156, 2.3, pl, cam_, sh,
                bi=0.5 + 0.35 * math.sin(ph), bd=0.5 - 0.35 * math.sin(ph), pi=0.35 * math.sin(ph), pd=-0.35 * math.sin(ph), mira=-1)
    # el protagonista
    tx = 400 - off
    if gol is None:
        ph = ciclo
        tu(d, tx, 1170, 2.4, bi=0.45 + 0.3 * math.sin(ph), bd=0.45 - 0.3 * math.sin(ph), pi=0.32 * math.sin(ph), pd=-0.32 * math.sin(ph), mira=-1)
        # el balón va y viene entre el tú y el jugador de azul
        u = (t * 0.55) % 1.0; v = 0.5 - 0.5 * math.cos(2 * math.pi * u)
        bx = tx + 40 + (560 - 400 - 80) * v; by = 1152 - 70 * abs(math.sin(math.pi * 2 * u))
        balon(d, bx, by, 15, t * 6)
    else:
        u = clamp(gol)
        patea = 0.9 if u < 0.25 else 0.2
        tu(d, tx, 1170, 2.4, bi=0.6 + 1.6 * clamp((u - 0.55) * 3), bd=0.6 + 1.6 * clamp((u - 0.55) * 3), pd=-patea, pi=0.1, mira=-1,
           boca='feliz' if u > 0.55 else 'sonrisa')
        k = ease_out(clamp(u / 0.55))
        bx = tx - 30 + (gx - tx + 30) * k; by = 1150 - 160 * math.sin(math.pi * min(1, k)) * 0.7 - 40 * k
        balon(d, bx, by, 15, t * 9)
    if not limpio_tu:
        etiqueta_tu(fr, tx, 1170 - 2.4 * 100 - 18, 1.0, t)

# ================= Tuvalu: islas y mapas =================
ISLAS = [('Nanumea', 176.135, -5.690), ('Niutao', 177.346, -6.115), ('Nanumaga', 176.319, -6.296), ('Nui', 177.151, -7.195),
         ('Vaitupu', 178.683, -7.481), ('Nukufetau', 178.381, -8.055), ('Funafuti', 179.203, -8.509),
         ('Nukulaelae', 179.88, -9.38), ('Niulakita', 179.47, -10.78)]
TUV_LL = (179.2, -8.5); LIMA_LL = (-77.04, -12.05); AUS_LL = (153.03, -27.47)

def atolon(d, x, y, r, t=0.0, seed=0):
    """Atolón estilizado: anillo de arena con laguna turquesa y palmeritas."""
    d.ellipse([x - r * 1.25, y - r, x + r * 1.25, y + r], fill=(130, 222, 228))
    d.ellipse([x - r * 1.25, y - r, x + r * 1.25, y + r], outline=(240, 222, 168), width=max(3, int(r * 0.32)))
    rng = random.Random(seed)
    for k in range(5):
        a = rng.uniform(0, 2 * math.pi)
        px, py = x + math.cos(a) * r * 1.2, y + math.sin(a) * r * 0.95
        d.ellipse([px - r * 0.16, py - r * 0.16, px + r * 0.16, py + r * 0.16], fill=(52, 146, 80))

def islas_xy(caja, x0, y0, w, h):
    lo0, la0, lo1, la1 = caja
    res = []
    for nom, lo, la in ISLAS:
        res.append((nom, x0 + (lo - lo0) / (lo1 - lo0) * w, y0 + (la1 - la) / (la1 - la0) * h))
    return res

@functools.lru_cache(maxsize=4)
def mapa_pac(ppd, caja, tono='dia'):
    """Pacífico en proyección equirectangular (lon 0..360) a ppd píxeles por grado."""
    P = json.load(open(f'{AQ}/pacifico_50m.json'))
    lo0, la0, lo1, la1 = caja
    w = int((lo1 - lo0) * ppd); h = int((la1 - la0) * ppd); S = 2
    if tono == 'dia':
        im = deg_v(w * S, h * S, [(0, (22, 98, 150)), (0.5, (30, 120, 170)), (1, (18, 84, 132))])
        tierra, borde = (214, 194, 146), (160, 136, 96)
    else:
        im = deg_v(w * S, h * S, [(0, (14, 34, 62)), (0.5, (18, 46, 80)), (1, (10, 26, 50))])
        tierra, borde = (92, 98, 110), (60, 66, 80)
    d = ImageDraw.Draw(im)
    for p in P:
        col = {'Peru': (214, 64, 64)}.get(p['name'], tierra)
        if p['name'] == 'Australia' and tono != 'dia':
            col = (132, 120, 96)
        for ring in p['rings']:
            pts = [((lo - lo0) * ppd * S, (la1 - la) * ppd * S) for lo, la in ring]
            if len(pts) > 2:
                d.polygon(pts, fill=col, outline=borde)
    return im.resize((w, h), Image.LANCZOS)

def pac_xy(lo, la, ppd, caja):
    lo0, la0, lo1, la1 = caja
    if lo < 0:
        lo += 360
    return (lo - lo0) * ppd, (la1 - la) * ppd

def puntos_tuvalu(d, X, Y, r=7, col=(255, 212, 0)):
    for nom, lo, la in ISLAS:
        dx, dy = (lo - TUV_LL[0]) * 9, (TUV_LL[1] - la) * 9
        d.ellipse([X + dx - r, Y + dy - r, X + dx + r, Y + dy + r], fill=col, outline=(80, 60, 0))

# ================= escenas =================
def tarjeta_adelanto(img, texto, w=250, h=250, fondo=(14, 18, 34)):
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 26, fill=fondo + (236,), outline=GOLD, width=3)
    lineas = texto.split('\n'); pie = 50 + 34 * len(lineas)
    k = min((w - 40) / img.width, (h - pie - 10) / img.height)
    im2 = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.LANCZOS)
    t.alpha_composite(im2, (int(w / 2 - im2.width / 2), int(16 + (h - pie - 10 - im2.height) / 2)))
    for j, ln in enumerate(lineas):
        d.text((w / 2, h - pie + 30 + j * 34), ln, font=font('mont', 28, 'ExtraBold'), fill=CREAM, anchor='mm')
    return t

@functools.lru_cache(maxsize=1)
def mini_rejilla():
    im = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 299, 299], 18, fill=(226, 214, 188))
    for i in range(10):
        for j in range(10):
            x0, y0 = 8 + i * 28.4, 8 + j * 28.4
            d.rounded_rectangle([x0, y0, x0 + 24, y0 + 24], 4, fill=(84, 196, 200))
    return im

def tombola_img(R, ang, bola=None):
    """Tómbola de frente que gira (hexágono dorado con bolitas de colores)."""
    S = int(R * 3.2)
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = S / 2, S * 0.42
    # patas y base
    d.polygon([(cx - R * 0.55, cy + R * 0.7), (cx - R * 0.38, cy + R * 0.7), (cx - R * 0.72, cy + R * 1.55), (cx - R * 0.92, cy + R * 1.55)], fill=(150, 104, 52))
    d.polygon([(cx + R * 0.55, cy + R * 0.7), (cx + R * 0.38, cy + R * 0.7), (cx + R * 0.72, cy + R * 1.55), (cx + R * 0.92, cy + R * 1.55)], fill=(150, 104, 52))
    d.rounded_rectangle([cx - R * 1.05, cy + R * 1.5, cx + R * 1.05, cy + R * 1.66], int(R * 0.06), fill=(120, 80, 40))
    hexa = [(cx + R * math.cos(ang + k * math.pi / 3), cy + R * math.sin(ang + k * math.pi / 3)) for k in range(6)]
    d.polygon(hexa, fill=(250, 240, 220))
    rng = random.Random(3)
    cols = [(226, 60, 60), (60, 150, 230), (250, 200, 40), (70, 180, 110), (240, 120, 40), (170, 90, 200)]
    for k in range(18):
        a = rng.uniform(0, 2 * math.pi) + ang * rng.uniform(0.5, 1.2)
        rr = rng.uniform(0.15, 0.68) * R
        bx, by = cx + math.cos(a) * rr, cy + abs(math.sin(a)) * rr * 0.9 + R * 0.05
        rb = R * 0.12
        d.ellipse([bx - rb, by - rb, bx + rb, by + rb], fill=cols[k % 6], outline=(255, 255, 255), width=2)
    for k in range(6):
        p, q = hexa[k], hexa[(k + 1) % 6]
        d.line([(cx, cy), p], fill=(206, 160, 70), width=max(2, int(R * 0.035)))
        d.line([p, q], fill=GOLD, width=max(3, int(R * 0.09)))
    d.ellipse([cx - R * 0.1, cy - R * 0.1, cx + R * 0.1, cy + R * 0.1], fill=(206, 160, 70))
    # manivela
    hx, hy = cx + math.cos(ang * 1.5) * R * 0.35 + R * 1.05, cy + math.sin(ang * 1.5) * R * 0.35
    d.line([(cx + R * 1.05, cy), (hx, hy)], fill=(120, 80, 40), width=max(3, int(R * 0.06)))
    d.ellipse([hx - R * 0.08, hy - R * 0.08, hx + R * 0.08, hy + R * 0.08], fill=(200, 60, 60))
    return im

def s_gancho(fr, lt, D):
    escena_pista(fr, lt + 2.0, cam=0.05 + 0.06 * ease_in_out(lt / D))
    if not LIMPIO[0]:
        fr.alpha_composite(banda_sup(), (0, 0))
        d = ImageDraw.Draw(fr)
        f1 = font('anton', 78)
        for j, ln in enumerate(['¿QUÉ PAÍS USA LA PISTA', 'DE SU AEROPUERTO', 'COMO CANCHA DE FÚTBOL?']):
            d.text((W / 2, 464 + j * 94), ln, font=f1, fill=AMAR, anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0))
        for k, (img, tx, xc, t0) in enumerate([(mini_rejilla(), '¿100 Tuvalus\nen Lima?', 150, 1.30), (tombola_img(70, lt * 1.5), 'el sorteo', 920, 1.85)]):
            q = eb(prog(lt, t0, 0.45))
            if q > 0:
                tj = tarjeta_adelanto(img, tx, w=256, h=262)
                pega(fr, tj, xc, 822 + 4 * math.sin(lt * 3 + k), (0.55 + 0.45 * q) * 0.9, sombra=True)

CAJA_PROM = (128.0, -36.0, 206.0, 12.0)
def s_promesa(fr, lt, D):
    ppd = 20
    base = mapa_pac(ppd, CAJA_PROM)
    nx, ny = pac_xy(*TUV_LL, ppd, CAJA_PROM)
    sc = 1.0 + 0.55 * ease_in_out(prog(lt, 0.0, D + 0.4))
    sx, sy = 540, 900
    bx0, by0 = nx - sx / sc, ny - sy / sc
    fr.alpha_composite(deg_v(W, H, [(0, (22, 98, 150)), (1, (18, 84, 132))]))
    fr.alpha_composite(base.transform((W, H), Image.AFFINE, data=(1 / sc, 0, bx0, 0, 1 / sc, by0), resample=Image.BILINEAR))
    px, py = sx, sy
    d = ImageDraw.Draw(fr)
    def lab(lo, la, tx, sz=30):
        x, y = pac_xy(lo, la, ppd, CAJA_PROM); X, Y = (x - bx0) * sc, (y - by0) * sc
        if -150 < X < W + 150 and 690 < Y < 1250:
            rotulo(fr, X, Y, tx, sz, (255, 250, 236))
    lab(136, -24, 'AUSTRALIA', 36); lab(173.5, 1.6, 'KIRIBATI', 26)
    lay = capa(); dl = ImageDraw.Draw(lay)
    k = (lt * 1.1) % 1.0; r = 22 + 44 * k
    dl.ellipse([px - r, py - r, px + r, py + r], outline=(255, 230, 120, int(230 * (1 - k))), width=5)
    fr.alpha_composite(lay)
    esc = ppd * sc
    for nom, lo, la in ISLAS:
        X, Y = px + (lo - TUV_LL[0]) * esc, py + (TUV_LL[1] - la) * esc
        rr = max(4, int(2.6 * sc))
        d.ellipse([X - rr, Y - rr, X + rr, Y + rr], fill=(255, 212, 0), outline=(80, 60, 0))
    pin(d, px, py - 4, 22, (255, 196, 0))
    tn = T('promesa', 'tuvalu')
    q = ease_out(prog(lt, tn - 0.1, 0.35))
    rotulo(fr, px + 40, py + 36, 'TUVALU', 46, (255, 255, 255), q, anchor='lm')
    titulo(fr, lt, 'SERIE · LOS 30 PAÍSES MÁS PEQUEÑOS', 'Tuvalu', t0=max(0.0, tn - 0.25), size=140)
    tc = T('promesa', '4º')
    if not LIMPIO[0]:
        items = [('01', 'Vaticano'), ('02', 'Mónaco'), ('03', 'Nauru'), ('04', 'Tuvalu')]
        for j, (n, nom) in enumerate(items):
            a = eb(prog(lt, tc - 0.35 + j * 0.12, 0.35))
            if a <= 0:
                continue
            act = j == 3
            f1 = font('anton', 40); f2 = font('mont', 27, 'ExtraBold')
            w_ = 220; h_ = 86; cx = 125 + j * 235; cy = 1150
            im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); di = ImageDraw.Draw(im)
            di.rounded_rectangle([0, 0, w_ - 1, h_ - 1], 22, fill=(AMAR if act else (14, 18, 34)) + (240,), outline=GOLD, width=3)
            di.text((20, h_ / 2), n, font=f1, fill=(20, 20, 30) if act else GOLD, anchor='lm')
            di.text((74, h_ / 2 + 2), nom, font=f2, fill=(20, 20, 30) if act else CREAM, anchor='lm')
            pega(fr, im, cx, cy, 0.6 + 0.4 * a + (0.06 * math.sin(lt * 6) if act and a >= 1 else 0), sombra=True)
    th = T('promesa', 'hoy')
    q = eb(prog(lt, th - 0.2, 0.45))
    if q > 0:
        tu(d, 830, 1040 + (1 - q) * 40, 1.5, bi=0.3, bd=2.5 + 0.35 * math.sin(lt * 9), mira=-0.5)
        etiqueta_tu(fr, 830, 1040 - 150 - 14, q, lt)

def s_reserva(fr, lt, D):
    fr.alpha_composite(fondo_calido())
    polvo(fr, lt, 40, seed=6)
    ang = lt * 2.6
    tb = tombola_img(230, ang)
    pega(fr, tb, W / 2, 1010, 1.0, sombra=True)
    d = ImageDraw.Draw(fr)
    ts = T('reserva', 'sorteo')
    q = eb(prog(lt, ts - 0.1, 0.5))
    if q > 0:
        bx, by, r = W / 2 + 10, 1030 + 150 * (1 - q), 70 * q
        lay = capa(); dl = ImageDraw.Draw(lay)
        dl.ellipse([bx - r, by - r, bx + r, by + r], fill=AMAR + (255,), outline=(255, 255, 255, 255), width=5)
        dl.text((bx, by + 2), '?', font=font('lora', max(10, int(100 * q)), 'Bold'), fill=(150, 40, 40, 255), anchor='mm')
        fr.alpha_composite(lay)
    titulo(fr, lt, 'QUÉDATE: AL FINAL', ['un sorteo', 'que cambia vidas'], t0=0.05, size=110, acento=AMAR)

def tile_tuvalu(lado):
    """Placa de 26 km² (cuadrado de igual área) con arena, laguna y palmeras."""
    S = 2; L = int(lado * S)
    im = Image.new('RGBA', (L, L), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, L - 1, L - 1], int(L * 0.08), fill=(240, 222, 168))
    d.rounded_rectangle([L * 0.14, L * 0.14, L * 0.86, L * 0.86], int(L * 0.12), fill=(96, 206, 214))
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        px, py = L / 2 + math.cos(a) * L * 0.43, L / 2 + math.sin(a) * L * 0.43
        d.ellipse([px - L * 0.04, py - L * 0.04, px + L * 0.04, py + L * 0.04], fill=(52, 146, 80))
    d.rounded_rectangle([0, 0, L - 1, L - 1], int(L * 0.08), outline=(255, 255, 255), width=max(2, int(L * 0.025)))
    return im.resize((int(lado), int(lado)), Image.LANCZOS)

def s_tamano(fr, lt, D):
    fondo_mar(fr, lt + 11)
    caja = (175.7, -11.2, 180.4, -5.2)
    pos = islas_xy(caja, 300, 640, 480, 600)
    tm = T('tamano', 'mide'); t26 = T('tamano', '26')
    u = ease_in_out(prog(lt, tm - 0.2, 0.9))
    d = ImageDraw.Draw(fr)
    cx, cy = W / 2, 930
    for k, (nom, x, y) in enumerate(pos):
        X = x + (cx - x) * u; Y = y + (cy - y) * u
        r = 26 * (1 - 0.6 * u)
        if u < 0.98:
            atolon(d, X, Y, r, lt, seed=k)
    q = eb(prog(lt, tm + 0.55, 0.45))
    if q > 0:
        pega(fr, tile_tuvalu(320), cx, cy, 0.4 + 0.6 * q, sombra=True)
    qq = ease_out(prog(lt, t26 - 0.05, 0.3))
    rotulo(fr, cx, cy + 210, 'TODO EL PAÍS · 26 km²', 42, (255, 255, 255), qq)
    titulo(fr, lt, 'TODO TU PAÍS MIDE', '26 km²', t0=0.05, size=150, col=AMAR)
    fuente(fr, 'ONU · Anuario Demográfico 2024', lt, t0=t26 + 0.2, y=1232)

def placa_lima(lado):
    S = 2; L = int(lado * S)
    im = Image.new('RGBA', (L, L), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, L - 1, L - 1], int(L * 0.03), fill=(228, 216, 190))
    rng = random.Random(7)
    for k in range(90):
        x, y = rng.uniform(0, L), rng.uniform(0, L)
        d.rounded_rectangle([x, y, x + rng.uniform(30, 90), y + rng.uniform(20, 60)], 6, fill=(214, 200, 172))
    d.line([(0, L * 0.36), (L * 0.3, L * 0.33), (L * 0.6, L * 0.38), (L, L * 0.30)], fill=(120, 176, 214), width=int(L * 0.012))
    d.rectangle([0, 0, L * 0.03, L], fill=(110, 170, 214))
    d.rounded_rectangle([0, 0, L - 1, L - 1], int(L * 0.03), outline=(255, 255, 255), width=int(L * 0.008))
    return im.resize((lado, lado), Image.LANCZOS)

def s_lima(fr, lt, D):
    fondo_mar(fr, lt + 14)
    lado = 540; cx, cy = 330, 945
    pl = placa_lima(lado)
    a = ease_out(prog(lt, 0.0, 0.35))
    pega(fr, pl, cx, cy, 0.9 + 0.1 * a, a=a, sombra=True)
    tile = lado / math.sqrt(2670.40 / 26.0)
    ti = tile_tuvalu(int(tile) - 4)
    tp = T('lima', 'cabrían')
    n_on = int(clamp((lt - (tp - 0.7)) / 1.1) * 100)
    x0, y0 = cx - lado / 2 + 3, cy - lado / 2 + 3
    for k in range(n_on):
        i, j = k % 10, k // 10
        fr.alpha_composite(ti, (int(x0 + i * tile + 2), int(y0 + j * tile + 2)))
    if not LIMPIO[0]:
        CX = 780
        rotulo(fr, CX, 1078, 'PROVINCIA DE LIMA', 28, (255, 240, 200), a)
        rotulo(fr, CX, 1122, '2 670,40 km²', 34, (255, 255, 255), a)
        if n_on > 0:
            num = f'{n_on}' if n_on < 100 else '100+'
            lay = capa(); dl = ImageDraw.Draw(lay)
            dl.text((CX, 860), num, font=font('anton', 150), fill=AMAR + (255,), anchor='mm', stroke_width=6, stroke_fill=(10, 8, 6, 255))
            dl.text((CX, 966), 'Tuvalus', font=font('mont', 44, 'ExtraBold'), fill=(255, 255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(10, 8, 6, 255))
            fr.alpha_composite(lay)
        rotulo(fr, CX, 1012, '(≈ 103)', 28, (255, 240, 200), ease_out(prog(lt, tp + 0.5, 0.3)))
    titulo(fr, lt, 'SOLO EN LA PROVINCIA DE LIMA CABRÍAN', 'más de 100', t0=0.05, size=118, col=CREAM)
    fuente(fr, 'INEI · Compendio Estadístico Lima Provincias 2016', lt, t0=0.6, y=1240)

@functools.lru_cache(maxsize=16)
def chip_img(texto, fondo=ROJO, size=40, col=(255, 255, 255)):
    f = font('mont', size, 'ExtraBold'); tw = tam(texto, f)[0]
    w, h = tw + 64, size + 40
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=fondo + (240,))
    d.text((w / 2, h / 2 + 1), texto, font=f, fill=col, anchor='mm')
    return im

def mini_persona(d, x, y, s, col, piel):
    d.ellipse([x - 7 * s, y - 32 * s, x + 7 * s, y - 18 * s], fill=piel)
    d.rounded_rectangle([x - 9 * s, y - 17 * s, x + 9 * s, y], int(5 * s), fill=col)

LADO_RT = {'Nanumea': -1, 'Niutao': 1, 'Nanumaga': -1, 'Nui': -1, 'Vaitupu': 1, 'Nukufetau': -1, 'Funafuti': 1, 'Nukulaelae': 1, 'Niulakita': -1}
def s_vecinos(fr, lt, D):
    fondo_mar(fr, lt + 17)
    t9 = T('vecinos', '9')
    d = ImageDraw.Draw(fr)
    cols = [(212, 46, 52), (40, 120, 200), (250, 196, 40), (60, 170, 110), (240, 240, 236), (240, 120, 40)]
    if lt < t9 - 0.1:
        n = int(clamp((lt - 0.2) / 1.6) * 72)
        for k in range(n):
            i, j = k % 12, k // 12
            x = 150 + i * 64 + (32 if j % 2 else 0); y = 748 + j * 58
            mini_persona(d, x, y, 1.9, cols[(k * 7) % 6], PIELES[(k * 5) % 6])
        val = int(10643 * clamp((lt - 0.2) / 1.6))
        txt = f'{val // 1000} {val % 1000:03d}' if val >= 1000 else f'{val}'
        if val >= 10600:
            txt = '≈ 10 600'
        lay = capa(); dl = ImageDraw.Draw(lay)
        dl.text((510, 1162), txt, font=font('anton', 90), fill=AMAR + (255,), anchor='mm', stroke_width=6, stroke_fill=(10, 8, 6, 255))
        fr.alpha_composite(lay)
        titulo(fr, lt, 'TUS VECINOS · CENSO DE 2022', 'unas 10 600 personas', t0=0.05, size=96, col=CREAM)
        fuente(fr, 'Censo de Tuvalu 2022: 10 643 personas', lt, t0=0.6, y=1240)
    else:
        caja = (175.6, -11.2, 180.4, -5.2)
        pos = islas_xy(caja, 250, 660, 416, 520)
        lt2 = lt - (t9 - 0.1)
        for k, (nom, x, y) in enumerate(pos):
            q = eb(prog(lt2, k * 0.13, 0.35))
            if q <= 0:
                continue
            atolon(d, x, y, 22 * q + 1, lt, seed=k)
            ld = LADO_RT[nom]
            rotulo(fr, x + ld * 44, y, nom, 32, (255, 255, 255), min(1, q), anchor='lm' if ld > 0 else 'rm')
        titulo(fr, lt2, 'TUS VECINOS VIVEN EN', '9 islas', t0=0.0, size=130, col=CREAM)

def s_altura(fr, lt, D):
    fr.alpha_composite(cielo('dia'))
    sol(fr, 950, 330, 56)
    nubes(fr, lt + 21, y0=200, n=3, seed=8, vel=9)
    escala = 150                       # píxeles por metro
    yg = 1000                          # suelo de la isla
    tm = T('altura', 'menos'); tma = T('altura', 'marea')
    sube = ease_in_out(prog(lt, 0.15, 1.8))
    yw = yg + 0.8 * escala + (1 - sube) * 1.1 * escala      # nivel del agua: sube hasta 0,8 m bajo el suelo
    lay = capa(); d = ImageDraw.Draw(lay)
    # mar (a la izquierda y por debajo)
    d.rectangle([0, yw, W, H], fill=(28, 140, 176, 255))
    for k in range(14):
        x = (k * 90 + lt * 60) % (W + 90) - 45
        d.arc([x - 40, yw - 14, x + 40, yw + 14], 200, 340, fill=(200, 240, 248, 255), width=4)
    # isla (corte): arena sobre roca de coral
    d.polygon([(330, yg), (W + 10, yg), (W + 10, H), (250, H), (300, yg + 80)], fill=(236, 214, 160, 255))
    d.polygon([(250, H), (300, yg + 80), (W + 10, yg + 80), (W + 10, H)], fill=(206, 182, 134, 255))
    for k, yy in enumerate([yg + 34, yg + 120, yg + 170, yg + 230]):
        d.line([(320 + 12 * k, yy), (W + 10, yy + 6)], fill=(190, 164, 116, 255), width=4)
    rng = random.Random(21)
    for _ in range(40):
        x, y = rng.uniform(340, W), rng.uniform(yg + 12, yg + 260)
        r = rng.uniform(4, 10)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(222, 198, 150, 255))
    fr.alpha_composite(lay)
    d = ImageDraw.Draw(fr)
    palmera(d, 990, yg, 0.9, lt, seed=4, lado=-1)
    # casa pequeña
    d.polygon([(590, yg - 120), (700, yg - 190), (810, yg - 120)], fill=(170, 70, 50))
    d.rectangle([610, yg - 120, 790, yg], fill=(250, 236, 210))
    d.rectangle([680, yg - 70, 720, yg], fill=(120, 80, 50))
    tu(d, 470, yg, 2.3, bi=0.25, bd=0.25 + 0.15 * math.sin(lt * 3), mira=-0.8, boca='o' if lt > tm else 'sonrisa')
    # regla de 1 metro
    q = ease_out(prog(lt, tm - 0.2, 0.4))
    if q > 0 and not LIMPIO[0]:
        x = 290
        lay = capa(); dl = ImageDraw.Draw(lay)
        top = yg - (yg - (yg - escala)) * q
        dl.rectangle([x - 18, yg - escala, x + 18, yg], fill=(255, 212, 0, int(255 * q)), outline=(20, 20, 30, int(255 * q)), width=3)
        for k in range(11):
            yy = yg - k * escala / 10
            dl.line([(x - 18, yy), (x - (2 if k % 5 else -6), yy)], fill=(20, 20, 30, int(255 * q)), width=3)
        dl.text((x, yg - escala - 34), '1 m', font=font('anton', 54), fill=(255, 255, 255, int(255 * q)), anchor='mm', stroke_width=5, stroke_fill=(10, 14, 28, int(255 * q)))
        fr.alpha_composite(lay)
    qm = ease_out(prog(lt, tma - 0.2, 0.4))
    if qm > 0:
        rotulo(fr, 160, yw - 30, 'MAREA ALTA', 30, (255, 255, 255), qm)
    titulo(fr, lt, 'GRAN PARTE ESTÁ A MENOS DE', ['1 metro', 'sobre la marea alta'], t0=0.05, size=120, col=AMAR, acento=CREAM)
    fuente(fr, 'PNUD, 2023', lt, t0=tma, y=1232)

def s_pista(fr, lt, D):
    tc = T('pista', 'cancha')
    if lt < tc - 0.55:
        escena_pista(fr, lt + 6.0, cam=0.50 - 0.28 * ease_in_out(lt / (tc - 0.55)), voley=True, motos=True)
    else:
        u = (lt - (tc - 0.55)) / max(0.5, D - (tc - 0.55))
        escena_pista(fr, lt + 6.0, cam=0.22 - 0.05 * u, gol=u * 1.15)
        if u > 0.62 and not LIMPIO[0]:
            pega(fr, chip_img('¡GOL!', ROJO, 54), 150, 738 - 10 * math.sin(lt * 6), 0.7 + 0.3 * eb(prog(u, 0.62, 0.25)))
    fr.alpha_composite(banda_sup(), (0, 0))
    titulo(fr, lt, 'CON TAN POCA TIERRA, LA PISTA DEL AEROPUERTO', 'es también tu cancha', t0=0.05, size=104, col=CREAM)
    fuente(fr, 'Banco Mundial', lt, t0=0.5, y=780, x=810)

def iglesia(d, x, y, s):
    d.rectangle([x - 120 * s, y - 150 * s, x + 120 * s, y], fill=(250, 244, 232))
    d.polygon([(x - 140 * s, y - 150 * s), (x, y - 240 * s), (x + 140 * s, y - 150 * s)], fill=(176, 64, 52))
    d.rectangle([x - 34 * s, y - 330 * s, x + 34 * s, y - 150 * s], fill=(250, 244, 232))
    d.polygon([(x - 44 * s, y - 330 * s), (x, y - 392 * s), (x + 44 * s, y - 330 * s)], fill=(176, 64, 52))
    d.rectangle([x - 6 * s, y - 452 * s, x + 6 * s, y - 392 * s], fill=(255, 230, 140))
    d.rectangle([x - 24 * s, y - 436 * s, x + 24 * s, y - 424 * s], fill=(255, 230, 140))
    d.rounded_rectangle([x - 26 * s, y - 80 * s, x + 26 * s, y], int(20 * s), fill=(120, 80, 50))
    for dx in (-80, 80):
        d.rounded_rectangle([x + dx * s - 16 * s, y - 120 * s, x + dx * s + 16 * s, y - 70 * s], int(12 * s), fill=(110, 170, 210))
    d.ellipse([x - 16 * s, y - 290 * s, x + 16 * s, y - 258 * s], fill=(110, 170, 210))

def s_fe(fr, lt, D):
    fr.alpha_composite(cielo('tarde'))
    sol(fr, 300, 760, 80, (255, 220, 140))
    nubes(fr, lt + 28, y0=200, n=3, seed=11, vel=7, a=150)
    lay = capa(); d = ImageDraw.Draw(lay)
    d.rectangle([0, 860, W, 1000], fill=(80, 120, 160, 255))
    for k in range(18):
        x = (k * 70 + lt * 30) % (W + 70) - 35
        d.line([(x, 880 + (k * 13) % 100), (x + 36, 880 + (k * 13) % 100)], fill=(255, 196, 140, 255), width=3)
    d.rectangle([0, 1000, W, H], fill=(226, 196, 140, 255))
    fr.alpha_composite(lay)
    d = ImageDraw.Draw(fr)
    palmera(d, 90, 1010, 1.0, lt, seed=7, lado=1, hoja=(36, 96, 60), tronco=(96, 64, 44))
    iglesia(d, 812, 1112, 0.8 + 0.02 * ease_in_out(lt / D))
    # familias que caminan a la iglesia
    for k, (x0, pl, c, falda) in enumerate([(220, PIELES[0], (240, 240, 236), None), (300, PIELES[2], None, (60, 120, 190)),
                                            (380, PIELES[4], None, (230, 200, 60))]):
        x = x0 + lt * 34
        ph = lt * 5 + k
        persona(d, x, 1150 - k * 4, 1.6 if k < 2 else 1.15, pl, c or (240, 240, 236), (60, 60, 80), bi=0.3, bd=0.3,
                pi=0.3 * math.sin(ph), pd=-0.3 * math.sin(ph), mira=1, nina=falda is not None, falda=falda)
    ta = T('fe', 'tuvalu'); t2 = T('fe', 'tuvalu', 1) - 0.2
    q = eb(prog(lt, t2, 0.45))
    if q > 0 and not LIMPIO[0]:
        cinta = Image.new('RGBA', (820, 120), (0, 0, 0, 0)); dc = ImageDraw.Draw(cinta)
        dc.polygon([(0, 20), (60, 20), (60, 100), (0, 100), (24, 60)], fill=(150, 30, 40))
        dc.polygon([(820, 20), (760, 20), (760, 100), (820, 100), (796, 60)], fill=(150, 30, 40))
        dc.rounded_rectangle([40, 8, 780, 92], 14, fill=(206, 50, 58), outline=GOLD, width=4)
        dc.text((410, 52), 'TUVALU PARA DIOS', font=font('lora', 54, 'Bold'), fill=(255, 244, 220), anchor='mm')
        pega(fr, cinta, 430, 872, (0.6 + 0.4 * q) * 0.8, sombra=True)
    titulo(fr, lt, 'EL LEMA DE TU PAÍS', '«Tuvalu mo te Atua»', t0=max(0.05, ta - 0.35), size=96, col=CREAM, y1=598)
    fuente(fr, 'Lema del escudo de Tuvalu', lt, t0=ta + 0.3, y=1232)

def draga(d, x, y, s, t):
    d.polygon([(x - 140 * s, y - 40 * s), (x + 140 * s, y - 40 * s), (x + 110 * s, y + 10 * s), (x - 120 * s, y + 10 * s)], fill=(214, 70, 50))
    d.rectangle([x - 60 * s, y - 110 * s, x + 40 * s, y - 40 * s], fill=(246, 246, 240))
    d.rectangle([x - 46 * s, y - 96 * s, x + 26 * s, y - 72 * s], fill=(110, 170, 210))
    d.line([(x + 40 * s, y - 60 * s), (x + 150 * s, y - 150 * s)], fill=(250, 196, 40), width=max(3, int(9 * s)))

def s_mar(fr, lt, D):
    fr.alpha_composite(cielo('dia'))
    sol(fr, 950, 330, 56)
    tt = T('mar', 'tu'); t15 = T('mar', '15')
    sube = ease_in_out(prog(lt, 0.0, tt))
    yw = 1070 - 70 * sube
    lay = capa(); d = ImageDraw.Draw(lay)
    d.rectangle([0, yw, W, H], fill=(30, 140, 180, 255))
    for k in range(14):
        x = (k * 90 + lt * 80) % (W + 90) - 45
        d.arc([x - 40, yw - 16, x + 40, yw + 16], 200, 340, fill=(220, 246, 250, 255), width=4)
    # orilla antigua (izquierda)
    d.polygon([(0, 1010), (300, 1010), (360, 1080), (360, H), (0, H)], fill=(236, 214, 160, 255))
    fr.alpha_composite(lay)
    d = ImageDraw.Draw(fr)
    palmera(d, 120, 1012, 0.9, lt, seed=2, lado=1)
    u = ease_out(prog(lt, tt - 0.1, max(0.5, D - tt - 0.3)))
    if u > 0:
        # tierra nueva que crece junto a la orilla
        top = 1080 - 90 * u
        d.polygon([(360, 1080), (360, top), (360 + 520 * u, top + 6), (380 + 560 * u, 1080)], fill=(244, 226, 176))
        draga(d, 820, yw + 6, 1.0, lt)
        lay = capa(); dl = ImageDraw.Draw(lay)
        for k in range(26):
            v = ((lt * 1.2 + k / 26) % 1.0)
            px = 970 + (500 - 970) * v; py = yw - 150 - 260 * math.sin(math.pi * v) * 0.6 + 140 * v
            dl.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(236, 210, 150, 230))
        fr.alpha_composite(lay)
        ha = 15.3 * clamp((lt - tt) / 1.6)
        rotulo(fr, 640, top - 70, f'+{ha:.1f} ha'.replace('.', ','), 60, AMAR, min(1, u * 3))
        q = eb(prog(lt, t15 + 0.3, 0.4))
        if q > 0 and not LIMPIO[0]:
            pega(fr, chip_img('Con el PNUD y socios: 7,3 ha + 8 ha', (20, 60, 100), 30), 600, 1180, 0.6 + 0.4 * q)
    if lt < tt - 0.1:
        titulo(fr, lt, 'MIENTRAS TANTO', 'el mar sube', t0=0.05, size=120, col=CREAM)
    else:
        titulo(fr, lt - (tt - 0.1), 'PERO TU PAÍS CREÓ', ['más de 15 hectáreas', 'de tierra nueva'], t0=0.0, size=100, col=AMAR, acento=CREAM)
    fuente(fr, 'PNUD · Proyecto TCAP (Funafuti)', lt, t0=tt + 0.4, y=1250)

CAJA_SORTEO = (130.0, -44.0, 200.0, 4.0)
def s_sorteo(fr, lt, D):
    ppd = 15
    base = mapa_pac(ppd, CAJA_SORTEO, 'noche')
    k = W / base.width
    mp = base.resize((W, int(base.height * k)), Image.LANCZOS)
    fr.alpha_composite(fondo_noche_mapa())
    fr.alpha_composite(mp, (0, 640))
    d = ImageDraw.Draw(fr)
    tx, ty = pac_xy(*TUV_LL, ppd, CAJA_SORTEO); ax, ay = pac_xy(*AUS_LL, ppd, CAJA_SORTEO)
    tx, ty, ax, ay = tx * k, ty * k + 640, ax * k, ay * k + 640
    ta = T('sorteo', 'australia')
    u = ease_in_out(prog(lt, ta - 0.2, 1.4))
    lay = capa(); dl = ImageDraw.Draw(lay)
    for j in range(int(u * 50)):
        v = j / 50
        x = tx + (ax - tx) * v; y = ty + (ay - ty) * v - 170 * math.sin(math.pi * v)
        dl.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 255, 255, 200))
    fr.alpha_composite(lay)
    pin(d, tx, ty, 14, (255, 196, 0))
    rotulo(fr, tx, ty + 30, 'TUVALU', 30)
    rotulo(fr, ax - 20, ay + 40, 'AUSTRALIA', 30, (255, 240, 200), ease_out(prog(lt, ta, 0.3)))
    tb = tombola_img(150, lt * 3.4)
    pega(fr, tb, 760, 1080, 1.0, sombra=True)
    t280 = T('sorteo', '280')
    q = eb(prog(lt, t280 - 0.2, 0.5))
    if q > 0:
        bx, by, r = 760 - 300 * q, 1010 - 40 * q, 90 * q
        lay = capa(); dl = ImageDraw.Draw(lay)
        dl.ellipse([bx - r, by - r, bx + r, by + r], fill=AMAR + (255,), outline=(255, 255, 255, 255), width=5)
        dl.text((bx, by + 2), '280', font=font('anton', max(10, int(80 * q))), fill=(20, 20, 30, 255), anchor='mm')
        fr.alpha_composite(lay)
    if lt < ta - 0.2:
        titulo(fr, lt, None, 'El sorteo', t0=0.05, size=140, col=AMAR)
    else:
        titulo(fr, lt - (ta - 0.2), 'CADA AÑO, AUSTRALIA SORTEA', 'hasta 280 visas', t0=0.0, size=118, col=AMAR)
    fuente(fr, 'Gobierno de Australia (DFAT) · tratado Falepili', lt, t0=0.6, y=1232)

def s_inscritos(fr, lt, D):
    fr.alpha_composite(fondo_calido())
    polvo(fr, lt + 40, 30, seed=13)
    t8 = T('inscritos', '8')
    u = ease_out(prog(lt, 0.2, max(0.6, t8 + 0.4)))
    base_y = 1130; hmax = 380
    h2_ = hmax * u
    lay = capa(); dl = ImageDraw.Draw(lay)
    rng = random.Random(5)
    for k in range(16):
        x = 620 + rng.uniform(0, 220); y0 = 740 + ((lt * 380 + k * 70) % 440)
        if y0 < base_y - h2_ - 70:
            dl.rounded_rectangle([x - 22, y0 - 13, x + 22, y0 + 13], 5, fill=(250, 210, 90, 220))
    fr.alpha_composite(lay)
    d = ImageDraw.Draw(fr)
    # barra de cupos (280) y barra de inscritos (8 700), a la misma escala
    h1 = hmax * 280 / 8700; h2 = hmax * u
    d.rounded_rectangle([200, base_y - max(14, h1), 420, base_y], 10, fill=GOLD)
    d.rounded_rectangle([620, base_y - max(14, h2), 840, base_y], 10, fill=(240, 236, 226))
    d.line([(150, base_y), (930, base_y)], fill=(255, 255, 255), width=4)
    rotulo(fr, 310, base_y - max(14, h1) - 50, '280 visas', 44, AMAR)
    v = int(8700 * u)
    rotulo(fr, 730, base_y - max(14, h2) - 52, f'{v // 1000} {v % 1000:03d}+' if v >= 1000 else f'{v}', 52, (255, 255, 255))
    rotulo(fr, 730, base_y + 40, 'inscritos', 34, (255, 240, 200))
    rotulo(fr, 310, base_y + 40, 'cada año', 34, (255, 240, 200))
    titulo(fr, lt, 'PARA EL PRIMER SORTEO (2025) SE ANOTARON', 'más de 8 700', t0=0.05, size=130, col=CREAM)
    fuente(fr, 'SBS (Australia), enero de 2026', lt, t0=0.6, y=1236)

def s_familia(fr, lt, D):
    fr.alpha_composite(cielo('dia'))
    nubes(fr, lt + 44, y0=200, n=4, seed=5, vel=12)
    lay = capa(); d = ImageDraw.Draw(lay)
    d.rectangle([0, 1080, W, H], fill=(120, 124, 132, 255))
    for x in range(0, W, 140):
        d.rounded_rectangle([x + (int(lt * 40) % 140) - 140, 1160, x + 70 + (int(lt * 40) % 140) - 140, 1170], 4, fill=(236, 236, 230, 255))
    fr.alpha_composite(lay)
    d = ImageDraw.Draw(fr)
    avion_lateral(d, 760, 900, 1.9)
    d.rectangle([450, 930, 500, 1080], fill=(200, 200, 206))
    d.polygon([(400, 1080), (550, 1080), (500, 930), (450, 930)], fill=(186, 186, 194))
    # familia: papá, mamá y sus cuatro hijos, con maletas
    x0 = 120 + 70 * ease_out(prog(lt, 0.0, D))
    ph = lt * 4.5
    miembros = [(0, 2.0, PIELES[1], (40, 90, 160), None, False), (95, 1.9, PIELES[4], None, (196, 80, 100), True),
                (180, 1.3, PIELES[2], (250, 196, 40), None, False), (245, 1.2, PIELES[0], None, (60, 170, 110), True),
                (305, 1.05, PIELES[5], (240, 120, 40), None, False), (360, 0.9, PIELES[3], None, (120, 90, 200), True)]
    tk = T('familia', '4')
    for k, (dx, s, pl, cam_, falda, nina) in enumerate(miembros):
        if k >= 2 and lt < tk - 0.3 + (k - 2) * 0.12:
            continue
        x = x0 + dx
        persona(d, x, 1150, s, pl, cam_ or (240, 240, 236), (50, 50, 70), bi=0.25, bd=0.6, pi=0.3 * math.sin(ph + k), pd=-0.3 * math.sin(ph + k),
                nina=nina, falda=falda, mira=1)
        if k < 2:
            maleta(d, x + 30 * s, 1150, s, [(60, 120, 200), (200, 70, 80)][k])
    tc = T('familia', 'corazón')
    q = eb(prog(lt, tc - 0.35, 0.5))
    if q > 0:
        hx, hy = x0 + 190, 850 - 16 * math.sin(lt * 3)
        corazon(d, hx, hy, 70 * q, (64, 160, 220))
        if q > 0.6:
            for nom, lo, la in ISLAS:
                sx_ = hx - 30 * q + (lo - 176.1) / 3.8 * 60 * q
                sy_ = hy - 40 * q + (-5.7 - la) / 5.1 * 70 * q
                estrella(d, sx_, sy_, 7 * q, (255, 220, 60))
    if lt < tc - 0.45:
        titulo(fr, lt, 'UNA FAMILIA LLEGÓ', 'con sus 4 hijos', t0=0.05, size=110, col=CREAM)
    else:
        titulo(fr, lt - (tc - 0.45), 'Y DICE QUE TUVALU SIEMPRE ESTARÁ', 'en su corazón', t0=0.0, size=110, col=AMAR)
    fuente(fr, 'SBS (Australia), enero de 2026', lt, t0=0.6, y=1232)

def s_pregunta(fr, lt, D):
    izq = deg_v(W // 2, H, [(0, (40, 90, 160)), (1, (120, 180, 230))])
    der = deg_v(W - W // 2, H, [(0, (30, 130, 120)), (1, (120, 210, 190))])
    fr.alpha_composite(izq, (0, 0)); fr.alpha_composite(der, (W // 2, 0))
    d = ImageDraw.Draw(fr)
    d.line([(W // 2, 640), (W // 2, 1260)], fill=(255, 255, 255), width=6)
    avion_mapa(d, 270 + 30 * math.sin(lt * 2), 860 - 40 * lt, 2.2, -0.5)
    palmera(d, 820, 1080, 1.0, lt, seed=9, lado=-1)
    d.ellipse([650, 1040, 1000, 1120], fill=(240, 222, 168))
    tu(d, W / 2, 1220, 2.0, bi=0.2, bd=2.3 + 0.2 * math.sin(lt * 4), mira=math.sin(lt * 2), boca='o')
    rotulo(fr, 280, 1150, 'ME IRÍA', 42, (255, 255, 255), ease_out(prog(lt, T('pregunta', 'irías') - 0.1, 0.3)))
    rotulo(fr, 775, 1150, 'ME QUEDARÍA', 42, (255, 255, 255), ease_out(prog(lt, T('pregunta', 'quedarías') - 0.1, 0.3)))
    titulo(fr, lt, 'CUÉNTANOS EN LOS COMENTARIOS', ['¿Te irías', 'o te quedarías?'], t0=0.05, size=104, acento=AMAR)

CAJA_ENVIA = (160.0, -46.0, 310.0, 18.0)
def s_envia(fr, lt, D):
    ppd = 7.2
    base = mapa_pac(ppd, CAJA_ENVIA)
    k = W / base.width
    mp = base.resize((W, int(base.height * k)), Image.LANCZOS)
    fr.alpha_composite(deg_v(W, H, [(0, (16, 54, 92)), (1, (12, 40, 70))]))
    y_map = 720
    fr.alpha_composite(mp, (0, y_map))
    lx, ly = pac_xy(*LIMA_LL, ppd, CAJA_ENVIA); tx, ty = pac_xy(*TUV_LL, ppd, CAJA_ENVIA)
    lx, ly, tx, ty = lx * k, ly * k + y_map, tx * k, ty * k + y_map
    d = ImageDraw.Draw(fr)
    pin(d, lx, ly, 16, (226, 50, 50)); pin(d, tx, ty, 16, (255, 196, 0))
    rotulo(fr, lx - 10, ly + 34, 'LIMA', 32); rotulo(fr, tx, ty + 34, 'TUVALU', 32)
    u = ease_in_out(prog(lt, 0.2, D - 0.2))
    def curva(v):
        return lx + (tx - lx) * v, ly + (ty - ly) * v - 240 * math.sin(math.pi * v)
    lay = capa(); dl = ImageDraw.Draw(lay)
    for j in range(int(u * 60)):
        x, y = curva(j / 60)
        dl.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 255, 255, 200))
    fr.alpha_composite(lay)
    x, y = curva(u); x2, y2 = curva(min(1, u + 0.01))
    avion_mapa(d, x, y, 1.3, math.atan2(y2 - y, x2 - x + 1e-6))
    titulo(fr, lt, 'A QUIEN SUEÑA CON VIVIR EN UNA ISLA', 'Envíaselo', t0=0.05, size=150, col=AMAR)

def s_siguenos(fr, lt, D):
    fr.alpha_composite(fondo_noche_mapa())
    d = ImageDraw.Draw(fr)
    x0, y0, sw = 75, 800, 31
    for k in range(30):
        x = x0 + k * sw
        if k < 4:
            col = GOLD
        elif k == 4:
            col = _mix((70, 66, 76), (240, 232, 214), 0.5 + 0.5 * math.sin(lt * 8))
        else:
            col = (70, 66, 76)
        d.rounded_rectangle([x, y0, x + sw - 6, y0 + 70], 7, fill=col)
    for k, nom in enumerate(['01 · Vaticano', '02 · Mónaco', '03 · Nauru', '04 · Tuvalu']):
        a = ease_out(prog(lt, 0.1 + k * 0.2, 0.3))
        check(d, x0 + 30, y0 + 126 + k * 64, 26, GOLD)
        rotulo(fr, x0 + 64, y0 + 126 + k * 64, nom, 40, CREAM, a, anchor='lm', stroke=(14, 22, 44))
    tn = T('siguenos', 'número'); tdn = T('siguenos', 'dentro')
    q = ease_out(prog(lt, tn - 0.25, 0.35))
    rotulo(fr, x0 + 64, y0 + 126 + 4 * 64 + 6, '05 · ¿Cuál será?', 42, AMAR, q, anchor='lm', stroke=(14, 22, 44))
    p = eb(prog(lt, tdn - 0.2, 0.45))
    if p > 0:
        cx, cy = 720, 1040
        d.rounded_rectangle([cx - 120 * p, cy - 90 * p, cx + 120 * p, cy + 90 * p], int(30 * p), fill=(70, 120, 90), outline=(255, 255, 255), width=4)
        d.ellipse([cx - 26 * p + 10, cy - 26 * p - 6, cx + 26 * p + 10, cy + 26 * p - 6], fill=AMAR, outline=(255, 255, 255), width=3)
        rotulo(fr, cx, cy + 130 * p, '¿un país dentro de otro?', 30, (255, 240, 200), min(1, p))
    pul = 1 + 0.04 * max(0, math.sin(lt * 5.2))
    titulo(fr, lt, 'NO TE PIERDAS EL N.° 5', 'Síguenos', t0=0.05, size=int(146 * pul), col=CREAM)

ESC = {'gancho': s_gancho, 'promesa': s_promesa, 'reserva': s_reserva, 'tamano': s_tamano, 'lima': s_lima,
       'vecinos': s_vecinos, 'altura': s_altura, 'pista': s_pista, 'fe': s_fe, 'mar': s_mar, 'sorteo': s_sorteo,
       'inscritos': s_inscritos, 'familia': s_familia, 'pregunta': s_pregunta, 'envia': s_envia, 'siguenos': s_siguenos}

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
    g = capa(); gd = ImageDraw.Draw(g)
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
        lay = capa()
        ImageDraw.Draw(lay).text((W / 2, 945), 'con Francisco Aspillaga', font=font('lora', 56, 'SemiBold'), fill=(246, 196, 84, int(255 * q)), anchor='mm')
        b.alpha_composite(lay)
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
    f = font('mont', 28, 'ExtraBold'); tx = 'SERIE · 04/30'; tw = tam(tx, f)[0]
    im = Image.new('RGBA', (tw + 44, 58), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, tw + 43, 57], 29, fill=(22, 18, 16, 205), outline=GOLD, width=2)
    d.text(((tw + 44) / 2, 30), tx, font=f, fill=CREAM, anchor='mm')
    return im

@functools.lru_cache(maxsize=1)
def portada():
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    LIMPIO[0] = True
    try:
        escena_pista(fr, 2.6, cam=0.08, limpio_tu=True)
    finally:
        LIMPIO[0] = False
    etiqueta_tu(fr, 400 - int(0.08 * (PAN - W)), 1170 - 258, 1.0, 0.0)
    fr.alpha_composite(banda_sup(), (0, 0))
    d = ImageDraw.Draw(fr)
    f1 = font('anton', 86)
    for j, ln in enumerate(['¿QUÉ PAÍS USA LA PISTA', 'DE SU AEROPUERTO', 'COMO CANCHA DE FÚTBOL?']):
        d.text((W / 2, 446 + j * 106), ln, font=f1, fill=AMAR, anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
    d.rounded_rectangle([W / 2 - 300, 722, W / 2 + 300, 794], 36, fill=(14, 18, 34), outline=GOLD, width=3)
    d.text((W / 2, 759), '¿Y SI VIVIERAS ALLÍ?', font=font('mont', 38, 'ExtraBold'), fill=CREAM, anchor='mm')
    fp = font('mont', 30, 'ExtraBold'); txp = 'LOS 30 PAÍSES MÁS PEQUEÑOS · 04/30'; wp = tam(txp, fp)[0] + 90
    d.rounded_rectangle([W / 2 - wp / 2, 1436, W / 2 + wp / 2, 1506], 35, fill=(200, 40, 48))
    d.text((W / 2, 1471), txp, font=fp, fill=(255, 255, 255), anchor='mm')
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

def cabecera(fr, t):
    """Píldora fija del molde 24: «UN DÍA EN TUVALU» (de la promesa a la pregunta)."""
    if LIMPIO[0] or t < INI['tamano'] - LEAD or t >= INI['pregunta'] - LEAD:
        return
    f = font('mont', 30, 'ExtraBold'); tx = 'UN DÍA EN TUVALU'; tw = tam(tx, f)[0]
    w, h = tw + 120, 64
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 32, fill=(14, 18, 34, 225), outline=GOLD, width=3)
    cx, cy = 40, h / 2
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=AMAR)
    for k in range(8):
        a = k * math.pi / 4 + t
        d.line([(cx + math.cos(a) * 16, cy + math.sin(a) * 16), (cx + math.cos(a) * 22, cy + math.sin(a) * 22)], fill=AMAR, width=3)
    d.text((76, h / 2 + 1), tx, font=f, fill=CREAM, anchor='lm')
    fr.alpha_composite(im, (int(W / 2 - w / 2), 352))

def guardalo(fr, t):
    tg = INI['pista'] + 0.45; tf = FIN['pista'] + 0.1
    if tg <= t <= tf and not LIMPIO[0]:
        a = min(ease_out(prog(t, tg, 0.3)), 1 - prog(t, tf - 0.25, 0.25))
        lay = Image.new('RGBA', (W, 140), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        tx = 'Guárdalo para cuando no te lo crean'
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
        cabecera(fr, t)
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
    """Colchón cálido de isla en La mayor (I–V–vi–IV) con punteo suave tipo ukelele, 96 bpm."""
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
    for i in IDS[1:-1]:
        prev = IDS[IDS.index(i) - 1]
        hueco_ = INI[i] - FIN[prev]
        pon(whoosh(0.04, max(0.12, min(0.32, hueco_ - 0.03))), FIN[prev] + 0.01)
    pon(pop(0.045), INI['gancho'] - LEAD + 1.30); pon(pop(0.045), INI['gancho'] - LEAD + 1.85)
    pon(ding(0.04), INI['promesa'] + t_pal('promesa', 'tuvalu') + 0.1)
    for j in range(4):
        pon(pop(0.03), INI['promesa'] + t_pal('promesa', '4º') - 0.35 + j * 0.12)
    pon(pop(0.04), INI['reserva'] + t_pal('reserva', 'sorteo'))
    pon(pop(0.04), INI['tamano'] + t_pal('tamano', 'mide') + 0.55)
    pon(ding(0.035), INI['lima'] + t_pal('lima', 'cabrían') + 0.95)
    for j in range(9):
        pon(tic(0.02), INI['vecinos'] + t_pal('vecinos', '9') + j * 0.13)
    pon(pop(0.035), INI['altura'] + t_pal('altura', 'menos') - 0.1)
    pon(pop(0.05), INI['pista'] + t_pal('pista', 'cancha') + 0.3)
    pon(ding(0.035), INI['fe'] + t_pal('fe', 'tuvalu'))
    pon(pop(0.035), INI['mar'] + t_pal('mar', '15') + 0.3)
    pon(ding(0.04), INI['sorteo'] + t_pal('sorteo', '280') - 0.1)
    pon(pop(0.035), INI['inscritos'] + t_pal('inscritos', '8'))
    pon(pop(0.035), INI['familia'] + t_pal('familia', 'corazón') - 0.2)
    pon(pop(0.035), INI['siguenos'] + t_pal('siguenos', 'dentro') - 0.1)
    fin = int(TOTAL * SR); f = int(0.9 * SR)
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
    print(f'TOTAL {TOTAL:.2f} s · {NFR} cuadros')
    if modo == 'prueba':
        os.makedirs(f'{AQ}/prueba', exist_ok=True)
        for ts in sys.argv[2].split(','):
            cuadro(int(float(ts) * FPS)).save(f'{AQ}/prueba/t{float(ts):05.2f}.png')
    elif modo == 'portada':
        portada().convert('RGB').save(f'{AQ}/portada.jpg', quality=92)
    elif modo == 'audio':
        mezcla(f'{AQ}/audio.wav')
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

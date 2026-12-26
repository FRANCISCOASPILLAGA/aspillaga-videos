"""Nudos de la Historia · Serie 30 países · 05 San Marino (molde 7: lista progresiva con la misma escena).
python3 render_molde7.py prueba t1,t2,...   → PNG de esos segundos (carpeta prueba/)
python3 render_molde7.py hoja [paso]         → hoja de contactos (un cuadro cada «paso» s)
python3 render_molde7.py tiempos            → línea de tiempo
python3 render_molde7.py audio              → audio.wav
python3 render_molde7.py video              → video.mp4 (1080×1920, 30 fps) + portada.jpg
La misma montaña (Monte Titano) en 6 momentos: 301, 1797, 1861, 1944, hoy y Lima (oculto hasta el final),
con una lista numerada que avanza arriba. Ilustración viva hecha con PIL, gratis.
"""
import json, math, os, re, subprocess, sys, functools, random
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, '/home/claude/comun')
from infog import font, tam, clamp, ease_out, ease_in_out, ease_back, prog, simbolo, pildora_marca, GOLD, CREAM, BROWN, W, H, GF
from infog import _mix

AQ = os.path.dirname(os.path.abspath(__file__))
FPS = 30; T_VOZ = 0.27; COLA = 0.52; GAP = 0.10
GAPS = {'promesa': 0.16, 'firma': 0.18, 'envia': 0.18}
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
SUELO = 1208
NAVY = (14, 18, 34); AMAR = (255, 212, 0); ROJO = (206, 40, 48); AZUL_SM = (94, 178, 236)
NARANJA = (246, 150, 40)

def eb(x):
    return ease_back(x) if x > 1e-6 else 0.0

def capa():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))

@functools.lru_cache(maxsize=64)
def lora_it(size, var='SemiBold Italic'):
    f = ImageFont.truetype(f'{GF}/Lora-Italic-Variable.ttf', size)
    f.set_variation_by_name(var)
    return f

# ================= tiempos de palabra (voz → subtítulos) =================
HABLADO = {'5º': 'quinto', '6': 'seis', '301': 'trescientos uno', '1797': 'mil setecientos noventa y siete',
           '1861': 'mil ochocientos sesenta y uno', '100': 'cien', '000': 'mil', '34': 'treinta y cuatro', '2': 'dos',
           '33': 'treinta y tres', 'n°': 'número'}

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
SIN_SUB = {'firma', 'cita'}
def subtitulos(fr, t):
    if t < T_VOZ - 0.05:
        return
    act = None
    for i in IDS:
        if t >= INI[i] - 0.05:
            act = i
    if act is None or act in SIN_SUB:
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
            a = 255 if dicha else 215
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
    h = 820; a = np.zeros((h, W), dtype=np.uint8)
    for y in range(h):
        k = y / h
        a[y, :] = int(165 * (1 - k) ** 1.5)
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
def fuente(fr, texto, lt, t0=0.4, y=1236, x=490, hasta=None):
    if LIMPIO[0]:
        return
    if DIFERIR[0]:
        DIFERIDOS.append(lambda f_: _fuente(f_, texto, lt, t0, y, x, hasta)); return
    _fuente(fr, texto, lt, t0, y, x, hasta)

def _fuente(fr, texto, lt, t0=0.4, y=1236, x=510, hasta=None):
    a = ease_out(prog(lt, t0, 0.35))
    if hasta is not None:
        a = min(a, 1 - prog(lt, hasta, 0.25))
    if a <= 0:
        return
    f = font('pop_m', 26); tw = tam(texto, f)[0]
    while tw > 800 and f.size > 18:
        f = font('pop_m', f.size - 1); tw = tam(texto, f)[0]
    x = min(max(x, 60 + (tw + 44) / 2), 920 - (tw + 44) / 2)
    w, h = tw + 44, 50
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 25, fill=(0, 0, 0, 200), outline=(255, 255, 255, 60))
    d.text((w / 2, h / 2 + 1), texto, font=f, fill=(240, 237, 230), anchor='mm')
    im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(x - w / 2), int(y - h / 2)))

def chip(fr, cx, cy, texto, lt, t0, fondo=ROJO, size=40, col=(255, 255, 255), hasta=None):
    if LIMPIO[0]:
        return
    if DIFERIR[0]:
        DIFERIDOS.append(lambda f_: _chip(f_, cx, cy, texto, lt, t0, fondo, size, col, hasta)); return
    _chip(fr, cx, cy, texto, lt, t0, fondo, size, col, hasta)

def _chip(fr, cx, cy, texto, lt, t0, fondo=ROJO, size=40, col=(255, 255, 255), hasta=None):
    a = prog(lt, t0, 0.3)
    if a <= 0:
        return
    al = 1.0 if hasta is None else 1 - prog(lt, hasta, 0.25)
    if al <= 0:
        return
    f = font('mont', size, 'ExtraBold'); tw = tam(texto, f)[0]
    w, h = tw + 64, size + 40
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=fondo + (240,), outline=(255, 255, 255, 200), width=3)
    d.text((w / 2, h / 2 + 1), texto, font=f, fill=col, anchor='mm')
    sc = 0.7 + 0.3 * ease_back(a)
    im = im.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.BILINEAR)
    if al < 1:
        im = con_alfa(im, al)
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def rotulo(fr, x, y, texto, size=34, col=(255, 255, 255), a=1.0, anchor='mm', stroke=(10, 14, 28), fnt=None):
    """Texto con borde, con transparencia real (en capa)."""
    if LIMPIO[0] or a <= 0:
        return
    f = fnt or font('mont', size, 'ExtraBold')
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

def estrella(d, x, y, r, col):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    d.polygon(pts, fill=col)

def candado(d, cx, cy, s, cierre=1.0, col=GOLD):
    """Candado: el arco baja al cerrarse (cierre 0 → abierto, 1 → cerrado)."""
    lw = max(4, int(s * 0.16))
    up = (1 - cierre) * s * 0.45
    d.arc([cx - s * 0.55, cy - s * 1.25 - up, cx + s * 0.55, cy - s * 0.15 - up], 180, 360, fill=col, width=lw)
    d.line([(cx - s * 0.55 + lw / 2 - 1, cy - s * 0.7 - up), (cx - s * 0.55 + lw / 2 - 1, cy - s * 0.25)], fill=col, width=lw)
    d.line([(cx + s * 0.55 - lw / 2, cy - s * 0.7 - up), (cx + s * 0.55 - lw / 2, cy - s * 0.25 - (up if cierre < 1 else 0))], fill=col, width=lw)
    d.rounded_rectangle([cx - s * 0.8, cy - s * 0.3, cx + s * 0.8, cy + s * 0.75], int(s * 0.16), fill=col, outline=(90, 60, 10), width=3)
    d.ellipse([cx - s * 0.13, cy + s * 0.05, cx + s * 0.13, cy + s * 0.31], fill=(70, 46, 8))
    d.rectangle([cx - s * 0.05, cy + s * 0.25, cx + s * 0.05, cy + s * 0.5], fill=(70, 46, 8))

def nube(d, x, y, s, col=(255, 255, 255)):
    for (dx, dy, r) in [(-52, 8, 32), (-16, -12, 42), (28, -4, 38), (62, 10, 28), (0, 14, 40)]:
        d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=col)

def nubes(fr, t, y0=330, n=4, seed=2, vel=10, col=(255, 255, 255), a=200, esc=1.0):
    lay = capa(); d = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(n):
        x = (rng.uniform(-100, W + 100) + t * vel * rng.uniform(0.6, 1.4)) % (W + 400) - 200
        y = y0 + rng.uniform(-60, 140)
        nube(d, x, y, esc * rng.uniform(0.7, 1.15), col + (a,))
    fr.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))

def polvo(fr, t, n=36, col=(255, 226, 170), seed=3, a=90, y0=0, y1=H):
    lay = capa(); d = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(n):
        x = (rng.uniform(0, W) + t * rng.uniform(6, 22)) % W
        y = y0 + (rng.uniform(0, y1 - y0) - t * rng.uniform(10, 30)) % (y1 - y0)
        r = rng.uniform(1.5, 4)
        al = int(a * (0.5 + 0.5 * math.sin(t * rng.uniform(1, 3) + k)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (max(0, al),))
    fr.alpha_composite(lay)

# ================= personajes (cabeza redonda, ojos de línea) =================
def persona(d, x, y, s, piel, camisa, short=(46, 56, 92), pelo=(34, 24, 20), bi=0.22, bd=0.22, pi=0.0, pd=0.0,
            nina=False, falda=None, mira=0.0, boca='sonrisa', calvo=False):
    """Personaje de pie (y = suelo). Brazos: 0 abajo, + hacia afuera/arriba. Piernas: 0 rectas."""
    lw = max(2, int(8 * s))
    hip_y = y - 30 * s; sh_y = y - 62 * s
    for sg, a in ((-1, pi), (1, pd)):
        hx = x + sg * 6 * s
        fx = hx + math.sin(a) * 28 * s; fy = hip_y + math.cos(a) * 28 * s
        d.line([(hx, hip_y), (fx, fy)], fill=piel if not falda else _mix(falda, (0, 0, 0), 0.25), width=lw)
        d.ellipse([fx - 7 * s, fy - 4 * s, fx + 9 * s, fy + 4 * s], fill=(40, 34, 30))
    if falda:
        d.polygon([(x - 13 * s, sh_y - 5 * s), (x + 13 * s, sh_y - 5 * s), (x + 21 * s, hip_y + 16 * s), (x - 21 * s, hip_y + 16 * s)], fill=falda)
    else:
        d.rounded_rectangle([x - 12 * s, hip_y - 7 * s, x + 12 * s, hip_y + 7 * s], int(4 * s), fill=short)
        d.rounded_rectangle([x - 14 * s, sh_y - 6 * s, x + 14 * s, hip_y], int(8 * s), fill=camisa)
    manga = falda if falda else camisa
    manos = []
    for sg, a in ((-1, bi), (1, bd)):
        sx = x + sg * 12 * s
        ux, uy = math.sin(a) * sg, math.cos(a)
        mx, my = sx + ux * 11 * s, sh_y + uy * 11 * s
        ex, ey = sx + ux * 27 * s, sh_y + uy * 27 * s
        d.line([(mx, my), (ex, ey)], fill=piel, width=lw)
        d.line([(sx, sh_y), (mx, my)], fill=manga, width=lw + 2)
        d.ellipse([ex - 4.6 * s, ey - 4.6 * s, ex + 4.6 * s, ey + 4.6 * s], fill=piel)
        manos.append((ex, ey))
    hy = y - 82 * s
    if nina:
        d.rounded_rectangle([x - 18 * s, hy - 10 * s, x - 8 * s, hy + 17 * s], int(4 * s), fill=pelo)
        d.rounded_rectangle([x + 8 * s, hy - 10 * s, x + 18 * s, hy + 17 * s], int(4 * s), fill=pelo)
    d.ellipse([x - 14 * s, hy - 14 * s, x + 14 * s, hy + 14 * s], fill=piel)
    if not calvo:
        d.chord([x - 15 * s, hy - 16 * s, x + 15 * s, hy + 5 * s], 180, 360, fill=pelo)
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
    elif boca == 'seria':
        d.line([(x - 4 * s + ox, hy + 6 * s), (x + 4 * s + ox, hy + 6 * s)], fill=(120, 50, 44), width=max(1, int(1.7 * s)))
    return manos, hy

def barba(d, x, hy, s, col, mira=0.0, solo_menton=False):
    ox = mira * 3 * s
    if solo_menton:
        d.chord([x - 12 * s + ox, hy + 1 * s, x + 12 * s + ox, hy + 21 * s], 0, 180, fill=col)
    else:
        d.chord([x - 14 * s + ox, hy - 3 * s, x + 14 * s + ox, hy + 22 * s], 0, 180, fill=col)
        d.arc([x - 5 * s + ox, hy + 4 * s, x + 5 * s + ox, hy + 10 * s], 20, 160, fill=(120, 50, 44), width=max(1, int(1.7 * s)))

def bicornio(d, x, hy, s, col=(26, 26, 34)):
    d.chord([x - 26 * s, hy - 30 * s, x + 26 * s, hy - 2 * s], 180, 360, fill=col)
    d.polygon([(x - 30 * s, hy - 10 * s), (x + 30 * s, hy - 10 * s), (x + 22 * s, hy - 5 * s), (x - 22 * s, hy - 5 * s)], fill=col)
    d.ellipse([x - 5 * s, hy - 24 * s, x + 5 * s, hy - 14 * s], fill=(40, 80, 200), outline=(250, 250, 250), width=max(1, int(1.6 * s)))
    d.ellipse([x - 2 * s, hy - 21 * s, x + 2 * s, hy - 17 * s], fill=(220, 40, 50))

def chistera(d, x, hy, s, col=(22, 22, 26)):
    d.rectangle([x - 11 * s, hy - 46 * s, x + 11 * s, hy - 12 * s], fill=col)
    d.rounded_rectangle([x - 18 * s, hy - 14 * s, x + 18 * s, hy - 8 * s], int(3 * s), fill=col)
    d.rectangle([x - 11 * s, hy - 19 * s, x + 11 * s, hy - 15 * s], fill=(70, 70, 78))

def tocco(d, x, hy, s, col=(20, 20, 28)):
    d.rounded_rectangle([x - 15 * s, hy - 24 * s, x + 15 * s, hy - 9 * s], int(5 * s), fill=col)
    d.ellipse([x - 4 * s, hy - 28 * s, x + 4 * s, hy - 21 * s], fill=col)

def cuello_blanco(d, x, y, s):
    sh_y = y - 62 * s
    d.polygon([(x - 13 * s, sh_y - 6 * s), (x + 13 * s, sh_y - 6 * s), (x + 6 * s, sh_y + 6 * s), (x - 6 * s, sh_y + 6 * s)], fill=(250, 250, 250))

def regente(d, x, y, s, mira=0.0, bd=0.25, bi=0.2, boca='sonrisa'):
    """Capitán Regente: túnica negra con cuello blanco y birrete."""
    manos, hy = persona(d, x, y, s, (232, 190, 150), (18, 18, 24), falda=(22, 22, 30), pelo=(80, 66, 56), bi=bi, bd=bd, mira=mira, boca=boca)
    cuello_blanco(d, x, y, s)
    tocco(d, x, hy, s)
    return manos, hy

def martillo(d, x, y, s, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    hx, hy = x + ca * 26 * s, y + sa * 26 * s
    d.line([(x, y), (hx, hy)], fill=(120, 80, 44), width=max(2, int(4 * s)))
    px, py = -sa, ca
    d.polygon([(hx + px * 8 * s - ca * 4 * s, hy + py * 8 * s - sa * 4 * s), (hx - px * 8 * s - ca * 4 * s, hy - py * 8 * s - sa * 4 * s),
               (hx - px * 8 * s + ca * 5 * s, hy - py * 8 * s + sa * 5 * s), (hx + px * 8 * s + ca * 5 * s, hy + py * 8 * s + sa * 5 * s)], fill=(110, 116, 128))

def farol(d, x, y, s, fr=None, t=0.0):
    d.line([(x, y - 22 * s), (x, y - 12 * s)], fill=(60, 50, 40), width=max(1, int(2 * s)))
    d.rounded_rectangle([x - 7 * s, y - 12 * s, x + 7 * s, y + 6 * s], int(2 * s), fill=(255, 210, 120), outline=(70, 56, 40), width=max(1, int(2 * s)))
    if fr is not None:
        brillo(fr, x, y - 3 * s, 26 * s * (1 + 0.06 * math.sin(t * 9)), (255, 190, 100), 0.35)

def bulto(d, x, y, s, col=(170, 120, 80)):
    d.ellipse([x - 13 * s, y - 11 * s, x + 13 * s, y + 11 * s], fill=col, outline=_mix(col, (0, 0, 0), 0.35), width=max(1, int(2 * s)))
    d.line([(x - 4 * s, y - 11 * s), (x + 3 * s, y - 16 * s)], fill=_mix(col, (0, 0, 0), 0.35), width=max(1, int(2 * s)))

def celular(d, x, y, s):
    d.rounded_rectangle([x - 5 * s, y - 9 * s, x + 5 * s, y + 9 * s], int(2 * s), fill=(30, 30, 40))
    d.rectangle([x - 3.5 * s, y - 7 * s, x + 3.5 * s, y + 6 * s], fill=(120, 200, 250))

# ================= el escenario: Monte Titano =================
DY = 40
CRESTA = [(x, y + DY) for x, y in [(-30, 1350), (60, 1300), (150, 1245), (240, 1182), (320, 1118), (390, 1062), (432, 1030), (462, 1012), (492, 1014),
          (530, 1004), (575, 982), (620, 964), (660, 958), (696, 963), (732, 980), (772, 996), (812, 1006), (848, 1010),
          (876, 1004), (900, 1016), (920, 1046), (936, 1094), (952, 1152), (972, 1210), (1000, 1262), (1036, 1302), (1110, 1336)]]
PICOS = {'guaita': (468, 1012 + DY), 'cesta': (662, 958 + DY), 'montale': (872, 1006 + DY)}

def cresta_y(x):
    for (x0, y0), (x1, y1) in zip(CRESTA, CRESTA[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / max(1e-6, x1 - x0)
    return CRESTA[-1][1]

ERAS = {
    'alba': dict(cielo=[(0, (40, 34, 98)), (0.30, (132, 74, 140)), (0.47, (236, 128, 122)), (0.58, (255, 186, 140)), (1, (255, 206, 160))],
                 roca=(232, 184, 158), roca_s=(132, 104, 128), bosque=(64, 128, 92), bosque2=(46, 98, 80), colina=(176, 120, 150),
                 colina2=(140, 98, 140), mar=(236, 150, 150), suelo=(98, 120, 76), sol=(930, 1080), solcol=(255, 214, 150)),
    'tarde': dict(cielo=[(0, (30, 70, 122)), (0.30, (72, 128, 172)), (0.50, (238, 168, 104)), (0.60, (255, 204, 138)), (1, (255, 218, 160))],
                  roca=(236, 200, 152), roca_s=(126, 112, 128), bosque=(70, 140, 84), bosque2=(50, 108, 76), colina=(150, 140, 160),
                  colina2=(112, 110, 146), mar=(240, 184, 130), suelo=(106, 132, 72), sol=(150, 1040), solcol=(255, 222, 150)),
    'dia': dict(cielo=[(0, (44, 116, 200)), (0.42, (112, 182, 236)), (0.58, (196, 228, 248)), (1, (214, 238, 250))],
                roca=(234, 220, 196), roca_s=(150, 154, 172), bosque=(62, 146, 82), bosque2=(42, 116, 72), colina=(130, 170, 150),
                colina2=(104, 146, 150), mar=(90, 160, 214), suelo=(96, 150, 70), sol=(910, 420), solcol=(255, 246, 210)),
    'noche': dict(cielo=[(0, (6, 10, 30)), (0.40, (16, 26, 66)), (0.58, (34, 46, 98)), (1, (38, 50, 100))],
                  roca=(84, 92, 132), roca_s=(46, 52, 86), bosque=(30, 56, 66), bosque2=(22, 42, 56), colina=(44, 56, 96),
                  colina2=(34, 44, 82), mar=(50, 66, 120), suelo=(30, 44, 52), sol=(905, 402), solcol=(240, 240, 214)),
    'hoy': dict(cielo=[(0, (30, 112, 214)), (0.42, (96, 176, 242)), (0.58, (190, 226, 252)), (1, (206, 234, 252))],
                roca=(240, 226, 200), roca_s=(156, 160, 182), bosque=(66, 160, 84), bosque2=(44, 126, 70), colina=(126, 184, 140),
                colina2=(98, 156, 140), mar=(70, 156, 224), suelo=(104, 170, 72), sol=(170, 410), solcol=(255, 248, 214)),
}

def torre(d, x, yb, h, w, roca, sombra, lado_luz=-1, merlones=5, ventanas=True, noche=False, pluma=True):
    """Torre con almenas, ventanas y veleta de pluma (yb = base sobre la cresta)."""
    top = yb - h
    d.polygon([(x - w / 2, yb + 10), (x - w / 2, top), (x + w / 2, top), (x + w / 2, yb + 10)], fill=roca)
    if lado_luz < 0:
        d.polygon([(x + w * 0.12, yb + 10), (x + w * 0.12, top), (x + w / 2, top), (x + w / 2, yb + 10)], fill=sombra)
    else:
        d.polygon([(x - w / 2, yb + 10), (x - w / 2, top), (x - w * 0.12, top), (x - w * 0.12, yb + 10)], fill=sombra)
    mw = w * 1.14; mh = h * 0.08
    d.rectangle([x - mw / 2, top - mh * 0.15, x + mw / 2, top + mh * 0.6], fill=_mix(roca, sombra, 0.25))
    n = merlones; step = mw / (2 * n - 1)
    for k in range(n):
        mx = x - mw / 2 + k * 2 * step
        d.rectangle([mx, top - mh * 1.2, mx + step, top], fill=_mix(roca, sombra, 0.15 if k < n / 2 else 0.5))
    if ventanas:
        vc = (255, 200, 110) if noche else (54, 46, 58)
        for k in range(2):
            vy = top + h * (0.3 + 0.28 * k)
            d.rounded_rectangle([x - w * 0.07, vy, x + w * 0.07, vy + h * 0.12], int(w * 0.07), fill=vc)
    if pluma:
        px, py = x, top - mh * 1.2
        d.line([(px, py), (px, py - h * 0.36)], fill=(60, 60, 70), width=max(2, int(w * 0.04)))
        d.polygon([(px, py - h * 0.36), (px + w * 0.34, py - h * 0.44), (px + w * 0.28, py - h * 0.3), (px, py - h * 0.26)], fill=(70, 70, 82))

@functools.lru_cache(maxsize=8)
def escenario(era, torres=True, pueblo=True, basilica=True):
    """Capa fija de la misma escena: cielo, colinas, mar, Monte Titano, bosque, pueblo, murallas y torres."""
    E = ERAS[era]
    im = deg_v(W, H, E['cielo'])
    d = ImageDraw.Draw(im)
    if era == 'noche':
        rng = random.Random(9)
        for _ in range(170):
            x, y = rng.uniform(0, W), rng.uniform(0, 980); r = rng.uniform(0.8, 2.3)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 236))
    # sol o luna
    sx, sy = E['sol']
    g = capa(); gd = ImageDraw.Draw(g)
    gd.ellipse([sx - 190, sy - 190, sx + 190, sy + 190], fill=E['solcol'] + (90,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
    d = ImageDraw.Draw(im)
    r = 64 if era != 'noche' else 46
    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=E['solcol'])
    if era == 'noche':
        d.ellipse([sx - r + 18, sy - r - 6, sx + r + 18, sy + r - 6], fill=E['cielo'][1][1])
    # mar Adriático al fondo (este) y colinas de Romaña
    d.rectangle([0, 1106, W, 1150], fill=E['mar'])
    rng = random.Random(4)
    for capa_k, (col, base, amp) in enumerate([(E['colina2'], 1112, 44), (E['colina'], 1150, 64)]):
        pts = [(-20, H)]
        for x in range(-20, W + 40, 40):
            y = base - amp * (0.5 + 0.5 * math.sin(x / (170 + 60 * capa_k) + capa_k * 2.1)) - rng.uniform(0, 10)
            pts.append((x, y))
        pts.append((W + 40, H))
        d.polygon(pts, fill=col)
    # la montaña: cuerpo iluminado + acantilado en sombra (este)
    cuerpo = CRESTA + [(1110, H), (-30, H)]
    d.polygon(cuerpo, fill=E['roca'])
    acant = [(x, y + DY) for x, y in [(876, 1004), (900, 1016), (920, 1046), (936, 1094), (952, 1152), (972, 1210), (1000, 1262), (1036, 1302), (1110, 1336)]] + [(1110, H), (820, H), (840, 1260 + DY), (856, 1120 + DY)]
    d.polygon(acant, fill=E['roca_s'])
    # estratos verticales del acantilado y grietas
    rng = random.Random(12)
    for k in range(26):
        x0 = rng.uniform(840, 1060); y0 = cresta_y(x0) + rng.uniform(10, 60)
        d.line([(x0, y0), (x0 + rng.uniform(-14, 14), y0 + rng.uniform(80, 220))], fill=_mix(E['roca_s'], (0, 0, 0), 0.22), width=3)
    for k in range(40):
        x0 = rng.uniform(140, 840); y0 = cresta_y(x0) + rng.uniform(16, 90)
        d.line([(x0, y0), (x0 + rng.uniform(-30, 30), y0 + rng.uniform(10, 40))], fill=_mix(E['roca'], E['roca_s'], 0.45), width=2)
    # bosque en las laderas bajas
    for k in range(140):
        x0 = rng.uniform(-20, 1000)
        yc = cresta_y(min(max(x0, -30), 1100))
        y0 = max(yc + rng.uniform(120, 260), 1150 + rng.uniform(0, 160))
        rr = rng.uniform(16, 32)
        col = E['bosque'] if rng.random() < 0.6 else E['bosque2']
        d.ellipse([x0 - rr, y0 - rr * 1.1, x0 + rr, y0 + rr * 0.9], fill=col)
    # pueblo (casas con tejas) en la ladera oeste, bajo las torres
    if pueblo:
        casas = []
        for k in range(34):
            x0 = rng.uniform(170, 820)
            y0 = cresta_y(x0) + rng.uniform(34, 150)
            casas.append((y0, x0, rng.uniform(26, 44), rng.uniform(22, 34), k))
        casas.sort()
        paredes = [(246, 232, 204), (240, 214, 170), (250, 240, 222), (232, 200, 160), (246, 222, 190)]
        for y0, x0, w_, h_, k in casas:
            wc = paredes[k % 5]
            if era == 'noche':
                wc = _mix(wc, (40, 46, 80), 0.62)
            elif era == 'alba':
                wc = _mix(wc, (250, 170, 160), 0.18)
            d.rectangle([x0 - w_ / 2, y0 - h_, x0 + w_ / 2, y0], fill=wc)
            teja = (196, 92, 58) if era != 'noche' else (90, 52, 60)
            d.polygon([(x0 - w_ / 2 - 4, y0 - h_), (x0 + w_ / 2 + 4, y0 - h_), (x0 + w_ / 4, y0 - h_ - 12), (x0 - w_ / 4, y0 - h_ - 12)], fill=teja)
            vc = (255, 196, 106) if era == 'noche' else (80, 76, 90)
            if k % 2 == 0:
                d.rectangle([x0 - 4, y0 - h_ * 0.62, x0 + 4, y0 - h_ * 0.3], fill=vc)
        # basílica neoclásica (1826-1838): solo desde 1861
        bx, by = 560, cresta_y(560) + 118
    if pueblo and not basilica:
        piedra = (176, 164, 150) if era != 'noche' else (74, 78, 108)
        d.rectangle([bx - 40, by - 34, bx + 40, by], fill=piedra)
        d.polygon([(bx - 46, by - 34), (bx + 46, by - 34), (bx, by - 58)], fill=(170, 96, 70) if era != 'noche' else (80, 52, 60))
        d.rectangle([bx + 28, by - 74, bx + 46, by - 30], fill=_mix(piedra, (0, 0, 0), 0.1))
        d.polygon([(bx + 25, by - 74), (bx + 49, by - 74), (bx + 37, by - 90)], fill=(170, 96, 70))
        d.rounded_rectangle([bx - 8, by - 22, bx + 8, by], 6, fill=(80, 60, 50))
    if pueblo and basilica:
        d.rectangle([bx - 46, by - 40, bx + 46, by], fill=_mix((250, 242, 226), (40, 46, 80), 0.62 if era == 'noche' else 0))
        d.polygon([(bx - 52, by - 40), (bx + 52, by - 40), (bx, by - 66)], fill=_mix((236, 226, 206), (40, 46, 80), 0.62 if era == 'noche' else 0))
        for k in range(5):
            d.line([(bx - 36 + k * 18, by - 36), (bx - 36 + k * 18, by - 2)], fill=_mix((200, 190, 170), (30, 34, 60), 0.6 if era == 'noche' else 0), width=4)
    # murallas almenadas entre las torres y torres
    if torres:
        noche = era == 'noche'
        roca_t = _mix(E['roca'], (255, 255, 255), 0.1) if not noche else (96, 104, 146)
        sombra_t = E['roca_s']
        for a_, b_ in (('guaita', 'cesta'), ('cesta', 'montale')):
            xa, xb = PICOS[a_][0], PICOS[b_][0]
            pts = [(x, cresta_y(x) - 16) for x in range(int(xa), int(xb) + 1, 8)]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                d.polygon([(x0, y0 + 18), (x0, y0), (x1, y1), (x1, y1 + 18)], fill=_mix(roca_t, sombra_t, 0.2))
            for k, (x0, y0) in enumerate(pts[::2]):
                d.rectangle([x0 - 3, y0 - 7, x0 + 3, y0], fill=_mix(roca_t, sombra_t, 0.3))
        gx, gy = PICOS['guaita']; torre(d, gx, gy + 6, 118, 50, roca_t, sombra_t, noche=noche)
        d.rectangle([gx + 30, gy - 34, gx + 58, gy + 6], fill=_mix(roca_t, sombra_t, 0.15))
        cx, cy = PICOS['cesta']; torre(d, cx, cy + 6, 150, 62, roca_t, sombra_t, merlones=6, noche=noche)
        mx, my = PICOS['montale']; torre(d, mx, my + 6, 104, 40, roca_t, sombra_t, merlones=4, noche=noche)
    # suelo en primer plano (camino donde caminan los personajes, y = SUELO)
    sp = [(-20, 1176), (200, 1166), (420, 1172), (640, 1164), (860, 1176), (1100, 1168), (1100, H), (-20, H)]
    d.polygon(sp, fill=E['suelo'])
    for k in range(60):
        x0 = rng.uniform(0, W); y0 = rng.uniform(1172, 1260)
        d.line([(x0, y0), (x0 + rng.uniform(-4, 4), y0 - rng.uniform(6, 14))], fill=_mix(E['suelo'], (255, 255, 255), 0.18), width=2)
    d.polygon([(-20, 1196), (300, 1190), (620, 1196), (900, 1188), (1100, 1194), (1100, 1226), (-20, 1232)], fill=_mix(E['suelo'], (230, 210, 170), 0.38))
    return im

def pajaros(fr, t, seed=1, n=5, col=(40, 40, 60)):
    lay = capa(); d = ImageDraw.Draw(lay); rng = random.Random(seed)
    for k in range(n):
        x = (rng.uniform(0, W) + t * rng.uniform(40, 70)) % (W + 200) - 100
        y = rng.uniform(820, 960) + 10 * math.sin(t * 1.3 + k)
        a = math.sin(t * 9 + k * 1.7) * 6
        s_ = rng.uniform(0.8, 1.2)
        d.line([(x - 12 * s_, y - a), (x, y + 3), (x + 12 * s_, y - a)], fill=col + (220,), width=3, joint='curve')
    fr.alpha_composite(lay)

def escena_monte(fr, t, era, torres=True, pueblo=True, cam=1.0, ccx=W / 2, ccy=1000, nubes_on=True, basilica=True):
    fr.alpha_composite(escenario(era, torres, pueblo, basilica))
    if era != 'noche':
        pajaros(fr, t, seed=len(era), n=4, col=(60, 40, 70) if era in ('alba', 'tarde') else (40, 50, 70))
    if nubes_on:
        if era == 'noche':
            nubes(fr, t, y0=760, n=3, seed=5, vel=6, col=(60, 70, 120), a=120, esc=1.2)
        elif era == 'alba':
            nubes(fr, t, y0=820, n=4, seed=7, vel=8, col=(255, 196, 190), a=150, esc=1.1)
        elif era == 'tarde':
            nubes(fr, t, y0=800, n=4, seed=3, vel=9, col=(255, 226, 200), a=160, esc=1.1)
        else:
            nubes(fr, t, y0=780, n=4, seed=2, vel=10, col=(255, 255, 255), a=200, esc=1.1)

def bandera_sm(d, x, y, s, t):
    """Bandera de San Marino (blanco sobre celeste) ondeando en el mástil."""
    d.line([(x, y), (x, y - 70 * s)], fill=(70, 70, 80), width=max(2, int(3 * s)))
    w, h = 54 * s, 34 * s
    pts_b, pts_c = [], []
    for k in range(11):
        u = k / 10
        dy = math.sin(t * 5 + u * 4) * 4 * s * u
        pts_b.append((x + u * w, y - 70 * s + dy))
        pts_c.append((x + u * w, y - 70 * s + h + dy))
    mid = [(px, py + h / 2) for px, py in pts_b]
    d.polygon(pts_b + mid[::-1], fill=(250, 250, 250))
    d.polygon(mid + pts_c[::-1], fill=(96, 180, 236))

# ================= mapas =================
def ll2xy(lon, lat, clon, clat, kpx, cx=W / 2, cy=960):
    """Proyección equirrectangular local: kpx = píxeles por km."""
    x = cx + (lon - clon) * 111.32 * math.cos(math.radians(clat)) * kpx
    y = cy - (lat - clat) * 110.57 * kpx
    return x, y

@functools.lru_cache(maxsize=1)
def datos_mapa():
    it = json.load(open(f'{AQ}/italia_50m.json'))
    sm = json.load(open(f'{AQ}/sm_10m.json'))[0]['rings'][0]
    return it, sm

SM_LL = (12.4578, 43.9424)

def mapa_italia(fr, clon, clat, kpx, cy=960, resalta=1.0, t=0.0):
    it, sm = datos_mapa()
    S = 2 if kpx < 3 else 1
    lay = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for p in it:
        nom = p['name']
        if nom == 'San Marino':
            continue
        col = (240, 216, 160) if nom == 'Italy' else (168, 186, 160)
        borde = (190, 160, 110) if nom == 'Italy' else (130, 150, 128)
        for ring in p['rings']:
            pts = [ll2xy(lo, la, clon, clat, kpx, W / 2, cy) for lo, la in ring]
            pts = [(x * S, y * S) for x, y in pts]
            if len(pts) > 2:
                d.polygon(pts, fill=col, outline=borde)
    pts = [ll2xy(lo, la, clon, clat, kpx, W / 2, cy) for lo, la in sm]
    pts = [(x * S, y * S) for x, y in pts]
    d.polygon(pts, fill=(226, 44, 56), outline=(255, 255, 255))
    if S > 1:
        lay = lay.resize((W, H), Image.LANCZOS)
    fr.alpha_composite(lay)
    return [(x / S, y / S) for x, y in pts]

def poligono_km(ring, k_px):
    """Anillo lon/lat → coordenadas en píxeles (centrado en su centroide), escala k_px px por km."""
    lat0 = sum(p[1] for p in ring) / len(ring); lon0 = sum(p[0] for p in ring) / len(ring)
    return [((lo - lon0) * 111.32 * math.cos(math.radians(lat0)) * k_px, -(la - lat0) * 110.57 * k_px) for lo, la in ring]

@functools.lru_cache(maxsize=1)
def anillo_sjl():
    return json.load(open(f'{AQ}/sjl.json'))

@functools.lru_cache(maxsize=8)
def silueta(nombre, k_px, fill, outline=(255, 255, 255)):
    ring = anillo_sjl() if nombre == 'sjl' else datos_mapa()[1]
    P = poligono_km(ring, k_px)
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    w, h = int(max(xs) - min(xs)) + 20, int(max(ys) - min(ys)) + 20
    S = 3
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [((x - min(xs) + 10) * S, (y - min(ys) + 10) * S) for x, y in P]
    d.polygon(pts, fill=fill + (255,), outline=outline + (255,), width=4 * S)
    return im.resize((w, h), Image.LANCZOS)

@functools.lru_cache(maxsize=1)
def mapa_atlantico():
    P = json.load(open(f'{AQ}/atlantico_50m.json'))
    caja = (-100.0, -25.0, 40.0, 52.0)
    lo0, la0, lo1, la1 = caja
    ppd = W / (lo1 - lo0); S = 2
    w = int((lo1 - lo0) * ppd); h = int((la1 - la0) * ppd)
    im = deg_v(w * S, h * S, [(0, (16, 54, 92)), (1, (12, 40, 70))])
    d = ImageDraw.Draw(im)
    for p in P:
        col = {'Peru': (230, 57, 70), 'Italy': (246, 200, 110), 'San Marino': (246, 200, 110)}.get(p['name'], (217, 199, 160))
        for ring in p['rings']:
            pts = [((lo - lo0) * ppd * S, (la1 - la) * ppd * S) for lo, la in ring]
            if len(pts) > 2:
                d.polygon(pts, fill=col, outline=(150, 130, 96))
    return im.resize((w, h), Image.LANCZOS), caja, ppd

# ================= lista progresiva (molde 7) =================
MOMENTOS = [('301', 'm301'), ('1797', 'm1797'), ('1861', 'm1861'), ('1944', 'm1944'), ('HOY', 'hoy'), ('LIMA', 'lima')]
ACTUAL = {'m301': 0, 'santo': 0, 'm1797': 1, 'm1861': 2, 'cita': 2, 'm1944': 3, 'hoy': 4, 'lima': 5, 'poblacion': 5}
TIRA_Y = 730

def tira(fr, t):
    """Lista numerada de los 6 momentos: vistos en gris con ✓, el actual en dorado, el último oculto hasta el final."""
    if LIMPIO[0] or t < INI['promesa'] - LEAD:
        return
    act = None
    for i in IDS:
        if t >= INI[i] - LEAD:
            act = i
    if act in ('pregunta', 'envia', 'siguenos', 'firma'):
        return
    cur = ACTUAL.get(act, -1)
    t6 = INI['promesa'] + t_pal('promesa', '6')
    tl = INI['promesa'] + t_pal('promesa', 'lima')
    lay = capa()
    cw, ch, gap = 152, 70, 10
    x0 = W / 2 - (6 * cw + 5 * gap) / 2
    for k, (lab, _) in enumerate(MOMENTOS):
        a = eb(prog(t, t6 - 0.35 + k * 0.09, 0.35))
        if a <= 0:
            continue
        im = Image.new('RGBA', (cw, ch + 6), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if k < cur:
            fondo, borde, colt, coln = (40, 40, 50, 230), (150, 150, 160, 255), (190, 190, 196), (150, 150, 160)
        elif k == cur:
            fondo, borde, colt, coln = (255, 206, 60, 255), (255, 255, 255, 255), (24, 20, 30), (24, 20, 30)
        else:
            fondo, borde, colt, coln = (14, 18, 34, 225), GOLD + (255,), CREAM, GOLD
        d.rounded_rectangle([0, 0, cw - 1, ch - 1], 20, fill=fondo, outline=borde, width=3)
        d.ellipse([10, ch / 2 - 18, 46, ch / 2 + 18], fill=(20, 33, 61, 255))
        d.text((28, ch / 2 + 1), str(k + 1), font=font('mont', 24, 'ExtraBold'), fill=(255, 255, 255), anchor='mm')
        oculto = k == 5 and t < INI['lima'] - LEAD + 0.05
        txt = '?' if oculto else lab
        f = font('anton', 38 if len(txt) <= 4 else 32)
        d.text((cw / 2 + 20, ch / 2 + 1), txt, font=f, fill=colt, anchor='mm')
        if k < cur:
            check(d, cw - 18, 18, 18, (110, 220, 130))
        sc = 0.6 + 0.4 * a
        if k == cur:
            sc *= 1.0 + 0.05 * max(0, math.sin((t - INI[act]) * 5))
        if k == 5 and act == 'promesa' and t > tl - 0.1:
            sc *= 1.0 + 0.12 * max(0, math.sin((t - tl) * 7))
        im2 = im.resize((max(1, int(cw * sc)), max(1, int((ch + 6) * sc))), Image.BILINEAR)
        cx = x0 + k * (cw + gap) + cw / 2
        lay.alpha_composite(im2, (int(cx - im2.width / 2), int(TIRA_Y - im2.height / 2)))
        if k == 5 and oculto and act in ('promesa', 'm301', 'santo', 'm1797', 'hoy'):
            q = ease_out(prog(t, tl - 0.15, 0.35))
            if q > 0:
                ld = ImageDraw.Draw(lay)
                ld.text((cx - 6, TIRA_Y + 66), '¿LIMA?', font=font('mont', 34, 'ExtraBold'), fill=(255, 220, 120, int(255 * q)), anchor='mm', stroke_width=4, stroke_fill=(8, 8, 14, int(255 * q)))
    fr.alpha_composite(lay)

# ================= escenas =================
def tarjeta_adelanto(img, texto, w=250, h=250, fondo=(14, 18, 34)):
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 26, fill=fondo + (236,), outline=GOLD, width=3)
    lineas = texto.split('\n'); pie = 50 + 38 * len(lineas)
    k = min((w - 40) / img.width, (h - pie - 10) / img.height)
    im2 = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.LANCZOS)
    t.alpha_composite(im2, (int(w / 2 - im2.width / 2), int(16 + (h - pie - 10 - im2.height) / 2)))
    for j, ln in enumerate(lineas):
        d.text((w / 2, h - pie + 30 + j * 38), ln, font=font('mont', 32, 'ExtraBold'), fill=CREAM, anchor='mm')
    return t

@functools.lru_cache(maxsize=1)
def mini_torres():
    im = Image.new('RGBA', (300, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 230), (30, 180), (90, 150), (150, 120), (210, 140), (270, 160), (300, 230)], fill=(232, 214, 186))
    torre(d, 90, 152, 70, 30, (246, 236, 214), (170, 170, 186), merlones=4)
    torre(d, 150, 122, 88, 36, (246, 236, 214), (170, 170, 186), merlones=4)
    torre(d, 220, 144, 60, 24, (246, 236, 214), (170, 170, 186), merlones=3)
    return im

@functools.lru_cache(maxsize=1)
def mini_lima():
    im = Image.new('RGBA', (320, 240), (0, 0, 0, 0))
    a = silueta('sjl', 9.0, (246, 160, 40)); b = silueta('sm', 9.0, (94, 178, 236))
    im.alpha_composite(a, (int(110 - a.width / 2), int(120 - a.height / 2)))
    b2 = con_alfa(b, 0.92)
    im.alpha_composite(b2, (int(250 - b.width / 2), int(120 - b.height / 2)))
    d = ImageDraw.Draw(im)
    d.text((250, 120), '×2', font=font('anton', 46), fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(14, 18, 34))
    return im

def camara_gancho(u):
    """De Italia entera (0,95 px/km) a San Marino (≈ 7 px/km) en el gancho; sigue en la promesa."""
    clon = 12.6 + (SM_LL[0] - 12.6) * ease_in_out(clamp(u * 1.3))
    clat = 42.2 + (SM_LL[1] - 42.2) * ease_in_out(clamp(u * 1.3))
    k = 0.95 * math.exp(math.log(7.0 / 0.95) * ease_in_out(u))
    return clon, clat, k

def s_gancho(fr, lt, D):
    fr.alpha_composite(deg_v(W, H, [(0, (18, 92, 150)), (0.6, (22, 110, 168)), (1, (14, 72, 122))]))
    u = clamp(lt / (D + 0.25))
    clon, clat, k = camara_gancho(u)
    pts = mapa_italia(fr, clon, clat, k, cy=1000)
    sx, sy = ll2xy(*SM_LL, clon, clat, k, W / 2, 1000)
    d = ImageDraw.Draw(fr)
    lay = capa(); dl = ImageDraw.Draw(lay)
    for j in range(2):
        q = ((lt * 0.9) + j * 0.5) % 1.0; r = 26 + 80 * q
        dl.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(255, 230, 120, int(230 * (1 - q))), width=5)
    fr.alpha_composite(lay)
    cl = ease_out(prog(lt, 1.0, 0.35)); cierre = ease_in_out(prog(lt, 1.45, 0.25))
    if cl > 0:
        candado(d, sx, sy - 70 - 30 * (1 - cl), 38 * (0.6 + 0.4 * cl), cierre)
    if not LIMPIO[0]:
        rotulo(fr, sx, sy + 58, 'SAN MARINO', 36, (255, 255, 255), ease_out(prog(lt, 1.6, 0.3)))
        ix, iy = ll2xy(13.0, 42.4, clon, clat, k, W / 2, 1000)
        if 760 < iy < 1150:
            rotulo(fr, ix, iy, 'ITALIA', 40, (60, 46, 20), 1 - ease_in_out(prog(lt, 1.1, 0.5)), stroke=(250, 236, 200))
        fr.alpha_composite(banda_sup(), (0, 0))
        d = ImageDraw.Draw(fr)
        f1 = font('anton', 84)
        for j, ln in enumerate(['¿QUÉ PAÍS VIVE', 'ENCERRADO', 'DENTRO DE OTRO?']):
            d.text((W / 2, 452 + j * 98), ln, font=f1, fill=AMAR, anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
        for kk, (img, tx, xc, t0) in enumerate([(mini_torres(), '6 momentos', 175, 1.25), (mini_lima(), '¿Cabe en un\ndistrito\nde Lima?', 890, 1.8)]):
            q = eb(prog(lt, t0, 0.45))
            if q > 0:
                tj = tarjeta_adelanto(img, tx, w=290, h=340 if '\n' in tx else 270)
                pega(fr, tj, xc, 905 + 4 * math.sin(lt * 3 + kk), 0.6 + 0.4 * q, sombra=True)

def s_promesa(fr, lt, D):
    tsm = T('promesa', 'san'); t5 = T('promesa', '5º'); t6 = T('promesa', '6')
    tc = t6 - 0.55
    if lt < tc + 0.5:
        fr.alpha_composite(deg_v(W, H, [(0, (18, 92, 150)), (0.6, (22, 110, 168)), (1, (14, 72, 122))]))
        u = clamp(lt / (tc + 0.5))
        k = 7.0 * math.exp(math.log(22.0 / 7.0) * ease_in_out(u))
        mapa_italia(fr, SM_LL[0], SM_LL[1], k, cy=960)
        d = ImageDraw.Draw(fr)
        ab = ease_out(prog(lt, tsm - 0.2, 0.3))
        if ab < 1:
            lay = capa(); candado(ImageDraw.Draw(lay), W / 2, 960 - 70 - 120 * ab, 38 * (1 + 0.3 * u), 1 - ab)
            fr.alpha_composite(con_alfa(lay, 1 - ab))
        if not LIMPIO[0]:
            fr.alpha_composite(banda_sup(), (0, 0))
            pl = capa(); ImageDraw.Draw(pl).rounded_rectangle([40, 480, W - 40, 672], 28, fill=(20, 33, 61, 185))
            fr.alpha_composite(pl)
            rotulo(fr, W / 2, 1150, 'SAN MARINO · 61 km²', 40, (255, 255, 255), ease_out(prog(lt, tsm - 0.1, 0.3)))
    if lt > tc:
        a = ease_in_out(prog(lt, tc, 0.5))
        f2 = capa()
        z = 1.12 - 0.10 * ease_out(prog(lt, tc, D - tc))
        escena_monte(f2, lt, 'dia')
        d2 = ImageDraw.Draw(f2)
        bandera_sm(d2, PICOS['cesta'][0] + 2, PICOS['cesta'][1] - 150 - 2, 0.8, lt)
        f2 = zoom(f2, z, W / 2, 1000)
        f2.putalpha(int(255 * a))
        fr.alpha_composite(f2)
    if not LIMPIO[0]:
        chip(fr, W / 2, 1222, 'N.º 5 DE LOS 30 MÁS PEQUEÑOS', lt, t5 - 0.1, fondo=(200, 40, 48), size=32)
    titulo(fr, lt, 'RESPUESTA · ENCERRADO EN ITALIA', 'San Marino', t0=0.0, size=132, col=CREAM)
    fuente(fr, 'ONU · Anuario Demográfico 2024', lt, t0=tsm + 0.2, y=1236, hasta=t5 - 0.15)

def marino(d, x, y, s, lt, paso=True):
    sw = math.sin(lt * 6) if paso else 0.0
    manos, hy = persona(d, x, y, s, (214, 160, 120), (128, 84, 52), falda=(130, 86, 52), pelo=(58, 40, 30), bi=0.35 + 0.25 * sw, bd=1.0,
                        pi=0.28 * sw, pd=-0.28 * sw, mira=0.6)
    barba(d, x, hy, s, (66, 46, 34), mira=0.6)
    d.line([(x - 13 * s, y - 34 * s), (x + 13 * s, y - 34 * s)], fill=(210, 180, 120), width=max(2, int(3 * s)))
    martillo(d, manos[1][0], manos[1][1], s, -1.2 + 0.15 * sw)
    return manos, hy

def ermita(d, x, y, s, noche=False):
    d.polygon([(x - 34 * s, y), (x - 34 * s, y - 40 * s), (x, y - 62 * s), (x + 34 * s, y - 40 * s), (x + 34 * s, y)], fill=(204, 182, 160))
    d.polygon([(x - 40 * s, y - 38 * s), (x, y - 66 * s), (x + 40 * s, y - 38 * s), (x + 32 * s, y - 34 * s), (x, y - 56 * s), (x - 32 * s, y - 34 * s)], fill=(150, 96, 70))
    d.rounded_rectangle([x - 9 * s, y - 26 * s, x + 9 * s, y], int(8 * s), fill=(80, 56, 44))
    d.line([(x, y - 66 * s), (x, y - 92 * s)], fill=(240, 220, 170), width=max(2, int(4 * s)))
    d.line([(x - 9 * s, y - 82 * s), (x + 9 * s, y - 82 * s)], fill=(240, 220, 170), width=max(2, int(4 * s)))

def s_301(fr, lt, D):
    z = 1.0 + 0.08 * ease_in_out(prog(lt, 0, D))
    f2 = capa(); escena_monte(f2, lt, 'alba', torres=False, pueblo=False)
    d = ImageDraw.Draw(f2)
    ex, ey = PICOS['cesta'][0] - 40, PICOS['cesta'][1] + 18
    q = ease_out(prog(lt, T('m301', 'montaña') - 0.6, 0.6))
    if q > 0:
        lay = capa(); ermita(ImageDraw.Draw(lay), ex, ey, 1.0)
        f2.alpha_composite(con_alfa(lay, q))
        brillo(f2, ex, ey - 80, 60, (255, 230, 170), 0.25 * q)
    u = ease_in_out(prog(lt, 0.2, D - 0.4))
    mx = 170 + 330 * u; my = SUELO
    marino(d, mx, my, 2.15, lt)
    f2 = zoom(f2, z, 600, 1050)
    fr.alpha_composite(f2)
    polvo(fr, lt, 30, col=(255, 220, 190), seed=8, a=80, y0=700, y1=1300)
    titulo(fr, lt, 'MOMENTO 1 DE 6', 'Año 301', t0=0.05, size=124)
    chip(fr, 540, 815, 'SEGÚN LA TRADICIÓN', lt, T('m301', 'tradición') - 0.3, fondo=(30, 30, 60), size=30, col=(255, 230, 170))
    chip(fr, 330, 900, 'CANTERO CRISTIANO', lt, T('m301', 'cantero') - 0.1, fondo=(150, 70, 40), size=30)
    fuente(fr, 'Gobierno de San Marino · EBSCO · Enciclopedia de las Naciones', lt, t0=T('m301', 'persecución'), y=1236)

def s_santo(fr, lt, D):
    f2 = capa(); escena_monte(f2, lt + 7, 'alba', torres=False, pueblo=False)
    d = ImageDraw.Draw(f2)
    ex, ey = PICOS['cesta'][0] - 40, PICOS['cesta'][1] + 18
    brillo(f2, ex, ey - 60, 120, (255, 226, 150), 0.42 + 0.08 * math.sin(lt * 3))
    ermita(d, ex, ey, 1.0)
    halo = ease_out(prog(lt, 0.2, 0.6))
    mx, my = 500, SUELO
    if halo > 0:
        lay = capa(); dl = ImageDraw.Draw(lay)
        hy = my - 82 * 2.15
        dl.ellipse([mx - 46, hy - 64, mx + 46, hy - 40], outline=(255, 220, 110, int(240 * halo)), width=7)
        f2.alpha_composite(lay)
        brillo(f2, mx, hy - 52, 40, (255, 226, 140), 0.35 * halo)
    marino(d, mx, my, 2.15, lt, paso=False)
    f2 = zoom(f2, 1.08 + 0.03 * ease_in_out(prog(lt, 0, D)), 600, 1050)
    fr.alpha_composite(f2)
    polvo(fr, lt, 34, col=(255, 230, 170), seed=11, a=100, y0=700, y1=1300)
    titulo(fr, lt, 'POR ESO EL PAÍS SE LLAMA', 'San Marino', t0=0.05, size=132, col=AMAR)

def mapa_oferta(R, u_extra, rechazo):
    """Pergamino con el mapa: San Marino pequeño y, alrededor, el territorio que se ofreció (punteado)."""
    w, h = int(R * 2.6), int(R * 1.9)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 8, w - 1, h - 9], 14, fill=(246, 232, 196), outline=(170, 130, 70), width=4)
    d.ellipse([-10, 0, 22, h], fill=(222, 200, 152)); d.ellipse([w - 22, 0, w + 10, h], fill=(222, 200, 152))
    cx, cy = w * 0.48, h * 0.52
    sm = silueta('sm', R / 9.0, (226, 44, 56))
    if u_extra > 0 and rechazo < 1:
        a = u_extra * (1 - rechazo)
        lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        rr = R * (0.55 + 0.35 * u_extra)
        pts = [(cx + math.cos(k / 24 * 2 * math.pi) * rr * (1 + 0.12 * math.sin(k * 1.7)), cy + math.sin(k / 24 * 2 * math.pi) * rr * 0.8 * (1 + 0.1 * math.cos(k * 1.3))) for k in range(24)]
        dl.polygon(pts, fill=(250, 150, 60, int(150 * a)))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            dl.line([(x0, y0), (x1, y1)], fill=(200, 60, 30, int(255 * a)), width=4)
        im.alpha_composite(lay)
    im.alpha_composite(sm, (int(cx - sm.width / 2), int(cy - sm.height / 2)))
    return im

def enviado(d, x, y, s, lt, brazo=1.3):
    """Enviado de Napoleón: casaca azul, banda tricolor y bicornio."""
    manos, hy = persona(d, x, y, s, (236, 196, 160), (34, 62, 150), short=(240, 240, 236), pelo=(90, 70, 50), bi=0.3, bd=brazo, mira=0.8)
    sh_y = y - 62 * s
    for k, col in enumerate([(40, 80, 200), (250, 250, 250), (220, 40, 50)]):
        d.line([(x - 14 * s, sh_y + (k * 5 - 2) * s), (x + 12 * s, y - 34 * s + (k * 5 - 8) * s)], fill=col, width=max(2, int(4 * s)))
    bicornio(d, x, hy, s)
    return manos, hy

def escena_oferta(fr, lt, D, tof, tno, base_t=0.0, con_mapa=True):
    f2 = capa(); escena_monte(f2, lt + base_t, 'tarde', basilica=False)
    d = ImageDraw.Draw(f2)
    ex, ey = 290, SUELO
    manos_e, _ = enviado(d, ex, ey, 2.0, lt)
    rx, ry = 790, SUELO
    nno = prog(lt, tno - 0.15, 0.25)
    shake = math.sin((lt - tno) * 16) * (1 - prog(lt, tno + 0.6, 0.3)) if lt > tno - 0.1 else 0.0
    regente(d, rx, ry, 2.0, mira=-0.8 + 0.9 * shake, bd=0.3 + 2.2 * ease_out(nno), boca='sonrisa')
    rx_l = 640
    d.text((rx_l, 1316), '', font=font('mont', 20, 'ExtraBold'))
    u_extra = ease_out(prog(lt, tof - 0.1, 0.6))
    rech = ease_in_out(prog(lt, tno + 0.1, 0.5))
    mpx, mpy = 540, 990
    if con_mapa:
        mp = mapa_oferta(118, u_extra, rech)
        sc = 0.75 + 0.25 * ease_out(prog(lt, 0.1, 0.4))
        mp2 = mp.resize((int(mp.width * sc), int(mp.height * sc)), Image.BILINEAR)
        sh = sombra_de(mp2, 10, 110)
        f2.alpha_composite(sh, (int(mpx - sh.width / 2 + 6), int(mpy - sh.height / 2 + 10)))
        f2.alpha_composite(mp2, (int(mpx - mp2.width / 2), int(mpy - mp2.height / 2)))
        dd = ImageDraw.Draw(f2)
        hx, hy_ = manos_e[1]
        dd.line([(hx, hy_), (mpx - mp2.width / 2 + 20, mpy + mp2.height / 2 - 30)], fill=(236, 196, 160), width=8)
    fr.alpha_composite(zoom(f2, 1.04 + 0.04 * ease_in_out(prog(lt, 0, D)), 560, 1080))
    return mpx, mpy

def s_1797(fr, lt, D):
    tof = T('m1797', 'territorio'); tno = T('m1797', 'dice')
    mpx, mpy = escena_oferta(fr, lt, D, tof, tno)
    if not LIMPIO[0]:
        chip(fr, 215, 868, 'ENVIADO DE NAPOLEÓN', lt, T('m1797', 'napoleón') - 0.2, fondo=(34, 62, 150), size=24)
        chip(fr, mpx, mpy - 140, '+ TERRITORIO', lt, tof - 0.05, fondo=(214, 110, 30), size=30, hasta=tno + 0.4)
        chip(fr, 815, 870, 'DICE QUE NO', lt, T('m1797', 'dice') - 0.15, fondo=(40, 130, 80), size=30)
    titulo(fr, lt, 'MOMENTO 2 DE 6', '1797', t0=0.05, size=132)
    fuente(fr, 'Gobierno de San Marino · Enciclopedia de las Naciones', lt, t0=tno + 0.2, y=1236)

def lincoln(d, x, y, s, lt):
    escribe = math.sin(lt * 10)
    manos, hy = persona(d, x, y, s, (230, 190, 156), (24, 24, 28), short=(24, 24, 28), pelo=(40, 30, 24), bi=0.25, bd=1.75 + 0.06 * escribe, mira=0.7)
    barba(d, x, hy, s, (40, 30, 24), mira=0.7, solo_menton=True)
    chistera(d, x, hy, s)
    return manos, hy

def sobre(d, x, y, s, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py):
        return (x + px * ca - py * sa, y + px * sa + py * ca)
    w, h = 34 * s, 22 * s
    d.polygon([R(-w, -h), R(w, -h), R(w, h), R(-w, h)], fill=(252, 248, 236), outline=(180, 160, 120))
    d.line([R(-w, -h), R(0, 4 * s), R(w, -h)], fill=(180, 160, 120), width=max(2, int(2 * s)))
    cx_, cy_ = R(0, 4 * s)
    d.ellipse([cx_ - 6 * s, cy_ - 6 * s, cx_ + 6 * s, cy_ + 6 * s], fill=(200, 30, 40))

@functools.lru_cache(maxsize=1)
def recuadro_washington_base():
    w, h = 400, 330
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 26, fill=(250, 238, 212), outline=GOLD, width=5)
    d.rectangle([14, 14, w - 15, h - 15], fill=(201, 143, 98))
    d.rectangle([14, 14, w - 15, 128], fill=(222, 178, 132))
    d.rectangle([268, 70, 370, 190], fill=(120, 180, 236), outline=(250, 240, 220), width=6)
    d.line([(319, 70), (319, 190)], fill=(250, 240, 220), width=4); d.line([(268, 130), (370, 130)], fill=(250, 240, 220), width=4)
    d.rectangle([150, 210, w - 40, 236], fill=(96, 60, 40))
    d.rectangle([170, 236, 186, 300], fill=(80, 50, 34)); d.rectangle([w - 70, 236, w - 54, 300], fill=(80, 50, 34))
    d.rectangle([200, 198, 300, 212], fill=(252, 248, 236))
    return im

def recuadro_washington(lt):
    im = recuadro_washington_base().copy(); d = ImageDraw.Draw(im)
    lincoln(d, 120, 306, 1.55, lt)
    qx = 296 + 6 * math.sin(lt * 10)
    d.line([(qx, 182), (qx - 18, 206)], fill=(250, 250, 250), width=4)
    d.rounded_rectangle([20, 20, 250, 66], 14, fill=(14, 18, 34, 220))
    d.text((135, 44), 'WASHINGTON', font=font('mont', 26, 'ExtraBold'), fill=CREAM, anchor='mm')
    return im

def s_1861(fr, lt, D):
    f2 = capa(); escena_monte(f2, lt, 'dia')
    d = ImageDraw.Draw(f2)
    fr.alpha_composite(zoom(f2, 1.03 + 0.03 * ease_in_out(prog(lt, 0, D)), 600, 1050))
    a = eb(prog(lt, 0.15, 0.45))
    if a > 0 and not LIMPIO[0]:
        pega(fr, recuadro_washington(lt), 250, 1000, 0.65 + 0.35 * a, sombra=True)
    te = T('m1861', 'escribe')
    u = ease_in_out(prog(lt, te - 0.1, D - te + 0.25))
    if u > 0:
        x0, y0 = 330, 1010; x1, y1 = 700, 1060
        x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u - 220 * math.sin(math.pi * u)
        lay = capa(); dl = ImageDraw.Draw(lay)
        for j in range(int(u * 40)):
            v = j / 40
            px = x0 + (x1 - x0) * v; py = y0 + (y1 - y0) * v - 220 * math.sin(math.pi * v)
            dl.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 255, 255, 170))
        sobre(dl, x, y, 1.6, -0.3 + 0.6 * u)
        fr.alpha_composite(lay)
    titulo(fr, lt, 'MOMENTO 3 DE 6', '1861', t0=0.05, size=132)
    rotulo(fr, 250, 1200, 'ABRAHAM LINCOLN', 30, (255, 255, 255), ease_out(prog(lt, T('m1861', 'lincoln') - 0.2, 0.3)))

def s_cita(fr, lt, D):
    f2 = capa(); escena_monte(f2, lt + 3, 'dia')
    f2 = f2.filter(ImageFilter.GaussianBlur(5))
    fr.alpha_composite(f2)
    fr.alpha_composite(Image.new('RGBA', (W, H), (10, 14, 30, 110)))
    if LIMPIO[0]:
        return
    a = eb(prog(lt, 0.0, 0.45))
    w, h = 940, 590
    card = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 24, fill=(250, 240, 214), outline=(190, 150, 80), width=5)
    d.rounded_rectangle([18, 18, w - 19, h - 19], 18, outline=(214, 186, 130), width=2)
    sobre(d, w - 80, 70, 1.4, 0.15)
    d.text((48, 64), 'Carta de Abraham Lincoln', font=font('mont', 30, 'ExtraBold'), fill=(140, 90, 40), anchor='lm')
    d.text((48, 104), 'a los Capitanes Regentes de San Marino', font=font('pop_m', 26), fill=(140, 100, 60), anchor='lm')
    P = palabras('cita')
    f = lora_it(50)
    x, y = 60, 176; maxw = w - 110
    k_rem = next(i for i, p_ in enumerate(P) if p_[0].startswith('honorables')) - 1
    for k, (tk, t0, t1, sg) in enumerate(P):
        txt = tk
        tw = tam(txt + ' ', f)[0]
        if x + tam(txt, f)[0] > 60 + maxw:
            x = 60; y += 70
        dicha = LIMPIO[0] or lt >= t0 + LEAD - 0.05
        col = ((170, 30, 40) if k >= k_rem else (70, 40, 20)) if dicha else (140, 118, 86)
        if dicha and lt < t1 + LEAD + 0.25 and not LIMPIO[0]:
            d.rounded_rectangle([x - 6, y - 34, x + tam(txt, f)[0] + 6, y + 30], 10, fill=(255, 222, 130))
        d.text((x, y), txt, font=f, fill=col, anchor='lm')
        x += tw
    d.text((w - 50, h - 86), '— Abraham Lincoln, 7 de mayo de 1861', font=font('pop_b', 28), fill=(110, 70, 36), anchor='rm')
    d.text((w - 50, h - 48), '(traducción de la carta original en inglés)', font=font('pop_m', 22), fill=(140, 110, 70), anchor='rm')
    qs = eb(prog(lt, D - 0.75, 0.35))
    if qs > 0 and not LIMPIO[0]:
        sx_, sy_, r_ = 110, h - 70, 44 * qs
        d.ellipse([sx_ - r_, sy_ - r_, sx_ + r_, sy_ + r_], fill=(180, 26, 36), outline=(120, 12, 20), width=4)
        estrella(d, sx_, sy_, r_ * 0.55, (236, 120, 110))
    zc = 0.8 + 0.2 * a + 0.06 * ease_in_out(prog(lt, 0.45, D))
    pega(fr, card, W / 2, 1100, zc, a=min(1, a * 1.5), sombra=True)
    titulo(fr, lt, 'MOMENTO 3 DE 6 · LA CARTA', '1861', t0=0.05, size=132)

def familia_caminando(d, x, y, s, lt, fr=None, seed=0):
    sw = math.sin(lt * 6 + seed)
    persona(d, x, y, s, (220, 176, 140), (120, 70, 60), short=(70, 60, 60), pelo=(50, 36, 30), bi=0.3 + 0.2 * sw, bd=0.6, pi=0.25 * sw, pd=-0.25 * sw, mira=-0.6, boca='seria')
    bulto(d, x + 20 * s, y - 92 * s, s)
    persona(d, x + 46 * s, y, s * 0.96, (226, 182, 146), (60, 90, 140), falda=(70, 100, 150), pelo=(70, 44, 30), bi=0.4, bd=0.9, pi=0.2 * sw, pd=-0.2 * sw, mira=-0.6, boca='seria', nina=True)
    persona(d, x + 86 * s, y, s * 0.62, (230, 188, 150), (200, 160, 60), short=(60, 70, 110), pelo=(60, 40, 28), bi=1.4, bd=0.3, pi=-0.3 * sw, pd=0.3 * sw, mira=-0.6, boca='seria')
    farol(d, x - 26 * s, y - 40 * s, s, fr, lt)

def tunel(d, x, y, s):
    d.rounded_rectangle([x - 110 * s, y - 150 * s, x + 110 * s, y + 6], int(100 * s), fill=(110, 110, 140))
    d.rounded_rectangle([x - 86 * s, y - 126 * s, x + 86 * s, y + 6], int(86 * s), fill=(255, 190, 100))
    d.rounded_rectangle([x - 70 * s, y - 106 * s, x + 70 * s, y + 6], int(70 * s), fill=(255, 216, 140))
    for k in range(-1, 2, 2):
        d.line([(x + k * 30 * s, y + 4), (x + k * 120 * s, y + 70 * s)], fill=(150, 150, 170), width=max(2, int(4 * s)))
    for j in range(5):
        yy = y + 10 + j * 14 * s
        w_ = 40 * s + j * 18 * s
        d.line([(x - w_, yy), (x + w_, yy)], fill=(110, 84, 70), width=max(2, int(4 * s)))

def s_1944(fr, lt, D):
    f2 = capa(); escena_monte(f2, lt, 'noche')
    d = ImageDraw.Draw(f2)
    tx, ty = 800, SUELO - 6
    tunel(d, tx, ty, 1.0)
    brillo(f2, tx, ty - 60, 150, (255, 190, 100), 0.35 + 0.05 * math.sin(lt * 4))
    d = ImageDraw.Draw(f2)
    u = ease_in_out(prog(lt, 0.0, D + 0.6))
    familia_caminando(d, 250 + 250 * u, SUELO, 1.6, lt, f2, seed=0)
    familia_caminando(d, 70 + 200 * u, SUELO + 10, 1.4, lt, f2, seed=1.7)
    persona(d, 590 + 70 * u, SUELO - 2, 1.45, (214, 176, 150), (90, 80, 110), falda=(96, 86, 118), pelo=(200, 200, 206), bi=0.2, bd=0.5, mira=-0.6, boca='seria')
    fr.alpha_composite(zoom(f2, 1.02 + 0.07 * ease_in_out(prog(lt, T('m1944', 'túneles') - 0.6, 1.2)), 760, 1150))
    polvo(fr, lt, 40, col=(255, 210, 150), seed=4, a=70, y0=900, y1=1320)
    tr = T('m1944', 'refugiados')
    q = eb(prog(lt, T('m1944', '100') - 0.15, 0.45))
    if not LIMPIO[0] and q > 0:
        lay = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.text((W / 2, 90), 'más de 100 000', font=font('anton', 132), fill=AMAR + (255,), anchor='mm', stroke_width=7, stroke_fill=(8, 8, 14, 255))
        dl.text((W / 2, 196), 'refugiados durante la guerra', font=font('mont', 40, 'ExtraBold'), fill=(255, 255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(8, 8, 14, 255))
        sc = 0.6 + 0.4 * q
        lay = lay.resize((int(W * sc), int(300 * sc)), Image.BILINEAR)
        fr.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(905 - lay.height / 2)))
    chip(fr, 795, 1112, 'TÚNELES DEL TREN', lt, T('m1944', 'túneles') - 0.1, fondo=(180, 110, 30), size=24)
    titulo(fr, lt, 'MOMENTO 4 DE 6 · 1944', 'Segunda Guerra Mundial', t0=0.05, size=92)
    fuente(fr, 'Gobierno de San Marino · Enciclopedia de las Naciones · EBSCO', lt, t0=tr + 0.3, y=1236)

def calendario(fr, cx, cy, lt, t0):
    a = eb(prog(lt, t0, 0.4))
    if a <= 0 or LIMPIO[0]:
        return
    flip = (lt - t0) % 1.6 < 0.8
    w, h = 186, 150
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 20, fill=(255, 255, 255), outline=(30, 30, 40), width=4)
    d.rounded_rectangle([0, 0, w - 1, 50], 20, fill=(200, 40, 48))
    d.rectangle([0, 30, w - 1, 50], fill=(200, 40, 48))
    d.text((w / 2, 26), 'CADA 6 MESES', font=font('mont', 21, 'ExtraBold'), fill=(255, 255, 255), anchor='mm')
    d.text((w / 2, 92), '1 ABR' if flip else '1 OCT', font=font('anton', 50), fill=(30, 30, 40), anchor='mm')
    d.text((w / 2, 130), 'cambian los dos', font=font('pop_m', 19), fill=(90, 90, 100), anchor='mm')
    pega(fr, im, cx, cy, 0.6 + 0.4 * a, sombra=True)

def plaza(d, x0, x1, y):
    d.polygon([(x0, y + 8), (x0 + 30, y - 16), (x1 - 30, y - 16), (x1, y + 8)], fill=(214, 204, 186))
    for k in range(int((x1 - x0) / 36)):
        xx = x0 + 18 + k * 36
        d.line([(xx, y - 14), (xx - 6, y + 6)], fill=(190, 178, 160), width=2)
    d.rectangle([x0, y + 8, x1, y + 22], fill=(170, 160, 146))

def s_hoy(fr, lt, D):
    f2 = capa(); escena_monte(f2, lt, 'hoy')
    d = ImageDraw.Draw(f2)
    for nm in ('guaita', 'cesta', 'montale'):
        x, y = PICOS[nm]
        hgt = {'guaita': 118, 'cesta': 150, 'montale': 104}[nm]
        bandera_sm(d, x + 2, y + 6 - hgt - 8, 0.7 if nm != 'cesta' else 0.8, lt + x)
    YP = 1178
    plaza(d, 40, 900, YP + 4)
    tj = T('hoy', 'jefes')
    q = eb(prog(lt, tj - 0.35, 0.5))
    if q > 0:
        regente(d, 590, YP + (1 - q) * 24, 1.75, mira=0.3, bd=0.3 + 0.15 * math.sin(lt * 3))
        regente(d, 705, YP + (1 - q) * 24, 1.75, mira=-0.3, bi=0.3 + 0.15 * math.sin(lt * 3 + 1))
    sw = math.sin(lt * 3)
    m1, _ = persona(d, 150, YP, 1.55, (224, 180, 140), (220, 70, 60), short=(60, 70, 110), pelo=(40, 30, 26), bi=0.2, bd=2.3, mira=0.6, boca='feliz')
    celular(d, m1[1][0] + 4, m1[1][1] - 10, 1.55)
    persona(d, 222, YP, 1.45, (232, 190, 150), (250, 200, 60), falda=(250, 200, 60), pelo=(90, 54, 30), bi=0.3, bd=0.3 + 0.1 * sw, mira=0.6, boca='feliz', nina=True)
    persona(d, 282, YP, 1.0, (232, 190, 150), (60, 160, 120), short=(60, 70, 110), pelo=(60, 40, 28), bi=1.2 + 0.2 * sw, bd=0.3, mira=0.6, boca='feliz')
    fr.alpha_composite(zoom(f2, 1.02 + 0.05 * ease_in_out(prog(lt, 0, D)), 640, 1100))
    if not LIMPIO[0]:
        t34 = T('hoy', '34')
        qn = eb(prog(lt, t34 - 0.15, 0.45))
        if qn > 0:
            lay = Image.new('RGBA', (460, 200), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            dl.text((230, 70), '≈ 34 000', font=font('anton', 104), fill=AMAR + (255,), anchor='mm', stroke_width=6, stroke_fill=(8, 8, 14, 255))
            dl.text((230, 150), 'habitantes', font=font('mont', 36, 'ExtraBold'), fill=(255, 255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(8, 8, 14, 255))
            sc = 0.6 + 0.4 * qn
            lay = lay.resize((int(460 * sc), int(200 * sc)), Image.BILINEAR)
            fr.alpha_composite(lay, (int(240 - lay.width / 2), int(900 - lay.height / 2)))
    chip(fr, 648, 875, '2 JEFES DE ESTADO', lt, tj - 0.1, fondo=(20, 20, 30), size=30, col=(255, 230, 150))
    calendario(fr, 830, 1092, lt, T('hoy', 'cambian') - 0.1)
    titulo(fr, lt, 'MOMENTO 5 DE 6', 'Hoy', t0=0.05, size=132)
    fuente(fr, 'Oficina de Estadística de San Marino · 30-9-2026: 34 151 habitantes', lt, t0=T('hoy', 'personas'), y=1236)

def barra(fr, x0, y, largo, alto, col, texto, a=1.0, txtcol=(255, 255, 255)):
    if a <= 0:
        return
    lay = capa(); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0, y - alto / 2, x0 + max(alto, largo), y + alto / 2], int(alto / 2.6), fill=col + (int(250 * a),), outline=(255, 255, 255, int(220 * a)), width=3)
    if texto and largo > 120:
        d.text((x0 + max(alto, largo) / 2, y + 1), texto, font=font('mont', 30, 'ExtraBold'), fill=txtcol + (int(255 * a),), anchor='mm', stroke_width=3, stroke_fill=(10, 14, 28, int(255 * a)))
    fr.alpha_composite(lay)

def fondo_rejilla():
    im = deg_v(W, H, [(0, (12, 24, 52)), (0.55, (18, 44, 82)), (1, (8, 18, 40))])
    d = ImageDraw.Draw(im)
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=(30, 52, 92), width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(30, 52, 92), width=1)
    return im

def s_lima(fr, lt, D):
    fr.alpha_composite(fondo_rejilla())
    KPX = 13.0
    sj = silueta('sjl', KPX, (246, 160, 40))
    sm = silueta('sm', KPX, (94, 178, 236))
    a = eb(prog(lt, 0.0, 0.45))
    tsj = T('lima', 'juan'); tdos = T('lima', '2')
    lat = 1.0 + 0.025 * math.sin(lt * 3.2)
    sjx, sjy = 290, 925
    pega(fr, sj, sjx, sjy, (0.7 + 0.3 * a) * lat, sombra=True)
    b = eb(prog(lt, 0.3, 0.45))
    if b > 0:
        pega(fr, sm, 790, 925, (0.7 + 0.3 * b) * (2 - lat), sombra=True)
    if not LIMPIO[0]:
        rotulo(fr, sjx, 1094, 'SAN JUAN DE LURIGANCHO (LIMA)', 26, (255, 220, 150), a)
        rotulo(fr, 790, 1040, 'SAN MARINO · 61 km²', 28, (190, 230, 255), b)
        rotulo(fr, 790, 806, 'A LA MISMA ESCALA · INEI · ONU', 24, (200, 214, 240), ease_out(prog(lt, 0.5, 0.3)))
        K = 6.2; x0 = 120
        qa = ease_out(prog(lt, 0.9, 0.5))
        barra(fr, x0, 1140, 131.25 * K * qa, 46, (246, 160, 40), '131,25 km²', qa, (255, 255, 255))
        for j in range(2):
            u = ease_out(prog(lt, tdos - 0.1 + j * 0.45, 0.45))
            if u > 0:
                barra(fr, x0 + j * 61 * K + (1 - u) * 300, 1192, 61 * K - 6, 42, (61, 139, 255), '61 km²', u)
        q2 = ease_out(prog(lt, tdos + 0.95, 0.3))
        if q2 > 0:
            dd = ImageDraw.Draw(fr)
            check(dd, x0 + 122 * K + 46, 1192, 34 * q2, (120, 230, 140))
    titulo(fr, lt, 'MOMENTO 6 DE 6', '¿Y Lima?', t0=0.05, size=132, col=AMAR)

def icono_persona(d, x, y, s, col):
    d.ellipse([x - 9 * s, y - 34 * s, x + 9 * s, y - 16 * s], fill=col)
    d.rounded_rectangle([x - 14 * s, y - 14 * s, x + 14 * s, y + 14 * s], int(9 * s), fill=col)

def s_poblacion(fr, lt, D):
    fr.alpha_composite(fondo_rejilla())
    a = eb(prog(lt, 0.0, 0.4))
    lay = capa(); dl = ImageDraw.Draw(lay)
    if a > 0:
        icono_persona(dl, 170, 1000, 2.4 * (0.6 + 0.4 * a), AZUL_SM)
    tt = T('poblacion', '33')
    n_on = int(33 * clamp((lt - (tt - 0.6)) / 1.2))
    for k in range(n_on):
        i, j = k % 9, k // 9
        icono_persona(dl, 400 + i * 66, 880 + j * 78, 1.2, (246, 160, 40))
    fr.alpha_composite(lay)
    if not LIMPIO[0]:
        rotulo(fr, 170, 1090, 'SAN MARINO', 28, (190, 230, 255), a)
        rotulo(fr, 170, 1130, '34 151', 34, (255, 255, 255), a)
        q = ease_out(prog(lt, tt - 0.4, 0.3))
        rotulo(fr, 664, 1168, 'SAN JUAN DE LURIGANCHO · 1 124 925', 26, (255, 220, 150), q)
        if n_on > 0:
            rotulo(fr, 664, 812, f'× {n_on}', 44, AMAR, 1.0)
    titulo(fr, lt, 'SU POBLACIÓN', '≈ 33 veces', t0=0.05, size=126, col=AMAR)
    fuente(fr, 'INEI · Censos 2025 (población censada) · Estadística de San Marino', lt, t0=0.6, y=1236)

def boton(fr, cx, cy, texto, col, a, pulso=0.0):
    if a <= 0 or LIMPIO[0]:
        return
    f = font('mont', 32, 'ExtraBold'); tw = tam(texto, f)[0]
    w, h = tw + 60, 80
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 30, fill=col + (245,), outline=(255, 255, 255, 255), width=4)
    d.text((w / 2, h / 2 + 1), texto, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0))
    pega(fr, im, cx, cy, (0.7 + 0.3 * a) * (1 + 0.04 * pulso), sombra=True)

def s_pregunta(fr, lt, D):
    escena_oferta(fr, lt, D, 0.2, 99.0, base_t=20, con_mapa=False)
    fr.alpha_composite(Image.new('RGBA', (W, H), (10, 14, 30, 25)))
    boton(fr, 285, 838, 'ACEPTAR MÁS TIERRA', (214, 110, 30), eb(prog(lt, 0.35, 0.4)), max(0, math.sin(lt * 5)))
    boton(fr, 795, 838, 'QUEDARSE PEQUEÑO', (40, 130, 80), eb(prog(lt, 0.6, 0.4)), max(0, math.sin(lt * 5 + 2)))
    titulo(fr, lt, 'CUÉNTANOS EN LOS COMENTARIOS', ['¿Qué habrías hecho', 'con la oferta?'], t0=0.05, size=96, acento=AMAR)

LIMA_LL = (-77.04, -12.05)
def s_envia(fr, lt, D):
    base, caja, ppd = mapa_atlantico()
    k = W / base.width
    mp = base.resize((W, int(base.height * k)), Image.LANCZOS)
    fr.alpha_composite(deg_v(W, H, [(0, (16, 54, 92)), (1, (12, 40, 70))]))
    y_map = 658
    fr.alpha_composite(mp, (0, y_map))
    lo0, la0, lo1, la1 = caja
    def xy(lo, la):
        return (lo - lo0) * ppd * k, (la1 - la) * ppd * k + y_map
    sx, sy = xy(*SM_LL); lx, ly = xy(*LIMA_LL)
    d = ImageDraw.Draw(fr)
    brillo(fr, lx, ly - 20, 50, (255, 120, 120), 0.35)
    d = ImageDraw.Draw(fr)
    pin(d, sx, sy, 15, (94, 178, 236)); pin(d, lx, ly, 17, (255, 255, 255))
    rotulo(fr, sx + 10, sy + 34, 'SAN MARINO', 28); rotulo(fr, lx - 30, ly - 20, 'LIMA', 34, anchor='rm')
    u = ease_in_out(prog(lt, 0.2, D - 0.2))
    def curva(v):
        return sx + (lx - sx) * v, sy + (ly - sy) * v - 220 * math.sin(math.pi * v)
    lay = capa(); dl = ImageDraw.Draw(lay)
    for j in range(int(u * 60)):
        x, y = curva(j / 60)
        dl.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 255, 255, 200))
    fr.alpha_composite(lay)
    x, y = curva(u); x2, y2 = curva(min(1, u + 0.01))
    ang = math.atan2(y2 - y, x2 - x + 1e-6)
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py):
        return (x + px * ca - py * sa, y + px * sa + py * ca)
    d.polygon([R(40, 0), R(-30, -26), R(-14, 0)], fill=(255, 255, 255))
    d.polygon([R(40, 0), R(-30, 26), R(-14, 0)], fill=(200, 210, 230))
    titulo(fr, lt, 'A ALGUIEN DE SAN JUAN DE LURIGANCHO', 'Mándaselo', t0=0.05, size=146, col=AMAR)

def s_siguenos(fr, lt, D):
    fr.alpha_composite(deg_v(W, H, [(0, (12, 22, 44)), (0.55, (18, 40, 72)), (1, (8, 16, 32))]))
    d = ImageDraw.Draw(fr)
    x0, y0, sw = 75, 760, 31
    for k in range(30):
        x = x0 + k * sw
        if k < 5:
            col = GOLD
        elif k == 5:
            col = _mix((70, 66, 76), (240, 232, 214), 0.5 + 0.5 * math.sin(lt * 8))
        else:
            col = (70, 66, 76)
        d.rounded_rectangle([x, y0, x + sw - 6, y0 + 70], 7, fill=col)
    for k, nom in enumerate(['01 · Vaticano', '02 · Mónaco', '03 · Nauru', '04 · Tuvalu', '05 · San Marino']):
        a = ease_out(prog(lt, 0.1 + k * 0.16, 0.3))
        check(d, x0 + 30, y0 + 122 + k * 58, 24, GOLD)
        rotulo(fr, x0 + 64, y0 + 122 + k * 58, nom, 38, CREAM, a, anchor='lm', stroke=(14, 22, 44))
    tn = T('siguenos', '6')
    q = ease_out(prog(lt, tn - 0.25, 0.35))
    rotulo(fr, x0 + 64, y0 + 122 + 5 * 58 + 6, '06 · ¿Cuál será?', 44, AMAR, q, anchor='lm', stroke=(8, 8, 14))
    p = eb(prog(lt, T('siguenos', 'mar') - 0.25, 0.45))
    if p > 0:
        cx, cy = 745, 1010
        lay = capa(); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle([cx - 140 * p, cy - 100 * p, cx + 140 * p, cy + 100 * p], int(30 * p), fill=(70, 130, 90, 255), outline=(255, 255, 255, 255), width=4)
        dl.polygon([(cx - 120 * p, cy + 60 * p), (cx - 50 * p, cy - 60 * p), (cx, cy + 10 * p), (cx + 50 * p, cy - 70 * p), (cx + 120 * p, cy + 60 * p)], fill=(236, 240, 250, 255))
        for k in range(3):
            yy = cy + 74 * p
            dl.arc([cx - 60 * p + k * 40 * p, yy - 12 * p, cx - 20 * p + k * 40 * p, yy + 12 * p], 180, 360, fill=(80, 170, 236, 255), width=max(2, int(6 * p)))
        dl.line([(cx - 74 * p, yy + 22 * p), (cx + 74 * p, yy - 22 * p)], fill=(230, 40, 50, 255), width=max(3, int(9 * p)))
        fr.alpha_composite(lay)
        rotulo(fr, cx, cy + 136 * p, 'sin mar… ni sus vecinos', 28, (255, 240, 200), min(1, p))
    pul = 1 + 0.04 * max(0, math.sin(lt * 5.2))
    titulo(fr, lt, 'NO TE PIERDAS EL N.º 6', 'Síguenos', t0=0.05, size=int(146 * pul), col=CREAM)

ESC = {'gancho': s_gancho, 'promesa': s_promesa, 'm301': s_301, 'santo': s_santo, 'm1797': s_1797, 'm1861': s_1861,
       'cita': s_cita, 'm1944': s_1944, 'hoy': s_hoy, 'lima': s_lima, 'poblacion': s_poblacion,
       'pregunta': s_pregunta, 'envia': s_envia, 'siguenos': s_siguenos}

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
    z = 1.0 + 0.04 * ease_in_out(lt / 4.0)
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
    f = font('mont', 28, 'ExtraBold'); tx = 'SERIE · 05/30'; tw = tam(tx, f)[0]
    im = Image.new('RGBA', (tw + 44, 58), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, tw + 43, 57], 29, fill=(22, 18, 16, 205), outline=GOLD, width=2)
    d.text(((tw + 44) / 2, 30), tx, font=f, fill=CREAM, anchor='mm')
    return im

@functools.lru_cache(maxsize=1)
def mini_italia():
    """Recuadro con Italia y San Marino resaltado."""
    im = Image.new('RGBA', (300, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 299, 329], 24, fill=(18, 92, 150, 240), outline=GOLD, width=4)
    it, sm = datos_mapa()
    def xy(lo, la):
        return 150 + (lo - 12.5) * 111.32 * 0.73 * 0.27, 165 - (la - 42.0) * 110.57 * 0.27
    for p in it:
        if p['name'] in ('Italy',):
            for ring in p['rings']:
                pts = [xy(lo, la) for lo, la in ring]
                if len(pts) > 2:
                    d.polygon(pts, fill=(240, 216, 160), outline=(190, 160, 110))
    sx, sy = xy(*SM_LL)
    d.ellipse([sx - 11, sy - 11, sx + 11, sy + 11], fill=(226, 44, 56), outline=(255, 255, 255), width=3)
    return im

@functools.lru_cache(maxsize=1)
def portada():
    """Portada (primer cuadro): Italia grande con San Marino encerrado bajo un candado, lupa con las tres torres y título gigante."""
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    fr.alpha_composite(deg_v(W, H, [(0, (14, 33, 61)), (0.42, (20, 86, 144)), (1, (14, 70, 120))]))
    clon, clat, k, cy = 12.7, 42.0, 0.6, 1160
    mapa_italia(fr, clon, clat, k, cy=cy)
    sx, sy = ll2xy(*SM_LL, clon, clat, k, W / 2, cy)
    # lupa con las torres
    esc = escenario('tarde').crop((360, 760, 960, 1240)).resize((340, 272), Image.LANCZOS)
    lupa = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
    lupa.paste(esc.crop((20, 0, 320, 300)) if esc.height >= 300 else esc.resize((300, 300)), (0, 0))
    m = Image.new('L', (300, 300), 0); ImageDraw.Draw(m).ellipse([0, 0, 299, 299], fill=255)
    lupa.putalpha(m)
    lx, ly = 815, 1010
    d = ImageDraw.Draw(fr)
    d.line([(sx, sy), (lx - 110, ly + 60)], fill=GOLD, width=6)
    pega(fr, lupa, lx, ly, 1.0, sombra=True)
    d = ImageDraw.Draw(fr)
    d.ellipse([lx - 152, ly - 152, lx + 152, ly + 152], outline=GOLD, width=8)
    d.ellipse([sx - 16, sy - 16, sx + 16, sy + 16], fill=(226, 44, 56), outline=(255, 255, 255), width=4)
    candado(d, sx - 4, sy - 96, 64, 1.0)
    fr.alpha_composite(banda_sup(), (0, 0))
    d = ImageDraw.Draw(fr)
    f1 = font('anton', 150)
    for j_, ln in enumerate(['UN PAÍS', 'ENCERRADO', 'DENTRO DE OTRO']):
        d.text((W / 2, 428 + j_ * 156), ln, font=f1, fill=AMAR, anchor='mm', stroke_width=10, stroke_fill=(0, 0, 0))
    fp = font('mont', 30, 'ExtraBold'); txp = 'LOS 30 PAÍSES MÁS PEQUEÑOS · 05/30'; wp = tam(txp, fp)[0] + 90
    d.rounded_rectangle([W / 2 - wp / 2, 1316, W / 2 + wp / 2, 1384], 34, fill=(200, 40, 48))
    d.text((W / 2, 1350), txp, font=fp, fill=(255, 255, 255), anchor='mm')
    d.rounded_rectangle([W / 2 - 330, 1408, W / 2 + 330, 1476], 34, fill=(14, 18, 34), outline=GOLD, width=3)
    d.text((W / 2, 1442), 'SAN MARINO EN 6 MOMENTOS', font=font('mont', 34, 'ExtraBold'), fill=CREAM, anchor='mm')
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
    tg = INI['hoy'] + 0.5; tf = FIN['hoy'] + 0.05
    if tg <= t <= tf and not LIMPIO[0]:
        a = min(ease_out(prog(t, tg, 0.3)), 1 - prog(t, tf - 0.25, 0.25))
        lay = Image.new('RGBA', (W, 140), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        tx = 'Guárdalo para tu viaje a Italia'
        f = font('mont', 34, 'ExtraBold'); tw = tam(tx, f)[0]
        x0 = 510 - (tw + 104) / 2
        ld.rounded_rectangle([x0, 30, x0 + tw + 104, 108], 39, fill=(52, 40, 22, 242), outline=GOLD, width=3)
        s_ = 28; mx, my = x0 + 30, 47
        ld.polygon([(mx, my), (mx + s_, my), (mx + s_, my + 1.3 * s_), (mx + s_ / 2, my + 0.95 * s_), (mx, my + 1.3 * s_)], fill=GOLD)
        ld.text((x0 + 76, 69), tx, font=f, fill=CREAM, anchor='lm')
        lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
        fr.alpha_composite(lay, (0, 336))

def cuadro(n, limpio=False):
    t = n / FPS
    if t < 0.30 and not limpio:
        return portada().convert('RGB')
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    if t >= INI['firma'] - 0.1:
        prev = escena_en(INI['firma'] - 0.2)
        _lim = LIMPIO[0]; LIMPIO[0] = True
        try:
            dibuja_escena(fr, prev, INI['firma'] - 0.2)
        finally:
            LIMPIO[0] = _lim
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
        _lim = LIMPIO[0]; LIMPIO[0] = True
        try:
            dibuja_escena(f2, prev, INI[act] - LEAD - 0.01)
        finally:
            LIMPIO[0] = _lim
        a = 1 - ease_in_out(lt / 0.22)
        f2.putalpha(int(255 * a))
        fr.alpha_composite(f2)
    if not limpio:
        if act not in SIN_SUB:
            fr.alpha_composite(banda_img(), (0, 1160))
        for fn in DIFERIDOS:
            fn(fr)
        DIFERIDOS.clear()
        guardalo(fr, t)
        tira(fr, t)
        fr.alpha_composite(sello(), (48, 240))
        cs = chip_serie(); fr.alpha_composite(cs, (W - cs.width - 48, 250))
        subtitulos(fr, t)
    else:
        DIFERIDOS.clear()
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
    env = np.minimum(1, t / 0.006) * np.exp(-dec * t)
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

def clic(vol=0.08):
    t = np.arange(int(0.09 * SR)) / SR
    a = np.sin(2 * np.pi * 1800 * t) * np.exp(-70 * t) + 0.6 * np.sin(2 * np.pi * 900 * t) * np.exp(-50 * t)
    return (vol * a).astype(np.float32)

def papel(vol=0.05, dur=0.5):
    rng = np.random.default_rng(3); n = int(dur * SR)
    x = rng.standard_normal(n).astype(np.float32)
    x = x - np.convolve(x, np.ones(6) / 6, mode='same')
    env = np.sin(np.pi * np.arange(n) / n) * (0.6 + 0.4 * np.sin(np.arange(n) / SR * 60))
    return (vol * x * env).astype(np.float32)

def musica(n):
    """Mandolina y laúd suaves en re mayor (I–V–vi–IV), 92 bpm, con colchón de cuerdas: sabor italiano medieval."""
    out = np.zeros(n, dtype=np.float32)
    acordes = [[50, 54, 57, 62], [45, 49, 52, 57], [47, 50, 54, 59], [43, 47, 50, 55]]
    lc = 60 / 92 * 4
    for k in range(int(n / SR / lc) + 2):
        s0 = int(k * lc * SR); s1 = min(n, int((k + 1) * lc * SR + 1.2 * SR))
        if s0 >= n:
            break
        tt = np.arange(s1 - s0) / SR
        env = np.minimum(1, tt / 0.9) * np.clip((lc + 1.2 - tt) / 1.2, 0, 1)
        for midi in acordes[k % 4]:
            f = 440 * 2 ** ((midi - 69) / 12)
            vib = 1 + 0.002 * np.sin(2 * np.pi * 5 * tt)
            out[s0:s1] += (0.034 * env * (np.sin(2 * np.pi * f * tt * vib) + 0.3 * np.sin(2 * np.pi * 2.001 * f * tt))).astype(np.float32)
        ac = acordes[k % 4]
        notas = [ac[0] + 24, ac[2] + 12, ac[3] + 12, ac[1] + 24, ac[2] + 24, ac[3] + 12, ac[1] + 24, ac[2] + 12]
        paso = 60 / 92 / 2
        for j in range(int(lc / paso)):
            ts = s0 + int(j * paso * SR)
            if ts >= n:
                break
            f = 440 * 2 ** ((notas[j % 8] - 69) / 12)
            nota = tono(f, 0.5, 0.05 if j % 2 == 0 else 0.032, 7.5, (1, 0.62, 0.38, 0.2, 0.1))
            if j % 2 == 1:
                nota = nota + np.concatenate([np.zeros(int(0.09 * SR), dtype=np.float32), tono(f, 0.41, 0.018, 9, (1, 0.5, 0.25))])[:len(nota)]
            e = min(n, ts + len(nota)); out[ts:e] += nota[:e - ts]
        tb = s0
        bajo = tono(440 * 2 ** ((ac[0] - 12 - 69) / 12), lc, 0.06, 1.2, (1, 0.25))
        e = min(n, tb + len(bajo)); out[tb:e] += bajo[:e - tb]
    y = np.zeros_like(out); a = 0.16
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
    g = np.repeat(1 - 0.66 * sm, hop)[:n]
    # en la escena de la guerra la música baja un poco más (respeto)
    s0, s1 = int((INI['m1944'] - 0.2) * SR), int((FIN['m1944'] + 0.1) * SR)
    g[s0:s1] *= 0.7
    m = m / (np.abs(m).max() + 1e-9) * 0.13 * g
    fx = np.zeros(n, dtype=np.float32)
    def pon(snd, tt):
        s = int(tt * SR); e = min(n, s + len(snd)); fx[s:e] += snd[:e - s]
    for i in IDS[1:-1]:
        prev = IDS[IDS.index(i) - 1]
        hueco_ = INI[i] - FIN[prev]
        pon(whoosh(0.04, max(0.12, min(0.32, hueco_ + 0.1))), FIN[prev] - 0.05)
    g0 = INI['gancho'] - LEAD
    pon(pop(0.045), g0 + 1.25); pon(clic(0.07), g0 + 1.62); pon(pop(0.045), g0 + 1.80)
    pon(ding(0.04), INI['promesa'] + t_pal('promesa', 'san'))
    for j in range(6):
        pon(pop(0.028), INI['promesa'] + t_pal('promesa', '6') - 0.2 + j * 0.09)
    pon(pop(0.035), INI['m301'] + t_pal('m301', 'tradición'))
    pon(pop(0.035), INI['m301'] + t_pal('m301', 'cantero'))
    pon(ding(0.035), INI['santo'] + t_pal('santo', 'san'))
    pon(pop(0.035), INI['m1797'] + t_pal('m1797', 'territorio'))
    pon(pop(0.02), INI['m1797'] + t_pal('m1797', 'no') + 0.12)
    pon(papel(0.02, 0.6), INI['m1861'] + t_pal('m1861', 'escribe'))
    pon(papel(0.02, 0.5), INI['cita'] - 0.1)
    pon(ding(0.03), INI['m1944'] + t_pal('m1944', 'refugiados'))
    pon(pop(0.035), INI['hoy'] + t_pal('hoy', '34'))
    pon(pop(0.035), INI['hoy'] + t_pal('hoy', 'jefes'))
    pon(pop(0.03), INI['hoy'] + t_pal('hoy', 'cambian'))
    for j in range(2):
        pon(pop(0.04), INI['lima'] + t_pal('lima', '2') + 0.4 + j * 0.45)
    pon(ding(0.02), FIN['lima'] + 0.02)
    for j in range(12):
        pon(tic(0.02), INI['poblacion'] + t_pal('poblacion', '33') - 0.5 + j * 0.1)
    pon(pop(0.035), INI['siguenos'] + t_pal('siguenos', 'mar') - 0.1)
    fin = int(TOTAL * SR); f = int(0.8 * SR)
    total = voz + m + fx
    total[fin - f:fin] *= np.linspace(1, 0, f)
    total = total[:fin]
    sf.write(dst + '.pre.wav', np.stack([total, total], 1), SR)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', dst + '.pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', dst + '.pre.wav', '-af', af, '-ar', '48000', dst], check=True)
    os.remove(dst + '.pre.wav')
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
    elif modo == 'hoja':
        paso = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
        ts = np.arange(0.1, TOTAL, paso)
        ims = [cuadro(int(t * FPS)).resize((216, 384), Image.BILINEAR) for t in ts]
        cols = 8; rows = math.ceil(len(ims) / cols)
        hoja = Image.new('RGB', (cols * 216, rows * 404), (20, 20, 20))
        dh = ImageDraw.Draw(hoja)
        for k, (t, im) in enumerate(zip(ts, ims)):
            x, y = (k % cols) * 216, (k // cols) * 404
            hoja.paste(im, (x, y)); dh.text((x + 6, y + 386), f'{t:.1f}s', fill=(255, 255, 0))
        hoja.save(f'{AQ}/prueba/hoja.jpg', quality=85)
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

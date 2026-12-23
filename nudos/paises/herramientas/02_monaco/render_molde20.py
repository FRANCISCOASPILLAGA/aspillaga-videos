"""Nudos de la Historia · Serie 30 países · 02 Mónaco (molde 20: infografía ilustrada, una cifra por escena).
python3 render.py prueba t1,t2,...   → PNG de esos segundos
python3 render.py tiempos            → línea de tiempo
python3 render.py video              → video.mp4 (1080×1920, 30 fps) + portada.jpg
"""
import json, math, os, re, subprocess, sys, functools, random
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/comun')
from infog import font, tam, clamp, ease_out, ease_in_out, ease_back, prog, simbolo, pildora_marca, proyecta, GOLD, CREAM, BROWN, W, H
from infog import _mix

AQ = os.path.dirname(os.path.abspath(__file__))
FPS = 30; T_VOZ = 0.33; COLA = 1.0; GAP = 0.24
GAPS = {'fraile': 0.36, 'pregunta': 0.22, 'envia': 0.18, 'siguenos': 0.2, 'firma': 0.22}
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
ROJO = (206, 17, 38); BLANCO = (250, 248, 244); NAVY = (16, 22, 44)
SS = 2

def eb(x):
    """ease_back que devuelve 0 exacto antes de empezar (evita 1e-16 > 0)."""
    return ease_back(x) if x > 1e-6 else 0.0

# ================= tiempos de palabra (voz → subtítulos) =================
HABLADO = {'2': 'dos', 'km²': 'kilómetros cuadrados', '3': 'tres', '38': 'treinta y ocho mil', '367': 'trescientas sesenta y siete',
           '6': 'seis', '2024': 'dos mil veinticuatro', '1': 'mil', '200': 'doscientos', '1297': 'mil doscientos noventa y siete',
           '700': 'setecientos', '857': 'ochocientas cincuenta y siete'}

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
    """Tiempo de cada palabra: cortes de frase en la pausa detectada más cercana al corte esperado por sílabas."""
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
    """Tiempo (relativo al inicio de la línea) en que empieza la palabra; n = enésima coincidencia."""
    limpio = lambda tk: re.sub(r'[¿?¡!.,:;«»]', '', tk.split('\u00a0')[0]).lower()
    P = palabras(idl); hits = [a for tk, a, b, s in P if limpio(tk) == prefijo.lower()]
    if not hits:
        hits = [a for tk, a, b, s in P if limpio(tk).startswith(prefijo.lower())]
    if not hits:
        raise KeyError(prefijo)
    return hits[min(n, len(hits) - 1)]

def T(idl, prefijo, n=0):
    """Tiempo local de escena (la escena arranca LEAD s antes de la voz)."""
    return t_pal(idl, prefijo, n) + LEAD

@functools.lru_cache(maxsize=None)
def trozos(idl):
    """Trozos de subtítulo: por frase y, si es larga, de a 6 palabras como máximo."""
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

SUB_Y = (1302, 1384)
def subtitulos(fr, t):
    if t < T_VOZ - 0.05:
        return
    act = None
    for i in IDS:
        if t >= INI[i] - 0.05:
            act = i
    if act is None or act == 'firma' and t > FIN['firma'] + 0.6:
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

def banda_inferior(fr):
    fr.alpha_composite(banda_img(), (0, 1140))

@functools.lru_cache(maxsize=1)
def banda_img():
    h = 560; a = np.zeros((h, W), dtype=np.uint8)
    for y in range(h):
        k = y / h
        v = 185 * k / 0.2 if k < 0.2 else (185 if k < 0.5 else 185 * (1 - (k - 0.5) / 0.5) ** 1.5)
        a[y, :] = int(v)
    im = Image.new('RGBA', (W, h), (6, 8, 16, 0)); im.putalpha(Image.fromarray(a))
    return im

@functools.lru_cache(maxsize=2)
def panel_texto(abajo=720):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 348, W - 30, abajo], 46, fill=(8, 10, 20, 150))
    return im.filter(ImageFilter.GaussianBlur(18))

@functools.lru_cache(maxsize=1)
def banda_sup():
    h = 780; a = np.zeros((h, W), dtype=np.uint8)
    for y in range(h):
        k = y / h
        a[y, :] = int(165 * (1 - k) ** 1.6)
    im = Image.new('RGBA', (W, h), (6, 8, 16, 0)); im.putalpha(Image.fromarray(a))
    return im

# ================= capas de texto del molde 20 =================
def espaciado(d, cx, y, texto, f, fill, track=6):
    ws = [tam(c, f)[0] if c != ' ' else f.size * 0.32 for c in texto]
    total = sum(ws) + track * (len(texto) - 1)
    x = cx - total / 2
    for c, w in zip(texto, ws):
        if c != ' ':
            d.text((x, y), c, font=f, fill=fill, anchor='lm')
        x += w + track

def capas(fr, lt, etiqueta, titulo, t0=0.05, linea=None, t_linea=None, col_tit=CREAM, size=150, acento=None, y_tit=520, oscuro=False):
    """Etiqueta dorada espaciada + título grande con serifa (+ línea opcional)."""
    if LIMPIO[0]:
        return
    fr.alpha_composite(banda_sup(), (0, 0))
    if oscuro:
        fr.alpha_composite(panel_texto(735 if isinstance(titulo, list) else 668), (0, 0))
    lay = Image.new('RGBA', (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a1 = ease_out(prog(lt, t0, 0.35))
    if etiqueta and a1 > 0:
        fe = font('mont', 30, 'ExtraBold')
        espaciado(d, W / 2, 62 + (1 - a1) * 14, etiqueta, fe, GOLD + (int(255 * a1),), track=5)
    p = prog(lt, t0 + 0.12, 0.45)
    if titulo and p > 0:
        partes = titulo if isinstance(titulo, list) else [titulo]
        y = 62 + 36 + int(size * 0.56)
        for k, tx in enumerate(partes):
            sz = size if k == 0 else int(size * 0.62)
            f = font('lora', sz, 'Bold')
            while tam(tx, f)[0] > 960 and sz > 40:
                sz -= 6; f = font('lora', sz, 'Bold')
            sc = 0.82 + 0.18 * ease_back(p)
            img = Image.new('RGBA', (W, sz + 80), (0, 0, 0, 0)); di = ImageDraw.Draw(img)
            col = (acento if (acento and k == 1) else col_tit)
            di.text((W / 2, (sz + 80) / 2), tx, font=f, fill=col + (255,), anchor='mm', stroke_width=5, stroke_fill=(10, 8, 6, 255))
            if sc < 0.999:
                img = img.resize((int(W * sc), int((sz + 80) * sc)), Image.BILINEAR)
            if p < 1:
                img.putalpha(img.getchannel('A').point(lambda v: int(v * min(1, p * 2))))
            lay.alpha_composite(img, (int(W / 2 - img.width / 2), int(y - img.height / 2)))
            y += int(size * 0.5 + size * 0.62 * 0.62) if k == 0 else int(sz * 1.1)
    if linea:
        q = ease_out(prog(lt, t_linea if t_linea is not None else t0 + 0.5, 0.35))
        if q > 0:
            fl = font('pop_b', 40)
            d.text((W / 2, 445 + (1 - q) * 12), linea, font=fl, fill=(246, 196, 84, int(255 * q)), anchor='mm', stroke_width=3, stroke_fill=(8, 8, 14, int(255 * q)))
    fr.alpha_composite(lay, (0, 330))

def fuente(fr, texto, lt, t0=0.4, y=1186, x=510):
    if LIMPIO[0]:
        return
    a = ease_out(prog(lt, t0, 0.35))
    if a <= 0:
        return
    f = font('pop_m', 27); tw = tam(texto, f)[0]
    w, h = tw + 40, 46
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 23, fill=(0, 0, 0, 150), outline=(255, 255, 255, 50))
    d.text((w / 2, h / 2 + 1), texto, font=f, fill=(225, 220, 210), anchor='mm')
    im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(x - w / 2), int(y - h / 2)))

def chip(fr, cx, cy, texto, lt, t0, fondo=(200, 40, 50), size=40, col=(255, 255, 255)):
    if LIMPIO[0]:
        return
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

# ================= utilidades de dibujo =================
def deg_v(w, h, stops):
    pos = [s[0] for s in stops]; y = np.linspace(0, 1, h)
    cols = np.stack([np.interp(y, pos, [s[1][c] for s in stops]) for c in range(3)], 1)
    arr = np.repeat(cols[:, None, :], w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, 'RGB').convert('RGBA')

def brillo(im, cx, cy, r, color, alfa=0.6):
    g = Image.new('RGBA', (int(r * 4), int(r * 4)), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse([r, r, 3 * r, 3 * r], fill=color + (int(255 * alfa),))
    g = g.filter(ImageFilter.GaussianBlur(r * 0.5))
    im.alpha_composite(g, (int(cx - 2 * r), int(cy - 2 * r)))

def cresta(w, y0, amp, seed, n=7):
    rng = random.Random(seed)
    xs = np.linspace(-30, w + 30, 160); ys = np.zeros_like(xs)
    for k in range(1, 5):
        a = amp / (k * 1.25); f = rng.uniform(0.8, 1.25) * k * n / w * math.pi; ph = rng.uniform(0, 6.28)
        ys += a * np.abs(np.sin(xs * f + ph))
    return [(float(x), float(y0 - y)) for x, y in zip(xs, ys)]

def poligono_relleno(d, pts, fondo_y, color):
    d.polygon(pts + [(pts[-1][0], fondo_y), (pts[0][0], fondo_y)], fill=color)

def camara(im, cx, cy, z):
    w, h = W / z, H / z
    x0 = clamp(cx - w / 2, 0, im.width - w); y0 = clamp(cy - h / 2, 0, im.height - h)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))

# ================= panorama de Mónaco =================
PW = 1240
HORIZ = 1168
PALETA = [(238, 220, 188), (229, 178, 128), (236, 196, 166), (246, 238, 222), (214, 156, 112), (200, 210, 192), (240, 206, 150)]

@functools.lru_cache(maxsize=4)
def ciudad_datos(seed=3):
    """Edificios de la ladera de Monte-Carlo (a la derecha) y sus ventanas, en coordenadas del panorama."""
    rng = random.Random(seed); edif = []; vent = []
    for fila in range(7):  # de atrás hacia adelante
        y_base = HORIZ - 40 - (6 - fila) * 46
        x = 560 + rng.randint(-20, 30) + (6 - fila) * 18
        while x < PW + 40:
            w = rng.randint(46, 96); h = rng.randint(70, 190) - fila * 4
            sombra = 0.12 + (6 - fila) * 0.035
            col = PALETA[rng.randrange(len(PALETA))]
            techo = rng.random() < 0.35
            edif.append((x, y_base - h, w, h, col, sombra, techo, fila))
            for vy in range(int(y_base - h + 16), int(y_base - 14), 22):
                for vx in range(int(x + 9), int(x + w - 12), 17):
                    vent.append((vx, vy, fila))
            x += w + rng.randint(2, 12)
    rng.shuffle(vent)
    return edif, vent

def dibuja_ciudad(d, noche=False):
    edif, vent = ciudad_datos()
    for (x, y, w, h, col, sombra, techo, fila) in edif:
        c = _mix(col, (40, 50, 80) if noche else (120, 140, 170), sombra + (0.45 if noche else 0))
        d.rectangle([x * SS, y * SS, (x + w) * SS, (y + h + 60) * SS], fill=c)
        d.rectangle([(x + w - 10) * SS, y * SS, (x + w) * SS, (y + h + 60) * SS], fill=_mix(c, (0, 0, 0), 0.18))
        if techo:
            d.polygon([(x * SS - 6, y * SS), ((x + w) * SS + 6, y * SS), ((x + w / 2) * SS, (y - 16) * SS)], fill=_mix((190, 92, 60), (40, 40, 70), 0.5 if noche else sombra))
    for (vx, vy, fila) in vent:
        col = (255, 212, 130) if (noche and (vx * 7 + vy * 3) % 5 < 3) else _mix((70, 92, 118), (30, 36, 60), 0.5 if noche else 0)
        d.rectangle([vx * SS, vy * SS, (vx + 7) * SS, (vy + 10) * SS], fill=col)

def dibuja_roca(d, noche=False):
    """El Peñón (Le Rocher) a la izquierda, con el Palacio y la catedral."""
    k = 0.55 if noche else 0
    roca = [(-20, 960), (40, 948), (120, 944), (260, 946), (400, 950), (470, 962), (505, 990), (520, 1040), (548, 1092), (566, 1140), (590, HORIZ + 6), (-20, HORIZ + 6)]
    d.polygon([(x * SS, y * SS) for x, y in roca], fill=_mix((182, 140, 92), (30, 30, 60), k))
    for j in range(9):
        y = 980 + j * 21
        d.line([(0, y * SS), ((470 + j * 12) * SS, (y + 6) * SS)], fill=_mix((150, 110, 70), (24, 24, 50), k), width=3 * SS)
    d.polygon([(470 * SS, 962 * SS), (505 * SS, 990 * SS), (520 * SS, 1040 * SS), (548 * SS, 1092 * SS), (566 * SS, 1140 * SS), (590 * SS, HORIZ * SS), (520 * SS, HORIZ * SS), (480 * SS, 1060 * SS)], fill=_mix((140, 100, 62), (20, 20, 44), k))
    # vegetación
    for (cx, cy, r) in [(40, 944, 26), (90, 948, 20), (440, 950, 22), (478, 962, 16)]:
        d.ellipse([(cx - r * 1.5) * SS, (cy - r) * SS, (cx + r * 1.5) * SS, (cy + r * 0.5) * SS], fill=_mix((70, 110, 60), (14, 30, 30), k))
    # catedral (piedra blanca) a la izquierda
    cw = _mix((246, 240, 228), (60, 66, 96), k)
    d.rectangle([60 * SS, 868 * SS, 150 * SS, 946 * SS], fill=cw)
    d.polygon([(54 * SS, 870 * SS), (156 * SS, 870 * SS), (105 * SS, 840 * SS)], fill=_mix(cw, (0, 0, 0), 0.08))
    d.rectangle([150 * SS, 846 * SS, 176 * SS, 946 * SS], fill=_mix(cw, (0, 0, 0), 0.05))
    d.pieslice([150 * SS, 834 * SS, 176 * SS, 858 * SS], 180, 360, fill=_mix(cw, (0, 0, 0), 0.05))
    d.pieslice([88 * SS, 900 * SS, 122 * SS, 934 * SS], 180, 360, fill=_mix((120, 100, 80), (20, 20, 40), k))
    d.rectangle([88 * SS, 917 * SS, 122 * SS, 946 * SS], fill=_mix((120, 100, 80), (20, 20, 40), k))
    d.line([(105 * SS, 826 * SS), (105 * SS, 842 * SS)], fill=_mix((200, 170, 90), (90, 80, 60), k), width=3 * SS)
    d.line([(99 * SS, 831 * SS), (111 * SS, 831 * SS)], fill=_mix((200, 170, 90), (90, 80, 60), k), width=3 * SS)
    # palacio
    pw_ = _mix((240, 222, 186), (70, 70, 100), k)
    d.rectangle([215 * SS, 866 * SS, 440 * SS, 946 * SS], fill=pw_)
    for x in range(215, 440, 14):
        d.rectangle([x * SS, 856 * SS, (x + 8) * SS, 866 * SS], fill=pw_)
    for (tx, tw_, th) in [(196, 34, 112), (300, 40, 128), (430, 34, 104)]:
        d.rectangle([tx * SS, (946 - th) * SS, (tx + tw_) * SS, 946 * SS], fill=_mix(pw_, (0, 0, 0), 0.06))
        for x in range(tx, tx + tw_, 10):
            d.rectangle([x * SS, (946 - th - 9) * SS, (x + 6) * SS, (946 - th) * SS], fill=_mix(pw_, (0, 0, 0), 0.06))
    for x in range(228, 432, 24):
        d.pieslice([x * SS, 888 * SS, (x + 12) * SS, 900 * SS], 180, 360, fill=_mix((150, 120, 90), (255, 214, 140), 0.85 if noche else 0))
        d.rectangle([x * SS, 894 * SS, (x + 12) * SS, 912 * SS], fill=_mix((150, 120, 90), (255, 214, 140), 0.85 if noche else 0))
    d.pieslice([306 * SS, 912 * SS, 334 * SS, 940 * SS], 180, 360, fill=_mix((110, 80, 60), (255, 200, 120), 0.7 if noche else 0))
    d.rectangle([306 * SS, 926 * SS, 334 * SS, 946 * SS], fill=_mix((110, 80, 60), (255, 200, 120), 0.7 if noche else 0))
    d.line([(320 * SS, 818 * SS), (320 * SS, 740 * SS)], fill=(60, 50, 40), width=3 * SS)

MASTIL = (320, 742)

def bandera(d, x, y, t, w=64, h=40, s=1.0):
    """Bandera de Mónaco (rojo arriba, blanco abajo) ondeando; (x, y) = punta superior del mástil."""
    pts_top, pts_mid, pts_bot = [], [], []
    for k in range(13):
        u = k / 12; ox = x + u * w * s
        oy = math.sin(t * 5 + u * 5) * 5 * u * s
        pts_top.append((ox, y + oy)); pts_mid.append((ox, y + h / 2 * s + oy)); pts_bot.append((ox, y + h * s + oy))
    d.polygon(pts_top + pts_mid[::-1], fill=ROJO)
    d.polygon(pts_mid + pts_bot[::-1], fill=BLANCO)

@functools.lru_cache(maxsize=3)
def panorama(variante='atardecer'):
    noche = variante == 'noche'
    if variante == 'dia':
        cielo = deg_v(PW, HORIZ + 10, [(0, (58, 120, 182)), (0.55, (132, 186, 222)), (1, (214, 230, 236))])
    elif noche:
        cielo = deg_v(PW, HORIZ + 10, [(0, (6, 10, 30)), (0.6, (16, 24, 60)), (1, (40, 50, 92))])
    else:
        cielo = deg_v(PW, HORIZ + 10, [(0, (34, 44, 92)), (0.42, (122, 92, 136)), (0.78, (236, 150, 108)), (1, (252, 206, 140))])
    im = Image.new('RGBA', (PW, H), (0, 0, 0, 255)); im.alpha_composite(cielo, (0, 0))
    if noche:
        rng = random.Random(9); dd = ImageDraw.Draw(im)
        for _ in range(170):
            x, y = rng.randint(0, PW), rng.randint(0, 900); r = rng.choice([1, 1, 1, 2])
            dd.ellipse([x - r, y - r, x + r, y + r], fill=(230, 230, 255, rng.randint(120, 230)))
        brillo(im, 170, 640, 60, (200, 210, 255), 0.35)
        dd.ellipse([146, 616, 194, 664], fill=(236, 236, 226))
    elif variante == 'dia':
        brillo(im, 930, 700, 110, (255, 240, 200), 0.5)
        ImageDraw.Draw(im).ellipse([890, 660, 970, 740], fill=(255, 246, 220))
    else:
        brillo(im, 940, 930, 170, (255, 190, 110), 0.55)
        ImageDraw.Draw(im).ellipse([884, 874, 996, 986], fill=(255, 226, 160))
    # montañas (2 capas) a 2x
    big = Image.new('RGBA', (PW * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    c1 = {'dia': (150, 168, 196), 'noche': (28, 34, 66), 'atardecer': (150, 112, 150)}[variante]
    c2 = {'dia': (108, 136, 150), 'noche': (20, 26, 52), 'atardecer': (112, 86, 122)}[variante]
    poligono_relleno(d, [(x * SS, y * SS) for x, y in cresta(PW, 1010, 270, 5, 5)], H * SS, c1)
    poligono_relleno(d, [(x * SS, y * SS) for x, y in cresta(PW, 1090, 210, 11, 6)], H * SS, c2)
    # ladera verde de Monte-Carlo
    lad = [(520, HORIZ), (600, 1080), (760, 900), (980, 800), (PW + 20, 760), (PW + 20, HORIZ)]
    d.polygon([(x * SS, y * SS) for x, y in lad], fill={'dia': (104, 130, 92), 'noche': (18, 30, 36), 'atardecer': (110, 104, 92)}[variante])
    dibuja_ciudad(d, noche)
    dibuja_roca(d, noche)
    # mar
    mar = deg_v(PW * SS, (H - HORIZ) * SS, [(0, {'dia': (60, 130, 172), 'noche': (16, 28, 64), 'atardecer': (92, 98, 150)}[variante]),
                                          (0.35, {'dia': (30, 92, 140), 'noche': (10, 18, 44), 'atardecer': (44, 56, 104)}[variante]),
                                          (1, {'dia': (12, 44, 82), 'noche': (4, 8, 22), 'atardecer': (16, 22, 52)}[variante])])
    big.alpha_composite(mar, (0, HORIZ * SS))
    # puerto (malecón)
    d.rectangle([560 * SS, (HORIZ + 4) * SS, 640 * SS, (HORIZ + 14) * SS], fill=(214, 206, 190) if not noche else (60, 62, 84))
    im.alpha_composite(big.resize((PW, H), Image.LANCZOS))
    if variante == 'atardecer':
        g = Image.new('RGBA', (PW, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for k in range(26):
            y = HORIZ + 14 + k * 26; w = 150 - k * 3
            gd.rectangle([940 - w / 2, y, 940 + w / 2, y + 5], fill=(255, 200, 130, max(0, 150 - k * 5)))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(2)))
    if noche:
        g = Image.new('RGBA', (PW, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for k in range(22):
            y = HORIZ + 14 + k * 28; w = 90 - k * 2
            gd.rectangle([170 - w / 2, y, 170 + w / 2, y + 4], fill=(220, 226, 255, max(0, 110 - k * 4)))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(2)))
    return im

YATES = [(640, 1196, 1.0, 0), (700, 1214, 1.2, 1), (760, 1192, 0.9, 1), (820, 1222, 1.3, 0), (600, 1236, 1.1, 1), (900, 1206, 1.0, 1)]
OLAS = [(random.Random(k).randint(0, PW), random.Random(k + 99).randint(HORIZ + 30, 1900), random.Random(k + 7).uniform(0, 6.28)) for k in range(70)]

def vida_panorama(im, t, noche=False, gaviotas=True, con_bandera=True):
    d = ImageDraw.Draw(im)
    for (x, y, ph) in OLAS:
        a = int((60 + 50 * math.sin(t * 2 + ph)) * (0.6 if noche else 1))
        dx = math.sin(t * 0.8 + ph) * 10; L = 14 + (y - HORIZ) * 0.04
        d.line([(x + dx, y), (x + dx + L, y)], fill=(230, 240, 255, max(0, a)), width=2)
    for (x, y, s, vela) in YATES:
        yy = y + math.sin(t * 1.6 + x) * 2.5
        casco = [(x - 26 * s, yy), (x + 26 * s, yy), (x + 18 * s, yy + 10 * s), (x - 20 * s, yy + 10 * s)]
        d.polygon(casco, fill=(250, 250, 246) if not noche else (150, 156, 180))
        d.rectangle([x - 10 * s, yy - 8 * s, x + 12 * s, yy], fill=(236, 236, 232) if not noche else (120, 126, 150))
        if vela:
            d.line([(x, yy - 8 * s), (x, yy - 50 * s)], fill=(90, 90, 90), width=2)
            d.polygon([(x + 2, yy - 48 * s), (x + 2, yy - 10 * s), (x + 22 * s, yy - 10 * s)], fill=(248, 244, 236) if not noche else (130, 136, 160))
    if con_bandera:
        bandera(d, MASTIL[0], MASTIL[1], t, 54, 34)
    if gaviotas and not noche:
        for k, (x0, y0, v) in enumerate([(-60, 600, 70), (-260, 700, 55), (-420, 560, 62)]):
            x = (x0 + t * v) % (PW + 300) - 100; y = y0 + math.sin(t * 0.9 + k) * 12
            ala = math.sin(t * 7 + k * 2) * 9
            col = (40, 40, 50) if True else (255, 255, 255)
            d.line([(x - 16, y - ala), (x, y), (x + 16, y - ala)], fill=col, width=3, joint='curve')

# ================= personajes =================
PIEL = (236, 196, 160); HABITO = (122, 82, 52); HABITO2 = (98, 64, 40)

def fraile_lado(t, paso=0.0, brazo=0.0, espada=0.0, escala=1.0):
    """Fraile de perfil mirando a la derecha. paso: fase de caminata; brazo 0..1 (golpear); espada 0..1."""
    S = 2; w, h = 260, 470
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(x, y):
        return (x * S, y * S)
    bob = abs(math.sin(paso * math.pi)) * 4
    # pies
    for k, ph in enumerate([0, math.pi]):
        dx = math.sin(paso * math.pi + ph) * 14
        d.ellipse([P(110 + dx, 446 - bob), P(150 + dx, 462 - bob)], fill=(70, 50, 34))
    # hábito
    sway = math.sin(paso * math.pi) * 6
    cuerpo = [P(100, 170 - bob), P(160, 170 - bob), P(186 + sway, 452 - bob), P(78 + sway, 452 - bob)]
    d.polygon(cuerpo, fill=HABITO)
    d.polygon([P(140, 175 - bob), P(160, 170 - bob), P(186 + sway, 452 - bob), P(150 + sway, 452 - bob)], fill=HABITO2)
    # cordón
    d.line([P(96, 270 - bob), P(168, 270 - bob)], fill=(236, 222, 186), width=5 * S)
    d.line([P(110, 270 - bob), P(104, 340 - bob)], fill=(236, 222, 186), width=4 * S)
    # cabeza y capucha
    d.ellipse([P(104, 92 - bob), P(170, 170 - bob)], fill=HABITO2)
    d.ellipse([P(124, 108 - bob), P(170, 160 - bob)], fill=PIEL)
    d.ellipse([P(150, 124 - bob), P(157, 131 - bob)], fill=(40, 30, 24))
    d.arc([P(146, 136 - bob), P(164, 150 - bob)], 20, 140, fill=(120, 70, 50), width=2 * S)
    d.polygon([P(104, 120 - bob), P(132, 96 - bob), P(132, 168 - bob), P(104, 168 - bob)], fill=HABITO2)
    # espada (sale del hábito)
    if espada > 0:
        e = ease_out(espada)
        bx, by = 168, 300 - bob
        ang = -1.25 * e
        L = 170 * e
        ex, ey = bx + math.cos(ang) * L, by + math.sin(ang) * L
        d.line([P(bx, by), P(ex, ey)], fill=(214, 220, 232), width=9 * S)
        d.line([P(bx - 10 * math.sin(ang) * -1, by - 10), P(bx + 12, by + 10)], fill=(200, 160, 60), width=7 * S)
    # brazo (manga + mano)
    a = -brazo * 1.7
    sx, sy = 140, 200 - bob
    ex_, ey_ = sx + math.cos(1.25 + a) * 110, sy + math.sin(1.25 + a) * 110
    d.line([P(sx, sy), P(ex_, ey_)], fill=HABITO, width=30 * S)
    d.ellipse([P(ex_ - 13, ey_ - 13), P(ex_ + 13, ey_ + 13)], fill=PIEL)
    im = im.resize((int(w * escala), int(h * escala)), Image.LANCZOS)
    return im

def fraile_frente(t, escala=1.0):
    """Fraile de frente, cara amable, las dos manos sosteniendo un farol (para el adelanto)."""
    S = 2; w, h = 320, 540
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(x, y):
        return (x * S, y * S)
    d.ellipse([P(118, 512), P(152, 530)], fill=(70, 50, 34)); d.ellipse([P(168, 512), P(202, 530)], fill=(70, 50, 34))
    d.polygon([P(112, 180), P(208, 180), P(250, 518), P(70, 518)], fill=HABITO)
    d.polygon([P(160, 182), P(208, 180), P(250, 518), P(170, 518)], fill=HABITO2)
    d.ellipse([P(100, 52), P(220, 196)], fill=HABITO2)
    d.ellipse([P(122, 80), P(198, 166)], fill=PIEL)
    d.ellipse([P(141, 110), P(151, 122)], fill=(40, 30, 24)); d.ellipse([P(169, 110), P(179, 122)], fill=(40, 30, 24))
    d.arc([P(146, 126), P(174, 150)], 20, 160, fill=(130, 70, 50), width=3 * S)
    d.ellipse([P(128, 128), P(140, 138)], fill=(240, 170, 150)); d.ellipse([P(180, 128), P(192, 138)], fill=(240, 170, 150))
    d.line([P(96, 300), P(224, 300)], fill=(236, 222, 186), width=6 * S)
    d.line([P(132, 304), P(126, 392)], fill=(236, 222, 186), width=5 * S)
    d.polygon([P(112, 190), P(84, 214), P(140, 320), P(168, 302)], fill=HABITO)
    d.polygon([P(208, 190), P(236, 214), P(180, 320), P(152, 302)], fill=HABITO)
    d.ellipse([P(136, 296), P(162, 322)], fill=PIEL); d.ellipse([P(158, 296), P(184, 322)], fill=PIEL)
    fl = 0.85 + 0.15 * math.sin(t * 13) * math.sin(t * 7)
    d.line([P(160, 320), P(160, 336)], fill=(60, 50, 40), width=3 * S)
    d.rectangle([P(134, 332), P(186, 340)], fill=(70, 56, 40))
    d.rounded_rectangle([P(138, 338), P(182, 394)], 6 * S, fill=(255, int(200 * fl), 110), outline=(70, 56, 40), width=3 * S)
    return im.resize((int(w * escala), int(h * escala)), Image.LANCZOS)

# ================= escenas =================
def mezcla_capa(fr, capa, a):
    if a >= 0.999:
        fr.alpha_composite(capa)
    elif a > 0.003:
        c = capa.copy(); c.putalpha(c.getchannel('A').point(lambda v: int(v * a))); fr.alpha_composite(c)

# ---- placas (Lince vs Mónaco) ----
@functools.lru_cache(maxsize=2)
def placa_lince(lado):
    S = 2; im = Image.new('RGBA', (lado * S, lado * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, lado * S - 1, lado * S - 1], 26 * S, fill=(232, 226, 210))
    paso = lado / 7
    for k in range(1, 7):
        d.line([(k * paso * S, 10 * S), (k * paso * S, (lado - 10) * S)], fill=(200, 192, 172), width=5 * S)
        d.line([(10 * S, k * paso * S), ((lado - 10) * S, k * paso * S)], fill=(200, 192, 172), width=5 * S)
    rng = random.Random(4)
    for _ in range(9):
        i, j = rng.randint(0, 6), rng.randint(0, 6)
        d.rounded_rectangle([(i * paso + 8) * S, (j * paso + 8) * S, ((i + 1) * paso - 8) * S, ((j + 1) * paso - 8) * S], 6 * S, fill=(150, 196, 130))
    d.rounded_rectangle([0, 0, lado * S - 1, lado * S - 1], 26 * S, outline=(255, 255, 255), width=5 * S)
    return im.resize((lado, lado), Image.LANCZOS)

@functools.lru_cache(maxsize=2)
def placa_monaco(lado):
    S = 2; im = Image.new('RGBA', (lado * S, lado * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, lado * S - 1, lado * S - 1], 22 * S, fill=(232, 182, 76), outline=(255, 236, 180), width=5 * S)
    # mini bandera y palacio
    cx = lado / 2
    d.rectangle([(cx - 70) * S, (lado * 0.30) * S, (cx + 70) * S, (lado * 0.30 + 44) * S], fill=ROJO)
    d.rectangle([(cx - 70) * S, (lado * 0.30 + 44) * S, (cx + 70) * S, (lado * 0.30 + 88) * S], fill=BLANCO)
    d.rectangle([(cx - 70) * S, (lado * 0.30) * S, (cx + 70) * S, (lado * 0.30 + 88) * S], outline=(120, 80, 20), width=3 * S)
    return im.resize((lado, lado), Image.LANCZOS)

def sombra_de(im, r=14, a=150):
    s = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0))
    m = im.getchannel('A').point(lambda v: int(v * a / 255))
    s.paste((0, 0, 0, 255), (2 * r, 2 * r), m)
    return s.filter(ImageFilter.GaussianBlur(r))

@functools.lru_cache(maxsize=1)
def fondo_placas():
    im = deg_v(W, H, [(0, (24, 30, 56)), (0.5, (44, 52, 86)), (1, (14, 18, 34))])
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for k in range(0, W, 60):
        d.line([(k, 0), (k, H)], fill=(255, 255, 255, 14), width=2)
    for k in range(0, H, 60):
        d.line([(0, k), (W, k)], fill=(255, 255, 255, 14), width=2)
    im.alpha_composite(g)
    return im

def comparacion(fr, lt, t_caida=0.35, cx=W / 2, cy=905, escala=1.0, rotulos=True, t_rot=1.0, t_ok=2.0, salto=None):
    L = int(560 * escala); M = int(L * math.sqrt(2.08 / 3.0))
    pl = placa_lince(L); pm = placa_monaco(M)
    sh = sombra_de(pl); fr.alpha_composite(sh, (int(cx - sh.width / 2 + 10), int(cy - sh.height / 2 + 16)))
    fr.alpha_composite(pl, (int(cx - L / 2), int(cy - L / 2)))
    if salto is not None:
        u = prog(lt, salto, 0.75); v = math.sin(math.pi * u) if 0 < u < 1 else 0.0
        sc = 1.0 + 0.07 * v
        m2 = pm.resize((int(M * sc), int(M * sc)), Image.BILINEAR) if v > 0 else pm
        s2 = sombra_de(m2, 10 + int(14 * v), int(120 - 50 * v))
        fr.alpha_composite(s2, (int(cx - s2.width / 2 + 8 + 20 * v), int(cy - s2.height / 2 + 12 + 30 * v)))
        fr.alpha_composite(m2, (int(cx - m2.width / 2), int(cy - m2.height / 2 - 70 * v)))
    else:
        p = prog(lt, t_caida, 0.55)
        if p > 0:
            yoff = (1 - ease_out(p)) * -150
            sc = 1.18 - 0.18 * ease_back(p)
            m2 = pm.resize((max(1, int(M * sc)), max(1, int(M * sc))), Image.BILINEAR)
            al = min(1.0, p * 2.5)
            if al < 1:
                m2.putalpha(m2.getchannel('A').point(lambda v_: int(v_ * al)))
            s2 = sombra_de(m2, 10, int(120 * p))
            fr.alpha_composite(s2, (int(cx - s2.width / 2 + 8), int(cy - s2.height / 2 + 12)))
            fr.alpha_composite(m2, (int(cx - m2.width / 2), int(cy - m2.height / 2 + yoff)))
    if rotulos:
        d = ImageDraw.Draw(fr)
        q = 1.0 if t_rot < 0 else ease_out(prog(lt, t_rot, 0.35))
        if q > 0:
            fM = font('mont', int(46 * escala), 'ExtraBold')
            d.text((cx, cy + M / 2 - 52 * escala), 'MÓNACO ≈ 2 km²', font=fM, fill=(60, 36, 8, int(255 * q)), anchor='mm')
            d.text((cx, cy + L / 2 + 52 * escala), 'LINCE ≈ 3 km²', font=fM, fill=CREAM + (int(255 * q),), anchor='mm', stroke_width=4, stroke_fill=(8, 8, 14, int(255 * q)))

def titulo_portada(d):
    d.text((W / 2, 425), 'MÁS PEQUEÑO', font=font('anton', 150), fill=(255, 212, 0), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
    d.text((W / 2, 572), 'QUE LINCE', font=font('anton', 170), fill=(255, 212, 0), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))

def s_gancho(fr, lt, D):
    fr.alpha_composite(fondo_placas())
    comparacion(fr, lt, cy=938, escala=0.8, t_rot=-1, salto=0.45)
    d = ImageDraw.Draw(fr)
    q = eb(prog(lt, 1.55, 0.4))
    if q > 0:
        cx, cy, r = 760, 730, int(46 * q)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(46, 160, 90), outline=(255, 255, 255), width=5)
        if q > 0.6:
            d.line([(cx - 20, cy + 2), (cx - 5, cy + 18), (cx + 22, cy - 16)], fill=(255, 255, 255), width=9, joint='curve')
    if not LIMPIO[0]:
        titulo_portada(d)

def s_promesa(fr, lt, D):
    im = panorama('atardecer').copy(); vida_panorama(im, lt + 3)
    z = 1.0 + 0.06 * ease_in_out(lt / 3.8)
    fr.alpha_composite(camara(im, 560 + 60 * lt / 3.8, H / 2 + 40, z))
    capas(fr, lt, 'SERIE · LOS 30 PAÍSES MÁS PEQUEÑOS', 'MÓNACO', t0=0.05, size=170)
    tn = T('promesa', 'número')
    p = eb(prog(lt, tn - 0.1, 0.4))
    if p > 0:
        d = ImageDraw.Draw(fr)
        f1 = font('anton', int(150 * (0.6 + 0.4 * p))); f2 = font('anton', 70)
        w1 = tam('02', f1)[0]; x = W / 2 - (w1 + 10 + tam('/30', f2)[0]) / 2
        d.text((x, 690), '02', font=f1, fill=(255, 212, 0), anchor='lm', stroke_width=5, stroke_fill=(10, 8, 6))
        d.text((x + w1 + 10, 712), '/30', font=f2, fill=(230, 226, 220), anchor='lm', stroke_width=4, stroke_fill=(10, 8, 6))

def s_reserva(fr, lt, D):
    im = panorama('noche').copy(); vida_panorama(im, lt, noche=True, con_bandera=False)
    fr.alpha_composite(camara(im, 380, 860, 1.3 + 0.05 * lt / 3))
    esc = 0.8
    ff = fraile_frente(lt, esc)
    x = 430 - ff.width / 2 + math.sin(lt * 1.2) * 6
    y = 1240 - ff.height + math.sin(lt * 2.4) * 3
    brillo(fr, x + 160 * esc, y + 366 * esc, 70, (255, 190, 100), 0.32 + 0.08 * math.sin(lt * 11))
    fr.alpha_composite(ff, (int(x), int(y)))
    capas(fr, lt, 'TE LO CUENTO AL FINAL', ['EL FALSO', 'FRAILE'], t0=0.05, size=150, acento=(255, 212, 0))
    q = eb(prog(lt, 0.5, 0.5))
    if q > 0 and not LIMPIO[0]:
        d = ImageDraw.Draw(fr)
        s_ = 1 + 0.06 * math.sin(lt * 6)
        d.text((x + ff.width + 80, y + 70), '?', font=font('lora', max(10, int(220 * q * s_)), 'Bold'), fill=(255, 212, 0), anchor='mm', stroke_width=6, stroke_fill=(10, 8, 6))

CAJA_MED = (3.3, 41.3, 11.8, 46.3)
RECT_MED = (-260, 125, W + 260, H - 555)
MONACO = (7.4246, 43.7384); VATICANO = (12.4534, 41.9029)
@functools.lru_cache(maxsize=1)
def mapa_med():
    P = json.load(open(f'{AQ}/mapa_med.json'))
    w, h = W, H
    im = Image.new('RGBA', (w * SS, h * SS), (34, 74, 120, 255)); d = ImageDraw.Draw(im)
    rect = (-260 * SS, RECT_MED[1] * SS, (w + 260) * SS, RECT_MED[3] * SS)
    for p in P:
        col = {'France': (226, 206, 162), 'Italy': (192, 208, 160), 'Monaco': (230, 40, 50)}.get(p['name'], (170, 160, 136))
        for ring in p['rings']:
            pts = [proyecta(lo, la, CAJA_MED, rect) for lo, la in ring]
            if len(pts) > 2:
                d.polygon(pts, fill=col, outline=(120, 104, 80))
    im = im.resize((w, h), Image.LANCZOS)
    dd = ImageDraw.Draw(im)
    def lab(lo, la, tx, sz=40):
        x, y = proyecta(lo, la, CAJA_MED, RECT_MED)
        dd.text((x, y), tx, font=font('mont', sz, 'ExtraBold'), fill=(255, 250, 236), anchor='mm', stroke_width=5, stroke_fill=(60, 44, 26))
    lab(6.5, 43.95, 'FRANCIA', 40); lab(7.98, 44.06, 'ITALIA', 40)
    return im

def pin(d, x, y, s, color=(226, 50, 50)):
    d.ellipse([x - s, y - 2.6 * s, x + s, y - 0.6 * s], fill=color, outline=(255, 255, 255), width=3)
    d.polygon([(x - 0.86 * s, y - 1.3 * s), (x + 0.86 * s, y - 1.3 * s), (x, y)], fill=color)
    d.ellipse([x - 0.4 * s, y - 2.0 * s, x + 0.4 * s, y - 1.2 * s], fill=(255, 255, 255))

def s_tamano(fr, lt, D):
    tl = T('tamano', 'lince')
    base = mapa_med()
    mx, my = proyecta(MONACO[0], MONACO[1], CAJA_MED, RECT_MED)
    z = 1.0 + 0.18 * ease_in_out(prog(lt, 0.2, D - 0.2))
    sx, sy = mx, my
    x0, y0 = mx - sx / z, my - sy / z
    fr.alpha_composite(base.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + W / z, y0 + H / z)))
    px, py = sx, sy
    d = ImageDraw.Draw(fr)
    r = 20 + 24 * ((lt * 1.2) % 1.0)
    d.ellipse([px - r, py - r, px + r, py + r], outline=(255, 230, 120, int(220 * (1 - (lt * 1.2) % 1.0))), width=5)
    p = prog(lt, 0.25, 0.35)
    if p > 0:
        pin(d, px, py - (1 - ease_out(p)) * 60, 22)
        d.text((px + 30, py + 36), 'MÓNACO', font=font('mont', 44, 'ExtraBold'), fill=(255, 255, 255), anchor='lm', stroke_width=5, stroke_fill=(20, 20, 30))
    q = ease_out(prog(lt, tl - 0.25, 0.4))
    if q > 0:
        card = Image.new('RGBA', (900, 300), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([0, 0, 899, 299], 30, fill=(14, 18, 34, 255), outline=GOLD, width=3)
        fM = font('mont', 40, 'ExtraBold'); fN = font('anton', 54)
        maxb = 520
        for k, (nom, val, col, t0) in enumerate([('MÓNACO', 2.08, (232, 182, 76), tl - 0.1), ('LINCE', 3.0, (200, 212, 226), tl + 0.15)]):
            yb = 72 + k * 112
            cd.text((36, yb), nom, font=fM, fill=CREAM, anchor='lm')
            g = ease_out(prog(lt, t0, 0.6))
            ancho = max(8, maxb * val / 3.0 * g)
            cd.rounded_rectangle([250, yb - 30, 250 + ancho, yb + 30], 14, fill=col)
            txt = '≈ 2 km²' if k == 0 else '≈ 3 km²'
            if g >= 0.98:
                cd.text((250 + ancho - 16, yb), txt, font=fN, fill=(30, 20, 8), anchor='rm')
            else:
                cd.text((250 + ancho + 18, yb), txt, font=fN, fill=CREAM, anchor='lm')
        cd.text((420, 262), 'Fuentes: Monaco en chiffres 2025 · El Comercio', font=font('pop_m', 24), fill=(190, 186, 176), anchor='mm')
        if q < 1:
            card.putalpha(card.getchannel('A').point(lambda v: int(v * q)))
        fr.alpha_composite(card, (int(W / 2 - 450), int(860 - (1 - q) * 40)))
    capas(fr, lt, 'SUPERFICIE · 208 HECTÁREAS', '≈ 2 km²', t0=0.05, size=170, oscuro=True)
    if q <= 0:
        fuente(fr, 'Gobierno de Mónaco, Monaco en chiffres 2025: 208 hectáreas', lt, 0.6)

def s_gente(fr, lt, D):
    im = panorama('atardecer').copy(); vida_panorama(im, lt + 8)
    d = ImageDraw.Draw(im)
    edif, vent = ciudad_datos()
    n = int(len(vent) * ease_out(prog(lt, 0.2, D - 0.2)))
    for (vx, vy, fila) in vent[:n]:
        d.rectangle([vx, vy, vx + 7, vy + 10], fill=(255, 214, 130))
    z = 1.75 + 0.1 * lt / 4.5
    fr.alpha_composite(camara(im, 900 - 30 * lt / 4.5, 1000, z))
    v = int(round(38857 * ease_out(prog(lt, 0.15, max(0.5, T('gente', 'personas') - 0.2)))))
    txt = f'{v:,}'.replace(',', ' ')
    capas(fr, lt, 'HABITANTES · CENSO 2025', txt, t0=0.0, size=170, col_tit=(255, 212, 0), oscuro=True)
    fuente(fr, 'IMSEE (Gobierno de Mónaco): 38 857 residentes al 31-12-2025', lt, 0.5)

def s_mar(fr, lt, D):
    im = panorama('dia').copy(); vida_panorama(im, lt + 2)
    d = ImageDraw.Draw(im)
    th = T('mar', '6')
    p = ease_out(prog(lt, th - 1.3, 1.4))
    # plataforma ganada al mar (delante de la ciudad)
    x0, x1 = 690, 1110; ytop = HORIZ + 30 - 36 * p; yb = HORIZ + 84
    if p > 0:
        d.polygon([(x0, yb), (x1, yb), (x1 - 20, ytop), (x0 + 30, ytop)], fill=(196, 182, 150))
        d.rectangle([x0 + 20, ytop + 18, x1 - 10, yb], fill=(156, 140, 112))
        for k in range(x0 + 30, x1 - 20, 26):
            d.line([(k, ytop + 18), (k, yb)], fill=(130, 116, 92), width=2)
        q = ease_out(prog(lt, th - 0.2, 0.8))
        if q > 0:
            rng = random.Random(2)
            for k in range(9):
                bx = x0 + 50 + k * 34; bh = (26 + rng.randint(0, 30)) * q
                d.rectangle([bx, ytop - bh, bx + 24, ytop], fill=PALETA[k % len(PALETA)])
            for k in range(6):
                tx = x0 + 60 + k * 52
                d.ellipse([tx - 12 * q, ytop - 30 * q, tx + 12 * q, ytop - 6 * q], fill=(90, 140, 80))
    # grúa
    gx = 1000; gy = HORIZ - 160
    d.line([(gx, HORIZ + 20), (gx, gy)], fill=(230, 170, 40), width=6)
    ang = math.sin(lt * 0.6) * 0.25
    d.line([(gx - 40 * math.cos(ang), gy), (gx + 150 * math.cos(ang), gy - 150 * math.sin(ang) * 0.2)], fill=(230, 170, 40), width=6)
    z = 1.5 + 0.08 * lt / 5.5
    fr.alpha_composite(camara(im, 880, 1150, z))
    tb = T('mar', 'barrio')
    if lt < tb - 0.1:
        capas(fr, lt, 'MARETERRA · INAUGURADO EN DIC. 2024', 'Terreno al mar', t0=0.05, size=140, col_tit=CREAM, oscuro=True)
    else:
        capas(fr, lt, 'MARETERRA · INAUGURADO EN DIC. 2024', '+6 hectáreas', t0=tb - 0.1, size=140, col_tit=(255, 212, 0), oscuro=True)
    fuente(fr, 'AFP (4-12-2024): barrio Mareterra, 6 hectáreas ganadas al mar', lt, 0.6)

@functools.lru_cache(maxsize=1)
def catedral():
    S = 2; w, h = 760, 700
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(x, y):
        return (x * S, y * S)
    piedra = (244, 238, 226); sombra = (214, 206, 190)
    d.rectangle([P(120, 220), P(640, 700)], fill=piedra)
    d.polygon([P(100, 228), P(660, 228), P(380, 90)], fill=piedra)
    d.line([P(100, 228), P(380, 90), P(660, 228)], fill=sombra, width=6 * S)
    for k in range(3):
        r = 120 - k * 26
        d.pieslice([P(380 - r, 380 - r), P(380 + r, 380 + r)], 180, 360, fill=_mix(sombra, (150, 130, 110), k * 0.3))
    d.rectangle([P(286, 380), P(474, 700)], fill=(176, 150, 122))
    d.pieslice([P(306, 410), P(454, 560)], 180, 360, fill=(120, 86, 60))
    d.rectangle([P(306, 485), P(454, 700)], fill=(120, 86, 60))
    d.ellipse([P(340, 178), P(420, 258)], fill=sombra, outline=(190, 180, 160), width=4 * S)
    for a in range(0, 360, 45):
        d.line([P(380, 218), P(380 + 36 * math.cos(math.radians(a)), 218 + 36 * math.sin(math.radians(a)))], fill=(170, 160, 140), width=3 * S)
    for x in (140, 560):
        d.rectangle([P(x, 280), P(x + 60, 700)], fill=sombra)
        for y in range(300, 680, 90):
            d.pieslice([P(x + 12, y), P(x + 48, y + 36)], 180, 360, fill=(150, 130, 110))
            d.rectangle([P(x + 12, y + 18), P(x + 48, y + 60)], fill=(150, 130, 110))
    d.line([P(380, 20), P(380, 92)], fill=(214, 172, 70), width=8 * S)
    d.line([P(350, 46), P(410, 46)], fill=(214, 172, 70), width=8 * S)
    return im.resize((w, h), Image.LANCZOS)

def s_fe(fr, lt, D):
    im = deg_v(W, H, [(0, (70, 130, 190)), (0.55, (168, 206, 230)), (0.62, (226, 220, 200)), (1, (190, 170, 140))])
    d = ImageDraw.Draw(im)
    # rayos de luz
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(12):
        a = math.radians(-90 + (k - 5.5) * 13 + math.sin(lt * 0.5) * 3)
        ld.polygon([(540, 600), (540 + math.cos(a - 0.04) * 1400, 600 + math.sin(a - 0.04) * 1400), (540 + math.cos(a + 0.04) * 1400, 600 + math.sin(a + 0.04) * 1400)], fill=(255, 250, 220, 40))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    c = catedral()
    sc = 0.86 * (1.0 + 0.05 * lt / 5)
    c2 = c.resize((int(c.width * sc), int(c.height * sc)), Image.BILINEAR)
    im.alpha_composite(c2, (int(W / 2 - c2.width / 2), int(1272 - c2.height)))
    d.rectangle([0, 1250, W, H], fill=(196, 176, 146))
    fr.alpha_composite(im)
    tq = T('fe', 'religión')
    capas(fr, lt, 'CONSTITUCIÓN DE MÓNACO', ['Artículo 9', 'CATÓLICA'], t0=0.05, size=130, acento=(255, 212, 0))
    q = ease_out(prog(lt, tq - 0.3, 0.45))
    if q > 0:
        card = Image.new('RGBA', (880, 210), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([0, 0, 879, 209], 24, fill=(250, 242, 222, 245), outline=(180, 140, 70), width=4)
        f = font('lora', 40, 'SemiBold')
        cd.text((440, 70), '«La religión católica, apostólica y', font=f, fill=(60, 40, 20), anchor='mm')
        cd.text((440, 130), 'romana es la religión del Estado»', font=f, fill=(60, 40, 20), anchor='mm')
        cd.text((440, 182), 'Constitución de Mónaco, art. 9', font=font('pop_m', 26), fill=(130, 100, 60), anchor='mm')
        card.putalpha(card.getchannel('A').point(lambda v: int(v * q)))
        fr.alpha_composite(card, (int(W / 2 - 440), int(1010 - (1 - q) * 30)))

CAJA_PE = (-82.6, -18.9, -68.2, 0.6)
LIMA = (-77.0428, -12.0464)
@functools.lru_cache(maxsize=1)
def mapa_pe():
    P = json.load(open(f'{AQ}/mapa_peru.json'))
    w, h = 460, 700
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for p in P:
        if p['name'] != 'Peru':
            continue
        for ring in p['rings']:
            pts = [proyecta(lo, la, CAJA_PE, (0, 0, w * SS, h * SS)) for lo, la in ring]
            d.polygon(pts, fill=(214, 60, 60), outline=(255, 255, 255))
    return im.resize((w, h), Image.LANCZOS)

def s_lima(fr, lt, D):
    fr.alpha_composite(fondo_placas())
    mp = mapa_pe(); d = ImageDraw.Draw(fr)
    sc = 0.62
    mp2 = mp.resize((int(mp.width * sc), int(mp.height * sc)), Image.LANCZOS)
    k = ease_in_out(prog(lt, 0.0, 0.9))
    mx0, my0 = int(80 - 20 * k), 696
    fr.alpha_composite(mp2, (mx0, my0))
    lx, ly = proyecta(LIMA[0], LIMA[1], CAJA_PE, (0, 0, 460, 700)); lx = lx * sc + mx0; ly = ly * sc + my0
    r = 16 + 26 * ((lt * 1.3) % 1.0)
    d.ellipse([lx - r, ly - r, lx + r, ly + r], outline=(255, 212, 0, int(230 * (1 - (lt * 1.3) % 1.0))), width=4)
    pin(d, lx, ly, 14, (255, 212, 0))
    d.text((lx + 20, ly + 6), 'Lima', font=font('mont', 32, 'ExtraBold'), fill=(255, 255, 255), anchor='lm', stroke_width=4, stroke_fill=(10, 10, 20))
    n_tot = 1268; cols = 36; cs = 10; gx, gy = 480, 770
    tfin = max(0.6, T('lima', 'mónacos') - 0.3)
    fill = int(n_tot * ease_in_out(prog(lt, 0.5, tfin)))
    d.rectangle([gx - 6, gy - 6, gx + cols * cs + 6, gy + cols * cs + 6], outline=CREAM, width=3)
    for i in range(cols * cols):
        r_, c_ = divmod(i, cols)
        x, y = gx + c_ * cs, gy + r_ * cs
        if i < fill:
            d.rectangle([x + 1, y + 1, x + cs - 2, y + cs - 2], fill=(232, 182, 76) if i < fill - 30 else (255, 236, 170))
        else:
            d.rectangle([x + 3, y + 3, x + cs - 4, y + cs - 4], fill=(70, 74, 100))
    d.text((gx + cols * cs / 2, gy - 66), 'Provincia de Lima: más de 2 600 km²', font=font('pop_b', 28), fill=CREAM, anchor='mm')
    d.text((gx + cols * cs / 2, gy - 30), 'cada cuadrito = 1 Mónaco (208 ha)', font=font('pop_m', 26), fill=(214, 210, 200), anchor='mm')
    v = int(1200 * ease_out(prog(lt, 0.5, tfin)))
    txt = 'Más de 1 200' if v >= 1200 else f'{v:,}'.replace(',', ' ')
    capas(fr, lt, 'MÓNACOS DENTRO DE LA PROVINCIA DE LIMA', txt, t0=0.05, size=150, col_tit=(255, 212, 0))

@functools.lru_cache(maxsize=1)
def fondo_puerta():
    im = deg_v(W, H, [(0, (8, 10, 28)), (0.5, (20, 26, 58)), (1, (10, 10, 20))])
    rng = random.Random(5); d = ImageDraw.Draw(im)
    for _ in range(90):
        x, y = rng.randint(0, W), rng.randint(0, 640)
        d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(220, 220, 255, rng.randint(100, 220)))
    big = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
    def P(x, y):
        return (x * SS, y * SS)
    piedra = (70, 62, 70)
    bd.rectangle([P(0, 700), P(W, 1250)], fill=piedra)
    for x in range(0, W, 60):
        bd.rectangle([P(x, 664), P(x + 36, 700)], fill=piedra)
    for y in range(720, 1250, 44):
        off = 0 if (y // 44) % 2 else 40
        for x in range(-off, W, 80):
            bd.rectangle([P(x + 2, y + 2), P(x + 78, y + 42)], outline=(56, 48, 56), width=2 * SS)
    # torre con mástil
    bd.rectangle([P(840, 690), P(1000, 1250)], fill=(78, 70, 78))
    for x in range(840, 1000, 40):
        bd.rectangle([P(x, 660), P(x + 26, 690)], fill=(78, 70, 78))
    # puerta
    bd.pieslice([P(330, 840), P(610, 1120)], 180, 360, fill=(40, 30, 26))
    bd.rectangle([P(330, 980), P(610, 1250)], fill=(40, 30, 26))
    bd.rectangle([P(0, 1250), P(W, H)], fill=(36, 32, 36))
    im.alpha_composite(big.resize((W, H), Image.LANCZOS))
    return im

def antorcha(fr, x, y, t):
    d = ImageDraw.Draw(fr)
    d.rectangle([x - 6, y, x + 6, y + 60], fill=(90, 60, 40))
    fl = 1 + 0.15 * math.sin(t * 17) * math.sin(t * 5 + x)
    brillo(fr, x, y - 10, 90, (255, 150, 60), 0.35)
    d.polygon([(x - 16 * fl, y), (x + 16 * fl, y), (x + 4, y - 50 * fl), (x - 6, y - 34 * fl)], fill=(255, 170, 60))
    d.polygon([(x - 8, y), (x + 8, y), (x, y - 26 * fl)], fill=(255, 236, 160))

def s_fraile(fr, lt, D):
    fr.alpha_composite(fondo_puerta())
    d = ImageDraw.Draw(fr)
    t_ent = T('fraile', 'entró'); t_tom = T('fraile', 'tomó'); t_ano = T('fraile', '1297'); t_fr = T('fraile', 'francisco')
    # puerta que se abre (luz cálida)
    ab = ease_in_out(prog(lt, t_ent - 0.2, 0.9))
    if ab > 0:
        luz = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(luz)
        ld.pieslice([330, 840, 610, 1120], 180, 360, fill=(255, 200, 120, int(230 * ab)))
        ld.rectangle([330, 980, 610, 1250], fill=(255, 200, 120, int(230 * ab)))
        ld.polygon([(330, 1250), (610, 1250), (760, 1600), (180, 1600)], fill=(255, 190, 110, int(90 * ab)))
        fr.alpha_composite(luz.filter(ImageFilter.GaussianBlur(3)))
        hoja = int(140 * (1 - ab))
        d.rectangle([330, 980, 330 + hoja, 1250], fill=(92, 60, 40))
        d.rectangle([610 - hoja, 980, 610, 1250], fill=(92, 60, 40))
    else:
        d.rectangle([332, 980, 468, 1250], fill=(92, 60, 40)); d.rectangle([472, 980, 608, 1250], fill=(92, 60, 40))
        d.pieslice([330, 840, 610, 1120], 180, 360, fill=(92, 60, 40))
        for x in (360, 430, 500, 570):
            d.line([(x, 900), (x, 1250)], fill=(70, 46, 30), width=4)
    antorcha(fr, 270, 930, lt); antorcha(fr, 670, 930, lt + 1)
    # al tomar la fortaleza: destello cálido desde la puerta (sin bandera: la bicolor actual es de 1881)
    q = math.sin(math.pi * prog(lt, t_tom, 1.0))
    if q > 0:
        brillo(fr, 470, 1040, 210, (255, 200, 120), 0.35 * q)
    # el fraile camina hasta la puerta, golpea y entra
    camina = prog(lt, 0.0, max(0.5, t_ent - 1.0))
    x = -40 + 300 * ease_out(camina)
    brazo = 0.0
    tg = t_ent - 0.95
    if tg < lt < t_ent - 0.1:
        brazo = abs(math.sin((lt - tg) * 9))
    entra = prog(lt, t_ent + 0.1, 0.7)
    x += 80 * ease_in_out(entra)
    sale = prog(lt, t_tom + 0.9, 0.6)
    x += 60 * ease_in_out(sale)
    esp = prog(lt, t_tom - 0.15, 0.5)
    fi = fraile_lado(lt, paso=lt * 1.6 if (camina < 1 or 0 < entra < 1) else 0, brazo=brazo, espada=esp, escala=1.0)
    if sale > 0:
        fi.putalpha(fi.getchannel('A').point(lambda v: int(v * (1 - sale))))
    fr.alpha_composite(fi, (int(x), 1250 - fi.height + 10))
    if esp > 0.6:
        g = math.sin(prog(lt, t_tom + 0.3, 0.5) * math.pi)
        if g > 0:
            brillo(fr, x + 230, 1250 - 470 + 140, 50, (255, 255, 255), 0.8 * g)
    capas(fr, lt, 'LA NOCHE DEL FALSO FRAILE', '1297', t0=t_ano - 0.15, size=190, col_tit=(255, 212, 0))
    k = ease_out(prog(lt, t_fr - 0.1, 0.35))
    if k > 0:
        d.text((W / 2, 790), 'FRANCISCO GRIMALDI', font=font('mont', 52, 'ExtraBold'), fill=CREAM + (int(255 * k),), anchor='mm', stroke_width=4, stroke_fill=(8, 8, 14, int(255 * k)))
    fuente(fr, 'Fuente: gouv.mc', lt, t_ent, y=1190, x=800)

@functools.lru_cache(maxsize=1)
def escudo_img():
    S = 2; w, h = 520, 620
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(x, y):
        return (x * S, y * S)
    forma = [P(40, 120), P(480, 120), P(480, 360), P(260, 600), P(40, 360)]
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(forma, fill=255)
    lz = Image.new('RGBA', im.size, BLANCO + (255,)); ld = ImageDraw.Draw(lz)
    cw, ch = 88, 132
    for i in range(-1, 8):
        for j in range(-1, 7):
            cx = 40 + i * cw; cy = 120 + j * ch
            ld.polygon([P(cx, cy - ch / 2), P(cx + cw / 2, cy), P(cx, cy + ch / 2), P(cx - cw / 2, cy)], fill=ROJO)
    im.paste(lz, (0, 0), m)
    d.line(forma + [forma[0]], fill=(214, 172, 70), width=10 * S)
    # corona
    d.rectangle([P(150, 84), P(370, 116)], fill=(226, 182, 72))
    for k, x in enumerate([160, 210, 260, 310, 360]):
        d.polygon([P(x - 18, 86), P(x + 18, 86), P(x, 30 if k % 2 == 0 else 48)], fill=(226, 182, 72))
        d.ellipse([P(x - 8, 22 if k % 2 == 0 else 40), P(x + 8, 38 if k % 2 == 0 else 56)], fill=(250, 230, 160))
    d.ellipse([P(250, 94), P(270, 110)], fill=ROJO)
    return im.resize((w, h), Image.LANCZOS)

@functools.lru_cache(maxsize=1)
def fondo_escudo():
    im = deg_v(W, H, [(0, (40, 8, 14)), (0.5, (110, 20, 30)), (1, (30, 6, 10))])
    d = ImageDraw.Draw(im)
    for x in range(0, W, 90):
        d.line([(x, 0), (x + 40, H)], fill=(0, 0, 0, 40), width=30)
    return im

def s_escudo(fr, lt, D):
    fr.alpha_composite(fondo_escudo())
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(16):
        a = math.radians(k * 22.5 + lt * 8)
        ld.polygon([(540, 930), (540 + math.cos(a - 0.05) * 1200, 930 + math.sin(a - 0.05) * 1200), (540 + math.cos(a + 0.05) * 1200, 930 + math.sin(a + 0.05) * 1200)], fill=(255, 220, 150, 26))
    fr.alpha_composite(lay)
    e = escudo_img(); p = eb(prog(lt, 0.0, 0.5))
    sc = (0.68 + 0.17 * p) * (1 + 0.03 * lt / 7)
    e2 = e.resize((int(e.width * sc), int(e.height * sc)), Image.BILINEAR)
    fr.alpha_composite(e2, (int(540 - e2.width / 2), int(905 - e2.height / 2)))
    tf = T('escudo', 'frailes'); te = T('escudo', 'espada')
    for lado in (-1, 1):
        q = ease_out(prog(lt, tf - 0.2 + (0.15 if lado > 0 else 0), 0.5))
        if q > 0:
            fi = fraile_lado(lt, paso=0, brazo=0, espada=ease_out(prog(lt, te - 0.1, 0.5)), escala=0.82)
            if lado < 0:
                pass
            else:
                fi = fi.transpose(Image.FLIP_LEFT_RIGHT)
            x = 540 + lado * (318 + (1 - q) * 300) - fi.width / 2
            fi.putalpha(fi.getchannel('A').point(lambda v: int(v * q)))
            fr.alpha_composite(fi, (int(x), int(1176 - fi.height)))
    d = ImageDraw.Draw(fr)
    # lema en cinta
    k = ease_out(prog(lt, 0.6, 0.4))
    if k > 0:
        d.rounded_rectangle([330, 1150, 750, 1200], 25, fill=(250, 242, 222, int(240 * k)), outline=(214, 172, 70, int(255 * k)), width=3)
        d.text((540, 1176), 'DEO JUVANTE', font=font('lora', 32, 'Bold'), fill=(120, 20, 30, int(255 * k)), anchor='mm')
    t7 = T('escudo', '700'); tg = T('escudo', 'grimaldi')
    if lt < t7 - 0.2:
        capas(fr, lt, 'EL ESCUDO DE MÓNACO', 'Frailes con espada', t0=0.05, size=110)
    else:
        capas(fr, lt, 'DINASTÍA GRIMALDI', 'Más de 700 años', t0=t7 - 0.2, size=118, col_tit=(255, 212, 0))

def s_pregunta(fr, lt, D):
    im = panorama('dia').copy(); vida_panorama(im, lt + 5)
    fr.alpha_composite(camara(im, 520 + 40 * lt / 3, H / 2 + 60, 1.06 + 0.04 * lt / 3))
    capas(fr, lt, 'TU TURNO', ['¿Vivirías', 'aquí?'], t0=0.05, size=150, acento=(255, 212, 0))
    tl = T('pregunta', 'lince')
    chip(fr, W / 2, 800, 'MÓNACO ≈ 2 km²  ·  LINCE ≈ 3 km²', lt, tl - 0.3, fondo=(22, 30, 60), size=34, col=CREAM)

@functools.lru_cache(maxsize=1)
def mapa_mundo():
    P = json.load(open(f'{AQ}/mapa_mundo.json'))
    caja = (-95, -30, 25, 58)
    im = Image.new('RGBA', (W * SS, H * SS), (18, 40, 74, 255)); d = ImageDraw.Draw(im)
    for p in P:
        for ring in p['rings']:
            pts = [proyecta(lo, la, caja, (-80 * SS, 420 * SS, (W + 80) * SS, 1500 * SS)) for lo, la in ring]
            if len(pts) > 2:
                d.polygon(pts, fill=(200, 184, 150) if p['name'] != 'Peru' else (214, 70, 70), outline=(120, 110, 90))
    return im.resize((W, H), Image.LANCZOS), caja

def s_envia(fr, lt, D):
    base, caja = mapa_mundo(); fr.alpha_composite(base)
    rect = (-80, 420, W + 80, 1500)
    ax, ay = proyecta(MONACO[0], MONACO[1], caja, rect); bx, by = proyecta(LIMA[0], LIMA[1], caja, rect)
    d = ImageDraw.Draw(fr)
    p = ease_in_out(prog(lt, 0.1, 1.7))
    pts = []
    for k in range(41):
        u = k / 40 * p
        x = ax + (bx - ax) * u; y = ay + (by - ay) * u - math.sin(u * math.pi) * 260
        pts.append((x, y))
    for k in range(0, len(pts) - 1, 2):
        d.line([pts[k], pts[k + 1]], fill=(255, 230, 160), width=5)
    pin(d, ax, ay, 14, (255, 212, 0)); pin(d, bx, by, 16, (255, 255, 255))
    d.text((bx + 26, by - 30), 'Lince', font=font('mont', 40, 'ExtraBold'), fill=(255, 255, 255), anchor='lm', stroke_width=4, stroke_fill=(10, 10, 20))
    if len(pts) > 1:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        ang = math.atan2(y2 - y1, x2 - x1)
        s = 34
        P_ = [(1.0, 0), (-0.8, -0.55), (-0.45, 0), (-0.8, 0.55)]
        ca, sa = math.cos(ang), math.sin(ang)
        d.polygon([(x2 + s * (px * ca - py * sa), y2 + s * (px * sa + py * ca)) for px, py in P_], fill=(255, 255, 255))
    capas(fr, lt, 'A TU AMIGO DE LINCE', 'Envíaselo', t0=0.05, size=160, col_tit=(255, 212, 0), oscuro=True)

def check(d, x, y, s, color):
    d.line([(x - s * 0.5, y), (x - s * 0.12, y + s * 0.4), (x + s * 0.55, y - s * 0.45)], fill=color, width=max(3, int(s * 0.18)), joint='curve')

def s_siguenos(fr, lt, D):
    im = panorama('atardecer').copy(); vida_panorama(im, lt + 12)
    bg = camara(im, 620, 1000, 1.15).filter(ImageFilter.GaussianBlur(10))
    fr.alpha_composite(bg)
    fr.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 18, 110)))
    d = ImageDraw.Draw(fr)
    x0, y0, sw = 75, 860, 31
    for k in range(30):
        x = x0 + k * sw
        if k < 2:
            col = GOLD
        elif k == 2:
            col = _mix((70, 66, 76), (240, 232, 214), 0.5 + 0.5 * math.sin(lt * 8))
        else:
            col = (70, 66, 76)
        d.rounded_rectangle([x, y0, x + sw - 6, y0 + 70], 7, fill=col)
    for k, nom in enumerate(['01 · Vaticano', '02 · Mónaco']):
        check(d, x0 + 30, y0 + 130 + k * 70, 26, GOLD)
        d.text((x0 + 64, y0 + 130 + k * 70), nom, font=font('mont', 40, 'ExtraBold'), fill=CREAM, anchor='lm')
    tn = T('siguenos', 'número')
    q = ease_out(prog(lt, tn - 0.25, 0.35))
    if q > 0:
        d.text((x0 + 64, y0 + 270), '03 · ¿Cuál será?', font=font('mont', 40, 'ExtraBold'), fill=(255, 212, 0, int(255 * q)), anchor='lm')
    pul = 1 + 0.04 * max(0, math.sin(lt * 5.2))
    capas(fr, lt, 'SE VIENE EL N.° 3', 'Síguenos', t0=0.05, size=int(160 * pul), col_tit=CREAM)

ESC = {'gancho': s_gancho, 'promesa': s_promesa, 'reserva': s_reserva, 'tamano': s_tamano, 'gente': s_gente, 'mar': s_mar,
       'fe': s_fe, 'lima': s_lima, 'fraile': s_fraile, 'escudo': s_escudo, 'pregunta': s_pregunta, 'envia': s_envia,
       'siguenos': s_siguenos}

# ================= placa final =================
@functools.lru_cache(maxsize=1)
def placa_base():
    im = Image.new('RGBA', (W, H), BROWN + (255,))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse([W / 2 - 420, 420, W / 2 + 420, 1240], fill=(120, 78, 34, 70))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    d = ImageDraw.Draw(im)
    d.text((W / 2, 400), '¿Quieres más historias así?', font=font('mont', 54, 'ExtraBold'), fill=CREAM, anchor='mm')
    s_ = simbolo(240)
    im.alpha_composite(s_, (int(W / 2 - s_.width / 2), 500))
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
def portada():
    fr = fondo_placas().copy()
    comparacion(fr, 10, 0, cx=W / 2, cy=938, escala=0.8)
    d = ImageDraw.Draw(fr)
    titulo_portada(d)
    d.text((W / 2, 1290), 'MÓNACO, UN PAÍS ENTERO', font=font('mont', 52, 'ExtraBold'), fill=CREAM, anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    d.rounded_rectangle([W / 2 - 170, 1344, W / 2 + 170, 1410], 33, fill=(200, 40, 48))
    d.text((W / 2, 1378), 'SERIE · 02/30', font=font('mont', 38, 'ExtraBold'), fill=(255, 255, 255), anchor='mm')
    fr.alpha_composite(sello(), (48, 240))
    return fr

@functools.lru_cache(maxsize=1)
def sello():
    pm = pildora_marca(); k = 430 / pm.width
    return pm.resize((430, int(pm.height * k)), Image.LANCZOS)

@functools.lru_cache(maxsize=1)
def chip_serie():
    f = font('mont', 28, 'ExtraBold'); tx = 'SERIE · 02/30'; tw = tam(tx, f)[0]
    im = Image.new('RGBA', (tw + 44, 58), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, tw + 43, 57], 29, fill=(22, 18, 16, 205), outline=GOLD, width=2)
    d.text(((tw + 44) / 2, 30), tx, font=f, fill=CREAM, anchor='mm')
    return im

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
    tg = INI['lima'] + 1.6; tf = INI['fraile'] - LEAD - 0.02
    if tg <= t <= tf:
        a = min(ease_out(prog(t, tg, 0.3)), 1 - prog(t, tf - 0.3, 0.3))
        lay = Image.new('RGBA', (W, 140), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        tx = 'Guárdalo: ya van 2 de 30 países'
        f = font('mont', 36, 'ExtraBold'); tw = tam(tx, f)[0]
        x0 = 510 - (tw + 110) / 2
        ld.rounded_rectangle([x0, 30, x0 + tw + 110, 112], 41, fill=(52, 40, 22, 238), outline=GOLD, width=3)
        s_ = 30; mx, my = x0 + 32, 48
        ld.polygon([(mx, my), (mx + s_, my), (mx + s_, my + 1.3 * s_), (mx + s_ / 2, my + 0.95 * s_), (mx, my + 1.3 * s_)], fill=GOLD)
        ld.text((x0 + 82, 72), tx, font=f, fill=CREAM, anchor='lm')
        lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
        fr.alpha_composite(lay, (0, 1118))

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
    dibuja_escena(fr, act, t)
    # fundido corto desde la escena anterior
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
        banda_inferior(fr)
        guardalo(fr, t)
        fr.alpha_composite(sello(), (48, 240))
        cs = chip_serie(); fr.alpha_composite(cs, (W - cs.width - 48, 250))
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

def toc(vol=0.2):
    t = np.arange(int(0.09 * SR)) / SR
    rng = np.random.default_rng(3)
    s = np.sin(2 * np.pi * 180 * t) * np.exp(-60 * t) + 0.3 * rng.standard_normal(len(t)) * np.exp(-90 * t)
    return (vol * s).astype(np.float32)

def musica(n):
    """Colchón cálido en Sol mayor (I–V–vi–IV) con punteo suave tipo guitarra/mandolina, 92 bpm."""
    t_ = np.arange(n) / SR; out = np.zeros(n, dtype=np.float32)
    acordes = [[55, 59, 62, 67], [50, 54, 57, 62], [52, 55, 59, 64], [48, 52, 55, 60]]
    lc = 60 / 92 * 4
    for k in range(int(n / SR / lc) + 2):
        s0 = int(k * lc * SR); s1 = min(n, int((k + 1) * lc * SR + 1.2 * SR))
        if s0 >= n:
            break
        tt = np.arange(s1 - s0) / SR
        env = np.minimum(1, tt / 0.9) * np.clip((lc + 1.2 - tt) / 1.2, 0, 1)
        for midi in acordes[k % 4]:
            f = 440 * 2 ** ((midi - 69) / 12)
            out[s0:s1] += (0.045 * env * (np.sin(2 * np.pi * f * tt) + 0.22 * np.sin(2 * np.pi * 2.003 * f * tt))).astype(np.float32)
        notas = [acordes[k % 4][0] + 12, acordes[k % 4][2] + 12, acordes[k % 4][3] + 12, acordes[k % 4][1] + 12,
                 acordes[k % 4][2] + 12, acordes[k % 4][3] + 12, acordes[k % 4][1] + 24, acordes[k % 4][2] + 12]
        paso = 60 / 92 / 2
        for j in range(int(lc / paso)):
            ts = s0 + int(j * paso * SR)
            if ts >= n:
                break
            nota = tono(440 * 2 ** ((notas[j % 8] - 69) / 12), 0.5, 0.055 if j % 2 == 0 else 0.035, 8.5, (1, 0.3, 0.12, 0.05))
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
    for i in ['promesa', 'reserva', 'tamano', 'gente', 'mar', 'fe', 'lima', 'fraile', 'escudo', 'pregunta', 'envia', 'siguenos']:
        prev = IDS[IDS.index(i) - 1]
        pon(whoosh(0.045, 0.35), FIN[prev] + 0.02)   # el whoosh nunca pisa una palabra
    pon(pop(0.05), INI['gancho'] - LEAD + 0.32 + 0.45)
    pon(ding(0.04), INI['promesa'] + t_pal('promesa', 'número') - 0.05)
    pon(pop(0.04), INI['tamano'] + t_pal('tamano', 'lince') - 0.1)
    pon(ding(0.035), INI['gente'] + t_pal('gente', 'personas'))
    pon(pop(0.04), INI['mar'] + t_pal('mar', '6') - 0.2)
    pon(ding(0.035), INI['lima'] + t_pal('lima', 'mónacos'))
    tg = INI['fraile'] + t_pal('fraile', 'entró') - 0.95
    for k in range(3):
        pon(toc(0.06), tg + 0.12 + k * 0.33)
    pon(ding(0.04), INI['fraile'] + t_pal('fraile', 'tomó') + 0.3)
    pon(pop(0.04), INI['escudo'] + t_pal('escudo', 'frailes') - 0.15)
    pon(pop(0.035), INI['envia'] + 0.1)
    fin = int(TOTAL * SR); f = int(1.0 * SR)
    total = voz + m + fx
    total[fin - f:fin] *= np.linspace(1, 0, f)
    total = total[:fin]
    sf.write(dst + '.pre.wav', np.stack([total, total], 1), SR)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', dst + '.pre.wav', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.0:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', dst + '.pre.wav', '-af', af, '-ar', '48000', dst], check=True)
    sf.write(f'{AQ}/pistas_voz.wav', voz[:fin], SR); sf.write(f'{AQ}/pistas_musica.wav', (m + fx)[:fin], SR)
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
    elif modo == 'audio':
        aud = mezcla(f'{AQ}/audio.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{AQ}/video.mp4', '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest', '-movflags', '+faststart', f'{AQ}/video_tmp.mp4'], check=True)
        os.replace(f'{AQ}/video_tmp.mp4', f'{AQ}/video.mp4')
        print('audio remezclado')
    elif modo == 'tiempos':
        for i in IDS:
            print(f'{i:10s} {INI[i]:6.2f} → {FIN[i]:6.2f}  ({DUR[i]:.2f})')
    elif modo == 'video':
        portada().convert('RGB').save(f'{AQ}/portada.jpg', quality=92)
        aud = mezcla(f'{AQ}/audio.wav')
        from multiprocessing import Pool
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
               '-i', aud, '-c:v', 'libx264', '-preset', 'medium', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
               '-crf', '10', '-maxrate', '12M', '-bufsize', '24M', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
               '-shortest', '-movflags', '+faststart', f'{AQ}/video.mp4']
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        with Pool(2) as pool:
            for k, b in enumerate(pool.imap(_cuadro_bytes, range(NFR), chunksize=6)):
                p.stdin.write(b)
                if k % 300 == 0:
                    print('cuadro', k, flush=True)
        p.stdin.close(); p.wait()
        print('listo', p.returncode)

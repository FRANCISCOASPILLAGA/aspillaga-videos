"""Nudos de la Historia · Serie 30 países · 01 Ciudad del Vaticano (molde 30: infografía animada de datos).
python3 render.py prueba t1,t2,...   → PNG de esos segundos
python3 render.py video              → video.mp4 (1080×1920, 30 fps) + portada.jpg
"""
import json, math, os, re, subprocess, sys, functools
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/comun')
from infog import *
from infog import _mix

AQ = os.path.dirname(os.path.abspath(__file__))
FPS = 30; GAP = 0.32; T_VOZ = 0.33; COLA = 1.4
G = json.load(open(f'{AQ}/guion.json'))
DUR = json.load(open(f'{AQ}/voz/duraciones.json'))
SUB = json.load(open(f'{AQ}/sub.json'))
IDS = [g['id'] for g in G]

# ---------------- línea de tiempo ----------------
INI = {}; t = T_VOZ
for i in IDS:
    INI[i] = t; t += DUR[i] + GAP
FIN = {i: INI[i] + DUR[i] for i in IDS}
TOTAL = FIN['firma'] + COLA
NFR = int(round(TOTAL * FPS))

# ---------------- tiempos de palabra ----------------
HABLADO = {'50': 'cincuenta', '0,44': 'cero coma cuarenta y cuatro', 'km²': 'kilómetros cuadrados', '1929': 'mil novecientos veintinueve',
           '1506': 'mil quinientos seis', '135': 'ciento treinta y cinco', 'XIV': 'catorce', '2015': 'dos mil quince', '2': 'dos'}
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
    # regiones de habla
    if len(ps) >= len(segs) - 1 and len(segs) > 1:
        ps = sorted(ps, key=lambda p: -(p[1] - p[0]))[:len(segs) - 1]
        ps = sorted(ps)
        bordes = [0.0] + [x for p in ps for x in p] + [dur]
        regiones = [(bordes[2 * k], bordes[2 * k + 1]) for k in range(len(segs))]
    else:
        tot = sum(silabas(tk) for s in segs for tk in s); regiones = []; acc = 0.0
        for s in segs:
            w = sum(silabas(tk) for tk in s); regiones.append((acc / tot * dur, (acc + w) / tot * dur)); acc += w
    out = []  # (token, t_ini_rel, t_fin_rel, n_segmento)
    for n, (s, (a, b)) in enumerate(zip(segs, regiones)):
        tot = sum(silabas(tk) for tk in s); acc = 0
        for tk in s:
            w = silabas(tk)
            out.append((tk, a + (b - a) * acc / tot, a + (b - a) * (acc + w) / tot, n)); acc += w
    return out

def t_palabra(idl, prefijo):
    limpio = lambda tk: re.sub(r'[¿?¡!.,:;«»]', '', tk.split('\u00a0')[0]).lower()
    P = palabras(idl)
    for tk, a, b, n in P:          # primero, palabra exacta
        if limpio(tk) == prefijo.lower():
            return a
    for tk, a, b, n in P:          # luego, por prefijo
        if limpio(tk).startswith(prefijo.lower()):
            return a
    raise KeyError(prefijo)

@functools.lru_cache(maxsize=None)
def trozos(idl):
    P = palabras(idl); res = []
    seg = {}
    for i, p in enumerate(P):
        seg.setdefault(p[3], []).append(i)
    for n in sorted(seg):
        idx = seg[n]; grupos = [idx[k:k + 3] for k in range(0, len(idx), 3)]
        if len(grupos) > 1 and len(grupos[-1]) == 1 and len(grupos[-2]) == 3:
            grupos[-1] = [grupos[-2][-1]] + grupos[-1]; grupos[-2] = grupos[-2][:-1]
        res += grupos
    return res

def subtitulo_en(frame, t):
    if t < T_VOZ - 0.05:
        return
    act = None
    for i in IDS:
        if t >= INI[i] - 0.05:
            act = i
    if act is None:
        return
    P = palabras(act); lt = t - INI[act]
    trz = trozos(act); cur = trz[0]
    for g in trz:
        if lt >= P[g[0]][1] - 0.04:
            cur = g
    activa = None
    for j, gi in enumerate(cur):
        if P[gi][1] - 0.04 <= lt:
            activa = j
    if lt > DUR[act] + 0.05:
        activa = None
    subtitulo(frame, [P[gi][0] for gi in cur], activa, y=330)

# ---------------- utilidades de escena ----------------
CY = 860
def tarjeta(w, h, color=GOLD):
    base, m = marco_tarjeta(w, h, color)
    return base.copy(), m

def entra(frame, card, lt, cy=CY, dur=0.34):
    p = prog(lt, 0, dur)
    pega_tarjeta(frame, card, W / 2, cy, escala=0.86 + 0.14 * ease_back(p), alfa=ease_out(p * 1.6))

def contador(v0, v1, lt, t0, dur):
    return v0 + (v1 - v0) * ease_out(prog(lt, t0, dur))

def chip(d, cx, cy, texto, f, fondo, color=(255, 255, 255), padx=28, h=None):
    tw, th, bb = tam(texto, f)
    h = h or th + 30
    d.rounded_rectangle([cx - tw / 2 - padx, cy - h / 2, cx + tw / 2 + padx, cy + h / 2], h // 2, fill=fondo)
    d.text((cx, cy), texto, font=f, fill=color, anchor='mm')

@functools.lru_cache(maxsize=2)
def mapa_img(nombre, w, h, resalta, caja):
    P = json.load(open(f'{AQ}/{nombre}'))
    im = Image.new('RGBA', (w, h), (23, 38, 66, 255))
    dibuja_mapa(im, P, caja, (0, 0, w, h), resalta=set(resalta))
    mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], 26, fill=255)
    im.putalpha(mask)
    return im

FUENTES = {
    'gancho': 'Superficies: Santa Sede (vatican.va) 0,439 km² · INEI, distrito de Lima 21,98 km²',
    'nombre': 'Fuente: Santa Sede (vatican.va): 0,439 km², unas 44 hectáreas',
    'roma': 'Fuente: vatican.va: «enclave en la ciudad de Roma»',
    'letran': 'Fuente: vatican.va: Tratado de Letrán, 11 de febrero de 1929',
    'guardia': 'Fuente: vatican.va: fundada el 22 de enero de 1506 por Julio II',
    'ejercito': 'Fuente: vatican.va: la Guardia Suiza tiene 135 efectivos',
    'papa': 'Fuente: vatican.va: lo eligen los cardenales en cónclave',
    'chiclayo': 'Fuente: biografía oficial (vatican.va): obispo de Chiclayo desde 2015',
    'peruano': 'Fuente: biografía oficial (vatican.va): peruano desde el 24-8-2015',
}

# ---------------- escenas ----------------
def s_gancho(fr, lt, D):
    c, m = tarjeta(900, 700); d = ImageDraw.Draw(c)
    n = int(round(contador(1, 50, lt, 0.12, 2.45)))
    texto_c(d, m + 450, m + 78, f'VATICANO  ×  {n}', font('anton', 70), GOLD)
    texto_c(d, m + 450, m + 140, 'cada cuadrito = Vaticano (0,44 km²)', font('pop_m', 30), (200, 194, 180))
    gx, gy, cs = m + 80, m + 180, 74
    for k in range(50):
        r, col = divmod(k, 10)
        x0, y0 = gx + col * cs, gy + r * cs
        if k < n:
            fresh = clamp((n - k) / 3)
            colr = (248, 214, 120) if k == 0 else GOLD
            d.rounded_rectangle([x0 + 5, y0 + 5, x0 + cs - 5, y0 + cs - 5], 8, fill=_mix(CREAM, colr, fresh))
            if k == 0:
                d.rounded_rectangle([x0 + 3, y0 + 3, x0 + cs - 3, y0 + cs - 3], 9, outline=(255, 255, 255), width=3)
        else:
            d.rounded_rectangle([x0 + 5, y0 + 5, x0 + cs - 5, y0 + cs - 5], 8, outline=(70, 66, 76), width=2)
    d.rectangle([gx - 2, gy - 2, gx + 10 * cs + 2, gy + 5 * cs + 2], outline=CREAM, width=4)
    texto_c(d, m + 450, m + 625, 'CERCADO DE LIMA · 21,98 km²', font('mont', 46, 'ExtraBold'), CREAM)
    p = prog(lt, 2.62, 0.35)
    if p > 0:
        band = Image.new('RGBA', c.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
        bd.rounded_rectangle([gx + 40, gy + 110, gx + 10 * cs - 40, gy + 5 * cs - 110], 30, fill=(14, 12, 20, int(255 * p)), outline=GOLD + (int(255 * p),), width=4)
        c.alpha_composite(band)
        f = font('anton', int(110 * (0.8 + 0.2 * ease_back(p))))
        texto_c(d, gx + 5 * cs, gy + 2.5 * cs, '≈ 50 VECES', f, GOLD + (int(255 * p),))
    entra(fr, c, lt)

def s_promesa(fr, lt, D):
    c, m = tarjeta(900, 690); d = ImageDraw.Draw(c)
    texto_c(d, m + 450, m + 70, 'SERIE · LOS 30 PAÍSES MÁS PEQUEÑOS', font('mont', 36, 'ExtraBold'), CREAM)
    p = ease_back(prog(lt, 0.15, 0.45))
    f1 = font('anton', max(10, int(260 * (0.6 + 0.4 * p))))
    w1 = tam('01', f1)[0]; f2 = font('anton', 120)
    x = m + 450 - (w1 + 20 + tam('/30', f2)[0]) / 2
    d.text((x, m + 280), '01', font=f1, fill=GOLD, anchor='lm')
    d.text((x + w1 + 20, m + 310), '/30', font=f2, fill=(120, 118, 132), anchor='lm')
    tq = t_palabra('promesa', 'país')
    q = prog(lt, tq - 0.15, 0.4)
    if q > 0:
        yoff = (1 - ease_out(q)) * 40
        texto_c(d, m + 450, m + 515 + yoff, 'EL PAÍS MÁS PEQUEÑO', font('anton', 84), CREAM + (int(255 * q),))
        texto_c(d, m + 450, m + 590 + yoff, 'DEL MUNDO', font('anton', 64), GOLD + (int(255 * q),))
    entra(fr, c, lt)

def s_reserva(fr, lt, D):
    c, m = tarjeta(900, 600, (220, 80, 70)); d = ImageDraw.Draw(c)
    sh = math.sin(lt * 38) * 10 * clamp(1 - abs(lt - 0.9) / 0.35) if 0.55 < lt < 1.25 else 0
    candado(c, m + 210 + sh, m + 290, 120)
    texto_c(d, m + 600, m + 200, '¿Qué tiene que ver', font('mont', 44, 'ExtraBold'), CREAM)
    f = font('anton', 116)
    texto_c(d, m + 585, m + 315, 'CHICLAYO?', f, GOLD)
    fl = bandera_emoji('pe', 56)
    c.alpha_composite(fl, (m + 585 - fl.width // 2, m + 390))
    q = prog(lt, 1.5, 0.3)
    if q > 0:
        chip(d, m + 450, m + 530, 'TE LO CUENTO AL FINAL', font('mont', 38, 'ExtraBold'), (200, 52, 52, int(255 * q)), (255, 255, 255, int(255 * q)))
    entra(fr, c, lt)

def s_nombre(fr, lt, D):
    c, m = tarjeta(900, 700); d = ImageDraw.Draw(c)
    ta = t_palabra('nombre', 'apenas')
    k = ease_in_out(prog(lt, ta - 0.25, 0.45))
    alto = int(270 - 150 * k)
    fl = bandera_emoji('va', alto)
    fx = int((m + 450 - fl.width / 2) * (1 - k) + (m + 70) * k)
    fy = int((m + 70) * (1 - k) + (m + 40) * k)
    c.alpha_composite(fl, (fx, fy))
    a1 = clamp(1 - k * 3)
    if a1 > 0:
        texto_c(d, m + 450, m + 470, 'CIUDAD DEL', font('anton', 80), CREAM + (int(255 * a1),))
        texto_c(d, m + 450, m + 575, 'VATICANO', font('anton', 112), GOLD + (int(255 * a1),))
    k2 = clamp((k - 0.6) / 0.4)
    if k2 > 0:
        k = k2
        kt = prog(lt, ta + 0.22, 0.25)
        d.text((m + 220, m + 100), 'CIUDAD DEL VATICANO', font=font('mont', 50, 'ExtraBold'), fill=CREAM + (int(255 * kt),), anchor='lm')
        pk = ease_back(prog(lt, ta - 0.05, 0.4))
        texto_c(d, m + 450, m + 360, '0,44 km²', font('anton', max(10, int(220 * (0.7 + 0.3 * pk)))), GOLD + (int(255 * k),))
        q = prog(lt, ta + 1.25, 0.3)
        if q > 0:
            chip(d, m + 450, m + 575, '≈ 44 hectáreas', font('mont', 46, 'ExtraBold'), (40, 150, 95, int(255 * q)), (255, 255, 255, int(255 * q)))
    entra(fr, c, lt)

ROMA = (12.4534, 41.9029)
CAJA_IT = (6.0, 36.4, 19.0, 47.6)
def s_roma(fr, lt, D):
    c, m = tarjeta(900, 760, (90, 150, 230)); d = ImageDraw.Draw(c)
    mw, mh = 840, 600
    mp = mapa_img('mapa_italia.json', mw, mh, ('Italy',), CAJA_IT)
    c.alpha_composite(mp, (m + 30, m + 30))
    px, py = proyecta(ROMA[0], ROMA[1], CAJA_IT, (0, 0, mw, mh))
    px += m + 30; py += m + 30
    ix, iy = proyecta(11.4, 44.3, CAJA_IT, (0, 0, mw, mh))
    texto_c(d, ix + m + 30, iy + m + 30, 'ITALIA', font('mont', 34, 'ExtraBold'), (255, 255, 255), stroke=4, sfill=(30, 26, 20))
    p = prog(lt, 0.35, 0.35)
    if p > 0:
        pin(d, px, py - (1 - ease_out(p)) * 60, 16)
    q = ease_back(prog(lt, 1.15, 0.45))
    if q > 0:
        cx, cy, r = m + 640, m + 420, int(150 * q)
        d.line([(px, py - 10), (cx - r * 0.7, cy - r * 0.7)], fill=(240, 232, 214), width=3)
        d.ellipse([cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6], fill=(240, 232, 214))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(201, 176, 128))
        if q > 0.7:
            texto_c(d, cx, cy - 55, 'ROMA', font('anton', 58), (60, 44, 24))
            d.ellipse([cx - 11, cy + 12, cx + 11, cy + 34], fill=GOLD, outline=(255, 255, 255), width=3)
            texto_c(d, cx, cy + 70, 'Vaticano', font('mont', 30, 'ExtraBold'), (40, 30, 18))
    tr = t_palabra('roma', 'roma')
    k = prog(lt, tr - 0.2, 0.3)
    if k > 0:
        texto_c(d, m + 450, m + 700, 'UN PAÍS DENTRO DE UNA CIUDAD', font('mont', 44, 'ExtraBold'), CREAM + (int(255 * k),))
    entra(fr, c, lt)

def linea_tiempo(d, m, y, marca, x0=80, x1=820, a0=1450, a1=2050):
    d.line([(m + x0, m + y), (m + x1, m + y)], fill=(150, 140, 120), width=5)
    for an in range(1500, 2001, 100):
        x = m + x0 + (an - a0) / (a1 - a0) * (x1 - x0)
        d.line([(x, m + y - 12), (x, m + y + 12)], fill=(150, 140, 120), width=3)
        texto_c(d, x, m + y + 42, str(an), font('pop_m', 26), (160, 154, 140))
    x = m + x0 + (marca - a0) / (a1 - a0) * (x1 - x0)
    d.polygon([(x, m + y - 26), (x + 20, m + y), (x, m + y + 26), (x - 20, m + y)], fill=GOLD, outline=(255, 255, 255))

def s_letran(fr, lt, D):
    c, m = tarjeta(900, 660); d = ImageDraw.Draw(c)
    an = contador(2026, 1929, lt, 0.15, 1.3)
    texto_c(d, m + 450, m + 165, '1929', font('anton', int(200 * (0.75 + 0.25 * ease_back(prog(lt, 0.1, 0.4))))), GOLD)
    linea_tiempo(d, m, 355, an)
    tp = t_palabra('letran', 'pactos')
    k = prog(lt, tp - 0.15, 0.35)
    if k > 0:
        texto_c(d, m + 450, m + 505 + (1 - ease_out(k)) * 30, 'PACTOS DE LETRÁN', font('mont', 62, 'ExtraBold'), CREAM + (int(255 * k),))
        texto_c(d, m + 450, m + 585, 'nace el Estado de la Ciudad del Vaticano', font('pop_m', 32), (200, 194, 180, int(255 * k)))
    entra(fr, c, lt)

def s_guardia(fr, lt, D):
    c, m = tarjeta(900, 660, (200, 50, 55)); d = ImageDraw.Draw(c)
    an = contador(1929, 1506, lt, 0.0, 0.95)
    texto_c(d, m + 450, m + 165, '1506', font('anton', int(200 * (0.75 + 0.25 * ease_back(prog(lt, 0.1, 0.4))))), GOLD)
    linea_tiempo(d, m, 355, an)
    tg = t_palabra('guardia', 'guardia')
    k = ease_back(prog(lt, tg - 0.2, 0.4))
    if k > 0:
        escudo_guardia(c, m + 205, m + 530, 70 * max(0.2, k))
        d.text((m + 330, m + 505), 'GUARDIA SUIZA', font=font('anton', 84), fill=CREAM, anchor='lm')
        kk = prog(lt, t_palabra('guardia', 'cuida') - 0.1, 0.3)
        if kk > 0:
            d.text((m + 333, m + 585), 'cuida al papa', font=font('mont', 42, 'ExtraBold'), fill=GOLD + (int(255 * kk),), anchor='lm')
    entra(fr, c, lt)

def s_ejercito(fr, lt, D):
    c, m = tarjeta(900, 720); d = ImageDraw.Draw(c)
    n = int(round(contador(0, 135, lt, 0.25, 1.9)))
    d.text((m + 120, m + 95), '135', font=font('anton', 150), fill=GOLD, anchor='lm')
    d.text((m + 400, m + 95), 'GUARDIAS HOY', font=font('mont', 50, 'ExtraBold'), fill=CREAM, anchor='lm')
    for k in range(135):
        r, col = divmod(k, 15)
        x, y = m + 80 + col * 53, m + 255 + r * 38
        if k < n:
            guardia(d, x, y + 6, 30, (226, 182, 72) if k < n - 3 else (250, 236, 200))
        else:
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(70, 66, 76))
    te = t_palabra('ejercito', 'ejército')
    q = prog(lt, te - 0.25, 0.3)
    if q > 0:
        chip(d, m + 450, m + 650, '«el ejército más pequeño del mundo»', font('mont', 34, 'ExtraBold'), (52, 40, 22, int(250 * q)), CREAM + (int(255 * q),))
    entra(fr, c, lt)

def humo(d, x, y, lt):
    for k in sorted(range(7), key=lambda k: -((lt * 0.8 + k / 7) % 1.0)):
        ph = (lt * 0.8 + k / 7) % 1.0
        r = 14 + 26 * ph
        a = int(250 * min(1.0, 3 * (1 - ph)))
        d.ellipse([x - r + math.sin(k * 2 + lt) * 10, y - 95 * ph - r, x + r + math.sin(k * 2 + lt) * 10, y - 95 * ph + r], fill=(250, 248, 242, a))

def s_papa(fr, lt, D):
    c, m = tarjeta(900, 660); d = ImageDraw.Draw(c)
    te = t_palabra('papa', 'elegido')
    k = ease_in_out(prog(lt, te - 0.3, 0.45))
    kx = m + 450 - 210 * k
    llaves_cruzadas(c, kx, m + 225, 128 * (0.7 + 0.3 * ease_back(prog(lt, 0.0, 0.4))))
    if k > 0:
        lay = Image.new('RGBA', c.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        cx = m + 640
        ld.rectangle([cx - 26, m + 200, cx + 26, m + 350], fill=(120, 80, 50, int(255 * k)), outline=(70, 46, 30, int(255 * k)), width=3)
        ld.rectangle([cx - 36, m + 192, cx + 36, m + 210], fill=(140, 96, 60, int(255 * k)))
        humo(ld, cx, m + 190, lt)
        c.alpha_composite(lay)
    texto_c(d, m + 450, m + 430, 'JEFE DE ESTADO', font('mont', 46, 'ExtraBold'), (200, 194, 180))
    texto_c(d, m + 450, m + 520, 'EL PAPA', font('anton', 112), CREAM)
    if k > 0:
        texto_c(d, m + 450, m + 610, 'elegido en cónclave', font('mont', 42, 'ExtraBold'), GOLD + (int(255 * k),))
    entra(fr, c, lt)

CHI = (-79.8409, -6.7714)
CAJA_PE = (-82.6, -18.9, -68.2, 0.6)
def s_chiclayo(fr, lt, D):
    c, m = tarjeta(900, 760, (60, 180, 110)); d = ImageDraw.Draw(c)
    if lt < 1.15:
        ab = ease_out(prog(lt, 0.35, 0.4))
        candado(c, m + 450, m + 380, 150, abierto=ab)
        if lt > 0.75:
            texto_c(d, m + 450, m + 620, '¡LO PROMETIDO!', font('anton', 80), GOLD)
    else:
        mw, mh = 450, 700
        mp = mapa_img('mapa_peru.json', mw, mh, ('Peru',), CAJA_PE)
        k = ease_out(prog(lt, 1.15, 0.35))
        mp2 = mp.copy(); mp2.putalpha(mp.getchannel('A').point(lambda v: int(v * k)))
        c.alpha_composite(mp2, (m + 30, m + 30))
        px, py = proyecta(CHI[0], CHI[1], CAJA_PE, (0, 0, mw, mh)); px += m + 30; py += m + 30
        p = prog(lt, 1.5, 0.35)
        if p > 0:
            r = 26 + 30 * ((lt * 1.4) % 1.0)
            d.ellipse([px - r, py - r, px + r, py + r], outline=GOLD + (int(200 * (1 - ((lt * 1.4) % 1.0))),), width=4)
            pin(d, px, py - (1 - ease_out(p)) * 50, 17, (226, 60, 60))
            texto_c(d, px + 95, py - 60, 'Chiclayo', font('mont', 34, 'ExtraBold'), (255, 255, 255), stroke=4, sfill=(20, 20, 30))
        tl = t_palabra('chiclayo', 'león')
        q = prog(lt, tl - 0.2, 0.35)
        if q > 0:
            texto_c(d, m + 700, m + 250, 'LEÓN XIV', font('anton', 100), GOLD + (int(255 * q),))
        to = t_palabra('chiclayo', 'obispo')
        q2 = prog(lt, to - 0.15, 0.35)
        if q2 > 0:
            texto_c(d, m + 700, m + 355, 'obispo de', font('mont', 44, 'ExtraBold'), CREAM + (int(255 * q2),))
            texto_c(d, m + 700, m + 440, 'CHICLAYO', font('anton', 92), CREAM + (int(255 * q2),))
    entra(fr, c, lt)

def s_peruano(fr, lt, D):
    c, m = tarjeta(900, 680, (217, 16, 35)); d = ImageDraw.Draw(c)
    p = ease_back(prog(lt, 0.05, 0.4))
    texto_c(d, m + 450, m + 150, '2015', font('anton', max(10, int(210 * (0.7 + 0.3 * p)))), GOLD)
    alto = int(230 * (1 + 0.03 * math.sin(lt * 4)))
    fl = bandera_emoji('pe', alto)
    c.alpha_composite(fl, (m + 450 - fl.width // 2, m + 400 - fl.height // 2))
    tn = t_palabra('peruano', 'nacionalidad')
    q = prog(lt, tn - 0.2, 0.35)
    if q > 0:
        texto_c(d, m + 450, m + 610, 'NACIONALIDAD PERUANA', font('mont', 58, 'ExtraBold'), CREAM + (int(255 * q),))
    entra(fr, c, lt)

def s_pregunta(fr, lt, D):
    c, m = tarjeta(900, 620); d = ImageDraw.Draw(c)
    p = ease_back(prog(lt, 0.1, 0.4))
    d.text((m + 110, m + 280), '02', font=font('anton', 280), fill=CREAM, anchor='lm')
    d.text((m + 370, m + 315), '/30', font=font('anton', 110), fill=(120, 118, 132), anchor='lm')
    s = 1 + 0.08 * math.sin(lt * 6)
    texto_c(d, m + 700, m + 280, '?', font('anton', int(300 * s * max(0.3, p))), GOLD)
    texto_c(d, m + 450, m + 540, '¿EL SEGUNDO MÁS PEQUEÑO?', font('mont', 52, 'ExtraBold'), CREAM)
    entra(fr, c, lt)

def s_envia(fr, lt, D):
    c, m = tarjeta(900, 620, (60, 180, 110)); d = ImageDraw.Draw(c)
    p = ease_in_out(prog(lt, 0.1, 1.6))
    pts = []
    for k in range(0, 41):
        u = k / 40 * p
        pts.append((m + 120 + 660 * u, m + 230 - 110 * math.sin(u * math.pi)))
    for k in range(0, len(pts) - 1, 2):
        d.line([pts[k], pts[k + 1]], fill=(150, 200, 170), width=4)
    if pts:
        u = p; ang = math.atan2(-110 * math.pi * math.cos(u * math.pi), 660)
        avion(d, pts[-1][0], pts[-1][1], 60, ang)
    texto_c(d, m + 450, m + 420, 'ENVÍASELO', font('anton', 120), CREAM)
    texto_c(d, m + 450, m + 525, 'a ese amigo de Chiclayo', font('mont', 46, 'ExtraBold'), GOLD)
    entra(fr, c, lt)

def check(d, x, y, s, color):
    d.line([(x - s * 0.5, y), (x - s * 0.12, y + s * 0.4), (x + s * 0.55, y - s * 0.45)], fill=color, width=max(3, int(s * 0.18)), joint='curve')

def s_siguenos(fr, lt, D):
    c, m = tarjeta(900, 640); d = ImageDraw.Draw(c)
    pul = 1 + 0.045 * max(0, math.sin(lt * 5.2))
    texto_c(d, m + 450, m + 140, 'SÍGUENOS', font('anton', int(140 * pul)), CREAM)
    x0, y0, sw = m + 75, m + 300, 25
    for k in range(30):
        x = x0 + k * sw
        if k == 0:
            col = GOLD
        elif k == 1:
            blink = 0.5 + 0.5 * math.sin(lt * 8)
            col = _mix((70, 66, 76), (240, 232, 214), blink)
        else:
            col = (70, 66, 76)
        d.rounded_rectangle([x, y0, x + sw - 5, y0 + 62], 6, fill=col)
    check(d, x0 + 30, y0 + 105, 26, GOLD)
    d.text((x0 + 62, y0 + 106), '01 · Vaticano', font=font('mont', 38, 'ExtraBold'), fill=GOLD, anchor='lm')
    tn = t_palabra('siguenos', 'número')
    q = prog(lt, tn - 0.25, 0.35)
    if q > 0:
        texto_c(d, m + 450, m + 540, 'SE VIENE EL N.° 2', font('anton', 96), GOLD + (int(255 * q),))
    entra(fr, c, lt)

ESC = {'gancho': s_gancho, 'promesa': s_promesa, 'reserva': s_reserva, 'nombre': s_nombre, 'roma': s_roma, 'letran': s_letran,
       'guardia': s_guardia, 'ejercito': s_ejercito, 'papa': s_papa, 'chiclayo': s_chiclayo, 'peruano': s_peruano,
       'pregunta': s_pregunta, 'envia': s_envia, 'siguenos': s_siguenos}

# ---------------- placa final ----------------
@functools.lru_cache(maxsize=1)
def placa_base():
    im = Image.new('RGBA', (W, H), BROWN + (255,))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse([W / 2 - 420, 520, W / 2 + 420, 1340], fill=(120, 78, 34, 70))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    d = ImageDraw.Draw(im)
    texto_c(d, W / 2, 470, '¿Quieres más historias así?', font('lora', 58, 'Italic') if False else font('mont', 54, 'ExtraBold'), CREAM)
    s = simbolo(260)
    im.alpha_composite(s, (int(W / 2 - s.width / 2), 600))
    texto_c(d, W / 2, 965, 'Nudos de la Historia', font('lora', 84, 'SemiBold'), CREAM)
    texto_c(d, W / 2, 1060, '@nudosdelahistoria', font('pop_b', 54), GOLD)
    texto_c(d, W / 2, 1170, 'Síguenos en', font('pop_m', 40), CREAM)
    texto_c(d, W / 2, 1235, 'Facebook · Instagram · TikTok · YouTube', font('pop_b', 36), GOLD)
    return im

def placa(fr, lt):
    z = 1.0 + 0.035 * ease_in_out(lt / 5.5)
    b = placa_base()
    if z > 1.001:
        b2 = b.resize((int(W * z), int(H * z)), Image.BILINEAR)
        b = b2.crop(((b2.width - W) // 2, (b2.height - H) // 2, (b2.width - W) // 2 + W, (b2.height - H) // 2 + H))
    a = ease_out(prog(lt, 0, 0.3))
    if a < 1:
        b = b.copy(); b.putalpha(int(255 * a))
    fr.alpha_composite(b)

# ---------------- portada ----------------
def portada():
    fr = fondo_base().convert('RGBA'); piso(fr, 0)
    d = ImageDraw.Draw(fr)
    texto_c(d, W / 2, 335, 'EL PAÍS MÁS PEQUEÑO', font('lora', 80, 'Bold'), CREAM, stroke=6, sfill=(10, 8, 6))
    texto_c(d, W / 2, 440, 'DEL MUNDO', font('lora', 96, 'Bold'), GOLD, stroke=6, sfill=(10, 8, 6))
    # mini cuadrícula (50 cuadritos)
    c, m = marco_tarjeta(820, 470)
    c = c.copy(); cd = ImageDraw.Draw(c)
    gx, gy, cs = m + 70, m + 55, 68
    for k in range(50):
        r, col = divmod(k, 10)
        x0, y0 = gx + col * cs, gy + r * cs
        cd.rounded_rectangle([x0 + 5, y0 + 5, x0 + cs - 5, y0 + cs - 5], 8, fill=(248, 214, 120) if k == 0 else GOLD)
    cd.rounded_rectangle([gx + 3, gy + 3, gx + cs - 3, gy + cs - 3], 9, outline=(255, 255, 255), width=3)
    cd.rectangle([gx - 2, gy - 2, gx + 10 * cs + 2, gy + 5 * cs + 2], outline=CREAM, width=4)
    fr_lbl = font('mont', 38, 'ExtraBold'); lbl = 'Cercado de Lima = 50 Vaticanos'
    tw = tam(lbl, fr_lbl)[0]; fl = bandera_emoji('va', 46)
    x0l = m + 410 - (tw + 14 + fl.width) / 2
    cd.text((x0l, m + 430), lbl, font=fr_lbl, fill=CREAM, anchor='lm')
    c.alpha_composite(fl, (int(x0l + tw + 14), int(m + 430 - fl.height / 2)))
    pega_tarjeta(fr, c, W / 2, 840)
    texto_c(d, W / 2, 1200, 'CABE 50 VECES EN EL', font('anton', 112), (255, 212, 0), stroke=8, sfill=(0, 0, 0))
    texto_c(d, W / 2, 1335, 'CERCADO DE LIMA', font('anton', 132), (255, 212, 0), stroke=8, sfill=(0, 0, 0))
    d.rounded_rectangle([W / 2 - 150, 1440, W / 2 + 150, 1500], 30, fill=(200, 52, 52))
    texto_c(d, W / 2, 1471, 'SERIE · 01/30', font('mont', 34, 'ExtraBold'), (255, 255, 255))
    pm = pildora_marca()
    fr.alpha_composite(pm, (int(W / 2 - pm.width / 2), 1545))
    return fr

# ---------------- cuadro ----------------
FONDO = None
def cuadro(n):
    global FONDO
    t = n / FPS
    if t < 0.30:
        return portada().convert('RGB')
    if FONDO is None:
        FONDO = fondo_base()
    fr = FONDO.copy(); piso(fr, t); fr = fr.convert('RGBA')
    if t >= INI['firma'] - 0.1:
        placa(fr, t - (INI['firma'] - 0.1))
        subtitulo_en(fr, t)
        return fr.convert('RGB')
    act = None
    for i in IDS:
        if i in ESC and t >= INI[i] - 0.12:
            act = i
    if act:
        ESC[act](fr, t - (INI[act] - 0.12), DUR[act])
        fz = FUENTES.get(act)
        if fz:
            pastilla_fuente(fr, fz, 1548, ease_out(prog(t, INI[act] + 0.2, 0.3)))
    # «Guárdalo» a mitad del video (justo tras el dato del ejército)
    tg = INI['ejercito'] + 1.9
    if tg <= t <= tg + 3.2:
        a = min(ease_out(prog(t, tg, 0.3)), 1 - prog(t, tg + 2.9, 0.3))
        lay = Image.new('RGBA', (W, 140), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        f = font('mont', 34, 'ExtraBold'); tw = tam('Guárdalo para tu reunión familiar', f)[0]
        x0 = W / 2 - (tw + 110) / 2
        ld.rounded_rectangle([x0, 30, x0 + tw + 110, 110], 40, fill=(52, 40, 22, 235), outline=GOLD, width=3)
        marcador(ld, x0 + 30, 47, 30)
        ld.text((x0 + 80, 70), 'Guárdalo para tu reunión familiar', font=f, fill=CREAM, anchor='lm')
        lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
        fr.alpha_composite(lay, (0, 1360))
    fr.alpha_composite(pildora_marca(), (40, 40))
    subtitulo_en(fr, t)
    return fr.convert('RGB')

# ---------------- audio ----------------
SR = 48000
def tono(f, dur, vol, dec=6.0, arm=(1, 0.35, 0.12)):
    t = np.arange(int(dur * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(arm))
    env = np.minimum(1, t / 0.008) * np.exp(-dec * t)
    return (vol * s * env).astype(np.float32)

def whoosh(vol=0.12, dur=0.45):
    rng = np.random.default_rng(7); n = int(dur * SR)
    x = rng.standard_normal(n).astype(np.float32)
    k = np.ones(40) / 40; x = np.convolve(x, k, mode='same')
    env = np.sin(np.pi * np.arange(n) / n) ** 2
    return (vol * 4 * x * env).astype(np.float32)

def pop(vol=0.16):
    t = np.arange(int(0.12 * SR)) / SR; f = 500 + 1400 * t / 0.12
    return (vol * np.exp(-28 * t) * np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32)

def ding(vol=0.13):
    return tono(1318.5, 1.1, vol, 4.5, (1, 0.5, 0.2)) + tono(1975.5, 1.1, vol * 0.5, 5.0)

def musica(n):
    """Colchón cálido en Re mayor (I–vi–IV–V) con pulsos suaves de marimba."""
    t = np.arange(n) / SR; out = np.zeros(n, dtype=np.float32)
    acordes = [[50, 54, 57, 62], [47, 50, 54, 59], [43, 47, 50, 55], [45, 49, 52, 57]]
    lc = 4.0
    for k in range(int(n / SR / lc) + 2):
        s0 = int(k * lc * SR); s1 = min(n, int((k + 1) * lc * SR + 1.2 * SR))
        if s0 >= n:
            break
        tt = np.arange(s1 - s0) / SR
        env = np.minimum(1, tt / 0.9) * np.clip((lc + 1.2 - tt) / 1.2, 0, 1)
        for midi in acordes[k % 4]:
            f = 440 * 2 ** ((midi - 69) / 12)
            out[s0:s1] += (0.05 * env * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2.003 * f * tt))).astype(np.float32)
        # arpegio de marimba (corcheas a 84 bpm)
        notas = [acordes[k % 4][0] + 12, acordes[k % 4][2] + 12, acordes[k % 4][3] + 12, acordes[k % 4][1] + 12]
        paso = 60 / 84 / 2
        for j in range(int(lc / paso)):
            ts = s0 + int(j * paso * SR)
            if ts >= n:
                break
            nota = tono(440 * 2 ** ((notas[j % 4] - 69) / 12), 0.6, 0.06 if j % 2 == 0 else 0.04, 7.5, (1, 0.12, 0.05))
            e = min(n, ts + len(nota)); out[ts:e] += nota[:e - ts]
    # filtro pasa bajos suave
    y = np.zeros_like(out); a = 0.12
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
    # ducking según la voz
    hop = 480; env = np.array([np.sqrt(np.mean(voz[k:k + hop] ** 2)) for k in range(0, n, hop)])
    env = env / (env.max() + 1e-9)
    act = np.clip(env * 6, 0, 1)
    sm = np.zeros_like(act);
    for k in range(1, len(act)):
        c = 0.35 if act[k] > sm[k - 1] else 0.012
        sm[k] = sm[k - 1] + c * (act[k] - sm[k - 1])
    g = np.repeat(1 - 0.7 * sm, hop)[:n]
    m = m / (np.abs(m).max() + 1e-9) * 0.13 * g
    # el cierre: la música sube un poco en la cola y baja al final
    fx = np.zeros(n, dtype=np.float32)
    def pon(snd, tt):
        s = int(tt * SR); e = min(n, s + len(snd)); fx[s:e] += snd[:e - s]
    pon(ding(0.05), FIN['gancho'] + 0.02)
    for i in ['promesa', 'nombre', 'roma', 'letran', 'ejercito', 'chiclayo', 'pregunta', 'siguenos']:
        pon(whoosh(0.05), INI[i] - 0.3)
    pon(pop(0.04), FIN['nombre'] + 0.02)
    pon(pop(0.04), INI['ejercito'] + t_palabra('ejercito', 'ejército') - 0.45)
    pon(ding(0.04), INI['chiclayo'] - 0.28)
    pon(pop(0.035), INI['envia'] - 0.25)
    fin = int(TOTAL * SR); f = int(1.0 * SR)
    total = voz + m + fx
    total[fin - f:fin] *= np.linspace(1, 0, f)
    total[fin:] = 0
    total = total[:fin]
    sf.write(dst + '.pre.wav', np.stack([total, total], 1), SR)
    # loudnorm en dos pasadas a −14 LUFS
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', dst + '.pre.wav', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.0:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', dst + '.pre.wav', '-af', af, '-ar', '48000', dst], check=True)
    sf.write(f'{AQ}/pistas_voz.wav', voz[:fin], SR); sf.write(f'{AQ}/pistas_musica.wav', m[:fin], SR)
    return dst

# ---------------- main ----------------
def _cuadro_bytes(n):
    return cuadro(n).tobytes()

if __name__ == '__main__':
    modo = sys.argv[1]
    print(f'TOTAL {TOTAL:.2f} s · {NFR} cuadros')
    if modo == 'prueba':
        os.makedirs(f'{AQ}/prueba', exist_ok=True)
        for ts in sys.argv[2].split(','):
            cuadro(int(float(ts) * FPS)).save(f'{AQ}/prueba/t{float(ts):05.2f}.png')
    elif modo == 'tiempos':
        for i in IDS:
            print(f'{i:10s} {INI[i]:6.2f} → {FIN[i]:6.2f}  ({DUR[i]:.2f})')
    elif modo == 'video':
        portada().convert('RGB').save(f'{AQ}/portada.jpg', quality=92)
        aud = mezcla(f'{AQ}/audio.wav')
        from multiprocessing import Pool
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
               '-i', aud, '-c:v', 'libx264', '-preset', 'medium', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
               '-crf', '12', '-maxrate', '14M', '-bufsize', '28M', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
               '-shortest', '-movflags', '+faststart', f'{AQ}/video.mp4']
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        with Pool(2) as pool:
            for k, b in enumerate(pool.imap(_cuadro_bytes, range(NFR), chunksize=8)):
                p.stdin.write(b)
                if k % 300 == 0:
                    print('cuadro', k, flush=True)
        p.stdin.close(); p.wait()
        print('listo', p.returncode)

# ---------------- cuadro limpio (para viñetas: sin subtítulos, sellos ni fuentes) ----------------
def cuadro_limpio(t):
    fr = fondo_base().copy(); piso(fr, t); fr = fr.convert('RGBA')
    act = None
    for i in IDS:
        if i in ESC and t >= INI[i] - 0.12:
            act = i
    if act:
        ESC[act](fr, t - (INI[act] - 0.12), DUR[act])
    return fr.convert('RGB')

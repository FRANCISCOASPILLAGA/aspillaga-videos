"""Reel 3 del miércoles 30-dic-2026 — molde «drama animado 2D» (réplica de forma de los dramas animados virales, 2.ª pieza
del molde, que el 29-dic retuvo 36 s de promedio en Instagram) con historia propia: control de identidad (art. 205.4 CPP),
deber de informar dónde está el detenido (art. 2.24 g de la Constitución) y hábeas corpus (Ley 31307, arts. 2, 31 y 34).
Pantalla completa (1080 x 1920), dibujo 2D plano con trazo negro, voces por personaje, subtítulos en mayúsculas amarillo/blanco
con contorno negro, cintas de tiempo arriba, cortes secos cada 2–5 s, fuegos artificiales animados y piano.
Uso: python3 build.py audio | html | preview t1,t2,... | frames [hilos]
"""
import json, os, re, sys, math, subprocess
import numpy as np, soundfile as sf

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import drama_svg as DS

IMG = f'{BASE}/img'
FPS = 30
TOTAL = 90.0
COVER = 0.40
T0 = 0.45
SR = 48000

L = json.load(open(f'{BASE}/guion.json'))
D = json.load(open(f'{BASE}/voz/duraciones.json'))
QUIEN = {l['id']: l.get('quien') for l in L}
GAP = {'L01': .20, 'L02': .24, 'L03': .22, 'L04': .24, 'L05': .18, 'L06': .50, 'L07': .28, 'L08': .32, 'L09': .22, 'L10': .30,
       'L11': .10, 'L12': .10, 'L13': .12, 'L14': .12, 'L15': .18, 'L16': .26, 'L17': .26, 'L17b': .32, 'L18': .12, 'L19': .12}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (2–4 palabras, mayúsculas; «|» = segunda línea)
CH = {
 'L01': [('Guarda este video:', 'Guarda este video'), ('en Año Nuevo se llevaron|a su hijo a la comisaría…', 'en Año Nuevo se llevaron a su hijo a la comisaría'), ('y nadie le decía|dónde estaba.', 'y nadie le decía dónde estaba')],
 'L02': [('Pero esa madrugada descubrió|que la ley estaba de su lado.', 'Pero esa madrugada descubrió que la ley estaba de su lado')],
 'L03': [('Mateo, corre por el hielo,|que ya van a ser las doce.', 'Mateo corre por el hielo que ya van a ser las doce')],
 'L04': [('Ya vuelvo, mamá.|Son dos cuadras.', 'Ya vuelvo mamá Son dos cuadras')],
 'L05': [('A dos cuadras, una patrulla|le pidió su DNI,', 'A dos cuadras una patrulla le pidió su de ene i'), ('y no lo llevaba.', 'y no lo llevaba')],
 'L06': [('Lo dejé en mi casa,|jefe.', 'Lo dejé en mi casa jefe')],
 'L07': [('Súbete. Vamos a la comisaría|a identificarte.', 'Súbete Vamos a la comisaría a identificarte')],
 'L08': [('Mateo…|hijo, contesta.', 'Mateo hijo contesta')],
 'L09': [('¡Es mi hijo! Solo salió|a comprar hielo.', 'Es mi hijo Solo salió a comprar hielo')],
 'L10': [('Espere afuera, señora.|No hay información.', 'Espere afuera señora No hay información')],
 'L11': [('Esto dice la ley:', 'Esto dice la ley'), ('si no puedes identificarte,|la policía puede llevarte', 'si no puedes identificarte la policía puede llevarte'), ('a la comisaría|solo para identificarte.', 'a la comisaría solo para identificarte')],
 'L12': [('Y si eres peruano, máximo|4 horas desde que te intervino,', 'Y si eres peruano máximo cuatro horas desde que te intervino'), ('sin celda, y con derecho|a comunicarte con tu familia.', 'sin celda y con derecho a comunicarte con tu familia')],
 'L13': [('Y si alguien está detenido,|la autoridad debe decir', 'Y si alguien está detenido la autoridad debe decir'), ('por escrito, y sin demora,|dónde está.', 'por escrito y sin demora dónde está')],
 'L14': [('Si no se cumple,', 'Si no se cumple'), ('cualquiera puede presentar|un hábeas corpus a su favor:', 'cualquiera puede presentar un hábeas corpus a su favor'), ('sin firma de abogado,|incluso de forma verbal.', 'sin firma de abogado incluso de forma verbal')],
 'L15': [('Y ante una detención arbitraria,|el juez debe resolver de inmediato.', 'Y ante una detención arbitraria el juez debe resolver de inmediato')],
 'L16': [('Como te prometí: esa misma|madrugada, con ayuda legal,', 'Como te prometí esa misma madrugada con ayuda legal'), ('Rosa presentó|un hábeas corpus.', 'Rosa presentó un hábeas corpus'), ('El juez decidirá.', 'El juez decidirá')],
 'L17': [('No sabía dónde|estaba mi hijo…', 'No sabía dónde estaba mi hijo')],
 'L17b': [('pero sí sabía cuáles|eran sus derechos.', 'pero sí sabía cuáles eran sus derechos')],
 'L18': [('En el Estudio Jurídico|Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('defendemos los derechos|de tu familia.', 'defendemos los derechos de tu familia')],
 'L19': [('Escríbenos por WhatsApp|al 942&nbsp;437&nbsp;464.', 'Escríbenos por WhatsApp al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en|todo el Perú 🇵🇪', 'Atendemos en todo el Perú')],
 'L20': [('Guárdalo, envíaselo a quien sale|en Año Nuevo y síguenos.', 'Guárdalo envíaselo a quien sale en Año Nuevo y síguenos')],
}

def silabas(s):
    return max(1, len(re.findall(r'[aeiouáéíóúü]+', s.lower())))

def segmentos(wav):
    a, sr = sf.read(wav, dtype='float32')
    hop = int(sr * 0.01)
    rms = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2) + 1e-12) for i in range(0, len(a) - hop, hop)])
    thr = max(rms.max() * 0.06, 1e-3)
    v = rms > thr
    segs = []; i = 0; n = len(v)
    while i < n:
        if v[i]:
            j = i
            while j < n and (v[j] or (j + 14 < n and v[j:j + 14].any())):
                j += 1
            segs.append((i * 0.01, j * 0.01)); i = j
        else:
            i += 1
    return segs or [(0, len(a) / sr)]

def mapa(segs):
    tot = sum(b - a for a, b in segs)
    def f(u):
        x = u * tot
        for a, b in segs:
            if x <= (b - a) + 1e-9:
                return a + x
            x -= (b - a)
        return segs[-1][1]
    return f

SUB = []
CHT = {}
FIJO = {}
for ln in L:
    i = ln['id']; chs = CH[i]
    sgs = segmentos(f'{BASE}/voz/{i}.wav'); f = mapa(sgs)
    tot = sum(silabas(sp) for _, sp in chs); acc = 0; CHT[i] = []
    cortes = [f(0)]
    for _, sp in chs:
        acc += silabas(sp); cortes.append(f(acc / tot))
    ons = [s[0] for s in sgs[1:]]; usados = set()
    for k in range(1, len(cortes) - 1):
        cand = [o for o in ons if abs(o - cortes[k]) <= 0.6 and o not in usados and cortes[k - 1] + 0.3 < o - 0.03 < cortes[k + 1] - 0.3]
        if cand:
            o = min(cand, key=lambda o: abs(o - cortes[k])); usados.add(o); cortes[k] = o - 0.03
    if i == 'L19':   # «Atendemos…» entra cuando termina el último «cuatro» (lección del 29-dic)
        on = [s[0] for s in sgs if s[0] > 3.8]
        if on:
            cortes[1] = on[-1] - 0.03 if len(on) == 1 else min(on, key=lambda o: abs(o - (D['L19'] - 1.75))) - 0.03
    for k, tl in FIJO.get(i, {}).items():
        cortes[k] = tl
    for k, (disp, sp) in enumerate(chs):
        a, b = S[i] + cortes[k], S[i] + cortes[k + 1]
        CHT[i].append((round(a, 3), round(b, 3)))
        SUB.append({'t0': round(a, 3), 'tb': round(b, 3), 'lin': disp.split('|'), 'id': i})
for k in range(len(SUB)):
    nxt = SUB[k + 1]['t0'] if k + 1 < len(SUB) else TOTAL
    SUB[k]['t1'] = round(min(nxt, SUB[k]['tb'] + 0.55, E[SUB[k]['id']] + 0.3), 3) if k + 1 < len(SUB) else round(E['L20'] + 0.3, 3)
    if k + 1 < len(SUB) and nxt - SUB[k]['t1'] < 0.45:
        SUB[k]['t1'] = nxt

def ch(i, k, edge=0):
    return CHT[i][k][edge]

# ---------------------------------------------------------------- labios (apertura de boca por cuadro, por personaje)
def labios():
    n = int(TOTAL * FPS) + 2
    M = {'rosa': np.zeros(n), 'mateo': np.zeros(n), 'policia': np.zeros(n)}
    for ln in L:
        q = ln.get('quien')
        if not q:
            continue
        a, sr = sf.read(f"{BASE}/voz/{ln['id']}.wav", dtype='float32')
        hop = sr // FPS
        r = np.array([np.sqrt(np.mean(a[j:j + hop] ** 2) + 1e-12) for j in range(0, len(a) - hop, hop)])
        r = r / (r.max() + 1e-9)
        o = np.clip((r - 0.10) / 0.45, 0, 1)
        f0 = int(round(S[ln['id']] * FPS))
        M[q][f0:f0 + len(o)] = np.maximum(M[q][f0:f0 + len(o)], o[:n - f0])
    return {k: [round(float(x), 2) for x in v] for k, v in M.items()}

# ---------------------------------------------------------------- audio
def env_adsr(n, a, r):
    e = np.ones(n, dtype=np.float32)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na) if na else 1
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e

def nota(m):
    return 440.0 * 2 ** ((m - 69) / 12)

def piano(f, dur=2.2):
    n = int(dur * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) + 0.42 * np.sin(4 * np.pi * f * t) * np.exp(-t * 2.0) + 0.18 * np.sin(6 * np.pi * f * t) * np.exp(-t * 3.5))
    return (x * np.exp(-t * 2.1) * env_adsr(n, 0.004, 0.25)).astype(np.float32)

def cuerdas(freqs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; o = np.zeros(n, dtype=np.float32)
    for f in freqs:
        for det in (-0.08, 0.0, 0.07):
            ff = f * 2 ** (det / 12)
            vib = 1 + 0.003 * np.sin(2 * np.pi * 5.2 * t)
            o += (np.sin(2 * np.pi * ff * t * vib) + 0.3 * np.sin(4 * np.pi * ff * t * vib)).astype(np.float32)
    return o / (len(freqs) * 3) * env_adsr(n, 0.9, 0.9)

def musica():
    n = int(TOTAL * SR); o = np.zeros(n, dtype=np.float32)
    # La menor melancólico (Am F C G) → la ley y la salida, más luminoso (C G Am F)
    A = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    B = [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    cambio = S['L11'] - 0.4
    t = 0.0; k = 0; dur = 2.8
    while t < TOTAL:
        prog = A if t < cambio else B
        ch_ = prog[k % 4]
        st = cuerdas([nota(m) for m in ch_], dur + 0.9)
        i0 = int(t * SR); i1 = min(n, i0 + len(st)); o[i0:i1] += 0.42 * st[:i1 - i0]
        b = piano(nota(ch_[0] - 12), 3.0); i1 = min(n, i0 + len(b)); o[i0:i1] += 0.30 * b[:i1 - i0]
        arp = [ch_[0] + 12, ch_[1] + 12, ch_[2] + 12, ch_[1] + 12, ch_[0] + 24, ch_[2] + 12]
        for j, m in enumerate(arp):
            tt = t + j * dur / 6
            if tt >= TOTAL:
                break
            p = piano(nota(m), 1.8)
            i0b = int(tt * SR); i1b = min(n, i0b + len(p)); o[i0b:i1b] += 0.20 * p[:i1b - i0b]
        t += dur; k += 1
    o = np.convolve(o, np.ones(5) / 5, mode='same').astype(np.float32)
    fi = int(0.5 * SR); o[:fi] *= np.linspace(0, 1, fi); fo = int(1.4 * SR); o[-fo:] *= np.linspace(1, 0, fo)
    return o / (np.abs(o).max() + 1e-9)

rng = np.random.default_rng(29)
def ruido(n):
    return rng.standard_normal(n).astype(np.float32)

def lluvia_audio():
    n = int(TOTAL * SR)
    x = ruido(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    X *= (fr > 350) * np.exp(-((fr - 2600) / 3800) ** 2) / np.sqrt(np.maximum(fr, 80) / 80)
    x = np.fft.irfft(X, n).astype(np.float32)
    # gotas sueltas
    for k in range(int(TOTAL * 9)):
        i0 = int(rng.uniform(0, TOTAL - 0.05) * SR); m = int(0.012 * SR)
        x[i0:i0 + m] += ruido(m) * np.exp(-np.arange(m) / (0.002 * SR)) * 0.3
    return x / (np.abs(x).max() + 1e-9)

def fx_whoosh(d=0.45):
    n = int(d * SR); t = np.arange(n) / SR
    x = ruido(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-((fr - 1200) / 1000) ** 2); x = np.fft.irfft(X, n).astype(np.float32)
    return x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * t / d) ** 2 * 0.5

def fx_pop():
    d = 0.09; n = int(d * SR); t = np.arange(n) / SR
    f = 950 * np.exp(-t * 12); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 38)).astype(np.float32) * 0.5

def fx_ding():
    d = 1.1; n = int(d * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 1318.5 * t) + 0.45 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 4.2)).astype(np.float32) * 0.32

def fx_sello():
    d = 0.45; n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9) * 0.9 + ruido(n) * np.exp(-t * 70) * 0.5).astype(np.float32) * 0.6

def fx_tick():
    d = 0.05; n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 90)).astype(np.float32) * 0.35

def fx_vibra():
    o = np.zeros(int(1.1 * SR), dtype=np.float32)
    for k in range(1):
        i0 = int(k * 0.55 * SR); m = int(0.38 * SR); t = np.arange(m) / SR
        z = np.sign(np.sin(2 * np.pi * 165 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * t))
        o[i0:i0 + m] += (z * env_adsr(m, 0.01, 0.05) * 0.35).astype(np.float32)
    X = np.fft.rfft(o); fr = np.fft.rfftfreq(len(o), 1 / SR); X *= np.exp(-((fr) / 900) ** 2)
    return np.fft.irfft(X, len(o)).astype(np.float32) * 3

def fx_candado():
    o = np.zeros(int(0.35 * SR), dtype=np.float32)
    for k, f in enumerate((1800, 2600)):
        i = int(k * 0.09 * SR); m = int(0.06 * SR); t = np.arange(m) / SR
        o[i:i + m] += (np.sin(2 * np.pi * f * t) * np.exp(-t * 60)).astype(np.float32) * 0.4
    return o

def fx_boom():
    d = 1.6; n = int(d * SR); t = np.arange(n) / SR
    th = np.sin(2 * np.pi * (55 + 40 * np.exp(-t * 6)) * t) * np.exp(-t * 4.5)
    cr = ruido(n) * np.exp(-((t - 0.32) / 0.5) ** 2) * (np.abs(np.sin(2 * np.pi * 23 * t)) > 0.6)
    X = np.fft.rfft(cr); fr = np.fft.rfftfreq(n, 1 / SR); X *= (fr > 1800); cr = np.fft.irfft(X, n).astype(np.float32)
    o = (0.9 * th + 0.25 * cr / (np.abs(cr).max() + 1e-9)).astype(np.float32)
    X = np.fft.rfft(o); X *= np.exp(-(fr / 6000) ** 2); o = np.fft.irfft(X, n).astype(np.float32)
    return o / (np.abs(o).max() + 1e-9) * 0.5

def fx_sirena():
    d = 1.2; n = int(d * SR); t = np.arange(n) / SR
    f = 700 + 250 * np.sign(np.sin(2 * np.pi * 2.5 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * 0.18 * env_adsr(n, 0.05, 0.3)).astype(np.float32)

SFX = []
LLUVIA = []   # tramos (t0, t1, nivel) de ambiente de fiesta (fuegos lejanos)

def audio():
    n = int(TOTAL * SR)
    voz = np.zeros(n, dtype=np.float32)
    for ln in L:
        a, sr = sf.read(f"{BASE}/voz/{ln['id']}.wav", dtype='float32'); assert sr == SR
        g = 0.92 if ln.get('voz') == 'ef_dora' else 1.0
        i0 = int(S[ln['id']] * SR); voz[i0:i0 + len(a)] += g * a[:n - i0]
    m = musica()
    env = np.abs(voz); k = int(0.12 * SR)
    env = np.convolve(env, np.ones(k) / k, mode='same'); env = env / (env.max() + 1e-9)
    env = np.clip(env * 4, 0, 1)
    hop = int(0.01 * SR); e2 = env[::hop]
    from numpy.lib.stride_tricks import sliding_window_view
    w = 60; pad_ = np.pad(e2, (w // 2, w - w // 2 - 1), mode='edge'); e2 = sliding_window_view(pad_, w).max(axis=1)
    env = np.repeat(e2, hop)[:n]
    if len(env) < n:
        env = np.pad(env, (0, n - len(env)), mode='edge')
    env = np.convolve(env, np.ones(int(0.3 * SR)) / int(0.3 * SR), mode='same')
    gm = 0.15 - 0.085 * env
    # lluvia por tramos con fundidos de 0,35 s
    gl = np.zeros(n, dtype=np.float32)
    for (a, b, lv) in LLUVIA:
        i0, i1 = int(a * SR), int(b * SR); gl[i0:i1] = np.maximum(gl[i0:i1], lv)
    gl = np.convolve(gl, np.ones(int(0.35 * SR)) / int(0.35 * SR), mode='same').astype(np.float32)
    ll = lluvia_audio() * gl * (0.05 - 0.03 * env)   # rumor de calle muy bajo (la fiesta se oye con los fuegos)
    fx = np.zeros(n, dtype=np.float32)
    lib = {'whoosh': fx_whoosh, 'pop': fx_pop, 'ding': fx_ding, 'sello': fx_sello, 'tick': fx_tick, 'vibra': fx_vibra, 'candado': fx_candado, 'boom': fx_boom, 'sirena': fx_sirena}
    for ev in SFX:
        tt, tipo = ev[0], ev[1]; gain = ev[2] if len(ev) > 2 else 1.0
        s_ = lib[tipo]() * gain * (0.5 if tipo == 'vibra' else 1.0); i0 = int(max(0, tt) * SR); i1 = min(n, i0 + len(s_)); fx[i0:i1] += s_[:i1 - i0]
    gfx = 2.0 * (0.20 - 0.15 * env)
    mix = voz * 1.0 + m * gm + ll + fx * gfx
    mix /= max(1e-9, np.abs(mix).max()) / 0.9
    sf.write(f'{BASE}/mezcla_raw.wav', mix, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{BASE}/mezcla_raw.wav', '-af', 'alimiter=limit=0.7:level=false:attack=2:release=60,loudnorm=I=-13.4:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', f'{BASE}/mezcla.wav'], check=True)
    print('audio ok; voz termina en', E['L20'])

# ---------------------------------------------------------------- HTML
ELS = []
ACT = []

def el(id_, html_, style, tin, tout, ain='none', din=0.3, aout='none', dout=0.25, loop=None, kb=None, path=None, rot=0, z=1, parent='stage', cls='', keys=None):
    ELS.append(dict(id=id_, html=html_, style=style, tin=round(tin, 3), tout=round(tout, 3), ain=ain, din=din, aout=aout, dout=dout,
                    loop=loop, kb=kb, path=path, rot=rot, z=z, parent=parent, cls=cls, keys=keys))

def cam(id_, tin, tout, kb, z=1, orig=None, keys=None, top=0, alto=1920, parent='stage'):
    o = f'transform-origin:{orig};' if orig else ''
    el(id_, '__HIJOS__', f'left:0;top:{top}px;width:1080px;height:{alto}px;overflow:hidden;' + o, tin, tout, 'none', 0.1, 'none', 0.1, kb=kb, z=z, keys=keys, parent=parent)

def img(src, extra=''):
    return f'<img src="{IMG}/{src}" style="width:100%;height:100%;display:block;{extra}">'

def caja(cx, pies, alto):
    s = alto / 1010; w = 660 * s; top = pies - 1000 * s
    return f'left:{cx - w / 2:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{alto:.1f}px;'

def actor(id_, quien, expr, cx, pies, alto, t0, t1, parent, z=5, bi=8, bd=8, delante='', arriba='', mira=(0, 0), ain='none', path=None, seed=0.0):
    svg = DS.persona_svg(id_, quien, expr, bi, bd, delante=delante, arriba=arriba, mira=mira)
    el(id_, svg, caja(cx, pies, alto), t0, t1, ain, 0.3, 'none', 0.1, parent=parent, z=z, path=path)
    ACT.append({'id': id_, 'q': quien, 's': seed})

def char(cx, feet, h=900):
    w = h * 340 / 510; top = feet - 843.5 * h / 900
    return f'left:{cx - w / 2:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{h:.1f}px;'

def bandera(w=46):
    h = w * 2 / 3
    return (f'<span class="flag" style="width:{w}px;height:{h:.0f}px"><i style="background:#D91023"></i>'
            f'<i style="background:#fff"></i><i style="background:#D91023"></i></span>')

LOGO = f'{IMG}/logo_2x.png'
OK = '<svg viewBox="0 0 40 40" width="60%" height="60%"><path d="M8 21l8 8 16-18" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
XX = '<svg viewBox="0 0 40 40" width="55%" height="55%"><path d="M10 10l20 20M30 10L10 30" stroke="#fff" stroke-width="6" stroke-linecap="round"/></svg>'
WAICO = '<svg viewBox="0 0 64 64" width="72" height="72"><circle cx="32" cy="32" r="30" fill="#fff"/><path fill="#25D366" d="M32 12a20 20 0 0 0-17.3 30l-2.7 9.8 10-2.6A20 20 0 1 0 32 12zm0 36.4a16.3 16.3 0 0 1-8.3-2.3l-.6-.4-6 1.6 1.6-5.8-.4-.6A16.4 16.4 0 1 1 32 48.4zm9-12.2c-.5-.2-2.9-1.4-3.3-1.6s-.8-.2-1.1.2-1.3 1.6-1.5 2-.6.3-1.1.1a13.4 13.4 0 0 1-6.6-5.8c-.5-.9.5-.8 1.4-2.6a.9.9 0 0 0 0-.8c0-.2-1.1-2.6-1.5-3.6s-.8-.8-1.1-.8h-1a1.8 1.8 0 0 0-1.3.6 5.5 5.5 0 0 0-1.7 4.1 9.6 9.6 0 0 0 2 5.1 21.9 21.9 0 0 0 8.4 7.4c3.1 1.3 4.3 1.4 5.9 1.2a5 5 0 0 0 3.3-2.3 4.1 4.1 0 0 0 .3-2.3c-.1-.2-.4-.3-.9-.5z"/></svg>'
LOCK_C = '<svg viewBox="0 0 120 140" width="100%" height="100%"><path d="M30 62V40a30 30 0 0 1 60 0v22" fill="none" stroke="#FFD24A" stroke-width="14" stroke-linecap="round"/><rect x="12" y="60" width="96" height="74" rx="16" fill="#FFD24A"/><circle cx="60" cy="92" r="10" fill="#0F1D3A"/><rect x="55" y="96" width="10" height="20" rx="4" fill="#0F1D3A"/></svg>'

def cinta(texto):
    return f'<div class="cintat"><svg viewBox="0 0 760 120" preserveAspectRatio="none"><path d="M10 30 Q380 4 750 30 L726 62 L750 94 Q380 70 10 94 L34 62 Z" fill="#6B4423" stroke="#3B2414" stroke-width="5"/></svg><span>{texto}</span></div>'

def lluvia_el(id_, t0, t1, seed, z, cerca=False):
    tile = DS.lluvia_svg(seed, n=70 if cerca else 110, largo=64 if cerca else 40, op=0.6 if cerca else 0.42, ancho=4 if cerca else 2.5)
    el(id_, f'<div class="rain">{tile}{tile}{tile}</div>', 'left:0;top:-960px;width:1080px;height:2880px;', t0, t1, 'none', 0.1, 'none', 0.1,
       loop='rain2' if cerca else 'rain1', z=z)

def papel_grande():
    return ('<div class="papel"><div class="ph">TRATO</div><div class="pl"></div><div class="pl"></div><div class="pl c"></div>'
            '<div class="pt">Diez años de novios y luego la boda.</div><div class="pt">Si alguno se echa atrás, paga <b>S/&nbsp;20&nbsp;000</b>.</div>'
            '<div class="pf"><span>Rodrigo</span><span>Lucía</span></div></div>')

def papel_chico():
    return ('<div class="papel chico"><div class="ph">TRATO</div><div class="pl"></div><div class="pl c"></div>'
            '<div class="pt">Diez años de novios y luego la boda.</div><div class="pt">Si alguno se echa atrás, paga <b>S/&nbsp;20&nbsp;000</b>.</div>'
            '<div class="pf"><span>Rodrigo</span><span>Lucía</span></div></div>')

def telefono(inserto=False):
    if inserto:
        return ('<div class="tel"><div class="telnotch"></div><div class="telh"><div class="telav">R</div><div><b>Rodrigo</b><small>en línea</small></div></div>'
                '<div class="telchat"><div class="msg el">No me caso. No estoy listo.<i>21:47</i></div></div></div>')
    return ('<div class="tel"><div class="telnotch"></div><div class="telh"><div class="telav">R</div><div><b>Rodrigo</b><small>en línea</small></div></div>'
            '<div class="telchat"><div class="msg yo">¿Pasas a probarte el terno mañana? 😊<i>20:31 ✓✓</i></div>'
            '<div class="msg el" id="msgx">No me caso. No estoy listo.<i>21:47</i></div></div></div>')

def ley(id_, art, titulo, filas, pie=None):
    h = f'<div class="ley" id="{id_}"><div class="leyh">{art}</div><div class="leyt">{titulo}</div>'
    for k, (tx, marca) in enumerate(filas):
        if marca == 'n':
            h += f'<div class="lf" id="{id_}_f{k}"><div class="lfn">{k + 1}</div><div class="lfx">{tx}</div></div>'
            continue
        ic = OK if marca == 'ok' else (XX if marca == 'x' else '<b>→</b>')
        h += f'<div class="lf" id="{id_}_f{k}"><div class="lfn">{k + 1}</div><div class="lfx">{tx}</div><div class="lfm {marca}">{ic}</div></div>'
    if pie:
        h += f'<div class="leypie">{pie}</div>'
    return h + '</div>'

def escritorio():
    K = '#17161A'
    libros = ''.join(f'<rect x="{60 + k * 46}" y="{70 - (k % 2) * 14}" width="40" height="{90 + (k % 2) * 14}" rx="4" fill="{c}" stroke="{K}" stroke-width="5"/>'
                     for k, c in enumerate(('#A8202E', '#2F6B4F', '#C9A040', '#3B5B8C')))
    return (f'<svg viewBox="0 0 1080 420" width="100%" height="100%">'
            f'<rect x="-10" y="150" width="1100" height="40" rx="8" fill="#8A5A3B" stroke="{K}" stroke-width="8"/>'
            f'<rect x="-10" y="186" width="1100" height="350" fill="#6A432C" stroke="{K}" stroke-width="8"/>'
            f'<rect x="300" y="210" width="480" height="120" rx="12" fill="#0F1D3A" stroke="#C9A040" stroke-width="6"/>'
            f'<text x="540" y="262" font-family="Poppins" font-weight="700" font-size="34" text-anchor="middle" fill="#FFD24A">Estudio Jurídico</text>'
            f'<text x="540" y="306" font-family="Poppins" font-weight="700" font-size="30" text-anchor="middle" fill="#FFFFFF">Aspillaga &amp; Asociados</text>'
            f'{libros}'
            f'</svg>')

def whatsapp():
    wa = '<svg viewBox="0 0 64 64" width="70" height="70"><circle cx="32" cy="32" r="30" fill="#25D366"/><path fill="#fff" d="M32 12a20 20 0 0 0-17.3 30l-2.7 9.8 10-2.6A20 20 0 1 0 32 12zm0 36.4a16.3 16.3 0 0 1-8.3-2.3l-.6-.4-6 1.6 1.6-5.8-.4-.6A16.4 16.4 0 1 1 32 48.4zm9-12.2c-.5-.2-2.9-1.4-3.3-1.6s-.8-.2-1.1.2-1.3 1.6-1.5 2-.6.3-1.1.1a13.4 13.4 0 0 1-6.6-5.8c-.5-.9.5-.8 1.4-2.6a.9.9 0 0 0 0-.8c0-.2-1.1-2.6-1.5-3.6s-.8-.8-1.1-.8h-1a1.8 1.8 0 0 0-1.3.6 5.5 5.5 0 0 0-1.7 4.1 9.6 9.6 0 0 0 2 5.1 21.9 21.9 0 0 0 8.4 7.4c3.1 1.3 4.3 1.4 5.9 1.2a5 5 0 0 0 3.3-2.3 4.1 4.1 0 0 0 .3-2.3c-.1-.2-.4-.3-.9-.5z"/></svg>'
    return f'''<div class="wa"><div class="wah">{wa}<span>Escríbenos por WhatsApp</span></div>
<div class="wanum"><span id="g1">942</span><span id="g2">437</span><span id="g3">464</span></div>
<div class="wamail">Equipo de abogados</div>
<div class="waperu vacio"></div></div>'''

def cta():
    return f"""<div class="wa cta"><div class="ctah">GUARDA ESTE VIDEO</div>
<div class="ctarow"><div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M12 6h24a2 2 0 0 1 2 2v34l-14-9-14 9V8a2 2 0 0 1 2-2z" fill="#FFD24A"/></svg><span>Guárdalo</span></div>
<div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M4 22L44 6 34 44 24 30z" fill="#25D366"/><path d="M24 30l20-24-26 20z" fill="#1A9E4B"/></svg><span>Envíaselo a quien sale en Año Nuevo</span></div></div>
<div class="ctanum">WhatsApp 942&nbsp;437&nbsp;464 · Atendemos en todo el Perú {bandera(40)}</div></div>"""

# íconos planos (sin emojis)
ICO_RELOJ = '<svg viewBox="0 0 64 64" width="64" height="64"><circle cx="32" cy="34" r="25" fill="#fff" stroke="#B3192B" stroke-width="7"/><path d="M32 20v15l10 6" stroke="#B3192B" stroke-width="6" fill="none" stroke-linecap="round"/><rect x="24" y="2" width="16" height="8" rx="3" fill="#B3192B"/></svg>'
ICO_MAZO = '<svg viewBox="0 0 200 200" width="100%" height="100%"><rect x="38" y="40" width="110" height="52" rx="12" transform="rotate(-35 93 66)" fill="#C9A040" stroke="#17161A" stroke-width="8"/><rect x="88" y="78" width="22" height="110" rx="8" transform="rotate(-35 99 133)" fill="#8A5A3B" stroke="#17161A" stroke-width="7"/><rect x="20" y="168" width="120" height="22" rx="8" fill="#6B4A2E" stroke="#17161A" stroke-width="7"/></svg>'

def fuegos(pre, t0, t1, parent, lista, z=2):
    for k, (cx, cy, tam, col) in enumerate(lista):
        el(f'{pre}_fw{k}', DS.fuego_svg(col, seed=k + len(pre)), f'left:{cx - tam / 2:.0f}px;top:{cy - tam / 2:.0f}px;width:{tam}px;height:{tam}px;',
           t0, t1, 'none', 0.1, 'none', 0.1, loop=f'fw{(k + len(pre)) % 6}', parent=parent, z=z)

def full():
    return 'left:0;top:0;width:1080px;height:1920px;'

def svgbox(inner, vb):
    return f'<svg viewBox="{vb}" width="100%" height="100%" style="overflow:visible">{inner}</svg>'

def documento_hc():
    return ('<div class="papel doc"><div class="ph">HÁBEAS CORPUS</div><div class="pl"></div><div class="pl"></div><div class="pl c"></div>'
            '<div class="pt">A favor de mi hijo, llevado a la comisaría para identificarlo.</div>'
            '<div class="pt">Pido que se verifique dónde está y por qué lo retienen.</div>'
            '<div class="pf"><span>La madre</span><span></span></div></div>')

CNTS = []
CORTES = []

def construir():
    ELS.clear(); SFX.clear(); CNTS.clear(); ACT.clear(); LLUVIA.clear(); CORTES.clear()
    fin = TOTAL
    PIE = 1700
    t_cierre = S['L18'] - 0.16
    # ---------- fijos: etiqueta (bajo la barra de la app) y franja discreta
    el('ilu', '<div class="ilu">Historia ilustrativa</div>', 'left:36px;top:352px;width:400px;height:46px;', COVER, S['L02'] - 0.12, 'fade', 0.3, 'none', 0.1, parent='root', z=60)
    el('iluB', '<div class="ilu">Historia ilustrativa</div>', 'left:36px;top:560px;width:330px;height:46px;', S['L02'] - 0.12, S['L03'] - 0.12, 'none', 0.1, 'none', 0.1, parent='root', z=60)
    el('iluC', '<div class="ilu">Historia ilustrativa</div>', 'left:36px;top:352px;width:400px;height:46px;', S['L03'] - 0.12, S['L11'] - 0.3, 'none', 0.1, 'none', 0.1, parent='root', z=60)
    el('ilu2', '<div class="ilu">Historia ilustrativa</div>', 'left:36px;top:352px;width:400px;height:46px;', S['L16'] - 0.12, S['L17b'] - 0.12, 'fade', 0.3, 'none', 0.1, parent='root', z=60)
    el('iluK', '<div class="ilu">Historia ilustrativa</div>', 'left:36px;top:566px;width:330px;height:46px;', S['L17b'] - 0.12, t_cierre, 'none', 0.1, 'none', 0.1, parent='root', z=60)
    el('marca', f'<div class="mk2"><img src="{LOGO}"><div><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(30)}</span></div></div>',
       'left:0;top:1790px;width:1080px;height:130px;', COVER, t_cierre, 'none', 0.1, 'none', 0.1, parent='root', z=55)

    # ---------- A1: gancho — la comisaría de madrugada, Rosa sin saber de su hijo
    a0 = COVER; a1 = ch('L01', 2) - 0.04
    cam('camA', a0, a1, [a0, a1, 1.0, 1.08, 0, 0, 0, 0], orig='540px 1150px')
    el('A_bg', img('bg_comisaria.png'), full(), a0, a1, parent='camA', z=1)
    fuegos('A', a0, a1, 'camA', [(210, 330, 300, '#F5C84C'), (840, 260, 330, '#FF6B6B'), (560, 470, 240, '#6EE7F0')])
    px, py = DS.mano('d', -24)
    actor('A_ro', 'rosa', 'triste', 540, PIE, 980, a0, a1, 'camA', z=6, bd=-24, bi=-10, delante=DS.celular(px, py - 30, 1.3), mira=(0, 6), seed=0.3)
    el('A_tag', '<div class="guarda">GUARDA ESTE VIDEO</div>', 'left:190px;top:240px;width:700px;height:100px;', a0, S['L02'] - 0.1, 'pop', 0.3, 'none', 0.1, parent='root', z=58)
    SFX.extend([(T0, 'pop', 0.8), (a0 + 0.3, 'boom', 0.55), (a0 + 1.9, 'boom', 0.4)])
    LLUVIA.append((a0, a1, 0.6))

    # ---------- A2: primer plano — ¿dónde está mi hijo?
    b0 = a1; b1 = S['L02'] - 0.12; CORTES.append(b0)
    cam('camA2', b0, b1, [b0, b1, 1.04, 1.12, 0, 0, 0, 0], orig='540px 900px')
    el('A2_bg', img('bg_comisaria_sin.png', 'transform:scale(1.45);transform-origin:50% 62%'), full(), b0, b1, parent='camA2', z=1)
    actor('A2_ro', 'rosa', 'triste', 540, 2310, 1860, b0, b1, 'camA2', bd=-24, bi=-18, delante=DS.celular(px, py - 30, 1.5), mira=(0, 8), seed=0.6)
    t_x = ch('L01', 2) + 0.25
    el('A2_x', '<div class="sellito2">¿DÓNDE ESTÁ MI HIJO?</div>', 'left:110px;top:420px;width:860px;height:120px;', t_x, b1, 'stamp', 0.28, 'none', 0.1, z=9)
    SFX.extend([(b0, 'whoosh', 0.5), (t_x, 'sello', 0.6)])
    LLUVIA.append((b0, b1, 0.4))

    # ---------- B: la promesa (candado) — Rosa decidida frente al juzgado
    c0 = b1; c1 = S['L03'] - 0.12; CORTES.append(c0)
    cam('camB', c0, c1, [c0, c1, 1.0, 1.07, 0, 0, 0, 0], orig='540px 900px')
    el('B_bg', img('bg_juzgado_noche.png', 'transform:scale(1.35);transform-origin:50% 55%'), full(), c0, c1, parent='camB', z=1)
    actor('B_ro', 'rosa', 'decidida', 540, 2340, 1820, c0, c1, 'camB', bd=-14, bi=-16, mira=(0, -4), seed=0.2)
    t_lk = S['L02'] + 1.3
    el('B_lock', f'<div class="lockh2"><div class="lki">{LOCK_C}</div><div>Al final te digo<br><b>qué hizo</b></div></div>', 'left:220px;top:240px;width:640px;height:140px;', t_lk, c1, 'pop', 0.3, 'none', 0.1, z=9)
    SFX.extend([(c0, 'whoosh', 0.45), (t_lk, 'candado', 0.9)])

    # ---------- C: Año Nuevo en casa — «corre por el hielo»
    d0 = c1; dm = S['L04'] - 0.1; d1 = S['L04'] + 1.25; CORTES.extend([d0, dm, d1])
    el('C_cinta', '<div class="larga">' + cinta('Miércoles 31 de diciembre de 2025 · 11:40 p.&nbsp;m.') + '</div>', 'left:40px;top:236px;width:1000px;height:110px;', d0, d0 + 2.6, 'unfold', 0.35, 'fade', 0.3, parent='root', z=58)
    cam('camC', d0, dm, [d0, dm, 1.0, 1.05, 0, 0, 0, 0], orig='540px 1200px')
    el('C_bg', img('bg_sala.png'), full(), d0, dm, parent='camC', z=1)
    fuegos('C', d0, dm, 'camC', [(200, 450, 170, '#F5C84C'), (400, 520, 150, '#C084FC')])
    actor('C_ro', 'rosa', 'feliz', 290, PIE, 1000, d0, dm, 'camC', z=6, bd=-20, bi=6, mira=(10, 0), seed=0.9)
    actor('C_ma', 'mateo', 'feliz', 790, PIE, 1060, d0, dm, 'camC', z=5, bd=6, bi=-14, mira=(-10, 0), seed=1.4)
    el('C_mesa', DS.mesa_ano_nuevo_svg(), 'left:0;top:1450px;width:1080px;height:420px;', d0, dm, parent='camC', z=8)
    el('C_dni', svgbox(DS.dni(85, 54, 1.0, -6), '0 0 170 108'), 'left:470px;top:1470px;width:150px;height:96px;', d0, dm, parent='camC', z=9)
    el('C_nom', '<div class="nom rosa">ROSA</div>', 'left:150px;top:520px;width:280px;height:70px;', S['L03'] + 0.05, dm, 'pop', 0.25, 'none', 0.1, parent='camC', z=12)
    SFX.extend([(d0 + 0.5, 'boom', 0.3)])
    # C2: Mateo, primer plano
    cam('camC2', dm, d1, [dm, d1, 1.0, 1.05, 0, 0, 0, 0], orig='540px 900px')
    el('C2_bg', img('bg_sala.png', 'transform:scale(1.6);transform-origin:0% 55%'), full(), dm, d1, parent='camC2', z=1)
    actor('C2_ma', 'mateo', 'feliz', 560, 2360, 1860, dm, d1, 'camC2', bd=-14, bi=8, mira=(-6, -2), seed=0.5)
    el('C2_nom', '<div class="nom mateo">MATEO</div>', 'left:640px;top:600px;width:300px;height:70px;', dm + 0.05, d1, 'pop', 0.25, 'none', 0.1, z=12)
    # C3: inserto — el DNI se quedó en la mesa
    d2 = S['L05'] - 0.12
    cam('camC3', d1, d2, [d1, d2, 1.0, 1.1, 0, 0, 0, 0], orig='540px 900px')
    el('C3_bg', '<div class="mesa_bg amarilla"></div>', full(), d1, d2, parent='camC3', z=1)
    el('C3_dni', svgbox(DS.dni(85, 54, 1.0, -6), '0 0 170 108'), 'left:200px;top:560px;width:680px;height:432px;', d1, d2, parent='camC3', z=3)
    el('C3_x', '<div class="sellito2">¡SE QUEDÓ SU DNI!</div>', 'left:150px;top:1080px;width:780px;height:120px;', d1 + 0.2, d2, 'stamp', 0.28, 'none', 0.1, z=9)
    SFX.extend([(d1, 'whoosh', 0.4), (d1 + 0.2, 'sello', 0.6)])
    LLUVIA.append((d0, d2, 0.15))

    # ---------- D: la calle — la patrulla le pide el DNI
    e0 = d2; e1 = S['L06'] - 0.1; CORTES.append(e0)
    el('D_cinta', '<div class="larga">' + cinta('11:50 p.&nbsp;m. · a dos cuadras') + '</div>', 'left:140px;top:236px;width:800px;height:110px;', e0, e0 + 2.2, 'unfold', 0.35, 'fade', 0.3, parent='root', z=58)
    cam('camD', e0, e1, [e0, e1, 1.0, 1.05, 0, 0, 0, 0], orig='540px 1200px')
    el('D_bg', img('bg_calle.png'), full(), e0, e1, parent='camD', z=1)
    fuegos('D', e0, e1, 'camD', [(250, 300, 280, '#FF6B6B'), (800, 240, 300, '#F5C84C'), (520, 430, 220, '#7CF29A')])
    el('D_car', DS.patrullero_svg(), 'left:-90px;top:1330px;width:620px;height:290px;', e0, e1, parent='camD', z=4)
    el('D_l1', '<div class="luzr"></div>', 'left:186px;top:1373px;width:55px;height:22px;', e0, e1, loop='blinkA', parent='camD', z=5)
    el('D_l2', '<div class="luza"></div>', 'left:241px;top:1373px;width:55px;height:22px;', e0, e1, loop='blinkB', parent='camD', z=5)
    actor('D_po', 'policia', 'serio', 470, PIE, 1040, e0, e1, 'camD', z=6, bd=-40, bi=6, mira=(10, 0), seed=0.7)
    hx, hy = DS.mano('d', 8)
    actor('D_ma', 'mateo', 'nervioso', 820, PIE, 1000, e0, e1, 'camD', z=6, bd=8, bi=6, delante=DS.bolsa_hielo(hx, hy + 40, 1.3), mira=(-12, 0), seed=1.1)
    t_sd = ch('L05', 1) - 0.02
    el('D_x', '<div class="sellito2">SIN DNI</div>', 'left:620px;top:560px;width:400px;height:120px;', t_sd, e1, 'stamp', 0.28, 'none', 0.1, z=9)
    SFX.extend([(e0, 'whoosh', 0.45), (e0 + 0.15, 'sirena', 0.5), (t_sd, 'sello', 0.5), (e0 + 1.2, 'boom', 0.3)])
    LLUVIA.append((e0, e1, 0.6))

    # ---------- E: Mateo, primer plano — «lo dejé en mi casa, jefe»
    f0 = e1; f1 = S['L07'] - 0.1; CORTES.append(f0)
    cam('camE', f0, f1, [f0, f1, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('E_bg', img('bg_calle_sin.png', 'transform:scale(1.45);transform-origin:80% 60%'), full(), f0, f1, parent='camE', z=1)
    actor('E_ma', 'mateo', 'nervioso', 520, 2360, 1860, f0, f1, 'camE', bd=8, bi=-16, delante=DS.bolsa_hielo(hx, hy + 40, 1.3), mira=(-14, 0), seed=0.4)
    LLUVIA.append((f0, f1, 0.6))

    # ---------- F: el policía, primer plano — «súbete»
    g0 = f1; g1 = S['L08'] - 0.12; CORTES.append(g0)
    cam('camF', g0, g1, [g0, g1, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('F_bg', img('bg_calle_sin.png', 'transform:scale(1.45);transform-origin:25% 60%'), full(), g0, g1, parent='camF', z=1)
    actor('F_po', 'policia', 'serio', 540, 2360, 1860, g0, g1, 'camF', bd=-30, bi=-12, mira=(8, 0), seed=0.2)
    el('F_gr', '<div class="glowr"></div>', full(), g0, g1, loop='blinkA', parent='camF', z=8)
    el('F_gb', '<div class="glowb"></div>', full(), g0, g1, loop='blinkB', parent='camF', z=8)
    el('F_nom', '<div class="nom poli">POLICÍA</div>', 'left:620px;top:600px;width:320px;height:70px;', g0 + 0.05, g1, 'pop', 0.25, 'none', 0.1, z=12)
    LLUVIA.append((g0, g1, 0.6))

    # ---------- G: 1:30 a. m. — Rosa llama y no contesta
    h0 = g1; h1 = S['L09'] - 0.12; CORTES.append(h0)
    el('G_cinta', '<div class="larga">' + cinta('Jueves 1 de enero de 2026 · 1:30 a.&nbsp;m.') + '</div>', 'left:60px;top:236px;width:960px;height:110px;', h0, h0 + 2.2, 'unfold', 0.35, 'fade', 0.3, parent='root', z=58)
    cam('camG', h0, h1, [h0, h1, 1.02, 1.1, 0, 0, 0, 0], orig='540px 900px')
    el('G_bg', img('bg_sala.png', 'transform:scale(1.6);transform-origin:0% 55%'), full(), h0, h1, parent='camG', z=1)
    fuegos('G', h0, h1, 'camG', [(300, 620, 220, '#F5C84C'), (640, 560, 200, '#FF6B6B')])
    qx, qy = DS.mano('d', -30)
    actor('G_ro', 'rosa', 'nervioso', 540, 2360, 1840, h0, h1, 'camG', bd=-30, bi=-14, delante=DS.celular(qx + 6, qy - 92, 1.6), mira=(14, 10), seed=0.5)
    t_nc = S['L08'] + 0.5
    el('G_nc', '<div class="chipm">NO CONTESTA</div>', 'left:250px;top:420px;width:580px;height:110px;', t_nc, h1, 'pop', 0.3, 'none', 0.1, z=12)
    SFX.extend([(h0 + 0.1, 'vibra', 0.4), (t_nc, 'pop', 0.8)])

    # ---------- H: 4:10 a. m. — en la comisaría nadie le dice nada
    i0 = h1; im = S['L10'] - 0.1; i1 = S['L11'] - 0.12; CORTES.extend([i0, im])
    el('H_cinta', '<div class="larga">' + cinta('4:10 a.&nbsp;m. · en la comisaría') + '</div>', 'left:140px;top:236px;width:800px;height:110px;', i0, i0 + 2.2, 'unfold', 0.35, 'fade', 0.3, parent='root', z=58)
    cam('camH', i0, im, [i0, im, 1.0, 1.05, 0, 0, 0, 0], orig='540px 1100px')
    el('H_bg', img('bg_comisaria_int.png'), full(), i0, im, parent='camH', z=1)
    actor('H_po', 'policia', 'serio', 800, 1760, 1000, i0, im, 'camH', z=4, bd=6, bi=-20, mira=(-10, 0), seed=0.3)
    el('H_mos', DS.mostrador_svg(), 'left:470px;top:1180px;width:620px;height:520px;', i0, im, parent='camH', z=6)
    actor('H_ro', 'rosa', 'triste', 290, PIE, 1000, i0, im, 'camH', z=8, bd=40, bi=-10, mira=(12, -2), seed=0.8)
    t_c = S['L09'] + 1.0
    el('H_cnt', f'<div class="chipm reloj">{ICO_RELOJ}<span>4 h 20 min desde que se lo llevaron</span></div>', 'left:90px;top:420px;width:900px;height:110px;', t_c, i1, 'pop', 0.3, 'none', 0.1, parent='root', z=57)
    SFX.extend([(i0, 'whoosh', 0.45), (t_c, 'pop', 0.8)])
    # H2: primer plano del policía tras el mostrador — «no hay información»
    cam('camH2', im, i1, [im, i1, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('H2_bg', img('bg_comisaria_int_sin.png', 'transform:scale(1.4);transform-origin:80% 65%'), full(), im, i1, parent='camH2', z=1)
    actor('H2_po', 'policia', 'serio', 540, 2410, 1860, im, i1, 'camH2', z=4, bd=6, bi=-24, mira=(-6, 0), seed=0.6)
    el('H2_mos', DS.mostrador_svg(), 'left:-60px;top:1250px;width:1200px;height:1006px;', im, i1, parent='camH2', z=6)

    # ---------- I: lo que dice la ley (Estudio) con insertos del drama cada 2–3 s
    k0 = i1; kH = S['L16'] - 0.12; CORTES.append(k0)
    SFX.append((k0 - 0.15, 'whoosh', 0.7))
    el('I_tag', '<div class="guarda azul">LO QUE DICE LA LEY</div>', 'left:190px;top:240px;width:700px;height:100px;', k0, kH, 'down', 0.35, 'none', 0.1, parent='root', z=58)

    def estudio(pre, t0, t1, z0, z1, carta):
        cam(pre, t0, t1, [t0, t1, min(z0, 1.02), min(z1, 1.02), 0, 0, 0, 0], orig='540px 900px')
        el(pre + '_bg', img('bg_estudio.png'), full(), t0, t1, parent=pre, z=1)
        el(pre + '_pl', f'<div class="placa2"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:36px;top:400px;width:430px;height:190px;', t0, t1, parent=pre, z=3)
        el(pre + '_fr', img('Francisco_terno_azul.png'), char(250, 1196, 640), t0, t1, 'none', 0.1, 'none', 0.1, loop='breath', parent=pre, z=5)
        el(pre + '_es', escritorio(), 'left:0;top:1400px;width:1080px;height:420px;', t0, t1, parent=pre, z=7)
        el(pre + '_c', carta, 'left:486px;top:400px;width:520px;height:860px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=pre, z=6)

    def franja(id_, texto, t0, t1):
        el(id_, f'<div class="franja">{texto}</div>', 'left:60px;top:410px;width:960px;height:120px;', t0, t1, 'down', 0.3, 'none', 0.1, parent='root', z=57)

    # I1: la historia sigue en la comisaría mientras entra «Lo que dice la ley» (J1)
    p0 = k0; p1 = ch('L11', 1) - 0.05
    cam('camI1', p0, p1, [p0, p1, 1.0, 1.04, 0, 0, 0, 0], orig='540px 1100px')
    el('I1_bg', img('bg_comisaria_int.png'), full(), p0, p1, parent='camI1', z=1)
    actor('I1_po', 'policia', 'serio', 800, 1760, 1000, p0, p1, 'camI1', z=4, bd=6, bi=-20, mira=(-10, 0), seed=0.1)
    el('I1_mos', DS.mostrador_svg(), 'left:470px;top:1180px;width:620px;height:520px;', p0, p1, parent='camI1', z=6)
    actor('I1_ro', 'rosa', 'decidida', 290, PIE, 1000, p0, p1, 'camI1', z=8, bd=8, bi=-10, mira=(12, -2), seed=0.3)
    # inserto: la patrulla (si no puedes identificarte)
    p2 = ch('L11', 2) - 0.05; CORTES.append(p1)
    cam('camIi1', p1, p2, [p1, p2, 1.0, 1.06, 0, 0, 0, 0], orig='540px 1200px')
    el('Ii1_bg', img('bg_calle.png'), full(), p1, p2, parent='camIi1', z=1)
    el('Ii1_car', DS.patrullero_svg(), 'left:-90px;top:1330px;width:620px;height:290px;', p1, p2, parent='camIi1', z=4)
    el('Ii1_l1', '<div class="luzr"></div>', 'left:186px;top:1373px;width:55px;height:22px;', p1, p2, loop='blinkA', parent='camIi1', z=5)
    el('Ii1_l2', '<div class="luza"></div>', 'left:241px;top:1373px;width:55px;height:22px;', p1, p2, loop='blinkB', parent='camIi1', z=5)
    actor('Ii1_po', 'policia', 'serio', 470, PIE, 1040, p1, p2, 'camIi1', z=6, bd=-40, bi=6, mira=(10, 0), seed=0.9)
    actor('Ii1_ma', 'mateo', 'nervioso', 820, PIE, 1000, p1, p2, 'camIi1', z=6, bd=8, bi=6, delante=DS.bolsa_hielo(hx, hy + 40, 1.3), mira=(-12, 0), seed=0.2)
    franja('Ii1_f', 'Si no puedes identificarte, <b>te pueden llevar</b>', p1, p2)
    LLUVIA.append((p1, p2, 0.4))
    # I1b: tarjeta del art. 205 — solo para identificarte
    p3 = S['L12'] - 0.1; CORTES.append(p2)
    c205a2 = ley('L205c', 'ART. 205 · CÓDIGO PROCESAL PENAL', 'Control de identidad', [('Deben darte facilidades para mostrar tu DNI', 'n'), ('Si no puedes identificarte, según el caso, pueden llevarte a la comisaría', 'n'), ('Solo para identificarte', 'n')])
    estudio('camI1b', p2, p3, 1.0, 1.04, c205a2)
    SFX.append((p2, 'pop', 0.9))
    # I2: art. 205.4 — 4 horas (tarjeta), el reloj (inserto), sin celda y familiar (tarjeta), Mateo pide llamar (inserto)
    q0 = p3; qA = S['L12'] + 1.75; q1 = ch('L12', 1) - 0.05; qB = ch('L12', 1) + 1.55; q2 = S['L13'] - 0.1; CORTES.extend([q0, qA, q1, qB])
    filas2 = [('Peruanos: máximo 4 horas desde la intervención', 'ok'), ('Sin celda ni junto a detenidos', 'ok'), ('Derecho a comunicarte con un familiar o con quien indiques', 'ok')]
    estudio('camI2', q0, qA, 1.0, 1.04, ley('L205b', 'ART. 205.4 · CÓDIGO PROCESAL PENAL', 'Si te llevan solo para identificarte…', filas2))
    SFX.append((q0, 'pop', 0.9))
    cam('camIi2a', qA, q1, [qA, q1, 1.0, 1.06, 0, 0, 0, 0], orig='540px 1100px')
    el('Ii2a_bg', img('bg_comisaria_int.png'), full(), qA, q1, parent='camIi2a', z=1)
    actor('Ii2a_ma', 'mateo', 'nervioso', 300, PIE, 1060, qA, q1, 'camIi2a', z=6, bd=6, bi=6, mira=(10, -4), seed=0.8)
    el('Ii2a_mos', DS.mostrador_svg(), 'left:470px;top:1180px;width:620px;height:520px;', qA, q1, parent='camIi2a', z=5)
    el('Ii2a_h', f'<div class="chipm reloj">{ICO_RELOJ}<span>11:50 p.&nbsp;m. → 3:50 a.&nbsp;m.: 4 horas</span></div>', 'left:90px;top:420px;width:900px;height:110px;', qA + 0.05, q1, 'pop', 0.3, 'none', 0.1, z=12)
    SFX.append((qA + 0.05, 'pop', 0.8))
    estudio('camI2b', q1, qB, 1.0, 1.04, ley('L205d', 'ART. 205.4 · CÓDIGO PROCESAL PENAL', 'Si te llevan solo para identificarte…', filas2))
    cam('camIi2', qB, q2, [qB, q2, 1.0, 1.06, 0, 0, 0, 0], orig='540px 1100px')
    el('Ii2_bg', img('bg_comisaria_int_sin.png'), full(), qB, q2, parent='camIi2', z=1)
    actor('Ii2_ma', 'mateo', 'nervioso', 300, PIE, 1060, qB, q2, 'camIi2', z=6, bd=-20, bi=6, mira=(10, -6), seed=0.6)
    el('Ii2_mos', DS.mostrador_svg(), 'left:470px;top:1180px;width:620px;height:520px;', qB, q2, parent='camIi2', z=5)
    el('Ii2_gl', '<div class="globo2">¿Puedo llamar a mi mamá?</div>', 'left:340px;top:600px;width:660px;height:110px;', qB + 0.1, q2, 'pop', 0.3, 'none', 0.1, parent='camIi2', z=9)
    franja('Ii2_f', '<b>Sin celda</b> y con derecho a comunicarse', qB, q2)
    SFX.append((qB + 0.1, 'pop', 0.7))
    # I3: art. 2.24 g — por escrito y sin demora, dónde está
    r0 = q2; r1 = S['L13'] + 1.9; CORTES.append(r0)
    c224 = ('<div class="ley"><div class="leyh">ART. 2.24 g · CONSTITUCIÓN</div><div class="icoley">'
            + svgbox('<rect x="40" y="10" width="90" height="118" rx="8" fill="#FFFDF6" stroke="#17161A" stroke-width="6"/>'
                     + ''.join(f'<rect x="54" y="{30 + 16 * k}" width="62" height="6" rx="3" fill="#9AA3AF"/>' for k in range(5))
                     + '<path d="M120 90 l22 -22 l10 10 l-22 22 Z" fill="#C9A040" stroke="#17161A" stroke-width="4"/>', '0 0 170 140') + '</div>'
            '<div class="leyt2">La autoridad debe decir, <b>por escrito y sin demora</b>, dónde está la persona detenida</div></div>')
    estudio('camI3', r0, r1, 1.0, 1.05, c224)
    SFX.append((r0, 'pop', 0.9))
    # inserto: Rosa pide por escrito dónde está su hijo
    r2 = S['L14'] - 0.1; CORTES.append(r1)
    cam('camIi3', r1, r2, [r1, r2, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('Ii3_bg', img('bg_comisaria_int_sin.png', 'transform:scale(1.4);transform-origin:20% 70%'), full(), r1, r2, parent='camIi3', z=1)
    wx, wy = DS.mano('d', 46)
    actor('Ii3_ro', 'rosa', 'decidida', 380, 2340, 1820, r1, r2, 'camIi3', bd=46, bi=-16, delante=DS.papel_trato(wx + 10, wy - 60, 1.35, titulo='SOLICITUD', fs=17), mira=(6, -2), seed=0.4)
    franja('Ii3_f', '<b>Por escrito</b> y sin demora', r1, r2)
    # I4: hábeas corpus — quién y cómo (tarjeta), Rosa con la carpeta (inserto), tarjeta otra vez
    s0 = r2; sA = ch('L14', 1) + 1.2; s2 = ch('L14', 2) - 0.05; s3 = S['L15'] - 0.1; CORTES.extend([s0, sA, s2])
    filasHC = [('Cualquier persona, a favor del detenido', 'n'), ('Sin firma de abogado', 'ok'), ('Por escrito o de forma verbal', 'ok')]
    estudio('camI4', s0, sA, 1.0, 1.05, ley('LHC', 'ARTS. 2 Y 31 · NUEVO CÓDIGO PROCESAL CONSTITUCIONAL', 'El hábeas corpus lo puede presentar…', filasHC))
    SFX.append((s0, 'pop', 0.9))
    cam('camIi4', sA, s2, [sA, s2, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('Ii4_bg', img('bg_juzgado_noche_sin.png', 'transform:scale(1.35);transform-origin:50% 55%'), full(), sA, s2, parent='camIi4', z=1)
    fx_, fy_ = DS.mano('d', -60)
    actor('Ii4_ro', 'rosa', 'decidida', 540, 2340, 1820, sA, s2, 'camIi4', bd=-60, bi=-16, delante=DS.carpeta(fx_ - 40, fy_ - 120, 'HÁBEAS', 17, 'CORPUS'), mira=(0, 0), seed=0.7)
    franja('Ii4_f', 'Un <b>hábeas corpus</b> a su favor', sA, s2)
    estudio('camI4b', s2, s3, 1.0, 1.04, ley('LHC2', 'ARTS. 2 Y 31 · NUEVO CÓDIGO PROCESAL CONSTITUCIONAL', 'El hábeas corpus lo puede presentar…', filasHC))
    # I5: art. 34 (tarjeta) y el juzgado de noche (inserto)
    u0 = s3; uA = S['L15'] + 1.9; CORTES.extend([u0, uA])
    c34 = ('<div class="ley"><div class="leyh">ART. 34 · NUEVO CÓDIGO PROCESAL CONSTITUCIONAL</div><div class="mazo chico">' + ICO_MAZO + '</div>'
           '<div class="leyt2">Ante una detención arbitraria, el juez resuelve <b>de inmediato</b></div><div class="leyp2">Y puede ir al lugar donde lo tienen</div></div>')
    estudio('camI5', u0, uA, 1.0, 1.05, c34)
    SFX.append((u0, 'pop', 0.9))
    cam('camIi5', uA, kH, [uA, kH, 1.0, 1.05, 0, 0, 0, 0], orig='540px 700px')
    el('Ii5_bg', img('bg_juzgado_noche.png'), full(), uA, kH, parent='camIi5', z=1)
    franja('Ii5_f', 'El juez resuelve <b>de inmediato</b>', uA, kH)
    FILAS = {'L205c_f0': p2 - 0.6, 'L205c_f1': p2 - 0.5, 'L205c_f2': ch('L11', 2) + 0.25,
             'L205b_f0': S['L12'] + 1.3, 'L205d_f0': q1 - 0.6, 'L205d_f1': q1 + 0.12, 'L205d_f2': ch('L12', 1) + 0.9,
             'LHC_f0': ch('L14', 1) + 0.1, 'LHC2_f0': s2 - 0.5, 'LHC2_f1': ch('L14', 2) + 0.1, 'LHC2_f2': ch('L14', 2) + 1.25}
    for idf, tt in FILAS.items():
        if tt > k0 + 0.2:
            SFX.append((tt, 'tick', 1.0))

    # ---------- J: esa misma madrugada — el hábeas corpus
    m0 = kH; mD = ch('L16', 1) - 0.05; mE = ch('L16', 2) - 0.05; m1 = S['L17'] - 0.12; CORTES.extend([m0, mD, mE])
    el('J_cinta', '<div class="larga">' + cinta('Esa misma madrugada…') + '</div>', 'left:140px;top:236px;width:800px;height:110px;', m0, m0 + 2.2, 'unfold', 0.35, 'fade', 0.3, parent='root', z=58)
    cam('camJ1', m0, mD, [m0, mD, 1.0, 1.03, 0, 0, 0, 0], orig='540px 600px')
    el('J_bg', img('bg_juzgado_noche.png', 'transform:translateY(70px) scale(1.04);transform-origin:50% 0%'), full(), m0, mD, parent='camJ1', z=1)
    actor('J_ro', 'rosa', 'decidida', 540, 1760, 1000, m0, mD, 'camJ1', bd=-60, bi=-16, delante=DS.carpeta(fx_ - 40, fy_ - 120, 'HÁBEAS', 17, 'CORPUS'), mira=(0, 0), seed=0.2,
          path=[m0, m0 + 1.2, -420, 0, 0, 0])
    lst = ('<div class="lst2"><div class="lsth2">LO QUE HIZO ROSA</div>'
           '<div class="li2" id="li0"><i></i>Esa misma madrugada</div><div class="li2" id="li1"><i></i>Con ayuda legal</div>'
           '<div class="li2" id="li2"><i></i>Presentó un hábeas corpus</div></div>')
    el('J_lst', lst, 'left:70px;top:410px;width:940px;height:256px;', m0 + 0.1, mD, 'down', 0.35, 'none', 0.1, parent='root', z=56)
    LIS = [S['L16'] + 1.05, S['L16'] + 2.25, ch('L16', 1) + 0.3]
    for tt in LIS:
        SFX.append((tt, 'tick', 1.0))
    # inserto: el escrito presentado (sello de recepción)
    cam('camJ2', mD, mE, [mD, mE, 1.0, 1.06, 0, 0, 0, 0], orig='540px 800px')
    el('J2_bg', '<div class="mesa_bg"></div>', full(), mD, mE, parent='camJ2', z=1)
    el('J2_doc', documento_hc(), 'left:170px;top:380px;width:740px;height:820px;', mD, mE, 'none', 0.1, 'none', 0.1, parent='camJ2', z=3)
    t_st = mD + 0.45
    el('J2_st', '<div class="sellito2 verde chico">PRESENTADO</div>', 'left:470px;top:1080px;width:520px;height:130px;', t_st, mE, 'stamp', 0.28, 'none', 0.1, parent='camJ2', z=6)
    SFX.extend([(mD, 'whoosh', 0.45), (t_st, 'sello', 0.8)])
    # vuelta al juzgado: el juez decidirá
    cam('camJ3', mE, m1, [mE, m1, 1.0, 1.04, 0, 0, 0, 0], orig='540px 600px')
    el('J3_bg', img('bg_juzgado_noche.png', 'transform:translateY(70px) scale(1.04);transform-origin:50% 0%'), full(), mE, m1, parent='camJ3', z=1)
    actor('J3_ro', 'rosa', 'decidida', 540, 1760, 1000, mE, m1, 'camJ3', bd=-60, bi=-16, delante=DS.carpeta(fx_ - 40, fy_ - 120, 'HÁBEAS', 17, 'CORPUS'), mira=(0, 0), seed=0.5)
    el('J_juez', f'<div class="chipj"><span class="mz">{ICO_MAZO}</span>El juez decidirá</div>', 'left:220px;top:410px;width:640px;height:100px;', mE + 0.05, m1, 'pop', 0.3, 'none', 0.1, z=12)
    SFX.append((mE + 0.05, 'pop', 0.8))

    # ---------- K: amanecer — «no sabía dónde estaba mi hijo… pero sí sabía sus derechos» (dos encuadres)
    n0 = m1; nM = S['L17b'] - 0.12; n1 = t_cierre; CORTES.extend([n0, nM])
    cam('camK0', n0, nM, [n0, nM, 1.0, 1.05, 0, 0, 0, 0], orig='540px 1100px')
    el('K0_bg', img('bg_comisaria.png'), full(), n0, nM, parent='camK0', z=1)
    el('K0_am', '<div class="amanecer"></div>', full(), n0, nM, parent='camK0', z=2)
    actor('K0_ro', 'rosa', 'triste', 540, PIE, 1000, n0, nM, 'camK0', bd=-60, bi=-16, delante=DS.carpeta(fx_ - 40, fy_ - 120, 'HÁBEAS', 17, 'CORPUS'), mira=(0, 4), seed=0.9)
    cam('camK1', nM, n1, [nM, n1, 1.02, 1.08, 0, 0, 0, 0], orig='420px 900px')
    el('K1_bg', img('bg_comisaria_sin.png', 'transform:scale(1.45);transform-origin:50% 62%'), full(), nM, n1, parent='camK1', z=1)
    el('K1_am', '<div class="amanecer"></div>', full(), nM, n1, parent='camK1', z=2)
    actor('K1_ro', 'rosa', 'decidida', 540, 2280, 1820, nM, n1, 'camK1', bd=-60, bi=-16, delante=DS.carpeta(fx_ - 40, fy_ - 120, 'HÁBEAS', 17, 'CORPUS'), mira=(0, -2), seed=0.4)
    t_p = S['L17b'] + 0.55
    el('K0_pr', '<div class="sellito2 verde">SUS DERECHOS</div>', 'left:190px;top:404px;width:700px;height:130px;', t_p, n1, 'stamp', 0.28, 'none', 0.1, z=12)
    SFX.extend([(nM, 'whoosh', 0.35), (t_p, 'sello', 0.8)])

    # ---------- L: el Estudio (los 3 abogados al decir el nombre) y el WhatsApp
    o0 = t_cierre; CORTES.append(o0)
    el('J_bg2', '<div class="cierrebg"></div>', full(), o0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=20)
    SFX.append((o0 - 0.2, 'whoosh', 0.8))
    el('J_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:250px;width:700px;height:236px;', o0 + 0.1, fin, 'down', 0.45, 'none', 0.1, parent='root', z=22)
    n_1 = S['L19'] - 0.2; CORTES.append(n_1)
    cam('camJ', o0, n_1, [o0, n_1, 1.0, 1.05, 0, 0, 0, 0], z=21, orig='540px 1000px', parent='root')
    hG = 620
    for k, (nombre, cx) in enumerate((('Abogada_terno_guinda', 250), ('Francisco_terno_azul', 540), ('Abogado_terno_plomo', 830))):
        el(f'J_t{k}', img(f'{nombre}.png'), char(cx, 1166, hG), o0 + 0.12 * k, n_1, 'up', 0.35, 'none', 0.1, loop='breath', parent='camJ', z=6 if k == 1 else 5)
    el('J_chip', '<div class="chip azul" style="font-size:31px">Hábeas corpus · Detenciones · Defensa penal</div>', 'left:130px;top:500px;width:820px;height:74px;', ch('L18', 1) - 0.1, n_1, 'pop', 0.3, 'none', 0.1, parent='root', z=23)
    SFX.append((ch('L18', 1) - 0.1, 'pop', 0.9))
    hH = 380; piesH = 1262
    cam('camK', n_1, fin, [n_1, fin, 1.0, 1.03, 0, 0, 0, 0], z=21, orig='540px 1150px', parent='root')
    for k, (nombre, cx) in enumerate((('Abogada_terno_guinda', 330), ('Francisco_terno_azul', 540), ('Abogado_terno_plomo', 750))):
        el(f'K_t{k}', img(f'{nombre}.png'), char(cx, piesH, hH), n_1, fin, 'none', 0.1, 'none', 0.1, loop='breath', parent='camK', z=6 if k == 1 else 5)
    el('K_wa', whatsapp(), 'left:110px;top:510px;width:860px;height:322px;', n_1, S['L20'] - 0.2, 'pop', 0.4, 'none', 0.1, parent='root', z=24)
    el('K_peru2', f'<div class="waperu2">Atendemos en todo el Perú {bandera(44)}</div>', 'left:110px;top:760px;width:860px;height:56px;', ch('L19', 1) - 0.05, S['L20'] - 0.2, 'fade', 0.25, 'none', 0.1, parent='root', z=25)
    SFX.extend([(ch('L19', 1) - 0.1, 'ding', 0.4)])
    el('K_cta', cta(), 'left:110px;top:512px;width:860px;height:262px;', S['L20'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', parent='root', z=24)
    SFX.append((S['L20'] - 0.2, 'pop', 0.9))
    t_sig = E['L20'] - 0.55
    t_tap = min(t_sig + 1.1, fin - 0.6)
    el('K_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:806px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', parent='root', z=25)
    el('K_tap', '<div class="tap"></div>', 'left:666px;top:794px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, parent='root', z=26)
    el('K_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:806px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, parent='root', z=25)
    t_btn = E['L20'] + 0.36
    el('K_btn', f'<div class="wabtn">{WAICO}<b>942&nbsp;437&nbsp;464</b></div>', 'left:220px;top:1318px;width:640px;height:104px;', t_btn, fin, 'pop', 0.35, 'none', 0.1, loop='pulse', parent='root', z=46)
    el('K_mail', '<div class="mailf">Estudio Jurídico Aspillaga &amp; Asociados</div>','left:240px;top:1430px;width:600px;height:46px;', t_btn, fin, 'fade', 0.3, 'none', 0.1, parent='root', z=46)
    SFX.extend([(t_sig, 'pop', 0.8), (t_tap, 'pop', 0.9), (t_btn, 'ding', 0.18)])
    el('K_banda', '<div class="banda"></div>', 'left:0;top:1600px;width:1080px;height:320px;', o0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=45)
    el('K_mk', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1626px;width:1080px;height:96px;', o0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=46)
    el('K_info', '<div class="ref2">Información general; cada caso requiere evaluación</div>', 'left:40px;top:1500px;width:1000px;height:50px;', o0 + 0.3, fin, 'fade', 0.3, 'none', 0.1, parent='root', z=46)
    # el final funde con la portada: el video se repite sin salto
    el('Z_loop', f'<img src="{BASE}/portada.jpg" style="width:100%;height:100%;display:block">', full(), fin - 0.35, fin + 1, 'none', 0.1, 'none', 0.1, parent='root', z=90)
    global FILAS_T, LIS_T
    FILAS_T = FILAS; LIS_T = LIS


FILAS_T = {}; LIS_T = []
CSS = open(f'{BASE}/estilos_base.css').read() + open(f'{BASE}/drama.css').read()

JS = r'''
const E=__ELS__; const SUB=__SUB__; const CNTS=__CNT__; const WA=__WA__; const ACT=__ACT__; const MO=__MO__; const FIL=__FIL__; const LIS=__LIS__;
function cl(x,a,b){return Math.max(a,Math.min(b,x));}
function eo(x){x=cl(x,0,1);return 1-Math.pow(1-x,3);}
function eb(x){x=cl(x,0,1);const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2);}
function sm(x){x=cl(x,0,1);return x*x*(3-2*x);}
const byId={};
for(const e of E){e.n=document.getElementById(e.id);byId[e.id]=e;}
for(const a of ACT){a.e=byId[a.id];a.ojos=document.getElementById(a.id+'_ojos');a.bc=document.getElementById(a.id+'_bc');a.bo=document.getElementById(a.id+'_bo');a.cab=document.getElementById(a.id+'_cab');}
let subKey='';
function seek(t){
 for(const e of E){const n=e.n;
  if(!(t>=e.tin&&t<e.tout)){ if(n.style.visibility!=='hidden'){n.style.visibility='hidden';n.style.opacity='0';} continue;}
  let op=1,tx=0,ty=0,sc=1,sy=1,sxw=1;const pi=(t-e.tin)/e.din, po=(e.tout-t)/e.dout;
  switch(e.ain){case 'fade':op*=eo(pi);break;case 'up':op*=eo(pi);ty+=(1-eo(pi))*70;break;case 'down':op*=eo(pi);ty-=(1-eo(pi))*70;break;
   case 'left':op*=eo(pi);tx-=(1-eo(pi))*160;break;case 'right':op*=eo(pi);tx+=(1-eo(pi))*160;break;
   case 'pop':op*=eo(pi*1.6);sc*=0.55+0.45*eb(pi);break;case 'stamp':op*=eo(pi*2.2);sc*=1+(1-eo(pi))*1.1;break;
   case 'zoom':op*=eo(pi);sc*=0.85+0.15*eo(pi);break;case 'unfold':op*=eo(pi);sxw=Math.max(0.02,eo(pi));break;case 'punch':sc*=1+Math.sin(cl(pi,0,1)*Math.PI)*0.06;break;}
  if(e.aout==='fade')op*=eo(po);
  const tl=t-e.tin;
  if(e.loop==='breath')sc*=1+Math.sin(tl*2.1)*0.008;
  if(e.loop==='pulse')sc*=1+Math.sin(tl*4)*0.015;
  if(e.loop==='beat')sc*=1+Math.pow(Math.max(0,Math.sin(tl*7)),6)*0.08;
  if(e.loop==='rain1')ty+=(t*1100)%960;
  if(e.loop==='rain2')ty+=(t*1750)%960;
  if(e.loop&&e.loop.startsWith('fw')){const k=parseInt(e.loop.slice(2));const P=1.7+0.13*k;const p=((t+k*0.61)%P)/P;sc*=0.18+0.95*eo(p*1.25);op*=p<0.12?p/0.12:(p<0.62?1:Math.max(0,1-(p-0.62)/0.3));}
  if(e.loop==='blinkA')op*=(Math.floor(t*4)%2===0)?1:0.18;
  if(e.loop==='blinkB')op*=(Math.floor(t*4)%2===1)?1:0.18;
  if(e.loop==='vibra'){const v=(tl<0.42||(tl>0.55&&tl<0.97))?1:0;tx+=v*Math.sin(t*120)*7;}
  if(e.kb){const [a,b,s0,s1,x0,x1,y0,y1]=e.kb;const q=sm((t-a)/(b-a));sc*=s0+(s1-s0)*q;tx+=x0+(x1-x0)*q;ty+=y0+(y1-y0)*q;}
  if(e.keys){let g=null;for(const k of e.keys){if(t>=k[0]&&t<k[1]){g=k;break;}}if(!g){g=(t<e.keys[0][0])?e.keys[0]:e.keys[e.keys.length-1];}const [a,b,s0,s1,x0,x1,y0,y1]=g;const q=sm((t-a)/(b-a));sc*=s0+(s1-s0)*q;tx+=x0+(x1-x0)*q;ty+=y0+(y1-y0)*q;}
  if(e.path){const [a,b,x0,y0,x1,y1]=e.path;const p=cl((t-a)/(b-a),0,1);const q=1-Math.pow(1-p,2);tx+=x0+(x1-x0)*q;ty+=y0+(y1-y0)*q; if(p<1){ty+=-Math.abs(Math.sin(p*Math.PI*4))*14;}}
  n.style.visibility='visible';n.style.opacity=op.toFixed(3);
  n.style.transform='translate('+tx.toFixed(1)+'px,'+ty.toFixed(1)+'px) scale('+(sc*sxw).toFixed(4)+','+(sc*sy).toFixed(4)+') rotate('+(e.rot||0)+'deg)';
 }
 // personajes: boca con la voz, parpadeo y cabeza
 const f=Math.floor(t*30);
 for(const a of ACT){ if(!(t>=a.e.tin&&t<a.e.tout)) continue;
  const m=(MO[a.q]||[])[f]||0;
  if(m>0.06){a.bo.setAttribute('display','inline');a.bc.setAttribute('display','none');const s=(0.3+0.7*m).toFixed(2);a.bo.setAttribute('transform','translate(0 266) scale(1 '+s+') translate(0 -266)');}
  else{a.bo.setAttribute('display','none');a.bc.setAttribute('display','inline');}
  const ph=(t+a.s*2.3)%3.6; const bl=(ph<0.13)?0.12:1; a.ojos.setAttribute('transform','translate(0 205) scale(1 '+bl+') translate(0 -205)');
  const r=m>0.06?Math.sin(t*8.5)*1.8:Math.sin(t*1.2+a.s*3)*0.8; a.cab.setAttribute('transform','rotate('+r.toFixed(2)+' 0 330)');
 }
 // renglones de la ley: hueco gris numerado → se llena al decirlo
 for(const k in FIL){const n=document.getElementById(k); if(n){n.className='lf'+(t>=FIL[k]?' on':'');}}
 for(let i=0;i<LIS.length;i++){const n=document.getElementById('li'+i); if(n){n.className='li2'+(t>=LIS[i]?' on':'');}}
 // subtítulos (frase completa con «pop»)
 let s=null;for(const c of SUB){if(t>=c.t0&&t<c.t1){s=c;break;}}
 const box=document.getElementById('sub');
 if(!s){if(subKey!==''){box.innerHTML='';subKey='';}}
 else{const key=String(s.t0);
  if(key!==subKey){subKey=key;let h='';s.lin.forEach((l,i)=>{const cls=(s.lin.length>1&&i===1)?'b':'a';h+='<div class="sl2 '+cls+'"><span class="st">'+l+'</span><span class="sf">'+l+'</span></div>';});box.innerHTML='<div class="sw">'+h+'</div>';let mw=0;box.querySelectorAll('.sl2').forEach(x=>{mw=Math.max(mw,x.offsetWidth);});box.dataset.fit=String(Math.min(1,840/Math.max(1,mw)));}
  const p=(t-s.t0)/0.16; const sc=(0.72+0.28*eb(p))*parseFloat(box.dataset.fit||'1'); box.firstChild.style.transform='scale('+sc.toFixed(3)+')'; box.firstChild.style.opacity=eo(p*1.4).toFixed(3);}
 for(const C of CNTS){const c=document.getElementById(C[0]);if(!c)continue;const p=eo((t-C[1])/(C[2]-C[1]));const st=C[3]>=10000?100:(C[3]>=100?10:1);const v=Math.round(C[3]*p/st)*st;const sv=v>=1000?(Math.floor(v/1000)+'&nbsp;'+String(v%1000).padStart(3,'0')):String(v);c.innerHTML=C[4]+sv;}
 for(let i=0;i<3;i++){const g=document.getElementById('g'+(i+1));if(g){g.className=(t>=WA[i]&&t<WA[3])?'on':'';}}
 // el mensaje entra cuando se dice
 const mx=document.getElementById('msgx'); if(mx){mx.style.opacity=(t>=__TMSG__)?1:0; mx.style.transform='scale('+(t>=__TMSG__?(0.8+0.2*eb((t-__TMSG__)/0.25)):0.8)+')';}
}
window.seek=seek;
'''

def html_doc():
    construir()
    for sb in SUB:
        for c in CORTES:
            if sb['tb'] - 0.06 <= c < sb['t1']:
                sb['t1'] = round(c, 3)
    def render_el(e):
        inner = e['html']
        if inner == '__HIJOS__':
            inner = ''.join(render_el(c) for c in ELS if c['parent'] == e['id'])
        return f'<div id="{e["id"]}" class="e {e["cls"]}" style="{e["style"]}z-index:{e["z"]}">{inner}</div>'
    root = ''.join(render_el(e) for e in ELS if e['parent'] == 'root')
    stage = ''.join(render_el(e) for e in ELS if e['parent'] == 'stage')
    els = [{k: e[k] for k in ('id', 'tin', 'tout', 'ain', 'din', 'aout', 'dout', 'loop', 'kb', 'path', 'rot', 'keys')} for e in ELS]
    g = CHT['L19'][0]; sg = segmentos(f'{BASE}/voz/L19.wav')
    ons = [S['L19'] + a for a, b in sg if a >= (g[0] - S['L19']) - 0.05]
    wa = [S['L19'] + 1.50, S['L19'] + 2.66, S['L19'] + 3.72, S['L20'] - 0.2]
    js = (JS.replace('__ELS__', json.dumps(els)).replace('__SUB__', json.dumps(SUB, ensure_ascii=False)).replace('__CNT__', json.dumps(CNTS))
          .replace('__WA__', json.dumps(wa)).replace('__ACT__', json.dumps(ACT)).replace('__MO__', json.dumps(labios()))
          .replace('__FIL__', json.dumps(FILAS_T)).replace('__LIS__', json.dumps(LIS_T)).replace('__TMSG__', str(S['L08'] - 0.05)))
    doc = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root"><div id="stage">{stage}</div>{root}<div id="sub"></div></div>
<script>{js}</script></body></html>'''
    open(f'{BASE}/reel.html', 'w').write(doc)
    json.dump({'S': S, 'E': E, 'SFX': SFX, 'WA': wa}, open(f'{BASE}/tiempos.json', 'w'), indent=1)
    return doc

def capturar(ts, outdir, quality=92, workers=2):
    from playwright.sync_api import sync_playwright
    import threading
    os.makedirs(outdir, exist_ok=True)
    chunks = [ts[i::workers] for i in range(workers)]
    def run(lista):
        with sync_playwright() as p:
            b = p.chromium.launch(args=['--allow-file-access-from-files'])
            pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
            pg.goto(f'file://{BASE}/reel.html'); pg.wait_for_timeout(700)
            pg.evaluate('document.fonts.ready')
            for (k, tt) in lista:
                pg.evaluate(f'seek({tt})')
                pg.screenshot(path=f'{outdir}/{k:05d}.jpg', type='jpeg', quality=quality)
            b.close()
    th = [threading.Thread(target=run, args=(c,)) for c in chunks]
    [x.start() for x in th]; [x.join() for x in th]

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'audio':
        construir(); audio()
    elif cmd == 'html':
        html_doc(); print('html ok', len(ELS), 'elementos; fin voz', E['L20'])
    elif cmd == 'preview':
        html_doc()
        ts = [float(x) for x in sys.argv[2].split(',')]
        capturar([(k, t) for k, t in enumerate(ts)], f'{BASE}/prev', 85, workers=1)
        print('prev ok')
    elif cmd == 'frames':
        html_doc()
        n = int(TOTAL * FPS)
        ts = [(k, round((k + 0.5) / FPS, 4)) for k in range(int(COVER * FPS), n)]
        capturar(ts, f'{BASE}/frames', 92, workers=int(sys.argv[2]) if len(sys.argv) > 2 else 2)
        print('frames ok')

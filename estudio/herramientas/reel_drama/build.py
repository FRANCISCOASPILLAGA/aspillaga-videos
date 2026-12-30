"""Reel 3 del martes 29-dic-2026 — réplica de forma de un drama animado 2D viral (@dramamexicana,
«Le hizo un trato por 10 años para que sea su esposa») con historia propia: promesa de matrimonio (arts. 239 y 240 del Código Civil).
Pantalla completa (1080 x 1920), dibujo 2D plano con trazo negro, voces por personaje, subtítulos en mayúsculas amarillo/blanco
con contorno negro, cintas de tiempo arriba, cortes secos cada 2–5 s, lluvia animada y piano melancólico.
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
GAP = {'L01': .25, 'L02': .30, 'L03': .26, 'L04': .26, 'L05': .32, 'L06': .26, 'L07': .50, 'L08': .28, 'L09': .30,
       'L10': .18, 'L11': .06, 'L12': .20, 'L13': .18, 'L14': .22, 'L15': .22, 'L16': .45, 'L16b': .26, 'L17': .16, 'L18': .16}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (2–4 palabras, mayúsculas; «|» = segunda línea)
CH = {
 'L01': [('Guarda este video:', 'Guarda este video'), ('le hizo firmar|un trato de 10 años', 'le hizo firmar un trato de diez años'), ('para que fuera|su esposa…', 'para que fuera su esposa'), ('y una semana|antes de la boda,', 'y una semana antes de la boda'), ('la dejó.', 'la dejó')],
 'L02': [('Pero no imaginó', 'Pero no imaginó'), ('que ese papel|se volvería contra él.', 'que ese papel se volvería contra él')],
 'L03': [('Firma aquí, Lucía:', 'Firma aquí Lucía'), ('son 10 años|de novios.', 'son diez años de novios'), ('Termino mi carrera,', 'Termino mi carrera'), ('compro la casa…', 'compro la casa'), ('y nos casamos.', 'y nos casamos')],
 'L04': [('¿Y si alguno|de los dos', 'Y si alguno de los dos'), ('se arrepiente?', 'se arrepiente')],
 'L05': [('Paga S/&nbsp;20&nbsp;000.', 'Paga veinte mil soles'), ('Es un trato.', 'Es un trato')],
 'L06': [('Local, banquete|y vestido…', 'Local banquete y vestido'), ('¡Ya pagué|S/&nbsp;18&nbsp;000!', 'ya pagué dieciocho mil soles')],
 'L07': [('Sí, sí…|qué bien.', 'Sí sí qué bien')],
 'L08': [('No me caso.', 'No me caso'), ('No estoy listo.', 'No estoy listo')],
 'L09': [('¿Y todo|lo que pagué?', 'Y todo lo que pagué'), ('¿Y los S/&nbsp;20&nbsp;000|del trato?', 'Y los veinte mil del trato')],
 'L10': [('Esto dice la ley:', 'Esto dice la ley'), ('la promesa|de matrimonio', 'la promesa de matrimonio'), ('no obliga|a casarse,', 'no obliga a casarse'), ('ni a pagar|la multa pactada.', 'ni a pagar la multa pactada')],
 'L11': [('Pero si la promesa|se formalizó', 'Pero si la promesa se formalizó'), ('sin lugar a dudas,', 'sin lugar a dudas'), ('por ejemplo, con un papel|firmado por los dos,', 'por ejemplo con un papel firmado por los dos'), ('y se rompe solo|por culpa del otro,', 'y se rompe solo por culpa del otro')],
 'L12': [('este debe indemnizar|los daños que se prueben:', 'este debe indemnizar los daños que se prueben'), ('como los gastos|de la boda,', 'como los gastos de la boda'), ('tuyos, o|de tu familia.', 'tuyos o de tu familia')],
 'L13': [('Y puedes pedir|que te devuelva', 'Y puedes pedir que te devuelva'), ('los regalos|que le hiciste', 'los regalos que le hiciste'), ('por la boda.', 'por la boda')],
 'L14': [('Ojo: tienes|1 año', 'Ojo tienes un año'), ('desde la ruptura|para demandar.', 'desde la ruptura para demandar')],
 'L15': [('Con ayuda legal,', 'Con ayuda legal'), ('Lucía juntó|el trato,', 'Lucía juntó el trato'), ('los recibos|y el mensaje,', 'los recibos y el mensaje'), ('y demandó a tiempo|por los gastos de la boda.', 'y demandó a tiempo por los gastos de la boda'), ('El juez decidirá.', 'El juez decidirá')],
 'L16': [('El papel con el que|quiso atarme…', 'El papel con el que quiso atarme')],
 'L16b': [('ahora es mi prueba.', 'ahora es mi prueba')],
 'L17': [('En el Estudio Jurídico|Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos|a reclamar', 'te ayudamos a reclamar'), ('lo que es justo.', 'lo que es justo')],
 'L18': [('Escríbenos|por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942&nbsp;437&nbsp;464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en|todo el Perú 🇵🇪', 'Atendemos en todo el Perú')],
 'L19': [('Guárdalo|por si lo necesitas,', 'Guárdalo por si lo necesitas'), ('envíaselo a quien|está por casarse', 'envíaselo a quien está por casarse'), ('y síguenos:', 'y síguenos'), ('quizá no te volvamos|a aparecer.', 'quizá no te volvamos a aparecer')],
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
    if i == 'L18':   # «Atendemos…» entra cuando termina el último «cuatro» (lección del 29-dic)
        on = [s[0] for s in sgs if s[0] > 3.8]
        if on:
            cortes[2] = on[-1] - 0.03 if len(on) == 1 else min(on, key=lambda o: abs(o - (D['L18'] - 1.75))) - 0.03
    for k, tl in FIJO.get(i, {}).items():
        cortes[k] = tl
    for k, (disp, sp) in enumerate(chs):
        a, b = S[i] + cortes[k], S[i] + cortes[k + 1]
        CHT[i].append((round(a, 3), round(b, 3)))
        SUB.append({'t0': round(a, 3), 'tb': round(b, 3), 'lin': disp.split('|'), 'id': i})
for k in range(len(SUB)):
    nxt = SUB[k + 1]['t0'] if k + 1 < len(SUB) else TOTAL
    SUB[k]['t1'] = round(min(nxt, SUB[k]['tb'] + 0.55, E[SUB[k]['id']] + 0.3), 3) if k + 1 < len(SUB) else round(E['L19'] + 0.3, 3)
    if k + 1 < len(SUB) and nxt - SUB[k]['t1'] < 0.45:
        SUB[k]['t1'] = nxt

def ch(i, k, edge=0):
    return CHT[i][k][edge]

# ---------------------------------------------------------------- labios (apertura de boca por cuadro, por personaje)
def labios():
    n = int(TOTAL * FPS) + 2
    M = {'lucia': np.zeros(n), 'rodrigo': np.zeros(n)}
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
    cambio = S['L10'] - 0.4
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

SFX = []
LLUVIA = []   # tramos (t0, t1, nivel)

def audio():
    n = int(TOTAL * SR)
    voz = np.zeros(n, dtype=np.float32)
    for ln in L:
        a, sr = sf.read(f"{BASE}/voz/{ln['id']}.wav", dtype='float32'); assert sr == SR
        g = 0.92 if ln.get('voz') == 'ef_dora' else 1.0
        if ln['id'] == 'L08':
            g = 0.9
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
    ll = lluvia_audio() * gl * (0.14 - 0.07 * env)
    fx = np.zeros(n, dtype=np.float32)
    lib = {'whoosh': fx_whoosh, 'pop': fx_pop, 'ding': fx_ding, 'sello': fx_sello, 'tick': fx_tick, 'vibra': fx_vibra, 'candado': fx_candado}
    for ev in SFX:
        tt, tipo = ev[0], ev[1]; gain = ev[2] if len(ev) > 2 else 1.0
        s_ = lib[tipo]() * gain * (0.5 if tipo == 'vibra' else 1.0); i0 = int(max(0, tt) * SR); i1 = min(n, i0 + len(s_)); fx[i0:i1] += s_[:i1 - i0]
    gfx = 2.0 * (0.20 - 0.15 * env)
    mix = voz * 1.0 + m * gm + ll + fx * gfx
    mix /= max(1e-9, np.abs(mix).max()) / 0.9
    sf.write(f'{BASE}/mezcla_raw.wav', mix, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{BASE}/mezcla_raw.wav', '-af', 'alimiter=limit=0.7:level=false:attack=2:release=60,loudnorm=I=-13.4:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', f'{BASE}/mezcla.wav'], check=True)
    print('audio ok; voz termina en', E['L19'])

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
            f'<rect x="898" y="22" width="11" height="130" fill="#111"/><circle cx="903" cy="20" r="8" fill="#C9A040" stroke="#111" stroke-width="3"/><rect x="908" y="30" width="34" height="60" fill="#D91023" stroke="{K}" stroke-width="3"/><rect x="942" y="30" width="34" height="60" fill="#FFFFFF" stroke="{K}" stroke-width="3"/><rect x="976" y="30" width="34" height="60" fill="#D91023" stroke="{K}" stroke-width="3"/>'
            f'<ellipse cx="904" cy="150" rx="40" ry="10" fill="#4E3220" stroke="{K}" stroke-width="5"/></svg>')

def whatsapp():
    wa = '<svg viewBox="0 0 64 64" width="70" height="70"><circle cx="32" cy="32" r="30" fill="#25D366"/><path fill="#fff" d="M32 12a20 20 0 0 0-17.3 30l-2.7 9.8 10-2.6A20 20 0 1 0 32 12zm0 36.4a16.3 16.3 0 0 1-8.3-2.3l-.6-.4-6 1.6 1.6-5.8-.4-.6A16.4 16.4 0 1 1 32 48.4zm9-12.2c-.5-.2-2.9-1.4-3.3-1.6s-.8-.2-1.1.2-1.3 1.6-1.5 2-.6.3-1.1.1a13.4 13.4 0 0 1-6.6-5.8c-.5-.9.5-.8 1.4-2.6a.9.9 0 0 0 0-.8c0-.2-1.1-2.6-1.5-3.6s-.8-.8-1.1-.8h-1a1.8 1.8 0 0 0-1.3.6 5.5 5.5 0 0 0-1.7 4.1 9.6 9.6 0 0 0 2 5.1 21.9 21.9 0 0 0 8.4 7.4c3.1 1.3 4.3 1.4 5.9 1.2a5 5 0 0 0 3.3-2.3 4.1 4.1 0 0 0 .3-2.3c-.1-.2-.4-.3-.9-.5z"/></svg>'
    return f'''<div class="wa"><div class="wah">{wa}<span>Escríbenos por WhatsApp</span></div>
<div class="wanum"><span id="g1">942</span><span id="g2">437</span><span id="g3">464</span></div>
<div class="wamail">aspillagayasociados@gmail.com</div>
<div class="waperu vacio"></div></div>'''

def cta():
    return f"""<div class="wa cta"><div class="ctah">GUARDA ESTE VIDEO</div>
<div class="ctarow"><div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M12 6h24a2 2 0 0 1 2 2v34l-14-9-14 9V8a2 2 0 0 1 2-2z" fill="#FFD24A"/></svg><span>Guárdalo</span></div>
<div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M4 22L44 6 34 44 24 30z" fill="#25D366"/><path d="M24 30l20-24-26 20z" fill="#1A9E4B"/></svg><span>Envíaselo a quien está por casarse</span></div></div>
<div class="ctanum">WhatsApp 942&nbsp;437&nbsp;464 · Atendemos en todo el Perú {bandera(40)}</div></div>"""

CNTS = []
CORTES = []

def construir():
    ELS.clear(); SFX.clear(); CNTS.clear(); ACT.clear(); LLUVIA.clear(); CORTES.clear()
    fin = TOTAL
    PIE = 1700
    t_cierre = S['L17'] - 0.16
    # ---------- fijos: etiqueta (bajo la barra de la app) y franja discreta
    el('ilu', '<div class="ilu">Historia ilustrativa</div>', 'left:36px;top:236px;width:400px;height:46px;', COVER, S['L10'] - 0.3, 'fade', 0.3, 'none', 0.1, parent='root', z=60)
    el('ilu2', '<div class="ilu">Historia ilustrativa</div>', 'left:36px;top:236px;width:400px;height:46px;', ch('L15', 1) - 0.06, t_cierre, 'fade', 0.3, 'none', 0.1, parent='root', z=60)
    el('marca', f'<div class="mk2"><img src="{LOGO}"><div><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(30)}</span></div></div>',
       'left:0;top:1790px;width:1080px;height:130px;', COVER, t_cierre, 'none', 0.1, 'none', 0.1, parent='root', z=55)

    # ---------- A1: gancho bajo la lluvia (el trato)
    a0 = COVER; a1 = ch('L01', 3) - 0.04
    cam('camA', a0, a1, [a0, a1, 1.0, 1.08, 0, 0, 0, 0], orig='540px 1050px')
    el('A_bg', img('bg_lluvia.png'), 'left:0;top:0;width:1080px;height:1920px;', a0, a1, parent='camA', z=1)
    mx, my = DS.mano('d', 62)
    actor('A_ro', 'rodrigo', 'picaro', 300, PIE, 1040, a0, a1, 'camA', z=6, bd=62, delante=DS.papel_trato(mx + 10, my - 60, 1.35), mira=(9, 0), seed=0.3)
    ux, uy = DS.mano('i', 128)
    actor('A_lu', 'lucia', 'feliz', 790, PIE, 1000, a0, a1, 'camA', bi=128, arriba=DS.paraguas(ux, uy, 8), mira=(-9, 0), seed=1.1)
    lluvia_el('A_r1', a0, a1, 1, 8); lluvia_el('A_r2', a0, a1, 2, 9, True)
    LLUVIA.append((a0, a1, 1.0))
    el('A_tag', '<div class="guarda">GUARDA ESTE VIDEO</div>', 'left:190px;top:120px;width:700px;height:110px;', a0, S['L02'] - 0.1, 'pop', 0.3, 'none', 0.1, parent='root', z=58)
    SFX.append((T0, 'pop', 0.8))

    # ---------- A2: adelanto — una semana antes de la boda, la dejó
    b0 = a1; b1 = S['L02'] - 0.12; CORTES.append(b0)
    cam('camA2', b0, b1, [b0, b1, 1.04, 1.13, 0, 0, 0, 0], orig='540px 900px')
    el('A2_bg', img('bg_cocina.png'), 'left:0;top:0;width:1080px;height:1920px;', b0, b1, parent='camA2', z=1)
    px, py = DS.mano('d', -24)
    actor('A2_lu', 'lucia', 'triste', 540, 2250, 1860, b0, b1, 'camA2', bd=-24, bi=-18, delante=DS.celular(px, py - 30, 1.5), mira=(0, 8), seed=0.6)
    el('A2_x', '<div class="sellito2">¡A UNA SEMANA DE LA BODA!</div>', 'left:110px;top:310px;width:860px;height:120px;', ch('L01', 4) - 0.1, b1, 'stamp', 0.28, 'none', 0.1, z=9, rot=-3)
    SFX.extend([(b0, 'whoosh', 0.5), (ch('L01', 4) - 0.1, 'sello', 0.6)])
    LLUVIA.append((b0, b1, 0.3))

    # ---------- B: el papel del trato (promesa del final con candado)
    c0 = b1; c1 = S['L03'] - 0.12; CORTES.append(c0)
    cam('camB', c0, c1, [c0, c1, 1.0, 1.06, 0, 0, 0, 0], orig='540px 700px')
    el('B_bg', '<div class="mesa_bg"></div>', 'left:0;top:0;width:1080px;height:1920px;', c0, c1, parent='camB', z=1)
    el('B_papel', papel_grande(), 'left:200px;top:300px;width:680px;height:700px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camB', z=3, rot=-3)
    t_lk = ch('L02', 1) + 0.1
    el('B_lock', f'<div class="lockh2"><div class="lki">{LOCK_C}</div><div>Al final te digo<br><b>por qué</b></div></div>', 'left:220px;top:1046px;width:640px;height:140px;', t_lk, c1, 'pop', 0.3, 'none', 0.1, z=9)
    SFX.extend([(c0, 'whoosh', 0.45), (t_lk, 'candado', 0.9)])

    # ---------- C: diez años antes (plano a dos) y plano medio de Rodrigo con los globos
    d0 = c1; dm = ch('L03', 2) - 0.06; d1 = S['L04'] - 0.1; CORTES.extend([d0, dm])
    el('C_cinta', cinta('Diez años antes…'), 'left:160px;top:110px;width:760px;height:120px;', d0, d0 + 2.4, 'unfold', 0.35, 'fade', 0.3, parent='root', z=58)
    cam('camC', d0, dm, [d0, dm, 1.0, 1.05, 0, 0, 0, 0], orig='450px 1150px')
    el('C_bg', img('bg_lluvia.png'), 'left:0;top:0;width:1080px;height:1920px;', d0, dm, parent='camC', z=1)
    mx, my = DS.mano('d', 62)
    actor('C_ro', 'rodrigo', 'feliz', 300, PIE, 1040, d0, dm, 'camC', z=6, bd=62, delante=DS.papel_trato(mx + 10, my - 60, 1.35), mira=(9, 0), seed=0.9)
    actor('C_lu', 'lucia', 'feliz', 790, PIE, 1000, d0, dm, 'camC', bi=128, arriba=DS.paraguas(ux, uy, 8), mira=(-9, 0), seed=1.7)
    el('C_nom', '<div class="nom">RODRIGO</div>', 'left:150px;top:560px;width:300px;height:70px;', S['L03'] + 0.05, min(S['L03'] + 1.8, dm), 'pop', 0.25, 'none', 0.1, parent='camC', z=12)
    lluvia_el('C_r1', d0, dm, 3, 8); lluvia_el('C_r2', d0, dm, 4, 9, True)
    cam('camCm', dm, d1, [dm, d1, 1.0, 1.05, 0, 0, 0, 0], orig='420px 900px')
    el('Cm_bg', img('bg_lluvia.png', 'transform:scale(1.35);transform-origin:25% 55%'), 'left:0;top:0;width:1080px;height:1920px;', dm, d1, parent='camCm', z=1)
    actor('Cm_ro', 'rodrigo', 'feliz', 440, 2150, 1640, dm, d1, 'camCm', bd=-14, bi=-16, mira=(4, -6), seed=0.4)
    lluvia_el('Cm_r1', dm, d1, 13, 8); lluvia_el('Cm_r2', dm, d1, 14, 9, True)
    for k, (ico, txt) in enumerate((('🎓', 'Carrera'), ('🏠', 'Casa'), ('💍', 'Boda'))):
        tt = ch('L03', 2 + k) - 0.05
        el(f'C_g{k}', f'<div class="nube"><span>{ico}</span><b>{txt}</b></div>', f'left:{70 + k * 320}px;top:300px;width:300px;height:220px;', tt, d1, 'pop', 0.3, 'none', 0.1, z=12)
        SFX.append((tt, 'pop', 0.8))
    LLUVIA.append((d0, d1, 1.0))

    # ---------- C2: Lucía, primer plano: ¿y si alguno se arrepiente?
    e0 = d1; e1 = S['L05'] - 0.1; CORTES.append(e0)
    cam('camC2', e0, e1, [e0, e1, 1.0, 1.05, 0, 0, 0, 0], orig='460px 900px')
    el('C2_bg', img('bg_lluvia.png', 'transform:scale(1.5);transform-origin:80% 52%'), 'left:0;top:0;width:1080px;height:1920px;', e0, e1, parent='camC2', z=1)
    ux2, uy2 = DS.mano('d', 128)
    actor('C2_lu', 'lucia', 'sorpresa', 420, 2330, 1880, e0, e1, 'camC2', bd=128, bi=-16, arriba=DS.paraguas(ux2, uy2, -30), mira=(-12, 0), seed=0.4)
    el('C2_nom', '<div class="nom ella">LUCÍA</div>', 'left:640px;top:600px;width:260px;height:70px;', S['L04'] + 0.02, e1, 'pop', 0.25, 'none', 0.1, z=12)
    lluvia_el('C2_r1', e0, e1, 5, 8); lluvia_el('C2_r2', e0, e1, 6, 9, True)
    LLUVIA.append((e0, e1, 1.0))

    # ---------- C3: Rodrigo, primer plano: paga 20 000, es un trato
    f0 = e1; f1 = S['L06'] - 0.12; CORTES.append(f0)
    cam('camC3', f0, f1, [f0, f1, 1.0, 1.05, 0, 0, 0, 0], orig='420px 900px')
    el('C3_bg', img('bg_lluvia.png', 'transform:scale(1.5);transform-origin:20% 52%'), 'left:0;top:0;width:1080px;height:1920px;', f0, f1, parent='camC3', z=1)
    actor('C3_ro', 'rodrigo', 'picaro', 330, 2330, 1880, f0, f1, 'camC3', bd=14, bi=-20, mira=(12, -2), seed=0.2)
    el('C3_pp', papel_chico(), 'left:600px;top:300px;width:360px;height:440px;', f0, f1, 'none', 0.1, 'none', 0.1, parent='camC3', z=8, rot=-5)
    t_m = ch('L05', 0) + 0.15
    el('C3_m', '<div class="chipm chico">MULTA: S/&nbsp;20&nbsp;000</div>', 'left:560px;top:760px;width:440px;height:104px;', t_m, f1, 'stamp', 0.28, 'none', 0.1, z=12, rot=-4)
    SFX.append((t_m, 'sello', 0.6))
    lluvia_el('C3_r1', f0, f1, 7, 8); lluvia_el('C3_r2', f0, f1, 8, 9, True)
    LLUVIA.append((f0, f1, 1.0))

    # ---------- D: diez años después — la cocina (casa de sus papás), los pagos de la boda
    g0 = f1; g1 = S['L07'] - 0.1; CORTES.append(g0)
    el('D_cinta', cinta('Diez años después…'), 'left:160px;top:110px;width:760px;height:120px;', g0, g0 + 2.2, 'unfold', 0.35, 'fade', 0.3, parent='root', z=58)
    cam('camD', g0, g1, [g0, g1, 1.0, 1.05, 0, 0, 0, 0], orig='540px 1200px')
    el('D_bg', img('bg_cocina.png'), 'left:0;top:0;width:1080px;height:1920px;', g0, g1, parent='camD', z=1)
    rx_, ry_ = DS.mano('d', 122)
    actor('D_lu', 'lucia', 'feliz', 540, 1820, 1150, g0, g1, 'camD', bd=122, bi=6, delante=DS.recibos(rx_ + 10, ry_ - 30), mira=(10, -4), seed=0.8)
    el('D_mesa', DS.mesa_svg(), 'left:0;top:1500px;width:1080px;height:420px;', g0, g1, parent='camD', z=7)
    for k, (ico, txt) in enumerate((('🏛️', 'Local'), ('🍽️', 'Banquete'), ('👗', 'Vestido'))):
        tt = S['L06'] + [0.05, 0.75, 1.35][k]
        el(f'D_i{k}', f'<div class="nube chica"><span>{ico}</span><b>{txt}</b></div>', f'left:{60 + k * 330}px;top:300px;width:300px;height:190px;', tt, g1, 'pop', 0.3, 'none', 0.1, z=12)
        SFX.append((tt, 'pop', 0.7))
    t_tot = ch('L06', 1) + 0.42
    el('D_tot', '<div class="total"><small>YA PAGÓ</small><b>S/&nbsp;18&nbsp;000</b></div>', 'left:250px;top:510px;width:580px;height:170px;', t_tot, g1, 'pop', 0.3, 'none', 0.1, z=12)
    SFX.append((t_tot, 'pop', 0.9))
    LLUVIA.append((g0, g1, 0.25))

    # ---------- D2: Rodrigo nervioso con el celular (y el reloj que ella le regaló)
    h0 = g1; h1 = E['L07'] + 0.4; CORTES.append(h0)
    cam('camD2', h0, h1, [h0, h1, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('D2_bg', img('bg_cocina.png', 'transform:scale(1.4);transform-origin:80% 60%'), 'left:0;top:0;width:1080px;height:1920px;', h0, h1, parent='camD2', z=1)
    qx, qy = DS.mano('d', -30)
    actor('D2_ro', 'rodrigo', 'nervioso', 540, 2300, 1840, h0, h1, 'camD2', bd=-30, delante=DS.celular(qx + 6, qy - 92, 1.6) + DS.reloj(qx - 2, qy - 6, 0.9), mira=(14, 10), seed=0.5)
    LLUVIA.append((h0, h1, 0.25))

    # ---------- E: a una semana de la boda — el mensaje
    i0 = h1; i1 = S['L09'] - 0.12; CORTES.append(i0)
    el('E_cinta', cinta('A una semana de la boda…'), 'left:130px;top:110px;width:820px;height:120px;', i0, i0 + 2.2, 'unfold', 0.35, 'fade', 0.3, parent='root', z=58)
    cam('camE', i0, i1, [i0, i1, 1.0, 1.07, 0, 0, 0, 0], orig='540px 900px')
    el('E_bg', '<div class="telbg"></div>', 'left:0;top:0;width:1080px;height:1920px;', i0, i1, parent='camE', z=1)
    el('E_tel', telefono(), 'left:260px;top:300px;width:560px;height:880px;', i0, i1, 'none', 0.1, 'none', 0.1, parent='camE', z=3, loop='vibra')
    SFX.append((i0 + 0.1, 'vibra', 0.4))
    LLUVIA.append((i0, i1, 0.2))

    # ---------- F: Lucía llora — ¿y todo lo que pagué? ¿y los 20 000?
    j0 = i1; j1 = S['L10'] - 0.12; CORTES.append(j0)
    cam('camF', j0, j1, [j0, j1, 1.02, 1.1, 0, 0, 0, 0], orig='540px 900px')
    el('F_bg', img('bg_cocina.png', 'transform:scale(1.35);transform-origin:50% 40%'), 'left:0;top:0;width:1080px;height:1920px;', j0, j1, parent='camF', z=1)
    px2, py2 = DS.mano('d', -24)
    actor('F_lu', 'lucia', 'triste', 540, 2300, 1860, j0, j1, 'camF', bd=-24, bi=-18, delante=DS.celular(px2, py2 - 30, 1.5), mira=(0, 4), seed=0.7)
    t_q1 = S['L09'] + 0.1; t_q2 = ch('L09', 1) + 0.05
    el('F_q1', '<div class="chipm verde">S/&nbsp;18&nbsp;000 PAGADOS</div>', 'left:190px;top:300px;width:700px;height:110px;', t_q1, t_q2, 'pop', 0.3, 'none', 0.1, z=12)
    el('F_q2', '<div class="chipm">¿MULTA DE S/&nbsp;20&nbsp;000?</div>', 'left:150px;top:300px;width:780px;height:110px;', t_q2, j1, 'pop', 0.3, 'none', 0.1, z=12)
    SFX.extend([(t_q1, 'pop', 0.8), (t_q2, 'pop', 0.8)])
    LLUVIA.append((j0, j1, 0.25))

    # ---------- G: el Estudio — lo que dice la ley, con insertos del drama cada 2–3 s
    k0 = j1; kH = ch('L15', 1) - 0.06; CORTES.append(k0)
    SFX.append((k0 - 0.15, 'whoosh', 0.7))
    el('G_tag', '<div class="guarda azul">LO QUE DICE LA LEY</div>', 'left:190px;top:110px;width:700px;height:110px;', k0, kH, 'down', 0.35, 'none', 0.1, parent='root', z=58)

    def estudio(pre, t0, t1, z0, z1, carta):
        cam(pre, t0, t1, [t0, t1, min(z0, 1.02), min(z1, 1.02), 0, 0, 0, 0], orig='540px 900px')
        el(pre + '_bg', img('bg_estudio.png'), 'left:0;top:0;width:1080px;height:1920px;', t0, t1, parent=pre, z=1)
        el(pre + '_pl', f'<div class="placa2"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:36px;top:300px;width:430px;height:190px;', t0, t1, parent=pre, z=3)
        el(pre + '_fr', img('Francisco_terno_azul.png'), char(250, 1196, 640), t0, t1, 'none', 0.1, 'none', 0.1, loop='breath', parent=pre, z=5)
        el(pre + '_es', escritorio(), 'left:0;top:1400px;width:1080px;height:420px;', t0, t1, parent=pre, z=7)
        el(pre + '_c', carta, 'left:486px;top:300px;width:520px;height:880px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=pre, z=6)

    def franja(id_, texto, t0, t1):
        el(id_, f'<div class="franja">{texto}</div>', 'left:60px;top:300px;width:960px;height:120px;', t0, t1, 'down', 0.3, 'none', 0.1, parent='root', z=57)

    # G1: art. 239
    g1a = S['L10'] - 0.12; g1b = ch('L10', 3) + 0.75
    c239 = ley('L239', 'ART. 239 · CÓDIGO CIVIL', 'La promesa de matrimonio…', [('¿Obliga a casarse?', 'x'), ('¿Obliga a pagar la multa pactada?', 'x')])
    estudio('camG1', g1a, g1b, 1.0, 1.05, c239)
    SFX.append((g1a, 'pop', 0.9))
    # inserto: la multa de Rodrigo, tachada
    g1c = S['L11'] - 0.1; CORTES.append(g1b)
    cam('camGi1', g1b, g1c, [g1b, g1c, 1.0, 1.06, 0, 0, 0, 0], orig='420px 900px')
    el('Gi1_bg', img('bg_lluvia.png', 'transform:scale(1.5);transform-origin:20% 52%'), 'left:0;top:0;width:1080px;height:1920px;', g1b, g1c, parent='camGi1', z=1)
    actor('Gi1_ro', 'rodrigo', 'nervioso', 330, 2330, 1880, g1b, g1c, 'camGi1', bd=14, bi=-20, mira=(12, -2), seed=0.3)
    el('Gi1_m', '<div class="chipm chico">MULTA: S/&nbsp;20&nbsp;000</div>', 'left:560px;top:620px;width:440px;height:104px;', g1b, g1c, 'none', 0.1, 'none', 0.1, z=12, rot=-4)
    el('Gi1_x', '<div class="tacha">✕</div>', 'left:770px;top:560px;width:200px;height:220px;', g1b + 0.15, g1c, 'stamp', 0.25, 'none', 0.1, z=13)
    franja('Gi1_f', 'La multa del trato <b>no se puede cobrar</b>', g1b, g1c)
    SFX.append((g1b + 0.15, 'sello', 0.6))
    # G2: art. 240 (requisitos 1 y 2)
    g2a = g1c; g2b = ch('L11', 2) - 0.05; CORTES.append(g2a)
    c240 = ley('L240', 'ART. 240 · CÓDIGO CIVIL', 'Si se rompe la promesa…', [('Se formalizó sin lugar a dudas (p.&nbsp;ej., papel firmado por los dos)', 'n'), ('Se rompe solo por culpa del otro', 'n')],
               pie='Y los dos podían casarse legalmente')
    estudio('camG2', g2a, g2b, 1.02, 1.07, c240)
    SFX.append((g2a, 'pop', 0.9))
    # inserto: el papel firmado por los dos
    g2c = ch('L11', 3) - 0.05; CORTES.append(g2b)
    cam('camGi2', g2b, g2c, [g2b, g2c, 1.0, 1.08, 0, 0, 0, 0], orig='540px 760px')
    el('Gi2_bg', '<div class="mesa_bg"></div>', 'left:0;top:0;width:1080px;height:1920px;', g2b, g2c, parent='camGi2', z=1)
    el('Gi2_p', papel_grande(), 'left:200px;top:430px;width:680px;height:700px;', g2b, g2c, 'none', 0.1, 'none', 0.1, parent='camGi2', z=3, rot=-3)
    el('Gi2_o', '<div class="ovalo"></div>', 'left:225px;top:1010px;width:640px;height:132px;', g2b + 0.35, g2c, 'zoom', 0.3, 'none', 0.1, parent='camGi2', z=4, rot=-3)
    franja('Gi2_f', '<span class="n">1</span> Promesa formalizada <b>sin lugar a dudas</b>', g2b, g2c)
    SFX.append((g2b + 0.35, 'tick', 1.0))
    # inserto: el mensaje de la ruptura
    g2d = S['L12'] - 0.05; CORTES.append(g2c)
    cam('camGi3', g2c, g2d, [g2c, g2d, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('Gi3_bg', '<div class="telbg"></div>', 'left:0;top:0;width:1080px;height:1920px;', g2c, g2d, parent='camGi3', z=1)
    el('Gi3_tel', telefono(True), 'left:260px;top:440px;width:560px;height:740px;', g2c, g2d, 'none', 0.1, 'none', 0.1, parent='camGi3', z=3)
    franja('Gi3_f', '<span class="n">2</span> Se rompe <b>solo por culpa del otro</b>', g2c, g2d)
    # G3: debe indemnizar los daños que se prueben
    g3a = g2d; g3b = ch('L12', 1) - 0.05; CORTES.append(g3a)
    c240b = ('<div class="ley"><div class="leyh">ART. 240 · CÓDIGO CIVIL</div><div class="flecha">→</div>'
             '<div class="leyt2">Debe indemnizar los daños que se prueben</div><div class="leyp2">El juez evalúa cada caso</div></div>')
    estudio('camG3', g3a, g3b, 1.0, 1.05, c240b)
    SFX.append((g3a, 'pop', 0.9))
    # inserto: los gastos de la boda
    g3c = S['L13'] - 0.1; CORTES.append(g3b)
    cam('camGi4', g3b, g3c, [g3b, g3c, 1.0, 1.06, 0, 0, 0, 0], orig='540px 1100px')
    el('Gi4_bg', img('bg_cocina.png'), 'left:0;top:0;width:1080px;height:1920px;', g3b, g3c, parent='camGi4', z=1)
    actor('Gi4_lu', 'lucia', 'decidida', 540, 1820, 1150, g3b, g3c, 'camGi4', bd=122, bi=6, delante=DS.recibos(rx_ + 10, ry_ - 30), mira=(10, -4), seed=0.6)
    el('Gi4_mesa', DS.mesa_svg(), 'left:0;top:1500px;width:1080px;height:420px;', g3b, g3c, parent='camGi4', z=7)
    el('Gi4_tot', '<div class="total"><small>GASTOS DE LA BODA</small><b>S/&nbsp;18&nbsp;000</b></div>', 'left:250px;top:450px;width:580px;height:170px;', g3b + 0.1, g3c, 'pop', 0.3, 'none', 0.1, z=12)
    franja('Gi4_f', 'Gastos de la boda: <b>tuyos o de tu familia</b>', g3b, g3c)
    SFX.append((g3b + 0.1, 'pop', 0.8))
    LLUVIA.append((g3b, g3c, 0.2))
    # G4: los regalos
    g4a = g3c; g4b = S['L14'] - 0.1; CORTES.append(g4a)
    c3 = ('<div class="ley"><div class="leyh">ART. 240 · CÓDIGO CIVIL</div><div class="regalo">🎁<span>⌚</span></div>'
          '<div class="leyt2">Puedes pedir que te devuelva los regalos que le hiciste por la boda</div></div>')
    estudio('camG4', g4a, g4b, 1.0, 1.05, c3)
    SFX.append((g4a, 'pop', 0.9))
    # G5: el plazo (queda hasta «Con ayuda legal»)
    g5a = g4b; CORTES.append(g5a)
    c4 = ('<div class="ley"><div class="leyh">ART. 240 · CÓDIGO CIVIL</div><div class="cal"><div class="calh">PLAZO</div><div class="caln">1 AÑO</div><div class="cals">desde la ruptura</div></div>'
          '<div class="leyt3">Para demandar y para pedir los regalos</div><div class="leyp">Se cuenta de fecha a fecha (art. 183) · no esperes al último día</div></div>')
    estudio('camG5', g5a, kH, 1.0, 1.06, c4)
    SFX.append((g5a, 'pop', 0.9))
    FILAS = {'L239_f0': ch('L10', 2) - 0.05, 'L239_f1': ch('L10', 3) - 0.05,
             'L240_f0': ch('L11', 1) - 0.05, 'L240_f1': g2c - 0.02}
    for idf, tt in FILAS.items():
        SFX.append((tt, 'tick', 1.0))

    # ---------- H: poco después de la ruptura — el juzgado y lo que hizo Lucía
    m0 = kH; mR = ch('L15', 3) - 0.05; CORTES.append(m0)
    el('H_cinta', cinta('Dentro del año…'), 'left:130px;top:110px;width:820px;height:120px;', m0, m0 + 2.2, 'unfold', 0.35, 'fade', 0.3, parent='root', z=58)
    cam('camH', m0, mR, [m0, mR, 1.0, 1.02, 0, 0, 0, 0], orig='540px 600px')
    el('H_bg', img('bg_juzgado.png'), 'left:0;top:0;width:1080px;height:1920px;', m0, mR, parent='camH', z=1)
    fx_, fy_ = DS.mano('d', -22)
    actor('H_lu', 'lucia', 'decidida', 540, 1760, 1000, m0, mR, 'camH', bd=-22, bi=-16, delante=DS.carpeta(fx_ - 40, fy_ - 120), mira=(0, 0), seed=0.2,
          path=[m0, m0 + 1.2, -420, 0, 0, 0])
    lst = ('<div class="lst2"><div class="lsth2">LO QUE HIZO LUCÍA</div>'
           '<div class="li2" id="li0"><i></i>Juntó el trato firmado</div><div class="li2" id="li1"><i></i>Juntó recibos y vouchers</div>'
           '<div class="li2" id="li2"><i></i>Guardó el mensaje (con su fecha)</div><div class="li2" id="li3"><i></i>Demandó a tiempo por los gastos</div></div>')
    el('H_lst', lst, 'left:70px;top:304px;width:940px;height:300px;', m0 + 0.1, mR, 'down', 0.35, 'none', 0.1, parent='root', z=56)
    LIS = [ch('L15', 1) + 0.35, ch('L15', 2) + 0.12, ch('L15', 2) + 0.75, ch('L15', 3) - 1.0]
    for tt in LIS:
        SFX.append((tt, 'tick', 1.0))
    # inserto: a Rodrigo le llega la demanda
    mJ = ch('L15', 4) - 0.05; CORTES.append(mR)
    cam('camH2', mR, mJ, [mR, mJ, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('H2_bg', img('bg_lluvia.png', 'transform:scale(1.45);transform-origin:40% 55%'), 'left:0;top:0;width:1080px;height:1920px;', mR, mJ, parent='camH2', z=1)
    qx2, qy2 = DS.mano('d', -30)
    actor('H2_ro', 'rodrigo', 'nervioso', 540, 2300, 1840, mR, mJ, 'camH2', bd=-30, delante=DS.celular(qx2 + 6, qy2 - 92, 1.6), mira=(14, 10), seed=0.8)
    el('H2_n', '<div class="noti"><span>📩</span><div><b>Notificación</b><small>Demanda por los gastos de la boda</small></div></div>', 'left:110px;top:320px;width:860px;height:150px;', mR + 0.1, mJ, 'down', 0.3, 'none', 0.1, z=12)
    lluvia_el('H2_r1', mR, mJ, 9, 8); lluvia_el('H2_r2', mR, mJ, 10, 9, True)
    LLUVIA.append((mR, mJ, 0.8))
    SFX.append((mR + 0.1, 'pop', 0.8))
    # vuelta al juzgado: el juez decidirá
    m1 = S['L16'] - 0.12; CORTES.append(mJ)
    cam('camH3', mJ, m1, [mJ, m1, 1.0, 1.04, 0, 0, 0, 0], orig='540px 600px')
    el('H3_bg', img('bg_juzgado.png'), 'left:0;top:0;width:1080px;height:1920px;', mJ, m1, parent='camH3', z=1)
    actor('H3_lu', 'lucia', 'decidida', 540, 1760, 1000, mJ, m1, 'camH3', bd=-22, bi=-16, delante=DS.carpeta(fx_ - 40, fy_ - 120), mira=(0, 0), seed=0.5)
    el('H_juez', '<div class="chipj">⚖️ El juez decidirá</div>', 'left:240px;top:300px;width:600px;height:100px;', mJ + 0.05, m1, 'pop', 0.3, 'none', 0.1, z=12)
    SFX.append((mJ + 0.05, 'pop', 0.8))

    # ---------- I: la vuelta — «ahora es mi prueba»
    n0 = m1; n1 = t_cierre; CORTES.append(n0)
    cam('camI', n0, n1, [n0, n1, 1.0, 1.06, 0, 0, 0, 0], orig='420px 900px')
    el('I_bg', img('bg_juzgado.png', 'transform:scale(1.5);transform-origin:50% 62%'), 'left:0;top:0;width:1080px;height:1920px;', n0, n1, parent='camI', z=1)
    actor('I_lu', 'lucia', 'decidida', 360, 2300, 1860, n0, n1, 'camI', bd=14, bi=-20, mira=(12, 0), seed=0.9)
    el('I_pp', papel_chico(), 'left:560px;top:520px;width:380px;height:470px;', n0, n1, 'none', 0.1, 'none', 0.1, parent='camI', z=8, rot=-5)
    t_p = S['L16b'] + 0.55
    el('I_pr', '<div class="sellito2 verde">PRUEBA</div>', 'left:560px;top:330px;width:440px;height:130px;', t_p, n1, 'stamp', 0.28, 'none', 0.1, z=12, rot=-5)
    SFX.append((t_p, 'sello', 0.8))

    # ---------- J: el Estudio (los 3 abogados al decir el nombre) y el WhatsApp
    o0 = t_cierre; CORTES.append(o0)
    el('J_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1920px;', o0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=20)
    SFX.append((o0 - 0.2, 'whoosh', 0.8))
    el('J_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:200px;width:700px;height:236px;', o0 + 0.1, fin, 'down', 0.45, 'none', 0.1, loop='breath', parent='root', z=22)
    n_1 = S['L18'] - 0.2; CORTES.append(n_1)
    cam('camJ', o0, n_1, [o0, n_1, 1.0, 1.05, 0, 0, 0, 0], z=21, orig='540px 1000px', parent='root')
    hG = 620
    for k, (nombre, cx) in enumerate((('Abogada_terno_guinda', 250), ('Francisco_terno_azul', 540), ('Abogado_terno_plomo', 830))):
        el(f'J_t{k}', img(f'{nombre}.png'), char(cx, 1166, hG), o0 + 0.12 * k, n_1, 'up', 0.35, 'none', 0.1, loop='breath', parent='camJ', z=6 if k == 1 else 5)
    el('J_chip', '<div class="chip azul" style="font-size:31px">¿No firmaron un papel? Revisamos tus pruebas</div>', 'left:130px;top:460px;width:820px;height:74px;', ch('L17', 1) - 0.1, n_1, 'pop', 0.3, 'none', 0.1, parent='root', z=23)
    SFX.append((ch('L17', 1) - 0.1, 'pop', 0.9))
    hH = 400; piesH = 1196
    cam('camK', n_1, fin, [n_1, fin, 1.0, 1.03, 0, 0, 0, 0], z=21, orig='540px 1150px', parent='root')
    for k, (nombre, cx) in enumerate((('Abogada_terno_guinda', 330), ('Francisco_terno_azul', 540), ('Abogado_terno_plomo', 750))):
        el(f'K_t{k}', img(f'{nombre}.png'), char(cx, piesH, hH), n_1, fin, 'none', 0.1, 'none', 0.1, loop='breath', parent='camK', z=6 if k == 1 else 5)
    el('K_wa', whatsapp(), 'left:110px;top:470px;width:860px;height:322px;', n_1, S['L19'] - 0.2, 'pop', 0.4, 'none', 0.1, parent='root', z=24)
    el('K_peru2', f'<div class="waperu2">Atendemos en todo el Perú {bandera(44)}</div>', 'left:110px;top:720px;width:860px;height:56px;', ch('L18', 2) - 0.05, S['L19'] - 0.2, 'fade', 0.25, 'none', 0.1, parent='root', z=25)
    SFX.extend([(ch('L18', 2) - 0.1, 'ding', 0.4)])
    el('K_cta', cta(), 'left:110px;top:472px;width:860px;height:262px;', S['L19'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', parent='root', z=24)
    SFX.append((S['L19'] - 0.2, 'pop', 0.9))
    t_sig = ch('L19', 2) + 0.05
    t_tap = min(t_sig + 1.1, fin - 0.6)
    el('K_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:766px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', parent='root', z=25)
    el('K_tap', '<div class="tap"></div>', 'left:500px;top:754px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, parent='root', z=26)
    el('K_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:766px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, parent='root', z=25)
    t_btn = E['L19'] + 0.1
    el('K_btn', f'<div class="wabtn">{WAICO}<b>942&nbsp;437&nbsp;464</b></div>', 'left:220px;top:1318px;width:640px;height:104px;', t_btn, fin, 'pop', 0.35, 'none', 0.1, loop='pulse', parent='root', z=46)
    el('K_mail', '<div class="mailf">aspillagayasociados@gmail.com</div>', 'left:240px;top:1430px;width:600px;height:46px;', t_btn, fin, 'fade', 0.3, 'none', 0.1, parent='root', z=46)
    SFX.extend([(t_sig, 'pop', 0.8), (t_tap, 'pop', 0.9), (t_btn, 'ding', 0.18)])
    el('K_banda', '<div class="banda"></div>', 'left:0;top:1600px;width:1080px;height:320px;', o0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=45)
    el('K_mk', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1626px;width:1080px;height:96px;', o0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=46)
    el('K_info', '<div class="ref2">Información general; cada caso requiere evaluación</div>', 'left:40px;top:1500px;width:1000px;height:50px;', o0 + 0.3, fin, 'fade', 0.3, 'none', 0.1, parent='root', z=47)
    # el final funde con la portada: el video se repite sin salto
    el('Z_loop', f'<img src="{BASE}/portada.jpg" style="width:100%;height:100%;display:block">', 'left:0;top:0;width:1080px;height:1920px;', fin - 0.35, fin + 1, 'none', 0.1, 'none', 0.1, parent='root', z=90)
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
    g = CHT['L18'][1]; sg = segmentos(f'{BASE}/voz/L18.wav')
    ons = [S['L18'] + a for a, b in sg if a >= (g[0] - S['L18']) - 0.05]
    wa = [S['L18'] + 1.50, S['L18'] + 2.66, S['L18'] + 3.72, S['L19'] - 0.2]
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
        html_doc(); print('html ok', len(ELS), 'elementos; fin voz', E['L19'])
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

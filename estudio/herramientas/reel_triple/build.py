"""Reel 1 del jueves 31-dic-2026 — «Trabajó el 1 de enero» (laboral: feriado trabajado sin descanso sustitutorio, arts. 6 y 9 del D. Leg. 713; Ley 27321).
Motor copiado de reel_habeas (30-dic). Formato «hoy, mañana y fin de mes» con pestañas. Notas originales:
Reel 3 del miércoles 30-dic-2026 — molde «drama animado 2D» (réplica de forma de los dramas animados virales, 2.ª pieza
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
GAP = {'L01': .20, 'L02': .22, 'L03': .22, 'L04': .20, 'L05': .20, 'L06': .35, 'L07': .20, 'L08': .25, 'L09': .22, 'L10': .20,
       'L11': .20, 'L12': .20, 'L13': .20, 'L14': .10, 'L15': .12, 'L16': .10, 'L17': .10, 'L18': .10, 'L19': .10, 'L21': .08, 'L22': .08}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (frases enteras; «|» = segunda línea)
CH = {
 'L01': [('Guarda este video:', 'Guarda este video'), ('si trabajas este|1 de enero,', 'si trabajas este primero de enero'), ('mira lo que|le pasó a Kevin:', 'mira lo que le pasó a Kevin'), ('hoy, mañana|y a fin de mes.', 'hoy mañana y a fin de mes')],
 'L02': [('Al final te digo|qué hizo.', 'Al final te digo qué hizo')],
 'L03': [('Este jueves 31 de diciembre|de 2026,', 'Este jueves treinta y uno de diciembre de dos mil veintiséis'), ('en una pollería|de Chiclayo.', 'en una pollería de Chiclayo')],
 'L04': [('Kevin, el primero|abrimos temprano.', 'Kevin el primero abrimos temprano')],
 'L05': [('Pero el primero|es feriado, jefe.', 'Pero el primero es feriado jefe')],
 'L06': [('Tranquilo: te doy libre|el lunes 4.', 'Tranquilo te doy libre el lunes cuatro')],
 'L07': [('Si trabajas en feriado,|te pagan el triple.', 'Si trabajas en feriado te pagan el triple')],
 'L08': [('Me da libre|el lunes 4.', 'Me da libre el lunes cuatro')],
 'L09': [('Viernes 1 de enero|de 2027, feriado:', 'Viernes primero de enero de dos mil veintisiete feriado'), ('Kevin trabajó|8 horas.', 'Kevin trabajó ocho horas')],
 'L10': [('Pero el lunes 4 de enero|no hubo descanso.', 'Pero el lunes cuatro de enero no hubo descanso')],
 'L11': [('No se puede, Kevin.|Hay mucho trabajo.', 'No se puede Kevin Hay mucho trabajo')],
 'L12': [('Y el viernes 29 de enero,', 'Y el viernes veintinueve de enero'), ('la boleta:|el sueldo de siempre.', 'la boleta el sueldo de siempre')],
 'L13': [('Y mi feriado…|no aparece.', 'Y mi feriado no aparece')],
 'L14': [('Esto dice la ley:', 'Esto dice la ley'), ('el 1 de enero|es feriado.', 'el primero de enero es feriado'), ('Si trabajas y no te dan|otro día de descanso,', 'Si trabajas y no te dan otro día de descanso'), ('ese día vale|el triple.', 'ese día vale el triple')],
 'L15': [('El sueldo de Kevin es de|S/&nbsp;50 al día:', 'El sueldo de Kevin es de cincuenta soles al día'), ('ese feriado vale|S/&nbsp;150.', 'ese feriado vale ciento cincuenta'), ('S/&nbsp;50 ya van|en su pago del mes:', 'Cincuenta ya van en su pago del mes'), ('le deben|S/&nbsp;100 más.', 'le deben cien más')],
 'L16': [('Y si no te pagan,|reclama por escrito,', 'Y si no te pagan reclama por escrito'), ('con pruebas: fotos,|chats y tu horario.', 'con pruebas fotos chats y tu horario')],
 'L17': [('Si no responden, pide|una inspección laboral,', 'Si no responden pide una inspección laboral'), ('con reserva|de identidad.', 'con reserva de identidad')],
 'L18': [('Para demandar|tienes 4 años,', 'Para demandar tienes cuatro años'), ('desde el día siguiente|en que dejas ese trabajo.', 'desde el día siguiente en que dejas ese trabajo')],
 'L19': [('Como te prometí:|con ayuda legal,', 'Como te prometí con ayuda legal'), ('Kevin reclamó por escrito,|con pruebas y a tiempo.', 'Kevin reclamó por escrito con pruebas y a tiempo')],
 'L21': [('En el Estudio Jurídico|Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos|a reclamar lo tuyo.', 'te ayudamos a reclamar lo tuyo')],
 'L22': [('Escríbenos por WhatsApp|al 942&nbsp;437&nbsp;464.', 'Escríbenos por WhatsApp al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en|todo el Perú 🇵🇪', 'Atendemos en todo el Perú')],
 'L23': [('Guárdalo, envíaselo a quien|trabaja en Año Nuevo y síguenos.', 'Guárdalo envíaselo a quien trabaja en Año Nuevo y síguenos')],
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
    if i == 'L22':   # «Atendemos…» entra cuando termina el último «cuatro» (lección del 29-dic)
        on = [s[0] for s in sgs if s[0] > 3.8]
        if on:
            cortes[1] = on[-1] - 0.03 if len(on) == 1 else min(on, key=lambda o: abs(o - (D['L22'] - 1.75))) - 0.03
    for k, tl in FIJO.get(i, {}).items():
        cortes[k] = tl
    for k, (disp, sp) in enumerate(chs):
        a, b = S[i] + cortes[k], S[i] + cortes[k + 1]
        CHT[i].append((round(a, 3), round(b, 3)))
        SUB.append({'t0': round(a, 3), 'tb': round(b, 3), 'lin': disp.split('|'), 'id': i})
for k in range(len(SUB)):
    nxt = SUB[k + 1]['t0'] if k + 1 < len(SUB) else TOTAL
    SUB[k]['t1'] = round(min(nxt, SUB[k]['tb'] + 0.55, E[SUB[k]['id']] + 0.3), 3) if k + 1 < len(SUB) else round(E['L23'] + 0.3, 3)
    if k + 1 < len(SUB) and nxt - SUB[k]['t1'] < 0.45:
        SUB[k]['t1'] = nxt

def ch(i, k, edge=0):
    return CHT[i][k][edge]

# ---------------------------------------------------------------- labios (apertura de boca por cuadro, por personaje)
def labios():
    n = int(TOTAL * FPS) + 2
    M = {'kevin': np.zeros(n), 'jefe': np.zeros(n), 'mila': np.zeros(n)}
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
    cambio = S['L14'] - 0.4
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
    print('audio ok; voz termina en', E['L23'])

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

# ---------------------------------------------------------------- utilería del reel del 31-dic (feriado del 1 de enero)
def boleta(chico=False, sello=''):
    c = ' chico' if chico else ''
    return (f'<div class="boleta{c}"><div class="bh">BOLETA DE PAGO</div><div class="bs">Enero de 2027 · Kevin</div>'
            '<div class="br"><span>Sueldo del mes</span><b>S/&nbsp;1&nbsp;500</b></div>'
            '<div class="br rojo" id="__ID__fer"><span>Feriado trabajado (1 de enero)</span><b>—</b></div>'
            '<div class="br tot"><span>Total a pagar</span><b>S/&nbsp;1&nbsp;500</b></div></div>')

def calendario(dia, mes, nombre, rot, cls=''):
    return (f'<div class="calg {cls}"><div class="calgh">{mes}</div><div class="calgn">{dia}</div><div class="calgd">{nombre}</div>'
            f'<div class="calgr">{rot}</div></div>')

def tab(i, etiqueta, fecha):
    return f'<div class="tab" id="tab{i}"><b>{etiqueta}</b><span>{fecha}</span></div>'

ICO_CAL = '<svg viewBox="0 0 64 64" width="64" height="64"><rect x="6" y="12" width="52" height="46" rx="8" fill="#fff" stroke="#B3192B" stroke-width="6"/><rect x="6" y="12" width="52" height="14" rx="6" fill="#B3192B"/><rect x="16" y="4" width="8" height="14" rx="3" fill="#B3192B"/><rect x="40" y="4" width="8" height="14" rx="3" fill="#B3192B"/></svg>'
ICO_CANDADO = '<svg viewBox="0 0 120 140" width="56" height="64"><path d="M30 62V40a30 30 0 0 1 60 0v22" fill="none" stroke="#FFD24A" stroke-width="14" stroke-linecap="round"/><rect x="12" y="60" width="96" height="74" rx="16" fill="#FFD24A"/><circle cx="60" cy="92" r="10" fill="#0F1D3A"/><rect x="55" y="96" width="10" height="20" rx="4" fill="#0F1D3A"/></svg>'

CLS = {}

def construir():
    ELS.clear(); SFX.clear(); CNTS.clear(); ACT.clear(); LLUVIA.clear(); CORTES.clear(); CLS.clear()
    fin = TOTAL
    PIE = 1700
    t_cierre = S['L21'] - 0.16
    e0 = S['L14'] - 0.12          # empieza la ley (todavía dentro de la historia)
    j0 = S['L19'] - 0.12          # «Como te prometí»
    # ---------- fijos: etiqueta, franja discreta y pestañas «HOY · MAÑANA · FIN DE MES»
    el('ilu', '<div class="ilu">Historia ilustrativa</div>', 'left:36px;top:358px;width:400px;height:46px;', COVER, e0 + 1.0, 'fade', 0.3, 'none', 0.1, parent='root', z=60)
    el('ilu2', '<div class="ilu">Historia ilustrativa</div>', 'left:36px;top:358px;width:400px;height:46px;', j0, t_cierre, 'fade', 0.3, 'none', 0.1, parent='root', z=60)
    el('marca', f'<div class="mk2"><img src="{LOGO}"><div><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(30)}</span></div></div>',
       'left:0;top:1790px;width:1080px;height:130px;', COVER, t_cierre, 'none', 0.1, 'none', 0.1, parent='root', z=55)
    # pestañas: entran con «hoy», «mañana» y «a fin de mes» (último tramo de L01)
    t3 = ch('L01', 3); d3 = E['L01'] - t3
    t_tab = [t3 + 0.02, t3 + d3 * 0.22, t3 + d3 * 0.52]
    TABS = [('HOY', 'Jue. 31 dic. 2026'), ('MAÑANA', 'Vie. 1 ene. 2027'), ('FIN DE MES', 'Vie. 29 ene. 2027')]
    b0 = S['L03'] - 0.12; c0 = S['L09'] - 0.12; d0 = S['L10'] - 0.12
    l15 = S['L15'] - 0.1
    for i, (et, fe) in enumerate(TABS):
        el(f'tab{i}w', tab(i, et, fe), f'left:{40 + i * 342}px;top:236px;width:316px;height:106px;', t_tab[i], t_cierre, 'pop', 0.3, 'none', 0.1, parent='root', z=61)
        SFX.append((t_tab[i], 'pop', 0.7))
    CLS['tab0'] = [[0, 'tab'], [b0, 'tab on'], [c0, 'tab'], [j0, 'tab done']]
    CLS['tab1'] = [[0, 'tab'], [c0, 'tab on'], [d0, 'tab'], [e0, 'tab on'], [l15, 'tab'], [j0, 'tab done']]
    CLS['tab2'] = [[0, 'tab'], [d0, 'tab on'], [e0, 'tab'], [l15, 'tab on'], [j0, 'tab done']]

    # ---------- A1: gancho — Kevin con la boleta de enero (sin el pago del feriado)
    a0 = COVER; a1 = ch('L01', 1) - 0.04
    cam('camA', a0, a1, [a0, a1, 1.0, 1.08, 0, 0, 0, 0], orig='540px 1150px')
    el('A_bg', img('bg_pol29.png'), full(), a0, a1, parent='camA', z=1)
    px, py = DS.mano('d', -26)
    actor('A_ke', 'kevin', 'triste', 540, PIE, 1000, a0, a1, 'camA', z=6, bd=-26, bi=-8, delante=DS.papel_trato(px + 4, py - 64, 1.25, firmado=False, titulo='BOLETA', fs=15), mira=(0, 8), seed=0.3)
    el('A_tag', '<div class="guarda">GUARDA ESTE VIDEO</div>', 'left:190px;top:240px;width:700px;height:100px;', a0, t_tab[0] - 0.06, 'pop', 0.3, 'none', 0.1, parent='root', z=62)
    SFX.extend([(T0, 'pop', 0.8)])
    # A2: inserto — la boleta: el feriado no aparece (adelanto del final)
    a2 = ch('L01', 2) - 0.04; CORTES.append(a1)
    cam('camA2', a1, a2, [a1, a2, 1.0, 1.08, 0, 0, 0, 0], orig='540px 900px')
    el('A2_bg', '<div class="mesa_bg"></div>', full(), a1, a2, parent='camA2', z=1)
    el('A2_bo', boleta().replace('__ID__', 'A2'), 'left:110px;top:420px;width:860px;height:640px;', a1, a2, parent='camA2', z=3)
    t_s1 = a1 + 0.55
    el('A2_st', '<div class="sellito2">LE DEBEN S/&nbsp;100</div>', 'left:250px;top:1086px;width:580px;height:112px;', t_s1, a2, 'stamp', 0.28, 'none', 0.1, parent='camA2', z=6)
    SFX.extend([(a1, 'whoosh', 0.5), (t_s1, 'sello', 0.6)])
    # A3: título grande + pestañas; luego el candado (L02)
    a3 = b0; CORTES.append(a2)
    cam('camA3', a2, a3, [a2, a3, 1.0, 1.06, 0, 0, 0, 0], orig='540px 1000px')
    el('A3_bg', img('bg_pol31_sin.png', 'transform:scale(1.2);transform-origin:50% 60%'), full(), a2, a3, parent='camA3', z=1)
    actor('A3_ke', 'kevin', 'nervioso', 540, 2100, 1400, a2, a3, 'camA3', z=6, bd=6, bi=6, mira=(0, 0), seed=0.8)
    el('A3_tit', '<div class="titg">¿TRABAJAS EL<br><b>1 DE ENERO?</b></div>', 'left:60px;top:430px;width:960px;height:260px;', a2 + 0.05, S['L02'] - 0.05, 'pop', 0.35, 'none', 0.1, parent='root', z=59)
    el('A3_lk', f'<div class="lockh2"><div class="lki">{LOCK_C}</div><div>Al final te digo<br><b>qué hizo Kevin</b></div></div>', 'left:220px;top:440px;width:640px;height:150px;', S['L02'] - 0.05, a3, 'pop', 0.3, 'none', 0.1, parent='root', z=59)
    SFX.extend([(a2, 'whoosh', 0.45), (a2 + 0.05, 'pop', 0.8), (S['L02'] - 0.05, 'candado', 0.9)])

    # ---------- B: HOY, jueves 31 — en la pollería
    bA = S['L04'] - 0.1; CORTES.append(b0)
    cam('camB', b0, bA, [b0, bA, 1.0, 1.05, 0, 0, 0, 0], orig='540px 1200px')
    el('B_bg', img('bg_pol31.png'), full(), b0, bA, parent='camB', z=1)
    actor('B_je', 'jefe', 'serio', 250, PIE, 1000, b0, bA, 'camB', z=6, bd=8, bi=-14, mira=(10, 0), seed=0.2)
    actor('B_ke', 'kevin', 'neutra', 830, PIE, 1000, b0, bA, 'camB', z=6, bd=6, bi=8, mira=(-10, 0), seed=1.1)
    el('B_n1', '<div class="nom jefe">SU JEFE</div>', 'left:384px;top:760px;width:250px;height:70px;', b0 + 0.3, bA, 'pop', 0.25, 'none', 0.1, parent='camB', z=12)
    el('B_n2', '<div class="nom kevin">KEVIN</div>', 'left:700px;top:620px;width:260px;height:70px;', ch('L03', 1) + 0.1, bA, 'pop', 0.25, 'none', 0.1, parent='camB', z=12)
    SFX.extend([(b0, 'whoosh', 0.45), (b0 + 0.3, 'pop', 0.6), (ch('L03', 1) + 0.1, 'pop', 0.6)])
    # B2: el jefe — «el primero abrimos temprano»
    bB = S['L05'] - 0.1; CORTES.append(bA)
    cam('camB2', bA, bB, [bA, bB, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('B2_bg', img('bg_pol31_sin.png', 'transform:scale(1.45);transform-origin:20% 60%'), full(), bA, bB, parent='camB2', z=1)
    actor('B2_je', 'jefe', 'serio', 540, 2360, 1860, bA, bB, 'camB2', bd=-20, bi=-10, mira=(6, 0), seed=0.5)
    # B3: Kevin — «pero el primero es feriado»
    bC = S['L06'] - 0.1; CORTES.append(bB)
    cam('camB3', bB, bC, [bB, bC, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('B3_bg', img('bg_pol31_sin.png', 'transform:scale(1.45);transform-origin:85% 60%'), full(), bB, bC, parent='camB3', z=1)
    actor('B3_ke', 'kevin', 'nervioso', 540, 2360, 1860, bB, bC, 'camB3', bd=-14, bi=8, mira=(-6, 0), seed=0.9)
    # B4: el jefe — «te doy libre el lunes 4» (la promesa)
    bD = S['L07'] - 0.12; CORTES.append(bC)
    cam('camB4', bC, bD, [bC, bD, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('B4_bg', img('bg_pol31_sin.png', 'transform:scale(1.45);transform-origin:20% 60%'), full(), bC, bD, parent='camB4', z=1)
    actor('B4_je', 'jefe', 'feliz', 540, 2360, 1860, bC, bD, 'camB4', bd=-30, bi=-10, mira=(6, -2), seed=0.4)
    t_pr = E['L06'] - 0.25
    el('B4_pr', f'<div class="chipm reloj">{ICO_CAL}<span>Promesa: libre el lunes 4</span></div>', 'left:110px;top:430px;width:860px;height:110px;', t_pr, bD, 'pop', 0.3, 'none', 0.1, parent='root', z=57)
    SFX.append((t_pr, 'pop', 0.8))
    # B5: esa noche, en casa (11:50 p. m.) — Mila y Kevin
    bE = S['L08'] - 0.1; bF = c0; CORTES.extend([bD, bE])
    cam('camB5', bD, bE, [bD, bE, 1.0, 1.03, 0, 0, 0, 0], orig='540px 1200px')
    el('B5_bg', img('bg_sala.png'), full(), bD, bE, parent='camB5', z=1)
    fuegos('B5', bD, bE, 'camB5', [(200, 520, 170, '#F5C84C'), (400, 620, 150, '#C084FC')])
    actor('B5_mi', 'mila', 'feliz', 290, PIE, 1000, bD, bE, 'camB5', z=6, bd=-20, bi=6, mira=(10, 0), seed=0.6)
    actor('B5_ke', 'kevin', 'neutra', 790, PIE, 1000, bD, bE, 'camB5', z=6, bd=6, bi=-14, mira=(-10, 0), seed=1.3)
    el('B5_n', '<div class="nom mila">MILA, SU ESPOSA</div>', 'left:40px;top:414px;width:480px;height:62px;', bD + 0.25, bE, 'pop', 0.25, 'none', 0.1, parent='root', z=57)
    SFX.extend([(bD, 'whoosh', 0.45), (bD + 0.4, 'boom', 0.3), (bD + 0.25, 'pop', 0.6)])
    LLUVIA.append((bD, bF, 0.15))
    cam('camB6', bE, bF, [bE, bF, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('B6_bg', img('bg_sala_sin.png', 'transform:scale(1.6);transform-origin:95% 45%'), full(), bE, bF, parent='camB6', z=1)
    el('B6_cs', '<div class="consejo"><b>CONSEJO</b><span>Pide por escrito tu día de descanso</span></div>', 'left:60px;top:410px;width:960px;height:120px;', bE + 0.15, bF, 'down', 0.3, 'none', 0.1, parent='root', z=57)
    actor('B6_ke', 'kevin', 'feliz', 540, 2360, 1860, bE, bF, 'camB6', bd=-14, bi=8, mira=(-6, -2), seed=0.5)
    SFX.extend([(bE, 'whoosh', 0.35), (bE + 0.15, 'pop', 0.7)])

    # ---------- C: MAÑANA, viernes 1 de enero (feriado) — Kevin trabaja 8 horas
    cA = ch('L09', 1) - 0.05; c1 = d0; CORTES.extend([c0, cA])
    cam('camC', c0, cA, [c0, cA, 1.0, 1.05, 0, 0, 0, 0], orig='540px 1200px')
    el('C_bg', img('bg_pol01_nm.png'), full(), c0, cA, parent='camC', z=1)
    hx, hy = DS.mano('d', -40)
    actor('C_ke', 'kevin', 'serio', 760, PIE, 1000, c0, cA, 'camC', z=6, bd=-40, bi=10, mira=(-8, 0), seed=0.7)
    el('C_fer', '<div class="chipm">FERIADO</div>', 'left:180px;top:1180px;width:420px;height:110px;', c0 + 0.3, cA, 'stamp', 0.28, 'none', 0.1, parent='camC', z=9)
    el('C_cs', '<div class="consejo"><b>CONSEJO</b><span>Guarda fotos de tu entrada y salida</span></div>', 'left:60px;top:410px;width:960px;height:120px;', c0 + 0.6, cA, 'down', 0.3, 'none', 0.1, parent='root', z=57)
    SFX.extend([(c0, 'whoosh', 0.45), (c0 + 0.3, 'sello', 0.5), (c0 + 0.6, 'pop', 0.6)])
    cam('camC2', cA, c1, [cA, c1, 1.02, 1.1, 0, 0, 0, 0], orig='540px 900px')
    el('C2_bg', img('bg_pol01_sin.png', 'transform:scale(1.45);transform-origin:85% 60%'), full(), cA, c1, parent='camC2', z=1)
    actor('C2_ke', 'kevin', 'nervioso', 540, 2360, 1860, cA, c1, 'camC2', bd=-30, bi=-10, mira=(0, 4), seed=0.2)
    el('C2_h', f'<div class="chipm reloj">{ICO_RELOJ}<span id="cnt8">0</span><span>horas en feriado</span></div>', 'left:130px;top:430px;width:820px;height:110px;', cA + 0.05, c1, 'pop', 0.3, 'none', 0.1, parent='root', z=57)
    CNTS.append(['cnt8', cA + 0.1, E['L09'] - 0.55, 8, ''])
    SFX.extend([(cA, 'whoosh', 0.4), (cA + 0.05, 'pop', 0.8)])
    for k in range(8):
        SFX.append((cA + 0.15 + k * (E['L09'] - cA - 0.75) / 8, 'tick', 0.7))

    # ---------- D: FIN DE MES — el lunes 4 no hubo descanso; la boleta del 29 de enero
    dA = S['L11'] - 0.1; CORTES.append(d0)
    cam('camD', d0, dA, [d0, dA, 1.0, 1.08, 0, 0, 0, 0], orig='540px 900px')
    el('D_bg', '<div class="mesa_bg amarilla"></div>', full(), d0, dA, parent='camD', z=1)
    el('D_cal', calendario('4', 'ENERO 2027', 'LUNES', 'Día libre'), 'left:270px;top:470px;width:540px;height:620px;', d0, dA, parent='camD', z=3)
    t_x = ch('L10', 0) + D['L10'] * 0.62
    el('D_x', '<div class="sellito2">SIN DESCANSO</div>', 'left:220px;top:980px;width:640px;height:120px;', t_x, dA, 'stamp', 0.28, 'none', 0.1, parent='camD', z=6)
    SFX.extend([(d0, 'whoosh', 0.45), (t_x, 'sello', 0.6)])
    dB = S['L12'] - 0.12; CORTES.append(dA)
    cam('camD2', dA, dB, [dA, dB, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('D2_bg', img('bg_pol04_sin.png', 'transform:scale(1.45);transform-origin:20% 60%'), full(), dA, dB, parent='camD2', z=1)
    actor('D2_je', 'jefe', 'serio', 540, 2360, 1860, dA, dB, 'camD2', bd=-40, bi=-10, mira=(6, 0), seed=0.8)
    el('D2_d', '<div class="chipj">Lunes 4 de enero de 2027</div>', 'left:160px;top:430px;width:760px;height:96px;', dA + 0.05, dB, 'pop', 0.3, 'none', 0.1, parent='root', z=57)
    SFX.append((dA + 0.05, 'pop', 0.6))
    # D3: viernes 29 — la boleta
    dC = ch('L12', 1) - 0.05; dD = S['L13'] - 0.12; CORTES.extend([dB, dC])
    cam('camD3', dB, dC, [dB, dC, 1.0, 1.05, 0, 0, 0, 0], orig='540px 1200px')
    el('D3_bg', img('bg_pol29.png'), full(), dB, dC, parent='camD3', z=1)
    actor('D3_je', 'jefe', 'neutra', 250, PIE, 1000, dB, dC, 'camD3', z=6, bd=-30, bi=6, mira=(10, 0), seed=0.4)
    actor('D3_ke', 'kevin', 'neutra', 830, PIE, 1000, dB, dC, 'camD3', z=6, bd=-26, bi=8, delante=DS.papel_trato(px + 4, py - 64, 1.25, firmado=False, titulo='BOLETA', fs=15), mira=(-10, 4), seed=1.0)
    SFX.append((dB, 'whoosh', 0.45))
    cam('camD4', dC, dD, [dC, dD, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('D4_bg', '<div class="mesa_bg"></div>', full(), dC, dD, parent='camD4', z=1)
    el('D4_bo', boleta().replace('__ID__', 'D4'), 'left:110px;top:420px;width:860px;height:640px;', dC, dD, parent='camD4', z=3)
    t_ov = ch('L12', 1) + 0.5
    el('D4_ch', '<div class="sellito2 azulado">EL SUELDO DE SIEMPRE</div>', 'left:150px;top:1086px;width:780px;height:108px;', t_ov, dD, 'stamp', 0.28, 'none', 0.1, parent='camD4', z=6)
    SFX.extend([(dC, 'whoosh', 0.4), (t_ov, 'sello', 0.5)])
    # D5: Kevin — «y mi feriado… no aparece»
    dE = e0; CORTES.append(dD)
    cam('camD5', dD, dE, [dD, dE, 1.02, 1.1, 0, 0, 0, 0], orig='540px 900px')
    el('D5_bg', img('bg_pol29_sin.png', 'transform:scale(1.45);transform-origin:85% 60%'), full(), dD, dE, parent='camD5', z=1)
    actor('D5_ke', 'kevin', 'triste', 600, 2360, 1860, dD, dE, 'camD5', bd=8, bi=-10, mira=(-8, 8), seed=0.6)
    el('D5_bo', boleta(True).replace('__ID__', 'D5'), 'left:36px;top:420px;width:330px;height:360px;', dD, e0 + 1.4, 'pop', 0.3, 'none', 0.1, parent='root', z=56)

    # ---------- E: lo que dice la ley (insertos de la historia cada 2–3 s)
    SFX.append((e0 - 0.15, 'whoosh', 0.7))

    def estudio(pre, t0, t1, z0, z1, carta):
        cam(pre, t0, t1, [t0, t1, min(z0, 1.02), min(z1, 1.02), 0, 0, 0, 0], orig='540px 900px')
        el(pre + '_bg', img('bg_estudio.png'), full(), t0, t1, parent=pre, z=1)
        el(pre + '_pl', f'<div class="placa2"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:36px;top:400px;width:430px;height:190px;', t0, t1, parent=pre, z=3)
        el(pre + '_fr', img('Francisco_terno_azul.png'), char(250, 1196, 640), t0, t1, 'none', 0.1, 'none', 0.1, loop='breath', parent=pre, z=5)
        el(pre + '_es', escritorio(), 'left:0;top:1400px;width:1080px;height:420px;', t0, t1, parent=pre, z=7)
        el(pre + '_c', carta, 'left:486px;top:400px;width:520px;height:860px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=pre, z=6)

    def franja(id_, texto, t0, t1, top=410):
        el(id_, f'<div class="franja">{texto}</div>', f'left:60px;top:{top}px;width:960px;height:120px;', t0, t1, 'down', 0.3, 'none', 0.1, parent='root', z=57)

    # E1: Kevin con la boleta mientras entra «Lo que dice la ley»
    p1 = ch('L14', 1) - 0.05
    cam('camE1', e0, p1, [e0, p1, 1.0, 1.04, 0, 0, 0, 0], orig='540px 900px')
    el('E1_bg', img('bg_pol29_sin.png', 'transform:scale(1.45);transform-origin:85% 60%'), full(), e0, p1, parent='camE1', z=1)
    actor('E1_ke', 'kevin', 'decidida', 600, 2360, 1860, e0, p1, 'camE1', bd=8, bi=-10, mira=(-8, -4), seed=0.3)
    el('E_tag', '<div class="guarda azul">LO QUE DICE LA LEY</div>', 'left:390px;top:440px;width:650px;height:100px;', e0 + 0.05, p1, 'down', 0.35, 'none', 0.1, parent='root', z=58)
    # E2: art. 6 — el 1 de enero es feriado
    p2 = ch('L14', 2) - 0.05; CORTES.append(p1)
    c6 = ('<div class="ley"><div class="leyh">ART. 6 · D. LEG. 713</div>'
          + '<div class="calmini"><div class="calgh">ENERO</div><div class="calgn">1</div><div class="calgd">AÑO NUEVO</div></div>'
          + '<div class="leyt2">El 1 de enero <b>es feriado</b></div><div class="leyp2">Descanso remunerado</div></div>')
    estudio('camE2', p1, p2, 1.0, 1.04, c6)
    SFX.append((p1, 'pop', 0.9))
    # E3: inserto — Kevin trabajando el feriado
    p3 = ch('L14', 3) - 0.05; CORTES.append(p2)
    cam('camE3', p2, p3, [p2, p3, 1.0, 1.06, 0, 0, 0, 0], orig='540px 1200px')
    el('E3_bg', img('bg_pol01_sin.png', 'transform:scale(1.45);transform-origin:85% 60%'), full(), p2, p3, parent='camE3', z=1)
    actor('E3_ke', 'kevin', 'serio', 540, 2360, 1860, p2, p3, 'camE3', z=6, bd=-30, bi=-10, mira=(0, 2), seed=0.1)
    franja('E3_f', 'Trabajó y <b>no le dieron otro día</b> de descanso', p2, p3, top=430)
    # E4: art. 9 — vale el triple
    p4 = l15; CORTES.append(p3)
    c9 = ('<div class="ley"><div class="leyh">ART. 9 · D. LEG. 713</div><div class="leyt2">Feriado trabajado <b>sin descanso sustitutorio</b></div>'
          '<div class="x3">×3</div><div class="leyp2">Pago del feriado + pago por el día trabajado + sobretasa del 100&nbsp;%</div></div>')
    estudio('camE4', p3, p4, 1.0, 1.05, c9)
    SFX.extend([(p3, 'pop', 0.9), (p3 + 0.35, 'ding', 0.35)])

    # ---------- F: el cálculo (tarjeta que se va llenando) e insertos
    q1 = ch('L15', 2) - 0.05; q2 = ch('L15', 3) - 0.05; q3 = S['L16'] - 0.1; CORTES.extend([l15, q1, q2])
    def calc(pre):
        return ('<div class="calc">'
                '<div class="calch">EL CÁLCULO DE KEVIN</div>'
                f'<div class="calcr" id="{pre}A">S/&nbsp;1&nbsp;500 al mes ÷ 30 = <b>S/&nbsp;50 al día</b></div>'
                f'<div class="bloques"><div class="blq" id="{pre}B0"><b>S/&nbsp;50</b><span>Feriado</span></div>'
                f'<div class="blq" id="{pre}B1"><b>S/&nbsp;50</b><span>Día trabajado</span></div>'
                f'<div class="blq" id="{pre}B2"><b>S/&nbsp;50</b><span>Sobretasa 100&nbsp;%</span></div></div>'
                f'<div class="calct" id="{pre}T">Ese feriado vale <b>S/&nbsp;150</b></div>'
                f'<div class="calcd" id="{pre}D">Le deben <b>S/&nbsp;100</b> más</div></div>')
    fA = S['L15'] + 1.45; fB = ch('L15', 1) - 0.05; CORTES.extend([fB])
    # inserto: Kevin y su jornal (S/ 1 500 al mes ÷ 30 → S/ 50 al día)
    cam('camF1', l15, fB, [l15, fB, 1.0, 1.08, 0, 0, 0, 0], orig='540px 900px')
    el('F1_bg', img('bg_pol29_sin.png', 'transform:scale(1.45);transform-origin:85% 60%'), full(), l15, fB, parent='camF1', z=1)
    actor('F1_ke', 'kevin', 'serio', 540, 2360, 1860, l15, fB, 'camF1', bd=8, bi=-10, mira=(0, 0), seed=0.7)
    el('F1_c1', '<div class="chipm azulc">S/&nbsp;1&nbsp;500 al mes ÷ 30</div>', 'left:140px;top:430px;width:800px;height:110px;', l15 + 0.15, fA, 'pop', 0.3, 'none', 0.1, parent='root', z=57)
    el('F1_ch', '<div class="chipm verde">= S/&nbsp;50 al día</div>', 'left:240px;top:430px;width:600px;height:110px;', fA, fB, 'pop', 0.3, 'none', 0.1, parent='root', z=57)
    SFX.extend([(l15, 'whoosh', 0.4), (l15 + 0.15, 'pop', 0.8), (fA, 'pop', 0.8)])
    cam('camF1b', fB, q1, [fB, q1, 1.0, 1.03, 0, 0, 0, 0], orig='540px 900px')
    el('F1b_bg', '<div class="cierrebg"></div>', full(), fB, q1, parent='camF1b', z=1)
    el('F1b_c', calc('cH'), 'left:70px;top:420px;width:940px;height:860px;', fB, q1, parent='camF1b', z=3)
    tB = ch('L15', 1)
    CLS['cHA'] = [[0, 'calcr on']]
    CLS['cHB0'] = [[0, 'blq'], [tB + 0.05, 'blq on']]
    CLS['cHB1'] = [[0, 'blq'], [tB + 0.35, 'blq on']]
    CLS['cHB2'] = [[0, 'blq'], [tB + 0.65, 'blq on']]
    CLS['cHT'] = [[0, 'calct'], [tB + 0.95, 'calct on']]
    CLS['cHD'] = [[0, 'calcd']]
    SFX.extend([(fB, 'whoosh', 0.35), (tB + 0.05, 'tick', 1.0), (tB + 0.35, 'tick', 1.0), (tB + 0.65, 'tick', 1.0), (tB + 0.95, 'ding', 0.35)])
    # F2: inserto — Kevin revisa su boleta: S/ 50 ya van en el sueldo
    cam('camF2', q1, q2, [q1, q2, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('F2_bg', '<div class="mesa_bg"></div>', full(), q1, q2, parent='camF2', z=1)
    el('F2_bo', boleta().replace('__ID__', 'F2'), 'left:110px;top:560px;width:860px;height:640px;', q1, q2, parent='camF2', z=3)
    franja('F2_f', 'S/&nbsp;50 del feriado <b>ya van en el sueldo</b>', q1, q2, top=420)
    SFX.append((q1, 'whoosh', 0.4))
    # F3: la tarjeta completa: le deben S/ 100 más
    cam('camF3', q2, q3, [q2, q3, 1.0, 1.04, 0, 0, 0, 0], orig='540px 900px')
    el('F3_bg', '<div class="cierrebg"></div>', full(), q2, q3, parent='camF3', z=1)
    el('F3_c', calc('cG'), 'left:70px;top:420px;width:940px;height:860px;', q2, q3, parent='camF3', z=3)
    CLS['cGA'] = [[0, 'calcr on']]
    CLS['cGB0'] = [[0, 'blq on ok']]
    CLS['cGB1'] = [[0, 'blq on'], [q2 + 0.3, 'blq on debe']]
    CLS['cGB2'] = [[0, 'blq on'], [q2 + 0.3, 'blq on debe']]
    CLS['cGT'] = [[0, 'calct on']]
    CLS['cGD'] = [[0, 'calcd'], [q2 + 0.45, 'calcd on']]
    SFX.extend([(q2, 'whoosh', 0.4), (q2 + 0.45, 'sello', 0.6)])

    # ---------- G: reclama por escrito (inserto) y guarda pruebas (tarjeta)
    g1 = ch('L16', 1) - 0.05; g2 = S['L17'] - 0.1; CORTES.extend([q3, g1])
    cam('camG', q3, g1, [q3, g1, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('G_bg', img('bg_pol29_sin.png', 'transform:scale(1.45);transform-origin:50% 60%'), full(), q3, g1, parent='camG', z=1)
    wx, wy = DS.mano('d', 46)
    actor('G_ke', 'kevin', 'decidida', 300, 2340, 1820, q3, g1, 'camG', bd=40, bi=-16, mira=(10, -2), seed=0.4)
    el('G_doc', svgbox(DS.papel_trato(110, 125, 1.6, firmado=False, titulo='RECLAMO', fs=16), '0 0 220 250'), 'left:590px;top:990px;width:270px;height:300px;', q3 + 0.1, g1, 'pop', 0.3, 'none', 0.1, parent='camG', z=8)
    franja('G_f', 'Reclama <b>por escrito</b>', q3, g1)
    filasP = [('Fotos de tu día de trabajo', 'ok'), ('Chats con tu jefe', 'ok'), ('Tu horario', 'ok')]
    cPR = ley('LPR', 'CONSEJO DEL ESTUDIO', 'Guarda tus pruebas', filasP).replace('<div class="leyt">Guarda tus pruebas</div>', '<div class="leyt">Guarda tus pruebas</div><div class="icoley chico2">' + svgbox('<rect x="52" y="8" width="76" height="132" rx="14" fill="#22252E" stroke="#17161A" stroke-width="6"/><rect x="60" y="24" width="60" height="96" rx="6" fill="#E9E2D6"/><circle cx="90" cy="62" r="16" fill="#FFD24A" stroke="#17161A" stroke-width="4"/><rect x="68" y="86" width="44" height="8" rx="4" fill="#1A9E4B"/><rect x="68" y="100" width="30" height="8" rx="4" fill="#9AA3AF"/>', '0 0 180 150') + '</div>', 1)
    estudio('camG2', g1, g2, 1.0, 1.04, cPR)
    SFX.append((g1, 'pop', 0.9))

    # ---------- H: inspección laboral (tarjeta) y reserva de identidad (inserto)
    h1 = ch('L17', 1) - 0.05; h2 = S['L18'] - 0.1; CORTES.extend([g2, h1])
    cIN = ('<div class="ley"><div class="leyh">INSPECCIÓN DE TRABAJO</div><div class="leyt">Si no responden…</div>'
           '<div class="icoley">' + svgbox('<rect x="30" y="16" width="100" height="124" rx="10" fill="#FFFDF6" stroke="#17161A" stroke-width="6"/><rect x="58" y="6" width="44" height="22" rx="6" fill="#C9A040" stroke="#17161A" stroke-width="5"/>' + ''.join(f'<rect x="46" y="{46 + 18 * k}" width="68" height="7" rx="3" fill="#9AA3AF"/>' for k in range(4)) + '<circle cx="128" cy="112" r="26" fill="none" stroke="#FFD24A" stroke-width="9"/><path d="M146 130 l20 20" stroke="#FFD24A" stroke-width="11" stroke-linecap="round"/>', '0 0 180 160') + '</div>'
           '<div class="leyt2" id="LINt">Pide una <b>inspección laboral</b></div><div class="leypie">Sunafil o, en algunas microempresas, la autoridad regional de trabajo</div></div>')
    estudio('camH', g2, h1, 1.0, 1.04, cIN)
    CLS['LINt'] = [[0, 'leyt2 oculto'], [S['L17'] + 1.0, 'leyt2']]
    SFX.append((g2, 'pop', 0.9))
    cam('camH2', h1, h2, [h1, h2, 1.0, 1.06, 0, 0, 0, 0], orig='540px 900px')
    el('H2_bg', img('bg_sala_sin.png', 'transform:scale(1.6);transform-origin:95% 45%'), full(), h1, h2, parent='camH2', z=1)
    qx, qy = DS.mano('d', -30)
    actor('H2_ke', 'kevin', 'decidida', 540, 2360, 1840, h1, h2, 'camH2', bd=-30, bi=-14, delante=DS.celular(qx + 6, qy - 92, 1.6), mira=(14, 10), seed=0.5)
    el('H2_f', f'<div class="franja">{ICO_CANDADO}Con <b>reserva de identidad</b></div>', 'left:60px;top:430px;width:960px;height:120px;', h1, h2, 'down', 0.3, 'none', 0.1, parent='root', z=57)

    # ---------- I: 4 años para demandar (Ley 27321)
    i1 = j0; CORTES.append(h2)
    c4 = ('<div class="ley"><div class="leyh">LEY 27321</div><div class="anios"><b id="cnt4">4</b><span>años</span></div>'
          '<div class="leyt2">para demandar</div><div class="leyp2" id="L4p">desde el día siguiente en que dejas ese trabajo</div></div>')
    estudio('camI', h2, i1, 1.0, 1.05, c4)
    CLS['cnt4'] = [[0, '']]
    CLS['L4p'] = [[0, 'leyp2 oculto'], [ch('L18', 1) + 0.05, 'leyp2']]
    SFX.extend([(h2, 'pop', 0.9), (ch('L18', 1) + 0.05, 'tick', 1.0)])
    FILAS = {'LPR_f0': ch('L16', 1) + 0.55, 'LPR_f1': ch('L16', 1) + 0.95, 'LPR_f2': ch('L16', 1) + 1.3}
    SFX.append((S['L17'] + 1.0, 'tick', 1.0))
    for idf, tt in FILAS.items():
        SFX.append((tt, 'tick', 1.0))

    # ---------- J: «Como te prometí» — Kevin reclamó (lista) y el reclamo recibido
    jA = ch('L19', 1) - 0.05; CORTES.extend([j0, jA])
    cam('camJ', j0, jA, [j0, jA, 1.0, 1.04, 0, 0, 0, 0], orig='540px 1100px')
    el('J_bg', img('bg_pol29_nm.png'), full(), j0, jA, parent='camJ', z=1)
    fx_, fy_ = DS.mano('d', -60)
    actor('J_ke', 'kevin', 'decidida', 540, PIE, 1000, j0, jA, 'camJ', bd=-60, bi=-16, delante=DS.carpeta(fx_ - 40, fy_ - 120, 'RECLAMO', 17), mira=(0, 0), seed=0.2)
    lst = ('<div class="lst2"><div class="lsth2">LO QUE HIZO KEVIN</div>'
           '<div class="li2" id="li0"><i></i>Con ayuda legal</div><div class="li2" id="li1"><i></i>Reclamó por escrito</div>'
           '<div class="li2" id="li2"><i></i>Con pruebas y a tiempo</div></div>')
    el('J_lst', lst, 'left:70px;top:420px;width:940px;height:256px;', j0 + 0.1, t_cierre, 'down', 0.35, 'none', 0.1, parent='root', z=56)
    LIS = [S['L19'] + 1.2, jA + 0.6, jA + 1.6]
    for tt in LIS:
        SFX.append((tt, 'tick', 1.0))
    cam('camJ2', jA, t_cierre, [jA, t_cierre, 1.0, 1.06, 0, 0, 0, 0], orig='540px 800px')
    el('J2_bg', '<div class="mesa_bg"></div>', full(), jA, t_cierre, parent='camJ2', z=1)
    doc = ('<div class="papel doc"><div class="ph">RECLAMO</div><div class="pl"></div><div class="pl c"></div>'
           '<div class="pt">Pido el pago del feriado del 1 de enero de 2027, que trabajé sin descanso sustitutorio.</div>'
           '<div class="pf"><span>Kevin</span><span></span></div></div>')
    el('J2_doc', doc, 'left:170px;top:700px;width:740px;height:600px;', jA, t_cierre, 'none', 0.1, 'none', 0.1, parent='camJ2', z=3)
    t_st = jA + 0.9
    el('J2_st', '<div class="sellito2 verde chico">RECIBIDO</div>', 'left:540px;top:1150px;width:370px;height:104px;', t_st, t_cierre, 'stamp', 0.28, 'none', 0.1, parent='camJ2', z=6)
    SFX.extend([(jA, 'whoosh', 0.45), (t_st, 'sello', 0.8)])

    # ---------- K: el Estudio (los 3 abogados al decir el nombre) y el WhatsApp
    o0 = t_cierre; CORTES.append(o0)
    el('K_bg2', '<div class="cierrebg"></div>', full(), o0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=20)
    SFX.append((o0 - 0.2, 'whoosh', 0.8))
    el('K_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:250px;width:700px;height:236px;', o0 + 0.1, fin, 'down', 0.45, 'none', 0.1, parent='root', z=22)
    n_1 = S['L22'] - 0.2; CORTES.append(n_1)
    cam('camK0', o0, n_1, [o0, n_1, 1.0, 1.05, 0, 0, 0, 0], z=21, orig='540px 1000px', parent='root')
    hG = 620
    for k, (nombre, cx) in enumerate((('Abogada_terno_guinda', 250), ('Francisco_terno_azul', 540), ('Abogado_terno_plomo', 830))):
        el(f'K0_t{k}', img(f'{nombre}.png'), char(cx, 1166, hG), o0 + 0.12 * k, n_1, 'up', 0.35, 'none', 0.1, loop='breath', parent='camK0', z=6 if k == 1 else 5)
    el('K_chip', '<div class="chip azul" style="font-size:31px">Laboral · Feriados · Beneficios</div>', 'left:150px;top:500px;width:780px;height:74px;', ch('L21', 1) - 0.1, n_1, 'pop', 0.3, 'none', 0.1, parent='root', z=23)
    SFX.append((ch('L21', 1) - 0.1, 'pop', 0.9))
    hH = 380; piesH = 1262
    cam('camK', n_1, fin, [n_1, fin, 1.0, 1.03, 0, 0, 0, 0], z=21, orig='540px 1150px', parent='root')
    for k, (nombre, cx) in enumerate((('Abogada_terno_guinda', 330), ('Francisco_terno_azul', 540), ('Abogado_terno_plomo', 750))):
        el(f'K_t{k}', img(f'{nombre}.png'), char(cx, piesH, hH), n_1, fin, 'none', 0.1, 'none', 0.1, loop='breath', parent='camK', z=6 if k == 1 else 5)
    el('K_wa', whatsapp(), 'left:110px;top:510px;width:860px;height:322px;', n_1, S['L23'] - 0.2, 'pop', 0.4, 'none', 0.1, parent='root', z=24)
    el('K_peru2', f'<div class="waperu2">Atendemos en todo el Perú {bandera(44)}</div>', 'left:110px;top:760px;width:860px;height:56px;', ch('L22', 1) - 0.05, S['L23'] - 0.2, 'fade', 0.25, 'none', 0.1, parent='root', z=25)
    SFX.extend([(ch('L22', 1) - 0.1, 'ding', 0.4)])
    el('K_cta', cta(), 'left:110px;top:512px;width:860px;height:262px;', S['L23'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', parent='root', z=24)
    SFX.append((S['L23'] - 0.2, 'pop', 0.9))
    t_sig = E['L23'] - 0.55
    t_tap = min(t_sig + 1.1, fin - 0.6)
    el('K_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:806px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', parent='root', z=25)
    el('K_tap', '<div class="tap"></div>', 'left:666px;top:794px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, parent='root', z=26)
    el('K_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:806px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, parent='root', z=25)
    t_btn = E['L23'] + 0.30
    el('K_btn', f'<div class="wabtn">{WAICO}<b>942&nbsp;437&nbsp;464</b></div>', 'left:220px;top:1318px;width:640px;height:104px;', t_btn, fin, 'pop', 0.35, 'none', 0.1, loop='pulse', parent='root', z=46)
    el('K_mail', '<div class="mailf">Estudio Jurídico Aspillaga &amp; Asociados</div>', 'left:240px;top:1430px;width:600px;height:46px;', t_btn, fin, 'fade', 0.3, 'none', 0.1, parent='root', z=46)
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
const CLSM=__CLS__; const E=__ELS__; const SUB=__SUB__; const CNTS=__CNT__; const WA=__WA__; const ACT=__ACT__; const MO=__MO__; const FIL=__FIL__; const LIS=__LIS__;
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
 for(const k in CLSM){const n=document.getElementById(k); if(!n) continue; let c=CLSM[k][0][1]; for(const p of CLSM[k]){ if(t>=p[0]) c=p[1]; } if(n.className!==c) n.className=c;}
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
    wa = [S['L22'] + 1.50, S['L22'] + 2.66, S['L22'] + 3.72, S['L23'] - 0.2]
    js = (JS.replace('__ELS__', json.dumps(els)).replace('__SUB__', json.dumps(SUB, ensure_ascii=False)).replace('__CNT__', json.dumps(CNTS))
          .replace('__WA__', json.dumps(wa)).replace('__ACT__', json.dumps(ACT)).replace('__MO__', json.dumps(labios()))
          .replace('__FIL__', json.dumps(FILAS_T)).replace('__LIS__', json.dumps(LIS_T)).replace('__CLS__', json.dumps(CLS)))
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
        html_doc(); print('html ok', len(ELS), 'elementos; fin voz', E['L23'])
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

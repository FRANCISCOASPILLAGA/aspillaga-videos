"""Reel 3 del lunes 28-dic-2026 — molde «caricatura oficial con pantallita de la prueba y píldoras» (piloto).
Consumidor: departamento en planos que no entregan (Ley 29571, arts. 77.2 f, 24.1, 121 y 115.1 f).
Uso: python3 build.py audio | html | preview t1,t2,... | frames
"""
import json, os, re, sys, math, subprocess, html
import numpy as np, soundfile as sf

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = f'{BASE}/img'
FPS = 30
TOTAL = 90.0
COVER = 0.40          # portada como primer fotograma (< 0,5 s)
T0 = 0.45             # empieza la voz
SR = 48000

L = json.load(open(f'{BASE}/guion.json'))
D = json.load(open(f'{BASE}/voz/duraciones.json'))
GAP = {'L01': .30, 'L02': .35, 'L03': .30, 'L04': .30, 'L05': .30, 'L06': .30, 'L07': .50, 'L08': .30, 'L09': .30,
       'L10': .45, 'L11': .45, 'L12': .30, 'L13': .30, 'L15': .35, 'L14': .35, 'L16': .30, 'L17': .30}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video:', 'Guarda este video'), ('¿pagaste un departamento en planos', 'pagaste un departamento en planos'), ('y no te lo entregan?', 'y no te lo entregan')],
 'L02': [('Al final te cuento', 'Al final te cuento'), ('lo que Indecopi', 'lo que Indecopi'), ('puede ordenar.', 'puede ordenar')],
 'L03': [('Luis y Carmen pagaron', 'Luis y Carmen pagaron'), ('S/ 30 000 de inicial', 'treinta mil soles de inicial'), ('por su primer hogar', 'por su primer hogar'), ('en Chiclayo.', 'en Chiclayo')],
 'L04': [('Les prometieron entregarlo', 'Les prometieron entregarlo'), ('el lunes 30 de junio', 'el lunes treinta de junio'), ('de 2025.', 'de dos mil veinticinco')],
 'L05': [('Un año y medio después,', 'Un año y medio después'), ('solo hay un cerco', 'solo hay un cerco'), ('y un cartel.', 'y un cartel')],
 'L06': [('Pidieron su dinero,', 'Pidieron su dinero'), ('y les respondieron:', 'y les respondieron'), ('si se retiran,', 'si se retiran'), ('pierden el 30 %.', 'pierden el treinta por ciento')],
 'L07': [('S/ 9 000,', 'nueve mil soles'), ('por una obra', 'por una obra'), ('que nunca empezó.', 'que nunca empezó')],
 'L08': [('¿Te pasa algo así?', 'Te pasa algo así'), ('Esto dice la ley.', 'Esto dice la ley')],
 'L09': [('Si la obra no se hace', 'Si la obra no se hace'), ('por causa de la inmobiliaria,', 'por causa de la inmobiliaria'), ('debe devolverte todo', 'debe devolverte todo'), ('lo que pagaste por adelantado.', 'lo que pagaste por adelantado')],
 'L10': [('Basta con que tú lo pidas.', 'Basta con que tú lo pidas')],
 'L11': [('Reclama por escrito:', 'Reclama por escrito'), ('deben responderte', 'deben responderte'), ('en 15 días hábiles.', 'en quince días hábiles')],
 'L12': [('Guarda tus pruebas:', 'Guarda tus pruebas'), ('contrato,', 'contrato'), ('comprobantes de pago,', 'comprobantes de pago'), ('chats y publicidad.', 'chats y publicidad')],
 'L13': [('Si no te devuelven,', 'Si no te devuelven'), ('denuncia ante Indecopi', 'denuncia ante Indecopi'), ('cuanto antes:', 'cuanto antes'), ('hay un plazo de 2 años.', 'hay un plazo de dos años')],
 'L15': [('Con ayuda legal,', 'Con ayuda legal'), ('Luis y Carmen reclamaron,', 'Luis y Carmen reclamaron'), ('guardaron sus pruebas', 'guardaron sus pruebas'), ('y denunciaron a tiempo.', 'y denunciaron a tiempo')],
 'L14': [('Como te prometí:', 'Como te prometí'), ('Indecopi puede ordenar', 'Indecopi puede ordenar'), ('que te devuelvan lo pagado,', 'que te devuelvan lo pagado'), ('más los intereses legales.', 'más los intereses legales')],
 'L16': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos con tu reclamo', 'te ayudamos con tu reclamo'), ('y tu denuncia ante Indecopi.', 'y tu denuncia ante Indecopi')],
 'L17': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942 437 464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L18': [('Guárdalo, envíaselo a quien', 'Guárdalo envíaselo a quien'), ('paga su departamento y síguenos:', 'paga su departamento y síguenos'), ('quizá no te volvamos a aparecer.', 'quizá no te volvamos a aparecer')],
}
ORO = {'guarda', 'video:', 'planos', 's/', '30', '000', 'chiclayo.', 'lunes', '2025.', 'cerco', '%.', '9', '000,', 'nunca', 'ley.',
       'todo', 'adelantado.', 'tú', 'escrito:', '15', 'hábiles.', 'pruebas:', 'antes:', '2', 'años.', 'prometí:', 'intereses',
       'legales.', 'legal,', 'reclamaron,', 'pruebas', 'denunciaron', 'aspillaga', '&', 'asociados', 'whatsapp', '942', '437', '464.', 'perú.', 'síguenos:', 'guárdalo,'}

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
for ln in L:
    i = ln['id']; chs = CH[i]
    f = mapa(segmentos(f'{BASE}/voz/{i}.wav'))
    tot = sum(silabas(sp) for _, sp in chs); acc = 0; CHT[i] = []
    for k, (disp, sp) in enumerate(chs):
        u0, u1 = acc / tot, (acc + silabas(sp)) / tot; acc += silabas(sp)
        a, b = S[i] + f(u0), S[i] + f(u1)
        ws = disp.split(); wl = [0 if w == '|' else max(1, len(re.sub(r'\W', '', w))) for w in ws]; wt = sum(wl); c = 0; words = []
        for w, l in zip(ws, wl):
            words.append((w, round(a + (b - a) * c / wt, 3))); c += l
        CHT[i].append((round(a, 3), round(b, 3)))
        SUB.append({'t0': round(a, 3), 'words': words, 'oro': [w.lower().strip('«»¿?,.:') in ORO or w.lower() in ORO for w in ws]})
for k in range(len(SUB)):
    nxt = SUB[k + 1]['t0'] if k + 1 < len(SUB) else TOTAL
    SUB[k]['t1'] = round(min(nxt, SUB[k]['words'][-1][1] + 1.2), 3) if k + 1 < len(SUB) else round(E['L18'] + 0.3, 3)
    if k + 1 < len(SUB) and nxt - SUB[k]['t1'] < 0.5:
        SUB[k]['t1'] = nxt

def ch(i, k, edge=0):
    return CHT[i][k][edge]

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

def pad(freqs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; o = np.zeros(n, dtype=np.float32)
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            ff = f * 2 ** (det / 12)
            o += (np.sin(2 * np.pi * ff * t) + 0.25 * np.sin(4 * np.pi * ff * t) + 0.08 * np.sin(6 * np.pi * ff * t)).astype(np.float32)
    return o / (len(freqs) * 3) * env_adsr(n, 0.35, 0.5)

def pluck(f, dur=0.6):
    n = int(dur * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 7.5)).astype(np.float32)

def musica():
    n = int(TOTAL * SR); o = np.zeros(n, dtype=np.float32)
    # Dm Bb F C (el problema) → F C Dm Bb (la ley y la salida: esperanza)
    A = [[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]]
    B = [[53, 57, 60], [48, 52, 55], [50, 53, 57], [46, 50, 53]]
    cambio = S['L08'] - 0.3
    t = 0.0; k = 0; dur = 2.4
    while t < TOTAL:
        prog = A if t < cambio else B
        ch_ = prog[k % 4]
        seg = pad([nota(m + 7) for m in ch_], dur + 0.5)
        i0 = int(t * SR); i1 = min(n, i0 + len(seg)); o[i0:i1] += 0.55 * seg[:i1 - i0]
        bass = pad([nota(ch_[0] - 5)], dur + 0.3); i1 = min(n, i0 + len(bass)); o[i0:i1] += 0.35 * bass[:i1 - i0]
        arp = [ch_[0] + 19, ch_[1] + 19, ch_[2] + 19, ch_[1] + 19]
        for j in range(8):
            tt = t + j * dur / 8
            if tt >= TOTAL:
                break
            p = pluck(nota(arp[j % 4]))
            i0b = int(tt * SR); i1b = min(n, i0b + len(p)); o[i0b:i1b] += 0.16 * p[:i1b - i0b]
        t += dur; k += 1
    o = np.convolve(o, np.ones(6) / 6, mode='same').astype(np.float32)
    fi = int(0.6 * SR); o[:fi] *= np.linspace(0, 1, fi); fo = int(1.4 * SR); o[-fo:] *= np.linspace(1, 0, fo)
    return o / (np.abs(o).max() + 1e-9)

rng = np.random.default_rng(11)
def ruido(n):
    return rng.standard_normal(n).astype(np.float32)

def fx_whoosh(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    x = ruido(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-((fr - 1400) / 1100) ** 2); x = np.fft.irfft(X, n).astype(np.float32)
    e = np.sin(np.pi * t / d) ** 2
    return x / (np.abs(x).max() + 1e-9) * e * 0.55

def fx_pop():
    d = 0.09; n = int(d * SR); t = np.arange(n) / SR
    f = 950 * np.exp(-t * 12)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 38)).astype(np.float32) * 0.5

def fx_ding():
    d = 1.1; n = int(d * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 1318.5 * t) + 0.45 * np.sin(2 * np.pi * 2637 * t) + 0.2 * np.sin(2 * np.pi * 1975.5 * t)) * np.exp(-t * 4.2)).astype(np.float32) * 0.32

def fx_sello():
    d = 0.45; n = int(d * SR); t = np.arange(n) / SR
    low = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9)
    c = ruido(n) * np.exp(-t * 70) * 0.5
    return (low * 0.9 + c).astype(np.float32) * 0.6

def fx_flip():
    o = np.zeros(int(0.3 * SR), dtype=np.float32)
    for k in range(4):
        i = int(k * 0.06 * SR); m = int(0.018 * SR)
        o[i:i + m] += ruido(m) * np.exp(-np.arange(m) / (0.004 * SR)) * 0.35
    return o

def fx_tick():
    d = 0.05; n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 90)).astype(np.float32) * 0.35

def fx_candado():
    o = np.zeros(int(0.35 * SR), dtype=np.float32)
    for k, f in enumerate((1800, 2600)):
        i = int(k * 0.09 * SR); m = int(0.06 * SR); t = np.arange(m) / SR
        o[i:i + m] += (np.sin(2 * np.pi * f * t) * np.exp(-t * 60)).astype(np.float32) * 0.4
    return o

SFX = []

def audio():
    n = int(TOTAL * SR)
    voz = np.zeros(n, dtype=np.float32)
    for ln in L:
        a, sr = sf.read(f"{BASE}/voz/{ln['id']}.wav", dtype='float32'); assert sr == SR
        i0 = int(S[ln['id']] * SR); voz[i0:i0 + len(a)] += a[:n - i0]
    m = musica()
    env = np.abs(voz); k = int(0.12 * SR)
    env = np.convolve(env, np.ones(k) / k, mode='same'); env = env / (env.max() + 1e-9)
    env = np.clip(env * 4, 0, 1)
    # sostener la atenuación en las pausas cortas (< 0,6 s) para que la música no «bombee»
    hop = int(0.01 * SR); e2 = env[::hop]
    from numpy.lib.stride_tricks import sliding_window_view
    w = 60; pad_ = np.pad(e2, (w // 2, w - w // 2 - 1), mode='edge'); e2 = sliding_window_view(pad_, w).max(axis=1)
    env = np.repeat(e2, hop)[:n]
    if len(env) < n:
        env = np.pad(env, (0, n - len(env)), mode='edge')
    env = np.convolve(env, np.ones(int(0.3 * SR)) / int(0.3 * SR), mode='same')
    gm = 0.12 - 0.075 * env
    fx = np.zeros(n, dtype=np.float32)
    lib = {'whoosh': fx_whoosh, 'pop': fx_pop, 'ding': fx_ding, 'sello': fx_sello, 'flip': fx_flip, 'tick': fx_tick, 'candado': fx_candado}
    for ev in SFX:
        tt, tipo = ev[0], ev[1]; gain = ev[2] if len(ev) > 2 else 1.0
        s_ = lib[tipo]() * gain; i0 = int(max(0, tt) * SR); i1 = min(n, i0 + len(s_)); fx[i0:i1] += s_[:i1 - i0]
    gfx = 0.20 - 0.15 * env      # los efectos bajan mucho bajo la voz
    mix = voz * 1.0 + m * gm + fx * gfx
    mix /= max(1e-9, np.abs(mix).max()) / 0.9
    sf.write(f'{BASE}/mezcla_raw.wav', mix, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{BASE}/mezcla_raw.wav', '-af', 'alimiter=limit=0.7:level=false:attack=2:release=60,loudnorm=I=-13.4:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', f'{BASE}/mezcla.wav'], check=True)
    print('audio ok; voz termina en', E['L18'])

# ---------------------------------------------------------------- HTML
ELS = []

def el(id_, html_, style, tin, tout, ain='fade', din=0.35, aout='fade', dout=0.25, loop=None, kb=None, path=None, rot=0, z=1, parent='stage', cls='', keys=None):
    ELS.append(dict(id=id_, html=html_, style=style, tin=round(tin, 3), tout=round(tout, 3), ain=ain, din=din, aout=aout, dout=dout,
                    loop=loop, kb=kb, path=path, rot=rot, z=z, parent=parent, cls=cls, keys=keys))

def cam(id_, tin, tout, kb, z=1, orig=None, keys=None):
    o = f'transform-origin:{orig};' if orig else ''
    el(id_, '__HIJOS__', 'left:0;top:0;width:1080px;height:1060px;' + o, tin, tout, 'none', 0.1, 'none', 0.1, kb=kb, z=z, keys=keys)

def img(src, extra=''):
    return f'<img src="{IMG}/{src}" style="width:100%;height:100%;display:block;{extra}">'

def char(png, cx, feet, h=900):
    w = h * 340 / 510; top = feet - 843.5 * h / 900
    return f'left:{cx - w / 2:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{h:.1f}px;'

def bandera(w=46):
    h = w * 2 / 3
    return (f'<span class="flag" style="width:{w}px;height:{h:.0f}px"><i style="background:#D91023"></i>'
            f'<i style="background:#fff"></i><i style="background:#D91023"></i></span>')

LOGO = f'{IMG}/logo_2x.png'
OK = '<svg viewBox="0 0 40 40" width="60%" height="60%"><path d="M8 21l8 8 16-18" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
XX = '<svg viewBox="0 0 40 40" width="55%" height="55%"><path d="M10 10l20 20M30 10L10 30" stroke="#fff" stroke-width="6" stroke-linecap="round"/></svg>'

def construir():
    ELS.clear(); SFX.clear(); CNTS.clear()
    fin = TOTAL
    W_ = 0.22   # el whoosh empieza antes del corte seco
    # ---------- elementos fijos
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Departamento en planos: si no te lo entregan</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'down', 0.4, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'fade', 0.5, 'none', 0.1, parent='root', z=50)
    el('ilus1', '<div class="ref">Historia ilustrativa</div>', 'left:40px;top:1496px;width:1000px;height:54px;', COVER, S['L08'] - 0.2, 'fade', 0.4, 'fade', 0.2, parent='root', z=40)
    el('ilus2', '<div class="ref">Historia ilustrativa</div>', 'left:40px;top:1496px;width:1000px;height:54px;', S['L15'] - 0.25, S['L14'] - 0.25, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA A: gancho (la obra vacía y los S/ 30 000 que cuentan)
    a0, a1 = COVER, S['L03'] - 0.18
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='800px 620px')
    el('A_bg', img('bg_obra.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_cartel', cartel(), 'left:598px;top:300px;width:400px;height:330px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=3)
    el('A_luis', img('luis_preocupada.png'), char('luis_preocupada.png', 205, 1040), a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=6)
    el('A_carmen', img('carmen_preocupada.png'), char('carmen_preocupada.png', 433, 1040), a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=6)
    t_m2 = ch('L01', 1)
    el('A_monto', '<div class="montobox"><div class="monto" id="cntA">S/&nbsp;0</div><div class="cinta">PAGADOS… Y SIN DEPARTAMENTO</div></div>',
       'left:140px;top:10px;width:800px;height:196px;', T0, S['L02'] - 0.1, 'pop', 0.35, 'fade', 0.2, z=9)
    CNTS.append(['cntA', T0 + 0.05, t_m2 - 0.05, 30000, 'S/&nbsp;'])
    t_v = ch('L01', 1) + 0.55
    el('A_vence', '<div class="sellito">ENTREGA VENCIDA</div>', 'left:608px;top:646px;width:390px;height:84px;', t_v, a1, 'stamp', 0.3, 'none', 0.1, rot=-6, z=8)
    SFX.extend([(T0, 'pop', 0.8), (t_v, 'sello', 0.5)])
    el('A_lock', candado_card(False), 'left:140px;top:10px;width:800px;height:196px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: el sueño en casa (folleto, inicial, Chiclayo) y el contrato
    b0, b1 = S['L03'] - 0.18, S['L05'] - 0.2
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.06, 0, 0, 0, 0], orig='320px 640px')
    el('B_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_luis', img('luis_feliz.png'), char('luis_feliz.png', 215, 1030), b0, b1, 'left', 0.45, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_carmen', img('carmen_feliz.png'), char('carmen_feliz.png', 445, 1030), b0, b1, 'left', 0.55, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_folleto', folleto(), 'left:610px;top:236px;width:400px;height:470px;', ch('L03', 0) + 0.25, S['L04'] - 0.15, 'up', 0.4, 'fade', 0.2, z=7)
    SFX.append((ch('L03', 0) + 0.25, 'pop', 1.0))
    el('B_ini', '<div class="chip oro">S/ 30 000 de inicial</div>', 'left:620px;top:722px;width:380px;height:76px;', ch('L03', 1) - 0.05, S['L04'] - 0.15, 'pop', 0.3, 'fade', 0.2, z=8)
    SFX.append((ch('L03', 1) - 0.05, 'pop', 1.0))
    el('B_pin', f'<div class="pin">{PIN}<span>CHICLAYO</span></div>', 'left:670px;top:150px;width:290px;height:72px;', ch('L03', 3) - 0.1, S['L04'] - 0.15, 'pop', 0.3, 'fade', 0.2, z=8)
    SFX.append((ch('L03', 3) - 0.1, 'pop', 0.9))
    el('B_contrato', contrato(), 'left:600px;top:150px;width:420px;height:560px;', S['L04'] - 0.15, b1, 'right', 0.4, 'none', 0.1, z=7)
    SFX.append((S['L04'] - 0.15, 'whoosh', 0.5))
    t_hl = ch('L04', 1) - 0.1
    el('B_hl', '<div class="hl"></div>', 'left:622px;top:452px;width:376px;height:126px;transform-origin:left center;', t_hl, b1, 'wipe', 0.45, 'none', 0.1, z=8)
    el('B_fecha', '<div class="fecha"><span>FECHA DE ENTREGA</span><b>lunes 30 de junio<br>de 2025</b></div>', 'left:622px;top:452px;width:376px;height:126px;', t_hl, b1, 'fade', 0.3, 'none', 0.1, z=9)
    SFX.append((t_hl, 'tick', 1.0))

    # ---------- ESCENA D: casi año y medio después (dos calendarios con fecha completa)
    d0, d1 = S['L05'] - 0.2, S['L06'] - 0.18
    SFX.append((d0 - W_, 'whoosh', 0.9))
    cam('camD', d0, d1, [d0, d1, 1.05, 1.0, 0, 0, 0, 0], orig='800px 620px')
    el('D_bg', img('bg_obra.png'), 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=1)
    el('D_cartel', cartel(), 'left:598px;top:300px;width:400px;height:330px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=3)
    el('D_luis', img('luis_triste.png'), char('luis_triste.png', 205, 1040), d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=6)
    el('D_carmen', img('carmen_preocupada.png'), char('carmen_preocupada.png', 433, 1040), d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=6)
    el('D_cal1', calendario('lunes 30 de junio', '2025', 'Entrega prometida'), 'left:40px;top:14px;width:370px;height:236px;', d0 + 0.05, d1, 'pop', 0.3, 'none', 0.1, z=9)
    t_c2 = d0 + 1.05
    el('D_flecha', f'<div class="flecha">{FLECHA}</div>', 'left:420px;top:150px;width:220px;height:70px;', t_c2 - 0.15, d1, 'left', 0.3, 'none', 0.1, z=9)
    el('D_meses', '<div class="chip rojo dos">casi<br>18 meses</div>', 'left:430px;top:30px;width:200px;height:110px;', t_c2 + 0.1, d1, 'pop', 0.3, 'none', 0.1, z=10)
    el('D_cal2', calendario('lunes 28 de diciembre', '2026', 'Hoy: sin obra'), 'left:650px;top:14px;width:380px;height:236px;', t_c2, d1, 'pop', 0.3, 'none', 0.1, z=9)
    SFX.extend([(d0 + 0.05, 'pop', 0.8), (t_c2, 'flip', 1.0), (t_c2 + 0.1, 'pop', 0.8)])
    el('D_cerco', '<div class="chip azul2">Solo un cerco y un cartel</div>', 'left:598px;top:660px;width:420px;height:76px;', ch('L05', 1) - 0.05, d1, 'pop', 0.3, 'none', 0.1, z=10)
    SFX.append((ch('L05', 1) - 0.05, 'pop', 0.9))

    # ---------- ESCENA E: el chat con la inmobiliaria (la penalidad)
    e0, e1 = S['L06'] - 0.18, S['L07'] - 0.15
    SFX.append((e0 - W_, 'whoosh', 0.9))
    cam('camE', e0, e1, [e0, e1, 1.0, 1.06, 0, 0, 0, 0], orig='320px 640px')
    el('E_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', e0, e1, 'none', 0.1, 'none', 0.1, parent='camE', z=1)
    el('E_luis', img('luis_preocupada.png'), char('luis_preocupada.png', 215, 1030), e0, e1, 'none', 0.1, 'none', 0.1, parent='camE', z=5)
    el('E_carmen', img('carmen_preocupada.png'), char('carmen_preocupada.png', 445, 1030), e0, e1, 'none', 0.1, 'none', 0.1, parent='camE', z=5)
    el('E_tel', '<div class="chatp"><div class="chath"><i></i>Inmobiliaria · Ventas</div></div>', 'left:590px;top:40px;width:430px;height:700px;', e0 + 0.05, e1, 'right', 0.4, 'none', 0.1, z=7)
    el('E_b1', '<div class="bub yo"><div>Queremos que nos devuelvan nuestro dinero.</div></div>', 'left:626px;top:150px;width:360px;height:160px;', ch('L06', 0) + 0.1, e1, 'up', 0.3, 'none', 0.1, z=8)
    SFX.append((ch('L06', 0) + 0.1, 'pop', 1.0))
    el('E_esc', '<div class="esc"><i></i><i></i><i></i></div>', 'left:626px;top:340px;width:130px;height:64px;', ch('L06', 1), ch('L06', 2) - 0.05, 'pop', 0.25, 'fade', 0.1, loop='dots', z=8)
    el('E_b2', '<div class="bub ella"><div>Si se retiran, pierden el <b>30&nbsp;%</b> por penalidad.</div></div>', 'left:626px;top:340px;width:360px;height:190px;', ch('L06', 2) - 0.05, e1, 'up', 0.3, 'none', 0.1, z=8)
    SFX.append((ch('L06', 2) - 0.05, 'pop', 1.0))
    el('E_30', '<div class="sellito rojo">PENALIDAD 30&nbsp;%</div>', 'left:620px;top:566px;width:380px;height:84px;', ch('L06', 3) - 0.05, e1, 'stamp', 0.3, 'none', 0.1, rot=-6, z=9)
    SFX.append((ch('L06', 3) - 0.05, 'sello', 0.5))

    # ---------- ESCENA P: la pérdida (30 % de S/ 30 000 = S/ 9 000)
    p0, p1 = S['L07'] - 0.15, S['L08'] - 0.2
    SFX.append((p0 - W_, 'whoosh', 0.9))
    el('P_bg', '<div class="perdida"></div>', 'left:0;top:0;width:1080px;height:1060px;', p0, p1, 'none', 0.1, 'none', 0.1, z=1)
    el('P_cuenta', '<div class="cuenta">30 % de S/&nbsp;30&nbsp;000</div>', 'left:140px;top:90px;width:800px;height:90px;', p0 + 0.05, p1, 'down', 0.3, 'none', 0.1, z=3)
    el('P_num', '<div class="contador rojo" id="cnt">−S/&nbsp;0</div>', 'left:60px;top:230px;width:960px;height:220px;', S['L07'] - 0.05, p1, 'pop', 0.35, 'none', 0.1, z=4)
    CNTS.append(['cnt', S['L07'] - 0.05, ch('L07', 0, 1) + 0.15, 9000, '−S/&nbsp;'])
    t_n = ch('L07', 1) - 0.25
    el('P_mini', cartel(mini=True), 'left:340px;top:520px;width:400px;height:300px;', t_n, p1, 'up', 0.35, 'none', 0.1, z=4)
    el('P_nunca', '<div class="cinta2">UNA OBRA QUE NUNCA EMPEZÓ</div>', 'left:170px;top:860px;width:740px;height:86px;', t_n + 0.1, p1, 'pop', 0.3, 'none', 0.1, z=5)
    SFX.extend([(S['L07'] - 0.05, 'sello', 0.4), (t_n + 0.1, 'sello', 0.35)])

    # ---------- ESCENA F: el Estudio explica con la pantallita de la prueba y píldoras
    f0, f1 = S['L08'] - 0.2, S['L15'] - 0.25
    SFX.append((f0 - W_, 'whoosh', 0.9))
    P = [
     ('P0a', S['L08'] - 0.05, ch('L08', 1) - 0.1, 'pregunta', '¿TE PASA<br>ALGO ASÍ?', None, None, '', False),
     ('P0b', ch('L08', 1) - 0.1, S['L09'] - 0.1, 'ley', 'ESTO DICE<br>LA LEY', None, None, '', False),
     ('P1a', S['L09'] - 0.1, ch('L09', 2) - 0.1, 'obra', 'SI NO<br>CONSTRUYEN', 'por causa de<br>la inmobiliaria', ch('L09', 1) - 0.1, '', False),
     ('P1b', ch('L09', 2) - 0.1, S['L10'] - 0.1, 'devolver', 'DEBEN<br>DEVOLVER<br>TODO', '<b>S/&nbsp;30&nbsp;000</b><br>sin quitar el 30&nbsp;%', ch('L09', 3) - 0.1, '', True),
     ('P2', S['L10'] - 0.1, S['L11'] - 0.15, 'mano', 'A SOLA<br>SOLICITUD', 'basta con que<br><b>tú</b> lo pidas', S['L10'] + 0.15, 'ok', False),
    ]
    # cámara: empuje lento en cada píldora y vuelta seca al cambiar (se siente como corte)
    keys = []
    for k, (pid, a, b, *_r) in enumerate(P):
        s0, s1 = (1.03, 1.075) if pid == 'P1b' else (1.0, 1.045)
        keys.append([a, b, s0, s1, 0, 0, 0, 0])
    g0p, g1p = S['L12'] - 0.15, S['L13'] - 0.15
    keys.append([S['L11'] - 0.15, g0p, 1.0, 1.0, 0, 0, 0, 0])
    keys.append([g0p, g1p, 1.0, 1.045, 0, 0, 0, 0])
    keys.append([g1p, f1, 1.0, 1.0, 0, 0, 0, 0])
    keys.sort()
    cam('camF', f0, f1, None, orig='1000px 520px', keys=keys)
    estudio_set('F', f0, f1, 'camF')
    for pid, a, b, ic, tit, sub, tsub, marca, largo in P:
        el(pid, pildora(icono(ic), tit, largo), 'left:610px;top:118px;width:390px;height:590px;', a, b, 'up', 0.3, 'fade', 0.15, parent='camF', z=6)
        SFX.append((a, 'pop', 0.9))
        if sub:
            if b - a > 2.6:
                tsub = max(a + 0.45, min(tsub, b - 2.1))
            el(pid + 's', detalle(sub, marca), 'left:610px;top:486px;width:390px;height:222px;', tsub, b, 'up', 0.28, 'fade', 0.15, parent='camF', z=7)
            SFX.append((tsub, 'pop', 0.7))
    # L12: la pantallita muestra las pruebas, una por fila
    el('F_prh', '<div class="prh">GUARDA TUS PRUEBAS</div>', 'left:598px;top:52px;width:414px;height:66px;', g0p, g1p, 'down', 0.3, 'fade', 0.15, parent='camF', z=6)
    filas = [('contrato', 'Contrato', ch('L12', 1) - 0.05), ('comprobante', 'Comprobantes<br>de pago', ch('L12', 2) - 0.05),
             ('chat', 'Chats', ch('L12', 3) - 0.05), ('folleto', 'Publicidad', ch('L12', 3) + 0.55)]
    for k, (ic, tx, tt) in enumerate(filas):
        y = 132 + 136 * k
        el(f'F_t{k}', f'<div class="prow"><div class="ric">{icono(ic)}</div><div class="rtx">{tx}</div></div>', f'left:610px;top:{y}px;width:390px;height:124px;', g0p + 0.1 + 0.12 * k, g1p, 'left', 0.3, 'fade', 0.15, parent='camF', z=7)
        el(f'F_c{k}', f'<div class="pm ok tick">{OK}</div>', f'left:944px;top:{y + 36}px;width:52px;height:52px;', tt, g1p, 'pop', 0.25, 'fade', 0.15, parent='camF', z=8)
        SFX.append((tt, 'tick', 1.0))
    SFX.append((g0p + 0.1, 'pop', 0.7))

    # cortes a escena (L11 sala de ventas, L13 Indecopi)
    def corte(cid, t0, t1, bg, actores, titulo, icono_html, detalle_html, tdet, extra=None):
        SFX.append((t0 - W_, 'whoosh', 0.8))
        cam(cid, t0, t1, [t0, t1, 1.0, 1.06, 0, 0, 0, 0], z=20, orig='540px 640px')
        el(cid + '_bg', img(bg), 'left:0;top:0;width:1080px;height:1060px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=cid, z=1)
        for k, (h_, st, z) in enumerate(extra or []):
            el(f'{cid}_x{k}', h_, st, t0, t1, 'none', 0.1, 'none', 0.1, parent=cid, z=z)
        for k, (png, cx, feet, z) in enumerate(actores):
            el(f'{cid}_a{k}', img(png), char(png, cx, feet), t0, t1, 'none', 0.1, 'none', 0.1, parent=cid, z=z)
        tdet = min(max(tdet, t0 + 2.05), t1 - 1.9)
        el(cid + '_card', f'<div class="xcard"><div class="xic">{icono_html}</div><div class="xtx"><div class="xt">{titulo}</div></div></div>', 'left:110px;top:12px;width:860px;height:190px;', t0 + 0.1, tdet, 'down', 0.35, 'fade', 0.15, z=26)
        el(cid + '_det', f'<div class="xdet"><div>{detalle_html}</div></div>', 'left:110px;top:12px;width:860px;height:190px;', tdet, t1, 'pop', 0.3, 'fade', 0.15, z=27)
        SFX.append((t0 + 0.1, 'pop', 0.7)); SFX.append((tdet, 'pop', 0.8))
    x0, x1 = S['L11'] - 0.15, S['L12'] - 0.15
    corte('X1', x0, x1, 'bg_ventas.png', [('luis_preocupada.png', 215, 1040, 7), ('vendedor.png', 800, 1080, 4)],
          'RECLAMA<br>POR ESCRITO', icono('libro'), 'Deben responderte en<br><b>15 días hábiles</b>', ch('L11', 1) - 0.1,
          extra=[('<div class="most2"><div class="mtop2"></div><div class="mfront2"><div class="msign2">SALA DE VENTAS</div></div></div>', 'left:560px;top:650px;width:520px;height:420px;', 6),
                 (manos('#E07B39', '#E2AE86', 735, 865), 'left:0;top:0;width:1080px;height:1060px;', 7),
                 ('<div class="carta"><div class="cl1">RECLAMO</div><div class="dlin"></div><div class="dlin"></div><div class="dlin s"></div><div class="dfirma">firma</div></div>', 'left:300px;top:680px;width:160px;height:200px;', 8)])
    x0, x1 = S['L13'] - 0.15, S['L15'] - 0.25
    corte('X2', x0, x1, 'bg_indecopi.png', [('carmen_preocupada.png', 192, 1040, 7), ('luis_preocupada.png', 456, 1040, 7), ('agente.png', 850, 1080, 4)],
          'DENUNCIA<br>ANTE INDECOPI', icono('indecopi'), '<span style="font-size:42px">Plazo: <b>2 años</b> desde la falta<br>(o desde que termina, si sigue)</span>', ch('L13', 2) - 0.1,
          extra=[('<div class="most2"><div class="mtop2"></div><div class="mfront2 az"><div class="msign2">INDECOPI · ATENCIÓN<br>AL CIUDADANO</div></div></div>', 'left:600px;top:650px;width:480px;height:420px;', 6),
                 (manos('#F2F5FA', '#C98E64', 785, 915), 'left:0;top:0;width:1080px;height:1060px;', 7)])

    # ---------- ESCENA G: la salida de la historia (cierra el bucle del gancho)
    g0, g1 = S['L15'] - 0.25, S['L14'] - 0.25
    cam('camG', g0, g1, [g0, g1, 1.0, 1.03, 0, -26, 0, 0], orig='540px 640px')
    el('G_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', g0, g1, 'none', 0.1, 'none', 0.1, parent='camG', z=1)
    el('G_luis', img('luis_feliz.png'), char('luis_feliz.png', 330, 1040), g0, g1, 'left', 0.4, 'none', 0.1, loop='breath', parent='camG', z=5)
    el('G_carmen', img('carmen_feliz.png'), char('carmen_feliz.png', 612, 1040), g0, g1, 'right', 0.4, 'none', 0.1, loop='breath', parent='camG', z=5)
    el('G_folder', '<div class="folder"><span>PRUEBAS</span></div>', 'left:150px;top:742px;width:136px;height:106px;', g0 + 0.3, g1, 'pop', 0.3, 'none', 0.1, parent='camG', z=6)
    el('G_check', '<div class="lst"><div class="lsth">CON AYUDA LEGAL, LUIS Y CARMEN:</div><div class="lsti"><i></i>Reclamaron por escrito</div><div class="lsti"><i></i>Guardaron sus pruebas</div><div class="lsti"><i></i>Denunciaron ante Indecopi a tiempo</div></div>',
       'left:110px;top:12px;width:860px;height:248px;', g0 + 0.1, g1, 'down', 0.35, 'none', 0.1, z=7)
    for k, tt in enumerate((ch('L15', 1, 1) - 0.5, ch('L15', 2) - 0.05, ch('L15', 3) + 0.12)):
        el(f'G_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:136px;top:{70 + 60 * k}px;width:50px;height:50px;', tt, g1, 'pop', 0.25, 'none', 0.1, z=8)
        SFX.append((tt, 'tick', 1.0))

    # ---------- ESCENA R: vuelta al Estudio: el candado del inicio se abre («Como te prometí»)
    r0, r1 = S['L14'] - 0.25, S['L16'] - 0.25
    SFX.append((g0 - W_, 'whoosh', 0.9)); SFX.append((r0 - W_, 'whoosh', 0.9))
    cam('camR', r0, r1, None, orig='1000px 520px', keys=[[r0, r1, 1.0, 1.06, 0, 0, 0, 0]])
    estudio_set('R', r0, r1, 'camR')
    t_open = ch('L14', 1) - 0.1
    el('R_lock1', candado_card(False, vertical=True), 'left:610px;top:118px;width:390px;height:590px;', r0 + 0.05, t_open, 'pop', 0.3, 'none', 0.1, parent='camR', z=7)
    el('R_lock2', candado_card(True, vertical=True), 'left:610px;top:118px;width:390px;height:590px;', t_open, r1, 'punch', 0.3, 'none', 0.1, parent='camR', z=7)
    el('R_lock2s', detalle('devolver lo pagado<br><b>+ intereses legales</b>', 'ok'), 'left:610px;top:486px;width:390px;height:222px;', ch('L14', 2) - 0.1, r1, 'up', 0.28, 'none', 0.1, parent='camR', z=8)
    el('R_pide', '<div class="chip oro" style="font-size:32px">Pídelo en tu denuncia</div>', 'left:610px;top:752px;width:390px;height:72px;', ch('L14', 3) - 0.1, r1, 'pop', 0.3, 'none', 0.1, parent='camR', z=8)
    SFX.extend([(r0 + 0.05, 'pop', 0.8), (t_open, 'candado', 1.0), (t_open + 0.05, 'ding', 0.35), (ch('L14', 2) - 0.1, 'pop', 0.7), (ch('L14', 3) - 0.1, 'pop', 0.6)])

    refs = [(S['L08'] - 0.2, S['L09'] - 0.1, 'Normas vigentes al lunes 28 de diciembre de 2026'),
            (S['L09'] - 0.1, S['L11'] - 0.15, 'Art. 77.2 f), Código del Consumidor (Ley 29571)'),
            (S['L11'] - 0.15, S['L12'] - 0.15, 'Art. 24.1, Ley 29571 (modificado por la Ley 31435)'),
            (S['L12'] - 0.15, S['L13'] - 0.15, 'Información general; cada caso requiere evaluación'),
            (S['L13'] - 0.15, S['L15'] - 0.25, 'Art. 121, Ley 29571: 2 años desde la falta o desde que cesa'),
            (S['L14'] - 0.25, S['L16'] - 0.25, 'Art. 115.1 f), Ley 29571: si entregar ya no es posible o razonable'),
            (S['L16'] - 0.25, S['L17'] - 0.2, 'Información general; cada caso requiere evaluación')]
    for k, (a, b, tx) in enumerate(refs):
        el(f'ref{k}', f'<div class="ref">{tx}</div>', 'left:40px;top:1496px;width:1000px;height:54px;', a, b, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA H: el Estudio (los 3 abogados al decir el nombre)
    h0, h1 = S['L16'] - 0.25, S['L17'] - 0.2
    SFX.append((h0 - W_, 'whoosh', 0.9))
    el('H_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1060px;', h0, fin, 'none', 0.1, 'none', 0.1, z=1)
    cam('camH', h0, h1, [h0, h1, 1.0, 1.07, 0, 0, 0, 0], z=3, orig='540px 760px')
    el('H_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:34px;width:700px;height:236px;', h0 + 0.1, fin, 'down', 0.45, 'none', 0.1, loop='breath', z=4)
    hG = 600
    el('H_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 250, 1030, hG), h0, h1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camH', z=5)
    el('H_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, 1030, hG), h0, h1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camH', z=6)
    el('H_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 830, 1030, hG), h0, h1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camH', z=5)
    el('H_chip1', '<div class="chip azul">Tu reclamo</div>', 'left:190px;top:290px;width:700px;height:74px;', ch('L16', 1) - 0.1, h1, 'pop', 0.3, 'none', 0.1, z=7)
    el('H_chip2', '<div class="chip azul">Tu denuncia ante Indecopi</div>', 'left:190px;top:376px;width:700px;height:74px;', ch('L16', 2) - 0.1, h1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.extend([(ch('L16', 1) - 0.1, 'pop', 0.9), (ch('L16', 2) - 0.1, 'pop', 0.9)])

    # ---------- ESCENA I: WhatsApp, guardar, enviar y seguir
    i0 = h1
    hH = 420; piesH = 1052
    cam('camI', i0, fin, [i0, fin, 1.0, 1.03, 0, 0, 0, 0], z=4, orig='540px 1000px')
    el('I_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 330, piesH, hH), i0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camI', z=5)
    el('I_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, piesH, hH), i0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camI', z=6)
    el('I_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 750, piesH, hH), i0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camI', z=5)
    el('I_wa', whatsapp(), 'left:110px;top:290px;width:860px;height:322px;', i0, S['L18'] - 0.2, 'pop', 0.4, 'none', 0.1, z=8)
    el('I_peru', f'<div class="waperu2">Atendemos en todo el Perú {bandera(44)}</div>', 'left:110px;top:540px;width:860px;height:56px;', ch('L17', 2, 1) - 0.45, S['L18'] - 0.2, 'pop', 0.3, 'none', 0.1, z=9)
    SFX.extend([(ch('L17', 1, 1) + 0.25, 'ding', 0.4), (ch('L17', 2, 1) - 0.45, 'pop', 0.7)])
    el('I_cta', cta(), 'left:110px;top:292px;width:860px;height:262px;', S['L18'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', z=8)
    SFX.append((S['L18'] - 0.2, 'pop', 0.9))
    t_sig = ch('L18', 1) + 0.6
    t_tap = E['L18'] + 0.9
    el('I_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:586px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', z=9)
    el('I_tap', '<div class="tap"></div>', 'left:500px;top:574px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, z=10)
    el('I_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:586px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, z=9)
    el('I_btn', f'<div class="wabtn">{WAICO}<b>942&nbsp;437&nbsp;464</b></div>', 'left:220px;top:1318px;width:640px;height:104px;', E['L18'] + 0.3, fin, 'pop', 0.35, 'none', 0.1, loop='pulse', parent='root', z=46)
    SFX.extend([(t_sig, 'pop', 0.8), (t_tap, 'pop', 0.9), (E['L18'] + 0.3, 'ding', 0.18)])


CNTS = []

def estudio_set(pre, t0, t1, parent):
    el(pre + '_bg', img('bg_estudio.png'), 'left:0;top:0;width:1080px;height:1060px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=parent, z=1)
    el(pre + '_placa', f'<div class="placa"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:250px;top:34px;width:310px;height:136px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=parent, z=3)
    el(pre + '_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 420, 1000), t0, t1, 'none', 0.1, 'none', 0.1, loop='breath', parent=parent, z=5)
    el(pre + '_tv', '<div class="tv"><div class="tvh">LO QUE DICE LA LEY</div></div>', 'left:590px;top:40px;width:430px;height:690px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=parent, z=4)

def manos(manga, piel, x1, x2):
    o = ''
    for x in (x1, x2):
        o += (f'<div style="position:absolute;left:{x - 24}px;top:600px;width:48px;height:62px;border-radius:22px;background:{manga};border:3px solid #FFF7EC"></div>'
              f'<div style="position:absolute;left:{x - 22}px;top:640px;width:44px;height:36px;border-radius:50%;background:{piel};border:3px solid #FFF7EC"></div>')
    return f'<div style="position:absolute;inset:0">{o}</div>'

FLECHA = '<svg viewBox="0 0 220 70" width="100%" height="100%"><path d="M12 35h170" stroke="#FFFFFF" stroke-width="12" stroke-linecap="round"/><path d="M168 12l40 23-40 23z" fill="#FFFFFF"/></svg>'
WAICO = '<svg viewBox="0 0 64 64" width="72" height="72"><circle cx="32" cy="32" r="30" fill="#fff"/><path fill="#25D366" d="M32 12a20 20 0 0 0-17.3 30l-2.7 9.8 10-2.6A20 20 0 1 0 32 12zm0 36.4a16.3 16.3 0 0 1-8.3-2.3l-.6-.4-6 1.6 1.6-5.8-.4-.6A16.4 16.4 0 1 1 32 48.4zm9-12.2c-.5-.2-2.9-1.4-3.3-1.6s-.8-.2-1.1.2-1.3 1.6-1.5 2-.6.3-1.1.1a13.4 13.4 0 0 1-6.6-5.8c-.5-.9.5-.8 1.4-2.6a.9.9 0 0 0 0-.8c0-.2-1.1-2.6-1.5-3.6s-.8-.8-1.1-.8h-1a1.8 1.8 0 0 0-1.3.6 5.5 5.5 0 0 0-1.7 4.1 9.6 9.6 0 0 0 2 5.1 21.9 21.9 0 0 0 8.4 7.4c3.1 1.3 4.3 1.4 5.9 1.2a5 5 0 0 0 3.3-2.3 4.1 4.1 0 0 0 .3-2.3c-.1-.2-.4-.3-.9-.5z"/></svg>'

PIN = '<svg viewBox="0 0 40 52" width="34" height="44"><path d="M20 2C10 2 3 9.5 3 19c0 12 17 31 17 31s17-19 17-31C37 9.5 30 2 20 2z" fill="#D91023" stroke="#fff" stroke-width="3"/><circle cx="20" cy="19" r="6.5" fill="#fff"/></svg>'

def edificio(w=300, h=300):
    return f'''<svg viewBox="0 0 300 300" width="{w}" height="{h}"><rect x="0" y="0" width="300" height="300" rx="14" fill="#CFE6FA"/>
<circle cx="245" cy="58" r="26" fill="#FFF1C9"/>
<rect x="40" y="70" width="110" height="210" rx="6" fill="#3B78C2"/><rect x="155" y="110" width="100" height="170" rx="6" fill="#4F8FD6"/>
{''.join(f'<rect x="{x}" y="{y}" width="18" height="20" rx="3" fill="#E4F0FA"/>' for x in range(54, 140, 30) for y in range(86, 270, 34))}
{''.join(f'<rect x="{x}" y="{y}" width="18" height="20" rx="3" fill="#E4F0FA"/>' for x in range(168, 245, 30) for y in range(124, 270, 34))}
<rect x="0" y="272" width="300" height="28" fill="#8CC27A"/></svg>'''

def cartel(mini=False):
    c = ' mini' if mini else ''
    return f'''<div class="cartel{c}"><div class="cph">PRÓXIMAMENTE</div><div class="cpt">TU PRIMER HOGAR</div>
<div class="cpe"><span>ENTREGA</span>lunes 30 de junio de 2025</div><div class="cpp"><i></i><i></i></div></div>'''

def folleto():
    return f'''<div class="fol"><div class="folh">TU PRIMER HOGAR</div><div class="folimg">{edificio(360, 260)}</div>
<div class="folf">Departamentos en planos</div></div>'''

def contrato():
    return '''<div class="tablet"><div class="tabh">CONTRATO DE COMPRAVENTA</div><div class="tabs">Bien futuro · Departamento</div>
<div class="dlin"></div><div class="dlin"></div><div class="dlin s"></div><div class="dlin"></div><div class="dlin s"></div>
<div class="tabsp"></div><div class="dlin"></div><div class="dlin s"></div><div class="dfirma2">firmas</div></div>'''

def calendario(fecha, anio, nota_):
    return f'''<div class="cal"><div class="calh"><i></i><i></i></div><div class="calm">{fecha}</div><div class="cala">{anio}</div><div class="caln">{nota_}</div></div>'''

LOCK_C = '<svg viewBox="0 0 120 140" width="100%" height="100%"><path d="M30 62V40a30 30 0 0 1 60 0v22" fill="none" stroke="#FFD24A" stroke-width="14" stroke-linecap="round"/><rect x="12" y="60" width="96" height="74" rx="16" fill="#FFD24A"/><circle cx="60" cy="92" r="10" fill="#0F1D3A"/><rect x="55" y="96" width="10" height="20" rx="4" fill="#0F1D3A"/></svg>'
LOCK_O = '<svg viewBox="0 0 120 140" width="100%" height="100%"><path d="M30 62V40a30 30 0 0 1 58-10" fill="none" stroke="#22C55E" stroke-width="14" stroke-linecap="round"/><rect x="12" y="60" width="96" height="74" rx="16" fill="#22C55E"/><circle cx="60" cy="92" r="10" fill="#0F1D3A"/><rect x="55" y="96" width="10" height="20" rx="4" fill="#0F1D3A"/></svg>'

def candado_card(abierto, vertical=False):
    lk = LOCK_O if abierto else LOCK_C
    if vertical:
        tx = 'INDECOPI<br>PUEDE<br>ORDENAR' if abierto else 'LO QUE<br>INDECOPI<br>PUEDE<br>ORDENAR'
        return f'<div class="pill lockv{" open" if abierto else ""}"><div class="pic">{lk}</div><div class="ptit">{tx}</div></div>'
    return f'''<div class="lockh"><div class="lkic">{lk}</div><div class="lktx"><span>LO QUE INDECOPI PUEDE ORDENAR</span><b>TE LO CUENTO AL FINAL</b></div></div>'''

def icono(k):
    I = {
     'pregunta': '<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="54" fill="#FFD24A"/><text x="60" y="84" font-size="72" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#0F1D3A">?</text></svg>',
     'ley': '<svg viewBox="0 0 120 120"><rect x="22" y="18" width="76" height="88" rx="8" fill="#F6F1E7"/><rect x="32" y="34" width="56" height="7" rx="3" fill="#C9A040"/><rect x="32" y="50" width="56" height="5" rx="2" fill="#9AA6B8"/><rect x="32" y="62" width="48" height="5" rx="2" fill="#9AA6B8"/><rect x="32" y="74" width="52" height="5" rx="2" fill="#9AA6B8"/><path d="M60 92l18 14V92z" fill="#C9A040"/></svg>',
     'obra': '<svg viewBox="0 0 120 120"><rect x="10" y="60" width="100" height="44" rx="6" fill="#6E8C99"/><rect x="10" y="56" width="100" height="8" fill="#3F535E"/><rect x="18" y="64" width="4" height="40" fill="#fff" opacity=".2"/><rect x="40" y="64" width="4" height="40" fill="#fff" opacity=".2"/><rect x="62" y="64" width="4" height="40" fill="#fff" opacity=".2"/><rect x="84" y="64" width="4" height="40" fill="#fff" opacity=".2"/><rect x="30" y="14" width="60" height="40" rx="6" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="4"/><rect x="40" y="26" width="40" height="6" rx="3" fill="#E5484D"/><rect x="40" y="38" width="28" height="5" rx="2" fill="#9AA6B8"/><circle cx="92" cy="30" r="16" fill="#E5484D"/><path d="M86 24l12 12M98 24L86 36" stroke="#fff" stroke-width="4" stroke-linecap="round"/></svg>',
     'devolver': '<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="54" fill="#22C55E"/><text x="60" y="78" font-size="50" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#fff">S/</text><path d="M24 40a40 40 0 0 1 62-14" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M86 14v16H70" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
     'mano': '<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="54" fill="#E8F1FF"/><rect x="40" y="20" width="16" height="56" rx="8" fill="#E2AE86"/><rect x="58" y="26" width="15" height="50" rx="7" fill="#E2AE86"/><rect x="75" y="34" width="14" height="42" rx="7" fill="#E2AE86"/><rect x="24" y="56" width="14" height="30" rx="7" fill="#E2AE86" transform="rotate(-30 31 71)"/><rect x="36" y="58" width="54" height="42" rx="18" fill="#E2AE86"/><rect x="34" y="94" width="56" height="16" rx="6" fill="#1F8A7A"/></svg>',
     'libro': '<svg viewBox="0 0 120 120"><rect x="18" y="20" width="84" height="84" rx="10" fill="#1F8A7A"/><rect x="28" y="30" width="64" height="64" rx="6" fill="#F6F1E7"/><rect x="38" y="42" width="44" height="6" rx="3" fill="#1F8A7A"/><rect x="38" y="56" width="44" height="5" rx="2" fill="#9AA6B8"/><rect x="38" y="68" width="36" height="5" rx="2" fill="#9AA6B8"/><path d="M76 76l18-18 8 8-18 18-11 3z" fill="#FFD24A" stroke="#0F1D3A" stroke-width="3"/></svg>',
     'indecopi': '<svg viewBox="0 0 120 120"><rect x="16" y="46" width="88" height="56" rx="6" fill="#F6F1E7"/><path d="M10 48L60 16l50 32z" fill="#2B4A6F"/><rect x="26" y="56" width="12" height="38" fill="#9AA6B8"/><rect x="46" y="56" width="12" height="38" fill="#9AA6B8"/><rect x="66" y="56" width="12" height="38" fill="#9AA6B8"/><rect x="86" y="56" width="10" height="38" fill="#9AA6B8"/><rect x="10" y="100" width="100" height="10" rx="3" fill="#2B4A6F"/><rect x="40" y="30" width="40" height="7" rx="3" fill="#D91023"/></svg>',
     'contrato': '<svg viewBox="0 0 120 120"><rect x="24" y="12" width="72" height="96" rx="8" fill="#F6F1E7" stroke="#C7CDD6" stroke-width="3"/><rect x="34" y="26" width="52" height="7" rx="3" fill="#1F3358"/><rect x="34" y="42" width="52" height="5" rx="2" fill="#9AA6B8"/><rect x="34" y="54" width="44" height="5" rx="2" fill="#9AA6B8"/><rect x="34" y="66" width="50" height="5" rx="2" fill="#9AA6B8"/><path d="M36 92c8-10 12 4 18-4s10 8 16-2" stroke="#1F3358" stroke-width="3.5" fill="none" stroke-linecap="round"/></svg>',
     'comprobante': '<svg viewBox="0 0 120 120"><path d="M28 10h64v100l-8-6-8 6-8-6-8 6-8-6-8 6-8-6-8 6z" fill="#FFFFFF" stroke="#C7CDD6" stroke-width="3"/><text x="60" y="52" font-size="26" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#1F8A7A">S/</text><rect x="38" y="64" width="44" height="5" rx="2" fill="#9AA6B8"/><rect x="38" y="76" width="34" height="5" rx="2" fill="#9AA6B8"/></svg>',
     'chat': '<svg viewBox="0 0 120 120"><rect x="30" y="8" width="60" height="104" rx="12" fill="#1E293B"/><rect x="36" y="20" width="48" height="80" rx="4" fill="#E9EEF3"/><rect x="42" y="30" width="34" height="14" rx="6" fill="#CFF5DC"/><rect x="44" y="52" width="34" height="14" rx="6" fill="#FFFFFF"/><rect x="42" y="74" width="28" height="14" rx="6" fill="#CFF5DC"/></svg>',
     'folleto': '<svg viewBox="0 0 120 120"><rect x="16" y="18" width="88" height="84" rx="8" fill="#FFFFFF" stroke="#C7CDD6" stroke-width="3"/><rect x="24" y="26" width="72" height="44" rx="4" fill="#CFE6FA"/><rect x="34" y="34" width="18" height="36" fill="#3B78C2"/><rect x="56" y="42" width="16" height="28" fill="#4F8FD6"/><rect x="24" y="78" width="54" height="7" rx="3" fill="#E07B39"/><rect x="24" y="90" width="40" height="5" rx="2" fill="#9AA6B8"/></svg>',
    }
    return I[k]

def pildora(ic, titulo, largo=False):
    return f'<div class="pill"><div class="pic">{ic}</div><div class="ptit{" l" if largo else ""}">{titulo}</div></div>'

def detalle(sub, marca):
    m = f'<div class="pm ok">{OK}</div>' if marca == 'ok' else (f'<div class="pm x">{XX}</div>' if marca == 'x' else '')
    return f'<div class="pdet{"" if m else " nm"}"><div class="psub">{sub}</div>{m}</div>'

def whatsapp():
    wa = '<svg viewBox="0 0 64 64" width="70" height="70"><circle cx="32" cy="32" r="30" fill="#25D366"/><path fill="#fff" d="M32 12a20 20 0 0 0-17.3 30l-2.7 9.8 10-2.6A20 20 0 1 0 32 12zm0 36.4a16.3 16.3 0 0 1-8.3-2.3l-.6-.4-6 1.6 1.6-5.8-.4-.6A16.4 16.4 0 1 1 32 48.4zm9-12.2c-.5-.2-2.9-1.4-3.3-1.6s-.8-.2-1.1.2-1.3 1.6-1.5 2-.6.3-1.1.1a13.4 13.4 0 0 1-6.6-5.8c-.5-.9.5-.8 1.4-2.6a.9.9 0 0 0 0-.8c0-.2-1.1-2.6-1.5-3.6s-.8-.8-1.1-.8h-1a1.8 1.8 0 0 0-1.3.6 5.5 5.5 0 0 0-1.7 4.1 9.6 9.6 0 0 0 2 5.1 21.9 21.9 0 0 0 8.4 7.4c3.1 1.3 4.3 1.4 5.9 1.2a5 5 0 0 0 3.3-2.3 4.1 4.1 0 0 0 .3-2.3c-.1-.2-.4-.3-.9-.5z"/></svg>'
    return f'''<div class="wa"><div class="wah">{wa}<span>Escríbenos por WhatsApp</span></div>
<div class="wanum"><span id="g1">942</span><span id="g2">437</span><span id="g3">464</span></div>
<div class="wamail">aspillagayasociados@gmail.com</div>
<div class="waperu vacio"></div></div>'''

def cta():
    return f'''<div class="wa cta"><div class="ctah">GUARDA ESTE VIDEO</div>
<div class="ctarow"><div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M12 6h24a2 2 0 0 1 2 2v34l-14-9-14 9V8a2 2 0 0 1 2-2z" fill="#FFD24A"/></svg><span>Guárdalo</span></div>
<div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M4 22L44 6 34 44 24 30z" fill="#25D366"/><path d="M24 30l20-24-26 20z" fill="#1A9E4B"/></svg><span>Envíalo a quien paga su departamento</span></div></div>
<div class="ctanum">WhatsApp 942&nbsp;437&nbsp;464 · Atendemos en todo el Perú {bandera(40)}</div></div>'''

CSS = open(f'{BASE}/estilos.css').read()

JS = r'''
const E=__ELS__; const SUB=__SUB__; const CNTS=__CNT__; const WA=__WA__;
function cl(x,a,b){return Math.max(a,Math.min(b,x));}
function eo(x){x=cl(x,0,1);return 1-Math.pow(1-x,3);}
function eb(x){x=cl(x,0,1);const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2);}
function sm(x){x=cl(x,0,1);return x*x*(3-2*x);}
for(const e of E){e.n=document.getElementById(e.id);}
let subKey='';
function seek(t){
 for(const e of E){const n=e.n;
  if(!(t>=e.tin&&t<e.tout)){ if(n.style.visibility!=='hidden'){n.style.visibility='hidden';n.style.opacity='0';} continue;}
  let op=1,tx=0,ty=0,sc=1,sy=1,sxw=1;const pi=(t-e.tin)/e.din, po=(e.tout-t)/e.dout;
  switch(e.ain){case 'fade':op*=eo(pi);break;case 'up':op*=eo(pi);ty+=(1-eo(pi))*70;break;case 'down':op*=eo(pi);ty-=(1-eo(pi))*70;break;
   case 'left':op*=eo(pi);tx-=(1-eo(pi))*160;break;case 'right':op*=eo(pi);tx+=(1-eo(pi))*160;break;
   case 'pop':op*=eo(pi*1.6);sc*=0.55+0.45*eb(pi);break;case 'stamp':op*=eo(pi*2.2);sc*=1+(1-eo(pi))*1.1;break;
   case 'zoom':op*=eo(pi);sc*=0.85+0.15*eo(pi);break;case 'unfold':sy=Math.max(0.02,eo(pi));break;case 'punch':sc*=1+Math.sin(cl(pi,0,1)*Math.PI)*0.06;break;
   case 'wipe':sxw=Math.max(0.02,eo(pi));break;}
  if(e.aout==='fade')op*=eo(po);
  if(e.aout==='fold')sy*=Math.max(0.02,cl(po,0,1));
  const tl=t-e.tin;
  if(e.loop==='breath')sc*=1+Math.sin(tl*2.1)*0.008;
  if(e.loop==='pulse')sc*=1+Math.sin(tl*4)*0.015;
  if(e.loop==='beat')sc*=1+Math.pow(Math.max(0,Math.sin(tl*7)),6)*0.08;
  if(e.loop==='bounce')ty-=Math.abs(Math.sin(tl*Math.PI*1.7))*26;
  if(e.loop==='dots'){const ds=n.querySelectorAll('i');ds.forEach((d,k)=>{d.style.opacity=(0.35+0.65*Math.max(0,Math.sin(tl*7-k*0.9))).toFixed(2);});}
  if(e.kb){const [a,b,s0,s1,x0,x1,y0,y1]=e.kb;const q=sm((t-a)/(b-a));sc*=s0+(s1-s0)*q;tx+=x0+(x1-x0)*q;ty+=y0+(y1-y0)*q;}
  if(e.keys){let g=null;for(const k of e.keys){if(t>=k[0]&&t<k[1]){g=k;break;}}if(!g){g=(t<e.keys[0][0])?e.keys[0]:e.keys[e.keys.length-1];}const [a,b,s0,s1,x0,x1,y0,y1]=g;const q=sm((t-a)/(b-a));sc*=s0+(s1-s0)*q;tx+=x0+(x1-x0)*q;ty+=y0+(y1-y0)*q;}
  if(e.path){const [a,b,x0,y0,x1,y1]=e.path;const p=cl((t-a)/(b-a),0,1);const q=p*p;tx+=x0+(x1-x0)*q;ty+=y0+(y1-y0)*q;}
  n.style.visibility='visible';n.style.opacity=op.toFixed(3);
  n.style.transform='translate('+tx.toFixed(1)+'px,'+ty.toFixed(1)+'px) scale('+(sc*sxw).toFixed(4)+','+(sc*sy).toFixed(4)+') rotate('+(e.rot||0)+'deg)';
 }
 let s=null;for(const c of SUB){if(t>=c.t0&&t<c.t1){s=c;break;}}
 const box=document.getElementById('sub');
 if(!s){if(subKey!==''){box.innerHTML='';subKey='';}}
 else{let k=0;for(const w of s.words){if(t>=w[1])k++;}const key=s.t0+':'+k;
  if(key!==subKey){subKey=key;let h='';s.words.forEach((w,i)=>{const cls=(i<k?(s.oro[i]?'o':''):'f');h+=(w[0]==='|'?'<br>':'<span class="'+cls+'">'+w[0]+'</span>');});box.innerHTML='<div class="sl">'+h+'</div>';}}
 for(const C of CNTS){const c=document.getElementById(C[0]);if(!c)continue;const p=eo((t-C[1])/(C[2]-C[1]));const st=C[3]>=10000?100:10;const v=Math.round(C[3]*p/st)*st;const sv=v>=1000?(Math.floor(v/1000)+'&nbsp;'+String(v%1000).padStart(3,'0')):String(v);c.innerHTML=C[4]+sv;}
 for(let i=0;i<3;i++){const g=document.getElementById('g'+(i+1));if(g){g.className=(t>=WA[i]&&t<WA[3])?'on':'';}}
}
window.seek=seek;
'''

def html_doc():
    construir()
    def render_el(e):
        inner = e['html']
        if inner == '__HIJOS__':
            inner = ''.join(render_el(c) for c in ELS if c['parent'] == e['id'])
        return f'<div id="{e["id"]}" class="e {e["cls"]}" style="{e["style"]}z-index:{e["z"]}">{inner}</div>'
    root = ''.join(render_el(e) for e in ELS if e['parent'] == 'root')
    stage = ''.join(render_el(e) for e in ELS if e['parent'] == 'stage')
    els = [{k: e[k] for k in ('id', 'tin', 'tout', 'ain', 'din', 'aout', 'dout', 'loop', 'kb', 'path', 'rot', 'keys')} for e in ELS]
    cnt = CNTS
    g = CHT['L17'][1]; dd = (g[1] - g[0]) / 3
    wa = [g[0], g[0] + dd, g[0] + 2 * dd, S['L18'] - 0.2]
    js = JS.replace('__ELS__', json.dumps(els)).replace('__SUB__', json.dumps(SUB, ensure_ascii=False)).replace('__CNT__', json.dumps(cnt)).replace('__WA__', json.dumps(wa))
    doc = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="root">{root}<div id="stage">{stage}</div><div id="sub"></div></div>
<script>{js}</script></body></html>'''
    open(f'{BASE}/reel.html', 'w').write(doc)
    json.dump({'S': S, 'E': E, 'SFX': SFX}, open(f'{BASE}/tiempos.json', 'w'), indent=1)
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
            pg.goto(f'file://{BASE}/reel.html'); pg.wait_for_timeout(600)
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
        html_doc(); print('html ok', len(ELS), 'elementos; fin voz', E['L18'])
    elif cmd == 'preview':
        html_doc()
        ts = [float(x) for x in sys.argv[2].split(',')]
        capturar([(k, t) for k, t in enumerate(ts)], f'{BASE}/prev', 88, workers=1)
        print('prev ok')
    elif cmd == 'frames':
        html_doc()
        n = int(TOTAL * FPS)
        ts = [(k, round((k + 0.5) / FPS, 4)) for k in range(int(COVER * FPS), n)]
        capturar(ts, f'{BASE}/frames', 92, workers=int(sys.argv[2]) if len(sys.argv) > 2 else 2)
        print('frames ok')

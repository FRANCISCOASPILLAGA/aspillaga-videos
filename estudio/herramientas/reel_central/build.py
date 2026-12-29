"""Reel 1 del martes 29-dic-2026 — molde «caricatura oficial con pantallita de la prueba y píldoras».
Consumidor financiero / centrales de riesgo: pagaste tu deuda y sigues como deudor
(Ley 28587, art. 13 incorporado por la Ley 32327; Res. SBS 01741-2026, art. 41-B; Ley 29571, arts. 24.1 y 42.3).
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
GAP = {'L01': .26, 'L02': .30, 'L03': .24, 'L04': .22, 'L05': .24, 'L06': .36, 'L07': .24, 'L08': .22, 'L09': .22,
       'L10': .22, 'L11': .22, 'L12': .22, 'L13': .24, 'L14': .26, 'L15': .20, 'L15b': .26, 'L16': .22, 'L17': .24}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video:', 'Guarda este video'), ('pagaste tu deuda…', 'pagaste tu deuda'), ('y sigues apareciendo', 'y sigues apareciendo'), ('como deudor.', 'como deudor')],
 'L02': [('Al final te digo', 'Al final te digo'), ('en cuántos días', 'en cuántos días'), ('deben actualizar tu registro.', 'deben actualizar tu registro')],
 'L03': [('El lunes 3 de agosto', 'El lunes tres de agosto'), ('de 2026,', 'de dos mil veintiséis'), ('Gladys pagó toda su deuda:', 'Gladys pagó toda su deuda'), ('S/&nbsp;4&nbsp;800.', 'cuatro mil ochocientos soles')],
 'L04': [('Dos semanas después', 'Dos semanas después'), ('pidió un préstamo de S/&nbsp;20&nbsp;000', 'pidió un préstamo de veinte mil soles'), ('para su negocio.', 'para su negocio')],
 'L05': [('Se lo negaron:', 'Se lo negaron'), ('en la central de riesgo', 'en la central de riesgo'), ('seguía apareciendo', 'seguía apareciendo'), ('con deuda vencida.', 'con deuda vencida')],
 'L06': [('En el banco solo le dijeron:', 'En el banco solo le dijeron'), ('«espere unos meses».', 'espere unos meses')],
 'L07': [('¿Te pasa algo así?', 'Te pasa algo así'), ('Esto dice la ley.', 'Esto dice la ley')],
 'L08': [('Si ya pagaste', 'Si ya pagaste'), ('y estás al día,', 'y estás al día'), ('pide al banco tu constancia', 'pide al banco tu constancia'), ('de regularización.', 'de regularización')],
 'L09': [('Te la deben dar', 'Te la deben dar'), ('en 7 días hábiles,', 'en siete días hábiles'), ('sin costo.', 'sin costo')],
 'L10': [('En ese plazo,', 'En ese plazo'), ('el banco debe informar', 'el banco debe informar'), ('tu pago a la SBS.', 'tu pago a la ese be ese')],
 'L11': [('Y si tú se lo pides,', 'Y si tú se lo pides'), ('la SBS informa', 'la ese be ese informa'), ('en 7 días hábiles', 'en siete días hábiles'), ('a entidades financieras', 'a entidades financieras'), ('y centrales privadas.', 'y centrales privadas')],
 'L12': [('Guarda tus comprobantes', 'Guarda tus comprobantes'), ('y tu solicitud con cargo.', 'y tu solicitud con cargo')],
 'L13': [('Si no cumplen,', 'Si no cumplen'), ('reclama por escrito al banco', 'reclama por escrito al banco'), ('o denuncia ante Indecopi.', 'o denuncia ante Indecopi')],
 'L14': [('Con ayuda legal,', 'Con ayuda legal'), ('Gladys pidió su constancia', 'Gladys pidió su constancia'), ('y el aviso de la SBS.', 'y el aviso de la ese be ese')],
 'L15': [('Como te prometí:', 'Como te prometí'), ('cuando la central privada', 'cuando la central privada'), ('recibe la información,', 'recibe la información'), ('tiene 2 días hábiles', 'tiene dos días hábiles'), ('para actualizar tu registro.', 'para actualizar tu registro')],
 'L15b': [('Ojo: actualizar', 'Ojo actualizar'), ('no es borrar tu historial.', 'no es borrar tu historial')],
 'L16': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos con tu reclamo', 'te ayudamos con tu reclamo'), ('y tu denuncia.', 'y tu denuncia')],
 'L17': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942&nbsp;437&nbsp;464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L18': [('Guárdalo, envíaselo', 'Guárdalo envíaselo'), ('a quien pagó una deuda y síguenos:', 'a quien pagó una deuda y síguenos'), ('quizá no te volvamos a aparecer.', 'quizá no te volvamos a aparecer')],
}
ORO = {'guarda', 'video:', 'deuda…', 'deudor.', 'días', 'registro.', 'lunes', '3', '2026,', 's/', '4', '800.', '20', '000', 'semanas', 'negaron:', 'vencida.',
       '«espere', 'meses».', 'ley.', 'constancia', 'regularización.', '7', 'hábiles,', 'hábiles', 'costo.', 'sbs.', 'sbs', 'privadas.', 'comprobantes', 'cargo.',
       'escrito', 'indecopi.', 'legal,', 'prometí:', 'privada', '2', 'ojo:', 'borrar', 'historial.', 'aspillaga', '&', 'asociados', 'whatsapp', '942', '437', '464.', 'perú.', 'síguenos:', 'guárdalo,', 's/&nbsp;4&nbsp;800.', 's/&nbsp;20&nbsp;000', '942&nbsp;437&nbsp;464.'}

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
    cambio = S['L07'] - 0.3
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
    PIE = 1012  # pies de los personajes: con el empuje de cámara no tocan el borde de la escena
    # ---------- elementos fijos
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Pagaste tu deuda… y sigues como deudor</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'down', 0.4, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'fade', 0.5, 'none', 0.1, parent='root', z=50)
    el('ilus1', '<div class="ref">Historia ilustrativa</div>', 'left:40px;top:1496px;width:1000px;height:54px;', COVER, S['L07'] - 0.2, 'fade', 0.4, 'fade', 0.2, parent='root', z=40)
    el('ilus2', '<div class="ref">Historia ilustrativa</div>', 'left:40px;top:1496px;width:1000px;height:54px;', S['L14'] - 0.25, S['L15'] - 0.25, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA A: gancho (pagó S/ 4 800 y la central la sigue mostrando en rojo)
    a0, a1 = COVER, S['L03'] - 0.18
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='800px 620px')
    el('A_bg', img('bg_bodega.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_gl', img('gladys_preocupada.png'), char('gladys_preocupada.png', 250, PIE), a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=6)
    el('A_rep', reporte(), 'left:560px;top:250px;width:470px;height:420px;', ch('L01', 2) - 0.1, a1, 'right', 0.4, 'none', 0.1, parent='camA', z=7)
    SFX.append((ch('L01', 2) - 0.1, 'whoosh', 0.5))
    el('A_monto', '<div class="montobox"><div class="monto" id="cntA">S/&nbsp;0</div><div class="cinta">PAGASTE… Y SIGUES EN ROJO</div></div>',
       'left:140px;top:10px;width:800px;height:196px;', T0, S['L02'] - 0.1, 'pop', 0.35, 'fade', 0.2, z=9)
    CNTS.append(['cntA', T0 + 0.05, ch('L01', 1, 1) - 0.05, 4800, 'S/&nbsp;'])
    t_v = ch('L01', 3) + 0.2
    el('A_vence', '<div class="sellito">SIGUE EN ROJO</div>', 'left:600px;top:690px;width:390px;height:84px;', t_v, a1, 'stamp', 0.3, 'none', 0.1, rot=-6, z=8)
    SFX.extend([(T0, 'pop', 0.8), (t_v, 'sello', 0.5)])
    el('A_lock', candado_card(False), 'left:140px;top:10px;width:800px;height:196px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: la bodega y el pago total (fecha completa)
    b0, b1 = S['L03'] - 0.18, S['L04'] - 0.18
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.06, 0, 0, 0, 0], orig='320px 640px')
    el('B_bg', img('bg_bodega.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_gl', img('gladys_feliz.png'), char('gladys_feliz.png', 250, PIE), b0, b1, 'left', 0.45, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_cal', calendario('lunes 3 de agosto', '2026', 'Pagó toda su deuda'), 'left:600px;top:20px;width:400px;height:236px;', b0 + 0.45, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.append((b0 + 0.5, 'flip', 0.8))
    t_vo = ch('L03', 2) - 0.1
    el('B_vou', voucher(), 'left:590px;top:290px;width:420px;height:400px;', t_vo, b1, 'up', 0.4, 'none', 0.1, z=8)
    SFX.append((t_vo, 'pop', 1.0))
    t_ok = ch('L03', 3) - 0.05
    el('B_ok', '<div class="sellito verde">CANCELADO</div>', 'left:640px;top:590px;width:320px;height:84px;', t_ok, b1, 'stamp', 0.3, 'none', 0.1, rot=-6, z=9)
    SFX.extend([(t_ok, 'sello', 0.45), (t_ok + 0.05, 'ding', 0.25)])

    # ---------- ESCENA C: el banco, dos semanas después (pidió S/ 20 000 y se lo negaron)
    c0, c1 = S['L04'] - 0.18, S['L06'] - 0.18
    SFX.append((c0 - W_, 'whoosh', 0.9))
    cam('camC', c0, c1, [c0, c1, 1.0, 1.05, 0, 0, 0, 0], orig='540px 640px')
    el('C_bg', img('bg_banco.png'), 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=1)
    el('C_g1', img('gladys_feliz.png'), char('gladys_feliz.png', 230, PIE), c0, S['L05'] - 0.05, 'none', 0.1, 'none', 0.1, parent='camC', z=6)
    el('C_g2', img('gladys_preocupada.png'), char('gladys_preocupada.png', 230, PIE), S['L05'] - 0.05, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=6)
    el('C_as', img('asesor.png'), char('asesor.png', 860, PIE + 8), c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=4)
    el('C_cal', calendario('lunes 17 de agosto', '2026', 'Pide su préstamo'), 'left:40px;top:16px;width:400px;height:236px;', c0 + 0.1, S['L05'] + 0.4, 'pop', 0.3, 'fade', 0.15, z=8)
    SFX.append((c0 + 0.1, 'flip', 1.0))
    t_so = ch('L04', 1) - 0.1
    t_den = S['L05'] + 0.05
    el('C_sol', solicitud(), 'left:560px;top:16px;width:460px;height:226px;', t_so, t_den, 'right', 0.4, 'none', 0.1, z=8)
    SFX.append((t_so, 'whoosh', 0.5))
    el('C_sol2', solicitud('no'), 'left:560px;top:16px;width:460px;height:226px;', t_den, c1, 'punch', 0.3, 'none', 0.1, z=8)
    SFX.append((t_den, 'sello', 0.5))
    t_rp = max(ch('L05', 1) - 0.1, S['L05'] + 0.45)
    el('C_rep', reporte(mini=True), 'left:40px;top:16px;width:480px;height:226px;', t_rp, c1, 'left', 0.4, 'none', 0.1, z=8)
    SFX.append((t_rp, 'pop', 0.9))

    # ---------- ESCENA D: «espere unos meses»
    d0, d1 = S['L06'] - 0.18, S['L07'] - 0.2
    SFX.append((d0 - W_, 'whoosh', 0.9))
    cam('camD', d0, d1, [d0, d1, 1.05, 1.0, 0, 0, 0, 0], orig='700px 620px')
    el('D_bg', img('bg_banco.png'), 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=1)
    el('D_gl', img('gladys_triste.png'), char('gladys_triste.png', 230, PIE), d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=6)
    el('D_as', img('asesor.png'), char('asesor.png', 800, PIE + 8), d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=5)
    el('D_glo', '<div class="globo">«Espere unos<br>meses…»<i></i></div>', 'left:500px;top:14px;width:560px;height:190px;', S['L06'] + 0.8, d1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.append((S['L06'] + 0.8, 'pop', 1.0))

    # ---------- ESCENA F: el Estudio explica con la pantallita (¿te pasa? / pide tu constancia)
    f0, f1 = S['L07'] - 0.2, S['L09'] - 0.15
    SFX.append((f0 - W_, 'whoosh', 0.9))
    P = [
     ('P0', S['L07'] - 0.05, S['L08'] - 0.1, 'pregunta', '¿TE PASA<br>ALGO ASÍ?', 'Esto dice<br>la ley', ch('L07', 1) - 0.1, '', False),
     ('P1', S['L08'] - 0.1, f1, 'constancia', 'PIDE TU<br>CONSTANCIA', 'de regularización,<br>si ya estás al día', ch('L08', 2) - 0.1, '', False),
    ]
    keys = [[a, b, 1.0, 1.05, 0, 0, 0, 0] for (pid, a, b, *_r) in P]
    cam('camF', f0, f1, None, orig='1000px 520px', keys=keys)
    estudio_set('F', f0, f1, 'camF')
    for pid, a, b, ic, tit, sub, tsub, marca, largo in P:
        el(pid, pildora(icono(ic), tit, largo), 'left:610px;top:118px;width:390px;height:590px;', a, b, 'up', 0.3, 'fade', 0.15, parent='camF', z=6)
        SFX.append((a, 'pop', 0.9))
        if b - a > 2.6:
            tsub = max(a + 0.45, min(tsub, b - 2.1))
        el(pid + 's', detalle(sub, marca), 'left:610px;top:486px;width:390px;height:222px;', tsub, b, 'up', 0.28, 'fade', 0.15, parent='camF', z=7)
        SFX.append((tsub, 'pop', 0.7))

    # ---------- ESCENA Z9: 7 días hábiles, sin costo (infografía a pantalla completa)
    z0, z1 = S['L09'] - 0.15, ch('L10', 1) - 0.25
    SFX.append((z0 - W_, 'whoosh', 0.9))
    el('Z9_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1060px;', z0, z1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camZ9', z0, z1, [z0, z1, 1.0, 1.06, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('Z9_gl', img('gladys_feliz.png'), char('gladys_feliz.png', 250, 1000, 760), z0, z1, 'left', 0.35, 'none', 0.1, loop='breath', parent='camZ9', z=5)
    el('Z9_doc', '<div class="folder"><span>CONSTANCIA</span></div>', 'left:392px;top:776px;width:230px;height:106px;', z0 + 0.25, z1, 'pop', 0.3, 'none', 0.1, parent='camZ9', z=6)
    el('Z9_rel', f'<div class="relojg">{icono("reloj")}</div>', 'left:650px;top:40px;width:300px;height:300px;', z0 + 0.1, z1, 'pop', 0.35, 'none', 0.1, parent='camZ9', z=5)
    el('Z9_tx', '<div class="grande">7 DÍAS<br>HÁBILES</div>', 'left:540px;top:360px;width:520px;height:250px;', ch('L09', 1) - 0.1, z1, 'pop', 0.3, 'none', 0.1, parent='camZ9', z=6)
    el('Z9_sc', '<div class="chip verde grande2">SIN COSTO</div>', 'left:600px;top:650px;width:400px;height:96px;', ch('L09', 2) - 0.58, z1, 'stamp', 0.3, 'none', 0.1, rot=-4, parent='camZ9', z=7)
    SFX.extend([(z0 + 0.1, 'pop', 0.9), (ch('L09', 1) - 0.1, 'pop', 1.0), (ch('L09', 2) - 0.58, 'sello', 0.45), (ch('L09', 2) - 0.5, 'ding', 0.25)])

    # ---------- ESCENA Z10: quién informa a quién (banco → SBS; tú → SBS → entidades y centrales privadas)
    y0, y1 = z1, S['L12'] - 0.15
    SFX.append((y0 - W_, 'whoosh', 0.9))
    el('Z10_bg', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', y0, y1, 'none', 0.1, 'none', 0.1, z=1)
    k1 = S['L11'] - 0.1
    cam('camZ10', y0, y1, None, z=2, orig='540px 480px', keys=[[y0, k1, 1.0, 1.04, 0, 0, 0, 0], [k1, y1, 1.0, 1.04, 0, 0, 0, 0]])
    # paso 1 (L10): banco → SBS
    el('Z_ban', nodo(icono('banco'), 'BANCO'), 'left:70px;top:300px;width:300px;height:320px;', y0 + 0.05, k1, 'pop', 0.3, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_pl', '<div class="chip azul2 dos2">En ese plazo:<br><b>7 días hábiles</b></div>', 'left:240px;top:700px;width:600px;height:140px;', y0 + 0.1, k1, 'up', 0.3, 'fade', 0.15, parent='camZ10', z=6)
    t_fl = y0 + 0.3
    el('Z_f1', f'<div class="flecha">{FLECHA}</div>', 'left:385px;top:430px;width:300px;height:80px;transform-origin:left center;', t_fl, k1, 'wipe', 0.45, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_f1t', '<div class="flt">Informa<br>tu pago</div>', 'left:365px;top:320px;width:340px;height:100px;', t_fl + 0.15, k1, 'fade', 0.3, 'fade', 0.15, parent='camZ10', z=6)
    el('Z_sbs', nodo(icono('sbs2'), 'SBS'), 'left:710px;top:300px;width:300px;height:320px;', t_fl + 0.45, k1, 'pop', 0.3, 'fade', 0.15, parent='camZ10', z=5)
    SFX.extend([(y0 + 0.05, 'pop', 0.8), (y0 + 0.1, 'pop', 0.7), (t_fl, 'whoosh', 0.5), (t_fl + 0.45, 'pop', 0.9)])
    # paso 2 (L11): tú → SBS → entidades y centrales privadas
    el('Z_tu', nodo(f'<img src="{IMG}/gladys_feliz.png" style="height:170px">', 'TÚ LO<br>PIDES'), 'left:85px;top:300px;width:220px;height:320px;', k1, y1, 'pop', 0.3, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_f2', f'<div class="flecha">{FLECHA}</div>', 'left:309px;top:430px;width:66px;height:64px;transform-origin:left center;', k1 + 0.4, y1, 'wipe', 0.35, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_sbs2', nodo(icono('sbs2'), 'SBS'), 'left:379px;top:300px;width:220px;height:320px;', ch('L11', 1) - 0.1, y1, 'pop', 0.3, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_f3', f'<div class="flecha">{FLECHA}</div>', 'left:603px;top:430px;width:66px;height:64px;transform-origin:left center;', ch('L11', 1) + 0.35, y1, 'wipe', 0.35, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_rec', '<div class="nodo rec"><div class="rl" id="rl1">Entidades<br>financieras</div><div class="rl" id="rl2">Centrales<br>privadas</div></div>', 'left:673px;top:300px;width:330px;height:320px;', ch('L11', 1) + 0.6, y1, 'pop', 0.3, 'fade', 0.15, parent='camZ10', z=5)
    el('Z_ok1', f'<div class="pm ok tick">{OK}</div>', 'left:940px;top:360px;width:50px;height:50px;', ch('L11', 3) - 0.05, y1, 'pop', 0.25, 'fade', 0.15, parent='camZ10', z=7)
    el('Z_ok2', f'<div class="pm ok tick">{OK}</div>', 'left:940px;top:510px;width:50px;height:50px;', ch('L11', 4) - 0.05, y1, 'pop', 0.25, 'fade', 0.15, parent='camZ10', z=7)
    el('Z_pl2', '<div class="chip azul2 dos2"><b>7 días hábiles</b><br><small>desde tu solicitud, mientras<br>se actualiza la central</small></div>', 'left:200px;top:690px;width:680px;height:180px;', ch('L11', 2) - 0.1, y1, 'up', 0.3, 'fade', 0.15, parent='camZ10', z=6)
    SFX.extend([(k1, 'pop', 0.8), (k1 + 0.4, 'whoosh', 0.4), (ch('L11', 1) - 0.1, 'pop', 0.8), (ch('L11', 1) + 0.35, 'whoosh', 0.4),
                (ch('L11', 1) + 0.6, 'pop', 0.8), (ch('L11', 2) - 0.1, 'pop', 0.7), (ch('L11', 3) - 0.05, 'tick', 1.0), (ch('L11', 4) - 0.05, 'tick', 1.0)])

    # ---------- ESCENA F2: vuelta al Estudio: guarda tus pruebas
    g0p, g1p = S['L12'] - 0.15, S['L13'] - 0.15
    SFX.append((g0p - W_, 'whoosh', 0.9))
    cam('camF2', g0p, g1p, [g0p, g1p, 1.0, 1.05, 0, 0, 0, 0], orig='1000px 520px')
    estudio_set('F2', g0p, g1p, 'camF2')
    el('F_prh', '<div class="prh">GUARDA TUS PRUEBAS</div>', 'left:598px;top:52px;width:414px;height:66px;', g0p + 0.05, g1p, 'down', 0.3, 'fade', 0.15, parent='camF2', z=6)
    filas = [('comprobante', 'Comprobantes<br>de pago', ch('L12', 0, 1) + 0.05), ('carta', 'Solicitud<br>con cargo', ch('L12', 1, 1) + 0.05)]
    for k, (ic, tx, tt) in enumerate(filas):
        y = 150 + 170 * k
        el(f'F_t{k}', f'<div class="prow"><div class="ric">{icono(ic)}</div><div class="rtx">{tx}</div></div>', f'left:610px;top:{y}px;width:390px;height:140px;', g0p + 0.1 + 0.15 * k, g1p, 'left', 0.3, 'fade', 0.15, parent='camF2', z=7)
        el(f'F_c{k}', f'<div class="pm ok tick">{OK}</div>', f'left:940px;top:{y + 42}px;width:56px;height:56px;', tt, g1p, 'pop', 0.25, 'fade', 0.15, parent='camF2', z=8)
        SFX.append((tt, 'tick', 1.0))
    SFX.append((g0p + 0.1, 'pop', 0.7))

    # corte a escena: si no cumplen (Indecopi)
    def corte(cid, t0, t1, bg, actores, titulo, icono_html, detalle_html, tdet, extra=None):
        SFX.append((t0 - W_, 'whoosh', 0.8))
        cam(cid, t0, t1, [t0, t1, 1.0, 1.05, 0, 0, 0, 0], z=20, orig='540px 640px')
        el(cid + '_bg', img(bg), 'left:0;top:0;width:1080px;height:1060px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=cid, z=1)
        for k, (h_, st, z) in enumerate(extra or []):
            el(f'{cid}_x{k}', h_, st, t0, t1, 'none', 0.1, 'none', 0.1, parent=cid, z=z)
        for k, (png, cx, feet, z) in enumerate(actores):
            el(f'{cid}_a{k}', img(png), char(png, cx, feet), t0, t1, 'none', 0.1, 'none', 0.1, parent=cid, z=z)
        tdet = min(max(tdet, t0 + 2.1), t1 - 2.0)
        el(cid + '_card', f'<div class="xcard"><div class="xic">{icono_html}</div><div class="xtx"><div class="xt">{titulo}</div></div></div>', 'left:110px;top:12px;width:860px;height:190px;', t0 + 0.1, tdet, 'down', 0.35, 'fade', 0.15, z=26)
        el(cid + '_det', f'<div class="xdet"><div>{detalle_html}</div></div>', 'left:110px;top:12px;width:860px;height:190px;', tdet, t1, 'pop', 0.3, 'fade', 0.15, z=27)
        SFX.append((t0 + 0.1, 'pop', 0.7)); SFX.append((tdet, 'pop', 0.8))
    x0, x1 = S['L13'] - 0.15, S['L14'] - 0.25
    corte('X1', x0, x1, 'bg_indecopi.png', [('gladys_preocupada.png', 230, PIE, 7), ('funcionario.png', 850, 1080, 4)],
          'SI NO<br>CUMPLEN', icono('libro'), '<span style="font-size:40px">Reclama por escrito al banco<br><b>o</b> denuncia ante Indecopi</span>', ch('L13', 1) + 0.6,
          extra=[('<div class="most2"><div class="mtop2"></div><div class="mfront2 az"><div class="msign2">PROTECCIÓN<br>AL CONSUMIDOR</div></div></div>', 'left:600px;top:650px;width:480px;height:420px;', 6)])

    # ---------- ESCENA G: la salida de la historia (lo que hizo Gladys)
    g0, g1 = S['L14'] - 0.25, S['L15'] - 0.25
    SFX.append((g0 - W_, 'whoosh', 0.9))
    cam('camG', g0, g1, [g0, g1, 1.0, 1.05, 0, -20, 0, 0], orig='540px 640px')
    el('G_bg', img('bg_bodega.png'), 'left:0;top:0;width:1080px;height:1060px;', g0, g1, 'none', 0.1, 'none', 0.1, parent='camG', z=1)
    el('G_gl', img('gladys_feliz.png'), char('gladys_feliz.png', 330, PIE), g0, g1, 'left', 0.4, 'none', 0.1, loop='breath', parent='camG', z=5)
    el('G_doc', '<div class="folder"><span>CONSTANCIA</span></div>', 'left:500px;top:712px;width:236px;height:106px;', g0 + 0.3, g1, 'pop', 0.3, 'none', 0.1, parent='camG', z=6)
    el('G_check', '<div class="lst"><div class="lsth">CON AYUDA LEGAL, GLADYS:</div><div class="lsti"><i></i>Pidió su constancia</div><div class="lsti"><i></i>Pidió el aviso de la SBS</div></div>',
       'left:110px;top:12px;width:860px;height:188px;', g0 + 0.1, g1, 'down', 0.35, 'none', 0.1, z=7)
    for k, tt in enumerate((ch('L14', 1, 1) - 0.45, ch('L14', 2, 1) - 0.4)):
        el(f'G_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:145px;top:{78 + 60 * k}px;width:50px;height:50px;', tt, g1, 'pop', 0.25, 'none', 0.1, z=8)
        SFX.append((tt, 'tick', 1.0))

    # ---------- ESCENA R: vuelta al Estudio: el candado del inicio se abre («Como te prometí») + advertencia
    r0, r1 = S['L15'] - 0.25, S['L16'] - 0.25
    SFX.append((r0 - W_, 'whoosh', 0.9))
    cam('camR', r0, r1, None, orig='1000px 520px', keys=[[r0, r1, 1.0, 1.05, 0, 0, 0, 0]])
    estudio_set('R', r0, r1, 'camR')
    t_open = ch('L15', 3) - 0.1
    el('R_lock1', candado_card(False, vertical=True), 'left:610px;top:118px;width:390px;height:590px;', r0 + 0.05, t_open, 'pop', 0.3, 'none', 0.1, parent='camR', z=7)
    el('R_lock2', candado_card(True, vertical=True), 'left:610px;top:118px;width:390px;height:590px;', t_open, r1, 'punch', 0.3, 'none', 0.1, parent='camR', z=7)
    el('R_lock2s', detalle('la central <b>privada</b>,<br>desde que recibe<br>la información', 'ok'), 'left:610px;top:486px;width:390px;height:222px;', t_open + 0.3, r1, 'up', 0.28, 'none', 0.1, parent='camR', z=8)
    el('R_ojo', '<div class="chip oro dos3">⚠ Actualizar no es<br>borrar tu historial</div>', 'left:600px;top:728px;width:410px;height:112px;', S['L15b'] - 0.1, r1, 'pop', 0.3, 'none', 0.1, parent='camR', z=8)
    SFX.extend([(r0 + 0.05, 'pop', 0.8), (t_open, 'candado', 1.0), (t_open + 0.05, 'ding', 0.35), (t_open + 0.3, 'pop', 0.7), (S['L15b'] - 0.1, 'pop', 0.8)])

    refs = [(S['L07'] - 0.2, S['L08'] - 0.1, 'Normas vigentes al martes 29 de diciembre de 2026'),
            (S['L08'] - 0.1, S['L09'] - 0.15, 'Art. 13.1, Ley 28587 (incorporado por la Ley 32327)'),
            (S['L09'] - 0.15, ch('L10', 1) - 0.25, 'Res. SBS 01741-2026 (art. 41-B): constancia sin costo'),
            (ch('L10', 1) - 0.25, S['L11'] - 0.1, 'Art. 13.1, Ley 28587: el banco informa tu pago a la SBS'),
            (S['L11'] - 0.1, S['L12'] - 0.15, 'Art. 13.2, Ley 28587: 7 días hábiles desde tu solicitud'),
            (S['L12'] - 0.15, S['L13'] - 0.15, 'Información general; cada caso requiere evaluación'),
            (S['L13'] - 0.15, S['L14'] - 0.25, 'Respuesta al reclamo: 15 días hábiles (art. 88.1, Ley 29571)'),
            (S['L15'] - 0.25, S['L16'] - 0.25, 'Art. 42.3, Ley 29571 (modificado por la Ley 32327)'),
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
    el('H_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 250, 1012, hG), h0, h1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camH', z=5)
    el('H_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, 1012, hG), h0, h1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camH', z=6)
    el('H_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 830, 1012, hG), h0, h1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camH', z=5)
    el('H_chip1', '<div class="chip azul">Tu reclamo y tu denuncia</div>', 'left:190px;top:290px;width:700px;height:74px;', ch('L16', 1) - 0.1, h1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.append((ch('L16', 1) - 0.1, 'pop', 0.9))

    # ---------- ESCENA I: WhatsApp, guardar, enviar y seguir
    i0 = h1
    hH = 420; piesH = 1040
    cam('camI', i0, fin, [i0, fin, 1.0, 1.03, 0, 0, 0, 0], z=4, orig='540px 1000px')
    el('I_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 330, piesH, hH), i0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camI', z=5)
    el('I_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, piesH, hH), i0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camI', z=6)
    el('I_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 750, piesH, hH), i0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camI', z=5)
    el('I_wa', whatsapp(), 'left:110px;top:290px;width:860px;height:322px;', i0, S['L18'] - 0.2, 'pop', 0.4, 'none', 0.1, z=8)
    t_fl = ch('L17', 2, 1) - 0.45
    el('I_peru', f'<div class="waperu2">Atendemos en todo el Perú <span style="visibility:hidden;display:inline-flex">{bandera(44)}</span></div>', 'left:110px;top:540px;width:860px;height:56px;', ch('L17', 2) - 0.05, t_fl, 'fade', 0.3, 'none', 0.1, z=9)
    el('I_peru2', f'<div class="waperu2">Atendemos en todo el Perú {bandera(44)}</div>', 'left:110px;top:540px;width:860px;height:56px;', t_fl, S['L18'] - 0.2, 'none', 0.1, 'none', 0.1, z=9)
    SFX.extend([(ch('L17', 1, 1) + 0.25, 'ding', 0.4), (t_fl, 'pop', 0.7)])
    el('I_cta', cta(), 'left:110px;top:292px;width:860px;height:262px;', S['L18'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', z=8)
    SFX.append((S['L18'] - 0.2, 'pop', 0.9))
    t_sig = ch('L18', 1) + 0.6
    t_tap = min(E['L18'] + 0.3, fin - 2.0)
    el('I_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:586px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', z=9)
    el('I_tap', '<div class="tap"></div>', 'left:500px;top:574px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, z=10)
    el('I_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:586px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, z=9)
    t_btn = min(E['L18'] + 0.25, fin - 2.05)
    el('I_btn', f'<div class="wabtn">{WAICO}<b>942&nbsp;437&nbsp;464</b></div>', 'left:220px;top:1318px;width:640px;height:104px;', t_btn, fin, 'pop', 0.35, 'none', 0.1, loop='pulse', parent='root', z=46)
    SFX.extend([(t_sig, 'pop', 0.8), (t_tap, 'pop', 0.9), (t_btn, 'ding', 0.18)])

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

FLECHA = '<svg viewBox="0 0 220 70" width="100%" height="100%" preserveAspectRatio="none"><path d="M12 35h170" stroke="#FFD24A" stroke-width="12" stroke-linecap="round"/><path d="M168 12l40 23-40 23z" fill="#FFD24A"/></svg>'
WAICO = '<svg viewBox="0 0 64 64" width="72" height="72"><circle cx="32" cy="32" r="30" fill="#fff"/><path fill="#25D366" d="M32 12a20 20 0 0 0-17.3 30l-2.7 9.8 10-2.6A20 20 0 1 0 32 12zm0 36.4a16.3 16.3 0 0 1-8.3-2.3l-.6-.4-6 1.6 1.6-5.8-.4-.6A16.4 16.4 0 1 1 32 48.4zm9-12.2c-.5-.2-2.9-1.4-3.3-1.6s-.8-.2-1.1.2-1.3 1.6-1.5 2-.6.3-1.1.1a13.4 13.4 0 0 1-6.6-5.8c-.5-.9.5-.8 1.4-2.6a.9.9 0 0 0 0-.8c0-.2-1.1-2.6-1.5-3.6s-.8-.8-1.1-.8h-1a1.8 1.8 0 0 0-1.3.6 5.5 5.5 0 0 0-1.7 4.1 9.6 9.6 0 0 0 2 5.1 21.9 21.9 0 0 0 8.4 7.4c3.1 1.3 4.3 1.4 5.9 1.2a5 5 0 0 0 3.3-2.3 4.1 4.1 0 0 0 .3-2.3c-.1-.2-.4-.3-.9-.5z"/></svg>'

def reporte(mini=False):
    if mini:
        return """<div class="rep mini"><div class="reph"><i></i>CENTRAL DE RIESGO</div>
<div class="repe"><span>Estado</span><em>DEUDA VENCIDA</em></div></div>"""
    return """<div class="rep"><div class="reph"><i></i>CENTRAL DE RIESGO</div>
<div class="repr"><span>Titular</span><b>Gladys</b></div>
<div class="repr"><span>Tarjeta de crédito</span><b>S/&nbsp;4&nbsp;800</b></div>
<div class="repe"><span>Estado</span><em>DEUDA VENCIDA</em></div></div>"""

def voucher():
    return """<div class="vou"><div class="vouh">PAGO TOTAL</div><div class="voum">S/&nbsp;4&nbsp;800</div>
<div class="voud">Tarjeta de crédito · deuda atrasada</div></div>"""

def solicitud(estado='eval'):
    chip = '<div class="solc ev">EN EVALUACIÓN…</div>' if estado == 'eval' else '<div class="solc no">DENEGADO</div>'
    return f"""<div class="sol"><div class="solh">SOLICITUD DE PRÉSTAMO</div><div class="solm">S/&nbsp;20&nbsp;000</div>{chip}</div>"""

def nodo(ic, tx):
    return f"""<div class="nodo"><div class="nic">{ic}</div><div class="ntx">{tx}</div></div>"""

def calendario(fecha, anio, nota_):
    return f"""<div class="cal"><div class="calh"><i></i><i></i></div><div class="calm">{fecha}</div><div class="cala">{anio}</div><div class="caln">{nota_}</div></div>"""


LOCK_C = '<svg viewBox="0 0 120 140" width="100%" height="100%"><path d="M30 62V40a30 30 0 0 1 60 0v22" fill="none" stroke="#FFD24A" stroke-width="14" stroke-linecap="round"/><rect x="12" y="60" width="96" height="74" rx="16" fill="#FFD24A"/><circle cx="60" cy="92" r="10" fill="#0F1D3A"/><rect x="55" y="96" width="10" height="20" rx="4" fill="#0F1D3A"/></svg>'
LOCK_O = '<svg viewBox="0 0 120 140" width="100%" height="100%"><path d="M30 62V40a30 30 0 0 1 58-10" fill="none" stroke="#22C55E" stroke-width="14" stroke-linecap="round"/><rect x="12" y="60" width="96" height="74" rx="16" fill="#22C55E"/><circle cx="60" cy="92" r="10" fill="#0F1D3A"/><rect x="55" y="96" width="10" height="20" rx="4" fill="#0F1D3A"/></svg>'

def candado_card(abierto, vertical=False):
    lk = LOCK_O if abierto else LOCK_C
    if vertical:
        tx = '2 DÍAS<br>HÁBILES' if abierto else 'EN CUÁNTOS<br>DÍAS DEBEN<br>ACTUALIZARTE'
        return f'<div class="pill lockv{" open" if abierto else ""}"><div class="pic">{lk}</div><div class="ptit">{tx}</div></div>'
    return f"""<div class="lockh"><div class="lkic">{lk}</div><div class="lktx"><span>EN CUÁNTOS DÍAS DEBEN ACTUALIZARTE</span><b>TE LO DIGO AL FINAL</b></div></div>"""

def icono(k):
    I = {
     'pregunta': '<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="54" fill="#FFD24A"/><text x="60" y="84" font-size="72" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#0F1D3A">?</text></svg>',
     'constancia': '<svg viewBox="0 0 120 120"><rect x="22" y="10" width="76" height="98" rx="8" fill="#FFFFFF" stroke="#C7CDD6" stroke-width="3"/><rect x="32" y="22" width="56" height="8" rx="3" fill="#1F3358"/><rect x="32" y="38" width="56" height="5" rx="2" fill="#9AA6B8"/><rect x="32" y="50" width="46" height="5" rx="2" fill="#9AA6B8"/><rect x="32" y="62" width="50" height="5" rx="2" fill="#9AA6B8"/><circle cx="80" cy="88" r="20" fill="#22C55E"/><path d="M71 88l6 6 12-13" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
     'reloj': '<svg viewBox="0 0 120 120"><circle cx="60" cy="64" r="48" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="6"/><rect x="50" y="6" width="20" height="12" rx="4" fill="#0F1D3A"/><text x="60" y="86" font-size="58" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#C8453B">7</text><path d="M60 22v8M102 64h-8M18 64h8" stroke="#0F1D3A" stroke-width="5" stroke-linecap="round"/></svg>',
     'aviso': '<svg viewBox="0 0 120 120"><rect x="6" y="52" width="40" height="44" rx="4" fill="#17707A"/><path d="M2 54L26 34l24 20z" fill="#0F5E54"/><rect x="74" y="52" width="40" height="44" rx="4" fill="#1F3358"/><path d="M70 54l24-20 24 20z" fill="#0F1D3A"/><path d="M34 26h44" stroke="#C8453B" stroke-width="7" stroke-linecap="round"/><path d="M68 14l14 12-14 12" stroke="#C8453B" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/><text x="94" y="84" font-size="18" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#FFD24A">SBS</text><rect x="12" y="66" width="8" height="14" fill="#E4F0FA"/><rect x="24" y="66" width="8" height="14" fill="#E4F0FA"/><rect x="36" y="66" width="6" height="14" fill="#E4F0FA"/></svg>',
     'sbs': '<svg viewBox="0 0 120 120"><rect x="40" y="40" width="40" height="44" rx="4" fill="#1F3358"/><path d="M36 42l24-20 24 20z" fill="#0F1D3A"/><text x="60" y="70" font-size="15" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#FFD24A">SBS</text><path d="M40 92L18 106M80 92l22 14" stroke="#C8453B" stroke-width="6" stroke-linecap="round"/><circle cx="14" cy="108" r="9" fill="#17707A"/><circle cx="106" cy="108" r="9" fill="#E07B39"/><path d="M60 92v18" stroke="#C8453B" stroke-width="6" stroke-linecap="round"/><circle cx="60" cy="112" r="7" fill="#22C55E"/></svg>',

     'banco': '<svg viewBox="0 0 120 120"><path d="M10 44L60 14l50 30z" fill="#17707A"/><rect x="14" y="44" width="92" height="10" fill="#0F5E54"/><rect x="22" y="58" width="12" height="38" fill="#9AA6B8"/><rect x="44" y="58" width="12" height="38" fill="#9AA6B8"/><rect x="64" y="58" width="12" height="38" fill="#9AA6B8"/><rect x="86" y="58" width="12" height="38" fill="#9AA6B8"/><rect x="12" y="96" width="96" height="12" rx="3" fill="#0F5E54"/><text x="60" y="40" font-size="14" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#FFFFFF">S/</text></svg>',
     'sbs2': '<svg viewBox="0 0 120 120"><path d="M10 44L60 12l50 32z" fill="#1F3358"/><rect x="14" y="44" width="92" height="10" fill="#0F1D3A"/><rect x="22" y="58" width="12" height="38" fill="#C9D5E1"/><rect x="44" y="58" width="12" height="38" fill="#C9D5E1"/><rect x="64" y="58" width="12" height="38" fill="#C9D5E1"/><rect x="86" y="58" width="12" height="38" fill="#C9D5E1"/><rect x="12" y="96" width="96" height="12" rx="3" fill="#0F1D3A"/><text x="60" y="40" font-size="15" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#FFD24A">SBS</text></svg>',
     'libro': '<svg viewBox="0 0 120 120"><rect x="18" y="20" width="84" height="84" rx="10" fill="#1F8A7A"/><rect x="28" y="30" width="64" height="64" rx="6" fill="#F6F1E7"/><rect x="38" y="42" width="44" height="6" rx="3" fill="#1F8A7A"/><rect x="38" y="56" width="44" height="5" rx="2" fill="#9AA6B8"/><rect x="38" y="68" width="36" height="5" rx="2" fill="#9AA6B8"/><path d="M76 76l18-18 8 8-18 18-11 3z" fill="#FFD24A" stroke="#0F1D3A" stroke-width="3"/></svg>',
     'comprobante': '<svg viewBox="0 0 120 120"><path d="M28 10h64v100l-8-6-8 6-8-6-8 6-8-6-8 6-8-6-8 6z" fill="#FFFFFF" stroke="#C7CDD6" stroke-width="3"/><text x="60" y="52" font-size="26" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#1F8A7A">S/</text><rect x="38" y="64" width="44" height="5" rx="2" fill="#9AA6B8"/><rect x="38" y="76" width="34" height="5" rx="2" fill="#9AA6B8"/></svg>',
     'carta': '<svg viewBox="0 0 120 120"><rect x="20" y="12" width="80" height="96" rx="8" fill="#FBF8F1" stroke="#C7CDD6" stroke-width="3"/><rect x="30" y="24" width="60" height="7" rx="3" fill="#1F3358"/><rect x="30" y="40" width="56" height="5" rx="2" fill="#9AA6B8"/><rect x="30" y="52" width="48" height="5" rx="2" fill="#9AA6B8"/><rect x="60" y="70" width="34" height="26" rx="4" fill="none" stroke="#C8453B" stroke-width="4" transform="rotate(-6 77 83)"/><text x="77" y="88" font-size="11" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#C8453B" transform="rotate(-6 77 83)">CARGO</text></svg>',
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
    return f"""<div class="wa cta"><div class="ctah">GUARDA ESTE VIDEO</div>
<div class="ctarow"><div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M12 6h24a2 2 0 0 1 2 2v34l-14-9-14 9V8a2 2 0 0 1 2-2z" fill="#FFD24A"/></svg><span>Guárdalo</span></div>
<div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M4 22L44 6 34 44 24 30z" fill="#25D366"/><path d="M24 30l20-24-26 20z" fill="#1A9E4B"/></svg><span>Envíalo a quien pagó una deuda</span></div></div>
<div class="ctanum">WhatsApp 942&nbsp;437&nbsp;464 · Atendemos en todo el Perú {bandera(40)}</div></div>"""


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

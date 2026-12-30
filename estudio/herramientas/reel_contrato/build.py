"""Reel 1 del miércoles 30-dic-2026 — «Error que cuesta caro» (laboral): el contrato que «vence» el 31 de diciembre
y el plazo de 30 días hábiles para demandar por el despido. Motor: el de reel_ebriedad (HTML + seek(t) + Playwright).
Uso: python3 build.py audio | html | preview t1,t2,... | frames [hilos]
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
GAP = {'L01': .18, 'L02': .16, 'L03': .14, 'L04': .12, 'L05': .14, 'L06': .24, 'L07': .16, 'L08': .14, 'L09': .12,
       'L10': .12, 'L11': .14, 'L12': .14, 'L13': .12, 'L14': .12, 'L15': .12, 'L16': .14}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video: por esperar a que pasen las fiestas,', 'Guarda este video por esperar a que pasen las fiestas'), ('Diego ya no pudo reclamar S/&nbsp;9&nbsp;000.', 'Diego ya no pudo reclamar nueve mil soles')],
 'L02': [('Al final, cómo evitarlo.', 'Al final cómo evitarlo')],
 'L03': [('Miércoles 31 de diciembre de 2025.', 'Miércoles treinta y uno de diciembre de dos mil veinticinco'), ('Diego llevaba 4 años en un almacén.', 'Diego llevaba cuatro años en un almacén')],
 'L04': [('Contratos de 6 meses por incremento de actividad,', 'Contratos de seis meses por incremento de actividad'), ('uno tras otro.', 'uno tras otro')],
 'L05': [('Su jefe le dijo: «Tu contrato vence hoy. Ya no vuelvas».', 'Su jefe le dijo Tu contrato vence hoy Ya no vuelvas')],
 'L06': [('Pensó: «Después de las fiestas veo».', 'Pensó después de las fiestas veo'), ('En abril buscó ayuda… ya era tarde.', 'En abril buscó ayuda ya era tarde')],
 'L07': [('Su contrato era indefinido:', 'Su contrato era indefinido'), ('podía pedir su reposición o S/&nbsp;9&nbsp;000.', 'podía pedir su reposición o nueve mil soles'), ('Pero el plazo ya había vencido.', 'Pero el plazo ya había vencido')],
 'L08': [('¿Tu contrato vence este jueves', 'Tu contrato vence este jueves'), ('31 de diciembre de 2026?', 'treinta y uno de diciembre de dos mil veintiséis'), ('Esto dice la ley.', 'Esto dice la ley')],
 'L09': [('Si te renuevan más allá del máximo legal,', 'Si te renuevan más allá del máximo legal'), ('o la causa es falsa, tu contrato es indefinido.', 'o la causa es falsa tu contrato es indefinido')],
 'L10': [('El máximo: 3 años por incremento de actividad,', 'El máximo tres años por incremento de actividad'), ('y 5 sumando todos tus contratos.', 'y cinco sumando todos tus contratos')],
 'L11': [('«No te renovamos» puede ser un despido:', 'No te renovamos puede ser un despido'), ('puedes pedir tu reposición o una indemnización', 'puedes pedir tu reposición o una indemnización'), ('de un sueldo y medio por año, en el régimen general.', 'de un sueldo y medio por año en el régimen general')],
 'L12': [('Tienes 30 días hábiles,', 'Tienes treinta días hábiles'), ('desde el día siguiente al despido, para demandar.', 'desde el día siguiente al despido para demandar')],
 'L13': [('Guarda tus contratos, tus boletas y el mensaje del despido.', 'Guarda tus contratos tus boletas y el mensaje del despido')],
 'L14': [('Diego aprendió tarde.', 'Diego aprendió tarde'), ('Si tu contrato vence mañana, todavía estás a tiempo.', 'Si tu contrato vence mañana todavía estás a tiempo')],
 'L15': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('revisamos tus contratos y defendemos tu trabajo.', 'revisamos tus contratos y defendemos tu trabajo')],
 'L16': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942&nbsp;437&nbsp;464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L17': [('Guarda este video,', 'Guarda este video'), ('envíaselo a quien trabaja con contrato y síguenos.', 'envíaselo a quien trabaja con contrato y síguenos')],
}
ORO = {'guarda', 'video', 'video:', 'fiestas', 'diego', 's/&nbsp;9&nbsp;000', 'final', 'evitarlo', 'miércoles', '31', 'diciembre', '2025', '4', 'años', 'almacén',
       '6', 'meses', 'incremento', 'actividad', 'vence', 'hoy', 'vuelvas', 'abril', 'tarde', 'indefinido', 'reposición', 'plazo', 'vencido', 'jueves', '2026',
       'ley', 'máximo', 'legal', 'falsa', '3', '5', 'despido', 'indemnización', 'sueldo', 'medio', 'régimen', 'general', '30', 'días', 'hábiles', 'siguiente',
       'contratos', 'boletas', 'mensaje', 'aprendió', 'mañana', 'tiempo', 'aspillaga', '&', 'asociados', 'trabajo', 'whatsapp', '942&nbsp;437&nbsp;464', 'perú', 'síguenos'}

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
# inicio fijo (s, en la línea) de un fragmento cuando el silabeo engaña: las cifras dichas dígito por dígito
# alargan la voz, y «Atendemos…» no debe entrar antes de que termine el último «cuatro» (tribunal, 29-dic)
FIJO = {'L16': {1: 1.38, 2: 4.95}}
for ln in L:
    i = ln['id']; chs = CH[i]
    sgs = segmentos(f'{BASE}/voz/{i}.wav'); f = mapa(sgs)
    tot = sum(silabas(sp) for _, sp in chs); acc = 0; CHT[i] = []
    cortes = [f(0)]
    for _, sp in chs:
        acc += silabas(sp); cortes.append(f(acc / tot))
    # cada fragmento entra cuando la voz lo empieza: se ajusta a la pausa más cercana (±0,6 s), 0,03 s antes
    ons = [s[0] for s in sgs[1:]]; usados = set()
    for k in range(1, len(cortes) - 1):
        cand = [o for o in ons if abs(o - cortes[k]) <= 0.6 and o not in usados and cortes[k - 1] + 0.3 < o - 0.03 < cortes[k + 1] - 0.3]
        if cand:
            o = min(cand, key=lambda o: abs(o - cortes[k])); usados.add(o); cortes[k] = o - 0.03
    for k, tl in FIJO.get(i, {}).items():
        cortes[k] = tl
    for k, (disp, sp) in enumerate(chs):
        a, b = S[i] + cortes[k], S[i] + cortes[k + 1]
        ws = disp.split(); wl = [0 if w == '|' else max(1, len(re.sub(r'\W', '', w))) for w in ws]; wt = sum(wl); c = 0; words = []
        for w, l in zip(ws, wl):
            words.append((w, round(a + (b - a) * c / wt, 3))); c += l
        CHT[i].append((round(a, 3), round(b, 3)))
        SUB.append({'t0': round(a, 3), 'tb': round(b, 3), 'words': words, 'oro': [w.lower().strip('«»¿?,.:') in ORO or w.lower() in ORO for w in ws],
                    'lg': len(disp.replace('&nbsp;', ' ').replace(' | ', ' ')) > 44})
for k in range(len(SUB)):
    nxt = SUB[k + 1]['t0'] if k + 1 < len(SUB) else TOTAL
    SUB[k]['t1'] = round(min(nxt, max(SUB[k]['words'][-1][1] + 1.2, SUB[k]['tb'] + 0.25)), 3) if k + 1 < len(SUB) else round(E['L17'] + 0.3, 3)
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
    print('audio ok; voz termina en', E['L17'])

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
    W_ = 0.32   # el whoosh empieza antes del corte seco (termina antes de la voz)
    PIE = 1012  # pies de los personajes: con el empuje de cámara no tocan el borde de la escena
    # ---------- elementos fijos
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Historia ilustrativa · Laboral</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'down', 0.4, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)

    # ---------- ESCENA A: gancho (ya no pudo reclamar S/ 9 000) + promesa del final (candado)
    a0, a1 = COVER, S['L03'] - 0.18
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='300px 620px')
    el('A_bg', img('bg_almacen.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_di', img('diego_triste.png'), char('diego_triste.png', 270, PIE, 860), a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=6)
    el('A_monto', '<div class="montobox"><div class="monto">S/&nbsp;9&nbsp;000</div><div class="cinta">YA NO PUDO RECLAMAR</div></div>',
       'left:140px;top:10px;width:800px;height:196px;', T0, S['L02'] - 0.1, 'punch', 0.35, 'fade', 0.2, z=9)
    el('A_cal', '<div class="chip rojo dos">ESPERÓ A QUE<br>PASEN LAS FIESTAS</div>', 'left:600px;top:300px;width:440px;height:150px;', (CHT['L01'][0][0] + 0.36 * (CHT['L01'][0][1] - CHT['L01'][0][0])) - 0.05, a1, 'pop', 0.3, 'none', 0.1, rot=-2, z=8)
    t_v = E['L01'] - 1.0
    el('A_err', '<div class="sellito vivo">ERROR QUE CUESTA CARO</div>', 'left:440px;top:560px;width:600px;height:96px;', t_v, a1, 'stamp', 0.3, 'none', 0.1, rot=-4, z=8)
    SFX.extend([(T0, 'pop', 0.8), ((CHT['L01'][0][0] + 0.36 * (CHT['L01'][0][1] - CHT['L01'][0][0])) - 0.05, 'pop', 0.6), (t_v, 'sello', 0.5)])
    el('A_lock', candado_card(False), 'left:140px;top:10px;width:800px;height:196px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: el almacén (fecha completa) y 4 años en el mismo puesto
    b0, b1 = S['L03'] - 0.18, S['L04'] - 0.15
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.06, 0, 0, 0, 0], orig='320px 640px')
    el('B_bg', img('bg_almacen.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_di', img('diego_feliz.png'), char('diego_feliz.png', 300, PIE, 840), b0, b1, 'left', 0.45, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_cal', calendario('miércoles 31 de diciembre', '2025', 'último día del contrato'), 'left:630px;top:236px;width:410px;height:236px;', b0 + 0.3, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.append((b0 + 0.3, 'flip', 0.35))
    t_4 = ch('L03', 1) - 0.1
    el('B_4', '<div class="cuadras"><b id="cntB">0</b><span style="font-size:27px;letter-spacing:1px;white-space:nowrap">AÑOS EN EL MISMO PUESTO</span></div>', 'left:540px;top:600px;width:500px;height:190px;', t_4, b1, 'pop', 0.3, 'none', 0.1, z=8)
    CNTS.append(['cntB', t_4 + 0.1, t_4 + 0.9, 4, ''])
    SFX.append((t_4, 'pop', 0.9))

    # ---------- ESCENA C: 8 contratos de 6 meses, uno tras otro (huecos que se llenan)
    c0, c1 = S['L04'] - 0.15, S['L05'] - 0.16
    SFX.append((c0 - W_, 'whoosh', 0.9))
    el('C_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camC', c0, c1, [c0, c1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 520px')
    el('C_tit', '<div class="chip azul">POR «INCREMENTO DE ACTIVIDAD»</div>', 'left:110px;top:28px;width:860px;height:96px;', c0, c1, 'down', 0.25, 'none', 0.1, parent='camC', z=6)
    pos = [(46 + 252 * (k % 4), 160 + 310 * (k // 4)) for k in range(8)]
    tA, tB = c0 + 0.2, c0 + 1.6
    for k, (x, y) in enumerate(pos):
        tt = tA + (tB - tA) * k / 7
        el(f'C_h{k}', f'<div class="hueco v"><div class="hq" style="width:96px;height:96px;font-size:56px">{k + 1}</div></div>', f'left:{x}px;top:{y}px;width:230px;height:280px;', c0, tt + 0.15, 'fade', 0.15, 'fade', 0.2, parent='camC', z=4)
        el(f'C_c{k}', f'<div class="contr"><div class="ct1">CONTRATO</div><div class="ct2">{k + 1}</div><div class="ct3">6 MESES</div><div class="ctf"></div></div>',
           f'left:{x}px;top:{y}px;width:230px;height:280px;', tt, c1, 'pop', 0.25, 'none', 0.1, parent='camC', z=5)
        SFX.append((tt, 'tick', 0.9))
    t_tot = tB + 0.3
    el('C_toth', '<div class="hueco" style="justify-content:center"><div class="hbs" style="flex:none;width:70%;align-items:center"><i style="width:100%"></i></div></div>', 'left:110px;top:800px;width:860px;height:150px;', c0, t_tot + 0.2, 'fade', 0.15, 'fade', 0.2, parent='camC', z=4)
    el('C_tot', '<div class="calc"><b>8 × 6 MESES = 4 AÑOS</b></div>', 'left:110px;top:800px;width:860px;height:150px;', t_tot, c1, 'up', 0.3, 'none', 0.1, parent='camC', z=6)
    SFX.append((t_tot, 'pop', 0.9))

    # ---------- ESCENA D: «Tu contrato vence hoy. Ya no vuelvas»
    d0, d1 = S['L05'] - 0.16, S['L06'] - 0.2
    SFX.append((d0 - W_, 'whoosh', 0.9))
    cam('camD', d0, d1, [d0, d1, 1.0, 1.05, 0, 0, 0, 0], orig='700px 620px')
    el('D_bg', img('bg_almacen_sin.png'), 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=1)
    el('D_di', img('diego_preocupada.png'), char('diego_preocupada.png', 280, PIE, 820), d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=5)
    el('D_je', img('jefe.png'), char('jefe.png', 790, PIE, 860), d0, d1, 'right', 0.35, 'none', 0.1, parent='camD', z=5)
    t_gl = S['L05'] + 1.0
    el('D_glo', '<div class="globo">«Tu contrato vence hoy.<br>Ya no vuelvas».<i style="left:282px"></i></div>', 'left:470px;top:24px;width:580px;height:180px;', t_gl, d1, 'pop', 0.3, 'none', 0.1, z=8)
    t_ex = S['L05'] + 2.6
    el('D_ex', '<div class="ocirc" style="background:#E5484D;color:#fff;border-color:#fff">!</div>', 'left:390px;top:150px;width:96px;height:96px;', t_ex, d1, 'pop', 0.25, 'none', 0.1, z=8)
    SFX.extend([(d0 + 0.1, 'pop', 0.5), (t_gl, 'pop', 1.0), (t_ex, 'pop', 0.7)])

    # ---------- ESCENA E: «Después de las fiestas veo»… y en abril ya era tarde
    e0, e1 = S['L06'] - 0.2, S['L07'] - 0.18
    SFX.append((e0 - W_, 'whoosh', 0.9))
    cam('camE', e0, e1, [e0, e1, 1.0, 1.05, 0, 0, 0, 0], orig='320px 640px')
    el('E_bg', img('bg_casa_noche.png'), 'left:0;top:0;width:1080px;height:1060px;', e0, e1, 'none', 0.1, 'none', 0.1, parent='camE', z=1)
    el('E_di', img('diego_neutro.png'), char('diego_neutro.png', 290, PIE, 820), e0, e1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camE', z=5)
    flags = ''.join(f'<path d="M{x} 0 L{x + 52} 0 L{x + 26} 46 Z" fill="{c}"/>' for x, c in zip(range(0, 400, 57), ['#F2C14E', '#E5484D', '#2A9D8F', '#F2C14E', '#E5484D', '#2A9D8F', '#F2C14E', '#E5484D']))
    el('E_ban', f'<div style="position:relative;width:100%;height:100%"><svg width="400" height="50" style="position:absolute;left:0;top:0">{flags}</svg>'
       '<div style="position:absolute;left:0;top:58px;width:100%;text-align:center;font-family:InterBlack;font-size:58px;color:#C8453B;-webkit-text-stroke:2px #FFF7EC">¡FELIZ 2026!</div></div>',
       'left:600px;top:40px;width:400px;height:140px;', e0, e1, 'none', 0.1, 'none', 0.1, parent='camE', z=3)
    el('E_nube', '<div class="globo" style="border-radius:60px;font-size:38px">«Después de<br>las fiestas veo»</div>', 'left:40px;top:20px;width:520px;height:170px;', e0 + 0.15, e1, 'pop', 0.3, 'none', 0.1, z=8)
    meses = [('ENERO', '2026'), ('FEBRERO', '2026'), ('MARZO', '2026'), ('ABRIL', '2026')]
    t_m0 = ch('L06', 1) - 0.25
    for k, (m, an) in enumerate(meses):
        tt = t_m0 + 0.22 * k
        el(f'E_m{k}', f'<div class="mes"><div class="mh"></div><div class="mm">{m}</div><div class="ma">{an}</div></div>',
           f'left:{600}px;top:{560 + 14 * k}px;width:380px;height:190px;', tt, e1, 'pop', 0.22, 'none', 0.1, z=8 + k)
        SFX.append((tt, 'flip', 0.5))
    t_tar = E['L06'] - 0.95
    el('E_tar', '<div class="sellito rojo" style="font-size:50px">YA ERA TARDE</div>', 'left:590px;top:820px;width:440px;height:116px;', t_tar, e1, 'stamp', 0.3, 'none', 0.1, rot=-4, z=12)
    SFX.extend([(e0 + 0.15, 'pop', 0.7), (t_tar, 'sello', 0.5)])

    # ---------- ESCENA F: era indefinido (4 años > 3) → reposición o S/ 9 000… pero el plazo venció
    f0, f1 = S['L07'] - 0.18, S['L08'] - 0.2
    SFX.append((f0 - W_, 'whoosh', 0.9))
    el('F_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', f0, f1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camF', f0, f1, [f0, f1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    el('F_a', '<div class="calc"><small>Sus contratos sumaban</small><b>4 AÑOS</b></div>', 'left:50px;top:40px;width:470px;height:230px;', f0, f1, 'left', 0.25, 'none', 0.1, parent='camF', z=5)
    el('F_b', '<div class="calc"><small>El máximo legal era</small><b>3 AÑOS</b></div>', 'left:560px;top:40px;width:470px;height:230px;', f0 + 0.35, f1, 'right', 0.3, 'none', 0.1, parent='camF', z=5)
    t_ind = ch('L07', 0) + 0.9
    el('F_ind', '<div class="chip verde grande2">CONTRATO INDEFINIDO</div>', 'left:110px;top:300px;width:860px;height:110px;', t_ind, f1, 'stamp', 0.3, 'none', 0.1, parent='camF', z=6)
    t_r, t_s = ch('L07', 1) - 0.05, (CHT['L07'][1][0] + 0.58 * (CHT['L07'][1][1] - CHT['L07'][1][0])) - 0.05
    for k, (st, tt) in enumerate([('left:50px;top:450px;width:470px;height:400px;', t_r), ('left:560px;top:450px;width:470px;height:400px;', t_s)]):
        el(f'F_h{k}', f'<div class="hueco v"><div class="hq">{k + 1}</div><div class="hbs"><i></i><i></i></div></div>', st, f0, tt + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camF', z=4)
    el('F_rep', f'<div class="opc"><div class="oic">{icono("puerta")}</div><b>REPOSICIÓN</b><small>volver a su puesto</small></div>', 'left:50px;top:450px;width:470px;height:400px;', t_r, f1, 'pop', 0.3, 'none', 0.1, parent='camF', z=5)
    el('F_o', '<div class="ocirc">O</div>', 'left:490px;top:600px;width:100px;height:100px;', t_s - 0.05, f1, 'pop', 0.25, 'none', 0.1, parent='camF', z=7)
    el('F_ind2', f'<div class="opc"><div class="oic">{icono("bolsa")}</div><b>S/&nbsp;9&nbsp;000</b><small>4 años × 1,5 sueldos<br>× S/&nbsp;1&nbsp;500</small></div>', 'left:560px;top:450px;width:470px;height:400px;', t_s, f1, 'pop', 0.3, 'none', 0.1, parent='camF', z=5)
    t_pv = ch('L07', 2) + 0.35
    el('F_pv', '<div class="sellito rojo" style="font-size:64px">PLAZO VENCIDO</div>', 'left:150px;top:600px;width:780px;height:150px;', t_pv, f1, 'stamp', 0.3, 'none', 0.1, rot=-4, parent='camF', z=8)
    SFX.extend([(f0 + 0.05, 'pop', 0.7), (f0 + 0.35, 'pop', 0.7), (t_ind, 'sello', 0.45), (t_r, 'pop', 0.9), (t_s - 0.05, 'pop', 0.6), (t_s, 'pop', 0.9), (t_pv, 'sello', 0.55)])

    # ---------- ESCENA G: el Estudio: ¿tu contrato vence este jueves 31? Esto dice la ley
    g0, g1 = S['L08'] - 0.2, S['L09'] - 0.15
    SFX.append((g0 - W_, 'whoosh', 0.9))
    P = [('G0', g0 + 0.05, ch('L08', 2) - 0.1, 'contrato', '¿TU CONTRATO<br>VENCE ESTE<br>JUEVES 31?', 'jueves 31 de<br>diciembre de 2026', ch('L08', 1) - 0.1, '', True),
         ('G1', ch('L08', 2) - 0.1, g1, 'balanza', 'ESTO DICE<br>LA LEY', 'TUO del<br>D. Leg. 728', ch('L08', 2) + 0.6, '', False)]
    keys = [[a, b, 1.0, 1.05, 0, 0, 0, 0] for (pid, a, b, *_r) in P]
    cam('camG', g0, g1, None, orig='1000px 520px', keys=keys)
    estudio_set('G', g0, g1, 'camG')
    for pid, a, b, ic, tit, sub, tsub, marca, largo in P:
        el(pid, pildora(icono(ic), tit, largo), 'left:610px;top:118px;width:390px;height:590px;', a, b, 'up', 0.3, 'fade', 0.15, parent='camG', z=6)
        SFX.append((a, 'pop', 0.9))
        tsub = max(a + 0.45, min(tsub, b - 2.05))
        el(pid + 's', detalle(sub, marca), 'left:610px;top:486px;width:390px;height:222px;', tsub, b, 'up', 0.28, 'fade', 0.15, parent='camG', z=7)
        SFX.append((tsub, 'pop', 0.7))

    # ---------- ESCENA H: más allá del máximo o causa falsa → indefinido (art. 77)
    h0, h1 = S['L09'] - 0.15, S['L10'] - 0.15
    SFX.append((h0 - W_, 'whoosh', 0.9))
    el('H_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', h0, h1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camH', h0, h1, [h0, h1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    t_h1, t_h2, t_h3 = ch('L09', 0) + 0.55, ch('L09', 1) - 0.05, E['L09'] - 1.55
    for k, (st, tt) in enumerate([('left:40px;top:60px;width:450px;height:470px;', t_h1), ('left:590px;top:60px;width:450px;height:470px;', t_h2)]):
        el(f'H_h{k}', f'<div class="hueco v"><div class="hq">{k + 1}</div><div class="hbs"><i></i><i></i></div></div>', st, h0, tt + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camH', z=4)
    el('H_a', nodo(icono('calendario'), 'MÁS ALLÁ<br>DEL MÁXIMO'), 'left:40px;top:60px;width:450px;height:470px;', t_h1, h1, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    el('H_o', '<div class="ocirc">O</div>', 'left:490px;top:245px;width:100px;height:100px;', t_h2 - 0.05, h1, 'pop', 0.25, 'none', 0.1, parent='camH', z=7)
    el('H_b', nodo(icono('contratox'), 'CAUSA<br>FALSA'), 'left:590px;top:60px;width:450px;height:470px;', t_h2, h1, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    el('H_fl', f'<div class="flecha" style="transform:rotate(90deg)">{FLECHA}</div>', 'left:470px;top:560px;width:140px;height:70px;', t_h3 - 0.25, h1, 'fade', 0.25, 'none', 0.1, parent='camH', z=6)
    el('H_r', '<div class="chip verde grande2">CONTRATO INDEFINIDO</div>', 'left:110px;top:680px;width:860px;height:120px;', t_h3, h1, 'stamp', 0.3, 'none', 0.1, parent='camH', z=6)
    el('H_art', '<div class="chip azul2">Art. 77 del TUO del D. Leg. 728</div>', 'left:190px;top:840px;width:700px;height:84px;', t_h3 + 0.4, h1, 'up', 0.3, 'none', 0.1, parent='camH', z=6)
    SFX.extend([(t_h1, 'pop', 0.9), (t_h2 - 0.05, 'pop', 0.6), (t_h2, 'pop', 0.9), (t_h3, 'sello', 0.45), (t_h3 + 0.4, 'pop', 0.6)])

    # ---------- ESCENA I: los máximos (3 años; 5 años sumando contratos)
    i0, i1 = S['L10'] - 0.15, S['L11'] - 0.15
    SFX.append((i0 - W_, 'whoosh', 0.9))
    el('I_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', i0, i1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camI', i0, i1, [i0, i1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    el('I_tit', '<div class="chip azul">EL MÁXIMO LEGAL</div>', 'left:240px;top:30px;width:600px;height:96px;', i0, i1, 'down', 0.25, 'none', 0.1, parent='camI', z=6)
    t_3, t_5 = ch('L10', 0) + 0.65, ch('L10', 1) - 0.05
    filas = [('I_f0', 'calendario', '3 AÑOS', 'Por inicio o incremento<br>de actividad (art. 57)', 'top:170px', t_3),
             ('I_f1', 'contratos', '5 AÑOS', 'Sumando todos tus<br>contratos (art. 74)', 'top:560px', t_5)]
    for k, (fid, ic, val, tx, top, tt) in enumerate(filas):
        el(f'{fid}_h', f'<div class="hueco"><div class="hq">{k + 1}</div><div class="hbs"><i></i><i></i></div></div>', f'left:60px;{top};width:960px;height:340px;', i0, tt + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camI', z=4)
        el(fid, f'<div class="fila"><div class="fic">{icono(ic)}</div><div class="ftx"><b>{val}</b><span>{tx}</span></div></div>', f'left:60px;{top};width:960px;height:340px;', tt, i1, 'left', 0.35, 'none', 0.1, parent='camI', z=5)
        SFX.append((tt, 'pop', 0.9))

    # ---------- ESCENA J: «No te renovamos» puede ser despido → reposición o indemnización (régimen general)
    j0, j1 = S['L11'] - 0.15, S['L12'] - 0.15
    SFX.append((j0 - W_, 'whoosh', 0.9))
    el('J_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', j0, j1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camJ', j0, j1, [j0, j1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    el('J_tit', '<div class="chip rojo dos">«NO TE RENOVAMOS»<br>PUEDE SER UN DESPIDO</div>', 'left:110px;top:30px;width:860px;height:170px;', j0, j1, 'down', 0.25, 'none', 0.1, parent='camJ', z=6)
    t_rp, t_in, t_rg = ch('L11', 1) - 0.05, (CHT['L11'][1][0] + 0.55 * (CHT['L11'][1][1] - CHT['L11'][1][0])) - 0.05, (CHT['L11'][2][0] + 0.56 * (CHT['L11'][2][1] - CHT['L11'][2][0])) - 0.05
    t_dsp = ch('L11', 0) + 1.0
    el('J_dsp', '<div class="sellito rojo" style="font-size:76px">DESPIDO</div>', 'left:190px;top:440px;width:700px;height:170px;', t_dsp, t_rp + 0.1, 'stamp', 0.3, 'fade', 0.2, rot=-4, parent='camJ', z=8)
    SFX.append((t_dsp, 'sello', 0.5))
    for k, (st, tt) in enumerate([('left:40px;top:250px;width:450px;height:560px;', t_rp), ('left:590px;top:250px;width:450px;height:560px;', t_in)]):
        el(f'J_h{k}', f'<div class="hueco v"><div class="hq">{k + 1}</div><div class="hbs"><i></i><i></i></div></div>', st, j0, tt + 0.2, 'fade', 0.15, 'fade', 0.25, parent='camJ', z=4)
    el('J_rep', f'<div class="opc"><div class="oic">{icono("puerta")}</div><b>REPOSICIÓN</b><small>vuelves a tu puesto</small></div>', 'left:40px;top:250px;width:450px;height:560px;', t_rp, j1, 'pop', 0.3, 'none', 0.1, parent='camJ', z=5)
    el('J_o', '<div class="ocirc">O</div>', 'left:490px;top:480px;width:100px;height:100px;', t_in - 0.05, j1, 'pop', 0.25, 'none', 0.1, parent='camJ', z=7)
    el('J_ind', f'<div class="opc"><div class="oic">{icono("bolsa")}</div><b>INDEMNIZACIÓN</b><span>1,5 sueldos<br>por cada año</span><small>hasta 12 sueldos</small></div>', 'left:590px;top:250px;width:450px;height:560px;', t_in, j1, 'pop', 0.3, 'none', 0.1, parent='camJ', z=5)
    el('J_rg', '<div class="chip oro">RÉGIMEN GENERAL · ART. 38 DEL TUO</div>', 'left:110px;top:850px;width:860px;height:100px;', t_rg, j1, 'up', 0.3, 'none', 0.1, parent='camJ', z=6)
    SFX.extend([(j0 + 0.05, 'sello', 0.4), (t_rp, 'pop', 0.9), (t_in - 0.05, 'pop', 0.6), (t_in, 'pop', 0.9), (t_rg, 'pop', 0.8)])

    # ---------- ESCENA K: 30 días hábiles desde el día siguiente al despido
    k0, k1 = S['L12'] - 0.15, S['L13'] - 0.15
    SFX.append((k0 - W_, 'whoosh', 0.9))
    el('K_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', k0, k1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camK', k0, k1, [k0, k1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    el('K_g', '<div class="grande" style="font-size:96px">30 DÍAS<br>HÁBILES</div>', 'left:90px;top:10px;width:900px;height:250px;', k0, k1, 'pop', 0.25, 'none', 0.1, parent='camK', z=6)
    cab = ''.join(f'<div class="dh">{d}</div>' for d in ('L', 'M', 'M', 'J', 'V', 'S', 'D'))
    celdas = ''; n = 1
    for k in range(14):
        if k % 7 >= 5:
            celdas += '<div class="d n">·</div>'
        else:
            celdas += f'<div class="d h">{n}</div>'; n += 1
    el('K_cal', f'<div class="dias">{cab}{celdas}</div>', 'left:120px;top:290px;width:840px;height:300px;', k0 + 0.35, k1, 'up', 0.3, 'none', 0.1, parent='camK', z=5)
    el('K_no', '<div class="chip azul2" style="font-size:23px">No cuentan sábados, domingos, feriados ni días sin despacho judicial</div>', 'left:60px;top:615px;width:960px;height:84px;', k0 + 0.8, k1, 'up', 0.3, 'none', 0.1, parent='camK', z=6)
    t_ds = ch('L12', 1) - 0.05
    el('K_ds', '<div class="chip oro dos3">Desde el día siguiente<br>al despido</div>', 'left:190px;top:730px;width:700px;height:130px;', t_ds, k1, 'pop', 0.3, 'none', 0.1, parent='camK', z=6)
    el('K_art', '<div class="chip azul2" style="font-size:26px">Art. 36 del TUO del D. Leg. 728 · Corte Suprema</div>', 'left:150px;top:890px;width:780px;height:70px;', t_ds + 0.4, k1, 'up', 0.3, 'none', 0.1, parent='camK', z=6)
    SFX.extend([(k0 + 0.05, 'pop', 1.0), (k0 + 0.35, 'whoosh', 0.4), (k0 + 0.8, 'pop', 0.6), (t_ds, 'pop', 0.9), (t_ds + 0.4, 'pop', 0.6)])

    # ---------- ESCENA L: guarda tus pruebas
    l0, l1 = S['L13'] - 0.15, S['L14'] - 0.15
    SFX.append((l0 - W_, 'whoosh', 0.9))
    cam('camL', l0, l1, [l0, l1, 1.0, 1.05, 0, 0, 0, 0], orig='320px 640px')
    el('L_bg', img('bg_almacen.png'), 'left:0;top:0;width:1080px;height:1060px;', l0, l1, 'none', 0.1, 'none', 0.1, parent='camL', z=1)
    el('L_di', img('diego_neutro.png'), char('diego_neutro.png', 250, PIE, 760), l0, l1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camL', z=5)
    el('L_lst', '<div class="lst" style="padding:14px 30px"><div class="lsth">GUARDA:</div><div class="lsti"><i></i>Tus contratos</div><div class="lsti"><i></i>Tus boletas</div><div class="lsti"><i></i>El mensaje del despido</div></div>',
       'left:440px;top:230px;width:600px;height:290px;', l0 + 0.1, l1, 'right', 0.35, 'none', 0.1, z=8)
    for k in range(3):
        tt = [ch('L13', 0) + 0.25, (CHT['L13'][0][0] + 0.40 * (CHT['L13'][0][1] - CHT['L13'][0][0])), (CHT['L13'][0][0] + 0.70 * (CHT['L13'][0][1] - CHT['L13'][0][0]))][k]
        el(f'L_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:475px;top:{304 + 60 * k}px;width:50px;height:50px;', tt, l1, 'pop', 0.25, 'none', 0.1, z=9)
        SFX.append((tt, 'tick', 1.0))

    # ---------- ESCENA M: Diego aprendió tarde; si tu contrato vence mañana, todavía estás a tiempo
    m0, m1 = S['L14'] - 0.15, S['L15'] - 0.25
    SFX.append((m0 - W_, 'whoosh', 0.9))
    cam('camM', m0, m1, None, orig='1000px 520px', keys=[[m0, m1, 1.0, 1.05, 0, 0, 0, 0]])
    estudio_set('M', m0, m1, 'camM')
    t_at = ch('L14', 1) - 0.1
    el('M_d', pildora(icono('reloj30'), 'TODAVÍA<br>ESTÁS A<br>TIEMPO', True), 'left:610px;top:118px;width:390px;height:590px;', m0 + 0.05, m1, 'up', 0.3, 'none', 0.1, parent='camM', z=6)
    el('M_ds', detalle('si tu contrato<br>vence mañana', 'ok'), 'left:610px;top:486px;width:390px;height:222px;', t_at, m1, 'up', 0.28, 'none', 0.1, parent='camM', z=7)
    SFX.extend([(m0 + 0.05, 'pop', 0.8), (t_at, 'ding', 0.3)])

    refs = [(COVER, S['L07'] - 0.18, 'Historia ilustrativa: nombres y hechos inventados'),
            (S['L07'] - 0.18, S['L08'] - 0.2, 'Arts. 38, 57 y 77 del TUO del D. Leg. 728 (D. S. 003-97-TR)'),
            (S['L08'] - 0.2, S['L09'] - 0.15, 'Normas vigentes al miércoles 30 de diciembre de 2026'),
            (S['L09'] - 0.15, S['L10'] - 0.15, 'Art. 77 del TUO del D. Leg. 728 (D. S. 003-97-TR)'),
            (S['L10'] - 0.15, S['L11'] - 0.15, 'Arts. 57 y 74 del TUO del D. Leg. 728'),
            (S['L11'] - 0.15, S['L12'] - 0.15, 'Art. 38 del TUO: régimen general; en mypes, otra escala'),
            (S['L12'] - 0.15, S['L13'] - 0.15, 'Art. 36 del TUO y art. 58 del D. S. 001-96-TR'),
            (S['L13'] - 0.15, S['L14'] - 0.15, 'Información general; cada caso requiere evaluación'),
            (S['L14'] - 0.15, S['L15'] - 0.25, 'Historia ilustrativa'),
            (S['L15'] - 0.25, S['L16'] - 0.2, 'Información general; cada caso requiere evaluación')]
    for k, (a, b, tx) in enumerate(refs):
        el(f'ref{k}', f'<div class="ref">{tx}</div>', 'left:40px;top:1496px;width:1000px;height:54px;', a, b, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA N: el Estudio (los 3 abogados al decir el nombre)
    n0, n1 = S['L15'] - 0.25, S['L16'] - 0.2
    SFX.append((n0 - W_, 'whoosh', 0.9))
    el('N_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1060px;', n0, fin, 'none', 0.1, 'none', 0.1, z=1)
    cam('camN', n0, n1, [n0, n1, 1.0, 1.07, 0, 0, 0, 0], z=3, orig='540px 760px')
    el('N_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:34px;width:700px;height:236px;', n0 + 0.1, fin, 'down', 0.45, 'none', 0.1, loop='breath', z=4)
    hG = 600
    el('N_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 250, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=6)
    el('N_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 830, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_chip1', '<div class="chip azul">Revisamos tus contratos</div>', 'left:150px;top:290px;width:780px;height:74px;', ch('L15', 1) - 0.1, n1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.append((ch('L15', 1) - 0.1, 'pop', 0.9))

    # ---------- ESCENA O: WhatsApp, guardar, enviar y seguir
    o0 = n1
    hH = 420; piesH = 1040
    cam('camO', o0, fin, [o0, fin, 1.0, 1.03, 0, 0, 0, 0], z=4, orig='540px 1000px')
    el('O_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 330, piesH, hH), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=5)
    el('O_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, piesH, hH), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=6)
    el('O_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 750, piesH, hH), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=5)
    el('O_wa', whatsapp(), 'left:110px;top:290px;width:860px;height:322px;', o0, S['L17'] - 0.2, 'pop', 0.4, 'none', 0.1, z=8)
    t_fl = ch('L16', 2, 1) - 0.45
    el('O_peru', f'<div class="waperu2">Atendemos en todo el Perú <span style="visibility:hidden;display:inline-flex">{bandera(44)}</span></div>', 'left:110px;top:540px;width:860px;height:56px;', ch('L16', 2) - 0.05, t_fl, 'fade', 0.3, 'none', 0.1, z=9)
    el('O_peru2', f'<div class="waperu2">Atendemos en todo el Perú {bandera(44)}</div>', 'left:110px;top:540px;width:860px;height:56px;', t_fl, S['L17'] - 0.2, 'none', 0.1, 'none', 0.1, z=9)
    SFX.extend([(S['L16'] + 4.75, 'ding', 0.4), (t_fl, 'pop', 0.7)])   # al terminar de decir el número
    el('O_cta', cta(), 'left:110px;top:292px;width:860px;height:262px;', S['L17'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', z=8)
    SFX.append((S['L17'] - 0.2, 'pop', 0.9))
    t_sig = E['L17'] - 0.75
    t_tap = min(E['L17'] + 0.2, fin - 0.6)
    el('O_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:586px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', z=9)
    el('O_tap', '<div class="tap"></div>', 'left:500px;top:574px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, z=10)
    el('O_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:586px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, z=9)
    t_btn = min(E['L17'] + 0.32, fin - 0.5)
    el('O_btn', f'<div class="wabtn">{WAICO}<b>942&nbsp;437&nbsp;464</b></div>', 'left:220px;top:1318px;width:640px;height:104px;', t_btn, fin, 'pop', 0.35, 'none', 0.1, loop='pulse', parent='root', z=46)
    SFX.extend([(t_sig, 'pop', 0.8), (t_tap, 'pop', 0.9), (t_btn, 'ding', 0.18)])

CNTS = []

def estudio_set(pre, t0, t1, parent):
    el(pre + '_bg', img('bg_estudio.png'), 'left:0;top:0;width:1080px;height:1060px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=parent, z=1)
    el(pre + '_placa', f'<div class="placa"><img src="{LOGO}"><div style="font-size:18px">Abog. Francisco Aspillaga Muñoz</div></div>', 'left:200px;top:34px;width:350px;height:146px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=parent, z=3)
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
        tx = 'YA TE<br>PASÓ' if abierto else 'QUÉ HACER<br>SI YA<br>TE PASÓ'
        return f'<div class="pill lockv{" open" if abierto else ""}"><div class="pic">{lk}</div><div class="ptit">{tx}</div></div>'
    return f"""<div class="lockh"><div class="lkic">{lk}</div><div class="lktx"><span>CÓMO EVITARLO</span><b>TE LO DIGO AL FINAL</b></div></div>"""

def icono(k):
    I = {
     'contrato': '<svg viewBox="0 0 120 120"><rect x="20" y="8" width="80" height="104" rx="8" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="30" y="20" width="60" height="10" rx="3" fill="#1F3358"/><rect x="30" y="40" width="60" height="5" rx="2" fill="#9AA6B8"/><rect x="30" y="52" width="52" height="5" rx="2" fill="#9AA6B8"/><rect x="30" y="64" width="56" height="5" rx="2" fill="#9AA6B8"/><path d="M32 92c8-10 12 4 18-4s10 6 16-2" stroke="#1F3358" stroke-width="3" fill="none" stroke-linecap="round"/><circle cx="84" cy="90" r="11" fill="#FFD24A" stroke="#C9A040" stroke-width="3"/></svg>',
     'contratox': '<svg viewBox="0 0 120 120"><rect x="16" y="8" width="76" height="100" rx="8" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="26" y="20" width="56" height="10" rx="3" fill="#1F3358"/><rect x="26" y="40" width="56" height="5" rx="2" fill="#9AA6B8"/><rect x="26" y="52" width="48" height="5" rx="2" fill="#9AA6B8"/><rect x="26" y="64" width="52" height="5" rx="2" fill="#9AA6B8"/><circle cx="86" cy="86" r="26" fill="#E5484D" stroke="#FFFFFF" stroke-width="4"/><path d="M75 75l22 22M97 75L75 97" stroke="#fff" stroke-width="7" stroke-linecap="round"/></svg>',
     'calendario': '<svg viewBox="0 0 120 120"><rect x="10" y="18" width="100" height="92" rx="10" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="10" y="18" width="100" height="26" rx="10" fill="#D91023"/><rect x="30" y="8" width="10" height="22" rx="4" fill="#0F1D3A"/><rect x="80" y="8" width="10" height="22" rx="4" fill="#0F1D3A"/><g fill="#1F3358"><rect x="22" y="54" width="14" height="12" rx="3"/><rect x="42" y="54" width="14" height="12" rx="3"/><rect x="62" y="54" width="14" height="12" rx="3"/><rect x="82" y="54" width="14" height="12" rx="3"/><rect x="22" y="72" width="14" height="12" rx="3"/><rect x="42" y="72" width="14" height="12" rx="3"/><rect x="62" y="72" width="14" height="12" rx="3"/><rect x="82" y="72" width="14" height="12" rx="3"/><rect x="22" y="90" width="14" height="12" rx="3"/><rect x="42" y="90" width="14" height="12" rx="3"/><rect x="62" y="90" width="14" height="12" rx="3"/><rect x="82" y="90" width="14" height="12" rx="3"/></g><rect x="82" y="90" width="14" height="12" rx="3" fill="#E5484D"/></svg>',
     'contratos': '<svg viewBox="0 0 120 120"><rect x="34" y="6" width="70" height="88" rx="7" fill="#E8EEF5" stroke="#0F1D3A" stroke-width="4"/><rect x="24" y="16" width="70" height="88" rx="7" fill="#F4F7FB" stroke="#0F1D3A" stroke-width="4"/><rect x="14" y="26" width="70" height="88" rx="7" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="24" y="38" width="50" height="9" rx="3" fill="#1F3358"/><rect x="24" y="56" width="50" height="5" rx="2" fill="#9AA6B8"/><rect x="24" y="68" width="42" height="5" rx="2" fill="#9AA6B8"/><text x="49" y="104" font-size="20" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#C8453B">+5</text></svg>',
     'puerta': '<svg viewBox="0 0 120 120"><rect x="44" y="10" width="62" height="100" rx="6" fill="#8A5A36" stroke="#0F1D3A" stroke-width="5"/><rect x="54" y="20" width="42" height="34" rx="4" fill="#A9774D"/><rect x="54" y="62" width="42" height="38" rx="4" fill="#A9774D"/><circle cx="58" cy="64" r="5" fill="#FFD24A"/><path d="M8 62h30" stroke="#22C55E" stroke-width="10" stroke-linecap="round"/><path d="M28 46l16 16-16 16" stroke="#22C55E" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
     'bolsa': '<svg viewBox="0 0 120 120"><path d="M44 30h32l-6-14H50z" fill="#C9A040" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><path d="M40 34h40c18 14 30 34 30 52 0 16-12 26-50 26S10 102 10 86c0-18 12-38 30-52z" fill="#FFD24A" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><text x="60" y="88" font-size="34" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#0F1D3A">S/</text></svg>',
     'reloj30': '<svg viewBox="0 0 120 120"><circle cx="60" cy="64" r="48" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="6"/><rect x="50" y="6" width="20" height="12" rx="4" fill="#0F1D3A"/><text x="60" y="84" font-size="50" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#1A9E4B">30</text><path d="M60 22v8M102 64h-8M18 64h8" stroke="#0F1D3A" stroke-width="5" stroke-linecap="round"/></svg>',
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
     'copa': '<svg viewBox="0 0 120 120"><path d="M34 10h52l-4 34a22 22 0 0 1-44 0z" fill="#FFE7A3" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M38 30h44l-2 14a20 20 0 0 1-40 0z" fill="#E5484D"/><path d="M60 66v30M42 104h36" stroke="#0F1D3A" stroke-width="6" stroke-linecap="round"/><circle cx="52" cy="40" r="3" fill="#fff"/><circle cx="64" cy="46" r="2.5" fill="#fff"/></svg>',
     'balanza': '<svg viewBox="0 0 120 120"><path d="M60 14v86M30 104h60" stroke="#0F1D3A" stroke-width="7" stroke-linecap="round"/><path d="M22 34h76" stroke="#C9A040" stroke-width="7" stroke-linecap="round"/><path d="M22 34l-14 34h28zM98 34l-14 34h28z" fill="#FFD24A" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><circle cx="60" cy="14" r="8" fill="#C9A040"/></svg>',
     'papeleta': '<svg viewBox="0 0 120 120"><rect x="20" y="8" width="80" height="104" rx="8" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="20" y="8" width="80" height="24" rx="8" fill="#E5484D"/><text x="60" y="27" font-size="16" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#fff">M02</text><rect x="32" y="44" width="56" height="6" rx="3" fill="#9AA6B8"/><rect x="32" y="58" width="44" height="6" rx="3" fill="#9AA6B8"/><text x="60" y="96" font-size="22" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#0F1D3A">S/</text></svg>',
     'papeleta2': '<svg viewBox="0 0 120 120"><path d="M28 10h64v100l-8-6-8 6-8-6-8 6-8-6-8 6-8-6-8 6z" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="4"/><text x="60" y="56" font-size="30" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#1A9E4B">S/</text><rect x="38" y="68" width="44" height="5" rx="2" fill="#9AA6B8"/><rect x="38" y="80" width="34" height="5" rx="2" fill="#9AA6B8"/></svg>',
     'licencia': '<svg viewBox="0 0 120 120"><rect x="8" y="26" width="104" height="70" rx="10" fill="#E8F1FA" stroke="#0F1D3A" stroke-width="5"/><rect x="18" y="38" width="30" height="36" rx="5" fill="#C9D5E1"/><circle cx="33" cy="51" r="8" fill="#8C97A3"/><rect x="56" y="40" width="44" height="6" rx="3" fill="#1F3358"/><rect x="56" y="54" width="36" height="5" rx="2" fill="#9AA6B8"/><rect x="56" y="66" width="40" height="5" rx="2" fill="#9AA6B8"/><path d="M70 66a12 12 0 0 1 24 0v8" fill="none" stroke="#E5484D" stroke-width="6"/><rect x="64" y="72" width="36" height="28" rx="6" fill="#E5484D"/></svg>',
     'denuncia': '<svg viewBox="0 0 120 120"><path d="M10 30h40l8 10h52v66H10z" fill="#F2B632" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><rect x="30" y="58" width="62" height="28" rx="5" fill="none" stroke="#C8453B" stroke-width="5"/><text x="61" y="78" font-size="15" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#C8453B">PENAL</text></svg>',
     'rejas': '<svg viewBox="0 0 120 120"><rect x="10" y="12" width="100" height="96" rx="10" fill="#1F3358" stroke="#0F1D3A" stroke-width="4"/><g stroke="#C9D5E1" stroke-width="8" stroke-linecap="round"><path d="M30 16v88M50 16v88M70 16v88M90 16v88"/></g><path d="M12 60h96" stroke="#9AA6B8" stroke-width="8"/></svg>',
     'comunidad': '<svg viewBox="0 0 120 120"><path d="M30 34h60l10 22-12 6v48H32V62l-12-6z" fill="#FF8A1F" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><g fill="#E8EEF3"><rect x="34" y="72" width="52" height="8"/><rect x="34" y="88" width="52" height="8"/></g><circle cx="60" cy="20" r="12" fill="#D29A70" stroke="#0F1D3A" stroke-width="4"/></svg>',
     'alerta': '<svg viewBox="0 0 120 120"><path d="M60 8L114 104H6z" fill="#FFD24A" stroke="#0F1D3A" stroke-width="6" stroke-linejoin="round"/><path d="M60 40v32" stroke="#0F1D3A" stroke-width="10" stroke-linecap="round"/><circle cx="60" cy="88" r="7" fill="#0F1D3A"/></svg>',
     'abogado': '<svg viewBox="0 0 120 120"><circle cx="60" cy="36" r="22" fill="#D29A70" stroke="#0F1D3A" stroke-width="4"/><path d="M18 112c0-26 18-42 42-42s42 16 42 42z" fill="#1F3358" stroke="#0F1D3A" stroke-width="4"/><path d="M50 72l10 18 10-18" fill="#FFFFFF"/><path d="M57 80h6l2 22-5 6-5-6z" fill="#C9A040"/></svg>',
     'uno': '<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="52" fill="#FFD24A" stroke="#0F1D3A" stroke-width="5"/><text x="60" y="82" font-size="60" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#0F1D3A">1.ª</text></svg>',
     'check': '<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="52" fill="#22C55E" stroke="#0F1D3A" stroke-width="5"/><path d="M34 62l18 18 36-40" stroke="#fff" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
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
<div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M4 22L44 6 34 44 24 30z" fill="#25D366"/><path d="M24 30l20-24-26 20z" fill="#1A9E4B"/></svg><span>Envíalo a quien trabaja con contrato</span></div></div>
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
  if(key!==subKey){subKey=key;let h='';s.words.forEach((w,i)=>{const cls=(i<k?(s.oro[i]?'o':''):'f');h+=(w[0]==='|'?'<br>':'<span class="'+cls+'">'+w[0]+'</span>');});box.innerHTML='<div class="sl'+(s.lg?' lg':'')+'">'+h+'</div>';}}
 for(const C of CNTS){const c=document.getElementById(C[0]);if(!c)continue;const p=eo((t-C[1])/(C[2]-C[1]));const st=C[3]>=10000?100:(C[3]>=100?10:1);const v=Math.round(C[3]*p/st)*st;const sv=v>=1000?(Math.floor(v/1000)+'&nbsp;'+String(v%1000).padStart(3,'0')):String(v);c.innerHTML=C[4]+sv;}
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
    g = CHT['L16'][1]   # cada grupo de 3 dígitos se enciende cuando la voz lo dice (pausas medidas en voz/L16.wav: 2,71 s y 3,54 s)
    wa = [g[0], S['L16'] + 2.66, S['L16'] + 3.49, S['L17'] - 0.2]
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
        html_doc(); print('html ok', len(ELS), 'elementos; fin voz', E['L17'])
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

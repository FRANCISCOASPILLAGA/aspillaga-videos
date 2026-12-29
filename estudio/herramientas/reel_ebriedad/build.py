"""Reel 2 del martes 29-dic-2026 — «Error que cuesta caro» (penal): conducir después de brindar en Año Nuevo.
Motor: el de reel_central (HTML + seek(t) + Playwright) con escenas nuevas (assets_ebriedad.py).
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
GAP = {'L01': .2, 'L02': .2, 'L03': .16, 'L04': .16, 'L05': .16, 'L06': .3, 'L08': .16, 'L09': .16,
       'L10': .16, 'L11': .16, 'L12': .16, 'L13': .16, 'L14': .14, 'L15': .14, 'L16': .16}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video:', 'Guarda este video'), ('este brindis de Año Nuevo', 'este brindis de Año Nuevo'), ('le costó S/&nbsp;2&nbsp;750', 'le costó dos mil setecientos cincuenta soles'), ('a Martín.', 'a Martín')],
 'L02': [('Y al final te digo', 'Y al final te digo'), ('qué hacer si ya te pasó.', 'qué hacer si ya te pasó')],
 'L03': [('Jueves 1 de enero', 'Jueves primero de enero'), ('de 2026.', 'de dos mil veintiséis'), ('Martín brindó en familia:', 'Martín brindó en familia'), ('«Solo fueron dos copas».', 'solo fueron dos copas')],
 'L04': [('Manejó 10 cuadras…', 'Manejó diez cuadras'), ('y en la esquina', 'y en la esquina'), ('había un control.', 'había un control')],
 'L05': [('Dosaje: 0,8 g/l.', 'Dosaje cero coma ocho gramos por litro'), ('Y el límite legal es 0,5:', 'Y el límite legal es cero coma cinco'), ('ya era delito.', 'ya era delito')],
 'L06': [('Papeleta de S/&nbsp;2&nbsp;750,', 'Papeleta de dos mil setecientos cincuenta soles'), ('licencia suspendida', 'licencia suspendida'), ('por 3 años', 'por tres años'), ('y una denuncia penal.', 'y una denuncia penal')],
 'L08': [('¿Vas a brindar este jueves', 'Vas a brindar este jueves'), ('31 de diciembre de 2026?', 'treinta y uno de diciembre de dos mil veintiséis'), ('Esto dice la ley.', 'Esto dice la ley')],
 'L09': [('Conducir con más de 0,5', 'Conducir con más de cero coma cinco'), ('es delito:', 'es delito'), ('de 6 meses a 2 años de cárcel,', 'de seis meses a dos años de cárcel'), ('o servicio comunitario,', 'o servicio comunitario'), ('e inhabilitación.', 'e inhabilitación')],
 'L10': [('Si causas un accidente', 'Si causas un accidente'), ('con heridos o muertos,', 'con heridos o muertos'), ('la pena puede llegar a 8 años.', 'la pena puede llegar a ocho años')],
 'L11': [('¿Ya te pasó?', 'Ya te pasó'), ('Tienes derecho a un abogado', 'Tienes derecho a un abogado'), ('desde que te detienen.', 'desde que te detienen')],
 'L12': [('Si es la primera vez', 'Si es la primera vez'), ('y sin accidente,', 'y sin accidente'), ('el fiscal puede aplicar', 'el fiscal puede aplicar'), ('el principio de oportunidad:', 'el principio de oportunidad'), ('pagas una reparación civil', 'pagas una reparación civil'), ('y puedes evitar el juicio.', 'y puedes evitar el juicio')],
 'L13': [('Ojo: la papeleta va aparte,', 'Ojo la papeleta va aparte'), ('y negarte al dosaje', 'y negarte al dosaje'), ('también es delito.', 'también es delito')],
 'L14': [('Martín aprendió:', 'Martín aprendió'), ('este Año Nuevo brindará', 'este Año Nuevo brindará'), ('en familia', 'en familia'), ('y volverá en taxi.', 'y volverá en taxi')],
 'L15': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te defendemos', 'te defendemos'), ('desde el primer momento.', 'desde el primer momento')],
 'L16': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942&nbsp;437&nbsp;464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L17': [('Guarda este video,', 'Guarda este video'), ('envíaselo a quien maneja', 'envíaselo a quien maneja'), ('en Año Nuevo y síguenos.', 'en Año Nuevo y síguenos')],
}
ORO = {'guarda', 'video', 'video:', 's/&nbsp;2&nbsp;750', 'martín', 'final', 'pasó', 'jueves', '1', 'enero', '2026', 'solo', 'copas', '10', 'control',
       '0,8', 'g/l', '0,5', 'delito', 'suspendida', '3', 'años', 'penal', 'cuadras', '31', 'diciembre', 'ley', '6', 'meses', '2', 'cárcel', '52', '104',
       'jornadas', 'inhabilitación', 'accidente', 'heridos', 'muertos', '8', 'abogado', 'detienen', 'primera', 'vez', 'principio', 'oportunidad',
       'reparación', 'civil', 'juicio', 'ojo', 'aparte', 'papeleta', 'dosaje', 'puedes', 'evitar', 'aprendió', 'familia', 'taxi', 'aspillaga', '&', 'asociados', 'momento', 'whatsapp',
       '942&nbsp;437&nbsp;464', 'perú', 'síguenos'}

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
FIJO = {'L16': {2: 5.18}}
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
        SUB.append({'t0': round(a, 3), 'tb': round(b, 3), 'words': words, 'oro': [w.lower().strip('«»¿?,.:') in ORO or w.lower() in ORO for w in ws]})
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
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Historia ilustrativa · Año Nuevo</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'down', 0.4, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)

    # ---------- ESCENA A: gancho (le costó S/ 2 750) + promesa del final (candado)
    a0, a1 = COVER, S['L03'] - 0.18
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='300px 620px')
    el('A_bg', img('bg_control.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_pat', img('patrullero.png'), 'left:560px;top:704px;width:480px;height:240px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=4)
    el('A_ma', img('martin_triste.png'), char('martin_triste.png', 260, PIE, 860), a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=6)
    el('A_monto', '<div class="montobox"><div class="monto" id="cntA">S/&nbsp;0</div><div class="cinta">ESTE BRINDIS LE COSTÓ</div></div>',
       'left:140px;top:10px;width:800px;height:196px;', T0, S['L02'] - 0.1, 'pop', 0.35, 'fade', 0.2, z=9)
    CNTS.append(['cntA', T0 + 0.05, T0 + 1.3, 2750, 'S/&nbsp;'])
    el('A_luz', '<div class="luces"><i class="az"></i><i class="ro"></i></div>', 'left:716px;top:692px;width:170px;height:110px;', a0, a1, 'none', 0.1, 'none', 0.1, loop='dots', parent='camA', z=5)
    t_v = ch('L01', 3) - 0.05
    el('A_err', '<div class="sellito vivo">ERROR QUE CUESTA CARO</div>', 'left:440px;top:560px;width:600px;height:96px;', t_v, a1, 'stamp', 0.3, 'none', 0.1, z=8)
    SFX.extend([(T0, 'pop', 0.8), (t_v, 'sello', 0.5)])
    el('A_lock', candado_card(False), 'left:140px;top:10px;width:800px;height:196px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: la fiesta en casa (fecha completa) y «solo fueron dos copas»
    b0, b1 = S['L03'] - 0.18, S['L04'] - 0.18
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.06, 0, 0, 0, 0], orig='320px 640px')
    el('B_bg', img('bg_casa_noche.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_es', img('esposa_brindis.png'), char('esposa_brindis.png', 590, PIE, 800), b0, b1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camB', z=4)
    el('B_hi', img('hijo_feliz.png'), char('hijo_feliz.png', 800, PIE, 600), b0, b1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camB', z=4)
    el('B_ma', img('martin_brindis.png'), char('martin_brindis.png', 290, PIE, 840), b0, b1, 'left', 0.45, 'none', 0.1, loop='breath', parent='camB', z=5)
    t_ll = b1 - 1.1
    el('B_ll', img('llaves.png'), 'left:132px;top:770px;width:110px;height:90px;', t_ll, b1, 'pop', 0.3, 'none', 0.1, parent='camB', z=7)
    SFX.append((t_ll, 'pop', 0.6))
    el('B_cal', calendario('jueves 1 de enero', '2026', '2:00 a. m.'), 'left:630px;top:16px;width:410px;height:236px;', b0 + 0.3, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.append((b0 + 1.4, 'flip', 0.35))
    t_gl = ch('L03', 3) - 0.15
    el('B_glo', '<div class="globo">«Solo fueron<br>dos copas»<i></i></div>', 'left:44px;top:30px;width:500px;height:180px;', t_gl, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.append((t_gl, 'pop', 1.0))

    # ---------- ESCENA C: manejó 10 cuadras… y en la esquina, el control
    c0, c1 = S['L04'] - 0.18, S['L05'] - 0.18
    tc = ch('L04', 1) - 0.1
    SFX.append((c0 - W_, 'whoosh', 0.9))
    cam('camC', c0, tc, [c0, tc, 1.0, 1.04, 0, 0, 0, 0], orig='540px 640px')
    el('C_bg', img('bg_calle_noche.png'), 'left:0;top:0;width:1080px;height:1060px;', c0, tc, 'none', 0.1, 'none', 0.1, parent='camC', z=1)
    el('C_car', img('auto_martin.png'), 'left:300px;top:700px;width:560px;height:262px;', c0, tc, 'none', 0.1, 'none', 0.1, path=[c0, tc, -900, 0, 120, 0], parent='camC', z=5)
    el('C_cua', '<div class="cuadras"><b id="cntC">0</b><span>CUADRAS</span></div>', 'left:40px;top:24px;width:330px;height:170px;', c0 + 0.1, tc, 'pop', 0.3, 'none', 0.1, z=8)
    CNTS.append(['cntC', c0 + 0.15, tc - 0.15, 10, ''])
    SFX.append((c0 + 0.1, 'pop', 0.8))
    cam('camC2', tc, c1, [tc, c1, 1.0, 1.05, 0, 0, 0, 0], orig='760px 620px')
    el('C2_bg', img('bg_control.png'), 'left:0;top:0;width:1080px;height:1060px;', tc, c1, 'none', 0.1, 'none', 0.1, parent='camC2', z=1)
    el('C2_car', img('auto_martin.png'), 'left:20px;top:700px;width:560px;height:262px;', tc, c1, 'none', 0.1, 'none', 0.1, parent='camC2', z=5)
    el('C2_po', img('policia.png'), char('policia.png', 870, PIE, 820), tc, c1, 'right', 0.35, 'none', 0.1, parent='camC2', z=6)
    el('C2_co', img('conos.png'), 'left:592px;top:878px;width:170px;height:80px;', tc, c1, 'none', 0.1, 'none', 0.1, parent='camC2', z=5)
    el('C2_chip', '<div class="chip rojo">CONTROL DE ALCOHOLEMIA</div>', 'left:140px;top:30px;width:800px;height:110px;', tc + 0.1, c1, 'down', 0.3, 'none', 0.1, z=8)
    SFX.extend([(tc - W_, 'whoosh', 0.7), (tc + 0.1, 'sello', 0.4)])

    # ---------- ESCENA D: el dosaje (0,8 frente al límite de 0,5): ya era delito
    d0, d1 = S['L05'] - 0.18, S['L06'] - 0.18
    SFX.append((d0 - W_, 'whoosh', 0.9))
    el('D_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camD', d0, d1, [d0, d1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 520px')
    el('D_tit', '<div class="chip azul">DOSAJE ETÍLICO</div>', 'left:240px;top:40px;width:600px;height:96px;', d0 + 0.05, d1, 'down', 0.3, 'none', 0.1, parent='camD', z=5)
    el('D_bar', '<div class="gbar"></div>', 'left:90px;top:470px;width:900px;height:110px;', d0 + 0.1, d1, 'fade', 0.25, 'none', 0.1, parent='camD', z=4)
    t_f = d0 + 0.35
    el('D_fill', '<div class="gfill"></div>', 'left:96px;top:476px;width:714px;height:98px;transform-origin:left center;', t_f, d1, 'wipe', 1.5, 'none', 0.1, parent='camD', z=5)
    el('D_val', '<div class="grande rojo">0,8 g/l</div>', 'left:560px;top:250px;width:480px;height:190px;', t_f + 1.2, d1, 'pop', 0.3, 'none', 0.1, parent='camD', z=6)
    t_lim = ch('L05', 1) - 0.1
    el('D_lin', '<div class="glin"></div>', 'left:533px;top:440px;width:14px;height:170px;', t_lim, d1, 'unfold', 0.3, 'none', 0.1, parent='camD', z=6)
    el('D_lim', '<div class="glab">LÍMITE 0,5 g/l</div>', 'left:330px;top:620px;width:420px;height:70px;', t_lim + 0.1, d1, 'up', 0.3, 'none', 0.1, parent='camD', z=6)
    el('D_esc', '<div class="gesc"><span>0</span><span>1,0 g/l</span></div>', 'left:90px;top:592px;width:900px;height:44px;', d0 + 0.2, d1, 'fade', 0.3, 'none', 0.1, parent='camD', z=5)
    t_del = ch('L05', 2) - 0.05
    el('D_ma', img('martin_preocupada.png'), char('martin_preocupada.png', 150, 1005, 400), d0 + 0.2, d1, 'left', 0.35, 'none', 0.1, parent='camD', z=5)
    el('D_po', img('policia.png'), char('policia.png', 930, 1005, 410), d0 + 0.2, d1, 'right', 0.35, 'none', 0.1, parent='camD', z=5)
    el('D_del', '<div class="sellito vivo" style="font-size:58px">YA ERA DELITO</div>', 'left:236px;top:770px;width:608px;height:140px;', t_del, d1, 'stamp', 0.3, 'none', 0.1, rot=-4, parent='camD', z=7)
    SFX.extend([(d0 + 0.05, 'pop', 0.7), (t_f, 'whoosh', 0.5), (t_f + 1.2, 'pop', 0.9), (t_lim, 'tick', 1.0), (t_del, 'sello', 0.5)])

    # ---------- ESCENA E: lo que le costó (papeleta, licencia, denuncia)
    e0, e1 = S['L06'] - 0.18, S['L08'] - 0.2
    SFX.append((e0 - W_, 'whoosh', 0.9))
    el('E_bgx', '<div class="costobg"></div>', 'left:0;top:0;width:1080px;height:1060px;', e0, e1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camE', e0, e1, [e0, e1, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 500px')
    filas = [('papeleta', 'PAPELETA M02', '<b id="cntE">S/&nbsp;0</b>', ch('L06', 0) - 0.05),
             ('licencia', 'LICENCIA SUSPENDIDA', '<b>3 AÑOS</b>', ch('L06', 1) - 0.05),
             ('denuncia', 'DENUNCIA PENAL', '<b class="chico">Art. 274 del Código Penal</b>', ch('L06', 3) - 0.05)]
    for k, (ic, tit, val, tt) in enumerate(filas):
        # lo que viene se ve desde el inicio como hueco gris (nada de mitad vacía) y se llena al decirlo
        if k:
            el(f'E_h{k}', f'<div class="hueco"><div class="hq">{k + 1}</div><div class="hbs"><i></i><i></i></div></div>',
               f'left:60px;top:{60 + 320 * k}px;width:960px;height:280px;', e0 + 0.15, tt + 0.2, 'fade', 0.3, 'fade', 0.25, parent='camE', z=4)
        el(f'E_f{k}', f'<div class="fila"><div class="fic">{icono(ic)}</div><div class="ftx"><span>{tit}</span>{val}</div></div>',
           f'left:60px;top:{60 + 320 * k}px;width:960px;height:280px;', tt, e1, 'left', 0.35, 'none', 0.1, parent='camE', z=5)
        SFX.append((tt, 'pop', 0.9))
    CNTS.append(['cntE', ch('L06', 0) + 0.1, ch('L06', 0, 1), 2750, 'S/&nbsp;'])

    # ---------- ESCENA G: el Estudio: ¿brindarás este jueves 31? Esto dice la ley
    g0, g1 = S['L08'] - 0.2, S['L09'] - 0.15
    SFX.append((g0 - W_, 'whoosh', 0.9))
    P = [('G0', g0 + 0.05, ch('L08', 2) - 0.1, 'copa', '¿VAS A BRINDAR<br>ESTE JUEVES 31?', 'jueves 31 de<br>diciembre de 2026', ch('L08', 1) - 0.1, '', True),
         ('G1', ch('L08', 2) - 0.1, g1, 'balanza', 'ESTO DICE<br>LA LEY', 'Art. 274 del<br>Código Penal', ch('L08', 2) + 0.6, '', False)]
    keys = [[a, b, 1.0, 1.05, 0, 0, 0, 0] for (pid, a, b, *_r) in P]
    cam('camG', g0, g1, None, orig='1000px 520px', keys=keys)
    estudio_set('G', g0, g1, 'camG')
    for pid, a, b, ic, tit, sub, tsub, marca, largo in P:
        el(pid, pildora(icono(ic), tit, largo), 'left:610px;top:118px;width:390px;height:590px;', a, b, 'up', 0.3, 'fade', 0.15, parent='camG', z=6)
        SFX.append((a, 'pop', 0.9))
        tsub = max(a + 0.45, min(tsub, b - 2.05))
        el(pid + 's', detalle(sub, marca), 'left:610px;top:486px;width:390px;height:222px;', tsub, b, 'up', 0.28, 'fade', 0.15, parent='camG', z=7)
        SFX.append((tsub, 'pop', 0.7))

    # ---------- ESCENA H1: más de 0,5 g/l = delito
    h0, hm, h1 = S['L09'] - 0.15, ch('L09', 2) - 0.2, S['L10'] - 0.15
    SFX.append((h0 - W_, 'whoosh', 0.9))
    el('H_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', h0, h1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camH1', h0, hm, [h0, hm, 1.0, 1.05, 0, 0, 0, 0], z=2, orig='540px 520px')
    el('H1_copa', f'<div class="relojg">{icono("copa")}</div>', 'left:90px;top:120px;width:300px;height:300px;', h0 + 0.05, hm, 'pop', 0.35, 'none', 0.1, parent='camH1', z=5)
    el('H1_auto', img('auto_martin.png'), 'left:470px;top:170px;width:520px;height:244px;', h0 + 0.2, hm, 'right', 0.4, 'none', 0.1, parent='camH1', z=5)
    el('H1_tx', '<div class="grande">MÁS DE<br>0,5 g/l</div>', 'left:140px;top:450px;width:800px;height:260px;', h0 + 0.3, hm, 'pop', 0.3, 'none', 0.1, parent='camH1', z=6)
    t_d = ch('L09', 1) - 0.05
    el('H1_del', '<div class="sellito vivo" style="font-size:66px">ES DELITO</div>', 'left:250px;top:740px;width:580px;height:150px;', t_d, hm, 'stamp', 0.3, 'none', 0.1, rot=-4, parent='camH1', z=7)
    SFX.extend([(h0 + 0.05, 'pop', 0.8), (h0 + 0.2, 'whoosh', 0.5), (h0 + 0.3, 'pop', 1.0), (t_d, 'sello', 0.5)])
    # ---------- ESCENA H2: las penas (art. 274 del Código Penal)
    SFX.append((hm - W_, 'whoosh', 0.8))
    cam('camH2', hm, h1, [hm, h1, 1.0, 1.04, 0, 0, 0, 0], z=3, orig='540px 480px')
    t_p1, t_p2, t_p3 = ch('L09', 2) - 0.05, ch('L09', 3) - 0.05, ch('L09', 4) - 0.05
    el('H2_c1', f'<div class="pena"><div class="pic2">{icono("rejas")}</div><b>6 MESES<br>A 2 AÑOS</b><span>de cárcel</span></div>', 'left:64px;top:40px;width:400px;height:560px;', t_p1, h1, 'left', 0.35, 'none', 0.1, parent='camH2', z=5)
    el('H2_o', '<div class="ocirc">O</div>', 'left:490px;top:270px;width:100px;height:100px;', t_p2 - 0.05, h1, 'pop', 0.25, 'none', 0.1, parent='camH2', z=7)
    el('H2_c2', f'<div class="pena"><div class="pic2">{icono("comunidad")}</div><b>52 A 104<br>JORNADAS</b><span>de servicio<br>comunitario</span></div>', 'left:616px;top:40px;width:400px;height:560px;', t_p2, h1, 'right', 0.35, 'none', 0.1, parent='camH2', z=5)
    el('H2_inh', '<div class="chip oro">+ INHABILITACIÓN PARA CONDUCIR</div>', 'left:64px;top:640px;width:952px;height:120px;', t_p3, h1, 'up', 0.3, 'none', 0.1, parent='camH2', z=6)
    t_tr = t_p1 + 0.4
    el('H2_tr', '<div class="chip azul2 dos2">Transporte de pasajeros o de carga:<br><b>límite 0,25 g/l</b></div>', 'left:150px;top:800px;width:780px;height:150px;', t_tr, h1, 'up', 0.3, 'none', 0.1, parent='camH2', z=6)
    SFX.extend([(t_p1, 'pop', 0.9), (t_p2 - 0.05, 'pop', 0.7), (t_p2, 'pop', 0.9), (t_p3, 'pop', 0.9), (t_tr, 'pop', 0.7)])

    # ---------- ESCENA I: si causas un accidente (corte a escena)
    i0, i1 = S['L10'] - 0.15, S['L11'] - 0.15
    SFX.append((i0 - W_, 'whoosh', 0.9))
    cam('camI', i0, i1, [i0, i1, 1.0, 1.05, 0, 0, 0, 0], orig='300px 640px')
    el('I_bg', img('bg_calle_noche.png'), 'left:0;top:0;width:1080px;height:1060px;', i0, i1, 'none', 0.1, 'none', 0.1, parent='camI', z=1)
    el('I_car', img('auto_martin.png'), 'left:500px;top:700px;width:560px;height:262px;', i0, i1, 'none', 0.1, 'none', 0.1, parent='camI', z=4)
    el('I_ma', img('martin_preocupada.png'), char('martin_preocupada.png', 250, PIE, 860), i0, i1, 'none', 0.1, 'none', 0.1, parent='camI', z=6)
    tdet = max(ch('L10', 2) - 0.1, i0 + 2.0)
    el('I_card', f'<div class="xcard"><div class="xic">{icono("alerta")}</div><div class="xtx"><div class="xt">SI CAUSAS<br>UN ACCIDENTE</div></div></div>', 'left:110px;top:12px;width:860px;height:190px;', i0 + 0.1, tdet, 'down', 0.35, 'fade', 0.15, z=8)
    el('I_det', '<div class="xdet"><div>Con heridos: de 4 a 6 años<br><b>con muertos: hasta 8 años</b></div></div>', 'left:110px;top:12px;width:860px;height:190px;', tdet, i1, 'pop', 0.3, 'none', 0.1, z=9)
    SFX.extend([(i0 + 0.1, 'pop', 0.7), (tdet, 'sello', 0.45)])

    # ---------- ESCENA J: ¿ya te pasó? (se abre el candado del inicio): derecho a un abogado
    j0, j1 = S['L11'] - 0.15, S['L12'] - 0.15
    SFX.append((j0 - W_, 'whoosh', 0.9))
    cam('camJ', j0, j1, None, orig='1000px 520px', keys=[[j0, j1, 1.0, 1.05, 0, 0, 0, 0]])
    estudio_set('J', j0, j1, 'camJ')
    t_open = ch('L11', 1) - 0.1
    el('J_lock1', candado_card(False, vertical=True), 'left:610px;top:118px;width:390px;height:590px;', j0 + 0.05, t_open, 'pop', 0.3, 'none', 0.1, parent='camJ', z=7)
    el('J_ab', pildora(icono('abogado'), 'DERECHO A<br>UN ABOGADO', True), 'left:610px;top:118px;width:390px;height:590px;', t_open, j1, 'punch', 0.3, 'none', 0.1, parent='camJ', z=7)
    t_ds = max(ch('L11', 2) - 0.1, t_open + 0.4)
    el('J_abs', detalle('desde que<br>te detienen', 'ok'), 'left:610px;top:486px;width:390px;height:222px;', t_ds, j1, 'up', 0.28, 'none', 0.1, parent='camJ', z=8)
    SFX.extend([(j0 + 0.05, 'pop', 0.8), (t_open, 'candado', 1.0), (t_open + 0.05, 'ding', 0.35), (t_ds, 'pop', 0.7)])

    # ---------- ESCENA K: principio de oportunidad (diagrama)
    k0, k1 = S['L12'] - 0.15, S['L13'] - 0.15
    SFX.append((k0 - W_, 'whoosh', 0.9))
    el('K_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', k0, k1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camK', k0, k1, [k0, k1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 480px')
    nodos = [('K_a', 'uno', '1.ª VEZ Y SIN<br>ACCIDENTE', 'left:40px;top:110px;width:430px;height:360px;', ch('L12', 0) - 0.05),
             ('K_b', 'balanza', 'EL FISCAL PUEDE<br>APLICAR EL PRINCIPIO<br>DE OPORTUNIDAD', 'left:610px;top:110px;width:430px;height:360px;', ch('L12', 2) - 0.05),
             ('K_c', 'papeleta2', 'PAGAS UNA<br>REPARACIÓN CIVIL', 'left:40px;top:570px;width:430px;height:360px;', ch('L12', 4) - 0.05),
             ('K_d', 'check', 'PUEDES EVITAR<br>EL JUICIO', 'left:610px;top:570px;width:430px;height:360px;', ch('L12', 5) - 0.05)]
    for k, (nid, ic, tx, st, tt) in enumerate(nodos):
        if k:   # los pasos que vienen esperan como huecos grises numerados
            el(f'{nid}_h', f'<div class="hueco v"><div class="hq">{k + 1}</div><div class="hbs"><i></i><i></i></div></div>', st, k0 + 0.15, tt + 0.2, 'fade', 0.3, 'fade', 0.25, parent='camK', z=4)
        el(nid, nodo(icono(ic), tx), st, tt, k1, 'pop', 0.3, 'none', 0.1, parent='camK', z=5)
        SFX.append((tt, 'pop', 0.9))
    for k, (st, tt) in enumerate([('left:478px;top:255px;width:124px;height:70px;', ch('L12', 2) - 0.35), ('left:478px;top:715px;width:124px;height:70px;', ch('L12', 5) - 0.35)]):
        el(f'K_f{k}', f'<div class="flecha">{FLECHA}</div>', st + 'transform-origin:left center;', tt, k1, 'wipe', 0.3, 'none', 0.1, parent='camK', z=6)
        SFX.append((tt, 'whoosh', 0.4))
    el('K_ok', f'<div class="pm ok tick">{OK}</div>', 'left:960px;top:590px;width:64px;height:64px;', ch('L12', 5) + 0.2, k1, 'pop', 0.25, 'none', 0.1, parent='camK', z=7)
    SFX.append((ch('L12', 5) + 0.2, 'tick', 1.0))

    # ---------- ESCENA L: ojo, la sanción de tránsito va aparte
    l0, l1 = S['L13'] - 0.15, S['L14'] - 0.22
    SFX.append((l0 - W_, 'whoosh', 0.9))
    cam('camL', l0, l1, [l0, l1, 1.0, 1.05, 0, 0, 0, 0], orig='1000px 520px')
    estudio_set('L', l0, l1, 'camL')
    el('L_p', pildora(icono('licencia'), 'LA PAPELETA<br>VA APARTE', True), 'left:610px;top:118px;width:390px;height:590px;', l0 + 0.05, l1, 'up', 0.3, 'none', 0.1, parent='camL', z=6)
    t_ng = max(ch('L13', 1) - 0.1, l0 + 0.6)
    el('L_ps', detalle('<b>Negarte al dosaje<br>también es delito</b>', 'x'), 'left:610px;top:486px;width:390px;height:222px;', t_ng, l1, 'up', 0.28, 'none', 0.1, parent='camL', z=7)
    SFX.extend([(l0 + 0.05, 'pop', 0.9), (t_ng, 'sello', 0.45)])

    # ---------- ESCENA M: el final de la historia (familia, fuegos y taxi)
    m0, m1 = S['L14'] - 0.22, S['L15'] - 0.25
    SFX.append((m0 - W_, 'whoosh', 0.9))
    cam('camM', m0, m1, [m0, m1, 1.0, 1.04, 0, 0, 0, 0], orig='640px 640px')
    el('M_bg', img('bg_calle_fuegos.png'), 'left:0;top:0;width:1080px;height:1060px;', m0, m1, 'none', 0.1, 'none', 0.1, parent='camM', z=1)
    t_tx = ch('L14', 3) - 0.6
    el('M_taxi', img('taxi.png'), 'left:24px;top:846px;width:350px;height:164px;', t_tx, m1, 'none', 0.1, 'none', 0.1, path=[t_tx, t_tx + 0.6, -500, 0, 0, 0], parent='camM', z=4)
    el('M_ma', img('martin_feliz.png'), char('martin_feliz.png', 488, PIE, 680), m0, m1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camM', z=6)
    el('M_es', img('esposa_feliz.png'), char('esposa_feliz.png', 718, PIE, 665), m0, m1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camM', z=6)
    el('M_hi', img('hijo_feliz.png'), char('hijo_feliz.png', 912, PIE, 480), m0, m1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camM', z=6)
    el('M_lst', '<div class="lst"><div class="lsth">ESTE AÑO NUEVO, MARTÍN:</div><div class="lsti"><i></i>Brinda en familia</div><div class="lsti"><i></i>Vuelve en taxi</div></div>',
       'left:110px;top:12px;width:860px;height:188px;', m0 + 0.1, m1, 'down', 0.35, 'none', 0.1, z=8)
    for k, tt in enumerate((ch('L14', 2) - 0.05, ch('L14', 3) + 0.1)):
        el(f'M_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:145px;top:{78 + 60 * k}px;width:50px;height:50px;', tt, m1, 'pop', 0.25, 'none', 0.1, z=9)
        SFX.append((tt, 'tick', 1.0))
    SFX.append((t_tx, 'whoosh', 0.5))

    refs = [(COVER, S['L05'] - 0.18, 'Historia ilustrativa: nombres y hechos inventados'),
            (S['L05'] - 0.18, S['L06'] - 0.18, 'Art. 274 del Código Penal: más de 0,5 g/l'),
            (S['L06'] - 0.18, S['L08'] - 0.2, 'Infracción M02: 50 % de la UIT (S/ 5 500 en 2026)'),
            (S['L08'] - 0.2, S['L09'] - 0.15, 'Normas vigentes al martes 29 de diciembre de 2026'),
            (S['L09'] - 0.15, S['L10'] - 0.15, 'Art. 274 del Código Penal'),
            (S['L10'] - 0.15, S['L11'] - 0.15, 'Arts. 111 y 124 del Código Penal'),
            (S['L11'] - 0.15, S['L12'] - 0.15, 'Art. 139, inc. 14, de la Constitución'),
            (S['L12'] - 0.15, S['L13'] - 0.15, 'Art. 2 del Código Procesal Penal'),
            (S['L13'] - 0.15, S['L14'] - 0.22, 'Art. 368 del Código Penal: de 4 a 7 años'),
            (S['L14'] - 0.22, S['L15'] - 0.25, 'Historia ilustrativa'),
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
    el('N_chip1', '<div class="chip azul">Te defendemos desde el inicio</div>', 'left:150px;top:290px;width:780px;height:74px;', ch('L15', 1) - 0.1, n1, 'pop', 0.3, 'none', 0.1, z=7)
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
    SFX.extend([(S['L16'] + 4.98, 'ding', 0.4), (t_fl, 'pop', 0.7)])   # al terminar de decir el número
    el('O_cta', cta(), 'left:110px;top:292px;width:860px;height:262px;', S['L17'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', z=8)
    SFX.append((S['L17'] - 0.2, 'pop', 0.9))
    t_sig = ch('L17', 2) + 0.2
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
    return f"""<div class="lockh"><div class="lkic">{lk}</div><div class="lktx"><span>QUÉ HACER SI YA TE PASÓ</span><b>TE LO DIGO AL FINAL</b></div></div>"""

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
<div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M4 22L44 6 34 44 24 30z" fill="#25D366"/><path d="M24 30l20-24-26 20z" fill="#1A9E4B"/></svg><span>Envíalo a quien maneja en Año Nuevo</span></div></div>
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
    g = CHT['L16'][1]; sg = segmentos(f'{BASE}/voz/L16.wav')   # cada grupo de 3 dígitos se enciende cuando la voz lo dice
    wa = [g[0], S['L16'] + sg[1][0] - 0.05, S['L16'] + sg[2][0] - 0.05, S['L17'] - 0.2]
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

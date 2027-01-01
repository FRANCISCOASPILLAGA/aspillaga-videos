"""Reel 2 del viernes 1-ene-2027 — «Error que cuesta caro» con pestañas hoy / 3 días hábiles / después (familia, alimentos):
«Pagar la pensión de tu hijo en efectivo y sin recibo te puede costar S/ 6 000». Historia ilustrativa de Raúl: el juez ordenó abrir una
cuenta de ahorros solo para la pensión (art. 566 CPC); él paga en la mano y sin recibo; liquidación de pensiones e intereses (art. 568 CPC,
traslado al obligado por 3 días; días hábiles por los arts. 141 y 147); la prueba del pago es de quien dice que pagó (art. 1229 CC);
si no paga lo aprobado: copias al fiscal (art. 566-A CPC), omisión de asistencia familiar (art. 149 CP) y REDAM (Ley 28970).
Motor: el de reel_papeleta (HTML + seek(t) + Playwright), escenas nuevas. Uso: python3 build.py audio | html | preview t1,t2,... | frames [hilos]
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
GAP = {'L01': .12, 'L02': .10, 'L03': .10, 'L04': .12, 'L05': .30, 'L06': .10, 'L07': .10, 'L08': .10, 'L09': .10,
       'L10': .10, 'L11': .10, 'L12': .10, 'L13': .10, 'L14': .10, 'L15': .10, 'L16': .10, 'L17': .10, 'L18': .10}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video: pagar la pensión de tu hijo', 'Guarda este video pagar la pensión de tu hijo'),
         ('en efectivo y sin recibo te puede costar S/&nbsp;6&nbsp;000.', 'en efectivo y sin recibo te puede costar seis mil soles')],
 'L02': [('Y al final, la forma segura de pagarla.', 'Y al final la forma segura de pagarla')],
 'L03': [('Este viernes 1 de enero de 2027,', 'Este viernes primero de enero de dos mil veintisiete'),
         ('Raúl le lleva a su hijo la pensión de enero: S/&nbsp;500.', 'Raúl le lleva a su hijo la pensión de enero quinientos soles')],
 'L04': [('El juez le ordenó abrir una cuenta de ahorros para pagarla,', 'El juez le ordenó abrir una cuenta de ahorros para pagarla'),
         ('pero él prefiere darla en la mano.', 'pero él prefiere darla en la mano')],
 'L05': [('«Hay confianza».', 'Hay confianza')],
 'L06': [('Y nunca pide recibo: ese es su error.', 'Y nunca pide recibo ese es su error')],
 'L07': [('Meses después, se pide la liquidación,', 'Meses después se pide la liquidación'),
         ('y en la cuenta no hay ni un depósito.', 'y en la cuenta no hay ni un depósito')],
 'L08': [('Figuran 12 pensiones impagas:', 'Figuran doce pensiones impagas'),
         ('S/&nbsp;6&nbsp;000, más intereses.', 'seis mil soles más intereses')],
 'L09': [('Y la ley es clara: la prueba del pago', 'Y la ley es clara la prueba del pago'),
         ('le toca a quien dice que pagó.', 'le toca a quien dice que pagó')],
 'L10': [('Pero hay salida. Primero, hoy:', 'Pero hay salida Primero hoy'),
         ('no ignores la liquidación, y revísala mes por mes.', 'no ignores la liquidación y revísala mes por mes')],
 'L11': [('Segundo: tienes solo 3 días hábiles para responderla,', 'Segundo tienes solo tres días hábiles para responderla'),
         ('con tus pruebas: mensajes en que ella confirma, fotos o recibos.', 'con tus pruebas mensajes en que ella confirma fotos o recibos')],
 'L12': [('Pueden servir como prueba, y el juez las evalúa.', 'Pueden servir como prueba y el juez las evalúa')],
 'L13': [('Y tercero: si no pagas lo aprobado,', 'Y tercero si no pagas lo aprobado'),
         ('el juez puede mandar copias al fiscal', 'el juez puede mandar copias al fiscal'),
         ('por omisión de asistencia familiar:', 'por omisión de asistencia familiar'),
         ('hasta 3 años, o servicio comunitario.', 'hasta tres años o servicio comunitario')],
 'L14': [('Y te pueden inscribir en el registro de deudores alimentarios.', 'Y te pueden inscribir en el registro de deudores alimentarios'),
         ('No llegues a eso.', 'No llegues a eso')],
 'L15': [('Como te prometí, la forma segura:', 'Como te prometí la forma segura'),
         ('paga en la cuenta que ordenó el juez.', 'paga en la cuenta que ordenó el juez'),
         ('Cada depósito queda registrado.', 'Cada depósito queda registrado')],
 'L16': [('Así tu hijo recibe lo suyo, y tú puedes probarlo.', 'Así tu hijo recibe lo suyo y tú puedes probarlo')],
 'L17': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos a revisar tu liquidación.', 'te ayudamos a revisar tu liquidación')],
 'L18': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942&nbsp;437&nbsp;464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L19': [('Guarda este video, envíaselo a quien paga pensión, y síguenos.', 'Guarda este video envíaselo a quien paga pensión y síguenos')],
}
ORO = {'guarda', 'video', 'pensión', 'hijo', 'efectivo', 'recibo', 's/&nbsp;6&nbsp;000', 'final', 'segura', 'viernes', '1', 'enero', '2027',
       'raúl', 's/&nbsp;500', 'juez', 'cuenta', 'ahorros', 'mano', 'confianza', 'error', 'liquidación', 'depósito', '12', 'impagas',
       'intereses', 'ley', 'clara', 'prueba', 'pagó', 'salida', 'hoy', 'mes', '3', 'días', 'hábiles', 'pruebas', 'mensajes', 'fotos',
       'recibos', 'evalúa', 'tercero', 'aprobado', 'fiscal', 'omisión', 'asistencia', 'familiar', 'años', 'comunitario', 'registro',
       'deudores', 'alimentarios', 'prometí', 'registrado', 'probarlo', 'aspillaga', '&', 'asociados', 'whatsapp', '942&nbsp;437&nbsp;464',
       'perú', 'síguenos'}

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
FIJO = {'L17': {1: 2.72}, 'L18': {1: 1.38, 2: 4.95}}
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
                    'lg': (lambda n: 'lg xl' if n > 64 else ('lg' if n > 44 else ''))(len(disp.replace('&nbsp;', ' ').replace(' | ', ' ')))})
for k in range(len(SUB)):
    nxt = SUB[k + 1]['t0'] if k + 1 < len(SUB) else TOTAL
    SUB[k]['t1'] = round(min(nxt, max(SUB[k]['words'][-1][1] + 1.2, SUB[k]['tb'] + 0.25)), 3) if k + 1 < len(SUB) else round(E['L19'] + 0.3, 3)
    if k + 1 < len(SUB) and nxt - SUB[k]['t1'] < 0.5:
        SUB[k]['t1'] = nxt

def ch(i, k, edge=0):
    return CHT[i][k][edge]

def fr(i, k, f):
    a, b = CHT[i][k]
    return a + f * (b - a)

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
    print('audio ok; voz termina en', E['L19'])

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

ICONOS_EXTRA = {
 'familia': '<svg viewBox="0 0 120 120"><circle cx="42" cy="30" r="15" fill="#D29A70" stroke="#0F1D3A" stroke-width="4"/><path d="M20 112V72a22 22 0 0 1 44 0v40z" fill="#5E7F2E" stroke="#0F1D3A" stroke-width="4"/><circle cx="86" cy="58" r="12" fill="#E2AE86" stroke="#0F1D3A" stroke-width="4"/><path d="M71 112V88a15 15 0 0 1 30 0v24z" fill="#F2B632" stroke="#0F1D3A" stroke-width="4"/><path d="M60 88h14" stroke="#0F1D3A" stroke-width="6" stroke-linecap="round"/><path d="M104 22c-6-6-14 0-8 8l8 8 8-8c6-8-2-14-8-8z" fill="#E5484D"/></svg>',
 'corazon': '<svg viewBox="0 0 120 120"><path d="M60 104C20 76 8 52 18 34C28 16 52 18 60 36C68 18 92 16 102 34C112 52 100 76 60 104Z" fill="#E5484D" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><circle cx="40" cy="40" r="7" fill="#fff" opacity=".6"/></svg>',
 'chat': '<svg viewBox="0 0 120 120"><rect x="30" y="6" width="56" height="100" rx="10" fill="#1E293B"/><rect x="36" y="16" width="44" height="76" rx="4" fill="#E9EEF3"/><rect x="40" y="24" width="30" height="12" rx="5" fill="#FFFFFF"/><rect x="48" y="42" width="28" height="12" rx="5" fill="#CFF5DC"/><rect x="40" y="60" width="32" height="12" rx="5" fill="#FFFFFF"/><circle cx="92" cy="92" r="22" fill="#22C55E" stroke="#fff" stroke-width="4"/><path d="M82 92l7 7 13-14" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
 'comisaria': '<svg viewBox="0 0 120 120"><path d="M8 48L60 16l52 32z" fill="#1F3358" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="14" y="48" width="92" height="60" fill="#2F5D8C" stroke="#0F1D3A" stroke-width="4"/><rect x="22" y="58" width="76" height="16" rx="3" fill="#F8FAFC"/><text x="60" y="70" font-size="12" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#0F1D3A">COMISARÍA</text><rect x="50" y="80" width="20" height="28" fill="#F2C14E"/><rect x="24" y="82" width="18" height="14" fill="#DDEBF7"/><rect x="78" y="82" width="18" height="14" fill="#DDEBF7"/></svg>',
 'termometro': '<svg viewBox="0 0 120 120"><rect x="50" y="10" width="20" height="74" rx="10" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="56" y="36" width="8" height="52" rx="4" fill="#E5484D"/><circle cx="60" cy="94" r="16" fill="#E5484D" stroke="#0F1D3A" stroke-width="5"/><path d="M76 28h12M76 44h12M76 60h12" stroke="#0F1D3A" stroke-width="4" stroke-linecap="round"/></svg>',
 'bus': '<svg viewBox="0 0 120 120"><rect x="10" y="26" width="100" height="62" rx="14" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="10" y="66" width="100" height="10" fill="#17707A"/><g fill="#26406E"><rect x="20" y="36" width="16" height="20" rx="3"/><rect x="40" y="36" width="16" height="20" rx="3"/><rect x="60" y="36" width="16" height="20" rx="3"/></g><rect x="84" y="36" width="16" height="40" rx="3" fill="#9CC9E6"/><circle cx="32" cy="90" r="11" fill="#1E293B"/><circle cx="88" cy="90" r="11" fill="#1E293B"/></svg>',
 'busx': '<svg viewBox="0 0 120 120"><rect x="6" y="40" width="96" height="58" rx="14" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><rect x="6" y="78" width="96" height="9" fill="#17707A"/><g fill="#26406E"><rect x="16" y="50" width="15" height="18" rx="3"/><rect x="35" y="50" width="15" height="18" rx="3"/><rect x="54" y="50" width="15" height="18" rx="3"/></g><rect x="78" y="50" width="15" height="36" rx="3" fill="#9CC9E6"/><circle cx="28" cy="100" r="10" fill="#1E293B"/><circle cx="82" cy="100" r="10" fill="#1E293B"/><circle cx="92" cy="30" r="24" fill="#E5484D" stroke="#FFFFFF" stroke-width="4"/><path d="M82 20l20 20M102 20L82 40" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round"/></svg>',
 'endoso': '<svg viewBox="0 0 120 120"><rect x="6" y="38" width="66" height="44" rx="8" fill="#FFD24A" stroke="#0F1D3A" stroke-width="4"/><path d="M52 38v44" stroke="#0F1D3A" stroke-width="3" stroke-dasharray="5 4"/><text x="29" y="66" font-size="15" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#0F1D3A">BUS</text><path d="M76 60h16" stroke="#1A9E4B" stroke-width="7" stroke-linecap="round"/><path d="M86 50l10 10-10 10" stroke="#1A9E4B" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="106" cy="44" r="9" fill="#D29A70" stroke="#0F1D3A" stroke-width="3"/><path d="M95 78a11 11 0 0 1 22 0v8H95z" fill="#5E7F2E" stroke="#0F1D3A" stroke-width="3"/></svg>',
 'indecopi': '<svg viewBox="0 0 120 120"><path d="M8 44L60 12l52 32z" fill="#B3192B" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="14" y="44" width="92" height="56" fill="#F4F7FB" stroke="#0F1D3A" stroke-width="4"/><rect x="19" y="51" width="82" height="17" rx="3" fill="#0F1D3A"/><text x="60" y="64" font-size="12.5" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#FFFFFF">INDECOPI</text><g fill="#9AA6B8"><rect x="24" y="74" width="10" height="20"/><rect x="44" y="74" width="10" height="20"/><rect x="66" y="74" width="10" height="20"/><rect x="86" y="74" width="10" height="20"/></g><rect x="10" y="100" width="100" height="10" rx="3" fill="#0F1D3A"/></svg>',
 'reloj24': '<svg viewBox="0 0 120 120"><circle cx="60" cy="64" r="48" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="6"/><rect x="50" y="6" width="20" height="12" rx="4" fill="#0F1D3A"/><text x="60" y="84" font-size="50" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#C8453B">24</text><path d="M60 22v8M102 64h-8M18 64h8" stroke="#0F1D3A" stroke-width="5" stroke-linecap="round"/></svg>',
}


def icono2(k):
    return ICONOS_EXTRA[k] if k in ICONOS_EXTRA else icono(k)


def opc(ic, tit, sub='', small=''):
    return f'<div class="opc"><div class="oic">{icono2(ic)}</div><b>{tit}</b>' + (f'<span>{sub}</span>' if sub else '') + (f'<small>{small}</small>' if small else '') + '</div>'


def hueco_v(n):
    return f'<div class="hueco v"><div class="hq">{n}</div><div class="hbs"><i></i><i></i></div></div>'


def marco():
    return (f'<div class="marco"><img src="{IMG}/nino_feliz.png" style="height:104px;margin-right:-14px">'
            f'<img src="{IMG}/nino_feliz.png" style="height:88px"></div>')


def sentencia(hl):
    return (f'<div class="sent"><div class="sh">SENTENCIA</div><div class="ss">Régimen de visitas</div>'
            f'<div class="sl"></div><div class="sl s"></div>'
            f'<div class="srow{" on" if hl else ""}"><span>31 DIC. – 1 ENE.</span><b>CON PAPÁ</b></div>'
            f'<div class="sl"></div><div class="sl s"></div><div class="sfirma">Juzgado de Familia</div></div>')


def lock_abierto():
    return f'''<div class="lockh abierto"><div class="lkic">{LOCK_O}</div><div class="lktx"><span>COMO TE PROMETÍ:</span><b>ESTO SÍ PUEDES HACER</b></div></div>'''


TABS = [('HOY', 'te notifican'), ('3 DÍAS', 'hábiles · responde'), ('DESPUÉS', 'si no pagas')]

IC_DOC = '<svg viewBox="0 0 120 120"><path d="M26 10h50l22 22v78H26z" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M76 10v22h22" fill="#E2E8F0" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M40 52h44M40 68h44M40 84h30" stroke="#9AA6B8" stroke-width="6" stroke-linecap="round"/></svg>'
IC_RELOJ = '<svg viewBox="0 0 120 120"><circle cx="60" cy="66" r="46" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="6"/><rect x="50" y="6" width="20" height="12" rx="4" fill="#0F1D3A"/><path d="M60 66V36M60 66l20 12" stroke="#1A9E4B" stroke-width="8" stroke-linecap="round"/><circle cx="60" cy="66" r="6" fill="#0F1D3A"/></svg>'
IC_BANCO = '<svg viewBox="0 0 120 120"><path d="M10 44L60 14l50 30z" fill="#1F3358" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="16" y="44" width="88" height="10" fill="#0F1D3A"/><g fill="#9AA6B8"><rect x="24" y="58" width="12" height="36"/><rect x="46" y="58" width="12" height="36"/><rect x="68" y="58" width="12" height="36"/><rect x="88" y="58" width="12" height="36"/></g><rect x="12" y="96" width="96" height="12" rx="3" fill="#0F1D3A"/><circle cx="60" cy="32" r="7" fill="#FFD24A"/></svg>'
IC_FOTO = '<svg viewBox="0 0 120 120"><rect x="12" y="24" width="96" height="76" rx="12" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><path d="M20 90l26-30 18 18 14-14 22 26z" fill="#5F8F6B"/><circle cx="84" cy="46" r="9" fill="#FFD24A"/></svg>'
IC_RECIBO = '<svg viewBox="0 0 120 120"><path d="M28 10h64v100l-10-8-11 8-11-8-10 8-11-8-11 8z" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M40 36h40M40 52h40M40 68h26" stroke="#9AA6B8" stroke-width="6" stroke-linecap="round"/><text x="60" y="94" font-size="18" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#1A9E4B">S/</text></svg>'
IC_FOLDER = '<svg viewBox="0 0 120 120"><path d="M8 30h40l10 12h54v62H8z" fill="#F2C14E" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><rect x="24" y="52" width="72" height="40" rx="4" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="4"/><path d="M34 64h52M34 76h36" stroke="#9AA6B8" stroke-width="5" stroke-linecap="round"/></svg>'
IC_LISTA = '<svg viewBox="0 0 120 120"><rect x="18" y="10" width="84" height="100" rx="10" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5"/><g fill="#E5484D"><circle cx="38" cy="36" r="7"/><circle cx="38" cy="60" r="7"/><circle cx="38" cy="84" r="7"/></g><path d="M54 36h34M54 60h34M54 84h26" stroke="#9AA6B8" stroke-width="6" stroke-linecap="round"/></svg>'
XMINI = '<svg viewBox="0 0 40 40" width="26" height="26"><circle cx="20" cy="20" r="18" fill="#E5484D"/><path d="M13 13l14 14M27 13L13 27" stroke="#fff" stroke-width="5" stroke-linecap="round"/></svg>'
MESES = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SET', 'OCT', 'NOV', 'DIC']


def tab_html(lb, sb, est=''):
    return f'<div class="tab{(" " + est) if est else ""}"><b>{lb}</b><span>{sb}</span></div>'


def sentencia_alim():
    return ('<div class="sent"><div class="sh">SENTENCIA</div><div class="ss">Pensión de alimentos</div>'
            '<div class="srow"><span>Monto</span><b>S/&nbsp;500 al mes</b></div>'
            '<div class="srow on"><span>Pago</span><b>Cuenta de ahorros</b></div>'
            '<div class="sl"></div><div class="sl s"></div><div class="sfirma" style="font-size:23px;color:#334155;font-weight:700">Juzgado de Paz Letrado</div></div>')


def cuenta(txt_b, txt_em=''):
    em = f'<em>{txt_em}</em>' if txt_em else ''
    return (f'<div class="cuenta2"><div class="ci">{IC_BANCO}</div><div class="ct"><span>Cuenta de ahorros</span>'
            f'<b>{txt_b}</b>{em}</div></div>')


def recibo_x():
    return ('<div class="recibo"><div class="rh">RECIBO</div><div class="rln"></div><div class="rln"></div><div class="rln s"></div>'
            f'<div class="rx"><svg viewBox="0 0 100 100" width="150" height="150"><path d="M18 18l64 64M82 18L18 82" stroke="#E5484D" stroke-width="14" stroke-linecap="round"/></svg></div></div>')


def construir():
    ELS.clear(); SFX.clear(); CNTS.clear()
    fin = TOTAL
    W_ = 0.32   # el whoosh empieza antes del corte seco
    PIE = 1012
    # ---------- elementos fijos
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Historia ilustrativa · Familia</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)

    # ---------- ESCENA A: gancho (12 × S/ 500 pagados en la mano = S/ 6 000 que te pueden cobrar) + pestañas + candado
    a0, a1 = COVER, S['L03'] - 0.16
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='300px 700px')
    el('A_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_ra', img('raul_efectivo_preo.png'), char('raul_efectivo_preo.png', 300, PIE, 640), a0, a1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camA', z=6)
    el('A_q', '<div class="hook hook2"><b>EN EFECTIVO Y SIN RECIBO</b></div>', 'left:40px;top:14px;width:1000px;height:130px;', T0, S['L02'] - 0.1, 'punch', 0.35, 'fade', 0.2, z=9)
    t_p1 = T0 + 0.6; t_p2 = T0 + 1.1
    el('A_p1', '<div class="precio a"><b style="font-size:56px">12 × S/&nbsp;500</b><span>pagados en la mano</span></div>', 'left:40px;top:222px;width:450px;height:160px;', t_p1, a1, 'pop', 0.3, 'none', 0.1, z=8)
    el('A_o', '<div class="ocirc" style="font-size:50px">=</div>', 'left:500px;top:262px;width:80px;height:80px;', t_p2 - 0.25, a1, 'pop', 0.25, 'none', 0.1, z=9)
    el('A_p2', '<div class="precio r"><b id="cntA">S/&nbsp;0</b><span>que te pueden cobrar</span></div>', 'left:590px;top:222px;width:450px;height:160px;', t_p2, a1, 'pop', 0.3, 'none', 0.1, loop='beat', z=8)
    CNTS.append(['cntA', t_p2 + 0.05, t_p2 + 1.25, 6000, 'S/&nbsp;'])
    SFX.extend([(T0, 'pop', 0.8), (t_p1, 'ding', 0.35), (t_p2 - 0.25, 'pop', 0.5), (t_p2, 'sello', 0.5), (t_p2 + 1.25, 'ding', 0.3)])
    t_mt = T0 + 1.6
    el('A_mt', '<div class="minitabs"><i>HOY</i><i>3 DÍAS HÁBILES</i><i>DESPUÉS</i></div>', 'left:500px;top:404px;width:540px;height:66px;', t_mt, a1, 'up', 0.3, 'none', 0.1, z=8)
    SFX.append((t_mt, 'pop', 0.6))
    t_er = fr('L01', 1, 0.35)
    el('A_err', '<div class="sellito vivo" style="font-size:29px;letter-spacing:1px">ERROR QUE CUESTA CARO</div>', 'left:450px;top:862px;width:460px;height:88px;', t_er, a1, 'stamp', 0.3, 'none', 0.1, rot=-4, z=8)
    SFX.append((t_er, 'sello', 0.5))
    lk = ('<div class="lockh"><div class="lkic">' + LOCK_C + '</div><div class="lktx"><span>AL FINAL TE DIGO</span>'
          '<b style="font-size:42px;line-height:1.05">LA FORMA SEGURA<br>DE PAGARLA</b></div></div>')
    el('A_lock', lk, 'left:140px;top:14px;width:800px;height:190px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: viernes 1 de enero de 2027: Raúl le lleva a su hijo la pensión de enero, S/ 500
    b0, b1 = S['L03'] - 0.16, S['L04'] - 0.14
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.05, 0, 0, 0, 0], orig='540px 760px')
    el('B_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_cal', calendario('viernes 1 de enero', '2027', 'Año Nuevo'), 'left:600px;top:24px;width:440px;height:236px;', b0 + 0.3, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(b0 + 0.1, 'whoosh', 0.5), (b0 + 0.3, 'flip', 0.35)])
    el('B_ma', img('mama_recibe.png'), char('mama_recibe.png', 760, PIE, 620), b0, b1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_ni', img('nino_feliz.png'), char('nino_feliz.png', 960, PIE, 620), b0, b1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camB', z=5)
    t_ra = ch('L03', 1) - 0.05
    el('B_ra', img('raul_efectivo.png'), char('raul_efectivo.png', 280, PIE, 620), t_ra, b1, 'left', 0.4, 'none', 0.1, loop='breath', parent='camB', z=6)
    t_500 = fr('L03', 1, 0.78)
    el('B_500', '<div class="chip oro2" style="font-size:30px">PENSIÓN DE ENERO: S/&nbsp;500</div>', 'left:40px;top:60px;width:540px;height:84px;', t_500, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(t_ra, 'pop', 0.7), (t_500, 'ding', 0.4)])

    # ---------- ESCENA C: el juez le ordenó abrir una cuenta de ahorros; él prefiere darla en la mano
    c0, c1 = S['L04'] - 0.14, S['L05'] - 0.16
    SFX.append((c0 - W_, 'whoosh', 0.9))
    cam('camC', c0, c1, [c0, c1, 1.04, 1.08, 0, 0, 0, 0], orig='540px 760px')
    el('C_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=1)
    t_mano = fr('L04', 1, 0.55)
    el('C_ra1', img('raul_efectivo.png'), char('raul_efectivo.png', 280, PIE, 620), c0, t_mano, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=6)
    el('C_ra2', img('raul_da.png'), char('raul_da.png', 280, PIE, 620), t_mano, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=6)
    el('C_ma1', img('mama_recibe.png'), char('mama_recibe.png', 760, PIE, 620), c0, t_mano, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    el('C_ma2', img('mama_billetes.png'), char('mama_billetes.png', 760, PIE, 620), t_mano, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    el('C_ni', img('nino_feliz.png'), char('nino_feliz.png', 960, PIE, 620), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    t_se = fr('L04', 0, 0.12)
    el('C_sent', sentencia_alim(), 'left:40px;top:16px;width:520px;height:330px;', t_se, c1, 'pop', 0.3, 'none', 0.1, z=8)
    t_cu = fr('L04', 0, 0.62)
    el('C_cu', cuenta('Solo para la pensión'), 'left:590px;top:60px;width:450px;height:150px;', t_cu, c1, 'pop', 0.3, 'none', 0.1, z=8)
    el('C_mano', '<div class="sellito rojo" style="font-size:40px">EN LA MANO</div>', 'left:330px;top:390px;width:380px;height:96px;', t_mano + 0.1, c1, 'stamp', 0.3, 'none', 0.1, rot=-3, z=9)
    SFX.extend([(t_se, 'flip', 0.45), (t_cu, 'pop', 0.8), (t_mano, 'pop', 0.6), (t_mano + 0.1, 'sello', 0.5)])

    # ---------- ESCENA D: «Hay confianza» · nunca pide recibo: ese es su error
    d0, d1 = S['L05'] - 0.16, S['L07'] - 0.16
    SFX.append((d0 - W_, 'whoosh', 0.9))
    cam('camD', d0, d1, [d0, d1, 1.0, 1.04, 0, 0, 0, 0], orig='300px 760px')
    el('D_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=1)
    el('D_ra', img('raul_feliz.png'), char('raul_feliz.png', 300, PIE, 660), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=6)
    el('D_ma', img('mama_billetes.png'), char('mama_billetes.png', 800, PIE, 620), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=5)
    el('D_gl', '<div class="globo" style="font-size:46px">«Hay confianza».<i style="left:200px"></i></div>',
       'left:60px;top:150px;width:480px;height:150px;', S['L05'] - 0.05, d1, 'pop', 0.3, 'none', 0.1, z=8)
    t_rc = S['L06'] + 0.05
    el('D_rc', recibo_x(), 'left:620px;top:40px;width:400px;height:300px;', t_rc, d1, 'pop', 0.3, 'none', 0.1, z=8)
    el('D_rc0', '<div class="chip rojo" style="font-size:34px">RECIBOS: NINGUNO</div>', 'left:620px;top:360px;width:400px;height:76px;', t_rc + 0.35, d1, 'pop', 0.3, 'none', 0.1, z=8)
    t_er = fr('L06', 0, 0.72)
    el('D_se', '<div class="sellito vivo" style="font-size:46px">SU ERROR</div>', 'left:390px;top:830px;width:320px;height:100px;', t_er, d1, 'stamp', 0.3, 'none', 0.1, rot=-4, z=9)
    SFX.extend([(S['L05'] - 0.05, 'pop', 0.8), (t_rc, 'flip', 0.5), (t_rc + 0.35, 'pop', 0.7), (t_er, 'sello', 0.5)])

    # ---------- ESCENA E1: meses después, la liquidación: 0 depósitos · 12 pensiones impagas = S/ 6 000 + intereses
    e0, e1 = S['L07'] - 0.16, S['L09'] - 0.15
    SFX.append((e0 - W_, 'whoosh', 0.9))
    el('E_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', e0, e1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camE', e0, e1, [e0, e1, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('E_md', '<div class="chip oro2">MESES DESPUÉS</div>', 'left:40px;top:40px;width:420px;height:84px;', e0 + 0.05, e1, 'down', 0.3, 'none', 0.1, parent='camE', z=6)
    t_lq = fr('L07', 0, 0.55)
    LQX, LQY, LQW = 40, 150, 600
    el('E_lq', '<div class="liq"><div class="lh">LIQUIDACIÓN DE PENSIONES</div><div class="lgr"></div>'
       '</div>',
       f'left:{LQX}px;top:{LQY}px;width:{LQW}px;height:500px;', t_lq, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    cw = (LQW - 36 - 14) / 2
    t_12 = t_lq + 0.3
    for k, m in enumerate(MESES):
        col, row = k // 6, k % 6
        x = LQX + 18 + col * (cw + 14); y = LQY + 64 + 14 + row * 54
        tm = t_12 + 0.09 * k
        el(f'E_m{k}', f'<div class="mesx"><span>{m}</span><b>S/&nbsp;500</b>{XMINI}</div>', f'left:{x:.0f}px;top:{y}px;width:{cw:.0f}px;height:46px;',
           tm, e1, 'pop', 0.25, 'none', 0.1, parent='camE', z=6)
        if k % 3 == 0:
            SFX.append((tm, 'tick', 0.7))
    t_6 = ch('L08', 1) + 0.02
    el('E_hl', '<div class="hlrow2"></div>', f'left:{LQX + 6}px;top:{LQY + 70}px;width:{LQW - 12}px;height:{6 * 54 + 16}px;', ch('L08', 0) + 0.05, t_6, 'zoom', 0.25, 'fade', 0.2, parent='camE', z=7)
    el('E_tot', '<div class="liq" style="background:transparent;box-shadow:none"><div class="lt"><span>TOTAL</span><b id="cntE">S/&nbsp;0</b></div></div>', f'left:{LQX + 18}px;top:{LQY + 500 - 16 - 70}px;width:{LQW - 36}px;height:70px;', t_6, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=7)
    CNTS.append(['cntE', t_6 + 0.05, t_6 + 0.9, 6000, 'S/&nbsp;'])
    SFX.append((ch('L08', 0) + 0.05, 'ding', 0.3))
    SFX.append((t_6 + 1.0, 'sello', 0.45))
    t_int = fr('L08', 1, 0.62)
    el('E_int', '<div class="chip rojo" style="font-size:36px">+ INTERESES</div>', 'left:680px;top:372px;width:340px;height:80px;', t_int, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=7)
    t_cu = ch('L07', 1) + 0.05
    el('E_cu', cuenta('0 depósitos', 'S/&nbsp;0'), 'left:680px;top:150px;width:360px;height:190px;', t_cu, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=6)
    el('E_ra', img('raul_sobre.png'), char('raul_sobre.png', 860, PIE, 560), e0, e1, 'up', 0.35, 'none', 0.1, loop='breath', parent='camE', z=6)
    SFX.extend([(e0 + 0.05, 'pop', 0.7), (t_lq, 'flip', 0.5), (t_cu, 'pop', 0.8), (t_int, 'pop', 0.8)])

    # ---------- ESCENA E2: Francisco en el Estudio: art. 1229 del Código Civil (la prueba del pago)
    f0, f1 = S['L09'] - 0.15, S['L10'] - 0.15
    SFX.append((f0 - W_, 'whoosh', 0.9))
    cam('camE2', f0, f1, [f0, f1, 1.0, 1.04, 0, 0, 0, 0], orig='800px 700px')
    el('E2_bg', img('bg_estudio.png'), 'left:0;top:0;width:1080px;height:1060px;', f0, f1, 'none', 0.1, 'none', 0.1, parent='camE2', z=1)
    el('E2_fr', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 810, PIE, 740), f0, f1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camE2', z=5)
    el('E2_pl', f'<div class="placa"><img src="{LOGO}" style="width:250px"><div style="font-size:17px">Abog. Francisco Aspillaga Muñoz</div></div>',
       'left:690px;top:22px;width:330px;height:132px;', f0, f1, 'down', 0.3, 'none', 0.1, z=7)
    t_ley = fr('L09', 0, 0.3)
    el('E2_ley', '<div class="ley"><div class="lh2">CÓDIGO CIVIL · ART. 1229</div>'
       '<div class="lq">«La prueba del pago incumbe a quien pretende haberlo efectuado».</div></div>',
       'left:40px;top:150px;width:580px;height:300px;', t_ley, f1, 'pop', 0.3, 'none', 0.1, z=7)
    t_lp = ch('L09', 1) - 0.1
    el('E2_lp', '<div class="calc"><small>En palabras simples:</small><span style="font-size:38px">La prueba del pago le toca<br>a quien dice que pagó</span></div>',
       'left:40px;top:480px;width:580px;height:230px;', t_lp, f1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.extend([(f0 + 0.1, 'pop', 0.5), (t_ley, 'flip', 0.5), (t_lp, 'pop', 0.8)])

    # ---------- PESTAÑAS «hoy / 3 días hábiles / después» (formato hoy, mañana y pasado)
    g0 = S['L10'] - 0.15
    h0 = S['L11'] - 0.15
    i0 = S['L13'] - 0.15
    j0 = S['L15'] - 0.15
    k0 = S['L17'] - 0.25
    ton = [g0, h0, i0, j0]
    for i, (lb, sb) in enumerate(TABS):
        st = f'left:{40 + i * 342}px;top:236px;width:316px;height:106px;'
        if i > 0:
            el(f'tab{i}n', tab_html(lb, sb), st, g0, ton[i], 'pop', 0.3, 'none', 0.1, parent='root', z=61)
        el(f'tab{i}o', tab_html(lb, sb, 'on'), st, ton[i], ton[i + 1], 'pop' if i == 0 else 'punch', 0.3, 'none', 0.1, parent='root', z=61)
        el(f'tab{i}d', tab_html(lb, sb, 'done'), st, ton[i + 1], k0, 'none', 0.1, 'fade', 0.2, parent='root', z=61)
        SFX.append((ton[i], 'pop', 0.7 if i == 0 else 0.5))
        if i > 0:
            SFX.append((g0 + 0.12 * i, 'pop', 0.4))
        SFX.append((ton[i + 1], 'tick', 0.9))

    # ---------- ESCENA F: pestaña 1, HOY: hay salida; no ignores la liquidación y revísala mes por mes
    fF = h0
    SFX.append((g0 - W_, 'whoosh', 0.9))
    el('F_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', g0, fF, 'none', 0.1, 'none', 0.1, z=1)
    cam('camF', g0, fF, [g0, fF, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    t_ti = ch('L10', 1) - 0.05
    el('F_sal', '<div class="sellito verde" style="font-size:52px">¡HAY SALIDA!</div>', 'left:190px;top:136px;width:700px;height:110px;', g0 + 0.1, t_ti, 'stamp', 0.3, 'fade', 0.2, rot=-2, parent='camF', z=7)
    el('F_tit', f'<div class="chip verde grande3" style="font-size:40px"><span class="ic">{IC_DOC}</span>NO IGNORES LA LIQUIDACIÓN</div>', 'left:40px;top:130px;width:1000px;height:110px;', t_ti, fF, 'down', 0.25, 'none', 0.1, parent='camF', z=6)
    el('F_ls', '<div class="lst" style="padding:14px 30px"><div class="lsth">REVISA:</div><div class="lsti"><i></i>Los meses</div><div class="lsti"><i></i>Los montos</div><div class="lsti"><i></i>Los intereses</div></div>',
       'left:40px;top:270px;width:560px;height:290px;', t_ti + 0.25, fF, 'pop', 0.3, 'none', 0.1, parent='camF', z=5)
    for k, f in enumerate((0.58, 0.72, 0.86)):
        tt = fr('L10', 1, f)
        el(f'F_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:72px;top:{338 + 60 * k}px;width:50px;height:50px;', tt, fF, 'pop', 0.25, 'none', 0.1, parent='camF', z=7)
        SFX.append((tt, 'tick', 1.0))
    el('F_ra', img('raul_cel.png'), char('raul_cel.png', 820, 1040, 620), g0, fF, 'up', 0.35, 'none', 0.1, loop='breath', parent='camF', z=6)
    t_cs = fr('L10', 1, 0.62)
    el('F_cs', '<div class="consejo"><b>CONSEJO</b><span>Revísala mes por mes</span></div>', 'left:40px;top:590px;width:560px;height:150px;', t_cs, fF, 'up', 0.3, 'none', 0.1, parent='camF', z=6)
    SFX.extend([(g0 + 0.1, 'sello', 0.45), (t_ti, 'pop', 0.8), (t_ti + 0.25, 'pop', 0.7), (t_cs, 'pop', 0.6)])

    # ---------- ESCENA G: pestaña 2, 3 DÍAS HÁBILES: respóndela con tus pruebas (mensajes, fotos, recibos); el juez las evalúa
    gG = i0
    SFX.append((h0 - W_, 'whoosh', 0.9))
    el('G_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', h0, gG, 'none', 0.1, 'none', 0.1, z=1)
    cam('camG', h0, gG, [h0, gG, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('G_tit', f'<div class="chip verde grande3"><span class="ic">{IC_RELOJ}</span>RESPÓNDELA A TIEMPO</div>', 'left:140px;top:130px;width:800px;height:100px;', h0 + 0.05, gG, 'down', 0.25, 'none', 0.1, parent='camG', z=6)
    t_3d = fr('L11', 0, 0.42)
    el('G_3d', '<div class="calc"><b style="font-size:84px">3 DÍAS HÁBILES</b><small>para responder la liquidación</small></div>', 'left:40px;top:252px;width:1000px;height:170px;', t_3d, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    t_pr = ch('L11', 1) + 0.05
    el('G_pr', '<div class="prs"><div class="prsh">TUS PRUEBAS:</div></div>', 'left:40px;top:446px;width:580px;height:282px;', t_pr, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    items = [(ICONOS_EXTRA['chat'], 'Mensajes: ella confirma', 0.0), (IC_FOTO, 'Fotos', 0.74), (IC_RECIBO, 'Recibos', 0.9)]
    for k, (ic, tx, f) in enumerate(items):
        tt = fr('L11', 1, f)
        el(f'G_p{k}', f'<div class="pri"><span class="pic4">{ic}</span>{tx}</div>', f'left:66px;top:{506 + 70 * k}px;width:530px;height:70px;', tt, gG, 'left', 0.3, 'none', 0.1, parent='camG', z=6)
        SFX.append((tt, 'pop', 0.7))
    t_ps = S['L12'] - 0.05
    el('G_ps', '<div class="sellito verde" style="font-size:34px;letter-spacing:1px">PUEDEN SERVIR COMO PRUEBA</div>', 'left:40px;top:748px;width:640px;height:96px;', t_ps, gG, 'stamp2', 0.3, 'none', 0.1, rot=-2, parent='camG', z=7)
    t_ev = fr('L12', 0, 0.62)
    el('G_ev', '<div class="chip azul" style="font-size:36px">EL JUEZ LAS EVALÚA</div>', 'left:40px;top:862px;width:560px;height:76px;', t_ev, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=7)
    el('G_ra', img('raul_senala.png'), char('raul_senala.png', 840, 1040, 600), h0, gG, 'up', 0.35, 'none', 0.1, loop='breath', parent='camG', z=6)
    SFX.extend([(h0 + 0.05, 'pop', 0.8), (t_3d, 'pop', 0.9), (t_pr, 'flip', 0.4), (t_ps, 'sello', 0.5), (t_ev, 'pop', 0.8)])

    # ---------- ESCENA H: pestaña 3, DESPUÉS: si no pagas lo aprobado: fiscal (omisión), hasta 3 años o servicio comunitario, REDAM
    hH = j0
    SFX.append((i0 - W_, 'whoosh', 0.9))
    el('H_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', i0, hH, 'none', 0.1, 'none', 0.1, z=1)
    cam('camH', i0, hH, [i0, hH, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('H_tit', '<div class="chip rojo">SI NO PAGAS LO APROBADO</div>', 'left:140px;top:130px;width:800px;height:92px;', i0 + 0.05, hH, 'down', 0.25, 'none', 0.1, parent='camH', z=6)
    t_n1 = ch('L13', 1) + 0.05
    el('H_n1', f'<div class="flujo"><span class="fi">{IC_FOLDER}</span><div><b>COPIAS AL FISCAL</b><span>por omisión de asistencia familiar</span></div></div>',
       'left:40px;top:246px;width:620px;height:120px;', t_n1, hH, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_om = ch('L13', 2) + 0.05
    el('H_hl', '<div class="hlrow2"></div>', 'left:30px;top:236px;width:640px;height:140px;', t_om, ch('L13', 3), 'zoom', 0.25, 'fade', 0.2, parent='camH', z=6)
    t_pe = ch('L13', 3) + 0.05
    el('H_pe', '<div class="pena"><b>HASTA 3 AÑOS</b><span>o servicio comunitario<br>(20 a 52 jornadas)</span></div>', 'left:40px;top:382px;width:620px;height:190px;', t_pe, hH, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_rd = S['L14'] + 0.1
    el('H_rd', f'<div class="flujo"><span class="fi">{IC_LISTA}</span><div><b>REDAM</b><span>registro de deudores: 3 cuotas impagas, sucesivas o no</span></div></div>',
       'left:40px;top:588px;width:620px;height:130px;', t_rd, hH, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_cs = ch('L14', 1) - 0.05
    el('H_cs', '<div class="consejo"><b>CONSEJO</b><span>No llegues a eso</span></div>', 'left:40px;top:736px;width:620px;height:130px;', t_cs, hH, 'up', 0.3, 'none', 0.1, parent='camH', z=6)
    el('H_ra', img('raul_sobre_triste.png'), char('raul_sobre_triste.png', 860, 1040, 600), i0, hH, 'up', 0.35, 'none', 0.1, loop='breath', parent='camH', z=6)
    SFX.extend([(i0 + 0.05, 'pop', 0.8), (t_n1, 'flip', 0.5), (t_om, 'ding', 0.3), (t_pe, 'sello', 0.5), (t_rd, 'pop', 0.9), (t_cs, 'pop', 0.7)])

    # ---------- ESCENA I: como te prometí, la forma segura: en la cuenta que ordenó el juez; cada depósito queda registrado
    iI = k0
    t16 = S['L16'] - 0.1
    SFX.append((j0 - W_, 'whoosh', 0.9))
    el('I_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', j0, iI, 'none', 0.1, 'none', 0.1, z=1)
    cam('camI', j0, iI, [j0, iI, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 560px')
    lko = ('<div class="lockh abierto"><div class="lkic">' + LOCK_O + '</div><div class="lktx"><span>COMO TE PROMETÍ:</span>'
           '<b style="font-size:42px">LA FORMA SEGURA</b></div></div>')
    el('I_lk', lko, 'left:140px;top:128px;width:800px;height:170px;', j0 + 0.02, t16, 'pop', 0.35, 'fade', 0.2, parent='camI', z=6)
    t_c1 = j0 + 0.7
    el('I_c1', f'<div class="cmp no"><div class="cmpi">{XX}</div><b>EN LA MANO</b><span>sin recibo</span></div>', 'left:40px;top:330px;width:480px;height:290px;', t_c1, t16, 'pop', 0.3, 'fade', 0.2, parent='camI', z=5)
    t_c2 = ch('L15', 1) + 0.05
    el('I_c2', f'<div class="cmp si"><div class="cmpi">{OK}</div><b style="font-size:40px">EN LA CUENTA</b><span>que ordenó el juez</span></div>', 'left:560px;top:330px;width:480px;height:290px;', t_c2, t16, 'pop', 0.3, 'fade', 0.2, parent='camI', z=5)
    t_vo = ch('L15', 2) + 0.05
    el('I_vo', '<div class="vou"><div class="vouh" style="font-size:28px;letter-spacing:2px">DEPÓSITO REGISTRADO</div><div class="voum">S/&nbsp;500</div><div class="voud">Pensión de enero de 2027</div></div>',
       'left:300px;top:650px;width:480px;height:262px;', t_vo, t16, 'pop', 0.3, 'fade', 0.2, parent='camI', z=6)
    el('I_h1', '<div class="chip verde" style="font-size:40px">TU HIJO RECIBE LO SUYO</div>', 'left:140px;top:150px;width:800px;height:88px;', S['L16'] + 0.05, iI, 'pop', 0.3, 'none', 0.1, parent='camI', z=7)
    t_h2 = fr('L16', 0, 0.62)
    el('I_h2', '<div class="chip oro2" style="font-size:40px">Y TÚ PUEDES PROBARLO</div>', 'left:140px;top:256px;width:800px;height:88px;', t_h2, iI, 'pop', 0.3, 'none', 0.1, parent='camI', z=7)
    el('I_ra', img('raul_feliz.png'), char('raul_feliz.png', 420, PIE, 640), t16, iI, 'up', 0.35, 'none', 0.1, loop='breath', parent='camI', z=6)
    el('I_ni', img('nino_feliz.png'), char('nino_feliz.png', 660, PIE, 640), t16 + 0.15, iI, 'up', 0.35, 'none', 0.1, loop='breath', parent='camI', z=6)
    SFX.extend([(j0 + 0.02, 'pop', 0.8), (j0 + 0.4, 'candado', 0.9), (t_c1, 'pop', 0.7), (t_c2, 'pop', 0.9), (t_vo, 'ding', 0.4),
                (t16, 'whoosh', 0.5), (S['L16'] + 0.05, 'pop', 0.8), (t_h2, 'ding', 0.35)])

    refs = [(COVER, S['L04'] - 0.14, 'Historia ilustrativa: nombres y hechos inventados'),
            (S['L04'] - 0.14, S['L05'] - 0.16, 'Art. 566 del CPC: cuenta de ahorros solo para la pensión'),
            (S['L05'] - 0.16, S['L07'] - 0.16, 'Historia ilustrativa: nombres y hechos inventados'),
            (S['L07'] - 0.16, S['L09'] - 0.15, 'Art. 568 del CPC: liquidación de pensiones e intereses'),
            (S['L09'] - 0.15, g0, 'Art. 1229 del Código Civil: la prueba del pago'),
            (g0, h0, 'Art. 568 del CPC: traslado de la liquidación al obligado'),
            (h0, i0, 'Art. 568 del CPC (3 días) y arts. 141 y 147 (días hábiles)'),
            (i0, j0, 'Art. 566-A CPC · art. 149 Código Penal · Ley 28970'),
            (j0, k0, 'Art. 566 del CPC: la cuenta solo sirve para la pensión'),
            (k0, S['L18'] - 0.2, 'Información general; cada caso requiere evaluación')]
    for k, (a, b, tx) in enumerate(refs):
        el(f'ref{k}', f'<div class="ref">{tx}</div>', 'left:40px;top:1496px;width:1000px;height:54px;', a, b, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA N: el Estudio (los 3 abogados al decir el nombre)
    n0, n1 = k0, S['L18'] - 0.2
    SFX.append((n0 - W_, 'whoosh', 0.9))
    el('N_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1060px;', n0, fin, 'none', 0.1, 'none', 0.1, z=1)
    cam('camN', n0, n1, [n0, n1, 1.0, 1.07, 0, 0, 0, 0], z=3, orig='540px 760px')
    el('N_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:34px;width:700px;height:236px;', n0 + 0.1, fin, 'down', 0.45, 'none', 0.1, loop='breath', z=4)
    hG = 600
    el('N_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 250, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=6)
    el('N_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 830, 1012, hG), n0, n1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camN', z=5)
    el('N_chip1', '<div class="chip azul" style="font-size:36px">Te ayudamos a revisar tu liquidación</div>', 'left:110px;top:290px;width:860px;height:74px;', ch('L17', 1) - 0.1, n1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.append((ch('L17', 1) - 0.1, 'pop', 0.9))

    # ---------- ESCENA O: WhatsApp, guardar, enviar y seguir
    o0 = n1
    hH2 = 420; piesH = 1040
    cam('camO', o0, fin, [o0, fin, 1.0, 1.03, 0, 0, 0, 0], z=4, orig='540px 1000px')
    el('O_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 330, piesH, hH2), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=5)
    el('O_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, piesH, hH2), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=6)
    el('O_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 750, piesH, hH2), o0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', parent='camO', z=5)
    el('O_wa', whatsapp(), 'left:110px;top:290px;width:860px;height:322px;', o0, S['L19'] - 0.2, 'pop', 0.4, 'none', 0.1, z=8)
    t_fl = ch('L18', 2, 1) - 0.45
    el('O_peru2', f'<div class="waperu2">Atendemos en todo el Perú {bandera(44)}</div>', 'left:110px;top:540px;width:860px;height:56px;', ch('L18', 2) - 0.05, S['L19'] - 0.2, 'fade', 0.3, 'none', 0.1, z=9)
    SFX.extend([(S['L18'] + 4.75, 'ding', 0.4), (t_fl, 'pop', 0.7)])
    el('O_cta', cta(), 'left:110px;top:292px;width:860px;height:262px;', S['L19'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', z=8)
    SFX.append((S['L19'] - 0.2, 'pop', 0.9))
    t_sig = E['L19'] - 0.75
    t_tap = min(E['L19'] + 0.2, fin - 0.6)
    el('O_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:562px;width:310px;height:56px;', t_sig, t_tap, 'pop', 0.35, 'none', 0.1, loop='beat', z=9)
    el('O_tap', '<div class="tap"></div>', 'left:500px;top:550px;width:80px;height:80px;', t_tap - 0.25, t_tap + 0.35, 'zoom', 0.2, 'fade', 0.2, z=10)
    el('O_sig2', '<div class="sig on"><span>✓</span> Siguiendo</div>', 'left:385px;top:562px;width:310px;height:56px;', t_tap, fin, 'punch', 0.3, 'none', 0.1, z=9)
    t_btn = min(E['L19'] + 0.32, fin - 0.5)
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
    return f"""<div class="lockh"><div class="lkic">{lk}</div><div class="lktx"><span>LO QUE SÍ DEBES HACER</span><b>TE LO DIGO AL FINAL</b></div></div>"""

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
<div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M4 22L44 6 34 44 24 30z" fill="#25D366"/><path d="M24 30l20-24-26 20z" fill="#1A9E4B"/></svg><span>Envíaselo a quien paga pensión</span></div></div>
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
   case 'pop':op*=eo(pi*1.6);sc*=0.55+0.45*eb(pi);break;case 'stamp':op*=eo(pi*2.2);sc*=1+(1-eo(pi))*1.1;break;case 'stamp2':op*=eo(pi*2.2);sc*=1+(1-eo(pi))*0.45;break;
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
  if(key!==subKey){subKey=key;let h='';s.words.forEach((w,i)=>{const cls=(i<k?(s.oro[i]?'o':''):'f');h+=(w[0]==='|'?'<br>':'<span class="'+cls+'">'+w[0]+'</span>');});box.innerHTML='<div class="sl'+(s.lg?' '+s.lg:'')+'">'+h+'</div>';}}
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
    g = CHT['L18'][1]   # cada grupo de 3 dígitos se enciende cuando la voz lo dice (pausas medidas en voz/L16.wav: 2,71 s y 3,54 s)
    wa = [g[0], S['L18'] + 2.66, S['L18'] + 3.49, S['L19'] - 0.2]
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
        html_doc(); print('html ok', len(ELS), 'elementos; fin voz', E['L19'])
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

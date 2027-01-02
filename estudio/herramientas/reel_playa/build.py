"""Reel 3 del viernes 1-ene-2027 — «Tema del día» con pestañas hoy / mañana / si sigue (constitucional: acceso libre a las playas):
«Si en la playa te dicen que es privada y que no puedes pasar». Historia ilustrativa de Martín, Lucía y su hijo frente al vigilante
de un condominio. Base: Ley 26856, arts. 1 y 4; D. S. 050-2006-EF, arts. 3, 27, 28 y 29; Constitución, art. 2.11; Ley 31307, art. 33.7.
Motor: el de reel_pension (HTML + seek(t) + Playwright), escenas nuevas. Uso: python3 build.py audio | html | preview t1,t2,... | frames [hilos]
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
GAP = {'L01': .12, 'L02': .10, 'L03': .10, 'L04': .12, 'L05': .22, 'L06': .10, 'L07': .10, 'L08': .10, 'L09': .10,
       'L10': .10, 'L11': .10, 'L12': .10, 'L13': .10, 'L14': .10, 'L15': .10, 'L16': .10, 'L17': .10, 'L18': .10}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video: si en la playa te dicen', 'Guarda este video si en la playa te dicen'),
         ('que es privada y que no puedes pasar, escucha esto.', 'que es privada y que no puedes pasar escucha esto')],
 'L02': [('Y al final, qué hacer si te cierran el paso.', 'Y al final qué hacer si te cierran el paso')],
 'L03': [('Este viernes 1 de enero de 2027,', 'Este viernes primero de enero de dos mil veintisiete'),
         ('Martín y Lucía llevan a su hijo a la playa.', 'Martín y Lucía llevan a su hijo a la playa')],
 'L04': [('Pero frente a un condominio,', 'Pero frente a un condominio'), ('el vigilante les cierra el paso.', 'el vigilante les cierra el paso')],
 'L05': [('«Playa privada. Solo propietarios».', 'Playa privada Solo propietarios')],
 'L06': [('Muchas familias se dan media vuelta.', 'Muchas familias se dan media vuelta'), ('Pero espera:', 'Pero espera')],
 'L07': [('Porque en el Perú, las playas son bienes de uso público:', 'Porque en el Perú las playas son bienes de uso público'),
         ('no se venden, y nadie puede adueñarse de ellas.', 'no se venden y nadie puede adueñarse de ellas')],
 'L08': [('Y eso incluye una franja no menor de 50 metros,', 'Y eso incluye una franja no menor de cincuenta metros'),
         ('paralela a la línea de alta marea.', 'paralela a la línea de alta marea')],
 'L09': [('La norma es clara: el ingreso y uso', 'La norma es clara el ingreso y uso'),
         ('de las playas es libre, salvo los casos que señala la ley.', 'de las playas es libre salvo los casos que señala la ley')],
 'L10': [('Y la ley manda que, por lo menos cada 1&nbsp;000 metros,', 'Y la ley manda que por lo menos cada mil metros'),
         ('haya una vía de acceso libre a la playa.', 'haya una vía de acceso libre a la playa')],
 'L11': [('Pero hay salida. Primero, hoy: no discutas.', 'Pero hay salida Primero hoy no discutas'),
         ('Busca el acceso público, y graba lo que pasa.', 'Busca el acceso público y graba lo que pasa')],
 'L12': [('Segundo, mañana: denúncialo ante la municipalidad,', 'Segundo mañana denúncialo ante la municipalidad'),
         ('que debe garantizar el libre ingreso', 'que debe garantizar el libre ingreso'), ('y, si no hay acceso, abrirlo.', 'y si no hay acceso abrirlo')],
 'L13': [('Y avisa también a la Superintendencia', 'Y avisa también a la Superintendencia'),
         ('Nacional de Bienes Estatales y a la Capitanía de Puerto.', 'Nacional de Bienes Estatales y a la Capitanía de Puerto')],
 'L14': [('Y tercero: si te siguen cerrando el paso', 'Y tercero si te siguen cerrando el paso'),
         ('sin razón legal, puede proceder un hábeas corpus,', 'sin razón legal puede proceder un hábeas corpus'), ('por tu derecho a transitar.', 'por tu derecho a transitar')],
 'L15': [('Con tus pruebas, y con un abogado.', 'Con tus pruebas y con un abogado')],
 'L16': [('Como te prometí: calma, pruebas y denuncia.', 'Como te prometí calma pruebas y denuncia'),
         ('Porque la playa es de todos.', 'Porque la playa es de todos')],
 'L17': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos a defender tu libre tránsito.', 'te ayudamos a defender tu libre tránsito')],
 'L18': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942&nbsp;437&nbsp;464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L19': [('Guarda este video, envíaselo a quien va a la playa', 'Guarda este video envíaselo a quien va a la playa'), ('este verano, y síguenos.', 'este verano y síguenos')],
}
ORO = {'guarda', 'video', 'playa', 'privada', 'pasar', 'final', 'paso', 'viernes', '1', 'enero', '2027', 'martín', 'lucía', 'hijo',
       'condominio', 'vigilante', 'propietarios', 'vuelta', 'espera', 'perú', 'playas', 'público', 'venden', 'adueñarse', '50', 'metros',
       'marea', 'clara', 'ingreso', 'libre', 'ley', '1&nbsp;000', 'acceso', 'salida', 'hoy', 'discutas', 'graba', 'mañana', 'denúncialo',
       'municipalidad', 'garantizar', 'superintendencia', 'nacional', 'bienes', 'estatales', 'capitanía', 'puerto', 'tercero', 'hábeas',
       'corpus', 'transitar', 'razón', 'legal', 'menor', 'abrirlo', 'pruebas', 'abogado', 'prometí', 'calma', 'denuncia', 'todos', 'aspillaga', '&', 'asociados', 'tránsito',
       'whatsapp', '942&nbsp;437&nbsp;464', 'síguenos', 'verano'}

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


TABS = [('HOY', 'en la arena'), ('MAÑANA', 'denuncia'), ('PASADO', '<small style="font-size:20px">si sigue · hábeas corpus</small>')]

IC_DOC = '<svg viewBox="0 0 120 120"><path d="M26 10h50l22 22v78H26z" fill="#FFFFFF" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M76 10v22h22" fill="#E2E8F0" stroke="#0F1D3A" stroke-width="5" stroke-linejoin="round"/><path d="M40 52h44M40 68h44M40 84h30" stroke="#9AA6B8" stroke-width="6" stroke-linecap="round"/></svg>'
IC_BANCO = '<svg viewBox="0 0 120 120"><path d="M10 44L60 14l50 30z" fill="#1F3358" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="16" y="44" width="88" height="10" fill="#0F1D3A"/><g fill="#9AA6B8"><rect x="24" y="58" width="12" height="36"/><rect x="46" y="58" width="12" height="36"/><rect x="68" y="58" width="12" height="36"/><rect x="88" y="58" width="12" height="36"/></g><rect x="12" y="96" width="96" height="12" rx="3" fill="#0F1D3A"/><circle cx="60" cy="32" r="7" fill="#FFD24A"/></svg>'
IC_MUNI = '<svg viewBox="0 0 120 120"><rect x="16" y="40" width="88" height="68" fill="#F4EEE2" stroke="#0F1D3A" stroke-width="5"/><path d="M10 44L60 18l50 26z" fill="#C8453B" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="50" y="76" width="20" height="32" fill="#1F3358"/><g fill="#7EC8F2"><rect x="26" y="56" width="16" height="14"/><rect x="78" y="56" width="16" height="14"/><rect x="26" y="82" width="16" height="14"/><rect x="78" y="82" width="16" height="14"/></g><rect x="58" y="2" width="4" height="20" fill="#0F1D3A"/><rect x="62" y="2" width="22" height="12" fill="#D91023"/><rect x="69" y="2" width="7" height="12" fill="#fff"/></svg>'
IC_ANCLA = '<svg viewBox="0 0 120 120"><circle cx="60" cy="22" r="11" fill="none" stroke="#1F3358" stroke-width="7"/><path d="M60 33v70" stroke="#1F3358" stroke-width="9" stroke-linecap="round"/><path d="M38 50h44" stroke="#1F3358" stroke-width="8" stroke-linecap="round"/><path d="M18 74c4 22 22 32 42 32s38-10 42-32" fill="none" stroke="#1F3358" stroke-width="8" stroke-linecap="round"/><path d="M10 80l8-12 10 10zM110 80l-8-12-10 10z" fill="#1F3358"/></svg>'
IC_CAM = '<svg viewBox="0 0 120 120"><rect x="12" y="34" width="96" height="66" rx="14" fill="#1F3358" stroke="#0F1D3A" stroke-width="4"/><rect x="40" y="22" width="40" height="18" rx="6" fill="#1F3358"/><circle cx="60" cy="67" r="22" fill="#7EC8F2" stroke="#FFFFFF" stroke-width="6"/><circle cx="94" cy="48" r="6" fill="#E5484D"/></svg>'
XMINI = '<svg viewBox="0 0 40 40" width="26" height="26"><circle cx="20" cy="20" r="18" fill="#E5484D"/><path d="M13 13l14 14M27 13L13 27" stroke="#fff" stroke-width="5" stroke-linecap="round"/></svg>'


def tab_html(lb, sb, est=''):
    return f'<div class="tab{(" " + est) if est else ""}"><b>{lb}</b><span>{sb}</span></div>'


def cartel_privado(f1=40, f2=24):
    return ('<div style="width:100%;height:100%;background:#FFFFFF;border:7px solid #E5484D;border-radius:16px;display:flex;flex-direction:column;'
            'align-items:center;justify-content:center;box-shadow:0 10px 24px #0008;font-family:InterBlack;color:#E5484D;text-align:center">'
            f'<div style="font-size:{f1}px;line-height:1">PLAYA PRIVADA</div><div style="font-family:Poppins;font-weight:700;font-size:{f2}px;color:#0F1D3A;margin-top:6px">SOLO PROPIETARIOS</div></div>')


def perfil_playa():
    """corte de la playa: mar, línea de alta marea y la franja de 50 m sobre la arena (sin la cota, que entra aparte)"""
    olas = ''.join(f'<path d="M{x} {y} q20 -9 40 0 t40 0" stroke="#FFFFFF" stroke-width="4" fill="none" opacity=".6" stroke-linecap="round"/>' for x, y in [(30, 250), (140, 280), (60, 320), (190, 340), (100, 360)])
    return f'''<svg viewBox="0 0 1000 400" width="100%" height="100%"><defs><linearGradient id="pm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B7FB0"/><stop offset="1" stop-color="#46B7D9"/></linearGradient></defs>
<rect width="1000" height="400" rx="26" fill="#CFEAFB"/>
<path d="M0 226 H330 L330 400 H0 Z" fill="url(#pm)"/>{olas}
<path d="M330 226 Q500 204 1000 170 V400 H330 Z" fill="#F2DFB0"/>
<path d="M330 226 Q500 204 760 186 V400 H330 Z" fill="#FFD24A" opacity=".45"/>
<path d="M330 90 V400" stroke="#0F1D3A" stroke-width="5" stroke-dasharray="14 10"/>
<rect x="60" y="44" width="280" height="44" rx="10" fill="#0F1D3A"/><text x="200" y="74" font-family="Poppins" font-weight="700" font-size="22" fill="#FFFFFF" text-anchor="middle">línea de alta marea</text>
<path d="M760 120 V400" stroke="#0F1D3A" stroke-width="4" stroke-dasharray="10 10" opacity=".6"/>
<rect x="0" y="0" width="1000" height="400" rx="26" fill="none" stroke="#FFD24A" stroke-width="6"/></svg>'''


def cota_50():
    return '''<svg viewBox="0 0 1000 400" width="100%" height="100%">
<path d="M346 150 H744" stroke="#0F1D3A" stroke-width="7"/><path d="M330 150 l24 -14 v28 z M760 150 l-24 -14 v28 z" fill="#0F1D3A"/>
<rect x="440" y="62" width="210" height="104" rx="14" fill="#0F1D3A" stroke="#FFD24A" stroke-width="4"/>
<text x="545" y="114" font-family="InterBlack" font-size="46" fill="#FFD24A" text-anchor="middle">50 m</text>
<text x="545" y="148" font-family="Poppins" font-weight="700" font-size="22" fill="#FFFFFF" text-anchor="middle">como mínimo</text>
<rect x="405" y="262" width="280" height="56" rx="14" fill="#1A9E4B"/><text x="545" y="300" font-family="Poppins" font-weight="700" font-size="30" fill="#FFFFFF" text-anchor="middle">USO PÚBLICO</text></svg>'''


def costa():
    """vista desde arriba: mar, arena, condominios y dos vías de acceso libre"""
    bloques = ''
    for x0, x1 in [(0, 110), (210, 470), (530, 790), (890, 1000)]:
        bloques += f'<rect x="{x0 + 8}" y="300" width="{x1 - x0 - 16}" height="150" rx="10" fill="#F4EEE2" stroke="#B9A98C" stroke-width="4"/>'
        bloques += ''.join(f'<rect x="{xx}" y="{yy}" width="34" height="26" rx="4" fill="#9FD3EE"/>' for xx in range(x0 + 24, x1 - 40, 54) for yy in (324, 384))
    vias = ''.join(f'<rect x="{x}" y="290" width="88" height="200" fill="#6B7280"/><path d="M{x + 44} 300 V486" stroke="#FFFFFF" stroke-width="5" stroke-dasharray="16 12"/>' for x in (116, 796))
    olas = ''.join(f'<path d="M{x} {y} q24 -10 48 0 t48 0" stroke="#FFFFFF" stroke-width="4" fill="none" opacity=".6" stroke-linecap="round"/>' for x, y in [(40, 60), (300, 90), (560, 56), (820, 86), (160, 120), (680, 124)])
    return f'''<svg viewBox="0 0 1000 500" width="100%" height="100%"><defs><linearGradient id="cm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B7FB0"/><stop offset="1" stop-color="#46B7D9"/></linearGradient></defs>
<rect width="1000" height="500" rx="26" fill="#E3D2AC"/><path d="M0 26 Q0 0 26 0 H974 Q1000 0 1000 26 V160 H0 Z" fill="url(#cm)"/>{olas}
<path d="M0 150 Q250 170 500 154 T1000 160 V290 H0 Z" fill="#F2DFB0"/>{bloques}{vias}
<rect x="0" y="0" width="1000" height="500" rx="26" fill="none" stroke="#FFD24A" stroke-width="6"/></svg>'''


def cota_1000():
    return '''<svg viewBox="0 0 1000 500" width="100%" height="100%">
<path d="M176 470 H824" stroke="#FFD24A" stroke-width="8"/><path d="M160 470 l26 -16 v32 z M840 470 l-26 -16 v32 z" fill="#FFD24A"/>
<rect x="370" y="420" width="260" height="70" rx="14" fill="#0F1D3A" stroke="#FFD24A" stroke-width="4"/>
<text x="500" y="469" font-family="InterBlack" font-size="44" fill="#FFD24A" text-anchor="middle">1 000 m</text></svg>'''


def acceso_tags():
    return '''<svg viewBox="0 0 1000 500" width="100%" height="100%">
<rect x="50" y="196" width="220" height="56" rx="14" fill="#1A9E4B" stroke="#FFFFFF" stroke-width="4"/><text x="160" y="234" font-family="Poppins" font-weight="700" font-size="26" fill="#FFFFFF" text-anchor="middle">ACCESO LIBRE</text>
<rect x="730" y="196" width="220" height="56" rx="14" fill="#1A9E4B" stroke="#FFFFFF" stroke-width="4"/><text x="840" y="234" font-family="Poppins" font-weight="700" font-size="26" fill="#FFFFFF" text-anchor="middle">ACCESO LIBRE</text>
<path d="M160 252 V290 M840 252 V290" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round"/></svg>'''


def flujo_oro(ic, tit, sub):
    return (f'<div class="flujo" style="border-color:#FFD24A"><span class="fi">{ic}</span><div><b style="font-size:34px">{tit}</b>'
            f'<span>{sub}</span></div></div>')


def construir():
    ELS.clear(); SFX.clear(); CNTS.clear()
    fin = TOTAL
    W_ = 0.32   # el whoosh empieza antes del corte seco
    PIE = 1012
    # ---------- elementos fijos
    el('topbar', '<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Historia ilustrativa · Tema del día · Constitucional</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'none', 0.1, 'none', 0.1, parent='root', z=50)

    # ---------- ESCENA A: gancho («es privada, no puedes pasar» vs. uso público) + pestañas + candado
    a0, a1 = COVER, S['L03'] - 0.16
    SFX.append((0.02, 'whoosh', 0.6))
    cam('camA', a0, a1, [a0, a1, 1.0, 1.05, 0, 0, 0, 0], orig='540px 700px')
    el('A_bg', img('bg_reja.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_ma', img('martin_preocupada.png'), char('martin_preocupada.png', 250, PIE, 640), a0, a1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camA', z=6)
    el('A_vi', img('vigilante_alto.png'), char('vigilante_alto.png', 850, PIE, 620), a0, a1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camA', z=6)
    el('A_q', '<div class="hook hook2"><b>«ES PRIVADA, NO PUEDES PASAR»</b></div>', 'left:40px;top:14px;width:1000px;height:130px;', T0, S['L02'] - 0.1, 'punch', 0.35, 'fade', 0.2, z=9)
    t_p1 = T0 + 0.6; t_p2 = T0 + 1.1
    el('A_p1', '<div class="precio r"><b style="font-size:52px">«PRIVADA»</b><span>te dicen en la playa</span></div>', 'left:40px;top:222px;width:450px;height:160px;', t_p1, a1, 'pop', 0.3, 'none', 0.1, z=8)
    el('A_o', '<div class="ocirc" style="font-size:50px">≠</div>', 'left:500px;top:262px;width:80px;height:80px;', t_p2 - 0.25, a1, 'pop', 0.25, 'none', 0.1, z=9)
    el('A_p2', '<div class="precio v"><b style="font-size:48px;color:#4ADE80">USO PÚBLICO</b><span>dice la ley</span></div>', 'left:590px;top:222px;width:450px;height:160px;', t_p2, a1, 'pop', 0.3, 'none', 0.1, loop='beat', z=8)
    SFX.extend([(T0, 'pop', 0.8), (t_p1, 'sello', 0.45), (t_p2 - 0.25, 'pop', 0.5), (t_p2, 'ding', 0.4)])
    t_mt = T0 + 1.6
    el('A_mt', '<div class="minitabs" style="justify-content:flex-start"><i>HOY</i><i>MAÑANA</i><i>PASADO</i></div>', 'left:40px;top:404px;width:520px;height:66px;', t_mt, a1, 'up', 0.3, 'none', 0.1, z=8)
    SFX.append((t_mt, 'pop', 0.6))
    t_cp = fr('L01', 1, 0.2)
    el('A_cp', cartel_privado(32, 20), 'left:392px;top:560px;width:248px;height:100px;', t_cp, a1, 'pop', 0.3, 'none', 0.1, parent='camA', z=7)
    t_td = fr('L01', 1, 0.6)
    el('A_td', '<div class="sellito" style="font-size:32px;background:#FFD24A;color:#0F1D3A;border-color:#0F1D3A">TEMA DEL DÍA</div>', 'left:620px;top:394px;width:420px;height:74px;', t_td, a1, 'stamp2', 0.3, 'none', 0.1, rot=-3, z=8)
    SFX.extend([(t_cp, 'flip', 0.45), (t_td, 'sello', 0.5)])
    lk = ('<div class="lockh"><div class="lkic">' + LOCK_C + '</div><div class="lktx"><span>AL FINAL TE DIGO</span>'
          '<b style="font-size:40px;line-height:1.05">QUÉ HACER SI TE<br>CIERRAN EL PASO</b></div></div>')
    el('A_lock', lk, 'left:140px;top:14px;width:800px;height:190px;', S['L02'] - 0.1, a1, 'pop', 0.35, 'fade', 0.2, z=10)
    SFX.extend([(S['L02'] - 0.1, 'pop', 0.8), (E['L02'] + 0.05, 'candado', 0.9)])

    # ---------- ESCENA B: viernes 1 de enero de 2027: Martín y Lucía llevan a su hijo a la playa
    b0, b1 = S['L03'] - 0.16, S['L04'] - 0.14
    SFX.append((b0 - W_, 'whoosh', 0.9))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.05, 0, 0, 0, 0], orig='600px 760px')
    el('B_bg', img('bg_playa.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_cal', calendario('viernes 1 de enero', '2027', 'Año Nuevo'), 'left:600px;top:24px;width:440px;height:236px;', b0 + 0.3, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(b0 + 0.1, 'whoosh', 0.5), (b0 + 0.3, 'flip', 0.35)])
    t_fa = ch('L03', 1) - 0.05
    el('B_ma', img('martin_feliz.png'), char('martin_feliz.png', 430, PIE, 630), t_fa, b1, 'left', 0.4, 'none', 0.1, loop='breath', parent='camB', z=6)
    el('B_lu', img('lucia_feliz.png'), char('lucia_feliz.png', 660, PIE, 620), t_fa + 0.12, b1, 'left', 0.4, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_ni', img('nino_feliz.png'), char('nino_feliz.png', 870, PIE, 620), t_fa + 0.24, b1, 'left', 0.4, 'none', 0.1, loop='breath', parent='camB', z=5)
    t_ch = fr('L03', 1, 0.75)
    el('B_chip', '<div class="chip oro2" style="font-size:32px">DÍA DE PLAYA EN FAMILIA</div>', 'left:40px;top:60px;width:540px;height:84px;', t_ch, b1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(t_fa, 'pop', 0.7), (t_ch, 'ding', 0.4)])

    # ---------- ESCENA C: frente a un condominio, el vigilante les cierra el paso: «Playa privada. Solo propietarios»
    c0, c1 = S['L04'] - 0.14, S['L06'] - 0.16
    SFX.append((c0 - W_, 'whoosh', 0.9))
    cam('camC', c0, c1, [c0, c1, 1.03, 1.07, 0, 0, 0, 0], orig='600px 760px')
    el('C_bg', img('bg_reja.png'), 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=1)
    el('C_ma', img('martin_preocupada.png'), char('martin_preocupada.png', 170, PIE, 630), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=6)
    el('C_lu', img('lucia_preocupada.png'), char('lucia_preocupada.png', 360, PIE, 610), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    el('C_ni', img('nino_triste.png'), char('nino_triste.png', 520, PIE, 610), c0, c1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camC', z=5)
    t_vi = ch('L04', 1) - 0.05
    el('C_vi', img('vigilante_alto.png'), char('vigilante_alto.png', 870, PIE, 660), t_vi, c1, 'right', 0.35, 'none', 0.1, loop='breath', parent='camC', z=6)
    el('C_cp', cartel_privado(), 'left:280px;top:272px;width:320px;height:118px;', c0 + 0.2, c1, 'pop', 0.3, 'none', 0.1, parent='camC', z=7)
    el('C_se', '<div class="sellito rojo" style="font-size:36px">TE CIERRAN EL PASO</div>', 'left:40px;top:106px;width:540px;height:86px;', fr('L04', 1, 0.5), c1, 'stamp2', 0.3, 'none', 0.1, rot=-2, z=9)
    el('C_gl', '<div class="globo" style="font-size:36px">«Playa privada.<br>Solo propietarios».<i style="left:256px"></i></div>',
       'left:620px;top:270px;width:420px;height:150px;', S['L05'] - 0.05, c1, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(c0 + 0.2, 'flip', 0.45), (t_vi, 'pop', 0.7), (fr('L04', 1, 0.5), 'sello', 0.5), (S['L05'] - 0.05, 'pop', 0.8)])

    # ---------- ESCENA D: muchas familias se dan media vuelta. Pero espera:
    d0, d1 = S['L06'] - 0.16, S['L07'] - 0.16
    SFX.append((d0 - W_, 'whoosh', 0.9))
    cam('camD', d0, d1, [d0, d1, 1.0, 1.04, 0, 0, 0, 0], orig='400px 760px')
    el('D_bg', img('bg_reja.png'), 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'none', 0.1, 'none', 0.1, parent='camD', z=1)
    el('D_ma', img('martin_triste.png'), char('martin_triste.png', 220, PIE, 640), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=6)
    el('D_lu', img('lucia_triste.png'), char('lucia_triste.png', 440, PIE, 620), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=5)
    el('D_ni', img('nino_triste.png'), char('nino_triste.png', 620, PIE, 620), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=5)
    el('D_vi', img('vigilante.png'), char('vigilante.png', 900, PIE, 660), d0, d1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camD', z=5)
    el('D_mv', '<div class="chip rojo" style="font-size:40px">¿MEDIA VUELTA?</div>', 'left:40px;top:120px;width:500px;height:88px;', d0 + 0.15, d1, 'pop', 0.3, 'none', 0.1, z=8)
    t_pe = ch('L06', 1) - 0.02
    el('D_pe', '<div class="sellito verde" style="font-size:52px">¡PERO ESPERA!</div>', 'left:300px;top:250px;width:560px;height:110px;', t_pe, d1, 'stamp2', 0.3, 'none', 0.1, rot=-2, z=9)
    SFX.extend([(d0 + 0.15, 'pop', 0.7), (t_pe, 'sello', 0.55)])

    # ---------- ESCENA E1: en el Perú las playas son bienes de uso público (no se venden, nadie se adueña) + franja de 50 m
    e0, e1 = S['L07'] - 0.16, S['L09'] - 0.15
    SFX.append((e0 - W_, 'whoosh', 0.9))
    el('E_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', e0, e1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camE', e0, e1, [e0, e1, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('E_pe', '<div class="chip oro2">EN EL PERÚ</div>', 'left:40px;top:30px;width:330px;height:84px;', e0 + 0.05, e1, 'down', 0.3, 'none', 0.1, parent='camE', z=6)
    t_bu = S['L07'] + 0.3
    el('E_bu', '<div class="calc"><b style="font-size:62px">BIENES DE USO PÚBLICO</b><small style="font-size:28px">las playas del litoral</small></div>', 'left:40px;top:134px;width:1000px;height:170px;', t_bu, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    t_v1 = ch('L07', 1) + 0.03; t_v2 = fr('L07', 1, 0.5)
    el('E_v1', f'<div class="cmp si"><div class="cmpi">{OK}</div><b style="font-size:40px">NO SE VENDEN</b><span>son inalienables</span></div>', 'left:40px;top:324px;width:490px;height:230px;', t_v1, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    el('E_v2', f'<div class="cmp si"><div class="cmpi">{OK}</div><b style="font-size:40px">NADIE SE ADUEÑA</b><span>son imprescriptibles</span></div>', 'left:550px;top:324px;width:490px;height:230px;', t_v2, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    t_pf = S['L08'] + 0.05
    el('E_pf', perfil_playa(), 'left:40px;top:574px;width:1000px;height:400px;', t_pf, e1, 'pop', 0.3, 'none', 0.1, parent='camE', z=5)
    t_50 = fr('L08', 0, 0.74)
    el('E_50', cota_50(), 'left:40px;top:574px;width:1000px;height:400px;', t_50, e1, 'zoom', 0.3, 'none', 0.1, parent='camE', z=6)
    el('E_hl', '<div class="hlrow2"></div>', 'left:30px;top:124px;width:1020px;height:190px;', t_bu + 0.3, ch('L07', 1), 'zoom', 0.25, 'fade', 0.2, parent='camE', z=7)
    SFX.extend([(e0 + 0.05, 'pop', 0.7), (t_bu, 'flip', 0.5), (t_v1, 'pop', 0.8), (t_v2, 'pop', 0.8), (t_pf, 'whoosh', 0.5), (t_50, 'ding', 0.45)])

    # ---------- ESCENA E2: Francisco en el Estudio: D. S. 050-2006-EF, art. 3 (el ingreso y uso de las playas es libre)
    f0, f1 = S['L09'] - 0.15, S['L10'] - 0.15
    SFX.append((f0 - W_, 'whoosh', 0.9))
    cam('camE2', f0, f1, [f0, f1, 1.0, 1.04, 0, 0, 0, 0], orig='800px 700px')
    el('E2_bg', img('bg_estudio.png'), 'left:0;top:0;width:1080px;height:1060px;', f0, f1, 'none', 0.1, 'none', 0.1, parent='camE2', z=1)
    el('E2_fr', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 810, PIE, 740), f0, f1, 'none', 0.1, 'none', 0.1, loop='breath', parent='camE2', z=5)
    el('E2_pl', f'<div class="placa"><img src="{LOGO}" style="width:250px"><div style="font-size:17px">Abog. Francisco Aspillaga Muñoz</div></div>',
       'left:690px;top:22px;width:330px;height:132px;', f0, f1, 'down', 0.3, 'none', 0.1, z=7)
    t_ley = fr('L09', 0, 0.3)
    el('E2_ley', '<div class="ley"><div class="lh2">REGLAMENTO · ART. 3</div>'
       '<div class="lq" style="font-size:32px">«El ingreso y uso de las playas es libre, salvo en los casos expresamente señalados en la Ley».</div></div>',
       'left:40px;top:150px;width:600px;height:330px;', t_ley, f1, 'pop', 0.3, 'none', 0.1, z=7)
    t_lp = ch('L09', 1) + 0.2
    el('E2_lp', '<div class="calc"><small>En palabras simples:</small><span style="font-size:38px">Entrar y usar la playa<br>es libre</span></div>',
       'left:40px;top:506px;width:600px;height:210px;', t_lp, f1, 'pop', 0.3, 'none', 0.1, z=7)
    SFX.extend([(f0 + 0.1, 'pop', 0.5), (t_ley, 'flip', 0.5), (t_lp, 'pop', 0.8)])

    # ---------- ESCENA E3: Ley 26856, art. 4: por lo menos cada 1 000 m, una vía de acceso libre a la playa
    x0, x1 = S['L10'] - 0.15, S['L11'] - 0.15
    SFX.append((x0 - W_, 'whoosh', 0.9))
    el('X_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', x0, x1, 'none', 0.1, 'none', 0.1, z=1)
    cam('camX', x0, x1, [x0, x1, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 500px')
    el('X_ley', '<div class="chip oro2">LEY 26856 · ART. 4</div>', 'left:40px;top:30px;width:420px;height:84px;', x0 + 0.05, x1, 'down', 0.3, 'none', 0.1, parent='camX', z=6)
    el('X_co', costa(), 'left:40px;top:140px;width:1000px;height:500px;', x0 + 0.15, x1, 'pop', 0.3, 'none', 0.1, parent='camX', z=5)
    t_mil = fr('L10', 0, 0.62)
    el('X_mil', cota_1000(), 'left:40px;top:140px;width:1000px;height:500px;', t_mil, x1, 'zoom', 0.3, 'none', 0.1, parent='camX', z=6)
    t_ac = fr('L10', 1, 0.35)
    el('X_ac', acceso_tags(), 'left:40px;top:140px;width:1000px;height:500px;', t_ac, x1, 'pop', 0.3, 'none', 0.1, parent='camX', z=7)
    t_ca = fr('L10', 1, 0.7)
    el('X_ca', '<div class="calc"><b style="font-size:60px">1 ACCESO LIBRE</b><small style="font-size:28px">por lo menos cada 1&nbsp;000 metros</small></div>', 'left:140px;top:676px;width:800px;height:170px;', t_ca, x1, 'pop', 0.3, 'none', 0.1, parent='camX', z=6)
    SFX.extend([(x0 + 0.05, 'pop', 0.6), (x0 + 0.15, 'flip', 0.4), (t_mil, 'ding', 0.45), (t_ac, 'pop', 0.8), (t_ca, 'pop', 0.8)])

    # ---------- PESTAÑAS «hoy / mañana / si sigue» (formato hoy, mañana y pasado)
    g0 = S['L11'] - 0.15
    h0 = S['L12'] - 0.15
    i0 = S['L14'] - 0.15
    j0 = S['L16'] - 0.15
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

    # ---------- ESCENA F: pestaña 1, HOY: hay salida; no discutas, busca el acceso público y graba
    fF = h0
    SFX.append((g0 - W_, 'whoosh', 0.9))
    el('F_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', g0, fF, 'none', 0.1, 'none', 0.1, z=1)
    cam('camF', g0, fF, [g0, fF, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    t_ti = fr('L11', 0, 0.62)
    el('F_sal', '<div class="sellito verde" style="font-size:52px">¡HAY SALIDA!</div>', 'left:190px;top:136px;width:700px;height:110px;', g0 + 0.1, t_ti, 'stamp2', 0.3, 'fade', 0.2, rot=-2, parent='camF', z=7)
    el('F_tit', '<div class="chip verde grande3" style="font-size:46px">NO DISCUTAS</div>', 'left:140px;top:130px;width:800px;height:110px;', t_ti, fF, 'down', 0.25, 'none', 0.1, parent='camF', z=6)
    el('F_ls', '<div class="lst k" style="padding:14px 30px"><div class="lsth">HOY:</div><div class="lsti"><i></i>Calma</div><div class="lsti"><i></i>Busca el acceso público</div><div class="lsti"><i></i>Graba lo que pasa</div></div>',
       'left:40px;top:270px;width:620px;height:290px;', t_ti + 0.2, fF, 'pop', 0.3, 'none', 0.1, parent='camF', z=5)
    for k, tt in enumerate((t_ti + 0.35, fr('L11', 1, 0.2), fr('L11', 1, 0.7))):
        el(f'F_ok{k}', f'<div class="pm ok tick">{OK}</div>', f'left:72px;top:{338 + 60 * k}px;width:50px;height:50px;', tt, fF, 'pop', 0.25, 'none', 0.1, parent='camF', z=7)
        SFX.append((tt, 'tick', 1.0))
    el('F_ma', img('martin_cel.png'), char('martin_cel.png', 850, 1040, 620), g0, fF, 'up', 0.35, 'none', 0.1, loop='breath', parent='camF', z=6)
    t_cs = fr('L11', 1, 0.72)
    el('F_cs', f'<div class="consejo"><b>CONSEJO</b><span>Graba y toma fotos</span></div>', 'left:40px;top:590px;width:620px;height:140px;', t_cs, fF, 'up', 0.3, 'none', 0.1, parent='camF', z=6)
    SFX.extend([(g0 + 0.1, 'sello', 0.45), (t_ti, 'pop', 0.8), (t_ti + 0.2, 'pop', 0.7), (t_cs, 'pop', 0.6)])

    # ---------- ESCENA G: pestaña 2, MAÑANA: denúncialo ante la municipalidad; avisa a la SBN y a la Capitanía de Puerto
    gG = i0
    SFX.append((h0 - W_, 'whoosh', 0.9))
    el('G_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', h0, gG, 'none', 0.1, 'none', 0.1, z=1)
    cam('camG', h0, gG, [h0, gG, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('G_tit', f'<div class="chip verde grande3"><span class="ic">{IC_DOC}</span>DENÚNCIALO</div>', 'left:140px;top:130px;width:800px;height:100px;', h0 + 0.05, gG, 'down', 0.25, 'none', 0.1, parent='camG', z=6)
    t_mu = fr('L12', 0, 0.7)
    el('G_mu', flujo_oro(IC_MUNI, 'MUNICIPALIDAD', 'debe garantizar el libre ingreso<br>y, si falta, abrir el acceso'), 'left:40px;top:250px;width:640px;height:140px;', t_mu, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    el('G_hl', '<div class="hlrow2"></div>', 'left:30px;top:240px;width:660px;height:160px;', ch('L12', 1) + 0.05, E['L12'], 'zoom', 0.25, 'fade', 0.2, parent='camG', z=6)
    t_sb = fr('L13', 0, 0.75)
    el('G_sb', flujo_oro(IC_BANCO, 'SBN', 'Superintendencia Nacional<br>de Bienes Estatales'), 'left:40px;top:410px;width:640px;height:140px;', t_sb, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    t_ca = fr('L13', 1, 0.68)
    el('G_ca', flujo_oro(IC_ANCLA, 'CAPITANÍA DE PUERTO', 'de la DICAPI · Marina de Guerra'), 'left:40px;top:570px;width:640px;height:140px;', t_ca, gG, 'pop', 0.3, 'none', 0.1, parent='camG', z=5)
    t_cs2 = E['L13'] - 0.6
    el('G_cs', '<div class="consejo"><b>CONSEJO</b><span>Lleva tus fotos y videos</span></div>', 'left:40px;top:730px;width:640px;height:130px;', t_cs2, gG, 'up', 0.3, 'none', 0.1, parent='camG', z=6)
    el('G_ma', img('martin_denuncia.png'), char('martin_denuncia.png', 860, 1040, 610), h0, gG, 'up', 0.35, 'none', 0.1, loop='breath', parent='camG', z=6)
    SFX.extend([(h0 + 0.05, 'pop', 0.8), (t_mu, 'flip', 0.5), (t_sb, 'pop', 0.8), (t_ca, 'pop', 0.8), (t_cs2, 'pop', 0.6)])

    # ---------- ESCENA H: pestaña 3, SI SIGUE: puede proceder un hábeas corpus (derecho a transitar); con pruebas y abogado
    hH = j0
    SFX.append((i0 - W_, 'whoosh', 0.9))
    el('H_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', i0, hH, 'none', 0.1, 'none', 0.1, z=1)
    cam('camH', i0, hH, [i0, hH, 1.0, 1.03, 0, 0, 0, 0], z=2, orig='540px 560px')
    el('H_tit', '<div class="chip rojo" style="font-size:38px">SI TE SIGUEN CERRANDO EL PASO</div>', 'left:90px;top:130px;width:900px;height:92px;', i0 + 0.05, hH, 'down', 0.25, 'none', 0.1, parent='camH', z=6)
    t_hc = fr('L14', 1, 0.66)
    el('H_hc', '<div class="pena"><b>HÁBEAS CORPUS</b><span style="font-weight:700;font-size:30px">protege tu derecho a transitar<br><small style="font-weight:500;font-size:24px;color:#4A5568">Constitución, arts. 2.11 y 200.1</small></span></div>',
       'left:40px;top:250px;width:660px;height:230px;', t_hc, hH, 'pop', 0.3, 'none', 0.1, parent='camH', z=5)
    t_pp = fr('L14', 1, 0.3)
    el('H_pp', '<div class="chip azul" style="font-size:32px">SIN RAZÓN LEGAL: PUEDE PROCEDER</div>', 'left:40px;top:500px;width:660px;height:80px;', t_pp, hH, 'pop', 0.3, 'none', 0.1, parent='camH', z=6)
    t_tr = ch('L14', 2) + 0.05
    el('H_hl', '<div class="hlrow2"></div>', 'left:30px;top:240px;width:680px;height:250px;', t_tr, E['L14'], 'zoom', 0.25, 'fade', 0.2, parent='camH', z=6)
    t_cs3 = S['L15'] + 0.02
    el('H_cs', '<div class="consejo"><b>CONSEJO</b><span>Con tus pruebas<br>y con un abogado</span></div>', 'left:40px;top:606px;width:660px;height:150px;', t_cs3, hH, 'up', 0.3, 'none', 0.1, parent='camH', z=6)
    el('H_ma', img('martin_senala.png'), char('martin_senala.png', 870, 1040, 600), i0, hH, 'up', 0.35, 'none', 0.1, loop='breath', parent='camH', z=6)
    SFX.extend([(i0 + 0.05, 'pop', 0.8), (t_hc, 'sello', 0.5), (t_pp, 'pop', 0.8), (t_tr, 'ding', 0.3), (t_cs3, 'pop', 0.7)])

    # ---------- ESCENA I: como te prometí: calma, pruebas y denuncia. Porque la playa es de todos
    iI = k0
    t16 = ch('L16', 1) - 0.08
    SFX.append((j0 - W_, 'whoosh', 0.9))
    el('I_bgx', '<div class="diagbg"></div>', 'left:0;top:0;width:1080px;height:1060px;', j0, t16, 'none', 0.1, 'none', 0.1, z=1)
    cam('camI', j0, t16, [j0, t16, 1.0, 1.04, 0, 0, 0, 0], z=2, orig='540px 560px')
    lko = ('<div class="lockh abierto"><div class="lkic">' + LOCK_O + '</div><div class="lktx"><span>COMO TE PROMETÍ:</span>'
           '<b style="font-size:34px;line-height:1.08">QUÉ HACER SI TE<br>CIERRAN EL PASO</b></div></div>')
    el('I_lk', lko, 'left:140px;top:128px;width:800px;height:180px;', j0 + 0.02, t16, 'pop', 0.35, 'fade', 0.2, parent='camI', z=6)
    for k, (tx, f) in enumerate((('CALMA', 0.46), ('PRUEBAS', 0.64), ('DENUNCIA', 0.82))):
        tt = fr('L16', 0, f)
        el(f'I_c{k}', f'<div class="cmp si"><div class="cmpi">{OK}</div><b style="font-size:40px">{tx}</b></div>', f'left:{40 + k * 340}px;top:360px;width:320px;height:250px;', tt, t16, 'pop', 0.22, 'fade', 0.2, parent='camI', z=5)
        SFX.append((tt, 'pop', 0.8))
    cam('camI2', t16, iI, [t16, iI, 1.0, 1.05, 0, 0, 0, 0], orig='540px 760px')
    el('I_bg', img('bg_playa.png'), 'left:0;top:0;width:1080px;height:1060px;', t16, iI, 'none', 0.1, 'none', 0.1, parent='camI2', z=1)
    el('I_ma', img('martin_feliz.png'), char('martin_feliz.png', 400, PIE, 630), t16, iI, 'up', 0.35, 'none', 0.1, loop='breath', parent='camI2', z=6)
    el('I_lu', img('lucia_feliz.png'), char('lucia_feliz.png', 630, PIE, 620), t16 + 0.1, iI, 'up', 0.35, 'none', 0.1, loop='breath', parent='camI2', z=5)
    el('I_ni', img('nino_feliz.png'), char('nino_feliz.png', 850, PIE, 620), t16 + 0.2, iI, 'up', 0.35, 'none', 0.1, loop='breath', parent='camI2', z=5)
    el('I_td', '<div class="chip verde" style="font-size:44px">LA PLAYA ES DE TODOS</div>', 'left:140px;top:130px;width:800px;height:96px;', t16 + 0.15, iI, 'pop', 0.3, 'none', 0.1, z=8)
    SFX.extend([(j0 + 0.02, 'pop', 0.8), (j0 + 0.4, 'candado', 0.9), (t16, 'whoosh', 0.5), (t16 + 0.15, 'ding', 0.4)])

    refs = [(COVER, e0, 'Historia ilustrativa: nombres y hechos inventados'),
            (e0, S['L09'] + 0.08, 'Ley 26856, art. 1: las playas, bienes de uso público'),
            (S['L09'] + 0.08, x0, 'D. S. 050-2006-EF (reglamento de la Ley 26856), art. 3'),
            (x0, g0, 'Ley 26856, art. 4: vías de acceso a la playa'),
            (g0, h0, 'D. S. 050-2006-EF, art. 3: el ingreso es libre'),
            (h0, i0, 'D. S. 050-2006-EF, arts. 27, 28 y 29'),
            (i0, j0, 'Constitución, arts. 2.11 y 200.1 · Ley 31307, art. 33'),
            (j0, k0, 'Ley 26856 y su reglamento (D. S. 050-2006-EF)'),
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
    el('N_chip1', '<div class="chip azul" style="font-size:36px">Te ayudamos a defender tu libre tránsito</div>', 'left:90px;top:290px;width:900px;height:74px;', ch('L17', 1) - 0.1, n1, 'pop', 0.3, 'none', 0.1, z=7)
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
    hl = 'width:100%;height:100%;border:6px solid #FFD24A;border-radius:22px;box-shadow:0 0 26px #FFD24A'
    el('O_hg', f'<div style="{hl}"></div>', 'left:190px;top:404px;width:245px;height:96px;', S['L19'] + 0.35, S['L19'] + 1.75, 'zoom', 0.2, 'fade', 0.2, loop='pulse', z=9)
    el('O_he', f'<div style="{hl}"></div>', 'left:448px;top:404px;width:460px;height:96px;', S['L19'] + 1.75, fr('L19', 1, 0.5), 'zoom', 0.2, 'fade', 0.2, loop='pulse', z=9)
    SFX.extend([(S['L19'] + 0.35, 'pop', 0.5), (S['L19'] + 1.75, 'pop', 0.5)])
    t_sig = fr('L19', 1, 0.5)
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
<div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M4 22L44 6 34 44 24 30z" fill="#25D366"/><path d="M24 30l20-24-26 20z" fill="#1A9E4B"/></svg><span>Envíaselo a quien va a la playa</span></div></div>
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

"""Reel 2 del 28-dic-2026 — «Error que cuesta caro»: viaje de menores sin permiso (Familia).
Genera: audio final (voz + música + efectos), HTML con seek(t), portada y cuadros.
Uso: python3 build.py audio | html | preview t1,t2,... | frames | video | portada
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
GAP = {'L01': .35, 'L02': .25, 'L03': .35, 'L04': .25, 'L05': .30, 'L06': .35, 'L07': .25, 'L08': .30, 'L09': .30,
       'L10': .30, 'L11': .30, 'L12': .30, 'L13': .30, 'L14': .35, 'L15': .35, 'L16': .30, 'L17': .30}
S, E = {}, {}
t = T0
for ln in L:
    i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAP.get(i, 0)

# ---------------------------------------------------------------- subtítulos (pantalla, voz)
CH = {
 'L01': [('Guarda este video:', 'Guarda este video'), ('este error le costó', 'este error le costó'), ('S/ 2 400', 'dos mil cuatrocientos soles'), ('a una mamá en el aeropuerto.', 'a una mamá en el aeropuerto')],
 'L02': [('Compró dos pasajes', 'Compró dos pasajes'), ('para pasar Año Nuevo', 'para pasar Año Nuevo'), ('en Chile con su hijo:', 'en Chile con su hijo'), ('S/ 1 200 cada uno.', 'mil doscientos soles cada uno')],
 'L03': [('La mamá pensaba:', 'La mamá pensaba'), ('«Tengo la tenencia,', 'tengo la tenencia'), ('no necesito', 'no necesito'), ('el permiso del papá».', 'el permiso del papá')],
 'L04': [('Pero Migraciones', 'Pero Migraciones'), ('le pidió la autorización', 'le pidió la autorización'), ('notarial del papá,', 'notarial del papá'), ('y no la tenía.', 'y no la tenía')],
 'L05': [('Su hijo no pudo', 'Su hijo no pudo'), ('salir del país.', 'salir del país'), ('El vuelo se fue', 'El vuelo se fue'), ('sin ellos.', 'sin ellos')],
 'L06': [('S/ 2 400,', 'dos mil cuatrocientos soles'), ('perdidos en una noche.', 'perdidos en una noche')],
 'L07': [('¿Viajas con tus hijos', 'Viajas con tus hijos'), ('estas fiestas?', 'estas fiestas'), ('Esto dice la ley.', 'Esto dice la ley')],
 'L08': [('Si tu hijo viaja', 'Si tu hijo viaja'), ('al extranjero', 'al extranjero'), ('con uno solo de sus padres,', 'con uno solo de sus padres'), ('necesita la autorización', 'necesita la autorización'), ('notarial del otro.', 'notarial del otro')],
 'L09': [('Si viaja con un tercero,', 'Si viaja con un tercero'), ('o sin compañía,', 'o sin compañía'), ('necesita la de ambos.', 'necesita la de ambos')],
 'L10': [('Y ojo:', 'Y ojo'), ('tener la tenencia', 'tener la tenencia'), ('no reemplaza ese permiso.', 'no reemplaza ese permiso')],
 'L11': [('Dentro del Perú,', 'Dentro del Perú'), ('si no viaja con sus padres,', 'si no viaja con sus padres'), ('basta el permiso notarial', 'basta el permiso notarial'), ('de uno de ellos.', 'de uno de ellos')],
 'L12': [('Para salir del país,', 'Para salir del país'), ('el permiso notarial vale', 'el permiso notarial vale'), ('90 días calendario,', 'noventa días calendario'), ('para un solo viaje.', 'para un solo viaje')],
 'L13': [('¿El papá no quiere firmar,', 'El papá no quiere firmar'), ('o no lo ubicas?', 'o no lo ubicas'), ('Se pide la autorización', 'Se pide la autorización'), ('del juez.', 'del juez')],
 'L14': [('Revisa el permiso', 'Revisa el permiso'), ('antes de comprar los pasajes.', 'antes de comprar los pasajes')],
 'L15': [('Ella aprendió:', 'Ella aprendió'), ('un año después,', 'un año después'), ('con la autorización en regla,', 'con la autorización en regla'), ('recibieron juntos', 'recibieron juntos'), ('el Año Nuevo en Chile.', 'el Año Nuevo en Chile')],
 'L16': [('En el Estudio Jurídico | Aspillaga & Asociados', 'En el Estudio Jurídico Aspíllaga y Asociados'), ('te ayudamos con el permiso', 'te ayudamos con el permiso'), ('o con la autorización del juez.', 'o con la autorización del juez')],
 'L17': [('Escríbenos por WhatsApp', 'Escríbenos por WhatsApp'), ('al 942 437 464.', 'al nueve cuatro dos cuatro tres siete cuatro seis cuatro'), ('Atendemos en todo el Perú.', 'Atendemos en todo el Perú')],
 'L18': [('Guarda este video,', 'Guarda este video'), ('envíaselo a quien', 'envíaselo a quien'), ('viaja con sus hijos', 'viaja con sus hijos'), ('y síguenos.', 'y síguenos')],
}
ORO = {'síguenos.', 'fiestas?', 'país,', 'regla,', 'guarda', 'video:', 'video', 's/', '2', '400', '400,', '1', '200', 'tenencia,', 'tenencia', 'migraciones', 'notarial', 'ambos.', 'perú,', 'perú.', 'perú', '90', 'juez.', 'antes', 'whatsapp', '942', '437', '464.', 'aspillaga', '&', 'asociados', 'perdidos', 'calendario,', 'solo', 'judicial.'}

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

SUB = []   # {t0,t1,words:[(w,t)],oro:[bool]}
CHT = {}   # tiempos de cada trozo: CHT[id][k] = (t0,t1)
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
    SUB[k]['t1'] = round(min(nxt, SUB[k]['words'][-1][1] + 1.2), 3) if k + 1 < len(SUB) else TOTAL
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
    # Am F C G (historia) → C G Am F (solución)
    A = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    B = [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    cambio = S['L07'] - 0.3
    t = 0.0; k = 0; dur = 2.4
    while t < TOTAL:
        prog = A if t < cambio else B
        ch_ = prog[k % 4]
        seg = pad([nota(m) for m in ch_], dur + 0.5)
        i0 = int(t * SR); i1 = min(n, i0 + len(seg)); o[i0:i1] += 0.55 * seg[:i1 - i0]
        bass = pad([nota(ch_[0] - 12)], dur + 0.3); i1 = min(n, i0 + len(bass)); o[i0:i1] += 0.35 * bass[:i1 - i0]
        arp = [ch_[0] + 12, ch_[1] + 12, ch_[2] + 12, ch_[1] + 12]
        for j in range(8):
            tt = t + j * dur / 8
            if tt >= TOTAL:
                break
            p = pluck(nota(arp[j % 4]))
            i0b = int(tt * SR); i1b = min(n, i0b + len(p)); o[i0b:i1b] += 0.16 * p[:i1b - i0b]
        t += dur; k += 1
    # suavizado
    o = np.convolve(o, np.ones(6) / 6, mode='same').astype(np.float32)
    fi = int(0.6 * SR); o[:fi] *= np.linspace(0, 1, fi); fo = int(1.4 * SR); o[-fo:] *= np.linspace(1, 0, fo)
    return o / (np.abs(o).max() + 1e-9)

rng = np.random.default_rng(7)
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

def fx_despegue(d=2.6):
    n = int(d * SR); t = np.arange(n) / SR
    x = ruido(n); X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-((fr - 300) / 400) ** 2); x = np.fft.irfft(X, n).astype(np.float32)
    e = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 1.2)
    return x / (np.abs(x).max() + 1e-9) * e * 0.35

SFX = []   # (t, tipo)

def audio():
    n = int(TOTAL * SR)
    voz = np.zeros(n, dtype=np.float32)
    for ln in L:
        a, sr = sf.read(f"{BASE}/voz/{ln['id']}.wav", dtype='float32'); assert sr == SR
        i0 = int(S[ln['id']] * SR); voz[i0:i0 + len(a)] += a[:n - i0]
    m = musica()
    # ducking según la envolvente de la voz
    env = np.abs(voz); k = int(0.12 * SR)
    env = np.convolve(env, np.ones(k) / k, mode='same'); env = env / (env.max() + 1e-9)
    env = np.clip(env * 4, 0, 1)
    env = np.convolve(env, np.ones(int(0.25 * SR)) / int(0.25 * SR), mode='same')
    gm = 0.16 - 0.10 * env
    fx = np.zeros(n, dtype=np.float32)
    lib = {'whoosh': fx_whoosh, 'pop': fx_pop, 'ding': fx_ding, 'sello': fx_sello, 'flip': fx_flip, 'despegue': fx_despegue}
    for ev in SFX:
        tt, tipo = ev[0], ev[1]; gain = ev[2] if len(ev) > 2 else 1.0
        s = lib[tipo]() * gain; i0 = int(tt * SR); i1 = min(n, i0 + len(s)); fx[i0:i1] += s[:i1 - i0]
    mix = voz * 1.0 + m * gm + fx * 0.55
    mix /= max(1e-9, np.abs(mix).max()) / 0.9
    sf.write(f'{BASE}/mezcla_raw.wav', mix, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{BASE}/mezcla_raw.wav', '-af', 'alimiter=limit=0.7:level=false:attack=2:release=60,loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', f'{BASE}/mezcla.wav'], check=True)
    print('audio ok; voz termina en', E['L18'])

# ---------------------------------------------------------------- HTML
ELS = []   # elementos con línea de tiempo

def el(id_, html_, style, tin, tout, ain='fade', din=0.35, aout='fade', dout=0.25, loop=None, kb=None, path=None, rot=0, z=1, parent='stage', cls=''):
    ELS.append(dict(id=id_, html=html_, style=style, tin=round(tin, 3), tout=round(tout, 3), ain=ain, din=din, aout=aout, dout=dout,
                    loop=loop, kb=kb, path=path, rot=rot, z=z, parent=parent, cls=cls))

def cam(id_, tin, tout, kb, z=1, orig=None):
    o = f'transform-origin:{orig};' if orig else ''
    el(id_, '__HIJOS__', 'left:0;top:0;width:1080px;height:1060px;' + o, tin, tout, 'fade', 0.25, 'fade', 0.2, kb=kb, z=z)

def mull():
    o = '<div style="position:absolute;left:0;top:26px;width:1080px;height:16px;background:#3C4A5D"></div>'
    o += '<div style="position:absolute;left:0;top:460px;width:1080px;height:14px;background:#3C4A5D"></div>'
    for x in range(170, 1080, 180):
        o += f'<div style="position:absolute;left:{x}px;top:36px;width:14px;height:430px;background:#46566B"></div>'
    return o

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

def construir():
    ELS.clear(); SFX.clear()
    fin = TOTAL
    # ---------- elementos fijos
    el('topbar', f'<div class="tb1">GUARDA ESTE VIDEO</div><div class="tb2">Viajar con tus hijos: el permiso que no puede faltar</div>',
       'left:0;top:0;width:1080px;height:230px;', COVER, fin, 'down', 0.4, 'none', 0.1, parent='root', z=50)
    el('banda', '<div class="banda"></div>', 'left:0;top:1556px;width:1080px;height:364px;', 0, fin, 'none', 0.1, 'none', 0.1, parent='root', z=49)
    el('marca', f'<div class="mk"><img src="{LOGO}" class="mklogo"><div class="mktx"><b>WhatsApp 942&nbsp;437&nbsp;464</b><span>Atendemos en todo el Perú {bandera(34)}</span></div></div>',
       'left:0;top:1572px;width:1080px;height:96px;', COVER, fin, 'fade', 0.5, 'none', 0.1, parent='root', z=50)
    el('ilus1', '<div class="ref">Historia ilustrativa</div>', 'left:40px;top:1496px;width:1000px;height:54px;', COVER, S['L07'] - 0.2, 'fade', 0.4, 'fade', 0.2, parent='root', z=40)
    el('ilus2', '<div class="ref">Historia ilustrativa</div>', 'left:40px;top:1496px;width:1000px;height:54px;', S['L15'] - 0.25, S['L16'] - 0.25, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA A: gancho (se muestra desde el inicio lo que van a ver)
    a0, a1 = COVER, S['L02'] - 0.18
    cam('camA', a0, a1, [4.0, a1, 1.0, 1.15, 0, 0, 0, 0], orig='235px 300px')
    el('A_bg', img('bg_aeropuerto_noche.png'), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=1)
    el('A_avion', img('avion.png'), 'left:560px;top:270px;width:360px;height:123px;', a0, a1, 'none', 0.1, 'none', 0.1, path=[a0, a1 + 1.5, 0, 0, 640, -260], parent='camA', z=2)
    el('A_vidrio', mull(), 'left:0;top:0;width:1080px;height:1060px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=3)
    el('A_func', img('funcionario.png'), char('funcionario.png', 845, 1085), a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=5)
    el('A_mostrador', mostrador(), 'left:590px;top:650px;width:500px;height:420px;', a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=6)
    el('A_mama', img('mama_triste.png'), char('mama_triste.png', 235, 1012), a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=7)
    el('A_nino', img('nino_triste.png'), char('nino_triste.png', 470, 1018), a0, a1, 'none', 0.1, 'none', 0.1, parent='camA', z=7)
    MONTO = '<div class="montobox"><div class="monto">S/&nbsp;2&nbsp;400</div><div class="cinta">PERDIDOS EN EL AEROPUERTO</div></div>'
    t_m2 = ch('L01', 2) - 0.05
    el('A_monto', MONTO, 'left:160px;top:10px;width:760px;height:196px;', T0, t_m2, 'pop', 0.35, 'none', 0.1, z=9)
    el('A_monto2', MONTO, 'left:160px;top:10px;width:760px;height:196px;', t_m2, a1, 'punch', 0.3, 'fade', 0.2, z=9)
    SFX.extend([(T0, 'whoosh', 0.8), (T0 + 0.1, 'sello', 0.35), (t_m2, 'sello', 0.35)])

    # ---------- ESCENA B: en casa
    b0, b1 = S['L02'] - 0.18, S['L04'] - 0.2
    SFX.append((b0, 'whoosh', 1.0))
    cam('camB', b0, b1, [b0, b1, 1.0, 1.02, 0, 0, 0, 0])
    el('B_bg', img('bg_casa.png'), 'left:0;top:0;width:1080px;height:1060px;', b0, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=1)
    el('B_mama', img('mama_feliz.png'), char('mama_feliz.png', 300, 1005), b0, b1, 'left', 0.45, 'none', 0.1, loop='breath', parent='camB', z=5)
    el('B_nino', img('nino_feliz.png'), char('nino_feliz.png', 590, 1012), b0, S['L03'] - 0.1, 'right', 0.45, 'none', 0.1, loop='bounce', parent='camB', z=5)
    el('B_nino2', img('nino_feliz.png'), char('nino_feliz.png', 590, 1012), S['L03'] - 0.1, b1, 'none', 0.1, 'none', 0.1, parent='camB', z=5)
    el('B_maleta1', img('maleta_roja.png'), 'left:780px;top:768px;width:160px;height:224px;', ch('L02', 0) + 0.2, b1, 'pop', 0.35, 'none', 0.1, parent='camB', z=4)
    el('B_maleta2', img('maleta_amarilla.png'), 'left:910px;top:808px;width:130px;height:182px;', ch('L02', 0) + 0.5, b1, 'pop', 0.35, 'none', 0.1, parent='camB', z=4)
    SFX.extend([(ch('L02', 0) + 0.2, 'pop', 1.0), (ch('L02', 0) + 0.5, 'pop', 1.0)])
    el('B_tel', telefono(), 'left:600px;top:30px;width:420px;height:400px;', ch('L02', 1) - 0.1, S['L03'] - 0.15, 'up', 0.4, 'fade', 0.2, z=8)
    SFX.append((ch('L02', 1) - 0.1, 'pop', 1.0))
    el('B_precio', '<div class="chip oro">S/ 1 200 cada uno</div>', 'left:630px;top:330px;width:360px;height:76px;', ch('L02', 3) - 0.1, S['L03'] - 0.15, 'pop', 0.3, 'fade', 0.2, z=9)
    SFX.append((ch('L02', 3) - 0.1, 'pop', 1.0))
    el('B_nube', nube('Tengo la tenencia…<br>no necesito el permiso<br>del papá'), 'left:40px;top:12px;width:620px;height:280px;', S['L03'] - 0.05, b1, 'pop', 0.4, 'fade', 0.2, z=9)
    SFX.append((S['L03'] - 0.05, 'pop', 1.0))
    el('B_seguro', '<div class="seguro">¿SEGURO?</div>', 'left:700px;top:70px;width:230px;height:78px;', ch('L03', 2) - 0.05, b1, 'pop', 0.3, 'fade', 0.2, rot=-6, z=10)
    SFX.append((ch('L03', 2) - 0.05, 'pop', 0.9))

    # ---------- ESCENA C: Migraciones
    c0, c1 = S['L04'] - 0.2, S['L06'] - 0.18
    SFX.append((c0, 'whoosh', 1.0))
    cam('camC', c0, c1, [c0, c1, 1.0, 1.03, 0, 0, 0, 0])
    el('C_bg', img('bg_aeropuerto_noche.png'), 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=1)
    t_vuelo = ch('L05', 2) - 0.2
    el('C_avion', img('avion.png'), 'left:560px;top:300px;width:360px;height:123px;', c0, c1, 'none', 0.1, 'none', 0.1, path=[t_vuelo, t_vuelo + 2.4, 0, 0, 560, -230], parent='camC', z=2)
    SFX.append((t_vuelo, 'despegue', 1.0))
    el('C_vidrio', mull(), 'left:0;top:0;width:1080px;height:1060px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=3)
    t_flip = S['L05'] + 0.5
    el('C_tablero1', tablero('embarcando'), 'left:30px;top:26px;width:510px;height:196px;', c0, t_flip + 0.15, 'none', 0.1, 'fold', 0.15, parent='camC', z=4)
    el('C_tablero2', tablero('cerrado'), 'left:30px;top:26px;width:510px;height:196px;', t_flip + 0.15, c1, 'unfold', 0.18, 'none', 0.1, parent='camC', z=4)
    SFX.append((t_flip, 'flip', 1.0))
    el('C_func', img('funcionario.png'), char('funcionario.png', 845, 1085), c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=5)
    el('C_mostrador', mostrador(), 'left:590px;top:650px;width:500px;height:420px;', c0, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=6)
    el('C_globo', globo('¿Autorización notarial<br>del papá?'), 'left:560px;top:30px;width:500px;height:190px;', ch('L04', 1) - 0.15, ch('L04', 3) - 0.1, 'pop', 0.35, 'fade', 0.2, parent='camC', z=9)
    SFX.append((ch('L04', 1) - 0.15, 'pop', 1.0))
    el('C_falta', '<div class="falta"><div class="fdoc"><div class="dl"></div><div class="dl"></div><div class="dl s"></div><div class="fx">' + XSVG + '</div></div><div class="ftx"><span>AUTORIZACIÓN NOTARIAL DEL PADRE</span><b>NO LA TENÍA</b></div></div>', 'left:560px;top:22px;width:500px;height:200px;', ch('L04', 3) - 0.1, c1, 'pop', 0.3, 'none', 0.1, parent='camC', z=9)
    SFX.append((ch('L04', 3) - 0.1, 'sello', 0.5))
    el('C_mama1', img('mama_preocupada.png'), char('mama_preocupada.png', 235, 1012), c0, S['L05'], 'left', 0.4, 'none', 0.1, parent='camC', z=7)
    el('C_mama2', img('mama_triste.png'), char('mama_triste.png', 235, 1012), S['L05'], c1, 'none', 0.1, 'none', 0.1, parent='camC', z=7)
    el('C_nino1', img('nino_feliz.png'), char('nino_feliz.png', 450, 1018), c0, S['L05'] + 0.3, 'left', 0.5, 'none', 0.1, parent='camC', z=7)
    el('C_nino2', img('nino_triste.png'), char('nino_triste.png', 450, 1018), S['L05'] + 0.3, c1, 'none', 0.1, 'none', 0.1, parent='camC', z=7)

    # ---------- ESCENA D: la pérdida (dos pasajes de S/ 1 200 = S/ 2 400, sin cifras intermedias)
    d0, d1 = S['L06'] - 0.18, S['L07'] - 0.2
    SFX.append((d0, 'whoosh', 1.0))
    el('D_bg', '<div class="perdida"></div>', 'left:0;top:0;width:1080px;height:1060px;', d0, d1, 'fade', 0.25, 'fade', 0.2, z=1)
    el('D_t1', boleto(), 'left:80px;top:90px;width:430px;height:190px;', d0 + 0.05, d1, 'left', 0.35, 'fade', 0.2, rot=-3, z=3)
    el('D_t2', boleto(), 'left:570px;top:90px;width:430px;height:190px;', d0 + 0.25, d1, 'right', 0.35, 'fade', 0.2, rot=-3, z=3)
    el('D_mas', '<div class="mas">+</div>', 'left:500px;top:140px;width:80px;height:80px;', d0 + 0.3, d1, 'pop', 0.3, 'fade', 0.2, z=4)
    el('D_num', '<div class="contador">S/&nbsp;2&nbsp;400</div>', 'left:60px;top:360px;width:960px;height:220px;', S['L06'], d1, 'pop', 0.35, 'fade', 0.2, z=4)
    t_sello = ch('L06', 1) - 0.05
    el('D_sello', '<div class="sello">PERDIDOS</div>', 'left:250px;top:660px;width:580px;height:150px;', t_sello, d1, 'pop', 0.3, 'fade', 0.2, rot=-7, z=6)
    SFX.append((t_sello, 'sello', 0.5))

    # ---------- ESCENA E: el Estudio explica (Francisco + pantallita) con cortes a escenas
    e0, e1 = S['L07'] - 0.2, S['L15'] - 0.25
    SFX.append((e0, 'whoosh', 1.0))
    cam('camE', e0, e1, [e0, e1, 1.0, 1.035, 0, -8, 0, -8])
    el('E_bg', img('bg_estudio.png'), 'left:0;top:0;width:1080px;height:1060px;', e0, e1, 'none', 0.1, 'none', 0.1, parent='camE', z=1)
    el('E_placa', f'<div class="placa"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:286px;top:34px;width:326px;height:136px;', e0 + 0.2, e1, 'down', 0.4, 'none', 0.1, parent='camE', z=3)
    el('E_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 440, 1000), e0, e1, 'up', 0.5, 'none', 0.1, loop='breath', parent='camE', z=5)
    el('E_tv', '<div class="tv"><div class="tvh">LO QUE DICE LA LEY</div></div>', 'left:618px;top:40px;width:440px;height:690px;', e0 + 0.15, e1, 'right', 0.45, 'none', 0.1, parent='camE', z=4)
    P = [
     ('P0a', S['L07'] - 0.05, ch('L07', 2) - 0.1, 'pregunta', '¿VIAJAS CON<br>TUS HIJOS ESTAS<br>FIESTAS?', None, None, '', True),
     ('P0b', ch('L07', 2) - 0.1, S['L08'] - 0.1, 'ley', 'ESTO DICE<br>LA LEY', None, None, '', False),
     ('P1a', S['L08'] - 0.1, ch('L08', 3) - 0.1, 'avion1', 'AL EXTRANJERO', 'con uno solo<br>de sus padres', ch('L08', 2) - 0.1, '', False),
     ('P1b', ch('L08', 3) - 0.1, S['L09'] - 0.1, 'firma', 'AUTORIZACIÓN<br>NOTARIAL', 'del otro padre', ch('L08', 4) - 0.1, 'ok', False),
     ('P3', S['L10'] - 0.1, S['L11'] - 0.1, 'ojo', 'OJO:<br>LA TENENCIA', '<b>NO</b> reemplaza<br>el permiso', ch('L10', 2) - 0.1, '', False),
     ('P5', S['L12'] - 0.1, S['L13'] - 0.1, 'cal90', 'PARA SALIR<br>DEL PAÍS', 'vale <b>90 días</b><br><b>calendario</b> desde<br>su emisión, para<br><b>1 solo viaje</b>', ch('L12', 2) - 0.1, '', False),
     ('P7', S['L14'] - 0.1, e1, 'check', 'REVISA<br>EL PERMISO', '<b>ANTES</b> de<br>comprar<br>los pasajes', ch('L14', 1) - 0.1, 'ok', False),
    ]
    for pid, a, b, ic, tit, sub, tsub, marca, largo in P:
        el(pid, pildora(icono(ic), tit, largo), 'left:640px;top:118px;width:396px;height:590px;', a, b, 'up', 0.3, 'fade', 0.15, parent='camE', z=6)
        SFX.append((a, 'pop', 1.0))
        if sub:
            if b - a > 2.6:
                tsub = max(a + 0.45, min(tsub, b - 2.1))
            el(pid + 's', detalle(sub, marca), 'left:640px;top:486px;width:396px;height:222px;', tsub, b, 'up', 0.28, 'fade', 0.15, parent='camE', z=7)
            SFX.append((tsub, 'pop', 0.8))
    # cortes a escena (L09 aeropuerto, L11 terminal, L13 juzgado)
    def corte(cid, t0, t1, bg, actores, titulo, icono_html, detalle_html, tdet, extra=''):
        SFX.append((t0, 'whoosh', 0.8))
        cam(cid, t0, t1, [t0, t1, 1.0, 1.035, 0, 0, 0, 0], z=20)
        el(cid + '_bg', img(bg), 'left:0;top:0;width:1080px;height:1060px;', t0, t1, 'none', 0.1, 'none', 0.1, parent=cid, z=1)
        if extra:
            el(cid + '_x', extra[0], extra[1], t0, t1, 'none', 0.1, 'none', 0.1, parent=cid, z=2)
        for k, (png, cx, feet, z) in enumerate(actores):
            el(f'{cid}_a{k}', img(png), char(png, cx, feet), t0, t1, 'up' if k == 0 else 'none', 0.35, 'none', 0.1, parent=cid, z=z)
        el(cid + '_card', f'<div class="xcard"><div class="xic">{icono_html}</div><div class="xtx"><div class="xt">{titulo}</div></div></div>', 'left:110px;top:12px;width:860px;height:190px;', t0 + 0.1, t1, 'down', 0.35, 'fade', 0.15, z=26)
        el(cid + '_det', f'<div class="xdet"><div>{detalle_html}</div></div>', 'left:110px;top:12px;width:860px;height:190px;', tdet, t1, 'pop', 0.3, 'fade', 0.15, z=27)
        SFX.append((tdet, 'pop', 0.9))
    x0, x1 = S['L09'] - 0.15, S['L10'] - 0.15
    corte('X1', x0, x1, 'bg_aeropuerto.png', [('abuela_feliz.png', 235, 1042, 7), ('nino_feliz.png', 450, 1046, 7), ('funcionario.png', 845, 1085, 4)],
          'CON UN TERCERO<br>O SIN COMPAÑÍA', icono('ambos'), 'Se necesita la autorización<br>notarial de <b>AMBOS</b> padres', ch('L09', 2) - 0.1,
          extra=(mull(), 'left:0;top:0;width:1080px;height:1060px;'))
    el('X1_most', mostrador(), 'left:590px;top:650px;width:500px;height:420px;', S['L09'] - 0.15, S['L10'] - 0.15, 'none', 0.1, 'none', 0.1, parent='X1', z=6)
    x0, x1 = S['L11'] - 0.15, S['L12'] - 0.15
    corte('X2', x0, x1, 'bg_terminal.png', [('abuela_feliz.png', 200, 1042, 7), ('nino_feliz.png', 410, 1046, 7)],
          'DENTRO DEL PERÚ<br>si no viaja con sus padres', icono('bus'), 'Basta el permiso <b>notarial</b><br>de <b>UNO</b> de los padres', ch('L11', 2) - 0.1,
          extra=(f'<div style="position:absolute;left:540px;top:520px;width:520px;height:272px">{BUS}</div>', 'left:0;top:0;width:1080px;height:1060px;'))
    x0, x1 = S['L13'] - 0.15, S['L14'] - 0.15
    corte('X3', x0, x1, 'bg_juzgado.png', [('mama_preocupada.png', 190, 1012, 7), ('juez.png', 690, 1040, 3)],
          '¿EL PAPÁ NO FIRMA<br>O NO LO UBICAS?', icono('nofirma'), 'Se pide la autorización<br><b>DEL JUEZ</b> (art. 112)', ch('L13', 2) - 0.1,
          extra=('<div class="estrado"><div class="eplaca">JUZGADO DE FAMILIA</div></div>', 'left:330px;top:600px;width:720px;height:470px;'))
    # el estrado del juzgado debe ir DELANTE del juez
    for e in ELS:
        if e['id'] == 'X3_x':
            e['z'] = 5
    refs = [(S['L07'] - 0.2, S['L08'] - 0.1, 'Normas vigentes al lunes 28 de diciembre de 2026'),
            (S['L08'] - 0.1, S['L12'] - 0.1, 'Art. 111, Código de los Niños y Adolescentes (Ley 32191)'),
            (S['L12'] - 0.1, S['L13'] - 0.1, 'Fuente: Superintendencia Nacional de Migraciones'),
            (S['L13'] - 0.1, S['L14'] - 0.1, 'Art. 112, Código de los Niños y Adolescentes'),
            (S['L14'] - 0.1, S['L15'] - 0.25, 'Información general; cada caso requiere evaluación')]
    for k, (a, b, tx) in enumerate(refs):
        el(f'ref{k}', f'<div class="ref">{tx}</div>', 'left:40px;top:1496px;width:1000px;height:54px;', a, b, 'fade', 0.3, 'fade', 0.2, parent='root', z=40)

    # ---------- ESCENA F: final feliz (cierra el bucle del gancho)
    f0, f1 = S['L15'] - 0.25, S['L16'] - 0.25
    SFX.append((f0, 'whoosh', 1.0))
    cam('camF', f0, f1, [f0, f1, 1.02, 1.0, 0, 0, 0, 0])
    el('F_bg', img('bg_aeropuerto_amanecer.png'), 'left:0;top:0;width:1080px;height:1060px;', f0, f1, 'none', 0.1, 'none', 0.1, parent='camF', z=1)
    t_desp = ch('L15', 3) - 0.3
    el('F_avion', img('avion.png'), 'left:560px;top:300px;width:360px;height:123px;', f0, f1, 'none', 0.1, 'none', 0.1, path=[t_desp, t_desp + 2.6, 0, 0, 560, -240], parent='camF', z=2)
    SFX.append((t_desp, 'despegue', 1.0))
    el('F_vidrio', mull(), 'left:0;top:0;width:1080px;height:1060px;', f0, f1, 'none', 0.1, 'none', 0.1, parent='camF', z=3)
    el('F_tablero', tablero('embarcando', '06:40', '07:15', '07:50'), 'left:40px;top:26px;width:510px;height:196px;', f0, f1, 'none', 0.1, 'none', 0.1, parent='camF', z=4)
    el('F_mama', img('mama_feliz.png'), char('mama_feliz.png', 330, 1012), f0, f1, 'left', 0.45, 'none', 0.1, loop='breath', parent='camF', z=5)
    el('F_nino', img('nino_feliz.png'), char('nino_feliz.png', 580, 1018), f0, f1, 'right', 0.45, 'none', 0.1, loop='bounce', parent='camF', z=5)
    el('F_doc', documento('AUTORIZACIÓN', 'DE VIAJE', 'ok'), 'left:760px;top:560px;width:250px;height:196px;', ch('L15', 2) - 0.1, f1, 'pop', 0.35, 'none', 0.1, rot=-4, parent='camF', z=6)
    SFX.append((ch('L15', 2) - 0.1, 'ding', 0.3))

    # ---------- ESCENA G: el Estudio (los 3 abogados al decir el nombre)
    g0 = S['L16'] - 0.25
    SFX.append((g0, 'whoosh', 1.0))
    el('G_bg', '<div class="cierrebg"></div>', 'left:0;top:0;width:1080px;height:1060px;', g0, fin, 'fade', 0.35, 'none', 0.1, z=1)
    el('G_logo', f'<div class="logocard"><img src="{LOGO}"><div>Abog. Francisco Aspillaga Muñoz</div></div>', 'left:190px;top:34px;width:700px;height:236px;', g0 + 0.1, fin, 'down', 0.45, 'none', 0.1, loop='breath', z=3)
    hG = 640
    el('G_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 250, 1018, hG), g0 + 0.15, S['L17'] - 0.2, 'up', 0.45, 'fade', 0.25, loop='breath', z=5)
    el('G_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, 1018, hG), g0 + 0.05, S['L17'] - 0.2, 'up', 0.45, 'fade', 0.25, loop='breath', z=6)
    el('G_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 830, 1018, hG), g0 + 0.25, S['L17'] - 0.2, 'up', 0.45, 'fade', 0.25, loop='breath', z=5)
    el('G_chip1', '<div class="chip azul">Permiso notarial de viaje</div>', 'left:84px;top:296px;width:450px;height:76px;', ch('L16', 1) - 0.1, S['L17'] - 0.2, 'pop', 0.3, 'fade', 0.2, z=7)
    el('G_chip2', '<div class="chip azul">Autorización del juez</div>', 'left:550px;top:296px;width:450px;height:76px;', ch('L16', 2) - 0.1, S['L17'] - 0.2, 'pop', 0.3, 'fade', 0.2, z=7)
    SFX.extend([(ch('L16', 1) - 0.1, 'pop', 1.0), (ch('L16', 2) - 0.1, 'pop', 1.0)])

    # ---------- ESCENA H: WhatsApp, guardar, enviar y seguir
    h0 = S['L17'] - 0.2
    hH = 420
    piesH = 1052
    el('H_abogada', img('Abogada_terno_guinda.png'), char('Abogada_terno_guinda.png', 330, piesH, hH), h0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', z=5)
    el('H_fran', img('Francisco_terno_azul.png'), char('Francisco_terno_azul.png', 540, piesH, hH), h0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', z=6)
    el('H_abogado', img('Abogado_terno_plomo.png'), char('Abogado_terno_plomo.png', 750, piesH, hH), h0, fin, 'fade', 0.3, 'none', 0.1, loop='breath', z=5)
    el('H_wa', whatsapp(), 'left:110px;top:296px;width:860px;height:290px;', h0, S['L18'] - 0.2, 'pop', 0.4, 'fade', 0.2, z=8)
    SFX.append((ch('L17', 1, 1) + 0.25, 'ding', 0.4))
    el('I_cta', cta(), 'left:110px;top:292px;width:860px;height:262px;', S['L18'] - 0.2, fin, 'pop', 0.4, 'none', 0.1, loop='pulse', z=8)
    SFX.append((S['L18'] - 0.2, 'pop', 1.0))
    t_sig = ch('L18', 3) - 0.1
    el('I_sig', '<div class="sig"><span>+</span> Síguenos</div>', 'left:385px;top:586px;width:310px;height:56px;', t_sig, fin, 'pop', 0.35, 'none', 0.1, loop='beat', z=9)
    SFX.extend([(t_sig, 'pop', 1.0), (t_sig + 2.02, 'pop', 0.5)])


BUS = '''<svg viewBox="0 0 420 220" width="100%" height="100%">
<rect x="10" y="20" width="400" height="160" rx="26" fill="#F2B632" stroke="#FFF7EC" stroke-width="5"/>
<rect x="10" y="120" width="400" height="16" fill="#D91023"/>
<rect x="34" y="42" width="78" height="56" rx="8" fill="#DDEBF7"/><rect x="124" y="42" width="78" height="56" rx="8" fill="#DDEBF7"/><rect x="214" y="42" width="78" height="56" rx="8" fill="#DDEBF7"/>
<rect x="306" y="42" width="84" height="100" rx="8" fill="#BFD6EA"/>
<circle cx="96" cy="184" r="26" fill="#2F343C" stroke="#FFF7EC" stroke-width="4"/><circle cx="324" cy="184" r="26" fill="#2F343C" stroke="#FFF7EC" stroke-width="4"/>
<rect x="100" y="0" width="220" height="34" rx="10" fill="#0F1D3A"/><text x="210" y="24" font-family="Poppins" font-weight="700" font-size="20" fill="#FFD24A" text-anchor="middle">LIMA – CHICLAYO</text>
</svg>'''

XSVG = '<svg viewBox="0 0 40 40" width="60%" height="60%"><path d="M10 10l20 20M30 10L10 30" stroke="#fff" stroke-width="6" stroke-linecap="round"/></svg>'

def tablero(estado, hora='23:40', h2='00:15', h3='00:50'):
    fila1 = ('<span class="led r">EMBARQUE CERRADO</span>' if estado == 'cerrado' else '<span class="led y">EMBARCANDO</span>')
    return f'''<div class="tablero"><div class="tbh"><svg width="30" height="30" viewBox="0 0 24 24"><path fill="#FFD24A" d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></svg> SALIDAS</div>
<div class="fila"><span class="led w">SANTIAGO</span><span class="led w">{hora}</span>{fila1}</div>
<div class="fila"><span class="led w">BOGOTÁ</span><span class="led w">{h2}</span><span class="led g">A TIEMPO</span></div>
<div class="fila"><span class="led w">MIAMI</span><span class="led w">{h3}</span><span class="led g">A TIEMPO</span></div></div>'''

def mostrador():
    return '<div class="most"><div class="mtop"></div><div class="mfront"><div class="msign">MIGRACIONES</div></div></div>'

def telefono():
    return f'''<div class="tel"><div class="telh">Tus pasajes</div>
<div class="ruta"><b>LIMA</b><svg width="60" height="30" viewBox="0 0 60 30"><path d="M4 15h46" stroke="#1F8A7A" stroke-width="4" stroke-dasharray="6 6"/><path d="M44 6l12 9-12 9z" fill="#1F8A7A"/></svg><b>SANTIAGO</b></div>
<div class="pas">1 adulto · 1 niño</div><div class="pas2">2 pasajes · Año Nuevo</div></div>'''

def nube(tx):
    return f'''<div class="nube"><div class="nubetx">{tx}</div><i class="b1"></i><i class="b2"></i><i class="b3"></i></div>'''

def globo(tx):
    return f'<div class="globo">{tx}<i></i></div>'

def documento(l1, l2, marca):
    m = ('<div class="dmark x"><svg viewBox="0 0 40 40" width="55%" height="55%"><path d="M10 10l20 20M30 10L10 30" stroke="#fff" stroke-width="6" stroke-linecap="round"/></svg></div>' if marca == 'x' else '<div class="dmark ok"><svg viewBox="0 0 40 40" width="60%" height="60%"><path d="M8 21l8 8 16-18" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')
    return f'<div class="doc"><div class="dl1">{l1}</div><div class="dl2">{l2}</div><div class="dlin"></div><div class="dlin s"></div><div class="dfirma">firma</div>{m}</div>'

def boleto():
    return '<div class="bol"><div class="bolh">LIMA – SANTIAGO</div><div class="bolp">S/ 1 200</div><div class="bolx"></div></div>'

def icono(k):
    I = {
     'pregunta': '<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="54" fill="#FFD24A"/><text x="60" y="84" font-size="72" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#0F1D3A">?</text></svg>',
     'ley': '<svg viewBox="0 0 120 120"><rect x="22" y="18" width="76" height="88" rx="8" fill="#F6F1E7"/><rect x="32" y="34" width="56" height="7" rx="3" fill="#C9A040"/><rect x="32" y="50" width="56" height="5" rx="2" fill="#9AA6B8"/><rect x="32" y="62" width="48" height="5" rx="2" fill="#9AA6B8"/><rect x="32" y="74" width="52" height="5" rx="2" fill="#9AA6B8"/><path d="M60 92l18 14V92z" fill="#C9A040"/></svg>',
     'avion1': '<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="54" fill="#E8F1FF"/><path fill="#1F3358" d="M98 70v-8L66 44V24a6 6 0 0 0-12 0v20L22 62v8l32-10v18l-8 6v6l14-4 14 4v-6l-8-6V60z"/></svg>',
     'firma': '<svg viewBox="0 0 120 120"><rect x="20" y="16" width="80" height="92" rx="8" fill="#F6F1E7"/><rect x="30" y="30" width="60" height="6" rx="3" fill="#9AA6B8"/><rect x="30" y="44" width="50" height="6" rx="3" fill="#9AA6B8"/><path d="M30 86c10-14 16 6 24-6s12 10 20-2" stroke="#1F3358" stroke-width="4" fill="none" stroke-linecap="round"/><circle cx="84" cy="88" r="12" fill="#C9A040"/></svg>',
     'ambos': '<svg viewBox="0 0 120 120"><circle cx="40" cy="42" r="16" fill="#E2AE86"/><rect x="24" y="60" width="32" height="40" rx="12" fill="#1F8A7A"/><circle cx="80" cy="42" r="16" fill="#C98E64"/><rect x="64" y="60" width="32" height="40" rx="12" fill="#5B6B7D"/><circle cx="96" cy="96" r="18" fill="#22C55E"/><path d="M88 96l6 6 11-12" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/></svg>',
     'ojo': '<svg viewBox="0 0 120 120"><path d="M60 10 L112 104 H8 Z" fill="#FFD24A" stroke="#0F1D3A" stroke-width="6" stroke-linejoin="round"/><rect x="54" y="42" width="12" height="36" rx="5" fill="#0F1D3A"/><circle cx="60" cy="90" r="7" fill="#0F1D3A"/></svg>',
     'mito': '<svg viewBox="0 0 120 120"><rect x="14" y="34" width="92" height="52" rx="10" fill="#E5484D"/><text x="60" y="72" font-size="30" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#fff">MITO</text></svg>',
     'bus': '<svg viewBox="0 0 120 120"><rect x="16" y="26" width="88" height="62" rx="12" fill="#F2B632"/><rect x="26" y="36" width="30" height="22" rx="4" fill="#E8F1FF"/><rect x="62" y="36" width="32" height="22" rx="4" fill="#E8F1FF"/><circle cx="36" cy="92" r="10" fill="#2F343C"/><circle cx="84" cy="92" r="10" fill="#2F343C"/><rect x="16" y="66" width="88" height="6" fill="#D91023"/></svg>',
     'cal90': '<svg viewBox="0 0 120 120"><rect x="18" y="22" width="84" height="80" rx="10" fill="#F6F1E7"/><rect x="18" y="22" width="84" height="22" rx="10" fill="#D91023"/><rect x="34" y="14" width="8" height="18" rx="3" fill="#1F3358"/><rect x="78" y="14" width="8" height="18" rx="3" fill="#1F3358"/><text x="60" y="88" font-size="38" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#1F3358">90</text></svg>',
     'nofirma': '<svg viewBox="0 0 120 120"><rect x="20" y="16" width="80" height="92" rx="8" fill="#F6F1E7"/><rect x="30" y="30" width="60" height="6" rx="3" fill="#9AA6B8"/><rect x="30" y="44" width="50" height="6" rx="3" fill="#9AA6B8"/><rect x="30" y="80" width="40" height="4" rx="2" fill="#9AA6B8"/><text x="84" y="96" font-size="44" font-family="Poppins" font-weight="700" text-anchor="middle" fill="#E5484D">?</text></svg>',
     'juez': '<svg viewBox="0 0 120 120"><rect x="30" y="34" width="54" height="22" rx="6" fill="#8A5A36" transform="rotate(-30 57 45)"/><rect x="54" y="50" width="10" height="48" rx="4" fill="#6B4A2E" transform="rotate(-30 59 74)"/><rect x="18" y="96" width="60" height="12" rx="4" fill="#6B4A2E"/><circle cx="96" cy="30" r="14" fill="#C9A040"/></svg>',
     'check': '<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="54" fill="#22C55E"/><path d="M34 62l18 18 36-40" stroke="#fff" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    }
    return I[k]

def pildora(ic, titulo, largo=False):
    return f'<div class="pill"><div class="pic">{ic}</div><div class="ptit{" l" if largo else ""}">{titulo}</div></div>'

def detalle(sub, marca):
    OK = '<svg viewBox="0 0 40 40" width="60%" height="60%"><path d="M8 21l8 8 16-18" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    XX = '<svg viewBox="0 0 40 40" width="55%" height="55%"><path d="M10 10l20 20M30 10L10 30" stroke="#fff" stroke-width="6" stroke-linecap="round"/></svg>'
    m = f'<div class="pm ok">{OK}</div>' if marca == 'ok' else (f'<div class="pm x">{XX}</div>' if marca == 'x' else '')
    return f'<div class="pdet{"" if m else " nm"}"><div class="psub">{sub}</div>{m}</div>'

def whatsapp():
    wa = '<svg viewBox="0 0 64 64" width="70" height="70"><circle cx="32" cy="32" r="30" fill="#25D366"/><path fill="#fff" d="M32 12a20 20 0 0 0-17.3 30l-2.7 9.8 10-2.6A20 20 0 1 0 32 12zm0 36.4a16.3 16.3 0 0 1-8.3-2.3l-.6-.4-6 1.6 1.6-5.8-.4-.6A16.4 16.4 0 1 1 32 48.4zm9-12.2c-.5-.2-2.9-1.4-3.3-1.6s-.8-.2-1.1.2-1.3 1.6-1.5 2-.6.3-1.1.1a13.4 13.4 0 0 1-6.6-5.8c-.5-.9.5-.8 1.4-2.6a.9.9 0 0 0 0-.8c0-.2-1.1-2.6-1.5-3.6s-.8-.8-1.1-.8h-1a1.8 1.8 0 0 0-1.3.6 5.5 5.5 0 0 0-1.7 4.1 9.6 9.6 0 0 0 2 5.1 21.9 21.9 0 0 0 8.4 7.4c3.1 1.3 4.3 1.4 5.9 1.2a5 5 0 0 0 3.3-2.3 4.1 4.1 0 0 0 .3-2.3c-.1-.2-.4-.3-.9-.5z"/></svg>'
    return f'''<div class="wa"><div class="wah">{wa}<span>Escríbenos por WhatsApp</span></div>
<div class="wanum"><span id="g1">942</span><span id="g2">437</span><span id="g3">464</span></div>
<div class="wamail">aspillagayasociados@gmail.com</div>
<div class="waperu">Atendemos en todo el Perú {bandera(44)}</div></div>'''

def cta():
    return f'''<div class="wa cta"><div class="ctah">GUARDA ESTE VIDEO</div>
<div class="ctarow"><div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M12 6h24a2 2 0 0 1 2 2v34l-14-9-14 9V8a2 2 0 0 1 2-2z" fill="#FFD24A"/></svg><span>Guárdalo</span></div>
<div class="ctai"><svg viewBox="0 0 48 48" width="64" height="64"><path d="M4 22L44 6 34 44 24 30z" fill="#25D366"/><path d="M24 30l20-24-26 20z" fill="#1A9E4B"/></svg><span>Envíalo a quien viaja con sus hijos</span></div></div>
<div class="ctanum">WhatsApp 942&nbsp;437&nbsp;464 · Atendemos en todo el Perú {bandera(40)}</div></div>'''

CSS = '''
@font-face{font-family:Poppins;font-weight:400;src:url(file:///usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf)}
@font-face{font-family:Poppins;font-weight:500;src:url(file:///usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf)}
@font-face{font-family:Poppins;font-weight:700;src:url(file:///usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf)}
@font-face{font-family:InterBlack;src:url(file:///usr/share/fonts/opentype/inter/InterDisplay-Black.otf)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0B1730}
#root{position:absolute;left:0;top:0;width:1080px;height:1920px;background:linear-gradient(#0F1D3A,#0B1730);font-family:Poppins;color:#fff}
#stage{position:absolute;left:0;top:230px;width:1080px;height:1060px;overflow:hidden;background:#0F1D3A}
.e{position:absolute;opacity:0;visibility:hidden;transform-origin:50% 50%;will-change:transform,opacity}
.tb1{font-family:Poppins;font-weight:700;font-size:74px;letter-spacing:3px;color:#FFD24A;text-align:center;margin-top:36px;line-height:1;text-shadow:0 4px 0 #0008}
.tb2{font-weight:500;font-size:33px;color:#fff;text-align:center;margin-top:20px}
.banda{width:100%;height:100%;background:linear-gradient(#0A1430,#081026);border-top:3px solid #C9A04099}
.mk{display:flex;align-items:center;justify-content:center;gap:22px;height:96px}
.mklogo{height:62px;background:#fff;border-radius:12px;padding:6px 12px}
.mktx{display:flex;flex-direction:column;line-height:1.15}.mktx b{font-size:30px;color:#FFD24A}.mktx>span{font-size:24px;font-weight:500;display:flex;align-items:center;gap:10px}.mktx .flag{display:inline-flex;align-items:stretch;gap:0}
.flag{display:inline-flex;border-radius:3px;overflow:hidden;box-shadow:0 0 0 2px #ffffff55;vertical-align:middle}.flag i{flex:1;display:block}
#sub{position:absolute;left:90px;top:1300px;width:900px;height:190px;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:700;font-size:56px;line-height:1.18;z-index:45}
#sub .sl{width:100%;text-align:center}
#sub span{margin:0 7px;display:inline-block}#sub .f{opacity:.62}#sub .o{color:#FFD24A}
.ref{font-weight:500;font-size:30px;color:#D5E0EE;text-align:center;line-height:54px;white-space:nowrap}
.mull{position:absolute;left:0;top:0;width:1080px;height:1060px;background:
 linear-gradient(#3C4A5D,#3C4A5D) 0 26px/1080px 16px no-repeat,
 repeating-linear-gradient(90deg,transparent 0,transparent 170px,#46566B 170px,#46566B 184px,transparent 184px,transparent 180px);
 -webkit-mask:linear-gradient(#000,#000) 0 26px/1080px 448px no-repeat;mask:linear-gradient(#000,#000) 0 26px/1080px 448px no-repeat}
.tablero{width:100%;height:100%;background:#111827;border-radius:16px;border:5px solid #2B3648;box-shadow:0 16px 30px #0006;padding:8px 16px}
.tbh{display:flex;align-items:center;gap:10px;font-weight:700;font-size:26px;color:#FFD24A;border-bottom:3px solid #2B3648;padding-bottom:4px;margin-bottom:2px}
.fila{display:grid;grid-template-columns:124px 64px 1fr;column-gap:12px;align-items:center;height:42px;border-bottom:2px dashed #2B3648}.fila span:last-child{text-align:right}
.led{font-family:InterBlack;font-size:20px;letter-spacing:.5px;white-space:nowrap}.led.w{color:#F2F5FA}.led.y{color:#FFD24A}.led.g{color:#4ADE80}.led.r{color:#FF5A5F}
.most{position:absolute;inset:0}.mtop{position:absolute;left:0;top:0;width:100%;height:26px;background:#E5E7EB;border-radius:10px 10px 0 0;box-shadow:0 6px 0 #9CA3AF}
.mfront{position:absolute;left:10px;top:26px;right:0;bottom:0;background:linear-gradient(#334155,#253042)}
.msign{margin:34px 0 0 40px;width:300px;background:#F8FAFC;color:#1E293B;font-weight:700;font-size:34px;text-align:center;border-radius:10px;padding:6px 0;letter-spacing:2px}
.banner{width:100%;height:100%;background:#0F1D3AEE;border:5px solid #FFD24A;border-radius:28px;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:700;font-size:80px;line-height:1.05;color:#FFD24A;box-shadow:0 18px 40px #0008}
.montobox{width:100%;height:100%;background:#0F1D3A;border:5px solid #E5484D;border-radius:28px;box-shadow:0 18px 40px #0008;padding-top:8px}
.monto{font-family:InterBlack;font-size:124px;line-height:1;text-align:center;color:#FFD24A;-webkit-text-stroke:3px #0F1D3A;text-shadow:0 8px 0 #0F1D3A,0 14px 30px #0009}
.cinta{margin:6px auto 0;width:max-content;background:#E5484D;color:#fff;font-weight:700;font-size:34px;padding:8px 28px;border-radius:12px;box-shadow:0 8px 20px #0007}
.ilus{display:inline-block;background:#0F1D3ACC;color:#fff;font-weight:500;font-size:25px;padding:8px 18px;border-radius:12px;border:2px solid #FFD24A88}
.tel{width:100%;height:100%;background:#fff;border-radius:34px;border:10px solid #1E293B;box-shadow:0 20px 40px #0006;padding:26px 26px;color:#0F1D3A}
.telh{font-weight:700;font-size:40px;color:#1F8A7A;margin-bottom:24px}
.ruta{display:flex;align-items:center;justify-content:space-between;font-size:34px;margin-bottom:26px}
.pas{font-size:30px;font-weight:500;margin-bottom:10px}.pas2{font-size:30px;font-weight:700;color:#C8453B}
.chip{width:100%;height:100%;display:flex;align-items:center;justify-content:center;border-radius:20px;font-weight:700;font-size:36px;box-shadow:0 10px 24px #0007}
.chip.oro{background:#FFD24A;color:#0F1D3A;white-space:nowrap}.chip.azul{background:#0F1D3A;color:#FFD24A;border:3px solid #FFD24A;font-size:29px;padding:0 14px;white-space:nowrap}
.nube{position:relative;width:100%;height:100%}
.nubetx{position:absolute;inset:0 0 92px 0;background:#fff;border-radius:60px;display:flex;align-items:center;justify-content:center;text-align:center;color:#0F1D3A;font-weight:700;font-size:38px;line-height:1.2;box-shadow:0 12px 30px #0005;border:4px solid #0F1D3A22}
.nube i{position:absolute;background:#fff;border-radius:50%;box-shadow:0 6px 14px #0004}
.nube .b1{width:34px;height:34px;left:404px;top:198px}.nube .b2{width:22px;height:22px;left:394px;top:234px}.nube .b3{width:14px;height:14px;left:386px;top:258px}
.globo{position:relative;width:100%;height:100%;background:#fff;border-radius:40px;display:flex;align-items:center;justify-content:center;text-align:center;color:#0F1D3A;font-weight:700;font-size:40px;line-height:1.2;box-shadow:0 12px 30px #0005}
.globo i{position:absolute;left:262px;bottom:-34px;width:0;height:0;border-left:22px solid transparent;border-right:22px solid transparent;border-top:40px solid #fff}
.falta{width:100%;height:100%;background:#fff;border:5px solid #E5484D;border-radius:26px;box-shadow:0 14px 30px #0006;display:flex;align-items:center;gap:34px;padding:14px 22px}
.fdoc{position:relative;width:120px;height:150px;flex:none;background:#FBF8F1;border:3px solid #C7CDD6;border-radius:12px;padding:22px 14px}.fdoc .dl{height:9px;background:#C7CDD6;border-radius:4px;margin:0 0 16px}.fdoc .dl.s{width:60%}
.fx{position:absolute;right:-14px;bottom:-16px;width:62px;height:62px;border-radius:50%;background:#E5484D;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 14px #0006}
.ftx{display:flex;flex-direction:column;gap:6px;padding-right:22px}.ftx span{font-weight:700;font-size:23px;line-height:1.15;color:#0F1D3A}.ftx b{font-family:InterBlack;font-size:44px;color:#E5484D;line-height:1}
.doc{position:relative;width:100%;height:100%;background:#FBF8F1;border-radius:14px;box-shadow:0 14px 30px #0007;padding:18px 20px;color:#1F3358}
.dl1{font-weight:700;font-size:22px;letter-spacing:.5px}.dl2{font-weight:700;font-size:22px;color:#6A2232;margin-bottom:12px}
.dlin{height:8px;background:#C7CDD6;border-radius:4px;margin:10px 0;width:90%}.dlin.s{width:60%}
.dfirma{position:absolute;left:20px;bottom:16px;font-size:18px;color:#8C96A3;border-top:2px solid #8C96A3;width:110px;padding-top:2px}
.dmark{position:absolute;right:-18px;bottom:-18px;width:76px;height:76px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:50px;font-weight:700;color:#fff;box-shadow:0 6px 16px #0006}
.dmark.x{background:#E5484D}.dmark.ok{background:#22C55E}
.perdida{width:100%;height:100%;background:radial-gradient(ellipse at 50% 40%,#5A1A24 0%,#2A1430 45%,#0F1D3A 80%)}
.bol{position:relative;width:100%;height:100%;background:#fff;border-radius:18px;color:#0F1D3A;padding:22px 26px;box-shadow:0 14px 30px #0008;border-left:14px solid #1F8A7A}
.bolh{font-weight:700;font-size:32px}.bolp{font-family:InterBlack;font-size:64px;margin-top:8px;white-space:nowrap;word-spacing:6px}
.bolx{position:absolute;left:10%;top:48%;width:80%;height:12px;background:#E5484D;border-radius:6px;transform:rotate(-12deg)}
.contador{font-family:InterBlack;font-size:190px;line-height:220px;text-align:center;color:#FFD24A;-webkit-text-stroke:3px #0F1D3A;text-shadow:0 10px 30px #000a}
.sello{width:100%;height:100%;border:10px solid #FF5A5F;border-radius:24px;display:flex;align-items:center;justify-content:center;font-family:InterBlack;font-size:104px;letter-spacing:6px;color:#FF5A5F;background:#2A0E16AA}
.placa{width:100%;height:100%;background:#fff;border-radius:16px;border:4px solid #C9A040;box-shadow:0 12px 30px #0007;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px}
.placa img{width:262px}.placa div{font-weight:700;font-size:16px;color:#0F1D3A;padding:0 14px;white-space:nowrap}
.tv{width:100%;height:100%;background:#0B1222;border-radius:24px;border:8px solid #2B3648;box-shadow:0 20px 50px #000a}
.tvh{margin:14px 0 0;text-align:center;font-weight:700;font-size:28px;color:#FFD24A;letter-spacing:2px}
.pill{position:relative;width:100%;height:100%;background:linear-gradient(#FFFFFF,#EEF3FA);border-radius:22px;padding:26px 22px;display:flex;flex-direction:column;align-items:center;text-align:center;color:#0F1D3A;box-shadow:0 10px 30px #0008}
.pic{width:150px;height:150px;margin:4px 0 12px}.pic svg{width:100%;height:100%}
.ptit{font-weight:700;font-size:44px;line-height:1.1;color:#0F1D3A}.ptit.l{font-size:38px}
.pdet{position:relative;width:100%;height:100%;background:#FFF7E0;border-radius:0 0 22px 22px;border-top:4px solid #FFD24A;display:flex;align-items:center;justify-content:center;padding:0 84px 0 14px}
.psub{font-weight:700;font-size:32px;line-height:1.14;color:#0F1D3A;text-align:center}.psub b{color:#C8453B}
.pm{position:absolute;right:14px;top:50%;margin-top:-32px;width:64px;height:64px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:44px;color:#fff}
.pm.ok{background:#22C55E}.pm.x{background:#E5484D}
.xcard{width:100%;height:100%;background:#0F1D3AF2;border:5px solid #FFD24A;border-radius:28px;box-shadow:0 16px 36px #0009;display:flex;align-items:center;gap:26px;padding:0 30px}
.xic{width:150px;height:150px;flex:none}.xic svg{width:100%;height:100%}.xt{font-weight:700;font-size:44px;line-height:1.12;color:#fff}
.xdet{width:100%;height:100%;background:#FFF7E0;border:5px solid #FFD24A;border-radius:28px;box-shadow:0 16px 36px #0009;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:700;font-size:46px;line-height:1.15;color:#0F1D3A}.xdet b{color:#C8453B}
.estrado{position:relative;width:100%;height:100%;background:linear-gradient(#6B4A2E,#553A24);border-radius:16px 16px 0 0;border-top:14px solid #8A6442;box-shadow:0 -6px 20px #0005}
.eplaca{position:absolute;left:50%;top:40px;transform:translateX(-50%);background:#F6F1E7;color:#3A2718;font-weight:700;font-size:30px;padding:8px 26px;border-radius:10px;letter-spacing:1px;white-space:nowrap}
.mas{width:100%;height:100%;border-radius:50%;background:#FFD24A;color:#0F1D3A;font-family:InterBlack;font-size:60px;display:flex;align-items:center;justify-content:center;box-shadow:0 8px 20px #0008}
.pdet.nm{padding:0 18px}.pdet.nm .psub{font-size:36px}
.seguro{width:100%;height:100%;background:#E5484D;color:#fff;font-family:InterBlack;font-size:40px;border-radius:16px;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 24px #0007;border:4px solid #fff}
.sig{width:100%;height:100%;background:#1A9E4B;color:#fff;font-weight:700;font-size:31px;border-radius:40px;display:flex;align-items:center;justify-content:center;gap:12px;box-shadow:0 10px 24px #0008;border:3px solid #fff}.sig span{font-family:InterBlack;font-size:40px;line-height:1}
.cierrebg{width:100%;height:100%;background:radial-gradient(ellipse at 50% 70%,#2B4A80 0%,#16284A 50%,#0F1D3A 85%)}
.logocard{width:100%;height:100%;background:#fff;border-radius:24px;border:5px solid #C9A040;box-shadow:0 16px 36px #0008;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px}
.logocard img{width:560px}.logocard div{font-weight:700;font-size:32px;color:#0F1D3A}
.wa{width:100%;height:100%;background:#0F1D3A;border:5px solid #FFD24A;border-radius:28px;box-shadow:0 16px 40px #000a;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px}
.wah{display:flex;align-items:center;gap:16px;font-weight:700;font-size:40px}
.wanum{font-family:InterBlack;font-size:96px;letter-spacing:4px;color:#FFD24A;display:flex;gap:26px;line-height:1.1}
.wanum span{padding:0 10px;border-radius:14px;transition:none}.wanum span.on{background:#FFD24A;color:#0F1D3A}
.wamail{font-weight:500;font-size:32px}.waperu{font-weight:700;font-size:34px;display:flex;align-items:center;gap:12px}
.ctah{font-weight:700;font-size:60px;color:#FFD24A;letter-spacing:2px}
.ctarow{display:flex;gap:36px;align-items:center;margin:8px 0}.ctai{display:flex;align-items:center;gap:12px;font-weight:700;font-size:32px;max-width:430px;line-height:1.15}
.ctanum{font-weight:500;font-size:28px;display:flex;align-items:center;gap:10px}
'''

JS = r'''
const E=__ELS__; const SUB=__SUB__; const CNT=__CNT__; const WA=__WA__;
function cl(x,a,b){return Math.max(a,Math.min(b,x));}
function eo(x){x=cl(x,0,1);return 1-Math.pow(1-x,3);}
function eb(x){x=cl(x,0,1);const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2);}
function sm(x){x=cl(x,0,1);return x*x*(3-2*x);}
for(const e of E){e.n=document.getElementById(e.id);}
let subKey='';
function seek(t){
 for(const e of E){const n=e.n;
  if(!(t>=e.tin&&t<e.tout)){ if(n.style.visibility!=='hidden'){n.style.visibility='hidden';n.style.opacity='0';} continue;}
  let op=1,tx=0,ty=0,sc=1,sy=1;const pi=(t-e.tin)/e.din, po=(e.tout-t)/e.dout;
  switch(e.ain){case 'fade':op*=eo(pi);break;case 'up':op*=eo(pi);ty+=(1-eo(pi))*70;break;case 'down':op*=eo(pi);ty-=(1-eo(pi))*70;break;
   case 'left':op*=eo(pi);tx-=(1-eo(pi))*160;break;case 'right':op*=eo(pi);tx+=(1-eo(pi))*160;break;
   case 'pop':op*=eo(pi*1.6);sc*=0.55+0.45*eb(pi);break;case 'stamp':op*=eo(pi*2.2);sc*=1+(1-eo(pi))*1.1;break;
   case 'zoom':op*=eo(pi);sc*=0.85+0.15*eo(pi);break;case 'unfold':sy=Math.max(0.02,eo(pi));break;case 'punch':sc*=1+Math.sin(cl(pi,0,1)*Math.PI)*0.06;break;}
  if(e.aout==='fade')op*=eo(po);
  if(e.aout==='fold')sy*=Math.max(0.02,cl(po,0,1));
  const tl=t-e.tin;
  if(e.loop==='breath')sc*=1+Math.sin(tl*2.1)*0.008;
  if(e.loop==='pulse')sc*=1+Math.sin(tl*4)*0.015;
  if(e.loop==='beat')sc*=1+Math.pow(Math.max(0,Math.sin(tl*7)),6)*0.08;
  if(e.loop==='bounce')ty-=Math.abs(Math.sin(tl*Math.PI*1.7))*26;
  if(e.kb){const [a,b,s0,s1,x0,x1,y0,y1]=e.kb;const q=sm((t-a)/(b-a));sc*=s0+(s1-s0)*q;tx+=x0+(x1-x0)*q;ty+=y0+(y1-y0)*q;}
  if(e.path){const [a,b,x0,y0,x1,y1]=e.path;const p=cl((t-a)/(b-a),0,1);const q=p*p;tx+=x0+(x1-x0)*q;ty+=y0+(y1-y0)*q;}
  n.style.visibility='visible';n.style.opacity=op.toFixed(3);
  n.style.transform='translate('+tx.toFixed(1)+'px,'+ty.toFixed(1)+'px) scale('+sc.toFixed(4)+','+(sc*sy).toFixed(4)+') rotate('+(e.rot||0)+'deg)';
 }
 // subtítulos palabra por palabra
 let s=null;for(const c of SUB){if(t>=c.t0&&t<c.t1){s=c;break;}}
 const box=document.getElementById('sub');
 if(!s){if(subKey!==''){box.innerHTML='';subKey='';}}
 else{let k=0;for(const w of s.words){if(t>=w[1])k++;}const key=s.t0+':'+k;
  if(key!==subKey){subKey=key;let h='';s.words.forEach((w,i)=>{const cls=(i<k?(s.oro[i]?'o':''):'f');h+=(w[0]==='|'?'<br>':'<span class="'+cls+'">'+w[0]+'</span>');});box.innerHTML='<div class="sl">'+h+'</div>';}}
 // contador de la pérdida
 const c=document.getElementById('cnt');
 if(c){const p=eo((t-CNT[0])/(CNT[1]-CNT[0]));const v=Math.round(2400*p/10)*10;const sv=v>=1000?(Math.floor(v/1000)+'&nbsp;'+String(v%1000).padStart(3,'0')):String(v);c.innerHTML='S/&nbsp;'+sv;}
 // WhatsApp: se ilumina cada grupo al leerlo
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
    els = [{k: e[k] for k in ('id', 'tin', 'tout', 'ain', 'din', 'aout', 'dout', 'loop', 'kb', 'path', 'rot')} for e in ELS]
    cnt = [S['L06'] - 0.1, ch('L06', 0, 1) + 0.1]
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
        capturar(ts, f'{BASE}/frames', 92, workers=2)
        print('frames ok')

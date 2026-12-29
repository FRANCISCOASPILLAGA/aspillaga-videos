"""Constructor de videos de «La Pizarra del Hincha» (motor 3D en jugada.html + motor.js).
Uso: python3 build.py <carpeta> tiempos | sfx | audio | preview t1,t2,... | frames [n_workers] | video | todo
- tiempos: lee guion.json + voz/duraciones.json, arma T (inicio de cada línea), WT (tiempo de cada palabra) y SUBS → tiempos.js
- sfx: abre la escena y guarda ESCENA.sfx → sfx.json
- audio: voz + música propia + efectos suaves → mezcla.wav (−14 LUFS)
- frames: captura 30 fps con Playwright (cuadros/%05d.jpg); video: codifica final.mp4 y portada.jpg
"""
import json, os, re, sys, subprocess, math, time, threading, http.server, socketserver, functools
import numpy as np, soundfile as sf

RAIZ = os.path.dirname(os.path.abspath(__file__))
CARP = os.path.join(RAIZ, sys.argv[1])
V = os.path.basename(CARP)
FPS, TOTAL, SR = 30, 90.0, 48000
T0 = 0.45
PUERTO = 8765

L = json.load(open(f'{CARP}/guion.json'))
cfg = json.load(open(f'{CARP}/config.json')) if os.path.exists(f'{CARP}/config.json') else {}
GAPS = cfg.get('gaps', {})
ORO = set(w.lower() for w in cfg.get('oro', []))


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


def tiempos():
    D = json.load(open(f'{CARP}/voz/duraciones.json'))
    S, E = {}, {}
    t = T0
    for ln in L:
        i = ln['id']; S[i] = round(t, 3); E[i] = round(t + D[i], 3); t = E[i] + GAPS.get(i, 0.45)
    WT = {}; SUBS = []
    FUNC = {'de', 'del', 'el', 'la', 'lo', 'los', 'las', 'un', 'una', 'y', 'o', 'en', 'por', 'con', 'que', 'si', 'a', 'al', 'no', 'se', 'su', 'tu', 'es', 'te', 'más', 'muy'}
    for ln in L:
        i = ln['id']
        a, sr = sf.read(f'{CARP}/voz/{i}.wav', dtype='float32')
        # trozos separados por silencio digital (las pausas que mete voces.py entre frases)
        z = np.abs(a) < 1e-7; piezas = []; j = 0; n = len(a); ini = 0
        while j < n:
            if z[j]:
                k2 = j
                while k2 < n and z[k2]: k2 += 1
                if (k2 - j) / sr >= 0.12 and j > ini:
                    piezas.append((ini / sr, j / sr)); ini = k2
                j = k2
            else:
                j += 1
        if ini < n: piezas.append((ini / sr, n / sr))
        ws = ln['txt'].split(); tts = ln['tts'].split()
        base = tts if len(tts) == len(ws) else ws
        # frases del texto (mismo corte que voces.py: tras . ? !)
        grupos = []; g = []
        for k, w in enumerate(ws):
            g.append(k)
            if re.search(r'[\.\?\!]$', w) and k < len(ws) - 1: grupos.append(g); g = []
        if g: grupos.append(g)
        wt = [None] * len(ws)
        if len(grupos) == len(piezas):
            for gr, (p0, p1) in zip(grupos, piezas):
                seg = [(max(x0, p0), min(x1, p1)) for x0, x1 in segmentos(f'{CARP}/voz/{i}.wav') if x1 > p0 and x0 < p1] or [(p0, p1)]
                f = mapa(seg); sy = [silabas(base[k]) for k in gr]; tot = sum(sy); acc = 0
                for k, s_ in zip(gr, sy):
                    wt[k] = [ws[k], round(S[i] + f(acc / tot), 3)]; acc += s_
        else:
            f = mapa(segmentos(f'{CARP}/voz/{i}.wav')); sy = [silabas(w) for w in base]; tot = sum(sy); acc = 0
            for k, s_ in enumerate(sy):
                wt[k] = [ws[k], round(S[i] + f(acc / tot), 3)]; acc += s_
        WT[i] = wt
        # subtítulos: por frases (puntuación); las largas se parten en mitades equilibradas sin dejar colgada una palabra de enlace
        def largo_(x): return sum(len(w) + 1 for w, _ in x)
        def limpio(w): return w.lower().strip('¿?¡!.,:;«»')
        frases_ = []; cur = []
        for w, tw in wt:
            cur.append((w, tw))
            if re.search(r'[\.\,\:\;\?\!]$', w): frases_.append(cur); cur = []
        if cur: frases_.append(cur)
        piezas_ = []
        pila = list(frases_)
        while pila:
            x = pila.pop(0)
            if (len(x) <= 6 and largo_(x) <= 26) or len(x) <= 2:
                piezas_.append(x); continue
            mejor = None
            for k in range(1, len(x)):
                a_, b_ = x[:k], x[k:]
                pen = abs(largo_(a_) - largo_(b_))
                if limpio(a_[-1][0]) in FUNC: pen += 30
                if len(a_) == 1 or len(b_) == 1: pen += 10
                if mejor is None or pen < mejor[0]: mejor = (pen, k)
            k = mejor[1]; pila[0:0] = [x[:k], x[k:]]
        for tr in piezas_:
            SUBS.append({'t0': tr[0][1], 'w': [x[0] for x in tr], 'k': [limpio(x[0]) in ORO for x in tr]})
        SUBS[-1]['fin'] = E[i]
    for k, s in enumerate(SUBS):
        nxt = SUBS[k + 1]['t0'] if k + 1 < len(SUBS) else TOTAL
        fin = s.get('fin')
        s['t1'] = round(min(nxt, (fin + 0.35) if fin else nxt), 3)
    js = (f'window.T={json.dumps(S)};\nwindow.TE={json.dumps(E)};\nwindow.D={json.dumps(D)};\n'
          f'window.WT={json.dumps(WT, ensure_ascii=False)};\nwindow.SUBS={json.dumps(SUBS, ensure_ascii=False)};\n')
    open(f'{CARP}/tiempos.js', 'w').write(js)
    print('voz termina en', max(E.values()), 's; trozos de subtítulo:', len(SUBS))
    return S, E, WT


# ------------------------------------------------------------------ servidor local
_srv = None
def servidor():
    global _srv
    if _srv:
        return
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=RAIZ)
    h.log_message = lambda *a: None
    class S(socketserver.ThreadingTCPServer):
        allow_reuse_address = True
    try:
        _srv = S(('127.0.0.1', PUERTO), h)
    except OSError:
        _srv = True; return
    threading.Thread(target=_srv.serve_forever, daemon=True).start()


ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-vsync']


def pagina(p):
    b = p.chromium.launch(args=ARGS)
    pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.goto(f'http://127.0.0.1:{PUERTO}/jugada.html?v={V}')
    for _ in range(600):
        if pg.evaluate('window.LISTO === true'):
            break
        if errs:
            print('\n'.join(errs)); raise SystemExit('error en la página')
        time.sleep(0.1)
    return b, pg, errs


def sfx():
    from playwright.sync_api import sync_playwright
    servidor()
    with sync_playwright() as p:
        b, pg, errs = pagina(p)
        ev = pg.evaluate('JSON.stringify(window.ESCENA.sfx || [])')
        b.close()
    open(f'{CARP}/sfx.json', 'w').write(ev)
    print('efectos:', len(json.loads(ev)))


def preview(ts, ancho=540):
    from playwright.sync_api import sync_playwright
    servidor()
    os.makedirs(f'{CARP}/prev', exist_ok=True)
    with sync_playwright() as p:
        b, pg, errs = pagina(p)
        for t in ts:
            sc = pg.evaluate(f'seek({t})')
            out = f'{CARP}/prev/p_{t:06.2f}.jpg'
            pg.screenshot(path=out, type='jpeg', quality=88)
            if ancho != 1080:
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', f'scale={ancho}:-1', out], check=True)
            print(f'{t:6.2f}s  escena {sc}')
        if errs:
            print('\n'.join(errs[:10]))
        b.close()


def _worker(k, n, rango):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, pg, errs = pagina(p)
        t0 = time.time(); c = 0
        for i in rango:
            if i % n != k:
                continue
            pg.evaluate(f'seek({i / FPS})')
            pg.screenshot(path=f'{CARP}/cuadros/{i:05d}.jpg', type='jpeg', quality=93)
            c += 1
            if c % 150 == 0:
                print(f'  [{k}] {c} cuadros, {(time.time() - t0) / c:.3f} s/cuadro', flush=True)
        if errs:
            print('\n'.join(errs[:10]))
        b.close()


def frames(n=2, desde=0, hasta=None):
    servidor()
    os.makedirs(f'{CARP}/cuadros', exist_ok=True)
    N = int(round(TOTAL * FPS)) if hasta is None else hasta
    rango = range(desde, N)
    import multiprocessing as mp
    ps = [mp.Process(target=_worker, args=(k, n, rango)) for k in range(n)]
    for q in ps: q.start()
    for q in ps: q.join()
    print('cuadros listos')


# ------------------------------------------------------------------ audio
def nota(m):
    return 440.0 * 2 ** ((m - 69) / 12)

rng = np.random.default_rng(9)

def ruido(n):
    return rng.standard_normal(n).astype(np.float32)

def banda(x, f0, ancho):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    X *= np.exp(-((fr - f0) / ancho) ** 2)
    return np.fft.irfft(X, len(x)).astype(np.float32)

def env(n, a, d):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))
    return e.astype(np.float32)

def musica(fin_voz):
    """Música propia animada (112 BPM, Do–Sol–Lam–Fa), baja y sin colchón constante."""
    n = int(TOTAL * SR); o = np.zeros(n, dtype=np.float32)
    bpm = 112; beat = 60 / bpm; bar = 4 * beat
    prog = [[48, 52, 55], [43, 47, 50], [45, 48, 52], [41, 45, 48]]
    def add(sig, t, g):
        i0 = int(t * SR)
        if i0 >= n: return
        i1 = min(n, i0 + len(sig)); o[i0:i1] += g * sig[:i1 - i0]
    kick = (np.sin(2 * np.pi * np.cumsum(60 + 90 * np.exp(-np.arange(int(.25 * SR)) / SR * 30)) / SR) * env(int(.25 * SR), .002, .09)) * np.minimum(1, (.25 - np.arange(int(.25 * SR)) / SR) / .02)
    clap = banda(ruido(int(.18 * SR)), 1500, 900) * env(int(.18 * SR), .001, .045)
    hat = banda(ruido(int(.05 * SR)), 8000, 2500) * env(int(.05 * SR), .0005, .012)
    def pluck(f, d=.32):
        m = int(d * SR); t = np.arange(m) / SR
        return ((np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 9)).astype(np.float32)
    def bajo(f, d):
        m = int(d * SR); t = np.arange(m) / SR
        s = np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)
        e = np.minimum(1, t / .01) * np.exp(-t * 3) * np.minimum(1, (d - t) / .02)
        return (s * e).astype(np.float32)
    def pad(fs, d):
        m = int(d * SR); t = np.arange(m) / SR; s = np.zeros(m, dtype=np.float32)
        for f in fs:
            for det in (-.1, .1):
                s += np.sin(2 * np.pi * f * 2 ** (det / 12) * t).astype(np.float32)
        e = np.minimum(1, t / .3) * np.minimum(1, (d - t) / .4)
        return s / (2 * len(fs)) * e
    t = 0.0; k = 0
    fin = min(TOTAL, fin_voz + 4.0)
    while t < fin:
        ch = prog[k % 4]
        add(pad([nota(m + 12) for m in ch], bar + .2), t, .22)
        for b in range(4):
            tb = t + b * beat
            add(kick, tb, .38 if b in (0, 2) else .0)
            if b in (1, 3): add(clap, tb, .34)
            for h in range(2): add(hat, tb + h * beat / 2, .10 if h else .06)
            add(bajo(nota(ch[0] - 12 + (12 if b == 3 else 0)), beat * .9), tb, .26)
        arp = [ch[0] + 24, ch[1] + 24, ch[2] + 24, ch[1] + 24]
        for j in range(8):
            add(pluck(nota(arp[j % 4])), t + j * beat / 2, .22)
        t += bar; k += 1
    fo = int(2.0 * SR); i1 = int(fin * SR); o[max(0, i1 - fo):i1] *= np.linspace(1, 0, min(fo, i1))
    o[i1:] = 0
    fi = int(.25 * SR); o[:fi] *= np.linspace(0, 1, fi)
    return o / (np.abs(o).max() + 1e-9)

def fx_silbato(largo=.28):
    m = int(largo * SR); t = np.arange(m) / SR
    vib = 1 + .012 * np.sin(2 * np.pi * 38 * t)
    s = np.sin(2 * np.pi * 2950 * vib * t) + .6 * np.sin(2 * np.pi * 3420 * vib * t) + .15 * ruido(m)
    e = np.minimum(1, t / .015) * np.minimum(1, (largo - t) / .05)
    return (banda(s.astype(np.float32), 3100, 1400) * e * .5 * .35).astype(np.float32)

def fx_patada():
    m = int(.16 * SR); t = np.arange(m) / SR
    s = np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t * 25) + 55) / SR) * np.exp(-t * 30) + .5 * banda(ruido(m), 900, 600) * np.exp(-t * 60)
    return (s * .8).astype(np.float32)

def fx_whoosh(d=.45):
    m = int(d * SR); t = np.arange(m) / SR
    x = banda(ruido(m), 1600, 1300); e = np.sin(np.pi * t / d) ** 2
    return (x / (np.abs(x).max() + 1e-9) * e * .45).astype(np.float32)

_npop = [0]
def fx_pop():
    m = int(.09 * SR); t = np.arange(m) / SR
    _npop[0] += 1; f0 = 950 * 2 ** (((_npop[0] * 7) % 5 - 2) / 12)
    return (np.sin(2 * np.pi * np.cumsum(f0 * np.exp(-t * 12)) / SR) * np.exp(-t * 38) * .3).astype(np.float32)

def fx_ding():
    m = int(.9 * SR); t = np.arange(m) / SR
    return ((np.sin(2 * np.pi * 1318.5 * t) + .45 * np.sin(2 * np.pi * 1975.5 * t)) * np.exp(-t * 9) * .2).astype(np.float32)

def fx_error():
    m = int(.32 * SR); t = np.arange(m) / SR
    s = np.sign(np.sin(2 * np.pi * 155 * t)) * .5 + np.sin(2 * np.pi * 155 * t)
    return (banda(s.astype(np.float32), 600, 700) * np.minimum(1, t / .01) * np.minimum(1, (.32 - t) / .06) * .35).astype(np.float32)

def fx_red():
    m = int(.5 * SR); t = np.arange(m) / SR
    return (banda(ruido(m), 2500, 1800) * np.exp(-t * 7) * .35).astype(np.float32)

def fx_rebobina():
    m = int(.5 * SR); t = np.arange(m) / SR
    f = 300 + 1400 * (1 - t / .5)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .5) * .18).astype(np.float32)

LIB = {'silbato': fx_silbato, 'patada': fx_patada, 'whoosh': fx_whoosh, 'pop': fx_pop, 'ding': fx_ding,
       'error': fx_error, 'red': fx_red, 'rebobina': fx_rebobina}

def audio():
    D = json.load(open(f'{CARP}/voz/duraciones.json'))
    S, E, WT = tiempos()
    n = int(TOTAL * SR)
    voz = np.zeros(n, dtype=np.float32)
    for ln in L:
        a, sr = sf.read(f"{CARP}/voz/{ln['id']}.wav", dtype='float32'); assert sr == SR
        i0 = int(S[ln['id']] * SR); voz[i0:i0 + len(a)] += a[:n - i0]
    m = musica(max(E.values()))
    e = np.abs(voz); k = int(.12 * SR)
    e = np.convolve(e, np.ones(k) / k, mode='same'); e = np.clip(e / (e.max() + 1e-9) * 4, 0, 1)
    e = np.convolve(e, np.ones(int(.3 * SR)) / int(.3 * SR), mode='same')
    gm = .15 - .095 * e
    t_ = np.arange(n) / SR
    tramo = np.clip(np.minimum((t_ - 80.0) / .2, (86.9 - t_) / .2), 0, 1)
    gm = gm * (1 - tramo)
    fx = np.zeros(n, dtype=np.float32)
    ev = json.load(open(f'{CARP}/sfx.json')) if os.path.exists(f'{CARP}/sfx.json') else []
    for x in ev:
        s = LIB[x['k']]() * x.get('g', 1.0); i0 = int(x['t'] * SR); i1 = min(n, i0 + len(s))
        if i0 < n: fx[i0:i1] += s[:i1 - i0]
    mix = voz + m * gm + fx * .25
    mix /= max(1e-9, np.abs(mix).max()) / .9
    sf.write(f'{CARP}/mezcla_raw.wav', mix, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{CARP}/mezcla_raw.wav', '-af',
                    'alimiter=limit=0.7:level=false:attack=2:release=60,loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-ar', '48000', '-ac', '2', f'{CARP}/mezcla.wav'], check=True)
    # líneas que deben quedar «limpias» (sin música ni efectos ni limitador encima), p. ej. el nombre de la página al cierre
    for lid in cfg.get('voz_limpia', []):
        m2, _ = sf.read(f'{CARP}/mezcla.wav', dtype='float32')
        v, _ = sf.read(f'{CARP}/voz/{lid}.wav', dtype='float32')
        i0 = int(S[lid] * SR); i1 = i0 + len(v)
        seg = m2[i0:i1].mean(axis=1)
        act = np.abs(v) > 0.02
        g = float(np.sqrt(np.mean(seg[act] ** 2)) / (np.sqrt(np.mean(v[act] ** 2)) + 1e-9))
        a0, a1 = i0 - int(.25 * SR), i1 + int(.25 * SR)
        nuevo = np.zeros(a1 - a0, dtype=np.float32); nuevo[i0 - a0:i0 - a0 + len(v)] = v * g
        fade = np.ones(a1 - a0, dtype=np.float32); r = int(.2 * SR)
        fade[:r] = np.linspace(0, 1, r); fade[-r:] = np.linspace(1, 0, r)
        for c in range(m2.shape[1]):
            m2[a0:a1, c] = m2[a0:a1, c] * (1 - fade) + nuevo * fade
        sf.write(f'{CARP}/mezcla.wav', m2, SR)
        print(f'voz limpia en {lid}: ganancia {g:.2f}, pico {20*np.log10(np.abs(m2[a0:a1]).max()+1e-9):.1f} dBFS')
    print('audio listo')

def video():
    out = f'{CARP}/final.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{CARP}/cuadros/%05d.jpg', '-i', f'{CARP}/mezcla.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', str(TOTAL), out], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{CARP}/cuadros/00003.jpg', '-q:v', '2', f'{CARP}/portada.jpg'], check=True)
    print('video listo:', out)

if __name__ == '__main__':
    cmd = sys.argv[2]
    if cmd == 'tiempos': tiempos()
    elif cmd == 'sfx': sfx()
    elif cmd == 'audio': audio()
    elif cmd == 'preview': preview([float(x) for x in sys.argv[3].split(',')], int(sys.argv[4]) if len(sys.argv) > 4 else 540)
    elif cmd == 'frames': frames(int(sys.argv[3]) if len(sys.argv) > 3 else 2, int(sys.argv[4]) if len(sys.argv) > 4 else 0, int(sys.argv[5]) if len(sys.argv) > 5 else None)
    elif cmd == 'video': video()

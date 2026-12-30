import sys, json, subprocess
import numpy as np, soundfile as sf
sys.argv = ['build.py', 'pz12']
sys.path.insert(0, '/home/claude/sim3d')
import build
SR, TOTAL = 48000, 90.0
CARP = '/home/claude/sim3d/pz12'
TM = json.load(open(CARP + '/tiempos.json'))
S, E, WTS = TM['T'], TM['TE'], TM['WT']


def wt(lid, pref, n=0):
    k = 0
    for w, t in WTS[lid]:
        if w.lower().strip('¿?¡!.,:;«»').startswith(pref.lower()):
            if k == n:
                return t
            k += 1
    raise KeyError((lid, pref))


n = int(TOTAL * SR)
voz = np.zeros(n, dtype=np.float32)
for lid in S:
    a, sr = sf.read(f'{CARP}/voz/{lid}.wav', dtype='float32')
    assert sr == SR
    i0 = int(S[lid] * SR)
    voz[i0:i0 + len(a)] += a[:n - i0]
m = build.musica(E['L15'])
e = np.abs(voz); k = int(.12 * SR)
e = np.convolve(e, np.ones(k) / k, mode='same'); e = np.clip(e / (e.max() + 1e-9) * 4, 0, 1)
e = np.convolve(e, np.ones(int(.3 * SR)) / int(.3 * SR), mode='same')
gm = .15 - .095 * e
t_ = np.arange(n) / SR
a0, a1 = S['L15'] - 0.3, E['L15'] + 0.25
tramo = np.clip(np.minimum((t_ - a0) / .25, (a1 - t_) / .3), 0, 1)
gm = gm * (1 - tramo)
ev = []
for t0 in [S['L02'] - 0.15] + [S[f'L{i:02d}'] - 0.3 for i in range(3, 15)]:
    ev.append(('whoosh', t0, 1.0))
def wts(lid, p, n=0):
    try:
        return wt(lid, p, n)
    except KeyError:
        return None
for lid, p, dt in [('L01', 'promesa', -0.1), ('L01', 'nadie', -0.1), ('L02', 'capítulo', -0.1), ('L02', 'ficción', -0.1),
                   ('L03', 'canchita', -0.1), ('L03', 'jorge', -0.1), ('L03', 'coco', -0.1), ('L04', 'diez', -0.1),
                   ('L04', 'zapatillas', -0.1), ('L04', 'pelota', -0.1), ('L05', 'coco', -0.15), ('L06', 'trabajar', -0.1),
                   ('L07', 'camiseta', -0.1), ('L07', 'cosido', -0.1), ('L08', 'quizá', -0.1), ('L09', 'promete', -0.1),
                   ('L10', 'coco', -0.1), ('L11', 'todo', -0.1), ('L12', 'hombre', -0.1), ('L12', 'cronómetro', -0.1),
                   ('L12', 'libreta', -0.1), ('L13', 'quién', -0.15), ('L14', 'mándaselo', -0.1)]:
    x = wts(lid, p)
    if x is not None:
        ev.append(('pop', x + dt, 1.0))
for lid, p, k in [('L10', 'cocogol', 'ding'), ('L09', 'prometo', 'ding')]:
    x = wts(lid, p)
    if x is not None:
        ev.append((k, x - 0.15, 1.0))
ev.append(('patada', 0.42, 0.7))
ev.append(('patada', S['L03'] + 4.5, 0.6))
ev.append(('silbato', S['L11'] - 0.2, 0.8))
ev.append(('silbato', S['L12'] - 0.1, 0.5))
fx = np.zeros(n, dtype=np.float32)
for kk, t0, g in ev:
    s = build.LIB[kk]() * g
    i0 = int(t0 * SR); i1 = min(n, i0 + len(s))
    if 0 <= i0 < n:
        fx[i0:i1] += s[:i1 - i0]
fx = fx * (1 - tramo)
mix = voz + m * gm + fx * .25
mix /= max(1e-9, np.abs(mix).max()) / .9
sf.write(f'{CARP}/mezcla_raw.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{CARP}/mezcla_raw.wav', '-af',
                'alimiter=limit=0.7:level=false:attack=2:release=60,loudnorm=I=-14:TP=-1.5:LRA=11',
                '-ar', '48000', '-ac', '2', f'{CARP}/mezcla.wav'], check=True)
print('mezcla lista; música apagada en la marca:', round(a0, 2), '→', round(a1, 2))

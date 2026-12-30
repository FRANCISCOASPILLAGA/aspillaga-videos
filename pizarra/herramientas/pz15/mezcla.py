import sys, json, subprocess
import numpy as np, soundfile as sf
sys.argv = ['build.py', 'pz15']
sys.path.insert(0, '/home/claude/sim3d')
import build
SR, TOTAL = 48000, 90.0
CARP = '/home/claude/sim3d/pz15'
TM = json.load(open(CARP + '/tiempos.json'))
S, E, WTS = TM['T'], TM['TE'], TM['WT']


def wt(lid, pref, n=0):
    k = 0
    for w, t in WTS[lid]:
        if w.lower().strip('¿?¡!.,:;«»…').startswith(pref.lower()):
            if k == n:
                return t
            k += 1
    return None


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
ev = [('whoosh', 0.45, 0.7)]
for i in range(2, 15):
    ev.append(('whoosh', S[f'L{i:02d}'] - 0.15, 1.0))
pops = [('L01', '90'), ('L01', '120'), ('L02B', 'ifab'), ('L02B', 'vigentes'), ('L03', 'natural'), ('L03', 'artificial', 0),
        ('L03', 'híbrido'), ('L03', 'competición'), ('L04', 'largo'), ('L04', 'ancho'), ('L04', 'banda'), ('L05', 'internacionales'),
        ('L05', '100'), ('L05', '64'), ('L06', 'son'), ('L06', 'una'), ('L07', '9,15'), ('L07', 'yardas'), ('L07', 'reglas'),
        ('L08', 'grande'), ('L08', 'chica'), ('L08', 'penal'), ('L09', '9,15'), ('L09', 'sirve'), ('L09', 'regla'), ('L10', '7,32'),
        ('L10', '2,44'), ('L10', 'yardas'), ('L11', 'marcas'), ('L12', 'entra'), ('L12', 'sala'), ('L13', 'mándaselo'),
        ('L14', 'síguenos'), ('L14', 'jueves'), ('L14', 'regla'), ('L14', 'balón')]
for it in pops:
    x = wt(it[0], it[1], it[2] if len(it) > 2 else 0)
    if x is not None:
        ev.append(('pop', x - 0.12, 1.0))
for lid, p, kind, g in [('L01', 'valen', 'ding', 0.8), ('L03', 'siempre', 'ding', 0.6), ('L10', 'guárdalo', 'ding', 0.7),
                        ('L06', 'penal', 'silbato', 0.9), ('L11', 'amarilla', 'silbato', 0.8), ('L12', 'amarilla', 'silbato', 0.8),
                        ('L12', 'roja', 'silbato', 0.9), ('L12', 'roja', 'error', 0.6)]:
    x = wt(lid, p)
    if x is not None:
        ev.append((kind, x - 0.15, g))
x = wt('L06', 'línea', 1)
if x is not None:
    ev.append(('patada', x - 0.05, 0.9))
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
print('mezcla lista; eventos:', len(ev), '; música apagada en la marca:', round(a0, 2), '→', round(a1, 2))

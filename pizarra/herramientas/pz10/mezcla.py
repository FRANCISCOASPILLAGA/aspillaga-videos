import sys, json, subprocess
import numpy as np, soundfile as sf
sys.argv = ['build.py', 'pz10']
sys.path.insert(0, '/home/claude/sim3d')
import build
SR, TOTAL = 48000, 90.0
CARP = '/home/claude/sim3d/pz10'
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
m = build.musica(86.5)
e = np.abs(voz); k = int(.12 * SR)
e = np.convolve(e, np.ones(k) / k, mode='same'); e = np.clip(e / (e.max() + 1e-9) * 4, 0, 1)
e = np.convolve(e, np.ones(int(.3 * SR)) / int(.3 * SR), mode='same')
gm = .15 - .095 * e
t_ = np.arange(n) / SR
a0, a1 = wt('L10', 'la') - 0.35, E['L10'] + 0.25
tramo = np.clip(np.minimum((t_ - a0) / .25, (a1 - t_) / .3), 0, 1)
gm = gm * (1 - tramo)
ev = []
for t0 in [S['L02'] - 0.15, S['L03'] - 0.3, S['L04'] - 0.3, S['L05'] - 0.3, S['L06'] - 0.3, S['L07'] - 0.3, S['L08'] - 0.3, S['L09'] - 0.3]:
    ev.append(('whoosh', t0, 1.0))
ev.append(('pop', 1.6, 1.0))
for lid, p, dt in [('L03', 'perú', -0.1), ('L03', 'luego', -0.15), ('L04', 'bulgaria', -0.15), ('L04', 'marruecos', -0.15),
                   ('L04', 'cae', -0.1), ('L05', 'gana', -0.15), ('L05', 'escocia', -0.55), ('L05', 'irán', -0.55), ('L06', 'camerún', -0.2),
                   ('L06', 'italia', -0.2), ('L06', 'polonia', -0.2), ('L07', 'despide', -0.1), ('L07', 'martes', -0.1), ('L08', 'teófilo', -0.1),
                   ('L09', 'envíaselo', -0.1)]:
    ev.append(('pop', wt(lid, p) + dt, 1.0))
ev.append(('silbato', wt('L03', 'echan') - 0.12, 0.8))
ev.append(('ding', wt('L08', '10') - 0.25, 1.0))
ev.append(('ding', wt('L02', 'final') - 0.2, 0.6))
ev.append(('patada', 0.42, 0.8))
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

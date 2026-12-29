import sys, json, subprocess
import numpy as np, soundfile as sf
sys.argv = ['build.py', 'pz11']
sys.path.insert(0, '/home/claude/sim3d')
import build
SR, TOTAL = 48000, 90.0
CARP = '/home/claude/sim3d/pz11'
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
for t0 in [S['L02'] - 0.15, S['L03'] - 0.3, S['L04'] - 0.25, S['L05'] - 0.3, S['L06'] - 0.3, S['L07'] - 0.3, S['L08'] - 0.25,
           S['L09'] - 0.3, S['L10'] - 0.3, S['L11'] - 0.3, S['L12'] - 0.3, S['L13'] - 0.3, S['L14'] - 0.15]:
    ev.append(('whoosh', t0, 1.0))
for lid, p, dt in [('L01', 'inglaterra', -0.15), ('L01', 'media', -0.1), ('L03', 'soldados', -0.1), ('L03', 'cuero', -0.1),
                   ('L03', 'plumas', -0.1), ('L03', 'pelo', -0.1), ('L04', 'forma', -0.15), ('L05', 'siglos', -0.15), ('L05', 'todavía', -0.1),
                   ('L06', 'cancha', -0.15), ('L06', 'línea', -0.1), ('L07', 'pueblos', -0.1), ('L08', 'sábado', -0.15), ('L08', 'londres', -0.1),
                   ('L08', 'rey', -0.1), ('L09', 'manos', -0.15), ('L09', 'pies', -0.15), ('L10', 'lunes', -0.15), ('L10', 'nació', -0.1),
                   ('L11', 'correr', -0.15), ('L11', 'patear', -0.15), ('L11', 'blackheath', -0.15), ('L12', 'acortaron', -0.15),
                   ('L13', 'mándaselo', -0.1)]:
    ev.append(('pop', wt(lid, p) + dt, 1.0))
ev.append(('silbato', wt('L08', 'prohibieron') - 0.12, 0.8))
ev.append(('patada', wt('L03', 'abertura') - 0.1, 0.8))
ev.append(('patada', 0.42, 0.7))
ev.append(('ding', wt('L12', 'palabra') - 0.1, 1.0))
ev.append(('ding', wt('L02', 'final') - 0.2, 0.6))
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

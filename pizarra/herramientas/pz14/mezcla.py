import sys, json, subprocess
import numpy as np, soundfile as sf
sys.argv = ['build.py', 'pz14']
sys.path.insert(0, '/home/claude/sim3d')
import build
SR, TOTAL = 48000, 90.0
CARP = '/home/claude/sim3d/pz14'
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
m = build.musica(E['L16'])
m = m[:n] if len(m) >= n else np.concatenate([m, np.zeros(n - len(m), dtype=np.float32)])
e = np.abs(voz); k = int(.12 * SR)
e = np.convolve(e, np.ones(k) / k, mode='same'); e = np.clip(e / (e.max() + 1e-9) * 4, 0, 1)
e = np.convolve(e, np.ones(int(.3 * SR)) / int(.3 * SR), mode='same')
gm = .15 - .095 * e
t_ = np.arange(n) / SR
a0, a1 = S['L16'] - 0.3, E['L16'] + 0.25
tramo = np.clip(np.minimum((t_ - a0) / .25, (a1 - t_) / .3), 0, 1)
gm = gm * (1 - tramo)
ev = [('silbato', 0.12, 0.45), ('patada', wt('L01', 'clubes') - 0.1, 0.6)]
for lid, dt in [('L02', -0.15), ('L03', -0.3), ('L04', -0.25), ('L05', -0.3), ('L06', -0.3), ('L07', -0.25), ('L08', -0.3),
                ('L09', -0.3), ('L10', -0.3), ('L11', -0.3), ('L12', -0.3), ('L13', -0.3), ('L15', -0.15)]:
    ev.append(('whoosh', S[lid] + dt, 1.0))
for lid, p, dt in [('L01', 'ocho', -0.1), ('L01', 'cuatro', -0.05), ('L02', 'fechas', -0.1), ('L03', 'cienciano', -0.15),
                   ('L03', 'ida', -0.1), ('L03', 'vuelta', -0.1), ('L04', 'duelo', -0.1), ('L04', 'cusco', -0.15),
                   ('L04', 'jueves', -0.1), ('L06', 'melgar', -0.15), ('L06', 'real', -0.15),
                   ('L06', 'martes', -0.15), ('L06', 'bolivia', -0.1), ('L06', 'arequipa', -0.1), ('L07', 'pasa', -0.1),
                   ('L07', 'espera', -0.1), ('L08', 'huancayo', -0.2), ('L08', 'jueves', -0.15), ('L08', 'medellín', -0.1), ('L09', 'melgar', -0.15),
                   ('L09', 'huancayo', -0.15), ('L10', 'universitario', -0.15), ('L10', 'alianza', -0.15), ('L10', 'directo', -0.1),
                   ('L11', 'miércoles', -0.15), ('L11', 'luque', -0.15), ('L14', 'mándaselo', -0.12), ('L15', 'síguenos', -0.1)]:
    ev.append(('pop', wt(lid, p) + dt, 1.0))
ev.append(('error', wt('L05', 'pierde') - 0.12, 0.55))
ev.append(('error', wt('L01', 'eliminar') - 0.1, 0.4))
ev.append(('ding', wt('L09', 'cruzan') + 0.3, 0.7))
ev.append(('ding', wt('L12', 'sudamericana') - 0.15, 0.8))
ev.append(('ding', wt('L12', 'libertadores') - 0.15, 0.8))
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
print('mezcla lista; música apagada en la marca:', round(a0, 2), '→', round(a1, 2), '; eventos:', len(ev))

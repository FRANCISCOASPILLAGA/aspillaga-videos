"""Música animada propia + efectos de cancha suaves + mezcla con la voz (pz9, Cienciano 2003). v3
Correcciones del tribunal: una sola rejilla de compases desde 0,0 s (sin bombos dobles), colchones continuos,
efectos en las pausas y con compresión lateral fuerte por la voz, pitazo final en su hueco, rugido del gol tras «¡Gol!»."""
import json, re, numpy as np, soundfile as sf, subprocess
SR = 48000; DUR = 90.0; N = int(DUR*SR)
D = '/home/claude/sim3d/pz9'
TL = json.load(open(f'{D}/tl.json'))
def strip(w): return re.sub(r"[¿¡.,:;!?…]", '', w.lower())
def wt(seg, word=None, end=False):
    g = TL['seg'][seg]
    if word is None: return g['t0']
    for w in g['words']:
        if strip(w[0]).startswith(strip(word)): return g['t0'] + (w[2] if end else w[1])
    raise KeyError((seg, word))
T = lambda k: TL['seg'][k]['t0']
E = lambda k: TL['seg'][k]['t0'] + TL['seg'][k]['dur']
rng = np.random.default_rng(7)
_V,_VS = sf.read(f'{D}/voz_total.wav')
def vend(seg):   # fin real de la voz del segmento (umbral −50 dBFS)
    a=int(T(seg)*_VS);b=int(E(seg)*_VS);x=np.abs(_V[a:b]);idx=np.where(x>10**(-50/20))[0];return (a+idx[-1])/_VS if len(idx) else E(seg)
def gap_after(t0,t1):   # primer silencio ≥0,1 s entre t0 y t1
    a=int(t0*_VS);b=int(t1*_VS);x=np.abs(_V[a:b])>10**(-50/20);w=int(.1*_VS)
    for i in range(0,len(x)-w,int(.01*_VS)):
        if not x[i:i+w].any(): return (a+i)/_VS
    return t0
def t_(d): return np.arange(int(d*SR))/SR
def nota(m): return 440*2**((m-69)/12)
def add(buf, t, x, g=1.0):
    s = int(round(t*SR))
    if s >= len(buf) or s < 0: return
    e = min(len(buf), s+len(x)); buf[s:e] += g*x[:e-s]
def bp_noise(d, lo, hi):
    n = rng.standard_normal(int(d*SR)); F = np.fft.rfft(n); f = np.fft.rfftfreq(len(n), 1/SR)
    F[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(F, len(n)); return y/np.abs(y).max()
# ---------- instrumentos ----------
def kick():
    t = t_(.32); f = 45+80*np.exp(-t*28); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)*.95 + .15*bp_noise(.32, 1500, 6000)*np.exp(-t*80)
def clap():
    t = t_(.22); n = bp_noise(.22, 900, 6500)
    env = np.exp(-t*24)*(1+.6*np.exp(-((t-.012)/.004)**2)+.5*np.exp(-((t-.024)/.004)**2))
    return n*env*.55 + .2*np.sin(2*np.pi*190*t)*np.exp(-t*30)
def hat(open_=False):
    d = .16 if open_ else .045; t = t_(d); return bp_noise(d, 7000, 16000)*np.exp(-t*(18 if open_ else 90))*.28
def bass(m, d):
    t = t_(d); f = nota(m); x = sum(np.sin(2*np.pi*f*h*t)/h**1.3 for h in range(1, 6))
    return .5*x*np.minimum(1, t/.008)*np.exp(-t*2.2)*np.minimum(1, (d-t)/.03)
def pluck(m, d=.5, dec=6):
    t = t_(d); f = nota(m)
    x = np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2*f*t)*np.exp(-t*10)+.2*np.sin(2*np.pi*3*f*t)*np.exp(-t*14)
    return x*np.exp(-t*dec)*np.minimum(1, t/.003)*.3
def pad(ms, d, att=.35, rel=.9):
    t = t_(d); x = np.zeros_like(t)
    for m in ms:
        for det in (-.12, 0, .13):
            f = nota(m)*(1+det/100); x += sum(np.sin(2*np.pi*f*h*t+h*det)/h**1.8 for h in range(1, 5))
    env = np.minimum(1, t/att)*np.minimum(1, (d-t)/rel); return .07*x*env
def crash(d=2.2):
    t = t_(d); return bp_noise(d, 3500, 15000)*np.exp(-t*2.2)*.5
def riser(d):
    t = t_(d); n = bp_noise(d, 400, 9000); f = 200+1800*(t/d)**2
    return (n*.5+np.sin(2*np.pi*np.cumsum(f)/SR)*.25)*(t/d)**2*.6
# ---------- música: una sola rejilla desde 0,0 s ----------
BPM = 116; B = 60/BPM; BAR = 4*B
PROG = [(57, [69, 72, 76]), (53, [65, 69, 72]), (48, [64, 67, 72]), (55, [67, 71, 74])]   # Am F C G
kick7 = wt('g7', 'suave')+.05; tk_in = wt('g7', 'mete')+.05; tgol = wt('g7', 'Gol')
SECC = [(0, 'groove'), (T('g1'), 'full'), (T('g5'), 'suave'), (T('g6'), 'tension'), (T('g7'), 'build'),
        (tgol-.2, 'campeon'), (T('g8'), 'groove'), (T('g9'), 'tension'), (T('g10')-.9, 'campeon'),
        (T('g11'), 'suave'), (T('g12'), 'groove'), (88.68, 'fin')]
def kind_at(t):
    k = SECC[0][1]
    for t0, kk in SECC:
        if t >= t0-1e-6: k = kk
    return k
mus = np.zeros(N+SR*4)
nb = int(np.ceil(DUR/B))
for bi in range(nb):                       # pulso a pulso sobre la rejilla común
    tb = bi*B; kd = kind_at(tb); bar = bi//4; beat = bi % 4
    root, ch = PROG[bar % 4]
    if kd in ('groove', 'full', 'campeon'):
        if beat in (0, 2) or kd == 'campeon': add(mus, tb, kick(), .9 if beat in (0, 2) else .45)
        if beat in (1, 3): add(mus, tb, clap(), .55)
        add(mus, tb, hat(), .7); add(mus, tb+B/2, hat(beat == 3), .7)
        for h in range(2): add(mus, tb+h*B/2, bass(root-24+(12 if (beat*2+h) % 4 == 3 else 0), B/2*.95), .55)
        for h in range(2): e = beat*2+h; add(mus, tb+h*B/2, pluck(ch[e % 3]+(12 if e >= 4 else 0), .45, 7), .5 if kd == 'campeon' else .35)
        if kd == 'campeon':
            mel = [76, 79, 81, 79] if bar % 2 == 0 else [76, 74, 72, 74]; add(mus, tb, pluck(mel[beat]+12, .8, 3.5), .55)
    elif kd == 'suave':
        add(mus, tb, pluck(ch[beat % 3], .6, 5), .3)
        if beat == 0: add(mus, tb, bass(root-24, BAR*.9), .35)
    elif kd in ('tension', 'build'):
        if beat == 0: add(mus, tb, kick(), .45)
        elif kd == 'tension': add(mus, tb, kick(), .22)
        add(mus, tb+B/2, hat(), .45); add(mus, tb, pluck(root-12+(7 if beat % 2 else 0), .5, 4), .22)
    if beat == 0 and kd in ('suave', 'tension', 'build', 'campeon', 'full', 'groove'):
        v = {'suave': 1.45, 'tension': 1.4, 'build': 1.1, 'campeon': .8, 'full': .5, 'groove': .4}[kd]
        notes = [c-12 for c in ch] if kd in ('suave', 'campeon', 'full', 'groove') else [root-12, root-5]
        add(mus, tb, pad(notes, BAR+1.0), v)          # colchón que se solapa con el siguiente: sin huecos
# tiro libre: subida y redoble hasta que entra la pelota; golpe al entrar
tp = wt('g7', 'Patea')
add(mus, tp-.2, riser(tk_in-tp+.2), .9)
r_ = tp
while r_ < tk_in:
    q = (r_-tp)/(tk_in-tp); add(mus, r_, clap(), .15+.35*q); r_ += B/(2+2*q)
add(mus, tk_in, crash(), .9); add(mus, tk_in, kick(), 1.0); add(mus, tgol, crash(), .7)
add(mus, 0.0, crash(1.6), .55); add(mus, 0.0, kick(), .7)      # arranque desde el primer cuadro
TEND = vend('g12')+.05; add(mus, TEND, crash(), .6); add(mus, TEND, kick(), .8); add(mus, TEND, pad([57, 64, 69, 72], 1.25, .05, 1.0), 1.5)
mus = mus[:N]; mus /= np.abs(mus).max()
fo = int(1.2*SR); mus[-fo:] *= np.linspace(1, 0, fo)
# ---------- efectos ----------
def whistle(d=.38, f=2950):
    t = t_(d); fm = f*(1+.012*np.sin(2*np.pi*38*t)); x = np.sin(2*np.pi*np.cumsum(fm)/SR)
    am = .65+.35*np.sin(2*np.pi*38*t+1); env = np.minimum(1, t/.02)*np.minimum(1, (d-t)/.04)
    return x*am*env*.3 + .05*bp_noise(d, 2000, 6000)*env
def thump(a=.8):
    t = t_(.16); f = 60+90*np.exp(-t*40); return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*22)*.8 + .25*bp_noise(.16, 2000, 7000)*np.exp(-t*120))*a/.8
def swish():
    t = t_(.5); return bp_noise(.5, 1500, 7000)*np.sin(np.pi*t/.5)**2*np.exp(-t*3)*.45
def roar(d=3.2, peak=.5, att=.35):
    t = t_(d); n = bp_noise(d, 250, 2600); am = .75+.25*np.sin(2*np.pi*3.1*t)*np.sin(2*np.pi*.7*t)
    env = np.minimum(1, t/att)*np.exp(-np.maximum(0, t-1.4)*1.2); return n*am*env*peak
def ooh(d=1.6):
    t = t_(d); x = sum(np.sin(2*np.pi*f*t)*w for f, w in ((210, .5), (320, .3), (630, .12)))*(1+.1*bp_noise(d, 50, 400))
    return x*np.sin(np.pi*np.minimum(1, t/d))**1.5*.25
def popfx(a=.16):
    t = t_(.09); f = 900-5000*t; return a*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*45)
def ding(a=.22):
    t = t_(1.0); return a*np.exp(-t*4)*(np.sin(2*np.pi*1318*t)+.5*np.sin(2*np.pi*1975*t))
fx = np.zeros(N+SR*5)
hk = T('g0')+.9                                  # gancho: patada, red y rugido en la pausa
add(fx, hk, thump(), 1); add(fx, hk+.93/.62, swish(), .9)
add(fx, wt('g0', 'Plate', end=True)+.02, roar(2.2, .3), 1)
for w in ('ida', 'vuelta', 'tiro', 'final'): add(fx, wt('g1', w)-.05, popfx(), 1)
for w in ('Alianza', 'Universidad', 'Santos', 'Atlético'): add(fx, wt('g2', w)-.05, popfx(), 1)
g4a, g4b = wt('g4', 'Cienciano'), wt('g4', '3')+.1
for i in range(6): add(fx, g4a+i*(g4b-g4a)/6, popfx(.12), 1)
add(fx, wt('g5', '2300'), popfx(), 1)
add(fx, gap_after(T('g6')+1.0, T('g6')+2.6)+.01, whistle(.32), 1); add(fx, wt('g6', 'expulsan'), ooh(1.6), .8)     # 1.ª expulsión, en la pausa
add(fx, kick7, thump(), 1); add(fx, tk_in, swish(), 1)                                                          # tiro libre
add(fx, wt('g7', 'arquero', end=True)+.02, roar(.5, .18, .2), 1); add(fx, wt('g7', 'Gol')+.06, roar(3.4, 1.0, .15), 1)                                               # rugido: pausa y después de «¡Gol!»
tsi = wt('g8', 'Si')-.1; add(fx, T('g8')+(.36+.3)/1.3*(tsi-T('g8')), thump(.5), 1)                               # lección: el balón choca con la barrera
add(fx, vend('g8')+.02, whistle(.34), .8)                                                                           # 2.ª expulsión
fw = E('g9')+.05
for k_, d_ in ((0, .2), (.26, .2), (.52, .4)): add(fx, fw+k_, whistle(d_), 1)                                     # pitazo final en su hueco
add(fx, fw+.95, roar(3.6, .4), 1)
add(fx, vend('g10')+.01, ding(), 1)                                                                                 # tras «…club peruano.»
add(fx, wt('g11', 'delantero')-.05, popfx(), 1); add(fx, vend('g11')+.01, ding(), 1)                              # tras «…paraguayo.»
add(fx, wt('g12', 'Envíaselo')-.05, popfx(), 1)
fx = fx[:N]
sf.write(f'{D}/musica.wav', np.stack([mus, mus], 1).astype(np.float32), SR)
sf.write(f'{D}/efectos.wav', np.stack([fx, fx], 1).astype(np.float32), SR)
# ---------- mezcla: música y efectos se agachan cuando habla la voz ----------
fc = ("[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,asplit=3[v][vk][vk2];[1:a]volume=0.17[m];[2:a]volume=0.42[f];"
      "[m][vk]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=420:makeup=1[md];"
      "[f][vk2]sidechaincompress=threshold=0.01:ratio=10:attack=5:release=200:makeup=1[fd];"
      "[v][md][fd]amix=inputs=3:duration=first:normalize=0,highpass=f=50,loudnorm=I=-14:TP=-1.5:LRA=9[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/voz_total.wav', '-i', f'{D}/musica.wav', '-i', f'{D}/efectos.wav',
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-ac', '2', f'{D}/mezcla.wav'], check=True)
print('mezcla lista', 'pitazo1', round(gap_after(T('g6')+1.0, T('g6')+2.6),2), 'pitazo2', round(vend('g8'),2), 'ding', round(vend('g10'),2), round(vend('g11'),2), 'final', round(vend('g12'),2))

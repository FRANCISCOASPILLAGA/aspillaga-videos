import sys, json, re
sys.argv = ['build.py', 'pz12']
sys.path.insert(0, '/home/claude/sim3d')
import build
from num2words import num2words
def silabas2(s):
    w = s.strip('¿?¡!.,:;«»')
    if re.fullmatch(r'\d+', w):
        w = num2words(int(w), lang='es')
    return max(1, len(re.findall(r'[aeiouáéíóúü]+', w.lower())))
build.silabas = silabas2
S, E, WT = build.tiempos()
js = open('/home/claude/sim3d/pz12/tiempos.js').read()
d = {}
for line in js.strip().split('\n'):
    k, v = line[len('window.'):].split('=', 1)
    d[k] = json.loads(v.rstrip(';'))
json.dump(d, open('/home/claude/sim3d/pz12/tiempos.json', 'w'), ensure_ascii=False)
print({k: (S[k], E[k]) for k in S})

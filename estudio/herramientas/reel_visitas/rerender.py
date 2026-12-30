import sys
rangos = [(13.9, 18.3), (58.2, 62.8)]
sys.argv = ['build.py', 'x']
import build as B
B.html_doc()
ks = []
for t0, t1 in rangos:
    ks += [(k, round((k + 0.5) / B.FPS, 4)) for k in range(int(t0 * B.FPS), int(t1 * B.FPS))]
B.capturar(ks, f'{B.BASE}/frames', 92, workers=2)
print('re-render ok', len(ks))

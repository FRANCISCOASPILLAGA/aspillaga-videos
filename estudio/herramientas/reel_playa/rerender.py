import sys
sys.argv = ['build.py', 'x']
import build as B
B.html_doc()
rangos = [tuple(map(float, r.split('-'))) for r in (open('rangos.txt').read().split())]
ks = [(k, round((k + 0.5) / B.FPS, 4)) for k in range(int(B.COVER * B.FPS), int(B.TOTAL * B.FPS)) if any(a <= (k + 0.5) / B.FPS <= b for a, b in rangos)]
B.capturar(ks, f'{B.BASE}/frames', 92, workers=2)
print('re-render ok', len(ks))

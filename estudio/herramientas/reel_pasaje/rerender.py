import sys
sys.argv = ['build.py', 'x']
import build as B
B.html_doc()
t0 = 52.5
ks = [(k, round((k + 0.5) / B.FPS, 4)) for k in range(int(t0 * B.FPS), int(B.TOTAL * B.FPS))]
B.capturar(ks, f'{B.BASE}/frames', 92, workers=2)
print('re-render ok', len(ks))

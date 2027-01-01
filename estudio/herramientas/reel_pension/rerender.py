import sys
sys.argv = ['build.py', 'x']
import build as B
B.html_doc()
rangos = [(14.5, 19.6), (43.2, 47.3), (86.0, 90.0)]
ks = [(k, round((k + 0.5) / B.FPS, 4)) for k in range(int(B.COVER * B.FPS), int(B.TOTAL * B.FPS)) if any(a <= (k + 0.5) / B.FPS <= b for a, b in rangos)]
B.capturar(ks, f'{B.BASE}/frames', 92, workers=2)
print('re-render ok', len(ks))

"""Historieta de 4 viñetas con cuadros limpios del propio video (Tuvalu) + versión 3:4 para TikTok."""
import sys, os
AQ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQ); sys.path.insert(0, '/home/claude/comun')
import render_molde24 as R
import vineta_reel as V
ts = [2.6, 16.9, 36.0, 49.9]
cuadros = [R.cuadro_limpio(t) for t in ts]
pies = ['La pista es tu cancha', 'En Lima caben 100+', 'Crean tierra nueva', 'Tuvalu en el corazón']
recortes = [(40, 420, 1040, 1445), (30, 640, 630, 1255), (40, 600, 1040, 1625), (0, 740, 1080, 1847)]
salida = sys.argv[1] if len(sys.argv) > 1 else f'{AQ}/vineta_04_tuvalu.jpg'
print(V.hacer(cuadros, pies, 'Un país donde la pista es cancha', salida, recortes))

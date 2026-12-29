import os, sys, re
sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas')
sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas/reel_pantallita')
import personajes as P
import fondos as F
import assets3 as A
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
Hc = 900; c = max(3, Hc // 220)

def compadre(mood='feliz'):
    s = A.vendedor()
    s = s.replace('#E07B39', '#2E8B57').replace('#C9662A', '#24734A')   # polo verde
    s = re.sub(r'<rect x="166" y="214" width="30" height="20"[^>]*/>', '', s)  # sin fotocheck
    s = s.replace("P.cara", "P.cara")
    # cambiar el ánimo de la cara
    import personajes as PP
    neutro = PP.cara(150, 108, 'neutro', '#3B2416')
    return s.replace(neutro, PP.cara(150, 108, mood, '#3B2416'))

def prestamista(mood='feliz'):
    s = A.luis(mood)
    return s.replace('#B4532A', '#3D5A99').replace('#C9653A', '#4A6BB0')  # chaqueta azul acero (no terno)

for m in ('feliz', 'preocupada', 'triste'):
    P.render(prestamista(m), f'{out}/el_{m}.png', Hc, c)
for m in ('feliz', 'neutro', 'preocupada'):
    P.render(compadre(m), f'{out}/compadre_{m}.png', Hc, c)
P.render(P.funcionario(), f'{out}/conciliador.png', Hc, c)
for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
    P.oficial(n, f'{out}/{n}.png', Hc, c)
F.render(F.casa(), f'{out}/bg_casa.png')
F.render(F.estudio(), f'{out}/bg_estudio.png')
F.render(A.indecopi(), f'{out}/bg_oficina.png')
import shutil
shutil.copy('/home/claude/aspillaga-videos/estudio/herramientas/logo_2x.png', f'{out}/logo_2x.png')
print(sorted(os.listdir(out)))

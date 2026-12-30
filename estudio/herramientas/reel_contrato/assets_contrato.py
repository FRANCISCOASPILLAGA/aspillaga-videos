"""Reel 1 del miércoles 30-dic-2026 («error que cuesta caro», laboral): contrato que «vence» el 31 de diciembre.
Personajes en el estilo plano del Estudio (contorno crema #FFF7EC): Diego (operario de almacén, chaleco naranja),
su jefe (el dueño serio del carrusel del 29-dic). Fondos: almacén (nuevo), casa de noche con «FELIZ 2026» y el set del Estudio.
Uso: python3 assets_contrato.py img
"""
import os, sys, shutil, subprocess
H_ = '/home/claude/aspillaga-videos/estudio/herramientas'
sys.path.insert(0, H_); sys.path.insert(0, f'{H_}/reel_ebriedad'); sys.path.insert(0, f'{H_}/carrusel')
import personajes as P
import fondos as F
import assets_ebriedad as E
import assets_carr as C

S = P.S
W, H = F.W, F.H


def diego(mood='feliz'):
    """operario: camisa azul, chaleco naranja con cintas reflectivas, jean y botines"""
    s = E.martin(mood)
    s = s.replace('#B83B3B', '#3B6FB6').replace('#CC4A4A', '#4A7EC4')          # camisa azul
    s = s.replace('#3A4A63', '#2E4A73')                                        # jean
    s = s.replace('#F2E6D0', '#DCE8F3')                                        # cuello claro
    # quitar las franjas del suéter y poner el chaleco encima del torso
    import re
    s = re.sub(r'<g stroke="#FFFFFF" stroke-width="5" opacity=".55" fill="none">.*?</g>', '', s, flags=re.S)
    s = re.sub(r'<g fill="#4A7EC4">.*?</g>', '', s, flags=re.S)
    chaleco = ('<path d="M96 192 Q118 182 136 184 L142 304 H90 Z" fill="#FF8A1F" stroke="#FFF7EC" stroke-width="3" stroke-linejoin="round"/>'
               '<path d="M204 192 Q182 182 164 184 L158 304 H210 Z" fill="#FF8A1F" stroke="#FFF7EC" stroke-width="3" stroke-linejoin="round"/>'
               '<rect x="92" y="238" width="48" height="10" fill="#E8EEF3"/><rect x="160" y="238" width="48" height="10" fill="#E8EEF3"/>'
               '<rect x="91" y="270" width="50" height="10" fill="#E8EEF3"/><rect x="159" y="270" width="50" height="10" fill="#E8EEF3"/>'
               '<rect x="168" y="200" width="26" height="18" rx="3" fill="#FFFFFF" stroke="#C9CDD3" stroke-width="2"/>')
    marca = '<rect x="138" y="140" width="24" height="40"'
    i = s.index(marca)
    return s[:i] + chaleco + s[i:]


def almacen(cartel=True):
    """almacén de una distribuidora: estantes metálicos con cajas, puerta enrollable y piso de cemento con franja amarilla"""
    est = ''
    for x0 in (30, 700):
        est += f'<rect x="{x0}" y="150" width="14" height="650" fill="#2F5D8C"/><rect x="{x0 + 336}" y="150" width="14" height="650" fill="#2F5D8C"/>'
        for y in (300, 470, 640, 790):
            est += f'<rect x="{x0}" y="{y}" width="350" height="12" fill="#F28C28"/>'
        for k, y in enumerate((300, 470, 640)):
            for j in range(4):
                w_ = 70 + (j * 13 + k * 7) % 18; hh = 70 + (j * 11 + k * 5) % 40
                xx = x0 + 22 + j * 80
                col = ['#C99A5B', '#B8874A', '#D6AA6B', '#C08F52'][(j + k) % 4]
                est += f'<rect x="{xx}" y="{y - hh}" width="{w_}" height="{hh}" rx="3" fill="{col}"/>'
                est += f'<rect x="{xx}" y="{y - hh + 10}" width="{w_}" height="6" fill="#8A6236" opacity=".55"/>'
                est += f'<rect x="{xx + w_ / 2 - 9}" y="{y - hh}" width="18" height="{hh}" fill="#E8D9B8" opacity=".35"/>'
    puerta = ''.join(f'<rect x="400" y="{y}" width="280" height="6" fill="#8E99A6"/>' for y in range(240, 640, 22))
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="pa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E3E8EE"/><stop offset="1" stop-color="#C9D2DC"/></linearGradient>
<linearGradient id="pi" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9AA3AD"/><stop offset="1" stop-color="#858F9A"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#pa)"/>
{''.join(f'<rect x="{x}" y="0" width="4" height="820" fill="#D3DAE2"/>' for x in range(90, W, 180))}
<rect x="0" y="40" width="{W}" height="14" fill="#2F3E50"/>
{''.join(f'<rect x="{x}" y="54" width="120" height="16" rx="4" fill="#FFF6D6"/><ellipse cx="{x + 60}" cy="96" rx="90" ry="34" fill="#FFF6D6" opacity=".35"/>' for x in (120, 480, 840))}
<rect x="390" y="230" width="300" height="420" rx="6" fill="#B7C1CC"/>{puerta}
<rect x="390" y="222" width="300" height="16" fill="#6B7685"/>
{'<rect x="420" y="130" width="240" height="70" rx="10" fill="#0F1D3A"/><text x="540" y="177" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="34" fill="#FFD24A">ALMACÉN</text>' if cartel else ''}
{est}
<rect x="0" y="800" width="{W}" height="{H - 800}" fill="url(#pi)"/>
<rect x="0" y="796" width="{W}" height="10" fill="#6B7685"/>
<rect x="0" y="930" width="{W}" height="18" fill="#F2C14E"/>
{''.join(f'<rect x="{x}" y="930" width="30" height="18" fill="#1F2A37" transform="skewX(-30)"/>' for x in range(560, 1700, 80))}
<ellipse cx="540" cy="1010" rx="560" ry="40" fill="#000000" opacity=".10"/>
</svg>'''


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    Hc = 900; c = max(3, Hc // 220)
    for m in ('feliz', 'preocupada', 'triste', 'neutro'):
        P.render(diego(m), f'{out}/diego_{m}.png', Hc, c)
    P.render(C.dueno('serio'), f'{out}/jefe.png', Hc, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', Hc, c)
    F.render(almacen(), f'{out}/bg_almacen.png')
    F.render(almacen(False), f'{out}/bg_almacen_sin.png')
    F.render(E.casa_noche(), f'{out}/bg_casa_noche.png')
    F.render(E.estudio_reel(), f'{out}/bg_estudio.png')
    shutil.copy(f'{H_}/logo_2x.png', f'{out}/logo_2x.png')
    print(sorted(os.listdir(out)))

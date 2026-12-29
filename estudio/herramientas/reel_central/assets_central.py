"""Reel 1 del martes 29-dic-2026: «Pagaste tu deuda y sigues en la central de riesgo» (molde pantallita y píldoras).
Personajes: Gladys (bodeguera, blusa violeta y mandil), asesor del banco (funcionario). Fondos nuevos: bodega y agencia bancaria.
Uso: python3 assets_central.py <carpeta_img>
"""
import os, sys
sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas')
sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas/reel_pantallita')
import personajes as P
import fondos as F
import assets3 as A

W, H = F.W, F.H

def gladys(mood='feliz'):
    s = P.mama(mood).replace('#1F8A7A', '#6C4AB6').replace('#25A08E', '#7E5CC8')
    mandil = ('<path d="M116 198 H184 L192 304 H108 Z" fill="#F4EBD8" stroke="#FFF7EC" stroke-width="3" stroke-linejoin="round"/>'
              '<rect x="132" y="246" width="36" height="26" rx="5" fill="#E3D3B4"/>'
              '<path d="M116 198 L104 184 M184 198 L196 184" stroke="#E3D3B4" stroke-width="6" stroke-linecap="round"/>')
    marca = '<circle cx="150" cy="226" r="4" fill="#D9DEE5"/><circle cx="150" cy="252" r="4" fill="#D9DEE5"/>'
    return s.replace(marca, mandil)

def asesor():
    return P.funcionario().replace('#3F4650', '#17707A')   # chaleco azul petróleo del banco (no es terno)

def bodega():
    estantes = []
    colores = ['#E5484D', '#F2B632', '#2E8B57', '#3B78C2', '#E07B39', '#8E44AD', '#16A085', '#D35400']
    for fila, y in enumerate((190, 330, 470)):
        x = 600; k = fila * 3
        while x < 1010:
            c = colores[k % len(colores)]
            if k % 3 == 0:   # botellas
                estantes.append(f'<rect x="{x}" y="{y + 24}" width="30" height="96" rx="10" fill="{c}"/><rect x="{x + 9}" y="{y + 8}" width="12" height="22" rx="4" fill="{c}"/><rect x="{x + 4}" y="{y + 60}" width="22" height="22" rx="3" fill="#FFFFFF" opacity=".85"/>')
                x += 42
            elif k % 3 == 1:  # cajas
                estantes.append(f'<rect x="{x}" y="{y + 40}" width="54" height="80" rx="6" fill="{c}"/><rect x="{x + 8}" y="{y + 56}" width="38" height="14" rx="3" fill="#FFFFFF" opacity=".8"/>')
                x += 64
            else:  # latas
                for j in range(2):
                    estantes.append(f'<rect x="{x}" y="{y + 70 - j * 46}" width="36" height="46" rx="7" fill="{c}"/><rect x="{x}" y="{y + 84 - j * 46}" width="36" height="10" fill="#FFFFFF" opacity=".7"/>')
                x += 46
            k += 1
    losas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="3" fill="#B89B74" opacity=".6"/>' for y in range(860, H, 52))
    losas += ''.join(f'<rect x="{x}" y="830" width="3" height="{H - 830}" fill="#B89B74" opacity=".45"/>' for x in range(0, W, 120))
    casas = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{520 - y}" fill="{c}"/>' for x, y, w, c in [(76, 330, 90, '#F2C9A0'), (170, 290, 80, '#BFD9C2'), (254, 350, 110, '#F5E0A8'), (368, 310, 40, '#D9B8E8')])
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="pared" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF1C9"/><stop offset="1" stop-color="#F6DDA0"/></linearGradient>
<linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7DC3F2"/><stop offset="1" stop-color="#D6EEFB"/></linearGradient>
<linearGradient id="piso" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E6D2B0"/><stop offset="1" stop-color="#D5BD95"/></linearGradient>
<linearGradient id="most" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9A6A3E"/><stop offset="1" stop-color="#7C5230"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#pared)"/>
<rect x="0" y="0" width="{W}" height="70" fill="#C8453B"/>
{''.join(f'<path d="M{x} 70 q30 34 60 0 z" fill="{["#C8453B", "#F4EBD8"][i % 2]}"/>' for i, x in enumerate(range(0, W, 60)))}
<rect x="56" y="150" width="372" height="390" rx="12" fill="#FFFFFF"/>
<rect x="70" y="164" width="344" height="362" fill="url(#cielo)"/>
<circle cx="360" cy="220" r="30" fill="#FFE08A"/>
{casas}
<rect x="70" y="512" width="344" height="14" fill="#9BB27A"/>
<rect x="236" y="164" width="10" height="362" fill="#FFFFFF"/>
<rect x="580" y="150" width="450" height="490" rx="10" fill="#8A5A36"/>
<rect x="594" y="164" width="422" height="462" fill="#6B4227"/>
{''.join(f'<rect x="594" y="{y}" width="422" height="14" fill="#A8774A"/>' for y in (306, 446, 586))}
{''.join(estantes)}
<rect x="540" y="640" width="{W - 540}" height="190" rx="10" fill="url(#most)"/>
<rect x="540" y="632" width="{W - 540}" height="20" rx="6" fill="#B98A57"/>
<rect x="580" y="560" width="150" height="80" rx="10" fill="#5B6B7D"/><rect x="596" y="574" width="118" height="34" rx="4" fill="#BFE3B5"/>
<rect x="840" y="590" width="80" height="50" rx="20" fill="#FFFFFF" opacity=".85"/>
{''.join(f'<circle cx="{850 + (i % 4) * 18}" cy="{604 + (i // 4) * 16}" r="7" fill="{colores[i % 8]}"/>' for i in range(8))}
<rect x="0" y="830" width="{W}" height="{H - 830}" fill="url(#piso)"/>
<rect x="0" y="822" width="{W}" height="12" fill="#C8453B" opacity=".8"/>
{losas}
<ellipse cx="300" cy="1010" rx="320" ry="30" fill="#000" opacity=".10"/>
</svg>'''

def banco():
    losas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="2" fill="#AEB9C6" opacity=".7"/>' for y in range(860, H, 56))
    ventanillas = ''.join(
        f'<rect x="{x}" y="380" width="150" height="250" rx="6" fill="#BFDFF2" opacity=".65"/><rect x="{x}" y="380" width="150" height="14" fill="#1F5E8C"/>'
        f'<rect x="{x + 20}" y="560" width="110" height="60" rx="6" fill="#2F3B4C"/><rect x="{x + 28}" y="568" width="94" height="40" rx="3" fill="#8FD0F0"/>'
        for x in (560, 730, 900))
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EEF4FA"/><stop offset="1" stop-color="#DCE7F2"/></linearGradient>
<linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D3DCE6"/><stop offset="1" stop-color="#BFCAD6"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#m)"/>
<rect x="0" y="0" width="{W}" height="56" fill="#1F5E8C"/>
<rect x="0" y="56" width="{W}" height="10" fill="#F2B632"/>
<rect x="60" y="130" width="380" height="230" rx="14" fill="#FFFFFF" stroke="#C3D0DC" stroke-width="5"/>
<rect x="78" y="148" width="344" height="40" rx="8" fill="#1F5E8C"/>
<rect x="96" y="210" width="210" height="18" rx="6" fill="#9FB2C6"/><rect x="96" y="244" width="290" height="14" rx="6" fill="#C9D5E1"/><rect x="96" y="272" width="250" height="14" rx="6" fill="#C9D5E1"/><rect x="96" y="300" width="180" height="14" rx="6" fill="#C9D5E1"/>
<rect x="540" y="330" width="{W - 540}" height="40" fill="#1F5E8C"/>
{ventanillas}
<rect x="540" y="630" width="{W - 540}" height="200" fill="#E9EEF3"/><rect x="540" y="624" width="{W - 540}" height="16" fill="#B7C3CF"/>
{''.join(f'<rect x="{x}" y="640" width="6" height="190" fill="#C9D3DE"/>' for x in (712, 882))}
<rect x="60" y="680" width="12" height="150" rx="6" fill="#8C96A3"/><rect x="250" y="680" width="12" height="150" rx="6" fill="#8C96A3"/>
<path d="M72 700 Q160 730 250 700" stroke="#C8453B" stroke-width="10" fill="none"/>
<rect x="0" y="830" width="{W}" height="{H - 830}" fill="url(#p)"/>
<rect x="0" y="822" width="{W}" height="12" fill="#1F5E8C" opacity=".85"/>
{losas}
<rect x="455" y="700" width="56" height="74" rx="10" fill="#B5683E"/>
<g fill="#3E8E5A"><ellipse cx="483" cy="660" rx="24" ry="46"/><ellipse cx="455" cy="674" rx="18" ry="36" transform="rotate(-24 455 674)"/><ellipse cx="511" cy="674" rx="18" ry="36" transform="rotate(24 511 674)"/></g>
</svg>'''

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    Hc = 900; c = max(3, Hc // 220)
    for m in ('feliz', 'triste', 'preocupada'):
        P.render(gladys(m), f'{out}/gladys_{m}.png', Hc, c)
    P.render(asesor(), f'{out}/asesor.png', Hc, c)
    P.render(A.vendedor(), f'{out}/vendedor.png', Hc, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', Hc, c)
    F.render(bodega(), f'{out}/bg_bodega.png')
    F.render(banco(), f'{out}/bg_banco.png')
    F.render(A.indecopi(), f'{out}/bg_indecopi.png')
    F.render(F.casa(), f'{out}/bg_casa.png')
    F.render(F.estudio(), f'{out}/bg_estudio.png')
    import shutil
    shutil.copy('/home/claude/aspillaga-videos/estudio/herramientas/logo_2x.png', f'{out}/logo_2x.png')
    print('ok', sorted(os.listdir(out)))

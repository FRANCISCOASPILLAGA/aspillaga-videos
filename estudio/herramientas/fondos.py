"""Fondos de escena (1080 x 1060 de escenario), dibujados en SVG y renderizados a PNG al 110 %.
Uso: python3 fondos.py <carpeta_salida>
"""
import os, subprocess, sys

W, H = 1080, 1060

def aeropuerto(amanecer=False, noche=False):
    cielo = ('#FFC98A', '#FFE6C4', '#BFE0FF') if amanecer else (('#0A1430', '#14244A', '#243A66') if noche else ('#6FB2F2', '#A9D3FB', '#D6EBFF'))
    mull = ''.join(f'<rect x="{x}" y="36" width="14" height="430" fill="#46566B"/>' for x in range(170, 1080, 180))
    estrellas = ''.join(f'<circle cx="{(i*137)%1080}" cy="{60 + (i*71)%300}" r="{1.6 + (i%3)*0.8}" fill="#FFFFFF" opacity="{0.5 + (i%4)*0.12}"/>' for i in range(46)) + '<circle cx="1012" cy="262" r="30" fill="#F5F1DC"/><circle cx="1026" cy="253" r="26" fill="#14244A"/>' if noche else ''
    nubes = '' if (amanecer or noche) else '<g fill="#FFFFFF" opacity=".9"><ellipse cx="250" cy="140" rx="90" ry="26"/><ellipse cx="310" cy="124" rx="60" ry="26"/><ellipse cx="760" cy="190" rx="110" ry="28"/><ellipse cx="830" cy="172" rx="62" ry="26"/></g>'
    sol = '<circle cx="860" cy="330" r="70" fill="#FFF1C9" opacity=".95"/>' if amanecer else ''
    losas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="2" fill="#B7C3D1" opacity=".7"/>' for y in range(520, H, 70))
    losas += ''.join(f'<rect x="{x}" y="466" width="2" height="{H-466}" fill="#B7C3D1" opacity=".45"/>' for x in range(0, W, 180))
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{cielo[0]}"/><stop offset=".55" stop-color="{cielo[1]}"/><stop offset="1" stop-color="{cielo[2]}"/></linearGradient>
<linearGradient id="piso" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DCE3EC"/><stop offset="1" stop-color="#C3CEDA"/></linearGradient>
<linearGradient id="muro" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EEF2F7"/><stop offset="1" stop-color="#DDE4ED"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#muro)"/>
<rect x="0" y="36" width="{W}" height="430" fill="url(#cielo)"/>
{sol}{nubes}{estrellas}
<path d="M0 392 Q180 372 360 386 T720 380 T1080 388 L1080 466 L0 466 Z" fill="{'#2E3B55' if noche else '#9DB4A0'}" opacity=".85"/>
<rect x="0" y="420" width="{W}" height="46" fill="{'#3A4558' if noche else '#7D8A99'}"/>{''.join(f'<circle cx="{x}" cy="432" r="4" fill="#FFD24A"/>' for x in range(30, W, 90)) if noche else ''}
<g fill="#FFFFFF" opacity=".85">{''.join(f'<rect x="{x}" y="440" width="44" height="6" rx="3"/>' for x in range(20, W, 110))}</g>
<rect x="912" y="250" width="26" height="150" fill="#5E6B7A"/><rect x="890" y="226" width="70" height="34" rx="8" fill="#4B5868"/><rect x="896" y="232" width="58" height="14" rx="4" fill="#BFE0FF"/>
{mull}
<rect x="0" y="26" width="{W}" height="16" fill="#3C4A5D"/><rect x="0" y="460" width="{W}" height="14" fill="#3C4A5D"/>
<rect x="0" y="474" width="{W}" height="{H-474}" fill="url(#piso)"/>
{losas}
<ellipse cx="540" cy="1010" rx="560" ry="40" fill="#FFFFFF" opacity=".18"/>
</svg>'''

def casa():
    tablas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="3" fill="#9C6B40" opacity=".55"/>' for y in range(840, H, 44))
    tablas += ''.join(f'<rect x="{x}" y="{y}" width="3" height="44" fill="#9C6B40" opacity=".45"/>' for i, y in enumerate(range(840, H, 44)) for x in range(120 + (i % 2) * 150, W, 300))
    edif = '<g fill="#88AECB">' + ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{420-y}" />' for x, y, w in [(676, 300, 60), (742, 250, 70), (818, 320, 52), (876, 270, 64), (946, 330, 50)]) + '</g>'
    ventanas = '<g fill="#D9ECF8">' + ''.join(f'<rect x="{x}" y="{y}" width="10" height="12"/>' for x in range(690, 1000, 26) for y in range(290, 410, 34) if (x * 7 + y) % 3) + '</g>'
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="pared" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7EBDA"/><stop offset="1" stop-color="#EBD9C1"/></linearGradient>
<linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8FCBF5"/><stop offset="1" stop-color="#D8EEFB"/></linearGradient>
<linearGradient id="piso" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C99766"/><stop offset="1" stop-color="#B38152"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#pared)"/>
{''.join(f'<rect x="{x}" y="0" width="2" height="840" fill="#E3CDB0" opacity=".6"/>' for x in range(60, W, 120))}
<rect x="650" y="90" width="380" height="380" rx="10" fill="#FFFFFF"/>
<rect x="666" y="106" width="348" height="348" fill="url(#cielo)"/>
<circle cx="960" cy="160" r="34" fill="#FFE08A"/>
{edif}{ventanas}
<rect x="836" y="106" width="10" height="348" fill="#FFFFFF"/><rect x="666" y="276" width="348" height="10" fill="#FFFFFF"/>
<rect x="636" y="466" width="408" height="18" rx="6" fill="#FFFFFF"/>
<rect x="80" y="120" width="250" height="180" rx="8" fill="#8A5A36"/>
<rect x="94" y="134" width="222" height="152" fill="#BFE3F4"/>
<path d="M94 286 L160 200 L206 250 L246 196 L316 286 Z" fill="#5F8F6B"/>
<path d="M246 196 L262 216 L232 216 Z" fill="#FFFFFF"/>
<circle cx="290" cy="164" r="16" fill="#FFE08A"/>
<rect x="40" y="600" width="520" height="170" rx="40" fill="#C9902F"/>
<rect x="60" y="540" width="480" height="120" rx="36" fill="#D9A441"/>
<rect x="30" y="610" width="70" height="170" rx="30" fill="#C08629"/><rect x="500" y="610" width="70" height="170" rx="30" fill="#C08629"/>
<rect x="70" y="770" width="18" height="40" fill="#6B4A2E"/><rect x="512" y="770" width="18" height="40" fill="#6B4A2E"/>
<rect x="0" y="820" width="{W}" height="{H-820}" fill="url(#piso)"/>
<rect x="0" y="812" width="{W}" height="14" fill="#E8D5BC"/>
{tablas}
<ellipse cx="540" cy="975" rx="420" ry="62" fill="#B5483D" opacity=".85"/>
<ellipse cx="540" cy="975" rx="360" ry="46" fill="#D8A44A" opacity=".6"/>
<rect x="940" y="690" width="70" height="120" rx="12" fill="#B5683E"/>
<g fill="#3E8E5A"><ellipse cx="975" cy="650" rx="30" ry="56"/><ellipse cx="940" cy="670" rx="22" ry="44" transform="rotate(-24 940 670)"/><ellipse cx="1010" cy="670" rx="22" ry="44" transform="rotate(24 1010 670)"/></g>
</svg>'''

def estudio():
    colores = ['#6A2232', '#1F3358', '#C9A040', '#2E5E4E', '#F1E6D2', '#8A3B2E', '#3B4F7A', '#B88A2E']
    libros = []
    for fila, y in enumerate((150, 300, 450, 600)):
        x = 52
        i = fila * 3
        while x < 300:
            w = 22 + (i * 7) % 14; h = 112 - (i * 5) % 26
            libros.append(f'<rect x="{x}" y="{y + 120 - h}" width="{w}" height="{h}" rx="3" fill="{colores[i % len(colores)]}"/>')
            libros.append(f'<rect x="{x + 4}" y="{y + 120 - h + 14}" width="{w - 8}" height="4" fill="#E8C96A" opacity=".8"/>')
            x += w + 4; i += 1
    tablas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="3" fill="#2A1C13" opacity=".7"/>' for y in range(860, H, 46))
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="pared" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#18305A"/><stop offset="1" stop-color="#112445"/></linearGradient>
<radialGradient id="foco" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#7FB2FF" stop-opacity=".55"/><stop offset=".6" stop-color="#4C82D9" stop-opacity=".18"/><stop offset="1" stop-color="#4C82D9" stop-opacity="0"/></radialGradient>
<linearGradient id="piso" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5A3E2B"/><stop offset="1" stop-color="#46301F"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#pared)"/>
{''.join(f'<rect x="{x}" y="0" width="3" height="830" fill="#0E1F3C" opacity=".7"/>' for x in range(360, W, 140))}
<ellipse cx="430" cy="560" rx="330" ry="420" fill="url(#foco)"/>
<rect x="30" y="110" width="292" height="700" rx="8" fill="#6B4A2E"/>
<rect x="44" y="124" width="264" height="672" fill="#4E3421"/>
{''.join(f'<rect x="44" y="{y}" width="264" height="14" fill="#7A5535"/>' for y in (270, 420, 570, 720))}
{''.join(libros)}
<rect x="0" y="830" width="{W}" height="{H-830}" fill="url(#piso)"/>
<rect x="0" y="818" width="{W}" height="16" fill="#C9A040" opacity=".85"/>
{tablas}
<rect x="610" y="760" width="420" height="70" rx="8" fill="#6B4A2E"/><rect x="622" y="770" width="396" height="10" fill="#8A6442"/>
<rect x="960" y="690" width="56" height="74" rx="10" fill="#B5683E"/>
<g fill="#3E8E5A"><ellipse cx="988" cy="650" rx="24" ry="46"/><ellipse cx="960" cy="664" rx="18" ry="36" transform="rotate(-24 960 664)"/><ellipse cx="1016" cy="664" rx="18" ry="36" transform="rotate(24 1016 664)"/></g>
<g>{''.join(f'<rect x="{x}" y="{714 + (k % 2) * 8}" width="18" height="{46 - (k % 2) * 8}" rx="2" fill="{colores[k % len(colores)]}"/>' for k, x in enumerate(range(640, 760, 22)))}</g>
<ellipse cx="430" cy="1012" rx="300" ry="26" fill="#000000" opacity=".22"/>
</svg>'''


def terminal():
    losas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="2" fill="#B9AE9C" opacity=".6"/>' for y in range(800, H, 60))
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F4EADB"/><stop offset="1" stop-color="#E6D8C2"/></linearGradient>
<linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D9CDB8"/><stop offset="1" stop-color="#C7B89F"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#m)"/>
<rect x="0" y="300" width="{W}" height="14" fill="#C9A040" opacity=".55"/>
<rect x="0" y="790" width="{W}" height="{H-790}" fill="url(#p)"/>
<rect x="0" y="780" width="{W}" height="16" fill="#8C7B62"/>
{losas}
<rect x="560" y="360" width="500" height="380" rx="20" fill="#DCE6EE" stroke="#B7C3D1" stroke-width="6"/>
<rect x="580" y="380" width="460" height="340" rx="12" fill="#BFD6EA"/>
<path d="M580 640 Q700 600 820 630 T1040 620 L1040 720 L580 720 Z" fill="#9DB4A0"/>
<rect x="0" y="0" width="{W}" height="40" fill="#5A4A3A"/>
</svg>'''

def juzgado():
    paneles = ''.join(f'<rect x="{x}" y="60" width="150" height="600" rx="10" fill="#7E5638" stroke="#6A472D" stroke-width="6"/>' for x in range(20, W, 180))
    tablas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="3" fill="#3A2718" opacity=".6"/>' for y in range(850, H, 46))
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<rect width="{W}" height="{H}" fill="#8A603F"/>
{paneles}
<rect x="0" y="0" width="{W}" height="40" fill="#5A3E2B"/>
<rect x="0" y="826" width="{W}" height="{H-826}" fill="#5A3E2B"/>
{tablas}
</svg>'''

def render(svg, out, escala=1.1):
    tmp = out + '.svg'; open(tmp, 'w').write(svg)
    subprocess.run(['rsvg-convert', '-w', str(int(W * escala)), tmp, '-o', out], check=True)
    os.remove(tmp)

if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    render(aeropuerto(), f'{o}/bg_aeropuerto.png')
    render(aeropuerto(True), f'{o}/bg_aeropuerto_amanecer.png')
    render(aeropuerto(noche=True), f'{o}/bg_aeropuerto_noche.png')
    render(casa(), f'{o}/bg_casa.png')
    render(estudio(), f'{o}/bg_estudio.png')
    render(terminal(), f'{o}/bg_terminal.png')
    render(juzgado(), f'{o}/bg_juzgado.png')
    print('ok')

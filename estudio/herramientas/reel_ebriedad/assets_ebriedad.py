"""Reel 2 del martes 29-dic-2026 («error que cuesta caro», penal): conducir después de brindar en Año Nuevo.
Personajes y fondos propios en el estilo plano del Estudio (contorno crema #FFF7EC):
Martín (suéter rojo de fiesta), su esposa y su hijo (personajes de la serie), policía de tránsito (sin logos),
fondos: sala de noche con fuegos artificiales, calle de noche, calle con control policial; autos (el de Martín y un taxi).
Uso: python3 assets_ebriedad.py <carpeta_img>
"""
import os, sys, shutil
sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas')
import personajes as P
import fondos as F

S = P.S
W, H = F.W, F.H


def martin(mood='feliz'):
    piel = '#D29A70'; pelo = '#1A1512'; sw = '#B83B3B'; sw2 = '#CC4A4A'; cam = '#F2E6D0'; pant = '#3A4A63'
    return f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<rect x="118" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<rect x="152" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<ellipse cx="128" cy="446" rx="30" ry="12" fill="#3B2A1E" {S}/>
<ellipse cx="172" cy="446" rx="30" ry="12" fill="#3B2A1E" {S}/>
<rect x="74" y="180" width="28" height="140" rx="13" fill="{sw}" {S}/>
<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>
<rect x="198" y="180" width="28" height="140" rx="13" fill="{sw}" {S}/>
<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>
<path d="M88 186 Q150 162 212 186 L220 306 H80 Z" fill="{sw}" {S}/>
<path d="M132 176 H168 L160 214 H140 Z" fill="{cam}"/>
<path d="M132 176 L150 200 L168 176" fill="none" stroke="#D9CBB2" stroke-width="3"/>
<g stroke="#FFFFFF" stroke-width="5" opacity=".55" fill="none"><path d="M96 236 H204"/><path d="M94 262 H206"/></g>
<g fill="{sw2}"><rect x="112" y="240" width="10" height="18" rx="3"/><rect x="146" y="240" width="10" height="18" rx="3"/><rect x="180" y="240" width="10" height="18" rx="3"/></g>
<rect x="138" y="140" width="24" height="40" fill="{piel}" {S}/>
<ellipse cx="88" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="212" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{piel}" {S}/>
<path d="M88 100 Q84 36 150 36 Q216 36 212 100 Q204 70 180 62 Q158 76 126 66 Q100 72 88 100 Z" fill="{pelo}" {S}/>
{P.cara(150, 108, mood, pelo)}
</svg>'''


COPA_SVG = ('<path d="M{x0} {y0}h40l-4 28a16 16 0 0 1-32 0z" fill="#FFF3C4" stroke="#FFF7EC" stroke-width="3"/>'
            '<path d="M{x1} {y1}h32l-2 14a14 14 0 0 1-28 0z" fill="#F2C14E"/>'
            '<path d="M{xs} {ys}v22M{xb} {yb}h24" stroke="#FFF7EC" stroke-width="5" stroke-linecap="round"/>')

def copa_en(x, y):
    """copa con el pie en (x, y): la copa queda arriba de la mano"""
    return COPA_SVG.format(x0=x - 20, y0=y - 72, x1=x - 16, y1=y - 60, xs=x, ys=y - 26, xb=x - 12, yb=y - 3)

def martin_brindis(mood='feliz'):
    s = martin(mood)
    piel = '#D29A70'; sw = '#B83B3B'
    brazo_viejo = f'<rect x="198" y="180" width="28" height="140" rx="13" fill="{sw}" {S}/>\n<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>'
    assert brazo_viejo in s
    brazo = (f'<path d="M206 196 L244 120" stroke="#FFF7EC" stroke-width="34" stroke-linecap="round"/>'
             f'<path d="M206 196 L244 120" stroke="{sw}" stroke-width="28" stroke-linecap="round"/>'
             f'<circle cx="248" cy="112" r="16" fill="{piel}" {S}/>' + copa_en(250, 98))
    return s.replace(brazo_viejo, '').replace('</svg>', brazo + '</svg>')

def esposa_brindis(mood='feliz'):
    s = P.mama(mood)
    piel = '#E2AE86'; saco = '#1F8A7A'
    brazo_viejo = f'<rect x="74" y="180" width="28" height="140" rx="13" fill="{saco}" {S}/>\n<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>'
    assert brazo_viejo in s
    brazo = (f'<path d="M94 196 L56 120" stroke="#FFF7EC" stroke-width="34" stroke-linecap="round"/>'
             f'<path d="M94 196 L56 120" stroke="{saco}" stroke-width="28" stroke-linecap="round"/>'
             f'<circle cx="52" cy="112" r="16" fill="{piel}" {S}/>' + copa_en(50, 98))
    return s.replace(brazo_viejo, '').replace('</svg>', brazo + '</svg>')

def policia():
    piel = '#B98258'; unif = '#5B6B3A'; unif2 = '#4A5830'; pant = '#3B4A26'; chal = '#C9EE3A'; chal2 = '#B5D92E'
    return f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<rect x="118" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<rect x="152" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<ellipse cx="128" cy="446" rx="30" ry="12" fill="#141414" {S}/>
<ellipse cx="172" cy="446" rx="30" ry="12" fill="#141414" {S}/>
<rect x="74" y="180" width="28" height="140" rx="13" fill="{unif}" {S}/>
<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>
<rect x="198" y="180" width="28" height="140" rx="13" fill="{unif}" {S}/>
<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>
<path d="M88 186 Q150 162 212 186 L220 306 H80 Z" fill="{unif}" {S}/>
<path d="M94 190 Q150 172 206 190 L214 306 H86 Z" fill="{chal}" stroke="#FFF7EC" stroke-width="3"/>
<path d="M136 182 H164 L158 306 H142 Z" fill="{unif2}"/>
<g fill="#E8EEF3" opacity=".95"><rect x="90" y="246" width="44" height="12"/><rect x="166" y="246" width="44" height="12"/><rect x="88" y="276" width="46" height="12"/><rect x="166" y="276" width="48" height="12"/></g>
<rect x="138" y="140" width="24" height="40" fill="{piel}" {S}/>
<ellipse cx="88" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="212" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{piel}" {S}/>
<path d="M86 84 Q86 32 150 30 Q214 32 214 84 Z" fill="{unif2}" {S}/>
<path d="M80 82 H220 Q222 96 206 98 H94 Q78 96 80 82 Z" fill="#1F2A14" {S}/>
<circle cx="150" cy="58" r="11" fill="#D9B44A"/>
{P.cara(150, 112, 'neutro', '#1A1512')}
</svg>'''


def auto(color='#D9534F', taxi=False):
    """Auto de costado (hacia la derecha), plano y redondeado."""
    letrero = ('<rect x="250" y="38" width="110" height="34" rx="8" fill="#1F2A37"/>'
               '<text x="305" y="63" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="24" fill="#F2C14E">TAXI</text>') if taxi else ''
    cuadros = '<g fill="#1F2A37">' + ''.join(f'<rect x="{x}" y="186" width="16" height="16"/>' for x in range(150, 470, 32)) + '</g>' if taxi else ''
    return f'''<svg width="640" height="300" viewBox="0 0 640 300" xmlns="http://www.w3.org/2000/svg">
<ellipse cx="320" cy="282" rx="280" ry="14" fill="#000" opacity=".25"/>
{letrero}
<path d="M60 200 Q60 150 120 146 L190 140 Q230 84 300 78 L400 78 Q460 82 500 140 L560 150 Q600 158 600 200 L600 236 Q600 250 586 250 L74 250 Q60 250 60 236 Z" fill="{color}" stroke="#FFF7EC" stroke-width="5"/>
<path d="M214 140 Q246 96 300 92 L340 92 L340 140 Z" fill="#BFE3F4" stroke="#FFF7EC" stroke-width="3"/>
<path d="M356 92 L400 92 Q446 96 476 140 L356 140 Z" fill="#BFE3F4" stroke="#FFF7EC" stroke-width="3"/>
{cuadros}
<rect x="578" y="176" width="22" height="20" rx="6" fill="#FFF3B0"/>
<rect x="60" y="180" width="16" height="22" rx="5" fill="#E5484D"/>
<rect x="250" y="166" width="40" height="8" rx="4" fill="#00000033"/><rect x="400" y="166" width="40" height="8" rx="4" fill="#00000033"/>
<circle cx="170" cy="250" r="44" fill="#1F2A37" stroke="#FFF7EC" stroke-width="5"/><circle cx="170" cy="250" r="18" fill="#C7CDD6"/>
<circle cx="480" cy="250" r="44" fill="#1F2A37" stroke="#FFF7EC" stroke-width="5"/><circle cx="480" cy="250" r="18" fill="#C7CDD6"/>
</svg>'''


def patrullero():
    return '''<svg width="640" height="320" viewBox="0 0 640 320" xmlns="http://www.w3.org/2000/svg">
<ellipse cx="320" cy="302" rx="280" ry="14" fill="#000" opacity=".25"/>
<rect x="262" y="46" width="56" height="26" rx="8" fill="#2F6BFF" stroke="#FFF7EC" stroke-width="3"/>
<rect x="322" y="46" width="56" height="26" rx="8" fill="#E5484D" stroke="#FFF7EC" stroke-width="3"/>
<path d="M40 220 Q40 170 100 166 L170 160 Q210 104 280 98 L380 98 Q440 102 480 160 L540 170 Q580 178 580 220 L580 256 Q580 270 566 270 L54 270 Q40 270 40 256 Z" fill="#F4F6F8" stroke="#FFF7EC" stroke-width="5"/>
<path d="M194 160 Q226 116 280 112 L320 112 L320 160 Z" fill="#9CC3DE" stroke="#FFF7EC" stroke-width="3"/>
<path d="M336 112 L380 112 Q426 116 456 160 L336 160 Z" fill="#9CC3DE" stroke="#FFF7EC" stroke-width="3"/>
<rect x="44" y="196" width="534" height="26" fill="#2E7D32"/>
<circle cx="150" cy="270" r="44" fill="#1F2A37" stroke="#FFF7EC" stroke-width="5"/><circle cx="150" cy="270" r="18" fill="#C7CDD6"/>
<circle cx="460" cy="270" r="44" fill="#1F2A37" stroke="#FFF7EC" stroke-width="5"/><circle cx="460" cy="270" r="18" fill="#C7CDD6"/>
</svg>'''


def casa_noche():
    tablas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="3" fill="#7A4E2E" opacity=".55"/>' for y in range(840, H, 44))
    banderines = ''.join(f'<path d="M{x} 70 L{x + 64} 70 L{x + 32} 128 Z" fill="{c}"/>' for x, c in zip(range(40, 1040, 80), ['#F2C14E', '#E5484D', '#2A9D8F', '#F2C14E', '#E5484D', '#2A9D8F', '#F2C14E', '#E5484D', '#2A9D8F', '#F2C14E', '#E5484D', '#2A9D8F', '#F2C14E']))
    letras = ''.join(f'<text x="{x + 32}" y="104" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="30" fill="#0F1D3A">{ch}</text>'
                     for x, ch in zip(range(200, 1040, 80), 'FELIZ 2026'))
    fuegos = ''
    for cx, cy, col in [(830, 372, '#FFD24A'), (930, 384, '#FF6B9A'), (880, 456, '#6BE3FF')]:
        fuegos += ''.join(f'<line x1="{cx}" y1="{cy}" x2="{cx + 24 * c}" y2="{cy + 24 * s}" stroke="{col}" stroke-width="4" stroke-linecap="round"/>'
                          for c, s in [(1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7)])
        fuegos += f'<circle cx="{cx}" cy="{cy}" r="9" fill="#FFFFFF"/>'
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="pa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F4D9AE"/><stop offset="1" stop-color="#E6C08C"/></linearGradient>
<linearGradient id="ci" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B1B3A"/><stop offset="1" stop-color="#26407A"/></linearGradient>
<linearGradient id="pi" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A8713F"/><stop offset="1" stop-color="#8E5B30"/></linearGradient>
<radialGradient id="lam" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FFF1C2" stop-opacity=".85"/><stop offset="1" stop-color="#FFF1C2" stop-opacity="0"/></radialGradient></defs>
<rect width="{W}" height="{H}" fill="url(#pa)"/>
<rect x="0" y="600" width="{W}" height="12" fill="#D9B98A"/>
<rect x="770" y="326" width="216" height="176" rx="12" fill="#FFFFFF"/>
<rect x="781" y="337" width="194" height="154" fill="url(#ci)"/>
{fuegos}
<rect x="874" y="337" width="7" height="154" fill="#FFFFFF"/><rect x="781" y="410" width="194" height="7" fill="#FFFFFF"/>
<rect x="760" y="498" width="236" height="12" rx="6" fill="#FFFFFF"/>
<rect x="0" y="820" width="{W}" height="{H - 820}" fill="url(#pi)"/>
<rect x="0" y="812" width="{W}" height="14" fill="#E8D5BC"/>
{tablas}
<ellipse cx="540" cy="990" rx="430" ry="56" fill="#000" opacity=".14"/>
</svg>'''


def calle_noche(control=False, fuegos=False):
    edif = ''
    for x, y, w, c in [(0, 300, 170, '#24345E'), (180, 220, 150, '#2C3E6E'), (340, 330, 130, '#22325A'), (480, 250, 170, '#2B3D6B'), (660, 310, 140, '#24345E'), (810, 200, 170, '#2C3E6E'), (990, 290, 120, '#22325A')]:
        if fuegos:   # escena final: los techos altos quedan 45 px o más bajo el recuadro de arriba
            y = max(y, 245)
        edif += f'<rect x="{x}" y="{y}" width="{w}" height="{720 - y}" fill="{c}"/>'
        edif += ''.join(f'<rect x="{xx}" y="{yy}" width="18" height="24" rx="3" fill="#FFD98A" opacity="{.9 if (xx * 3 + yy) % 5 else .25}"/>'
                        for xx in range(x + 16, x + w - 24, 36) for yy in range(y + 24, 690, 52))
    faroles = ''.join(f'<rect x="{x}" y="430" width="10" height="300" fill="#4A5568"/><path d="M{x - 30} 432 Q{x + 5} 404 {x + 40} 432 Z" fill="#4A5568"/>'
                      f'<ellipse cx="{x + 5}" cy="470" rx="90" ry="70" fill="#FFE9A8" opacity=".18"/><circle cx="{x + 5}" cy="438" r="10" fill="#FFF3C4"/>' for x in (120, 560, 1000))
    lineas = ''.join(f'<rect x="{x}" y="884" width="90" height="12" rx="6" fill="#F4F6F8" opacity=".85"/>' for x in range(20, W, 170))
    ctrl = ''
    if False:
        ctrl = ('<rect x="760" y="560" width="250" height="120" rx="12" fill="#F2C14E" stroke="#0F1D3A" stroke-width="6"/>'
                '<text x="885" y="636" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="44" fill="#0F1D3A">CONTROL</text>'
                '<rect x="790" y="680" width="12" height="70" fill="#4A5568"/><rect x="970" y="680" width="12" height="70" fill="#4A5568"/>'
                + ''.join(f'<path d="M{x} 840 L{x + 26} 760 L{x + 52} 840 Z" fill="#FF7A1A" stroke="#FFF7EC" stroke-width="3"/><rect x="{x + 12}" y="790" width="28" height="10" fill="#FFFFFF"/>' for x in (600, 690, 780)))
    fu = ''
    if fuegos:
        for cx, cy, col in [(410, 272, '#FFD24A'), (735, 272, '#FF6B9A')]:   # 28 px o más bajo el recuadro y 10 px sobre el techo más cercano (y 310)
            fu += ''.join(f'<line x1="{cx}" y1="{cy}" x2="{cx + 25 * c}" y2="{cy + 25 * s}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
                          for c, s in [(1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7)]) + f'<circle cx="{cx}" cy="{cy}" r="10" fill="#FFFFFF"/>'
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="ci" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A1633"/><stop offset="1" stop-color="#2A3F78"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#ci)"/>

{''.join(f'<circle cx="{x}" cy="{y}" r="3" fill="#FFFFFF" opacity=".8"/>' for x, y in [(80, 60), (260, 40), (420, 120), (640, 50), (760, 160), (1010, 60), (340, 180)])}
{fu}
{edif}
<rect x="0" y="720" width="{W}" height="40" fill="#5A6472"/>
<rect x="0" y="756" width="{W}" height="10" fill="#C7CDD6"/>
<rect x="0" y="766" width="{W}" height="{H - 766}" fill="#2E3440"/>
{lineas}
{faroles}
{ctrl}
</svg>'''


def conos():
    return '''<svg width="300" height="140" viewBox="0 0 300 140" xmlns="http://www.w3.org/2000/svg">''' + ''.join(
        f'<path d="M{x} 132 L{x + 38} 12 L{x + 76} 132 Z" fill="#FF7A1A" stroke="#FFF7EC" stroke-width="5" stroke-linejoin="round"/><rect x="{x + 18}" y="66" width="40" height="14" fill="#FFFFFF"/><rect x="{x - 6}" y="126" width="88" height="12" rx="4" fill="#C2410C"/>' for x in (14, 112, 210)) + '</svg>'

def copa():
    return '''<svg width="60" height="120" viewBox="0 0 60 120" xmlns="http://www.w3.org/2000/svg">
<path d="M8 6h44l-4 34a18 18 0 0 1-36 0z" fill="#FFF3C4" stroke="#FFF7EC" stroke-width="4"/><path d="M11 22h38l-2 18a17 17 0 0 1-34 0z" fill="#F2C14E"/>
<circle cx="24" cy="32" r="3" fill="#fff"/><circle cx="34" cy="26" r="2.5" fill="#fff"/>
<path d="M30 58v44M14 110h32" stroke="#FFF7EC" stroke-width="6" stroke-linecap="round"/></svg>'''

def llaves():
    return '''<svg width="110" height="90" viewBox="0 0 110 90" xmlns="http://www.w3.org/2000/svg">
<circle cx="26" cy="30" r="20" fill="none" stroke="#C9CDD3" stroke-width="7"/><path d="M40 42l46 30M70 62l8-10M80 69l8-10" stroke="#D9B44A" stroke-width="9" stroke-linecap="round"/>
<rect x="8" y="50" width="26" height="34" rx="8" fill="#1F2A37" stroke="#FFF7EC" stroke-width="3"/></svg>'''

def estudio_reel():
    import re
    s = F.estudio()
    s = re.sub(r'<g fill="#3E8E5A">.*?</g>', '', s, count=1)
    s = s.replace('<rect x="960" y="690" width="56" height="74" rx="10" fill="#B5683E"/>', '')
    s = s.replace('<rect x="610" y="760" width="420" height="70" rx="8" fill="#6B4A2E"/><rect x="622" y="770" width="396" height="10" fill="#8A6442"/>', '')
    s = re.sub(r'<g><rect x="6[0-9]{2}" y="7[0-9]{2}".*?</g>', '', s, count=1, flags=re.S)
    s = re.sub(r'<rect x="\d+" y="(1[5-9]\d|2[0-6]\d)" width="\d+" height="\d+" rx="3" fill="#[0-9A-F]{6}"/>', '', s)
    s = re.sub(r'<rect x="\d+" y="(1[6-9]\d|2[0-6]\d)" width="\d+" height="4" fill="#E8C96A" opacity=".8"/>', '', s)
    s = s.replace('<rect x="30" y="110" width="292" height="700" rx="8" fill="#6B4A2E"/>', '<rect x="30" y="232" width="292" height="578" rx="8" fill="#6B4A2E"/>')
    s = s.replace('<rect x="44" y="124" width="264" height="672" fill="#4E3421"/>', '<rect x="44" y="246" width="264" height="550" fill="#4E3421"/>')
    s = s.replace('<rect x="44" y="270" width="264" height="14" fill="#7A5535"/>', '')
    return s

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    Hc = 900; c = max(3, Hc // 220)
    for m in ('feliz', 'preocupada', 'triste', 'neutro'):
        P.render(martin(m), f'{out}/martin_{m}.png', Hc, c)
    for m in ('feliz', 'preocupada'):
        P.render(P.mama(m), f'{out}/esposa_{m}.png', Hc, c)
    P.render(P.nino('feliz'), f'{out}/hijo_feliz.png', Hc, c)
    P.render(policia(), f'{out}/policia.png', Hc, c)
    P.render(martin_brindis('feliz'), f'{out}/martin_brindis.png', Hc, c)
    P.render(esposa_brindis('feliz'), f'{out}/esposa_brindis.png', Hc, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', Hc, c)
    for nombre, svg in [('auto_martin', auto('#D9534F')), ('taxi', auto('#F2C14E', taxi=True)), ('patrullero', patrullero())]:
        tmp = f'{out}/{nombre}.svg'; open(tmp, 'w').write(svg)
        import subprocess
        subprocess.run(['rsvg-convert', '-w', '1280', tmp, '-o', f'{out}/{nombre}.png'], check=True); os.remove(tmp)
    F.render(casa_noche(), f'{out}/bg_casa_noche.png')
    F.render(calle_noche(), f'{out}/bg_calle_noche.png')
    F.render(calle_noche(control=True), f'{out}/bg_control.png')
    F.render(calle_noche(fuegos=True), f'{out}/bg_calle_fuegos.png')
    F.render(estudio_reel(), f'{out}/bg_estudio.png')
    for nombre, svg, ancho in [('conos', conos(), 600), ('copa', copa(), 120), ('llaves', llaves(), 220)]:
        tmp = f'{out}/{nombre}.svg'; open(tmp, 'w').write(svg)
        import subprocess
        subprocess.run(['rsvg-convert', '-w', str(ancho), tmp, '-o', f'{out}/{nombre}.png'], check=True); os.remove(tmp)
    shutil.copy('/home/claude/aspillaga-videos/estudio/herramientas/logo_2x.png', f'{out}/logo_2x.png')
    print(sorted(os.listdir(out)))

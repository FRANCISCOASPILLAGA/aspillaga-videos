"""Carrusel «Eres eventual: no te toca nada» (laboral, martes 29-dic-2026): personajes y fondo nuevos
en el estilo plano del Estudio (contorno crema #FFF7EC). Elena (ayudante de cocina), el dueño del restaurante
y la cocina del restaurante. Las caricaturas del Estudio salen SIEMPRE de los SVG oficiales.
Uso: python3 assets_carr.py <carpeta_img>
"""
import os, sys, shutil
sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas')
import personajes as P
import fondos as F

S = P.S
W, H = F.W, F.H


def elena(mood='feliz'):
    piel = '#D9A27A'; pelo = '#2B1A12'; chaq = '#FBFBF6'; chaq2 = '#E4E6E0'; mandil = '#C8453B'; mandil2 = '#A8362E'
    pant = '#2F343C'; panol = '#E8603F'; panol2 = '#C94A2D'
    botones = ''.join(f'<circle cx="{x}" cy="{y}" r="4.6" fill="#3A3F47"/>' for x in (134, 166) for y in (206, 230))
    return f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<path d="M92 116 Q86 50 150 46 Q214 50 208 116 L212 150 Q200 160 190 150 L188 124 L112 124 L110 150 Q100 160 88 150 Z" fill="{pelo}" {S}/>
<rect x="118" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<rect x="152" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<ellipse cx="128" cy="446" rx="30" ry="12" fill="#141414" {S}/>
<ellipse cx="172" cy="446" rx="30" ry="12" fill="#141414" {S}/>
<rect x="74" y="180" width="28" height="140" rx="13" fill="{chaq}" {S}/>
<rect x="76" y="292" width="24" height="12" rx="5" fill="{chaq2}"/>
<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>
<rect x="198" y="180" width="28" height="140" rx="13" fill="{chaq}" {S}/>
<rect x="200" y="292" width="24" height="12" rx="5" fill="{chaq2}"/>
<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>
<path d="M88 186 Q150 162 212 186 L220 306 H80 Z" fill="{chaq}" {S}/>
<path d="M150 182 Q172 184 182 192 L176 300 H150 Z" fill="{chaq2}" opacity=".8"/>
<path d="M126 178 Q150 196 174 178 L170 192 Q150 206 130 192 Z" fill="{chaq2}" stroke="#C9CDD3" stroke-width="2"/>
{botones}
<path d="M98 252 H202 L212 398 Q150 412 88 398 Z" fill="{mandil}" {S}/>
<rect x="96" y="246" width="108" height="14" rx="6" fill="{mandil2}"/>
<rect x="126" y="300" width="48" height="36" rx="6" fill="{mandil2}" opacity=".9"/>
<rect x="138" y="140" width="24" height="40" fill="{piel}" {S}/>
<ellipse cx="88" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="212" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{piel}" {S}/>
<path d="M90 112 Q88 64 150 62 Q212 64 210 112 Q200 88 176 82 Q150 92 122 84 Q98 90 90 112 Z" fill="{pelo}" {S}/>
<path d="M84 96 Q84 30 150 28 Q216 30 216 96 Q190 74 150 72 Q110 74 84 96 Z" fill="{panol}" {S}/>
<path d="M98 72 Q150 54 202 72" stroke="{panol2}" stroke-width="4" fill="none" opacity=".7"/>
<circle cx="214" cy="84" r="11" fill="{panol}" {S}/>
<path d="M220 84 L246 72 L242 100 Z" fill="{panol2}" {S}/>
{P.cara(150, 106, mood, pelo)}
</svg>'''


def cara_dueno(mood):
    if mood != 'serio':
        return P.cara(150, 108, mood, '#4A4A4E')
    c = P.cara(150, 108, 'neutro', '#4A4A4E')
    import re
    c = re.sub(r'<path d="M[0-9.]+ [0-9.]+ Q[0-9.]+ [0-9.]+ [0-9.]+ [0-9.]+" stroke="#4A4A4E"[^>]*/>', '', c)   # quita cejas neutras
    c = re.sub(r'<path d="M138.0 146.0 Q150 151.0 162.0 146.0"[^>]*/>', '', c)   # quita la boca neutra
    cejas = ('<path d="M114 92 L140 100" stroke="#4A4A4E" stroke-width="6" stroke-linecap="round"/>'
             '<path d="M186 92 L160 100" stroke="#4A4A4E" stroke-width="6" stroke-linecap="round"/>')
    boca = '<path d="M136 148 H164" stroke="#8B3A2E" stroke-width="5" stroke-linecap="round"/>'
    return c + cejas + boca

def dueno(mood='serio'):
    piel = '#C98E64'; pelo = '#5E5E62'; card = '#C9902F'; card2 = '#B07A22'; camisa = '#DCE8F3'; pant = '#5A4636'
    return f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<rect x="118" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<rect x="152" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<ellipse cx="128" cy="446" rx="30" ry="12" fill="#3B2A1E" {S}/>
<ellipse cx="172" cy="446" rx="30" ry="12" fill="#3B2A1E" {S}/>
<rect x="74" y="180" width="28" height="140" rx="13" fill="{card}" {S}/>
<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>
<rect x="198" y="180" width="28" height="140" rx="13" fill="{card}" {S}/>
<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>
<path d="M86 186 Q150 160 214 186 L224 312 H76 Z" fill="{card}" {S}/>
<path d="M130 176 H170 L162 306 H138 Z" fill="{camisa}"/>
<path d="M128 176 L144 308 H124 L112 192 Z" fill="{card2}"/>
<path d="M172 176 L156 308 H176 L188 192 Z" fill="{card2}"/>
<path d="M136 176 L150 194 L164 176 Z" fill="#C3D3E2"/>
{''.join(f'<circle cx="{x}" cy="{y}" r="4" fill="#7A5418"/>' for x, y in ((136, 230), (138, 262), (140, 292)))}
<rect x="138" y="140" width="24" height="40" fill="{piel}" {S}/>
<ellipse cx="88" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="212" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{piel}" {S}/>
<path d="M88 104 Q86 44 150 42 Q214 44 212 104 Q204 80 186 70 Q160 66 150 60 Q140 66 114 70 Q96 80 88 104 Z" fill="{pelo}" {S}/>
{cara_dueno(mood)}
<path d="M126 134 Q138 124 150 130 Q162 124 174 134 Q162 141 150 137 Q138 141 126 134 Z" fill="#4A4A4E"/>
</svg>'''


REPISA = '''<rect x="50" y="250" width="350" height="14" rx="5" fill="#8C97A3"/>
<rect x="62" y="262" width="10" height="40" fill="#8C97A3"/><rect x="378" y="262" width="10" height="40" fill="#8C97A3"/>
{ollas}
<rect x="70" y="390" width="320" height="6" rx="3" fill="#7D8894"/>
{comandas}'''

def cocina(limpia=False):
    """Cocina de restaurante: azulejos claros, campana y cocina de acero, comanda, ventana al salón y piso rojo."""
    az = ''.join(f'<rect x="0" y="{y}" width="{W}" height="3" fill="#B9DCD6"/>' for y in range(54, 820, 54))
    az += ''.join(f'<rect x="{x}" y="0" width="3" height="820" fill="#B9DCD6"/>' for x in range(54, W, 54))
    piso = ''.join(f'<rect x="{x}" y="{y}" width="66" height="60" fill="{"#B5483D" if (x // 66 + y // 60) % 2 else "#C9653A"}"/>'
                   for x in range(0, W, 66) for y in range(820, H, 60))
    ollas = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{c}" stroke="#7D8894" stroke-width="3"/>'
                    f'<rect x="{x - 8}" y="{y + 10}" width="{w + 16}" height="8" rx="4" fill="#7D8894"/>'
                    for x, y, w, h, c in [(70, 168, 92, 72, '#C9D2DB'), (182, 182, 70, 58, '#D07A3E'), (272, 162, 104, 78, '#AEB9C4')])
    comandas = ''.join(f'<rect x="{x}" y="398" width="58" height="80" rx="4" fill="#FFFFFF" stroke="#D5D9DE" stroke-width="2"/>'
                       f'<rect x="{x + 8}" y="414" width="40" height="5" fill="#9AA6B2"/><rect x="{x + 8}" y="428" width="30" height="5" fill="#9AA6B2"/>'
                       f'<rect x="{x + 8}" y="442" width="36" height="5" fill="#C8453B"/>' for x in (86, 160, 234, 308))
    vapor = ''.join(f'<path d="M{x} 600 q-16 -26 0 -52 t0 -52" stroke="#FFFFFF" stroke-width="10" fill="none" stroke-linecap="round" opacity=".55"/>'
                    for x in (640, 760, 880))
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="pared" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F2FBF9"/><stop offset="1" stop-color="#E1F2EE"/></linearGradient>
<linearGradient id="acero" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D3DAE1"/><stop offset="1" stop-color="#A9B4BF"/></linearGradient>
<linearGradient id="salon" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFD48A"/><stop offset="1" stop-color="#F4A85A"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#pared)"/>
{az}
<rect x="0" y="330" width="{W}" height="26" fill="#2A9D8F"/>
<rect x="0" y="362" width="{W}" height="8" fill="#2A9D8F" opacity=".6"/>
{'' if limpia else REPISA.format(ollas=ollas, comandas=comandas)}
<rect x="40" y="520" width="380" height="250" rx="14" fill="#6B4A2E"/>
<rect x="56" y="536" width="348" height="218" rx="8" fill="url(#salon)"/>
<g fill="#B8612E" opacity=".75"><rect x="92" y="680" width="110" height="14" rx="5"/><rect x="250" y="690" width="120" height="14" rx="5"/>
<rect x="140" y="694" width="10" height="60"/><rect x="304" y="704" width="10" height="50"/></g>
<g fill="#FFF3D6"><circle cx="150" cy="580" r="18"/><circle cx="300" cy="572" r="14"/></g>
<rect x="40" y="770" width="380" height="18" rx="6" fill="#8A6442"/>
<path d="M520 70 H1040 L1000 300 H560 Z" fill="url(#acero)" stroke="#8C97A3" stroke-width="4"/>
<rect x="556" y="296" width="448" height="22" rx="6" fill="#8C97A3"/>
<rect x="760" y="0" width="60" height="72" fill="#A9B4BF"/>
<circle cx="980" cy="420" r="52" fill="#FFFFFF" stroke="#2A9D8F" stroke-width="8"/>
<path d="M980 420 V384 M980 420 L1004 432" stroke="#1F2A37" stroke-width="7" stroke-linecap="round"/>
{vapor}
<rect x="590" y="600" width="110" height="80" rx="12" fill="#C8453B" stroke="#7D8894" stroke-width="3"/>
<rect x="720" y="610" width="100" height="70" rx="12" fill="#C9D2DB" stroke="#7D8894" stroke-width="3"/>
<rect x="840" y="596" width="120" height="84" rx="12" fill="#2A9D8F" stroke="#7D8894" stroke-width="3"/>
<rect x="540" y="676" width="500" height="22" rx="6" fill="#5B6773"/>
<rect x="540" y="696" width="500" height="124" fill="url(#acero)" stroke="#8C97A3" stroke-width="3"/>
{''.join(f'<circle cx="{x}" cy="740" r="12" fill="#3A4652"/>' for x in (600, 680, 760, 840, 920, 1000))}
<rect x="0" y="812" width="{W}" height="12" fill="#2A9D8F"/>
{piso}
<ellipse cx="540" cy="1010" rx="560" ry="40" fill="#000000" opacity=".12"/>
</svg>'''


def salon():
    mesas = ''.join(f'<rect x="{x}" y="660" width="210" height="22" rx="6" fill="#FFFFFF"/>'
                    f'<path d="M{x} 682 h210 l-12 70 h-186 z" fill="#D94A3D"/>'
                    + ''.join(f'<rect x="{x + k * 30}" y="682" width="15" height="70" fill="#FFFFFF" opacity=".55"/>' for k in range(7))
                    + f'<rect x="{x + 96}" y="752" width="18" height="70" fill="#6B4A2E"/>' for x in (20, 880))
    sillas = ''.join(f'<rect x="{x}" y="610" width="16" height="210" rx="6" fill="#8A5A36"/><rect x="{x - 6}" y="730" width="70" height="16" rx="6" fill="#8A5A36"/>'
                     for x in (0, 250, 860, 1070))
    luces = ''.join(f'<circle cx="{x}" cy="{70 + (x % 3) * 8}" r="11" fill="#FFE08A"/>' for x in range(40, W, 70))
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBE3BC"/><stop offset="1" stop-color="#F3CF98"/></linearGradient>
<linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B98457"/><stop offset="1" stop-color="#9E6B42"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#m)"/>
<path d="M0 60 Q{W/4} 100 {W/2} 60 T{W} 60" stroke="#6B4A2E" stroke-width="3" fill="none"/>
{luces}
<rect x="0" y="600" width="{W}" height="220" fill="#2A9D8F"/>
<rect x="0" y="592" width="{W}" height="14" fill="#1F7A70"/>
{''.join(f'<rect x="{x}" y="620" width="6" height="190" fill="#24877B"/>' for x in range(40, W, 80))}
<rect x="440" y="404" width="200" height="150" rx="12" fill="#26323F" stroke="#8A5A36" stroke-width="10"/>
<text x="540" y="446" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="26" fill="#FFE08A">MENÚ</text>
<rect x="472" y="468" width="136" height="6" rx="3" fill="#FFFFFF" opacity=".75"/><rect x="472" y="492" width="110" height="6" rx="3" fill="#FFFFFF" opacity=".75"/>
<rect x="472" y="516" width="124" height="6" rx="3" fill="#FFFFFF" opacity=".75"/>
{sillas}{mesas}
<rect x="0" y="820" width="{W}" height="{H - 820}" fill="url(#p)"/>
<rect x="0" y="812" width="{W}" height="12" fill="#6B4A2E"/>
{''.join(f'<rect x="0" y="{y}" width="{W}" height="3" fill="#7A5235" opacity=".6"/>' for y in range(860, H, 46))}
<ellipse cx="540" cy="1010" rx="560" ry="40" fill="#000000" opacity=".12"/>
</svg>'''

def estudio_limpio():
    """Despacho del Estudio sin planta, sin escritorio y con el estante más angosto y sin la fila superior de libros."""
    import re
    s = F.estudio()
    s = re.sub(r'<g fill="#3E8E5A">.*?</g>', '', s, count=1)
    s = s.replace('<rect x="960" y="690" width="56" height="74" rx="10" fill="#B5683E"/>', '')
    s = s.replace('<rect x="610" y="760" width="420" height="70" rx="8" fill="#6B4A2E"/><rect x="622" y="770" width="396" height="10" fill="#8A6442"/>', '')
    s = re.sub(r'<g><rect x="6[0-9]{2}" y="7[0-9]{2}".*?</g>', '', s, count=1, flags=re.S)          # libros sobre el escritorio
    # fila superior de libros (y de 150 a 270) fuera
    s = re.sub(r'<rect x="\d+" y="(1[5-9]\d|2[0-6]\d)" width="\d+" height="\d+" rx="3" fill="#[0-9A-F]{6}"/>', '', s)
    s = re.sub(r'<rect x="\d+" y="(1[6-9]\d|2[0-6]\d)" width="\d+" height="4" fill="#E8C96A" opacity=".8"/>', '', s)
    s = s.replace('<rect x="30" y="110" width="292" height="700" rx="8" fill="#6B4A2E"/>', '<rect x="30" y="110" width="262" height="700" rx="8" fill="#6B4A2E"/>')
    s = s.replace('<rect x="44" y="124" width="264" height="672" fill="#4E3421"/>', '<rect x="44" y="124" width="234" height="672" fill="#4E3421"/>')
    s = s.replace('width="264" height="14" fill="#7A5535"', 'width="234" height="14" fill="#7A5535"')
    s = re.sub(r'<rect x="(2[89]\d|3[0-2]\d)" y="\d+" width="\d+" height="\d+" rx="3" fill="#[0-9A-F]{6}"/>', '', s)   # libros fuera del estante nuevo
    s = re.sub(r'<rect x="(2[7-9]\d|3[0-3]\d)" y="\d+" width="\d+" height="4" fill="#E8C96A" opacity=".8"/>', '', s)    # etiquetas sueltas
    return s

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    Hc = 900; c = max(3, Hc // 220)
    for m in ('feliz', 'preocupada', 'triste', 'neutro'):
        P.render(elena(m), f'{out}/elena_{m}.png', Hc, c)
    P.render(dueno('serio'), f'{out}/dueno.png', Hc, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', Hc, c)
    F.render(cocina(), f'{out}/bg_cocina.png')
    F.render(cocina(True), f'{out}/bg_cocina_limpia.png')
    F.render(salon(), f'{out}/bg_salon.png')
    F.render(estudio_limpio(), f'{out}/bg_estudio_limpio.png')
    F.render(F.estudio(), f'{out}/bg_estudio.png')
    shutil.copy('/home/claude/aspillaga-videos/estudio/herramientas/logo_2x.png', f'{out}/logo_2x.png')
    print(sorted(os.listdir(out)))

"""Reel 3 (28-dic-2026): personajes y fondos nuevos en el estilo plano del Estudio.
Luis (cliente, chaqueta terracota), vendedor (polo naranja corporativo), fondos: obra parada, sala de ventas, Indecopi.
Uso: python3 assets3.py <carpeta_img>
"""
import os, sys
sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas')
import personajes as P
import fondos as F

S = P.S
W, H = F.W, F.H

def luis(mood='feliz'):
    piel = '#C98E64'; pelo = '#1A1512'; chaq = '#B4532A'; chaq2 = '#C9653A'; polo = '#F2E6D0'; pant = '#3A4A63'
    return f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<rect x="118" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<rect x="152" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<ellipse cx="128" cy="446" rx="30" ry="12" fill="#4A2E1E" {S}/>
<ellipse cx="172" cy="446" rx="30" ry="12" fill="#4A2E1E" {S}/>
<rect x="74" y="180" width="28" height="140" rx="13" fill="{chaq}" {S}/>
<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>
<rect x="198" y="180" width="28" height="140" rx="13" fill="{chaq}" {S}/>
<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>
<path d="M88 186 Q150 162 212 186 L220 306 H80 Z" fill="{chaq}" {S}/>
<path d="M128 178 H172 L164 304 H136 Z" fill="{polo}"/>
<path d="M126 178 L142 304 H124 L112 196 Z" fill="{chaq2}"/>
<path d="M174 178 L158 304 H176 L188 196 Z" fill="{chaq2}"/>
<path d="M138 178 L150 196 L162 178 Z" fill="#E2D3B8"/>
<rect x="138" y="140" width="24" height="40" fill="{piel}" {S}/>
<ellipse cx="88" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="212" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{piel}" {S}/>
<path d="M88 102 Q84 36 150 36 Q216 36 212 102 Q206 74 186 64 Q164 78 128 68 Q100 76 88 102 Z" fill="{pelo}" {S}/>
{P.cara(150, 108, mood, pelo)}
</svg>'''

def vendedor():
    piel = '#E2AE86'; pelo = '#3B2416'; polo = '#E07B39'; polo2 = '#C9662A'; pant = '#2F343C'
    return f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<rect x="118" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<rect x="152" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<ellipse cx="128" cy="446" rx="30" ry="12" fill="#141414" {S}/>
<ellipse cx="172" cy="446" rx="30" ry="12" fill="#141414" {S}/>
<rect x="74" y="180" width="28" height="70" rx="13" fill="{polo}" {S}/>
<rect x="78" y="238" width="22" height="84" rx="10" fill="{piel}" {S}/>
<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>
<rect x="198" y="180" width="28" height="70" rx="13" fill="{polo}" {S}/>
<rect x="200" y="238" width="22" height="84" rx="10" fill="{piel}" {S}/>
<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>
<path d="M88 186 Q150 162 212 186 L220 306 H80 Z" fill="{polo}" {S}/>
<path d="M134 176 L150 206 L166 176 Z" fill="{polo2}"/>
<rect x="166" y="214" width="30" height="20" rx="4" fill="#FFFFFF" stroke="#C7CDD6" stroke-width="2"/>
<rect x="138" y="140" width="24" height="40" fill="{piel}" {S}/>
<ellipse cx="88" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="212" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{piel}" {S}/>
<path d="M88 100 Q86 38 150 38 Q214 38 212 100 Q200 70 172 64 Q150 74 122 66 Q98 72 88 100 Z" fill="{pelo}" {S}/>
{P.cara(150, 108, 'neutro', pelo)}
</svg>'''

def obra():
    """Terreno con cerco: la obra que nunca empezó (tarde clara, colores vivos)."""
    cerco = []
    for i, x in enumerate(range(-20, W + 40, 92)):
        c = '#5F7C8A' if i % 2 else '#6E8C99'
        cerco.append(f'<rect x="{x}" y="470" width="90" height="300" fill="{c}"/>')
        for k in range(6):
            cerco.append(f'<rect x="{x + 8 + k * 14}" y="470" width="4" height="300" fill="#FFFFFF" opacity=".10"/>')
    postes = ''.join(f'<rect x="{x}" y="452" width="14" height="326" rx="4" fill="#3F535E"/>' for x in range(60, W, 276))
    yerbas = ''.join(f'<path d="M{x} 790 q6 -34 12 0 q8 -46 14 0 q6 -30 12 0 z" fill="{["#5E9E4E", "#6FB35C", "#4F8A43"][i % 3]}"/>' for i, x in enumerate(range(10, W, 64)))
    piedras = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 0.55:.1f}" fill="#C9AE85"/>' for x, y, r in [(140, 920, 22), (420, 980, 16), (760, 900, 26), (930, 1000, 18), (300, 1030, 12)])
    ciudad = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{470 - y}" fill="#9DB7CC"/>' for x, y, w in [(0, 380, 90), (100, 340, 70), (180, 396, 110), (300, 360, 80), (620, 350, 90), (720, 390, 120), (850, 330, 70), (930, 372, 150)])
    vent = ''.join(f'<rect x="{x}" y="{y}" width="12" height="14" fill="#E4EEF6"/>' for bx, by, bw in [(0, 380, 90), (100, 340, 70), (180, 396, 110), (300, 360, 80), (620, 350, 90), (720, 390, 120), (850, 330, 70), (930, 372, 150)] for x in range(bx + 12, bx + bw - 14, 30) for y in range(by + 14, 450, 30) if (x * 13 + y) % 5 > 1)
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5FA8EE"/><stop offset=".6" stop-color="#9FD0FA"/><stop offset="1" stop-color="#FFE2B8"/></linearGradient>
<linearGradient id="suelo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9CFA4"/><stop offset="1" stop-color="#DDBE8C"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#cielo)"/>
<circle cx="900" cy="150" r="64" fill="#FFF3C9" opacity=".95"/>
<g fill="#FFFFFF" opacity=".92"><ellipse cx="210" cy="140" rx="96" ry="28"/><ellipse cx="270" cy="122" rx="60" ry="26"/><ellipse cx="640" cy="210" rx="110" ry="26"/><ellipse cx="700" cy="194" rx="60" ry="24"/></g>
{ciudad}{vent}
<rect x="0" y="770" width="{W}" height="{H - 770}" fill="url(#suelo)"/>
{''.join(cerco)}
<rect x="0" y="462" width="{W}" height="14" fill="#3F535E"/>
<rect x="0" y="764" width="{W}" height="12" fill="#3F535E"/>
{postes}
{yerbas}
{piedras}
<ellipse cx="540" cy="1030" rx="560" ry="40" fill="#FFFFFF" opacity=".16"/>
</svg>'''

def ventas():
    """Sala de ventas de la inmobiliaria: clara, con maqueta de edificio en la pared."""
    losas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="2" fill="#C9D3DE" opacity=".8"/>' for y in range(840, H, 56))
    edif = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{560 - y}" rx="6" fill="{c}"/>' for x, y, w, c in [(110, 170, 130, '#4F8FD6'), (250, 120, 150, '#3B78C2'), (410, 210, 110, '#6AA4E3')])
    vids = ''.join(f'<rect x="{x}" y="{y}" width="22" height="26" rx="3" fill="#DDEBF8" opacity=".9"/>' for x0, y0, w in [(110, 170, 130), (250, 120, 150), (410, 210, 110)] for x in range(x0 + 14, x0 + w - 20, 34) for y in range(y0 + 20, 540, 46))
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3F7FB"/><stop offset="1" stop-color="#E3EBF3"/></linearGradient>
<linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E7EDF3"/><stop offset="1" stop-color="#D5DFE9"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#m)"/>
<rect x="70" y="70" width="500" height="520" rx="18" fill="#FFFFFF" stroke="#C9D3DE" stroke-width="6"/>
<rect x="90" y="90" width="460" height="480" rx="10" fill="#CFE6FA"/>
<circle cx="470" cy="160" r="40" fill="#FFF1C9"/>
{edif}{vids}
<rect x="90" y="540" width="460" height="30" fill="#8CC27A"/>
<rect x="0" y="830" width="{W}" height="{H - 830}" fill="url(#p)"/>
<rect x="0" y="820" width="{W}" height="14" fill="#E07B39" opacity=".85"/>
{losas}
<rect x="960" y="690" width="56" height="74" rx="10" fill="#B5683E"/>
<g fill="#3E8E5A"><ellipse cx="988" cy="650" rx="24" ry="46"/><ellipse cx="960" cy="664" rx="18" ry="36" transform="rotate(-24 960 664)"/><ellipse cx="1016" cy="664" rx="18" ry="36" transform="rotate(24 1016 664)"/></g>
</svg>'''

def indecopi():
    """Oficina pública de atención al ciudadano (sin logos): paredes claras y mostrador."""
    losas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="2" fill="#B8C4CF" opacity=".7"/>' for y in range(830, H, 58))
    sillas = ''.join(f'<rect x="{x}" y="720" width="70" height="60" rx="10" fill="#2F6E9E"/><rect x="{x + 6}" y="780" width="8" height="40" fill="#5B6B7D"/><rect x="{x + 56}" y="780" width="8" height="40" fill="#5B6B7D"/>' for x in (40, 130, 220))
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E8F0F7"/><stop offset="1" stop-color="#D6E2EE"/></linearGradient>
<linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#CBD6E1"/><stop offset="1" stop-color="#B9C6D3"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#m)"/>
<rect x="0" y="0" width="{W}" height="44" fill="#2B4A6F"/>
<rect x="0" y="290" width="{W}" height="12" fill="#D91023" opacity=".75"/>
{''.join(f'<rect x="{x}" y="80" width="150" height="190" rx="8" fill="#FFFFFF" stroke="#C3D0DC" stroke-width="5"/><rect x="{x + 12}" y="92" width="126" height="166" rx="4" fill="#BFDDF2"/>' for x in (60, 900))}
{sillas}
<rect x="0" y="820" width="{W}" height="{H - 820}" fill="url(#p)"/>
<rect x="0" y="810" width="{W}" height="14" fill="#2B4A6F" opacity=".8"/>
{losas}
</svg>'''

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    Hc = 900; c = max(3, Hc // 220)
    for m in ('feliz', 'triste', 'preocupada'):
        P.render(luis(m), f'{out}/luis_{m}.png', Hc, c)
        P.render(P.mama(m), f'{out}/carmen_{m}.png', Hc, c)
    P.render(vendedor(), f'{out}/vendedor.png', Hc, c)
    P.render(P.funcionario(), f'{out}/funcionario.png', Hc, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', Hc, c)
    F.render(obra(), f'{out}/bg_obra.png')
    F.render(ventas(), f'{out}/bg_ventas.png')
    F.render(indecopi(), f'{out}/bg_indecopi.png')
    F.render(F.casa(), f'{out}/bg_casa.png')
    F.render(F.estudio(), f'{out}/bg_estudio.png')
    import shutil
    shutil.copy('/home/claude/aspillaga-videos/estudio/herramientas/logo_2x.png', f'{out}/logo_2x.png')
    print('ok', sorted(os.listdir(out)))

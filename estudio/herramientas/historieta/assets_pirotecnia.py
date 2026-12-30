"""Historieta del miércoles 30-dic-2026 (civil: daños por pirotecnia, arts. 1969, 1970 y 1985 del Código Civil).
Personajes en el estilo plano del Estudio (contorno crema): Gloria (vecina dañada) y Hernán (vecino que lanzó el cohete).
Fondos propios: barrio de noche con fuegos artificiales y barrio de día con la azotea quemada.
Uso: python3 assets_pirotecnia.py img_pirotecnia
"""
import os, sys, shutil
sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas')
sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas/reel_ebriedad')
import personajes as P
import fondos as F
import assets_ebriedad as E

W, H = F.W, F.H   # 1080 x 1060


def gloria(mood='feliz'):
    s = P.mama(mood)
    return s.replace('#1F8A7A', '#C8862A').replace('#25A08E', '#DA9B3C')   # saco mostaza


def hernan(mood='feliz'):
    s = E.martin(mood)
    return (s.replace('#B83B3B', '#2F7A52').replace('#CC4A4A', '#3B8F63')    # polo verde
             .replace('#1A1512', '#4A4A4A'))                                     # cabello canoso


def _estrellas():
    return ''.join(f'<circle cx="{x}" cy="{y}" r="3" fill="#FFFFFF" opacity=".8"/>'
                   for x, y in [(60, 70), (230, 40), (400, 120), (610, 60), (760, 150), (1010, 70), (330, 190), (900, 210)])


def _fuego_art(cx, cy, col, r=34):
    rayos = ''.join(f'<line x1="{cx}" y1="{cy}" x2="{cx + r * c:.1f}" y2="{cy + r * s:.1f}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
                    for c, s in [(1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7)])
    return rayos + f'<circle cx="{cx}" cy="{cy}" r="10" fill="#FFFFFF"/>'


def _casas(noche=True, quemado=False):
    """dos casas de dos pisos con azotea (estilo Lima): la de Gloria a la izquierda (crema, toldo verde y tendedero),
    la de Hernán a la derecha (celeste). El techo de la izquierda queda entre y = 300 y 380."""
    p1 = '#E9D8BC' if not noche else '#8C7E6A'
    p1b = '#D9C4A2' if not noche else '#76695A'
    p2 = '#9CC3DE' if not noche else '#4F6E8C'
    p2b = '#86B0CE' if not noche else '#435F7A'
    vent = '#FFD98A' if noche else '#CFE7F5'
    marco = '#FFFFFF' if not noche else '#C9CFD8'
    o = []
    # casa de Gloria (izquierda)
    o.append(f'<rect x="40" y="380" width="520" height="440" fill="{p1}"/>')
    o.append(f'<rect x="40" y="590" width="520" height="12" fill="{p1b}"/>')
    o.append(f'<rect x="30" y="368" width="540" height="16" rx="4" fill="{p1b}"/>')            # borde de la azotea
    for x in (90, 330):
        o.append(f'<rect x="{x}" y="430" width="150" height="120" rx="6" fill="{marco}"/><rect x="{x + 10}" y="440" width="130" height="100" fill="{vent}"/>'
                 f'<rect x="{x + 70}" y="440" width="10" height="100" fill="{marco}"/>')
    o.append(f'<rect x="90" y="640" width="150" height="120" rx="6" fill="{marco}"/><rect x="100" y="650" width="130" height="100" fill="{vent}"/>')
    o.append(f'<rect x="350" y="630" width="120" height="190" rx="8" fill="#7A4E2E"/><circle cx="452" cy="728" r="7" fill="#F2C14E"/>')
    # azotea de Gloria: postes, toldo y tendedero
    o.append('<rect x="80" y="250" width="12" height="120" fill="#8A8F98"/><rect x="420" y="250" width="12" height="120" fill="#8A8F98"/>')
    if not quemado:
        o.append('<path d="M70 250 H442 L430 290 H82 Z" fill="#2E8B57" stroke="#FFF7EC" stroke-width="4" stroke-linejoin="round"/>')
        o.append(''.join(f'<rect x="{x}" y="252" width="24" height="36" fill="#FFFFFF" opacity=".25"/>' for x in range(96, 420, 48)))
        o.append('<rect x="546" y="290" width="10" height="80" fill="#8A8F98"/><path d="M432 296 Q492 314 552 296" stroke="#E8E8E8" stroke-width="3" fill="none"/>')
        o.append('<rect x="466" y="306" width="22" height="30" rx="3" fill="#E5484D"/><rect x="510" y="308" width="24" height="34" rx="3" fill="#3B82C4"/>')
    else:
        # toldo quemado, roto y con manchas negras; humo que sube derecho
        o.append('<path d="M70 250 H190 L176 270 L150 262 L128 286 L82 290 Z" fill="#3A3A3A" stroke="#FFF7EC" stroke-width="3" stroke-linejoin="round"/>')
        o.append('<path d="M300 250 H442 L430 290 H352 L330 268 L312 282 Z" fill="#454545" stroke="#FFF7EC" stroke-width="3" stroke-linejoin="round"/>')
        o.append('<path d="M190 250 H300" stroke="#8A8F98" stroke-width="5"/>')
        # hollín sobre el parapeto y la parte alta de la pared (de arriba hacia abajo), y restos del toldo en el piso de la azotea
        o.append('<defs><linearGradient id="ho" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1E1E1E" stop-opacity=".8"/><stop offset="1" stop-color="#1E1E1E" stop-opacity="0"/></linearGradient></defs>')
        o.append('<path d="M60 368 H470 V392 Q420 430 380 404 Q330 446 280 410 Q230 440 190 406 Q130 436 60 400 Z" fill="url(#ho)"/>')
        o.append('<rect x="30" y="368" width="440" height="16" rx="4" fill="#3A3530" opacity=".75"/>')
        o.append('<path d="M180 368 l18 -22 l14 22 z M250 368 l10 -16 l12 16 z M330 368 l16 -20 l12 20 z" fill="#2B2B2B"/>')
        for cx, cy, r, op in [(230, 220, 40, .55), (270, 170, 52, .45), (240, 110, 60, .35), (290, 50, 66, .25)]:
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#9AA3AF" opacity="{op}"/>')
        o.append('<rect x="546" y="290" width="10" height="80" fill="#8A8F98"/><path d="M432 296 Q492 314 552 296" stroke="#6B6B6B" stroke-width="3" fill="none"/>')
    # casa de Hernán (derecha)
    o.append(f'<rect x="620" y="400" width="440" height="420" fill="{p2}"/>')
    o.append(f'<rect x="610" y="388" width="460" height="16" rx="4" fill="{p2b}"/>')
    o.append(f'<rect x="620" y="600" width="440" height="12" fill="{p2b}"/>')
    o.append(f'<rect x="670" y="450" width="140" height="110" rx="6" fill="{marco}"/><rect x="680" y="460" width="120" height="90" fill="{vent}"/>')
    o.append(f'<rect x="870" y="450" width="140" height="110" rx="6" fill="{marco}"/><rect x="880" y="460" width="120" height="90" fill="{vent}"/>')
    o.append(f'<rect x="880" y="640" width="120" height="180" rx="8" fill="#5B3A22"/><circle cx="986" cy="732" r="7" fill="#F2C14E"/>')
    return ''.join(o)


def barrio(noche=True, quemado=False, fuegos=True):
    cielo = ('<linearGradient id="ci" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A1633"/><stop offset="1" stop-color="#2A3F78"/></linearGradient>'
             if noche else
             '<linearGradient id="ci" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8FCBF5"/><stop offset="1" stop-color="#D8EEFB"/></linearGradient>')
    extra = ''
    if noche:
        extra += _estrellas()
        if fuegos:
            extra += _fuego_art(700, 120, '#FFD24A') + _fuego_art(900, 200, '#FF6B9A', 30) + _fuego_art(560, 190, '#6BE3FF', 28)
    else:
        extra += '' if quemado else '<circle cx="760" cy="120" r="44" fill="#FFE08A"/>'
    vereda = '#5A6472' if noche else '#B9BEC6'
    pista = '#2E3440' if noche else '#6B7280'
    lineas = ''.join(f'<rect x="{x}" y="960" width="90" height="12" rx="6" fill="#F4F6F8" opacity=".85"/>' for x in range(20, W, 170))
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs>{cielo}</defs>
<rect width="{W}" height="{H}" fill="url(#ci)"/>
{extra}
{_casas(noche, quemado)}
<rect x="0" y="820" width="{W}" height="60" fill="{vereda}"/>
<rect x="0" y="876" width="{W}" height="10" fill="#C7CDD6"/>
<rect x="0" y="886" width="{W}" height="{H - 886}" fill="{pista}"/>
{lineas}
</svg>'''


def cohete():
    """cohete de pirotecnia subiendo, con estela de chispas (apunta hacia arriba a la izquierda)"""
    return '''<svg width="220" height="300" viewBox="0 0 220 300" xmlns="http://www.w3.org/2000/svg">
<path d="M150 290 Q128 220 92 150" stroke="#FFD24A" stroke-width="8" fill="none" stroke-linecap="round" stroke-dasharray="2 16"/>
<path d="M156 288 Q140 236 110 186" stroke="#FF9F43" stroke-width="5" fill="none" stroke-linecap="round" stroke-dasharray="1 14"/>
<g transform="rotate(-30 80 110)">
<rect x="68" y="60" width="26" height="80" rx="6" fill="#E5484D" stroke="#FFF7EC" stroke-width="4"/>
<path d="M68 62 L81 26 L94 62 Z" fill="#F2C14E" stroke="#FFF7EC" stroke-width="4" stroke-linejoin="round"/>
<rect x="79" y="140" width="5" height="70" fill="#C9A26A"/>
<path d="M72 146 Q81 176 90 146 Z" fill="#FFD24A"/>
</g>
<circle cx="120" cy="196" r="5" fill="#FFF3C4"/><circle cx="138" cy="236" r="4" fill="#FFF3C4"/><circle cx="104" cy="170" r="4" fill="#FFF3C4"/>
</svg>'''


def llama():
    return '''<svg width="200" height="200" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
<path d="M100 190 Q30 170 52 110 Q62 84 80 70 Q78 100 98 110 Q90 64 122 30 Q118 76 150 100 Q172 130 160 160 Q148 188 100 190 Z" fill="#FF7A1A" stroke="#FFF7EC" stroke-width="5" stroke-linejoin="round"/>
<path d="M100 184 Q66 172 74 136 Q82 116 96 108 Q98 128 112 136 Q114 110 130 96 Q146 128 140 154 Q132 180 100 184 Z" fill="#FFD24A"/>
</svg>'''


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    Hc = 900; c = max(3, Hc // 220)
    for m in ('feliz', 'preocupada', 'triste'):
        P.render(gloria(m), f'{out}/gloria_{m}.png', Hc, c)
    for m in ('feliz', 'neutro'):
        P.render(hernan(m), f'{out}/hernan_{m}.png', Hc, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', Hc, c)
    F.render(barrio(noche=True), f'{out}/bg_noche.png')
    F.render(barrio(noche=False, quemado=True), f'{out}/bg_quemado.png')
    F.render(barrio(noche=False, quemado=False), f'{out}/bg_dia.png')
    F.render(E.estudio_reel(), f'{out}/bg_estudio.png')
    F.render(F.casa().replace('<circle cx="960" cy="160" r="34" fill="#FFE08A"/>', ''), f'{out}/bg_casa.png')
    P.render(cohete(), f'{out}/cohete.png', 300 * 2)
    P.render(llama(), f'{out}/llama.png', 200 * 2)
    shutil.copy('/home/claude/aspillaga-videos/estudio/herramientas/logo_2x.png', f'{out}/logo_2x.png')
    print(sorted(os.listdir(out)))

"""Personajes, utilería y fondos del molde «drama animado 2D» (réplica de forma de los dramas animados virales).
Estilo: 2D plano, trazo negro uniforme, sin sombreado, cuerpos geométricos, cabezas redondas, ojos blancos
con pupilas negras grandes, boca que se abre con la voz y parpadeo. Todo propio (nada copiado de la referencia).
Los personajes se insertan como SVG en línea (para animar boca, ojos y brazos); los fondos se renderizan a PNG.
"""
import os, sys, random, subprocess

K = '#17161A'      # trazo negro
SW = 7             # grosor del trazo (unidades del personaje, alto 1000)

PERSONAS = {
    'rosa': dict(piel='#D9A07A', pelo='#2E1D16', ropa='#E8B13A', ropa2='#B07E1E', zap='#3A2A22', tipo='ella', pelo_estilo='mono'),
    'mateo': dict(piel='#C48A63', pelo='#17110E', ropa='#B8322A', ropa2='#F3EAD3', pant='#34405A', zap='#22201E', tipo='el', pelo_estilo='ondas'),
    'policia': dict(piel='#A8714C', pelo='#1D1512', ropa='#4E6A39', ropa2='#6F8C4C', pant='#3C4F2D', zap='#141414', tipo='el', pelo_estilo='gorra'),
    # reel del 31-dic-2026 (feriado del 1 de enero): Kevin (cocinero de pollería), su jefe y Mila (su esposa)
    'kevin': dict(piel='#C99063', pelo='#1A120E', ropa='#F7F5EF', ropa2='#F7F5EF', pant='#2E3440', zap='#1E1E1E', tipo='el', pelo_estilo='gorro', mandil='#C0392B'),
    'jefe': dict(piel='#B87A52', pelo='#2B211C', ropa='#7A4E2D', ropa2='#EFE3C8', pant='#3B3B3B', zap='#141414', tipo='el', pelo_estilo='calvo', bigote=True),
    'mila': dict(piel='#D7A27C', pelo='#3A2418', ropa='#2A9D8F', ropa2='#1F7A6F', zap='#3A2A22', tipo='ella', pelo_estilo='largo'),
    # reel del 1-ene-2027 (le cambiaron la chapa): Milagros (inquilina) y el dueño de la casa
    'milagros': dict(piel='#C98F68', pelo='#2A1A12', ropa='#C2543F', ropa2='#8F3A2B', zap='#3A2A22', tipo='ella', pelo_estilo='largo'),
    'dueno': dict(piel='#C08A62', pelo='#8F8F8F', ropa='#5B6B7A', ropa2='#E8E0CC', pant='#3B3B3B', zap='#141414', tipo='el', pelo_estilo='calvo', bigote=True),
}


def _cejas(expr, ojy):
    # devuelve dos trazos de ceja según la emoción
    y = ojy - 62
    if expr == 'triste':
        return (f'<path d="M-72 {y + 6} Q-50 {y - 4} -20 {y - 16}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>'
                f'<path d="M72 {y + 6} Q50 {y - 4} 20 {y - 16}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    if expr == 'sorpresa':
        return (f'<path d="M-74 {y - 10} Q-46 {y - 34} -18 {y - 14}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>'
                f'<path d="M74 {y - 10} Q46 {y - 34} 18 {y - 14}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    if expr in ('decidida', 'serio'):
        return (f'<path d="M-74 {y - 8} Q-46 {y - 10} -18 {y + 4}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>'
                f'<path d="M74 {y - 8} Q46 {y - 10} 18 {y + 4}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    if expr == 'nervioso':
        return (f'<path d="M-74 {y + 2} Q-46 {y - 14} -18 {y - 8}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>'
                f'<path d="M74 {y - 8} Q46 {y - 22} 18 {y - 2}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    if expr == 'picaro':
        return (f'<path d="M-74 {y - 4} Q-46 {y - 20} -18 {y - 12}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>'
                f'<path d="M74 {y - 16} Q46 {y - 30} 18 {y - 8}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    # feliz / neutra
    return (f'<path d="M-74 {y - 2} Q-46 {y - 20} -18 {y - 6}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>'
            f'<path d="M74 {y - 2} Q46 {y - 20} 18 {y - 6}" stroke="{K}" stroke-width="12" fill="none" stroke-linecap="round"/>')


def _boca_cerrada(expr, by):
    if expr in ('feliz', 'decidida', 'picaro'):
        return f'<path d="M-30 {by - 4} Q0 {by + 22} 30 {by - 4}" stroke="{K}" stroke-width="9" fill="none" stroke-linecap="round"/>'
    if expr == 'triste':
        return f'<path d="M-26 {by + 12} Q0 {by - 8} 26 {by + 12}" stroke="{K}" stroke-width="9" fill="none" stroke-linecap="round"/>'
    if expr == 'sorpresa':
        return f'<ellipse cx="0" cy="{by + 4}" rx="14" ry="18" fill="#7A1F2B" stroke="{K}" stroke-width="7"/>'
    if expr == 'nervioso':
        return f'<path d="M-28 {by + 4} q9 -10 18 0 t18 0 t18 0" stroke="{K}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    return f'<path d="M-22 {by + 4} H22" stroke="{K}" stroke-width="9" stroke-linecap="round"/>'


def cabeza(pid, p, expr='neutra', mira=(0, 0)):
    """Cabeza centrada en (0, 200). Grupos animables: {pid}_ojos (parpadeo), {pid}_bc / {pid}_bo (boca)."""
    piel, pelo = p['piel'], p['pelo']
    cy = 200; ojy = 205; by = 272
    o = []
    # pelo de atrás
    if p['pelo_estilo'] == 'mono':
        o.append(f'<circle cx="0" cy="58" r="62" fill="{pelo}" stroke="{K}" stroke-width="{SW}"/>')
        o.append(f'<path d="M-116 200 Q-124 96 -40 70 Q40 52 112 100 Q130 140 118 214 L104 250 L-104 250 Z" fill="{pelo}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
    if p['pelo_estilo'] == 'largo':
        o.append(f'<path d="M-118 190 Q-128 70 -40 50 Q40 30 104 80 Q136 120 124 230 L132 420 Q96 446 60 420 L58 300 L-58 300 L-60 420 Q-98 446 -134 420 Z" fill="{pelo}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
    # orejas
    o.append(f'<ellipse cx="-104" cy="{cy + 10}" rx="20" ry="28" fill="{piel}" stroke="{K}" stroke-width="{SW}"/>')
    o.append(f'<ellipse cx="104" cy="{cy + 10}" rx="20" ry="28" fill="{piel}" stroke="{K}" stroke-width="{SW}"/>')
    if p['tipo'] == 'ella':
        o.append(f'<circle cx="-106" cy="{cy + 44}" r="8" fill="#E8B84A" stroke="{K}" stroke-width="4"/><circle cx="106" cy="{cy + 44}" r="8" fill="#E8B84A" stroke="{K}" stroke-width="4"/>')
    # cara
    o.append(f'<ellipse cx="0" cy="{cy}" rx="104" ry="118" fill="{piel}" stroke="{K}" stroke-width="{SW}"/>')
    # pelo de adelante
    if p['pelo_estilo'] == 'mono':
        o.append(f'<path d="M-108 176 Q-116 86 -10 70 Q90 64 110 150 Q112 168 106 182 Q84 118 24 106 Q-8 102 -20 120 Q-40 104 -70 124 Q-94 140 -108 176 Z" fill="{pelo}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
        o.append(f'<path d="M-60 98 Q-20 84 20 92" stroke="#8C7A70" stroke-width="7" fill="none" stroke-linecap="round" opacity=".8"/>')
    elif p['pelo_estilo'] == 'gorra':
        o.append(f'<path d="M-104 168 Q-110 120 -86 104 L86 104 Q110 120 104 168 Q92 140 70 136 L-70 136 Q-92 140 -104 168 Z" fill="{pelo}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
        o.append(f'<path d="M-112 112 Q-116 30 0 22 Q116 30 112 112 Z" fill="{p["ropa"]}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
        o.append(f'<rect x="-116" y="100" width="232" height="26" rx="8" fill="#2E3A24" stroke="{K}" stroke-width="6"/>')
        o.append(f'<path d="M-118 124 Q0 168 132 124 L138 140 Q0 196 -124 140 Z" fill="#141414" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>')
        o.append(f'<circle cx="0" cy="70" r="22" fill="#E2B33C" stroke="{K}" stroke-width="5"/><path d="M-9 70 L0 58 L9 70 L0 82 Z" fill="#B3862A"/>')
    elif p['pelo_estilo'] == 'largo':
        o.append(f'<path d="M-108 170 Q-112 74 -20 62 Q76 52 108 132 Q112 160 106 178 Q60 112 10 104 Q-40 98 -70 128 Q-92 150 -108 170 Z" fill="{pelo}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
    elif p['pelo_estilo'] == 'gorro':
        # pelo corto y gorro blanco de cocinero con franja roja
        o.append(f'<path d="M-104 176 Q-112 128 -84 112 L84 112 Q112 128 104 176 Q92 146 66 140 L-66 140 Q-92 146 -104 176 Z" fill="{pelo}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
        o.append(f'<path d="M-100 126 L-96 52 Q-92 18 -50 16 L50 16 Q92 18 96 52 L100 126 Z" fill="#FBFBF7" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
        o.append(f'<rect x="-106" y="104" width="212" height="30" rx="10" fill="#FBFBF7" stroke="{K}" stroke-width="6"/>')
        o.append(f'<rect x="-104" y="113" width="208" height="12" fill="{p.get("mandil", "#C0392B")}"/>')
    elif p['pelo_estilo'] == 'calvo':
        # calvo con pelo a los costados y brillo
        o.append(f'<path d="M-108 214 Q-122 160 -96 118 Q-84 150 -88 214 Z" fill="{pelo}" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>')
        o.append(f'<path d="M108 214 Q122 160 96 118 Q84 150 88 214 Z" fill="{pelo}" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>')
        o.append('<path d="M-58 104 Q-30 88 2 92" stroke="#FFFFFF" stroke-width="9" fill="none" stroke-linecap="round" opacity=".45"/>')
    else:
        o.append(f'<path d="M-106 168 Q-120 96 -70 70 Q-60 40 -20 46 Q4 24 34 42 Q70 30 88 62 Q126 84 108 166 Q96 132 70 120 Q60 98 30 104 Q8 88 -14 104 Q-40 94 -56 116 Q-84 124 -106 168 Z" fill="{pelo}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
    # ojos (parpadeo: el grupo se aplana en Y)
    mx, my = mira
    ojos = ''
    for x in (-42, 42):
        ojos += f'<circle cx="{x}" cy="{ojy}" r="30" fill="#FFFFFF" stroke="{K}" stroke-width="{SW}"/>'
        rp = 11 if expr == 'sorpresa' else 15
        ojos += f'<circle cx="{x + mx}" cy="{ojy + my}" r="{rp}" fill="{K}"/><circle cx="{x + mx + 5}" cy="{ojy + my - 6}" r="4" fill="#FFFFFF"/>'
    o.append(f'<g id="{pid}_ojos">{ojos}</g>')
    o.append(_cejas(expr, ojy))
    # nariz y mejillas
    o.append(f'<path d="M-6 236 Q6 250 -8 256" stroke="{K}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    if p.get('bigote'):
        o.append(f'<path d="M-50 262 Q-26 240 0 252 Q26 240 50 262 Q28 262 0 258 Q-28 262 -50 262 Z" fill="{pelo}" stroke="{K}" stroke-width="5" stroke-linejoin="round"/>')
    if expr in ('feliz', 'picaro', 'decidida') and p['tipo'] == 'ella':
        o.append(f'<ellipse cx="-66" cy="250" rx="16" ry="9" fill="#E8907A" opacity=".55"/><ellipse cx="66" cy="250" rx="16" ry="9" fill="#E8907A" opacity=".55"/>')
    # boca cerrada y abierta
    o.append(f'<g id="{pid}_bc">{_boca_cerrada(expr, by)}</g>')
    if expr == 'serio':
        o.append(f'<g id="{pid}_bo" display="none"><rect x="-26" y="{by - 6}" width="52" height="30" rx="12" fill="#5A1620" stroke="{K}" stroke-width="7"/></g>')
    elif expr == 'triste':
        # boca abierta de llanto: arco hacia arriba (no parece risa)
        o.append(f'<g id="{pid}_bo" display="none">'
                 f'<path d="M-30 {by + 22} Q0 {by - 14} 30 {by + 22} Q0 {by + 30} -30 {by + 22} Z" fill="#6E1A26" stroke="{K}" stroke-width="7" stroke-linejoin="round"/></g>')
    if expr not in ('serio', 'triste'):
        o.append(f'<g id="{pid}_bo" display="none">'
                 f'<path d="M-30 {by - 6} Q0 {by - 12} 30 {by - 6} Q26 {by + 34} 0 {by + 36} Q-26 {by + 34} -30 {by - 6} Z" fill="#6E1A26" stroke="{K}" stroke-width="7" stroke-linejoin="round"/>'
                 f'<ellipse cx="0" cy="{by + 24}" rx="15" ry="8" fill="#E26D6D"/></g>')
    # lágrimas (triste)
    if expr == 'triste':
        o.append(f'<g id="{pid}_lag"><path d="M-46 238 q-10 22 0 30 q10 -8 0 -30 Z" fill="#7CC4F2" stroke="{K}" stroke-width="4"/>'
                 f'<path d="M46 238 q-10 22 0 30 q10 -8 0 -30 Z" fill="#7CC4F2" stroke="{K}" stroke-width="4"/></g>')
    if expr == 'nervioso':
        o.append(f'<path d="M98 110 q-12 26 0 34 q12 -8 0 -34 Z" fill="#9AD8FF" stroke="{K}" stroke-width="4"/>')
    return f'<g id="{pid}_cab">{"".join(o)}</g>'


def mano(lado, ang):
    import math
    sx = -112 if lado == 'i' else 112
    a = math.radians(ang if lado == 'i' else -ang)
    return (sx - 236 * math.sin(a), 360 + 236 * math.cos(a))


def brazo(pid, lado, ang, p, objeto=''):
    """Brazo que cuelga del hombro; ang en grados (0 = abajo; positivo hacia afuera del cuerpo)."""
    sx = -112 if lado == 'i' else 112
    sy = 360
    manga = p['ropa'] if p['tipo'] == 'ella' else p['ropa']
    a = -ang if lado == 'd' else ang
    return (f'<g id="{pid}_b{lado}" transform="rotate({a} {sx} {sy})">'
            f'<rect x="{sx - 30}" y="{sy - 26}" width="60" height="250" rx="30" fill="{manga}" stroke="{K}" stroke-width="{SW}"/>'
            f'<circle cx="{sx}" cy="{sy + 236}" r="31" fill="{p["piel"]}" stroke="{K}" stroke-width="{SW}"/>'
            f'{objeto}</g>')


def cuerpo(p):
    o = []
    if p['tipo'] == 'ella':
        # piernas y zapatos
        for x in (-50, 50):
            o.append(f'<rect x="{x - 24}" y="640" width="48" height="300" rx="20" fill="{p["piel"]}" stroke="{K}" stroke-width="{SW}"/>')
            o.append(f'<path d="M{x - 30} 930 Q{x - 32} 902 {x} 904 Q{x + 40} 904 {x + 44} 936 Q{x + 44} 958 {x + 20} 958 L{x - 22} 958 Q{x - 32} 958 {x - 30} 930 Z" fill="{p["zap"]}" stroke="{K}" stroke-width="{SW}"/>')
        # cuello y vestido
        o.append(f'<rect x="-24" y="300" width="48" height="62" fill="{p["piel"]}" stroke="{K}" stroke-width="{SW}"/>')
        o.append(f'<path d="M-112 352 Q-112 332 -84 330 L-30 326 Q0 366 30 326 L84 330 Q112 332 112 352 L118 520 L168 760 Q0 790 -168 760 L-118 520 Z" fill="{p["ropa"]}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
        o.append(f'<path d="M-118 520 Q0 540 118 520" stroke="{p["ropa2"]}" stroke-width="14" fill="none"/>')
    else:
        for x in (-48, 48):
            o.append(f'<rect x="{x - 32}" y="600" width="64" height="340" rx="18" fill="{p["pant"]}" stroke="{K}" stroke-width="{SW}"/>')
            o.append(f'<path d="M{x - 36} 932 Q{x - 38} 904 {x} 906 Q{x + 46} 906 {x + 50} 936 Q{x + 50} 960 {x + 24} 960 L{x - 28} 960 Q{x - 38} 960 {x - 36} 932 Z" fill="{p["zap"]}" stroke="{K}" stroke-width="{SW}"/>')
        o.append(f'<rect x="-24" y="300" width="48" height="62" fill="{p["piel"]}" stroke="{K}" stroke-width="{SW}"/>')
        # camisa y casaca abierta
        o.append(f'<path d="M-112 356 Q-112 334 -86 332 L86 332 Q112 334 112 356 L118 640 L-118 640 Z" fill="{p["ropa2"]}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
        o.append(f'<path d="M-112 356 Q-112 334 -86 332 L-34 330 L-14 420 L-30 640 L-118 640 Z" fill="{p["ropa"]}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
        o.append(f'<path d="M112 356 Q112 334 86 332 L34 330 L14 420 L30 640 L118 640 Z" fill="{p["ropa"]}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
        o.append(f'<path d="M-34 330 L0 372 L34 330" stroke="{K}" stroke-width="6" fill="none"/>')
        if p.get('mandil'):
            mc = p['mandil']
            o.append(f'<path d="M-60 404 L-34 334 M60 404 L34 334" stroke="{K}" stroke-width="7" stroke-linecap="round"/>')
            o.append(f'<path d="M-70 400 L70 400 L74 560 L108 590 L112 790 Q0 812 -112 790 L-108 590 L-74 560 Z" fill="{mc}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
            o.append(f'<rect x="-44" y="640" width="88" height="66" rx="8" fill="none" stroke="#7E2119" stroke-width="6"/>')
            o.append(f'<path d="M-104 592 L104 592" stroke="#7E2119" stroke-width="6"/>')
        if p.get('pelo_estilo') == 'gorra':
            o.append(f'<path d="M-92 430 L-40 430 L-44 470 Q-66 486 -88 470 Z" fill="#E2B33C" stroke="{K}" stroke-width="5"/>')
            o.append(f'<rect x="40" y="420" width="60" height="18" rx="4" fill="#1C2433" stroke="{K}" stroke-width="4"/>')
            o.append(f'<rect x="-118" y="560" width="236" height="26" fill="#2E3A24" stroke="{K}" stroke-width="5"/><rect x="-16" y="556" width="32" height="34" rx="4" fill="#C9A040" stroke="{K}" stroke-width="4"/>')
    return ''.join(o)


# ---------------------------------------------------------------- utilería (en coordenadas de la mano)
def papel_trato(x, y, s=1.0, firmado=True, titulo='TRATO', fs=22):
    f = (f'<path d="M{x - 40 * s} {y + 52 * s} q{10 * s} {-14 * s} {20 * s} 0 t{20 * s} 0" stroke="#1F3A8A" stroke-width="{3 * s}" fill="none"/>'
         f'<path d="M{x + 6 * s} {y + 52 * s} q{8 * s} {-12 * s} {16 * s} 0 t{16 * s} 0" stroke="#1F3A8A" stroke-width="{3 * s}" fill="none"/>') if firmado else ''
    return (f'<g><rect x="{x - 50 * s}" y="{y - 70 * s}" width="{100 * s}" height="{136 * s}" rx="{6 * s}" fill="#FFFDF6" stroke="{K}" stroke-width="{5 * s}" transform="rotate(-4 {x} {y})"/>'
            f'<text x="{x}" y="{y - 40 * s}" font-family="Poppins" font-weight="700" font-size="{fs * s}" text-anchor="middle" fill="{K}" transform="rotate(-4 {x} {y})">{titulo}</text>'
            + ''.join(f'<rect x="{x - 36 * s}" y="{y + (-26 + 12 * k) * s}" width="{72 * s}" height="{4 * s}" fill="#9AA3AF" transform="rotate(-4 {x} {y})"/>' for k in range(5))
            + f'<g transform="rotate(-4 {x} {y})">{f}</g></g>')


def paraguas(x, y, ang=-22):
    # se sostiene desde la mano (x, y): el palo sube 330 y la tela (radio 300) queda arriba, inclinada hacia la cabeza
    L = 360
    return (f'<g transform="rotate({ang} {x} {y})"><path d="M{x} {y} L{x} {y - L}" stroke="{K}" stroke-width="11"/>'
            f'<path d="M{x - 300} {y - L + 70} Q{x} {y - L - 230} {x + 300} {y - L + 70} Q{x + 225} {y - L + 40} {x + 150} {y - L + 70} Q{x + 75} {y - L + 40} {x} {y - L + 70} Q{x - 75} {y - L + 40} {x - 150} {y - L + 70} Q{x - 225} {y - L + 40} {x - 300} {y - L + 70} Z" fill="#1F2230" stroke="{K}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M{x} {y - L - 80} L{x} {y - L - 110}" stroke="{K}" stroke-width="9"/>'
            f'<path d="M{x} {y} q0 30 -24 30" stroke="{K}" stroke-width="11" fill="none" stroke-linecap="round"/></g>')


def _paraguas_viejo(x, y):
    return (f'<path d="M{x} {y} L{x} {y - 520}" stroke="{K}" stroke-width="10"/>'
            f'<path d="M{x - 300} {y - 470} Q{x} {y - 760} {x + 300} {y - 470} Q{x + 225} {y - 500} {x + 150} {y - 470} Q{x + 75} {y - 500} {x} {y - 470} Q{x - 75} {y - 500} {x - 150} {y - 470} Q{x - 225} {y - 500} {x - 300} {y - 470} Z" fill="#1F2230" stroke="{K}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M{x} {y} q0 26 -22 26" stroke="{K}" stroke-width="10" fill="none" stroke-linecap="round"/>')


def celular(x, y, s=1.0):
    return (f'<rect x="{x - 34 * s}" y="{y - 64 * s}" width="{68 * s}" height="{120 * s}" rx="{12 * s}" fill="#22252E" stroke="{K}" stroke-width="{6 * s}"/>'
            f'<rect x="{x - 26 * s}" y="{y - 54 * s}" width="{52 * s}" height="{96 * s}" rx="{6 * s}" fill="#9FD3FF"/>')


def recibos(x, y):
    o = ''
    for k, (dx, rot) in enumerate(((-26, -10), (0, -2), (26, 7))):
        o += (f'<g transform="rotate({rot} {x + dx} {y})"><rect x="{x + dx - 34}" y="{y - 64}" width="68" height="104" fill="#FFFFFF" stroke="{K}" stroke-width="5"/>'
              + ''.join(f'<rect x="{x + dx - 24}" y="{y - 50 + 14 * j}" width="48" height="4" fill="#9AA3AF"/>' for j in range(5)) + '</g>')
    return o


def reloj(x, y, s=1.0):
    return (f'<rect x="{x - 30 * s}" y="{y - 14 * s}" width="{60 * s}" height="{28 * s}" rx="{8 * s}" fill="#C9A040" stroke="{K}" stroke-width="{5 * s}"/>'
            f'<circle cx="{x}" cy="{y}" r="{22 * s}" fill="#F6E7B0" stroke="{K}" stroke-width="{5 * s}"/><path d="M{x} {y} L{x} {y - 12 * s} M{x} {y} L{x + 9 * s} {y}" stroke="{K}" stroke-width="{4 * s}" stroke-linecap="round"/>')


def carpeta(x, y, texto='PRUEBAS', fs=19, texto2=None):
    o = (f'<rect x="{x - 70}" y="{y - 96}" width="140" height="176" rx="10" fill="#E3B866" stroke="{K}" stroke-width="7"/>'
         f'<rect x="{x - 70}" y="{y - 96}" width="60" height="24" rx="6" fill="#D29F48" stroke="{K}" stroke-width="5"/>')
    if texto2:
        o += (f'<rect x="{x - 62}" y="{y - 56}" width="124" height="68" rx="6" fill="#FFFDF6" stroke="{K}" stroke-width="4"/>'
              f'<text x="{x}" y="{y - 28}" font-family="Poppins" font-weight="700" font-size="{fs}" text-anchor="middle" fill="{K}">{texto}</text>'
              f'<text x="{x}" y="{y - 4}" font-family="Poppins" font-weight="700" font-size="{fs}" text-anchor="middle" fill="{K}">{texto2}</text>')
    else:
        o += (f'<rect x="{x - 62}" y="{y - 46}" width="124" height="52" rx="6" fill="#FFFDF6" stroke="{K}" stroke-width="4"/>'
              f'<text x="{x}" y="{y - 13}" font-family="Poppins" font-weight="700" font-size="{fs}" text-anchor="middle" fill="{K}">{texto}</text>')
    return o


def dni(x, y, s=1.0, rot=0):
    w, h = 170 * s, 108 * s
    return (f'<g transform="rotate({rot} {x} {y})"><rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{10 * s}" fill="#DCEBF2" stroke="{K}" stroke-width="{5 * s}"/>'
            f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{24 * s}" rx="{8 * s}" fill="#4F86A8"/>'
            f'<text x="{x}" y="{y - h / 2 + 18 * s}" font-family="Poppins" font-weight="800" font-size="{17 * s}" text-anchor="middle" fill="#FFFFFF">DNI</text>'
            f'<rect x="{x - w / 2 + 12 * s}" y="{y - h / 2 + 32 * s}" width="{46 * s}" height="{60 * s}" rx="{4 * s}" fill="#C9B29A" stroke="{K}" stroke-width="{3 * s}"/>'
            f'<circle cx="{x - w / 2 + 35 * s}" cy="{y - h / 2 + 54 * s}" r="{12 * s}" fill="#8A5A3B"/>'
            f'<path d="M{x - w / 2 + 17 * s} {y - h / 2 + 92 * s} q{18 * s} {-26 * s} {36 * s} 0 Z" fill="#8A5A3B"/>'
            + ''.join(f'<rect x="{x - w / 2 + 70 * s}" y="{y - h / 2 + (38 + 14 * k) * s}" width="{(86 - 10 * (k % 2)) * s}" height="{6 * s}" rx="{3 * s}" fill="#7C93A3"/>' for k in range(4))
            + '</g>')


def bolsa_hielo(x, y, s=1.0):
    o = (f'<path d="M{x - 52 * s} {y - 40 * s} Q{x - 60 * s} {y + 70 * s} {x - 30 * s} {y + 86 * s} L{x + 30 * s} {y + 86 * s} Q{x + 60 * s} {y + 70 * s} {x + 52 * s} {y - 40 * s} Z" fill="#DDF2FF" fill-opacity=".92" stroke="{K}" stroke-width="{5 * s}"/>'
         f'<path d="M{x - 18 * s} {y - 40 * s} L{x - 8 * s} {y - 66 * s} L{x + 8 * s} {y - 66 * s} L{x + 18 * s} {y - 40 * s}" fill="#BFE3F7" stroke="{K}" stroke-width="{4 * s}"/>')
    for (dx, dy) in ((-26, 10), (2, 0), (28, 14), (-14, 44), (16, 46)):
        o += f'<rect x="{x + (dx - 13) * s}" y="{y + (dy - 13) * s}" width="{26 * s}" height="{26 * s}" rx="{5 * s}" fill="#FFFFFF" stroke="#7FB6D6" stroke-width="{3 * s}"/>'
    return o


def fuego_svg(color, seed=0, n=16):
    import math
    rng = random.Random(seed)
    o = ['<svg viewBox="-200 -200 400 400" width="100%" height="100%">']
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.08, 0.08)
        r0, r1 = 40, rng.uniform(150, 190)
        o.append(f'<line x1="{r0 * math.cos(a):.0f}" y1="{r0 * math.sin(a):.0f}" x2="{r1 * math.cos(a):.0f}" y2="{r1 * math.sin(a):.0f}" stroke="{color}" stroke-width="7" stroke-linecap="round"/>')
        o.append(f'<circle cx="{(r1 + 14) * math.cos(a):.0f}" cy="{(r1 + 14) * math.sin(a):.0f}" r="7" fill="#FFF6D0"/>')
    o.append(f'<circle cx="0" cy="0" r="18" fill="#FFF6D0"/></svg>')
    return ''.join(o)


def _fuegos_fijos(rng, zona, n=5):
    import math
    x0, y0, x1, y1 = zona
    o = ''
    for k in range(n):
        cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y1); col = rng.choice(['#F5C84C', '#FF6B6B', '#6EE7F0', '#C084FC', '#7CF29A'])
        r = rng.uniform(50, 95); m = 12
        for j in range(m):
            a = 2 * math.pi * j / m
            o += f'<line x1="{cx + r * 0.3 * math.cos(a):.0f}" y1="{cy + r * 0.3 * math.sin(a):.0f}" x2="{cx + r * math.cos(a):.0f}" y2="{cy + r * math.sin(a):.0f}" stroke="{col}" stroke-width="5" stroke-linecap="round" opacity=".85"/>'
    return o


def patrullero_svg():
    return (f'<svg viewBox="0 0 900 420" width="100%" height="100%">'
            f'<path d="M40 300 Q36 230 110 214 L250 196 L330 110 Q350 92 380 92 L600 92 Q630 92 650 112 L740 200 L820 214 Q870 226 868 300 L868 330 L40 330 Z" fill="#F4F4F2" stroke="{K}" stroke-width="9" stroke-linejoin="round"/>'
            f'<path d="M352 118 L600 118 L690 204 L290 204 Z" fill="#20304A" stroke="{K}" stroke-width="7" stroke-linejoin="round"/>'
            f'<line x1="480" y1="118" x2="480" y2="204" stroke="{K}" stroke-width="8"/>'
            f'<rect x="40" y="240" width="828" height="40" fill="#2E6B3A" stroke="{K}" stroke-width="6"/>'
            f'<text x="470" y="272" font-family="Poppins" font-weight="800" font-size="34" letter-spacing="6" text-anchor="middle" fill="#FFFFFF">POLICÍA</text>'
            f'<rect x="400" y="62" width="160" height="32" rx="10" fill="#2A2E38" stroke="{K}" stroke-width="6"/>'
            f'<circle cx="210" cy="332" r="64" fill="#1A1A1E" stroke="{K}" stroke-width="7"/><circle cx="210" cy="332" r="28" fill="#9AA3AF"/>'
            f'<circle cx="710" cy="332" r="64" fill="#1A1A1E" stroke="{K}" stroke-width="7"/><circle cx="710" cy="332" r="28" fill="#9AA3AF"/>'
            f'<rect x="842" y="226" width="26" height="22" rx="6" fill="#FFE7A0" stroke="{K}" stroke-width="4"/></svg>')


def mesa_ano_nuevo_svg():
    uvas = ''.join(f'<circle cx="{238 + (k % 4) * 22}" cy="{78 - (k // 4) * 18}" r="12" fill="#6B8E23" stroke="{K}" stroke-width="3"/>' for k in range(12))
    return (f'<svg viewBox="0 0 1080 420" width="100%" height="100%">'
            f'<path d="M-10 70 L1090 70 L1090 430 L-10 430 Z" fill="#F2C230" stroke="{K}" stroke-width="8"/>'
            f'<path d="M-10 70 L1090 70" stroke="{K}" stroke-width="8"/>'
            + ''.join(f'<path d="M{k} 70 q30 40 60 0" stroke="#D49F12" stroke-width="5" fill="none"/>' for k in range(-10, 1090, 60)) +
            f'<ellipse cx="270" cy="84" rx="90" ry="24" fill="#FFFFFF" stroke="{K}" stroke-width="5"/>{uvas}'
            f'<rect x="700" y="-40" width="150" height="110" rx="10" fill="#C8102E" stroke="{K}" stroke-width="6"/><rect x="700" y="-8" width="150" height="20" fill="#F2C230"/>'
            f'<path d="M560 70 L548 -36 L592 -36 L580 70 Z" fill="#E8F6FF" fill-opacity=".8" stroke="{K}" stroke-width="5"/>'
            f'</svg>')


def mostrador_svg():
    return (f'<svg viewBox="0 0 620 520" width="100%" height="100%">'
            f'<rect x="0" y="0" width="620" height="60" rx="8" fill="#8A6A44" stroke="{K}" stroke-width="8"/>'
            f'<rect x="12" y="56" width="596" height="470" fill="#5E7A55" stroke="{K}" stroke-width="8"/>'
            f'<rect x="60" y="120" width="500" height="16" rx="6" fill="#4A6344"/>'
            f'<rect x="420" y="-34" width="120" height="36" rx="4" fill="#FFFFFF" stroke="{K}" stroke-width="5"/><rect x="430" y="-26" width="70" height="5" fill="#9AA3AF"/><rect x="430" y="-14" width="90" height="5" fill="#9AA3AF"/></svg>')



def persona_svg(pid, nombre, expr='neutra', bi=8, bd=8, delante='', detras='', mira=(0, 0), arriba=''):
    """SVG completo del personaje (viewBox -330 -40 660 1010). bi/bd: ángulos de los brazos (negativo = por delante del cuerpo).
    delante: utilería en la mano (coordenadas del personaje; usar mano()); arriba: lo que va sobre la cabeza (paraguas)."""
    p = PERSONAS[nombre]
    o = (cuerpo(p) + brazo(pid, 'i', bi, p) + brazo(pid, 'd', bd, p) + delante + cabeza(pid, p, expr, mira) + arriba)
    return (f'<svg viewBox="-330 -40 660 1010" width="100%" height="100%" style="overflow:visible">'
            f'<g id="{pid}_todo">{detras}{o}</g></svg>')


# ---------------------------------------------------------------- fondos (1080 x 1920)
def _ventanas(rng, x0, y0, w, h, cols, filas, on=0.55):
    o = ''
    cw, chh = w / cols, h / filas
    for i in range(cols):
        for j in range(filas):
            c = '#F5C84C' if rng.random() < on else '#2C3A4E'
            o += f'<rect x="{x0 + i * cw + cw * 0.22:.0f}" y="{y0 + j * chh + chh * 0.2:.0f}" width="{cw * 0.56:.0f}" height="{chh * 0.56:.0f}" fill="{c}"/>'
    return o


def fondo_lluvia():
    rng = random.Random(7)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">',
         '<defs><radialGradient id="farol" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFE7A0" stop-opacity=".75"/><stop offset="1" stop-color="#FFE7A0" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="vit" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="#FFD98A"/><stop offset="1" stop-color="#E9A84C"/></radialGradient>'
         '<linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#121B28"/><stop offset="1" stop-color="#1E2A38"/></linearGradient></defs>',
         '<rect width="1080" height="1920" fill="url(#cielo)"/>']
    # edificios lejanos
    for (x, w, h, col) in ((-20, 260, 900, '#1A2433'), (220, 220, 760, '#202C3D'), (420, 240, 980, '#1A2433')):
        o.append(f'<rect x="{x}" y="{1500 - h}" width="{w}" height="{h}" fill="{col}" stroke="{K}" stroke-width="6"/>')
        o.append(_ventanas(rng, x + 10, 1500 - h + 30, w - 20, h - 80, 4, int((h - 80) / 70), 0.5))
    # árbol (izquierda)
    o.append(f'<rect x="96" y="1040" width="40" height="560" fill="#2B2119" stroke="{K}" stroke-width="6"/>')
    for (cx, cy, r) in ((116, 980, 150), (40, 1060, 110), (200, 1080, 120), (110, 1120, 120)):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#1E3B2C" stroke="{K}" stroke-width="7"/>')
    # farol
    o.append('<circle cx="300" cy="900" r="210" fill="url(#farol)"/>')
    o.append(f'<rect x="292" y="900" width="16" height="720" fill="#20232B" stroke="{K}" stroke-width="5"/>')
    o.append(f'<path d="M262 900 L338 900 L326 858 L274 858 Z" fill="#2A2E38" stroke="{K}" stroke-width="6"/><circle cx="300" cy="910" r="18" fill="#FFF1C2"/>')
    # cafetería (derecha): pared, toldo a rayas, vitrina cálida, letrero
    o.append(f'<rect x="600" y="560" width="500" height="1060" fill="#E8E2D3" stroke="{K}" stroke-width="7"/>')
    for k in range(13):
        o.append(f'<rect x="600" y="{560 + k * 80}" width="500" height="3" fill="#CFC7B4"/>')
    o.append(f'<rect x="640" y="630" width="420" height="92" rx="10" fill="#2E4A3A" stroke="{K}" stroke-width="6"/>')
    o.append('<text x="850" y="694" font-family="Lora" font-style="italic" font-weight="700" font-size="54" text-anchor="middle" fill="#F3E6C4">Cafetería</text>')
    # toldo
    for k in range(9):
        c = '#2F6B4F' if k % 2 == 0 else '#F3EAD3'
        o.append(f'<path d="M{600 + k * 56} 760 L{656 + k * 56} 760 L{656 + k * 56} 860 Q{628 + k * 56} 884 {600 + k * 56} 860 Z" fill="{c}" stroke="{K}" stroke-width="5"/>')
    o.append(f'<rect x="596" y="744" width="510" height="24" fill="#24543F" stroke="{K}" stroke-width="5"/>')
    # vitrina con panes y torta
    o.append(f'<rect x="640" y="900" width="420" height="420" fill="url(#vit)" stroke="{K}" stroke-width="8"/>')
    for yy in (1010, 1130, 1250):
        o.append(f'<rect x="652" y="{yy}" width="396" height="10" fill="#8A5A3B" stroke="{K}" stroke-width="3"/>')
    for k in range(5):
        o.append(f'<ellipse cx="{690 + k * 80}" cy="{992}" rx="30" ry="16" fill="#C98A47" stroke="{K}" stroke-width="4"/>')
    for k in range(4):
        o.append(f'<path d="M{680 + k * 96} {1126} q30 -44 60 0 Z" fill="#B86A3A" stroke="{K}" stroke-width="4"/>')
    o.append(f'<rect x="770" y="1186" width="120" height="64" rx="8" fill="#F7EEE8" stroke="{K}" stroke-width="4"/><rect x="770" y="1186" width="120" height="18" fill="#E58AA0"/>')
    o.append(f'<circle cx="980" cy="1040" r="48" fill="#FFF7D6" opacity=".55"/>')
    o.append(f'<rect x="600" y="1320" width="500" height="300" fill="#D9D1BF" stroke="{K}" stroke-width="7"/>')
    # vereda y pista mojada
    o.append(f'<rect x="-10" y="1600" width="1100" height="330" fill="#2B3440" stroke="{K}" stroke-width="7"/>')
    o.append(f'<rect x="-10" y="1600" width="1100" height="26" fill="#3A4554"/>')
    for (x, w) in ((240, 120), (700, 260), (860, 90)):
        o.append(f'<rect x="{x}" y="{1660 + rng.randint(0, 120)}" width="{w}" height="8" rx="4" fill="#F5C84C" opacity=".35"/>')
    o.append('</svg>')
    return ''.join(o)


def fondo_cocina(noche=True):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">',
         '<defs><radialGradient id="luz" cx="50%" cy="0%" r="100%"><stop offset="0" stop-color="#FFC66B" stop-opacity=".5"/><stop offset=".6" stop-color="#FFC66B" stop-opacity=".16"/><stop offset="1" stop-color="#FFC66B" stop-opacity="0"/></radialGradient></defs>',
         '<rect width="1080" height="1920" fill="#556B55"/>']
    for k in range(0, 1080, 90):
        o.append(f'<rect x="{k}" y="0" width="4" height="1500" fill="#4E634E"/>')
    # alacenas (crema)
    for (x, w) in ((-10, 330), (760, 330)):
        o.append(f'<rect x="{x}" y="160" width="{w}" height="420" rx="6" fill="#D8D4C7" stroke="{K}" stroke-width="7"/>')
        o.append(f'<line x1="{x + w / 2}" y1="160" x2="{x + w / 2}" y2="580" stroke="{K}" stroke-width="6"/>')
        o.append(f'<circle cx="{x + w / 2 - 22}" cy="380" r="9" fill="#8A6A3B" stroke="{K}" stroke-width="3"/><circle cx="{x + w / 2 + 22}" cy="380" r="9" fill="#8A6A3B" stroke="{K}" stroke-width="3"/>')
    # ventana de noche con lluvia (centro)
    o.append(f'<rect x="380" y="300" width="320" height="380" rx="8" fill="#1B2737" stroke="{K}" stroke-width="9"/>')
    o.append(f'<line x1="540" y1="300" x2="540" y2="680" stroke="{K}" stroke-width="8"/><line x1="380" y1="490" x2="700" y2="490" stroke="{K}" stroke-width="8"/>')
    for k in range(14):
        x = 400 + (k * 23) % 290; y = 320 + (k * 53) % 340
        o.append(f'<line x1="{x}" y1="{y}" x2="{x - 8}" y2="{y + 30}" stroke="#7FA7D6" stroke-width="3" opacity=".7"/>')
    # foto familiar (sus papás)
    o.append(f'<rect x="86" y="650" width="200" height="160" rx="6" fill="#F3EAD3" stroke="{K}" stroke-width="7"/>')
    o.append(f'<circle cx="134" cy="704" r="21" fill="#C99572" stroke="{K}" stroke-width="4"/><path d="M106 790 q28 -52 56 0 Z" fill="#7A6A4F" stroke="{K}" stroke-width="4"/>')
    o.append(f'<circle cx="238" cy="704" r="21" fill="#E8C3A3" stroke="{K}" stroke-width="4"/><path d="M210 790 q28 -52 56 0 Z" fill="#B05A4A" stroke="{K}" stroke-width="4"/>')
    o.append(f'<circle cx="186" cy="736" r="15" fill="#F2C4A2" stroke="{K}" stroke-width="4"/><path d="M168 790 q18 -36 36 0 Z" fill="#A8202E" stroke="{K}" stroke-width="4"/>')
    # lámpara colgante y círculo de luz
    o.append(f'<line x1="540" y1="0" x2="540" y2="760" stroke="{K}" stroke-width="6"/>')
    o.append('<ellipse cx="540" cy="1260" rx="620" ry="520" fill="url(#luz)"/>')
    o.append(f'<path d="M450 820 Q540 700 630 820 Z" fill="#2E4A3A" stroke="{K}" stroke-width="7"/><ellipse cx="540" cy="822" rx="40" ry="12" fill="#FFF1C2"/>')
    # zócalo y piso
    o.append(f'<rect x="-10" y="1500" width="1100" height="440" fill="#8B6A4A" stroke="{K}" stroke-width="7"/>')
    for k in range(-10, 1100, 120):
        o.append(f'<line x1="{k}" y1="1500" x2="{k + 60}" y2="1940" stroke="#765A3E" stroke-width="5"/>')
    o.append('</svg>')
    return ''.join(o)


def mesa_svg():
    return (f'<svg viewBox="0 0 1080 420" width="100%" height="100%"><rect x="-10" y="40" width="1100" height="60" rx="10" fill="#8A5A3B" stroke="{K}" stroke-width="8"/>'
            f'<rect x="-10" y="96" width="1100" height="330" fill="#7A4E33" stroke="{K}" stroke-width="8"/>'
            f'<rect x="60" y="100" width="40" height="320" fill="#6A432C" stroke="{K}" stroke-width="5"/><rect x="980" y="100" width="40" height="320" fill="#6A432C" stroke="{K}" stroke-width="5"/></svg>')


def fondo_juzgado(noche=False, letrero=True):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">']
    if noche:
        o.append(_cielo_noche(random.Random(2), '#0B1222', '#22324F', 60))
        o.append(f'<circle cx="860" cy="250" r="70" fill="#F3EAC2" stroke="{K}" stroke-width="6"/><circle cx="890" cy="232" r="62" fill="#16213A"/>')
    else:
        o.append('<defs><linearGradient id="cd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8CC8F2"/><stop offset="1" stop-color="#D7EEFB"/></linearGradient></defs>')
        o.append('<rect width="1080" height="1920" fill="url(#cd)"/>')
        for (cx, cy, rx) in ((200, 240, 120), (820, 330, 150)):
            o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{rx * 0.42:.0f}" fill="#FFFFFF" stroke="{K}" stroke-width="6"/>')
    # edificio con columnas
    o.append(f'<path d="M80 600 L540 400 L1000 600 Z" fill="#E9DFC8" stroke="{K}" stroke-width="8" stroke-linejoin="round"/>')
    o.append(f'<rect x="100" y="600" width="880" height="56" fill="#DCCFB2" stroke="{K}" stroke-width="7"/>')
    if letrero:
        o.append('<text x="540" y="642" font-family="Poppins" font-weight="700" font-size="40" letter-spacing="10" text-anchor="middle" fill="#3B3226">JUZGADO</text>')
    o.append(f'<rect x="120" y="656" width="840" height="760" fill="#E9DFC8" stroke="{K}" stroke-width="8"/>')
    for k in range(6):
        x = 170 + k * 140
        o.append(f'<rect x="{x}" y="680" width="70" height="720" fill="#F6F0E2" stroke="{K}" stroke-width="6"/>')
        o.append(f'<rect x="{x - 10}" y="666" width="90" height="26" fill="#DCCFB2" stroke="{K}" stroke-width="5"/>')
    o.append(f'<rect x="460" y="1060" width="160" height="356" rx="8" fill="{'#F5D58A' if noche else '#6B4A2E'}" stroke="{K}" stroke-width="7"/>')
    for k in range(4):
        o.append(f'<rect x="{60 - k * 10}" y="{1416 + k * 44}" width="{960 + k * 20}" height="44" fill="#CFC3A8" stroke="{K}" stroke-width="6"/>')
    o.append(f'<rect x="-10" y="1592" width="1100" height="340" fill="#B9C0C8" stroke="{K}" stroke-width="7"/>')
    for (x) in (40, 1000):
        o.append(f'<rect x="{x - 10}" y="1240" width="20" height="360" fill="#3B2A1C" stroke="{K}" stroke-width="5"/><circle cx="{x}" cy="1220" r="80" fill="#3E7A4F" stroke="{K}" stroke-width="7"/>')
    o.append('</svg>')
    return ''.join(o)


def fondo_estudio(piso=1200):
    """Despacho del Estudio en el mismo estilo plano: pared azul marino, estantes, placa y luz azul detrás de Francisco."""
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">',
         '<defs><radialGradient id="foco" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#9CC7FF" stop-opacity=".55"/><stop offset="1" stop-color="#9CC7FF" stop-opacity="0"/></radialGradient></defs>',
         '<rect width="1080" height="1920" fill="#1C355E"/>']
    for k in range(0, 1080, 120):
        o.append(f'<rect x="{k}" y="0" width="5" height="{piso}" fill="#17304F"/>')
    # estantes con libros a la derecha
    o.append(f'<rect x="820" y="300" width="250" height="900" rx="6" fill="#6B4A2E" stroke="{K}" stroke-width="7"/>')
    rng = random.Random(3)
    for j in range(5):
        y = 340 + j * 170
        o.append(f'<rect x="834" y="{y + 130}" width="222" height="14" fill="#4E3421"/>')
        x = 840
        while x < 1040:
            w = rng.randint(18, 30); h = rng.randint(90, 122)
            c = rng.choice(['#A8202E', '#2F6B4F', '#C9A040', '#3B5B8C', '#7A4E33', '#E8E1D2'])
            o.append(f'<rect x="{x}" y="{y + 130 - h}" width="{w}" height="{h}" fill="{c}" stroke="{K}" stroke-width="3"/>')
            x += w + 3
    # diploma a la izquierda

    # foco azul claro detrás de Francisco (no sube sobre los titulares)
    o.append(f'<ellipse cx="250" cy="{piso - 330}" rx="300" ry="420" fill="url(#foco)"/>')
    # zócalo y piso
    o.append(f'<rect x="-10" y="{piso}" width="1100" height="{1940 - piso}" fill="#3A2A1E" stroke="{K}" stroke-width="7"/>')
    for k in range(-10, 1100, 140):
        o.append(f'<line x1="{k}" y1="{piso}" x2="{k + 70}" y2="1940" stroke="#2E2117" stroke-width="5"/>')
    o.append(f'<ellipse cx="250" cy="{piso + 10}" rx="230" ry="26" fill="#2A1E15" opacity=".8"/>')
    o.append('</svg>')
    return ''.join(o)


def _cielo_noche(rng, c0='#0E1830', c1='#25365A', estrellas=40):
    o = (f'<defs><linearGradient id="cn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></linearGradient>'
         '<radialGradient id="farol" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFE7A0" stop-opacity=".7"/><stop offset="1" stop-color="#FFE7A0" stop-opacity="0"/></radialGradient></defs>'
         '<rect width="1080" height="1920" fill="url(#cn)"/>')
    for _ in range(estrellas):
        o += f'<circle cx="{rng.uniform(0, 1080):.0f}" cy="{rng.uniform(0, 700):.0f}" r="{rng.uniform(1.5, 3.5):.1f}" fill="#FFFFFF" opacity="{rng.uniform(.4, .9):.2f}"/>'
    return o


def _reloj_pared(cx, cy, r, hh, mm):
    import math
    ah = math.radians((hh % 12 + mm / 60) * 30); am = math.radians(mm * 6)
    o = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFDF6" stroke="{K}" stroke-width="9"/>'
    for k in range(12):
        a = math.radians(k * 30)
        o += f'<line x1="{cx + 0.78 * r * math.sin(a):.0f}" y1="{cy - 0.78 * r * math.cos(a):.0f}" x2="{cx + 0.9 * r * math.sin(a):.0f}" y2="{cy - 0.9 * r * math.cos(a):.0f}" stroke="{K}" stroke-width="5"/>'
    o += f'<line x1="{cx}" y1="{cy}" x2="{cx + 0.5 * r * math.sin(ah):.0f}" y2="{cy - 0.5 * r * math.cos(ah):.0f}" stroke="{K}" stroke-width="11" stroke-linecap="round"/>'
    o += f'<line x1="{cx}" y1="{cy}" x2="{cx + 0.76 * r * math.sin(am):.0f}" y2="{cy - 0.76 * r * math.cos(am):.0f}" stroke="#B3192B" stroke-width="7" stroke-linecap="round"/>'
    return o + f'<circle cx="{cx}" cy="{cy}" r="9" fill="{K}"/>'


def fondo_sala(texto='¡FELIZ 2027!', hh=11, mm=50, dy=230, letrero=True):
    rng = random.Random(11)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">',
         '<defs><radialGradient id="luz" cx="50%" cy="10%" r="90%"><stop offset="0" stop-color="#FFD27A" stop-opacity=".45"/><stop offset="1" stop-color="#FFD27A" stop-opacity="0"/></radialGradient></defs>',
         '<rect width="1080" height="1920" fill="#E7D3AE"/>']
    for k in range(0, 1080, 72):
        o.append(f'<rect x="{k}" y="0" width="5" height="1500" fill="#DCC59B"/>')
    # ventana con fuegos artificiales
    o.append(f'<rect x="90" y="330" width="420" height="500" rx="10" fill="#14213A" stroke="{K}" stroke-width="10"/>')
    o.append(f'<g clip-path="inset(0)">{_fuegos_fijos(rng, (130, 380, 470, 640), 4)}</g>')
    o.append(f'<line x1="300" y1="330" x2="300" y2="830" stroke="{K}" stroke-width="9"/><line x1="90" y1="580" x2="510" y2="580" stroke="{K}" stroke-width="9"/>')
    o.append(f'<path d="M70 320 L530 320" stroke="#7A4E33" stroke-width="18" stroke-linecap="round"/>')
    # guirnalda «¡FELIZ 2027!»
    if letrero:
        o.append(f'<path d="M40 {300 + dy} Q540 {390 + dy} 1040 {300 + dy}" stroke="{K}" stroke-width="5" fill="none"/>')
    letras = list(texto) if letrero else []
    for k, ch in enumerate(letras):
        x = 70 + k * 85; y = 300 + dy + 90 * (1 - ((x - 540) / 500) ** 2) * 0.9
        if ch == ' ':
            continue
        col = '#F2C230' if k % 2 == 0 else '#FFFFFF'
        o.append(f'<path d="M{x - 34} {y - 6} L{x + 34} {y - 6} L{x} {y + 70} Z" fill="{col}" stroke="{K}" stroke-width="5" stroke-linejoin="round"/>')
        o.append(f'<text x="{x}" y="{y + 30}" font-family="Poppins" font-weight="800" font-size="30" text-anchor="middle" fill="#B3192B">{ch}</text>')
    # reloj de pared
    if letrero:
        o.append(_reloj_pared(840, 760, 90, hh, mm))
    # aparador
    o.append(f'<rect x="660" y="900" width="380" height="380" rx="8" fill="#8A5A3B" stroke="{K}" stroke-width="8"/>')
    o.append(f'<line x1="850" y1="900" x2="850" y2="1280" stroke="{K}" stroke-width="6"/>')
    o.append(f'<rect x="700" y="820" width="90" height="80" rx="6" fill="#F3EAD3" stroke="{K}" stroke-width="6"/><circle cx="745" cy="852" r="16" fill="#C99572"/>')
    o.append('<ellipse cx="540" cy="700" rx="620" ry="700" fill="url(#luz)"/>')
    o.append(f'<rect x="-10" y="1500" width="1100" height="440" fill="#8B6A4A" stroke="{K}" stroke-width="7"/>')
    for k in range(-10, 1100, 120):
        o.append(f'<line x1="{k}" y1="1500" x2="{k + 60}" y2="1940" stroke="#765A3E" stroke-width="5"/>')
    o.append('</svg>')
    return ''.join(o)


def fondo_calle(letrero=True):
    rng = random.Random(5)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">', _cielo_noche(rng)]
    o.append(_fuegos_fijos(rng, (80, 160, 1000, 560), 5))
    casas = ((-20, 340, 760, '#C96F4A'), (320, 330, 860, '#3E7C8C'))
    for (x, w, h, col) in casas:
        o.append(f'<rect x="{x}" y="{1620 - h}" width="{w}" height="{h}" fill="{col}" stroke="{K}" stroke-width="7"/>')
        o.append(f'<rect x="{x - 8}" y="{1620 - h - 20}" width="{w + 16}" height="26" fill="#3B2A1C" stroke="{K}" stroke-width="5"/>')
        for j in range(2):
            for i in range(2):
                c = '#F5C84C' if rng.random() < 0.7 else '#2C3A4E'
                o.append(f'<rect x="{x + 50 + i * 150}" y="{1620 - h + 80 + j * 260}" width="100" height="130" fill="{c}" stroke="{K}" stroke-width="6"/>')
        o.append(f'<rect x="{x + w / 2 - 55}" y="{1620 - 240}" width="110" height="240" fill="#5A3A26" stroke="{K}" stroke-width="6"/>')
    # bodega
    o.append(f'<rect x="650" y="540" width="450" height="1080" fill="#E4DCC8" stroke="{K}" stroke-width="7"/>')
    o.append(f'<rect x="680" y="570" width="390" height="100" rx="10" fill="#B3192B" stroke="{K}" stroke-width="6"/>')
    if letrero:
        o.append('<text x="875" y="640" font-family="Poppins" font-weight="800" font-size="62" letter-spacing="6" text-anchor="middle" fill="#FFFFFF">BODEGA</text>')
    for x in (700, 890):
        o.append(f'<rect x="{x}" y="720" width="150" height="170" fill="#F5C84C" stroke="{K}" stroke-width="6"/>')
    o.append(f'<rect x="690" y="1150" width="370" height="300" fill="#FFD98A" stroke="{K}" stroke-width="8"/>')
    for k in range(7):
        o.append(f'<line x1="{690 + k * 53}" y1="1150" x2="{690 + k * 53}" y2="1450" stroke="#3B3B3B" stroke-width="5"/>')
    # farol
    o.append('<circle cx="600" cy="760" r="200" fill="url(#farol)"/>')
    o.append(f'<rect x="592" y="760" width="16" height="860" fill="#20232B" stroke="{K}" stroke-width="5"/>')
    o.append(f'<path d="M562 760 L638 760 L626 718 L574 718 Z" fill="#2A2E38" stroke="{K}" stroke-width="6"/><circle cx="600" cy="770" r="18" fill="#FFF1C2"/>')
    o.append(f'<rect x="-10" y="1620" width="1100" height="320" fill="#3A4150" stroke="{K}" stroke-width="7"/>')
    o.append(f'<rect x="-10" y="1620" width="1100" height="40" fill="#8A8F99" stroke="{K}" stroke-width="5"/>')
    o.append('</svg>')
    return ''.join(o)


def fondo_comisaria_ext(letrero=True):
    rng = random.Random(9)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">', _cielo_noche(rng, '#0B1222', '#1C2A44', 50)]
    for (cx, cy, rx) in ((220, 300, 200), (820, 240, 240)):
        o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{rx * 0.32:.0f}" fill="#9AA3B5" opacity=".18"/>')
    o.append(f'<rect x="40" y="500" width="1000" height="1120" fill="#D9D5C8" stroke="{K}" stroke-width="8"/>')
    o.append(f'<rect x="40" y="500" width="1000" height="60" fill="#2F5E3A" stroke="{K}" stroke-width="7"/>')
    if letrero:
        o.append(f'<rect x="200" y="580" width="680" height="110" rx="12" fill="#2F5E3A" stroke="{K}" stroke-width="7"/>')
        o.append('<text x="540" y="658" font-family="Poppins" font-weight="800" font-size="70" letter-spacing="10" text-anchor="middle" fill="#FFFFFF">COMISARÍA</text>')
    for x in (110, 800):
        o.append(f'<rect x="{x}" y="990" width="170" height="250" fill="#2C3A4E" stroke="{K}" stroke-width="7"/>')
        for k in range(5):
            o.append(f'<line x1="{x + 20 + k * 33}" y1="990" x2="{x + 20 + k * 33}" y2="1240" stroke="#5A6272" stroke-width="7"/>')
    o.append(f'<rect x="400" y="1000" width="280" height="620" fill="#F5D58A" stroke="{K}" stroke-width="8"/>')
    o.append(f'<rect x="400" y="1000" width="280" height="40" fill="#E2B86A" stroke="{K}" stroke-width="5"/>')
    for k in range(3):
        o.append(f'<rect x="{360 - k * 20}" y="{1620 + k * 36}" width="{360 + k * 40}" height="36" fill="#BFB8A6" stroke="{K}" stroke-width="5"/>')
    o.append(f'<rect x="-10" y="1620" width="1100" height="320" fill="#4A4F5C" stroke="{K}" stroke-width="7"/>')
    o.append('<circle cx="960" cy="640" r="170" fill="url(#farol)"/>')
    o.append(f'<rect x="952" y="640" width="16" height="980" fill="#20232B" stroke="{K}" stroke-width="5"/><circle cx="960" cy="650" r="18" fill="#FFF1C2"/>')
    o.append('</svg>')
    return ''.join(o)


def fondo_comisaria_int(letrero=True):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">',
         '<rect width="1080" height="1920" fill="#CBD5BE"/>',
         f'<rect x="0" y="1060" width="1080" height="440" fill="#8FA083" stroke="{K}" stroke-width="6"/>']
    o.append(f'<rect x="80" y="330" width="380" height="300" rx="8" fill="#B88A55" stroke="{K}" stroke-width="8"/>')
    rng = random.Random(4)
    for k in range(5):
        x = 110 + (k % 3) * 115; y = 360 + (k // 3) * 140
        o.append(f'<rect x="{x}" y="{y}" width="95" height="115" fill="#FFFDF6" stroke="{K}" stroke-width="4" transform="rotate({rng.uniform(-4, 4):.1f} {x + 47} {y + 57})"/>')
        o.append(f'<circle cx="{x + 47}" cy="{y + 8}" r="7" fill="#B3192B"/>')
    o.append(_reloj_pared(985, 258, 78, 4, 10))
    if letrero:
        o.append(f'<rect x="500" y="600" width="560" height="80" rx="10" fill="#E9E4D6" stroke="{K}" stroke-width="6"/>')
    if letrero:
        o.append('<text x="780" y="654" font-family="Poppins" font-weight="800" font-size="34" letter-spacing="3" text-anchor="middle" fill="#2E3A24">ATENCIÓN AL PÚBLICO</text>')
    o.append(f'<rect x="60" y="1180" width="360" height="40" rx="8" fill="#6B4A2E" stroke="{K}" stroke-width="6"/><rect x="80" y="1216" width="24" height="120" fill="#4E3421"/><rect x="376" y="1216" width="24" height="120" fill="#4E3421"/>')
    o.append(f'<rect x="-10" y="1500" width="1100" height="440" fill="#A8A498" stroke="{K}" stroke-width="7"/>')
    for k in range(-10, 1100, 160):
        o.append(f'<line x1="{k}" y1="1500" x2="{k}" y2="1940" stroke="#928E82" stroke-width="5"/>')
    o.append('</svg>')
    return ''.join(o)


def fondo_polleria(cal=('DIC', '31', ''), letrero=True, hh=4, mm=10, horno=True, menu=True):
    """Pollería de barrio (plano, colores cálidos): pared amarilla, zócalo de mayólicas, pizarra del menú,
    calendario de pared, reloj y horno de pollos a la brasa. cal = (mes, día, rótulo)."""
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">',
         '<defs><radialGradient id="brasa" cx="50%" cy="85%" r="75%"><stop offset="0" stop-color="#FFB347"/><stop offset=".55" stop-color="#E2571E"/><stop offset="1" stop-color="#5A1E0C"/></radialGradient>'
         '<radialGradient id="luzp" cx="50%" cy="0%" r="95%"><stop offset="0" stop-color="#FFF3C4" stop-opacity=".55"/><stop offset="1" stop-color="#FFF3C4" stop-opacity="0"/></radialGradient></defs>',
         '<rect width="1080" height="1920" fill="#F2BE4E"/>']
    for k in range(0, 1080, 80):
        o.append(f'<rect x="{k}" y="0" width="6" height="1120" fill="#E8B23F"/>')
    # zócalo de mayólicas blancas
    o.append(f'<rect x="-10" y="1120" width="1100" height="390" fill="#F4F1E8" stroke="{K}" stroke-width="7"/>')
    for x in range(-10, 1100, 90):
        o.append(f'<line x1="{x}" y1="1120" x2="{x}" y2="1510" stroke="#D6D2C6" stroke-width="4"/>')
    for y in range(1120, 1510, 90):
        o.append(f'<line x1="-10" y1="{y}" x2="1100" y2="{y}" stroke="#D6D2C6" stroke-width="4"/>')
    o.append(f'<rect x="-10" y="1110" width="1100" height="22" fill="#C0392B" stroke="{K}" stroke-width="6"/>')
    # pizarra del menú (sin precios)
    if menu:
        o.append(f'<rect x="54" y="424" width="470" height="300" rx="14" fill="#7A4E33" stroke="{K}" stroke-width="9"/>')
        o.append(f'<rect x="76" y="446" width="426" height="256" rx="8" fill="#23352B"/>')
        if letrero:
            o.append('<text x="289" y="506" font-family="Poppins" font-weight="800" font-size="40" text-anchor="middle" fill="#FFE08A">POLLOS A LA BRASA</text>')
            for k, t in enumerate(('1/4 de pollo', '1/2 pollo', 'Pollo entero')):
                y = 568 + k * 54
                o.append(f'<text x="110" y="{y}" font-family="Poppins" font-weight="600" font-size="32" fill="#F4F1E8">{t}</text>')
                o.append(f'<line x1="{112 + len(t) * 17}" y1="{y - 8}" x2="470" y2="{y - 8}" stroke="#F4F1E8" stroke-width="4" stroke-dasharray="4 12" opacity=".7"/>')

    # calendario de pared
    mes, dia, rot = cal
    if letrero:
        o.append(f'<rect x="445" y="900" width="190" height="200" rx="12" fill="#FFFFFF" stroke="{K}" stroke-width="7"/>')
        o.append(f'<rect x="445" y="900" width="190" height="56" rx="12" fill="#C8102E" stroke="{K}" stroke-width="7"/>')
        o.append(f'<text x="540" y="944" font-family="Poppins" font-weight="800" font-size="36" text-anchor="middle" fill="#FFFFFF" letter-spacing="3">{mes}</text>')
        o.append(f'<text x="540" y="{1050 if not rot else 1036}" font-family="Poppins" font-weight="800" font-size="{86 if not rot else 70}" text-anchor="middle" fill="#17161A">{dia}</text>')
        if rot:
            o.append(f'<text x="540" y="1080" font-family="Poppins" font-weight="800" font-size="26" text-anchor="middle" fill="#C8102E">{rot}</text>')
    # horno de pollos a la brasa (derecha)
    if horno:
        o.append(f'<rect x="610" y="470" width="450" height="90" rx="10" fill="#6B7280" stroke="{K}" stroke-width="8"/>')
        o.append(f'<rect x="630" y="556" width="410" height="330" rx="12" fill="#9AA3AF" stroke="{K}" stroke-width="8"/>')
        o.append(f'<rect x="660" y="586" width="350" height="270" rx="10" fill="url(#brasa)" stroke="{K}" stroke-width="7"/>')
        for r_, y in enumerate((646, 738)):
            o.append(f'<line x1="666" y1="{y}" x2="1004" y2="{y}" stroke="#3A2A22" stroke-width="6"/>')
            for x in range(712, 1000, 96):
                o.append(f'<ellipse cx="{x}" cy="{y}" rx="40" ry="30" fill="#B5652A" stroke="{K}" stroke-width="5"/>')
                o.append(f'<path d="M{x - 18} {y - 10} q18 -12 36 0" stroke="#E0A060" stroke-width="5" fill="none"/>')
        o.append(f'<path d="M680 840 q30 -40 60 0 q30 -50 60 0 q30 -40 60 0 q30 -50 60 0 q30 -40 60 0" fill="#FFB347" stroke="#E2571E" stroke-width="4"/>')
    o.append('<ellipse cx="540" cy="520" rx="700" ry="900" fill="url(#luzp)"/>')
    # piso de losetas
    o.append(f'<rect x="-10" y="1510" width="1100" height="430" fill="#B9573A" stroke="{K}" stroke-width="7"/>')
    for k in range(-10, 1100, 110):
        o.append(f'<line x1="{k}" y1="1510" x2="{k + 50}" y2="1940" stroke="#A04A31" stroke-width="5"/>')
    o.append('<line x1="-10" y1="1700" x2="1100" y2="1700" stroke="#A04A31" stroke-width="5"/>')
    o.append('</svg>')
    return ''.join(o)


def mostrador_polleria_svg():
    """Mostrador con caja registradora (primer plano del jefe)."""
    return (f'<svg viewBox="0 0 620 520" width="100%" height="100%">'
            f'<rect x="0" y="0" width="620" height="60" rx="8" fill="#8A5A3B" stroke="{K}" stroke-width="8"/>'
            f'<rect x="12" y="56" width="596" height="470" fill="#C0392B" stroke="{K}" stroke-width="8"/>'
            f'<rect x="60" y="120" width="500" height="16" rx="6" fill="#9E2C22"/>'
            f'<rect x="380" y="-96" width="170" height="100" rx="10" fill="#4B5563" stroke="{K}" stroke-width="6"/>'
            f'<rect x="398" y="-80" width="134" height="40" rx="6" fill="#A7F3D0" stroke="{K}" stroke-width="4"/></svg>')


def destornillador(x, y, s=1.0):
    """Destornillador sostenido en la mano (x, y), apuntando hacia arriba a la derecha."""
    return (f'<g transform="rotate(-35 {x} {y})"><rect x="{x - 14 * s}" y="{y - 60 * s}" width="{28 * s}" height="{70 * s}" rx="{10 * s}" fill="#E2B33C" stroke="{K}" stroke-width="{5 * s}"/>'
            f'<rect x="{x - 5 * s}" y="{y - 150 * s}" width="{10 * s}" height="{92 * s}" fill="#B9C0C8" stroke="{K}" stroke-width="{4 * s}"/></g>')


def maleta(x, y, s=1.0):
    """Maleta de viaje con ruedas, tomada del asa desde la mano (x, y)."""
    return (f'<g><rect x="{x - 10 * s}" y="{y - 6 * s}" width="{20 * s}" height="{70 * s}" fill="#2B2B2B" stroke="{K}" stroke-width="{4 * s}"/>'
            f'<rect x="{x - 80 * s}" y="{y + 60 * s}" width="{160 * s}" height="{220 * s}" rx="{22 * s}" fill="#2F7D6D" stroke="{K}" stroke-width="{6 * s}"/>'
            f'<rect x="{x - 80 * s}" y="{y + 150 * s}" width="{160 * s}" height="{14 * s}" fill="#1F5A4E"/>'
            f'<circle cx="{x - 50 * s}" cy="{y + 290 * s}" r="{14 * s}" fill="#2B2B2B" stroke="{K}" stroke-width="{4 * s}"/>'
            f'<circle cx="{x + 50 * s}" cy="{y + 290 * s}" r="{14 * s}" fill="#2B2B2B" stroke="{K}" stroke-width="{4 * s}"/></g>')


def llave(x, y, s=1.0):
    """Llave en la mano (x, y)."""
    return (f'<g transform="rotate(-20 {x} {y})"><circle cx="{x}" cy="{y - 30 * s}" r="{22 * s}" fill="#E2B33C" stroke="{K}" stroke-width="{5 * s}"/>'
            f'<circle cx="{x}" cy="{y - 30 * s}" r="{8 * s}" fill="#FFF7EC" stroke="{K}" stroke-width="{3 * s}"/>'
            f'<rect x="{x - 6 * s}" y="{y - 112 * s}" width="{12 * s}" height="{62 * s}" fill="#E2B33C" stroke="{K}" stroke-width="{4 * s}"/>'
            f'<rect x="{x + 4 * s}" y="{y - 104 * s}" width="{14 * s}" height="{9 * s}" fill="#E2B33C" stroke="{K}" stroke-width="{3 * s}"/>'
            f'<rect x="{x + 4 * s}" y="{y - 86 * s}" width="{10 * s}" height="{9 * s}" fill="#E2B33C" stroke="{K}" stroke-width="{3 * s}"/></g>')


def fondo_puerta(noche=False, letrero=True, papel=True):
    """Fachada de una casa de dos pisos en Chiclayo (tanque de agua y fierros en el techo), con la puerta
    de madera y la chapa nueva. De día (1 de enero, tarde) o de noche (flashback del 31 de diciembre)."""
    rng = random.Random(12)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">']
    if noche:
        o.append(_cielo_noche(rng))
        o.append(_fuegos_fijos(rng, (80, 140, 1000, 440), 5))
        fach, banda, vent = '#8A7A55', '#6E5F40', '#2C3A4E'
    else:
        o.append('<defs><linearGradient id="cielod" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6FB7E8"/><stop offset="1" stop-color="#CFEAF8"/></linearGradient></defs>')
        o.append('<rect width="1080" height="1920" fill="url(#cielod)"/>')
        o.append(f'<circle cx="930" cy="250" r="86" fill="#FFE08A" stroke="{K}" stroke-width="6"/>')
        for (cx, cy, rx) in ((190, 300, 130), (560, 210, 110)):
            o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{rx * 0.34:.0f}" fill="#FFFFFF" stroke="{K}" stroke-width="5"/>')
        fach, banda, vent = '#E9C46A', '#D29A5A', '#8ECAE6'
    # casas vecinas
    o.append(f'<rect x="-20" y="640" width="150" height="980" fill="{"#7A4A3C" if noche else "#E07A5F"}" stroke="{K}" stroke-width="7"/>')
    o.append(f'<rect x="980" y="700" width="140" height="920" fill="{"#3F5A6E" if noche else "#81B29A"}" stroke="{K}" stroke-width="7"/>')
    # fachada principal
    o.append(f'<rect x="120" y="560" width="870" height="1060" fill="{fach}" stroke="{K}" stroke-width="8"/>')
    o.append(f'<rect x="120" y="1060" width="870" height="30" fill="{banda}" stroke="{K}" stroke-width="6"/>')
    o.append(f'<rect x="110" y="540" width="890" height="34" fill="{banda}" stroke="{K}" stroke-width="6"/>')
    # techo: tanque de agua y fierros
    o.append(f'<rect x="700" y="420" width="150" height="120" rx="14" fill="#3A3A3A" stroke="{K}" stroke-width="6"/>')
    o.append(f'<rect x="716" y="404" width="118" height="26" rx="8" fill="#4A4A4A" stroke="{K}" stroke-width="5"/>')
    for x in (180, 230, 420, 470, 940):
        o.append(f'<line x1="{x}" y1="540" x2="{x + 6}" y2="470" stroke="#5A4636" stroke-width="7" stroke-linecap="round"/>')
    # ventanas del segundo piso
    for x in (190, 640):
        o.append(f'<rect x="{x}" y="660" width="280" height="300" fill="{vent}" stroke="{K}" stroke-width="7"/>')
        o.append(f'<line x1="{x + 140}" y1="660" x2="{x + 140}" y2="960" stroke="{K}" stroke-width="6"/>')
        o.append(f'<rect x="{x - 12}" y="952" width="304" height="22" fill="{banda}" stroke="{K}" stroke-width="5"/>')
    # ventana con reja del primer piso
    o.append(f'<rect x="170" y="1160" width="300" height="250" fill="{vent}" stroke="{K}" stroke-width="7"/>')
    for k in range(1, 6):
        o.append(f'<line x1="{170 + k * 50}" y1="1160" x2="{170 + k * 50}" y2="1410" stroke="#2B2B2B" stroke-width="6"/>')
    o.append(f'<line x1="170" y1="1285" x2="470" y2="1285" stroke="#2B2B2B" stroke-width="6"/>')
    # puerta de madera (x 580–800) con la chapa nueva
    o.append(f'<rect x="566" y="1106" width="248" height="520" fill="#5C3A1E" stroke="{K}" stroke-width="7"/>')
    o.append(f'<rect x="580" y="1120" width="220" height="500" fill="#9C6B3C" stroke="{K}" stroke-width="7"/>')
    for (y0, h) in ((1150, 190), (1370, 220)):
        o.append(f'<rect x="604" y="{y0}" width="172" height="{h}" rx="6" fill="none" stroke="#6E4524" stroke-width="7"/>')
    o.append(f'<rect x="752" y="1330" width="34" height="96" rx="8" fill="#E8EDF2" stroke="{K}" stroke-width="5"/>')
    o.append(f'<circle cx="769" cy="1356" r="9" fill="#2B2B2B"/><rect x="765" y="1360" width="8" height="18" fill="#2B2B2B"/>')
    o.append(f'<rect x="742" y="1392" width="46" height="16" rx="6" fill="#C9CED6" stroke="{K}" stroke-width="4"/>')
    if papel:
        o.append(f'<rect x="612" y="1184" width="146" height="112" fill="#FFFDF6" stroke="{K}" stroke-width="4"/>')
        o.append(f'<rect x="672" y="1176" width="28" height="16" fill="#E9D8A6" opacity=".9"/>')
        if letrero:
            o.append('<text x="685" y="1224" font-family="Poppins" font-weight="800" font-size="19" text-anchor="middle" fill="#B3192B">POR NO PAGAR</text>')
            o.append('<text x="685" y="1252" font-family="Poppins" font-weight="800" font-size="19" text-anchor="middle" fill="#B3192B">DICIEMBRE</text>')
        for k in range(2):
            o.append(f'<rect x="630" y="{1266 + k * 12}" width="110" height="5" fill="#9AA3AF"/>')
    # vereda y pista
    o.append(f'<rect x="-10" y="1620" width="1100" height="90" fill="#B8B2A4" stroke="{K}" stroke-width="7"/>')
    for x in range(-10, 1100, 180):
        o.append(f'<line x1="{x}" y1="1620" x2="{x}" y2="1710" stroke="#9C9687" stroke-width="5"/>')
    o.append(f'<rect x="-10" y="1710" width="1100" height="230" fill="{"#3A4150" if noche else "#5B616E"}" stroke="{K}" stroke-width="7"/>')
    if noche:
        o.append('<circle cx="60" cy="900" r="180" fill="url(#farol)"/>')
        o.append(f'<rect x="52" y="900" width="16" height="720" fill="#20232B" stroke="{K}" stroke-width="5"/><circle cx="60" cy="910" r="18" fill="#FFF1C2"/>')
    o.append('</svg>')
    return ''.join(o)


def lluvia_svg(seed, n=90, largo=46, op=0.55, ancho=3):
    rng = random.Random(seed)
    o = ['<svg viewBox="0 0 1080 960" width="1080" height="960">']
    for _ in range(n):
        x = rng.uniform(0, 1100); y = rng.uniform(0, 960)
        o.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x - 10:.0f}" y2="{y + largo:.0f}" stroke="#BFD6F2" stroke-width="{ancho}" stroke-linecap="round" opacity="{op}"/>')
    o.append('</svg>')
    return ''.join(o)


def render_png(svg, out, w=1080):
    tmp = out + '.svg'; open(tmp, 'w').write(svg)
    subprocess.run(['rsvg-convert', '-w', str(w), tmp, '-o', out], check=True); os.remove(tmp)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    render_png(fondo_puerta(False, True, True), f'{out}/bg_puerta.png')
    render_png(fondo_puerta(False, False, True), f'{out}/bg_puerta_sin.png')
    render_png(fondo_puerta(False, False, False), f'{out}/bg_puerta_limpia.png')
    render_png(fondo_puerta(True, False, False), f'{out}/bg_puerta_noche.png')
    render_png(fondo_comisaria_ext(True), f'{out}/bg_comi_ext.png')
    render_png(fondo_comisaria_int(True), f'{out}/bg_comi_int.png')
    render_png(fondo_comisaria_int(False), f'{out}/bg_comi_int_sin.png')
    render_png(fondo_juzgado(False, True), f'{out}/bg_juzgado.png')
    render_png(fondo_juzgado(False, False), f'{out}/bg_juzgado_sin.png')
    render_png(fondo_estudio(), f'{out}/bg_estudio.png')
    sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas')
    import personajes as P
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', 900, 4)
    import shutil
    shutil.copy('/home/claude/aspillaga-videos/estudio/herramientas/logo_2x.png', f'{out}/logo_2x.png')
    print(sorted(os.listdir(out)))

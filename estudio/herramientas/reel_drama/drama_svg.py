"""Personajes, utilería y fondos del molde «drama animado 2D» (réplica de forma de los dramas animados virales).
Estilo: 2D plano, trazo negro uniforme, sin sombreado, cuerpos geométricos, cabezas redondas, ojos blancos
con pupilas negras grandes, boca que se abre con la voz y parpadeo. Todo propio (nada copiado de la referencia).
Los personajes se insertan como SVG en línea (para animar boca, ojos y brazos); los fondos se renderizan a PNG.
"""
import os, sys, random, subprocess

K = '#17161A'      # trazo negro
SW = 7             # grosor del trazo (unidades del personaje, alto 1000)

PERSONAS = {
    'lucia': dict(piel='#F2C4A2', pelo='#3A2318', ropa='#A8202E', ropa2='#7E1622', zap='#1C1B20', tipo='ella', pelo_estilo='largo'),
    'rodrigo': dict(piel='#B07650', pelo='#1D1512', ropa='#5F6E43', ropa2='#E9E1CF', pant='#4A3628', zap='#2A211C', tipo='el', pelo_estilo='ondas'),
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
    if expr == 'decidida':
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
    if p['pelo_estilo'] == 'largo':
        o.append(f'<path d="M-108 170 Q-112 74 -20 62 Q76 52 108 132 Q112 160 106 178 Q60 112 10 104 Q-40 98 -70 128 Q-92 150 -108 170 Z" fill="{pelo}" stroke="{K}" stroke-width="{SW}" stroke-linejoin="round"/>')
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
    if expr in ('feliz', 'picaro', 'decidida') and p['tipo'] == 'ella':
        o.append(f'<ellipse cx="-66" cy="250" rx="16" ry="9" fill="#E8907A" opacity=".55"/><ellipse cx="66" cy="250" rx="16" ry="9" fill="#E8907A" opacity=".55"/>')
    # boca cerrada y abierta
    o.append(f'<g id="{pid}_bc">{_boca_cerrada(expr, by)}</g>')
    if expr == 'triste':
        # boca abierta de llanto: arco hacia arriba (no parece risa)
        o.append(f'<g id="{pid}_bo" display="none">'
                 f'<path d="M-30 {by + 22} Q0 {by - 14} 30 {by + 22} Q0 {by + 30} -30 {by + 22} Z" fill="#6E1A26" stroke="{K}" stroke-width="7" stroke-linejoin="round"/></g>')
    else:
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
    return ''.join(o)


# ---------------------------------------------------------------- utilería (en coordenadas de la mano)
def papel_trato(x, y, s=1.0, firmado=True):
    f = (f'<path d="M{x - 40 * s} {y + 52 * s} q{10 * s} {-14 * s} {20 * s} 0 t{20 * s} 0" stroke="#1F3A8A" stroke-width="{3 * s}" fill="none"/>'
         f'<path d="M{x + 6 * s} {y + 52 * s} q{8 * s} {-12 * s} {16 * s} 0 t{16 * s} 0" stroke="#1F3A8A" stroke-width="{3 * s}" fill="none"/>') if firmado else ''
    return (f'<g><rect x="{x - 50 * s}" y="{y - 70 * s}" width="{100 * s}" height="{136 * s}" rx="{6 * s}" fill="#FFFDF6" stroke="{K}" stroke-width="{5 * s}" transform="rotate(-4 {x} {y})"/>'
            f'<text x="{x}" y="{y - 40 * s}" font-family="Poppins" font-weight="700" font-size="{22 * s}" text-anchor="middle" fill="{K}" transform="rotate(-4 {x} {y})">TRATO</text>'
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


def carpeta(x, y):
    return (f'<rect x="{x - 70}" y="{y - 96}" width="140" height="176" rx="10" fill="#E3B866" stroke="{K}" stroke-width="7"/>'
            f'<rect x="{x - 70}" y="{y - 96}" width="60" height="24" rx="6" fill="#D29F48" stroke="{K}" stroke-width="5"/>'
            f'<rect x="{x - 60}" y="{y - 40}" width="120" height="40" rx="6" fill="#FFFDF6" stroke="{K}" stroke-width="4"/>'
            f'<text x="{x}" y="{y - 13}" font-family="Poppins" font-weight="700" font-size="19" text-anchor="middle" fill="{K}">PRUEBAS</text>')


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


def fondo_juzgado():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">',
         '<defs><linearGradient id="cd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8CC8F2"/><stop offset="1" stop-color="#D7EEFB"/></linearGradient></defs>',
         '<rect width="1080" height="1920" fill="url(#cd)"/>']
    for (cx, cy, rx) in ((200, 240, 120), (820, 330, 150)):
        o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{rx * 0.42:.0f}" fill="#FFFFFF" stroke="{K}" stroke-width="6"/>')
    # edificio con columnas
    o.append(f'<path d="M80 600 L540 400 L1000 600 Z" fill="#E9DFC8" stroke="{K}" stroke-width="8" stroke-linejoin="round"/>')
    o.append(f'<rect x="100" y="600" width="880" height="56" fill="#DCCFB2" stroke="{K}" stroke-width="7"/>')
    o.append('<text x="540" y="642" font-family="Poppins" font-weight="700" font-size="40" letter-spacing="10" text-anchor="middle" fill="#3B3226">JUZGADO</text>')
    o.append(f'<rect x="120" y="656" width="840" height="760" fill="#E9DFC8" stroke="{K}" stroke-width="8"/>')
    for k in range(6):
        x = 170 + k * 140
        o.append(f'<rect x="{x}" y="680" width="70" height="720" fill="#F6F0E2" stroke="{K}" stroke-width="6"/>')
        o.append(f'<rect x="{x - 10}" y="666" width="90" height="26" fill="#DCCFB2" stroke="{K}" stroke-width="5"/>')
    o.append(f'<rect x="460" y="1060" width="160" height="356" rx="8" fill="#6B4A2E" stroke="{K}" stroke-width="7"/>')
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
    render_png(fondo_lluvia(), f'{out}/bg_lluvia.png')
    render_png(fondo_cocina(), f'{out}/bg_cocina.png')
    render_png(fondo_juzgado(), f'{out}/bg_juzgado.png')
    render_png(fondo_estudio(), f'{out}/bg_estudio.png')
    sys.path.insert(0, '/home/claude/aspillaga-videos/estudio/herramientas')
    import personajes as P
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', 900, 4)
    import shutil
    shutil.copy('/home/claude/aspillaga-videos/estudio/herramientas/logo_2x.png', f'{out}/logo_2x.png')
    print(sorted(os.listdir(out)))

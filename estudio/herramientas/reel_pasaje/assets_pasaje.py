"""Reel 2 del jueves 31-dic-2026 (consumidor, molde «diálogo partido» con pestañas hoy / 15 días hábiles / después):
«Cambiar la fecha de tu pasaje de bus: no pagues esa penalidad todavía». Historia ilustrativa de Carmen.
Personajes en el estilo plano del Estudio (contorno crema #FFF7EC): Carmen (mamá; con o sin celular), su hijo (con fiebre o feliz),
el boletero (chaleco verde azulado) y las caricaturas oficiales. Fondos: terminal de buses (completo y en media pantalla),
mostrador de la boletería (capa delante del boletero), sala de Año Nuevo y despacho del Estudio en media pantalla.
Uso: python3 assets_pasaje.py img
"""
import os, sys, shutil
H_ = '/home/claude/aspillaga-videos/estudio/herramientas'
sys.path.insert(0, H_); sys.path.insert(0, f'{H_}/reel_visitas'); sys.path.insert(0, f'{H_}/reel_ebriedad')
import personajes as P
import assets_visitas as AV

S = P.S
W = 1080


def carmen(mood='feliz', cel=False):
    """mamá: saco verde azulado (personajes.mama); con cel=True sostiene el celular a la altura del pecho"""
    piel = '#E2AE86'; saco = '#1F8A7A'
    s = P.mama(mood)
    if cel:
        viejo = f'<rect x="198" y="180" width="28" height="140" rx="13" fill="{saco}" {S}/>\n<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>'
        assert viejo in s
        brazo = (f'<path d="M210 196 L214 256 L176 262" stroke="#FFF7EC" stroke-width="34" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<path d="M210 196 L214 256 L176 262" stroke="{saco}" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<rect x="150" y="212" width="34" height="56" rx="7" fill="#1E293B" stroke="#FFF7EC" stroke-width="3"/>'
                 f'<rect x="155" y="219" width="24" height="40" rx="3" fill="#6BE3FF"/>'
                 f'<circle cx="174" cy="262" r="15" fill="{piel}" {S}/>')
        s = s.replace(viejo, '').replace('</svg>', brazo + '</svg>')
    return s


def nino(mood='feliz', fiebre=False):
    s = P.nino(mood)
    if fiebre:   # paño húmedo en la frente y mejillas encendidas
        pano = ('<rect x="112" y="150" width="78" height="26" rx="10" fill="#F4FBFF" stroke="#9CC9E6" stroke-width="3"/>'
                '<path d="M124 163h54" stroke="#BFE3F7" stroke-width="3" stroke-linecap="round"/>'
                '<circle cx="122" cy="220" r="10" fill="#E5484D" opacity=".45"/><circle cx="180" cy="220" r="10" fill="#E5484D" opacity=".45"/>')
        s = s.replace('</svg>', pano + '</svg>')
    return s


def boletero():
    return P.funcionario().replace('#3F4650', '#C2410C')


def bus(x0, y0, w=420, h=200):
    """bus interprovincial genérico (sin marca)"""
    ws = ''.join(f'<rect x="{x0 + 22 + k * (w - 60) / 6:.0f}" y="{y0 + 26}" width="{(w - 60) / 6 - 10:.0f}" height="{h * 0.3:.0f}" rx="6" fill="#26406E"/>' for k in range(6))
    return (f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="26" fill="#FFFFFF" stroke="#1F3358" stroke-width="5"/>'
            f'<rect x="{x0}" y="{y0 + h * 0.62:.0f}" width="{w}" height="{h * 0.14:.0f}" fill="#17707A"/>'
            f'<rect x="{x0}" y="{y0 + h * 0.79:.0f}" width="{w}" height="{h * 0.06:.0f}" fill="#F2B632"/>'
            f'{ws}<rect x="{x0 + w - 34}" y="{y0 + 22}" width="22" height="{h * 0.6:.0f}" rx="6" fill="#9CC9E6"/>'
            f'<circle cx="{x0 + 80}" cy="{y0 + h}" r="30" fill="#1E293B" stroke="#FFF7EC" stroke-width="4"/><circle cx="{x0 + 80}" cy="{y0 + h}" r="11" fill="#9AA6B8"/>'
            f'<circle cx="{x0 + w - 80}" cy="{y0 + h}" r="30" fill="#1E293B" stroke="#FFF7EC" stroke-width="4"/><circle cx="{x0 + w - 80}" cy="{y0 + h}" r="11" fill="#9AA6B8"/>')


def terminal(h=1060, piso=800, media=False):
    losas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="2" fill="#B9AE9C" opacity=".7"/>' for y in range(piso + 40, h, 54))
    losas += ''.join(f'<rect x="{x}" y="{piso}" width="2" height="{h - piso}" fill="#B9AE9C" opacity=".45"/>' for x in range(90, W, 180))
    if media:
        vx, vy, vw, vh = 560, 30, 490, 360
        tablero = ''
        letrero = ''
    else:
        vx, vy, vw, vh = 580, 80, 460, 480
        tablero = ''   # sin tablero de salidas: quedaba tapado por el gancho y por la cabeza de Carmen (31-dic)
        letrero = ('<rect x="610" y="596" width="400" height="66" rx="14" fill="#17707A" stroke="#FFF7EC" stroke-width="4"/>'
                   '<text x="810" y="642" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="36" fill="#FFFFFF" letter-spacing="3">BOLETERÍA</text>')
    suelo_v = vy + vh - 70
    ventana = (f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="16" fill="#FFFFFF" stroke="#C9B99E" stroke-width="6"/>'
               f'<rect x="{vx + 12}" y="{vy + 12}" width="{vw - 24}" height="{vh - 24}" fill="url(#cielo)"/>'
               f'<rect x="{vx + 12}" y="{suelo_v}" width="{vw - 24}" height="{vy + vh - 12 - suelo_v}" fill="#7C8794"/>'
               f'<rect x="{vx + 12}" y="{suelo_v + 26}" width="{vw - 24}" height="6" fill="#F2F5FA" opacity=".8"/>'
               + bus(vx + 30, suelo_v - 150 + 18, vw - 70, 150) +
               f'<rect x="{vx + vw / 2 - 4:.0f}" y="{vy + 12}" width="8" height="{vh - 24}" fill="#FFFFFF" opacity=".9"/>')
    return f'''<svg width="{W}" height="{h}" viewBox="0 0 {W} {h}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3E8D6"/><stop offset="1" stop-color="#E2D0B4"/></linearGradient>
<linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D9CDB8"/><stop offset="1" stop-color="#C4B59B"/></linearGradient>
<linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9ED3F2"/><stop offset="1" stop-color="#E4F4FC"/></linearGradient></defs>
<rect width="{W}" height="{h}" fill="url(#m)"/>
{''.join(f'<rect x="{x}" y="0" width="2" height="{piso}" fill="#E3D2B6" opacity=".8"/>' for x in range(60, W, 120))}
<rect x="0" y="0" width="{W}" height="{24 if media else 40}" fill="#4A3B2E"/>
{tablero}{ventana}{letrero}
<rect x="0" y="{piso}" width="{W}" height="{h - piso}" fill="url(#p)"/>
<rect x="0" y="{piso - 10}" width="{W}" height="16" fill="#8C7B62"/>
{losas}
</svg>'''


def mostrador():
    """mostrador de la boletería (600 × 330), capa delante del boletero"""
    return '''<svg width="600" height="330" viewBox="0 0 600 330" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="600" height="40" rx="10" fill="#9A6A42" stroke="#FFF7EC" stroke-width="4"/>
<rect x="14" y="36" width="586" height="294" fill="#17707A" stroke="#FFF7EC" stroke-width="4"/>
<rect x="14" y="84" width="586" height="16" fill="#F2B632"/>
<rect x="14" y="250" width="586" height="10" fill="#0F5E54"/>
</svg>'''


def svg_png(svg, out, ancho=1080):
    AV.svg_png(svg, out, ancho)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    Hc = 900; c = max(3, Hc // 220)
    for m in ('feliz', 'preocupada', 'triste'):
        P.render(carmen(m), f'{out}/carmen_{m}.png', Hc, c)
    for m in ('preocupada', 'feliz'):
        P.render(carmen(m, cel=True), f'{out}/carmen_cel_{m}.png', Hc, c)
    P.render(nino('triste', fiebre=True), f'{out}/nino_fiebre.png', 600, 3)
    P.render(nino('feliz'), f'{out}/nino_feliz.png', 600, 3)
    P.render(boletero(), f'{out}/boletero.png', Hc, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', Hc, c)
    svg_png(terminal(), f'{out}/bg_terminal.png')
    svg_png(terminal(530, 430, media=True), f'{out}/bg_terminal_media.png')
    svg_png(mostrador(), f'{out}/mostrador.png', 600)
    svg_png(AV.sala(), f'{out}/bg_sala.png')
    svg_png(AV.estudio_media(), f'{out}/bg_estudio_media.png')
    shutil.copy(f'{H_}/logo_2x.png', f'{out}/logo_2x.png')
    print(sorted(os.listdir(out)))

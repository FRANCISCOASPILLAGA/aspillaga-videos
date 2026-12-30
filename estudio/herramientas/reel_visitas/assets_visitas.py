"""Reel 2 del miércoles 30-dic-2026 (familia, molde «diálogo partido»): «Mi ex no me deja ver a mis hijos en Año Nuevo».
Personajes en el estilo plano del Estudio (contorno crema #FFF7EC): Andrés (papá separado, suéter verde olivo, con o sin celular),
Francisco (caricatura oficial). Fondos: sala de noche «FELIZ 2027» completa y en media pantalla; despacho del Estudio en media pantalla.
Uso: python3 assets_visitas.py img
"""
import os, sys, shutil, subprocess
H_ = '/home/claude/aspillaga-videos/estudio/herramientas'
sys.path.insert(0, H_); sys.path.insert(0, f'{H_}/reel_ebriedad')
import personajes as P
import fondos as F
import assets_ebriedad as E

S = P.S
W = 1080


def cara(cx, cy, mood, pelo, s=1.0, boca='#8B3A2E'):
    if mood != 'enojado':
        return P.cara(cx, cy, mood, pelo, s, boca)
    ex = 22 * s; ey = 6 * s; o = []
    for sx in (-1, 1):
        x = cx + sx * ex
        o.append(f'<ellipse cx="{x}" cy="{cy + ey}" rx="{6.5*s}" ry="{8.5*s}" fill="#1E1A17"/>')
        o.append(f'<circle cx="{x + 2*s}" cy="{cy + ey - 3*s}" r="{2.3*s}" fill="#fff"/>')
        xin, xout = (x + 11 * s, x - 11 * s) if sx < 0 else (x - 11 * s, x + 11 * s)
        yb = cy - 12 * s
        o.append(f'<path d="M{xout} {yb - 4*s} L{xin} {yb + 5*s}" stroke="{pelo}" stroke-width="{5*s}" fill="none" stroke-linecap="round"/>')
        o.append(f'<circle cx="{cx + sx*34*s}" cy="{cy + 26*s}" r="{9*s}" fill="#E07A6A" opacity=".45"/>')
    my = cy + 34 * s
    o.append(f'<path d="M{cx-14*s} {my+8*s} Q{cx} {my-1*s} {cx+14*s} {my+8*s}" stroke="{boca}" stroke-width="{4.5*s}" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M{cx-2*s} {cy+12*s} Q{cx+5*s} {cy+20*s} {cx-4*s} {cy+23*s}" stroke="#B9784F" stroke-width="{2.5*s}" fill="none" stroke-linecap="round"/>')
    return ''.join(o)


def andres(mood='neutro', cel=False):
    """papá separado: suéter verde olivo, jean, cabello negro; con cel=True sostiene el celular a la altura del pecho"""
    piel = '#D29A70'; pelo = '#1A1512'; sw = '#5E7F2E'; sw2 = '#6E9137'
    base = E.martin('neutro')
    base = base.replace('#B83B3B', sw).replace('#CC4A4A', sw2).replace('#3A4A63', '#33475F')
    # la cara se rehace con el ánimo pedido (también «enojado»)
    i0 = base.index('<ellipse cx="128.0"') if '<ellipse cx="128.0"' in base else None
    cara_vieja = P.cara(150, 108, 'neutro', pelo)
    assert cara_vieja in base
    s = base.replace(cara_vieja, cara(150, 108, mood, pelo))
    if cel:
        viejo = f'<rect x="198" y="180" width="28" height="140" rx="13" fill="{sw}" {S}/>\n<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>'
        assert viejo in s
        brazo = (f'<path d="M210 196 L214 256 L176 262" stroke="#FFF7EC" stroke-width="34" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<path d="M210 196 L214 256 L176 262" stroke="{sw}" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<rect x="150" y="212" width="34" height="56" rx="7" fill="#1E293B" stroke="#FFF7EC" stroke-width="3"/>'
                 f'<rect x="155" y="219" width="24" height="40" rx="3" fill="#6BE3FF"/>'
                 f'<circle cx="174" cy="262" r="15" fill="{piel}" {S}/>')
        s = s.replace(viejo, '').replace('</svg>', brazo + '</svg>')
    return s


def banderines(y0, n_letras='FELIZ 2027', x0=160, paso=80):
    cols = ['#F2C14E', '#E5484D', '#2A9D8F']
    o = f'<path d="M{x0 - 40} {y0} Q540 {y0 + 26} {x0 + paso * len(n_letras) + 40} {y0}" stroke="#7A5535" stroke-width="3" fill="none"/>'
    for k, ch in enumerate(n_letras):
        x = x0 + paso * k
        o += f'<path d="M{x} {y0 + 4} L{x + 64} {y0 + 4} L{x + 32} {y0 + 62} Z" fill="{cols[k % 3]}"/>'
        if ch != ' ':
            o += f'<text x="{x + 32}" y="{y0 + 36}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="30" fill="#0F1D3A">{ch}</text>'
    return o


def fuego(cx, cy, col, r=24):
    return ''.join(f'<line x1="{cx}" y1="{cy}" x2="{cx + r * c:.1f}" y2="{cy + r * s:.1f}" stroke="{col}" stroke-width="4" stroke-linecap="round"/>'
                   for c, s in [(1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7)]) + f'<circle cx="{cx}" cy="{cy}" r="8" fill="#FFFFFF"/>'


def sala(h=1060, piso=820):
    """sala de Andrés de noche: banderines «FELIZ 2027», ventana con fuegos artificiales, cuadro en la pared y piso de madera"""
    tablas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="3" fill="#7A4E2E" opacity=".5"/>' for y in range(piso + 24, h, 40))
    vy = int(piso * 0.40); vh = int(piso * 0.26)
    return f'''<svg width="{W}" height="{h}" viewBox="0 0 {W} {h}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="pa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F4D9AE"/><stop offset="1" stop-color="#E6C08C"/></linearGradient>
<linearGradient id="ci" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B1B3A"/><stop offset="1" stop-color="#26407A"/></linearGradient>
<linearGradient id="pi" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A8713F"/><stop offset="1" stop-color="#8E5B30"/></linearGradient></defs>
<rect width="{W}" height="{h}" fill="url(#pa)"/>
{''.join(f'<rect x="{x}" y="0" width="2" height="{piso}" fill="#E3C79C" opacity=".6"/>' for x in range(60, W, 120))}
{banderines(int(h * 0.04))}
<rect x="780" y="{vy}" width="236" height="{vh}" rx="12" fill="#FFFFFF"/>
<rect x="792" y="{vy + 12}" width="212" height="{vh - 24}" fill="url(#ci)"/>
{fuego(850, vy + 52, '#FFD24A')}{fuego(950, vy + 70, '#FF6B9A')}{fuego(900, vy + vh - 54, '#6BE3FF', 18)}
<rect x="894" y="{vy + 12}" width="8" height="{vh - 24}" fill="#FFFFFF"/>
<rect x="770" y="{vy + vh - 4}" width="256" height="12" rx="6" fill="#FFFFFF"/>
<rect x="0" y="{piso}" width="{W}" height="{h - piso}" fill="url(#pi)"/>
<rect x="0" y="{piso - 8}" width="{W}" height="14" fill="#E8D5BC"/>
{tablas}
</svg>'''


def estudio_media(h=530, piso=440):
    """despacho del Estudio en media pantalla: pared azul marino, libreros a los lados, piso de madera"""
    libros = ''
    for x0 in (24, 836):
        libros += f'<rect x="{x0}" y="40" width="220" height="{piso - 40}" rx="8" fill="#6B4A2E"/><rect x="{x0 + 12}" y="52" width="196" height="{piso - 64}" fill="#4E3421"/>'
        for k, y in enumerate(range(52, piso - 40, 86)):
            libros += f'<rect x="{x0 + 12}" y="{y + 72}" width="196" height="12" fill="#7A5535"/>'
            xx = x0 + 18
            for j in range(9):
                w_ = 16 + (j * 7 + k * 5) % 10; hh = 50 + (j * 11 + k * 3) % 18
                col = ['#C8453B', '#1F8A7A', '#F2B632', '#2F6DB5', '#8E52B5', '#E07B39'][(j + k) % 6]
                if xx + w_ > x0 + 204:
                    break
                libros += f'<rect x="{xx}" y="{y + 72 - hh}" width="{w_}" height="{hh}" rx="2" fill="{col}"/>'
                xx += w_ + 3
    tablas = ''.join(f'<rect x="0" y="{y}" width="{W}" height="3" fill="#7A4E2E" opacity=".5"/>' for y in range(piso + 22, h, 30))
    return f'''<svg width="{W}" height="{h}" viewBox="0 0 {W} {h}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="pa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1C3260"/><stop offset="1" stop-color="#14264A"/></linearGradient>
<radialGradient id="foco" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#5B8CD6" stop-opacity=".55"/><stop offset="1" stop-color="#5B8CD6" stop-opacity="0"/></radialGradient>
<linearGradient id="pi" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8A5A36"/><stop offset="1" stop-color="#6E4628"/></linearGradient></defs>
<rect width="{W}" height="{h}" fill="url(#pa)"/>
{''.join(f'<rect x="{x}" y="0" width="2" height="{piso}" fill="#24407A" opacity=".7"/>' for x in range(60, W, 120))}
<ellipse cx="760" cy="250" rx="260" ry="230" fill="url(#foco)"/>
{libros}
<rect x="0" y="{piso}" width="{W}" height="{h - piso}" fill="url(#pi)"/>
<rect x="0" y="{piso - 6}" width="{W}" height="10" fill="#C9A040"/>
{tablas}
</svg>'''


def svg_png(svg, out, ancho=1080):
    tmp = out + '.svg'; open(tmp, 'w').write(svg)
    subprocess.run(['rsvg-convert', '-w', str(ancho), tmp, '-o', out], check=True); os.remove(tmp)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    Hc = 900; c = max(3, Hc // 220)
    for m in ('feliz', 'neutro', 'preocupada', 'enojado'):
        P.render(andres(m), f'{out}/andres_{m}.png', Hc, c)
    for m in ('preocupada', 'enojado', 'feliz'):
        P.render(andres(m, cel=True), f'{out}/andres_cel_{m}.png', Hc, c)
    P.render(P.nino('feliz'), f'{out}/nino_feliz.png', 500, 3)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', Hc, c)
    svg_png(sala(), f'{out}/bg_sala.png')
    svg_png(sala(530, 430), f'{out}/bg_sala_media.png')
    svg_png(estudio_media(), f'{out}/bg_estudio_media.png')
    F.render(E.estudio_reel(), f'{out}/bg_estudio.png')
    shutil.copy(f'{H_}/logo_2x.png', f'{out}/logo_2x.png')
    print(sorted(os.listdir(out)))

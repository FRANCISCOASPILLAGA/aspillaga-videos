"""Reel 3 del jueves 31-dic-2026 («error que cuesta caro», administrativo/tránsito, formato hoy · 5 días hábiles · después):
«Esta papeleta de Año Nuevo puede costarte S/ 77,52 o S/ 456». Historia ilustrativa de Óscar.
Personajes en el estilo plano del Estudio (contorno crema #FFF7EC): Óscar (polo verde, bigote; con gestos distintos:
papeleta, celular, señala arriba, sobre de la resolución), su mamá (personajes.abuela), policía con la papeleta y las
caricaturas oficiales. Fondos: calle de noche con fuegos y zona rígida señalizada (vereda amarilla y letrero), despacho del Estudio.
Uso: python3 assets_papeleta.py img
"""
import os, sys, shutil, subprocess
H_ = '/home/claude/aspillaga-videos/estudio/herramientas'
sys.path.insert(0, H_); sys.path.insert(0, f'{H_}/reel_ebriedad')
import personajes as P
import fondos as F
import assets_ebriedad as AE

S = P.S
PIEL = '#C68B5E'; PELO = '#2A1D14'; POLO = '#2E8B57'; POLO2 = '#256F46'; PANT = '#5A4634'


def oscar(mood='neutro', gesto=''):
    """Óscar: polo verde con cuello, bigote; gesto: '', 'papeleta', 'cel', 'senala', 'sobre'"""
    base = f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<rect x="118" y="290" width="32" height="150" rx="14" fill="{PANT}" {S}/>
<rect x="152" y="290" width="32" height="150" rx="14" fill="{PANT}" {S}/>
<ellipse cx="128" cy="446" rx="30" ry="12" fill="#2B211A" {S}/>
<ellipse cx="172" cy="446" rx="30" ry="12" fill="#2B211A" {S}/>
__IZQ__
__DER__
<path d="M88 186 Q150 162 212 186 L220 306 H80 Z" fill="{POLO}" {S}/>
<path d="M124 176 L150 204 L176 176 L166 172 L150 190 L134 172 Z" fill="{POLO2}"/>
<rect x="146" y="196" width="8" height="30" rx="3" fill="{POLO2}"/>
<rect x="84" y="292" width="132" height="14" rx="4" fill="{POLO2}"/>
<rect x="138" y="140" width="24" height="40" fill="{PIEL}" {S}/>
<ellipse cx="88" cy="112" rx="11" ry="15" fill="{PIEL}" {S}/>
<ellipse cx="212" cy="112" rx="11" ry="15" fill="{PIEL}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{PIEL}" {S}/>
<path d="M88 98 Q86 34 150 34 Q214 34 212 98 Q206 64 178 58 Q150 70 122 60 Q96 66 88 98 Z" fill="{PELO}" {S}/>
{P.cara(150, 108, mood, PELO)}
<path d="M128 136 Q139 128 150 134 Q161 128 172 136 Q161 142 150 138 Q139 142 128 136 Z" fill="{PELO}"/>
__OBJ__
</svg>'''
    izq = f'<rect x="74" y="180" width="28" height="140" rx="13" fill="{POLO}" {S}/>\n<circle cx="88" cy="330" r="16" fill="{PIEL}" {S}/>'
    der = f'<rect x="198" y="180" width="28" height="140" rx="13" fill="{POLO}" {S}/>\n<circle cx="212" cy="330" r="16" fill="{PIEL}" {S}/>'
    obj = ''

    def brazo(d, mano):
        return (f'<path d="{d}" stroke="#FFF7EC" stroke-width="34" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{d}" stroke="{POLO}" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<circle cx="{mano[0]}" cy="{mano[1]}" r="16" fill="{PIEL}" {S}/>')

    if gesto == 'papeleta':     # sostiene la papeleta delante del pecho (mano derecha)
        der = brazo('M210 196 L222 262 L190 268', (184, 268))
        obj = ('<rect x="150" y="214" width="70" height="92" rx="6" fill="#FFFFFF" stroke="#FFF7EC" stroke-width="3"/>'
               '<rect x="150" y="214" width="70" height="20" rx="6" fill="#D91023"/>'
               '<g fill="#9AA6B8"><rect x="160" y="244" width="50" height="6" rx="3"/><rect x="160" y="258" width="42" height="6" rx="3"/>'
               '<rect x="160" y="272" width="50" height="6" rx="3"/><rect x="160" y="286" width="30" height="6" rx="3"/></g>'
               f'<circle cx="184" cy="268" r="16" fill="{PIEL}" {S}/>')
    elif gesto == 'cel':        # mano izquierda con la papeleta abajo; mano derecha arriba con el celular: le toma una foto
        izq = brazo('M90 196 L70 262 L106 286', (112, 288))
        der = brazo('M210 196 L236 236 L212 214', (206, 208))
        obj = ('<rect x="96" y="268" width="62" height="80" rx="6" fill="#FFFFFF" stroke="#FFF7EC" stroke-width="3"/>'
               '<rect x="96" y="268" width="62" height="18" rx="6" fill="#D91023"/>'
               '<g fill="#9AA6B8"><rect x="104" y="296" width="44" height="5" rx="2"/><rect x="104" y="308" width="36" height="5" rx="2"/><rect x="104" y="320" width="44" height="5" rx="2"/></g>'
               f'<circle cx="112" cy="288" r="16" fill="{PIEL}" {S}/>'
               '<rect x="176" y="176" width="46" height="74" rx="9" fill="#1E293B" stroke="#FFF7EC" stroke-width="3"/>'
               '<rect x="182" y="184" width="34" height="56" rx="4" fill="#6BE3FF"/>'
               '<circle cx="199" cy="212" r="9" fill="#FFFFFF" opacity=".8"/>'
               f'<circle cx="206" cy="222" r="16" fill="{PIEL}" {S}/>')
    elif gesto == 'senala':     # brazo derecho arriba, señalando (gesto de «¡a tiempo!»)
        der = brazo('M210 196 L232 130 L240 70', (242, 62))
        obj = f'<rect x="236" y="22" width="12" height="36" rx="6" fill="{PIEL}" {S}/>'
    elif gesto == 'sobre':      # sostiene el sobre de la resolución con las dos manos
        izq = brazo('M90 196 L80 262 L118 272', (124, 272))
        der = brazo('M210 196 L220 262 L182 272', (176, 272))
        obj = ('<rect x="96" y="226" width="108" height="76" rx="8" fill="#F4E9D2" stroke="#FFF7EC" stroke-width="3"/>'
               '<path d="M96 230 L150 268 L204 230" fill="none" stroke="#C9B48A" stroke-width="4"/>'
               '<rect x="112" y="282" width="76" height="14" rx="4" fill="#D91023"/>'
               f'<circle cx="124" cy="272" r="16" fill="{PIEL}" {S}/><circle cx="176" cy="272" r="16" fill="{PIEL}" {S}/>')
    return base.replace('__IZQ__', izq).replace('__DER__', der).replace('__OBJ__', obj)


def policia_papeleta():
    """policía de tránsito (sin logos) que entrega la papeleta con la mano izquierda (hacia la izquierda del cuadro)"""
    s = AE.policia()
    piel = '#B98258'; unif = '#5B6B3A'
    viejo = f'<rect x="74" y="180" width="28" height="140" rx="13" fill="{unif}" {S}/>\n<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>'
    assert viejo in s
    d = 'M92 196 L52 246 L12 250'
    brazo = (f'<path d="{d}" stroke="#FFF7EC" stroke-width="34" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="{d}" stroke="{unif}" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             '<rect x="-16" y="200" width="60" height="80" rx="6" fill="#FFFFFF" stroke="#FFF7EC" stroke-width="3"/>'
             '<rect x="-16" y="200" width="60" height="18" rx="6" fill="#D91023"/>'
             '<g fill="#9AA6B8"><rect x="-8" y="228" width="44" height="5" rx="2"/><rect x="-8" y="240" width="36" height="5" rx="2"/><rect x="-8" y="252" width="44" height="5" rx="2"/></g>'
             f'<circle cx="8" cy="250" r="16" fill="{piel}" {S}/>')
    return s.replace(viejo, '').replace('</svg>', brazo + '</svg>')


def calle_zona():
    """calle de noche con fuegos y una zona rígida señalizada: vereda pintada de amarillo y letrero «PROHIBIDO ESTACIONAR»"""
    s = AE.calle_noche(fuegos=True)
    viejo = '<rect x="0" y="756" width="1080" height="10" fill="#C7CDD6"/>'
    assert viejo in s
    amarillo = ('<rect x="0" y="752" width="1080" height="16" fill="#F2C94C"/>'
                + ''.join(f'<rect x="{x}" y="752" width="6" height="16" fill="#C9A227"/>' for x in range(60, 1080, 120)))
    letrero = ('<rect x="774" y="540" width="12" height="216" fill="#4A5568"/>'
               '<rect x="680" y="430" width="200" height="124" rx="14" fill="#FFFFFF" stroke="#D91023" stroke-width="9"/>'
               '<text x="780" y="484" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="30" fill="#D91023">PROHIBIDO</text>'
               '<text x="780" y="526" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="27" fill="#0F1D3A">ESTACIONAR</text>')
    s = s.replace(viejo, amarillo)
    return s.replace('</svg>', letrero + '</svg>')


def calle_zona_sinletrero():
    s = AE.calle_noche(fuegos=True)
    viejo = '<rect x="0" y="756" width="1080" height="10" fill="#C7CDD6"/>'
    amarillo = ('<rect x="0" y="752" width="1080" height="16" fill="#F2C94C"/>'
                + ''.join(f'<rect x="{x}" y="752" width="6" height="16" fill="#C9A227"/>' for x in range(60, 1080, 120)))
    return s.replace(viejo, amarillo)


def svgpng(svg, out, ancho):
    tmp = out + '.svg'; open(tmp, 'w').write(svg)
    subprocess.run(['rsvg-convert', '-w', str(ancho), tmp, '-o', out], check=True); os.remove(tmp)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    Hc = 900; c = max(3, Hc // 220)
    for m in ('neutro', 'feliz', 'preocupada', 'triste'):
        P.render(oscar(m), f'{out}/oscar_{m}.png', Hc, c)
    P.render(oscar('preocupada', 'papeleta'), f'{out}/oscar_papeleta_preo.png', Hc, c)
    P.render(oscar('neutro', 'papeleta'), f'{out}/oscar_papeleta.png', Hc, c)
    P.render(oscar('neutro', 'cel'), f'{out}/oscar_cel.png', Hc, c)
    P.render(oscar('feliz', 'senala'), f'{out}/oscar_senala.png', Hc, c)
    P.render(oscar('triste', 'sobre'), f'{out}/oscar_sobre.png', Hc, c)
    P.render(P.abuela('feliz'), f'{out}/mama_feliz.png', Hc, c)
    P.render(P.abuela('preocupada'), f'{out}/mama_preocupada.png', Hc, c)
    P.render(policia_papeleta(), f'{out}/policia_papeleta.png', Hc, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', Hc, c)
    svgpng(AE.auto('#F2994A'), f'{out}/auto_oscar.png', 1280)
    F.render(calle_zona(), f'{out}/bg_zona.png')
    F.render(calle_zona_sinletrero(), f'{out}/bg_zona_sin.png')
    F.render(AE.estudio_reel(), f'{out}/bg_estudio.png')
    shutil.copy(f'{H_}/logo_2x.png', f'{out}/logo_2x.png')
    print(sorted(os.listdir(out)))

"""Reel 2 del viernes 1-ene-2027 («error que cuesta caro», familia, formato hoy · 3 días hábiles · después):
«Pagar la pensión en efectivo y sin recibo te puede costar S/ 6 000». Historia ilustrativa de Raúl.
Personajes en el estilo plano del Estudio (contorno crema #FFF7EC): Raúl (polo terracota, barba corta; gestos: billetes,
mano que entrega, celular, liquidación en las manos, señala arriba), la mamá del niño (personajes.mama, con la mano que recibe),
el niño (personajes.nino) y las caricaturas oficiales. Fondos: sala de la casa (de día) y despacho del Estudio.
Uso: python3 assets_pension.py img
"""
import os, sys, shutil, subprocess
H_ = '/home/claude/aspillaga-videos/estudio/herramientas'
sys.path.insert(0, H_); sys.path.insert(0, f'{H_}/reel_ebriedad')
import personajes as P
import fondos as F
import assets_ebriedad as AE

S = P.S
PIEL = '#D29A70'; PELO = '#1E1A17'; POLO = '#C8643B'; POLO2 = '#A24E2B'; PANT = '#3F3A36'


def billetes(x, y, esc=1.0):
    """dos billetes genéricos (sin diseño de billete real) con «S/»"""
    w, h = 74 * esc, 42 * esc
    o = ''
    for k, (dx, dy, c1, c2) in enumerate(((0, 8, '#6FBF73', '#2F7D3A'), (10, -4, '#8FD694', '#2F7D3A'))):
        o += (f'<rect x="{x + dx * esc - w / 2:.1f}" y="{y + dy * esc - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" fill="{c1}" stroke="{c2}" stroke-width="3"/>'
              f'<circle cx="{x + dx * esc:.1f}" cy="{y + dy * esc:.1f}" r="{12 * esc:.1f}" fill="#FFFFFF" opacity=".85"/>'
              f'<text x="{x + dx * esc:.1f}" y="{y + dy * esc + 6 * esc:.1f}" font-size="{15 * esc:.1f}" font-family="Poppins" font-weight="700" text-anchor="middle" fill="{c2}">S/</text>')
    return o


def raul(mood='neutro', gesto=''):
    """Raúl: polo terracota con cuello, barba corta; gesto: '', 'efectivo', 'da', 'cel', 'sobre', 'senala'"""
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
<path d="M92 120 Q96 170 150 176 Q204 170 208 120 Q202 150 180 158 Q150 166 120 158 Q98 150 92 120 Z" fill="{PELO}" opacity=".78"/>
<path d="M90 96 Q88 40 150 38 Q212 40 210 96 Q204 66 176 60 Q150 52 124 60 Q96 66 90 96 Z" fill="{PELO}" {S}/>
{P.cara(150, 106, mood, PELO)}
__OBJ__
</svg>'''
    izq = f'<rect x="74" y="180" width="28" height="140" rx="13" fill="{POLO}" {S}/>\n<circle cx="88" cy="330" r="16" fill="{PIEL}" {S}/>'
    der = f'<rect x="198" y="180" width="28" height="140" rx="13" fill="{POLO}" {S}/>\n<circle cx="212" cy="330" r="16" fill="{PIEL}" {S}/>'
    obj = ''

    def brazo(d, mano):
        return (f'<path d="{d}" stroke="#FFF7EC" stroke-width="34" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{d}" stroke="{POLO}" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<circle cx="{mano[0]}" cy="{mano[1]}" r="16" fill="{PIEL}" {S}/>')

    if gesto in ('efectivo', 'da'):     # brazo derecho (a la derecha del cuadro) extendido: entrega los billetes
        der = brazo('M210 196 L252 232 L290 238', (294, 238))
        if gesto == 'efectivo':
            obj = billetes(270, 224) + f'<circle cx="294" cy="238" r="16" fill="{PIEL}" {S}/>'
    elif gesto == 'cel':        # mano derecha arriba con el celular: lee la notificación
        der = brazo('M210 196 L236 236 L212 214', (206, 208))
        obj = ('<rect x="176" y="176" width="46" height="74" rx="9" fill="#1E293B" stroke="#FFF7EC" stroke-width="3"/>'
               '<rect x="182" y="184" width="34" height="56" rx="4" fill="#E9EEF3"/>'
               '<rect x="186" y="190" width="26" height="10" rx="3" fill="#D91023"/>'
               '<rect x="186" y="206" width="26" height="5" rx="2" fill="#9AA6B8"/><rect x="186" y="216" width="20" height="5" rx="2" fill="#9AA6B8"/>'
               f'<circle cx="206" cy="222" r="16" fill="{PIEL}" {S}/>')
    elif gesto == 'senala':     # brazo derecho arriba, señalando (gesto de «¡hay salida!»)
        der = brazo('M210 196 L232 130 L240 70', (242, 62))
        obj = f'<rect x="236" y="22" width="12" height="36" rx="6" fill="{PIEL}" {S}/>'
    elif gesto == 'sobre':      # sostiene la liquidación con las dos manos
        izq = brazo('M90 196 L80 262 L118 272', (124, 272))
        der = brazo('M210 196 L220 262 L182 272', (176, 272))
        obj = ('<rect x="100" y="206" width="100" height="100" rx="6" fill="#FFFFFF" stroke="#FFF7EC" stroke-width="3"/>'
               '<rect x="100" y="206" width="100" height="20" rx="6" fill="#D91023"/>'
               '<g fill="#9AA6B8"><rect x="112" y="236" width="76" height="6" rx="3"/><rect x="112" y="250" width="64" height="6" rx="3"/>'
               '<rect x="112" y="264" width="76" height="6" rx="3"/></g><rect x="150" y="284" width="40" height="10" rx="3" fill="#D91023"/>'
               f'<circle cx="124" cy="272" r="16" fill="{PIEL}" {S}/><circle cx="176" cy="272" r="16" fill="{PIEL}" {S}/>')
    return base.replace('__IZQ__', izq).replace('__DER__', der).replace('__OBJ__', obj)


def mama_recibe(mood='neutro', con_billetes=False):
    """la mamá del niño con el brazo izquierdo del cuadro extendido (mano abierta que recibe)"""
    s = P.mama(mood)
    saco = '#1F8A7A'; piel = '#E2AE86'
    viejo1 = f'<rect x="74" y="180" width="28" height="140" rx="13" fill="{saco}" {S}/>'
    viejo2 = f'<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>'
    assert viejo1 in s and viejo2 in s
    d = 'M90 196 L48 232 L10 238'
    brazo = (f'<path d="{d}" stroke="#FFF7EC" stroke-width="34" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="{d}" stroke="{saco}" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    mano = f'<circle cx="6" cy="238" r="16" fill="{piel}" {S}/>'
    extra = (billetes(18, 224) + mano) if con_billetes else mano
    s = s.replace(viejo1, '').replace(viejo2, '')
    return s.replace('</svg>', brazo + extra + '</svg>')


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    Hc = 900; c = max(3, Hc // 220)
    for m in ('neutro', 'feliz', 'preocupada', 'triste'):
        P.render(raul(m), f'{out}/raul_{m}.png', Hc, c)
    P.render(raul('feliz', 'efectivo'), f'{out}/raul_efectivo.png', Hc, c)
    P.render(raul('preocupada', 'efectivo'), f'{out}/raul_efectivo_preo.png', Hc, c)
    P.render(raul('feliz', 'da'), f'{out}/raul_da.png', Hc, c)
    P.render(raul('preocupada', 'cel'), f'{out}/raul_cel.png', Hc, c)
    P.render(raul('preocupada', 'sobre'), f'{out}/raul_sobre.png', Hc, c)
    P.render(raul('triste', 'sobre'), f'{out}/raul_sobre_triste.png', Hc, c)
    P.render(raul('feliz', 'senala'), f'{out}/raul_senala.png', Hc, c)
    P.render(mama_recibe('neutro'), f'{out}/mama_recibe.png', Hc, c)
    P.render(mama_recibe('neutro', True), f'{out}/mama_billetes.png', Hc, c)
    P.render(P.mama('neutro'), f'{out}/mama_neutro.png', Hc, c)
    for m in ('feliz', 'triste'):
        P.render(P.nino(m), f'{out}/nino_{m}.png', Hc, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', Hc, c)
    F.render(F.casa(), f'{out}/bg_casa.png')
    F.render(AE.estudio_reel(), f'{out}/bg_estudio.png')
    shutil.copy(f'{H_}/logo_2x.png', f'{out}/logo_2x.png')
    print(sorted(os.listdir(out)))

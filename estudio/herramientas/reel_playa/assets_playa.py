"""Reel 3 del viernes 1-ene-2027 («tema del día», constitucional: acceso libre a las playas; formato hoy · mañana · si sigue).
Historia ilustrativa de Martín, Lucía y su hijo: el vigilante de un condominio les dice «Playa privada. Solo propietarios».
Personajes en el estilo plano del Estudio (contorno crema #FFF7EC): Martín (polo verde, short caqui, sandalias; gestos:
celular que graba, señala arriba, denuncia en las manos), Lucía (personajes.mama en coral), el niño (personajes.nino),
el vigilante (camisa beige, gorra, mano en alto) y las caricaturas oficiales. Fondos: playa abierta, reja del condominio
frente a la playa y despacho del Estudio.
Uso: python3 assets_playa.py img
"""
import os, sys, shutil
H_ = '/home/claude/aspillaga-videos/estudio/herramientas'
sys.path.insert(0, H_); sys.path.insert(0, f'{H_}/reel_ebriedad')
import personajes as P
import fondos as F
import assets_ebriedad as AE

S = P.S
PIEL = '#C98E62'; PELO = '#17130F'; POLO = '#2E9D6B'; POLO2 = '#1F7A52'; SHORT = '#C9A77C'; SAND = '#2F4858'


def brazo(d, mano, color, piel):
    return (f'<path d="{d}" stroke="#FFF7EC" stroke-width="34" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{color}" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{mano[0]}" cy="{mano[1]}" r="16" fill="{piel}" {S}/>')


def celular(x, y):
    return (f'<rect x="{x}" y="{y}" width="46" height="74" rx="9" fill="#1E293B" stroke="#FFF7EC" stroke-width="3"/>'
            f'<rect x="{x + 6}" y="{y + 8}" width="34" height="56" rx="4" fill="#7EC8F2"/>'
            f'<rect x="{x + 6}" y="{y + 44}" width="34" height="20" rx="3" fill="#F2DFB0"/>'
            f'<circle cx="{x + 30}" cy="{y + 18}" r="6" fill="#E5484D"/>')


def martin(mood='neutro', gesto=''):
    """Martín: polo verde con cuello, short caqui, sandalias; gesto: '', 'cel', 'senala', 'denuncia'"""
    base = f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<rect x="118" y="300" width="32" height="140" rx="14" fill="{PIEL}" {S}/>
<rect x="152" y="300" width="32" height="140" rx="14" fill="{PIEL}" {S}/>
<path d="M112 288 H190 L194 366 H156 L151 330 L146 366 H108 Z" fill="{SHORT}" {S}/>
<ellipse cx="128" cy="446" rx="28" ry="11" fill="{SAND}" {S}/>
<ellipse cx="172" cy="446" rx="28" ry="11" fill="{SAND}" {S}/>
__IZQ__
__DER__
<path d="M88 186 Q150 162 212 186 L220 300 H80 Z" fill="{POLO}" {S}/>
<path d="M124 176 L150 204 L176 176 L166 172 L150 190 L134 172 Z" fill="{POLO2}"/>
<rect x="146" y="196" width="8" height="30" rx="3" fill="{POLO2}"/>
<rect x="138" y="140" width="24" height="40" fill="{PIEL}" {S}/>
<ellipse cx="88" cy="112" rx="11" ry="15" fill="{PIEL}" {S}/>
<ellipse cx="212" cy="112" rx="11" ry="15" fill="{PIEL}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{PIEL}" {S}/>
<path d="M90 98 Q86 38 150 36 Q214 38 210 98 Q202 64 174 58 Q150 66 122 58 Q96 64 90 98 Z" fill="{PELO}" {S}/>
{P.cara(150, 106, mood, PELO)}
__OBJ__
</svg>'''
    izq = f'<rect x="74" y="180" width="28" height="120" rx="13" fill="{POLO}" {S}/>\n<circle cx="88" cy="312" r="16" fill="{PIEL}" {S}/>'
    der = f'<rect x="198" y="180" width="28" height="120" rx="13" fill="{POLO}" {S}/>\n<circle cx="212" cy="312" r="16" fill="{PIEL}" {S}/>'
    obj = ''
    if gesto == 'cel':          # graba con el celular a la altura del pecho
        der = brazo('M210 196 L236 236 L212 214', (206, 208), POLO, PIEL)
        obj = celular(176, 176) + f'<circle cx="206" cy="222" r="16" fill="{PIEL}" {S}/>'
    elif gesto == 'senala':     # brazo derecho arriba, señalando (esperanza)
        der = brazo('M210 196 L232 130 L240 70', (242, 62), POLO, PIEL)
        obj = f'<rect x="236" y="22" width="12" height="36" rx="6" fill="{PIEL}" {S}/>'
    elif gesto == 'denuncia':   # sostiene la denuncia con las dos manos
        izq = brazo('M90 196 L80 262 L118 272', (124, 272), POLO, PIEL)
        der = brazo('M210 196 L220 262 L182 272', (176, 272), POLO, PIEL)
        obj = ('<rect x="100" y="206" width="100" height="100" rx="6" fill="#FFFFFF" stroke="#FFF7EC" stroke-width="3"/>'
               '<rect x="100" y="206" width="100" height="20" rx="6" fill="#1F3358"/>'
               '<g fill="#9AA6B8"><rect x="112" y="236" width="76" height="6" rx="3"/><rect x="112" y="250" width="64" height="6" rx="3"/>'
               '<rect x="112" y="264" width="76" height="6" rx="3"/></g><rect x="150" y="284" width="40" height="10" rx="3" fill="#1A9E4B"/>'
               f'<circle cx="124" cy="272" r="16" fill="{PIEL}" {S}/><circle cx="176" cy="272" r="16" fill="{PIEL}" {S}/>')
    return base.replace('__IZQ__', izq).replace('__DER__', der).replace('__OBJ__', obj)


def vigilante(mood='neutro', alto=True):
    """vigilante del condominio: camisa beige de uniforme, pantalón marrón, gorra; con la mano en alto (palma abierta hacia la izquierda)"""
    piel = '#B97F55'; cam = '#C9B27C'; cam2 = '#A8915E'; pan = '#4A3B2A'; gor = '#2F3A4A'
    base = f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<rect x="118" y="290" width="32" height="150" rx="14" fill="{pan}" {S}/>
<rect x="152" y="290" width="32" height="150" rx="14" fill="{pan}" {S}/>
<ellipse cx="128" cy="446" rx="30" ry="12" fill="#1B1B1B" {S}/>
<ellipse cx="172" cy="446" rx="30" ry="12" fill="#1B1B1B" {S}/>
__IZQ__
<rect x="198" y="180" width="28" height="140" rx="13" fill="{cam}" {S}/>
<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>
<path d="M88 186 Q150 162 212 186 L220 306 H80 Z" fill="{cam}" {S}/>
<path d="M124 176 L150 200 L176 176 L168 172 L150 188 L132 172 Z" fill="{cam2}"/>
<rect x="146" y="196" width="8" height="96" rx="3" fill="{cam2}"/>
<rect x="100" y="214" width="34" height="26" rx="5" fill="{cam2}"/>
<rect x="166" y="214" width="34" height="26" rx="5" fill="{cam2}"/>
<circle cx="183" cy="206" r="9" fill="#FFD24A" stroke="#8A6A1E" stroke-width="2"/>
<rect x="84" y="290" width="132" height="14" rx="4" fill="#2B211A"/>
<rect x="138" y="140" width="24" height="40" fill="{piel}" {S}/>
<ellipse cx="88" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="212" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{piel}" {S}/>
<path d="M86 88 Q88 34 150 32 Q212 34 214 88 Z" fill="{gor}" {S}/>
<path d="M78 82 H170 Q178 82 176 94 H82 Q74 94 78 82 Z" fill="#1F2733"/>
<circle cx="150" cy="58" r="9" fill="#FFD24A"/>
{P.cara(150, 110, mood, '#2B211A')}
__OBJ__
</svg>'''
    if alto:   # brazo izquierdo del cuadro extendido hacia adelante y arriba, palma abierta: «alto»
        d = 'M90 196 L48 168 L30 122'
        izq = (f'<path d="{d}" stroke="#FFF7EC" stroke-width="34" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
               f'<path d="{d}" stroke="{cam}" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        obj = (f'<g fill="{piel}" {S}><rect x="4" y="70" width="11" height="34" rx="5"/><rect x="16" y="62" width="11" height="40" rx="5"/>'
               f'<rect x="28" y="64" width="11" height="38" rx="5"/><rect x="40" y="72" width="11" height="32" rx="5"/>'
               f'<rect x="46" y="96" width="24" height="11" rx="5" transform="rotate(-35 46 96)"/>'
               f'<ellipse cx="27" cy="110" rx="22" ry="18"/></g>')
    else:
        izq = f'<rect x="74" y="180" width="28" height="140" rx="13" fill="{cam}" {S}/>\n<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>'
        obj = ''
    return base.replace('__IZQ__', izq).replace('__OBJ__', obj)


def lucia(mood='feliz'):
    """Lucía: personajes.mama con blusa coral (de día de playa)"""
    return P.mama(mood).replace('#1F8A7A', '#E07A5F').replace('#25A08E', '#C8644B').replace('#3A3F47', '#5B6B7A')


W, H = 1080, 1060


def _cielo_mar(sol=True):
    nubes = ('<g fill="#FFFFFF" opacity=".92"><ellipse cx="210" cy="150" rx="96" ry="28"/><ellipse cx="270" cy="132" rx="62" ry="28"/>'
             '<ellipse cx="640" cy="210" rx="110" ry="26"/><ellipse cx="700" cy="192" rx="60" ry="24"/></g>')
    s = ('<circle cx="905" cy="132" r="96" fill="#FFF3B0" opacity=".45"/><circle cx="905" cy="132" r="62" fill="#FFE27A"/>') if sol else ''
    olas = ''.join(f'<path d="M{x} {y} q30 -12 60 0 t60 0" stroke="#FFFFFF" stroke-width="5" fill="none" opacity=".55" stroke-linecap="round"/>'
                   for x, y in [(40, 430), (300, 452), (560, 424), (820, 446), (160, 486), (460, 500), (740, 478), (960, 506)])
    return f'''<defs>
<linearGradient id="cie" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5FB6EE"/><stop offset="1" stop-color="#C4E8FB"/></linearGradient>
<linearGradient id="mar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B7FB0"/><stop offset="1" stop-color="#46B7D9"/></linearGradient>
<linearGradient id="are" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F4E2B4"/><stop offset="1" stop-color="#E6C585"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#are)"/>
<rect width="{W}" height="400" fill="url(#cie)"/>{s}{nubes}
<path d="M0 360 Q270 348 540 358 T1080 352 V560 H0 Z" fill="url(#mar)"/>{olas}
<path d="M0 548 Q180 530 360 546 T720 540 T1080 548 V600 H0 Z" fill="#FFFFFF" opacity=".75"/>
<path d="M0 566 Q200 552 400 566 T800 560 T1080 568 V620 H0 Z" fill="#E9D3A0"/>'''


def playa():
    """playa abierta, de día: cielo, sol, mar con olas, arena con sombrilla y toalla (sin letreros)"""
    puntos = ''.join(f'<circle cx="{(i * 97) % 1080}" cy="{640 + (i * 53) % 400}" r="{2 + i % 3}" fill="#C9A466" opacity=".5"/>' for i in range(60))
    sombrilla = ('<rect x="152" y="560" width="10" height="250" rx="4" fill="#6B4F2A"/>'
                 '<path d="M30 590 Q157 470 284 590 Z" fill="#E5484D"/><path d="M72 590 Q157 470 116 590 Z" fill="#FFFFFF"/>'
                 '<path d="M198 590 Q157 470 242 590 Z" fill="#FFFFFF"/><ellipse cx="157" cy="806" rx="80" ry="12" fill="#C9A466" opacity=".55"/>'
                 '<rect x="40" y="760" width="200" height="56" rx="10" fill="#2E9DB8" opacity=".9"/><rect x="40" y="776" width="200" height="10" fill="#FFD24A" opacity=".9"/>')
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{_cielo_mar()}{puntos}{sombrilla}
<ellipse cx="540" cy="1010" rx="560" ry="40" fill="#FFFFFF" opacity=".18"/></svg>'''


def reja():
    """reja del condominio entre el camino y la playa: barrotes verdes, portón cerrado al centro y caseta; detrás, el mar"""
    barras = ''.join(f'<rect x="{x}" y="430" width="12" height="330" rx="4" fill="#2F5D50"/>' for x in range(14, 1080, 44) if not 396 <= x <= 676)
    porton = ''.join(f'<rect x="{x}" y="450" width="12" height="310" rx="4" fill="#24483E"/>' for x in range(420, 664, 34))
    casa = ('<g><path d="M640 352 Q700 336 760 346 L1080 340 V440 H640 Z" fill="#E9D3A0"/><rect x="690" y="240" width="360" height="190" fill="#F4EEE2"/><rect x="690" y="228" width="360" height="18" fill="#D9CDB8"/>'
            + ''.join(f'<rect x="{x}" y="{y}" width="52" height="40" rx="4" fill="#9FD3EE"/>' for x in range(716, 1040, 84) for y in (268, 340)) + '</g>')
    caseta = ('<rect x="880" y="560" width="170" height="200" rx="8" fill="#E8DCC6" stroke="#B9A98C" stroke-width="4"/>'
              '<rect x="900" y="596" width="130" height="70" rx="6" fill="#9FD3EE"/><rect x="866" y="546" width="198" height="26" rx="6" fill="#8A7A5C"/>')
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{_cielo_mar(sol=True)}{casa}
<rect x="0" y="420" width="{W}" height="18" rx="6" fill="#2F5D50"/><rect x="0" y="742" width="{W}" height="22" rx="6" fill="#2F5D50"/>
{barras}<rect x="404" y="440" width="272" height="16" rx="6" fill="#24483E"/>{porton}<rect x="404" y="744" width="272" height="16" rx="6" fill="#24483E"/>
<circle cx="540" cy="600" r="16" fill="#C9A040" stroke="#24483E" stroke-width="5"/>{caseta}
<rect x="0" y="764" width="{W}" height="{H - 764}" fill="#E3D2AC"/>
{''.join(f'<rect x="{x}" y="{y}" width="120" height="6" rx="3" fill="#CDB98C" opacity=".8"/>' for x in range(20, 1080, 180) for y in (820, 900, 980))}
<ellipse cx="540" cy="1010" rx="560" ry="40" fill="#FFFFFF" opacity=".16"/></svg>'''


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    Hc = 900; c = max(3, Hc // 220)
    for m in ('neutro', 'feliz', 'preocupada', 'triste'):
        P.render(martin(m), f'{out}/martin_{m}.png', Hc, c)
    P.render(martin('preocupada', 'cel'), f'{out}/martin_cel.png', Hc, c)
    P.render(martin('feliz', 'senala'), f'{out}/martin_senala.png', Hc, c)
    P.render(martin('neutro', 'denuncia'), f'{out}/martin_denuncia.png', Hc, c)
    P.render(vigilante('neutro', True), f'{out}/vigilante_alto.png', Hc, c)
    P.render(vigilante('neutro', False), f'{out}/vigilante.png', Hc, c)
    for m in ('feliz', 'preocupada', 'triste'):
        P.render(lucia(m), f'{out}/lucia_{m}.png', Hc, c)
    for m in ('feliz', 'triste'):
        P.render(P.nino(m), f'{out}/nino_{m}.png', Hc, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{out}/{n}.png', Hc, c)
    F.render(playa(), f'{out}/bg_playa.png')
    F.render(reja(), f'{out}/bg_reja.png')
    F.render(AE.estudio_reel(), f'{out}/bg_estudio.png')
    shutil.copy(f'{H_}/logo_2x.png', f'{out}/logo_2x.png')
    print(sorted(os.listdir(out)))

"""Personajes propios (clientes y funcionario) en el mismo estilo plano de las caricaturas oficiales
(contorno crema #FFF7EC, formas redondeadas). Las caricaturas del Estudio se usan SIEMPRE desde los SVG oficiales.
Uso: python3 personajes.py <carpeta_salida> <alto_px>
"""
import os, subprocess, sys
from PIL import Image, ImageFilter
import numpy as np

CREMA = '#FFF7EC'
S = f'stroke="{CREMA}" stroke-width="3" stroke-linejoin="round"'
OFICIALES = '/root/.claude/skills/synced/82406a01-eb10-4cd4-bc26-3ab3e8498ce7_53d1d713-efba-4c7a-b572-31294ca2ecb9/videos-estudio-aspillaga/assets/caricaturas'

def cara(cx, cy, mood, pelo, s=1.0, boca='#8B3A2E'):
    """ojos, cejas, boca y mejillas según el ánimo"""
    ex = 22 * s; ey = 6 * s
    o = []
    for sx in (-1, 1):
        x = cx + sx * ex
        o.append(f'<ellipse cx="{x}" cy="{cy + ey}" rx="{6.5*s}" ry="{8.5*s}" fill="#1E1A17"/>')
        o.append(f'<circle cx="{x + 2*s}" cy="{cy + ey - 3*s}" r="{2.3*s}" fill="#fff"/>')
        # cejas
        x0, x1 = (x - 11*s, x + 11*s)
        yb = cy - 12 * s
        if mood in ('feliz', 'neutro'):
            o.append(f'<path d="M{x0} {yb+2*s} Q{x} {yb-4*s} {x1} {yb+2*s}" stroke="{pelo}" stroke-width="{4*s}" fill="none" stroke-linecap="round"/>')
        else:  # triste / preocupada: extremo interior levantado
            ins, out = (x1, x0) if sx < 0 else (x0, x1)
            o.append(f'<path d="M{out} {yb+3*s} Q{(x0+x1)/2} {yb+1*s} {ins} {yb-5*s}" stroke="{pelo}" stroke-width="{4*s}" fill="none" stroke-linecap="round"/>')
        o.append(f'<circle cx="{cx + sx*34*s}" cy="{cy + 26*s}" r="{9*s}" fill="#E07A6A" opacity=".33"/>')
    my = cy + 34 * s
    if mood == 'feliz':
        o.append(f'<path d="M{cx-16*s} {my} Q{cx} {my+17*s} {cx+16*s} {my} Q{cx} {my+8*s} {cx-16*s} {my} Z" fill="{boca}" stroke="{boca}" stroke-width="2" stroke-linejoin="round"/>')
    elif mood == 'neutro':
        o.append(f'<path d="M{cx-12*s} {my+4*s} Q{cx} {my+9*s} {cx+12*s} {my+4*s}" stroke="{boca}" stroke-width="{4*s}" fill="none" stroke-linecap="round"/>')
    elif mood == 'triste':
        o.append(f'<path d="M{cx-14*s} {my+10*s} Q{cx} {my-2*s} {cx+14*s} {my+10*s}" stroke="{boca}" stroke-width="{4*s}" fill="none" stroke-linecap="round"/>')
    else:  # preocupada / sorprendida
        o.append(f'<ellipse cx="{cx}" cy="{my+5*s}" rx="{7*s}" ry="{9*s}" fill="{boca}"/>')
    o.append(f'<path d="M{cx-2*s} {cy+12*s} Q{cx+5*s} {cy+20*s} {cx-4*s} {cy+23*s}" stroke="#B9784F" stroke-width="{2.5*s}" fill="none" stroke-linecap="round"/>')
    return ''.join(o)

def mama(mood='feliz'):
    piel = '#E2AE86'; pelo = '#3B2416'; saco = '#1F8A7A'; saco2 = '#25A08E'; pant = '#3A3F47'
    return f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<path d="M84 110 Q80 30 150 30 Q220 30 216 110 L222 238 Q205 254 188 240 L184 166 L116 166 L112 240 Q95 254 78 238 Z" fill="{pelo}" {S}/>
<rect x="118" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<rect x="152" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<ellipse cx="128" cy="446" rx="30" ry="12" fill="#141414" {S}/>
<ellipse cx="172" cy="446" rx="30" ry="12" fill="#141414" {S}/>
<rect x="74" y="180" width="28" height="140" rx="13" fill="{saco}" {S}/>
<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>
<rect x="198" y="180" width="28" height="140" rx="13" fill="{saco}" {S}/>
<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>
<path d="M88 186 Q150 162 212 186 L220 306 H80 Z" fill="{saco}" {S}/>
<path d="M130 176 H170 L162 300 H138 Z" fill="#F6F1E7"/>
<path d="M128 176 L146 302 H124 L114 190 Z" fill="{saco2}"/>
<path d="M172 176 L154 302 H176 L186 190 Z" fill="{saco2}"/>
<circle cx="150" cy="226" r="4" fill="#D9DEE5"/><circle cx="150" cy="252" r="4" fill="#D9DEE5"/>
<rect x="138" y="140" width="24" height="40" fill="{piel}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{piel}" {S}/>
<path d="M86 116 Q82 38 150 36 Q218 38 214 116 Q206 82 180 72 Q158 88 118 88 Q98 94 90 124 Z" fill="{pelo}" {S}/>
<circle cx="89" cy="134" r="4" fill="#D9DEE5"/><circle cx="211" cy="134" r="4" fill="#D9DEE5"/>
{cara(150, 106, mood, pelo)}
</svg>'''

def nino(mood='feliz'):
    piel = '#E2AE86'; pelo = '#1E1A17'; polo = '#F2B632'; jean = '#4A6FA5'; mochila = '#E76F2E'
    return f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<rect x="126" y="346" width="24" height="94" rx="11" fill="{jean}" {S}/>
<rect x="152" y="346" width="24" height="94" rx="11" fill="{jean}" {S}/>
<ellipse cx="134" cy="446" rx="22" ry="10" fill="#C8453B" {S}/>
<ellipse cx="170" cy="446" rx="22" ry="10" fill="#C8453B" {S}/>
<rect x="90" y="270" width="24" height="86" rx="11" fill="{piel}" {S}/>
<rect x="90" y="266" width="24" height="34" rx="10" fill="{polo}" {S}/>
<circle cx="102" cy="360" r="13" fill="{piel}" {S}/>
<rect x="188" y="270" width="24" height="86" rx="11" fill="{piel}" {S}/>
<rect x="188" y="266" width="24" height="34" rx="10" fill="{polo}" {S}/>
<circle cx="200" cy="360" r="13" fill="{piel}" {S}/>
<path d="M106 272 Q151 254 196 272 L200 358 H102 Z" fill="{polo}" {S}/>
<path d="M136 262 L151 284 L166 262 Z" fill="#FFFFFF"/>
<rect x="112" y="268" width="11" height="70" rx="4" fill="{mochila}"/>
<rect x="179" y="268" width="11" height="70" rx="4" fill="{mochila}"/>
<rect x="141" y="240" width="20" height="28" fill="{piel}" {S}/>
<ellipse cx="97" cy="204" rx="9" ry="12" fill="{piel}" {S}/>
<ellipse cx="205" cy="204" rx="9" ry="12" fill="{piel}" {S}/>
<ellipse cx="151" cy="198" rx="54" ry="56" fill="{piel}" {S}/>
<path d="M98 196 Q94 140 151 138 Q208 140 204 196 Q196 166 174 162 Q154 172 126 164 Q106 170 98 196 Z" fill="{pelo}" {S}/>
{cara(151, 196, mood, pelo, s=0.86)}
</svg>'''

def funcionario():
    piel = '#C98E64'; pelo = '#1A1512'; camisa = '#DCE6F0'; chaleco = '#3F4650'; pant = '#2F343C'
    return f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<rect x="118" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<rect x="152" y="290" width="32" height="150" rx="14" fill="{pant}" {S}/>
<ellipse cx="128" cy="446" rx="30" ry="12" fill="#141414" {S}/>
<ellipse cx="172" cy="446" rx="30" ry="12" fill="#141414" {S}/>
<rect x="74" y="180" width="28" height="140" rx="13" fill="{camisa}" {S}/>
<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>
<rect x="198" y="180" width="28" height="140" rx="13" fill="{camisa}" {S}/>
<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>
<path d="M88 186 Q150 162 212 186 L220 306 H80 Z" fill="{chaleco}" {S}/>
<path d="M132 176 H168 L156 250 H144 Z" fill="{camisa}"/>
<path d="M146 184 L154 184 L156 236 L150 244 L144 236 Z" fill="#7A2E2E"/>
<rect x="172" y="214" width="26" height="18" rx="4" fill="#C7CDD6" stroke="#8C96A3" stroke-width="2"/>
<rect x="138" y="140" width="24" height="40" fill="{piel}" {S}/>
<ellipse cx="88" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="212" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{piel}" {S}/>
<path d="M88 100 Q86 38 150 38 Q214 38 212 100 Q200 70 172 64 Q150 74 122 66 Q98 72 88 100 Z" fill="{pelo}" {S}/>
{cara(150, 108, 'neutro', pelo)}
</svg>'''


def abuela(mood='feliz'):
    piel = '#E2AE86'; pelo = '#C9CDD3'; saco = '#8E4A6B'; falda = '#4F4A57'
    return f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<rect x="122" y="330" width="26" height="110" rx="12" fill="{piel}" {S}/>
<rect x="154" y="330" width="26" height="110" rx="12" fill="{piel}" {S}/>
<ellipse cx="130" cy="446" rx="28" ry="11" fill="#3B2A22" {S}/>
<ellipse cx="172" cy="446" rx="28" ry="11" fill="#3B2A22" {S}/>
<path d="M96 288 L204 288 L222 372 L78 372 Z" fill="{falda}" {S}/>
<rect x="74" y="180" width="28" height="140" rx="13" fill="{saco}" {S}/>
<circle cx="88" cy="330" r="16" fill="{piel}" {S}/>
<rect x="198" y="180" width="28" height="140" rx="13" fill="{saco}" {S}/>
<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>
<path d="M88 186 Q150 162 212 186 L218 300 H82 Z" fill="{saco}" {S}/>
<path d="M132 176 H168 L158 256 H142 Z" fill="#F6F1E7"/>
<circle cx="150" cy="222" r="4" fill="#E8E2D6"/><circle cx="150" cy="244" r="4" fill="#E8E2D6"/>
<rect x="138" y="140" width="24" height="40" fill="{piel}" {S}/>
<circle cx="150" cy="40" r="26" fill="{pelo}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{piel}" {S}/>
<path d="M86 112 Q84 50 150 46 Q216 50 214 112 Q206 80 182 74 Q150 84 118 74 Q94 82 86 112 Z" fill="{pelo}" {S}/>
<path d="M112 140 Q118 146 126 142 M174 142 Q182 146 188 140" stroke="#C98E64" stroke-width="2" fill="none"/>
{cara(150, 106, mood, '#9AA0A8')}
</svg>'''

def juez():
    piel = '#D9A47C'; pelo = '#8C8F95'; toga = '#1C1C22'
    return f'''<svg width="340" height="510" viewBox="-20 -20 340 510" xmlns="http://www.w3.org/2000/svg">
<path d="M88 186 Q150 160 212 186 L236 440 H64 Z" fill="{toga}" {S}/>
<rect x="72" y="182" width="30" height="150" rx="14" fill="{toga}" {S}/>
<circle cx="87" cy="340" r="16" fill="{piel}" {S}/>
<rect x="198" y="182" width="30" height="150" rx="14" fill="{toga}" {S}/>
<circle cx="213" cy="340" r="16" fill="{piel}" {S}/>
<path d="M128 176 L150 214 L172 176 Z" fill="#FFFFFF"/>
<rect x="144" y="200" width="12" height="40" rx="3" fill="#FFFFFF"/>
<rect x="138" y="140" width="24" height="40" fill="{piel}" {S}/>
<ellipse cx="88" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="212" cy="112" rx="11" ry="15" fill="{piel}" {S}/>
<ellipse cx="150" cy="108" rx="62" ry="66" fill="{piel}" {S}/>
<path d="M88 100 Q86 40 150 40 Q214 40 212 100 Q204 72 176 66 Q150 76 120 68 Q98 74 88 100 Z" fill="{pelo}" {S}/>
{cara(150, 108, 'neutro', '#5E6168')}
</svg>'''

def avion():
    return '''<svg width="700" height="240" viewBox="0 0 700 240" xmlns="http://www.w3.org/2000/svg">
<path d="M40 128 Q40 100 90 96 L560 92 Q640 92 676 120 Q690 132 676 142 Q640 160 560 160 L90 160 Q40 156 40 128 Z" fill="#FFFFFF" stroke="#C5D0DC" stroke-width="3"/>
<path d="M60 96 L20 20 L70 20 L150 96 Z" fill="#1F8A7A"/>
<path d="M60 150 L22 186 L64 186 L120 150 Z" fill="#E1E7EE"/>
<path d="M300 150 L230 228 L292 228 L420 150 Z" fill="#E1E7EE" stroke="#C5D0DC" stroke-width="2"/>
<rect x="90" y="134" width="560" height="8" fill="#1F8A7A"/>
<g fill="#5B7FA3">''' + ''.join(f'<rect x="{x}" y="108" width="16" height="16" rx="6"/>' for x in range(150, 600, 30)) + '''</g>
<path d="M630 104 Q656 108 668 122 L636 122 Z" fill="#5B7FA3"/>
</svg>'''

def maleta(color='#C8453B'):
    return f'''<svg width="200" height="280" viewBox="0 0 200 280" xmlns="http://www.w3.org/2000/svg">
<rect x="70" y="10" width="60" height="44" rx="12" fill="none" stroke="#2F343C" stroke-width="10"/>
<rect x="20" y="44" width="160" height="200" rx="22" fill="{color}" stroke="{CREMA}" stroke-width="4"/>
<rect x="56" y="62" width="12" height="166" rx="6" fill="#00000022"/><rect x="132" y="62" width="12" height="166" rx="6" fill="#00000022"/>
<circle cx="52" cy="258" r="14" fill="#2F343C"/><circle cx="148" cy="258" r="14" fill="#2F343C"/>
</svg>'''

def render(svg, out_png, alto, contorno=0):
    tmp = out_png + '.svg'
    open(tmp, 'w').write(svg)
    subprocess.run(['rsvg-convert', '-h', str(alto), tmp, '-o', out_png], check=True)
    os.remove(tmp)
    if contorno:
        im = Image.open(out_png).convert('RGBA')
        a = im.split()[3]
        dil = a.filter(ImageFilter.MaxFilter(contorno * 2 + 1))
        base = Image.new('RGBA', im.size, (255, 247, 236, 0))
        base.putalpha(dil)
        base.alpha_composite(im)
        base.save(out_png)

def oficial(nombre, out_png, alto, contorno):
    svg = open(f'{OFICIALES}/{nombre}.svg').read()
    render(svg, out_png, alto, contorno)

if __name__ == '__main__':
    out = sys.argv[1]; H = int(sys.argv[2]) if len(sys.argv) > 2 else 900
    os.makedirs(out, exist_ok=True)
    c = max(3, H // 220)
    for m in ('feliz', 'triste', 'preocupada'):
        render(mama(m), f'{out}/mama_{m}.png', H, c)
    for m in ('feliz', 'triste'):
        render(nino(m), f'{out}/nino_{m}.png', H, c)
    render(funcionario(), f'{out}/funcionario.png', H, c)
    for m in ('feliz', 'preocupada'):
        render(abuela(m), f'{out}/abuela_{m}.png', H, c)
    render(juez(), f'{out}/juez.png', H, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        oficial(n, f'{out}/{n}.png', H, c)
    render(avion(), f'{out}/avion.png', 240 * 2)
    render(maleta('#C8453B'), f'{out}/maleta_roja.png', 280 * 2)
    render(maleta('#F2B632'), f'{out}/maleta_amarilla.png', 280 * 2)
    print('ok', os.listdir(out))

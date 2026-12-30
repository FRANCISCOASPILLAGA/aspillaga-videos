"""Imagen 2 del miércoles 30-dic-2026 (penal): «¿Te quitaron el celular en Año Nuevo? ¿Hurto o robo?».
Molde «diferencias A vs. B» con historia ilustrativa: a Lucía se lo sacan de la cartera sin que se dé cuenta (HURTO)
y a Jorge se lo quitan amenazándolo (ROBO). Personajes propios en el estilo plano del Estudio (contorno crema).
Uso: python3 imagen.py <carpeta_salida>   → imagen.jpg (1080 x 1350) e imagen_tiktok.jpg (1080 x 1440)
"""
import os, sys, subprocess
H_ = '/home/claude/aspillaga-videos/estudio/herramientas'
sys.path.insert(0, H_); sys.path.insert(0, f'{H_}/reel_ebriedad')
import personajes as P
import assets_ebriedad as E
from PIL import Image
from playwright.sync_api import sync_playwright

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'out')
IMG = f'{OUT}/img'
os.makedirs(IMG, exist_ok=True)
S = P.S


def lucia(mood='feliz'):
    """blusa de fiesta morada, cabello largo (base: mamá de la serie)"""
    return P.mama(mood).replace('#1F8A7A', '#7A3FA0').replace('#25A08E', '#8E52B5').replace('#F6F1E7', '#F3E3F7')


def jorge(mood='preocupada'):
    """polo azul de fiesta; el brazo derecho (a la derecha de la imagen) extendido, recto, con el celular en la mano"""
    s = E.martin(mood).replace('#B83B3B', '#2F6DB5').replace('#CC4A4A', '#3E7CC4')
    piel = '#D29A70'; sw = '#2F6DB5'
    viejo = f'<rect x="198" y="180" width="28" height="140" rx="13" fill="{sw}" {S}/>\n<circle cx="212" cy="330" r="16" fill="{piel}" {S}/>'
    assert viejo in s
    brazo = (f'<path d="M206 206 L250 206" stroke="#FFF7EC" stroke-width="34" stroke-linecap="round"/>'
             f'<path d="M206 206 L250 206" stroke="{sw}" stroke-width="28" stroke-linecap="round"/>'
             f'<rect x="256" y="146" width="41" height="64" rx="8" fill="#1E293B" stroke="#FFF7EC" stroke-width="3"/>'
             f'<rect x="262" y="154" width="29" height="46" rx="4" fill="#6BE3FF"/>'
             f'<circle cx="262" cy="208" r="16" fill="{piel}" {S}/>')
    return s.replace(viejo, '').replace('</svg>', brazo + '</svg>')


def render_pngs():
    c = 4
    P.render(lucia('feliz'), f'{IMG}/lucia.png', 800, c)
    P.render(jorge('preocupada'), f'{IMG}/jorge.png', 800, c)
    for n in ('Francisco_terno_azul', 'Abogada_terno_guinda', 'Abogado_terno_plomo'):
        P.oficial(n, f'{IMG}/{n}.png', 600, 3)
        im = Image.open(f'{IMG}/{n}.png'); im.crop(im.getbbox()).save(f'{IMG}/{n}_crop.png')
    subprocess.run(['cp', f'{H_}/logo_2x.png', f'{IMG}/logo_2x.png'], check=True)


def fuego(cx, cy, col, r=30, w=5):
    rayos = ''.join(f'<line x1="{cx}" y1="{cy}" x2="{cx + r * c:.1f}" y2="{cy + r * s:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
                    for c, s in [(1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7)])
    return rayos + f'<circle cx="{cx}" cy="{cy}" r="{r * .3:.0f}" fill="#FFFFFF"/>'


def noche(fuegos, w=474, h=450):
    """cielo de Año Nuevo en una plaza: edificios bajos con ventanas encendidas, faroles y piso de la plaza"""
    edif = ''
    for x, y, ww, c in [(0, 250, 110, '#24345E'), (116, 214, 96, '#2C3E6E'), (218, 262, 92, '#22325A'), (316, 226, 90, '#2B3D6B'), (412, 254, 70, '#24345E')]:
        edif += f'<rect x="{x}" y="{y}" width="{ww}" height="{330 - y}" fill="{c}"/>'
        edif += ''.join(f'<rect x="{xx}" y="{yy}" width="12" height="16" rx="2" fill="#FFD98A" opacity="{.9 if (xx * 3 + yy) % 5 else .3}"/>'
                        for xx in range(x + 12, x + ww - 16, 26) for yy in range(y + 16, 316, 36))
    fu = ''.join(fuego(*f) for f in fuegos)
    estrellas = ''.join(f'<circle cx="{x}" cy="{y}" r="2.5" fill="#FFFFFF" opacity=".8"/>' for x, y in [(40, 40), (170, 26), (300, 60), (430, 30), (250, 140), (90, 150)])
    return f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="ci" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A1633"/><stop offset="1" stop-color="#2A3F78"/></linearGradient>
<linearGradient id="pz" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5B6575"/><stop offset="1" stop-color="#454E5C"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#ci)"/>{estrellas}{fu}{edif}
<rect x="0" y="330" width="{w}" height="{h - 330}" fill="url(#pz)"/>
<rect x="0" y="326" width="{w}" height="8" fill="#C7CDD6"/>
{''.join(f'<rect x="{x}" y="{y}" width="60" height="4" rx="2" fill="#7A8494"/>' for x in range(-20, w, 90) for y in (370, 410))}
<ellipse cx="{w / 2}" cy="{h - 14}" rx="{w * .42}" ry="16" fill="#000" opacity=".18"/>
</svg>'''


# brazo del que roba: manga oscura horizontal que entra por el borde de la escena, con guante
def brazo_ladron(desde, x_mano, y, w=474):
    if desde == 'izq':
        return (f'<rect x="-30" y="{y - 17}" width="{x_mano + 30}" height="34" rx="16" fill="#2B2F36" stroke="#FFF7EC" stroke-width="3"/>'
                f'<rect x="-30" y="{y - 11}" width="{x_mano + 10}" height="6" rx="3" fill="#3A404A"/>'
                f'<circle cx="{x_mano + 4}" cy="{y}" r="19" fill="#1B1D22" stroke="#FFF7EC" stroke-width="3"/>')
    return (f'<rect x="{x_mano}" y="{y - 17}" width="{w - x_mano + 30}" height="34" rx="16" fill="#2B2F36" stroke="#FFF7EC" stroke-width="3"/>'
            f'<rect x="{x_mano + 20}" y="{y - 11}" width="{w - x_mano}" height="6" rx="3" fill="#3A404A"/>'
            f'<circle cx="{x_mano - 4}" cy="{y}" r="19" fill="#1B1D22" stroke="#FFF7EC" stroke-width="3"/>')


def char(cx, feet, h):
    w = h * 340 / 510; top = feet - 843.5 * h / 900
    return f'left:{cx - w / 2:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{h:.1f}px;'


def bandera(w=44):
    h = w * 2 / 3
    return (f'<span class="flag" style="width:{w}px;height:{h:.0f}px"><i style="background:#D91023"></i>'
            f'<i style="background:#fff"></i><i style="background:#D91023"></i></span>')


def html():
    # escena HURTO: Lucía (centro-derecha) mira los fuegos; su cartera cuelga a su lado; una mano entra por la izquierda y saca el celular
    hL = 400; feet = 436; cxL = 292
    # mano izquierda de Lucía (a la izquierda de la imagen): en el SVG (88, 330) → px
    hx = cxL - hL * 340 / 510 / 2 + (88 + 20) / 340 * (hL * 340 / 510)
    hy = feet - 843.5 * hL / 900 + (330 + 20) / 510 * hL
    bag = (f'<path d="M{hx + 2:.0f} {hy - 108:.0f} L{hx - 14:.0f} {hy - 30:.0f}" stroke="#5A2E1A" stroke-width="7" stroke-linecap="round"/>'
           f'<rect x="{hx - 92:.0f}" y="{hy - 34:.0f}" width="86" height="66" rx="14" fill="#B5652A" stroke="#FFF7EC" stroke-width="3"/>'
           f'<rect x="{hx - 92:.0f}" y="{hy - 34:.0f}" width="86" height="20" rx="8" fill="#93501F"/>'
           f'<circle cx="{hx - 49:.0f}" cy="{hy - 14:.0f}" r="5" fill="#F2C14E"/>')
    tel_l = (f'<rect x="{hx - 126:.0f}" y="{hy - 54:.0f}" width="26" height="46" rx="6" fill="#1E293B" stroke="#FFF7EC" stroke-width="3"/>'
             f'<rect x="{hx - 122:.0f}" y="{hy - 48:.0f}" width="18" height="32" rx="3" fill="#6BE3FF"/>')
    mano_l = brazo_ladron('izq', int(hx - 148), int(hy - 31))
    sigilo = ''.join(f'<rect x="{hx - 260 + 22 * k:.0f}" y="{hy - 31 + d:.0f}" width="46" height="5" rx="2.5" fill="#FFFFFF" opacity=".55"/>' for k, d in ((0, -34), (1, 30), (2, -30)))
    escenaH = f'''<div class="esc">{noche([(70, 70, '#FFD24A', 34), (180, 120, '#FF6B9A', 26), (400, 80, '#6BE3FF', 30)])}
<img src="{IMG}/lucia.png" style="position:absolute;{char(cxL, feet, hL)}">
<svg class="ov" width="474" height="450" viewBox="0 0 474 450">{bag}{tel_l}{mano_l}</svg>
<div class="nom" style="left:368px;top:236px">Lucía</div></div>'''

    # escena ROBO: Jorge (izquierda) entrega el celular con el brazo extendido; una mano entra por la derecha; amenaza en un globo
    hJ = 400; cxJ = 164
    wJ = hJ * 340 / 510
    tx = cxJ - wJ / 2 + (297 + 20) / 340 * wJ          # borde derecho del celular
    ty = feet - 843.5 * hJ / 900 + (172 + 20) / 510 * hJ
    mano_r = brazo_ladron('der', int(tx + 20), int(ty))
    escenaR = f'''<div class="esc">{noche([(60, 64, '#FF6B9A', 30), (150, 140, '#FFD24A', 24)])}
<img src="{IMG}/jorge.png" style="position:absolute;{char(cxJ, feet, hJ)}">
<svg class="ov" width="474" height="450" viewBox="0 0 474 450">{mano_r}</svg>
<div class="amenaza">«¡Dame el celular<br>o te hago daño!»<i></i></div>
<div class="nom" style="left:6px;top:236px;font-size:22px">Jorge</div></div>'''

    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Poppins;font-weight:400;src:url(file:///usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf)}}
@font-face{{font-family:Poppins;font-weight:500;src:url(file:///usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf)}}
@font-face{{font-family:Poppins;font-weight:700;src:url(file:///usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf)}}
@font-face{{font-family:InterBlack;src:url(file:///usr/share/fonts/opentype/inter/InterDisplay-Black.otf)}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;background:#0B1730}}
#p{{position:absolute;left:0;top:0;width:1080px;height:1350px;overflow:hidden;background:#0B1730;font-family:Poppins;color:#fff}}
.h1{{position:absolute;left:0;top:26px;width:1080px;text-align:center;font-weight:700;font-size:44px;line-height:1.1;white-space:nowrap}}
.h1 b{{color:#FFD24A}}
.h2{{position:absolute;left:0;top:88px;width:1080px;text-align:center;font-weight:500;font-size:30px;color:#C9D6E8}}
.mitad{{position:absolute;top:146px;width:510px;height:888px;border-radius:30px;overflow:hidden;border:4px solid #C9A04099}}
.izq{{left:22px;background:linear-gradient(#FFF3DD,#F6DFC0)}} .der{{left:548px;background:linear-gradient(#FFE3E1,#F7C9C6)}}
.term{{position:absolute;left:0;top:16px;width:100%;text-align:center;font-family:InterBlack;font-size:92px;line-height:1;color:#0F1D3A}}
.cin{{position:absolute;left:18px;top:124px;width:466px;padding:10px 8px;border-radius:18px;background:#FFD24A;color:#0F1D3A;text-align:center;font-weight:700;font-size:31px;line-height:1.16;box-shadow:0 10px 20px #0003}}
.cin b{{color:#C8453B}}
.esc{{position:absolute;left:14px;top:232px;width:474px;height:450px;border-radius:22px;overflow:hidden;box-shadow:0 10px 24px #0004}}
.esc>svg,.esc .ov{{position:absolute;left:0;top:0}}
.amenaza{{position:absolute;left:192px;top:14px;width:254px;padding:10px 6px;background:#fff;border-radius:22px;color:#C8453B;font-weight:700;font-size:23px;line-height:1.18;text-align:center;box-shadow:0 8px 18px #0006;border:3px solid #C8453B;white-space:nowrap}}
.amenaza i{{position:absolute;right:-22px;top:46px;width:0;height:0;border-top:14px solid transparent;border-bottom:14px solid transparent;border-left:24px solid #C8453B}}
.nom{{position:absolute;padding:3px 14px;border-radius:12px;background:#FFD24A;color:#0F1D3A;font-weight:700;font-size:24px;box-shadow:0 4px 10px #0006}}
.pena{{position:absolute;left:14px;top:694px;width:474px;height:136px;border-radius:20px;background:#0F1D3A;border:4px solid #FFD24A;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 10px 22px #0005}}
.pena small{{font-weight:700;font-size:21px;color:#C9D6E8;letter-spacing:1px}}
.pena b{{font-family:InterBlack;font-size:56px;line-height:1.02;color:#FFD24A}}
.pena span{{font-weight:500;font-size:22px;color:#fff;margin-top:2px}}
.ref2{{position:absolute;left:0;bottom:14px;width:100%;text-align:center;font-size:22px;font-weight:500;color:#0F1D3ACC}}
.vs{{position:absolute;left:482px;top:510px;width:116px;height:116px;border-radius:50%;background:#0F1D3A;border:6px solid #FFD24A;display:flex;align-items:center;justify-content:center;font-family:InterBlack;font-size:44px;color:#FFD24A;z-index:5;box-shadow:0 10px 26px #0009}}
.placa2{{position:absolute;left:22px;top:1074px;width:1036px;height:254px;background:#fff;border-radius:26px;border:5px solid #C9A040;display:flex;align-items:center;gap:14px;padding:0 22px;color:#0F1D3A}}
.placa2 img.lg{{width:250px;flex:none}}.eq{{display:flex;align-items:flex-end;gap:8px;flex:none;height:196px}}.eq img{{height:186px;width:auto}}
.pd{{display:flex;flex-direction:column;gap:4px}}.pd .n{{font-weight:700;font-size:25px;white-space:nowrap}}.pd .w{{font-family:InterBlack;font-size:37px;color:#0F1D3A;white-space:nowrap}}.pd .w span{{color:#1A9E4B}}
.pd .m{{font-weight:500;font-size:23px}}.pd .pe{{font-weight:700;font-size:24px;display:flex;align-items:center;gap:10px;white-space:nowrap}}
.flag{{display:inline-flex;align-items:stretch;border-radius:3px;overflow:hidden;box-shadow:0 0 0 2px #0F1D3A66;vertical-align:middle}}.flag i{{flex:1;display:block}}
.ilu{{position:absolute;left:0;top:1037px;width:1080px;text-align:center;font-size:23px;color:#C9D6E8;font-weight:500}}
</style></head><body><div id="p">
<div class="h1">¿Te quitaron el celular <b>en Año Nuevo?</b></div>
<div class="h2">No es lo mismo: ¿hurto o robo?</div>
<div class="mitad izq">
  <div class="term">HURTO</div>
  <div class="cin">Te lo sacan <b>SIN</b> violencia<br>ni amenaza</div>
  {escenaH}
  <div class="pena"><small>PENA: HURTO DE NOCHE</small><b>3 a 6 años</b><span>Sin agravantes: 1 a 3 años</span></div>
  <div class="ref2">Arts. 185 y 186 del Código Penal</div>
</div>
<div class="mitad der">
  <div class="term">ROBO</div>
  <div class="cin">Te lo quitan <b>CON</b> violencia<br>o amenaza</div>
  {escenaR}
  <div class="pena"><small>PENA: ROBO DE CELULAR</small><b>12 a 20 años</b><span>Sin agravantes: 3 a 8 años</span></div>
  <div class="ref2">Arts. 188 y 189 (inc. 9) del Código Penal</div>
</div>
<div class="vs">VS</div>
<div class="ilu">Historia ilustrativa · Información general; cada caso requiere evaluación</div>
<div class="placa2"><img class="lg" src="{IMG}/logo_2x.png"><div class="eq"><img src="{IMG}/Abogada_terno_guinda_crop.png"><img src="{IMG}/Francisco_terno_azul_crop.png"><img src="{IMG}/Abogado_terno_plomo_crop.png"></div><div class="pd"><div class="n">Abog. Francisco Aspillaga Muñoz</div>
<div class="w"><span>WhatsApp</span> 942&nbsp;437&nbsp;464</div><div class="m">aspillagayasociados@gmail.com</div>
<div class="pe">Atendemos en todo el Perú {bandera(44)}</div></div></div>
</div></body></html>'''


if __name__ == '__main__':
    if '--sin-assets' not in sys.argv:
        render_pngs()
    out = f'{OUT}/imagen.html'
    open(out, 'w').write(html())
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=1)
        pg.goto(f'file://{out}'); pg.wait_for_timeout(900)
        pg.screenshot(path=f'{OUT}/imagen.png', type='png')
        b.close()
    im = Image.open(f'{OUT}/imagen.png').convert('RGB')
    im.save(f'{OUT}/imagen.jpg', quality=95)
    # versión TikTok 3:4 (1080 x 1440): la imagen completa reducida, centrada y lejos de la barra de búsqueda y de los botones
    tk = Image.new('RGB', (1080, 1440), (11, 23, 48))
    tk.paste(im.resize((900, 1125), Image.LANCZOS), (20, 165))
    tk.save(f'{OUT}/imagen_tiktok.jpg', quality=95)
    print('ok', OUT)

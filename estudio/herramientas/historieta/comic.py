"""Historieta de 4 viñetas del Estudio (HTML + Playwright), 1080 x 1350, y su versión 3:4 para TikTok.
Martes 29-dic-2026: «Le presté S/ 5 000… y ahora no me paga» (civil: mutuo sin contrato escrito).
Uso: python3 comic.py [salida_sin_extension]
"""
import os, sys, json
BASE = os.path.dirname(os.path.abspath(__file__))
IMG = f'{BASE}/img'   # generar antes con: python3 assets_hist.py img
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{BASE}/historieta'

NAVY = '#0F1D3A'; ORO = '#C9A040'; ORO2 = '#F2C14E'

def char(png, cx, feet, h, z=5, extra=''):
    w = h * 2 / 3; top = feet - 843.5 * h / 900
    return f'<img class="ch" src="{IMG}/{png}" style="left:{cx - w / 2:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{h:.1f}px;z-index:{z};{extra}">'

def bandera(w=34):
    h = round(w * 2 / 3)
    return (f'<span class="flag" style="width:{w}px;height:{h}px"><i style="background:#D91023"></i>'
            f'<i style="background:#fff"></i><i style="background:#D91023"></i></span>')

def burbuja(x, y, w, texto, tx, ty, fs=24, cls=''):
    """globo con cola dibujada (SVG) que apunta a (tx, ty), en coordenadas de la viñeta"""
    return (f'<div class="bub {cls}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{fs}px" data-tx="{tx}" data-ty="{ty}">{texto}</div>')

FLECHA_ABAJO = '<svg viewBox="0 0 30 36" width="24" height="30"><path d="M15 3v24" stroke="#0F1D3A" stroke-width="5" stroke-linecap="round"/><path d="M5 19l10 12 10-12" stroke="#0F1D3A" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CHECK = '<svg viewBox="0 0 40 40" width="26" height="26"><circle cx="20" cy="20" r="19" fill="#22A559"/><path d="M11 21l6 6 12-13" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def panel(n, x, y, bg, inner, bgpos='center bottom', tint=''):
    t = f'<div class="tint" style="background:{tint}"></div>' if tint else ''
    return f'''<div class="pan" style="left:{x}px;top:{y}px">
<div class="bg" style="background-image:url('{IMG}/{bg}');background-position:{bgpos}"></div>{t}
<div class="luz"></div>
{inner}
<div class="num">{n}</div>
<svg class="tails" width="530" height="621"></svg>
</div>'''

def construir(titulo_blanco, titulo_oro):
    p1 = (f'<div class="cap">Le prestó S/&nbsp;5&nbsp;000<br>a su compadre</div>'
          f'<div class="recibo" style="left:14px;top:118px;width:236px"><div class="rh">{CHECK}<span>Transferencia<br>exitosa</span></div>'
          f'<div class="rm">S/&nbsp;5&nbsp;000</div><div class="rp">Para: Compadre</div></div>'
          + burbuja(268, 122, 248, '¡Te lo devuelvo en dos meses, compadre!', 388, 300)
          + char('el_feliz.png', 135, 604, 380) + char('compadre_feliz.png', 392, 604, 380))
    p2 = ('<div class="cap">Seis meses<br>después…</div>'
          '<div class="tel" style="left:238px;top:96px"><div class="telh"><i></i><b>Compadre</b></div>'
          '<div class="dia">HACE 6 MESES</div>'
          '<div class="msg el gris">¡Gracias, compadre! Te lo devuelvo en dos meses.</div>'
          '<div class="dia">HOY</div>'
          '<div class="msg yo">Compadre, ya pasaron seis meses. ¿Y mi plata?</div>'
          '<div class="msg el">¿Qué préstamo? ¿Dónde está el papel?</div></div>'
          + char('el_triste.png', 122, 606, 392))
    p3 = ('<div class="cap">Buscó ayuda<br>en el Estudio</div>'
          f'<div class="letrero" style="left:12px;top:116px;width:246px"><img src="{IMG}/logo_2x.png"><div>Abog. Francisco<br>Aspillaga Muñoz</div></div>'
          + burbuja(270, 96, 248, 'Tus transferencias y chats pueden servir como prueba.', 326, 312, fs=23)
          + char('el_preocupada.png', 70, 510, 252) + char('Abogada_terno_guinda.png', 196, 510, 252)
          + char('Francisco_terno_azul.png', 322, 510, 252, z=6) + char('Abogado_terno_plomo.png', 450, 510, 252)
          + f'<div class="placa"><div class="pw">WhatsApp 942&nbsp;437&nbsp;464</div><div class="pm">aspillagayasociados@gmail.com</div>'
            f'<div class="pp">Atendemos en todo el Perú {bandera(30)}</div></div>')
    p4 = ('<div class="cap">Firmaron un acuerdo</div>'
          '<div class="ilus">Historia ilustrativa</div>'
          f'<div class="acta" style="left:136px;top:112px;width:378px"><div class="ah">ACTA DE CONCILIACIÓN</div>'
          f'<div class="aa">{CHECK}<span>Pagará en 5 cuotas</span></div><div class="af"><i></i><i></i></div></div>'
          + char('el_feliz.png', 100, 540, 326) + char('conciliador.png', 265, 540, 326) + char('compadre_neutro.png', 430, 540, 326)
          + f'<div class="leer"><span>Lee la historia completa</span>{FLECHA_ABAJO}</div>')
    css = open(f'{BASE}/comic.css').read()
    html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div id="lienzo">
<div class="titulo"><span id="tt">«{titulo_blanco} <em>{titulo_oro}</em>»</span></div>
{panel(1, 5, 93, 'bg_casa.png', p1)}
{panel(2, 545, 93, 'bg_casa.png', p2, tint='linear-gradient(180deg, rgba(25,35,85,.42), rgba(25,35,85,.22))')}
{panel(3, 5, 724, 'bg_estudio.png', p3, bgpos='35% bottom')}
{panel(4, 545, 724, 'bg_oficina.png', p4, bgpos='center bottom')}
</div>
<script>
// colas de los globos: triángulo desde el borde inferior del globo hacia la cabeza
document.querySelectorAll('.pan').forEach(p => {{
  const svg = p.querySelector('svg.tails');
  p.querySelectorAll('.bub').forEach(b => {{
    const x = b.offsetLeft, y = b.offsetTop, w = b.offsetWidth, h = b.offsetHeight;
    const tx = +b.dataset.tx, ty = +b.dataset.ty;
    const bx = Math.min(Math.max(tx, x + 40), x + w - 40);
    const by = y + h - 3;
    const pts = `${{bx - 16}},${{by}} ${{bx + 16}},${{by}} ${{tx}},${{ty}}`;
    svg.insertAdjacentHTML('beforeend', `<polygon points="${{pts}}" fill="#fff" stroke="#0F1D3A" stroke-width="3" stroke-linejoin="round"/>`
      + `<polygon points="${{bx - 13}},${{by - 2}} ${{bx + 13}},${{by - 2}} ${{tx}},${{ty - 6}}" fill="#fff"/>`);
  }});
}});
// el título cabe en una línea
const tt = document.getElementById('tt'); let fs = 48;
while (tt.offsetWidth > 1036 && fs > 30) {{ fs -= 1; tt.style.fontSize = fs + 'px'; }}
</script></body></html>'''
    open(f'{BASE}/comic.html', 'w').write(html)

def capturar(salida, ancho=1080, alto=1350, pagina='comic.html'):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': ancho, 'height': alto}, device_scale_factor=1)
        pg.goto(f'file://{BASE}/{pagina}'); pg.wait_for_timeout(500); pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(300)
        pg.screenshot(path=salida, type='jpeg', quality=95)
        b.close()

if __name__ == '__main__':
    construir('Le presté S/&nbsp;5&nbsp;000…', 'y ahora no me paga')
    capturar(OUT + '.jpg')
    print('ok', OUT + '.jpg')

def tiktok(src_jpg, salida, etiqueta='Historia ilustrativa · Civil'):
    """3:4 (1080 x 1440): la historieta reducida a 880 px de ancho, centrada en x ≈ 470,
    libre de la barra de búsqueda (y < 160) y de los botones de la derecha (x > 940)."""
    html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1440px;overflow:hidden;font-family:Poppins,sans-serif;
background:radial-gradient(ellipse at 45% 10%,#1D3366 0%,#0F1D3A 55%,#0A1430 100%)}}
img{{position:absolute;left:30px;top:176px;width:880px;height:1100px;border-radius:12px;box-shadow:0 10px 30px rgba(0,0,0,.5)}}
.et{{position:absolute;left:30px;width:880px;top:1296px;text-align:center;color:#fff;font-weight:700;font-size:34px}}
.et b{{color:#F2C14E}}</style></head><body><img src="{src_jpg}"><div class="et">{etiqueta}</div></body></html>'''
    open(f'{BASE}/tiktok.html', 'w').write(html)
    capturar(salida, 1080, 1440, 'tiktok.html')

"""Carrusel de 6 fotos del Estudio (historia legal), 1080 x 1350, y su versión 3:4 (1080 x 1440) para TikTok.
Martes 29-dic-2026: «Eres eventual: no te toca nada» (laboral: trabajo sin contrato ni planilla).
Uso: python3 assets_carr.py img && python3 carrusel.py <carpeta_salida> <prefijo>
"""
import os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
IMG = f'{BASE}/img'
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{BASE}/salida'
PRE = sys.argv[2] if len(sys.argv) > 2 else 'carrusel'
os.makedirs(OUT, exist_ok=True)
N = 7

def char(png, cx, feet, h, z=5, extra=''):
    w = h * 2 / 3; top = feet - 843.5 * h / 900
    return f'<img class="ch" src="{IMG}/{png}" style="left:{cx - w / 2:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{h:.1f}px;z-index:{z};{extra}">'

def bandera(w=40):
    h = round(w * 2 / 3)
    return (f'<span class="flag" style="width:{w}px;height:{h}px"><i style="background:#D91023"></i>'
            f'<i style="background:#fff"></i><i style="background:#D91023"></i></span>')

def globo(x, y, w, texto, tx, ty, fs=30, cls=''):
    return f'<div class="bub {cls}" style="left:{x}px;top:{y}px;width:{w}px;font-size:{fs}px" data-tx="{tx}" data-ty="{ty}">{texto}</div>'

CHECK = '<svg viewBox="0 0 40 40" width="40" height="40"><circle cx="20" cy="20" r="19" fill="#22A559"/><path d="M11 21l6 6 12-13" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
FLECHA = '<svg viewBox="0 0 64 30" width="46" height="22"><path d="M4 15h46" stroke="#0F1D3A" stroke-width="6" stroke-linecap="round"/><path d="M40 4l16 11-16 11" stroke="#0F1D3A" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
WAICO = '<svg viewBox="0 0 64 64" width="{s}" height="{s}"><circle cx="32" cy="32" r="30" fill="#fff"/><path fill="#25D366" d="M32 12a20 20 0 0 0-17.3 30l-2.7 9.8 10-2.6A20 20 0 1 0 32 12zm0 36.4a16.3 16.3 0 0 1-8.3-2.3l-.6-.4-6 1.6 1.6-5.8-.4-.6A16.4 16.4 0 1 1 32 48.4zm9-12.2c-.5-.2-2.9-1.4-3.3-1.6s-.8-.2-1.1.2-1.3 1.6-1.5 2-.6.3-1.1.1a13.4 13.4 0 0 1-6.6-5.8c-.5-.9.5-.8 1.4-2.6a.9.9 0 0 0 0-.8c0-.2-1.1-2.6-1.5-3.6s-.8-.8-1.1-.8h-1a1.8 1.8 0 0 0-1.3.6 5.5 5.5 0 0 0-1.7 4.1 9.6 9.6 0 0 0 2 5.1 21.9 21.9 0 0 0 8.4 7.4c3.1 1.3 4.3 1.4 5.9 1.2a5 5 0 0 0 3.3-2.3 4.1 4.1 0 0 0 .3-2.3c-.1-.2-.4-.3-.9-.5z"/></svg>'
ICO = {
 'chaqueta': '<svg viewBox="0 0 60 60" width="64" height="64"><path d="M20 6l10 6 10-6 14 8-5 14h-5v26H16V28h-5L6 14z" fill="#FBFBF6" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><path d="M26 12l4 10 4-10" fill="none" stroke="#0F1D3A" stroke-width="3"/><g fill="#0F1D3A"><circle cx="25" cy="32" r="2.6"/><circle cx="35" cy="32" r="2.6"/><circle cx="25" cy="42" r="2.6"/><circle cx="35" cy="42" r="2.6"/></g></svg>',
 'alerta': '<svg viewBox="0 0 60 60" width="84" height="84"><path d="M30 5L57 53H3z" fill="#C8453B" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><path d="M30 21v16" stroke="#fff" stroke-width="6" stroke-linecap="round"/><circle cx="30" cy="45" r="3.6" fill="#fff"/></svg>',
 'tienda': '<svg viewBox="0 0 60 60" width="84" height="84"><path d="M6 22l6-14h36l6 14z" fill="#2A9D8F" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="10" y="22" width="40" height="32" fill="#FFF7EC" stroke="#0F1D3A" stroke-width="4"/><rect x="24" y="34" width="12" height="20" fill="#C9902F" stroke="#0F1D3A" stroke-width="3"/></svg>',
 'marcador': '<svg viewBox="0 0 40 40" width="32" height="32"><path d="M10 4h20v32l-10-8-10 8z" fill="#C9A040" stroke="#0F1D3A" stroke-width="3" stroke-linejoin="round"/></svg>',
 'avion': '<svg viewBox="0 0 40 40" width="32" height="32"><path d="M4 18L36 4 28 36 19 24z" fill="#5BA4E6" stroke="#0F1D3A" stroke-width="3" stroke-linejoin="round"/><path d="M19 24L36 4" stroke="#0F1D3A" stroke-width="3"/></svg>',
 'flecha': '<svg viewBox="0 0 40 40" width="32" height="32"><circle cx="20" cy="20" r="17" fill="#22A559" stroke="#0F1D3A" stroke-width="3"/><path d="M12 20h14M21 13l7 7-7 7" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
 'reloj': '<svg viewBox="0 0 60 60" width="64" height="64"><circle cx="30" cy="30" r="26" fill="#fff" stroke="#0F1D3A" stroke-width="5"/><path d="M30 30V14M30 30l11 7" stroke="#C8453B" stroke-width="5" stroke-linecap="round"/><circle cx="30" cy="30" r="3.5" fill="#0F1D3A"/></svg>',
 'mandil': '<svg viewBox="0 0 60 60" width="64" height="64"><path d="M20 6h20v10l10 4-4 34H14l-4-34 10-4z" fill="#C8453B" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><rect x="22" y="30" width="16" height="12" rx="2" fill="#A8362E" stroke="#0F1D3A" stroke-width="3"/></svg>',
 'celu': '<svg viewBox="0 0 60 60" width="64" height="64"><rect x="15" y="4" width="30" height="52" rx="6" fill="#0F1D3A"/><rect x="19" y="10" width="22" height="36" rx="2" fill="#7FD6A0"/><path d="M24 29l5 5 8-10" stroke="#0F1D3A" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="30" cy="51" r="2.5" fill="#fff"/></svg>',
 'reloj_arena': '<svg viewBox="0 0 60 60" width="70" height="70"><path d="M14 6h32M14 54h32" stroke="#0F1D3A" stroke-width="5" stroke-linecap="round"/><path d="M18 8c0 14 24 14 24 22S18 38 18 52h24c0-14-24-14-24-22S42 22 42 8z" fill="#FFE7A3" stroke="#0F1D3A" stroke-width="4" stroke-linejoin="round"/><path d="M22 50c2-8 14-8 16 0z" fill="#C9A040"/></svg>',
}

def ficha(ico, texto):
    return f'<div class="ficha">{ICO[ico]}<span>{texto}</span></div>'

def caja(ico, texto, y, color):
    return f'<div class="caja" style="top:{y}px;border-left-color:{color}">{ICO[ico]}<div>{texto}</div></div>'

def paso(n, texto, y):
    return f'<div class="paso" style="top:{y}px"><div class="pn">{n}</div><div class="pt">{texto}</div></div>'

def desliza(pos=''):
    st = {'centro': 'right:auto;left:50%;transform:translateX(-50%)', 'izq': 'right:auto;left:24px'}.get(pos, '')
    return f'<div class="desliza" style="{st}">Desliza {FLECHA}</div>'

PIE = f'''<div class="pie"><div class="lg"><img src="{IMG}/logo_2x.png"></div>
<div class="pd"><div class="n">Abog. Francisco Aspillaga Muñoz</div>
<div class="w">{WAICO.format(s=44)}<span>WhatsApp 942&nbsp;437&nbsp;464</span></div>
<div class="m">aspillagayasociados@gmail.com</div>
<div class="pe">Atendemos en todo el Perú {bandera(40)}</div></div></div>'''

def lamina(i, titulo, escena, fondo='bg_cocina.png', bgpos='center bottom', velo=''):
    v = f'<div class="velo" style="background:{velo}"></div>' if velo else ''
    bg = f'<div class="bg" style="background-image:url(\'{IMG}/{fondo}\');background-position:{bgpos}"></div>' if fondo else ''
    return f'''<div class="chip">HISTORIA ILUSTRATIVA · LABORAL</div><div class="cnt">{i}/{N}</div>
<div class="tit"><span>{titulo}</span></div>
<div class="esc">{bg}{v}<div class="luz"></div>{escena}<svg class="colas" width="1000" height="900"></svg></div>
{PIE}'''

def laminas():
    L = []
    # 1. portada
    L.append(lamina(1, '«Eres eventual:<br><em>no te toca nada»</em>',
        '<div class="cap">2 años en esta cocina,<br>sin contrato ni planilla</div>'
        + char('elena_preocupada.png', 300, 874, 600) + char('dueno.png', 690, 874, 620)
        + globo(40, 236, 236, '¿Y ahora<br>qué hago?', 262, 410, fs=30, cls='nube') + desliza(),
        fondo='bg_cocina_limpia.png'))
    # 2. el problema
    L.append(lamina(2, 'Elena lleva <em>2 años</em><br>en un restaurante',
        char('elena_feliz.png', 250, 874, 600)
        + '<div class="fichas">' + ficha('reloj', 'Horario fijo:<br>de 8 a. m. a 5 p. m.') + ficha('chaqueta', 'Uniforme<br>del local')
        + ficha('celu', 'Pago cada semana<br>por Yape') + '<div class="cinta">Pero nunca firmó contrato ni estuvo en planilla.</div></div>'
        + desliza(), fondo='bg_cocina_limpia.png'))
    # 3. el giro (otra escena: el salón)
    L.append(lamina(3, 'Pidió estar en planilla…<br><em>y le dijeron esto</em>',
        char('elena_triste.png', 248, 874, 600) + char('dueno.png', 652, 874, 620)
        + globo(380, 30, 568, 'Eres eventual. No te toca<br>ni CTS, ni gratificación,<br>ni vacaciones.', 630, 372, fs=34)
        + globo(22, 168, 290, '¿Dos años…<br>y nada?', 222, 404, fs=32, cls='nube') + desliza(),
        fondo='bg_salon.png'))
    # 4. la ley
    doc = ('<div class="doc"><div class="dh">LA LEY TE PROTEGE</div>'
           '<div class="dr">Trabajas tú</div><div class="mas">+</div>'
           '<div class="dr">Te pagan</div><div class="mas">+</div>'
           '<div class="dr">Cumples órdenes<br>de tu jefe</div><div class="mas">=</div>'
           '<div class="dok">Se presume un contrato<br>de trabajo a plazo<br><b>indeterminado</b></div>'
           '<div class="daun">aunque no hayas<br>firmado nada</div>'
           '<div class="dl">salvo prueba en contrario<br>Art. 4 del TUO del D.&nbsp;Leg.&nbsp;728<br>Art. 23.2 de la Ley 29497</div></div>')
    L.append(lamina(4, 'Pero la ley<br><em>dice otra cosa</em>',
        char('Abogada_terno_guinda.png', 156, 874, 560) + char('elena_neutro.png', 846, 874, 560) + doc + desliza('centro'),
        fondo='bg_estudio_limpio.png', bgpos='30% bottom'))
    # 5. qué hizo
    tel = ('<div class="tel"><div class="telh"><i></i><b>Jefe</b></div>'
           '<div class="msg el">Elena, mañana entras a las 8.</div>'
           '<div class="msg yo">Ok, jefe.</div>'
           '<div class="pago">' + CHECK + '<div><b>Pago recibido</b><span>Semanal · Yape</span></div></div>'
           f'<div class="foto"><div class="fi"><img src="{IMG}/elena_feliz.png"></div><span>Foto con uniforme</span></div></div>')
    L.append(lamina(5, 'Lo que Elena hizo<br><em>(y tú puedes hacer)</em>',
        paso(1, 'Guardó sus pruebas: chats, pagos por Yape, fotos con uniforme y testigos.', 30)
        + paso(2, 'Denunció ante la Sunafil (o, si es microempresa, ante la Gerencia o Dirección Regional de Trabajo), con reserva de identidad.', 258)
        + paso(3, 'Reclamó sus beneficios: CTS, gratificaciones y vacaciones.', 486)
        + tel + desliza(), fondo='', velo='radial-gradient(ellipse at 50% 0%, #FFFFFF 0%, #F6EFE2 70%, #EFE4D0 100%)'))
    # 6. plazos y reglas
    L.append(lamina(6, 'Antes de reclamar,<br><em>ojo con esto</em>',
        '<div class="cajas"></div>'
        + caja('reloj_arena', '<b>Beneficios: 4 años</b> para reclamarlos, desde el día siguiente en que termina la relación laboral (Ley&nbsp;27321).', 24, '#C9A040')
        + caja('alerta', '<b>Si te despiden: solo 30 días hábiles</b> para demandar por el despido (art.&nbsp;36 del TUO del D.&nbsp;Leg.&nbsp;728, según la Corte Suprema).', 284, '#C8453B')
        + caja('tienda', '<b>Microempresa en el Remype:</b> sin CTS ni gratificaciones, pero con 15 días de vacaciones. Si no está inscrita, rige el régimen general.', 544, '#2A9D8F')
        + char('Abogado_terno_plomo.png', 852, 874, 540) + desliza('izq'),
        fondo='bg_estudio_limpio.png', bgpos='70% bottom'))
    # 7. cierre
    L.append(lamina(7, 'Elena ya reclamó.<br><em>¿Y tú?</em>',
        '<div class="est">En el Estudio Jurídico <b>Aspillaga &amp; Asociados</b><br>te ayudamos a reclamar lo que te corresponde.</div>'
        + '<div class="foco"></div>'
        + char('Abogada_terno_guinda.png', 270, 640, 420) + char('Francisco_terno_azul.png', 500, 640, 420, z=6) + char('Abogado_terno_plomo.png', 730, 640, 420)
        + f'<div class="chips"><div class="chp">{ICO["marcador"]}Guárdalo</div><div class="chp">{ICO["avion"]}Envíaselo a quien lo necesita</div><div class="chp">{ICO["flecha"]}Síguenos</div></div>'
        + f'<div class="wa">{WAICO.format(s=58)}<span>WhatsApp 942&nbsp;437&nbsp;464</span></div>'
        + '<div class="nota">Historia ilustrativa.<br>Información general; cada caso requiere evaluación.</div>',
        fondo='bg_estudio_limpio.png', bgpos='40% bottom'))
    return L

CSS = open(f'{BASE}/carrusel.css').read()
JS = r'''
document.querySelectorAll('.esc').forEach(p => {
  const svg = p.querySelector('svg.colas');
  p.querySelectorAll('.bub').forEach(b => {
    const x = b.offsetLeft, y = b.offsetTop, w = b.offsetWidth, h = b.offsetHeight;
    const tx = +b.dataset.tx, ty = +b.dataset.ty;
    if (b.classList.contains('nube')) {
      const sx = Math.min(Math.max(tx, x + 40), x + w - 40), sy = y + h;
      [[.30, 13], [.58, 10], [.82, 7]].forEach(([k, r]) => {
        const cx = sx + (tx - sx) * k, cy = sy + (ty - sy) * k;
        svg.insertAdjacentHTML('beforeend', `<circle cx="${cx}" cy="${cy}" r="${r}" fill="#fff" stroke="#0F1D3A" stroke-width="3"/>`);
      });
      return;
    }
    const bx = Math.min(Math.max(tx, x + 50), x + w - 50), by = y + h - 3;
    svg.insertAdjacentHTML('beforeend', `<polygon points="${bx - 20},${by} ${bx + 20},${by} ${tx},${ty}" fill="#fff" stroke="#0F1D3A" stroke-width="3" stroke-linejoin="round"/>`
      + `<polygon points="${bx - 16},${by - 3} ${bx + 16},${by - 3} ${tx},${ty - 7}" fill="#fff"/>`);
  });
});
'''

def pagina(cuerpo, ancho=1080, alto=1350, tk=False):
    extra = '.cnt,.desliza{display:none!important}' if tk else ''
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{extra}</style></head><body style="width:{ancho}px;height:{alto}px">
<div id="lienzo">{cuerpo}</div><script>{JS}</script></body></html>'''

def capturar(paginas, salidas, ancho, alto):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': ancho, 'height': alto}, device_scale_factor=1)
        for html_, out in zip(paginas, salidas):
            f = f'{BASE}/_tmp.html'; open(f, 'w').write(html_)
            pg.goto(f'file://{f}'); pg.wait_for_timeout(350); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)
            pg.screenshot(path=out, type='jpeg', quality=94)
        b.close()

def tiktok_html(src, i):
    et = f'{i}/{N} · Desliza →' if i < N else f'{i}/{N} · Escríbenos por WhatsApp'
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1440px;overflow:hidden;font-family:Poppins,sans-serif;
background:radial-gradient(ellipse at 45% 10%,#1D3366 0%,#0F1D3A 55%,#0A1430 100%)}}
img{{position:absolute;left:30px;top:176px;width:880px;height:1100px;border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.5)}}
.et{{position:absolute;left:30px;top:1292px;color:#fff;font-weight:700;font-size:32px}}</style></head>
<body><img src="file://{src}"></body></html>'''

if __name__ == '__main__':
    L = laminas()
    sal = [f'{OUT}/{PRE}_{i + 1}.jpg' for i in range(N)]
    capturar([pagina(c) for c in L], sal, 1080, 1350)
    base_tk = [f'{OUT}/_tk_{i + 1}.jpg' for i in range(N)]
    capturar([pagina(c, tk=True) for c in L], base_tk, 1080, 1350)
    tk = [f'{OUT}/{PRE}_{i + 1}_tiktok.jpg' for i in range(N)]
    capturar([tiktok_html(s, i + 1) for i, s in enumerate(base_tk)], tk, 1080, 1440)
    for f in base_tk: os.remove(f)
    print('\n'.join(sal + tk))

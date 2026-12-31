"""Portada del reel 1 del 31-dic-2026 (feriado del 1 de enero; antes: reel 3 del 30-dic, hábeas corpus) (1080 x 1920): primer fotograma y cover de Instagram.
Plantilla del Estudio (logo, materia, titular de ≤ 8 palabras, WhatsApp, correo y bandera después de «Perú»)
con los personajes del drama 2D (mismo estilo del video)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
import drama_svg as DS
from playwright.sync_api import sync_playwright

IMG = B.IMG
px, py = DS.mano('d', -26)
ke = DS.persona_svg('pke', 'kevin', 'triste', bd=-26, bi=-8, delante=DS.papel_trato(px + 4, py - 64, 1.25, firmado=False, titulo='BOLETA', fs=15), mira=(-6, 6))
je = DS.persona_svg('pje', 'jefe', 'picaro', bd=8, bi=-14, mira=(8, 0))
html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{B.CSS}
#p{{position:absolute;inset:0;width:1080px;height:1920px;overflow:hidden;background:#0B1730;font-family:Poppins;color:#fff}}
.bgb{{position:absolute;left:-60px;top:-40px;width:1200px;height:2000px;background:url({IMG}/bg_pol31.png) center/cover;filter:blur(10px) brightness(.5) saturate(1.1)}}
.ov{{position:absolute;inset:0;background:linear-gradient(#0B1730 0%,#0B1730E0 14%,#0F1D3A80 42%,#0F1D3A99 70%,#0B1730 92%)}}
.g{{position:absolute;left:0;top:292px;width:1080px;text-align:center;font-weight:700;font-size:52px;letter-spacing:3px;color:#FFD24A}}
.lc{{position:absolute;left:250px;top:364px;width:580px;height:166px;background:#fff;border-radius:22px;border:5px solid #C9A040;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;box-shadow:0 14px 34px #0009}}
.lc img{{width:400px}}.lc div{{font-weight:700;font-size:27px;color:#0F1D3A}}
.tag{{position:absolute;left:0;top:552px;width:1080px;text-align:center}}.tag span{{background:#FFD24A;color:#0F1D3A;font-weight:700;font-size:30px;padding:8px 28px;border-radius:40px;letter-spacing:1px}}
.tabsp{{position:absolute;left:90px;top:968px;width:900px;height:96px;display:flex;gap:18px}}.tabsp .tab{{flex:1;height:96px}}.tabsp .tab b{{font-size:34px}}.tabsp .tab span{{font-size:22px}}
.t1{{position:absolute;left:0;top:612px;width:1080px;text-align:center;font-family:InterBlack;font-size:84px;line-height:1;text-transform:uppercase;color:#fff;-webkit-text-stroke:3px #111;text-shadow:0 6px 20px #000a}}
.t2{{position:absolute;left:0;top:704px;width:1080px;text-align:center;font-family:InterBlack;font-size:118px;line-height:1;color:#F4D03F;-webkit-text-stroke:5px #111;text-shadow:0 10px 30px #000b}}
.t3{{position:absolute;left:0;top:826px;width:1080px;text-align:center;font-family:InterBlack;font-size:84px;line-height:1.05;text-transform:uppercase;color:#FFFFFF;-webkit-text-stroke:5px #111;text-shadow:0 6px 20px #000a}}
.t3 b{{color:#F4D03F;font-weight:400}}
.ilu2{{position:absolute;left:0;top:918px;width:1080px;text-align:center;font-weight:500;font-size:28px;color:#D5E0EE}}
.pj{{position:absolute}}
.wab{{position:absolute;left:220px;top:1416px;width:640px;height:104px;background:#25D366;border-radius:60px;display:flex;align-items:center;justify-content:center;gap:18px;box-shadow:0 12px 30px #0009}}
.wab b{{font-family:InterBlack;font-size:68px;color:#fff;letter-spacing:2px}}
.mail{{position:absolute;left:0;top:1530px;width:1080px;text-align:center;font-weight:500;font-size:32px}}
.peru{{position:absolute;left:0;top:1576px;width:1080px;display:flex;justify-content:center;align-items:center;gap:14px;font-weight:700;font-size:36px}}
.peru .flag{{display:inline-flex;align-items:stretch}}
</style></head><body><div id="p">
<div class="bgb"></div><div class="ov"></div>
<div class="g">GUARDA ESTE VIDEO</div>
<div class="lc"><img src="{IMG}/logo_2x.png"><div>Abog. Francisco Aspillaga Muñoz</div></div>
<div class="tag"><span>LABORAL · FERIADOS</span></div>
<div class="t1">¿Trabajas el</div>
<div class="t2">1 DE ENERO?</div>
<div class="t3">Vale el <b>TRIPLE</b></div>
<div class="ilu2">Si no te dan otro día de descanso · Historia ilustrativa</div>
<div class="tabsp"><div class="tab on"><b>HOY</b><span>Jue. 31 dic. 2026</span></div><div class="tab"><b>MAÑANA</b><span>Vie. 1 ene. 2027</span></div><div class="tab"><b>FIN DE MES</b><span>Vie. 29 ene. 2027</span></div></div>
<div class="pj" style="{B.caja(400, 1404, 330)}">{je}</div>
<div class="pj" style="{B.caja(680, 1404, 330)}">{ke}</div>
<div class="wab"><svg viewBox="0 0 64 64" width="72" height="72"><circle cx="32" cy="32" r="30" fill="#fff"/><path fill="#25D366" d="M32 12a20 20 0 0 0-17.3 30l-2.7 9.8 10-2.6A20 20 0 1 0 32 12zm0 36.4a16.3 16.3 0 0 1-8.3-2.3l-.6-.4-6 1.6 1.6-5.8-.4-.6A16.4 16.4 0 1 1 32 48.4zm9-12.2c-.5-.2-2.9-1.4-3.3-1.6s-.8-.2-1.1.2-1.3 1.6-1.5 2-.6.3-1.1.1a13.4 13.4 0 0 1-6.6-5.8c-.5-.9.5-.8 1.4-2.6a.9.9 0 0 0 0-.8c0-.2-1.1-2.6-1.5-3.6s-.8-.8-1.1-.8h-1a1.8 1.8 0 0 0-1.3.6 5.5 5.5 0 0 0-1.7 4.1 9.6 9.6 0 0 0 2 5.1 21.9 21.9 0 0 0 8.4 7.4c3.1 1.3 4.3 1.4 5.9 1.2a5 5 0 0 0 3.3-2.3 4.1 4.1 0 0 0 .3-2.3c-.1-.2-.4-.3-.9-.5z"/></svg><b>942&nbsp;437&nbsp;464</b></div>
<div class="mail">aspillagayasociados@gmail.com</div>
<div class="peru">Atendemos en todo el Perú {B.bandera(52)}</div>
</div></body></html>'''
open(f'{B.BASE}/portada.html', 'w').write(html)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
    pg.goto(f'file://{B.BASE}/portada.html'); pg.wait_for_timeout(700); pg.evaluate('document.fonts.ready')
    pg.screenshot(path=f'{B.BASE}/portada.jpg', type='jpeg', quality=94)
    b.close()
print('portada ok')

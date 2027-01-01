"""Portada del reel 2 del 1-ene-2027 (familia, pensión de alimentos en efectivo y sin recibo; 1080 x 1920): primer fotograma y cover de Instagram."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
from playwright.sync_api import sync_playwright

IMG = B.IMG
html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{B.CSS}
#p{{position:absolute;inset:0;width:1080px;height:1920px;overflow:hidden;background:#0B1730;font-family:Poppins;color:#fff}}
.bgb{{position:absolute;left:-60px;top:300px;width:1200px;height:1178px;background:url({IMG}/bg_casa.png) center/cover;filter:blur(14px) brightness(.55) saturate(1.15)}}
.ov{{position:absolute;inset:0;background:linear-gradient(#0B1730 0%,#0B1730E6 14%,#0F1D3A99 40%,#0F1D3AB3 70%,#0B1730 92%)}}
.g{{position:absolute;left:0;top:292px;width:1080px;text-align:center;font-weight:700;font-size:52px;letter-spacing:3px;color:#FFD24A}}
.lc{{position:absolute;left:250px;top:364px;width:580px;height:166px;background:#fff;border-radius:22px;border:5px solid #C9A040;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;box-shadow:0 14px 34px #0009}}
.lc img{{width:400px}}.lc div{{font-weight:700;font-size:27px;color:#0F1D3A}}
.tag{{position:absolute;left:0;top:552px;width:1080px;text-align:center}}.tag span{{background:#FFD24A;color:#0F1D3A;font-weight:700;font-size:30px;padding:8px 28px;border-radius:40px;letter-spacing:1px}}
.t1{{position:absolute;left:0;top:650px;width:1080px;text-align:center;font-weight:700;font-size:54px;line-height:1;text-shadow:0 6px 20px #000a}}
.t2{{position:absolute;left:0;top:722px;width:1080px;text-align:center;font-family:InterBlack;font-size:160px;line-height:1;color:#FFD24A;-webkit-text-stroke:4px #0F1D3A;text-shadow:0 10px 30px #000b}}
.t3{{position:absolute;left:0;top:868px;width:1080px;text-align:center;font-weight:700;font-size:58px;line-height:1.05;text-shadow:0 6px 20px #000a}}
.ch{{position:absolute}}
.ilu2{{position:absolute;left:0;top:996px;width:1080px;text-align:center;font-weight:500;font-size:28px;color:#D5E0EE}}
.cartelp{{position:absolute;left:540px;top:1040px;width:480px;height:230px}}
.vence{{position:absolute;left:600px;top:1296px;width:380px;height:80px}}
.wab{{position:absolute;left:220px;top:1416px;width:640px;height:104px;background:#25D366;border-radius:60px;display:flex;align-items:center;justify-content:center;gap:18px;box-shadow:0 12px 30px #0009}}
.wab b{{font-family:InterBlack;font-size:68px;color:#fff;letter-spacing:2px}}
.mail{{position:absolute;left:0;top:1530px;width:1080px;text-align:center;font-weight:500;font-size:32px}}
.peru{{position:absolute;left:0;top:1576px;width:1080px;display:flex;justify-content:center;align-items:center;gap:14px;font-weight:700;font-size:36px}}
</style></head><body><div id="p">
<div class="bgb"></div><div class="ov"></div>
<div class="g">GUARDA ESTE VIDEO</div>
<div class="lc"><img src="{IMG}/logo_2x.png"><div>Abog. Francisco Aspillaga Muñoz</div></div>
<div class="tag"><span style="display:inline-block;line-height:1.25;font-size:28px">FAMILIA · PENSIÓN DE ALIMENTOS<br>AÑO NUEVO: VIERNES 1 DE ENERO DE 2027</span></div>
<div class="t1">¿Pagas la pensión sin recibo?</div>
<div class="t2" style="font-size:150px;top:724px;color:#FF6B70;-webkit-text-stroke:4px #2A0E16">S/&nbsp;6&nbsp;000</div>
<div class="t3" style="top:884px">en riesgo</div>
<div class="ilu2" style="top:966px">Historia ilustrativa</div>
<img class="ch" src="{IMG}/raul_efectivo_preo.png" style="{B.char('', 290, 1394, 420)}">
<div class="cartelp" style="left:540px;top:1030px;width:470px;height:236px"><div class="papel"><div class="ph" style="font-size:28px">LIQUIDACIÓN DE PENSIONES</div><div class="pr"><span>Pensiones impagas</span>12</div><div class="pr"><span>Cada una</span>S/&nbsp;500</div><div class="pr" style="border:0"><span>Total</span><b style="color:#D91023">S/&nbsp;6&nbsp;000</b></div></div></div>
<div class="vence" style="left:450px;top:1318px;width:580px;height:76px"><div class="sellito rojo" style="font-size:30px">¿Y TUS PRUEBAS DE PAGO?</div></div>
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

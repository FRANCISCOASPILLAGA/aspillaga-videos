"""Imagen 2 del 28-dic-2026 — «¿Sabes la diferencia?»: viaje de menores DENTRO DEL PERÚ vs. AL EXTRANJERO.
Genera imagen2.jpg (1080 x 1350) e imagen2_tiktok.jpg (1080 x 1440, contenido en zona segura)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
from playwright.sync_api import sync_playwright
from PIL import Image

IMG = B.IMG
FIRMA = '<path d="M0 10c8-12 12 6 18-4s10 8 16-2" stroke="#1F3358" stroke-width="3" fill="none" stroke-linecap="round"/>'

def doc(firmas, sello):
    f = ''.join(f'<g transform="translate({22 + i * 70} 104)">{FIRMA}</g><rect x="{18 + i * 70}" y="122" width="52" height="3" fill="#8C96A3"/>' for i in range(firmas))
    s = '<circle cx="150" cy="58" r="22" fill="none" stroke="#C9A040" stroke-width="5"/><circle cx="150" cy="58" r="12" fill="#C9A040" opacity=".5"/>' if sello else ''
    return f'''<svg viewBox="0 0 190 140" width="100%" height="100%"><rect x="2" y="2" width="186" height="136" rx="12" fill="#FBF8F1" stroke="#C7CDD6" stroke-width="3"/>
<rect x="18" y="20" width="96" height="9" rx="4" fill="#1F3358"/><rect x="18" y="40" width="80" height="6" rx="3" fill="#9AA6B8"/><rect x="18" y="54" width="70" height="6" rx="3" fill="#9AA6B8"/><rect x="18" y="68" width="88" height="6" rx="3" fill="#9AA6B8"/>{s}{f}</svg>'''

BUS = '''<svg viewBox="0 0 420 220" width="100%" height="100%">
<rect x="10" y="20" width="400" height="160" rx="26" fill="#F2B632" stroke="#FFF7EC" stroke-width="5"/>
<rect x="10" y="120" width="400" height="16" fill="#D91023"/>
<rect x="34" y="42" width="78" height="56" rx="8" fill="#DDEBF7"/><rect x="124" y="42" width="78" height="56" rx="8" fill="#DDEBF7"/><rect x="214" y="42" width="78" height="56" rx="8" fill="#DDEBF7"/>
<rect x="306" y="42" width="84" height="100" rx="8" fill="#BFD6EA"/>
<circle cx="96" cy="184" r="26" fill="#2F343C" stroke="#FFF7EC" stroke-width="4"/><circle cx="324" cy="184" r="26" fill="#2F343C" stroke="#FFF7EC" stroke-width="4"/>
<rect x="100" y="0" width="220" height="34" rx="10" fill="#0F1D3A"/><text x="210" y="24" font-family="Poppins" font-weight="700" font-size="20" fill="#FFD24A" text-anchor="middle">LIMA – CHICLAYO</text>
</svg>'''

MAPA = '''<svg viewBox="0 0 200 260" width="100%" height="100%"><path d="M62 6 L98 18 L120 10 L150 40 L176 44 L170 84 L190 120 L178 150 L188 196 L164 240 L130 252 L118 226 L90 214 L66 176 L40 142 L22 96 L10 62 L30 40 Z" fill="#E8F1FF" stroke="#FFF7EC" stroke-width="5"/>
<circle cx="56" cy="96" r="9" fill="#D91023"/><circle cx="84" cy="150" r="9" fill="#D91023"/><path d="M56 96 Q60 126 84 150" stroke="#D91023" stroke-width="4" stroke-dasharray="7 6" fill="none"/></svg>'''

html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{B.CSS}
html,body{{width:1080px;height:1350px;background:#0B1730}}
#p{{position:absolute;left:0;top:0;width:1080px;height:1350px;overflow:hidden;background:#0B1730;font-family:Poppins;color:#fff}}
.h1{{position:absolute;left:0;top:30px;width:1080px;text-align:center;font-weight:700;font-size:40px;line-height:1.1;white-space:nowrap}}
.h1 b{{color:#FFD24A}}
.h2{{position:absolute;left:0;top:92px;width:1080px;text-align:center;font-weight:500;font-size:30px;color:#C9D6E8}}
.mitad{{position:absolute;top:156px;width:510px;height:900px;border-radius:30px;overflow:hidden;border:4px solid #C9A04099}}
.izq{{left:22px;background:linear-gradient(#FFF3DD,#F6DFC0)}} .der{{left:548px;background:linear-gradient(#D9ECFF,#BFD9F5)}}
.term{{position:absolute;left:0;top:26px;width:100%;text-align:center;font-family:InterBlack;font-size:58px;line-height:1.02;color:#0F1D3A}}
.cin{{position:absolute;left:20px;top:168px;width:470px;padding:14px 10px;border-radius:18px;background:#FFD24A;color:#0F1D3A;text-align:center;font-weight:700;font-size:33px;line-height:1.16;box-shadow:0 10px 20px #0003}}
.cin b{{color:#C8453B}}
.vs{{position:absolute;left:482px;top:560px;width:116px;height:116px;border-radius:50%;background:#0F1D3A;border:6px solid #FFD24A;display:flex;align-items:center;justify-content:center;font-family:InterBlack;font-size:44px;color:#FFD24A;z-index:5;box-shadow:0 10px 26px #0009}}
.ab{{position:absolute}}
.placa2{{position:absolute;left:22px;top:1074px;width:1036px;height:252px;background:#fff;border-radius:26px;border:5px solid #C9A040;display:flex;align-items:center;gap:14px;padding:0 22px;color:#0F1D3A}}
.placa2 img.lg{{width:250px;flex:none}}.eq{{display:flex;align-items:flex-end;gap:8px;flex:none;height:196px}}.eq img{{height:186px;width:auto}}
.pd{{display:flex;flex-direction:column;gap:4px}}.pd .n{{font-weight:700;font-size:25px;white-space:nowrap}}.pd .w{{font-family:InterBlack;font-size:37px;color:#0F1D3A;white-space:nowrap}}.pd .w span{{color:#1A9E4B}}
.pd .m{{font-weight:500;font-size:23px}}.pd .pe{{font-weight:700;font-size:24px;display:flex;align-items:center;gap:10px;white-space:nowrap}}
.placa2 .flag{{box-shadow:0 0 0 2px #0F1D3A66}}
.ref2{{position:absolute;left:0;bottom:14px;width:100%;text-align:center;font-size:19px;font-weight:500;color:#0F1D3AAA}}
.ilu{{position:absolute;right:16px;bottom:10px;font-size:18px;color:#0F1D3A99;font-weight:500}}
</style></head><body><div id="p">
<div class="h1">¿Sabes la diferencia o <b>siempre te confundes?</b></div>
<div class="h2">Permiso de viaje para tus hijos</div>
<div class="mitad izq">
  <div class="term">DENTRO<br>DEL PERÚ</div>
  <div class="cin">Sin sus padres: permiso<br><b>notarial</b> de <b>UNO</b> de ellos</div>
  <div class="ab" style="left:16px;top:340px;width:400px;height:210px">{BUS}</div>
  <img class="ab" src="{IMG}/nino_feliz.png" style="{B.char('', 150, 836, 400)}">
  <div class="ab" style="left:270px;top:640px;width:210px;height:155px">{doc(1, True)}</div>
  <div class="ref2">Art. 111 del Código de los Niños y Adolescentes</div>
</div>
<div class="mitad der">
  <div class="term">AL<br>EXTRANJERO</div>
  <div class="cin">Con mamá: firma<br>el <b>PAPÁ</b> ante notario</div>
  <img class="ab" src="{IMG}/avion.png" style="left:60px;top:318px;width:330px;height:113px">
  <img class="ab" src="{IMG}/mama_feliz.png" style="{B.char('', 130, 836, 470)}">
  <img class="ab" src="{IMG}/nino_feliz.png" style="{B.char('', 300, 836, 400)}">
  <div class="ab" style="left:290px;top:420px;width:194px;height:140px">{doc(1, True)}</div>
  <div class="ref2">Art. 111 del Código de los Niños y Adolescentes</div>
</div>
<div class="vs">VS</div>
<div class="placa2"><img class="lg" src="{IMG}/logo_2x.png"><div class="eq"><img src="{IMG}/Abogada_terno_guinda_crop.png"><img src="{IMG}/Francisco_terno_azul_crop.png"><img src="{IMG}/Abogado_terno_plomo_crop.png"></div><div class="pd"><div class="n">Abog. Francisco Aspillaga Muñoz</div>
<div class="w"><span>WhatsApp</span> 942&nbsp;437&nbsp;464</div><div class="m">aspillagayasociados@gmail.com</div>
<div class="pe">Atendemos en todo el Perú {B.bandera(44)}</div></div></div>
</div></body></html>'''

out = f'{B.BASE}/imagen2.html'
open(out, 'w').write(html)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=1)
    pg.goto(f'file://{out}'); pg.wait_for_timeout(800)
    pg.screenshot(path=f'{B.BASE}/imagen2.png', type='png')
    b.close()
im = Image.open(f'{B.BASE}/imagen2.png').convert('RGB')
im.save(f'{B.BASE}/imagen2.jpg', quality=95)
# versión TikTok 3:4: contenido 872 x 1090 en x=34, y=175 (lejos de la barra de búsqueda y de los botones)
tk = Image.new('RGB', (1080, 1440), (11, 23, 48))
tk.paste(im.resize((800, 1000), Image.LANCZOS), (140, 200))
tk.save(f'{B.BASE}/imagen2_tiktok.jpg', quality=95)
print('imagen2 ok')

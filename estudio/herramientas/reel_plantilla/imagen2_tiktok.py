"""Versión TikTok 3:4 (1080 x 1440) de la imagen 2, compuesta para TikTok (no reducida):
contenido dentro de x 40–930 e y 170–1250 (libre de la barra de búsqueda, los botones de la derecha y los puntos);
textos pequeños de 24 px o más."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
import imagen2 as I2
from playwright.sync_api import sync_playwright
from PIL import Image

IMG = B.IMG
BUS_TK = I2.BUS.replace('<rect x="100" y="0" width="220" height="34" rx="10" fill="#0F1D3A"/>', '<rect x="60" y="-12" width="300" height="46" rx="12" fill="#0F1D3A"/>').replace('font-size="20" fill="#FFD24A"', 'font-size="30" fill="#FFD24A"').replace('viewBox="0 0 420 220"', 'viewBox="0 -14 420 234"')
html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{B.CSS}
html,body{{width:1080px;height:1440px;background:#0B1730}}
#p{{position:absolute;left:0;top:0;width:1080px;height:1440px;overflow:hidden;background:#0B1730;font-family:Poppins;color:#fff}}
.h1{{position:absolute;left:40px;top:172px;width:890px;text-align:center;font-weight:700;font-size:44px;line-height:1.12}}.h1 b{{color:#FFD24A}}
.h2{{position:absolute;left:40px;top:282px;width:890px;text-align:center;font-weight:500;font-size:30px;color:#C9D6E8}}
.mitad{{position:absolute;top:336px;width:438px;height:670px;border-radius:26px;overflow:hidden;border:4px solid #C9A04099}}
.izq{{left:40px;background:linear-gradient(#FFF3DD,#F6DFC0)}} .der{{left:492px;background:linear-gradient(#D9ECFF,#BFD9F5)}}
.term{{position:absolute;left:0;top:16px;width:100%;text-align:center;font-family:InterBlack;font-size:46px;line-height:1.02;color:#0F1D3A}}
.cin{{position:absolute;left:12px;top:124px;width:406px;padding:10px 8px;border-radius:16px;background:#FFD24A;color:#0F1D3A;text-align:center;font-weight:700;font-size:27px;line-height:1.16;box-shadow:0 8px 16px #0003}}.cin b{{color:#C8453B}}
.ab{{position:absolute}}
.ref3{{position:absolute;left:0;bottom:10px;width:100%;text-align:center;font-size:24px;line-height:1.15;font-weight:500;color:#0F1D3ACC}}
.vs{{position:absolute;left:441px;top:606px;width:90px;height:90px;border-radius:50%;background:#0F1D3A;border:5px solid #FFD24A;display:flex;align-items:center;justify-content:center;font-family:InterBlack;font-size:34px;color:#FFD24A;z-index:5;box-shadow:0 8px 20px #0009}}
.pl{{position:absolute;left:40px;top:1022px;width:890px;height:228px;background:#fff;border-radius:24px;border:5px solid #C9A040;display:flex;align-items:center;gap:12px;padding:0 20px;color:#0F1D3A}}
.pl img.lg{{width:180px;flex:none}}.eq{{display:flex;align-items:flex-end;gap:5px;flex:none;height:160px}}.eq img{{height:150px;width:auto}}
.pd{{display:flex;flex-direction:column;gap:3px}}.pd .n{{font-weight:700;font-size:24px;white-space:nowrap}}.pd .w{{font-family:InterBlack;font-size:33px;white-space:nowrap}}.pd .w span{{color:#1A9E4B}}
.pd .m{{font-weight:500;font-size:24px;white-space:nowrap}}.pd .pe{{font-weight:700;font-size:24px;display:flex;align-items:center;gap:8px;white-space:nowrap}}.pl .flag{{box-shadow:0 0 0 2px #0F1D3A66}}
</style></head><body><div id="p">
<div class="h1">¿Sabes la diferencia<br><b>o siempre te confundes?</b></div>
<div class="h2">Permiso de viaje para tus hijos</div>
<div class="mitad izq">
  <div class="term">DENTRO<br>DEL PERÚ</div>
  <div class="cin">Sin sus padres: permiso<br><b>notarial</b> de <b>UNO</b> de ellos</div>
  <div class="ab" style="left:14px;top:222px;width:300px;height:166px">{BUS_TK}</div>
  <img class="ab" src="{IMG}/nino_feliz.png" style="{B.char('', 110, 590, 300)}">
  <div class="ab" style="left:236px;top:430px;width:170px;height:126px">{I2.doc(1, True)}</div>
  <div class="ref3">Art. 111 del Código de los<br>Niños y Adolescentes</div>
</div>
<div class="mitad der">
  <div class="term">AL<br>EXTRANJERO</div>
  <div class="cin">Con mamá: firma<br>el <b>PAPÁ</b> ante notario</div>
  <img class="ab" src="{IMG}/avion.png" style="left:36px;top:214px;width:250px;height:86px">
  <img class="ab" src="{IMG}/mama_feliz.png" style="{B.char('', 100, 590, 320)}">
  <img class="ab" src="{IMG}/nino_feliz.png" style="{B.char('', 222, 590, 270)}">
  <div class="ab" style="left:262px;top:318px;width:160px;height:118px">{I2.doc(1, True)}</div>
  <div class="ref3">Art. 111 del Código de los<br>Niños y Adolescentes</div>
</div>
<div class="vs">VS</div>
<div class="pl"><img class="lg" src="{IMG}/logo_2x.png"><div class="eq"><img src="{IMG}/Abogada_terno_guinda_crop.png"><img src="{IMG}/Francisco_terno_azul_crop.png"><img src="{IMG}/Abogado_terno_plomo_crop.png"></div>
<div class="pd"><div class="n">Abog. Francisco Aspillaga Muñoz</div><div class="w"><span>WhatsApp</span> 942&nbsp;437&nbsp;464</div><div class="m">aspillagayasociados@gmail.com</div><div class="pe">Atendemos en todo el Perú {B.bandera(38)}</div></div></div>
</div></body></html>'''
out = f'{B.BASE}/imagen2_tiktok.html'
open(out, 'w').write(html)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1440}, device_scale_factor=1)
    pg.goto(f'file://{out}'); pg.wait_for_timeout(800)
    pg.screenshot(path=f'{B.BASE}/imagen2_tiktok.png', type='png')
    b.close()
Image.open(f'{B.BASE}/imagen2_tiktok.png').convert('RGB').save(f'{B.BASE}/imagen2_tiktok.jpg', quality=95)
print('tiktok ok')

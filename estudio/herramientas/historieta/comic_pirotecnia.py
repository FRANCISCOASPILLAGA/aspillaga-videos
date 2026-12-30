"""Historieta del miércoles 30-dic-2026: «Su cohete quemó mi techo… y no quiere pagar» (civil: daños por pirotecnia).
Usa las funciones de comic.py (mismo formato aprobado: 1080 x 1350, 2 x 2, recuadros dorados) con imágenes de img_pirotecnia/.
Uso: python3 assets_pirotecnia.py img_pirotecnia && python3 comic_pirotecnia.py <salida_sin_extension>
"""
import os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import comic as C
C.IMG = f'{BASE}/img_pirotecnia'
IMG = C.IMG
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{BASE}/historieta_pirotecnia'

RELOJ = ('<svg viewBox="0 0 40 40" width="26" height="26"><circle cx="20" cy="20" r="17" fill="#fff" stroke="#0F1D3A" stroke-width="4"/>'
         '<path d="M20 10v11l7 5" stroke="#0F1D3A" stroke-width="4" fill="none" stroke-linecap="round"/></svg>')

EXTRA_CSS = '''
.cap.chico{font-size:26px;max-width:440px;white-space:nowrap}
.lista{position:absolute;z-index:12;background:#FFFDF6;border-radius:14px;border:3px solid #0F1D3A;padding:12px 14px 12px;box-shadow:0 8px 16px rgba(0,0,0,.30)}
.lista .lh{font-weight:700;font-size:22px;color:#0F1D3A;text-align:center;border-bottom:3px solid #C9A040;padding-bottom:5px;margin-bottom:4px}
.lista .li{display:flex;align-items:center;gap:9px;font-weight:700;font-size:20px;color:#13202F;line-height:1.12;margin-top:8px}
.lista .li svg{flex:none}
.plazo{position:absolute;z-index:12;display:flex;align-items:center;gap:9px;background:linear-gradient(180deg,#FFD866,#F2C14E);border:3px solid #0F1D3A;
 border-radius:12px;padding:7px 12px;font-weight:700;font-size:21px;color:#0F1D3A;line-height:1.1;box-shadow:4px 4px 0 rgba(15,29,58,.5)}
.plazo small{display:block;font-weight:600;font-size:17px;color:#2C3E5C;line-height:1.15}
.bub small{display:block;font-size:17px;font-weight:600;color:#3D4A63;margin-top:4px;white-space:nowrap}
.bub.est{padding:10px 12px}
.ilus{top:104px;font-size:21px}
.traza{position:absolute;z-index:8;pointer-events:none}
'''


def construir(titulo_blanco, titulo_oro):
    char, burbuja, panel = C.char, C.burbuja, C.panel
    # 1) el problema: el vecino lanza un cohete que va hacia la azotea de Gloria
    traza = ('<svg class="traza" style="left:0;top:0" width="530" height="621" viewBox="0 0 530 621">'
             '<polyline points="326,458 325,450 323,441 321,433 320,425 318,417 315,409 313,401 311,393 308,385 305,377 302,369 299,361 296,354 293,346 289,338 286,331" stroke="#FFD24A" stroke-width="7" fill="none" stroke-linecap="round" stroke-dasharray="2 15"/>'
             '<polyline points="247,267 242,261 237,254 232,248 226,241 221,235 215,229 210,222 204,216 198,210 192,204 185,198 179,192 172,186 166,180 159,174 152,168" stroke="#FFF3C4" stroke-width="5" fill="none" stroke-linecap="round" stroke-dasharray="3 13"/>'
             '<g transform="translate(269.5 301.5) rotate(-31.0)">'
             '<rect x="-11" y="-30" width="22" height="62" rx="5" fill="#E5484D" stroke="#FFF7EC" stroke-width="3.5"/>'
             '<path d="M-11 -28 L0 -58 L11 -28 Z" fill="#F2C14E" stroke="#FFF7EC" stroke-width="3.5" stroke-linejoin="round"/>'
             '<rect x="-2" y="32" width="4" height="52" fill="#C9A26A"/><path d="M-8 36 Q0 62 8 36 Z" fill="#FFD24A"/></g>'
             '<path d="M314 512 h24 l-3 -26 q0 -10 -6 -14 v-14 h-6 v14 q-6 4 -6 14 z" fill="#5FB59A" stroke="#FFF7EC" stroke-width="3" stroke-linejoin="round" opacity=".95"/>'
             + ''.join(f'<line x1="152" y1="168" x2="{152 + 26 * c:.0f}" y2="{168 + 26 * s:.0f}" stroke="#FFD24A" stroke-width="5" stroke-linecap="round"/>'
                       for c, s in [(1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (0, -1), (.7, -.7)])
             + '<circle cx="152" cy="168" r="9" fill="#FFFFFF"/></svg>')
    p1 = ('<div class="cap chico">Jueves 1 de enero de 2026,<br>12:05 a.&nbsp;m.</div>'
          + traza
          + burbuja(300, 146, 214, '¡Feliz Año Nuevo!', 410, 262, fs=25)
          + char('hernan_feliz.png', 410, 604, 372))
    # 2) el giro: se quemó el techo y el vecino no quiere pagar
    p2 = ('<div class="cap">Se quemó su techo:<br>arreglo de S/&nbsp;4&nbsp;800</div>'
          + burbuja(262, 118, 256, 'Fue sin querer: no te pago nada.', 404, 262, fs=24)
          + char('gloria_preocupada.png', 132, 604, 366) + char('hernan_neutro.png', 404, 604, 372))
    # 3) la ayuda: el Estudio (datos dentro de la viñeta)
    p3 = ('<div class="cap">Buscó ayuda<br>en el Estudio</div>'
          f'<div class="letrero" style="left:12px;top:116px;width:226px"><img src="{IMG}/logo_2x.png"><div>Abog. Francisco<br>Aspillaga Muñoz</div></div>'
          + burbuja(246, 96, 274, '¿Sin querer? Igual debe repararlo.<small>Art. 1970 del Código Civil</small>', 326, 288, fs=23)
          + char('gloria_preocupada.png', 70, 510, 252) + char('Abogada_terno_guinda.png', 196, 510, 252)
          + char('Francisco_terno_azul.png', 322, 510, 252, z=6) + char('Abogado_terno_plomo.png', 450, 510, 252)
          + f'<div class="placa"><div class="pw">WhatsApp 942&nbsp;437&nbsp;464</div><div class="pm">aspillagayasociados@gmail.com</div>'
            f'<div class="pp">Atendemos en todo el Perú {C.bandera(30)}</div></div>')
    # 4) el final que cumple: reclamó a tiempo y con pruebas
    p4 = ('<div class="cap">Reclamó a tiempo<br>y con pruebas</div>'
          '<div class="ilus">Historia ilustrativa</div>'
          f'<div class="lista" style="left:226px;top:134px;width:284px"><div class="lh">SUS PRUEBAS</div>'
          f'<div class="li">{C.CHECK}<span>Fotos y videos</span></div>'
          f'<div class="li">{C.CHECK}<span>Testigos</span></div>'
          f'<div class="li">{C.CHECK}<span>Constatación policial</span></div>'
          f'<div class="li">{C.CHECK}<span>Presupuesto del arreglo</span></div></div>'
          f'<div class="plazo" style="left:226px;top:398px;width:284px">{RELOJ}<span>Plazo: 2 años<small>Código Civil, art. 2001, inc. 4</small></span></div>'
          + char('gloria_feliz.png', 118, 540, 338)
          + f'<div class="leer"><span>Lee la historia completa</span>{C.FLECHA_ABAJO}</div>')
    css = open(f'{BASE}/comic.css').read() + EXTRA_CSS
    html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div id="lienzo">
<div class="titulo"><span id="tt">«{titulo_blanco} <em>{titulo_oro}</em>»</span></div>
{panel(1, 5, 93, 'bg_noche.png', p1, bgpos='center bottom')}
{panel(2, 545, 93, 'bg_quemado.png', p2, bgpos='center bottom')}
{panel(3, 5, 724, 'bg_estudio.png', p3, bgpos='35% bottom')}
{panel(4, 545, 724, 'bg_casa.png', p4, bgpos='center bottom')}
</div>
<script>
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
const tt = document.getElementById('tt'); let fs = 48;
while (tt.offsetWidth > 996 && fs > 30) {{ fs -= 1; tt.style.fontSize = fs + 'px'; }}
</script></body></html>'''
    open(f'{BASE}/comic.html', 'w').write(html)


if __name__ == '__main__':
    construir('Su cohete quemó mi techo…', 'y no quiere pagar')
    C.capturar(OUT + '.jpg')
    C.tiktok(OUT + '.jpg', OUT + '_tiktok.jpg', etiqueta='Historia ilustrativa · <b>Civil</b>')
    print('ok', OUT + '.jpg', OUT + '_tiktok.jpg')

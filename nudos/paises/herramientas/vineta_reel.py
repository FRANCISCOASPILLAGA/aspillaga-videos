"""Historieta de 4 viñetas con cuadros del propio reel (Nudos de la Historia) + versión 3:4 para TikTok.
Uso desde Python: hacer(cuadros=[PIL x4], pies=[str x4], titulo=str, salida='x.jpg', recorte=(x0,y0,x1,y1))
Genera salida (1080×1350) y salida_tiktok.jpg (1080×1440, contenido 872×1090 en x=34, y=175).
"""
import sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/comun')
from infog import font, tam, simbolo, CREAM, GOLD

BROWN = (38, 24, 14)
PW, PH, GUT = 530, 621, 10
X0, Y0 = 5, 88
HEAD = 80

def _fit(texto, nombre, size, maxw, minsize=26):
    while size > minsize and tam(texto, font(nombre, size))[0] > maxw:
        size -= 1
    return font(nombre, size)

def _flecha(d, x, y, s, col):
    d.line([(x, y - s), (x, y + s * 0.6)], fill=col, width=max(3, int(s * 0.28)))
    d.polygon([(x - s * 0.55, y + s * 0.15), (x + s * 0.55, y + s * 0.15), (x, y + s)], fill=col)

def placa(panel_w):
    w, h = panel_w - 40, 206
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 22, fill=BROWN + (255,), outline=GOLD, width=4)
    s = simbolo(44); f1 = _fit('Nudos de la Historia', 'lora', 40, w - 60 - s.width - 14)
    tw = tam('Nudos de la Historia', f1)[0]
    x = (w - (s.width + 14 + tw)) / 2
    im.alpha_composite(s, (int(x), 18))
    d.text((x + s.width + 14, 40), 'Nudos de la Historia', font=f1, fill=CREAM, anchor='lm')
    d.text((w / 2, 88), '@nudosdelahistoria', font=_fit('@nudosdelahistoria', 'pop_b', 32, w - 40), fill=GOLD, anchor='mm')
    red = 'Facebook · Instagram · TikTok · YouTube'
    d.text((w / 2, 128), red, font=_fit(red, 'pop_b', 24, w - 44, 16), fill=CREAM, anchor='mm')
    lt = 'Lee la historia completa'; f3 = _fit(lt, 'pop_b', 25, w - 140)
    tw3 = tam(lt, f3)[0]; bw = tw3 + 76
    d.rounded_rectangle([(w - bw) / 2, 152, (w + bw) / 2, 192], 20, fill=(250, 238, 200))
    d.text(((w - bw) / 2 + 20, 172), lt, font=f3, fill=BROWN, anchor='lm')
    _flecha(d, (w + bw) / 2 - 28, 170, 12, BROWN)
    return im

def hacer(cuadros, pies, titulo, salida, recorte):
    W, H = 1080, 1350
    lienzo = Image.new('RGB', (W, H), BROWN)
    d = ImageDraw.Draw(lienzo)
    tf = _fit(f'«{titulo}»', 'lora', 54, W - 80)
    d.text((W / 2, 42), f'«{titulo}»', font=tf, fill=CREAM, anchor='mm')
    sombra = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sombra)
    pos = [(X0 + c * (PW + GUT), Y0 + r * (PH + GUT)) for r in range(2) for c in range(2)]
    for (x, y) in pos:
        sd.rounded_rectangle([x + 6, y + 8, x + PW + 6, y + PH + 8], 16, fill=(0, 0, 0, 150))
    lienzo = Image.alpha_composite(lienzo.convert('RGBA'), sombra.filter(ImageFilter.GaussianBlur(8)))
    for k, ((x, y), im, pie) in enumerate(zip(pos, cuadros, pies)):
        panel = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        crop = im.crop(recorte[k] if isinstance(recorte[0], (tuple, list)) else recorte)
        iw, ih = PW - 8, PH - HEAD - 6
        sc = max(iw / crop.width, ih / crop.height)
        crop = crop.resize((int(crop.width * sc + 1), int(crop.height * sc + 1)), Image.LANCZOS)
        cx0 = (crop.width - iw) // 2; cy0 = (crop.height - ih) // 2
        crop = crop.crop((cx0, cy0, cx0 + iw, cy0 + ih))
        panel.paste(crop, (4, HEAD + 2))
        pd = ImageDraw.Draw(panel)
        pd.rectangle([4, 4, PW - 5, HEAD], fill=(250, 240, 214))
        pd.line([(4, HEAD + 1), (PW - 5, HEAD + 1)], fill=GOLD, width=3)
        pd.ellipse([18, HEAD / 2 - 21, 60, HEAD / 2 + 21], fill=BROWN)
        pd.text((39, HEAD / 2 + 1), str(k + 1), font=font('pop_b', 28), fill=CREAM, anchor='mm')
        pf = _fit(pie, 'pop_b', 37, PW - 100)
        pd.text((74, HEAD / 2 + 2), pie, font=pf, fill=BROWN, anchor='lm')
        if k == 3:
            pl = placa(PW)
            panel.alpha_composite(pl, (20, PH - pl.height - 18))
        mask = Image.new('L', (PW, PH), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, PW - 1, PH - 1], 16, fill=255)
        bord = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        ImageDraw.Draw(bord).rounded_rectangle([1, 1, PW - 2, PH - 2], 16, outline=GOLD, width=5)
        panel.alpha_composite(bord)
        lienzo.paste(panel, (x, y), mask)
    out = lienzo.convert('RGB')
    out.save(salida, quality=93)
    tk = Image.new('RGB', (1080, 1440), BROWN)
    tk.paste(out.resize((872, 1090), Image.LANCZOS), (34, 175))
    tsal = salida.replace('.jpg', '_tiktok.jpg')
    tk.save(tsal, quality=93)
    return salida, tsal

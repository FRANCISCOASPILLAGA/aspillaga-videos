"""Librería común del molde 30 (infografía animada de datos) para Nudos de la Historia.
Todo con PIL: fondo oscuro con resplandor, piso de cuadrícula en perspectiva, tarjetas con brillo,
subtítulos en trozos de 3 palabras con recuadro de selección, sellos, iconos dibujados.
"""
import math, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
GOLD = (217, 164, 65); CREAM = (243, 234, 216); GREY = (143, 144, 166)
DARK = (17, 18, 28); BROWN = (38, 24, 14)
SIMBOLO = '/root/.claude/skills/synced/82406a01-eb10-4cd4-bc26-3ab3e8498ce7_53d1d713-efba-4c7a-b572-31294ca2ecb9/videos-3d-nudos/motor/simbolo.png'
GF = '/usr/share/fonts/truetype/google-fonts'
FONTS = {
    'anton': f'{GF}/ofl/anton/Anton-Regular.ttf',
    'mont': f'{GF}/ofl/montserrat/Montserrat[wght].ttf',
    'pop_b': f'{GF}/Poppins-Bold.ttf', 'pop_m': f'{GF}/Poppins-Medium.ttf', 'pop_r': f'{GF}/Poppins-Regular.ttf',
    'lora': f'{GF}/Lora-Variable.ttf',
    'emoji': '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',
}

@functools.lru_cache(maxsize=256)
def font(name, size, var=None):
    f = ImageFont.truetype(FONTS[name], size)
    if var:
        f.set_variation_by_name(var)
    return f

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))
def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out(x):
    x = clamp(x); return 3 * x * x - 2 * x * x * x
def ease_back(x, s=1.70158):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def prog(t, t0, dur):
    return clamp((t - t0) / dur) if dur > 0 else (1.0 if t >= t0 else 0.0)

# ---------- fondo ----------
@functools.lru_cache(maxsize=4)
def fondo_base(tono=(12, 11, 20), tono2=(16, 12, 14), glow=(120, 72, 30)):
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        c = tuple(int(tono[i] * (1 - k) + tono2[i] * k) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    g = Image.new('RGB', (W // 4, H // 4), (0, 0, 0))
    gd = ImageDraw.Draw(g)
    gd.ellipse([W // 8 - 170, H // 8 - 40 - 170, W // 8 + 170, H // 8 - 40 + 170], fill=glow)
    g = g.filter(ImageFilter.GaussianBlur(60)).resize((W, H), Image.BILINEAR)
    from PIL import ImageChops
    im = ImageChops.add(im, ImageChops.multiply(g, Image.new('RGB', (W, H), (110, 110, 110))))
    return im

def piso(im, t, horizonte=1180, color=(92, 70, 40), vel=0.35):
    """Piso de cuadrícula en perspectiva que avanza despacio (movimiento constante)."""
    d = ImageDraw.Draw(im)
    vx, vy = W / 2, horizonte - 260
    bg = (14, 12, 16)
    # líneas verticales que convergen
    for i in range(-12, 13):
        xb = W / 2 + i * 150
        x0 = vx + (xb - vx) * (horizonte - vy) / (H + 400 - vy)
        d.line([(x0, horizonte), (xb, H + 400)], fill=_mix(bg, color, 0.55), width=2)
    # líneas horizontales con desplazamiento
    fase = (t * vel) % 1.0
    for k in range(0, 14):
        z = (k + 1 - fase)  # profundidad
        y = horizonte + (H - horizonte) * (1.0 / (z * 0.55 + 0.45) - 0.25) * 0.85
        if y < horizonte or y > H:
            continue
        a = clamp((y - horizonte) / 500) * 0.8 + 0.15
        d.line([(0, y), (W, y)], fill=_mix(bg, color, a), width=2)
    # niebla sobre el horizonte
    return im

def _mix(a, b, k):
    return tuple(int(a[i] * (1 - k) + b[i] * k) for i in range(3))

# ---------- tarjetas ----------
@functools.lru_cache(maxsize=64)
def marco_tarjeta(w, h, color=GOLD, radio=36, relleno=(17, 18, 28, 238), borde=3):
    m = 60
    im = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    g = Image.new('RGBA', im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    gd.rounded_rectangle([m, m, m + w, m + h], radio, outline=color + (200,), width=12)
    g = g.filter(ImageFilter.GaussianBlur(18))
    im.alpha_composite(g)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([m, m, m + w, m + h], radio, fill=relleno, outline=_mix(color, (255, 255, 255), 0.15) + (255,), width=borde)
    return im, m

def pega_tarjeta(frame, card, cx, cy, escala=1.0, alfa=1.0):
    """card: RGBA con margen incluido; se centra en (cx, cy)."""
    if alfa <= 0.003:
        return
    c = card
    if abs(escala - 1.0) > 0.002:
        c = card.resize((max(1, int(card.width * escala)), max(1, int(card.height * escala))), Image.BILINEAR)
    if alfa < 0.999:
        a = c.getchannel('A').point(lambda v: int(v * alfa))
        c = c.copy(); c.putalpha(a)
    frame.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))

# ---------- texto ----------
def tam(texto, f):
    b = f.getbbox(texto)
    return b[2] - b[0], b[3] - b[1], b

def texto_c(d, x, y, texto, f, fill, stroke=0, sfill=(0, 0, 0), anchor='mm'):
    d.text((x, y), texto, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)

def ajusta(texto, nombre, size, maxw, var=None, minsize=20):
    while size > minsize:
        f = font(nombre, size, var)
        if tam(texto, f)[0] <= maxw:
            return f
        size -= 2
    return font(nombre, minsize, var)

# ---------- sellos ----------
@functools.lru_cache(maxsize=4)
def simbolo(size):
    s = Image.open(SIMBOLO).convert('RGBA')
    bb = s.getbbox(); s = s.crop(bb)
    k = size / max(s.size)
    return s.resize((int(s.width * k), int(s.height * k)), Image.LANCZOS)

@functools.lru_cache(maxsize=2)
def pildora_marca():
    f = font('pop_b', 34)
    tw = tam('Nudos de la Historia', f)[0]
    w, h = 96 + tw + 34, 84
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=(22, 18, 16, 205))
    s = simbolo(54)
    im.alpha_composite(s, (26, (h - s.height) // 2))
    d.text((96, h // 2 + 1), 'Nudos de la Historia', font=f, fill=CREAM, anchor='lm')
    return im

def pastilla_fuente(frame, texto, y=1548, alfa=1.0, maxw=760):
    if not texto or alfa <= 0:
        return
    f = font('pop_m', 30)
    lineas = [texto]
    if tam(texto, f)[0] > maxw:
        pal = texto.split(' '); mejor = None
        for k in range(1, len(pal)):
            l1, l2 = ' '.join(pal[:k]), ' '.join(pal[k:])
            w = max(tam(l1, f)[0], tam(l2, f)[0])
            if mejor is None or w < mejor[0]:
                mejor = (w, [l1, l2])
        lineas = mejor[1]
    tw = max(tam(l, f)[0] for l in lineas)
    w, h = tw + 44, 18 + 40 * len(lineas)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 24, fill=(0, 0, 0, 160), outline=(255, 255, 255, 40), width=1)
    for i, l in enumerate(lineas):
        d.text((w // 2, 29 + 40 * i), l, font=f, fill=(217, 212, 204), anchor='mm')
    if alfa < 1:
        im.putalpha(im.getchannel('A').point(lambda v: int(v * alfa)))
    frame.alpha_composite(im, (int(W / 2 - w / 2), int(y - h / 2)))

# ---------- subtítulos del molde 30 ----------
def subtitulo(frame, palabras, activa, y=330, alfa=1.0):
    """palabras: lista de str (un trozo de hasta 3); activa: índice de la palabra que suena."""
    if not palabras or alfa <= 0:
        return
    f = font('mont', 70, 'ExtraBold')
    esp = 22
    ws = [tam(p, f)[0] for p in palabras]
    total = sum(ws) + esp * (len(palabras) - 1)
    if total > 980:
        f = font('mont', int(70 * 980 / total), 'ExtraBold')
        ws = [tam(p, f)[0] for p in palabras]; total = sum(ws) + esp * (len(palabras) - 1)
    lay = Image.new('RGBA', (W, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x = (W - total) / 2; yc = 100
    for i, (p, w) in enumerate(zip(palabras, ws)):
        if i == activa:
            pad = 12
            x0, y0, x1, y1 = x - pad, yc - 52, x + w + pad, yc + 50
            d.rectangle([x0, y0, x1, y1], fill=(52, 40, 22, 235), outline=GOLD + (255,), width=3)
            for (cx, cy) in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
                d.rectangle([cx - 7, cy - 7, cx + 7, cy + 7], fill=CREAM, outline=GOLD, width=2)
            d.text((x, yc), p, font=f, fill=(255, 255, 255), anchor='lm')
        else:
            d.text((x, yc), p, font=f, fill=GREY + (255,), anchor='lm', stroke_width=2, stroke_fill=(10, 10, 16))
        x += w + esp
    if alfa < 1:
        lay.putalpha(lay.getchannel('A').point(lambda v: int(v * alfa)))
    frame.alpha_composite(lay, (0, y - 100))

# ---------- iconos ----------
def bandera_emoji(cod, alto):
    ch = {'va': '🇻🇦', 'pe': '🇵🇪'}[cod]
    f = font('emoji', 109)
    im = Image.new('RGBA', (170, 150), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 8), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    k = alto / im.height
    return im.resize((int(im.width * k), alto), Image.LANCZOS)

def marcador(d, x, y, s, color=GOLD):
    d.polygon([(x, y), (x + s, y), (x + s, y + 1.3 * s), (x + s / 2, y + 0.95 * s), (x, y + 1.3 * s)], fill=color)

def avion(d, x, y, s, ang=0, color=CREAM):
    pts = [(1.0, 0), (-0.8, -0.55), (-0.45, 0), (-0.8, 0.55)]
    ca, sa = math.cos(ang), math.sin(ang)
    P = [(x + s * (px * ca - py * sa), y + s * (px * sa + py * ca)) for px, py in pts]
    d.polygon(P, fill=color)
    d.line([P[0], P[2]], fill=(120, 110, 95), width=max(2, int(s / 12)))

def candado(im, cx, cy, s, abierto=0.0, color=GOLD):
    d = ImageDraw.Draw(im)
    lift = abierto * s * 0.45
    # arco
    d.arc([cx - s * 0.42, cy - s * 0.95 - lift, cx + s * 0.42, cy - s * 0.1 - lift], 180, 360, fill=(200, 200, 210), width=int(s * 0.13))
    d.line([cx + s * 0.36, cy - s * 0.52 - lift, cx + s * 0.36, cy - s * 0.25 - lift * (1 - abierto)], fill=(200, 200, 210), width=int(s * 0.13))
    d.line([cx - s * 0.36, cy - s * 0.52 - lift, cx - s * 0.36, cy - s * 0.25], fill=(200, 200, 210), width=int(s * 0.13))
    d.rounded_rectangle([cx - s * 0.6, cy - s * 0.3, cx + s * 0.6, cy + s * 0.65], int(s * 0.14), fill=color)
    d.ellipse([cx - s * 0.1, cy + s * 0.05, cx + s * 0.1, cy + s * 0.25], fill=(40, 30, 20))
    d.rectangle([cx - s * 0.04, cy + s * 0.18, cx + s * 0.04, cy + s * 0.42], fill=(40, 30, 20))

def pin(d, x, y, s, color=(226, 60, 60)):
    d.ellipse([x - s, y - 2.6 * s, x + s, y - 0.6 * s], fill=color)
    d.polygon([(x - 0.86 * s, y - 1.3 * s), (x + 0.86 * s, y - 1.3 * s), (x, y)], fill=color)
    d.ellipse([x - 0.4 * s, y - 2.0 * s, x + 0.4 * s, y - 1.2 * s], fill=(255, 255, 255))

def escudo_guardia(im, cx, cy, s):
    """Escudo con las franjas azul, amarillo y rojo del uniforme de la Guardia Suiza."""
    lay = Image.new('RGBA', (int(2 * s), int(2.4 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    w, h = lay.size
    cols = [(38, 74, 160), (240, 190, 40), (200, 40, 45), (240, 190, 40), (38, 74, 160)]
    sw = w / len(cols)
    for i, c in enumerate(cols):
        d.rectangle([i * sw, 0, (i + 1) * sw, h], fill=c)
    mask = Image.new('L', lay.size, 0)
    md = ImageDraw.Draw(mask)
    md.polygon([(0, 0), (w, 0), (w, h * 0.55), (w / 2, h), (0, h * 0.55)], fill=255)
    lay.putalpha(mask)
    d2 = ImageDraw.Draw(lay)
    d2.line([(0, 0), (w, 0), (w, h * 0.55), (w / 2, h - 2), (0, h * 0.55), (0, 0)], fill=GOLD, width=max(4, int(s * 0.06)))
    im.alpha_composite(lay, (int(cx - w / 2), int(cy - h / 2)))

def llave(lay, cx, cy, s, color):
    d = ImageDraw.Draw(lay)
    d.ellipse([cx - 0.32 * s, cy - 1.0 * s, cx + 0.32 * s, cy - 0.36 * s], outline=color, width=int(0.11 * s))
    d.rectangle([cx - 0.06 * s, cy - 0.4 * s, cx + 0.06 * s, cy + 0.95 * s], fill=color)
    d.rectangle([cx + 0.06 * s, cy + 0.55 * s, cx + 0.3 * s, cy + 0.68 * s], fill=color)
    d.rectangle([cx + 0.06 * s, cy + 0.78 * s, cx + 0.3 * s, cy + 0.92 * s], fill=color)

def llaves_cruzadas(im, cx, cy, s):
    for ang, col in [(-35, (226, 182, 72)), (35, (205, 210, 220))]:
        lay = Image.new('RGBA', (int(3 * s), int(3 * s)), (0, 0, 0, 0))
        llave(lay, lay.width / 2, lay.height / 2, s, col)
        lay = lay.rotate(ang, resample=Image.BICUBIC)
        im.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))

def guardia(d, x, y, s, color=(226, 182, 72)):
    """Pictograma de un guardia: cabeza con penacho rojo y hombros (cabe en una fila de ~1,2 s)."""
    d.pieslice([x - 0.42 * s, y - 0.12 * s, x + 0.42 * s, y + 0.62 * s], 180, 360, fill=color)
    d.ellipse([x - 0.2 * s, y - 0.5 * s, x + 0.2 * s, y - 0.1 * s], fill=color)
    d.polygon([(x - 0.08 * s, y - 0.46 * s), (x + 0.08 * s, y - 0.46 * s), (x + 0.02 * s, y - 0.72 * s)], fill=(214, 50, 50))

# ---------- mapas ----------
def proyecta(lon, lat, caja, rect):
    lon0, lat0, lon1, lat1 = caja
    x0, y0, x1, y1 = rect
    latm = math.radians((lat0 + lat1) / 2)
    kx = (x1 - x0) / ((lon1 - lon0) * math.cos(latm))
    ky = (y1 - y0) / (lat1 - lat0)
    k = min(kx, ky)
    cxm, cym = (x0 + x1) / 2, (y0 + y1) / 2
    lonc, latc = (lon0 + lon1) / 2, (lat0 + lat1) / 2
    return cxm + (lon - lonc) * math.cos(latm) * k, cym - (lat - latc) * k

def dibuja_mapa(im, paises, caja, rect, resalta=None, mar=(23, 38, 66), tierra=(122, 104, 74), tierra_res=(201, 176, 128), borde=(70, 60, 45)):
    d = ImageDraw.Draw(im)
    for p in paises:
        col = tierra_res if (resalta and p['name'] in resalta) else tierra
        for ring in p['rings']:
            pts = [proyecta(lo, la, caja, rect) for lo, la in ring]
            if len(pts) > 2:
                d.polygon(pts, fill=col, outline=borde)

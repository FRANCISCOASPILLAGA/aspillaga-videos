# -*- coding: utf-8 -*-
"""Pizarra 2D de La Pizarra del Hincha (PIL): cancha cenital, jugadores, flechas y textos.
Se dibuja a escala SS (supermuestreo) y se reduce al final."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

GF = '/usr/share/fonts/truetype/google-fonts/'
ANTON = GF + 'ofl/anton/Anton-Regular.ttf'
POP_B = GF + 'Poppins-Bold.ttf'
POP_M = GF + 'Poppins-Medium.ttf'
POP_SB = GF + 'Poppins-SemiBold.ttf'
_fc = {}


def F(path, size):
    k = (path, int(size))
    if k not in _fc:
        try:
            _fc[k] = ImageFont.truetype(path, int(size))
        except OSError:
            _fc[k] = ImageFont.truetype(POP_B, int(size))
    return _fc[k]


def hexc(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def grad_v(w, h, c1, c2):
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    c1, c2 = hexc(c1), hexc(c2)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(4)))
    return im


class Cancha:
    """Cancha cenital: (mx, my) en metros; mx 0..68 a lo ancho, my 0.. desde la línea de meta de ARRIBA."""

    def __init__(self, x0, y0, ppm, largo=50.0, ancho=68.0):
        self.x0, self.y0, self.ppm, self.largo, self.ancho = x0, y0, ppm, largo, ancho

    def p(self, mx, my):
        return (self.x0 + mx * self.ppm, self.y0 + my * self.ppm)

    def dibujar(self, im, estilo='noche', rayas=5.0):
        d = ImageDraw.Draw(im, 'RGBA')
        W = self.ancho * self.ppm
        H = self.largo * self.ppm
        if estilo == 'noche':
            c_a, c_b = hexc('#0F4A24'), hexc('#0C3D1E')
        elif estilo == 'lluvia':
            c_a, c_b = hexc('#1F5E3A'), hexc('#1A5233')
        else:
            c_a, c_b = hexc('#2E8B3E'), hexc('#287A36')
        n = int(math.ceil(self.largo / rayas))
        for i in range(n):
            y1 = self.y0 + i * rayas * self.ppm
            y2 = min(self.y0 + H, y1 + rayas * self.ppm)
            d.rectangle([self.x0 - 0.0, y1, self.x0 + W, y2], fill=c_a if i % 2 == 0 else c_b)
        # luz de torres (viñeta)
        luz = Image.new('L', im.size, 0)
        ld = ImageDraw.Draw(luz)
        cx, cy = self.x0 + W / 2, self.y0 + H * 0.45
        for k in range(30, 0, -1):
            r = k / 30.0
            ld.ellipse([cx - W * 0.75 * r, cy - H * 0.75 * r, cx + W * 0.75 * r, cy + H * 0.75 * r],
                       fill=int(70 * (1 - r)))
        brillo = Image.new('RGBA', im.size, (255, 255, 230, 0))
        brillo.putalpha(luz.filter(ImageFilter.GaussianBlur(40)))
        im.alpha_composite(brillo)
        d = ImageDraw.Draw(im, 'RGBA')
        lw = max(2, int(0.16 * self.ppm))
        blanco = (255, 255, 255, 215)
        # perímetro visible (bandas y línea de meta)
        d.line([self.p(0, self.largo), self.p(0, 0), self.p(68, 0), self.p(68, self.largo)], fill=blanco, width=lw)
        # área grande y chica
        d.rectangle([self.p(34 - 20.16, 0), self.p(34 + 20.16, 16.5)], outline=blanco, width=lw)
        d.rectangle([self.p(34 - 9.16, 0), self.p(34 + 9.16, 5.5)], outline=blanco, width=lw)
        px, py = self.p(34, 11)
        r = 0.35 * self.ppm
        d.ellipse([px - r, py - r, px + r, py + r], fill=blanco)
        # medialuna (arco fuera del área): centro en el punto penal, radio 9.15
        R = 9.15 * self.ppm
        ang = math.degrees(math.acos(5.5 / 9.15))
        d.arc([px - R, py - R, px + R, py + R], start=90 - ang, end=90 + ang, fill=blanco, width=lw)
        # arco con red (encima de la línea de meta)
        gx1, gy = self.p(34 - 3.66, 0)
        gx2, _ = self.p(34 + 3.66, 0)
        prof = 2.0 * self.ppm
        d.rectangle([gx1, gy - prof, gx2, gy], fill=(230, 240, 255, 40))
        paso = 0.55 * self.ppm
        xx = gx1
        while xx <= gx2:
            d.line([(xx, gy - prof), (xx, gy)], fill=(255, 255, 255, 90), width=1)
            xx += paso
        yy = gy - prof
        while yy <= gy:
            d.line([(gx1, yy), (gx2, yy)], fill=(255, 255, 255, 90), width=1)
            yy += paso
        d.rectangle([gx1, gy - prof, gx2, gy], outline=(255, 255, 255, 255), width=lw + 2)
        # banderines de córner
        for cx_ in (0, 68):
            x, y = self.p(cx_, 0)
            d.arc([x - 1 * self.ppm, y - 1 * self.ppm, x + 1 * self.ppm, y + 1 * self.ppm],
                  start=0 if cx_ == 0 else 90, end=90 if cx_ == 0 else 180, fill=blanco, width=lw)


def jugador(im, c, mx, my, color, borde, num, num_col='#0A0A0A', r_m=1.35, escala=1.0, alpha=255, halo=None):
    d = ImageDraw.Draw(im, 'RGBA')
    x, y = c.p(mx, my)
    r = r_m * c.ppm * escala
    # sombra
    d.ellipse([x - r * 0.95 + r * 0.25, y - r * 0.55 + r * 0.75, x + r * 0.95 + r * 0.25, y + r * 0.55 + r * 0.75],
              fill=(0, 0, 0, int(110 * alpha / 255)))
    if halo:
        hr = r * 1.55
        d.ellipse([x - hr, y - hr, x + hr, y + hr], outline=hexc(halo, int(230 * alpha / 255)), width=max(3, int(r * 0.16)))
    d.ellipse([x - r, y - r, x + r, y + r], fill=hexc(color, alpha), outline=hexc(borde, alpha), width=max(3, int(r * 0.17)))
    if num is not None:
        f = F(ANTON, r * 1.15)
        t = str(num)
        bb = d.textbbox((0, 0), t, font=f)
        d.text((x - (bb[2] + bb[0]) / 2, y - (bb[3] + bb[1]) / 2), t, font=f, fill=hexc(num_col, alpha))


def balon(im, c, mx, my, escala=1.0):
    d = ImageDraw.Draw(im, 'RGBA')
    x, y = c.p(mx, my)
    r = 0.62 * c.ppm * escala
    d.ellipse([x - r + r * 0.3, y - r + r * 0.5, x + r + r * 0.3, y + r + r * 0.5], fill=(0, 0, 0, 120))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=max(2, int(r * 0.18)))
    rr = r * 0.38
    d.regular_polygon((x, y, rr), 5, fill=(25, 25, 25, 255))


def bezier(p0, p1, p2, n=60):
    out = []
    for i in range(n + 1):
        t = i / n
        a = (1 - t) ** 2
        b = 2 * (1 - t) * t
        cc = t * t
        out.append((a * p0[0] + b * p1[0] + cc * p2[0], a * p0[1] + b * p1[1] + cc * p2[1]))
    return out


def punta(d, pa, pb, col, tam):
    ang = math.atan2(pb[1] - pa[1], pb[0] - pa[0])
    x, y = pb
    pts = [(x + math.cos(ang) * tam * 0.35, y + math.sin(ang) * tam * 0.35),
           (x + math.cos(ang + 2.55) * tam, y + math.sin(ang + 2.55) * tam),
           (x + math.cos(ang - 2.55) * tam, y + math.sin(ang - 2.55) * tam)]
    d.polygon(pts, fill=col)


def flecha(im, pts, col, ancho, discontinua=False, prog=1.0, sombra=True, tam=None):
    """pts en píxeles. prog = fracción dibujada (animación)."""
    d = ImageDraw.Draw(im, 'RGBA')
    if prog <= 0:
        return
    # recorta por longitud
    L = [0.0]
    for i in range(1, len(pts)):
        L.append(L[-1] + math.dist(pts[i - 1], pts[i]))
    tot = L[-1] * prog
    q = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] <= tot:
            q.append(pts[i])
        else:
            seg = L[i] - L[i - 1]
            t = (tot - L[i - 1]) / seg if seg else 0
            q.append((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * t, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * t))
            break
    tam = tam or ancho * 3.2
    # acorta el trazo para que la punta no se empaste
    if len(q) >= 2:
        fin = q[-1]
        prev = q[-2]
        k = len(q) - 2
        while k > 0 and math.dist(q[k], fin) < tam * 0.6:
            k -= 1
        prev = q[k]
        cuerpo = q[:k + 1] + [((prev[0] + fin[0]) / 2 if math.dist(prev, fin) > tam else prev[0],
                              (prev[1] + fin[1]) / 2 if math.dist(prev, fin) > tam else prev[1])]
    else:
        return
    if sombra:
        sh = [(x + ancho * 0.35, y + ancho * 0.5) for x, y in q]
        _trazo(d, sh, (0, 0, 0, 110), ancho, discontinua)
    _trazo(d, q[:-1] if len(q) > 2 else q, col, ancho, discontinua)
    punta(d, prev, fin, col, tam)


def _trazo(d, q, col, ancho, discontinua):
    if not discontinua:
        d.line(q, fill=col, width=int(ancho), joint='curve')
        r = ancho / 2
        for p in (q[0],):
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)
        return
    dash, gap = ancho * 2.4, ancho * 1.6
    acc, on = 0.0, True
    for i in range(1, len(q)):
        a, b = q[i - 1], q[i]
        seg = math.dist(a, b)
        pos = 0.0
        while pos < seg:
            lim = dash if on else gap
            paso = min(lim - acc, seg - pos)
            t1, t2 = pos / seg, (pos + paso) / seg
            if on:
                d.line([(a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1),
                        (a[0] + (b[0] - a[0]) * t2, a[1] + (b[1] - a[1]) * t2)], fill=col, width=int(ancho))
            pos += paso
            acc += paso
            if acc >= lim - 1e-6:
                acc, on = 0.0, not on


def pildora(im, cx, cy, texto, font, fg, bg, pad_x=22, pad_y=10, borde=None, ancla='c'):
    d = ImageDraw.Draw(im, 'RGBA')
    bb = d.textbbox((0, 0), texto, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    if ancla == 'c':
        x1 = cx - w / 2 - pad_x
    elif ancla == 'l':
        x1 = cx
    else:
        x1 = cx - w - 2 * pad_x
    y1 = cy - h / 2 - pad_y
    x2, y2 = x1 + w + 2 * pad_x, y1 + h + 2 * pad_y
    d.rounded_rectangle([x1, y1, x2, y2], radius=(y2 - y1) / 2, fill=bg, outline=borde,
                        width=3 if borde else 0)
    d.text((x1 + pad_x - bb[0], y1 + pad_y - bb[1]), texto, font=font, fill=fg)
    return (x1, y1, x2, y2)


def texto_contorno(im, xy, texto, font, fill, stroke=8, stroke_fill=(0, 0, 0, 255), ancla='mt'):
    d = ImageDraw.Draw(im, 'RGBA')
    d.text(xy, texto, font=font, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill, anchor=ancla)


def circulo_num(im, x, y, n, r, bg='#FFD400', fg='#111111'):
    d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], fill=(0, 0, 0, 160))
    d.ellipse([x - r, y - r, x + r, y + r], fill=hexc(bg), outline=(17, 17, 17, 255), width=max(2, int(r * 0.12)))
    f = F(ANTON, r * 1.3)
    d.text((x, y + r * 0.04), str(n), font=f, fill=hexc(fg), anchor='mm')

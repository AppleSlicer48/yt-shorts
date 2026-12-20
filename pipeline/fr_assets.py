"""Props and settings for 'Fritos Started With a $100 Deal' (2026-12-20). Generic stand-ins, no logos."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX, plate_img
from scenes import _ss, _down, dk, lt, put, floor_shadow, finish_plate, wood_floor, window
from cartoon import person, PRESETS, paste_person, talk_frame
from kk_assets import Ov
from dh_assets import (P, u_, soft_light, shade_rect, stext, cache, number_chip, vintage_car, put_vcar, mainstreet_plate,
                       GOLD, REDC, CREAM, INKC)

SS2 = 2
CHIP = (226, 164, 62)
CHIP_D = (176, 112, 36)
CHIP_L = (246, 204, 112)
BAGY = (250, 196, 40)
BAGR = (214, 46, 40)
MONEY = (118, 170, 110)
MONEY_D = (62, 110, 66)
CHEESE = (250, 128, 30)

# ---------------------------------------------------------------- people
TEEN = dict(PRESETS['girl'])
FRIEND = dict(PRESETS['boy'], skin='brown', hat=None, hair='curly', hair_color=(30, 22, 18), top=(90, 160, 230), bottom=(60, 70, 120))
ELMER = dict(skin='light', hair='side', hair_color=(80, 55, 35), top=(250, 250, 246), bottom=(70, 70, 80), tie=(40, 70, 140),
             apron=(250, 250, 248))
ELMER_SHIRT = dict(ELMER, apron=None)
ELMER_SUIT = dict(skin='light', hair='side', hair_color=(80, 55, 35), top=(92, 96, 110), bottom=(70, 74, 88), tie=(180, 50, 50),
                  hat='fedora', hat_color=(70, 66, 70))
COOK = dict(skin='medium', hair='short', hair_color=(30, 24, 22), top=(220, 90, 60), bottom=(60, 60, 75), apron=(248, 246, 238),
            mustache=True)
MOM = dict(skin='light', hair='bun', hair_color=(150, 128, 112), top=(110, 150, 200), bottom=(80, 110, 160), dress=True)
MOM_APRON = dict(MOM, apron=(250, 236, 236))
PAWNER = dict(PRESETS['salesman'], skin='tan', hat=None, hair='side', hair_color=(60, 50, 45), top=(120, 90, 70), tie=(160, 40, 40),
              glasses=True, mustache=True)
SUIT1 = dict(PRESETS['boss'], top=(40, 44, 60))
SUIT2 = dict(PRESETS['boss'], skin='brown', hair='short', hair_color=(30, 24, 20), top=(70, 70, 80), tie=(60, 120, 200))
SUIT3 = dict(PRESETS['boss'], skin='tan', hair='bun', hair_color=(40, 28, 24), top=(120, 50, 70), tie=None, dress=True)
LAYMAN = dict(skin='light', hair='side', hair_color=(40, 34, 30), top=(60, 70, 120), bottom=(50, 56, 90), tie=(240, 200, 60),
              hat='fedora', hat_color=(40, 46, 70))
KID = dict(PRESETS['kid'], top=(80, 170, 90), hat='cap', hat_color=(60, 90, 200))
LABCOOK = dict(PRESETS['chef'], skin='brown', mustache=False, apron=(250, 128, 30), hair_color=(20, 18, 18))


# ---------------------------------------------------------------- small helpers
def _ssi(w, h):
    im = Image.new('RGBA', (int(w * SS2), int(h * SS2)), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _dn(im):
    return im.resize((max(1, im.width // SS2), max(1, im.height // SS2)), Image.LANCZOS)


def _shadowed(im, blur=10, off=(0, 10), a=110):
    """add a soft drop shadow under a sprite (returns new sprite)"""
    pad = blur * 3
    out = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    m = im.getchannel('A').point(lambda v: int(v * a / 255))
    blk = Image.new('RGBA', im.size, (0, 0, 0, 255))
    blk.putalpha(m)
    sh.paste(blk, (pad + off[0], pad + off[1]), blk)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(sh)
    out.alpha_composite(im, (pad, pad))
    return out


def ftext(d, xy, txt, size, fill, anchor='mm', serif=False, stroke=0, stroke_fill=None):
    f = font(size, FONT_SERIF) if serif else font(size)
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)


# ---------------------------------------------------------------- chips + bags
def corn_chip(w=120, seed=0, salted=True, cheese=False):
    """a thick curled corn chip (generic), seen from above at a slight angle"""
    key = ('cchip', int(w), seed, salted, cheese)

    def mk():
        rng = np.random.default_rng(seed)
        h = int(w * 0.62)
        im, d = _ssi(w + 10, h + 10)
        s = SS2
        base = CHEESE if cheese else CHIP
        x0, y0, x1, y1 = 5 * s, 5 * s, (w + 5) * s, (h + 5) * s
        # curl: lower darker band, top lighter
        d.rounded_rectangle([x0, y0, x1, y1], radius=int(h * 0.42 * s), fill=dk(base, 0.82))
        d.rounded_rectangle([x0 + 3 * s, y0, x1 - 3 * s, y1 - int(h * 0.2 * s)], radius=int(h * 0.4 * s), fill=base)
        d.rounded_rectangle([x0 + int(w * 0.15 * s), y0 + int(h * 0.12 * s), x1 - int(w * 0.18 * s), y0 + int(h * 0.36 * s)],
                            radius=int(h * 0.15 * s), fill=lt(base, 0.35))
        # ridges
        for k in range(5):
            xx = x0 + (k + 1) * (x1 - x0) / 6 + rng.uniform(-4, 4) * s
            d.line([(xx, y0 + int(h * 0.15 * s)), (xx + 4 * s, y1 - int(h * 0.15 * s))], fill=dk(base, 0.78), width=int(max(2, w * 0.03) * s))
        # toasted specks
        for k in range(int(w / 8)):
            px, py = rng.uniform(x0 + w * 0.08 * s, x1 - w * 0.08 * s), rng.uniform(y0 + h * 0.1 * s, y1 - h * 0.16 * s)
            r = rng.uniform(1.2, 2.6) * s * w / 120
            d.ellipse([px - r, py - r, px + r, py + r], fill=dk(base, 0.62))
        if salted:
            for k in range(int(w / 10)):
                px, py = rng.uniform(x0 + w * 0.08 * s, x1 - w * 0.08 * s), rng.uniform(y0 + h * 0.1 * s, y1 - h * 0.2 * s)
                r = rng.uniform(1.4, 2.4) * s * w / 120
                d.rectangle([px - r, py - r, px + r, py + r], fill=(255, 255, 250))
        d.rounded_rectangle([x0, y0, x1, y1], radius=int(h * 0.42 * s), outline=dk(base, 0.55), width=int(max(2, w * 0.025) * s))
        return _dn(im)
    return cache(key, mk)


def cheese_puff(w=140, seed=0):
    key = ('cpuff', int(w), seed)

    def mk():
        rng = np.random.default_rng(seed + 11)
        h = int(w * 0.55)
        im, d = _ssi(w + 20 + h, h + 30)
        s = SS2
        pts = []
        n = 9
        for k in range(n):
            u = k / (n - 1)
            x = (10 + h * 0.5 + u * w) * s
            y = (15 + h / 2 + math.sin(u * 3.2 + seed) * h * 0.25) * s
            pts.append((x, y))
        for (x, y) in pts:
            r = (h * 0.32 + rng.uniform(-4, 6)) * s
            d.ellipse([x - r, y - r, x + r, y + r], fill=dk(CHEESE, 0.8))
        for (x, y) in pts:
            r = (h * 0.28 + rng.uniform(-4, 5)) * s
            d.ellipse([x - r, y - r - 4 * s, x + r, y + r - 4 * s], fill=CHEESE)
            d.ellipse([x - r * 0.5, y - r * 0.7, x + r * 0.2, y - r * 0.2], fill=lt(CHEESE, 0.4))
        for k in range(int(w / 6)):
            x, y = pts[rng.integers(0, n)]
            x += rng.uniform(-h * 0.3, h * 0.3) * s
            y += rng.uniform(-h * 0.3, h * 0.2) * s
            r = 2.2 * s
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 210, 120))
        return _dn(im)
    return cache(key, mk)


def potato_chip(w=150, seed=0):
    key = ('pchip', int(w), seed)

    def mk():
        rng = np.random.default_rng(seed + 5)
        h = int(w * 0.8)
        im, d = _ssi(w + 10, h + 10)
        s = SS2
        pts = []
        for k in range(16):
            a = k / 16 * 2 * math.pi
            r = 1 + rng.uniform(-0.1, 0.08)
            pts.append(((5 + w / 2 + math.cos(a) * w / 2 * r) * s, (5 + h / 2 + math.sin(a) * h / 2 * r) * s))
        d.polygon(pts, fill=(250, 214, 120), outline=(200, 150, 60))
        d.ellipse([(5 + w * 0.25) * s, (5 + h * 0.2) * s, (5 + w * 0.6) * s, (5 + h * 0.45) * s], fill=(255, 236, 170))
        for k in range(6):
            x, y = rng.uniform(w * 0.2, w * 0.8) * s, rng.uniform(h * 0.2, h * 0.8) * s
            d.ellipse([x - 4 * s, y - 3 * s, x + 4 * s, y + 3 * s], fill=(220, 170, 80))
        return _dn(im)
    return cache(key, mk)


def chip_bag(w=520, label='CORN CHIPS', col=BAGY, band=BAGR, price=None, art='corn', open_top=False, vintage=False):
    """generic pillow snack bag: crimped top + bottom, banner label, illustrated chip art. Returns sprite."""
    key = ('cbag', int(w), label, col, band, price, art, open_top, vintage)

    def mk():
        h = int(w * 1.42)
        im, d = _ssi(w + 40, h + 40)
        s = SS2
        x0, y0, x1, y1 = 20 * s, 20 * s, (w + 20) * s, (h + 20) * s
        cr = int(h * 0.07 * s)
        # pillow body
        body = [(x0 + 8 * s, y0 + cr), (x1 - 8 * s, y0 + cr), (x1 + 4 * s, (y0 + y1) / 2), (x1 - 8 * s, y1 - cr),
                (x0 + 8 * s, y1 - cr), (x0 - 4 * s, (y0 + y1) / 2)]
        d.polygon(body, fill=col)
        # crimp strips
        for yy0, yy1 in ((y0, y0 + cr), (y1 - cr, y1)):
            d.rectangle([x0 + 8 * s, yy0, x1 - 8 * s, yy1], fill=dk(col, 0.88))
            for k in range(0, int((x1 - x0) / s), 16):
                d.line([(x0 + (8 + k) * s, yy0), (x0 + (8 + k) * s, yy1)], fill=dk(col, 0.7), width=int(3 * s))
        if open_top:
            d.polygon([(x0 + 8 * s, y0 + cr), (x1 - 8 * s, y0 + cr), (x1 - 30 * s, y0 + cr + 40 * s), (x0 + 30 * s, y0 + cr + 40 * s)],
                      fill=dk(col, 0.45))
        # side shading
        d.polygon([(x0 - 4 * s, (y0 + y1) / 2), (x0 + 8 * s, y0 + cr), (x0 + 50 * s, y0 + cr), (x0 + 40 * s, (y0 + y1) / 2),
                   (x0 + 50 * s, y1 - cr), (x0 + 8 * s, y1 - cr)], fill=dk(col, 0.9))
        d.polygon([(x1 + 4 * s, (y0 + y1) / 2), (x1 - 8 * s, y0 + cr), (x1 - 40 * s, y0 + cr), (x1 - 30 * s, (y0 + y1) / 2),
                   (x1 - 40 * s, y1 - cr), (x1 - 8 * s, y1 - cr)], fill=dk(col, 0.82))
        # glossy highlight
        d.rounded_rectangle([x0 + 60 * s, y0 + cr + 20 * s, x0 + 90 * s, y1 - cr - 40 * s], radius=int(14 * s), fill=lt(col, 0.45))
        # label banner
        by0 = y0 + int(h * 0.2 * s)
        bh = int(h * 0.17 * s)
        d.polygon([(x0 + 14 * s, by0 + 12 * s), (x1 - 14 * s, by0), (x1 - 14 * s, by0 + bh - 12 * s), (x0 + 14 * s, by0 + bh)],
                  fill=band, outline=dk(band, 0.6))
        size = int(w * 0.13)
        f = font(size * s, FONT_SERIF if vintage else FONT_BLACK)
        while f.getlength(label) > (x1 - x0) * 0.84 and size > 20:
            size -= 2
            f = font(size * s, FONT_SERIF if vintage else FONT_BLACK)
        d.text(((x0 + x1) / 2, by0 + bh / 2 + 3 * s), label, font=f, fill=(255, 250, 235), anchor='mm', stroke_width=int(3 * s),
               stroke_fill=dk(band, 0.5))
        # art: a pile of chips + corn cob
        cy = y0 + int(h * 0.62 * s)
        if art == 'corn':
            # corn cob
            cx = x0 + int(w * 0.72 * s)
            d.ellipse([cx - 50 * s, cy - 150 * s, cx + 50 * s, cy + 110 * s], fill=(250, 215, 70), outline=(200, 150, 30), width=int(4 * s))
            for r in range(9):
                for c in range(3):
                    kx = cx - 30 * s + c * 30 * s
                    ky = cy - 120 * s + r * 25 * s
                    d.ellipse([kx - 11 * s, ky - 9 * s, kx + 11 * s, ky + 9 * s], fill=(255, 228, 100), outline=(220, 170, 40))
            d.polygon([(cx - 60 * s, cy + 140 * s), (cx - 50 * s, cy - 40 * s), (cx + 10 * s, cy + 120 * s)], fill=(110, 170, 70))
            d.polygon([(cx + 60 * s, cy + 140 * s), (cx + 50 * s, cy - 30 * s), (cx - 5 * s, cy + 120 * s)], fill=(90, 150, 60))
        # chip pile
        rng = np.random.default_rng(4)
        sp = None
        for k in range(9):
            if art == 'puff':
                cw = int(w * 0.26)
                cs = cheese_puff(cw, k).resize((cheese_puff(cw, k).width * s, cheese_puff(cw, k).height * s))
            elif art == 'potato':
                cw = int(w * 0.26)
                cs = potato_chip(cw, k).resize((potato_chip(cw, k).width * s, potato_chip(cw, k).height * s))
            else:
                cw = int(w * 0.22)
                cs = corn_chip(cw, k).resize((corn_chip(cw, k).width * s, corn_chip(cw, k).height * s))
            cs = cs.rotate(rng.uniform(-40, 40), expand=True, resample=Image.BICUBIC)
            px = x0 + int((0.16 + 0.12 * (k % 4) + (0.06 if k >= 4 else 0)) * w * s)
            py = cy + int((0.0 + 0.07 * (k // 4)) * h * s) - (80 * s if art != 'corn' else 0)
            if art != 'corn':
                px += int(0.12 * w * s)
            im.alpha_composite(cs, (int(px - cs.width / 2), int(py - cs.height / 2)))
        if price:
            # round price burst
            px, py = x0 + int(w * 0.25 * s), y0 + int(h * 0.5 * s)
            r = int(w * 0.13 * s)
            pts = []
            for j in range(24):
                a = j * math.pi / 12
                rr = r if j % 2 == 0 else r * 0.84
                pts.append((px + math.cos(a) * rr, py + math.sin(a) * rr))
            d.polygon(pts, fill=(255, 255, 255), outline=band)
            ftext(d, (px, py), price, int(w * 0.09 * s), band)
        return _shadowed(_dn(im), 12, (0, 14), 90)
    return cache(key, mk)


def price_tag(w=360, txt='$100'):
    key = ('ptag', int(w), txt)

    def mk():
        h = int(w * 0.55)
        im, d = _ssi(w + 30, h + 30)
        s = SS2
        x0, y0, x1, y1 = 15 * s, 15 * s, (w + 15) * s, (h + 15) * s
        d.polygon([(x0, (y0 + y1) / 2), (x0 + h * 0.35 * s, y0), (x1, y0), (x1, y1), (x0 + h * 0.35 * s, y1)], fill=(255, 250, 235),
                  outline=(150, 110, 60))
        d.ellipse([x0 + h * 0.2 * s, (y0 + y1) / 2 - 12 * s, x0 + h * 0.2 * s + 24 * s, (y0 + y1) / 2 + 12 * s], fill=(150, 110, 60))
        ftext(d, ((x0 + x1) / 2 + h * 0.12 * s, (y0 + y1) / 2), txt, int(h * 0.55 * s), (210, 40, 40), serif=True)
        return _shadowed(_dn(im), 8, (0, 8), 90)
    return cache(key, mk)


def bill_100(w=420, rot=0):
    """generic green banknote with '100' (not a real design)"""
    key = ('bill', int(w))

    def mk():
        h = int(w * 0.44)
        im, d = _ssi(w + 20, h + 20)
        s = SS2
        x0, y0, x1, y1 = 10 * s, 10 * s, (w + 10) * s, (h + 10) * s
        d.rectangle([x0, y0, x1, y1], fill=(206, 228, 196), outline=MONEY_D, width=int(4 * s))
        d.rectangle([x0 + 12 * s, y0 + 12 * s, x1 - 12 * s, y1 - 12 * s], outline=MONEY, width=int(3 * s))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        d.ellipse([cx - h * 0.3 * s, cy - h * 0.36 * s, cx + h * 0.3 * s, cy + h * 0.36 * s], fill=(180, 210, 170), outline=MONEY_D,
                  width=int(3 * s))
        # simple generic face silhouette
        d.ellipse([cx - h * 0.12 * s, cy - h * 0.22 * s, cx + h * 0.12 * s, cy + h * 0.04 * s], fill=MONEY)
        d.chord([cx - h * 0.22 * s, cy + h * 0.02 * s, cx + h * 0.22 * s, cy + h * 0.42 * s], 180, 360, fill=MONEY)
        for (px, py, a) in ((x0 + 50 * s, y0 + 44 * s, 'lt'), (x1 - 50 * s, y1 - 44 * s, 'rb')):
            ftext(d, (px, py), '100', int(h * 0.22 * s), MONEY_D)
        ftext(d, (x1 - 60 * s, y0 + 40 * s), '100', int(h * 0.16 * s), MONEY_D)
        ftext(d, (x0 + 60 * s, y1 - 40 * s), '100', int(h * 0.16 * s), MONEY_D)
        return _shadowed(_dn(im), 8, (0, 8), 80)
    return cache(key, mk)


def bill_small(w=300, num='20'):
    key = ('bills', int(w), num)

    def mk():
        h = int(w * 0.44)
        im, d = _ssi(w + 20, h + 20)
        s = SS2
        x0, y0, x1, y1 = 10 * s, 10 * s, (w + 10) * s, (h + 10) * s
        d.rectangle([x0, y0, x1, y1], fill=(214, 230, 200), outline=MONEY_D, width=int(4 * s))
        d.ellipse([(x0 + x1) / 2 - h * 0.28 * s, (y0 + y1) / 2 - h * 0.32 * s, (x0 + x1) / 2 + h * 0.28 * s, (y0 + y1) / 2 + h * 0.32 * s],
                  fill=(180, 210, 170), outline=MONEY_D, width=int(3 * s))
        ftext(d, (x0 + 40 * s, y0 + 34 * s), num, int(h * 0.24 * s), MONEY_D)
        ftext(d, (x1 - 40 * s, y1 - 34 * s), num, int(h * 0.24 * s), MONEY_D)
        return _dn(im)
    return cache(key, mk)


def nickel(r=120, side='5'):
    key = ('nickel', int(r), side)

    def mk():
        im, d = _ssi(r * 2 + 20, r * 2 + 20)
        s = SS2
        c = (r + 10) * s
        R = r * s
        d.ellipse([c - R, c - R, c + R, c + R], fill=(170, 172, 178), outline=(110, 112, 120), width=int(5 * s))
        d.ellipse([c - R * 0.86, c - R * 0.86, c + R * 0.86, c + R * 0.86], fill=(206, 208, 214), outline=(150, 152, 160), width=int(3 * s))
        d.ellipse([c - R * 0.6, c - R * 0.75, c - R * 0.1, c - R * 0.3], fill=(232, 234, 240))
        if side == '5':
            ftext(d, (c, c - R * 0.05), '5¢', int(R * 0.8), (90, 92, 100))
        else:
            ftext(d, (c, c - R * 0.05), side, int(R * 0.6), (90, 92, 100))
        for k in range(48):
            a = k * 2 * math.pi / 48
            d.line([(c + math.cos(a) * R * 0.92, c + math.sin(a) * R * 0.92), (c + math.cos(a) * R, c + math.sin(a) * R)], fill=(130, 132, 140),
                   width=int(2 * s))
        return _dn(im)
    return cache(key, mk)


def recipe_card(w=460, reveal=1.0):
    key = ('rcard', int(w), round(reveal, 2))

    def mk():
        h = int(w * 0.66)
        im, d = _ssi(w + 20, h + 20)
        s = SS2
        x0, y0, x1, y1 = 10 * s, 10 * s, (w + 10) * s, (h + 10) * s
        d.rectangle([x0, y0, x1, y1], fill=(252, 248, 232), outline=(170, 150, 110), width=int(3 * s))
        d.line([(x0, y0 + h * 0.22 * s), (x1, y0 + h * 0.22 * s)], fill=(220, 90, 90), width=int(3 * s))
        for k in range(1, 6):
            yy = y0 + h * (0.22 + k * 0.13) * s
            d.line([(x0 + 10 * s, yy), (x1 - 10 * s, yy)], fill=(150, 190, 225), width=int(2 * s))
        ftext(d, ((x0 + x1) / 2, y0 + h * 0.12 * s), 'RECIPE', int(h * 0.15 * s), (150, 50, 50), serif=True)
        rng = np.random.default_rng(7)
        n = int(4 * reveal + 0.999)
        for k in range(n):
            yy = y0 + h * (0.22 + (k + 0.62) * 0.13) * s
            x = x0 + 30 * s
            xe = x1 - (110 + rng.uniform(0, 80)) * s
            pts = []
            while x < xe:
                pts.append((x, yy + rng.uniform(-7, 7) * s))
                x += rng.uniform(10, 18) * s
            d.line(pts, fill=(60, 60, 120), width=int(4 * s), joint='curve')
        # corn doodle
        cx, cy = x1 - 60 * s, y0 + h * 0.6 * s
        d.ellipse([cx - 22 * s, cy - 60 * s, cx + 22 * s, cy + 50 * s], fill=(250, 210, 80), outline=(200, 150, 40), width=int(3 * s))
        d.polygon([(cx - 30 * s, cy + 66 * s), (cx - 22 * s, cy - 8 * s), (cx + 4 * s, cy + 56 * s)], fill=(110, 170, 70))
        return _shadowed(_dn(im), 8, (0, 8), 80)
    return cache(key, mk)


def customer_list(w=380, n=7, checks=7):
    key = ('clist', int(w), n, checks)

    def mk():
        h = int(w * 1.3)
        im, d = _ssi(w + 20, h + 20)
        s = SS2
        x0, y0, x1, y1 = 10 * s, 10 * s, (w + 10) * s, (h + 10) * s
        d.rectangle([x0, y0, x1, y1], fill=(250, 246, 228), outline=(170, 150, 110), width=int(3 * s))
        ftext(d, ((x0 + x1) / 2, y0 + 50 * s), 'CUSTOMERS', int(w * 0.1 * s), (40, 40, 60), serif=True)
        d.line([(x0 + 30 * s, y0 + 90 * s), (x1 - 30 * s, y0 + 90 * s)], fill=(40, 40, 60), width=int(3 * s))
        rng = np.random.default_rng(9)
        for k in range(n):
            yy = y0 + (125 + k * (h - 150) / max(1, n)) * s
            x = x0 + 80 * s
            xe = x1 - (40 + rng.uniform(0, 110)) * s
            pts = []
            while x < xe:
                pts.append((x, yy + rng.uniform(-6, 6) * s))
                x += rng.uniform(9, 16) * s
            d.line(pts, fill=(60, 60, 110), width=int(4 * s), joint='curve')
            d.rectangle([x0 + 30 * s, yy - 14 * s, x0 + 58 * s, yy + 14 * s], outline=(90, 90, 110), width=int(3 * s))
            if k < checks:
                d.line([(x0 + 32 * s, yy), (x0 + 42 * s, yy + 12 * s), (x0 + 64 * s, yy - 20 * s)], fill=(40, 160, 70), width=int(6 * s))
        return _shadowed(_dn(im), 8, (0, 8), 80)
    return cache(key, mk)


def potato_ricer(L=560, squeeze=0.0):
    """hand press: perforated cup on a long handle, hinged plunger handle above. Horizontal; cup on the left."""
    key = ('ricer', int(L), round(squeeze, 2))

    def mk():
        h = int(L * 0.8)
        im, d = _ssi(L + 40, h + 40)
        s = SS2
        cx, cy = (20 + L * 0.2) * s, (20 + h * 0.66) * s
        cw, ch = L * 0.3 * s, L * 0.27 * s
        steel, steel_d = (196, 202, 212), (120, 126, 140)
        # lower handle
        d.rounded_rectangle([cx, cy - 16 * s, (20 + L) * s, cy + 16 * s], radius=int(16 * s), fill=steel, outline=steel_d, width=int(3 * s))
        d.rounded_rectangle([(20 + L * 0.78) * s, cy - 20 * s, (20 + L) * s, cy + 20 * s], radius=int(20 * s), fill=(170, 60, 50))
        # cup
        d.polygon([(cx - cw / 2, cy - ch * 0.5), (cx + cw / 2, cy - ch * 0.5), (cx + cw * 0.4, cy + ch * 0.5), (cx - cw * 0.4, cy + ch * 0.5)],
                  fill=steel, outline=steel_d)
        d.rectangle([cx - cw * 0.4, cy + ch * 0.44, cx + cw * 0.4, cy + ch * 0.56], fill=steel_d)
        for r in range(3):
            for c in range(5):
                hx = cx - cw * 0.3 + c * cw * 0.15
                hy = cy - ch * 0.25 + r * ch * 0.22
                d.ellipse([hx - 6 * s, hy - 6 * s, hx + 6 * s, hy + 6 * s], fill=steel_d)
        # top (plunger) handle rotates about hinge at cup top-right
        hx, hy = cx + cw * 0.5, cy - ch * 0.55
        a = math.radians(-28 + 26 * squeeze)
        ex, ey = hx + math.cos(a) * L * 0.8 * s, hy + math.sin(a) * L * 0.8 * s
        d.line([(hx, hy), (ex, ey)], fill=steel_d, width=int(34 * s))
        d.line([(hx, hy), (ex, ey)], fill=steel, width=int(26 * s))
        d.line([(hx + (ex - hx) * 0.72, hy + (ey - hy) * 0.72), (ex, ey)], fill=(170, 60, 50), width=int(36 * s))
        d.ellipse([hx - 18 * s, hy - 18 * s, hx + 18 * s, hy + 18 * s], fill=steel_d)
        # plunger disc
        py = cy - ch * 0.62 + squeeze * ch * 0.5
        d.rectangle([cx - cw * 0.42, py, cx + cw * 0.42, py + 18 * s], fill=steel_d)
        lx, ly = hx + math.cos(a) * L * 0.12 * s, hy + math.sin(a) * L * 0.12 * s
        d.line([(cx, py), (lx, ly)], fill=steel_d, width=int(12 * s))
        return _dn(im)
    return cache(key, mk)


def dough_strip(L=200, w=36):
    key = ('dough', int(L), int(w))

    def mk():
        im, d = _ssi(w + 10, L + 10)
        s = SS2
        d.rounded_rectangle([5 * s, 5 * s, (w + 5) * s, (L + 5) * s], radius=int(w * 0.4 * s), fill=(244, 222, 150), outline=(200, 170, 90),
                            width=int(3 * s))
        for k in range(3):
            xx = (5 + w * (k + 1) / 4) * s
            d.line([(xx, 10 * s), (xx, (L) * s)], fill=(225, 196, 120), width=int(3 * s))
        return _dn(im)
    return cache(key, mk)


def wedding_ring(w=260):
    key = ('ring', int(w))

    def mk():
        h = int(w * 1.15)
        im, d = _ssi(w + 20, h + 20)
        s = SS2
        cx, cy = (w / 2 + 10) * s, (h * 0.62 + 10) * s
        R, r = w * 0.45 * s, w * 0.33 * s
        d.ellipse([cx - R, cy - R * 0.92, cx + R, cy + R * 0.92], fill=(210, 160, 40))
        d.ellipse([cx - R * 0.96, cy - R * 0.88, cx + R * 0.9, cy + R * 0.84], fill=(250, 204, 70))
        d.ellipse([cx - r, cy - r * 0.92, cx + r, cy + r * 0.92], fill=(0, 0, 0, 0))
        d.arc([cx - r - 4 * s, cy - r * 0.92 - 4 * s, cx + r + 4 * s, cy + r * 0.92 + 4 * s], 200, 340, fill=(255, 236, 150), width=int(8 * s))
        # gem
        gy = cy - R * 0.92
        gw = w * 0.2 * s
        d.polygon([(cx - gw, gy - gw * 0.3), (cx + gw, gy - gw * 0.3), (cx, gy + gw * 0.9)], fill=(190, 230, 250), outline=(120, 170, 210))
        d.polygon([(cx - gw, gy - gw * 0.3), (cx - gw * 0.6, gy - gw * 0.9), (cx + gw * 0.6, gy - gw * 0.9), (cx + gw, gy - gw * 0.3)],
                  fill=(230, 248, 255), outline=(120, 170, 210))
        d.rectangle([cx - gw * 0.5, gy - gw * 0.1, cx + gw * 0.5, gy + gw * 0.05], fill=(210, 160, 40))
        return _dn(im)
    return cache(key, mk)


def twinkle(img, x, y, r, t, ph=0.0, col=(255, 255, 255)):
    k = 0.5 + 0.5 * math.sin(t * 9 + ph)
    rr = r * (0.4 + 0.6 * k)
    d = ImageDraw.Draw(img)
    d.polygon([(x, y - rr), (x + rr * 0.2, y - rr * 0.2), (x + rr, y), (x + rr * 0.2, y + rr * 0.2), (x, y + rr), (x - rr * 0.2, y + rr * 0.2),
               (x - rr, y), (x - rr * 0.2, y - rr * 0.2)], fill=col)


def salt_shaker(w=170, tilt=0.0):
    key = ('salt', int(w))

    def mk():
        h = int(w * 1.7)
        im, d = _ssi(w + 20, h + 20)
        s = SS2
        x0, y0, x1, y1 = 10 * s, 10 * s, (w + 10) * s, (h + 10) * s
        # glass body
        d.rounded_rectangle([x0, y0 + h * 0.28 * s, x1, y1], radius=int(w * 0.2 * s), fill=(222, 236, 244), outline=(150, 170, 190), width=int(4 * s))
        d.rounded_rectangle([x0 + 10 * s, y0 + h * 0.5 * s, x1 - 10 * s, y1 - 8 * s], radius=int(w * 0.16 * s), fill=(252, 252, 255))
        d.rounded_rectangle([x0 + 18 * s, y0 + h * 0.34 * s, x0 + 36 * s, y1 - 30 * s], radius=int(8 * s), fill=(255, 255, 255))
        # metal cap
        d.rounded_rectangle([x0 + 6 * s, y0, x1 - 6 * s, y0 + h * 0.3 * s], radius=int(w * 0.25 * s), fill=(196, 202, 212), outline=(120, 126, 140),
                            width=int(4 * s))
        for k in range(5):
            hx = x0 + (w * (0.25 + 0.125 * k)) * s
            d.ellipse([hx - 5 * s, y0 + 20 * s, hx + 5 * s, y0 + 30 * s], fill=(90, 96, 110))
        ftext(d, ((x0 + x1) / 2, y0 + h * 0.7 * s), 'S', int(w * 0.42 * s), (120, 140, 170))
        return _dn(im)
    return cache(key, mk)


def no_sign(img, cx, cy, r, t, t0, col=REDC):
    if t < t0:
        return
    u = ease_back(u_(t, t0, 0.3), 2.0)
    R = r * u
    d = ImageDraw.Draw(img)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(255, 255, 255), width=int(46 * u) + 1)
    d.ellipse([cx - R + 6, cy - R + 6, cx + R - 6, cy + R - 6], outline=col, width=int(30 * u) + 1)
    a = math.radians(45)
    d.line([(cx - math.cos(a) * R * 0.9, cy - math.sin(a) * R * 0.9), (cx + math.cos(a) * R * 0.9, cy + math.sin(a) * R * 0.9)], fill=col,
           width=int(30 * u) + 1)


def salad_bowl(w=380):
    key = ('salad', int(w))

    def mk():
        h = int(w * 0.75)
        im, d = _ssi(w + 20, h + 20)
        s = SS2
        cx = (w / 2 + 10) * s
        top = (10 + h * 0.4) * s
        rng = np.random.default_rng(2)
        for k in range(26):
            x = cx + rng.uniform(-w * 0.4, w * 0.4) * s
            y = top - rng.uniform(0, h * 0.35) * s
            r = rng.uniform(16, 30) * s
            c = [(90, 170, 70), (120, 190, 80), (230, 60, 50), (250, 160, 50), (70, 140, 60)][k % 5]
            d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=c, outline=dk(c, 0.7))
        d.chord([10 * s, 2 * top - (h + 10) * s, (w + 10) * s, (h + 10) * s], 0, 180, fill=(250, 250, 248), outline=(180, 180, 190), width=int(4 * s))
        d.chord([10 * s, 2 * top - (h + 10) * s + 30 * s, (w + 10) * s, (h + 10) * s - 30 * s], 30, 150, fill=(120, 180, 220))
        return _dn(im)
    return cache(key, mk)


def suitcase(w=360, open_k=0.0):
    key = ('suit', int(w), round(open_k, 2))

    def mk():
        h = int(w * 0.72)
        im, d = _ssi(w + 20, h + 80)
        s = SS2
        x0, y0, x1, y1 = 10 * s, 70 * s, (w + 10) * s, (h + 70) * s
        d.rounded_rectangle([x0, y0, x1, y1], radius=int(18 * s), fill=(150, 90, 50), outline=(90, 50, 25), width=int(5 * s))
        d.rectangle([x0, y0 + h * 0.45 * s, x1, y0 + h * 0.52 * s], fill=(110, 64, 34))
        for x in (x0 + w * 0.2 * s, x1 - w * 0.2 * s):
            d.rectangle([x - 14 * s, y0, x + 14 * s, y1], fill=(200, 160, 90))
            d.rectangle([x - 18 * s, y0 + h * 0.44 * s, x + 18 * s, y0 + h * 0.56 * s], fill=(220, 200, 120))
        d.arc([(w / 2 - 50 + 10) * s, 20 * s, (w / 2 + 50 + 10) * s, 110 * s], 180, 360, fill=(90, 50, 25), width=int(14 * s))
        # stickers
        d.ellipse([x0 + w * 0.32 * s, y0 + h * 0.6 * s, x0 + w * 0.48 * s, y0 + h * 0.85 * s], fill=(240, 200, 60))
        d.rectangle([x0 + w * 0.56 * s, y0 + h * 0.62 * s, x0 + w * 0.74 * s, y0 + h * 0.82 * s], fill=(80, 150, 120))
        return _dn(im)
    return cache(key, mk)


def sale_sign(w=460, txt1='FOR SALE', txt2='CORN CHIP BUSINESS'):
    key = ('sale', int(w), txt1, txt2)

    def mk():
        h = int(w * 0.62)
        im, d = _ssi(w + 20, h + 120)
        s = SS2
        x0, y0, x1, y1 = 10 * s, 110 * s, (w + 10) * s, (h + 110) * s
        for x in (x0 + w * 0.2 * s, x1 - w * 0.2 * s):
            d.line([(x, y0), ((x0 + x1) / 2, 10 * s)], fill=(90, 80, 70), width=int(5 * s))
        d.ellipse([(x0 + x1) / 2 - 10 * s, 0, (x0 + x1) / 2 + 10 * s, 20 * s], fill=(90, 80, 70))
        d.rectangle([x0, y0, x1, y1], fill=(255, 250, 236), outline=(190, 40, 40), width=int(10 * s))
        ftext(d, ((x0 + x1) / 2, y0 + h * 0.38 * s), txt1, int(h * 0.23 * s), (200, 40, 40), serif=True)
        f2 = int(h * 0.12 * s)
        ftext(d, ((x0 + x1) / 2, y0 + h * 0.74 * s), txt2, f2, (60, 50, 50), serif=True)
        return _shadowed(_dn(im), 8, (0, 10), 90)
    return cache(key, mk)


def fry_pot(w=520, chips=0, t=0.0):
    """big black frying pot of hot oil seen from slightly above, with chips floating"""
    h = int(w * 0.62)
    im, d = _ssi(w + 20, h + 20)
    s = SS2
    cx = (w / 2 + 10) * s
    ty = (10 + h * 0.22) * s
    # body
    d.rectangle([20 * s, ty, (w) * s, (h) * s], fill=(52, 50, 54))
    d.chord([20 * s, (h * 0.75) * s, w * s, (h + 8) * s], 0, 180, fill=(52, 50, 54))
    d.rectangle([28 * s, ty + 10 * s, 60 * s, h * s - 20 * s], fill=(80, 78, 84))
    # rim + oil
    d.ellipse([10 * s, ty - h * 0.2 * s, (w + 10) * s, ty + h * 0.2 * s], fill=(70, 68, 74), outline=(30, 30, 34), width=int(4 * s))
    d.ellipse([28 * s, ty - h * 0.16 * s, (w - 8) * s, ty + h * 0.16 * s], fill=(214, 160, 50))
    d.ellipse([60 * s, ty - h * 0.1 * s, (w * 0.5) * s, ty], fill=(236, 190, 80))
    im = _dn(im)
    dd = ImageDraw.Draw(im)
    oy = ty / s
    rng = np.random.default_rng(1)
    for k in range(14):
        ph = (t * 1.6 + k * 0.37) % 1
        bx = rng.uniform(40, w - 30)
        by = oy + rng.uniform(-h * 0.12, h * 0.1)
        r = 4 + 9 * ph
        dd.ellipse([bx - r, by - r * 0.6, bx + r, by + r * 0.6], outline=(255, 230, 150), width=3)
    for k in range(chips):
        c = corn_chip(int(w * 0.16), k)
        c = c.rotate(rng.uniform(-30, 30) + 6 * math.sin(t * 3 + k), expand=True)
        x = 70 + (k % 5) * (w - 140) / 4 + rng.uniform(-14, 14)
        y = oy - 20 + (k // 5) * 30 + 6 * math.sin(t * 4 + k)
        im.alpha_composite(c, (int(x - c.width / 2), int(y - c.height / 2)))
    return im


def sizzle(img, cx, cy, w, t, n=8):
    ov = Ov(img, cx - w, cy - 320, cx + w, cy + 40)
    for k in range(n):
        ph = (t * 1.3 + k / n) % 1
        x = cx + (k - n / 2) * w / n * 1.4 + 20 * math.sin(t * 3 + k)
        y = cy - ph * 300
        r = 30 + 30 * ph
        ov.d.ellipse(ov.b([x - r, y - r, x + r, y + r]), fill=(255, 255, 255, int(110 * (1 - ph))))
    ov.commit(blur=10)


def sundae(w=260):
    key = ('sundae', int(w))

    def mk():
        h = int(w * 1.5)
        im, d = _ssi(w + 20, h + 20)
        s = SS2
        cx = (w / 2 + 10) * s
        # glass
        d.polygon([(cx - w * 0.42 * s, h * 0.45 * s), (cx + w * 0.42 * s, h * 0.45 * s), (cx + w * 0.1 * s, h * 0.78 * s), (cx - w * 0.1 * s, h * 0.78 * s)],
                  fill=(226, 240, 248), outline=(160, 190, 210))
        d.rectangle([cx - 10 * s, h * 0.78 * s, cx + 10 * s, h * 0.95 * s], fill=(210, 230, 240))
        d.ellipse([cx - w * 0.3 * s, h * 0.92 * s, cx + w * 0.3 * s, (h + 6) * s], fill=(210, 230, 240), outline=(160, 190, 210))
        # scoops
        for (dx, dy, c) in ((-0.17, 0.36, (250, 220, 230)), (0.17, 0.36, (250, 244, 220)), (0.0, 0.24, (150, 90, 60))):
            x, y, r = cx + dx * w * s, dy * h * s, w * 0.22 * s
            d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=dk(c, 0.8), width=int(3 * s))
        # cherry
        d.ellipse([cx - 20 * s, h * 0.06 * s, cx + 20 * s, h * 0.06 * s + 40 * s], fill=(220, 30, 50))
        d.line([(cx, h * 0.07 * s), (cx + 20 * s, 10 * s)], fill=(90, 60, 30), width=int(4 * s))
        return _dn(im)
    return cache(key, mk)


def ice_scoop_cone(w=180):
    key = ('cone', int(w))

    def mk():
        h = int(w * 1.9)
        im, d = _ssi(w + 20, h + 20)
        s = SS2
        cx = (w / 2 + 10) * s
        d.polygon([(cx - w * 0.38 * s, h * 0.42 * s), (cx + w * 0.38 * s, h * 0.42 * s), (cx, h * s)], fill=(220, 170, 100), outline=(170, 120, 60))
        for k in range(-3, 4):
            d.line([(cx + k * w * 0.12 * s, h * 0.42 * s), (cx + k * w * 0.02 * s, h * 0.9 * s)], fill=(180, 130, 70), width=int(2 * s))
        d.ellipse([cx - w * 0.45 * s, 10 * s, cx + w * 0.45 * s, h * 0.5 * s], fill=(250, 200, 215), outline=(220, 150, 170), width=int(3 * s))
        return _dn(im)
    return cache(key, mk)


def ceiling_fan(img, cx, cy, w, t):
    d = ImageDraw.Draw(img)
    d.line([(cx, 0), (cx, cy)], fill=(70, 50, 40), width=8)
    for k in range(4):
        a = t * 7 + k * math.pi / 2
        ex = cx + math.cos(a) * w
        ey = cy + math.sin(a) * w * 0.12
        d.line([(cx, cy), (ex, ey)], fill=(120, 80, 50), width=26)
    d.ellipse([cx - 30, cy - 20, cx + 30, cy + 20], fill=(80, 60, 40))


def cash_register(w=300):
    key = ('register', int(w))

    def mk():
        h = int(w * 0.95)
        im, d = _ssi(w + 20, h + 20)
        s = SS2
        x0, y0, x1, y1 = 10 * s, 10 * s, (w + 10) * s, (h + 10) * s
        d.rectangle([x0, y0 + h * 0.45 * s, x1, y1], fill=(190, 150, 70), outline=(120, 90, 40), width=int(4 * s))
        d.polygon([(x0 + w * 0.1 * s, y0 + h * 0.45 * s), (x1 - w * 0.1 * s, y0 + h * 0.45 * s), (x1 - w * 0.2 * s, y0 + h * 0.12 * s),
                   (x0 + w * 0.2 * s, y0 + h * 0.12 * s)], fill=(210, 170, 80), outline=(120, 90, 40))
        d.rectangle([x0 + w * 0.3 * s, y0, x1 - w * 0.3 * s, y0 + h * 0.16 * s], fill=(240, 236, 220), outline=(120, 90, 40), width=int(3 * s))
        ftext(d, ((x0 + x1) / 2, y0 + h * 0.08 * s), '$ .05', int(h * 0.1 * s), (40, 40, 40))
        for r in range(3):
            for c in range(5):
                kx = x0 + w * (0.25 + c * 0.12) * s
                ky = y0 + h * (0.2 + r * 0.075) * s
                d.ellipse([kx - 10 * s, ky - 8 * s, kx + 10 * s, ky + 8 * s], fill=(250, 246, 230), outline=(90, 70, 40))
        d.rectangle([x0 + w * 0.06 * s, y0 + h * 0.7 * s, x1 - w * 0.06 * s, y0 + h * 0.8 * s], fill=(160, 120, 50))
        return _dn(im)
    return cache(key, mk)


def conveyor(img, y, t, speed=200, x0=-40, x1=PW + 40):
    """belt with rollers (draws onto img); returns belt top y"""
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y, x1, y + 50], fill=(70, 72, 80))
    d.rectangle([x0, y, x1, y + 10], fill=(110, 112, 120))
    off = (t * speed) % 60
    for x in range(int(x0 - 60 + off), x1, 60):
        d.line([(x, y + 12), (x + 20, y + 48)], fill=(56, 58, 64), width=4)
    d.rectangle([x0, y + 50, x1, y + 90], fill=(150, 156, 170))
    for x in range(x0 + 40, x1, 160):
        d.ellipse([x - 22, y + 50, x + 22, y + 94], fill=(110, 116, 130), outline=(80, 84, 96), width=3)
        a = t * speed / 22
        d.line([(x, y + 72), (x + math.cos(a) * 18, y + 72 + math.sin(a) * 18)], fill=(80, 84, 96), width=4)
    for x in range(x0 + 100, x1, 420):
        d.rectangle([x - 14, y + 90, x + 14, PH], fill=(120, 126, 140))
    return y


def salt_hopper(img, cx, top, t, pour=True):
    d = ImageDraw.Draw(img)
    d.line([(cx, 0), (cx, top)], fill=(120, 126, 140), width=18)
    d.polygon([(cx - 160, top), (cx + 160, top), (cx + 40, top + 180), (cx - 40, top + 180)], fill=(186, 192, 204), outline=(110, 116, 130))
    d.rectangle([cx - 150, top - 10, cx + 150, top + 20], fill=(150, 156, 170))
    d.rectangle([cx - 40, top + 180, cx + 40, top + 214], fill=(120, 126, 140))
    ftext(d, (cx, top + 70), 'SALT', 64, (60, 66, 80))
    if pour:
        rng = np.random.default_rng(int(t * 30))
        for k in range(70):
            x = cx + rng.uniform(-34, 34)
            y = top + 220 + rng.uniform(0, 300)
            d.rectangle([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255))


# ---------------------------------------------------------------- settings (plates, 1296 x 2304)
def living_plate():
    """modern teen living room for snack night: posters, string lights, shelves, couch, coffee table."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#6d5bb0'), (0.5, '#8f79c9'), (1, '#4b3b86')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        # wall stripes
        for x in range(0, PW, 120):
            d.rectangle([x, 0, x + 60, 1500], fill=(140, 118, 200))
        # window with night city
        d.rectangle([760, 300, 1220, 980], fill=(240, 230, 250))
        d.rectangle([785, 325, 1195, 955], fill=(40, 46, 90))
        rng = np.random.default_rng(3)
        for k in range(9):
            bx = 785 + k * 46
            bh = rng.uniform(160, 420)
            d.rectangle([bx, 955 - bh, bx + 40, 955], fill=(60, 66, 120))
            for yy in range(int(955 - bh + 16), 950, 34):
                if rng.random() < 0.6:
                    d.rectangle([bx + 8, yy, bx + 16, yy + 14], fill=(255, 220, 120))
                if rng.random() < 0.5:
                    d.rectangle([bx + 24, yy, bx + 32, yy + 14], fill=(255, 220, 120))
        d.ellipse([1080, 360, 1150, 430], fill=(250, 246, 220))
        d.line([(990, 325), (990, 955)], fill=(240, 230, 250), width=14)
        d.line([(785, 640), (1195, 640)], fill=(240, 230, 250), width=14)
        # curtains
        for x0, x1 in ((700, 790), (1190, 1280)):
            d.rectangle([x0, 270, x1, 1060], fill=(240, 120, 150))
            for xx in range(x0 + 15, x1, 25):
                d.line([(xx, 270), (xx, 1060)], fill=(210, 90, 125), width=5)
        d.rectangle([680, 255, 1296, 280], fill=(90, 70, 60))
        # posters
        for (x, y, w, h, c1, c2) in ((90, 300, 260, 360, (250, 200, 80), (240, 90, 110)), (400, 420, 220, 290, (80, 200, 200), (40, 90, 170))):
            d.rectangle([x, y, x + w, y + h], fill=c1, outline=(255, 255, 255), width=10)
            d.ellipse([x + w * 0.2, y + h * 0.15, x + w * 0.8, y + h * 0.6], fill=c2)
            d.polygon([(x + 20, y + h - 20), (x + w / 2, y + h * 0.45), (x + w - 20, y + h - 20)], fill=dk(c2, 0.7))
        # string lights
        for k in range(20):
            x = 40 + k * 64
            y = 170 + 40 * math.sin(k * 0.6) + 10
            d.line([(x, y), (x + 64, 170 + 40 * math.sin((k + 1) * 0.6) + 10)], fill=(50, 40, 70), width=3)
        # shelf with plants + books
        d.rectangle([60, 1000, 640, 1030], fill=(120, 80, 60))
        for k in range(8):
            c = [(230, 90, 90), (90, 160, 230), (250, 200, 80), (120, 200, 120)][k % 4]
            d.rectangle([80 + k * 40, 860 + (k % 3) * 20, 112 + k * 40, 1000], fill=c, outline=dk(c, 0.7))
        d.rectangle([470, 920, 560, 1000], fill=(200, 110, 80))
        for k in range(6):
            a = -math.pi / 2 + (k - 2.5) * 0.4
            d.ellipse([515 + math.cos(a) * 60 - 34, 900 + math.sin(a) * 60 - 18, 515 + math.cos(a) * 60 + 34, 900 + math.sin(a) * 60 + 18],
                      fill=(80, 170, 90))
        # floor
        d.rectangle([0, 1500, PW, PH], fill=(150, 104, 80))
        wood_floor(d, 1500, (160, 112, 82))
        # rug
        d.ellipse([-120, 1880, PW + 120, 2420], fill=(240, 170, 90))
        d.ellipse([-40, 1930, PW + 40, 2370], fill=(250, 196, 120))
        # couch along the back wall
        d.rounded_rectangle([-60, 1180, 680, 1560], 60, fill=(80, 150, 160))
        d.rounded_rectangle([-60, 1330, 700, 1620], 50, fill=(90, 168, 178))
        d.rounded_rectangle([40, 1220, 300, 1400], 40, fill=(250, 210, 90))
        d.rounded_rectangle([330, 1230, 580, 1400], 40, fill=(240, 120, 150))
        im = finish_plate(im, 0.42, 3).convert('RGBA')
        shade_rect(im, 0, 1500, PW, 1640, (0, 0, 0), 0.3, 0.0)
        ov = Ov(im, 0, 0, PW, 400)
        for k in range(21):
            x = 40 + k * 64
            y = 170 + 40 * math.sin(k * 0.6) + 10
            c = [(255, 220, 120), (255, 150, 180), (150, 220, 255)][k % 3]
            ov.d.ellipse(ov.b([x - 30, y - 22, x + 30, y + 38]), fill=c + (90,))
        ov.commit(blur=10)
        dd = ImageDraw.Draw(im)
        for k in range(21):
            x = 40 + k * 64
            y = 170 + 40 * math.sin(k * 0.6) + 10
            c = [(255, 220, 120), (255, 150, 180), (150, 220, 255)][k % 3]
            dd.ellipse([x - 9, y + 2, x + 9, y + 24], fill=c)
        soft_light(im, 990, 640, 420, (140, 160, 255), 0.18)
        return im
    return cache('F_living', mk)


def coffee_table(img, y=1900):
    d = ImageDraw.Draw(img)
    d.rectangle([60, y, PW - 60, y + 60], fill=(200, 150, 100), outline=(140, 96, 60), width=5)
    d.rectangle([60, y + 60, PW - 60, y + 100], fill=(150, 104, 66))
    for x in (110, PW - 140):
        d.rectangle([x, y + 100, x + 30, PH], fill=(150, 104, 66))
    shade_rect(img, 60, y + 100, PW - 60, y + 260, (0, 0, 0), 0.3, 0.0)


def corp_plate():
    """giant modern snack-company boardroom: glass wall with skyline, long table, giant chart."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#bcd8ee'), (0.6, '#e4eef6'), (1, '#a9b6c4')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        # skyline behind glass
        rng = np.random.default_rng(8)
        for k in range(14):
            x = k * 100 - 20
            h = rng.uniform(500, 1100)
            c = (150 + rng.integers(-20, 20), 170 + rng.integers(-20, 20), 196)
            d.rectangle([x, 1400 - h, x + 90, 1400], fill=c)
            for yy in range(int(1400 - h + 20), 1380, 50):
                for xx in range(x + 12, x + 80, 26):
                    d.rectangle([xx, yy, xx + 14, yy + 24], fill=(210, 226, 240))
        # glass mullions
        for x in range(0, PW, 324):
            d.rectangle([x - 8, 0, x + 8, 1400], fill=(70, 76, 90))
        d.rectangle([0, 0, PW, 60], fill=(70, 76, 90))
        # company sign
        d.rectangle([230, 160, 1066, 380], fill=(30, 34, 46))
        ftext(d, (648, 270), 'MEGA SNACK CORP', 92, (250, 196, 40))
        # big chart board
        d.rectangle([760, 520, 1220, 1000], fill=(255, 255, 255), outline=(60, 66, 80), width=8)
        for k, hh in enumerate((90, 160, 230, 330)):
            d.rectangle([810 + k * 100, 960 - hh, 880 + k * 100, 960], fill=[(250, 196, 40), (240, 120, 60), (80, 170, 230), (90, 190, 110)][k])
        d.line([(800, 900), (900, 840), (1000, 780), (1100, 640), (1190, 560)], fill=(220, 50, 60), width=12)
        # floor
        d.rectangle([0, 1400, PW, PH], fill=(90, 96, 112))
        for y in range(1400, PH, 90):
            d.line([(0, y), (PW, y)], fill=(80, 86, 100), width=3)
        # long table (front)
        d.polygon([(-60, 1760), (PW + 60, 1760), (PW + 60, 1900), (-60, 1900)], fill=(60, 44, 36))
        d.rectangle([-60, 1700, PW + 60, 1770], fill=(110, 80, 60))
        d.line([(-60, 1706), (PW + 60, 1706)], fill=(150, 110, 80), width=6)
        # laptops / papers / chip bowls on the table
        for x in (180, 1100):
            d.polygon([(x - 90, 1700), (x + 90, 1700), (x + 70, 1590), (x - 70, 1590)], fill=(60, 64, 76))
            d.polygon([(x - 62, 1690), (x + 62, 1690), (x + 50, 1600), (x - 50, 1600)], fill=(120, 190, 230))
        d.chord([560, 1640, 740, 1740], 180, 360, fill=(250, 250, 250))
        im = finish_plate(im, 0.35, 5).convert('RGBA')
        shade_rect(im, 0, 1400, PW, 1500, (0, 0, 0), 0.25, 0.0)
        soft_light(im, 650, 300, 500, (255, 255, 255), 0.25)
        return im
    return cache('F_corp', mk)


def fountain_plate():
    """1932 ice cream parlor: mint wall, menu board, mirror, shelves of sundae glasses, counter, stools."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#bfe6d2'), (0.55, '#d8f0e2'), (1, '#9ec8b4')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        # tin ceiling band
        d.rectangle([0, 0, PW, 120], fill=(230, 226, 210))
        for x in range(0, PW, 60):
            d.rectangle([x + 8, 10, x + 52, 110], outline=(200, 196, 180), width=3)
        # menu board
        d.rectangle([90, 230, 600, 760], fill=(50, 56, 52), outline=(150, 100, 60), width=16)
        ftext(d, (345, 300), 'ICE CREAM', 62, (250, 246, 220), serif=True)
        for k, (a, b) in enumerate((('Vanilla', '5¢'), ('Chocolate', '5¢'), ('Strawberry', '5¢'), ('Banana Split', '15¢'), ('Soda Pop', '5¢'))):
            ftext(d, (130, 390 + k * 72), a, 42, (240, 236, 210), anchor='lm', serif=True)
            ftext(d, (560, 390 + k * 72), b, 42, (250, 210, 120), anchor='rm', serif=True)
        # mirror + shelves of glasses
        d.rectangle([660, 220, 1240, 900], fill=(150, 100, 60))
        d.rectangle([680, 240, 1220, 880], fill=(210, 232, 236))
        d.polygon([(700, 260), (820, 260), (700, 520)], fill=(232, 246, 248))
        for y in (430, 650, 860):
            d.rectangle([660, y, 1240, y + 22], fill=(130, 84, 50))
            for k in range(6):
                x = 710 + k * 88
                d.polygon([(x - 26, y - 90), (x + 26, y - 90), (x + 8, y - 40), (x - 8, y - 40)], fill=(230, 244, 250), outline=(160, 190, 210))
                d.rectangle([x - 4, y - 40, x + 4, y - 8], fill=(220, 236, 244))
                d.ellipse([x - 20, y - 12, x + 20, y], fill=(220, 236, 244))
        # pennant string
        for k in range(14):
            x = 40 + k * 90
            c = [(220, 60, 60), (250, 250, 250), (60, 90, 190)][k % 3]
            d.polygon([(x, 150), (x + 80, 150), (x + 40, 210)], fill=c)
        d.line([(0, 150), (PW, 150)], fill=(90, 70, 60), width=4)
        # tile wainscot + checker floor
        d.rectangle([0, 1000, PW, 1560], fill=(250, 250, 244))
        for y in range(1000, 1560, 40):
            d.line([(0, y), (PW, y)], fill=(220, 222, 214), width=2)
        for x in range(0, PW, 80):
            d.line([(x, 1000), (x, 1560)], fill=(220, 222, 214), width=2)
        for yi, y in enumerate(range(1560, PH, 90)):
            for xi, x in enumerate(range(-90, PW + 90, 90)):
                c = (40, 40, 44) if (xi + yi) % 2 == 0 else (250, 250, 246)
                d.rectangle([x, y, x + 90, y + 90], fill=c)
        im = finish_plate(im, 0.38, 6).convert('RGBA')
        soft_light(im, 345, 160, 340, (255, 240, 200), 0.3)
        soft_light(im, 950, 160, 340, (255, 240, 200), 0.3)
        return im
    return cache('F_fountain', mk)


def fountain_counter(img, y=1500, t=0.0):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y - 30, PW + 20, y + 20], fill=(80, 60, 56))
    d.rectangle([-20, y - 30, PW + 20, y - 18], fill=(150, 130, 120))
    d.rectangle([-20, y + 20, PW + 20, y + 420], fill=(220, 90, 90))
    for x in range(0, PW, 108):
        d.rectangle([x + 6, y + 40, x + 100, y + 400], fill=(232, 110, 110), outline=(190, 70, 70), width=4)
    d.rectangle([-20, y + 400, PW + 20, y + 440], fill=(200, 190, 170))
    # stools
    for x in (180, 520, 860, 1180):
        d.rectangle([x - 12, y + 500, x + 12, y + 780], fill=(190, 196, 206))
        d.ellipse([x - 90, y + 450, x + 90, y + 530], fill=(220, 60, 60), outline=(150, 30, 40), width=5)
        d.ellipse([x - 70, y + 760, x + 70, y + 800], fill=(150, 156, 170))
    shade_rect(img, -20, y + 20, PW + 20, y + 160, (0, 0, 0), 0.3, 0.0)


def street32_plate():
    """1932 San Antonio street: adobe + brick storefronts, palm trees, bright Texas sky, dirt-and-brick road."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#7cc4f0'), (0.4, '#cde8f6'), (1, '#f6e2c4')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        d.ellipse([980, 150, 1180, 350], fill=(255, 236, 150))
        # mission-style facade (left)
        d.rectangle([0, 760, 560, 1700], fill=(236, 214, 178))
        d.polygon([(0, 760), (140, 620), (200, 560), (280, 530), (360, 560), (420, 620), (560, 760)], fill=(236, 214, 178))
        d.ellipse([240, 600, 320, 680], fill=(120, 90, 70))
        d.rectangle([150, 1180, 410, 1700], fill=(110, 70, 50))
        d.chord([150, 1060, 410, 1300], 180, 360, fill=(110, 70, 50))
        for x in (40, 440):
            d.rectangle([x, 900, x + 90, 1080], fill=(80, 120, 150), outline=(150, 110, 80), width=8)
        # brick store (right) with awning + sign
        d.rectangle([600, 700, PW, 1700], fill=(176, 90, 70))
        for y in range(700, 1700, 34):
            off = 0 if (y // 34) % 2 == 0 else 40
            for x in range(600 + off, PW, 80):
                d.rectangle([x, y, x + 76, y + 30], outline=(150, 74, 56), width=2)
        d.rectangle([640, 760, 1250, 900], fill=(40, 70, 60))
        ftext(d, (945, 830), 'ICE CREAM', 72, (250, 230, 170), serif=True)
        d.rectangle([660, 1080, 1230, 1500], fill=(160, 200, 220))
        d.rectangle([660, 1080, 1230, 1500], outline=(90, 60, 40), width=12)
        for k in range(8):
            c = (220, 60, 60) if k % 2 == 0 else (250, 250, 245)
            d.polygon([(620 + k * 85, 960), (705 + k * 85, 960), (690 + k * 85, 1060), (635 + k * 85, 1060)], fill=c)
        # palm tree
        d.line([(560, 1700), (590, 900), (620, 600)], fill=(120, 90, 60), width=30)
        for k in range(7):
            a = -math.pi * (0.1 + k * 0.13)
            d.line([(620, 600), (620 + math.cos(a) * 260, 600 + math.sin(a) * 130 + 80)], fill=(60, 140, 70), width=34)
        # sidewalk + road
        d.rectangle([0, 1700, PW, 1820], fill=(206, 196, 180))
        d.rectangle([0, 1820, PW, PH], fill=(190, 160, 120))
        for y in range(1840, PH, 60):
            d.line([(0, y), (PW, y)], fill=(176, 146, 108), width=3)
        im = finish_plate(im, 0.35, 9).convert('RGBA')
        shade_rect(im, 0, 1700, PW, 1760, (0, 0, 0), 0.25, 0.0)
        return im
    return cache('F_street32', mk)


def cook_plate():
    """the cook's small chip kitchen: adobe wall, strings of chiles, corn sacks, shelves of jars, a window, work table."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#e7b981'), (0.55, '#f1cc98'), (1, '#c48e5c')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        rng = np.random.default_rng(12)
        for k in range(60):
            x, y = rng.uniform(0, PW), rng.uniform(0, 1500)
            d.ellipse([x - 30, y - 12, x + 30, y + 12], fill=(222, 170, 120))
        # wooden beams
        for x in (0, 430, 860):
            d.rectangle([x, 0, x + 40, 1500], fill=(120, 80, 50))
        d.rectangle([0, 80, PW, 120], fill=(110, 72, 44))
        # window with blue sky + cactus
        d.rectangle([520, 280, 820, 640], fill=(110, 72, 44))
        d.rectangle([540, 300, 800, 620], fill=(140, 200, 240))
        d.rectangle([540, 520, 800, 620], fill=(220, 190, 140))
        d.rectangle([640, 420, 670, 560], fill=(70, 150, 80))
        d.rectangle([610, 460, 630, 520], fill=(70, 150, 80))
        d.rectangle([680, 440, 700, 500], fill=(70, 150, 80))
        # chile strings
        for x in (140, 1000):
            d.line([(x, 120), (x, 640)], fill=(120, 90, 60), width=4)
            for k in range(11):
                y = 150 + k * 46
                for s_ in (-1, 1):
                    d.ellipse([x + s_ * 8 - 14, y - 26, x + s_ * 8 + 14, y + 26], fill=(200, 40, 30) if k % 3 else (230, 70, 40))
        # shelf with clay jars + plates
        d.rectangle([880, 760, 1280, 790], fill=(120, 80, 50))
        for k in range(4):
            x = 930 + k * 95
            c = [(190, 100, 60), (90, 140, 170), (220, 180, 80), (170, 80, 60)][k]
            d.ellipse([x - 40, 650, x + 40, 760], fill=c, outline=dk(c, 0.7), width=4)
            d.rectangle([x - 20, 630, x + 20, 660], fill=dk(c, 0.85))
        d.rectangle([60, 820, 420, 850], fill=(120, 80, 50))
        for k in range(3):
            d.ellipse([90 + k * 110, 700, 190 + k * 110, 820], fill=(240, 236, 220), outline=(90, 130, 190), width=8)
        # floor tiles
        d.rectangle([0, 1500, PW, PH], fill=(178, 92, 60))
        for yi, y in enumerate(range(1500, PH, 110)):
            off = 0 if yi % 2 == 0 else 60
            for x in range(-120 + off, PW, 120):
                d.rectangle([x, y, x + 116, y + 106], fill=(190, 104, 70), outline=(150, 74, 48), width=3)
        # corn sacks
        for (x, y) in ((120, 1480), (270, 1520)):
            d.rounded_rectangle([x - 100, y - 220, x + 100, y + 60], 50, fill=(214, 190, 140), outline=(160, 130, 90), width=5)
            ftext(d, (x, y - 70), 'CORN', 40, (120, 80, 50), serif=True)
        im = finish_plate(im, 0.4, 11).convert('RGBA')
        shade_rect(im, 0, 1500, PW, 1620, (0, 0, 0), 0.3, 0.0)
        soft_light(im, 670, 460, 360, (255, 240, 200), 0.3)
        return im
    return cache('F_cook', mk)


def work_table(img, y=1640, cloth=True):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 44], fill=(150, 100, 60), outline=(100, 64, 36), width=4)
    d.rectangle([-20, y + 44, PW + 20, PH], fill=(120, 78, 46))
    for x in range(0, PW, 200):
        d.line([(x, y + 50), (x + 40, PH)], fill=(100, 64, 36), width=4)
    if cloth:
        for x in range(-20, PW + 20, 80):
            c = (220, 60, 60) if (x // 80) % 2 == 0 else (250, 240, 220)
            d.rectangle([x, y + 44, x + 80, y + 130], fill=c)
    shade_rect(img, -20, y + 44, PW + 20, y + 220, (0, 0, 0), 0.32, 0.0)


def deal_plate():
    """close-up wooden table top under a warm lamp (for the $100 deal items)."""
    def mk():
        a = wood(PW, PH, '#b0784a', '#7c502c', seed=4, stretch=10)
        im = to_img(a).convert('RGBA')
        d = ImageDraw.Draw(im)
        for y in range(0, PH, 260):
            d.line([(0, y), (PW, y)], fill=(110, 72, 40), width=6)
        im = finish_plate(im, 0.55, 4).convert('RGBA')
        soft_light(im, 648, 1000, 700, (255, 220, 150), 0.25)
        return im
    return cache('F_deal', mk)


def pawn_plate():
    """1930s pawn shop: shelves of guitars, trumpets, radios, clocks; barred counter window; three-ball sign."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#3d4a5a'), (0.6, '#56677a'), (1, '#2c3440')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        # wallpaper
        for x in range(0, PW, 80):
            d.line([(x, 0), (x, 1400)], fill=(70, 84, 100), width=6)
        # shelves
        for y in (420, 760, 1100):
            d.rectangle([0, y, PW, y + 26], fill=(110, 76, 50))
        # guitars
        for x in (120, 300):
            d.ellipse([x - 70, 260, x + 70, 410], fill=(190, 110, 50), outline=(110, 60, 30), width=5)
            d.ellipse([x - 50, 190, x + 50, 300], fill=(190, 110, 50), outline=(110, 60, 30), width=5)
            d.ellipse([x - 22, 290, x + 22, 334], fill=(60, 40, 30))
            d.rectangle([x - 10, 60, x + 10, 220], fill=(90, 60, 40))
        # trumpet
        d.line([(480, 360), (700, 360)], fill=(230, 190, 70), width=20)
        d.polygon([(700, 330), (790, 290), (790, 430), (700, 390)], fill=(240, 200, 80))
        d.ellipse([480, 330, 560, 400], outline=(230, 190, 70), width=10)
        # radios + clocks + lamps on shelves
        for k in range(4):
            x = 140 + k * 300
            d.rounded_rectangle([x - 90, 600, x + 90, 760], 40, fill=(140, 90, 50), outline=(90, 56, 30), width=5)
            d.chord([x - 60, 620, x + 60, 720], 180, 360, fill=(220, 200, 150))
            for j in range(4):
                d.line([(x - 50 + j * 33, 650), (x - 50 + j * 33, 690)], fill=(140, 90, 50), width=4)
        for k in range(5):
            x = 120 + k * 250
            d.ellipse([x - 70, 950, x + 70, 1090], fill=(240, 230, 210), outline=(150, 110, 60), width=10)
            d.line([(x, 1020), (x, 975)], fill=(40, 40, 40), width=6)
            d.line([(x, 1020), (x + 34, 1020)], fill=(40, 40, 40), width=6)
        # 3-ball sign hanging (pawnbroker symbol)
        d.line([(1060, 0), (1060, 120)], fill=(60, 50, 40), width=10)
        d.line([(960, 120), (1160, 120)], fill=(60, 50, 40), width=10)
        for (x, y) in ((990, 200), (1130, 200), (1060, 300)):
            d.line([(x, 120), (x, y - 50)], fill=(60, 50, 40), width=4)
            d.ellipse([x - 50, y - 50, x + 50, y + 50], fill=(240, 196, 60), outline=(180, 140, 30), width=5)
            d.ellipse([x - 30, y - 34, x - 6, y - 10], fill=(255, 236, 150))
        # floor
        d.rectangle([0, 1400, PW, PH], fill=(100, 70, 50))
        wood_floor(d, 1400, (110, 78, 54))
        im = finish_plate(im, 0.45, 13).convert('RGBA')
        soft_light(im, 648, 200, 500, (255, 220, 150), 0.25)
        return im
    return cache('F_pawn', mk)


def pawn_counter(img, y=1560):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 40], fill=(150, 110, 70), outline=(90, 60, 36), width=4)
    d.rectangle([-20, y + 40, PW + 20, PH], fill=(110, 74, 46))
    for x in range(0, PW, 240):
        d.rectangle([x + 20, y + 80, x + 220, PH - 40], outline=(80, 52, 30), width=8)
    # glass case with watches
    d.rectangle([80, y + 90, 600, y + 300], fill=(180, 210, 220), outline=(90, 60, 36), width=6)
    for k in range(5):
        x = 140 + k * 100
        d.ellipse([x - 26, y + 170, x + 26, y + 222], fill=(230, 200, 90), outline=(150, 120, 40), width=4)
    shade_rect(img, -20, y + 40, PW + 20, y + 200, (0, 0, 0), 0.3, 0.0)


def bars(img, x0, x1, y0, y1, gap=110):
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x1, y0 + 20], fill=(70, 60, 50))
    for x in range(int(x0), int(x1), gap):
        d.line([(x, y0), (x, y1)], fill=(60, 52, 44), width=14)
        d.line([(x - 4, y0), (x - 4, y1)], fill=(140, 130, 120), width=3)


def kitchen32_plate():
    """1930s home kitchen: cream walls, cast-iron stove, icebox, window, hanging pots, checker linoleum."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#f3e6c4'), (0.55, '#f8eed6'), (1, '#d8c49c')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        # wallpaper sprigs
        rng = np.random.default_rng(21)
        for k in range(90):
            x, y = rng.uniform(0, PW), rng.uniform(0, 1150)
            d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(220, 150, 150))
            d.ellipse([x + 6, y - 3, x + 20, y + 5], fill=(140, 180, 120))
        # window with curtains + Texas sky
        d.rectangle([450, 230, 850, 640], fill=(250, 250, 244))
        d.rectangle([475, 255, 825, 615], fill=(150, 205, 240))
        d.rectangle([475, 520, 825, 615], fill=(200, 190, 130))
        d.line([(650, 255), (650, 615)], fill=(250, 250, 244), width=12)
        for x0, x1 in ((420, 520), (780, 880)):
            d.rectangle([x0, 210, x1, 680], fill=(230, 90, 90))
            for yy in range(220, 680, 40):
                d.line([(x0, yy), (x1, yy)], fill=(250, 240, 240), width=8)
        d.rectangle([400, 190, 900, 212], fill=(140, 100, 60))
        # hanging pots rack
        d.rectangle([980, 220, 1260, 236], fill=(80, 70, 60))
        for k, (x, c) in enumerate(((1020, (60, 60, 64)), (1120, (180, 110, 60)), (1220, (60, 60, 64)))):
            d.line([(x, 236), (x, 290)], fill=(80, 70, 60), width=4)
            d.ellipse([x - 40, 290, x + 40, 360], fill=c)
            d.rectangle([x - 6, 300, x + 6, 400], fill=dk(c, 0.7))
        # icebox (left)
        d.rounded_rectangle([40, 720, 380, 1640], 30, fill=(240, 236, 226), outline=(160, 150, 130), width=6)
        d.line([(40, 1060), (380, 1060)], fill=(160, 150, 130), width=6)
        for y in (880, 1300):
            d.rounded_rectangle([320, y - 40, 350, y + 40], 10, fill=(190, 196, 206))
        # cast iron stove (right)
        d.rectangle([880, 1000, 1290, 1640], fill=(50, 48, 54))
        d.rectangle([880, 960, 1290, 1010], fill=(70, 68, 74))
        d.rectangle([930, 1110, 1240, 1400], fill=(36, 34, 40), outline=(110, 108, 116), width=6)
        d.ellipse([1060, 1220, 1110, 1270], fill=(200, 160, 60))
        d.rectangle([880, 600, 1000, 960], fill=(60, 58, 64))
        d.rectangle([920, 0, 960, 600], fill=(60, 58, 64))
        # floor linoleum
        for yi, y in enumerate(range(1640, PH, 100)):
            for xi, x in enumerate(range(-100, PW + 100, 100)):
                c = (200, 60, 60) if (xi + yi) % 2 == 0 else (246, 240, 226)
                d.rectangle([x, y, x + 100, y + 100], fill=c)
        im = finish_plate(im, 0.4, 17).convert('RGBA')
        shade_rect(im, 0, 1640, PW, 1760, (0, 0, 0), 0.3, 0.0)
        soft_light(im, 650, 440, 400, (255, 240, 200), 0.3)
        return im
    return cache('F_kitchen32', mk)


def factory_plate():
    """1930s-40s chip factory floor: brick walls, tall windows, pipes, sacks, a sign."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#8a5a46'), (0.55, '#a46c52'), (1, '#5e3c30')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        for y in range(0, 1500, 36):
            off = 0 if (y // 36) % 2 == 0 else 44
            for x in range(-44 + off, PW, 88):
                d.rectangle([x, y, x + 84, y + 32], outline=(120, 76, 60), width=2)
        for x in (100, 520, 940):
            d.rectangle([x, 200, x + 260, 760], fill=(200, 220, 230), outline=(80, 70, 66), width=14)
            d.line([(x + 130, 200), (x + 130, 760)], fill=(80, 70, 66), width=8)
            for y in (340, 480, 620):
                d.line([(x, y), (x + 260, y)], fill=(80, 70, 66), width=8)
        d.rectangle([0, 840, PW, 880], fill=(150, 156, 170))
        d.rectangle([0, 900, PW, 920], fill=(130, 136, 150))
        d.rectangle([140, 960, 1156, 1120], fill=(250, 240, 220), outline=(60, 50, 50), width=8)
        ftext(d, (648, 1040), 'CORN CHIP FACTORY', 70, (190, 40, 40), serif=True)
        d.rectangle([0, 1500, PW, PH], fill=(120, 116, 112))
        for y in range(1500, PH, 120):
            d.line([(0, y), (PW, y)], fill=(100, 96, 92), width=4)
        im = finish_plate(im, 0.42, 19).convert('RGBA')
        for x in (230, 650, 1070):
            soft_light(im, x, 480, 300, (255, 250, 230), 0.25)
        return im
    return cache('F_factory', mk)


def lab_plate():
    """test kitchen: white tiles, ovens, trays, recipe pinboard."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#f6f2ea'), (0.6, '#ece6da'), (1, '#c6bca8')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        for y in range(0, 1500, 60):
            d.line([(0, y), (PW, y)], fill=(220, 214, 204), width=2)
        for x in range(0, PW, 60):
            d.line([(x, 0), (x, 1500)], fill=(220, 214, 204), width=2)
        # pin board
        d.rectangle([90, 240, 560, 700], fill=(200, 160, 110), outline=(120, 90, 60), width=12)
        for k, c in enumerate(((250, 240, 160), (250, 200, 210), (190, 230, 250), (250, 250, 250))):
            x, y = 140 + (k % 2) * 210, 290 + (k // 2) * 200
            d.rectangle([x, y, x + 170, y + 160], fill=c)
            for j in range(4):
                d.line([(x + 20, y + 40 + j * 30), (x + 150, y + 40 + j * 30)], fill=(120, 120, 150), width=4)
            d.ellipse([x + 75, y - 10, x + 95, y + 10], fill=(220, 50, 50))
        # ovens
        for x in (700, 1000):
            d.rectangle([x, 300, x + 260, 900], fill=(190, 196, 206), outline=(110, 116, 130), width=8)
            d.rectangle([x + 30, 420, x + 230, 640], fill=(60, 50, 50))
            d.rectangle([x + 40, 430, x + 220, 630], fill=(240, 140, 60))
            for k in range(3):
                d.ellipse([x + 50 + k * 70, 330, x + 90 + k * 70, 370], fill=(80, 86, 100))
        d.rectangle([0, 1500, PW, PH], fill=(170, 176, 190))
        for yi, y in enumerate(range(1500, PH, 100)):
            for xi, x in enumerate(range(0, PW, 100)):
                if (xi + yi) % 2 == 0:
                    d.rectangle([x, y, x + 100, y + 100], fill=(186, 192, 206))
        im = finish_plate(im, 0.35, 23).convert('RGBA')
        soft_light(im, 830, 530, 300, (255, 170, 80), 0.25)
        soft_light(im, 1130, 530, 300, (255, 170, 80), 0.25)
        return im
    return cache('F_lab', mk)


def hq_plate():
    """big celebration: company HQ exterior at golden hour with a rooftop sign frame (text drawn per frame)."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#f7a35c'), (0.45, '#fbd08a'), (1, '#e9b779')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        d.ellipse([140, 360, 420, 640], fill=(255, 236, 170))
        # building
        d.rectangle([120, 900, 1176, 1900], fill=(226, 210, 186))
        d.rectangle([120, 900, 1176, 960], fill=(190, 170, 140))
        for r in range(5):
            for c in range(6):
                x = 170 + c * 170
                y = 1000 + r * 160
                d.rectangle([x, y, x + 110, y + 110], fill=(140, 180, 210), outline=(170, 150, 120), width=8)
                d.line([(x + 55, y), (x + 55, y + 110)], fill=(170, 150, 120), width=5)
        d.rectangle([548, 1600, 748, 1900], fill=(120, 80, 50))
        # sign frame on roof
        for x in (260, 1036):
            d.rectangle([x - 10, 680, x + 10, 900], fill=(90, 80, 70))
        d.rectangle([180, 600, 1116, 700], fill=(90, 80, 70))
        # ground + trucks area
        d.rectangle([0, 1900, PW, PH], fill=(170, 150, 120))
        d.rectangle([0, 1900, PW, 1960], fill=(196, 186, 170))
        im = finish_plate(im, 0.35, 29).convert('RGBA')
        return im
    return cache('F_hq', mk)


def rays_bg(img, t, c1=(255, 214, 90), c2=(255, 170, 120), cy=1150):
    from kk_assets import rays_cached
    fr = rays_cached(c1, c2, 22, 648, cy)
    img.paste(fr[int(t * 12) % len(fr)])

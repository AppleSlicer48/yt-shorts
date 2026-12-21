"""Artwork for: Why Does Your Pizza Have a Tiny Table? Everything original, no logos or real likenesses."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX, plate_img
from scenes import catmull, finish_plate, wood_floor, dk, lt, put, floor_shadow, P, person, PRESETS, paste_person, cached
from kk_assets import _ss, _down, Ov, jfont, outlined, pop_text, rays_plate, SSX, confetti
from xb_assets import INK, u_, mix, bez, thick, obj_face, glow_at, bulb_glow

CARD, CARD_L, CARD_D = (206, 160, 108), (226, 184, 134), (150, 108, 68)
CHEESE, CHEESE_L = (252, 206, 92), (255, 226, 140)
SAUCE = (204, 58, 38)
CRUST = (218, 152, 72)
TEEN = dict(PRESETS['girl'], top=(250, 190, 60), bottom=(80, 110, 190))
BRO = dict(PRESETS['boy'], hat=None, top=(90, 170, 220), hair='messy', hair_color=(70, 48, 36))
# generic cartoon inventor (not a likeness)
CLAUDIO = dict(skin='light', hair='curly', hair_color=(58, 38, 28), top=(236, 140, 50), bottom=(96, 62, 44))
CLAUDIO_OLD = dict(skin='light', hair='curly', hair_color=(222, 222, 226), top=(250, 250, 248), bottom=(60, 66, 90), apron=(60, 130, 190), hat='chef')
CUST_A = dict(PRESETS['woman'], skin='brown', hair='bun', top=(200, 80, 130))
CUST_B = dict(PRESETS['boss'], tie=None, top=(80, 150, 120))
CUST_C = dict(PRESETS['worker'], hat=None, top=(110, 100, 180), hair='side')
PIZZERO = dict(PRESETS['chef'], mustache=True, apron=(90, 170, 220))
_C = {}


# ------------------------------------------------------------ the star of the show
@lru_cache(maxsize=200)
def tiny_table(w=400, face=None, look=(0, 0), talk=False, col=(250, 250, 252)):
    """White plastic three-legged pizza table, 3/4 view."""
    h = w * 0.92
    im, d = _ss(w * 1.06, h)
    s = SSX
    W_, H_ = w * s, h * s
    ox = W_ * 0.03
    sh = tuple(int(c * 0.80) for c in col)
    sh2 = tuple(int(c * 0.66) for c in col)
    out = (112, 118, 136)
    lw = max(2, int(w * 0.010 * s))
    top_y, ry = H_ * 0.20, H_ * 0.17
    # back leg, then front legs
    legs = [(0.50, 0.28, 0.80, sh2), (0.17, 0.30, 0.985, sh), (0.83, 0.30, 0.985, sh)]
    for (u, y0, y1, c) in legs:
        x = ox + W_ * u
        a, b = W_ * 0.055, W_ * 0.030
        spread = (u - 0.5) * W_ * 0.12
        d.polygon([(x - a, H_ * y0), (x + a, H_ * y0), (x + spread + b, H_ * y1), (x + spread - b, H_ * y1)], fill=c, outline=out)
        d.line([(x - a, H_ * y0), (x + spread - b, H_ * y1), (x + spread + b, H_ * y1), (x + a, H_ * y0)], fill=out, width=lw, joint='curve')
        d.line([(x - a * 0.35, H_ * (y0 + 0.06)), (x + spread - b * 0.3, H_ * (y1 - 0.05))], fill=lt(c, 0.6), width=max(2, int(w * 0.016 * s)))
    # rim (thickness) then top
    d.ellipse([ox, top_y - ry + H_ * 0.075, ox + W_, top_y + ry + H_ * 0.075], fill=sh, outline=out, width=lw)
    d.rectangle([ox + lw * 0.5, top_y, ox + W_ - lw * 0.5, top_y + H_ * 0.075], fill=sh)
    d.line([(ox + lw * 0.5, top_y), (ox + lw * 0.5, top_y + H_ * 0.075)], fill=out, width=lw)
    d.line([(ox + W_ - lw * 0.5, top_y), (ox + W_ - lw * 0.5, top_y + H_ * 0.075)], fill=out, width=lw)
    d.ellipse([ox, top_y - ry, ox + W_, top_y + ry], fill=col, outline=out, width=lw)
    d.ellipse([ox + W_ * 0.07, top_y - ry * 0.80, ox + W_ * 0.93, top_y + ry * 0.78], outline=tuple(int(c * 0.90) for c in col), width=lw)
    d.arc([ox + W_ * 0.05, top_y - ry * 0.88, ox + W_ * 0.95, top_y + ry * 0.9], 190, 262, fill=(255, 255, 255), width=int(lw * 1.8))
    if face:
        obj_face(d, ox + W_ * 0.5, top_y - ry * 0.30, w * 0.050 * s, face, look, talk)
    return _down(im)


# ------------------------------------------------------------ pizzas
@lru_cache(maxsize=6)
def pizza_34(w=1000, seed=4, cuts=True, basil=True, cheese=True):
    """Whole pizza, 3/4 view (ellipse)."""
    h = w * 0.52
    im, d = _ss(w, h + w * 0.07)
    s = SSX
    W_, H_ = w * s, h * s
    th = w * 0.055 * s
    d.ellipse([0, th, W_, H_ + th], fill=dk(CRUST, 0.62))
    d.ellipse([0, 0, W_, H_], fill=CRUST)
    d.ellipse([W_ * 0.012, H_ * 0.012, W_ * 0.988, H_ * 0.965], fill=lt(CRUST, 0.12))
    rng = np.random.default_rng(seed)
    for _ in range(46):
        a = rng.uniform(0, 6.28)
        q = rng.uniform(0.90, 0.985)
        x, y = W_ / 2 + math.cos(a) * W_ / 2 * q, H_ / 2 + math.sin(a) * H_ / 2 * q
        r = rng.uniform(0.006, 0.020) * W_
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=dk(CRUST, rng.uniform(0.6, 0.85)))
    d.ellipse([W_ * 0.075, H_ * 0.085, W_ * 0.925, H_ * 0.915], fill=SAUCE)
    edge = []
    for k in range(60):
        a = k / 60 * 2 * math.pi
        q = 0.80 + rng.uniform(-0.022, 0.022)
        edge.append((W_ / 2 + math.cos(a) * W_ / 2 * q, H_ / 2 + math.sin(a) * H_ / 2 * q))
    if not cheese:
        for _ in range(9):
            a, q = rng.uniform(0, 6.28), rng.uniform(0.1, 0.68)
            x, y = W_ / 2 + math.cos(a) * W_ / 2 * q, H_ / 2 + math.sin(a) * H_ / 2 * q
            r = rng.uniform(0.016, 0.036) * W_
            d.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], fill=CHEESE)
        for _ in range(30):
            a, q = rng.uniform(0, 6.28), rng.uniform(0, 0.76)
            x, y = W_ / 2 + math.cos(a) * W_ / 2 * q, H_ / 2 + math.sin(a) * H_ / 2 * q
            r = rng.uniform(0.01, 0.03) * W_
            d.ellipse([x - r, y - r * 0.4, x + r, y + r * 0.4], fill=(182, 44, 30) if rng.random() < .5 else (222, 84, 58))
        return _down(im)
    d.polygon(catmull(edge, 5), fill=CHEESE)
    for _ in range(26):
        a, q = rng.uniform(0, 6.28), rng.uniform(0, 0.70)
        x, y = W_ / 2 + math.cos(a) * W_ / 2 * q, H_ / 2 + math.sin(a) * H_ / 2 * q
        r = rng.uniform(0.02, 0.055) * W_
        d.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], fill=CHEESE_L if rng.random() < 0.7 else (240, 176, 70))
    pp = []
    for ring, n in ((0.62, 11), (0.36, 6)):
        for k in range(n):
            a = k / n * 2 * math.pi + ring * 3
            pp.append((W_ / 2 + math.cos(a) * W_ / 2 * ring, H_ / 2 + math.sin(a) * H_ / 2 * ring))
    pp.sort(key=lambda p: p[1])
    for x, y in pp:
        r = W_ * 0.052
        d.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.62], fill=(134, 30, 26))
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.5], fill=(200, 54, 42))
        d.ellipse([x - r * 0.8, y - r * 0.46, x + r * 0.8, y + r * 0.36], fill=(214, 74, 54))
        for q in range(4):
            xx, yy = x + rng.uniform(-0.5, 0.5) * r, y + rng.uniform(-0.28, 0.2) * r
            d.ellipse([xx - r * 0.1, yy - r * 0.06, xx + r * 0.1, yy + r * 0.06], fill=(240, 140, 110))
    if basil:
        for k in range(8):
            a, q = rng.uniform(0, 6.28), rng.uniform(0.15, 0.68)
            x, y = W_ / 2 + math.cos(a) * W_ / 2 * q, H_ / 2 + math.sin(a) * H_ / 2 * q
            r = W_ * 0.030
            d.ellipse([x - r, y - r * 0.4, x + r, y + r * 0.4], fill=(60, 140, 66))
            d.line([(x - r, y), (x + r, y)], fill=(110, 186, 100), width=2 * s)
    if cuts:
        for k in range(4):
            a = math.radians(k * 45 + 12)
            d.line([(W_ / 2 - math.cos(a) * W_ * 0.47, H_ / 2 - math.sin(a) * H_ * 0.47), (W_ / 2 + math.cos(a) * W_ * 0.47, H_ / 2 + math.sin(a) * H_ * 0.47)], fill=(196, 128, 50), width=4 * s)
    return _down(im)


@lru_cache(maxsize=4)
def open_box(w=1150, lid=True):
    """Open pizza box, 3/4 view, no pizza. Origin: returns sprite; the pizza sits at centre of the base."""
    H_ = w * 1.02
    im, d = _ss(w * 1.12, H_)
    s = SSX
    q = w * s
    # base quad (wider at the front)
    bl, br = (0.12 * q, 0.55 * q), (1.0 * q, 0.55 * q)
    fl, fr = (0.0 * q, 0.93 * q), (1.12 * q, 0.93 * q)
    hh = 0.085 * q
    if lid:
        tl, tr = (0.10 * q, 0.0 * q), (1.02 * q, 0.0 * q)
        d.polygon([tl, tr, br, bl], fill=lt(CARD, 0.04))
        d.polygon([(tl[0], tl[1]), (tr[0], tr[1]), (tr[0] - 0.02 * q, 0.03 * q), (tl[0] + 0.02 * q, 0.03 * q)], fill=dk(CARD, 0.8))
        for k in range(9):
            y = 0.06 * q + k * 0.055 * q
            d.line([(0.115 * q, y), (1.005 * q, y)], fill=dk(CARD, 0.93), width=3 * s)
        d.polygon([bl, br, (br[0], br[1] - 0.03 * q), (bl[0], bl[1] - 0.03 * q)], fill=dk(CARD, 0.7))
        # grease spots
        for (x, y, r) in ((0.4, 0.3, 0.05), (0.66, 0.2, 0.035), (0.58, 0.4, 0.028)):
            d.ellipse([(x - r) * q, (y - r * 0.8) * q, (x + r) * q, (y + r * 0.8) * q], fill=dk(CARD, 0.88))
    d.polygon([bl, br, fr, fl], fill=dk(CARD, 0.72))
    d.polygon([(0.15 * q, 0.565 * q), (0.97 * q, 0.565 * q), (1.07 * q, 0.92 * q), (0.05 * q, 0.92 * q)], fill=lt(CARD, 0.12))
    # side walls + front wall
    d.polygon([bl, (bl[0], bl[1] - hh * 0.7), (fl[0], fl[1] - hh), fl], fill=dk(CARD, 0.82))
    d.polygon([br, (br[0], br[1] - hh * 0.7), (fr[0], fr[1] - hh), fr], fill=dk(CARD, 0.82))
    d.polygon([(fl[0], fl[1] - hh * 0.55), (fr[0], fr[1] - hh * 0.55), (fr[0], H_ * s), (fl[0], H_ * s)], fill=CARD)
    d.line([(fl[0], fl[1] - hh * 0.55), (fr[0], fr[1] - hh * 0.55)], fill=lt(CARD, 0.3), width=6 * s)
    return _down(im)


@lru_cache(maxsize=8)
def boxed(w=1150, lid=False, cheese=True, pizza=True):
    """Open box with a pizza inside (front wall overlaps the pizza). Table foot point = (w*0.56, w*(0.735)) from the sprite's top-left."""
    b = open_box(w, lid).copy()
    front = b.crop((0, int(w * 0.885), b.width, b.height))
    if pizza:
        pw = int(w * 0.72)
        p = pizza_34(pw, cheese=cheese)
        b.alpha_composite(p, (int(w * 0.56 - pw / 2), int(w * 0.565)))
    b.alpha_composite(front, (0, int(w * 0.885)))
    return b


def steam(img, x, y, t, n=5, h=330, w=54, spread=300, a=0.55, col=(255, 255, 255)):
    for k in range(n):
        ph = (t * 0.9 + k / n) % 1
        xx = x + (k - (n - 1) / 2) * spread / max(1, n - 1) + 26 * math.sin(ph * 7 + k * 2)
        glow_at(img, xx, y - h * ph, w * (0.8 + 1.2 * ph), col, round(a * math.sin(math.pi * min(1, ph * 1.05 + 0.05)), 1))


# ------------------------------------------------------------ cut-away side view of a closed box
def side_box(img, cx, base, w, sag, t, saver=False, stick=0.0, face=None, lid_up=0.0, cheese_gone=False):
    """Cross-section: cardboard base/walls, pizza slab, sagging lid. sag 0..1 ; lid_up lifts the lid (with cheese when stick>0)."""
    d = ImageDraw.Draw(img)
    hw = w / 2
    H = w * 0.40
    top = base - H
    floor_shadow(img, cx, base + 34, w * 0.62, 0.4)
    d = ImageDraw.Draw(img)
    # inside back wall
    d.rectangle([cx - hw, top, cx + hw, base], fill=dk(CARD, 0.66))
    d.rectangle([cx - hw, top, cx + hw, top + 40], fill=dk(CARD, 0.54))
    # pizza slab
    pz = base - 24
    d.rounded_rectangle([cx - hw * 0.90, pz - 52, cx + hw * 0.90, pz], 26, fill=CRUST)
    d.rounded_rectangle([cx - hw * 0.90, pz - 92, cx - hw * 0.74, pz - 4], 34, fill=lt(CRUST, 0.08))
    d.rounded_rectangle([cx + hw * 0.74, pz - 92, cx + hw * 0.90, pz - 4], 34, fill=lt(CRUST, 0.08))
    d.rectangle([cx - hw * 0.76, pz - 62, cx + hw * 0.76, pz - 44], fill=SAUCE)
    if not cheese_gone:
        pts = [(cx - hw * 0.76, pz - 58)]
        for k in range(15):
            pts.append((cx - hw * 0.76 + hw * 1.52 * k / 14, pz - 84 - 9 * math.sin(k * 1.9)))
        pts.append((cx + hw * 0.76, pz - 58))
        d.polygon(pts, fill=CHEESE)
        for k in range(6):
            x = cx - hw * 0.6 + k * hw * 0.24
            d.rounded_rectangle([x - 46, pz - 104, x + 46, pz - 82], 10, fill=(196, 50, 40))
    else:
        for k in range(4):
            x = cx - hw * 0.55 + k * hw * 0.36
            d.ellipse([x - 30, pz - 74, x + 30, pz - 56], fill=CHEESE)
    # walls
    d.rectangle([cx - hw - 26, top - 4, cx - hw, base + 26], fill=CARD)
    d.rectangle([cx + hw, top - 4, cx + hw + 26, base + 26], fill=CARD)
    d.rectangle([cx - hw - 26, base, cx + hw + 26, base + 30], fill=CARD_D)
    for k in range(int(w / 26)):
        x = cx - hw - 14 + k * 27
        d.line([(x, base + 6), (x + 13, base + 24)], fill=dk(CARD_D, 0.7), width=4)
    # lid
    depth = (H - 128) * sag
    ly = top - 14 - lid_up
    lid = []
    for k in range(25):
        u = k / 24
        lid.append((cx - hw - 34 + (w + 68) * u, ly + depth * math.sin(math.pi * u) ** 1.6))
    if stick > 0:
        # cheese strings from pizza to lid
        for k in range(9):
            u = 0.24 + 0.52 * k / 8
            lx = cx - hw - 34 + (w + 68) * u
            yy = ly + depth * math.sin(math.pi * u) ** 1.6 + 20
            y2 = pz - 70
            mid = 26 * (1 - min(1, abs(y2 - yy) / 420)) + 9
            d.polygon([(lx - 34, yy), (lx + 34, yy), (lx + mid, (yy + y2) / 2), (lx + 32, y2), (lx - 32, y2), (lx - mid, (yy + y2) / 2)], fill=CHEESE if k % 2 else CHEESE_L)
        blob = [(x, y + 16 + 20 * abs(math.sin(k * 1.3))) for k, (x, y) in enumerate(lid[6:19])]
        d.polygon(lid[6:19] + blob[::-1], fill=CHEESE)
        for k in (8, 11, 14, 16):
            x, y = lid[k]
            d.rounded_rectangle([x - 40, y + 20, x + 40, y + 42], 10, fill=(196, 50, 40))
    if saver:
        sp = tiny_table(int(w * 0.27), face)
        paste_at(img, sp, int(cx - sp.width / 2), int(pz - 84 - sp.height + 10))
        d = ImageDraw.Draw(img)
    d.line(lid, fill=dk(CARD_D, 0.8), width=40, joint='curve')
    d.line(lid, fill=CARD_L, width=28, joint='curve')
    for k in range(0, 24):
        x, y = lid[k]
        d.line([(x, y - 9), (x + 14, y + 9)], fill=CARD, width=4)
    return lid, pz


# ------------------------------------------------------------ ants
def ant(img, x, y, s, t, ph=0.0, flip=False, hat=None, fork=False, happy=True, talk=False):
    im = Image.new('RGBA', (int(330 * s), int(420 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = s
    c, cl = (150, 62, 40), (188, 90, 60)
    b = 5 * math.sin(t * 6 + ph)
    cx = 165 * q
    # legs
    for sx in (-1, 1):
        d.line([(cx, 330 * q), (cx + sx * 40 * q, 360 * q), (cx + sx * 46 * q, 408 * q)], fill=dk(c, 0.6), width=int(13 * q), joint='curve')
    d.ellipse([cx - 62 * q, 246 * q, cx + 62 * q, 366 * q], fill=c)
    d.ellipse([cx - 40 * q, 256 * q, cx + 6 * q, 306 * q], fill=cl)
    d.ellipse([cx - 40 * q, 196 * q, cx + 40 * q, 262 * q], fill=dk(c, 0.88))
    # arms
    wv = 0.5 * math.sin(t * 8 + ph)
    d.line([(cx - 30 * q, 226 * q), (cx - 80 * q, 250 * q), (cx - (112 - 14 * wv) * q, (216 + 14 * wv) * q)], fill=dk(c, 0.6), width=int(12 * q), joint='curve')
    d.line([(cx + 30 * q, 226 * q), (cx + 80 * q, 250 * q), (cx + (112 - 14 * wv) * q, (206 + 20 * wv) * q)], fill=dk(c, 0.6), width=int(12 * q), joint='curve')
    if fork:
        fx, fy = cx + (112 - 14 * wv) * q, (206 + 20 * wv) * q
        d.line([(fx, fy + 24 * q), (fx, fy - 70 * q)], fill=(214, 220, 230), width=int(8 * q))
        for k in (-1, 0, 1):
            d.line([(fx + k * 11 * q, fy - 66 * q), (fx + k * 11 * q, fy - 104 * q)], fill=(214, 220, 230), width=int(6 * q))
        d.line([(fx - 11 * q, fy - 66 * q), (fx + 11 * q, fy - 66 * q)], fill=(214, 220, 230), width=int(7 * q))
    # head + antennae
    hy = 130 * q + b * q
    for sx in (-1, 1):
        d.line([(cx + sx * 26 * q, hy - 56 * q), (cx + sx * 56 * q, hy - 104 * q), (cx + sx * (84 + b) * q, hy - 96 * q)], fill=dk(c, 0.6), width=int(9 * q), joint='curve')
        d.ellipse([cx + sx * (84 + b) * q - 11 * q, hy - 107 * q, cx + sx * (84 + b) * q + 11 * q, hy - 85 * q], fill=dk(c, 0.6))
    d.ellipse([cx - 82 * q, hy - 70 * q, cx + 82 * q, hy + 70 * q], fill=c)
    d.ellipse([cx - 58 * q, hy - 58 * q, cx - 4 * q, hy - 14 * q], fill=cl)
    obj_face(d, cx, hy - 4 * q, 22 * q, 'happy' if happy else 'sad', (0.3 * math.sin(t * 2 + ph), 0.2), talk)
    # napkin bib
    d.polygon([(cx - 34 * q, 206 * q), (cx + 34 * q, 206 * q), (cx, 272 * q)], fill=(250, 250, 250), outline=(190, 194, 206))
    if hat == 'top':
        d.rectangle([cx - 38 * q, hy - 138 * q, cx + 38 * q, hy - 66 * q], fill=(30, 28, 38))
        d.rectangle([cx - 60 * q, hy - 74 * q, cx + 60 * q, hy - 60 * q], fill=(30, 28, 38))
        d.rectangle([cx - 38 * q, hy - 90 * q, cx + 38 * q, hy - 78 * q], fill=(206, 50, 60))
    if hat == 'bow':
        d.polygon([(cx, hy - 72 * q), (cx - 50 * q, hy - 104 * q), (cx - 50 * q, hy - 44 * q)], fill=(240, 100, 150))
        d.polygon([(cx, hy - 72 * q), (cx + 50 * q, hy - 104 * q), (cx + 50 * q, hy - 44 * q)], fill=(240, 100, 150))
        d.ellipse([cx - 14 * q, hy - 86 * q, cx + 14 * q, hy - 58 * q], fill=(214, 70, 120))
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    paste_at(img, im, int(x - im.width / 2), int(y - im.height))


# ------------------------------------------------------------ toothpicks
def toothpick(img, x0, y0, x1, y1, w=13):
    d = ImageDraw.Draw(img)
    thick(d, [(x0, y0), (x1, y1)], w + 6, (120, 80, 44))
    thick(d, [(x0, y0), (x1, y1)], w, (238, 202, 144))
    d.line([(x0 - 2, y0), (x1 - 2, y1)], fill=(255, 232, 190), width=4)


# ------------------------------------------------------------ places
@cached
def table_plate():
    """Cosy kitchen/dining room, wooden table filling the lower part (hero shots)."""
    im = Image.new('RGBA', (PW, PH), (120, 176, 178))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 96):
        d.rectangle([x, 0, x + 48, 1100], fill=(128, 185, 186))
    d.rectangle([0, 760, PW, 1100], fill=(244, 238, 226))
    for x in range(0, PW, 112):
        for y in range(772, 1100, 112):
            d.rounded_rectangle([x + 4, y + 4, x + 106, y + 106], 10, fill=(252, 248, 240) if (x // 112 + y // 112) % 3 else (214, 232, 230))
    # window
    d.rounded_rectangle([760, 130, 1190, 660], 18, fill=(250, 246, 238))
    d.rectangle([790, 160, 1160, 630], fill=(150, 208, 240))
    d.ellipse([820, 470, 1010, 680], fill=(104, 170, 104))
    d.ellipse([960, 500, 1180, 700], fill=(90, 154, 94))
    d.rectangle([790, 630, 1160, 660], fill=(250, 246, 238))
    d.rectangle([968, 160, 982, 630], fill=(250, 246, 238))
    for (a, b) in ((760, 830), (1120, 1190)):
        d.polygon([(a, 110), (b, 110), (b - 12, 560), (a + 6, 560)], fill=(244, 150, 90))
    # shelf + jars
    d.rectangle([60, 470, 640, 500], fill=(160, 108, 66))
    for k, (x, h, c) in enumerate(((90, 130, (230, 100, 80)), (210, 170, (250, 210, 100)), (330, 120, (130, 180, 110)), (450, 160, (240, 160, 180)))):
        d.rounded_rectangle([x, 470 - h, x + 90, 470], 14, fill=(232, 240, 244))
        d.rounded_rectangle([x + 8, 470 - h * 0.7, x + 82, 462], 10, fill=c)
        d.rectangle([x + 4, 470 - h - 20, x + 86, 470 - h + 6], fill=(190, 130, 80))
    d.ellipse([560, 380, 640, 470], fill=(206, 110, 70))
    for k in range(6):
        a = -2.6 + k * 0.42
        d.ellipse([600 + math.cos(a) * 74 - 30, 370 + math.sin(a) * 90 - 24, 600 + math.cos(a) * 74 + 30, 370 + math.sin(a) * 90 + 24], fill=(74, 150, 84))
    # pendant lamp
    d.line([(400, 0), (400, 90)], fill=(60, 54, 60), width=8)
    d.polygon([(330, 190), (470, 190), (430, 86), (370, 86)], fill=(232, 90, 70))
    # table top
    d.rectangle([0, 1080, PW, PH], fill=(186, 126, 78))
    rng = np.random.default_rng(3)
    for k in range(9):
        y0 = 1080 + (k / 9) ** 1.35 * 1224
        y1 = 1080 + ((k + 1) / 9) ** 1.35 * 1224
        c = [(190, 130, 80), (180, 120, 72), (198, 138, 88)][k % 3]
        d.rectangle([0, y0, PW, y1], fill=c)
        d.line([(0, y0), (PW, y0)], fill=(140, 90, 54), width=5)
        for _ in range(7):
            x = rng.uniform(0, PW)
            yy = rng.uniform(y0 + 10, y1 - 6)
            d.line([(x, yy), (x + rng.uniform(80, 260), yy)], fill=dk(c, 0.92), width=4)
    d.rectangle([0, 1080, PW, 1100], fill=(214, 154, 102))
    arr = to_arr(im)
    arr = arr + (radial(PW, PH, 420, 400, 900, 1.7) * 0.18)[..., None] * np.array([1.0, 0.9, 0.62], np.float32)
    return finish_plate(to_img(np.clip(arr, 0, 1)), 0.38, 61)


@cached
def ant_plate():
    """Ant's-eye view: the pizza is a landscape, box walls in the distance."""
    arr = vgrad(PW, PH, [(0, '#8A5F38'), (0.40, '#C89A63'), (0.55, '#D8AC74')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    for k in range(14):
        d.line([(k * 100, 0), (k * 100 - 40, 1100)], fill=(150, 108, 68), width=5)
    d.polygon([(0, 0), (PW, 0), (PW, 210), (0, 300)], fill=(112, 76, 46))
    # crust hills
    d.ellipse([-300, 940, 700, 1500], fill=(206, 142, 68))
    d.ellipse([500, 900, 1700, 1500], fill=(218, 154, 78))
    d.ellipse([-260, 980, 640, 1500], fill=(226, 164, 88))
    rng = np.random.default_rng(5)
    for _ in range(40):
        x, y, r = rng.uniform(0, PW), rng.uniform(960, 1160), rng.uniform(8, 30)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(180, 116, 52))
    d.rectangle([0, 1190, PW, PH], fill=(250, 200, 84))
    d.ellipse([-200, 1130, PW + 200, 1330], fill=(250, 200, 84))
    for _ in range(60):
        x, y = rng.uniform(-40, PW), rng.uniform(1230, PH)
        r = (30 + (y - 1200) * 0.09) * rng.uniform(0.7, 1.5)
        d.ellipse([x - r * 1.6, y - r * 0.5, x + r * 1.6, y + r * 0.5], fill=[(255, 222, 130), (244, 184, 70), (255, 232, 160)][rng.integers(0, 3)])
    for (x, y, r) in ((180, 1420, 150), (1160, 1400, 160), (90, 2080, 270), (1240, 2100, 280)):
        d.ellipse([x - r, y - r * 0.42 + 22, x + r, y + r * 0.42 + 22], fill=(140, 34, 28))
        d.ellipse([x - r, y - r * 0.42, x + r, y + r * 0.42], fill=(204, 58, 44))
        d.ellipse([x - r * 0.82, y - r * 0.33, x + r * 0.82, y + r * 0.31], fill=(220, 84, 62))
    for (x, y) in ((420, 1330), (860, 1310)):
        d.ellipse([x - 90, y - 34, x + 90, y + 34], fill=(64, 146, 70))
        d.line([(x - 90, y), (x + 90, y)], fill=(120, 196, 110), width=7)
    return finish_plate(im, 0.34, 62)


@cached
def argentina_plate(year=1960):
    """Old pizzeria in Argentina: checkered floor, brick oven, blue-and-white bunting."""
    im = Image.new('RGBA', (PW, PH), (240, 222, 186))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 900], fill=(244, 228, 194))
    d.rectangle([0, 900, PW, 1560], fill=(94, 150, 170))
    for x in range(0, PW, 90):
        for y in range(904, 1560, 90):
            d.rectangle([x + 3, y + 3, x + 87, y + 87], fill=(110, 168, 188) if (x // 90 + y // 90) % 2 else (232, 240, 240))
    d.rectangle([0, 884, PW, 910], fill=(120, 78, 48))
    # brick oven
    d.pieslice([740, 560, 1340, 1160], 180, 360, fill=(170, 88, 66))
    d.rectangle([740, 858, 1340, 1560], fill=(170, 88, 66))
    rng = np.random.default_rng(2)
    for r in range(17):
        y = 860 + r * 42
        for q in range(9):
            x = 740 + q * 78 - (r % 2) * 38
            d.rectangle([max(742, x + 3), y + 3, x + 74, y + 38], fill=[(182, 98, 74), (164, 84, 62), (194, 110, 84)][rng.integers(0, 3)])
    d.pieslice([850, 830, 1230, 1210], 180, 360, fill=(36, 22, 22))
    d.rectangle([850, 1018, 1230, 1180], fill=(36, 22, 22))
    d.rectangle([820, 1176, 1260, 1212], fill=(120, 78, 48))
    # shelves with bottles
    for y in (420, 700):
        d.rectangle([60, y, 600, y + 24], fill=(132, 88, 54))
        for k in range(8):
            x = 86 + k * 64
            c = [(70, 130, 80), (170, 60, 50), (210, 170, 80), (80, 110, 160)][(k + y) % 4]
            d.rounded_rectangle([x, y - 110, x + 36, y], 10, fill=c)
            d.rectangle([x + 11, y - 146, x + 25, y - 104], fill=c)
            d.rectangle([x + 5, y - 74, x + 31, y - 36], fill=(246, 240, 224))
    # sky-blue and white bunting
    for row, yy in enumerate((70, 210)):
        for k in range(12):
            x0 = -20 + k * 114
            dy = 44 * math.sin(k / 11 * math.pi) + yy
            c = (112, 178, 226) if (k + row) % 2 else (252, 252, 252)
            d.polygon([(x0, dy), (x0 + 100, dy + 6), (x0 + 50, dy + 118)], fill=c)
        d.line([(k * 60 - 20, yy + 44 * math.sin(k / 23 * math.pi)) for k in range(24)], fill=(110, 80, 60), width=6)
    # floor
    for r in range(8):
        y0 = 1560 + (r / 8) ** 1.3 * 744
        y1 = 1560 + ((r + 1) / 8) ** 1.3 * 744
        n = 9
        for q in range(-6, n + 6):
            def X(q_, y_):
                f = (y_ - 1560) / 744
                return CX + (q_ - n / 2) * 150 * (1 + 0.9 * f)
            c = (196, 74, 60) if (r + q) % 2 else (246, 236, 214)
            d.polygon([(X(q, y0), y0), (X(q + 1, y0), y0), (X(q + 1, y1), y1), (X(q, y1), y1)], fill=c)
    arr = to_arr(im)
    arr = arr + (radial(PW, PH, 1040, 1080, 520, 1.6) * 0.34)[..., None] * np.array([1.0, 0.62, 0.25], np.float32)
    return finish_plate(to_img(np.clip(arr, 0, 1)), 0.38, 63)


@cached
def workshop70_plate():
    """1970s home workshop: orange-brown wallpaper, pegboard, lava lamp, desk."""
    im = Image.new('RGBA', (PW, PH), (214, 142, 70))
    d = ImageDraw.Draw(im)
    for y in range(-60, 1500, 150):
        for x in range((y // 150 % 2) * 75 - 75, PW + 80, 150):
            d.ellipse([x - 62, y - 62, x + 62, y + 62], fill=(232, 168, 84))
            d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=(176, 92, 48))
            d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=(246, 206, 120))
    # pegboard with tools
    d.rectangle([80, 330, 620, 860], fill=(196, 160, 116), outline=(120, 80, 50), width=14)
    for x in range(120, 600, 44):
        for y in range(370, 840, 44):
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(140, 104, 70))
    d.rectangle([150, 420, 172, 640], fill=(150, 90, 50))
    d.rounded_rectangle([116, 400, 226, 456], 10, fill=(120, 126, 140))
    d.line([(300, 430), (300, 700)], fill=(170, 176, 190), width=18)
    d.rounded_rectangle([282, 640, 318, 780], 12, fill=(206, 60, 50))
    d.polygon([(400, 440), (560, 480), (560, 540), (400, 500)], fill=(176, 182, 196))
    d.rounded_rectangle([380, 420, 430, 530], 14, fill=(150, 90, 50))
    d.arc([420, 590, 560, 730], 0, 360, fill=(230, 190, 60), width=22)
    # poster: sun-ray retro circle
    d.rectangle([760, 300, 1180, 820], fill=(250, 236, 200), outline=(120, 80, 50), width=12)
    for r, c in ((170, (206, 70, 50)), (126, (236, 140, 60)), (84, (250, 206, 100)), (42, (250, 236, 200))):
        d.pieslice([970 - r, 560 - r, 970 + r, 560 + r], 180, 360, fill=c)
    d.rectangle([800, 560, 1140, 580], fill=(120, 80, 50))
    f = jfont(110)
    d.text((970 - f.getlength('1974') / 2, 620), '1974', font=f, fill=(120, 60, 40))
    # shelf + lava lamp
    d.rectangle([760, 980, 1296, 1006], fill=(120, 78, 48))
    d.polygon([(860, 980), (940, 980), (920, 930), (880, 930)], fill=(206, 170, 90))
    d.polygon([(872, 930), (928, 930), (916, 760), (884, 760)], fill=(240, 90, 120))
    d.ellipse([884, 790, 916, 840], fill=(255, 190, 80))
    d.ellipse([878, 866, 920, 912], fill=(255, 190, 80))
    d.rounded_rectangle([1010, 850, 1230, 980], 14, fill=(110, 66, 40))
    d.rectangle([1030, 870, 1140, 950], fill=(200, 190, 160))
    for k in range(4):
        d.ellipse([1160, 866 + k * 26, 1180, 886 + k * 26], fill=(230, 200, 120))
    wood_floor(d, 1500, (128, 78, 46))
    d.ellipse([180, 1760, 1120, 2240], fill=(204, 96, 46))
    d.ellipse([280, 1810, 1020, 2190], fill=(238, 178, 88))
    d.ellipse([400, 1870, 900, 2130], fill=(150, 72, 40))
    return finish_plate(im, 0.42, 64)


@cached
def factory_plate():
    arr = vgrad(PW, PH, [(0, '#33506B'), (0.7, '#52789A'), (1, '#2D475F')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 216):
        d.rectangle([x, 200, x + 180, 720], fill=(120, 170, 200))
        for y in range(200, 720, 130):
            d.line([(x, y), (x + 180, y)], fill=(60, 86, 110), width=8)
        d.line([(x + 90, 200), (x + 90, 720)], fill=(60, 86, 110), width=8)
    d.rectangle([0, 90, PW, 140], fill=(214, 170, 70))
    for x in range(0, PW, 90):
        d.polygon([(x, 90), (x + 45, 90), (x + 25, 140), (x - 20, 140)], fill=(50, 50, 58))
    for x in (120, 700, 1180):
        d.rectangle([x, 140, x + 36, 900], fill=(74, 100, 124))
        d.ellipse([x - 20, 860, x + 56, 936], fill=(94, 122, 148))
    d.rectangle([0, 1900, PW, PH], fill=(62, 72, 86))
    for x in range(-200, PW, 260):
        d.polygon([(x, 1900), (x + 60, 1900), (x - 60, PH), (x - 160, PH)], fill=(74, 86, 102))
    return finish_plate(im, 0.42, 65)


def conveyor(img, y, t, speed=520, col=(60, 64, 76), h=74):
    d = ImageDraw.Draw(img)
    d.rectangle([0, y, PW, y + h], fill=col)
    d.rectangle([0, y, PW, y + 16], fill=lt(col, 0.25))
    off = (t * speed) % 96
    for k in range(-1, 15):
        x = k * 96 + off
        d.line([(x, y + 2), (x - 14, y + 16)], fill=dk(col, 0.6), width=8)
    for k in range(8):
        x = 80 + k * 170
        d.ellipse([x - 30, y + 14, x + 30, y + h - 0], fill=(150, 156, 170))
        a = t * 9 + k
        d.line([(x - 22 * math.cos(a), y + 44 - 22 * math.sin(a)), (x + 22 * math.cos(a), y + 44 + 22 * math.sin(a))], fill=(90, 96, 110), width=7)


@cached
def showroom_plate():
    """Generic furniture showroom (no logos)."""
    im = Image.new('RGBA', (PW, PH), (238, 236, 230))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 250], fill=(66, 72, 86))
    for x in range(60, PW, 230):
        d.rectangle([x, 120, x + 120, 140], fill=(255, 246, 214))
        d.polygon([(x, 140), (x + 120, 140), (x + 220, 560), (x - 100, 560)], fill=(244, 240, 226))
    d.rectangle([0, 1420, PW, PH], fill=(206, 196, 182))
    for x in range(-600, PW + 600, 200):
        d.line([(CX + (x - CX) * 0.6, 1420), (CX + (x - CX) * 1.7, PH)], fill=(190, 178, 162), width=6)
    # blue + yellow colour-block wall (generic)
    d.rectangle([0, 560, PW, 1420], fill=(76, 132, 200))
    d.rectangle([0, 1330, PW, 1420], fill=(250, 214, 80))
    # room set: shelf, sofa, lamp, plant
    d.rectangle([60, 760, 400, 1330], fill=(250, 248, 244))
    for y in (780, 960, 1140):
        d.rectangle([84, y, 376, y + 160], fill=(214, 220, 228))
        for k in range(5):
            c = [(230, 100, 90), (250, 200, 90), (110, 180, 140), (120, 140, 210), (240, 160, 190)][(k + y // 90) % 5]
            d.rectangle([100 + k * 40, y + 40 + (k % 3) * 14, 130 + k * 40, y + 160], fill=c)
    d.line([(1190, 700), (1190, 1330)], fill=(70, 70, 80), width=12)
    d.polygon([(1100, 760), (1280, 760), (1240, 620), (1140, 620)], fill=(255, 236, 170))
    d.rounded_rectangle([830, 1060, 1290, 1330], 50, fill=(240, 130, 100))
    d.rounded_rectangle([800, 1180, 1296, 1420], 40, fill=(226, 114, 86))
    return finish_plate(im, 0.3, 66)


@cached
def pizzeria_now_plate():
    im = Image.new('RGBA', (PW, PH), (52, 104, 98))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 130):
        d.rectangle([x, 0, x + 126, 1200], fill=(56, 112, 105))
    d.rectangle([0, 560, PW, 580], fill=(214, 170, 90))
    # menu boards
    for (x, w) in ((70, 520), (700, 520)):
        d.rounded_rectangle([x, 180, x + w, 520], 16, fill=(34, 32, 38), outline=(168, 112, 66), width=14)
        rng = np.random.default_rng(x)
        for k in range(5):
            y = 224 + k * 54
            d.line([(x + 40, y), (x + 40 + rng.integers(160, 260), y)], fill=(236, 232, 220), width=10)
            d.line([(x + w - 110, y), (x + w - 46, y)], fill=(250, 206, 100), width=10)
    # hanging lamps
    for x in (200, 648, 1096):
        d.line([(x, 0), (x, 610)], fill=(30, 28, 34), width=7)
        d.pieslice([x - 80, 600, x + 80, 760], 180, 360, fill=(230, 90, 60))
        d.ellipse([x - 22, 664, x + 22, 708], fill=(255, 240, 180))
    # back shelf
    d.rectangle([0, 1080, PW, 1106], fill=(168, 112, 66))
    for k in range(10):
        x = 40 + k * 128
        if k % 3 == 1:
            for j in range(4):
                d.rectangle([x, 1050 - j * 34, x + 100, 1080 - j * 34], fill=CARD if j % 2 else CARD_L, outline=CARD_D)
        else:
            d.rounded_rectangle([x + 20, 960, x + 74, 1080], 14, fill=[(196, 60, 50), (240, 196, 90), (100, 160, 100)][k % 3])
            d.rectangle([x + 30, 930, x + 64, 966], fill=(240, 236, 226))
    arr = to_arr(im)
    for x in (200, 648, 1096):
        arr = arr + (radial(PW, PH, x, 760, 560, 1.7) * 0.24)[..., None] * np.array([1.0, 0.82, 0.5], np.float32)
    return finish_plate(to_img(np.clip(arr, 0, 1)), 0.4, 67)


def shop_front(img, y=1620):
    """Counter drawn in front of the people behind it."""
    if 'cnt' not in _C:
        im = Image.new('RGBA', (PW, PH - 1500), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 60, PW, 120], fill=(228, 186, 130))
        d.rectangle([0, 60, PW, 76], fill=(246, 212, 164))
        d.rectangle([0, 120, PW, im.height], fill=(170, 60, 50))
        for x in range(0, PW, 162):
            d.rounded_rectangle([x + 16, 160, x + 146, im.height + 40], 14, fill=(190, 76, 62))
        d.rectangle([0, 120, PW, 140], fill=(130, 42, 36))
        _C['cnt'] = im
    paste_at(img, _C['cnt'], 0, y - 60)


def sofa_scene_floor(img):
    pass

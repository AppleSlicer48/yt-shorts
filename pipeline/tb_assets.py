"""Props and settings for 'Were Tea Bags Invented by Accident?' (2026-12-19). Generic stand-ins, no logos."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX, plate_img
from scenes import _ss, _down, dk, lt, put, floor_shadow, finish_plate, wood_floor, window, kitchen_plate, dining_plate, desk_plate
from cartoon import person, PRESETS, paste_person, talk_frame
from kk_assets import Ov, stage2_plate
from dh_assets import (P, u_, soft_light, shade_rect, stext, cache, teen_kitchen_plate, counter_front, fruit_bowl, utensil_jar,
                       mainstreet_plate, envelope_sp, number_chip, GOLD, REDC, CREAM, INKC)

SSG = 2
TEA = (150, 82, 40)       # brewed tea
TEA_D = (100, 50, 22)
PAPER = (240, 226, 196)
LEAF = (78, 66, 36)
LEAF2 = (104, 92, 46)
SILK = (250, 236, 214)

# ---------------------------------------------------------------- people
TEEN = dict(PRESETS['girl'])
FRIEND = dict(PRESETS['boy'], skin='brown', hat=None, hair='curly', hair_color=(30, 22, 18), top=(250, 170, 60), bottom=(60, 70, 120))
SULLY = dict(skin='light', hair='side', hair_color=(70, 45, 30), top=(250, 250, 246), bottom=(60, 55, 60), tie=(150, 40, 50),
             mustache=True, apron=(120, 80, 50))
SULLY_SUIT = dict(skin='light', hair='side', hair_color=(70, 45, 30), top=(70, 62, 58), bottom=(55, 50, 52), tie=(150, 40, 50),
                  mustache=True, hat='fedora', hat_color=(60, 50, 45))
LADY = dict(skin='light', hair='bun', hair_color=(120, 70, 40), top=(110, 140, 180), bottom=(80, 100, 140), dress=True)
LADY2 = dict(skin='tan', hair='bun', hair_color=(40, 28, 24), top=(190, 110, 130), bottom=(150, 80, 100), dress=True)
GENT = dict(PRESETS['salesman'], skin='medium', hat='fedora', hat_color=(60, 60, 70), top=(90, 80, 70), tie=(200, 160, 40))
GRAN = dict(PRESETS['grandma'], skin='light', top=(120, 150, 110))
ROBERTA = dict(skin='light', hair='bun', hair_color=(90, 55, 35), top=(120, 60, 90), bottom=(95, 45, 70), dress=True)
MARY = dict(skin='light', hair='bun', hair_color=(200, 140, 70), top=(60, 110, 120), bottom=(40, 85, 95), dress=True, glasses=True)


# ---------------------------------------------------------------- tea bags
def tea_bag(w=420, string=600, tag=True, wet=0.0, seed=1):
    """Modern rectangular paper tea bag hanging from a string with a plain tag. Returns (sprite, (ax, ay)) where
    (ax, ay) is the top of the string (the tag end is at the top)."""
    key = ('teabag', int(w), int(string), tag, round(wet, 2), seed)

    def mk():
        h = int(w * 1.12)
        tagw, tagh = int(w * 0.42), int(w * 0.36)
        top = tagh + string
        Wd, Hd = w + 40, top + h + 40
        im, d = _ss(Wd, Hd)
        s = SSG
        x0, y0 = 20 * s, top * s
        bw, bh = w * s, h * s
        col = tuple(int(PAPER[i] * (1 - wet) + (205, 160, 110)[i] * wet) for i in range(3))
        # bag body (two pockets with the fold line)
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=int(22 * s), fill=col, outline=dk(col, 0.72), width=int(5 * s))
        # crimped edges
        for k in range(0, bh, int(14 * s)):
            d.line([(x0 + 6 * s, y0 + k), (x0 + 22 * s, y0 + k + 6 * s)], fill=dk(col, 0.84), width=int(3 * s))
            d.line([(x0 + bw - 6 * s, y0 + k), (x0 + bw - 22 * s, y0 + k + 6 * s)], fill=dk(col, 0.84), width=int(3 * s))
        # top fold band
        d.rectangle([x0 + 4 * s, y0 + 4 * s, x0 + bw - 4 * s, y0 + int(bh * 0.13)], fill=dk(col, 0.93))
        d.line([(x0, y0 + int(bh * 0.13)), (x0 + bw, y0 + int(bh * 0.13))], fill=dk(col, 0.75), width=int(4 * s))
        # leaves showing through (two pockets)
        rng = np.random.default_rng(seed)
        for pocket in (0, 1):
            px0 = x0 + int(bw * (0.1 + 0.42 * pocket))
            py0 = y0 + int(bh * 0.42)
            for k in range(160):
                lx = px0 + rng.random() * bw * 0.36
                ly = py0 - bh * 0.1 + (rng.random() ** 0.5) * bh * 0.58
                r = (5 + rng.random() * 8) * s
                c = LEAF if rng.random() < 0.6 else LEAF2
                c = tuple(int(c[i] * 0.8 + col[i] * 0.2) for i in range(3))
                d.ellipse([lx - r, ly - r * 0.6, lx + r, ly + r * 0.6], fill=c)
        d.line([(x0 + bw / 2, y0 + bh * 0.16), (x0 + bw / 2, y0 + bh - 10 * s)], fill=dk(col, 0.82), width=int(4 * s))
        # puffy pillow shading: darker rim + soft highlight on each pocket
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=int(22 * s), outline=(90, 60, 30, 110), width=int(26 * s))
        for pocket in (0, 1):
            hx0 = x0 + bw * (0.12 + 0.5 * pocket)
            sd.ellipse([hx0, y0 + bh * 0.2, hx0 + bw * 0.26, y0 + bh * 0.55], fill=(255, 255, 255, 90))
        sh = sh.filter(ImageFilter.GaussianBlur(14 * s))
        mask = Image.new('L', im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=int(22 * s), fill=255)
        sh.putalpha(Image.fromarray((np.asarray(sh.getchannel('A'), np.float32) * np.asarray(mask, np.float32) / 255).astype(np.uint8)))
        im.alpha_composite(sh)
        d = ImageDraw.Draw(im)
        # fiber texture
        for k in range(160):
            fx = x0 + rng.random() * bw
            fy = y0 + rng.random() * bh
            d.line([(fx, fy), (fx + rng.normal() * 14 * s, fy + rng.normal() * 6 * s)], fill=dk(col, 0.9), width=s)
        # staple
        cxs = x0 + bw / 2
        d.rectangle([cxs - 22 * s, y0 + 16 * s, cxs + 22 * s, y0 + 26 * s], fill=(175, 178, 186), outline=(120, 122, 130))
        # string
        tx = cxs + 0 * s
        d.line([(cxs, y0 + 20 * s), (tx, tagh * s)], fill=(250, 250, 245), width=int(5 * s))
        d.line([(cxs + 2 * s, y0 + 20 * s), (tx + 2 * s, tagh * s)], fill=(200, 196, 188), width=int(2 * s))
        if tag:
            d.rounded_rectangle([tx - tagw * s / 2, 0, tx + tagw * s / 2, tagh * s], radius=int(8 * s), fill=(214, 64, 70),
                                outline=(160, 40, 48), width=int(4 * s))
            # plain leaf icon (no text, no brand)
            lc = (250, 240, 225)
            cx_, cy_ = tx, tagh * s * 0.5
            leaf_d(d, cx_, cy_, tagw * s * 0.3, -0.6, (250, 240, 225))
            d.line([(cx_ - tagw * s * 0.24, cy_ + tagh * s * 0.2), (cx_ + tagw * s * 0.2, cy_ - tagh * s * 0.16)], fill=(214, 64, 70), width=int(4 * s))
        sp = _down(im)
        return sp, (20 + w / 2, 0)
    return cache(key, mk)


def put_teabag(img, ax, ay, w=420, string=600, swing=0.0, wet=0.0, tag=True, alpha=1.0, seed=1):
    """paste a tea bag so the top of its tag sits at (ax, ay); swing = degrees around that point.
    returns the bag-body centre (plate coords)."""
    sp, (sx, sy) = tea_bag(w, string, tag, wet, seed)
    # pivot: rotate around tag top -> pad the sprite so the pivot is the centre
    pw = max(sx, sp.width - sx)
    big = Image.new('RGBA', (int(pw * 2) + 2, sp.height * 2), (0, 0, 0, 0))
    big.paste(sp, (int(pw - sx), sp.height))
    if swing:
        big = big.rotate(swing, resample=Image.BICUBIC)
    if alpha < 1:
        big.putalpha(big.getchannel('A').point(lambda v: int(v * alpha)))
    paste_at(img, big, int(ax - big.width / 2), int(ay - big.height / 2))
    h = w * 1.12
    tagh = w * 0.36
    dist = tagh + string + h / 2
    a = math.radians(swing)
    return ax - math.sin(a) * dist, ay + math.cos(a) * dist


def silk_bag(w=300, open_k=0.0, gauze=False):
    """Small 1908-style sample pouch: gathered top tied with a ribbon. gauze=True shows an open weave."""
    key = ('silk', int(w), round(open_k, 2), gauze)

    def mk():
        h = int(w * 1.15)
        im, d = _ss(w + 60, h + 60)
        s = SSG
        cx = (w + 60) * s / 2
        top = 70 * s
        base = SILK if not gauze else (238, 232, 216)
        body = [(cx - w * 0.18 * s, top + 40 * s), (cx + w * 0.18 * s, top + 40 * s), (cx + w * 0.44 * s, top + h * 0.55 * s),
                (cx + w * 0.4 * s, top + h * 0.82 * s), (cx, top + h * 0.9 * s), (cx - w * 0.4 * s, top + h * 0.82 * s),
                (cx - w * 0.44 * s, top + h * 0.55 * s)]
        d.polygon(body, fill=base, outline=dk(base, 0.7))
        d.ellipse([cx - w * 0.44 * s, top + h * 0.38 * s, cx + w * 0.44 * s, top + h * 0.92 * s], fill=base, outline=dk(base, 0.7), width=int(4 * s))
        d.polygon(body[:3] + body[-1:], fill=base)
        # leaves visible through the cloth (darker in gauze)
        rng = np.random.default_rng(4)
        vis = 0.35 if not gauze else 0.6
        for k in range(90):
            lx = cx + (rng.random() - 0.5) * w * 0.7 * s
            ly = top + h * (0.5 + rng.random() * 0.36) * s
            r = (5 + rng.random() * 6) * s
            c = tuple(int(LEAF[i] * vis + base[i] * (1 - vis)) for i in range(3))
            d.ellipse([lx - r, ly - r * 0.6, lx + r, ly + r * 0.6], fill=c)
        if gauze:
            for x in range(int(cx - w * 0.46 * s), int(cx + w * 0.46 * s), int(13 * s)):
                d.line([(x, top + 40 * s), (x, top + h * 0.92 * s)], fill=dk(base, 0.8), width=s)
            for y in range(int(top + 40 * s), int(top + h * 0.92 * s), int(13 * s)):
                d.line([(cx - w * 0.46 * s, y), (cx + w * 0.46 * s, y)], fill=dk(base, 0.8), width=s)
        else:
            # silk sheen streaks
            for k in range(5):
                xx = cx - w * 0.3 * s + k * w * 0.14 * s
                d.line([(xx, top + h * 0.3 * s), (xx - 14 * s, top + h * 0.85 * s)], fill=lt(base, 0.7), width=int(7 * s))
        # gathered neck folds + frill
        for k in range(-3, 4):
            d.line([(cx + k * 8 * s, top + 44 * s), (cx + k * 22 * s, top + h * 0.45 * s)], fill=dk(base, 0.82), width=int(3 * s))
        d.polygon([(cx - 50 * s, top), (cx + 50 * s, top), (cx + 22 * s, top + 44 * s), (cx - 22 * s, top + 44 * s)], fill=base, outline=dk(base, 0.7))
        for k in range(-2, 3):
            d.line([(cx + k * 18 * s, top), (cx + k * 9 * s, top + 40 * s)], fill=dk(base, 0.82), width=int(2 * s))
        if open_k < 0.5:
            # ribbon bow
            rc = (200, 60, 80)
            d.rectangle([cx - 30 * s, top + 34 * s, cx + 30 * s, top + 52 * s], fill=rc)
            d.polygon([(cx, top + 43 * s), (cx - 62 * s, top + 14 * s), (cx - 58 * s, top + 72 * s)], fill=rc, outline=dk(rc))
            d.polygon([(cx, top + 43 * s), (cx + 62 * s, top + 14 * s), (cx + 58 * s, top + 72 * s)], fill=rc, outline=dk(rc))
            d.line([(cx - 8 * s, top + 50 * s), (cx - 30 * s, top + 110 * s)], fill=rc, width=int(9 * s))
            d.line([(cx + 8 * s, top + 50 * s), (cx + 34 * s, top + 104 * s)], fill=rc, width=int(9 * s))
            d.ellipse([cx - 14 * s, top + 30 * s, cx + 14 * s, top + 56 * s], fill=dk(rc, 0.85))
        else:
            # snipped open top: jagged edge
            pts = []
            for k in range(9):
                pts.append((cx - 50 * s + k * 12.5 * s, top - (10 if k % 2 else 0) * s))
            d.line(pts, fill=dk(base, 0.6), width=int(3 * s))
        return _down(im)
    return cache(key, mk)


def leaf_d(d, x, y, r, ang, col=LEAF):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for k in range(12):
        a = k / 12 * 2 * math.pi
        px, py = math.cos(a) * r, math.sin(a) * r * 0.42
        pts.append((x + px * ca - py * sa, y + px * sa + py * ca))
    d.polygon(pts, fill=col)


def falling_leaves(img, x0, y0, x1, y1, t, t0, dur=0.8, n=40, seed=3, spread=60, size=1.0):
    """stream of tea leaves from (x0,y0) toward (x1,y1)"""
    if t < t0:
        return
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    for k in range(n):
        st = t0 + rng.random() * dur
        u = (t - st) / 0.45
        if u < 0 or u > 1:
            continue
        x = x0 + (x1 - x0) * u + (rng.random() - 0.5) * spread * u
        y = y0 + (y1 - y0) * u * u
        leaf_d(d, x, y, (9 + rng.random() * 8) * size, rng.random() * 6 + t * 4, LEAF if k % 3 else LEAF2)


# ---------------------------------------------------------------- cups, pots
def mug_sp(w=420, tea=0.0, col=(90, 170, 200), liquid=True):
    """modern mug seen from slightly above. tea 0..1 = clear hot water -> brewed."""
    key = ('mug', int(w), round(tea, 2), tuple(col), liquid)

    def mk():
        h = int(w * 1.0)
        im, d = _ss(int(w * 1.45), h + 40)
        s = SSG
        x0, x1 = 10 * s, w * s
        top = int(w * 0.14 * s)
        # handle
        d.ellipse([x1 - 40 * s, top + h * 0.22 * s, x1 + w * 0.36 * s, top + h * 0.72 * s], outline=dk(col, 0.85), width=int(w * 0.075 * s))
        # body
        d.rounded_rectangle([x0, top, x1, top + h * 0.86 * s], radius=int(w * 0.12 * s), fill=col)
        d.ellipse([x0, top + h * 0.72 * s, x1, top + h * 0.92 * s], fill=col)
        # shading
        d.rectangle([x0 + w * 0.06 * s, top + 30 * s, x0 + w * 0.16 * s, top + h * 0.8 * s], fill=lt(col, 0.35))
        d.rectangle([x1 - w * 0.14 * s, top + 30 * s, x1 - w * 0.04 * s, top + h * 0.8 * s], fill=dk(col, 0.85))
        # dot pattern
        for r_ in range(3):
            for c_ in range(4):
                cx_ = x0 + (w * (0.22 + c_ * 0.18)) * s
                cy_ = top + (h * (0.25 + r_ * 0.2)) * s
                d.ellipse([cx_ - 12 * s, cy_ - 12 * s, cx_ + 12 * s, cy_ + 12 * s], fill=lt(col, 0.55))
        # rim + liquid
        d.ellipse([x0, top - w * 0.12 * s, x1, top + w * 0.12 * s], fill=lt(col, 0.2), outline=dk(col, 0.8), width=int(4 * s))
        if liquid:
            water = (205, 222, 228)
            lc = tuple(int(water[i] * (1 - tea) + TEA[i] * tea) for i in range(3))
            d.ellipse([x0 + 18 * s, top - w * 0.09 * s, x1 - 18 * s, top + w * 0.09 * s], fill=lc)
            d.ellipse([x0 + w * 0.2 * s, top - w * 0.06 * s, x0 + w * 0.45 * s, top - w * 0.01 * s], fill=lt(lc, 0.4))
        return _down(im)
    return cache(key, mk)


def teacup_sp(w=420, tea=0.0, col=(250, 248, 244), flower=(220, 90, 120)):
    """1900s china teacup on a saucer."""
    key = ('teacup', int(w), round(tea, 2))

    def mk():
        h = int(w * 0.7)
        im, d = _ss(int(w * 1.6), h + 120)
        s = SSG
        cx = w * 0.7 * s
        top = 50 * s
        # saucer
        d.ellipse([cx - w * 0.72 * s, top + h * 0.78 * s, cx + w * 0.72 * s, top + h * 1.12 * s], fill=dk(col, 0.88))
        d.ellipse([cx - w * 0.7 * s, top + h * 0.75 * s, cx + w * 0.7 * s, top + h * 1.06 * s], fill=col, outline=(200, 170, 90), width=int(5 * s))
        # handle
        d.ellipse([cx + w * 0.36 * s, top + h * 0.12 * s, cx + w * 0.7 * s, top + h * 0.58 * s], outline=col, width=int(w * 0.06 * s))
        # bowl
        d.chord([cx - w * 0.5 * s, top - h * 0.55 * s, cx + w * 0.5 * s, top + h * 0.95 * s], 0, 180, fill=col, outline=(200, 170, 90), width=int(4 * s))
        d.rectangle([cx - w * 0.5 * s, top, cx + w * 0.5 * s, top + h * 0.2 * s], fill=col)
        # gold band + flowers
        d.line([(cx - w * 0.5 * s, top + 16 * s), (cx + w * 0.5 * s, top + 16 * s)], fill=(210, 170, 70), width=int(7 * s))
        for k in range(3):
            fx, fy = cx + (k - 1) * w * 0.28 * s, top + h * 0.42 * s
            for a in range(5):
                aa = a * 2 * math.pi / 5
                d.ellipse([fx + math.cos(aa) * 16 * s - 12 * s, fy + math.sin(aa) * 16 * s - 12 * s,
                           fx + math.cos(aa) * 16 * s + 12 * s, fy + math.sin(aa) * 16 * s + 12 * s], fill=flower)
            d.ellipse([fx - 9 * s, fy - 9 * s, fx + 9 * s, fy + 9 * s], fill=(250, 210, 80))
            d.line([(fx + 26 * s, fy + 6 * s), (fx + 50 * s, fy + 20 * s)], fill=(90, 150, 90), width=int(6 * s))
        # rim + liquid
        d.ellipse([cx - w * 0.5 * s, top - h * 0.1 * s, cx + w * 0.5 * s, top + h * 0.1 * s], fill=dk(col, 0.92), outline=(200, 170, 90), width=int(4 * s))
        water = (215, 228, 232)
        lc = tuple(int(water[i] * (1 - tea) + TEA[i] * tea) for i in range(3))
        d.ellipse([cx - w * 0.45 * s, top - h * 0.075 * s, cx + w * 0.45 * s, top + h * 0.075 * s], fill=lc)
        return _down(im)
    return cache(key, mk)


def teacup_liquid_center(cx, cy, w):
    """plate coords of the tea surface for a teacup sprite pasted centred at (cx, cy)"""
    h = w * 0.7
    sh = h + 120
    return cx, cy - sh / 2 + 50


def teapot_sp(w=460, col=(250, 248, 244), flower=(90, 130, 200)):
    key = ('teapot', int(w), tuple(col))

    def mk():
        im, d = _ss(int(w * 1.7), int(w * 1.15))
        s = SSG
        cx, cy = w * 0.85 * s, w * 0.65 * s
        r = w * 0.45 * s
        # spout
        d.polygon([(cx + r * 0.7, cy + r * 0.1), (cx + r * 1.55, cy - r * 0.75), (cx + r * 1.68, cy - r * 0.7), (cx + r * 0.85, cy + r * 0.5)], fill=col, outline=dk(col, 0.7))
        # handle
        d.ellipse([cx - r * 1.55, cy - r * 0.55, cx - r * 0.6, cy + r * 0.5], outline=col, width=int(r * 0.2))
        # body
        d.ellipse([cx - r, cy - r * 0.85, cx + r, cy + r * 0.9], fill=col, outline=dk(col, 0.7), width=int(4 * s))
        d.ellipse([cx - r * 0.75, cy - r * 0.65, cx - r * 0.3, cy - r * 0.1], fill=lt(col, 0.6))
        # band + flowers
        d.arc([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55], 10, 170, fill=flower, width=int(8 * s))
        for k in range(3):
            fx, fy = cx + (k - 1) * r * 0.55, cy + r * 0.15
            for a in range(6):
                aa = a * math.pi / 3
                d.ellipse([fx + math.cos(aa) * 14 * s - 11 * s, fy + math.sin(aa) * 14 * s - 11 * s,
                           fx + math.cos(aa) * 14 * s + 11 * s, fy + math.sin(aa) * 14 * s + 11 * s], fill=flower)
        # lid + knob
        d.chord([cx - r * 0.55, cy - r * 1.15, cx + r * 0.55, cy - r * 0.55], 180, 360, fill=col, outline=dk(col, 0.7), width=int(4 * s))
        d.ellipse([cx - r * 0.14, cy - r * 1.3, cx + r * 0.14, cy - r * 1.05], fill=flower)
        return _down(im)
    return cache(key, mk)


def kettle_sp(w=380):
    key = ('kettle', int(w))

    def mk():
        im, d = _ss(int(w * 1.6), int(w * 1.3))
        s = SSG
        cx, cy = w * 0.8 * s, w * 0.75 * s
        r = w * 0.48 * s
        c = (215, 70, 60)
        d.polygon([(cx + r * 0.6, cy), (cx + r * 1.4, cy - r * 0.6), (cx + r * 1.5, cy - r * 0.5), (cx + r * 0.8, cy + r * 0.4)], fill=dk(c, 0.9))
        d.chord([cx - r, cy - r, cx + r, cy + r * 1.1], 180, 360, fill=c)
        d.rectangle([cx - r, cy, cx + r, cy + r * 0.45], fill=c)
        d.ellipse([cx - r, cy + r * 0.25, cx + r, cy + r * 0.65], fill=dk(c, 0.85))
        d.arc([cx - r * 0.7, cy - r * 1.55, cx + r * 0.7, cy - r * 0.4], 190, 350, fill=(50, 45, 48), width=int(14 * s))
        d.ellipse([cx - r * 0.6, cy - r * 0.6, cx - r * 0.2, cy - r * 0.2], fill=lt(c, 0.5))
        return _down(im)
    return cache(key, mk)


def scissors_sp(L=360, open_a=0.35):
    key = ('scis', int(L), round(open_a, 2))

    def mk():
        im, d = _ss(int(L * 1.3), int(L * 1.3))
        s = SSG
        cx, cy = L * 0.65 * s, L * 0.65 * s
        for sgn, hc in ((1, (230, 70, 80)), (-1, (230, 70, 80))):
            a = sgn * open_a / 2
            ex, ey = cx + math.cos(a) * L * 0.6 * s, cy + math.sin(a) * L * 0.6 * s
            bx, by = cx - math.cos(-a) * L * 0.08 * s, cy + math.sin(-a) * L * 0.08 * s
            d.polygon([(cx - math.sin(a) * 10 * s, cy + math.cos(a) * 10 * s), (ex, ey), (cx + math.sin(a) * 14 * s, cy - math.cos(a) * 14 * s)],
                      fill=(205, 210, 218), outline=(140, 145, 155))
            hx, hy = cx - math.cos(-a) * L * 0.42 * s, cy + math.sin(-a) * L * 0.42 * s + sgn * 0 * s
            d.line([(cx, cy), (hx, hy)], fill=hc, width=int(22 * s))
            d.ellipse([hx - 50 * s, hy - 38 * s, hx + 50 * s, hy + 38 * s], outline=hc, width=int(20 * s))
        d.ellipse([cx - 12 * s, cy - 12 * s, cx + 12 * s, cy + 12 * s], fill=(120, 120, 130))
        return _down(im)
    return cache(key, mk)


def tea_tin(w=200, col=(170, 40, 45), band=(220, 180, 70), label='TEA'):
    key = ('tin', int(w), tuple(col), label)

    def mk():
        h = int(w * 1.35)
        im, d = _ss(w + 20, h + 40)
        s = SSG
        x0, x1 = 10 * s, (w + 10) * s
        d.rectangle([x0, 30 * s, x1, (h + 20) * s], fill=col)
        d.rectangle([x0 + 8 * s, 34 * s, x0 + w * 0.2 * s, (h + 16) * s], fill=lt(col, 0.25))
        d.rectangle([x1 - w * 0.15 * s, 34 * s, x1, (h + 16) * s], fill=dk(col, 0.8))
        d.rectangle([x0 - 4 * s, 14 * s, x1 + 4 * s, 46 * s], fill=dk(col, 0.7))
        d.rectangle([x0, h * 0.35 * s, x1, h * 0.75 * s], fill=band)
        if label:
            f = font(int(w * 0.24 * s), FONT_SERIF)
            bb = f.getbbox(label)
            d.text(((x0 + x1) / 2 - (bb[2] - bb[0]) / 2, h * 0.55 * s - (bb[3] - bb[1]) / 2 - bb[1]), label, font=f, fill=dk(col, 0.7))
        return _down(im)
    return cache(key, mk)


def crate_sp(w=360, label='TEA'):
    key = ('crate', int(w), label)

    def mk():
        h = int(w * 0.72)
        im, d = _ss(w + 20, h + 20)
        s = SSG
        c = (196, 150, 96)
        d.rectangle([10 * s, 10 * s, (w + 10) * s, (h + 10) * s], fill=c, outline=dk(c, 0.6), width=int(5 * s))
        for k in range(1, 4):
            y = 10 * s + h * s * k / 4
            d.line([(10 * s, y), ((w + 10) * s, y)], fill=dk(c, 0.75), width=int(4 * s))
        d.line([(10 * s, 10 * s), ((w + 10) * s, (h + 10) * s)], fill=dk(c, 0.8), width=int(14 * s))
        f = font(int(w * 0.2 * s), FONT_SERIF)
        bb = f.getbbox(label)
        tx, ty = (w + 20) * s / 2 - (bb[2] - bb[0]) / 2, (h + 20) * s / 2 - (bb[3] - bb[1]) / 2 - bb[1]
        d.rectangle([tx - 20 * s, ty + bb[1] - 14 * s, tx + (bb[2] - bb[0]) + 20 * s, ty + bb[3] + 14 * s], fill=c)
        d.text((tx, ty), label, font=f, fill=(70, 45, 30))
        return _down(im)
    return cache(key, mk)


def bag_box(w=220, col=(60, 120, 80)):
    """a little box of tea bags (generic, 'TEA BAGS')"""
    key = ('bagbox', int(w), tuple(col))

    def mk():
        h = int(w * 0.8)
        im, d = _ss(w + 60, h + 60)
        s = SSG
        d.polygon([(10 * s, 40 * s), ((w + 10) * s, 40 * s), ((w + 50) * s, 10 * s), (50 * s, 10 * s)], fill=lt(col, 0.3))
        d.polygon([((w + 10) * s, 40 * s), ((w + 50) * s, 10 * s), ((w + 50) * s, (h + 10) * s), ((w + 10) * s, (h + 40) * s)], fill=dk(col, 0.75))
        d.rectangle([10 * s, 40 * s, (w + 10) * s, (h + 40) * s], fill=col)
        d.rectangle([10 * s, (40 + h * 0.3) * s, (w + 10) * s, (40 + h * 0.7) * s], fill=CREAM)
        f = font(int(w * 0.14 * s), FONT_SERIF)
        txt = 'TEA BAGS'
        bb = f.getbbox(txt)
        d.text(((w + 20) * s / 2 - (bb[2] - bb[0]) / 2, (40 + h * 0.5) * s - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f, fill=dk(col, 0.7))
        return _down(im)
    return cache(key, mk)


def letter_sp(w=220, seal=(200, 40, 50), rot=0):
    sp = envelope_sp(int(w), seal)
    return sp.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else sp


def mail_sack(w=420):
    key = ('sack', int(w))

    def mk():
        h = int(w * 1.1)
        im, d = _ss(w + 40, h + 40)
        s = SSG
        c = (190, 165, 120)
        d.polygon([(w * 0.3 * s, 30 * s), (w * 0.75 * s, 30 * s), ((w + 10) * s, h * 0.65 * s), (w * 0.85 * s, (h + 20) * s),
                   (w * 0.2 * s, (h + 20) * s), (20 * s, h * 0.65 * s)], fill=c, outline=dk(c, 0.65))
        d.line([(w * 0.32 * s, 70 * s), (w * 0.72 * s, 70 * s)], fill=(120, 90, 60), width=int(12 * s))
        f = font(int(w * 0.17 * s), FONT_SERIF)
        bb = f.getbbox('MAIL')
        d.text(((w + 40) * s / 2 - (bb[2] - bb[0]) / 2, h * 0.6 * s), 'MAIL', font=f, fill=(110, 70, 45))
        for k in range(4):
            ex = w * (0.32 + k * 0.12) * s
            d.rectangle([ex, 10 * s, ex + 60 * s, 52 * s], fill=(250, 248, 240), outline=(170, 160, 150), width=int(3 * s))
        return _down(im)
    return cache(key, mk)


def magnifier_sp(R=200, inner=None):
    """magnifying glass; inner = RGBA image shown inside the lens (already sized 2R x 2R)."""
    im = Image.new('RGBA', (int(R * 2.9), int(R * 2.9)), (0, 0, 0, 0))
    if inner is not None:
        m = Image.new('L', (2 * R, 2 * R), 0)
        ImageDraw.Draw(m).ellipse([0, 0, 2 * R - 1, 2 * R - 1], fill=255)
        im.paste(inner.convert('RGBA'), (20, 20), m)
    d = ImageDraw.Draw(im)
    d.line([(20 + R * 1.7, 20 + R * 1.7), (R * 2.8, R * 2.8)], fill=(90, 60, 40), width=int(R * 0.22))
    d.ellipse([20 - R * 0.06, 20 - R * 0.06, 20 + 2.06 * R, 20 + 2.06 * R], outline=(60, 60, 70), width=int(R * 0.12))
    d.arc([20 + R * 0.25, 20 + R * 0.25, 20 + R * 1.2, 20 + R * 1.2], 190, 250, fill=(255, 255, 255), width=int(R * 0.06))
    return im


def weave_img(size, gap=26, thread=14, col=(245, 240, 228), bg=(150, 110, 70), wobble=2.0, seed=2):
    """close-up of an open woven mesh (cotton thread)."""
    im = Image.new('RGBA', (size, size), bg + (255,))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    n = size // gap + 2
    for i in range(n):
        x = i * gap + rng.normal() * wobble
        d.line([(x, 0), (x + rng.normal() * wobble, size)], fill=dk(col, 0.85), width=thread)
        d.line([(x - 2, 0), (x - 2, size)], fill=col, width=max(2, thread // 3))
    for j in range(n):
        y = j * gap + rng.normal() * wobble
        for i in range(n):
            if (i + j) % 2 == 0:
                d.line([(i * gap - gap / 2, y), (i * gap + gap / 2, y)], fill=col, width=thread)
                d.line([(i * gap - gap / 2, y - thread / 3), (i * gap + gap / 2, y - thread / 3)], fill=lt(col, 0.5), width=max(2, thread // 4))
    return im


def silk_weave_img(size, col=(250, 236, 214)):
    return weave_img(size, gap=9, thread=8, col=col, bg=dk(col, 0.8), wobble=0.5)


def cotton_boll(w=260):
    key = ('boll', int(w))

    def mk():
        im, d = _ss(w + 40, int(w * 1.4))
        s = SSG
        cx, cy = (w + 40) * s / 2, w * 0.55 * s
        # stem + leaves
        d.line([(cx, cy + w * 0.3 * s), (cx + 10 * s, w * 1.35 * s)], fill=(100, 70, 40), width=int(12 * s))
        for a in (-1, 1):
            d.polygon([(cx, cy + w * 0.25 * s), (cx + a * w * 0.5 * s, cy + w * 0.35 * s), (cx + a * w * 0.15 * s, cy + w * 0.5 * s)], fill=(110, 80, 45))
        for k, (dx, dy) in enumerate(((-0.22, 0.02), (0.22, 0.02), (0, -0.2), (-0.12, 0.2), (0.12, 0.2))):
            r = w * 0.24 * s
            x, y = cx + dx * w * s, cy + dy * w * s
            d.ellipse([x - r, y - r, x + r, y + r], fill=(252, 252, 250), outline=(215, 215, 220), width=int(4 * s))
            d.arc([x - r * 0.6, y - r * 0.6, x + r * 0.3, y + r * 0.3], 180, 270, fill=(230, 230, 236), width=int(5 * s))
        return _down(im)
    return cache(key, mk)


def patent_doc(w=620, reveal=1.0, stamp=0.0, drawing=1.0):
    """Stylised patent page: title 'TEA-LEAF HOLDER', a drawing of the mesh pouch, 'FILED 1901'."""
    key = ('patent', int(w), round(reveal, 2), round(stamp, 2), round(drawing, 2))

    def mk():
        h = int(w * 1.32)
        im, d = _ss(w + 40, h + 40)
        s = SSG
        x0, y0, x1, y1 = 20 * s, 20 * s, (w + 20) * s, (h + 20) * s
        paper = (244, 236, 214)
        d.rectangle([x0 + 10 * s, y0 + 14 * s, x1 + 10 * s, y1 + 14 * s], fill=(0, 0, 0, 60))
        d.rectangle([x0, y0, x1, y1], fill=paper, outline=(190, 175, 140), width=int(4 * s))
        ink = (60, 50, 70)
        f1 = font(int(w * 0.055 * s), FONT_SERIF)
        f2 = font(int(w * 0.085 * s), FONT_SERIF)
        f3 = font(int(w * 0.05 * s), FONT_SERIF)

        def ctext(y, txt, f, col=ink):
            bb = f.getbbox(txt)
            d.text(((x0 + x1) / 2 - (bb[2] - bb[0]) / 2, y), txt, font=f, fill=col)
        ctext(y0 + 40 * s, 'PATENT', f1)
        if reveal > 0.2:
            ctext(y0 + 100 * s, 'TEA-LEAF HOLDER', f2)
        d.line([(x0 + 60 * s, y0 + 200 * s), (x1 - 60 * s, y0 + 200 * s)], fill=ink, width=int(3 * s))
        # drawing of the pouch (technical sketch)
        if drawing > 0:
            cx, cy = (x0 + x1) / 2, y0 + h * 0.56 * s
            pw, ph = w * 0.42 * s, w * 0.44 * s
            k = drawing
            pts = [(cx - pw / 2, cy - ph / 2), (cx + pw / 2, cy - ph / 2), (cx + pw / 2, cy + ph / 2), (cx - pw / 2, cy + ph / 2), (cx - pw / 2, cy - ph / 2)]
            per = 4 * k
            seg = int(per)
            for i in range(min(seg, 4)):
                d.line([pts[i], pts[i + 1]], fill=ink, width=int(4 * s))
            if seg < 4:
                fr = per - seg
                a, b = pts[seg], pts[seg + 1]
                d.line([a, (a[0] + (b[0] - a[0]) * fr, a[1] + (b[1] - a[1]) * fr)], fill=ink, width=int(4 * s))
            if k > 0.6:
                g = 18 * s
                xx = cx - pw / 2 + g
                while xx < cx + pw / 2:
                    d.line([(xx, cy - ph / 2), (xx, cy + ph / 2)], fill=(120, 110, 130), width=s)
                    xx += g
                yy = cy - ph / 2 + g
                while yy < cy + ph / 2:
                    d.line([(cx - pw / 2, yy), (cx + pw / 2, yy)], fill=(120, 110, 130), width=s)
                    yy += g
                # flap + closing wire
                d.polygon([(cx - pw / 2, cy - ph / 2), (cx + pw / 2, cy - ph / 2), (cx + pw / 2 - 30 * s, cy - ph / 2 - 50 * s), (cx - pw / 2 + 30 * s, cy - ph / 2 - 50 * s)],
                          outline=ink, width=int(3 * s))
                f4 = font(int(w * 0.04 * s), FONT_SERIF)
                d.text((cx + pw / 2 + 16 * s, cy - 20 * s), 'Fig. 1', font=f4, fill=ink)
        if reveal > 0.5:
            ctext(y1 - 170 * s, 'FILED 1901', f3)
            for k in range(3):
                d.line([(x0 + 80 * s, y1 - 80 * s + k * 18 * s), (x1 - 80 * s - k * 60 * s, y1 - 80 * s + k * 18 * s)], fill=(150, 140, 130), width=int(3 * s))
        sp = _down(im)
        if stamp > 0:
            st = Image.new('RGBA', (int(w * 0.62), int(w * 0.24)), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st)
            c = (200, 40, 50, int(230 * min(1, stamp)))
            sd.rounded_rectangle([4, 4, st.width - 4, st.height - 4], 18, outline=c, width=10)
            fs = font(int(w * 0.1))
            bb = fs.getbbox('PATENTED')
            sd.text((st.width / 2 - (bb[2] - bb[0]) / 2, st.height / 2 - (bb[3] - bb[1]) / 2 - bb[1]), 'PATENTED', font=fs, fill=c)
            st = st.rotate(14, expand=True, resample=Image.BICUBIC)
            paste_at(sp, st, int(sp.width * 0.5 - st.width / 2), int(sp.height * 0.4 - st.height / 2))
        return sp
    return cache(key, mk)


def spotlight(img, cx_top, cx_bot, y_top, y_bot, w_top, w_bot, a=0.32, col=(255, 246, 210)):
    ov = Ov(img, 0, 0, PW, PH)
    ov.d.polygon([(cx_top - w_top, y_top), (cx_top + w_top, y_top), (cx_bot + w_bot, y_bot), (cx_bot - w_bot, y_bot)], fill=col + (int(255 * a),))
    ov.d.ellipse([cx_bot - w_bot * 1.05, y_bot - 70, cx_bot + w_bot * 1.05, y_bot + 70], fill=col + (int(255 * a * 1.4),))
    ov.commit(blur=18)


def steam_ov(img, cx, cy, t, n=3, h=260, a=0.6, spread=90):
    ov = Ov(img, cx - 300, cy - h - 260, cx + 300, cy + 40)
    for k in range(n):
        ph = (t * 0.9 + k / n) % 1
        x0 = cx + (k - (n - 1) / 2) * spread
        pts = [(x0 + 26 * math.sin(j * 0.6 + t * 4 + k), cy - ph * 120 - j * h / 12) for j in range(12)]
        ov.d.line([(x - ov.x0, y - ov.y0) for x, y in pts], fill=(255, 255, 255, int(255 * a * (1 - ph))), width=14, joint='curve')
    ov.commit(blur=3)


def tea_swirl(img, cx, cy, rx, ry, t, t0, dur=1.2):
    """brown tea colour blooming out of a bag in water (drawn on an overlay)"""
    if t < t0:
        return
    u = ease_out(u_(t, t0, dur))
    ov = Ov(img, cx - rx - 20, cy - ry - 20, cx + rx + 20, cy + ry + 20)
    for k in range(6):
        a = k * 1.05 + t * 1.4
        r = (0.25 + 0.75 * u) * rx
        x = cx + math.cos(a) * r * 0.5
        y = cy + math.sin(a) * r * 0.5 * ry / rx
        ov.d.ellipse(ov.b([x - r * 0.55, y - r * 0.55 * ry / rx, x + r * 0.55, y + r * 0.55 * ry / rx]), fill=TEA + (int(150 * u),))
    ov.commit(blur=10)


def splash_ov(img, cx, cy, t, t0, n=18, spread=280, col=(225, 240, 250)):
    if t < t0 or t > t0 + 0.9:
        return
    u = (t - t0)
    d = ImageDraw.Draw(img)
    for k in range(n):
        a = math.radians(200 + 140 * k / max(1, n - 1))
        v = spread * (0.6 + 0.5 * ((k * 7) % 5) / 5)
        x = cx + math.cos(a) * v * u * 1.8
        y = cy + math.sin(a) * v * u * 2.4 + 1400 * u * u
        r = max(2, 20 * (1 - u))
        d.ellipse([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=col, outline=dk(col, 0.8))


def timeline_sp(w=900, prog=1.0, count=None):
    """1901 ---> 1908 bar."""
    key = ('tl', int(w), round(prog, 2), count)

    def mk():
        h = 300
        im = Image.new('RGBA', (w + 80, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        y = 150
        x0, x1 = 90, w - 10
        d.rounded_rectangle([x0 - 10, y - 18, x1 + 10, y + 18], 18, fill=(255, 255, 255), outline=(40, 30, 40), width=6)
        xp = x0 + (x1 - x0) * prog
        d.rounded_rectangle([x0 - 4, y - 12, max(x0 + 4, xp), y + 12], 12, fill=(240, 80, 90))
        for k in range(8):
            xx = x0 + (x1 - x0) * k / 7
            d.line([(xx, y - 34), (xx, y + 34)], fill=(40, 30, 40), width=6)
        for x, txt, col in ((x0, '1901', (60, 110, 120)), (x1, '1908', (150, 40, 50))):
            f = font(70)
            bb = f.getbbox(txt)
            d.text((x - (bb[2] - bb[0]) / 2, y + 50), txt, font=f, fill=col, stroke_width=6, stroke_fill=(255, 255, 255))
        if count is not None:
            f = font(64)
            txt = f'+{count} YEARS'
            bb = f.getbbox(txt)
            d.text(((x0 + x1) / 2 - (bb[2] - bb[0]) / 2, y - 120), txt, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(40, 30, 40))
        return im
    return cache(key, mk)


# ---------------------------------------------------------------- set plates
def kitchen_tea_plate():
    """frame-0 kitchen: teen kitchen + counter + kettle + jars"""
    def mk():
        im = teen_kitchen_plate().copy()
        counter_front(im, 1790)
        fruit_bowl(im, 640, 1770)
        utensil_jar(im, 150, 1790)
        put(im, kettle_sp(260), 1150, 1660)
        floor_shadow(im, 1150, 1790, 200, 0.25)
        # tea canisters on the shelf area
        for k, c in enumerate(((90, 150, 110), (220, 160, 60), (200, 80, 90))):
            put(im, tea_tin(110, c, (250, 240, 220), ''), 140 + k * 125, 1000)
        soft_light(im, 420, 300, 300, (255, 220, 150), 0.3)
        soft_light(im, 880, 300, 300, (255, 220, 150), 0.3)
        return im
    return cache('P_kitchen', mk)


def shop_plate():
    """1908 tea importer's shop: panelled walls, shelves of tins, crates, counter, gas lamps."""
    def mk():
        im = Image.new('RGBA', (PW, PH), (0, 0, 0, 255))
        arr = vgrad(PW, PH, [(0, '#5a3a26'), (0.55, '#7a5136'), (1, '#3a2418')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        # wallpaper upper
        d.rectangle([0, 0, PW, 1150], fill=(120, 80, 60))
        for x in range(0, PW, 90):
            for y in range(0, 1150, 120):
                d.polygon([(x + 45, y + 20), (x + 60, y + 60), (x + 45, y + 100), (x + 30, y + 60)], fill=(135, 92, 68))
        # big shop window on the left with street + reversed lettering avoided
        d.rectangle([40, 160, 520, 900], fill=(60, 40, 28))
        d.rectangle([70, 190, 490, 870], fill=(170, 205, 225))
        d.rectangle([70, 640, 490, 870], fill=(150, 120, 100))
        for x in (120, 250, 380):
            d.rectangle([x, 420, x + 90, 640], fill=(160, 70, 60))
            for yy in (450, 530):
                d.rectangle([x + 15, yy, x + 40, yy + 50], fill=(240, 230, 190))
                d.rectangle([x + 50, yy, x + 75, yy + 50], fill=(240, 230, 190))
        d.line([(280, 190), (280, 870)], fill=(60, 40, 28), width=14)
        d.line([(70, 530), (490, 530)], fill=(60, 40, 28), width=14)
        # shelves on the right with tins
        cols = [(170, 40, 45), (40, 90, 70), (200, 150, 50), (60, 70, 130), (150, 60, 100), (120, 80, 40)]
        for r, y in enumerate((300, 560, 820)):
            d.rectangle([580, y + 150, PW, y + 175], fill=(90, 58, 36))
            d.rectangle([580, y + 175, PW, y + 190], fill=(50, 30, 20))
            for k in range(5):
                c = cols[(k + r * 2) % len(cols)]
                put(im, tea_tin(120, c, (240, 220, 160), 'TEA' if (k + r) % 2 == 0 else ''), 650 + k * 135, y + 70)
        # gas lamps
        for x in (330, 980):
            d.line([(x, 0), (x, 120)], fill=(50, 40, 30), width=6)
            d.polygon([(x - 50, 120), (x + 50, 120), (x + 30, 200), (x - 30, 200)], fill=(250, 220, 140), outline=(120, 90, 40))
        # wainscot
        d.rectangle([0, 1150, PW, 1650], fill=(100, 62, 38))
        for x in range(0, PW, 216):
            d.rectangle([x + 20, 1190, x + 196, 1610], outline=(80, 48, 30), width=8)
        # floor
        wood_floor(d, 1650, (130, 85, 52))
        # crates + sacks
        put(im, crate_sp(330), 190, 1560)
        put(im, crate_sp(300), 200, 1330)
        floor_shadow(im, 190, 1700, 260, 0.35)
        im = finish_plate(im, 0.45, 7).convert('RGBA')
        soft_light(im, 330, 220, 260, (255, 210, 130), 0.35)
        soft_light(im, 980, 220, 260, (255, 210, 130), 0.35)
        return im
    return cache('P_shop', mk)


def shop_counter(img, y=1620, items=True):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 50], fill=(150, 100, 60), outline=(90, 60, 36), width=4)
    d.line([(-20, y + 6), (PW + 20, y + 6)], fill=(190, 140, 90), width=5)
    d.rectangle([-20, y + 50, PW + 20, PH], fill=(105, 66, 40))
    for x in range(0, PW, 260):
        d.rectangle([x + 20, y + 90, x + 240, PH - 30], outline=(80, 50, 30), width=8)
    shade_rect(img, -20, y + 50, PW + 20, y + 200, (0, 0, 0), 0.35, 0.0)
    if items:
        # brass scale
        d.rectangle([980, y - 160, 995, y], fill=(200, 160, 60))
        d.line([(880, y - 160), (1095, y - 160)], fill=(200, 160, 60), width=10)
        for x in (880, 1095):
            d.line([(x, y - 160), (x - 40, y - 80)], fill=(180, 140, 50), width=3)
            d.line([(x, y - 160), (x + 40, y - 80)], fill=(180, 140, 50), width=3)
            d.chord([x - 60, y - 110, x + 60, y - 60], 0, 180, fill=(210, 170, 70))
        d.rectangle([940, y - 14, 1035, y], fill=(170, 130, 50))


def parlor_plate():
    """1900s parlor (green wallpaper, plate cabinet) with a lace-covered table."""
    def mk():
        im = dining_plate().copy()
        d = ImageDraw.Draw(im)
        # framed pictures + clock-less wall decor
        for x, y, c in ((560, 300, (200, 140, 120)), (760, 360, (120, 150, 190))):
            d.rectangle([x - 70, y - 90, x + 70, y + 90], fill=(150, 110, 60))
            d.rectangle([x - 52, y - 72, x + 52, y + 72], fill=c)
            d.ellipse([x - 30, y - 40, x + 30, y + 30], fill=lt(c, 0.4))
        # lamp on a side table
        d.rectangle([1120, 1160, 1250, 1180], fill=(110, 70, 40))
        d.rectangle([1170, 1180, 1200, 1500], fill=(110, 70, 40))
        d.polygon([(1110, 1000), (1260, 1000), (1230, 900), (1140, 900)], fill=(240, 200, 120))
        d.rectangle([1178, 1000, 1192, 1160], fill=(180, 150, 80))
        soft_light(im, 1185, 960, 220, (255, 220, 150), 0.35)
        return im
    return cache('P_parlor', mk)


def lace_table(img, y=1640):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 40], fill=(250, 248, 240))
    d.rectangle([-20, y + 40, PW + 20, PH], fill=(130, 80, 50))
    for x in range(-20, PW + 20, 44):
        d.chord([x, y + 10, x + 44, y + 70], 0, 180, fill=(250, 248, 240))
        d.ellipse([x + 16, y + 40, x + 28, y + 52], fill=(130, 80, 50))
    shade_rect(img, -20, y + 60, PW + 20, y + 220, (0, 0, 0), 0.3, 0.0)


def street1908_plate():
    def mk():
        im = mainstreet_plate().copy()
        d = ImageDraw.Draw(im)
        # cobbles over the road
        for y in range(1880, PH, 46):
            off = 0 if (y // 46) % 2 == 0 else 40
            for x in range(-40 + off, PW, 80):
                d.rounded_rectangle([x, y, x + 72, y + 40], 10, fill=(120, 115, 110), outline=(90, 86, 82), width=3)
        return im
    return cache('P_street', mk)


def stage_plate():
    def mk():
        im = stage2_plate().copy()
        d = ImageDraw.Draw(im)
        # stage floor boards + footlights
        d.rectangle([0, 1640, PW, 1700], fill=(120, 70, 40))
        wood_floor(d, 1700, (150, 95, 55))
        for x in range(60, PW, 150):
            d.chord([x - 40, 1620, x + 40, 1680], 180, 360, fill=(250, 220, 120))
        return im
    return cache('P_stage', mk)


def desk_tea_plate():
    def mk():
        im = desk_plate().copy()
        d = ImageDraw.Draw(im)
        put(im, teacup_sp(260, 0.9), 1090, 330)
        put(im, cotton_boll(180), 160, 1980)
        # ink pot + quill
        d.ellipse([60, 260, 220, 330], fill=(30, 30, 40))
        d.rectangle([80, 200, 200, 300], fill=(40, 40, 55))
        d.line([(150, 210), (300, 40)], fill=(240, 240, 235), width=14)
        return im
    return cache('P_desk', mk)

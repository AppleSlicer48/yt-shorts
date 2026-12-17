"""Sprites and backgrounds for: Why Japanese Students Eat KitKats Before Tests.
Generic chocolate wafer bars only (no logos, no brand marks)."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from engine import *
from base_scenes import CX, plate_img
from scenes import (finish_plate, wood_floor, dk, lt, put, floor_shadow, P, person, PRESETS, paste_person, cached,
                    tokyo_plate, tatami_plate)

SSX = 2
JP_SANS = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
JP_SERIF = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'

RED = (214, 28, 40)
CHOC = (110, 62, 34)

FLAVORS = {
    'original': (CHOC, RED),
    'wasabi': ((150, 205, 95), (50, 140, 70)),
    'matcha': ((118, 168, 78), (36, 104, 58)),
    'soy': ((168, 108, 58), (120, 64, 30)),
    'potato': ((170, 104, 196), (104, 46, 150)),
    'strawberry': ((246, 158, 182), (232, 84, 128)),
    'white': ((246, 236, 214), (210, 214, 226)),
    'banana': ((250, 222, 112), (236, 186, 36)),
    'yuzu': ((252, 196, 92), (240, 132, 36)),
    'sakura': ((250, 196, 208), (248, 140, 176)),
    'ramune': ((150, 204, 246), (56, 128, 220)),
    'dark': ((70, 40, 26), (40, 40, 48)),
}
FLAVOR_ORDER = ['original', 'wasabi', 'strawberry', 'matcha', 'potato', 'banana', 'soy', 'sakura', 'ramune', 'yuzu', 'white', 'dark']

HANA = dict(skin='light', hair='long', hair_color=(30, 26, 32), top=(250, 250, 252), bottom=(40, 52, 100),
            sailor=((40, 52, 100), (215, 40, 55)), skirt=(40, 52, 100))
KEN = dict(skin='light', hair='short', hair_color=(25, 22, 25), top=(38, 40, 52), bottom=(38, 40, 52), buttons=(235, 190, 70))
YUI = dict(skin='tan', hair='ponytail', hair_color=(60, 38, 28), top=(250, 250, 252), bottom=(40, 52, 100),
           sailor=((40, 52, 100), (215, 40, 55)), skirt=(40, 52, 100))
RIKU = dict(skin='tan', hair='messy', hair_color=(30, 24, 24), top=(38, 40, 52), bottom=(38, 40, 52), buttons=(235, 190, 70))
TOURIST = dict(PRESETS['boy'], skin='light', hair_color=(200, 150, 80), top=(90, 180, 230), hat='cap', hat_color=(240, 120, 40))
CHOCOLATIER = dict(PRESETS['chef'], skin='light', mustache=False, hair_color=(40, 30, 28), apron=(110, 62, 34))
POSTMAN = dict(PRESETS['worker'], skin='light', hat='cap', hat_color=(40, 70, 140), top=(60, 100, 170), bottom=(40, 50, 80))


class Ov:
    """Draw translucent shapes on a local overlay, then alpha-composite onto img (never write alpha into the frame)."""
    def __init__(self, img, x0, y0, x1, y1):
        self.img = img
        self.x0, self.y0 = int(x0), int(y0)
        self.im = Image.new('RGBA', (max(1, int(x1 - x0)), max(1, int(y1 - y0))), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def b(self, box):
        return [box[0] - self.x0, box[1] - self.y0, box[2] - self.x0, box[3] - self.y0]

    def commit(self, blur=0):
        im = self.im.filter(ImageFilter.GaussianBlur(blur)) if blur else self.im
        paste_at(self.img, im, self.x0, self.y0)


def jfont(size, serif=False):
    return font(size, JP_SERIF if serif else JP_SANS)


def _ss(w, h):
    im = Image.new('RGBA', (int(w * SSX), int(h * SSX)), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _down(im):
    return im.resize((max(1, im.width // SSX), max(1, im.height // SSX)), Image.LANCZOS)


def hgrad_rect(d, x0, y0, x1, y1, c, lo=0.78, hi=1.12, steps=24):
    """Vertical strips: darker at edges, lighter just left of centre (cylinder-ish)."""
    for k in range(steps):
        u = (k + 0.5) / steps
        f = lo + (hi - lo) * math.sin(math.pi * min(1, u * 1.15)) if u < 0.87 else lo + (hi - lo) * 0.35 * (1 - u) / 0.13
        col = tuple(int(max(0, min(255, v * f))) for v in c)
        xa = x0 + (x1 - x0) * k / steps
        xb = x0 + (x1 - x0) * (k + 1) / steps + 1
        d.rectangle([xa, y0, xb, y1], fill=col)


# ---------------------------------------------------------------- the bar
@lru_cache(maxsize=256)
def bar_sprite(w=300, open_k=0.0, flavor='original', fingers=4, label=False):
    """Front view of a 4-finger wafer bar. open_k 0 = fully wrapped, 1 = wrapper pulled down."""
    choc, wrap = FLAVORS[flavor]
    h = w * 1.42
    im, d = _ss(w, h)
    s = SSX
    W_, H_ = w * s, h * s
    fw = W_ / 4
    nf = fingers
    x_start = (W_ - fw * nf) / 2
    # chocolate fingers
    for i in range(nf):
        x0 = x_start + i * fw + fw * 0.05
        x1 = x_start + (i + 1) * fw - fw * 0.05
        y0, y1 = H_ * 0.02, H_ * 0.98
        r = fw * 0.42
        d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=dk(choc, 0.62))
        d.rounded_rectangle([x0 + fw * 0.04, y0 + fw * 0.03, x1 - fw * 0.06, y1 - fw * 0.05], radius=r * 0.9, fill=choc)
        d.rounded_rectangle([x0 + fw * 0.12, y0 + fw * 0.10, x0 + fw * 0.30, y1 - fw * 0.25], radius=fw * 0.09, fill=lt(choc, 0.28))
        d.rounded_rectangle([x1 - fw * 0.2, y0 + fw * 0.2, x1 - fw * 0.1, y1 - fw * 0.2], radius=fw * 0.05, fill=dk(choc, 0.8))
        d.ellipse([x0 + fw * 0.15, y0 + fw * 0.06, x1 - fw * 0.2, y0 + fw * 0.30], fill=lt(choc, 0.18))
    # wrapper
    wy = H_ * (0.0 + 0.56 * open_k)
    crimp = H_ * 0.06
    if open_k <= 0.001:
        top_edge = [(0, crimp)]
    else:
        # silver foil band just above torn wrapper edge
        fy = wy - H_ * 0.035
        pts = [(0, wy + H_ * 0.01)]
        n = 14
        for k in range(n + 1):
            pts.append((W_ * k / n, fy + (H_ * 0.02 if k % 2 else -H_ * 0.012)))
        pts.append((W_, wy + H_ * 0.01))
        d.polygon(pts, fill=(214, 218, 226))
        d.line(pts[1:-1], fill=(250, 250, 255), width=int(3 * s))
    body_top = crimp if open_k <= 0.001 else wy
    tmp = Image.new('RGBA', im.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    hgrad_rect(td, 0, body_top, W_, H_ - crimp, wrap, 0.72, 1.12)
    # crimped ends
    for (ya, yb) in ([(H_ - crimp, H_)] + ([(0, crimp)] if open_k <= 0.001 else [])):
        hgrad_rect(td, -W_ * 0.02, ya, W_ * 1.02, yb, dk(wrap, 0.9), 0.75, 1.05)
        for x in np.arange(0, W_, W_ / 22):
            td.line([(x, ya), (x, yb)], fill=dk(wrap, 0.65), width=int(2 * s))
    if open_k > 0.001:
        n = 16
        pts = [(0, H_)]
        for k in range(n + 1):
            pts.append((W_ * k / n, wy + (H_ * 0.012 if k % 2 else -H_ * 0.012)))
        pts.append((W_, H_))
        mask = Image.new('L', im.size, 0)
        ImageDraw.Draw(mask).polygon(pts, fill=255)
        tmp.putalpha(Image.fromarray(np.minimum(np.asarray(tmp.getchannel('A')), np.asarray(mask))))
    # simple decoration: two thin cream bands, no text or logo
    td2 = ImageDraw.Draw(tmp)
    if label:
        y = H_ * 0.70
        td2.rounded_rectangle([W_ * 0.12, y, W_ * 0.88, y + H_ * 0.12], radius=H_ * 0.03, fill=(255, 250, 240, 255))
    im.alpha_composite(tmp)
    # gloss streak
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).rounded_rectangle([W_ * 0.16, body_top + H_ * 0.02, W_ * 0.24, H_ - crimp - H_ * 0.02], radius=W_ * 0.04,
                                          fill=(255, 255, 255, 70))
    gl.putalpha(Image.fromarray(np.minimum(np.asarray(gl.getchannel('A')), np.asarray(tmp.getchannel('A')))))
    im.alpha_composite(gl)
    return _down(im)


@lru_cache(maxsize=64)
def finger_sprite(w=80, flavor='original'):
    choc, _ = FLAVORS[flavor]
    h = w * 4.6
    im, d = _ss(w, h)
    s = SSX
    W_, H_ = w * s, h * s
    r = W_ * 0.42
    d.rounded_rectangle([0, 0, W_ - 1, H_ - 1], radius=r, fill=dk(choc, 0.62))
    d.rounded_rectangle([W_ * 0.04, W_ * 0.03, W_ * 0.94, H_ * 0.98], radius=r * 0.9, fill=choc)
    d.rounded_rectangle([W_ * 0.12, W_ * 0.1, W_ * 0.32, H_ * 0.9], radius=W_ * 0.09, fill=lt(choc, 0.28))
    # broken bottom end: wafer layers visible
    d.rectangle([W_ * 0.04, H_ * 0.93, W_ * 0.94, H_], fill=(222, 178, 110))
    for k in range(3):
        y = H_ * (0.945 + 0.018 * k)
        d.line([(W_ * 0.06, y), (W_ * 0.92, y)], fill=(170, 120, 60), width=int(2 * s))
    return _down(im)


@lru_cache(maxsize=64)
def mini_bar(w=60, flavor='original'):
    choc, wrap = FLAVORS[flavor]
    h = int(w * 1.4)
    im, d = _ss(w, h)
    W_, H_ = w * SSX, h * SSX
    d.rounded_rectangle([0, H_ * 0.02, W_ - 1, H_ - 1], radius=W_ * 0.16, fill=dk(wrap, 0.75))
    d.rounded_rectangle([W_ * 0.04, 0, W_ * 0.96, H_ * 0.95], radius=W_ * 0.16, fill=wrap)
    for k in range(4):
        x0 = W_ * (0.1 + k * 0.205)
        d.rounded_rectangle([x0, H_ * 0.06, x0 + W_ * 0.17, H_ * 0.42], radius=W_ * 0.07, fill=choc)
    d.rectangle([W_ * 0.06, H_ * 0.40, W_ * 0.94, H_ * 0.47], fill=(220, 224, 232))
    d.rounded_rectangle([W_ * 0.14, H_ * 0.5, W_ * 0.24, H_ * 0.88], radius=W_ * 0.04, fill=lt(wrap, 0.35))
    return _down(im)


# ---------------------------------------------------------------- good-luck things
@lru_cache(maxsize=16)
def daruma(w=260):
    h = w * 1.05
    im, d = _ss(w, h)
    W_, H_ = w * SSX, h * SSX
    d.ellipse([0, H_ * 0.04, W_, H_], fill=(160, 20, 28))
    d.ellipse([W_ * 0.03, H_ * 0.02, W_ * 0.97, H_ * 0.96], fill=(214, 34, 40))
    d.ellipse([W_ * 0.22, H_ * 0.16, W_ * 0.78, H_ * 0.62], fill=(250, 236, 214))
    for sx in (-1, 1):
        ex = W_ / 2 + sx * W_ * 0.12
        d.ellipse([ex - W_ * 0.07, H_ * 0.30, ex + W_ * 0.07, H_ * 0.44], fill=(255, 255, 255), outline=(30, 20, 20), width=int(4 * SSX))
        if sx < 0:
            d.ellipse([ex - W_ * 0.04, H_ * 0.33, ex + W_ * 0.04, H_ * 0.41], fill=(20, 16, 16))
        d.arc([ex - W_ * 0.1, H_ * 0.18, ex + W_ * 0.1, H_ * 0.32], 200, 340, fill=(20, 16, 16), width=int(6 * SSX))
    d.arc([W_ * 0.38, H_ * 0.42, W_ * 0.62, H_ * 0.56], 20, 160, fill=(20, 16, 16), width=int(5 * SSX))
    d.arc([W_ * 0.15, H_ * 0.55, W_ * 0.85, H_ * 0.95], 30, 150, fill=(250, 210, 80), width=int(8 * SSX))
    d.ellipse([W_ * 0.12, H_ * 0.12, W_ * 0.24, H_ * 0.3], fill=(240, 90, 90))
    return _down(im)


@lru_cache(maxsize=16)
def lucky_cat(w=240, paw=0):
    h = w * 1.35
    im, d = _ss(w, h)
    W_, H_ = w * SSX, h * SSX
    ink = (60, 50, 50)
    white = (252, 250, 246)
    d.ellipse([W_ * 0.08, H_ * 0.42, W_ * 0.92, H_ * 1.0], fill=white, outline=ink, width=int(4 * SSX))
    # raised paw (paw = small up/down offset in px)
    py = H_ * 0.18 + paw * SSX
    d.rounded_rectangle([W_ * 0.70, py, W_ * 0.92, H_ * 0.62], radius=W_ * 0.1, fill=white, outline=ink, width=int(4 * SSX))
    d.ellipse([W_ * 0.12, H_ * 0.08, W_ * 0.80, H_ * 0.62], fill=white, outline=ink, width=int(4 * SSX))
    for ex in (0.12, 0.62):
        d.polygon([(W_ * ex, H_ * 0.22), (W_ * (ex + 0.06), H_ * 0.0), (W_ * (ex + 0.2), H_ * 0.14)], fill=white, outline=ink)
        d.polygon([(W_ * (ex + 0.04), H_ * 0.18), (W_ * (ex + 0.07), H_ * 0.06), (W_ * (ex + 0.15), H_ * 0.14)], fill=(245, 150, 160))
    for ex in (0.32, 0.58):
        d.arc([W_ * (ex - 0.06), H_ * 0.30, W_ * (ex + 0.06), H_ * 0.38], 200, 340, fill=ink, width=int(5 * SSX))
    d.ellipse([W_ * 0.42, H_ * 0.38, W_ * 0.50, H_ * 0.43], fill=(240, 120, 130))
    d.arc([W_ * 0.38, H_ * 0.40, W_ * 0.46, H_ * 0.47], 0, 180, fill=ink, width=int(3 * SSX))
    d.arc([W_ * 0.46, H_ * 0.40, W_ * 0.54, H_ * 0.47], 0, 180, fill=ink, width=int(3 * SSX))
    d.rounded_rectangle([W_ * 0.2, H_ * 0.56, W_ * 0.74, H_ * 0.62], radius=8, fill=(220, 40, 50))
    d.ellipse([W_ * 0.41, H_ * 0.58, W_ * 0.53, H_ * 0.70], fill=(250, 200, 60), outline=(190, 140, 30), width=int(3 * SSX))
    d.ellipse([W_ * 0.25, H_ * 0.70, W_ * 0.62, H_ * 0.92], fill=(250, 200, 60), outline=(190, 140, 30), width=int(4 * SSX))
    return _down(im)


@lru_cache(maxsize=16)
def omamori(w=130, col=(60, 120, 210)):
    h = w * 1.6
    im, d = _ss(w, h)
    W_, H_ = w * SSX, h * SSX
    d.line([(W_ * 0.5, 0), (W_ * 0.5, H_ * 0.2)], fill=(230, 60, 70), width=int(6 * SSX))
    d.ellipse([W_ * 0.36, H_ * 0.06, W_ * 0.64, H_ * 0.2], outline=(230, 60, 70), width=int(6 * SSX))
    d.polygon([(W_ * 0.18, H_ * 0.26), (W_ * 0.5, H_ * 0.16), (W_ * 0.82, H_ * 0.26), (W_ * 0.9, H_ * 0.98), (W_ * 0.1, H_ * 0.98)], fill=col)
    d.polygon([(W_ * 0.18, H_ * 0.26), (W_ * 0.5, H_ * 0.16), (W_ * 0.82, H_ * 0.26)], fill=dk(col, 0.7))
    for k in range(5):
        y = H_ * (0.38 + k * 0.12)
        d.line([(W_ * 0.14, y), (W_ * 0.86, y)], fill=lt(col, 0.3), width=int(3 * SSX))
    d.rectangle([W_ * 0.34, H_ * 0.36, W_ * 0.66, H_ * 0.86], fill=(250, 240, 220))
    f = jfont(int(W_ * 0.22))
    for k, ch in enumerate('合格'):  # "pass (an exam)"
        tw = f.getlength(ch)
        d.text((W_ / 2 - tw / 2, H_ * (0.38 + k * 0.24)), ch, font=f, fill=(30, 25, 30))
    return _down(im)


@lru_cache(maxsize=8)
def mailbox(w=360):
    """Generic red street post box with the national postal mark."""
    h = w * 2.4
    im, d = _ss(w, h)
    W_, H_ = w * SSX, h * SSX
    red = (206, 30, 36)
    d.rectangle([W_ * 0.42, H_ * 0.62, W_ * 0.58, H_], fill=(70, 70, 78))
    d.rounded_rectangle([0, 0, W_, H_ * 0.66], radius=W_ * 0.18, fill=dk(red, 0.7))
    d.rounded_rectangle([W_ * 0.03, 0, W_ * 0.97, H_ * 0.64], radius=W_ * 0.17, fill=red)
    d.rounded_rectangle([W_ * 0.1, H_ * 0.03, W_ * 0.22, H_ * 0.6], radius=W_ * 0.05, fill=lt(red, 0.25))
    for k, y in enumerate((0.12, 0.26)):
        d.rounded_rectangle([W_ * 0.2, H_ * y, W_ * 0.8, H_ * (y + 0.045)], radius=W_ * 0.04, fill=(40, 20, 22))
        d.rounded_rectangle([W_ * 0.18, H_ * (y - 0.03), W_ * 0.82, H_ * (y - 0.005)], radius=W_ * 0.03, fill=dk(red, 0.75))
    d.rectangle([W_ * 0.2, H_ * 0.4, W_ * 0.8, H_ * 0.56], fill=(250, 250, 250))
    f = jfont(int(W_ * 0.28))
    tw = f.getlength('〒')
    d.text((W_ / 2 - tw / 2, H_ * 0.385), '〒', font=f, fill=red)
    return _down(im)


@lru_cache(maxsize=8)
def stamp_sprite(w=150):
    h = w * 1.2
    im, d = _ss(w, h)
    W_, H_ = w * SSX, h * SSX
    d.rectangle([0, 0, W_, H_], fill=(255, 255, 255))
    for x in np.arange(0, W_ + 1, W_ / 8):
        for y in (0, H_):
            d.ellipse([x - 7 * SSX, y - 7 * SSX, x + 7 * SSX, y + 7 * SSX], fill=(0, 0, 0, 0))
    for y in np.arange(0, H_ + 1, H_ / 10):
        for x in (0, W_):
            d.ellipse([x - 7 * SSX, y - 7 * SSX, x + 7 * SSX, y + 7 * SSX], fill=(0, 0, 0, 0))
    d.rectangle([W_ * 0.12, H_ * 0.1, W_ * 0.88, H_ * 0.9], fill=(150, 200, 240))
    d.polygon([(W_ * 0.12, H_ * 0.9), (W_ * 0.5, H_ * 0.35), (W_ * 0.88, H_ * 0.9)], fill=(90, 110, 150))
    d.polygon([(W_ * 0.38, H_ * 0.52), (W_ * 0.5, H_ * 0.35), (W_ * 0.62, H_ * 0.52)], fill=(255, 255, 255))
    d.ellipse([W_ * 0.62, H_ * 0.16, W_ * 0.8, H_ * 0.32], fill=(240, 70, 60))
    return _down(im)


def postcard_bar(w=420, rot=0.0):
    """A wrapped bar wearing an address label and a stamp, like a postcard."""
    key = ('pc', w)
    if key not in _CACHE:
        sp = bar_sprite(w, 0.0, 'original').copy()
        d = ImageDraw.Draw(sp)
        W_, H_ = sp.size
        d.rounded_rectangle([W_ * 0.08, H_ * 0.34, W_ * 0.92, H_ * 0.86], radius=14, fill=(255, 252, 244), outline=(200, 190, 170), width=3)
        for k in range(4):
            y = H_ * (0.52 + k * 0.08)
            d.line([(W_ * 0.14, y), (W_ * 0.86, y)], fill=(150, 150, 160), width=3)
        f = jfont(int(W_ * 0.08))
        d.text((W_ * 0.14, H_ * 0.37), 'TO:', font=f, fill=(60, 60, 70))
        st = stamp_sprite(int(W_ * 0.26))
        sp.alpha_composite(st, (int(W_ * 0.62), int(H_ * 0.10)))
        _CACHE[key] = sp
    sp = _CACHE[key]
    return sp.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else sp


_CACHE = {}


@lru_cache(maxsize=8)
def wasabi_root(w=300):
    h = w * 1.3
    im, d = _ss(w, h)
    W_, H_ = w * SSX, h * SSX
    for k, a in enumerate((-30, -10, 12, 32)):
        r = math.radians(a - 90)
        x1, y1 = W_ / 2 + math.cos(r) * W_ * 0.45, H_ * 0.35 + math.sin(r) * H_ * 0.33
        d.line([(W_ / 2, H_ * 0.38), (x1, y1)], fill=(80, 140, 60), width=int(10 * SSX))
        d.ellipse([x1 - W_ * 0.16, y1 - W_ * 0.13, x1 + W_ * 0.16, y1 + W_ * 0.13], fill=(70, 160, 70))
    d.polygon([(W_ * 0.34, H_ * 0.36), (W_ * 0.66, H_ * 0.36), (W_ * 0.56, H_ * 0.98), (W_ * 0.44, H_ * 0.98)], fill=(150, 190, 100))
    for k in range(7):
        y = H_ * (0.42 + k * 0.08)
        d.arc([W_ * 0.36, y - 10 * SSX, W_ * 0.64, y + 10 * SSX], 20, 160, fill=(110, 150, 70), width=int(4 * SSX))
    return _down(im)


@lru_cache(maxsize=8)
def soy_bottle(w=220):
    h = w * 2.0
    im, d = _ss(w, h)
    W_, H_ = w * SSX, h * SSX
    d.rounded_rectangle([W_ * 0.34, 0, W_ * 0.66, H_ * 0.16], radius=W_ * 0.06, fill=(220, 40, 40))
    d.polygon([(W_ * 0.38, H_ * 0.15), (W_ * 0.62, H_ * 0.15), (W_ * 0.9, H_ * 0.45), (W_ * 0.1, H_ * 0.45)], fill=(60, 30, 22))
    d.rounded_rectangle([W_ * 0.1, H_ * 0.4, W_ * 0.9, H_], radius=W_ * 0.12, fill=(60, 30, 22))
    d.rounded_rectangle([W_ * 0.16, H_ * 0.18, W_ * 0.3, H_ * 0.92], radius=W_ * 0.05, fill=(255, 255, 255, 80))
    d.rounded_rectangle([W_ * 0.2, H_ * 0.55, W_ * 0.8, H_ * 0.8], radius=W_ * 0.04, fill=(250, 240, 220))
    f = jfont(int(W_ * 0.14))
    tw = f.getlength('しょうゆ')
    d.text((W_ / 2 - tw / 2, H_ * 0.585), 'しょうゆ', font=f, fill=(40, 30, 25))  # "soy sauce"
    return _down(im)


@lru_cache(maxsize=8)
def sweet_potato(w=420):
    h = w * 0.62
    im, d = _ss(w, h)
    W_, H_ = w * SSX, h * SSX
    d.ellipse([0, H_ * 0.12, W_ * 0.62, H_ * 0.96], fill=(120, 50, 110))
    d.ellipse([W_ * 0.05, H_ * 0.18, W_ * 0.5, H_ * 0.5], fill=(150, 70, 140))
    d.ellipse([W_ * 0.52, H_ * 0.08, W_ * 1.0, H_ * 0.92], fill=(120, 50, 110))
    d.ellipse([W_ * 0.56, H_ * 0.14, W_ * 0.96, H_ * 0.86], fill=(175, 105, 205))
    d.ellipse([W_ * 0.62, H_ * 0.24, W_ * 0.9, H_ * 0.76], fill=(195, 130, 220))
    return _down(im)


@lru_cache(maxsize=8)
def gummy_bag(w=260, col=(70, 170, 230)):
    h = w * 1.3
    im, d = _ss(w, h)
    W_, H_ = w * SSX, h * SSX
    d.rounded_rectangle([0, H_ * 0.06, W_, H_], radius=W_ * 0.1, fill=col)
    for x in np.arange(0, W_, W_ / 12):
        d.line([(x, H_ * 0.0), (x, H_ * 0.1)], fill=dk(col, 0.7), width=int(3 * SSX))
    d.rectangle([0, 0, W_, H_ * 0.1], fill=dk(col, 0.85))
    for k, (cx_, cy_, c) in enumerate(((0.3, 0.45, (250, 90, 90)), (0.6, 0.5, (250, 210, 60)), (0.45, 0.72, (120, 210, 90)))):
        x, y = W_ * cx_, H_ * cy_
        d.ellipse([x - W_ * 0.1, y - W_ * 0.12, x + W_ * 0.1, y + W_ * 0.12], fill=c)
        d.ellipse([x - W_ * 0.12, y - W_ * 0.2, x - W_ * 0.02, y - W_ * 0.1], fill=c)
        d.ellipse([x + W_ * 0.02, y - W_ * 0.2, x + W_ * 0.12, y - W_ * 0.1], fill=c)
    return _down(im)


@lru_cache(maxsize=8)
def lollipop(w=200):
    h = w * 2.0
    im, d = _ss(w, h)
    W_, H_ = w * SSX, h * SSX
    d.rectangle([W_ * 0.46, H_ * 0.45, W_ * 0.54, H_], fill=(245, 245, 245))
    d.ellipse([0, 0, W_, W_], fill=(240, 80, 140))
    for k in range(6):
        a0 = k * 60
        d.pieslice([W_ * 0.05, W_ * 0.05, W_ * 0.95, W_ * 0.95], a0, a0 + 30, fill=(255, 220, 235))
    d.ellipse([W_ * 0.3, W_ * 0.3, W_ * 0.7, W_ * 0.7], fill=(240, 80, 140))
    return _down(im)


def crown(w=200):
    key = ('crown', w)
    if key not in _CACHE:
        h = w * 0.7
        im, d = _ss(w, h)
        W_, H_ = w * SSX, h * SSX
        d.polygon([(0, H_ * 0.25), (W_ * 0.25, H_ * 0.55), (W_ * 0.5, 0), (W_ * 0.75, H_ * 0.55), (W_, H_ * 0.25), (W_ * 0.9, H_), (W_ * 0.1, H_)],
                  fill=(250, 205, 50), outline=(190, 140, 20))
        for x in (0.1, 0.5, 0.9):
            d.ellipse([W_ * x - 10 * SSX, H_ * 0.75 - 10 * SSX, W_ * x + 10 * SSX, H_ * 0.75 + 10 * SSX], fill=(230, 50, 70))
        _CACHE[key] = _down(im)
    return _CACHE[key]


def sugar_cube(w=90):
    key = ('cube', w)
    if key not in _CACHE:
        im, d = _ss(w, w)
        W_ = w * SSX
        d.polygon([(W_ * 0.1, W_ * 0.3), (W_ * 0.5, W_ * 0.1), (W_ * 0.9, W_ * 0.3), (W_ * 0.5, W_ * 0.5)], fill=(255, 255, 255))
        d.polygon([(W_ * 0.1, W_ * 0.3), (W_ * 0.5, W_ * 0.5), (W_ * 0.5, W_ * 0.95), (W_ * 0.1, W_ * 0.75)], fill=(225, 228, 236))
        d.polygon([(W_ * 0.9, W_ * 0.3), (W_ * 0.5, W_ * 0.5), (W_ * 0.5, W_ * 0.95), (W_ * 0.9, W_ * 0.75)], fill=(200, 204, 216))
        rng = np.random.default_rng(w)
        for _ in range(14):
            x, y = rng.uniform(0.15, 0.85) * W_, rng.uniform(0.15, 0.85) * W_
            d.ellipse([x - 2 * SSX, y - 2 * SSX, x + 2 * SSX, y + 2 * SSX], fill=(180, 186, 200))
        _CACHE[key] = _down(im)
    return _CACHE[key]


def bolt(d, cx, cy, s, col=(255, 220, 50)):
    pts = [(0, -1), (0.35, -0.1), (0.08, -0.05), (0.3, 1), (-0.35, 0.05), (-0.05, 0.02), (-0.2, -1)]
    pts = [(cx + x * s * 0.5, cy + y * s * 0.5) for x, y in pts]
    d.polygon(pts, fill=col, outline=(40, 30, 20))


# ---------------------------------------------------------------- text helpers
def outlined(txt, size, fill=(255, 255, 255), stroke=10, stroke_fill=(25, 22, 30), serif=False, shadow=True):
    key = ('ol', txt, size, fill, stroke, stroke_fill, serif, shadow)
    if key not in _CACHE:
        f = jfont(size, serif)
        bb = f.getbbox(txt, stroke_width=stroke)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        pad = stroke + 24
        im = Image.new('RGBA', (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
        if shadow:
            sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).text((pad - bb[0], pad - bb[1] + 10), txt, font=f, fill=(0, 0, 0, 150), stroke_width=stroke,
                                    stroke_fill=(0, 0, 0, 150))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
        ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        _CACHE[key] = im
    return _CACHE[key]


def pop_text(img, txt, cx, cy, t, t0, size=120, fill=(255, 255, 255), rot=0.0, dur=0.28, out_t=None, **kw):
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / dur), 2.4)
    a = 1.0
    if out_t is not None and t > out_t:
        a = clamp01(1 - (t - out_t) / 0.18)
    if a <= 0:
        return
    put(img, outlined(txt, size, fill, **kw), cx, cy, max(0.05, u), rot, a)


# ---------------------------------------------------------------- backgrounds
def rays_plate(c1, c2, n=22, cx=CX, cy=1150, rot=0.0, vig=0.35):
    im = Image.new('RGBA', (PW, PH), c1 + (255,))
    d = ImageDraw.Draw(im)
    R = 3000
    for k in range(n):
        if k % 2:
            continue
        a0 = rot + k * 2 * math.pi / n
        a1 = rot + (k + 1) * 2 * math.pi / n
        d.polygon([(cx, cy), (cx + math.cos(a0) * R, cy + math.sin(a0) * R), (cx + math.cos(a1) * R, cy + math.sin(a1) * R)], fill=c2)
    arr = to_arr(im)
    return plate_img(vignette(arr, vig))


_RAYS = {}
def rays_cached(c1, c2, n=22, cx=CX, cy=1150, steps=24, vig=0.35):
    """Pre-rendered rotation frames for a spinning sunburst."""
    key = (c1, c2, n, cx, cy, steps, vig)
    if key not in _RAYS:
        _RAYS[key] = [rays_plate(c1, c2, n, cx, cy, k / steps * (2 * math.pi / n) * 2, vig) for k in range(steps)]
    return _RAYS[key]


@lru_cache(maxsize=4)
def manga_lines_layer(seed=3, n=150, inner=360, cx=CX, cy=1050):
    """Black radial focus lines on transparent (manga 'concentration lines')."""
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    R = 2600
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi)
        w = rng.uniform(0.004, 0.016)
        r0 = inner * rng.uniform(1.0, 1.9)
        p0 = (cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 1.25)
        p1 = (cx + math.cos(a - w) * R, cy + math.sin(a - w) * R)
        p2 = (cx + math.cos(a + w) * R, cy + math.sin(a + w) * R)
        d.polygon([p0, p1, p2], fill=(20, 20, 26, 255))
    return im


@cached
def exam_room_plate():
    """Japanese classroom seen from the teacher's desk: back wall with cubbies, clock, banner, windows."""
    im = Image.new('RGBA', (PW, PH), (236, 230, 214))
    d = ImageDraw.Draw(im)
    wall = (238, 232, 216)
    d.rectangle([0, 0, PW, 1420], fill=wall)
    d.rectangle([0, 0, PW, 120], fill=(250, 250, 248))
    d.rectangle([0, 120, PW, 136], fill=(205, 196, 178))
    # windows on the left (winter sky)
    for wx in (0, 250):
        d.rectangle([wx + 20, 260, wx + 230, 1050], fill=(200, 192, 176))
        d.rectangle([wx + 34, 274, wx + 216, 1036], fill=(196, 222, 240))
        d.rectangle([wx + 34, 650, wx + 216, 670], fill=(200, 192, 176))
        d.polygon([(wx + 34, 274), (wx + 120, 274), (wx + 34, 520)], fill=(220, 236, 248))
    # bare branch outside
    d.line([(0, 560), (140, 520), (260, 470), (330, 420)], fill=(120, 100, 90), width=14)
    d.line([(140, 520), (190, 440)], fill=(120, 100, 90), width=8)
    d.line([(260, 470), (300, 520)], fill=(120, 100, 90), width=7)
    # cork board
    d.rectangle([560, 300, 1220, 760], fill=(160, 112, 66))
    d.rectangle([578, 318, 1202, 742], fill=(200, 150, 96))
    rng = np.random.default_rng(4)
    for k, (x, y, w, h, c) in enumerate(((600, 340, 150, 190, (255, 255, 255)), (770, 360, 170, 120, (255, 236, 150)),
                                          (960, 340, 210, 170, (200, 230, 255)), (620, 560, 200, 150, (255, 210, 220)),
                                          (850, 520, 140, 190, (255, 255, 255)), (1010, 540, 160, 160, (210, 240, 200)))):
        d.rectangle([x, y, x + w, y + h], fill=c)
        for j in range(3):
            d.line([(x + 18, y + 40 + j * 34), (x + w - 18 - (j * 23) % 40, y + 40 + j * 34)], fill=(150, 150, 160), width=6)
        d.ellipse([x + w / 2 - 9, y + 6, x + w / 2 + 9, y + 24], fill=(220, 60, 60))
    # banner: 必勝 ("certain victory", the classic exam motto)
    d.rectangle([560, 800, 1220, 960], fill=(255, 252, 245), outline=(210, 60, 60), width=8)
    f = jfont(120, serif=True)
    tx = 890 - f.getlength('必勝') / 2
    d.text((tx, 800), '必勝', font=f, fill=(200, 30, 40))
    # cubbies
    d.rectangle([0, 1060, PW, 1420], fill=(186, 140, 92))
    cols = 9
    cw = PW / cols
    for r in range(2):
        for c in range(cols):
            x0, y0 = c * cw + 10, 1075 + r * 170
            d.rectangle([x0, y0, x0 + cw - 20, y0 + 155], fill=(120, 84, 52))
            if rng.random() < 0.7:
                bc = [(230, 90, 90), (90, 140, 220), (250, 200, 70), (110, 190, 130), (240, 150, 190), (80, 80, 100)][rng.integers(0, 6)]
                bw = rng.uniform(0.5, 0.85) * (cw - 40)
                d.rounded_rectangle([x0 + 10, y0 + 155 - rng.uniform(70, 130), x0 + 10 + bw, y0 + 155], 14, fill=bc)
    d.rectangle([0, 1410, PW, 1430], fill=(150, 110, 70))
    wood_floor(d, 1430, (196, 160, 116))
    return finish_plate(im, 0.32, 41)


def wall_clock(img, cx, cy, r, t, base_min=50):
    o = Ov(img, cx - r - 30, cy - r - 30, cx + r + 40, cy + r + 50)
    o.d.ellipse(o.b([cx - r - 10, cy - r - 2, cx + r + 10, cy + r + 18]), fill=(0, 0, 0, 70))
    o.commit(6)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10], fill=(60, 60, 70))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255))
    for k in range(12):
        a = k / 12 * 2 * math.pi
        L = 0.16 if k % 3 == 0 else 0.08
        d.line([(cx + math.sin(a) * r * 0.82, cy - math.cos(a) * r * 0.82), (cx + math.sin(a) * r * (0.82 - L), cy - math.cos(a) * r * (0.82 - L))],
               fill=(40, 40, 50), width=8 if k % 3 == 0 else 4)
    sec = int(t) % 60
    mins = base_min + t / 60
    am = mins / 60 * 2 * math.pi
    ah = (8 + mins / 60) / 12 * 2 * math.pi
    a_s = sec / 60 * 2 * math.pi
    d.line([(cx, cy), (cx + math.sin(ah) * r * 0.45, cy - math.cos(ah) * r * 0.45)], fill=(30, 30, 40), width=14)
    d.line([(cx, cy), (cx + math.sin(am) * r * 0.7, cy - math.cos(am) * r * 0.7)], fill=(30, 30, 40), width=9)
    d.line([(cx, cy), (cx + math.sin(a_s) * r * 0.78, cy - math.cos(a_s) * r * 0.78)], fill=(220, 40, 50), width=4)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(220, 40, 50))


def desk_front(img, cx, top, w=700, paper=True, pencil=True, tint=1.0, panel=True):
    """Front view of a Japanese school desk (wooden top, steel frame)."""
    d = ImageDraw.Draw(img)
    floor_shadow(img, cx, top + 470, w * 0.7, 0.28)
    th = 40
    if panel:
        d.rectangle([cx - w / 2 + 30, top + 140, cx + w / 2 - 30, top + 440], fill=(196, 158, 110))
        d.rectangle([cx - w / 2 + 30, top + 140, cx + w / 2 - 30, top + 160], fill=(170, 130, 88))
    d.polygon([(cx - w / 2 + 30, top - 70), (cx + w / 2 - 30, top - 70), (cx + w / 2, top), (cx - w / 2, top)], fill=(214, 176, 124))
    d.rectangle([cx - w / 2, top, cx + w / 2, top + th], fill=(170, 128, 84))
    d.rectangle([cx - w / 2 + 20, top + th, cx + w / 2 - 20, top + th + 110], fill=(140, 146, 158))
    d.rectangle([cx - w / 2 + 34, top + th + 12, cx + w / 2 - 34, top + th + 98], fill=(110, 116, 128))
    for x in (cx - w / 2 + 24, cx + w / 2 - 52):
        d.rectangle([x, top + th + 100, x + 28, top + 470], fill=(150, 156, 168))
        d.rectangle([x - 8, top + 460, x + 36, top + 478], fill=(70, 70, 80))
    d.rectangle([cx - w / 2 + 40, top + 330, cx + w / 2 - 40, top + 350], fill=(150, 156, 168))
    if paper:
        d.polygon([(cx - 210, top - 58), (cx + 130, top - 58), (cx + 150, top - 8), (cx - 230, top - 8)], fill=(252, 252, 250))
        for k in range(3):
            y = top - 48 + k * 13
            d.line([(cx - 200 - k * 6, y), (cx + 120 + k * 6, y)], fill=(170, 170, 180), width=3)
    if pencil:
        d.line([(cx + 170, top - 30), (cx + 300, top - 50)], fill=(250, 190, 40), width=14)
        d.polygon([(cx + 300, top - 57), (cx + 300, top - 43), (cx + 324, top - 52)], fill=(240, 210, 160))


@cached
def shrine_plate():
    arr = vgrad(PW, PH, [(0, '#9CC6E8'), (0.45, '#F3D9C6'), (0.62, '#F6E6D6'), (1, '#E9DCC8')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    # distant hills + shrine hall roof
    d.ellipse([-400, 900, 900, 1700], fill=(150, 175, 160))
    d.ellipse([500, 950, 1800, 1750], fill=(135, 162, 150))
    d.rectangle([260, 980, 1040, 1300], fill=(196, 72, 52))
    d.rectangle([300, 1040, 1000, 1300], fill=(240, 228, 206))
    for x in range(330, 1000, 110):
        d.rectangle([x, 1040, x + 18, 1300], fill=(196, 72, 52))
    d.polygon([(150, 1000), (1150, 1000), (980, 860), (320, 860)], fill=(70, 66, 74))
    d.polygon([(110, 1010), (1190, 1010), (1150, 990), (150, 990)], fill=(50, 48, 54))
    d.rectangle([0, 1300, PW, PH], fill=(214, 204, 186))
    # stone path
    for k in range(9):
        y = 1320 + k * 115
        wdt = 180 + k * 70
        d.rounded_rectangle([CX - wdt / 2, y, CX + wdt / 2, y + 80 + k * 6], 20, fill=(176, 170, 162))
    # stone lanterns
    for sx in (-1, 1):
        x = CX + sx * 470
        d.rectangle([x - 30, 1350, x + 30, 1700], fill=(150, 148, 144))
        d.rectangle([x - 80, 1300, x + 80, 1360], fill=(170, 168, 162))
        d.rectangle([x - 60, 1200, x + 60, 1300], fill=(160, 158, 152))
        d.rectangle([x - 30, 1225, x + 30, 1280], fill=(255, 226, 150))
        d.polygon([(x - 110, 1210), (x + 110, 1210), (x + 40, 1130), (x - 40, 1130)], fill=(140, 138, 134))
        d.rectangle([x - 90, 1690, x + 90, 1730], fill=(140, 138, 134))
    # torii gate framing the shot
    red = (214, 50, 36)
    for sx in (-1, 1):
        x = CX + sx * 560
        d.rectangle([x - 50, 380, x + 50, 2304], fill=red)
        d.rectangle([x - 50, 380, x - 26, 2304], fill=lt(red, 0.2))
        d.rectangle([x - 70, 2150, x + 70, 2304], fill=(40, 36, 40))
    d.rectangle([CX - 640, 520, CX + 640, 580], fill=red)
    d.polygon([(-60, 300), (PW + 60, 300), (PW + 30, 380), (-30, 380)], fill=(40, 36, 40))
    d.polygon([(-40, 330), (PW + 40, 330), (PW + 10, 400), (-10, 400)], fill=red)
    d.rectangle([CX - 70, 400, CX + 70, 520], fill=(40, 36, 40))
    return finish_plate(im, 0.3, 51)


@cached
def chalk_plate():
    im = Image.new('RGBA', (PW, PH), (120, 88, 60))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, PH], fill=(150, 112, 74))
    d.rectangle([40, 160, PW - 40, PH - 300], fill=(108, 78, 50))
    d.rectangle([60, 180, PW - 60, PH - 320], fill=(38, 88, 64))
    arr = to_arr(im)
    n = smooth_noise(PH, PW, 120, 7, 3)
    mask = np.zeros((PH, PW), np.float32)
    mask[180:PH - 320, 60:PW - 60] = 1
    arr = arr * (1 + (n[..., None] - 0.5) * 0.18 * mask[..., None])
    # faint eraser swirls
    sw = smooth_noise(PH, PW, 40, 9, 2)
    arr = arr + (np.clip(sw - 0.62, 0, 1) * 0.25)[..., None] * mask[..., None]
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.rectangle([40, PH - 320, PW - 40, PH - 270], fill=(170, 130, 86))
    for k, c in enumerate(((255, 255, 255), (255, 230, 100), (255, 150, 170))):
        d.rounded_rectangle([200 + k * 120, PH - 340, 280 + k * 120, PH - 318], 8, fill=c)
    return finish_plate(im, 0.3, 61)


def chalk_text(img, txt, cx, cy, size, col=(245, 245, 240), reveal=1.0, serif=False, seed=0):
    """Chalk-looking text (slightly broken strokes)."""
    key = ('chalk', txt, size, col, serif)
    if key not in _CACHE:
        f = jfont(size, serif)
        bb = f.getbbox(txt)
        w, h = bb[2] - bb[0] + 20, bb[3] - bb[1] + 20
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).text((10 - bb[0], 10 - bb[1]), txt, font=f, fill=255)
        rng = np.random.default_rng(len(txt) + size)
        a = np.asarray(m, np.float32) / 255
        grain = rng.random(a.shape) * 0.55 + 0.45
        a = a * grain
        sp = Image.new('RGBA', (w, h), col + (0,))
        sp.putalpha(Image.fromarray((np.clip(a, 0, 1) * 235).astype(np.uint8)))
        _CACHE[key] = sp
    sp = _CACHE[key]
    if reveal < 1:
        sp = sp.crop((0, 0, max(1, int(sp.width * reveal)), sp.height))
        paste_at(img, sp, int(cx - _CACHE[key].width / 2), int(cy - sp.height / 2))
    else:
        paste_at(img, sp, int(cx - sp.width / 2), int(cy - sp.height / 2))
    return sp.width


@cached
def postoffice_plate():
    arr = vgrad(PW, PH, [(0, '#8EC5EA'), (0.5, '#CFE6F4'), (1, '#CFE6F4')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    # building
    d.rectangle([0, 520, PW, 1500], fill=(238, 232, 222))
    d.rectangle([0, 470, PW, 540], fill=(200, 60, 56))
    d.rectangle([0, 540, PW, 560], fill=(170, 46, 44))
    for x in (80, 820):
        d.rectangle([x, 700, x + 400, 1100], fill=(150, 170, 190))
        d.rectangle([x + 16, 716, x + 384, 1084], fill=(186, 214, 236))
        d.line([(x + 200, 716), (x + 200, 1084)], fill=(150, 170, 190), width=12)
    d.rectangle([500, 760, 800, 1500], fill=(120, 130, 146))
    d.rectangle([516, 776, 784, 1500], fill=(170, 200, 226))
    d.line([(650, 776), (650, 1500)], fill=(120, 130, 146), width=10)
    # sign with the postal mark
    d.rounded_rectangle([470, 580, 830, 690], 20, fill=(255, 255, 255), outline=(200, 60, 56), width=8)
    f = jfont(84)
    d.text((650 - f.getlength('〒') / 2, 578), '〒', font=f, fill=(200, 50, 50))
    # sidewalk
    d.rectangle([0, 1500, PW, PH], fill=(196, 196, 200))
    for y in range(1520, PH, 150):
        d.line([(0, y), (PW, y)], fill=(176, 176, 182), width=5)
    for x in range(-200, PW + 200, 220):
        d.line([(x, 1500), (x + (x - CX) * 0.6, PH)], fill=(176, 176, 182), width=5)
    return finish_plate(im, 0.3, 71)


@cached
def pastel_plate(c0='#FFE3EC', c1='#FFF4D6'):
    arr = vgrad(PW, PH, [(0, c0), (1, c1)])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    for y in range(0, PH, 120):
        for x in range((y // 120) % 2 * 60, PW, 120):
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 255, 255, 150))
    return finish_plate(im, 0.25, 81)


@cached
def stage2_plate():
    arr = vgrad(PW, PH, [(0, '#2A1840'), (0.6, '#4A2468'), (1, '#24122E')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 90):
        d.rectangle([x, 0, x + 46, 1500], fill=(120, 30, 50))
        d.rectangle([x + 46, 0, x + 90, 1500], fill=(150, 40, 64))
    d.rectangle([0, 0, PW, 160], fill=(170, 40, 60))
    d.rectangle([0, 1500, PW, PH], fill=(70, 40, 60))
    arr = to_arr(im)
    for sx in (300, 650, 1000):
        arr = arr + (radial(PW, PH, sx, 1700, 520, 1.6) * 0.35)[..., None] * np.array([1.0, 0.92, 0.7], np.float32)
    return finish_plate(to_img(arr), 0.4, 91)


@cached
def chart_plate():
    arr = vgrad(PW, PH, [(0, '#E8F3FF'), (1, '#D3E6FA')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 60):
        d.line([(x, 0), (x, PH)], fill=(200, 222, 245), width=2)
    for y in range(0, PH, 60):
        d.line([(0, y), (PW, y)], fill=(200, 222, 245), width=2)
    return finish_plate(im, 0.25, 101)


def month_cal(img, cx, cy, w, month='JANUARY', jp='1月', top=(220, 50, 60), flip=0.0, next_month=None):
    h = w * 1.05
    o = Ov(img, cx - w / 2 - 20, cy - h / 2 - 20, cx + w / 2 + 60, cy + h / 2 + 70)
    o.d.rounded_rectangle(o.b([cx - w / 2 + 14, cy - h / 2 + 20, cx + w / 2 + 14, cy + h / 2 + 20]), 30, fill=(0, 0, 0, 70))
    o.commit(10)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 30, fill=(252, 250, 244), outline=(80, 80, 90), width=8)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + h * 0.26], 30, fill=top)
    d.rectangle([cx - w / 2, cy - h / 2 + h * 0.18, cx + w / 2, cy - h / 2 + h * 0.26], fill=top)
    for k in (-1, 1):
        d.rounded_rectangle([cx + k * w * 0.28 - 14, cy - h / 2 - 40, cx + k * w * 0.28 + 14, cy - h / 2 + 34], 8, fill=(90, 90, 100))
    paste_center(img, outlined(month, int(w * 0.13), (255, 255, 255), 0, shadow=False), cx, cy - h / 2 + h * 0.13)
    paste_center(img, outlined(jp, int(w * 0.36), (40, 40, 50), 0, shadow=False), cx, cy + h * 0.06)
    # day grid dots
    for r in range(2):
        for c in range(7):
            x = cx - w * 0.38 + c * w * 0.127
            y = cy + h * 0.3 + r * h * 0.09
            d.rounded_rectangle([x - 14, y - 10, x + 14, y + 10], 5, fill=(220, 220, 228))
    if flip > 0 and next_month:
        a = ease_in_out(flip)
        pg = Image.new('RGBA', (int(w), int(h * 0.74)), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pg)
        pd.rectangle([0, 0, w, h * 0.74], fill=(245, 242, 232, 255))
        f = jfont(int(w * 0.36))
        pd.text((w / 2 - f.getlength(next_month) / 2, h * 0.14), next_month, font=f, fill=(150, 150, 160))
        pg.putalpha(pg.getchannel('A').point(lambda v: int(v * (1 - a))))
        pg = pg.rotate(-35 * a, expand=True, resample=Image.BICUBIC)
        paste_at(img, pg, int(cx - w / 2 + 380 * a), int(cy - h / 2 + h * 0.26 - 420 * a))


def snow(img, t, n=50, seed=2, x0=0, x1=PW, y0=0, y1=PH, speed=220):
    o = Ov(img, x0 - 60, y0 - 20, x1 + 60, y1 + 20)
    d = o.d
    rng = np.random.default_rng(seed)
    xs = rng.uniform(x0, x1, n)
    ph = rng.uniform(0, 1, n)
    sz = rng.uniform(5, 13, n)
    for k in range(n):
        y = y0 + ((ph[k] * (y1 - y0) + t * speed * (0.6 + sz[k] / 20)) % (y1 - y0))
        x = xs[k] + 30 * math.sin(t * 1.3 + k)
        r = sz[k]
        d.ellipse(o.b([x - r, y - r, x + r, y + r]), fill=(255, 255, 255, 220))
    o.commit()


def confetti(img, t, t0, n=60, seed=5, cx=CX, cy=900, spread=900):
    if t < t0:
        return
    u = t - t0
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    cols = [(240, 70, 90), (250, 200, 50), (70, 170, 240), (110, 200, 110), (240, 130, 200), (255, 255, 255)]
    for k in range(n):
        a = rng.uniform(-math.pi * 0.95, -math.pi * 0.05)
        v = rng.uniform(0.5, 1.0) * spread * 2.2
        x = cx + math.cos(a) * v * u
        y = cy + math.sin(a) * v * u + 900 * u * u
        if y > PH + 50:
            continue
        x += 40 * math.sin(u * 6 + k)
        s = rng.uniform(12, 22)
        ang = u * 8 + k
        c = cols[k % len(cols)]
        dx, dy = math.cos(ang) * s, math.sin(ang) * s * 0.5
        d.polygon([(x - dx, y - dy), (x + dy, y - dx * 0.4), (x + dx, y + dy), (x - dy, y + dx * 0.4)], fill=c)

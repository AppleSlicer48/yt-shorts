"""Artwork for: Never Throw Away This Red-Tipped Christmas Bulb. Everything original, no logos."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX, plate_img
from scenes import catmull, finish_plate, wood_floor, dk, lt, put, floor_shadow, P, person, PRESETS, paste_person, cached
from kk_assets import _ss, _down, Ov, jfont, outlined, pop_text, rays_plate, rays_cached, SSX, confetti, snow, bolt

INK = (36, 28, 36)
TEEN = dict(PRESETS['girl'], top=(196, 40, 52), bottom=(60, 80, 140), hair_color=(95, 55, 35))
GRAN = dict(PRESETS['grandma'], top=(52, 128, 92), bottom=(70, 70, 90))
_C = {}


def u_(t, t0, dur):
    return clamp01((t - t0) / dur)


def mix(a, b, k):
    k = clamp01(k)
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def bez(p0, p1, p2, n=24):
    out = []
    for k in range(n + 1):
        u = k / n
        out.append(((1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * p1[0] + u * u * p2[0],
                    (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * p1[1] + u * u * p2[1]))
    return out


def thick(d, pts, w, fill):
    d.line(pts, fill=fill, width=int(w), joint='curve')
    r = w / 2
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)


# ------------------------------------------------------------ faces for objects
def obj_face(d, cx, cy, s, expr='happy', look=(0, 0), talk=False, cheeks=True):
    """s = eye radius (in the units of d)."""
    lw = max(2, int(s * 0.17))
    for sx in (-1, 1):
        ex = cx + sx * s * 1.28
        if expr == 'joy':
            d.arc([ex - s, cy - s * 0.6, ex + s, cy + s * 1.3], 200, 340, fill=INK, width=int(s * 0.36))
        elif expr == 'sleep':
            d.arc([ex - s, cy - s * 0.9, ex + s, cy + s * 0.6], 20, 160, fill=INK, width=int(s * 0.3))
        elif expr != 'cool':
            r = s * (1.2 if expr == 'scared' else 1.0)
            d.ellipse([ex - r, cy - r * 1.12, ex + r, cy + r * 1.12], fill=(255, 255, 255), outline=INK, width=lw)
            pr = s * (0.36 if expr == 'scared' else 0.56)
            px, py = ex + look[0] * s * 0.38, cy + look[1] * s * 0.4
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=INK)
            d.ellipse([px - pr * 0.6, py - pr * 0.7, px - pr * 0.05, py - pr * 0.15], fill=(255, 255, 255))
            if expr in ('angry', 'smug'):
                # heavy eyelid
                k = 0.45 if expr == 'smug' else 0.3
                d.chord([ex - r, cy - r * 1.12, ex + r, cy + r * 1.12], 200 - 20 * (expr == 'angry') * sx, 340 - 20 * (expr == 'angry') * sx,
                        fill=(214, 170, 120) if False else INK)
        if expr == 'angry':
            d.line([(ex - s * 1.1, cy - s * (1.55 + 0.45 * -sx * -1 * -1)), (ex + s * 1.1, cy - s * (1.55 - 0.45 * -sx * -1 * -1))], fill=INK, width=int(s * 0.36))
        elif expr in ('scared', 'sad'):
            d.line([(ex - s * 0.9, cy - s * (1.75 + 0.35 * sx)), (ex + s * 0.9, cy - s * (1.75 - 0.35 * sx))], fill=INK, width=int(s * 0.28))
        if cheeks and expr in ('happy', 'joy', 'smug', 'cool'):
            c0 = cx + sx * s * 2.05
            d.ellipse([c0 - s * 0.5, cy + s * 0.95, c0 + s * 0.5, cy + s * 1.55], fill=(250, 150, 150))
    if expr == 'cool':
        d.rounded_rectangle([cx - s * 2.5, cy - s * 0.95, cx - s * 0.2, cy + s * 0.85], radius=s * 0.5, fill=(22, 20, 28))
        d.rounded_rectangle([cx + s * 0.2, cy - s * 0.95, cx + s * 2.5, cy + s * 0.85], radius=s * 0.5, fill=(22, 20, 28))
        d.rectangle([cx - s * 2.5, cy - s * 0.95, cx + s * 2.5, cy - s * 0.55], fill=(22, 20, 28))
        d.line([(cx - s * 2.0, cy + s * 0.2), (cx - s * 1.3, cy - s * 0.4)], fill=(120, 130, 160), width=int(s * 0.25))
        d.line([(cx + s * 0.7, cy + s * 0.2), (cx + s * 1.4, cy - s * 0.4)], fill=(120, 130, 160), width=int(s * 0.25))
    my = cy + s * 1.75
    if talk or expr in ('scared', 'joy'):
        mw, mh = (s * 0.75, s * 0.85) if expr == 'scared' else (s * 0.95, s * 0.75)
        if expr == 'scared':
            d.ellipse([cx - mw, my - mh * 0.5, cx + mw, my + mh * 1.3], fill=(110, 30, 40), outline=INK, width=lw)
        else:
            d.chord([cx - mw, my - mh, cx + mw, my + mh], 0, 180, fill=(140, 34, 44), outline=INK, width=lw)
            d.chord([cx - mw * 0.6, my + mh * 0.15, cx + mw * 0.6, my + mh], 0, 180, fill=(240, 120, 120))
    elif expr in ('sad', 'angry'):
        d.arc([cx - s * 0.8, my - s * 0.1, cx + s * 0.8, my + s * 0.9], 200, 340, fill=INK, width=int(s * 0.28))
    elif expr == 'smug':
        d.arc([cx - s * 0.6, my - s * 0.7, cx + s * 1.0, my + s * 0.4], 20, 150, fill=INK, width=int(s * 0.28))
    else:
        d.arc([cx - s * 0.85, my - s * 0.8, cx + s * 0.85, my + s * 0.5], 20, 160, fill=INK, width=int(s * 0.28))


# ------------------------------------------------------------ the mini bulb
def _glass_pts(x0, x1, y0, y1, n=40):
    """Mini-light glass outline: straight tube with a pointy rounded tip at the top."""
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    h = y1 - y0
    pts = []
    for k in range(n + 1):
        u = k / n
        y = y0 + h * u
        if u < 0.36:
            v = u / 0.36
            w = hw * (0.10 + 0.90 * math.sin(v * math.pi / 2) ** 0.85)
        else:
            w = hw * (1 - 0.10 * ((u - 0.36) / 0.64) ** 2)
        pts.append((cx - w, y))
    right = [(2 * cx - x, y) for x, y in reversed(pts)]
    return [(cx, y0 - h * 0.012)] + pts + right


@lru_cache(maxsize=400)
def mini_bulb(h=600, tip=True, lit=0, face=None, look=(0, 0), talk=False, glass=None, base=(38, 104, 62), hood=None):
    """h = total height in px. glass None = clear, else a colour. lit 0/1."""
    w = h * 0.42
    pad = h * 0.03
    im, d = _ss(w + 2 * pad, h + 2 * pad)
    s = SSX
    X0, X1 = pad * s, (pad + w) * s
    Y0 = pad * s
    H_ = h * s
    cx = (X0 + X1) / 2
    gy1 = Y0 + H_ * 0.70
    gx0, gx1 = X0 + w * s * 0.14, X1 - w * s * 0.14
    pts = _glass_pts(gx0, gx1, Y0, gy1)
    # copper leads
    for sx in (-1, 1):
        d.line([(cx + sx * w * s * 0.10, Y0 + H_ * 0.93), (cx + sx * w * s * 0.16, Y0 + H_ * 0.995)], fill=(206, 128, 66), width=max(2, int(h * 0.012 * s)))
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    m = np.asarray(mask, np.float32) / 255
    HH, WW = m.shape
    xs = (np.arange(WW)[None, :] - gx0) / (gx1 - gx0)
    ys = (np.arange(HH)[:, None] - Y0) / (gy1 - Y0)
    col = np.array(glass if glass else (206, 226, 238), np.float32) / 255
    if lit:
        warm = np.array(lt(glass, 0.25) if glass else (255, 226, 140), np.float32) / 255
        core = np.exp(-(((xs - 0.5) / 0.33) ** 2 + ((ys - 0.62) / 0.36) ** 2))[..., None]
        rgb = warm * (0.92 - 0.12 * np.abs(xs - 0.5)[..., None] * 2) * (1 - core) + np.array([1.0, 0.985, 0.90]) * core
        al = np.full((HH, WW), 0.96, np.float32)
    else:
        sh = 0.70 + 0.42 * np.sin(np.clip(xs, 0, 1) * math.pi) ** 0.7
        rgb = np.broadcast_to(col, (HH, WW, 3)) * sh[..., None]
        al = np.full((HH, WW), 0.95 if glass else (0.90 if face else 0.72), np.float32)
        al = al + (0.95 - al) * np.clip(np.abs(xs - 0.5) * 2, 0, 1) ** 4
        rgb = np.broadcast_to(rgb, (HH, WW, 3))
    if tip:
        rc = np.array([0.90, 0.09, 0.13]) * (0.78 + 0.45 * np.sin(np.clip(xs, 0, 1) * math.pi) ** 0.8)[..., None]
        k = np.clip((0.300 - ys + 0.012 * np.sin(xs * 9)) / 0.012, 0, 1)[..., None]
        rgb = rgb * (1 - k) + rc * k
        al = al + (0.98 - al) * k[..., 0]
    arr = np.dstack([np.clip(rgb, 0, 1) * 255, np.broadcast_to(al, (HH, WW)) * m * 255]).astype(np.uint8)
    im.alpha_composite(Image.fromarray(arr, 'RGBA'))
    d = ImageDraw.Draw(im)
    # insides (filament + supports), only for the faceless clear bulb
    if not face and not glass:
        for sx in (-1, 1):
            d.line([(cx + sx * w * s * 0.10, gy1), (cx + sx * w * s * 0.10, Y0 + H_ * 0.44)], fill=(120, 126, 138), width=max(2, int(h * 0.008 * s)))
        fp = [(cx - w * s * 0.10 + w * s * 0.2 * k / 30, Y0 + H_ * 0.43 + math.sin(k * 1.4) * h * 0.012 * s) for k in range(31)]
        d.line(fp, fill=(255, 190, 70) if lit else (90, 80, 84), width=max(2, int(h * 0.007 * s)))
    d.line(pts + [pts[0], pts[1]], fill=dk(glass or (120, 140, 160), 0.55) if not lit else (214, 150, 60), width=max(2, int(h * 0.009 * s)), joint='curve')
    # highlight
    hl = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).rounded_rectangle([gx0 + (gx1 - gx0) * 0.13, Y0 + H_ * 0.23, gx0 + (gx1 - gx0) * 0.24, Y0 + H_ * 0.60],
                                         radius=w * s * 0.05, fill=(255, 255, 255, 190))
    ImageDraw.Draw(hl).ellipse([gx0 + (gx1 - gx0) * 0.30, Y0 + H_ * 0.12, gx0 + (gx1 - gx0) * 0.42, Y0 + H_ * 0.18], fill=(255, 255, 255, 200))
    im.alpha_composite(hl)
    d = ImageDraw.Draw(im)
    # plastic base with ridges
    by0, by1 = Y0 + H_ * 0.665, Y0 + H_ * 0.94
    bw0, bw1 = w * s * 0.44, w * s * 0.30
    d.polygon([(cx - bw0, by0), (cx + bw0, by0), (cx + bw1, by1), (cx - bw1, by1)], fill=base)
    d.polygon([(cx - bw0, by0), (cx - bw0 * 0.5, by0), (cx - bw1 * 0.5, by1), (cx - bw1, by1)], fill=lt(base, 0.18))
    d.polygon([(cx + bw0 * 0.6, by0), (cx + bw0, by0), (cx + bw1, by1), (cx + bw1 * 0.6, by1)], fill=dk(base, 0.7))
    for k in range(4):
        y = by0 + (by1 - by0) * (0.32 + 0.17 * k)
        ww = bw0 + (bw1 - bw0) * (0.32 + 0.17 * k)
        d.line([(cx - ww, y), (cx + ww, y)], fill=dk(base, 0.62), width=max(1, int(h * 0.008 * s)))
    d.rounded_rectangle([cx - bw0 * 1.12, by0 - h * 0.012 * s, cx + bw0 * 1.12, by0 + h * 0.045 * s], radius=h * 0.02 * s, fill=lt(base, 0.12), outline=dk(base, 0.55),
                        width=max(1, int(h * 0.006 * s)))
    if face:
        obj_face(d, cx, Y0 + H_ * 0.42, h * 0.052 * s, face, look, talk)
    return _down(im)


def bulb_glow(r, col=(255, 210, 110), a=0.8):
    key = ('glow', int(r), col, a)
    if key not in _C:
        r = int(r)
        q = max(8, r // 3)
        y, x = np.mgrid[-q:q, -q:q].astype(np.float32) / q
        g = np.clip(1 - np.sqrt(x * x + y * y), 0, 1) ** 1.9 * a
        arr = np.dstack([np.full_like(g, col[0]), np.full_like(g, col[1]), np.full_like(g, col[2]), g * 255]).astype(np.uint8)
        _C[key] = Image.fromarray(arr, 'RGBA').resize((2 * r, 2 * r), Image.BILINEAR)
    return _C[key]


def glow_at(img, x, y, r, col=(255, 210, 110), a=0.8):
    paste_at(img, bulb_glow(r, col, a), int(x - r), int(y - r))


LCOL = [(255, 74, 70), (255, 196, 60), (70, 200, 110), (70, 150, 255), (255, 120, 210), (255, 150, 60)]


def crown_sp(w=200):
    key = ('crown', w)
    if key not in _C:
        im, d = _ss(w, w * 0.7)
        W_, H_ = w * SSX, w * 0.7 * SSX
        d.polygon([(0, H_ * 0.2), (W_ * 0.25, H_ * 0.55), (W_ * 0.5, 0), (W_ * 0.75, H_ * 0.55), (W_, H_ * 0.2), (W_ * 0.9, H_), (W_ * 0.1, H_)], fill=(250, 205, 50))
        d.polygon([(W_ * 0.5, 0), (W_ * 0.75, H_ * 0.55), (W_, H_ * 0.2), (W_ * 0.9, H_), (W_ * 0.5, H_)], fill=(232, 176, 34))
        d.rectangle([W_ * 0.1, H_ * 0.8, W_ * 0.9, H_], fill=(214, 156, 28))
        for x, c in ((0.24, (70, 150, 255)), (0.5, (230, 50, 70)), (0.76, (70, 190, 110))):
            d.ellipse([W_ * x - 9 * SSX, H_ * 0.9 - 9 * SSX, W_ * x + 9 * SSX, H_ * 0.9 + 9 * SSX], fill=c)
        for x, y in ((0.02, 0.2), (0.5, 0.03), (0.98, 0.2)):
            d.ellipse([W_ * x - 8 * SSX, H_ * y - 8 * SSX, W_ * x + 8 * SSX, H_ * y + 8 * SSX], fill=(255, 236, 150))
        _C[key] = _down(im)
    return _C[key]


def santa_hat(w=300, flip=False):
    key = ('santa', w, flip)
    if key not in _C:
        im, d = _ss(w * 1.35, w * 0.95)
        s = SSX
        red = (206, 34, 44)
        body = [(0.10, 0.72), (0.16, 0.42), (0.34, 0.14), (0.60, 0.05), (0.86, 0.16), (1.05, 0.44), (1.12, 0.62), (0.98, 0.50), (0.86, 0.40), (0.82, 0.55), (0.86, 0.74)]
        d.polygon([(x * w * s, y * w * s) for x, y in catmull(body, 10)], fill=red)
        d.polygon([(x * w * s, y * w * s) for x, y in [(0.60, 0.05), (0.86, 0.16), (1.05, 0.44), (1.12, 0.62), (0.98, 0.50), (0.86, 0.40), (0.74, 0.22)]], fill=dk(red, 0.78))
        d.ellipse([1.02 * w * s, 0.55 * w * s, 1.24 * w * s, 0.77 * w * s], fill=(255, 255, 255), outline=(215, 220, 230), width=3 * s)
        d.rounded_rectangle([0.02 * w * s, 0.66 * w * s, 0.96 * w * s, 0.86 * w * s], radius=0.1 * w * s, fill=(252, 252, 255), outline=(215, 220, 230), width=3 * s)
        sp = _down(im)
        _C[key] = sp.transpose(Image.FLIP_LEFT_RIGHT) if flip else sp
    return _C[key]


def hat_on(img, an, scale, flip=False, rot=0.0):
    """Santa hat on a person's head anchor."""
    w = int(290 * scale)
    sp = santa_hat(w, flip)
    x, y = an['head']
    off = sp.width / 2 - w * 0.49
    put(img, sp, x + (off if not flip else -off), y - 118 * scale, 1.0, rot)


# ------------------------------------------------------------ props
@lru_cache(maxsize=4)
def trash_can(w=420):
    h = w * 1.25
    im, d = _ss(w * 1.1, h)
    s = SSX
    W_, H_ = w * s, h * s
    ox = w * 0.05 * s
    c = (120, 132, 150)
    d.polygon([(ox + W_ * 0.05, H_ * 0.12), (ox + W_ * 0.95, H_ * 0.12), (ox + W_ * 0.84, H_), (ox + W_ * 0.16, H_)], fill=c)
    d.polygon([(ox + W_ * 0.05, H_ * 0.12), (ox + W_ * 0.28, H_ * 0.12), (ox + W_ * 0.34, H_), (ox + W_ * 0.16, H_)], fill=lt(c, 0.25))
    d.polygon([(ox + W_ * 0.78, H_ * 0.12), (ox + W_ * 0.95, H_ * 0.12), (ox + W_ * 0.84, H_), (ox + W_ * 0.72, H_)], fill=dk(c, 0.75))
    for k in range(6):
        x0 = ox + W_ * (0.17 + 0.13 * k)
        d.line([(x0, H_ * 0.24), (x0 + (W_ * 0.5 - (x0 - ox)) * 0.16, H_ * 0.94)], fill=dk(c, 0.62), width=5 * s)
    d.ellipse([ox, 0, ox + W_, H_ * 0.22], fill=lt(c, 0.2))
    d.ellipse([ox + W_ * 0.05, H_ * 0.03, ox + W_ * 0.95, H_ * 0.19], fill=(44, 48, 58))
    # crumpled wrapping paper sticking out
    for (x, y, r, cc) in ((0.28, 0.08, 0.13, (230, 80, 90)), (0.5, 0.05, 0.14, (90, 170, 120)), (0.72, 0.08, 0.12, (240, 200, 90))):
        cx_, cy_, rr = ox + W_ * x, H_ * y + 10, W_ * r
        pts = [(cx_ + math.cos(a) * rr * (1 + 0.18 * ((k * 7) % 3 - 1)), cy_ + math.sin(a) * rr * 0.75) for k, a in enumerate(np.linspace(0, 6.1, 9))]
        d.polygon(pts, fill=cc)
        d.line([pts[1], (cx_, cy_), pts[5]], fill=dk(cc, 0.75), width=4 * s)
    d.arc([ox, 0, ox + W_, H_ * 0.22], 0, 180, fill=lt(c, 0.35), width=10 * s)
    return _down(im)


@lru_cache(maxsize=4)
def outlet_sp(w=420):
    im, d = _ss(w, w * 1.25)
    s = SSX
    W_, H_ = w * s, w * 1.25 * s
    d.rounded_rectangle([0, 0, W_ - 1, H_ - 1], radius=W_ * 0.1, fill=(214, 210, 202))
    d.rounded_rectangle([W_ * 0.02, H_ * 0.01, W_ * 0.97, H_ * 0.97], radius=W_ * 0.1, fill=(250, 248, 242))
    for y in (0.28, 0.72):
        d.rounded_rectangle([W_ * 0.2, H_ * (y - 0.17), W_ * 0.8, H_ * (y + 0.17)], radius=W_ * 0.14, fill=(236, 232, 224), outline=(204, 198, 188), width=4 * s)
        d.rectangle([W_ * 0.36, H_ * (y - 0.09), W_ * 0.40, H_ * (y + 0.03)], fill=(60, 56, 56))
        d.rectangle([W_ * 0.60, H_ * (y - 0.09), W_ * 0.64, H_ * (y + 0.03)], fill=(60, 56, 56))
        d.ellipse([W_ * 0.46, H_ * (y + 0.06), W_ * 0.54, H_ * (y + 0.12)], fill=(60, 56, 56))
    d.ellipse([W_ * 0.47, H_ * 0.485, W_ * 0.53, H_ * 0.515], fill=(190, 186, 178))
    return _down(im)


@lru_cache(maxsize=4)
def plug_sp(w=250):
    """Green two-prong plug facing left (prongs on the left)."""
    im, d = _ss(w * 1.6, w * 0.9)
    s = SSX
    g = (34, 96, 58)
    for y in (0.30, 0.56):
        d.rectangle([0, w * y * s, w * 0.34 * s, w * (y + 0.05) * s], fill=(214, 190, 120))
        d.ellipse([w * 0.03 * s, w * (y + 0.005) * s, w * 0.07 * s, w * (y + 0.045) * s], fill=(120, 100, 60))
    d.rounded_rectangle([w * 0.32 * s, w * 0.1 * s, w * 1.02 * s, w * 0.78 * s], radius=w * 0.12 * s, fill=g)
    d.rounded_rectangle([w * 0.38 * s, w * 0.15 * s, w * 0.96 * s, w * 0.32 * s], radius=w * 0.08 * s, fill=lt(g, 0.22))
    d.polygon([(w * 1.0 * s, w * 0.24 * s), (w * 1.32 * s, w * 0.36 * s), (w * 1.32 * s, w * 0.52 * s), (w * 1.0 * s, w * 0.66 * s)], fill=dk(g, 0.8))
    d.rectangle([w * 1.3 * s, w * 0.395 * s, w * 1.6 * s, w * 0.485 * s], fill=dk(g, 0.9))
    for k in range(3):
        d.line([(w * (0.62 + 0.09 * k) * s, w * 0.42 * s), (w * (0.62 + 0.09 * k) * s, w * 0.70 * s)], fill=dk(g, 0.65), width=5 * s)
    return _down(im)


def socket_sp(w=170):
    """Empty lamp holder with green wire stubs, opening at the top."""
    key = ('socket', w)
    if key not in _C:
        im, d = _ss(w * 1.2, w * 1.5)
        s = SSX
        g = (30, 88, 54)
        W_ = w * s
        ox = w * 0.1 * s
        d.polygon([(ox, 0.1 * W_), (ox + W_, 0.1 * W_), (ox + W_ * 0.78, W_ * 1.32), (ox + W_ * 0.22, W_ * 1.32)], fill=g)
        d.polygon([(ox, 0.1 * W_), (ox + W_ * 0.3, 0.1 * W_), (ox + W_ * 0.4, W_ * 1.32), (ox + W_ * 0.22, W_ * 1.32)], fill=lt(g, 0.2))
        d.ellipse([ox, 0, ox + W_, W_ * 0.24], fill=lt(g, 0.12))
        d.ellipse([ox + W_ * 0.12, W_ * 0.05, ox + W_ * 0.88, W_ * 0.2], fill=(14, 30, 20))
        _C[key] = _down(im)
    return _C[key]


# ------------------------------------------------------------ Christmas tree
TREE_W, TREE_H = 900, 1360


def _tree_light_pts():
    pts = []
    tiers = [(0.16, 0.10, 5), (0.28, 0.17, 7), (0.41, 0.24, 9), (0.54, 0.31, 11), (0.67, 0.38, 13), (0.80, 0.44, 15)]
    k = 0
    for (y, hw, n) in tiers:
        for j in range(n):
            u = j / (n - 1)
            x = 0.5 - hw + 2 * hw * u
            yy = y + 0.045 * math.sin(u * math.pi) - 0.012 + 0.03 * (u - 0.5)
            pts.append((x * TREE_W, yy * TREE_H, LCOL[k % len(LCOL)]))
            k += 1
    return pts


@lru_cache(maxsize=2)
def tree_base():
    im, d = _ss(TREE_W, TREE_H)
    s = SSX
    W_, H_ = TREE_W * s, TREE_H * s
    d.rectangle([W_ * 0.45, H_ * 0.86, W_ * 0.55, H_ * 0.95], fill=(100, 66, 40))
    d.polygon([(W_ * 0.34, H_ * 0.93), (W_ * 0.66, H_ * 0.93), (W_ * 0.62, H_), (W_ * 0.38, H_)], fill=(150, 44, 50))
    d.polygon([(W_ * 0.34, H_ * 0.93), (W_ * 0.44, H_ * 0.93), (W_ * 0.45, H_), (W_ * 0.38, H_)], fill=(180, 66, 70))
    rng = np.random.default_rng(5)
    greens = [(18, 74, 52), (22, 88, 60), (28, 102, 68), (32, 114, 74), (38, 126, 80), (44, 138, 86)]
    tiers = [(0.62, 0.90, 0.48), (0.49, 0.77, 0.42), (0.36, 0.64, 0.35), (0.25, 0.51, 0.28), (0.15, 0.38, 0.21), (0.06, 0.26, 0.14)]
    for (y0, y1, hw), c in zip(tiers, greens):
        n = int(14 + hw * 26)
        edge = []
        for k in range(n + 1):
            u = k / n
            x = 0.5 - hw + 2 * hw * u
            yy = y1 - 0.05 * abs(u - 0.5) * 2 + (0.022 if k % 2 else 0) + rng.uniform(-0.004, 0.004)
            edge.append((x * W_, yy * H_))
        d.polygon([(0.5 * W_, (y0 - 0.02) * H_)] + edge, fill=c)
        d.polygon([(0.5 * W_, (y0 - 0.02) * H_)] + edge[: n // 2], fill=lt(c, 0.07))
        # needles
        for _ in range(int(260 * hw)):
            u = rng.uniform(0.04, 0.96)
            yy = rng.uniform(y0 + 0.05, y1 - 0.01)
            half = hw * (yy - y0 + 0.02) / (y1 - y0)
            x = 0.5 + (u - 0.5) * 2 * half * 0.93
            L = rng.uniform(10, 24) * s
            a = math.radians(rng.uniform(60, 120))
            d.line([(x * W_, yy * H_), (x * W_ + math.cos(a) * L, yy * H_ + math.sin(a) * L)], fill=lt(c, 0.16) if rng.random() < .5 else dk(c, 0.78), width=3 * s)
    # wire garlands
    lp = _tree_light_pts()
    i = 0
    for n in (5, 7, 9, 11, 13, 15):
        d.line([(x * s, y * s) for x, y, _ in lp[i:i + n]], fill=(12, 50, 34), width=4 * s, joint='curve')
        i += n
    # baubles
    for (x, y, r, c) in ((0.40, 0.36, 26, (214, 50, 60)), (0.60, 0.47, 30, (236, 190, 70)), (0.33, 0.60, 32, (90, 140, 220)), (0.55, 0.63, 30, (214, 50, 60)),
                         (0.70, 0.72, 34, (180, 90, 200)), (0.27, 0.75, 32, (236, 190, 70)), (0.48, 0.80, 34, (230, 230, 240)), (0.52, 0.26, 24, (230, 230, 240)),
                         (0.76, 0.85, 32, (214, 50, 60)), (0.20, 0.86, 30, (90, 140, 220))):
        X, Y, R = x * W_, y * H_, r * s
        d.rectangle([X - 5 * s, Y - R - 8 * s, X + 5 * s, Y - R + 4 * s], fill=(220, 200, 130))
        d.ellipse([X - R, Y - R, X + R, Y + R], fill=dk(c, 0.8))
        d.ellipse([X - R * 0.95, Y - R, X + R * 0.8, Y + R * 0.78], fill=c)
        d.ellipse([X - R * 0.5, Y - R * 0.6, X - R * 0.1, Y - R * 0.2], fill=lt(c, 0.7))
    # star
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = (62 if k % 2 == 0 else 28) * s
        pts.append((0.5 * W_ + math.cos(a) * r, 0.045 * H_ + math.sin(a) * r))
    d.polygon(pts, fill=(252, 214, 80))
    d.polygon([pts[0], pts[1], (0.5 * W_, 0.045 * H_), pts[9]], fill=(255, 236, 150))
    return _down(im)


@lru_cache(maxsize=4)
def tree_sprite(on=True, scale=1.0):
    im = Image.new('RGBA', (TREE_W + 200, TREE_H + 200), (0, 0, 0, 0))
    im.alpha_composite(tree_base(), (100, 100))
    lp = _tree_light_pts()
    d = ImageDraw.Draw(im)
    if on:
        for x, y, c in lp:
            glow_at(im, x + 100, y + 100, 92, lt(c, 0.15), 0.62)
        glow_at(im, TREE_W / 2 + 100, 0.045 * TREE_H + 100, 190, (255, 230, 130), 0.75)
    for x, y, c in lp:
        X, Y = x + 100, y + 100
        if on:
            d.ellipse([X - 13, Y - 15, X + 13, Y + 15], fill=lt(c, 0.45))
            d.ellipse([X - 7, Y - 9, X + 7, Y + 7], fill=(255, 255, 250))
        else:
            d.ellipse([X - 11, Y - 13, X + 11, Y + 13], fill=dk(c, 0.42))
            d.ellipse([X - 5, Y - 8, X - 1, Y - 3], fill=dk(c, 0.8))
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    return im


def put_tree(img, cx, floor, on=True, scale=1.0):
    sp = tree_sprite(bool(on), scale)
    paste_at(img, sp, int(cx - sp.width / 2), int(floor - sp.height + 100 * scale))


# ------------------------------------------------------------ rooms
@cached
def room_plate():
    """Cosy living room at night: fireplace with stockings, snowy window, garland, gifts."""
    im = Image.new('RGBA', (PW, PH), (58, 74, 98))
    d = ImageDraw.Draw(im)
    wall = (66, 86, 112)
    d.rectangle([0, 0, PW, 1640], fill=wall)
    for x in range(0, PW, 108):
        d.rectangle([x, 0, x + 54, 1640], fill=(72, 93, 120))
        for y in range(60, 1640, 150):
            d.polygon([(x + 27, y), (x + 39, y + 18), (x + 27, y + 36), (x + 15, y + 18)], fill=(84, 107, 136))
    d.rectangle([0, 0, PW, 70], fill=(232, 226, 214))
    d.rectangle([0, 70, PW, 88], fill=(196, 188, 174))
    # window with night snow
    d.rectangle([90, 300, 520, 960], fill=(236, 230, 218))
    d.rectangle([116, 326, 494, 934], fill=(26, 38, 74))
    d.ellipse([360, 380, 440, 460], fill=(250, 244, 214))
    d.ellipse([382, 372, 452, 442], fill=(26, 38, 74))
    d.polygon([(116, 800), (240, 730), (380, 790), (494, 740), (494, 934), (116, 934)], fill=(206, 220, 238))
    for (x, h) in ((170, 110), (430, 140)):
        d.polygon([(x - 44, 830), (x + 44, 830), (x, 830 - h)], fill=(40, 84, 74))
        d.polygon([(x - 20, 830 - h * 0.55), (x + 20, 830 - h * 0.55), (x, 830 - h)], fill=(232, 240, 250))
    rng = np.random.default_rng(3)
    for _ in range(46):
        x, y, r = rng.uniform(124, 486), rng.uniform(334, 926), rng.uniform(2, 5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(236, 242, 252))
    d.rectangle([298, 326, 312, 934], fill=(236, 230, 218))
    d.rectangle([116, 620, 494, 634], fill=(236, 230, 218))
    d.rectangle([66, 948, 544, 984], fill=(246, 242, 232))
    # curtains
    for (x0, x1) in ((40, 130), (480, 570)):
        d.polygon([(x0, 260), (x1, 260), (x1 - 10 if x0 < 200 else x1, 1010), (x0, 1010)], fill=(166, 48, 58))
        for k in range(3):
            xx = x0 + (x1 - x0) * (0.25 + 0.25 * k)
            d.line([(xx, 262), (xx, 1008)], fill=(136, 36, 46), width=8)
    d.rounded_rectangle([20, 240, 590, 268], 12, fill=(196, 160, 96))
    # fireplace
    bx0, bx1 = 690, 1250
    d.rectangle([bx0, 960, bx1, 1640], fill=(150, 78, 62))
    rng = np.random.default_rng(7)
    y = 964
    r = 0
    while y < 1640:
        x = bx0 - (r % 2) * 46
        while x < bx1:
            c = [(168, 90, 72), (156, 80, 64), (142, 70, 58), (176, 98, 78)][rng.integers(0, 4)]
            d.rectangle([max(bx0, x + 3), y + 3, min(bx1, x + 89), y + 37], fill=c)
            x += 92
        y += 40
        r += 1
    d.rounded_rectangle([800, 1220, 1140, 1640], 60, fill=(28, 20, 24))
    d.rectangle([800, 1400, 1140, 1640], fill=(28, 20, 24))
    d.rectangle([650, 910, 1290, 968], fill=(120, 74, 44))
    d.rectangle([650, 910, 1290, 926], fill=(156, 100, 62))
    # garland on the mantel
    for k in range(26):
        x = 660 + k * 25
        yy = 960 + 34 * abs(math.sin(k / 25 * math.pi * 3))
        d.ellipse([x - 26, yy - 20, x + 26, yy + 24], fill=(34, 98, 62) if k % 2 else (44, 116, 72))
    for k in range(9):
        x = 676 + k * 74
        d.ellipse([x - 12, 976, x + 12, 1000], fill=(220, 50, 58))
    # stockings
    for x, c in ((740, (206, 44, 54)), (850, (52, 128, 92)), (1090, (206, 44, 54)), (1196, (232, 184, 70))):
        d.rounded_rectangle([x - 28, 1010, x + 28, 1130], 12, fill=c)
        d.rounded_rectangle([x - 28, 1090, x + 62, 1146], 26, fill=c)
        d.rounded_rectangle([x - 36, 1000, x + 36, 1036], 14, fill=(248, 246, 242))
    # mantel decor
    d.rectangle([720, 800, 800, 910], fill=(200, 164, 92))
    d.rectangle([732, 812, 788, 898], fill=(238, 230, 210))
    for x, h in ((1060, 110), (1110, 150), (1160, 90)):
        d.rectangle([x - 16, 910 - h, x + 16, 910], fill=(246, 238, 220))
        d.ellipse([x - 9, 910 - h - 36, x + 9, 910 - h], fill=(255, 196, 80))
    d.ellipse([880, 660, 1040, 820], outline=(38, 104, 66), width=34)
    for k in range(10):
        a = k * 0.628
        d.ellipse([960 + math.cos(a) * 66 - 9, 740 + math.sin(a) * 66 - 9, 960 + math.cos(a) * 66 + 9, 740 + math.sin(a) * 66 + 9], fill=(220, 50, 58))
    d.rectangle([0, 1610, PW, 1650], fill=(232, 226, 214))
    wood_floor(d, 1650, (140, 92, 62))
    d.ellipse([60, 1790, 1236, 2260], fill=(150, 44, 52))
    d.ellipse([110, 1812, 1186, 2236], outline=(236, 206, 140), width=12)
    return finish_plate(im, 0.42, 21)


def fire(img, cx, base, t, s=1.0):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - 110 * s, base - 26 * s, cx + 110 * s, base], 12, fill=(92, 56, 36))
    for k in range(5):
        x = cx + (k - 2) * 42 * s
        for c, f in (((236, 84, 40), 1.0), ((250, 160, 50), 0.68), ((255, 230, 120), 0.38)):
            h = (150 - 24 * abs(k - 2)) * s * f * (1 + 0.16 * math.sin(t * 11 + k * 1.7))
            w = 34 * s * f
            sway = 12 * s * math.sin(t * 7 + k)
            d.polygon([(x - w, base - 18 * s), (x - w * 0.7, base - h * 0.5), (x + sway, base - h), (x + w * 0.7, base - h * 0.5), (x + w, base - 18 * s)], fill=c)


def gifts(img, x, floor, s=1.0):
    key = ('gifts', round(s, 2))
    if key not in _C:
        im, d = _ss(560 * s, 300 * s)
        q = SSX * s
        for (x0, y0, w, h, c, rb) in ((20, 90, 200, 210, (214, 52, 62), (250, 214, 110)), (200, 140, 180, 160, (60, 140, 100), (246, 246, 246)), (360, 60, 170, 240, (84, 124, 206), (250, 214, 110))):
            d.rectangle([x0 * q, y0 * q, (x0 + w) * q, (y0 + h) * q], fill=c)
            d.rectangle([(x0 + w * 0.72) * q, y0 * q, (x0 + w) * q, (y0 + h) * q], fill=dk(c, 0.82))
            d.rectangle([(x0 + w * 0.42) * q, y0 * q, (x0 + w * 0.58) * q, (y0 + h) * q], fill=rb)
            d.rectangle([(x0 - 6) * q, (y0 - 6) * q, (x0 + w + 6) * q, (y0 + 34) * q], fill=lt(c, 0.12))
            d.rectangle([(x0 + w * 0.42) * q, (y0 - 6) * q, (x0 + w * 0.58) * q, (y0 + 34) * q], fill=rb)
            for sx in (-1, 1):
                d.ellipse([(x0 + w / 2 + (sx * 34 - 32)) * q, (y0 - 48) * q, (x0 + w / 2 + (sx * 34 + 32)) * q, (y0 + 2) * q], outline=rb, width=int(12 * q))
        _C[key] = _down(im)
    sp = _C[key]
    paste_at(img, sp, int(x - sp.width / 2), int(floor - sp.height))


def night(img, a=0.5):
    """Dark blue wash for 'lights off'."""
    if a <= 0:
        return
    key = ('night', round(a, 2))
    if key not in _C:
        _C[key] = Image.new('RGBA', (PW, PH), (8, 12, 40, int(255 * a)))
    img.alpha_composite(_C[key])


@lru_cache(maxsize=4)
def warm_wash(cx=CX, cy=1000, r=1300, a=0.34):
    g = radial(PW // 4, PH // 4, cx / 4, cy / 4, r / 4, 1.5) * a
    arr = np.dstack([np.full_like(g, 255), np.full_like(g, 214), np.full_like(g, 130), np.clip(g, 0, 1) * 255]).astype(np.uint8)
    return Image.fromarray(arr, 'RGBA').resize((PW, PH), Image.BILINEAR)


@cached
def house_plate():
    """Snowy street at night with a decorated house."""
    arr = vgrad(PW, PH, [(0, '#0B1338'), (0.55, '#26376F'), (1, '#33467F')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(9)
    for _ in range(90):
        x, y, r = rng.uniform(0, PW), rng.uniform(0, 1000), rng.uniform(1, 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 236, 255))
    for x, h in ((60, 420), (1240, 480), (1130, 330)):
        d.polygon([(x - 150, 1560), (x + 150, 1560), (x, 1560 - h)], fill=(20, 52, 58))
        d.polygon([(x - 70, 1560 - h * 0.55), (x + 70, 1560 - h * 0.55), (x, 1560 - h)], fill=(200, 214, 236))
    # house
    d.rectangle([240, 980, 1056, 1600], fill=(140, 74, 66))
    for y in range(990, 1600, 34):
        d.line([(240, y), (1056, y)], fill=(120, 62, 56), width=4)
    d.polygon([(170, 1000), (1126, 1000), (648, 600)], fill=(74, 60, 74))
    d.polygon([(170, 1000), (1126, 1000), (648, 600), (648, 560), (1180, 1006), (1160, 1026), (136, 1026), (116, 1006), (648, 560)], fill=(236, 242, 252))
    d.rectangle([860, 640, 950, 840], fill=(120, 64, 58))
    d.rectangle([846, 616, 964, 650], fill=(236, 242, 252))
    for x in (320, 800):
        d.rectangle([x, 1110, x + 176, 1330], fill=(240, 234, 222))
        d.rectangle([x + 14, 1124, x + 162, 1316], fill=(255, 214, 120))
        d.rectangle([x + 82, 1124, x + 94, 1316], fill=(240, 234, 222))
        d.rectangle([x + 14, 1214, x + 162, 1226], fill=(240, 234, 222))
        d.rectangle([x - 14, 1326, x + 190, 1350], fill=(244, 248, 255))
    d.rounded_rectangle([568, 1190, 728, 1600], 40, fill=(56, 110, 84))
    d.ellipse([594, 1236, 702, 1344], outline=(30, 74, 48), width=26)
    d.ellipse([636, 1328, 660, 1352], fill=(220, 50, 58))
    d.ellipse([700, 1430, 716, 1446], fill=(240, 210, 120))
    d.ellipse([-300, 1500, 900, 2300], fill=(214, 226, 244))
    d.ellipse([400, 1520, 1700, 2400], fill=(226, 236, 250))
    d.rectangle([0, 1760, PW, PH], fill=(226, 236, 250))
    d.polygon([(590, 1600), (706, 1600), (840, PH), (456, PH)], fill=(180, 192, 214))
    # snowman
    for (y, r) in ((1700, 120), (1540, 86), (1424, 62)):
        d.ellipse([1170 - r, y - r, 1170 + r, y + r], fill=(250, 252, 255), outline=(200, 212, 232), width=4)
    d.ellipse([1148, 1404, 1160, 1416], fill=INK)
    d.ellipse([1180, 1404, 1192, 1416], fill=INK)
    d.polygon([(1170, 1424), (1170, 1440), (1120, 1436)], fill=(244, 140, 50))
    d.rounded_rectangle([1114, 1470, 1226, 1496], 12, fill=(206, 44, 54))
    d.rectangle([1130, 1340, 1210, 1376], fill=(40, 40, 52))
    d.rectangle([1110, 1370, 1230, 1382], fill=(40, 40, 52))
    return finish_plate(im, 0.35, 31)


def _house_pts():
    pts = []
    k = 0
    for (p, q, n) in (((130, 1018), (648, 584), 13), ((648, 584), (1166, 1018), 13), ((250, 1050), (250, 1580), 9), ((1046, 1050), (1046, 1580), 9), ((556, 1180), (740, 1180), 5)):
        for j in range(n):
            u = j / (n - 1)
            pts.append((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, LCOL[k % len(LCOL)]))
            k += 1
    return pts


@lru_cache(maxsize=2)
def house_lights(on=True):
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    pts = _house_pts()
    if on:
        for x, y, c in pts:
            glow_at(im, x, y, 110, lt(c, 0.1), 0.6)
    d = ImageDraw.Draw(im)
    for x, y, c in pts:
        if on:
            d.ellipse([x - 16, y - 19, x + 16, y + 19], fill=lt(c, 0.4))
            d.ellipse([x - 8, y - 11, x + 8, y + 8], fill=(255, 255, 250))
        else:
            d.ellipse([x - 13, y - 16, x + 13, y + 16], fill=dk(c, 0.35))
    return im


@cached
def wallclose_plate():
    """Close-up of the wall by the baseboard (for the plug shots)."""
    im = Image.new('RGBA', (PW, PH), (72, 93, 120))
    d = ImageDraw.Draw(im)
    for x in range(-60, PW, 300):
        d.rectangle([x, 0, x + 150, 1760], fill=(80, 103, 131))
        for y in range(80, 1760, 400):
            d.polygon([(x + 75, y), (x + 108, y + 50), (x + 75, y + 100), (x + 42, y + 50)], fill=(94, 119, 149))
    d.rectangle([0, 1760, PW, 1960], fill=(236, 230, 218))
    d.rectangle([0, 1760, PW, 1784], fill=(250, 246, 238))
    d.rectangle([0, 1930, PW, 1960], fill=(196, 188, 174))
    d.rectangle([0, 1960, PW, PH], fill=(120, 78, 52))
    return finish_plate(im, 0.42, 22)


@cached
def bokeh_plate(c0='#12163A', c1='#3A1B3F', seed=4):
    """Dark, out-of-focus Christmas lights."""
    arr = vgrad(PW, PH, [(0, c0), (1, c1)])
    im = to_img(arr).convert('RGBA')
    rng = np.random.default_rng(seed)
    lay = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for k in range(46):
        x, y, r = rng.uniform(-40, PW + 40), rng.uniform(-40, PH + 40), rng.uniform(34, 92)
        c = LCOL[rng.integers(0, len(LCOL))]
        a = int(rng.uniform(50, 130))
        tmp = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        dd = ImageDraw.Draw(tmp)
        dd.ellipse([x - r, y - r, x + r, y + r], fill=c + (a,), outline=lt(c, 0.4) + (min(255, a + 50),), width=5)
        lay.alpha_composite(tmp)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    return finish_plate(im, 0.45, 23)


@cached
def stage_metal_plate():
    arr = vgrad(PW, PH, [(0, '#16060C'), (0.6, '#4A0E16'), (1, '#14060A')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    # truss + amps
    d.rectangle([0, 230, PW, 260], fill=(70, 66, 76))
    d.rectangle([0, 340, PW, 370], fill=(70, 66, 76))
    for x in range(0, PW, 110):
        d.line([(x, 260), (x + 55, 340), (x + 110, 260)], fill=(70, 66, 76), width=12)
    for x0 in (20, 980):
        for k in range(4):
            y0 = 900 + k * 220
            d.rounded_rectangle([x0, y0, x0 + 296, y0 + 210], 16, fill=(26, 24, 30), outline=(60, 56, 66), width=6)
            for sx in (0.28, 0.72):
                for sy in (0.32, 0.74):
                    X, Y = x0 + 296 * sx, y0 + 210 * sy
                    d.ellipse([X - 40, Y - 40, X + 40, Y + 40], fill=(44, 40, 50), outline=(78, 72, 86), width=5)
    d.rectangle([0, 1790, PW, 1840], fill=(90, 84, 96))
    d.rectangle([0, 1840, PW, PH], fill=(24, 14, 18))
    arr = to_arr(im)
    for sx, col in ((330, (1.0, .25, .2)), (650, (1.0, .7, .3)), (980, (1.0, .25, .2))):
        beam = np.zeros((PH, PW), np.uint8)
        b = Image.fromarray(beam)
        ImageDraw.Draw(b).polygon([(sx - 20, 370), (sx + 20, 370), (sx + 260, 1800), (sx - 260, 1800)], fill=255)
        b = np.asarray(b.filter(ImageFilter.GaussianBlur(26)), np.float32) / 255 * 0.20
        arr = arr + b[..., None] * np.array(col, np.float32)
    return finish_plate(to_img(np.clip(arr, 0, 1)), 0.4, 33)


# ------------------------------------------------------------ inside the bulb
IN_POST = (520, 800)       # contact point
IN_BASE = (880, 1500)


@cached
def inside_plate():
    """Huge view inside the glass: dark room bokeh behind, curved glass, plastic base at the bottom."""
    bk = bokeh_plate('#101538', '#2C1838', 8).copy()
    im = bk.filter(ImageFilter.GaussianBlur(6))
    glass = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(glass)
    pts = _glass_pts(70, PW - 70, 130, 1990, 80)
    d.polygon(pts, fill=(190, 216, 236, 46))
    m = Image.new('L', (PW, PH), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    ma = np.asarray(m, np.float32) / 255
    inner = np.asarray(m.filter(ImageFilter.GaussianBlur(60)), np.float32) / 255
    rim = np.clip(ma - inner, 0, 1) * 1.5
    rimc = np.dstack([np.full_like(rim, 200), np.full_like(rim, 226), np.full_like(rim, 250), np.clip(rim, 0, 0.8) * 255]).astype(np.uint8)
    glass.alpha_composite(Image.fromarray(rimc, 'RGBA'))
    # red tip
    yy = np.arange(PH)[:, None]
    k = np.clip((560 + 14 * np.sin(np.arange(PW)[None, :] / 90) - yy) / 10, 0, 1) * ma
    tip = np.dstack([np.full((PH, PW), 214), np.full((PH, PW), 26), np.full((PH, PW), 40), k * 235]).astype(np.uint8)
    glass.alpha_composite(Image.fromarray(tip, 'RGBA'))
    d = ImageDraw.Draw(glass)
    d.line(pts + [pts[0], pts[1]], fill=(214, 232, 248, 255), width=9, joint='curve')
    hl = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    dd = ImageDraw.Draw(hl)
    dd.rounded_rectangle([170, 640, 214, 1300], 22, fill=(255, 255, 255, 150))
    dd.rounded_rectangle([1096, 700, 1118, 1150], 11, fill=(255, 255, 255, 90))
    glass.alpha_composite(hl.filter(ImageFilter.GaussianBlur(3)))
    im.alpha_composite(glass)
    d = ImageDraw.Draw(im)
    g = (34, 98, 60)
    d.polygon([(40, 1700), (PW - 40, 1700), (PW - 160, PH), (160, PH)], fill=g)
    d.polygon([(40, 1700), (330, 1700), (400, PH), (160, PH)], fill=lt(g, 0.14))
    d.rounded_rectangle([0, 1670, PW, 1760], 40, fill=lt(g, 0.1), outline=dk(g, 0.6), width=6)
    for k in range(4):
        d.line([(60 + 14 * k, 1840 + 100 * k), (PW - 60 - 14 * k, 1840 + 100 * k)], fill=dk(g, 0.65), width=12)
    return finish_plate(im, 0.3, 35)


def strip_pts(bend, lean=0.0):
    """bend 0 = touching the post, 1 = bent well away."""
    tip = (IN_POST[0] + 60 + 250 * bend + lean, IN_POST[1] + 6 + 70 * bend)
    ctl = (IN_BASE[0] - 40 + 60 * bend, 1040 + 30 * bend)
    return bez(IN_BASE, ctl, tip, 26)


def draw_inside(img, t, bend=0.0, heat=0.0, cold=0.0, on=True, face='happy', look=(0, 0), talk=False, label=False):
    """The working parts: left lead + filament + post, and the two-metal strip with a face."""
    d = ImageDraw.Draw(img)
    steel, dark = (176, 184, 198), (110, 116, 130)
    L = (300, 1690)
    fil_y = 690
    # filament glow
    if on:
        glow_at(img, 420, fil_y, 420, (255, 200, 90), 0.75)
        glow_at(img, 420, fil_y, 180, (255, 246, 200), 0.9)
    d = ImageDraw.Draw(img)
    thick(d, [L, (300, fil_y + 20)], 24, dark)
    thick(d, [(294, L[1]), (294, fil_y + 20)], 10, steel)
    thick(d, [(IN_POST[0], 1690), (IN_POST[0], fil_y + 20)], 24, dark)
    thick(d, [(IN_POST[0] - 6, 1690), (IN_POST[0] - 6, fil_y + 20)], 10, steel)
    d.ellipse([IN_POST[0] - 8, IN_POST[1] - 28, IN_POST[0] + 44, IN_POST[1] + 28], fill=(224, 196, 120), outline=(150, 120, 60), width=5)
    # coil
    n = 60
    pts = [(300 + 220 * k / n, fil_y + math.sin(k / n * math.pi * 11) * 26 - 34 * math.sin(k / n * math.pi)) for k in range(n + 1)]
    d.line(pts, fill=(255, 244, 190) if on else (96, 84, 88), width=13, joint='curve')
    if on:
        d.line(pts, fill=(255, 255, 240), width=5, joint='curve')
    # strip holder
    d.rounded_rectangle([IN_BASE[0] - 60, IN_BASE[1] - 10, IN_BASE[0] + 60, 1700], 16, fill=(90, 96, 110), outline=(60, 64, 76), width=5)
    lean = 7 * math.sin(t * 44) * cold
    sp = strip_pts(bend, lean)
    if heat > 0:
        gx, gy = sp[-6]
        glow_at(img, gx, gy + 60, 380, (255, 96, 40), 0.62 * heat)
        d = ImageDraw.Draw(img)
    if cold > 0:
        gx, gy = sp[-6]
        glow_at(img, gx, gy + 60, 380, (120, 200, 255), 0.5 * cold)
        d = ImageDraw.Draw(img)
    cop = mix(mix((214, 128, 72), (255, 92, 40), heat), (120, 190, 240), cold * 0.75)
    stl = mix(mix((190, 198, 212), (255, 170, 90), heat), (206, 234, 255), cold * 0.75)
    # two layers side by side
    nx = []
    for k in range(len(sp)):
        a, b = sp[max(0, k - 1)], sp[min(len(sp) - 1, k + 1)]
        L_ = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx.append((-(b[1] - a[1]) / L_, (b[0] - a[0]) / L_))
    left = [(x + n_[0] * 24, y + n_[1] * 24) for (x, y), n_ in zip(sp, nx)]
    right = [(x - n_[0] * 24, y - n_[1] * 24) for (x, y), n_ in zip(sp, nx)]
    thick(d, sp, 108, INK)
    thick(d, left, 48, cop)
    thick(d, right, 48, stl)
    # face near the tip
    fx, fy = sp[-7]
    r = 62
    d.ellipse([fx - r * 1.32, fy - r * 1.2, fx + r * 1.32, fy + r * 1.3], fill=mix(stl, (255, 255, 255), 0.2), outline=INK, width=7)
    obj_face(d, fx, fy - 12, 21, face, look, talk, cheeks=False)
    if on:
        # moving charges
        path = [(IN_BASE[0], 1690)] + sp + [(IN_POST[0], IN_POST[1]), (IN_POST[0], fil_y + 20)] + pts[::-6] + [(300, fil_y + 20), L]
        seg = [0]
        for a, b in zip(path, path[1:]):
            seg.append(seg[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        for k in range(12):
            q = (t * 900 + k * seg[-1] / 12) % seg[-1]
            i = max(j for j in range(len(seg)) if seg[j] <= q)
            i = min(i, len(path) - 2)
            v = (q - seg[i]) / max(1e-6, seg[i + 1] - seg[i])
            x, y = path[i][0] + (path[i + 1][0] - path[i][0]) * v, path[i][1] + (path[i + 1][1] - path[i][1]) * v
            bolt(d, x, y, 46, (255, 232, 70))
    return sp


# ------------------------------------------------------------ little electricity guy
def spark_guy(img, x, y, t, s=1.0, expr='happy', run=True):
    im = Image.new('RGBA', (int(300 * s), int(340 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    q = s
    cx = 150 * q
    ph = t * 22
    for sx in (-1, 1):
        a = math.sin(ph + (0 if sx > 0 else math.pi)) * (0.9 if run else 0.1)
        x1, y1 = cx + math.sin(a) * 60 * q, 230 * q + math.cos(a) * 60 * q
        d.line([(cx, 230 * q), (x1, y1)], fill=INK, width=int(14 * q))
        d.ellipse([x1 - 10 * q, y1 - 12 * q, x1 + 30 * q, y1 + 12 * q], fill=(214, 60, 60))
        b = math.sin(ph + (math.pi if sx > 0 else 0)) * (0.9 if run else 0.2)
        d.line([(cx + sx * 40 * q, 150 * q), (cx + sx * 40 * q + math.sin(b) * 62 * q, 170 * q + math.cos(b) * 34 * q)], fill=INK, width=int(12 * q))
    pts = [(0.30, 0.02), (0.80, 0.02), (0.60, 0.36), (0.88, 0.36), (0.32, 1.0), (0.44, 0.56), (0.14, 0.56)]
    P_ = [(20 * q + x_ * 260 * q, 10 * q + y_ * 250 * q) for x_, y_ in pts]
    d.polygon(P_, fill=(255, 224, 60))
    d.line(P_ + [P_[0]], fill=INK, width=int(9 * q), joint='curve')
    obj_face(d, 148 * q, 92 * q, 19 * q, expr, (0.6, 0))
    put(img, im, x, y - 170 * s)

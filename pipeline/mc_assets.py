"""Artwork for: Why Do Some Old Teacups Have a Secret Shelf? (mustache cups). Original art, no logos."""
import math
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX, plate_img
from scenes import finish_plate, dk, lt, put, floor_shadow, P, person, PRESETS, cached, paste_person
from kk_assets import Ov, outlined, pop_text, rays_plate, confetti
from polish import shade, shade_np, lit, drop, dof, light_shafts, halftone, over
from xb_assets import INK, u_, mix, bez, obj_face, glow_at
from jn_assets import floorboards, frame, _planks, bump, sm, memo
import mc_cup

S_ = math.sin
TEAL = (92, 190, 196)
GIRL = dict(PRESETS['girl'], top=(250, 190, 60), bottom=(70, 104, 170), hair_color=(96, 54, 36))
BOY = dict(PRESETS['boy'], hat=None, top=(226, 84, 84), hair='messy', hair_color=(52, 38, 34), skin='medium', bottom=(66, 72, 96))
KIDC = dict(PRESETS['kid'], child=False, top=(120, 110, 220), skin='dark')
GENT1 = dict(skin='light', hair='side', hair_color=(74, 44, 30), top=(92, 70, 140), bottom=(64, 60, 76), tie=(246, 196, 84))
GENT2 = dict(skin='brown', hair='short', hair_color=(34, 26, 24), top=(122, 52, 62), bottom=(58, 52, 60), tie=(236, 190, 84))
GENT3 = dict(skin='tan', hair='side', hair_color=(170, 92, 40), top=(62, 104, 82), bottom=(70, 62, 58), tie=(230, 220, 200))
BARB = dict(skin='tan', hair='side', hair_color=(60, 40, 32), top=(250, 250, 248), bottom=(60, 62, 84), apron=(96, 160, 200))
LADY = dict(skin='light', hair='bun', hair_color=(150, 72, 40), top=(196, 88, 140), bottom=(80, 70, 90), dress=True)
POTTER = dict(skin='light', hair='messy', hair_color=(120, 72, 44), top=(232, 220, 196), bottom=(80, 70, 66), apron=(150, 98, 66))
SOLD1 = dict(skin='light', hair='short', hair_color=(90, 52, 32), top=(208, 42, 44), bottom=(34, 38, 60), buttons=(246, 202, 90))
SOLD2 = dict(SOLD1, skin='brown', hair_color=(36, 28, 26))
SOLD3 = dict(SOLD1, skin='tan', hair_color=(176, 100, 44))
SARGE = dict(SOLD1, skin='tan', hair_color=(60, 40, 32))
SMOOTH = dict(skin='light', hair='side', hair_color=(80, 50, 34), top=(240, 226, 196), bottom=(96, 90, 104), tie=(80, 130, 190))


def cup(size=900, **kw):
    kw.setdefault('body', TEAL)
    return mc_cup.render(size, **kw)


def cup_pt(x, y, z, size, elev, cx, cy, zoom=1.0, c0=.42):
    """Screen position of a cup-space point for a sprite of that size centred at (cx, cy)."""
    e = math.radians(elev)
    p = np.array([x, y - c0, z])
    u, v = p[0], p[1] * math.cos(e) - p[2] * S_(e)
    dep = 7.0 - (p[1] * S_(e) + p[2] * math.cos(e))
    k = size / 2 / (1.42 / zoom) * 7.0 / dep
    return cx + u * k, cy - v * k


def cupat(img, cx, cy, size, elev=42, sh=True, s=1.0, rot=0, flip=False, **kw):
    sp = cup(size, elev=elev, **kw)
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    if sh:
        cup_shadow(img, cx + size * .03, cy + size * (.05 + .10 * (elev < 60)), size * .92 * s)
    if s != 1.0:
        sp = sp.resize((max(2, int(sp.width * s)), max(2, int(sp.height * s))), Image.BILINEAR)
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    drop(img, sp, cx - sp.width / 2, cy - sp.height / 2, None)
    return lambda x, y, z: cup_pt(x, y, z, size * s, elev, cx, cy)


# ------------------------------------------------------------------ the mustache
def _cr(pts, n=14):
    p = [pts[0]] + list(pts) + [pts[-1]]
    o = []
    for i in range(1, len(p) - 2):
        a, b, c, e = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(o + [pts[-1]])


UP = np.array([(0, .01), (.13, .045), (.27, .045), (.40, -.005), (.485, -.095), (.475, -.19), (.40, -.215), (.365, -.155), (.395, -.12)])
MIDL = np.array([(0, .01), (.11, .035), (.22, .055), (.32, .055), (.40, .035), (.45, .005), (.48, -.03), (.49, -.05), (.495, -.065)])
DOWN = np.array([(0, .02), (.10, .05), (.19, .11), (.245, .20), (.27, .30), (.28, .40), (.283, .49), (.284, .56), (.284, .61)])
WD = np.array([.040, .080, .078, .058, .038, .026, .019, .013, .008])


def _side(curl):
    if curl >= .5:
        k = (curl - .5) * 2
        return MIDL + (UP - MIDL) * k
    return DOWN + (MIDL - DOWN) * (curl * 2)


@lru_cache(maxsize=160)
def _stache(w, curl, col, wet):
    """w = full width in px at curl 1. Returns sprite; the root (under the nose) is at (0.5, 0.36) of the sprite."""
    ss = 2
    n = int(w * 1.24) * ss
    out = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    W_ = w * ss
    c0, r0 = n / 2, n * .36
    ctr = _cr(_side(curl / 20))
    m = len(ctr)
    wd = _cr(np.stack([WD * (1 + .10 * wet), WD], 1))[:, 0]
    g = np.gradient(ctr, axis=0)
    nn = np.stack([-g[:, 1], g[:, 0]], 1) / np.maximum(np.hypot(g[:, 0], g[:, 1]), 1e-6)[:, None]
    rng = np.random.default_rng(5)
    for s in (-1, 1):
        lay = Image.new('RGBA', (n, n), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        X = lambda q: (c0 + s * q[0] * W_, r0 + q[1] * W_)
        for k in range(0, m, 2):
            x, y = X(ctr[k])
            r = wd[k] * W_
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        a = shade_np(np.array(lay), w * .075 * ss, .52, .42, .04)
        rgb = np.ascontiguousarray(a[..., :3])
        for j in range(46):                   # hair strands follow the shape
            off = rng.uniform(-.92, .92)
            k0, k1 = sorted(rng.integers(0, m, 2))
            k1 = min(m, max(k1, k0 + 26))
            wob = rng.uniform(-.1, .1)
            pp = [X(ctr[k] + nn[k] * wd[k] * (off + wob * (k - k0) / 30)) for k in range(k0, k1)]
            cc = lt(col, rng.uniform(.10, .36)) if j % 2 else dk(col, rng.uniform(.45, .75))
            cv2.polylines(rgb, [(np.array(pp) * 8).astype(np.int32)], False, cc, max(1, int(W_ * .0045)), cv2.LINE_AA, 3)
        pp = [X(ctr[k] + nn[k] * wd[k] * -.42) for k in range(int(m * .14), int(m * (.50 if curl > 9 else .36)))]      # waxy shine
        gl = np.zeros(rgb.shape[:2], np.uint8)
        cv2.polylines(gl, [(np.array(pp) * 8).astype(np.int32)], False, 255, max(2, int(W_ * .020)), cv2.LINE_AA, 3)
        gl = cv2.GaussianBlur(gl, (0, 0), W_ * .007).astype(np.float32)[..., None] / 255 * (.75 if curl > 9 else .45)
        rgb = (rgb + (np.array([255, 244, 226]) - rgb) * gl).astype(np.uint8)
        out.alpha_composite(Image.fromarray(np.dstack([rgb, a[..., 3]]), 'RGBA'))
    return out.resize((n // ss, n // ss), Image.LANCZOS)


def stache(w, curl=1.0, col=(74, 44, 30), wet=0, face=None, look=(0, 0), talk=False):
    im = _stache(int(w), int(round(max(0, min(1.0, curl)) * 20)), tuple(col), wet)
    if face:
        im = im.copy()
        obj_face(ImageDraw.Draw(im), im.width / 2, im.height * .36 - w * .015, w * .058, face, look, talk, cheeks=False)
    return im


def put_stache(img, x, y, w, curl=1.0, rot=0, s=1.0, shadow=(4, 9, 7, .45), **kw):
    """Root of the mustache at (x, y)."""
    sp = stache(w, curl, **kw)
    if s != 1.0:
        sp = sp.resize((max(2, int(sp.width * s)), max(2, int(sp.height * s))), Image.BILINEAR)
    dy = sp.height * .14
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    a = math.radians(rot)
    drop(img, sp, x + dy * S_(a) - sp.width / 2, y + dy * math.cos(a) - sp.height / 2, shadow)


# ------------------------------------------------------------------ hats
@lru_cache(maxsize=40)
def hat(kind, w):
    """w = head width it sits on. Bottom centre of the sprite = brim line."""
    im = Image.new('RGBA', (int(w * 1.7), int(w * 1.9)), (0, 0, 0, 0))
    c, b = im.width / 2, im.height - w * .12
    if kind in ('top', 'topg'):
        col = (52, 46, 66) if kind == 'top' else (110, 112, 128)
        lit(im, lambda d: d.polygon([(c - w * .46, b - w * .84), (c + w * .46, b - w * .84), (c + w * .40, b), (c - w * .40, b)], fill=col), w * .2, None, light=.5)
        lit(im, lambda d: d.ellipse([c - w * .46, b - w * .90, c + w * .46, b - w * .78], fill=lt(col, .16)), w * .04, None)
        lit(im, lambda d: d.polygon([(c - w * .423, b - w * .24), (c + w * .423, b - w * .24), (c + w * .405, b), (c - w * .405, b)], fill=(170, 46, 60) if kind == 'top' else (50, 50, 66)), w * .15, None, light=.5)
        lit(im, lambda d: d.ellipse([c - w * .72, b - w * .09, c + w * .72, b + w * .10], fill=col), w * .07, (0, 7, 7, .5), light=.5)
    elif kind == 'bowler':
        col = (92, 62, 48)
        lit(im, lambda d: d.pieslice([c - w * .50, b - w * .62, c + w * .50, b + w * .62], 180, 360, fill=col), w * .2, None, light=.45)
        lit(im, lambda d: d.rectangle([c - w * .50, b - w * .16, c + w * .50, b], fill=(52, 36, 32)), w * .15, None)
        lit(im, lambda d: d.ellipse([c - w * .70, b - w * .09, c + w * .70, b + w * .10], fill=col), w * .07, (0, 7, 7, .5), light=.5)
    elif kind == 'bear':
        lit(im, lambda d: d.rounded_rectangle([c - w * .60, b - w * 1.42, c + w * .60, b + w * .06], w * .46, fill=(34, 32, 42)), w * .34, None, light=.42)
        a = np.array(im)
        rng = np.random.default_rng(3)
        rgb = np.ascontiguousarray(a[..., :3])
        for _ in range(900):
            x, y = c + rng.uniform(-.6, .6) * w, b - rng.uniform(0, 1.42) * w
            l = w * rng.uniform(.05, .13)
            v = int(rng.uniform(26, 96) * (1.1 - .5 * (x - c + w * .6) / (1.2 * w)))
            cv2.line(rgb, (int(x), int(y)), (int(x + (x - c) * .10 + rng.uniform(-3, 3)), int(y + l)), (v, v, v + 10), 1, cv2.LINE_AA)
        a[..., :3] = rgb
        im = Image.fromarray(a, 'RGBA')
    elif kind == 'boater':
        col = (240, 212, 140)
        lit(im, lambda d: d.rounded_rectangle([c - w * .46, b - w * .34, c + w * .46, b], w * .04, fill=col), w * .1, None)
        lit(im, lambda d: d.rectangle([c - w * .46, b - w * .17, c + w * .46, b - w * .02], fill=(60, 90, 160)), w * .1, None)
        lit(im, lambda d: d.ellipse([c - w * .76, b - w * .08, c + w * .76, b + w * .10], fill=col), w * .07, (0, 7, 7, .5))
    return im


HATY = {'top': -.62, 'topg': -.62, 'bowler': -.56, 'bear': -.52, 'boater': -.62}


def gent(img, look, x, floor, t, scale=1.0, hatk=None, curl=1.0, mw=250, col=None, st=True, face=None, mdy=0, tilt=0, **kw):
    an = P(img, look, x, floor, t, scale=scale, **kw)
    hx, hy = an['head']
    if st:
        put_stache(img, hx, hy + (50 + mdy) * scale, int(mw * scale), curl, col=col or dk(look['hair_color'], .95), face=face)
    if hatk:
        w = int(270 * scale)
        sp = hat(hatk, w)
        dr = sp
        y = hy + HATY[hatk] * w + w * .12
        drop(img, dr, hx - sp.width / 2, y + w * .12 - sp.height + w * .05, (0, int(9 * scale), 9, .45))
    if hatk == 'bear':        # chin strap
        s = 135 * scale
        lit(img, lambda d: d.arc([hx - s * .86, hy - s * .9, hx + s * .86, hy + s * 1.06], 18, 162, fill=(240, 196, 84), width=max(4, int(s * .085))), 5, (0, 4, 4, .4), light=.6)
        if st:
            put_stache(img, hx, hy + (50 + mdy) * scale, int(mw * scale), curl, col=col or dk(look['hair_color'], .95), face=face)
    return an


_B = {}


def bust(who, scale=2.1, **kw):
    """Cropped giant head-and-shoulders sprite (no mustache). Returns sprite, head centre."""
    from cartoon import _person
    k = (tuple(sorted((a, str(b)) for a, b in who.items())), scale, tuple(sorted(kw.items())))
    if k not in _B:
        spr, anc = person(**who, scale=scale, **kw)
        hx, hy = anc['head']
        y1 = int(hy + 560 * scale)
        sp = spr.crop((0, int(max(0, hy - 260 * scale)), spr.width, min(spr.height, y1)))
        _B[k] = (sp.copy(), (hx, hy - int(max(0, hy - 260 * scale))))
        _person.cache_clear()
    return _B[k]


def big_gent(img, who, x, y, t, curl=1.0, scale=2.1, hatk=None, mw=290, st=True, col=None, face=None, sway=1.0, mrot=0, wet=0, mdx=0, mdy=0, **kw):
    """Face close-up: head centre at (x, y)."""
    kw['look'] = round(kw.get('look', 0) * 2) / 2
    kw.setdefault('blink', (t % 2.3) < .09)
    sp, (hx, hy) = bust(who, scale, **kw)
    x += 5 * S_(t * 3.1) * sway
    y += 6 * S_(t * 4.3) * sway
    drop(img, sp, x - hx, y - hy, (14, 20, 20, .45))
    if st:
        put_stache(img, x + mdx, y + 48 * scale + mdy, int(mw * scale), curl, mrot, col=col or dk(who['hair_color'], .95), face=face, wet=wet, shadow=(6, 16, 12, .45))
    if hatk:
        w = int(270 * scale)
        h = hat(hatk, w)
        drop(img, h, x - h.width / 2, y + HATY[hatk] * w + w * .29 - h.height, (0, 20, 18, .45))
    return x, y


def arm_to(img, sx, sy, hx, hy, s, sleeve, skin, bend=60, side=1):
    """Custom arm drawn in front of the body: shoulder -> elbow -> hand."""
    mx, my = (sx + hx) / 2 + side * bend * s, (sy + hy) / 2 + abs(bend) * s
    lit(img, lambda d: [d.line([(mx, my), (hx, hy)], fill=skin, width=int(50 * s))], 25 * s, (5, 10, 8, .4))
    lit(img, lambda d: [d.line([(sx, sy), (mx, my)], fill=sleeve, width=int(70 * s)), d.ellipse([mx - 35 * s, my - 35 * s, mx + 35 * s, my + 35 * s], fill=sleeve), d.ellipse([sx - 35 * s, sy - 35 * s, sx + 35 * s, sy + 35 * s], fill=sleeve), d.line([(mx, my), (mx + (hx - mx) * .45, my + (hy - my) * .45)], fill=sleeve, width=int(66 * s))], 32 * s, (6, 12, 9, .42))
    fist(img, hx, hy, s, skin)


def fist(img, x, y, s, skin):
    lit(img, lambda d: d.ellipse([x - 44 * s, y - 42 * s, x + 44 * s, y + 42 * s], fill=skin), 36 * s, (4, 9, 7, .4))
    lit(img, lambda d: [d.rounded_rectangle([x - 46 * s, y + (-40 + 27 * k) * s, x + 22 * s, y + (-16 + 27 * k) * s], 12 * s, fill=skin) for k in range(3)], 12 * s, (3, 5, 5, .4))


SK = {'light': (246, 208, 178), 'tan': (226, 170, 125), 'medium': (196, 135, 95), 'brown': (150, 98, 64), 'dark': (105, 68, 45)}


# ------------------------------------------------------------------ props
def table(img, y, col=(150, 92, 56), cloth=None, seed=2):
    """Foreground table top (perspective strip) with wood grain or lace cloth."""
    def mk():
        h = PH - y
        c = cloth or col
        yy, xx = np.mgrid[0:h, 0:PW].astype(np.float32)
        z = 1 / (yy / h * .7 + .3)
        if cloth:
            n = smooth_noise(h, PW, 60, seed, 3)
            v = np.cumsum(z[:, :1], 0) / 74
            g1 = ((xx - CX) * z / 170 + 50) % 1 < .5
            g2 = v % 1 < .5
            k = (.97 + .05 * n) - .0 * z
            ging = (g1.astype(np.float32) + g2) * .5
        else:
            gr = cv2.resize(np.random.default_rng(seed).normal(0, 1, (h // 5 + 2, 14)).astype(np.float32), (PW, h), interpolation=cv2.INTER_CUBIC)
            b = np.floor(260 * z / 60)
            k = .92 + .07 * gr + .05 * np.sin(b * 7.3)
            k = k * (1 - .35 * (np.abs(260 * z / 60 - b) < .035))
        k = k * (1 - .22 * np.clip((yy / h), 0, 1)) + .16 * np.exp(-((xx - 420) / 380) ** 2 - ((yy - 90) / 160) ** 2)
        base = np.array(c, np.float32)[None, None]
        if cloth:
            base = np.array([255, 250, 244], np.float32) + (np.array(cloth, np.float32) - np.array([255, 250, 244], np.float32)) * ging[..., None]
        a = base * k[..., None]
        return Image.fromarray(np.clip(np.dstack([a, np.full((h, PW), 255)]), 0, 255).astype(np.uint8), 'RGBA')
    sp = memo(('tbl', y, col, cloth, seed), mk)
    ov = Ov(img, 0, y - 70, PW, y + 20)
    ov.d.rectangle([-50, 40, PW + 50, 90], fill=(20, 8, 10, 120))
    ov.commit(18)
    paste_at(img, sp, 0, int(y))
    ImageDraw.Draw(img).rectangle([0, y, PW, y + 7], fill=lt(cloth or col, .35))


def cup_shadow(img, cx, y, w, a=.5):
    ov = Ov(img, cx - w * .8, y - w * .30, cx + w * 1.0, y + w * .34)
    ov.d.ellipse([w * .22, w * .10, w * 1.66, w * .54], fill=(24, 8, 6, int(255 * a)))
    ov.commit(22)


@lru_cache(maxsize=8)
def wax_tin(w=460, open_=True):
    """Round tin of mustache wax, seen from the front-top."""
    im = Image.new('RGBA', (int(w * 1.5), int(w * 1.5)), (0, 0, 0, 0))
    c, y = w * .75, w * .86
    if open_:
        ld = Image.new('RGBA', im.size, (0, 0, 0, 0))
        lit(ld, lambda d: d.ellipse([c - w * .30, y - w * .80, c + w * .62, y + w * .06], fill=(196, 148, 60)), w * .05, None, light=.6)
        lit(ld, lambda d: d.ellipse([c - w * .25, y - w * .75, c + w * .57, y + w * .01], fill=(232, 190, 96)), w * .05, None, light=.6)
        drop(im, ld, 0, 0, None)
    lit(im, lambda d: [d.rectangle([c - w * .5, y, c + w * .5, y + w * .26], fill=(178, 48, 60)), d.ellipse([c - w * .5, y + w * .10, c + w * .5, y + w * .42], fill=(178, 48, 60))], w * .22, (6, 12, 12, .5), light=.55)
    lit(im, lambda d: d.ellipse([c - w * .5, y - w * .16, c + w * .5, y + w * .16], fill=(236, 190, 90)), w * .03, None, light=.6)
    lit(im, lambda d: d.ellipse([c - w * .45, y - w * .135, c + w * .45, y + w * .135], fill=(250, 226, 160)), w * .08, None, dark=.3, light=.5)
    q = ImageDraw.Draw(im)
    q.arc([c - w * .30, y - w * .08, c + w * .28, y + w * .09], 200, 520, fill=(226, 190, 112), width=max(3, int(w * .018)))
    q.arc([c - w * .14, y - w * .04, c + w * .18, y + w * .06], 160, 420, fill=(255, 244, 206), width=max(3, int(w * .018)))
    put(im, outlined('WAX', int(w * .19), (255, 236, 190), int(w * .018), (96, 20, 30), shadow=False), c, y + w * .285)
    return im


def steam(img, x, y, t, n=4, h=330, a=.42, sp=60):
    ov = Ov(img, x - 330, y - h - 90, x + 330, y + 60)
    for k in range(n):
        q = (t * .55 + k / n) % 1
        for j in range(5):
            p = q + j * .035
            yy = ov.im.height - 60 - p * h
            xx = 330 + (k - (n - 1) / 2) * sp + 34 * S_(p * 7 + k * 2)
            r = 20 + 40 * p
            v = int(255 * a * max(0, S_(math.pi * min(1, p))) * .5)
            ov.d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, v))
    ov.commit(14)


def drip(img, x, y, r=16, col=(250, 214, 120)):
    lit(img, lambda d: [d.polygon([(x, y - r * 2.4), (x - r * .92, y - r * .2), (x + r * .92, y - r * .2)], fill=col), d.ellipse([x - r, y - r, x + r, y + r], fill=col)], r * .8, (3, 6, 5, .35), light=.7)


@lru_cache(maxsize=4)
def cookie(r=150):
    im = bump(r, lambda q: .26 * np.sqrt(np.clip(1 - q ** 2.6, 0, 1)), (222, 160, 88), spec=.12, noise=.012, seed=4)
    rng = np.random.default_rng(8)
    c = im.width / 2
    for _ in range(13):
        a, q = rng.uniform(0, 6.28), rng.uniform(.05, .78) * r
        x, y, s = c + math.cos(a) * q, c + math.sin(a) * q, r * rng.uniform(.08, .14)
        lit(im, lambda d: d.rounded_rectangle([x - s, y - s * .8, x + s, y + s * .8], s * .5, fill=(92, 50, 32)), s * .8, (1, 3, 3, .4), light=.6)
    return im


def razor(L=620):
    def mk():
        im = Image.new('RGBA', (L + 80, 260), (0, 0, 0, 0))
        lit(im, lambda d: d.polygon([(L * .42, 60), (L + 40, 50), (L + 54, 80), (L + 40, 160), (L * .42, 150)], fill=(206, 214, 226)), 30, (4, 8, 8, .4), light=.9)
        lit(im, lambda d: d.polygon([(L * .42, 128), (L + 42, 136), (L + 40, 160), (L * .42, 150)], fill=(246, 250, 255)), 8, None, light=.6)
        lit(im, lambda d: d.rounded_rectangle([20, 70, L * .46, 142], 34, fill=(120, 44, 40)), 34, (4, 10, 8, .45), light=.6)
        lit(im, lambda d: [d.ellipse([L * .42 - 14, 92, L * .42 + 14, 120], fill=(240, 196, 90)), d.ellipse([50, 92, 78, 120], fill=(240, 196, 90))], 10, None, light=.6)
        return im
    return memo(('razor', L), mk)


def wing(im, x, y, w, a, side):
    lit(im, lambda d: [d.ellipse([x + side * (w * .1 + k * w * .20) - w * .17, y - S_(a) * w * (.12 + k * .20) - w * (.30 - .05 * k), x + side * (w * .1 + k * w * .20) + w * .17, y - S_(a) * w * (.12 + k * .20) + w * (.30 - .05 * k)], fill=(255, 255, 255)) for k in range(4)], w * .12, (3, 7, 6, .3), dark=.22)


def flying_stache(img, x, y, w, t, col, face='sad', rot=0, curl=1.0, ph=0):
    a = .9 * S_(t * 17 + ph)
    for s in (-1, 1):
        wing(img, x + s * w * .30, y - w * .02, w * .66, a + .2, s)
    put_stache(img, x, y, int(w), curl, rot, col=col, face=face, look=(0, .6))


def scroll_sign(img, txt, x, y, size=76, s=1.0, rot=0, col=(250, 234, 196), fg=(96, 40, 34)):
    def mk():
        f = font(size, FONT_SERIF)
        w = int(f.getlength(txt)) + 130
        h = int(size * 1.9)
        im = Image.new('RGBA', (w + 60, h + 50), (0, 0, 0, 0))
        lit(im, lambda d: d.rounded_rectangle([20, 20, w + 20, h + 20], 18, fill=(160, 104, 60)), 14, (6, 10, 9, .45))
        lit(im, lambda d: d.rounded_rectangle([36, 36, w + 4, h + 4], 10, fill=col), 8, None, dark=.2)
        ImageDraw.Draw(im).text((w / 2 + 20, h / 2 + 18), txt, font=f, fill=fg, anchor='mm')
        return im
    put(img, memo(('sign', txt, size, col), mk), x, y, s, rot)


# ------------------------------------------------------------------ places
def wallpaper(c, c2, seed=1, step=150):
    im = Image.new('RGBA', (PW, PH), c + (255,))
    d = ImageDraw.Draw(im)
    for x in range(0, PW + step, step):
        d.rectangle([x, 0, x + step // 2, PH], fill=dk(c, .95))
    for r, y in enumerate(range(20, 1750, step)):
        for x in range(-step, PW + step, step):
            x0 = x + (r % 2) * step // 2 + step // 4
            for s in (-1, 1):
                d.polygon(bez((x0, y + 60), (x0 + s * 60, y + 30), (x0 + s * 6, y - 40), 10) + bez((x0 + s * 6, y - 40), (x0 + s * 22, y + 16), (x0, y + 60), 10), fill=c2)
            d.ellipse([x0 - 13, y - 62, x0 + 13, y - 36], fill=lt(c2, .25))
            d.ellipse([x0 - 8, y + 66, x0 + 8, y + 82], fill=c2)
    return im


def shelf_row(im, x0, x1, y, col=(130, 78, 46)):
    lit(im, lambda q: q.rounded_rectangle([x0, y, x1, y + 30], 6, fill=col), 12, (0, 20, 14, .5))
    for x in (x0 + 50, x1 - 70):
        lit(im, lambda q: q.polygon([(x, y + 28), (x + 22, y + 28), (x + 22, y + 76), (x + 8, y + 60)], fill=dk(col, .8)), 8, (3, 8, 6, .4))


CUPC = [(92, 190, 196), (236, 130, 150), (244, 196, 92), (128, 140, 220), (124, 190, 126), (220, 110, 90)]


def small_cup(k, w=190, **kw):
    return mc_cup.render(w, body=CUPC[k % 6], elev=kw.pop('elev', 24), ss=2.2, tea=kw.pop('tea', 0), **kw)


def teapot(im, x, y, w, c):
    lit(im, lambda d: d.arc([x + w * .28, y - w * .62, x + w * .66, y - w * .12], 260, 460, fill=c, width=int(w * .07)), w * .035, (3, 6, 6, .4))
    lit(im, lambda d: d.polygon([(x - w * .30, y - w * .20), (x - w * .62, y - w * .56), (x - w * .54, y - w * .62), (x - w * .22, y - w * .46)], fill=c), w * .06, (3, 6, 6, .4), light=.5)
    lit(im, lambda d: [d.ellipse([x - w * .40, y - w * .66, x + w * .40, y - w * .02], fill=c), d.rounded_rectangle([x - w * .22, y - w * .08, x + w * .22, y], w * .03, fill=c)], w * .22, (5, 9, 8, .45), light=.5)
    lit(im, lambda d: [d.ellipse([x - w * .20, y - w * .72, x + w * .20, y - w * .58], fill=lt(c, .2)), d.ellipse([x - w * .05, y - w * .82, x + w * .05, y - w * .70], fill=(236, 190, 90))], w * .06, (2, 5, 4, .4), light=.5)
    d = ImageDraw.Draw(im)
    mc_cup.rose(d, x, y - w * .33, w * .10)
    d.rectangle([x - w * .30, y - w * .585, x + w * .30, y - w * .565], fill=(236, 190, 90))


@cached
def antique_plate():
    """Cosy antique shop: lamp, clock, shelves of china, window, books."""
    im = wallpaper((84, 116, 104), (104, 138, 120), 1)
    # window with evening light
    lit(im, lambda q: q.rounded_rectangle([850, 610, 1270, 1240], 16, fill=(134, 82, 50)), 14, (10, 16, 14, .45))
    im.paste(to_img(vgrad(364, 570, [(0, '#8fd0f0'), (.55, '#ffe9b8'), (1, '#ffc27a')])).convert('RGBA'), (878, 640))
    lit(im, lambda q: [q.ellipse([870 + a, 1100 - b, 1060 + a, 1330], fill=c) for a, b, c in ((-20, 0, (112, 160, 96)), (120, 40, (92, 142, 90)), (230, 0, (122, 172, 100)))], 30, None)
    im.paste((134, 82, 50, 255), (850, 1205, 1270, 1240))
    im.paste(wallpaper((84, 116, 104), (104, 138, 120), 1).crop((800, 1000, 850, 1400)), (800, 1000))
    im.paste(wallpaper((84, 116, 104), (104, 138, 120), 1).crop((850, 1240, 1296, 1400)), (850, 1240))
    im.paste(wallpaper((84, 116, 104), (104, 138, 120), 1).crop((1270, 1000, 1296, 1400)), (1270, 1000))
    lit(im, lambda q: q.rounded_rectangle([830, 1210, 1290, 1246], 8, fill=(150, 94, 58)), 10, (0, 14, 12, .45))
    lit(im, lambda q: [q.rectangle([1052, 630, 1070, 1210], fill=(134, 82, 50)), q.rectangle([870, 900, 1250, 918], fill=(134, 82, 50))], 7, (3, 5, 4, .3))
    # shelves of china
    for r, y in enumerate((760, 1010, 1260)):
        shelf_row(im, 20, 800, y)
        for k in range(4):
            x = 110 + k * 200
            q = (k + r * 3) % 5
            if q in (0, 2):
                sp = small_cup(k + r, 230)
                drop(im, sp, x - 115, y - 178, (5, 8, 8, .4))
            elif q == 1:
                teapot(im, x, y, 190, CUPC[(k + r + 2) % 6])
            elif q == 3:
                c = CUPC[(k + r) % 6]
                lit(im, lambda d: d.ellipse([x - 82, y - 176, x + 82, y - 12], fill=(250, 246, 238)), 14, (6, 8, 8, .4))
                lit(im, lambda d: d.ellipse([x - 66, y - 160, x + 66, y - 28], fill=c), 10, None, dark=.2)
                lit(im, lambda d: d.ellipse([x - 44, y - 138, x + 44, y - 50], fill=(250, 246, 238)), 10, None, dark=.2)
                mc_cup.rose(ImageDraw.Draw(im), x, y - 94, 24)
            else:
                for j, c in enumerate(((150, 60, 54), (60, 92, 110), (190, 144, 70), (92, 70, 110))):
                    h = 140 + 16 * ((j * 7) % 3)
                    lit(im, lambda d: d.rounded_rectangle([x - 76 + j * 38, y - h, x - 42 + j * 38, y], 5, fill=c), 12, (4, 5, 6, .4))
                    ImageDraw.Draw(im).rectangle([x - 72 + j * 38, y - h + 24, x - 46 + j * 38, y - h + 32], fill=(240, 200, 110))
    # wall clock
    lit(im, lambda q: q.ellipse([400, 330, 640, 570], fill=(150, 92, 54)), 26, (8, 12, 12, .45))
    lit(im, lambda q: q.ellipse([424, 354, 616, 546], fill=(252, 244, 224)), 8, None, dark=.2)
    d = ImageDraw.Draw(im)
    for k in range(12):
        a = k * math.pi / 6
        d.line([(520 + math.cos(a) * 84, 450 + math.sin(a) * 84), (520 + math.cos(a) * 72, 450 + math.sin(a) * 72)], fill=(60, 40, 36), width=6)
    d.line([(520, 450), (520, 385)], fill=(50, 36, 34), width=8)
    d.line([(520, 450), (565, 478)], fill=(50, 36, 34), width=9)
    im = floorboards(im, 1660, (170, 112, 72), 5)
    lit(im, lambda q: q.rectangle([0, 1620, PW, 1668], fill=(110, 66, 42)), 12, (0, 10, 8, .4))
    im = dof(im, 1650, 5.5, 60)
    im = light_shafts(im, [[(890, 650), (1230, 650), (820, 2250), (180, 2250)]], (255, 222, 156), .34, 50)
    glow_at(im, 180, 420, 420, (255, 206, 120), .8)
    return finish_plate(im.convert('RGB'), .36, 6)


@cached
def street_plate():
    """Victorian high street at golden dusk: brick shops, gas lamps, cobbles."""
    im = to_img(vgrad(PW, PH, [(0, '#5d7fc0'), (.30, '#a8a4d8'), (.48, '#ffc4a4'), (.62, '#ffe2b0'), (1, '#ffe2b0')])).convert('RGBA')
    glow_at(im, CX, 1060, 520, (255, 236, 180), .9)
    # far clock tower and chimneys (generic)
    lit(im, lambda q: [q.rectangle([596, 700, 700, 1500], fill=(146, 122, 150)), q.polygon([(584, 700), (712, 700), (648, 540)], fill=(120, 100, 134))], 14, None)
    lit(im, lambda q: q.ellipse([610, 722, 686, 798], fill=(255, 240, 200)), 8, None)
    ImageDraw.Draw(im).line([(648, 730), (648, 760), (668, 768)], fill=(80, 60, 70), width=5)
    for x, w, h, c in ((470, 130, 980, (156, 126, 146)), (706, 150, 940, (164, 130, 140))):
        lit(im, lambda q: q.rectangle([x, h, x + w, 1600], fill=c), 14, None)
    signs = ('HATS', 'TEA ROOM')
    for side, x0, x1, c, sc in ((0, -30, 470, (168, 82, 66), (44, 92, 84)), (1, 830, 1330, (150, 74, 70), (120, 44, 60))):
        lit(im, lambda q: q.rectangle([x0, 380, x1, 1690], fill=c), 14, (10, 0, 16, .45))
        d = ImageDraw.Draw(im)
        rng = np.random.default_rng(side)
        for r, y in enumerate(range(380, 1130, 30)):
            for k in range(-1, 9):
                x = x0 + k * 66 + (r % 2) * 33
                if x + 60 > x1 or x < x0:
                    continue
                f = rng.uniform(.86, 1.12)
                d.rectangle([x + 2, y + 2, x + 63, y + 27], fill=tuple(min(255, int(v * f)) for v in c))
        for j in range(2):
            for i in range(2):
                wx, wy = x0 + 80 + i * 210, 440 + j * 320
                lit(im, lambda q: q.rounded_rectangle([wx - 14, wy - 14, wx + 144, wy + 224], 8, fill=(246, 236, 216)), 8, (4, 8, 8, .4))
                lit(im, lambda q: q.rectangle([wx, wy, wx + 130, wy + 206], fill=(255, 206, 120) if (i + j + side) % 2 else (128, 150, 186)), 12, None, dark=.3)
                d = ImageDraw.Draw(im)
                d.rectangle([wx + 60, wy, wx + 70, wy + 206], fill=(246, 236, 216))
                d.rectangle([wx, wy + 98, wx + 130, wy + 108], fill=(246, 236, 216))
        lit(im, lambda q: q.rectangle([x0 - 10, 1110, x1 + 10, 1210], fill=sc), 14, (0, 14, 12, .5))
        ImageDraw.Draw(im).text(((max(0, x0) + min(PW, x1)) / 2, 1160), signs[side], font=font(58, FONT_SERIF), fill=(250, 220, 150), anchor='mm')
        lit(im, lambda q: q.rectangle([x0 + 40, 1240, x1 - 40, 1600], fill=(255, 220, 146)), 20, None, dark=.35)
        for k in range(4):
            xx = x0 + 90 + k * 92
            if side == 0:
                h = hat(('top', 'bowler', 'topg', 'bowler')[k], 84)
                drop(im, h, xx - h.width / 2 + 10, 1560 - h.height, (3, 5, 5, .3))
            else:
                teapot(im, xx + 16, 1560, 84, CUPC[k])
        lit(im, lambda q: [q.rectangle([x0 + 40, 1560, x1 - 40, 1700], fill=sc)] + [q.rectangle([x0 + 34 + k * ((x1 - x0 - 80) // 3), 1230, x0 + 52 + k * ((x1 - x0 - 80) // 3), 1700], fill=sc) for k in range(4)], 8, (3, 6, 6, .4))
        lit(im, lambda q: [q.polygon([(x0 + k * 62.5, 1200), (x0 + (k + 1) * 62.5, 1200), (x0 + (k + 1) * 62.5 + (16 if side == 0 else -16), 1300), (x0 + k * 62.5 + (16 if side == 0 else -16), 1300)], fill=((250, 240, 224), sc)[k % 2]) for k in range(8)], 12, (0, 14, 12, .45))
    arr = np.array(im.convert('RGB')).astype(np.float32)
    y0 = 1660
    H_ = PH - y0
    yy, xx = np.mgrid[0:H_, 0:PW].astype(np.float32)
    z = 1 / (yy / H_ * .84 + .16)
    v = 60 * z / 3.2
    r = np.floor(v)
    u = (xx - CX) * z / 190 + (r % 2) * .5 + 50
    c = np.floor(u)
    tone = np.sin(c * 12.9 + r * 78.2) * 43758.5
    tone = .82 + .26 * (tone - np.floor(tone))
    e = np.minimum(np.minimum(u - c, 1 - u + c) * 1.6, np.minimum(v - r, 1 - v + r))
    k = tone * np.clip(.52 + e * 3.2, 0, 1.06)
    arr[y0:] = np.array([170, 146, 156], np.float32) * k[..., None] + np.array([46, 30, 12], np.float32) * np.exp(-((xx - CX) / 330) ** 2)[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    im = dof(im, 1690, 5, 60)
    im = finish_plate(im.convert('RGB'), .34, 9)
    for x in (70, PW - 70):
        lit(im, lambda q: [q.rounded_rectangle([x - 11, 760, x + 11, 1900], 6, fill=(44, 50, 56)), q.rounded_rectangle([x - 34, 1840, x + 34, 1920], 10, fill=(44, 50, 56)), q.rounded_rectangle([x - 48, 850, x + 48, 864], 6, fill=(44, 50, 56))], 9, (6, 6, 8, .4), light=.6)
        lit(im, lambda q: q.polygon([(x - 40, 620), (x + 40, 620), (x + 26, 760), (x - 26, 760)], fill=(255, 226, 140)), 20, None)
        lit(im, lambda q: [q.polygon([(x - 54, 622), (x + 54, 622), (x, 560)], fill=(44, 50, 56)), q.rectangle([x - 28, 756, x + 28, 770], fill=(44, 50, 56))], 9, (0, 5, 4, .4), light=.6)
        glow_at(im, x, 690, 250, (255, 214, 120), .8)
    return im


@cached
def barber_plate(year=1880):
    """Barbershop: checker tiles, mirrors, bottles, striped pole. year 1920 = brighter, mint."""
    new = year >= 1920
    wall = (70, 128, 132) if not new else (238, 206, 150)
    im = wallpaper(wall, lt(wall, .16) if not new else dk(wall, .92), 2, 170)
    trim = (122, 72, 44) if not new else (250, 248, 240)
    lit(im, lambda q: q.rectangle([0, 1130, PW, 1700], fill=trim), 10, None)
    for k in range(7):
        lit(im, lambda q: q.rounded_rectangle([20 + k * 186, 1330, 180 + k * 186, 1640], 10, fill=dk(trim, .88)), 14, (3, 6, 6, .35))
    for k, x in enumerate((90, 510, 930)):
        lit(im, lambda q: [q.rounded_rectangle([x, 560, x + 300, 1090], 24, fill=(206, 156, 74)), q.ellipse([x + 60, 490, x + 240, 640], fill=(206, 156, 74))], 18, (10, 14, 14, .45), light=.6)
        im.paste(to_img(vgrad(248, 474, [(0, '#dff4fb'), (.5, '#a9cfdc'), (1, '#e9f6f6')])).convert('RGBA'), (x + 26, 590))
        o = Ov(im, x + 26, 590, x + 274, 1064)
        o.d.polygon([(20, 0), (110, 0), (0, 200), (0, 40)], fill=(255, 255, 255, 120))
        o.d.polygon([(248, 180), (248, 250), (90, 474), (40, 474)], fill=(255, 255, 255, 80))
        o.commit(3)
    lit(im, lambda q: q.rounded_rectangle([-10, 1190, PW + 10, 1240], 8, fill=(244, 238, 228)), 14, (0, 18, 14, .5))
    rng = np.random.default_rng(4)
    for k in range(17):
        x = 40 + k * 76
        c = [(226, 96, 92), (92, 170, 190), (244, 196, 92), (130, 184, 120), (170, 120, 190)][k % 5]
        h = rng.uniform(80, 130)
        lit(im, lambda q: [q.rounded_rectangle([x - 26, 1192 - h, x + 26, 1192], 12, fill=c), q.rounded_rectangle([x - 9, 1192 - h - 34, x + 9, 1192 - h + 8], 5, fill=lt(c, .3)), q.rounded_rectangle([x - 13, 1192 - h - 48, x + 13, 1192 - h - 28], 5, fill=(236, 190, 90))], 14, (5, 8, 8, .4), light=.6)
        ImageDraw.Draw(im).rounded_rectangle([x - 20, 1192 - h * .66, x + 20, 1192 - h * .26], 4, fill=(252, 246, 230))
    for x in (440, 860):         # wall lamps
        lit(im, lambda q: q.ellipse([x - 32, 640, x + 32, 716], fill=(255, 240, 190)), 24, (4, 8, 8, .3))
        glow_at(im, x, 676, 220, (255, 224, 150), .8)
    # checker floor
    arr = np.array(im.convert('RGB')).astype(np.float32)
    y0 = 1690
    H_ = PH - y0
    yy, xx = np.mgrid[0:H_, 0:PW].astype(np.float32)
    z = 1 / (yy / H_ * .82 + .18)
    ch = (np.floor((xx - CX) * z / 230 + 50) + np.floor(52 * z / 5.6)) % 2
    a, b = ((246, 236, 220), (60, 66, 82)) if not new else ((250, 246, 236), (206, 92, 80))
    arr[y0:] = np.where(ch[..., None] > 0, np.array(a, np.float32), np.array(b, np.float32)) * (.86 + .18 * smooth_noise(H_, PW, 80, 3, 3))[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    lit(im, lambda q: q.rectangle([0, 1650, PW, 1700], fill=dk(trim, .8)), 12, (0, 12, 10, .45))
    im = dof(im, 1680, 5, 60)
    im = light_shafts(im, [[(200, 200), (620, 200), (1150, 2250), (500, 2250)]], (255, 236, 196), .26, 60)
    im = finish_plate(im.convert('RGB'), .34, 12)
    return im


def pole(img, x, y0, y1, t, w=84):
    """Spinning barber pole."""
    h = int(y1 - y0)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    s = np.sin(np.clip((xx - w / 2) / (w / 2), -1, 1) * 1.45) * 40
    q = ((yy + s * 1.0 - t * 170) / 58) % 3
    c = np.where((q < 1)[..., None], [214, 48, 56], np.where((q < 2)[..., None], [250, 248, 244], [56, 92, 176])).astype(np.float32)
    a = np.dstack([c, np.full((h, w), 255)]).astype(np.uint8)
    a = shade_np(a, w * .5, .5, .5, 0)
    drop(img, a, x - w / 2, y0, (10, 12, 12, .45))
    for y in (y0, y1):
        lit(img, lambda d: d.rounded_rectangle([x - w * .72, y - 26, x + w * .72, y + 26], 16, fill=(230, 180, 82)), 22, (4, 10, 9, .45), light=.7)
    lit(img, lambda d: d.ellipse([x - w * .5, y0 - w * 1.1, x + w * .5, y0 - w * .1], fill=(230, 180, 82)), w * .4, (4, 6, 6, .4), light=.7)


@cached
def parlor_plate(sad=0):
    """Tea parlour: fireplace, rainy window. sad=1 is the blue, gloomy grade."""
    im = wallpaper((150, 78, 98), (174, 100, 116), 3, 160)
    lit(im, lambda q: q.rounded_rectangle([90, 560, 560, 1300], 14, fill=(250, 240, 222)), 14, (10, 14, 14, .4))
    im.paste(to_img(vgrad(410, 670, [(0, '#5a7aa0'), (.6, '#a2bccc'), (1, '#8ea8a4')])).convert('RGBA'), (120, 590))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    for _ in range(70):
        x, y = rng.uniform(125, 525), rng.uniform(595, 1240)
        d.line([(x, y), (x - 6, y + rng.uniform(20, 46))], fill=(206, 222, 234), width=3)
    lit(im, lambda q: [q.rectangle([316, 580, 334, 1270], fill=(250, 240, 222)), q.rectangle([110, 890, 540, 908], fill=(250, 240, 222))], 7, (3, 5, 5, .3))
    for s, x in ((-1, 90), (1, 560)):
        lit(im, lambda q: [q.polygon([(x - 66 + k * 30, 500), (x - 28 + k * 30, 500), (x - 28 + k * 30 + s * 14, 1500), (x - 66 + k * 30 + s * 14, 1500)], fill=(196, 146, 66)) for k in range(5)], 18, (5, 8, 9, .4))
    lit(im, lambda q: q.rounded_rectangle([-20, 480, 700, 512], 14, fill=(120, 72, 44)), 12, (0, 10, 8, .4))
    # fireplace
    lit(im, lambda q: q.rectangle([770, 1110, 1290, 1690], fill=(236, 226, 212)), 18, (-10, 10, 14, .4))
    lit(im, lambda q: q.rounded_rectangle([730, 1060, 1330, 1122], 10, fill=(250, 242, 230)), 16, (0, 18, 14, .5))
    lit(im, lambda q: q.pieslice([850, 1200, 1210, 1600], 180, 360, fill=(48, 34, 38)), 14, None)
    im.paste((48, 34, 38, 255), (850, 1400, 1210, 1690))
    for x, h, c in ((960, 190, (255, 140, 50)), (1040, 250, (255, 170, 60)), (1110, 170, (255, 140, 50)), (1040, 140, (255, 230, 130))):
        lit(im, lambda q: q.polygon(bez((x - 56, 1670), (x - 60, 1670 - h * .6), (x, 1670 - h), 10) + bez((x, 1670 - h), (x + 60, 1670 - h * .6), (x + 56, 1670), 10), fill=c), 20, None, dark=.1)
    glow_at(im, 1035, 1560, 380, (255, 170, 80), .9)
    frame(im, 820, 640, 1230, 960, (206, 156, 74), (118, 160, 150))
    lit(im, lambda q: [q.ellipse([870, 780, 1190, 1040], fill=(92, 130, 100)), q.ellipse([1070, 690, 1130, 750], fill=(255, 226, 150))], 20, None)
    im.paste((206, 156, 74, 255), (820, 942, 1230, 960))
    for k, x in enumerate((800, 1260)):
        lit(im, lambda q: [q.rounded_rectangle([x - 26, 960, x + 26, 1062], 10, fill=CUPC[k * 3])], 18, (4, 8, 8, .4), light=.5)
        lit(im, lambda q: [q.ellipse([x - 40 + 34 * j - 18, 900 - 16 * (j == 1), x - 40 + 34 * j + 34, 960 - 16 * (j == 1)], fill=(236, 110, 130)) for j in range(3)], 14, (3, 5, 5, .4))
    im = floorboards(im, 1690, (140, 84, 58), 7)
    lit(im, lambda q: q.ellipse([60, 1830, PW - 60, 2290], fill=(70, 96, 132)), 24, (0, 8, 10, .35))
    lit(im, lambda q: q.ellipse([170, 1880, PW - 170, 2240], fill=(230, 196, 130)), 10, None, dark=.1, light=.05)
    lit(im, lambda q: q.ellipse([210, 1900, PW - 210, 2220], fill=(150, 60, 74)), 10, None, dark=.1, light=.05)
    im = dof(im, 1680, 5.5, 60)
    im = finish_plate(im.convert('RGB'), .40, 8)
    if sad:
        a = np.array(im.convert('RGB')).astype(np.float32)
        g = a.mean(2, keepdims=True)
        a = (a * .45 + g * .55) * np.array([.62, .78, 1.12])
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
        im = light_shafts(im, [[(520, -50), (780, -50), (1080, 2300), (220, 2300)]], (200, 220, 255), .34, 60)
    return im


@cached
def pottery_plate():
    """Potter's workshop: glowing brick kiln, racks of white cups, tools, window."""
    im = Image.new('RGBA', (PW, PH), (196, 160, 122))
    _planks(ImageDraw.Draw(im), 0, 0, PW, 1700, (188, 146, 106), 3, 92, True)
    for r, y in enumerate((700, 920, 1140)):
        shelf_row(im, 20, 760, y, (134, 86, 54))
        for k in range(5):
            x = 95 + k * 148
            q = (k * 2 + r) % 4
            c = (240, 232, 218) if (k + r) % 3 else (206, 140, 100)
            if q == 0:
                lit(im, lambda d: [d.polygon([(x - 52, y - 90), (x + 52, y - 90), (x + 34, y), (x - 34, y)], fill=c), d.ellipse([x + 34, y - 78, x + 78, y - 26], outline=c, width=11)], 26, (5, 8, 8, .4))
            elif q == 1:
                lit(im, lambda d: [d.ellipse([x - 52, y - 122, x + 52, y - 8], fill=c), d.rounded_rectangle([x - 22, y - 160, x + 22, y - 100], 8, fill=c), d.rounded_rectangle([x - 32, y - 168, x + 32, y - 150], 8, fill=c), d.rectangle([x - 28, y - 20, x + 28, y], fill=c)], 30, (5, 8, 8, .4))
            elif q == 2:
                teapot(im, x, y, 130, c)
            else:
                for j in range(3):
                    lit(im, lambda d: d.ellipse([x - 58, y - 34 - j * 22, x + 58, y - 4 - j * 22], fill=c), 8, (0, 5, 5, .4))
    # kiln
    lit(im, lambda q: [q.pieslice([800, 720, 1400, 1520], 180, 360, fill=(170, 84, 62)), q.rectangle([800, 1110, 1400, 1700], fill=(170, 84, 62))], 50, (-12, 10, 16, .45))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(1)
    for r, y in enumerate(range(1120, 1690, 44)):
        for k in range(8):
            x = 804 + k * 84 + (r % 2) * 42
            d.rounded_rectangle([x, y, x + 78, y + 39], 5, fill=tuple(int(v * rng.uniform(.82, 1.12)) for v in (180, 92, 68)))
    lit(im, lambda q: [q.pieslice([900, 1130, 1260, 1490], 180, 360, fill=(60, 30, 30)), q.rectangle([900, 1310, 1260, 1600], fill=(60, 30, 30))], 14, None)
    lit(im, lambda q: [q.pieslice([930, 1170, 1230, 1470], 180, 360, fill=(255, 150, 50)), q.rectangle([930, 1320, 1230, 1580], fill=(255, 176, 70))], 30, None, dark=.2, light=.5)
    glow_at(im, 1080, 1380, 430, (255, 170, 80), .95)
    im = floorboards(im, 1690, (150, 108, 78), 9)
    im = dof(im, 1680, 5.5, 60)
    im = light_shafts(im, [[(-100, 380), (200, 300), (900, 2250), (300, 2250)]], (255, 232, 186), .30, 50)
    return finish_plate(im.convert('RGB'), .36, 14)


@cached
def china_plate():
    """Department-store china counter, bright and cheerful."""
    im = to_img(vgrad(PW, PH, [(0, '#f7dfe6'), (.7, '#f2c7d2'), (1, '#d9a7b4')])).convert('RGBA')
    for r, y in enumerate((620, 850, 1080, 1310, 1540)):
        for k in range(6):
            x = 118 + k * 214
            sp = small_cup(k + r * 2, 230, shelf=True, elev=34)
            drop(im, sp, x - 115, y - 196, (6, 10, 10, .4))
        lit(im, lambda q: q.rounded_rectangle([-20, y, PW + 20, y + 26], 6, fill=(255, 250, 246)), 12, (0, 18, 14, .4))
    im = floorboards(im, 1690, (214, 160, 130), 11)
    im = dof(im, 1680, 6.5, 60)
    im = light_shafts(im, [[(300, -100), (900, -100), (1200, 2250), (100, 2250)]], (255, 250, 230), .22, 70)
    return finish_plate(im.convert('RGB'), .26, 16)


@cached
def parade_plate():
    """Parade ground: palace-like building (invented), flags, blue sky."""
    im = to_img(vgrad(PW, PH, [(0, '#2f86dc'), (.45, '#a5dcfa'), (.65, '#eaf8fa'), (1, '#eaf8fa')])).convert('RGBA')
    lit(im, lambda q: [q.ellipse([x - w, y - w * .36, x + w, y + w * .36], fill=(255, 255, 255)) for x, y, w in ((180, 520, 140), (310, 560, 160), (1010, 430, 150), (1120, 470, 170), (640, 640, 110))], 46, None, dark=.14)
    c = (240, 218, 178)
    lit(im, lambda q: [q.rectangle([-20, 1010, PW + 20, 1640], fill=c), q.rectangle([440, 900, 856, 1640], fill=lt(c, .2)), q.polygon([(410, 904), (886, 904), (648, 770)], fill=lt(c, .1))], 18, (6, 10, 12, .4))
    for k in range(9):
        x = 26 + k * 144
        for y in (1060, 1280):
            lit(im, lambda q: q.rounded_rectangle([x, y, x + 84, y + 150], 12, fill=(255, 250, 240)), 8, (3, 6, 6, .35))
            lit(im, lambda q: q.rounded_rectangle([x + 12, y + 12, x + 72, y + 144], 6, fill=(96, 130, 164)), 10, None, dark=.3)
    lit(im, lambda q: [q.rounded_rectangle([460 + k * 88, 930, 492 + k * 88, 1640], 8, fill=(255, 246, 226)) for k in range(5)], 14, (6, 4, 8, .4))
    for x, cc in ((170, (208, 42, 44)), (1126, (208, 42, 44)), (648, (52, 74, 140))):
        y = 760 if x != 648 else 560
        lit(im, lambda q: q.rectangle([x - 5, y, x + 5, y + 260], fill=(110, 90, 80)), 4, None)
        lit(im, lambda q: q.polygon([(x + 5, y + 6), (x + 90, y + 20), (x + 150, y + 4), (x + 150, y + 86), (x + 90, y + 104), (x + 5, y + 90)], fill=cc), 16, (4, 6, 6, .3))
        lit(im, lambda q: q.polygon([(x + 5, y + 40), (x + 90, y + 54), (x + 150, y + 38), (x + 150, y + 56), (x + 90, y + 72), (x + 5, y + 58)], fill=(255, 246, 226)), 8, None)
    arr = np.array(im.convert('RGB')).astype(np.float32)
    y0 = 1620
    H_ = PH - y0
    n, n2 = smooth_noise(H_, PW, 90, 5, 4), smooth_noise(H_, PW, 6, 6, 1)
    arr[y0:] = np.array([226, 178, 132], np.float32) * (.80 + .26 * n + .12 * n2)[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    lit(im, lambda q: q.rectangle([-10, 1580, PW + 10, 1640], fill=(96, 158, 84)), 20, (0, 10, 8, .4))
    im = dof(im, 1650, 5, 50)
    im = light_shafts(im, [[(900, -60), (1200, -60), (500, 2250), (-100, 2250)]], (255, 244, 206), .20, 70)
    return finish_plate(im.convert('RGB'), .26, 5)


@cached
def attic_plate():
    """Dusty museum case in a dim room."""
    im = wallpaper((58, 66, 96), (72, 82, 114), 4, 160)
    for x in (110, 900):
        frame(im, x, 560, x + 290, 960, (190, 144, 70), (118, 104, 96))
        lit(im, lambda q: q.ellipse([x + 90, 660, x + 200, 790], fill=(226, 180, 146)), 30, None)
        lit(im, lambda q: q.pieslice([x + 40, 790, x + 250, 1060], 180, 360, fill=(60, 58, 78)), 24, None)
        put_stache(im, x + 145, 736, 110, 1.0, col=(70, 48, 40))
        lit(im, lambda q: q.rectangle([x, 942, x + 290, 960], fill=(190, 144, 70)), 6, None)
    im = floorboards(im, 1690, (104, 76, 74), 13)
    im = dof(im, 1680, 6, 60)
    im = light_shafts(im, [[(560, -60), (736, -60), (1010, 2250), (286, 2250)]], (255, 236, 190), .32, 50)
    return finish_plate(im.convert('RGB'), .46, 18)


if __name__ == '__main__':
    import sys, time
    t = time.time()
    n = 0
    sh = Image.new('RGB', (PW // 3 * 5, PH // 3 * 2))
    for f in (antique_plate, street_plate, barber_plate, lambda: barber_plate(1920), parlor_plate, lambda: parlor_plate(1), pottery_plate, china_plate, parade_plate, attic_plate):
        from polish import grade
        p = grade(f().convert('RGB')).resize((PW // 3, PH // 3))
        sh.paste(p, (n % 5 * (PW // 3), n // 5 * (PH // 3)))
        n += 1
    sh.save('out/plates.png')
    print(time.time() - t)
    im = Image.new('RGBA', (2000, 1300), (240, 214, 180, 255))
    for k, c in enumerate((1, .75, .5, .3, .1, 0)):
        put_stache(im, 340 + k % 3 * 640, 220 + k // 3 * 420, 480, c, face=('happy', None, None, None, None, 'sad')[k])
    for k, h in enumerate(('top', 'topg', 'bowler', 'bear', 'boater')):
        s = hat(h, 170)
        im.alpha_composite(s, (k * 290, 960))
    im.alpha_composite(wax_tin(300), (1500, 860))
    im.save('out/bits.png')

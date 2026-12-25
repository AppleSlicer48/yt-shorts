"""Artwork for: Why Do Jeans Have a Tiny Pocket Inside the Pocket? Original art, no logos, no brand stitching."""
import math
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX, plate_img
from scenes import finish_plate, dk, lt, put, floor_shadow, P, person, PRESETS, cached
from kk_assets import Ov, outlined, pop_text, rays_plate, confetti
from polish import shade, shade_np, lit, drop, dof, light_shafts, halftone, over
from xb_assets import INK, u_, mix, bez, obj_face, glow_at

GIRL = dict(PRESETS['girl'], top=(250, 190, 60), bottom=(70, 104, 170), hair_color=(96, 54, 36))
BOY = dict(PRESETS['boy'], hat=None, top=(226, 84, 84), hair='messy', hair_color=(52, 38, 34), skin='medium', bottom=(66, 72, 96))
GRAN = dict(PRESETS['grandma'], top=(70, 140, 130))
MINER = dict(skin='tan', hair='short', hair_color=(120, 70, 40), top=(196, 72, 60), bottom=(52, 78, 134), hat='fedora', mustache=True)
MINER2 = dict(skin='brown', hair='curly', hair_color=(40, 28, 24), top=(222, 176, 96), bottom=(52, 78, 134))
TAILOR = dict(skin='light', hair='side', hair_color=(90, 62, 46), top=(240, 232, 214), bottom=(70, 56, 52), apron=(120, 84, 60), glasses=True, mustache=True)
FARMW = dict(skin='light', hair='bun', hair_color=(176, 96, 50), top=(88, 140, 178), bottom=(80, 70, 90), dress=True)
RIVW = dict(skin='tan', hair='curly', hair_color=(70, 40, 30), top=(66, 110, 170), bottom=(50, 66, 110))
SOLD = dict(skin='brown', hair='short', hair_color=(35, 26, 22), top=(196, 178, 128), bottom=(110, 98, 70))

BLUE = (58, 88, 146)
INDIGO = (38, 58, 108)
ORANGE = (232, 156, 70)
_C = {}


def memo(k, fn):
    if k not in _C:
        _C[k] = fn()
    return _C[k]


# ------------------------------------------------------------------ denim
def denim_arr(w, h, base=BLUE, seed=1, period=9.0, contrast=1.0):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    warp = cv2.resize(rng.normal(0, 1, (h // 60 + 2, w // 60 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    tw = 0.5 + 0.5 * np.sin(2 * np.pi * (xx * .86 + yy * .5) / period + warp * .7)
    st = cv2.resize(rng.normal(0, 1, (h // 50 + 2, w)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)      # vertical slubs
    st = cv2.GaussianBlur(st, (0, 0), 1.0)
    hz = cv2.resize(rng.normal(0, 1, (h, w // 30 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    fine = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), .8)
    big = cv2.resize(rng.normal(0, 1, (h // 300 + 3, w // 300 + 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    k = (.86 + (.26 * tw + .10 * st + .035 * hz + .10 * fine) * contrast + .05 * big)
    c = np.array(base, np.float32)
    out = c[None, None] * k[..., None]
    fl = np.clip((tw * .5 + fine * 1.0 + st * .5 - .75) * .5, 0, .5)[..., None]
    out += (np.array([214, 224, 238], np.float32) - out) * fl * .62 * contrast
    return out


def dmask(w, h, polys):
    m = np.zeros((h * 2, w * 2), np.uint8)
    for p in polys:
        cv2.fillPoly(m, [np.round(np.array(p, np.float32) * 2).astype(np.int32)], 255, cv2.LINE_AA)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)


def stitch(arr, pts, L=26, gap=9, w=8, col=ORANGE):
    """Thread stitches along a path, each one raised with its own shadow and shine; the cloth puckers around it."""
    pts = np.array(pts, np.float32)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    S = np.r_[0, np.cumsum(seg)]
    at = lambda s: (float(np.interp(s, S, pts[:, 0])), float(np.interp(s, S, pts[:, 1])))
    F = 8
    I = lambda p, dx=0, dy=0: (int((p[0] + dx) * F), int((p[1] + dy) * F))
    rgb = arr[..., :3].astype(np.uint8).copy()
    pk = np.zeros(arr.shape[:2], np.uint8)
    cv2.polylines(pk, [np.round(pts * F).astype(np.int32)], False, 255, max(1, int(w * 1.6)), cv2.LINE_AA, 3)
    pk = cv2.GaussianBlur(pk, (0, 0), w * .6).astype(np.float32)[..., None] / 255
    rgb = (rgb * (1 - .34 * pk)).astype(np.uint8)
    s = gap / 2
    ln = lambda a, b, c, t: cv2.line(rgb, a, b, c, max(1, int(round(t))), cv2.LINE_AA, 3)
    while s + L * .6 < S[-1]:
        a, b = at(s), at(min(s + L, S[-1]))
        o = w * .30
        ln(I(a, o * .6, o), I(b, o * .6, o), dk(col, .22), w)
        ln(I(a), I(b), dk(col, .82), w)
        ln(I(a, -w * .12, -w * .14), I(b, -w * .12, -w * .14), col, w * .62)
        m1, m2 = at(s + L * .25), at(s + L * .62)
        ln(I(m1, -w * .16, -w * .2), I(m2, -w * .16, -w * .2), lt(col, .5), w * .25)
        s += L + gap
    arr[..., :3] = rgb
    return arr


def cloth(w, h, polys, tex, R=18, dark=.4, light=.22, stitches=(), sw=8, col=ORANGE, sl=26):
    m = dmask(w, h, polys)
    arr = np.dstack([np.clip(tex[:h, :w], 0, 255), m]).astype(np.uint8)
    if R:
        arr = shade_np(arr, R, dark, light, .04)
    for p in stitches:
        stitch(arr, p, sl, sl * .35, sw, col)
    arr[..., 3] = m
    return arr


# ------------------------------------------------------------------ metal
def bump(R, prof, col, spec=.8, amb=.42, noise=0.0, seed=0):
    """Round metal object lit from the upper left. prof(q) = height at radius q (0..1)."""
    ss = 2
    n = int(R * 2 * ss) + 8
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    c = n / 2
    dx, dy = (xx - c) / (R * ss), (yy - c) / (R * ss)
    q = np.hypot(dx, dy)
    z = prof(np.clip(q, 0, 1.0)) * R * ss
    if noise:
        z = z + cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (n, n)).astype(np.float32), (0, 0), R * .06 * ss) * noise * R * ss
    z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 1.0 * ss)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3, scale=.125), cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3, scale=.125)
    nn = 1 / np.sqrt(gx * gx + gy * gy + 1)
    nx, ny, nz = -gx * nn, -gy * nn, nn
    dif = np.clip(nx * -.55 + ny * -.62 + nz * .56, 0, 1)
    hf = np.clip(nx * -.31 + ny * -.35 + nz * .88, 0, 1)
    ref = .5 + .5 * np.sin((ny * 2.1 - nx * .9) * 3.0 + .6)           # fake reflections
    col = np.array(col, np.float32)
    rgb = col[None, None] * (amb + .62 * dif + .22 * ref * (1 - nz * .7))[..., None]
    rgb += (np.array([255, 246, 226], np.float32) - rgb) * np.clip(spec * hf ** 26, 0, 1)[..., None]
    a = np.clip((1 - q) * R * ss, 0, 1) * 255
    out = np.dstack([np.clip(rgb, 0, 255) * (a[..., None] / 255), a])
    m = n // ss
    out = cv2.resize(out.astype(np.float32), (m, m), interpolation=cv2.INTER_AREA)
    al = np.maximum(out[..., 3:], 1e-3)
    out[..., :3] = np.clip(out[..., :3] / al * 255, 0, 255)
    return Image.fromarray(out.astype(np.uint8), 'RGBA')


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


@lru_cache(maxsize=40)
def rivet(R, col=(214, 122, 70)):
    return bump(R, lambda q: .20 * (1 - sm(.80, 1, q)) - .12 * sm(.62, .50, q) + .24 * np.sqrt(np.clip(1 - (q / .44) ** 2, 0, 1)), col, noise=.006, seed=3)


@lru_cache(maxsize=40)
def coin(R, col=(226, 182, 74), txt=None):
    im = bump(R, lambda q: .13 * (1 - sm(.92, 1, q)) - .07 * sm(.84, .78, q), col, noise=.002)
    d = ImageDraw.Draw(im)
    c = im.width / 2
    pts = lambda r, o=0: [(c + o + math.cos(-math.pi / 2 + k * math.pi / 5) * r * (1 if k % 2 == 0 else .45), c + o + math.sin(-math.pi / 2 + k * math.pi / 5) * r * (1 if k % 2 == 0 else .45)) for k in range(10)]
    d.polygon(pts(R * .5, R * .03), fill=dk(col, .55))
    d.polygon(pts(R * .5), fill=lt(col, .22))
    return im


@lru_cache(maxsize=20)
def button(R):
    im = bump(R, lambda q: .22 * (1 - sm(.86, 1, q)) - .13 * sm(.70, .60, q) + .10 * (1 - sm(0, .4, q)), (206, 150, 92), noise=.003)
    return im


# ------------------------------------------------------------------ pocket watch
GOLD = (232, 178, 70)


@lru_cache(maxsize=30)
def _watch(R):
    W_ = int(R * 2.5)
    H_ = int(R * 3.1)
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    cx, cy = W_ / 2, H_ - R * 1.14
    # bow + crown
    lit(im, lambda d: d.ellipse([cx - R * .34, cy - R * 1.92, cx + R * .34, cy - R * 1.30], outline=GOLD, width=int(R * .115)), R * .06, None, dark=.6, light=.7)
    lit(im, lambda d: d.rounded_rectangle([cx - R * .16, cy - R * 1.36, cx + R * .16, cy - R * .92], R * .05, fill=GOLD), R * .14, (3, 6, 5, .4), dark=.6, light=.7)
    lit(im, lambda d: [d.rounded_rectangle([cx - R * .21 + k * R * .075, cy - R * 1.36, cx - R * .165 + k * R * .075, cy - R * 1.14], R * .02, fill=lt(GOLD, .3)) for k in range(6)], R * .03, (2, 3, 2, .4))
    case = bump(R, lambda q: .30 * (1 - sm(.90, 1, q)) + .05 * np.sin(np.clip((q - .84) / .1, 0, 1) * np.pi) - .22 * sm(.84, .76, q), GOLD, spec=.95)
    drop(im, case, cx - case.width / 2, cy - case.height / 2, (3, 6, 6, .35))
    # face
    r = R * .80
    f = Image.new('RGBA', (int(r * 4 + 8), int(r * 4 + 8)), (0, 0, 0, 0))
    d = ImageDraw.Draw(f)
    c = f.width / 2
    q = r * 2
    d.ellipse([c - q, c - q, c + q, c + q], fill=(252, 246, 230))
    d.ellipse([c - q * .95, c - q * .95, c + q * .95, c + q * .95], outline=(120, 96, 70), width=int(q * .012))
    for k in range(60):
        a = k * math.pi / 30
        l = .10 if k % 5 == 0 else .05
        d.line([(c + math.cos(a) * q * .94, c + math.sin(a) * q * .94), (c + math.cos(a) * q * (.94 - l), c + math.sin(a) * q * (.94 - l))], fill=(70, 54, 48), width=int(q * (.022 if k % 5 == 0 else .010)))
    fo = font(max(8, int(q * .235)), FONT_SERIF)
    for k in range(1, 13):
        a = -math.pi / 2 + k * math.pi / 6
        x, y = c + math.cos(a) * q * .70, c + math.sin(a) * q * .70
        d.text((x, y), str(k), font=fo, fill=(48, 36, 38), anchor='mm')
    f = f.resize((f.width // 2, f.height // 2), Image.LANCZOS)
    a = np.array(f)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    dd = np.hypot(xx - f.width / 2 - r * .05, yy - f.height / 2 - r * .08) / r
    a[..., :3] = (a[..., :3] * (1 - .42 * np.clip((dd - .82) / .22, 0, 1))[..., None]).astype(np.uint8)
    over_ = Image.fromarray(a)
    paste_at(im, over_, int(cx - f.width / 2), int(cy - f.height / 2))
    return im, cx, cy


def watch(R, t=0.0, face=None, look=(0, 0), talk=False, hm=(10, 10), spin=0.0):
    im, cx, cy = _watch(int(R))
    im = im.copy()
    d = ImageDraw.Draw(im)
    if face:
        obj_face(d, cx, cy - R * .12, R * .17, face, look, talk, cheeks=False)
        for sx in (-1, 1):
            d.ellipse([cx + sx * R * .42 - R * .09, cy + R * .10, cx + sx * R * .42 + R * .09, cy + R * .22], fill=(246, 160, 140))
    else:
        mn = hm[1] + spin * 60
        ma = -math.pi / 2 + mn * math.pi / 30
        ha = -math.pi / 2 + (hm[0] % 12 + hm[1] / 60 + spin) * math.pi / 6

        def hand(a, L, w, col):
            nx, ny = -math.sin(a) * w, math.cos(a) * w
            d.polygon([(cx + nx, cy + ny), (cx + math.cos(a) * L * .7 + nx * .8, cy + math.sin(a) * L * .7 + ny * .8), (cx + math.cos(a) * L, cy + math.sin(a) * L), (cx + math.cos(a) * L * .7 - nx * .8, cy + math.sin(a) * L * .7 - ny * .8), (cx - nx, cy - ny)], fill=col)
        for o, k in ((R * .025, 1), (0, 0)):
            cc = (170, 156, 140) if k else (40, 34, 48)
            cx0, cy0 = cx, cy
            cx += o
            cy += o * 1.6
            hand(ha, R * .42, R * .045, cc)
            hand(ma, R * .64, R * .032, cc)
            cx, cy = cx0, cy0
        s = -math.pi / 2 + int(t * 5) * math.pi / 30 * 5
        d.line([(cx - math.cos(s) * R * .15, cy - math.sin(s) * R * .15), (cx + math.cos(s) * R * .66, cy + math.sin(s) * R * .66)], fill=(214, 60, 50), width=max(2, int(R * .018)))
        d.ellipse([cx - R * .06, cy - R * .06, cx + R * .06, cy + R * .06], fill=(214, 160, 60))
    o = Ov(im, 0, 0, im.width, im.height)
    o.d.pieslice([cx - R * .74, cy - R * .74, cx + R * .74, cy + R * .74], 195, 262, fill=(255, 255, 255, 66))
    o.d.ellipse([cx - R * .55, cy - R * .50, cx + R * .85, cy + R * .9], fill=(0, 0, 0, 0))
    o.commit(1)
    return im


def watch_at(img, x, y, R, rot=0, s=1.0, shadow=(12, 22, 16, .42), **kw):
    """Place watch so the centre of its dial is at (x, y)."""
    sp = watch(R, **kw)
    if s != 1:
        sp = sp.resize((max(2, int(sp.width * s)), max(2, int(sp.height * s))), Image.BILINEAR)
    dy = sp.height / 2 - (sp.height - int(R) * 1.14 * s)
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    a = math.radians(rot)
    ox, oy = -dy * math.sin(a), -dy * math.cos(a)
    drop(img, sp, x - ox - sp.width / 2, y - oy * -1 * -1 - sp.height / 2 if False else y + dy * math.cos(a) - sp.height / 2, shadow)
    return x - math.sin(a) * R * 1.62 * s, y - math.cos(a) * R * 1.62 * s      # top of the bow


def chain(img, pts, r=17, col=GOLD):
    pts = np.array(pts, float)
    S = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    n = int(S[-1] / (r * 1.45))
    A, B = [], []
    for k in range(n + 1):
        s = k * r * 1.45
        x, y = np.interp(s, S, pts[:, 0]), np.interp(s, S, pts[:, 1])
        x2, y2 = np.interp(s + 3, S, pts[:, 0]), np.interp(s + 3, S, pts[:, 1])
        a = math.atan2(y2 - y, x2 - x) if (x2, y2) != (x, y) else 0
        (A if k % 2 else B).append((x, y, a))

    def f(d):
        for x, y, a in A:
            c, s = math.cos(a) * r * .9, math.sin(a) * r * .9
            d.line([(x - c, y - s), (x + c, y + s)], fill=dk(col, .8), width=int(r * .5))
        for x, y, a in B:
            c, s = math.cos(a), math.sin(a)
            q = [(x + math.cos(u) * r * c - math.sin(u) * r * .66 * s, y + math.cos(u) * r * s + math.sin(u) * r * .66 * c) for u in np.linspace(0, 2 * math.pi, 16)]
            d.line(q, fill=col, width=max(3, int(r * .42)), joint='curve')
    lit(img, f, r * .3, (4, 9, 5, .4), dark=.5, light=.6)


# ------------------------------------------------------------------ hero: giant close-up of the pocket
SCOOP = [(1230, 700), (1212, 860), (1160, 1040), (1070, 1210), (940, 1360), (780, 1470), (580, 1550), (340, 1600), (-60, 1640)]


def scoop_pts(off=0.0):
    p = []
    for a, b, c, e in zip([SCOOP[0]] + SCOOP[:-2], SCOOP[:-1], SCOOP[1:], SCOOP[2:] + [SCOOP[-1]]):
        for k in range(12):
            t = k / 12
            p.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - e[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + e[q]) * t ** 3) for q in (0, 1)))
    p.append(SCOOP[-1])
    p = np.array(p)
    if off:
        g = np.gradient(p, axis=0)
        n = np.stack([-g[:, 1], g[:, 0]], 1) / np.hypot(g[:, 0], g[:, 1])[:, None]
        p = p - n * off
    return p


PX0, PX1, PY = 262, 918, 905        # tiny pocket: left, right, top edge


@lru_cache(maxsize=8)
def hero_layers(col=BLUE):
    """(base plate, tiny pocket sprite, front panel sprite)"""
    dkc = dk(col, .80)
    base = denim_arr(PW, PH, dkc, 5, 9)
    # soft folds
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    base *= (1 + .10 * np.sin(xx / 210 + yy / 700))[..., None]
    b = np.dstack([np.clip(base, 0, 255), np.full((PH, PW), 255)]).astype(np.uint8)
    im = Image.fromarray(b, 'RGBA')
    # waistband
    wb = cloth(PW, 760, [[(-20, 430), (PW + 20, 410), (PW + 20, 690), (-20, 712)]], denim_arr(PW, 760, col, 8, 9), 26, stitches=[[(-10, 456), (PW + 10, 436)], [(-10, 684), (PW + 10, 662)]], sw=9, sl=30)
    top = cloth(PW, 460, [[(-20, -20), (PW + 20, -20), (PW + 20, 400), (-20, 420)]], denim_arr(PW, 460, dk(col, .55), 12, 9), 0)
    over(b, top, 0, 0)
    im = Image.fromarray(b, 'RGBA')
    drop(im, wb, 0, 0, (0, 22, 18, .6))
    # belt loop
    lp = cloth(170, 380, [[(18, 14), (152, 10), (150, 366), (22, 370)]], denim_arr(170, 380, lt(col, .05), 21, 9), 20, light=.3, stitches=[[(44, 20), (46, 364)], [(126, 18), (124, 362)]], sw=8)
    drop(im, lp, 170, 380, (14, 18, 14, .6))
    drop(im, rivet(34), 190 + 65 - 34, 408, (3, 6, 5, .5))
    # tiny pocket
    w, h = PX1 - PX0 + 60, 860
    X0, X1 = 30, w - 30
    poly = [(X0, 28), (X1, 20), (X1 - 22, 640), (X1 - 60, 820), (X0 + 60, 830), (X0 + 20, 640)]
    tex = denim_arr(w, h, lt(col, .10), 33, 9)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    fade = np.exp(-(((xx - w * .5) / 230) ** 2 + ((yy - 330) / 260) ** 2)) * .20 + np.exp(-((yy - 36) / 14) ** 2) * .22
    tex += (np.array([206, 220, 240], np.float32) - tex) * fade[..., None]
    pk = cloth(w, h, [poly], tex, 26, .45, .26, stitches=[[(X0 + 10, 62), (X1 - 8, 54)], [(X0 + 10, 100), (X1 - 8, 92)], [(X0 + 22, 40), (X0 + 40, 640), (X0 + 60, 800)], [(X1 - 22, 34), (X1 - 44, 640), (X1 - 70, 800)], [(X0 + 52, 124), (X0 + 68, 640), (X0 + 80, 800)], [(X1 - 52, 118), (X1 - 72, 640), (X1 - 90, 800)]], sw=9, sl=28)
    pk = Image.fromarray(pk, 'RGBA')
    # front panel
    s = scoop_pts()
    tex = denim_arr(PW, PH, col, 44, 9)
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    fd = np.exp(-(((xx - 760) / 420) ** 2 + ((yy - 2000) / 380) ** 2)) * .32
    tex += (np.array([190, 208, 236], np.float32) - tex) * fd[..., None]
    pn = cloth(PW, PH, [list(map(tuple, s)) + [(-60, PH + 40), (PW + 60, PH + 40), (PW + 60, 690), (1240, 690)]], tex, 30, .45, .30, stitches=[scoop_pts(-26), scoop_pts(-66)], sw=9, sl=30)
    pn = Image.fromarray(pn, 'RGBA')
    drop(pn, rivet(44), 1168, 716, None)
    return im, pk, pn


def fast_base(col):
    return hero_layers(col)[0]


def pocket_hero(img, t, col=BLUE, item=None, face=None, look=(0, 0), talk=False, riv=(1, 1), sq=0.0, wob=0.0, tint=None, eye=62, oy=0.0, sc=1.0, rot=0.0):
    """item: callable drawing something behind the tiny pocket's front. sq: squash (+ = stretched up). riv: per-rivet show flags."""
    b, pk, pn = hero_layers(col)
    img.paste(b, (0, 0))
    x, y = PX0 - 30, PY - 24
    if item:
        # dark mouth of the pocket
        lit(img, lambda d: d.ellipse([PX0 + 14, PY - 34, PX1 - 14, PY + 60], fill=dk(col, .20)), 8, None, dark=.2, light=.05)
        d = None
    if item:
        item(img)
    sp = pk
    if face or any(riv):
        sp = memo(('pkr', col, tuple(riv)), lambda: _riv(pk, riv))
        if face:
            sp = sp.copy()
            d = ImageDraw.Draw(sp)
            cx, cy = sp.width / 2, 226
            pocket_face(sp, d, cx, cy, eye, face, look, talk)
    if sq or wob:
        h2 = int(sp.height * (1 + sq))
        w2 = int(sp.width * (1 - sq * .5))
        sp = sp.resize((w2, h2), Image.BILINEAR)
        y -= (h2 - pk.height) * .9
        x += (pk.width - w2) / 2 + wob
    if sc != 1.0 or rot:
        c0 = (x + sp.width / 2, y + sp.height / 2)
        sp = sp.resize((int(sp.width * sc), int(sp.height * sc)), Image.BILINEAR)
        if rot:
            sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
        x, y = c0[0] - sp.width / 2, c0[1] - sp.height / 2
    drop(img, sp, x, y + oy, (int(12 + 30 * (sc - 1)), int(16 + 60 * (sc - 1)), 14 + 20 * max(0, sc - 1), .55))
    drop(img, pn, 0, 0, (-14, -16, 18, .55))


def _riv(pk, riv):
    sp = pk.copy()
    for k, x in enumerate((30 + 52, pk.width - 30 - 52)):
        if riv[k]:
            r = rivet(40)
            drop(sp, r, x - r.width / 2, 78 - r.height / 2, (3, 8, 6, .55))
        else:
            d = ImageDraw.Draw(sp)
            lit(sp, lambda q: q.ellipse([x - 15, 64, x + 15, 94], fill=(18, 24, 44)), 6, None, dark=.2, light=0)
            for a in range(0, 360, 40):
                r_ = math.radians(a)
                d.line([(x + math.cos(r_) * 13, 79 + math.sin(r_) * 13), (x + math.cos(r_ + .2) * 26, 79 + math.sin(r_ + .2) * 26)], fill=(206, 216, 232), width=3)
    return sp


def pocket_face(sp, d, cx, cy, e, face, look=(0, 0), talk=False):
    """Cartoon face stitched onto the pocket."""
    if face in ('happy', 'joy', 'smug', 'scared', 'sad', 'angry', 'sleep'):
        obj_face(d, cx, cy, e, face if face != 'smug' else 'happy', look, talk, cheeks=False)
    for sx in (-1, 1):
        if face not in ('angry', 'scared', 'sad'):
            o = Ov(sp, cx + sx * e * 2.5 - e, cy + e * .4, cx + sx * e * 2.5 + e, cy + e * 1.8)
            o.d.ellipse([e * .25, e * .3, e * 1.75, e * 1.1], fill=(255, 130, 130, 150))
            o.commit(5)


# ------------------------------------------------------------------ whole pair of jeans
def _leg(side, w=900):
    p = [(176, 120), (150, 260), (128, 430), (112, 900), (104, 1340), (408, 1352), (430, 900), (446, 560), (450, 120)]
    return p if side < 0 else [(w - x, y) for x, y in p]


@lru_cache(maxsize=30)
def jeans(view='front', col=BLUE, pockets=(1, 1), H=1400, old=False, stitchc=ORANGE):
    """Whole jeans, 900x1400 units scaled to height H. back view: pockets=(viewer-left, viewer-right)."""
    w, h = 900, 1400
    out = np.zeros((h, w, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    tex = denim_arr(w, h, col, 7, 5.0)
    for cx in (270, 630):
        fd = np.exp(-(((xx - cx) / 88) ** 2 + ((yy - 620) / 330) ** 2)) * (.10 if old else .34)
        tex += (np.array([196, 214, 240], np.float32) - tex) * fd[..., None]
    for side in (1, -1):
        L = _leg(side)
        f = (lambda x: x) if side < 0 else (lambda x: w - x)
        st = [[(f(124), 1300), (f(398), 1312)], [(f(168), 270), (f(148), 440), (f(132), 900), (f(124), 1300)]]
        a = cloth(w, h, [L], tex, 74, .50, .26, st, 4.4, stitchc, 13)
        over(out, a, 0, 0) if side == 1 else drop_np(out, a, (8, 6, 10, .5))
    im = Image.fromarray(out, 'RGBA')
    d = ImageDraw.Draw(im)
    if view == 'front':
        for side in (-1, 1):
            f = (lambda x: x) if side < 0 else (lambda x: w - x)
            cv = [(f(x), y) for x, y in bez((372, 128), (356, 300), (142, 330), 24)]
            fac = cloth(w, h, [cv + [(f(150), 260), (f(174), 126)]], denim_arr(w, h, dk(col, .72), 9, 5.0), 0)
            if side < 0:
                m0 = fac[..., 3].copy()
                tp = [(206, 182), (322, 176), (316, 330), (214, 332)]
                q = cloth(w, h, [tp], denim_arr(w, h, lt(col, .14), 13, 5.0), 9, .5, .3, [[(212, 194), (318, 188)], [(212, 204), (318, 198)], [(216, 184), (222, 320)], [(313, 180), (308, 320)]], 3.6, stitchc, 10)
                fi = Image.fromarray(fac, 'RGBA')
                drop(fi, q, 0, 0, (3, 5, 4, .6))
                for rx in (218, 312):
                    r = rivet(9)
                    drop(fi, r, rx - 9, 190 - 9, None)
                fac = np.array(fi)
                fac[..., 3] = np.minimum(fac[..., 3], m0)
            paste_at(im, Image.fromarray(fac, 'RGBA'), 0, 0)
            o = Ov(im, 0, 0, w, h)
            o.d.line([(x + (3 if side < 0 else -3), y - 5) for x, y in cv], fill=(8, 12, 30, 170), width=8)
            o.commit(3)
            a = np.array(im)
            stitch(a, [(x + (7 if side < 0 else -7), y + 8) for x, y in cv], 13, 5, 4.4, stitchc)
            stitch(a, [(x + (15 if side < 0 else -15), y + 19) for x, y in cv], 13, 5, 4.4, stitchc)
            im = Image.fromarray(a, 'RGBA')
            for x, y in ((372, 140), (158, 326)):
                drop(im, rivet(11), f(x) - 11, y - 11, (1, 3, 2, .5))
        a = np.array(im)
        stitch(a, bez((516, 130), (520, 440), (456, 486), 24), 13, 5, 4.4, stitchc)
        stitch(a, bez((502, 130), (506, 420), (454, 466), 24), 13, 5, 4.4, stitchc)
        im = Image.fromarray(a, 'RGBA')
    else:
        a = np.array(im)
        for o_ in (0, 12):
            stitch(a, [(166, 226 + o_), (450, 296 + o_), (734, 226 + o_)], 13, 5, 4.4, stitchc)
        stitch(a, [(444, 130), (444, 540)], 13, 5, 4.4, stitchc)
        im = Image.fromarray(a, 'RGBA')
        for k, x in enumerate((302, 598)):
            if pockets[k]:
                p = back_pocket(col, stitchc)
                drop(im, p, x - p.width / 2, 318, (4, 7, 6, .55))
    wb = cloth(w, 160, [[(178, 30), (722, 30), (728, 134), (172, 134)]], denim_arr(w, 160, lt(col, .04), 17, 5.0), 16, .4, .3, [[(180, 40), (720, 40)], [(176, 124), (724, 124)]], 4.4, stitchc, 13)
    drop(im, wb, 0, 0, (0, 7, 6, .5))
    for x in ((236, 372, 664) if view == 'front' else (210, 450, 690)):
        lp = cloth(44, 134, [[(6, 4), (38, 4), (38, 130), (6, 130)]], denim_arr(44, 134, lt(col, .1), 19, 5.0), 9, stitches=[[(13, 6), (13, 128)], [(31, 6), (31, 128)]], sw=3.6, sl=10, col=stitchc)
        drop(im, lp, x - 22, 18, (3, 5, 4, .5))
    if view == 'front':
        drop(im, button(26), 478 - 26, 82 - 26, (2, 5, 4, .5))
    else:
        lit(im, lambda q: q.rounded_rectangle([540, 44, 660, 118], 5, fill=(176, 118, 70)), 7, (2, 4, 3, .5))
        a = np.array(im)
        stitch(a, [(548, 52), (652, 52), (652, 110), (548, 110), (548, 52)], 9, 4, 3, (244, 226, 190))
        im = Image.fromarray(a, 'RGBA')
        if old:       # little cinch strap on the back
            lit(im, lambda q: q.polygon([(330, 176), (570, 176), (570, 206), (330, 206)], fill=dk(col, .9)), 8, (2, 5, 4, .5))
            lit(im, lambda q: q.rounded_rectangle([428, 166, 474, 216], 6, outline=(190, 194, 206), width=7), 4, (1, 3, 2, .5))
    if H != h:
        im = im.resize((int(w * H / h), int(H)), Image.LANCZOS)
    return im


def drop_np(base, a, sh):
    im = Image.fromarray(base, 'RGBA')
    drop(im, a, 0, 0, sh)
    base[...] = np.array(im)


@lru_cache(maxsize=16)
def back_pocket(col=BLUE, stitchc=ORANGE, s=1.0, period=5.0, big=False):
    """Plain back pocket (no brand stitching). s scales the art (use big for close-ups)."""
    w, h = int(236 * s), int(262 * s)
    q = lambda x, y: (x * s, y * s)
    poly = [q(10, 8), q(226, 8), q(214, 196), q(118, 250), q(22, 196)]
    k = 1.0 if not big else .55
    st = [[q(12, 18), q(224, 18)], [q(12, 34), q(224, 34)], [q(20, 14), q(31, 190), q(118, 239), q(205, 190), q(216, 14)], [q(31, 40), q(41, 184), q(118, 227), q(195, 184), q(205, 40)]]
    a = cloth(w, h, [poly], denim_arr(w, h, lt(col, .13), 23, period), 14 * s * k + 4, .45, .3, st, 4.4 * s * k + (0 if not big else 1.5), stitchc, 13 * s * k)
    return Image.fromarray(a, 'RGBA')


# ------------------------------------------------------------------ small props
@lru_cache(maxsize=4)
def gum(w=300):
    h = int(w * 1.35)
    im = Image.new('RGBA', (w + 20, h + 90), (0, 0, 0, 0))
    for k in range(4):          # sticks
        x = 26 + k * (w - 60) / 4
        lit(im, lambda d: d.rounded_rectangle([x, 8 + (k % 2) * 16, x + w * .2, 240], 7, fill=(226, 230, 238)), 9, (3, 3, 4, .4), light=.7)
        lit(im, lambda d: d.rectangle([x, 60 + (k % 2) * 16, x + w * .2, 240], fill=(255, 176, 200)), 9, None)
    lit(im, lambda d: d.rounded_rectangle([8, 84, w + 8, h + 80], 18, fill=(48, 178, 150)), 26, (4, 6, 6, .4), light=.5)
    lit(im, lambda d: d.polygon([(8, 210), (w + 8, 150), (w + 8, 300), (8, 360)], fill=(255, 246, 230)), 8, None)
    tx = outlined('GUM', int(w * .27), (238, 70, 120), 8, (255, 255, 255), shadow=False)
    put(im, tx, w / 2 + 8, 254, 1, 11)
    o = Ov(im, 0, 0, im.width, im.height)
    o.d.rounded_rectangle([24, 100, 42, h + 60], 9, fill=(255, 255, 255, 110))
    o.commit(2)
    return im


@lru_cache(maxsize=4)
def balm(w=150):
    h = int(w * 3.0)
    im = Image.new('RGBA', (w + 30, h + 20), (0, 0, 0, 0))
    lit(im, lambda d: d.rounded_rectangle([36, 12, w - 6, 190], 46, fill=(255, 150, 172)), 44, None, light=.6)
    lit(im, lambda d: d.rounded_rectangle([24, 110, w + 6, 190], 10, fill=(250, 250, 250)), 34, (0, 4, 4, .3))
    lit(im, lambda d: d.rounded_rectangle([12, 170, w + 18, h + 10], 16, fill=(240, 74, 116)), 56, (0, 4, 4, .3), light=.6)
    lit(im, lambda d: d.rectangle([12, 260, w + 18, 370], fill=(255, 226, 120)), 56, None, light=.5)
    lit(im, lambda d: [d.ellipse([w / 2 - 14 + a, 282 + b, w / 2 + 34 + a, 330 + b], fill=(226, 40, 60)) for a, b in ((-18, 12), (14, 4))], 16, None, light=.6)
    return im


@lru_cache(maxsize=16)
def phone(H=700, face=None, scr=0):
    w = int(H * .49)
    im = Image.new('RGBA', (w + 20, H + 20), (0, 0, 0, 0))
    lit(im, lambda d: [d.rounded_rectangle([w + 4, H * .22, w + 14, H * .34], 4, fill=(120, 110, 150))], 4, None)
    lit(im, lambda d: d.rounded_rectangle([6, 6, w + 8, H + 8], int(H * .075), fill=(150, 130, 196)), H * .03, None, light=.7)
    m = int(H * .022)
    s = Image.new('RGBA', (w - 2 * m, H - 2 * m), (0, 0, 0, 255))
    g = vgrad(s.width, s.height, [(0, '#ff9ac0'), (.45, '#a48cf0'), (1, '#4aa0f0')])
    s = to_img(g).convert('RGBA')
    ds = ImageDraw.Draw(s)
    for k in range(3):
        ds.ellipse([s.width * (.1 + k * .3) - 120, s.height * .78 + 30 * k, s.width * (.1 + k * .3) + 160, s.height * 1.2], fill=mix((120, 110, 230), (70, 190, 220), k / 2))
    if face is None:
        f = font(int(w * .30))
        ds.text((s.width / 2, s.height * .22), '3:15', font=f, fill=(255, 255, 255), anchor='mm')
    for k in range(0 if face else 2):
        lit(s, lambda d: d.rounded_rectangle([s.width * .08, s.height * (.62 + .13 * k), s.width * .92, s.height * (.73 + .13 * k)], 22, fill=(248, 246, 252)), 12, (0, 4, 5, .3), dark=.12)
        ds.ellipse([s.width * .13, s.height * (.645 + .13 * k), s.width * .13 + s.height * .06, s.height * (.705 + .13 * k)], fill=((255, 120, 150), (110, 200, 140))[k])
        for q in range(2):
            ds.rounded_rectangle([s.width * .34, s.height * (.65 + .13 * k + .03 * q), s.width * (.84 - .16 * q), s.height * (.664 + .13 * k + .03 * q)], 5, fill=(186, 182, 200))
    if face:
        obj_face(ds, s.width / 2, s.height * .72, w * .13, face, (0, .6), cheeks=False)
    ms = Image.new('L', s.size, 0)
    ImageDraw.Draw(ms).rounded_rectangle([0, 0, s.width - 1, s.height - 1], int(H * .058), fill=255)
    im.paste(s, (6 + m, 6 + m), ms)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([w / 2 - w * .11, 6 + m * 2, w / 2 + w * .11, 6 + m * 2 + H * .026], int(H * .013), fill=(20, 20, 30))
    o = Ov(im, 0, 0, im.width, im.height)
    o.d.polygon([(m + 10, H * .08), (w * .55, m + 6), (w * .28, H * .5), (m + 10, H * .62)], fill=(255, 255, 255, 34))
    o.commit(3)
    return im


@lru_cache(maxsize=4)
def magnet(w=520):
    im = Image.new('RGBA', (w + 20, int(w * 1.1)), (0, 0, 0, 0))
    th = w * .27

    def u(d, col, y1):
        d.pieslice([8, 8, w + 8, w + 8], 180, 360, fill=col)
        d.rectangle([8, w / 2 + 8, 8 + th, y1], fill=col)
        d.rectangle([w + 8 - th, w / 2 + 8, w + 8, y1], fill=col)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    u(d, (222, 50, 58), w)
    d.ellipse([8 + th, 8 + th, w + 8 - th, w + 8 - th], fill=(0, 0, 0, 0))
    d.rectangle([8 + th, w / 2 + 8, w + 8 - th, w], fill=(0, 0, 0, 0))
    im.alpha_composite(shade(lay, th * .5, .5, .5))
    lit(im, lambda d: [d.rectangle([x, w * .78, x + th, w * 1.04], fill=(214, 220, 230)) for x in (8, w + 8 - th)], th * .4, (0, 4, 4, .3), light=.7)
    return im


def bonnet(img, x, y, w):
    """Frilly baby bonnet above a pocket."""
    lit(img, lambda d: d.pieslice([x - w / 2, y - w * .42, x + w / 2, y + w * .42], 180, 360, fill=(255, 190, 210)), w * .12, (3, 8, 7, .4))
    lit(img, lambda d: [d.ellipse([x - w / 2 + k * w / 9 - w * .05, y - w * .06, x - w / 2 + k * w / 9 + w * .10, y + w * .08], fill=(255, 250, 250)) for k in range(9)], w * .04, (2, 5, 4, .35))
    for s in (-1, 1):
        lit(img, lambda d: d.polygon([(x, y - w * .40), (x + s * w * .16, y - w * .50), (x + s * w * .16, y - w * .30)], fill=(255, 120, 160)), w * .03, (2, 4, 3, .35))
    lit(img, lambda d: d.ellipse([x - w * .035, y - w * .435, x + w * .035, y - w * .365], fill=(255, 150, 180)), w * .03, None)


def pacifier(img, x, y, r):
    lit(img, lambda d: d.ellipse([x - r * .62, y + r * .1, x + r * .62, y + r * 1.34], outline=(110, 190, 240), width=int(r * .26)), r * .1, (2, 6, 5, .4))
    lit(img, lambda d: d.rounded_rectangle([x - r, y - r * .52, x + r, y + r * .52], r * .5, fill=(120, 200, 250)), r * .34, (2, 6, 5, .4), light=.6)
    lit(img, lambda d: d.ellipse([x - r * .36, y - r * .36, x + r * .36, y + r * .36], fill=(255, 226, 120)), r * .2, (1, 3, 3, .3), light=.6)


# ------------------------------------------------------------------ places
def _planks(d, x0, y0, x1, y1, c, seed, hh=64, vert=False):
    rng = np.random.default_rng(seed)
    n = y0 if not vert else x0
    while n < (y1 if not vert else x1):
        f = rng.uniform(.88, 1.08)
        cc = tuple(min(255, int(v * f)) for v in c)
        if vert:
            d.rectangle([n, y0, min(n + hh - 4, x1), y1], fill=cc)
        else:
            d.rectangle([x0, n, x1, min(n + hh - 4, y1)], fill=cc)
        n += hh


def floorboards(im, y0, c, seed=4):
    arr = np.array(im.convert('RGB')).astype(np.float32)
    rng = np.random.default_rng(seed)
    H_ = PH - y0
    yy, xx = np.mgrid[0:H_, 0:PW].astype(np.float32)
    z = 1 / (yy / H_ * .82 + .18)
    u = (xx - CX) * z / 170 + 100
    b = np.floor(u)
    sh = (np.sin(b * 12.9) * 43758.5) % 1
    gr = smooth_noise(H_, PW, 26, seed, 2)
    v = (.86 + .22 * sh + .14 * (gr - .5)) * (1 - .45 * (np.abs(u - b - .5) > .485)) * (1 - .30 * np.exp(-yy / 60))
    arr[y0:] = np.array(c, np.float32) * v[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')


def frame(im, x0, y0, x1, y1, c, inside):
    lit(im, lambda d: d.rounded_rectangle([x0, y0, x1, y1], 12, fill=c), 12, (8, 14, 12, .45))
    lit(im, lambda d: d.rectangle([x0 + 18, y0 + 18, x1 - 18, y1 - 18], fill=inside), 6, None, dark=.2, light=.05)


@cached
def bedroom_plate():
    """Teen bedroom: fairy lights, posters, clothes rail, desk, plants, sunset window."""
    im = Image.new('RGBA', (PW, PH), (150, 196, 206))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 96):
        d.rectangle([x, 0, x + 48, 1640], fill=(158, 204, 212))
    # window
    lit(im, lambda q: q.rounded_rectangle([60, 640, 470, 1220], 20, fill=(250, 246, 238)), 14, (8, 16, 14, .35))
    g = to_img(vgrad(350, 520, [(0, '#7cc6f2'), (.6, '#ffe0a8'), (1, '#ffb98a')])).convert('RGBA')
    im.paste(g, (90, 670))
    lit(im, lambda q: [q.ellipse([90 + a, 1060 - b, 270 + a, 1240], fill=c) for a, b, c in ((-60, 0, (110, 170, 110)), (90, 40, (90, 150, 100)), (200, 10, (120, 184, 116)))], 30, None)
    im.paste((250, 246, 238, 255), (90, 1190, 440, 1240))
    lit(im, lambda q: [q.rectangle([256, 660, 274, 1200], fill=(250, 246, 238)), q.rectangle([80, 900, 450, 916], fill=(250, 246, 238))], 6, (3, 5, 4, .3))
    lit(im, lambda q: q.rounded_rectangle([40, 1196, 490, 1236], 10, fill=(255, 252, 246)), 10, (0, 14, 10, .4))
    for s in (-1, 1):
        x = 265 + s * 215
        lit(im, lambda q: [q.rounded_rectangle([x - 60 + k * 30, 600, x - 24 + k * 30, 1330], 16, fill=(255, 158, 130)) for k in range(4)], 16, (5, 8, 8, .35))
    lit(im, lambda q: q.rounded_rectangle([0, 588, 540, 612], 12, fill=(196, 150, 90)), 10, (0, 8, 6, .4))
    # posters
    frame(im, 590, 640, 850, 990, (255, 255, 255), (250, 200, 80))
    lit(im, lambda q: [q.ellipse([640, 720, 800, 880], fill=(238, 96, 90)), q.polygon([(610, 970), (690, 860), (750, 930), (800, 880), (830, 970)], fill=(80, 120, 190))], 14, (3, 5, 5, .3))
    frame(im, 900, 580, 1110, 850, (60, 60, 80), (244, 170, 200))
    lit(im, lambda q: [q.rounded_rectangle([990, 640, 1020, 780], 10, fill=(255, 255, 255)), q.ellipse([940, 750, 1022, 820], fill=(255, 255, 255)), q.polygon([(1020, 640), (1070, 670), (1070, 710), (1020, 680)], fill=(255, 255, 255))], 10, (3, 5, 5, .3))
    # clothes rail
    lit(im, lambda q: [q.rounded_rectangle([600, 1060, 1290, 1080], 10, fill=(236, 200, 120)), q.rounded_rectangle([610, 1070, 630, 1660], 10, fill=(236, 200, 120)), q.rounded_rectangle([1262, 1070, 1282, 1660], 10, fill=(236, 200, 120))], 8, (6, 10, 8, .4))
    cl = [(240, 110, 120), (250, 206, 90), (90, 170, 160), (130, 120, 210), (240, 240, 246), (240, 150, 80)]
    for k, c in enumerate(cl):
        x = 660 + k * 98
        lit(im, lambda q: q.polygon([(x + 38, 1100), (x + 60, 1100), (x + 98, 1140), (x + 90, 1420 + 40 * (k % 2)), (x + 8, 1420 + 40 * (k % 2)), (x, 1140)], fill=c), 20, (5, 8, 8, .4))
        lit(im, lambda q: q.arc([x + 34, 1056, x + 64, 1106], 150, 400, fill=(120, 120, 130), width=6), 4, None)
    im = floorboards(im, 1650, (214, 168, 118), 4)
    lit(im, lambda q: q.rectangle([0, 1622, PW, 1660], fill=(250, 246, 240)), 10, (0, 10, 8, .4))
    # string lights
    pts = bez((-20, 470), (330, 640), (660, 480), 30) + bez((660, 480), (980, 640), (1320, 450), 30)
    ImageDraw.Draw(im).line(pts, fill=(70, 90, 90), width=5)
    for k in range(2, 60, 5):
        x, y = pts[k]
        c = [(255, 214, 110), (255, 150, 150), (150, 220, 255)][k // 5 % 3]
        lit(im, lambda q: q.ellipse([x - 14, y + 2, x + 14, y + 40], fill=c), 9, None, light=.7)
        glow_at(im, x, y + 22, 60, c, .7)
    # rug
    lit(im, lambda q: q.ellipse([80, 1860, PW - 80, 2240], fill=(250, 240, 224)), 30, (0, 10, 10, .35))
    lit(im, lambda q: q.ellipse([200, 1910, PW - 200, 2190], fill=(240, 150, 140)), 10, None, dark=.1, light=.05)
    lit(im, lambda q: q.ellipse([320, 1955, PW - 320, 2145], fill=(250, 240, 224)), 10, None, dark=.1, light=.05)
    im = dof(im, 1640, 5, 60)
    im = light_shafts(im, [[(120, 680), (440, 680), (1150, 2100), (560, 2100)]], (255, 224, 170), .30, 46)
    im = finish_plate(im.convert('RGB'), .30, 6)
    # sharp foreground plant
    lit(im, lambda q: [q.polygon([(1180 + 14 * math.cos(a), 1760), (1200 + 190 * math.cos(a), 1560 + 210 * math.sin(a) - 40), (1230 + 130 * math.cos(a), 1700 + 60 * math.sin(a))], fill=(66, 146, 96)) for a in np.linspace(math.pi * 1.02, math.pi * 1.95, 8)], 16, (5, 8, 6, .4))
    lit(im, lambda q: q.polygon([(1110, 1740), (1296, 1740), (1270, 1950), (1136, 1950)], fill=(238, 132, 96)), 34, (6, 12, 10, .45))
    return im


def _store(im, x0, x1, top, base, c, txt, tc, seed):
    lit(im, lambda q: q.rectangle([x0, top, x1, base], fill=c), 10, (12, 0, 14, .45))
    q = ImageDraw.Draw(im)
    for y in range(int(top), int(base), 46):
        q.line([(x0, y), (x1, y)], fill=dk(c, .80), width=4)
        q.line([(x0, y + 4), (x1, y + 4)], fill=lt(c, .12), width=2)
    lit(im, lambda d: d.rectangle([x0 - 16, top - 26, x1 + 16, top + 16], fill=lt(c, .3)), 10, (0, 10, 8, .4))
    lit(im, lambda d: d.rounded_rectangle([x0 + 24, top + 60, x1 - 24, top + 190], 10, fill=(250, 232, 190)), 12, (4, 9, 8, .4))
    w = x1 - x0 - 90
    s = 80
    while font(s, FONT_SERIF).getlength(txt) > w:
        s -= 3
    ImageDraw.Draw(im).text(((x0 + x1) / 2, top + 124), txt, font=font(s, FONT_SERIF), fill=tc, anchor='mm')
    n = 2
    for k in range(n):
        cx = x0 + (k + .5) * (x1 - x0) / n
        lit(im, lambda d: d.rounded_rectangle([cx - 62, top + 250, cx + 62, top + 450], 6, fill=lt(c, .4)), 8, (4, 6, 6, .4))
        lit(im, lambda d: d.rectangle([cx - 48, top + 264, cx + 48, top + 436], fill=(255, 210, 120)), 10, None, dark=.3)
        ImageDraw.Draw(im).line([(cx, top + 264), (cx, top + 436)], fill=lt(c, .4), width=7)
        ImageDraw.Draw(im).line([(cx - 48, top + 350), (cx + 48, top + 350)], fill=lt(c, .4), width=7)
    # porch roof, posts, door
    lit(im, lambda d: d.polygon([(x0 - 30, top + 520), (x1 + 30, top + 520), (x1 + 50, top + 580), (x0 - 50, top + 580)], fill=dk(c, .7)), 12, (0, 20, 16, .5))
    lit(im, lambda d: d.rectangle([(x0 + x1) / 2 - 80, top + 660, (x0 + x1) / 2 + 80, base], fill=dk(c, .5)), 10, None)
    for x in (x0 - 10, x1 - 14):
        lit(im, lambda d: d.rectangle([x, top + 580, x + 24, base], fill=lt(c, .2)), 10, (6, 8, 8, .4))


@cached
def west_plate():
    """1870s main street at golden hour (invented shops)."""
    im = to_img(vgrad(PW, PH, [(0, '#3f8fd0'), (.30, '#9ed4ee'), (.52, '#ffe3b0'), (.7, '#ffc98a'), (1, '#e0a468')])).convert('RGBA')
    glow_at(im, 660, 1050, 560, (255, 240, 190), .9)
    lit(im, lambda q: [q.ellipse([x - w, y - w * .34, x + w, y + w * .34], fill=(255, 252, 246)) for x, y, w in ((240, 420, 130), (340, 450, 160), (980, 330, 150), (1090, 360, 120))], 40, None, dark=.16)
    lit(im, lambda q: q.polygon([(-40, 1420), (160, 1110), (300, 1110), (420, 1300), (620, 1200), (740, 1200), (860, 1330), (1010, 1080), (1160, 1080), (1340, 1420)], fill=(206, 128, 96)), 50, None)
    lit(im, lambda q: q.polygon([(-40, 1480), (300, 1330), (640, 1400), (1000, 1310), (1340, 1470), (1340, 1700), (-40, 1700)], fill=(178, 130, 86)), 40, None)
    _store(im, 10, 480, 700, 1680, (190, 96, 70), 'DRY GOODS', (110, 40, 30), 1)
    _store(im, 830, 1286, 780, 1680, (86, 134, 128), 'HARDWARE', (36, 74, 76), 2)
    arr = np.array(im.convert('RGB')).astype(np.float32)
    H_ = PH - 1660
    n = smooth_noise(H_, PW, 90, 5, 4)
    n2 = smooth_noise(H_, PW, 8, 6, 1)
    arr[1660:] = np.array([222, 170, 112], np.float32) * (.78 + .34 * n + .10 * n2)[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    lit(im, lambda q: [q.rectangle([-20, 1630, 510, 1690], fill=(150, 104, 70)), q.rectangle([800, 1630, PW + 20, 1690], fill=(150, 104, 70))], 12, (0, 14, 12, .5))
    im = dof(im, 1660, 5, 50)
    im = light_shafts(im, [[(560, 900), (760, 900), (1300, 2200), (200, 2200)]], (255, 226, 160), .22, 80)
    im = finish_plate(im.convert('RGB'), .32, 9)
    rng = np.random.default_rng(4)
    for _ in range(26):
        x, y, r = rng.uniform(0, PW), rng.uniform(1700, 2290), rng.uniform(6, 18)
        lit(im, lambda q: q.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(176, 130, 92)), r * .5, (2, 5, 4, .35))
    for x, y in ((90, 1790), (1190, 1840)):        # barrels
        barrel(im, x, y)
    return im


def barrel(im, x, y, s=1.0):
    lit(im, lambda q: q.polygon([(x - 80 * s, y - 230 * s), (x + 80 * s, y - 230 * s), (x + 100 * s, y - 110 * s), (x + 80 * s, y), (x - 80 * s, y), (x - 100 * s, y - 110 * s)], fill=(160, 100, 58)), 60 * s, (8, 10, 12, .45))
    d = ImageDraw.Draw(im)
    for k in (-50, -18, 16, 50):
        d.line([(x + k * s, y - 226 * s), (x + k * 1.25 * s, y - 110 * s), (x + k * s, y - 4)], fill=(104, 62, 38), width=int(5 * s))
    lit(im, lambda q: [q.rounded_rectangle([x - w * s, y - h * s, x + w * s, y - (h - 26) * s], 8, fill=(110, 112, 124)) for w, h in ((88, 206), (102, 128), (88, 50))], 10 * s, (0, 4, 4, .4), light=.6)


@cached
def tailor_plate():
    """1870s tailor shop: fabric bolts, spools, window, warm lamp."""
    im = Image.new('RGBA', (PW, PH), (104, 66, 48))
    d = ImageDraw.Draw(im)
    _planks(d, 0, 0, PW, 1700, (150, 98, 66), 3, 82, True)
    rng = np.random.default_rng(6)
    cols = [(62, 92, 150), (196, 160, 110), (176, 72, 62), (92, 130, 104), (222, 196, 150), (70, 80, 120), (150, 110, 84)]
    for r, y in enumerate((640, 900, 1160)):
        for k in range(8):
            x = 30 + k * 104
            c = cols[(k * 3 + r * 2) % 7]
            hh = 160 + 20 * ((k + r) % 3)
            lit(im, lambda q: q.rounded_rectangle([x, y - hh, x + 92, y], 24, fill=c), 34, (5, 4, 7, .4))
            lit(im, lambda q: [q.ellipse([x + 26, y - hh + 8, x + 66, y - hh + 34], fill=dk(c, .6))], 6, None)
        lit(im, lambda q: q.rectangle([0, y, 880, y + 30], fill=(112, 68, 42)), 12, (0, 18, 12, .5))
    lit(im, lambda q: q.rounded_rectangle([930, 560, 1260, 1230], 14, fill=(116, 72, 46)), 14, (10, 14, 14, .4))
    im.paste(to_img(vgrad(274, 600, [(0, '#bfe4ff'), (.6, '#fff2cf'), (1, '#ffd89a')])).convert('RGBA'), (958, 594))
    lit(im, lambda q: [q.rectangle([1088, 590, 1102, 1200], fill=(116, 72, 46)), q.rectangle([950, 880, 1240, 894], fill=(116, 72, 46))], 6, None)
    # hanging lamp
    ImageDraw.Draw(im).line([(560, 0), (560, 300)], fill=(50, 34, 30), width=8)
    lit(im, lambda q: q.polygon([(500, 300), (620, 300), (700, 400), (420, 400)], fill=(60, 110, 96)), 24, (0, 12, 10, .4))
    glow_at(im, 560, 420, 300, (255, 214, 130), .9)
    im = floorboards(im, 1690, (150, 98, 62), 8)
    im = dof(im, 1680, 6, 50)
    im = light_shafts(im, [[(960, 600), (1230, 600), (760, 2200), (120, 2200)]], (255, 232, 180), .34, 50)
    return finish_plate(im.convert('RGB'), .36, 12)


@cached
def field_plate():
    """Sunny farmyard with a clothesline."""
    im = to_img(vgrad(PW, PH, [(0, '#2f8fe0'), (.45, '#a9e0fa'), (.62, '#e8f8f0'), (1, '#e8f8f0')])).convert('RGBA')
    lit(im, lambda q: [q.ellipse([x - w, y - w * .36, x + w, y + w * .36], fill=(255, 255, 255)) for x, y, w in ((200, 560, 150), (320, 600, 170), (420, 570, 110), (1010, 420, 140), (1130, 460, 170), (700, 860, 110), (790, 880, 130))], 50, None, dark=.14)
    lit(im, lambda q: [q.ellipse([-400, 1370, 760, 2300], fill=(122, 190, 104)), q.ellipse([500, 1330, 1800, 2300], fill=(104, 176, 96))], 60, None)
    # barn
    lit(im, lambda q: q.polygon([(930, 1440), (930, 1240), (1000, 1150), (1070, 1110), (1140, 1150), (1210, 1240), (1210, 1440)], fill=(206, 70, 60)), 20, (8, 6, 10, .4))
    lit(im, lambda q: [q.rectangle([1030, 1320, 1110, 1440], fill=(250, 244, 236)), q.rectangle([1046, 1190, 1094, 1236], fill=(250, 244, 236))], 6, None)
    im = dof(im, 1480, 5, 70)
    arr = np.array(im.convert('RGB')).astype(np.float32)
    y0 = 1560
    H_ = PH - y0
    n = smooth_noise(H_, PW, 60, 5, 4)
    g = cv2.resize(np.random.default_rng(3).normal(0, 1, (H_ // 12, PW // 3)).astype(np.float32), (PW, H_))
    k = np.clip(np.arange(H_) / 60, 0, 1)[:, None, None]
    arr[y0:] = arr[y0:] * (1 - k) + k * np.array([110, 182, 82], np.float32) * (.80 + .28 * n + .07 * g)[..., None]
    im = finish_plate(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), .26, 3)
    for x in (54, PW - 54):
        lit(im, lambda q: [q.rounded_rectangle([x - 22, 560, x + 22, 2010], 10, fill=(164, 108, 66)), q.rounded_rectangle([x - 90, 610, x + 90, 646], 10, fill=(164, 108, 66))], 16, (12, 14, 12, .4))
    rng = np.random.default_rng(9)
    for _ in range(46):
        x, y = rng.uniform(0, PW), rng.uniform(1720, 2290)
        s = 6 + (y - 1700) / 60
        c = [(255, 255, 255), (255, 210, 80), (255, 140, 170)][rng.integers(0, 3)]
        lit(im, lambda q: [q.ellipse([x + math.cos(a) * s - s * .7, y + math.sin(a) * s - s * .7, x + math.cos(a) * s + s * .7, y + math.sin(a) * s + s * .7], fill=c) for a in np.linspace(0, 5.03, 5)], s * .4, (2, 5, 4, .3))
        ImageDraw.Draw(im).ellipse([x - s * .5, y - s * .5, x + s * .5, y + s * .5], fill=(240, 170, 60))
    return im


@cached
def war_plate():
    """1940s home-front workshop: scrap metal drive, bunting, poster, big windows."""
    im = Image.new('RGBA', (PW, PH), (78, 92, 104))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(5)
    for r, y in enumerate(range(0, 1700, 58)):
        for k in range(-1, 11):
            x = k * 140 + (r % 2) * 70
            f = rng.uniform(.88, 1.1)
            d.rounded_rectangle([x + 3, y + 3, x + 136, y + 54], 5, fill=tuple(int(v * f) for v in (112, 128, 142)))
    for x0 in (40, 900):
        lit(im, lambda q: q.rectangle([x0, 620, x0 + 350, 1240], fill=(64, 76, 86)), 14, (0, 8, 10, .4))
        for i in range(3):
            for j in range(4):
                im.paste(to_img(vgrad(98, 138, [(0, '#dcefff'), (1, '#ffe9bd')])).convert('RGBA'), (x0 + 16 + i * 112, 638 + j * 150))
    frame(im, 450, 660, 850, 1200, (70, 60, 56), (250, 232, 196))
    lit(im, lambda q: q.ellipse([540, 730, 760, 950], fill=(206, 70, 60)), 20, None, dark=.2)
    r = bump(74, lambda q: .2 * (1 - sm(.86, 1, q)) - .3 * sm(.44, .36, q), (170, 178, 190))
    drop(im, r, 650 - 78, 840 - 78, (3, 6, 6, .4))
    ImageDraw.Draw(im).text((650, 1020), 'SAVE', font=font(90), fill=(46, 60, 96), anchor='mm')
    ImageDraw.Draw(im).text((650, 1110), 'METAL', font=font(90), fill=(206, 70, 60), anchor='mm')
    for k in range(9):
        x = k * 150 - 20
        lit(im, lambda q: q.polygon([(x, 500 + 20 * math.sin(k)), (x + 130, 500 + 20 * math.sin(k + 1)), (x + 65, 610)], fill=[(206, 70, 60), (246, 240, 228), (60, 90, 160)][k % 3]), 12, (3, 6, 6, .4))
    arr = floorboards(im, 1690, (126, 118, 112), 14)
    im = dof(arr, 1680, 5, 50)
    im = light_shafts(im, [[(60, 640), (380, 640), (900, 2200), (380, 2200)], [(920, 640), (1240, 640), (1700, 2200), (1240, 2200)]], (255, 240, 200), .28, 46)
    return finish_plate(im.convert('RGB'), .38, 15)


@cached
def warp_plate():
    im = rays_plate((62, 54, 140), (92, 78, 190), 26, CX, 1080, .2, .45)
    return halftone(im, CX, 1080, col=(190, 170, 255), a=.28, glow=.75)


def scrap(img, cx, base, n=16, seed=3, w=430):
    rng = np.random.default_rng(seed)
    for k in range(n):
        x = cx + rng.uniform(-1, 1) * w * (1 - k / n * .6)
        y = base - k / n * 260 - rng.uniform(0, 30)
        c = [(176, 184, 196), (150, 158, 172), (206, 146, 96), (196, 200, 210)][k % 4]
        q = k % 4
        if q == 0:        # pan
            lit(img, lambda d: [d.rounded_rectangle([x + 60, y - 50, x + 190, y - 30], 10, fill=dk(c, .7)), d.chord([x - 80, y - 120, x + 80, y + 10], 0, 180, fill=c), d.rectangle([x - 80, y - 72, x + 80, y - 54], fill=c)], 24, (6, 9, 8, .45), light=.7)
        elif q == 1:      # can
            lit(img, lambda d: d.rounded_rectangle([x - 44, y - 110, x + 44, y], 12, fill=c), 34, (6, 9, 8, .45), light=.7)
            lit(img, lambda d: d.ellipse([x - 42, y - 120, x + 42, y - 92], fill=dk(c, .7)), 8, None, light=.5)
        elif q == 2:      # pot
            lit(img, lambda d: [d.rounded_rectangle([x - 80, y - 110, x + 80, y], 26, fill=c), d.rounded_rectangle([x - 110, y - 92, x + 110, y - 70], 10, fill=dk(c, .8))], 40, (6, 9, 8, .45), light=.6)
        else:             # gear/nut
            r = 52
            lit(img, lambda d: d.polygon([(x + math.cos(a) * r, y - 40 + math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], fill=c), 14, (5, 8, 7, .45), light=.6)
            lit(img, lambda d: d.ellipse([x - 22, y - 62, x + 22, y - 18], fill=dk(c, .35)), 6, None)


@lru_cache(maxsize=24)
def _tiny(w, col):
    h = int(w * 1.16)
    k = w / 420
    poly = [(8 * k, 14 * k), (412 * k, 14 * k), (398 * k, 420 * k), (380 * k, 462 * k), (330 * k, 478 * k), (90 * k, 478 * k), (40 * k, 462 * k), (22 * k, 420 * k)]
    a = cloth(w, h, [poly], denim_arr(w, h, lt(col, .10), 41, 7), 18 * k, .45, .3, [[(12 * k, 34 * k), (408 * k, 34 * k)], [(12 * k, 60 * k), (408 * k, 60 * k)], [(24 * k, 24 * k), (38 * k, 418 * k), (56 * k, 448 * k), (94 * k, 462 * k), (326 * k, 462 * k), (364 * k, 448 * k), (382 * k, 418 * k), (396 * k, 24 * k)]], 7 * k, ORANGE, 20 * k)
    im = Image.fromarray(a, 'RGBA')
    for x in (44, 376):
        r = rivet(int(24 * k))
        drop(im, r, x * k - r.width / 2, 47 * k - r.height / 2, (2, 4, 4, .5))
    return im


def tiny(w=420, face='happy', look=(0, 0), talk=False, col=BLUE):
    im = _tiny(int(w), col).copy()
    pocket_face(im, ImageDraw.Draw(im), w / 2, w * .52, w * .098, face, look, talk)
    return im


def poke(img, y, skin=(226, 170, 125), sleeve=(250, 190, 60), wig=0.0):
    """Hand from above trying to squeeze into the tiny pocket; y = fingertip height."""
    f = lambda q: lit(img, q, 44, (8, 14, 12, .42))
    lit(img, lambda d: d.line([(612, y - 470), (612 + wig * .4, y - 130)], fill=skin, width=92), 44, None)
    f(lambda d: [d.line([(540, y - 440), (536 + wig, y - 60)], fill=skin, width=88), d.ellipse([492 + wig, y - 104, 580 + wig, y - 16], fill=skin)])
    f(lambda d: [d.line([(650, y - 440), (652 - wig, y - 30)], fill=skin, width=88), d.ellipse([608 - wig, y - 74, 696 - wig, y + 14], fill=skin)])
    f(lambda d: [d.line([(450, y - 520), (330, y - 400), (300, y - 300)], fill=skin, width=84, joint='curve'), d.ellipse([258, y - 342, 342, y - 258], fill=skin)])
    f(lambda d: [d.line([(735, y - 480), (800, y - 330)], fill=skin, width=80), d.ellipse([760, y - 370, 840, y - 290], fill=skin)])
    lit(img, lambda d: d.rounded_rectangle([430, y - 760, 780, y - 400], 110, fill=skin), 90, (8, 14, 12, .4))
    lit(img, lambda d: d.rounded_rectangle([420, y - 2300, 790, y - 660], 60, fill=sleeve), 90, (0, 14, 12, .4))
    lit(img, lambda d: d.rounded_rectangle([404, y - 720, 806, y - 640], 34, fill=dk(sleeve, .85)), 34, (0, 10, 8, .4))
    lit(img, lambda d: [d.rounded_rectangle([516 + wig, y - 78, 556 + wig, y - 30], 18, fill=lt(skin, .45)), d.rounded_rectangle([632 - wig, y - 48, 672 - wig, y], 18, fill=lt(skin, .45))], 8, None)


def pickaxe(L=520):
    im = Image.new('RGBA', (L + 60, L + 60), (0, 0, 0, 0))
    c = im.width / 2
    lit(im, lambda d: d.rounded_rectangle([c - 17, 40, c + 17, L + 40], 14, fill=(170, 110, 62)), 16, None)
    pts = bez((c - L * .40, 170), (c, 0), (c + L * .40, 170), 24)
    lit(im, lambda d: d.polygon(pts + bez((c + L * .40, 170), (c, 96), (c - L * .40, 170), 24), fill=(156, 164, 178)), 20, (3, 6, 6, .4), light=.7)
    lit(im, lambda d: d.rounded_rectangle([c - 34, 50, c + 34, 122], 10, fill=(120, 128, 142)), 14, (2, 4, 4, .4))
    return im


def poke_small(img, tipx, tipy, wig=0.0, s=.60):
    im = Image.new('RGBA', (760, 1560), (0, 0, 0, 0))
    lay = Image.new('RGBA', (1000, 2360), (0, 0, 0, 0))
    poke(lay, 2330, wig=wig)
    d = ImageDraw.Draw(lay)
    for x in (520, 605, 690):
        d.arc([x - 34, 1864, x + 34, 1912], 200, 340, fill=(180, 124, 86), width=8)
    lay = lay.crop((230, 0, 870, 2360)).resize((int(640 * s), int(2360 * s)), Image.LANCZOS)
    drop(img, lay, tipx - (595 - 230) * s, tipy - 2330 * s, (14, 18, 14, .5))


def crate(img, x, y0, y1, w):
    """Open wooden crate; draw things first, then the crate front."""
    lit(img, lambda d: d.rectangle([x - w / 2, y0, x + w / 2, y1], fill=(120, 78, 48)), 18, (10, 18, 16, .5))
    n = 3
    h = (y1 - y0) / n
    for k in range(n):
        lit(img, lambda d: d.rounded_rectangle([x - w / 2 - 6, y0 + k * h + 4, x + w / 2 + 6, y0 + (k + 1) * h - 6], 8, fill=((190, 134, 84), (178, 122, 76), (196, 140, 90))[k]), 16, (0, 6, 6, .45))
        ImageDraw.Draw(img).line([(x - w / 2 + 40, y0 + (k + .5) * h), (x + w / 2 - 60, y0 + (k + .55) * h)], fill=(150, 100, 62), width=4)
    lit(img, lambda d: [d.rounded_rectangle([x + s * w / 2 - 34, y0 - 8, x + s * w / 2 + 34, y1 + 6], 8, fill=(166, 112, 68)) for s in (-1, 1)], 16, (4, 6, 6, .45))
    lit(img, lambda d: [d.ellipse([x + s * w / 2 - 8, y0 + (k + .5) * h - 8, x + s * w / 2 + 8, y0 + (k + .5) * h + 8], fill=(90, 94, 104)) for s in (-1, 1) for k in range(n)], 6, None, light=.6)


def wearing(img, look, x, floor, t, q, scale=1.3, **kw):
    """Person pulling jeans on: jeans grow up from the feet (q 0..1) and tuck under the shirt hem."""
    from scenes import paste_person
    look = dict(look, bottom=(248, 176, 196))
    spr, anc = person(**look, scale=scale, **kw)
    fx, fy = anc['feet']
    ox, oy = paste_person(img, spr, anc, x, floor)
    hem = int(fy - 262 * scale)
    if q > .02:
        sole = int(fy - 26 * scale)
        full = sole - hem + 90
        jn = memo('jw', lambda: jeans('front', BLUE, H=1400).crop((100, 28, 800, 1356)))
        j = jn.resize((int(268 * scale), max(8, int(full * q))), Image.LANCZOS)
        drop(img, j, x - j.width / 2, floor - 26 * scale - j.height, (4, 8, 8, .4))
        for sx in (-1, 1):
            pass
        shoes = spr.crop((0, sole - 4, spr.width, spr.height))
        paste_at(img, shoes, ox, oy + sole - 4)
    top = spr.crop((0, 0, spr.width, hem))
    drop(img, top, ox, oy, (0, 12, 10, .5))
    return {k: (v[0] + ox, v[1] + oy) for k, v in anc.items() if k != 'height'}

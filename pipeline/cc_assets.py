"""Artwork for: Why Are Candy Canes Shaped Like a Hook? Everything original, no logos or real likenesses."""
import math
from functools import lru_cache
import cv2
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX, plate_img
from scenes import catmull, finish_plate, wood_floor, dk, lt, put, floor_shadow, P, person, PRESETS, paste_person, cached
from kk_assets import _ss, _down, Ov, jfont, outlined, pop_text, rays_plate, SSX, confetti, snow
from polish import shade, shade_np, lit, drop, dof, light_shafts, halftone, over
from xb_assets import INK, u_, mix, bez, thick, obj_face, glow_at, santa_hat, hat_on, room_plate, put_tree, gifts, tree_sprite, fire, night

GIRL = dict(PRESETS['girl'], top=(46, 150, 120), bottom=(60, 80, 140))
BOY = dict(PRESETS['boy'], hat=None, top=(240, 176, 60), hair='messy', hair_color=(70, 48, 36))
GRAN = dict(PRESETS['grandma'], top=(150, 84, 160))
MOM = dict(PRESETS['woman'], top=(214, 92, 70), dress=False)
DAD = dict(PRESETS['boss'], tie=None, top=(70, 110, 170))
HIST = dict(PRESETS['woman'], skin='light', hair='bun', hair_color=(150, 70, 40), top=(196, 140, 70), dress=False, glasses=True, bottom=(70, 56, 60))
LEADER = dict(skin='light', hair='messy', hair_color=(176, 170, 168), top=(112, 38, 70), bottom=(50, 34, 44), dress=True, mustache=True)
CHOIR = [dict(skin='light', hair='short', hair_color=(196, 146, 80), top=(190, 48, 52), bottom=(60, 40, 40), dress=True, child=True),
         dict(skin='tan', hair='curly', hair_color=(80, 50, 34), top=(190, 48, 52), bottom=(60, 40, 40), dress=True, child=True),
         dict(skin='light', hair='ponytail', hair_color=(120, 74, 40), top=(190, 48, 52), bottom=(60, 40, 40), dress=True, child=True)]
SHEP = dict(skin='tan', hair='short', hair_color=(74, 50, 34), top=(140, 104, 66), bottom=(90, 66, 46), dress=True)
WORK_A = dict(skin='brown', hair='bun', hair_color=(40, 28, 24), top=(120, 178, 214), bottom=(70, 80, 110), apron=(250, 248, 240))
WORK_B = dict(PRESETS['chef'], mustache=False, apron=(250, 248, 240), top=(230, 150, 90), hat=None)
OWNER = dict(PRESETS['boss'], skin='light', hair='side', hair_color=(110, 84, 60), top=(120, 84, 60), tie=(190, 60, 60), mustache=True)
PRIEST = dict(skin='light', hair='side', hair_color=(66, 46, 36), top=(40, 40, 50), bottom=(34, 34, 42), glasses=True)
RED, WHT = np.array([222, 26, 44.]), np.array([255, 250, 246.])


# ------------------------------------------------------------ the star of the show: a ray-shaded peppermint tube
def cane_pts(L, R, bend=1.0, tip=0.35):
    """Straight stem of length L going up, then an arc that would be a full crook of radius R when bend=1. Hook opens to the right."""
    n = 260
    arc = math.pi * R * 1.03
    tl = R * tip
    tot = L + arc + tl
    x = y = 0.0
    th = -math.pi / 2
    pts = [(0.0, 0.0)]
    ds = tot / n
    for k in range(n):
        s = (k + 0.5) * ds
        if L < s < L + arc:
            th += bend * math.pi * 1.03 / arc * ds
        x += math.cos(th) * ds
        y += math.sin(th) * ds
        pts.append((x, y))
    return np.array(pts)


def tube(pts, r, pitch=None, stripes=True, seed=0, col=RED, cut=(0, 1)):
    """Render a glossy striped candy tube along pts. Returns (RGBA uint8 array, offset xy)."""
    ss = 2
    pitch = pitch or r * 5.0
    pts = np.asarray(pts, float)
    # dense resample
    seg = np.hypot(*np.diff(pts, axis=0).T)
    S = np.r_[0, np.cumsum(seg)]
    m = max(60, int(S[-1] / 1.5))
    sv = np.linspace(S[-1] * cut[0], S[-1] * cut[1], m)
    px = np.interp(sv, S, pts[:, 0])
    py = np.interp(sv, S, pts[:, 1])
    tx, ty = np.gradient(px), np.gradient(py)
    q = np.hypot(tx, ty) + 1e-9
    tx, ty = tx / q, ty / q
    pad = int(r + 6)
    x0, y0 = int(px.min()) - pad, int(py.min()) - pad
    w, h = int(px.max()) + pad - x0, int(py.max()) + pad - y0
    mask = np.zeros((h * ss, w * ss), np.uint8)
    cv2.polylines(mask, [np.stack([(px - x0) * ss, (py - y0) * ss], 1).astype(np.int32)], False, 255, int(2 * r * ss + 6))
    yy, xx = np.nonzero(mask)
    X, Y = xx / ss + x0, yy / ss + y0
    d, idx = cKDTree(np.stack([px, py], 1)).query(np.stack([X, Y], 1))
    vx, vy = (X - px[idx]) / r, (Y - py[idx]) / r
    off = tx[idx] * vy - ty[idx] * vx
    along = tx[idx] * vx + ty[idx] * vy
    rr = np.clip(vx * vx + vy * vy, 0, 1)
    nz = np.sqrt(1 - rr)
    rgb = np.repeat(WHT[None], len(X), 0)
    if stripes:
        th = np.arcsin(np.clip(off, -1, 1))
        ph = ((sv[idx] + along * r) / pitch + th / (2 * math.pi) * 1.15) % 1

        def band(a, b, e=0.012):
            return np.clip((ph - a) / e, 0, 1) * np.clip((b - ph) / e, 0, 1)
        k = np.maximum.reduce([band(0.05, 0.43), band(0.56, 0.62), band(0.74, 0.80)])[:, None]
        rgb = rgb * (1 - k) + col[None] * k
    lx, ly, lz = -0.52, -0.58, 0.63
    dif = np.clip(vx * lx + vy * ly + nz * lz, 0, 1)
    sh = (0.50 + 0.56 * dif)[:, None]
    tint = np.array([1.0, 0.985, 1.02])
    rgb = rgb * sh * tint
    # bounce light from below-right
    b = np.clip(vx * 0.6 + vy * 0.65 + nz * 0.1, 0, 1) ** 2.2
    rgb += (np.array([255, 170, 150.]) - rgb) * (b * 0.30)[:, None]
    # gloss: broad + sharp streak
    hz = np.clip(vx * -0.33 + vy * -0.40 + nz * 0.855, 0, 1)
    sp = 0.35 * hz ** 14 + 0.80 * np.clip(hz ** 90, 0, 1)
    rgb += (255 - rgb) * np.clip(sp, 0, 1)[:, None]
    al = np.clip((1 - d / r) * r * ss * 0.8, 0, 1)
    out = np.zeros((h * ss, w * ss, 4), np.float32)
    out[yy, xx, :3] = np.clip(rgb, 0, 255) * al[:, None]
    out[yy, xx, 3] = al * 255
    out = cv2.resize(out, (w, h), interpolation=cv2.INTER_AREA)
    a = np.maximum(out[..., 3:], 1e-3)
    out[..., :3] = np.clip(out[..., :3] / a * 255, 0, 255)
    return out.astype(np.uint8), (x0, y0)


@lru_cache(maxsize=160)
def _cane(L, R, r, bend, stripes, cut, green=False):
    arr, o = tube(cane_pts(L, R, bend), r, stripes=stripes, cut=cut, col=np.array([34, 140, 74.]) if green else RED)
    return Image.fromarray(arr), o


def cane(H=1000, bend=1.0, stripes=True, face=None, look=(0, 0), talk=False, cut=(0, 1), fat=1.0, green=False):
    """Upright cane sprite about H tall. Returns PIL sprite."""
    H = int(H)
    R = H * 0.155
    r = H * 0.052 * fat
    sp, o = _cane(H * 0.79, R, r, round(bend, 2), stripes, cut, green)
    if face:
        sp = sp.copy()
        im = Image.new('RGBA', (int(r * 8), int(r * 8)), (0, 0, 0, 0))
        obj_face(ImageDraw.Draw(im), r * 4, r * 3.2, r * 0.36, face, look, talk, cheeks=False)
        paste_at(sp, im, int(-o[0] - r * 4), int(-H * 0.60 - o[1] - r * 4))
    return sp


def put_cane(img, sp, cx, cy, s=1.0, rot=0.0, shadow=True):
    if s != 1.0:
        sp = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.BILINEAR)
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    if shadow:
        drop(img, sp, cx - sp.width / 2, cy - sp.height / 2, (16, 26, 16, 0.42))
    else:
        paste_at(img, sp, int(cx - sp.width / 2), int(cy - sp.height / 2))


def hold(img, hand, H, rot=0, stripes=True, frac=0.62, bend=1.0, flip=False, fist=None, s=1.0):
    """Cane held in a hand: the point 'frac' of the way down the stem sits on the hand."""
    sp = cane(H, bend, stripes)
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    r = H * 0.052
    sx = (r + 6) if not flip else sp.width - (r + 6)
    sy = sp.height * frac
    a = math.radians(rot)
    dx, dy = sx - sp.width / 2, sy - sp.height / 2
    ox, oy = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
    put_cane(img, sp, hand[0] - ox, hand[1] - oy, 1.0, rot)
    if fist:
        lit(img, lambda d: [d.rounded_rectangle([hand[0] - 46 * s, hand[1] - 34 * s + k * 23 * s, hand[0] + 34 * s, hand[1] - 12 * s + k * 23 * s], 11 * s, fill=fist) for k in range(3)], 9 * s, (3, 6, 5, 0.4))


def big_hand(img, x, y, s=1.0, side=1, skin=(226, 170, 125), sleeve=(120, 178, 214), ang=0):
    """Close-up cartoon hand gripping something at (x, y); arm comes from the given side (1 = from the right)."""
    im = Image.new('RGBA', (900, 620), (0, 0, 0, 0))
    lit(im, lambda d: d.rounded_rectangle([400, 210, 960, 420], 80, fill=sleeve), 60, None)
    lit(im, lambda d: d.rounded_rectangle([372, 196, 452, 434], 34, fill=lt(sleeve, 0.35)), 24, (4, 10, 9, 0.4))
    lit(im, lambda d: d.rounded_rectangle([150, 214, 400, 420], 96, fill=skin), 60, (4, 10, 9, 0.4))
    for k in range(4):
        lit(im, lambda d: d.rounded_rectangle([96 + 6 * abs(k - 1.4), 196 + k * 58, 262, 250 + k * 58], 27, fill=lt(skin, 0.05)), 24, (4, 8, 6, 0.42))
        lit(im, lambda d: d.rounded_rectangle([106 + 6 * abs(k - 1.4), 206 + k * 58, 138 + 6 * abs(k - 1.4), 238 + k * 58], 13, fill=lt(skin, 0.42)), 8, None)
    if side < 0:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    hx = 180 if side > 0 else 720
    im = im.resize((int(900 * s), int(620 * s)), Image.LANCZOS)
    dx, dy = hx * s - im.width / 2, 312 * s - im.height / 2
    if ang:
        im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
        a = math.radians(ang)
        dx, dy = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
    drop(img, im, x - dx - im.width / 2, y - dy - im.height / 2, (8, 18, 14, 0.4))


def collar(img, an, s, ruff=False):
    x, y = an['head']
    if ruff:
        lit(img, lambda d: [d.ellipse([x + k * 24 * s - 26 * s, y + (142 - abs(k) * 5) * s - 24 * s, x + k * 24 * s + 26 * s, y + (142 - abs(k) * 5) * s + 26 * s], fill=(250, 250, 250)) for k in range(-4, 5)], 12 * s, (2, 6, 5, 0.35))
    else:
        lit(img, lambda d: d.rounded_rectangle([x - 62 * s, y + 126 * s, x + 62 * s, y + 170 * s], 14 * s, fill=(30, 30, 38)), 8 * s, (2, 5, 4, 0.3))
        lit(img, lambda d: d.rounded_rectangle([x - 26 * s, y + 126 * s, x + 26 * s, y + 166 * s], 7 * s, fill=(255, 255, 255)), 6 * s, None, dark=0.2)


# ------------------------------------------------------------ places
def _books(im, x0, x1, base, h, seed, dark=1.0):
    rng = np.random.default_rng(seed)
    cols = [(150, 52, 46), (54, 92, 84), (184, 132, 62), (70, 74, 120), (120, 78, 48), (166, 150, 120), (98, 44, 66)]
    x = x0

    def f(d):
        nonlocal x
        while x < x1 - 20:
            w = rng.uniform(26, 58)
            hh = h * rng.uniform(0.66, 0.96)
            c = dk(cols[rng.integers(0, len(cols))], dark)
            d.rounded_rectangle([x, base - hh, min(x + w - 3, x1), base], 5, fill=c)
            d.rectangle([x + 4, base - hh * 0.86, min(x + w - 7, x1), base - hh * 0.80], fill=lt(c, 0.45))
            d.rectangle([x + 4, base - hh * 0.22, min(x + w - 7, x1), base - hh * 0.17], fill=lt(c, 0.45))
            x += w
    lit(im, f, 9, (5, 5, 5, 0.4), dark=0.5, light=0.35)


@cached
def cozy_plate(tree=1):
    """Christmas living room, blurred background, warm lamp light."""
    im = room_plate().convert('RGBA')
    fire(im, 970, 1630, 0.4, 1.1)
    glow_at(im, 970, 1520, 420, (255, 150, 60), 0.75)
    if tree:
        put_tree(im, 230, 1930, True, 0.92)
        gifts(im, 330, 2010, 0.8)
    for x, h in ((1060, 110), (1110, 150), (1160, 90)):
        glow_at(im, x, 890 - h, 80, (255, 200, 90), 0.8)
    im = dof(im, PH, 7, 0)
    arr = to_arr(im)
    arr = arr * np.array([1.10, 1.04, 1.0], np.float32) + (radial(PW, PH, 760, 1200, 1300, 1.6) * 0.20)[..., None] * np.array([1.0, 0.72, 0.4], np.float32)
    return finish_plate(to_img(np.clip(arr, 0, 1)), 0.38, 71)


@cached
def shop_plate():
    """Old-fashioned candy shop: shelves of jars, striped awning, wooden counter."""
    im = Image.new('RGBA', (PW, PH), (40, 120, 116))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 90):
        d.rectangle([x, 0, x + 45, 1700], fill=(46, 130, 126))
    rng = np.random.default_rng(8)
    jc = [(236, 72, 84), (250, 196, 70), (120, 196, 110), (240, 140, 180), (110, 160, 230), (250, 150, 70)]
    for r, y in enumerate((560, 900, 1240, 1580)):
        lit(im, lambda q: q.rectangle([0, y, PW, y + 34], fill=(150, 96, 56)), 14, (0, 22, 14, 0.5))
        for k in range(7):
            x = 24 + k * 186
            c = jc[(k + r * 2) % 6]
            lit(im, lambda q: q.rounded_rectangle([x, y - 214, x + 146, y], 30, fill=(214, 234, 236)), 26, (6, 4, 8, 0.4))

            def cand(q):
                for _ in range(46):
                    a, b, s = rng.uniform(x + 26, x + 120), y - 24 - rng.uniform(0, 1) ** 1.2 * 130, 17
                    cc = c if rng.random() < .7 else (250, 246, 240)
                    q.ellipse([a - s, b - s, a + s, b + s], fill=cc)
            lit(im, cand, 10, None)
            lit(im, lambda q: q.rounded_rectangle([x + 10, y - 246, x + 136, y - 204], 14, fill=(196, 60, 66)), 14, (0, 6, 5, 0.4))
            o = Ov(im, x, y - 214, x + 150, y)
            o.d.rounded_rectangle([18, 26, 34, 180], 8, fill=(255, 255, 255, 150))
            o.commit()

    def awn(q):
        for k in range(-1, 11):
            x = k * 130
            q.polygon([(x, 0), (x + 130, 0), (x + 130, 200), (x, 200)], fill=(224, 48, 62) if k % 2 else (252, 248, 242))
            q.ellipse([x, 150, x + 130, 250], fill=(224, 48, 62) if k % 2 else (252, 248, 242))
    lit(im, awn, 40, (0, 26, 20, 0.5))
    im = dof(im, PH, 6, 0)
    im = light_shafts(im, [[(200, 0), (520, 0), (900, 2000), (300, 2000)], [(760, 0), (960, 0), (1500, 2000), (1100, 2000)]], a=0.24, blur=60)

    def ctr(q):
        q.rectangle([0, 1700, PW, 1790], fill=(196, 130, 80))
        q.rectangle([0, 1790, PW, PH], fill=(150, 92, 54))
    lit(im, ctr, 26, (0, -14, 16, 0.4))
    for x in range(40, PW, 310):
        lit(im, lambda q: q.rounded_rectangle([x, 1850, x + 270, 2260], 18, fill=(166, 104, 62)), 16, (0, 5, 5, 0.4))
    return finish_plate(im, 0.42, 72)


def _stone(d, x0, y0, x1, y1, base, seed, bw=150, bh=74):
    rng = np.random.default_rng(seed)
    d.rectangle([x0, y0, x1, y1], fill=dk(base, 0.78))
    r = 0
    y = y0
    while y < y1:
        x = x0 - (r % 2) * bw / 2
        while x < x1:
            c = dk(base, rng.uniform(0.9, 1.06))
            a, b = max(x0, x + 3), min(x1, x + bw - 3)
            if b > a:
                d.rounded_rectangle([a, y + 3, b, min(y1, y + bh - 3)], 8, fill=c)
            x += bw
        y += bh
        r += 1


def _gothic(cx, y0, w, h, n=16):
    """Pointed-arch outline."""
    hw = w / 2
    pts = [(cx - hw, y0 + h), (cx - hw, y0 + w * 0.75)]
    pts += bez((cx - hw, y0 + w * 0.75), (cx - hw * 0.92, y0 + w * 0.2), (cx, y0), n)
    pts += bez((cx, y0), (cx + hw * 0.92, y0 + w * 0.2), (cx + hw, y0 + w * 0.75), n)
    return pts + [(cx + hw, y0 + h)]


@cached
def church_plate():
    im = Image.new('RGBA', (PW, PH), (120, 104, 96))
    d = ImageDraw.Draw(im)
    _stone(d, 0, 0, PW, 1700, (150, 132, 122), 3)
    # stained glass: star of Bethlehem over snowy hills
    for cx, w, y0, h in ((CX, 520, 150, 1000), (130, 230, 380, 760), (1166, 230, 380, 760)):
        lit(im, lambda q: q.polygon(_gothic(cx, y0 - 44, w + 84, h + 80), fill=(196, 180, 164)), 20, (6, 12, 10, 0.5))
        m = Image.new('L', im.size, 0)
        ImageDraw.Draw(m).polygon(_gothic(cx, y0, w, h), fill=255)
        g = Image.new('RGBA', im.size, (30, 40, 90))
        q = ImageDraw.Draw(g)
        rng = np.random.default_rng(int(cx))
        cols = [(52, 90, 190), (74, 126, 220), (120, 80, 180), (44, 150, 170), (214, 70, 84), (246, 186, 70)]
        cyy = y0 + h * 0.36
        for k in range(20):
            for j in range(6):
                a0, a1 = k / 20 * 6.283, (k + 1) / 20 * 6.283
                r0, r1 = j * w * 0.17, (j + 1) * w * 0.17
                p = [(cx + math.cos(a) * r, cyy + math.sin(a) * r) for a, r in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))]
                q.polygon(p, fill=(255, 226, 130) if j == 0 else cols[int(rng.integers(0, 4 if j < 5 else 6))], outline=(26, 22, 34))
                q.line(p + [p[0]], fill=(26, 22, 34), width=6)
        q.polygon([(cx - w, y0 + h * 0.78), (cx - w * 0.1, y0 + h * 0.66), (cx + w, y0 + h * 0.80), (cx + w, y0 + h + 9), (cx - w, y0 + h + 9)], fill=(70, 160, 110))
        q.line([(cx - w, y0 + h * 0.78), (cx - w * 0.1, y0 + h * 0.66), (cx + w, y0 + h * 0.80)], fill=(26, 22, 34), width=9)
        if w > 300:
            st = []
            for k in range(16):
                a = -math.pi / 2 + k * math.pi / 8
                rr = (150 if k % 4 == 0 else 84 if k % 2 == 0 else 34)
                st.append((cx + math.cos(a) * rr, cyy + math.sin(a) * rr))
            q.polygon(st, fill=(255, 240, 170))
            q.line(st + [st[0]], fill=(120, 80, 20), width=6)
        im.paste(g, (0, 0), m)
        glow_at(im, cx, cyy, int(w * 0.8), (255, 230, 150), 0.6)
    # pillars
    for x in (300, 996):
        lit(im, lambda q: q.rectangle([x - 52, 0, x + 52, 1560], fill=(176, 158, 146)), 48, (14, 6, 18, 0.5))
        lit(im, lambda q: [q.rounded_rectangle([x - 78, y, x + 78, y + 50], 16, fill=(196, 178, 164)) for y in (250, 1500)], 18, (4, 12, 8, 0.4))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1560, PW, PH], fill=(124, 92, 78))
    for j in range(7):
        y0, y1 = 1560 + (j / 7) ** 1.4 * 744, 1560 + ((j + 1) / 7) ** 1.4 * 744
        for k in range(-8, 9):
            f0, f1 = 0.6 + (y0 - 1560) / 900, 0.6 + (y1 - 1560) / 900
            if (k + j) % 2:
                d.polygon([(CX + k * 160 * f0, y0), (CX + (k + 1) * 160 * f0, y0), (CX + (k + 1) * 160 * f1, y1), (CX + k * 160 * f1, y1)], fill=(150, 116, 98))
    im = dof(im, 1540, 4, 60)
    im = light_shafts(im, [[(420, 200), (640, 200), (420, 1900), (-60, 1900)], [(680, 200), (880, 200), (1300, 1900), (820, 1900)]], (255, 220, 170), 0.26, 60)
    # candle stands
    for x in (96, 1200):
        lit(im, lambda q: [q.rectangle([x - 12, 1240, x + 12, 1660], fill=(206, 164, 80)), q.ellipse([x - 70, 1630, x + 70, 1690], fill=(206, 164, 80)), q.rounded_rectangle([x - 64, 1226, x + 64, 1252], 10, fill=(226, 186, 96))], 12, (8, 10, 8, 0.4))
        lit(im, lambda q: [q.rectangle([x + k * 44 - 13, 1226 - h, x + k * 44 + 13, 1226], fill=(252, 246, 230)) for k, h in ((-1, 80), (0, 120), (1, 70))], 11, None)
        for k, h in ((-1, 80), (0, 120), (1, 70)):
            glow_at(im, x + k * 44, 1206 - h, 74, (255, 200, 90), 0.85)
            ImageDraw.Draw(im).ellipse([x + k * 44 - 8, 1186 - h, x + k * 44 + 8, 1222 - h], fill=(255, 232, 150))
    return finish_plate(im, 0.45, 73)


@cached
def village_plate():
    """Snowy old German village at dusk, 1600s half-timbered houses and a small church."""
    im = to_img(vgrad(PW, PH, [(0, '#26356B'), (0.35, '#7A6AA8'), (0.52, '#F0A890'), (1, '#DCE6F6')])).convert('RGBA')
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(4)
    for _ in range(60):
        x, y, r = rng.uniform(0, PW), rng.uniform(0, 700), rng.uniform(2, 5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 230))
    lit(im, lambda q: q.polygon(catmull([(-200, 1300), (200, 1040), (560, 1160), (900, 1000), (1400, 1140), (1500, 1700), (-200, 1700)], 8), fill=(172, 186, 224)), 60, None)
    # church
    lit(im, lambda q: [q.rectangle([520, 760, 720, 1790], fill=(190, 170, 160)), q.rectangle([700, 1040, 1010, 1790], fill=(200, 180, 168))], 30, None)
    lit(im, lambda q: [q.polygon([(490, 770), (620, 330), (750, 770)], fill=(86, 92, 130)), q.polygon([(680, 1050), (740, 880), (980, 880), (1050, 1050)], fill=(236, 242, 252))], 26, (4, 14, 10, 0.4))
    d = ImageDraw.Draw(im)
    d.line([(620, 250), (620, 340)], fill=(230, 190, 90), width=12)
    d.line([(594, 280), (646, 280)], fill=(230, 190, 90), width=12)
    for x, y, w, h in ((620, 830, 70, 150), (620, 1160, 90, 200), (800, 1130, 74, 170), (930, 1130, 74, 170)):
        d.polygon(_gothic(x, y, w, h), fill=(255, 206, 110))
        glow_at(im, x, y + h / 2, 130, (255, 190, 90), 0.6)
    # houses
    for x0, w, y0, c in ((-60, 420, 1080, (246, 232, 206)), (960, 420, 1120, (240, 214, 184))):
        lit(im, lambda q: q.rectangle([x0, y0, x0 + w, 1760], fill=c), 34, (8, 10, 14, 0.5))

        def beams(q):
            for k in range(4):
                xx = x0 + k * w / 3
                q.rectangle([xx - 13, y0, xx + 13, 1760], fill=(98, 62, 44))
            for yy in (y0 + 10, y0 + 300, 1740):
                q.rectangle([x0, yy, x0 + w, yy + 26], fill=(98, 62, 44))
            for k in range(3):
                q.line([(x0 + k * w / 3, y0 + 300), (x0 + (k + 1) * w / 3, y0 + 30)], fill=(98, 62, 44), width=20)
        lit(im, beams, 9, (4, 6, 5, 0.4))
        lit(im, lambda q: q.polygon([(x0 - 60, y0 + 30), (x0 + w / 2, y0 - 330), (x0 + w + 60, y0 + 30)], fill=(238, 244, 254)), 30, (4, 18, 12, 0.5))
        for k in range(3):
            xx = x0 + (k + 0.5) * w / 3
            lit(im, lambda q: q.rounded_rectangle([xx - 42, y0 + 380, xx + 42, y0 + 520], 10, fill=(255, 208, 110)), 6, (2, 4, 4, 0.4))
            ImageDraw.Draw(im).line([(xx, y0 + 380), (xx, y0 + 520)], fill=(98, 62, 44), width=8)
            glow_at(im, xx, y0 + 450, 120, (255, 190, 90), 0.55)
    im = dof(im, 1500, 3, 80)
    lit(im, lambda q: q.polygon(catmull([(-300, 1760), (200, 1690), (700, 1740), (1100, 1690), (1600, 1760), (1600, 2500), (-300, 2500)], 8), fill=(244, 248, 255)), 70, (0, -8, 14, 0.3))
    for x, s in ((80, 1.0), (1220, 1.2)):
        for j in range(3):
            lit(im, lambda q: q.polygon([(x - (150 - 34 * j) * s, 1960 - j * 120 * s), (x + (150 - 34 * j) * s, 1960 - j * 120 * s), (x, 1740 - j * 130 * s)], fill=(38, 92, 80)), 24, (4, 12, 8, 0.4))
            lit(im, lambda q: q.polygon([(x - (74 - 16 * j) * s, 1850 - j * 125 * s), (x + (74 - 16 * j) * s, 1850 - j * 125 * s), (x, 1738 - j * 130 * s)], fill=(240, 246, 255)), 14, None)
    return finish_plate(im, 0.36, 74)


@cached
def hill_plate():
    """Shepherd's hill: moonlit pasture."""
    im = to_img(vgrad(PW, PH, [(0, '#1B2A66'), (0.40, '#4B62B0'), (0.55, '#C9A8D0'), (1, '#6FA36A')])).convert('RGBA')
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(14)
    for _ in range(90):
        x, y, r = rng.uniform(0, PW), rng.uniform(0, 1000), rng.uniform(2, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220))
    glow_at(im, 1020, 440, 330, (255, 244, 200), 0.8)
    lit(im, lambda q: q.ellipse([910, 330, 1130, 550], fill=(255, 246, 214)), 50, None, dark=0.2)
    for c, pts in (((70, 96, 140), [(-300, 1240), (100, 1060), (500, 1180), (900, 1020), (1500, 1200)]), ((74, 130, 110), [(-300, 1420), (300, 1290), (760, 1400), (1100, 1270), (1500, 1400)])):
        y0, am = pts[0][1] - 60, 70
        lit(im, lambda q: q.polygon([(x, y0 + am * math.sin(x / 210 + y0) + 0.4 * am * math.sin(x / 97)) for x in range(-20, PW + 40, 20)] + [(PW + 20, 1900), (-20, 1900)], fill=c), 60, (0, -6, 12, 0.3))
    im = dof(im, 1500, 4, 80)
    lit(im, lambda q: q.polygon([(-10, 1640)] + bez((-10, 1640), (600, 1500), (PW + 10, 1650), 30) + [(PW + 10, PH + 10), (-10, PH + 10)], fill=(92, 160, 92)), 60, (0, -8, 14, 0.3))
    d = ImageDraw.Draw(im)
    for _ in range(260):
        x, y = rng.uniform(0, PW), rng.uniform(1680, PH)
        h = rng.uniform(16, 40)
        d.line([(x, y), (x + rng.uniform(-10, 10), y - h)], fill=(70, 134, 76) if rng.random() < .6 else (132, 196, 116), width=5)
    return finish_plate(im, 0.42, 75)


def sheep(img, x, y, s, t, ph=0.0, flip=False, baa=False):
    im = Image.new('RGBA', (420, 340), (0, 0, 0, 0))
    b = 6 * abs(math.sin(t * 5 + ph))
    lit(im, lambda d: [d.rounded_rectangle([k, 230, k + 28, 326], 12, fill=(60, 52, 58)) for k in (120, 180, 250, 300)], 10, None)
    lit(im, lambda d: [d.ellipse([a - r, c - r - b, a + r, c + r - b], fill=(250, 246, 238)) for a, c, r in ((130, 170, 66), (190, 130, 74), (260, 134, 72), (310, 180, 62), (220, 200, 78), (160, 214, 58), (280, 216, 58))], 30, (4, 8, 8, 0.3))
    lit(im, lambda d: [d.ellipse([28, 100 - b, 140, 220 - b], fill=(74, 64, 72)), d.ellipse([10, 120 - b, 54, 150 - b], fill=(74, 64, 72)), d.ellipse([120, 112 - b, 168, 144 - b], fill=(74, 64, 72))], 26, (4, 8, 7, 0.4))
    lit(im, lambda d: [d.ellipse([a - 26, 84 - b, a + 26, 130 - b], fill=(250, 246, 238)) for a in (64, 98, 124)], 16, (2, 5, 4, 0.3))
    obj_face(ImageDraw.Draw(im), 80, 152 - b, 13, 'happy', (0, 0), baa, cheeks=False)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((int(420 * s), int(340 * s)), Image.LANCZOS)
    floor_shadow(img, x, y - 6, 150 * s, 0.35)
    paste_at(img, im, int(x - im.width / 2), int(y - im.height))


@cached
def archive_plate():
    im = Image.new('RGBA', (PW, PH), (70, 44, 34))
    for y in (470, 830, 1190, 1550):
        lit(im, lambda q: q.rectangle([0, y - 320, PW, y], fill=(52, 32, 26)), 40, None)
        _books(im, 30, 400, y, 300, y + 1)
        _books(im, 446, 850, y, 300, y + 2)
        _books(im, 896, 1270, y, 300, y + 3)
        lit(im, lambda q: q.rectangle([0, y, PW, y + 40], fill=(134, 84, 52)), 16, (0, 18, 12, 0.5))
    lit(im, lambda q: [q.rectangle([x, 0, x + 44, 1640], fill=(146, 92, 58)) for x in (-14, 402, 852, 1272)], 20, (8, 0, 10, 0.5))
    im = dof(im, 1640, 5, 40)

    def lad(q):
        q.line([(1010, 60), (1120, 1700)], fill=(196, 140, 84), width=26)
        q.line([(1190, 60), (1300, 1700)], fill=(196, 140, 84), width=26)
        for k in range(9):
            q.line([(1026 + k * 11.5, 190 + k * 170), (1206 + k * 11.5, 190 + k * 170)], fill=(214, 158, 100), width=22)
    lit(im, lad, 10, (18, 14, 14, 0.5))
    d = ImageDraw.Draw(im)
    wood_floor(d, 1600, (120, 76, 50))
    im = light_shafts(im, [[(480, 0), (820, 0), (1160, 1900), (160, 1900)]], (255, 226, 160), 0.34, 90)
    return finish_plate(im, 0.5, 76)


@cached
def fifties_plate():
    """1950s living room: atomic wallpaper, TV set, lamp."""
    im = Image.new('RGBA', (PW, PH), (126, 196, 186))
    d = ImageDraw.Draw(im)
    for j, y in enumerate(range(60, 1560, 170)):
        for x in range(-60 + (j % 2) * 100, PW, 200):
            for k in range(4):
                a = k * math.pi / 4
                d.line([(x - math.cos(a) * 40, y - math.sin(a) * 40), (x + math.cos(a) * 40, y + math.sin(a) * 40)], fill=(236, 226, 190), width=5)
            d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(240, 130, 90))
    lit(im, lambda q: q.rectangle([0, 1560, PW, 1620], fill=(246, 238, 220)), 16, None)
    wood_floor(ImageDraw.Draw(im), 1610, (176, 120, 78))
    lit(im, lambda q: q.ellipse([90, 1760, 1210, 2240], fill=(240, 150, 90)), 30, None)
    lit(im, lambda q: q.ellipse([200, 1808, 1100, 2190], fill=(250, 226, 180)), 30, None)
    # framed art and starburst clock
    lit(im, lambda q: q.rounded_rectangle([110, 420, 480, 780], 10, fill=(150, 96, 60)), 14, (10, 16, 12, 0.45))
    lit(im, lambda q: [q.rectangle([136, 446, 454, 754], fill=(250, 240, 214)), q.ellipse([170, 500, 330, 660], fill=(230, 90, 80)), q.ellipse([270, 560, 420, 710], fill=(60, 130, 150))], 10, None)
    lit(im, lambda q: [q.line([(1060, 560), (1060 + math.cos(k * .5236) * 150, 560 + math.sin(k * .5236) * 150)], fill=(214, 164, 70), width=14) for k in range(12)] + [q.ellipse([980, 480, 1140, 640], fill=(252, 246, 230))], 12, (8, 14, 10, 0.4))
    d = ImageDraw.Draw(im)
    d.line([(1060, 560), (1060, 506)], fill=INK, width=9)
    d.line([(1060, 560), (1100, 580)], fill=INK, width=9)
    # small tree and lamp in the back
    im = dof(im, 1560, 3, 40)
    return finish_plate(im, 0.4, 77)


@cached
def works_plate(dark=0):
    """Mid-century candy kitchen: brick, copper kettles, pipes, hanging lamps."""
    im = Image.new('RGBA', (PW, PH), (170, 92, 74))
    d = ImageDraw.Draw(im)
    _stone(d, 0, 0, PW, 1560, (190, 106, 84), 9, 120, 52)
    for x in (120, 860):
        lit(im, lambda q: q.rounded_rectangle([x, 300, x + 320, 800], 14, fill=(236, 226, 206)), 14, (6, 14, 12, 0.5))
        d = ImageDraw.Draw(im)
        d.rectangle([x + 24, 324, x + 296, 776], fill=(166, 214, 236) if not dark else (40, 50, 96))
        for k in (1, 2):
            d.line([(x + 24 + k * 91, 324), (x + 24 + k * 91, 776)], fill=(236, 226, 206), width=12)
            d.line([(x + 24, 324 + k * 151), (x + 296, 324 + k * 151)], fill=(236, 226, 206), width=12)
    lit(im, lambda q: [q.rectangle([0, 176, PW, 222], fill=(196, 126, 76)), q.rectangle([600, 200, 646, 1100], fill=(196, 126, 76)), q.rounded_rectangle([580, 500, 666, 560], 14, fill=(226, 160, 100))], 20, (8, 18, 12, 0.5))
    for x in (60, 480, 900):                    # copper kettles
        lit(im, lambda q: q.rectangle([x + 40, 1400, x + 300, 1620], fill=(84, 80, 90)), 24, (8, 8, 10, 0.4))
        lit(im, lambda q: [q.pieslice([x, 1060, x + 340, 1500], 0, 180, fill=(214, 122, 66)), q.rectangle([x, 1200, x + 340, 1284], fill=(214, 122, 66))], 80, (8, 12, 12, 0.5), light=0.6)
        lit(im, lambda q: q.ellipse([x - 12, 1156, x + 352, 1250], fill=(240, 160, 100)), 16, (0, 8, 6, 0.4), light=0.6)
        lit(im, lambda q: q.ellipse([x + 22, 1174, x + 318, 1236], fill=(236, 60, 74) if x == 480 else (250, 244, 238)), 14, None)
    im = dof(im, 1560, 5, 60)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1600, PW, PH], fill=(196, 184, 170))
    for j in range(8):
        y0, y1 = 1600 + (j / 8) ** 1.4 * 704, 1600 + ((j + 1) / 8) ** 1.4 * 704
        for k in range(-9, 10):
            f0, f1 = 0.6 + (y0 - 1600) / 900, 0.6 + (y1 - 1600) / 900
            if (k + j) % 2:
                d.polygon([(CX + k * 150 * f0, y0), (CX + (k + 1) * 150 * f0, y0), (CX + (k + 1) * 150 * f1, y1), (CX + k * 150 * f1, y1)], fill=(120, 150, 150))
    if not dark:
        im = light_shafts(im, [[(150, 324), (420, 324), (900, 1900), (360, 1900)], [(890, 324), (1160, 324), (1500, 1900), (1040, 1900)]], (255, 236, 190), 0.30, 50)
    for x in (300, 1000):
        lit(im, lambda q: [q.rectangle([x - 6, 0, x + 6, 90], fill=(50, 46, 54)), q.pieslice([x - 110, 60, x + 110, 260], 180, 360, fill=(52, 128, 112))], 30, (8, 18, 12, 0.4))
        glow_at(im, x, 180, 230, (255, 226, 150), 0.75)
        ImageDraw.Draw(im).ellipse([x - 34, 140, x + 34, 200], fill=(255, 250, 220))
    if dark:
        night(im, 0.45)
        arr = to_arr(im)
        arr = arr + (radial(PW, PH, CX, 1100, 1000, 1.6) * 0.30)[..., None] * np.array([0.9, 0.12, 0.2], np.float32)
        im = to_img(np.clip(arr, 0, 1)).convert('RGBA')
    return finish_plate(im, 0.42 if not dark else 0.6, 78)


@lru_cache(maxsize=4)
def _bench(seed=0):
    im = Image.new('RGBA', (PW + 80, 760), (0, 0, 0, 0))
    lit(im, lambda q: q.rectangle([0, 0, PW + 80, 150], fill=(232, 236, 240)), 14, None)
    lit(im, lambda q: q.rectangle([0, 150, PW + 80, 200], fill=(150, 158, 170)), 18, None)
    lit(im, lambda q: q.rectangle([0, 200, PW + 80, 760], fill=(120, 80, 58)), 30, None)
    lit(im, lambda q: [q.rounded_rectangle([x, 250, x + 400, 700], 16, fill=(142, 96, 68)) for x in (30, 470, 910)], 18, (0, 6, 6, 0.4))
    lit(im, lambda q: [q.ellipse([x + 180, 300, x + 220, 340], fill=(226, 180, 90)) for x in (30, 470, 910)], 12, (2, 6, 5, 0.4))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(5)
    for _ in range(120):
        x, y, r = rng.uniform(0, PW), rng.uniform(16, 140), rng.uniform(2, 6)
        d.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(255, 255, 255) if rng.random() < .6 else (240, 120, 130))
    return im


def bench(img, top=1330):
    paste_at(img, _bench(), -40, top)


@cached
def outside_plate():
    """Sunny brick candy factory in Georgia, peach tree in front."""
    im = to_img(vgrad(PW, PH, [(0, '#3E9BE0'), (0.5, '#BFE6F8'), (1, '#E8F4D8')])).convert('RGBA')
    for x, y, s in ((220, 380, 1.0), (980, 260, 1.3), (640, 560, 0.7)):
        lit(im, lambda q: [q.ellipse([x + a * s - r * s, y + b * s - r * s, x + a * s + r * s, y + b * s + r * s], fill=(255, 255, 255)) for a, b, r in ((-90, 10, 52), (-30, -26, 70), (46, -14, 62), (106, 16, 46))], 40, None, dark=0.2)
    lit(im, lambda q: q.polygon(catmull([(-200, 1240), (260, 1140), (700, 1200), (1100, 1120), (1500, 1220), (1500, 1800), (-200, 1800)], 8), fill=(112, 176, 104)), 60, None)
    lit(im, lambda q: [q.rectangle([930, 420, 1040, 1100], fill=(178, 92, 72)), q.rectangle([914, 420, 1056, 470], fill=(206, 120, 94))], 40, (6, 6, 8, 0.4))
    im2 = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    _stone(ImageDraw.Draw(im2), 130, 900, 1170, 1660, (204, 104, 80), 6, 96, 44)
    im.alpha_composite(shade(im2, 40))
    lit(im, lambda q: q.polygon([(90, 910), (90, 850), (1210, 850), (1210, 910)], fill=(246, 236, 214)), 16, (0, 18, 12, 0.5))
    for x in (190, 400, 790, 1000):
        for y in (1080, 1340):
            lit(im, lambda q: q.rounded_rectangle([x - 6, y, x + 126, y + 170], 10, fill=(246, 236, 214)), 10, (4, 8, 6, 0.4))
            q = ImageDraw.Draw(im)
            q.rectangle([x + 10, y + 16, x + 110, y + 154], fill=(110, 170, 200))
            q.polygon([(x + 10, y + 100), (x + 70, y + 16), (x + 100, y + 16), (x + 10, y + 140)], fill=(170, 216, 234))
            q.line([(x + 60, y + 16), (x + 60, y + 154)], fill=(246, 236, 214), width=8)
            q.line([(x + 10, y + 84), (x + 110, y + 84)], fill=(246, 236, 214), width=8)
    lit(im, lambda q: q.rounded_rectangle([556, 1280, 740, 1660], 16, fill=(60, 120, 110)), 18, (4, 8, 8, 0.4))
    # roof sign
    lit(im, lambda q: [q.rectangle([330, 780, 356, 860], fill=(90, 84, 92)), q.rectangle([700, 780, 726, 860], fill=(90, 84, 92))], 8, None)
    lit(im, lambda q: q.rounded_rectangle([250, 610, 810, 800], 34, fill=(224, 48, 62)), 24, (8, 18, 14, 0.5))
    lit(im, lambda q: q.rounded_rectangle([272, 630, 788, 780], 24, fill=(255, 248, 238)), 14, None)
    f = font(116)
    q = ImageDraw.Draw(im)
    q.text((530 - f.getlength('CANDY') / 2, 632), 'CANDY', font=f, fill=(214, 40, 56))
    lit(im, lambda q: q.polygon([(-10, 1650), (PW + 10, 1650), (PW + 10, PH + 10), (-10, PH + 10)], fill=(126, 190, 104)), 40, (0, -4, 10, 0.3))
    lit(im, lambda q: q.polygon([(560, 1656), (740, 1656), (1000, PH), (300, PH)], fill=(232, 208, 170)), 20, None)
    # peach tree
    lit(im, lambda q: q.polygon([(110, 1980), (190, 1980), (176, 1500), (130, 1500)], fill=(124, 82, 56)), 26, (14, 10, 12, 0.4))
    lit(im, lambda q: [q.ellipse([a - r, b - r, a + r, b + r], fill=(76, 150, 80)) for a, b, r in ((20, 1420, 130), (150, 1330, 160), (280, 1430, 120), (150, 1480, 130), (60, 1290, 100), (240, 1310, 100))], 60, (12, 22, 16, 0.4))
    for a, b in ((20, 1420), (130, 1300), (240, 1380), (110, 1470), (280, 1480), (190, 1540), (50, 1540)):
        lit(im, lambda q: q.ellipse([a - 36, b - 36, a + 36, b + 36], fill=(255, 160, 96)), 32, (5, 10, 7, 0.45), light=0.55)
        lit(im, lambda q: q.ellipse([a - 8, b - 24, a + 22, b + 18], fill=(250, 116, 92)), 12, None)
        lit(im, lambda q: q.polygon([(a, b - 34), (a + 34, b - 60), (a + 40, b - 34)], fill=(60, 130, 66)), 6, None)
    return finish_plate(im, 0.32, 79)


@lru_cache(maxsize=4)
def branch_sprite(w=1300, seed=3, h=300):
    """Dense pine branch seen from the side, tip on the right."""
    im, d = _ss(w, h * 2)
    s = SSX
    rng = np.random.default_rng(seed)
    d.line([(0, h * s), (w * 0.93 * s, h * 1.04 * s)], fill=(104, 70, 46), width=26 * s)
    im = im
    layers = []
    for c, n in (((22, 78, 56), 420), ((36, 110, 70), 420), ((66, 150, 90), 300)):
        for _ in range(n):
            u = rng.uniform(0, 1) ** 0.9
            x = u * w * 0.96
            L = rng.uniform(70, 150) * (1.15 - 0.55 * u)
            sgn = 1 if rng.random() < .5 else -1
            a = math.radians(rng.uniform(16, 72)) * sgn
            y = h + 0.04 * h * u
            d.line([(x * s, y * s), ((x + math.cos(a) * L) * s, (y + math.sin(a) * L * 0.92) * s)], fill=c, width=int(rng.uniform(6, 10) * s))
    return shade(_down(im), 14, dark=0.4, light=0.3)


@cached
def branch_plate():
    """Out-of-focus tree lights, close to the tree."""
    im = to_img(vgrad(PW, PH, [(0, '#0F2F2C'), (0.6, '#17503F'), (1, '#0B2422')])).convert('RGBA')
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(6)
    for _ in range(500):
        x, y = rng.uniform(-50, PW + 50), rng.uniform(-50, PH + 50)
        a, L = rng.uniform(0.3, 2.8), rng.uniform(80, 200)
        d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=[(20, 74, 56), (30, 96, 66), (14, 54, 44)][rng.integers(0, 3)], width=12)
    im = im.filter(ImageFilter.GaussianBlur(9))
    cols = [(255, 90, 80), (255, 200, 90), (110, 220, 140), (110, 170, 255), (255, 140, 210)]
    for k in range(34):
        x, y, r = rng.uniform(0, PW), rng.uniform(0, PH), rng.uniform(40, 96)
        c = cols[k % 5]
        o = Ov(im, x - r - 20, y - r - 20, x + r + 20, y + r + 20)
        o.d.ellipse([20, 20, 20 + 2 * r, 20 + 2 * r], fill=c + (96,), outline=lt(c, 0.5) + (150,), width=5)
        o.commit(4)
    return finish_plate(im, 0.45, 80)


@lru_cache(maxsize=8)
def bauble(r=90, c=(214, 50, 60)):
    im = Image.new('RGBA', (int(r * 2.4), int(r * 2.9)), (0, 0, 0, 0))
    m = r * 1.2
    lit(im, lambda d: d.rounded_rectangle([m - r * .2, r * .22, m + r * .2, r * .62], r * .06, fill=(236, 200, 110)), 8, None)
    lit(im, lambda d: d.ellipse([m - r, r * .5, m + r, r * 2.5], fill=c), r * .95, (2, 4, 4, 0.3), dark=0.6, light=0.5)
    lit(im, lambda d: d.rounded_rectangle([m - r * .94, r * 1.36, m + r * .94, r * 1.62], r * .1, fill=lt(c, 0.6)), r * .1, None, dark=0.5)
    o = Ov(im, 0, 0, im.width, im.height)
    o.d.ellipse([m - r * .62, r * .78, m - r * .2, r * 1.2], fill=(255, 255, 255, 220))
    o.commit(r * .05)
    return im


# ------------------------------------------------------------ props
@lru_cache(maxsize=2)
def old_book(w=1000):
    """Open old story book."""
    h = w * 0.72
    im = Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))
    lit(im, lambda d: d.rounded_rectangle([0, h * .07, w - 1, h - 1], 26, fill=(120, 50, 44)), 16, None)
    for k in range(4):
        lit(im, lambda d: [d.polygon([(w * .03, h * (.04 + .012 * k))] + bez((w * .03, h * (.04 + .012 * k)), (w * .3, h * (-.05 + .012 * k)), (w * .5, h * (.07 + .012 * k)), 12) + [(w * .5, h * (.93 + .01 * k)), (w * .03, h * (.90 + .01 * k))], fill=(246, 230, 192)),
                              d.polygon([(w * .97, h * (.04 + .012 * k))] + bez((w * .97, h * (.04 + .012 * k)), (w * .7, h * (-.05 + .012 * k)), (w * .5, h * (.07 + .012 * k)), 12) + [(w * .5, h * (.93 + .01 * k)), (w * .97, h * (.90 + .01 * k))], fill=(250, 236, 202))], 10, (2, 4, 4, 0.3))
    o = Ov(im, 0, 0, w, h)
    o.d.rectangle([w * .47, h * .08, w * .53, h * .93], fill=(110, 70, 30, 120))
    o.commit(w * .014)
    return im


@lru_cache(maxsize=2)
def file_drawer(w=900):
    im = Image.new('RGBA', (int(w * 1.1), int(w * 1.0)), (0, 0, 0, 0))
    o = w * 0.05
    c = (92, 124, 116)
    lit(im, lambda d: d.polygon([(o + w * .12, 0), (o + w * .88, 0), (o + w, w * .36), (o, w * .36)], fill=(34, 42, 44)), 20, None)
    lit(im, lambda d: [d.polygon([(o + w * .12, 0), (o + w * .16, 0), (o + w * .06, w * .38), (o, w * .38)], fill=c), d.polygon([(o + w * .88, 0), (o + w * .84, 0), (o + w * .94, w * .38), (o + w, w * .38)], fill=c)], 14, None)
    lit(im, lambda d: d.rounded_rectangle([o - w * .02, w * .34, o + w * 1.02, w * .92], 26, fill=lt(c, 0.12)), 24, (0, -6, 10, 0.4))
    lit(im, lambda d: d.rounded_rectangle([o + w * .26, w * .44, o + w * .74, w * .62], 12, fill=(252, 246, 226)), 8, (2, 6, 6, 0.4))
    lit(im, lambda d: d.rounded_rectangle([o + w * .34, w * .72, o + w * .66, w * .79], 20, fill=(214, 200, 160)), 14, (3, 12, 9, 0.5), light=0.7)
    f = font(int(w * .13))
    ImageDraw.Draw(im).text((o + w * .5 - f.getlength('PROOF') / 2, w * .435), 'PROOF', font=f, fill=(60, 40, 40))
    # cobweb inside
    d = ImageDraw.Draw(im)
    for k in range(6):
        d.line([(o + w * .15, w * .02), (o + w * (.15 + .09 * k), w * (.32 - .05 * k))], fill=(170, 180, 184), width=3)
    for j in range(1, 4):
        d.line([(o + w * (.15 + .09 * k * j / 4), w * (.02 + (.30 - .05 * k) * j / 4)) for k in range(6)], fill=(170, 180, 184), width=3)
    return im


def moth(img, x, y, t, s=1.0):
    im = Image.new('RGBA', (240, 180), (0, 0, 0, 0))
    f = 0.45 + 0.55 * abs(math.sin(t * 22))
    lit(im, lambda d: [d.ellipse([120 - 96 * f, 30, 116, 110], fill=(206, 184, 150)), d.ellipse([124, 30, 120 + 96 * f, 110], fill=(206, 184, 150)), d.ellipse([120 - 70 * f, 84, 116, 150], fill=(186, 160, 124)), d.ellipse([124, 84, 120 + 70 * f, 150], fill=(186, 160, 124))], 14, None)
    lit(im, lambda d: d.rounded_rectangle([108, 40, 132, 142], 12, fill=(120, 96, 74)), 10, (2, 4, 4, 0.3))
    obj_face(ImageDraw.Draw(im), 120, 48, 9, 'happy', cheeks=False)
    put(img, im, x, y, s, 14 * math.sin(t * 7))


@lru_cache(maxsize=2)
def tv_set(w=760):
    h = w * .74
    im = Image.new('RGBA', (int(w), int(h * 1.55)), (0, 0, 0, 0))
    y = h * .34
    lit(im, lambda d: [d.line([(w * .5, y), (w * .30, 8)], fill=(190, 196, 206), width=10), d.line([(w * .5, y), (w * .72, 8)], fill=(190, 196, 206), width=10), d.ellipse([w * .29 - 14, 0, w * .29 + 16, 30], fill=(220, 224, 232)), d.ellipse([w * .72 - 14, 0, w * .72 + 16, 30], fill=(220, 224, 232))], 6, None)
    lit(im, lambda d: [d.polygon([(w * .14, y + h * .95), (w * .2, y + h * .95), (w * .12, h * 1.54), (w * .08, h * 1.54)], fill=(110, 70, 44)), d.polygon([(w * .86, y + h * .95), (w * .8, y + h * .95), (w * .88, h * 1.54), (w * .92, h * 1.54)], fill=(110, 70, 44))], 10, None)
    lit(im, lambda d: d.rounded_rectangle([0, y, w - 1, y + h], 44, fill=(166, 104, 62)), 34, None)
    lit(im, lambda d: d.rounded_rectangle([w * .05, y + h * .08, w * .76, y + h * .92], 70, fill=(236, 226, 200)), 14, (3, 6, 6, 0.4))
    lit(im, lambda d: d.rounded_rectangle([w * .08, y + h * .12, w * .73, y + h * .88], 80, fill=(216, 226, 220)), 40, None, dark=0.5)
    lit(im, lambda d: [d.ellipse([w * .81, y + h * k, w * .93, y + h * k + w * .12], fill=(240, 220, 170)) for k in (.14, .38)], 22, (3, 8, 6, 0.4))
    d = ImageDraw.Draw(im)
    for k in range(5):
        d.line([(w * .81, y + h * (.66 + .05 * k)), (w * .93, y + h * (.66 + .05 * k))], fill=(96, 58, 36), width=8)
    return im


@lru_cache(maxsize=2)
def bender(w=1000):
    """The invented machine body: green enamel, rollers, gauge, funnel."""
    h = w * .86
    im = Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))
    g = (54, 140, 122)
    lit(im, lambda d: [d.rectangle([w * .12, h * .84, w * .2, h], fill=(70, 74, 86)), d.rectangle([w * .8, h * .84, w * .88, h], fill=(70, 74, 86))], 12, None)
    lit(im, lambda d: d.polygon([(w * .16, 0), (w * .46, 0), (w * .38, h * .2), (w * .24, h * .2)], fill=(214, 220, 230)), 26, None, light=0.6)
    lit(im, lambda d: d.rounded_rectangle([w * .04, h * .18, w * .96, h * .88], 60, fill=g), 50, (0, 8, 10, 0.4))
    lit(im, lambda d: d.rounded_rectangle([w * .10, h * .25, w * .66, h * .62], 34, fill=(30, 46, 50)), 18, (0, -4, 6, 0.4))
    lit(im, lambda d: d.rounded_rectangle([w * .72, h * .26, w * .91, h * .47], 90, fill=(250, 246, 232)), 14, (4, 8, 7, 0.4))
    lit(im, lambda d: [d.ellipse([w * .73 + k * w * .062, h * .52, w * .73 + k * w * .062 + w * .045, h * .52 + w * .045], fill=c) for k, c in enumerate(((236, 70, 70), (250, 200, 70), (110, 210, 120)))], 14, (2, 5, 4, 0.4), light=0.7)
    lit(im, lambda d: [d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(214, 200, 150)) for x in np.linspace(w * .09, w * .91, 9) for y in (h * .215, h * .85)], 7, (1, 3, 3, 0.4))
    lit(im, lambda d: d.rounded_rectangle([w * .12, h * .68, w * .88, h * .80], 24, fill=lt(g, .25)), 14, (2, 5, 5, .4))
    d = ImageDraw.Draw(im)
    f = font(int(w * .062))
    s = 'KELLER MACHINE'
    d.text((w * .5 - f.getlength(s) / 2, h * .69), s, font=f, fill=(26, 60, 56))
    d.arc([w * .745, h * .285, w * .885, h * .285 + w * .14], 180, 360, fill=(214, 60, 60), width=10)
    return im


def gear(img, cx, cy, r, a, col=(226, 176, 80), n=10):
    def f(d):
        pts = []
        for k in range(n * 4):
            q = a + k / (n * 4) * 6.283
            rr = r if k % 4 in (0, 1) else r * .8
            pts.append((cx + math.cos(q) * rr, cy + math.sin(q) * rr))
        d.polygon(pts, fill=col)
    lit(img, f, 10, (3, 8, 6, .4), light=0.5)
    lit(img, lambda d: d.ellipse([cx - r * .3, cy - r * .3, cx + r * .3, cy + r * .3], fill=(70, 62, 60)), 8, None)


def bulb_idea(img, x, y, t, t0, s=1.0):
    u = ease_back(u_(t, t0, .22), 2.4)
    if u <= 0:
        return
    glow_at(img, x, y, int(230 * s * max(.1, u)), (255, 230, 120), .85)
    im = Image.new('RGBA', (240, 330), (0, 0, 0, 0))
    lit(im, lambda d: [d.ellipse([20, 10, 220, 210], fill=(255, 222, 90)), d.polygon([(66, 170), (174, 170), (156, 250), (84, 250)], fill=(255, 222, 90))], 70, None, light=.6, dark=.25)
    lit(im, lambda d: [d.rounded_rectangle([82, 244 + k * 24, 158, 266 + k * 24], 10, fill=(170, 176, 190)) for k in range(3)], 9, None)
    d = ImageDraw.Draw(im)
    d.line([(96, 236), (92, 130), (112, 160), (120, 120), (130, 160), (148, 130), (144, 236)], fill=(236, 130, 40), width=8, joint='curve')
    put(img, im, x, y, max(.05, u * s), 6 * math.sin(t * 6))

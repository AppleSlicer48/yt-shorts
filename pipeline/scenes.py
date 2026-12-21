"""Why Soda Cans Have a Dome on the Bottom - scenes (soda can scenes at the bottom). Older: Why Old Cars Had Giant Steering Wheels - scenes (steering wheel scenes at the bottom). Older: Why Is Almost Everything a Rectangle? - scenes (rectangle scenes at the bottom). Older: Why School Buses Are Yellow - scenes (bus scenes at the bottom). Older: Why Pen Caps Have a Tiny Hole - scenes (pen cap scenes at the bottom). Older: Why Pringles Are Shaped Like a Saddle - scenes (Pringles scenes at the bottom). Older: Why Are Takis Rolled Up? - scenes (Takis scenes at the bottom). Older: Why Was the McFlurry Spoon Hollow? - scenes (McFlurry scenes at the bottom; helpers from earlier videos kept above).
Old: Why Plastic Chairs Have a Tiny Hole - scenes (cartoon people kit, detailed 2.5D settings). Shared helpers first, Pocky scenes at the bottom."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX, plate_img
from cartoon import person, PRESETS, paste_person, talk_frame

SS = 2

def _ss(w, h):
    im = Image.new('RGBA', (int(w * SS), int(h * SS)), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)

def _down(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)

def dk(c, f=0.75):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])

def lt(c, f=0.35):
    return tuple(int(v + (255 - v) * f) for v in c[:3])

def catmull(pts, n=14):
    out = []
    P_ = pts + pts[:3]
    for i in range(len(pts)):
        p0, p1, p2, p3 = P_[i], P_[i + 1], P_[i + 2], P_[i + 3]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    return out

# ---------------------------------------------------------------- the clog (generic foam clog, no logo)
HOLES = [(0.60, 0.30), (0.70, 0.26), (0.80, 0.30), (0.56, 0.42), (0.66, 0.38), (0.76, 0.40), (0.86, 0.43),
         (0.63, 0.51), (0.73, 0.50), (0.83, 0.54)]

def charm_draw(d, cx, cy, r, kind, col):
    if kind == 'flower':
        for k in range(5):
            a = k * 2 * math.pi / 5
            px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
            d.ellipse([px - r * 0.5, py - r * 0.5, px + r * 0.5, py + r * 0.5], fill=col, outline=dk(col, 0.6), width=max(2, int(r * 0.08)))
        d.ellipse([cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35], fill=(255, 215, 60))
    elif kind == 'star':
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            rr = r * (1.05 if k % 2 == 0 else 0.45)
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        d.polygon(pts, fill=col, outline=dk(col, 0.6))
    elif kind == 'heart':
        d.ellipse([cx - r * 0.95, cy - r * 0.75, cx + r * 0.05, cy + r * 0.25], fill=col)
        d.ellipse([cx - r * 0.05, cy - r * 0.75, cx + r * 0.95, cy + r * 0.25], fill=col)
        d.polygon([(cx - r * 0.9, cy - r * 0.15), (cx + r * 0.9, cy - r * 0.15), (cx, cy + r * 0.95)], fill=col)
    elif kind == 'smile':
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=dk(col, 0.6), width=max(2, int(r * 0.1)))
        d.ellipse([cx - r * 0.45, cy - r * 0.4, cx - r * 0.15, cy - r * 0.05], fill=(40, 30, 30))
        d.ellipse([cx + r * 0.15, cy - r * 0.4, cx + r * 0.45, cy - r * 0.05], fill=(40, 30, 30))
        d.arc([cx - r * 0.55, cy - r * 0.4, cx + r * 0.55, cy + r * 0.6], 20, 160, fill=(40, 30, 30), width=max(2, int(r * 0.14)))
    elif kind == 'gem':
        d.polygon([(cx, cy - r), (cx + r * 0.8, cy - r * 0.2), (cx, cy + r), (cx - r * 0.8, cy - r * 0.2)], fill=col, outline=(255, 255, 255))
        d.polygon([(cx, cy - r), (cx + r * 0.3, cy - r * 0.2), (cx, cy + r * 0.2), (cx - r * 0.3, cy - r * 0.2)], fill=lt(col, 0.5))

CHARMS = [('flower', (240, 90, 160)), ('star', (255, 200, 40)), ('heart', (230, 50, 70)), ('smile', (255, 220, 60)),
          ('gem', (90, 200, 240)), ('flower', (170, 110, 230)), ('star', (120, 220, 120)), ('heart', (255, 130, 60)),
          ('gem', (240, 90, 160)), ('smile', (120, 210, 255))]

_CLOG = {}
def clog(w=600, color=(120, 200, 70), charms=0, flip=False):
    """Side view foam clog, toe pointing right. charms = number of holes filled (0..10)."""
    key = (w, tuple(color), charms, flip)
    if key in _CLOG:
        return _CLOG[key]
    h = int(w * 0.62)
    im, d = _ss(w, h)
    X = lambda u: u * w * SS
    Y = lambda v: v * h * SS
    sole = dk(color, 0.72)
    sole_pts = catmull([(X(0.02), Y(0.66)), (X(0.12), Y(0.60)), (X(0.5), Y(0.66)), (X(0.88), Y(0.68)), (X(0.99), Y(0.78)),
                        (X(0.95), Y(0.94)), (X(0.6), Y(0.92)), (X(0.2), Y(0.96)), (X(0.03), Y(0.9))])
    d.polygon(sole_pts, fill=sole)
    for k in range(9):
        x = X(0.08 + k * 0.1)
        d.line([(x, Y(0.88)), (x + X(0.03), Y(0.95))], fill=dk(sole, 0.7), width=max(2, int(SS * w * 0.012)))
    up = catmull([(X(0.06), Y(0.70)), (X(0.07), Y(0.42)), (X(0.22), Y(0.36)), (X(0.42), Y(0.30)), (X(0.56), Y(0.14)),
                  (X(0.75), Y(0.10)), (X(0.92), Y(0.22)), (X(0.99), Y(0.48)), (X(0.97), Y(0.74)), (X(0.6), Y(0.78)), (X(0.25), Y(0.78))])
    d.polygon(up, fill=color)
    d.polygon(catmull([(X(0.08), Y(0.66)), (X(0.5), Y(0.70)), (X(0.96), Y(0.66)), (X(0.97), Y(0.76)), (X(0.5), Y(0.80)), (X(0.07), Y(0.75))]), fill=dk(color, 0.88))
    d.arc([X(0.52), Y(0.14), X(0.98), Y(0.66)], 200, 290, fill=lt(color, 0.55), width=max(2, int(SS * w * 0.02)))
    d.polygon(catmull([(X(0.10), Y(0.40)), (X(0.25), Y(0.33)), (X(0.45), Y(0.30)), (X(0.52), Y(0.27)), (X(0.48), Y(0.36)), (X(0.30), Y(0.42)), (X(0.12), Y(0.46))]), fill=dk(color, 0.45))
    hr = w * 0.033 * SS
    for k, (u, v) in enumerate(HOLES):
        cx, cy = X(u), Y(v)
        d.ellipse([cx - hr, cy - hr * 0.85, cx + hr, cy + hr * 0.85], fill=dk(color, 0.42))
        d.arc([cx - hr, cy - hr * 0.85, cx + hr, cy + hr * 0.85], 200, 340, fill=dk(color, 0.3), width=SS * 2)
    sw = max(3, int(w * 0.06 * SS))
    d.arc([X(-0.04), Y(0.30), X(0.46), Y(0.80)], 100, 250, fill=dk(color, 0.9), width=sw)
    d.line([(X(0.17), Y(0.32)), (X(0.40), Y(0.46))], fill=dk(color, 0.9), width=sw)
    d.ellipse([X(0.38), Y(0.42), X(0.46), Y(0.55)], fill=lt(color, 0.25), outline=dk(color, 0.5), width=SS * 3)
    for k in range(min(charms, len(HOLES))):
        u, v = HOLES[k]
        kind, col = CHARMS[k]
        charm_draw(d, X(u), Y(v), hr * 1.9, kind, col)
    out = _down(im)
    if flip:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    _CLOG[key] = out
    return out

def hole_pos(w, k, flip=False):
    h = int(w * 0.62)
    u, v = HOLES[k]
    return ((1 - u) if flip else u) * w, v * h

def charm_sprite(k, r=40):
    im, d = _ss(r * 2.6, r * 2.6)
    kind, col = CHARMS[k % len(CHARMS)]
    charm_draw(d, r * 1.3 * SS, r * 1.3 * SS, r * SS, kind, col)
    return _down(im)

def put(img, sp, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale != 1.0:
        sp = sp.resize((max(1, int(sp.width * scale)), max(1, int(sp.height * scale))), Image.BILINEAR)
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        sp = sp.copy()
        sp.putalpha(sp.getchannel('A').point(lambda v: int(v * alpha)))
    paste_at(img, sp, int(cx - sp.width / 2), int(cy - sp.height / 2))

def floor_shadow(img, cx, y, w, a=0.35):
    sh = Image.new('RGBA', (int(w * 1.6), 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([20, 35, sh.width - 20, 85], fill=(0, 0, 0, int(255 * a)))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    paste_at(img, sh, int(cx - sh.width / 2), int(y - 60))

# ---------------------------------------------------------------- settings (plates)
_PL = {}
def cached(fn):
    def wrap(*a):
        k = (fn.__name__,) + a
        if k not in _PL:
            _PL[k] = fn(*a)
        return _PL[k].copy()
    return wrap

def finish_plate(im, vig=0.4, noise_seed=1):
    arr = to_arr(im)
    arr = arr * (0.94 + 0.08 * smooth_noise(PH, PW, 70, noise_seed, 3))[..., None]
    return plate_img(vignette(arr, vig))

def wood_floor(d, y0, base=(170, 120, 75)):
    d.rectangle([0, y0, PW, PH], fill=base)
    for k in range(-12, 13):
        xb = CX + k * 190
        d.line([(CX + (xb - CX) * 0.35, y0), (CX + (xb - CX) * 2.2, PH)], fill=dk(base, 0.78), width=5)
    y = y0
    gap = 40
    while y < PH:
        d.line([(0, y), (PW, y)], fill=dk(base, 0.86), width=3)
        gap *= 1.35
        y += gap

def window(d, x0, y0, x1, y1, scene='mountains', frame=(245, 245, 240)):
    d.rectangle([x0 - 22, y0 - 22, x1 + 22, y1 + 22], fill=frame)
    d.rectangle([x0, y0, x1, y1], fill=(150, 205, 240))
    hgt = y1 - y0
    wd = x1 - x0
    if scene == 'mountains':
        d.polygon([(x0, y0 + hgt * 0.75), (x0 + wd * 0.25, y0 + hgt * 0.32), (x0 + wd * 0.5, y0 + hgt * 0.62),
                   (x0 + wd * 0.72, y0 + hgt * 0.25), (x1, y0 + hgt * 0.6), (x1, y1), (x0, y1)], fill=(110, 130, 160))
        d.polygon([(x0 + wd * 0.25, y0 + hgt * 0.32), (x0 + wd * 0.2, y0 + hgt * 0.4), (x0 + wd * 0.31, y0 + hgt * 0.4)], fill=(250, 250, 255))
        d.polygon([(x0 + wd * 0.72, y0 + hgt * 0.25), (x0 + wd * 0.66, y0 + hgt * 0.34), (x0 + wd * 0.79, y0 + hgt * 0.34)], fill=(250, 250, 255))
        for k in range(7):
            tx = x0 + wd * (k + 0.5) / 7
            d.polygon([(tx, y1 - hgt * 0.28), (tx - 30, y1), (tx + 30, y1)], fill=(50, 100, 70))
    elif scene == 'city':
        for k in range(8):
            bx = x0 + wd * k / 8
            bh = hgt * (0.35 + 0.5 * ((k * 37) % 10) / 10)
            d.rectangle([bx + 6, y1 - bh, bx + wd / 8 - 6, y1], fill=(120, 140, 170))
            for wy in range(int(y1 - bh + 20), int(y1) - 20, 40):
                d.rectangle([bx + 20, wy, bx + 34, wy + 18], fill=(230, 235, 200))
    d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=frame, width=16)
    d.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], fill=frame, width=16)

@cached
def harbor_plate():
    arr = vgrad(PW, PH, [(0, '#5FB6EA'), (0.34, '#BFE6F7'), (0.36, '#2E8FC2'), (1, '#135C8A')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    hz = int(PH * 0.35)
    for (cx, cy, s) in ((220, 200, 1.0), (900, 330, 0.8), (1150, 120, 0.7)):
        for dx, dy, r in ((0, 0, 70), (60, -25, 60), (120, 5, 65), (-55, 15, 50)):
            d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s], fill=(255, 255, 255))
    d.polygon([(0, hz), (0, hz - 40), (300, hz - 70), (620, hz - 30), (900, hz - 60), (PW, hz - 25), (PW, hz)], fill=(80, 150, 110))
    for (bx, by, s) in ((260, hz + 60, 1.0), (1000, hz + 30, 0.7), (620, hz + 15, 0.5)):
        d.polygon([(bx - 110 * s, by), (bx + 120 * s, by), (bx + 90 * s, by + 40 * s), (bx - 85 * s, by + 40 * s)], fill=(250, 250, 250))
        d.line([(bx, by), (bx, by - 300 * s)], fill=(90, 80, 70), width=max(3, int(8 * s)))
        d.polygon([(bx + 6 * s, by - 290 * s), (bx + 6 * s, by - 20 * s), (bx + 150 * s, by - 20 * s)], fill=(255, 250, 240))
        d.polygon([(bx - 6 * s, by - 250 * s), (bx - 6 * s, by - 20 * s), (bx - 100 * s, by - 20 * s)], fill=(240, 120, 90))
    rng = np.random.default_rng(3)
    for k in range(90):
        y = hz + 20 + (k / 90) ** 1.6 * (PH - hz)
        x = rng.uniform(0, PW)
        L = 30 + (y - hz) * 0.12
        d.arc([x - L, y - 10, x + L, y + 10], 200, 340, fill=(170, 220, 245), width=max(2, int(2 + (y - hz) / 300)))
    dock_top = 1700
    d.polygon([(PW * 0.55, dock_top), (PW, dock_top - 60), (PW, PH), (PW * 0.42, PH)], fill=(150, 105, 65))
    for k in range(8):
        y = dock_top + k * 90
        d.line([(PW * 0.55 - (y - dock_top) * 0.06, y), (PW, y - 60 + k * 8)], fill=(110, 75, 45), width=6)
    for px in (PW * 0.56, PW * 0.93):
        d.rectangle([px - 34, dock_top - 260, px + 34, dock_top + 40], fill=(120, 85, 50))
        d.ellipse([px - 34, dock_top - 285, px + 34, dock_top - 240], fill=(160, 115, 70))
        d.line([(px - 34, dock_top - 200), (px + 34, dock_top - 180)], fill=(220, 200, 150), width=10)
    d.ellipse([PW * 0.93 - 80, dock_top - 230, PW * 0.93 + 80, dock_top - 70], outline=(240, 90, 60), width=36)
    return finish_plate(im, 0.35, 2)

@cached
def hallway_plate():
    im = Image.new('RGBA', (PW, PH), (235, 230, 215))
    d = ImageDraw.Draw(im)
    fy = 1620
    d.rectangle([0, 0, PW, fy], fill=(232, 226, 208))
    d.rectangle([0, 0, PW, 160], fill=(250, 250, 245))
    for x in range(0, PW, 260):
        d.rectangle([x + 40, 40, x + 220, 110], fill=(255, 255, 235))
    ly0, ly1 = 520, fy - 30
    for k in range(10):
        x = k * 130
        d.rectangle([x + 4, ly0, x + 126, ly1], fill=(70, 140, 205), outline=(40, 90, 140), width=4)
        for vy in range(ly0 + 40, ly0 + 120, 18):
            d.line([(x + 30, vy), (x + 100, vy)], fill=(40, 90, 140), width=5)
        d.rectangle([x + 98, ly0 + 380, x + 112, ly0 + 440], fill=(200, 205, 210))
        d.rectangle([x + 20, ly0 + 160, x + 70, ly0 + 200], fill=(245, 245, 240))
    d.rectangle([0, ly0 - 20, PW, ly0], fill=(40, 90, 140))
    d.rectangle([380, 220, 900, 470], fill=(190, 140, 90), outline=(120, 80, 50), width=12)
    for (x, y, c) in ((420, 250, (255, 240, 120)), (560, 270, (160, 220, 255)), (700, 245, (255, 170, 190)), (480, 360, (200, 255, 190)), (650, 370, (255, 255, 255)), (790, 330, (255, 210, 140))):
        d.rectangle([x, y, x + 90, y + 75], fill=c)
        d.ellipse([x + 38, y - 6, x + 52, y + 8], fill=(220, 40, 40))
    y, gap, k = fy, 50, 0
    while y < PH:
        d.rectangle([0, y, PW, y + gap], fill=(215, 210, 200) if k % 2 == 0 else (185, 180, 172))
        y += gap
        gap *= 1.25
        k += 1
    for j in range(-8, 9):
        d.line([(CX + j * 60, fy), (CX + j * 260, PH)], fill=(160, 155, 150), width=3)
    d.rectangle([0, fy - 30, PW, fy], fill=(90, 80, 70))
    return finish_plate(im, 0.35, 3)

@cached
def cabin_plate():
    im = Image.new('RGBA', (PW, PH), (180, 130, 85))
    d = ImageDraw.Draw(im)
    fy = 1680
    for k in range(0, fy, 70):
        d.rectangle([0, k, PW, k + 66], fill=(178 + (k // 70 % 3) * 6, 126, 82))
        d.line([(0, k + 66), (PW, k + 66)], fill=(130, 90, 55), width=4)
    window(d, 300, 300, 1000, 900, 'mountains', (245, 240, 225))
    d.rectangle([60, 1040, 520, 1066], fill=(110, 75, 45))
    for k, c in enumerate([(200, 60, 60), (60, 120, 190), (230, 190, 60), (90, 160, 90)]):
        d.rectangle([80 + k * 60, 930, 130 + k * 60, 1040], fill=c)
    d.line([(1120, 420), (1220, 1150)], fill=(140, 95, 55), width=26)
    d.ellipse([1170, 1060, 1270, 1260], fill=(140, 95, 55))
    wood_floor(d, fy, (150, 102, 64))
    d.ellipse([140, 1850, 1160, 2200], fill=(190, 70, 60))
    d.ellipse([220, 1890, 1080, 2160], outline=(240, 200, 120), width=12)
    d.rectangle([0, fy - 24, PW, fy], fill=(100, 65, 40))
    return finish_plate(im, 0.4, 4)

@cached
def deck_plate():
    arr = vgrad(PW, PH, [(0, '#7CCBF0'), (0.18, '#CBEFFB'), (0.2, '#3CA2D2'), (1, '#0F4F7A')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    hz = int(PH * 0.2)
    d.polygon([(0, hz), (0, hz - 30), (500, hz - 55), (900, hz - 20), (PW, hz - 40), (PW, hz)], fill=(90, 160, 110))
    d.polygon([(0, 500), (330, 560), (260, 1300), (0, 1350)], fill=(245, 245, 240))
    d.polygon([(0, 560), (318, 610), (312, 680), (0, 640)], fill=(40, 90, 160))
    for k in range(4):
        d.ellipse([40 + k * 60, 760, 80 + k * 60, 800], fill=(150, 200, 230), outline=(120, 120, 120), width=5)
    rng = np.random.default_rng(5)
    for k in range(140):
        y = hz + 20 + (k / 140) ** 1.4 * (PH - hz)
        x = rng.uniform(0, PW)
        L = 30 + (y - hz) * 0.1
        d.arc([x - L, y - 12, x + L, y + 12], 200, 340, fill=(150, 210, 240), width=max(2, int(2 + (y - hz) / 260)))
    d.polygon([(0, 1900), (PW, 1820), (PW, PH), (0, PH)], fill=(160, 112, 70))
    for k in range(7):
        x = k * 220
        d.line([(x, 1900 - x * 0.06), (x - 60, PH)], fill=(110, 75, 45), width=8)
    d.line([(0, 1900), (PW, 1820)], fill=(200, 150, 100), width=12)
    return finish_plate(im, 0.35, 5)

@cached
def boatshow_plate():
    arr = vgrad(PW, PH, [(0, '#58B4EC'), (0.4, '#C6EBFA'), (1, '#C6EBFA')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.rectangle([0, 900, PW, 1150], fill=(50, 140, 190))
    for k in range(9):
        x = 40 + k * 150
        d.line([(x, 1000), (x + 10, 260 + (k % 3) * 80)], fill=(235, 235, 235), width=8)
        d.polygon([(x - 70, 1000), (x + 90, 1000), (x + 60, 1040), (x - 50, 1040)], fill=(250, 250, 250))
    for (px, ph) in ((120, 520), (1180, 480)):
        d.line([(px, 1150), (px + 30, ph)], fill=(140, 100, 60), width=34)
        for a in range(0, 360, 45):
            r = math.radians(a)
            d.polygon([(px + 30, ph), (px + 30 + math.cos(r) * 230, ph + math.sin(r) * 90 + 40), (px + 30 + math.cos(r) * 150, ph + math.sin(r) * 60 + 70)], fill=(50, 140, 70))
    d.polygon([(150, 760), (CX, 560), (PW - 150, 760)], fill=(250, 250, 250))
    for k in range(6):
        x0 = 150 + k * (PW - 300) / 6
        d.polygon([(x0, 760), (x0 + (PW - 300) / 12, 830), (x0 + (PW - 300) / 6, 760)], fill=(230, 80, 70) if k % 2 == 0 else (250, 250, 250))
    d.rectangle([150, 760, 170, 1500], fill=(220, 220, 225))
    d.rectangle([PW - 170, 760, PW - 150, 1500], fill=(220, 220, 225))
    d.rectangle([0, 1150, PW, PH], fill=(175, 130, 85))
    y, g = 1150, 30
    while y < PH:
        d.line([(0, y), (PW, y)], fill=(130, 92, 58), width=4)
        y += g
        g *= 1.25
    return finish_plate(im, 0.3, 6)

@cached
def kitchen_plate():
    im = Image.new('RGBA', (PW, PH), (250, 240, 220))
    d = ImageDraw.Draw(im)
    for y in range(0, 1500, 90):
        for x in range(-(y // 90 % 2) * 45, PW, 90):
            d.rectangle([x + 3, y + 3, x + 87, y + 87], fill=(250, 246, 236), outline=(210, 200, 185), width=3)
    window(d, 380, 260, 900, 720, 'mountains', (255, 255, 255))
    d.polygon([(330, 230), (480, 230), (420, 780), (330, 780)], fill=(240, 120, 140))
    d.polygon([(950, 230), (800, 230), (860, 780), (950, 780)], fill=(240, 120, 140))
    d.rectangle([0, 120, 300, 620], fill=(110, 170, 160), outline=(70, 120, 110), width=8)
    d.rectangle([1000, 120, PW, 620], fill=(110, 170, 160), outline=(70, 120, 110), width=8)
    d.ellipse([260, 360, 284, 384], fill=(230, 200, 120))
    d.ellipse([1020, 360, 1044, 384], fill=(230, 200, 120))
    d.rectangle([0, 900, 300, 920], fill=(140, 95, 60))
    for k, c in enumerate([(240, 180, 70), (200, 80, 70), (120, 170, 90)]):
        d.rounded_rectangle([20 + k * 95, 780, 100 + k * 95, 900], 18, fill=c)
        d.rectangle([28 + k * 95, 765, 92 + k * 95, 790], fill=(200, 200, 205))
    d.rectangle([1000, 900, PW, 920], fill=(140, 95, 60))
    for k in range(3):
        d.ellipse([1020 + k * 90, 820, 1100 + k * 90, 900], fill=(250, 250, 250), outline=(180, 180, 190), width=5)
    wood_floor(d, 1500, (195, 150, 105))
    return finish_plate(im, 0.35, 7)

def table_front(img, y, color=(160, 110, 70), top=(205, 160, 110)):
    d = ImageDraw.Draw(img)
    d.polygon([(-20, y), (PW + 20, y), (PW + 20, y + 70), (-20, y + 70)], fill=top)
    d.rectangle([-20, y + 70, PW + 20, PH], fill=color)
    for x in range(0, PW, 160):
        d.line([(x, y + 70), (x, PH)], fill=dk(color, 0.85), width=4)
    d.line([(-20, y), (PW + 20, y)], fill=lt(top, 0.3), width=6)

@cached
def basement_plate():
    im = Image.new('RGBA', (PW, PH), (150, 150, 145))
    d = ImageDraw.Draw(im)
    for y in range(0, 1600, 110):
        for x in range(-(y // 110 % 2) * 110, PW, 220):
            d.rectangle([x + 4, y + 4, x + 216, y + 106], fill=(165 + (x * 7 + y) % 13, 162, 155), outline=(120, 118, 112), width=4)
    d.rectangle([520, 120, 820, 290], fill=(250, 250, 245))
    d.rectangle([540, 140, 800, 270], fill=(160, 210, 120))
    for k in range(9):
        d.rectangle([0, 520 + k * 120, 320 - k * 30, 560 + k * 120], fill=(150, 105, 65), outline=(100, 70, 40), width=4)
    d.line([(330, 420), (40, 1600)], fill=(110, 75, 45), width=18)
    for sy in (520, 860, 1200):
        d.rectangle([860, sy, PW, sy + 18], fill=(110, 115, 125))
        for k in range(3):
            d.rectangle([880 + k * 135, sy - 150, 990 + k * 135, sy], fill=(200, 160, 110), outline=(150, 115, 75), width=4)
            d.line([(880 + k * 135, sy - 120), (990 + k * 135, sy - 120)], fill=(150, 115, 75), width=6)
    d.line([(862, 300), (862, 1600)], fill=(110, 115, 125), width=14)
    d.line([(CX, 0), (CX, 260)], fill=(40, 40, 40), width=6)
    d.ellipse([CX - 36, 250, CX + 36, 330], fill=(255, 240, 170))
    d.rectangle([0, 1600, PW, PH], fill=(120, 120, 118))
    d.rectangle([0, 1600, PW, 1630], fill=(90, 90, 88))
    return finish_plate(im, 0.45, 8)

@cached
def office_plate():
    im = Image.new('RGBA', (PW, PH), (225, 230, 238))
    d = ImageDraw.Draw(im)
    window(d, 120, 200, 1176, 1000, 'city', (200, 205, 215))
    d.rectangle([60, 1350, 200, 1600], fill=(200, 120, 70))
    for a in range(-60, 61, 20):
        r = math.radians(a - 90)
        d.ellipse([130 + math.cos(r) * 150 - 40, 1300 + math.sin(r) * 200 - 80, 130 + math.cos(r) * 150 + 40, 1300 + math.sin(r) * 200 + 80], fill=(60, 150, 80))
    d.rectangle([1000, 1080, 1250, 1360], fill=(255, 255, 255), outline=(80, 80, 90), width=6)
    for k, hh in enumerate((60, 110, 170, 240)):
        d.rectangle([1030 + k * 55, 1330 - hh, 1070 + k * 55, 1330], fill=(60, 170, 90))
    d.line([(1040, 1360), (1000, 1620)], fill=(80, 80, 90), width=8)
    d.line([(1210, 1360), (1250, 1620)], fill=(80, 80, 90), width=8)
    d.rectangle([0, 1600, PW, PH], fill=(90, 95, 120))
    for k in range(-6, 7):
        d.line([(CX + k * 80, 1600), (CX + k * 300, PH)], fill=(80, 85, 110), width=4)
    return finish_plate(im, 0.35, 9)

@cached
def living_plate():
    im = Image.new('RGBA', (PW, PH), (200, 220, 205))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 80):
        d.rectangle([x, 0, x + 40, 1500], fill=(190, 212, 196))
    d.rectangle([140, 300, 460, 560], fill=(250, 245, 230), outline=(140, 95, 55), width=18)
    d.polygon([(170, 530), (280, 380), (360, 470), (430, 400), (430, 530)], fill=(90, 150, 200))
    d.rectangle([840, 260, 1120, 620], fill=(250, 245, 230), outline=(140, 95, 55), width=18)
    d.ellipse([920, 340, 1040, 460], fill=(240, 180, 60))
    d.polygon([(1080, 860), (1240, 860), (1200, 740), (1120, 740)], fill=(250, 230, 170))
    d.line([(1160, 860), (1160, 1500)], fill=(80, 70, 60), width=10)
    d.rounded_rectangle([60, 1080, 1000, 1360], 60, fill=(230, 120, 90))
    d.rounded_rectangle([20, 1240, 1040, 1560], 50, fill=(215, 105, 78))
    d.rounded_rectangle([0, 1150, 120, 1560], 40, fill=(200, 95, 70))
    d.rounded_rectangle([940, 1150, 1060, 1560], 40, fill=(200, 95, 70))
    wood_floor(d, 1560, (175, 128, 88))
    d.polygon([(100, 1800), (1200, 1800), (1296, 2250), (0, 2250)], fill=(90, 120, 180))
    d.polygon([(150, 1840), (1150, 1840), (1230, 2200), (60, 2200)], outline=(240, 220, 160), width=10)
    return finish_plate(im, 0.35, 10)

@cached
def bedroom_plate():
    im = Image.new('RGBA', (PW, PH), (250, 215, 225))
    d = ImageDraw.Draw(im)
    for y in range(40, 1500, 160):
        for x in range((y // 160 % 2) * 80, PW, 160):
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(255, 235, 240))
    d.line([(0, 140), (PW, 140)], fill=(120, 100, 100), width=2)
    for k in range(14):
        x = 40 + k * 90
        y = 140 + 30 * math.sin(k * 0.9)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=[(255, 230, 120), (255, 160, 200), (160, 220, 255)][k % 3])
    d.ellipse([820, 300, 1220, 820], fill=(220, 230, 240), outline=(255, 255, 255), width=24)
    d.line([(900, 420), (980, 340)], fill=(255, 255, 255), width=14)
    d.rounded_rectangle([-40, 1000, 520, 1620], 40, fill=(160, 120, 210))
    d.rounded_rectangle([-40, 900, 300, 1120], 50, fill=(255, 255, 255))
    d.rectangle([-40, 1300, 520, 1620], fill=(140, 100, 190))
    d.rectangle([380, 300, 640, 640], fill=(120, 210, 200))
    d.ellipse([440, 380, 580, 520], fill=(255, 240, 120))
    d.rectangle([620, 900, 1250, 924], fill=(255, 255, 255))
    for k, c in enumerate([(255, 180, 200), (180, 220, 255), (200, 240, 180), (255, 220, 140)]):
        d.ellipse([650 + k * 150, 790, 770 + k * 150, 905], fill=c)
        d.ellipse([680 + k * 150, 830, 694 + k * 150, 844], fill=(50, 40, 40))
        d.ellipse([726 + k * 150, 830, 740 + k * 150, 844], fill=(50, 40, 40))
    d.rectangle([0, 1620, PW, PH], fill=(235, 225, 230))
    for x in range(0, PW, 120):
        d.line([(x, 1620), (x + (x - CX) * 0.8, PH)], fill=(215, 200, 210), width=4)
    d.ellipse([200, 1900, 1100, 2240], fill=(255, 190, 210))
    return finish_plate(im, 0.35, 11)

# ---------------------------------------------------------------- characters (same person = same look)
TEEN = dict(PRESETS['girl'])
FRIEND_A = dict(PRESETS['boy'], top=(240, 150, 50), hat_color=(40, 110, 190))
FRIEND_B = dict(PRESETS['worker'], hat=None, top=(60, 170, 160), hair='messy')
FRIEND_C = dict(PRESETS['boss'], top=(200, 70, 80), tie=None)
SHERI = dict(PRESETS['woman'], skin='light', hair='long', hair_color=(150, 95, 50), top=(240, 110, 160), dress=False, bottom=(60, 70, 120))
KID1 = dict(PRESETS['kid'])
KID2 = dict(PRESETS['girl'], child=True, top=(120, 200, 240), hair_color=(150, 95, 50), skin='light')
GRANDPA = dict(PRESETS['grandma'], hair='short', dress=False, top=(120, 140, 90), mustache=True)
EXEC = dict(PRESETS['boss'], skin='medium', hair_color=(40, 30, 25), top=(40, 50, 80), tie=(60, 170, 90))
SHOPPER1 = dict(PRESETS['salesman'])
SHOPPER2 = dict(PRESETS['grandma'])

def P(img, look, x, floor, t, expr='happy', talk=False, arm_l=15, arm_r=15, scale=0.9, bob=1.0, phase=0.0, look_dir=0.0):
    b = math.sin(t * 5 + phase) * 6 * bob
    spr, anc = person(**look, expr=expr, talk=talk, arm_l=arm_l, arm_r=arm_r, scale=scale, look=look_dir)
    ox, oy = paste_person(img, spr, anc, x, floor + b)
    return {k: (v[0] + ox, v[1] + oy) for k, v in anc.items() if k != 'height'}

# ---------------------------------------------------------------- scene base
class Sc:
    focus = (CX, 1152)
    z0, z1 = 1.0, 1.08
    punch = 0.08

    def __init__(self, words, dur, idx):
        self.words, self.dur, self.idx = words, dur, idx
        self.rd = 1 if idx % 2 == 0 else -1

    def we(self, key, which='t0'):
        for w in self.words:
            if key.lower() in w['w'].lower():
                return w[which]
        raise KeyError(key)

    def shots(self):
        return [(0.0, self.z0, self.z1, self.focus[0], self.focus[1])]

    def cam(self, t):
        sh = self.shots()
        k = 0
        for i, s in enumerate(sh):
            if t >= s[0]:
                k = i
        t0 = sh[k][0]
        t1 = sh[k + 1][0] if k + 1 < len(sh) else self.dur
        u = clamp01((t - t0) / max(0.01, t1 - t0))
        z = sh[k][1] + (sh[k][2] - sh[k][1]) * ease_in_out(u)
        p = 1 - ease_out((t - t0) / 0.3)
        z *= 1 + self.punch * p
        return z, sh[k][3], sh[k][4], 1.5 * p * self.rd

    def events(self):
        return []

    def dyn(self, img, t):
        pass

def chip_at(img, txt, cx, cy, t, t0, dot=(240, 90, 160)):
    if t < t0:
        return
    sp = chip(txt, 58, dot=dot)
    u = clamp01((t - t0) / 0.25)
    paste_center(img, sp, cx, cy, scale=0.6 + 0.4 * ease_back(u, 2.2), alpha=clamp01(u * 3))

def splash(img, cx, cy, t, t0, n=16, spread=260, col=(230, 245, 255)):
    if t < t0 or t > t0 + 1.2:
        return
    u = (t - t0)
    d = ImageDraw.Draw(img)
    for k in range(n):
        a = math.radians(200 + 140 * k / max(1, n - 1))
        v = spread * (0.6 + 0.5 * ((k * 7) % 5) / 5)
        x = cx + math.cos(a) * v * u * 1.6
        y = cy + math.sin(a) * v * u * 2.2 + 900 * u * u
        r = max(2, 18 * (1 - u))
        d.ellipse([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=col)

def ripples(img, cx, cy, t, w=320):
    for k in range(3):
        ph = (t * 0.8 + k / 3) % 1
        rw = w * (0.6 + ph)
        a = int(200 * (1 - ph))
        ov = Image.new('RGBA', (int(rw * 2 + 20), int(rw * 0.5 + 20)), (0, 0, 0, 0))
        ImageDraw.Draw(ov).ellipse([10, 10, ov.width - 10, ov.height - 10], outline=(220, 240, 255, a), width=6)
        paste_at(img, ov, int(cx - ov.width / 2), int(cy - ov.height / 2))

GREEN = (120, 200, 70)
PINK = (245, 120, 170)
BLUE = (80, 170, 230)
CLOG_COLS = [(120, 200, 70), (245, 120, 170), (80, 170, 230), (250, 200, 60), (170, 120, 230), (250, 130, 70), (240, 240, 240)]

def bill_sprite(w=170):
    im, d = _ss(w, w * 0.45)
    d.rounded_rectangle([0, 0, w * SS - 1, w * 0.45 * SS - 1], 10, fill=(130, 190, 110), outline=(70, 120, 60), width=6)
    d.ellipse([w * 0.35 * SS, w * 0.07 * SS, w * 0.65 * SS, w * 0.38 * SS], fill=(180, 225, 160), outline=(70, 120, 60), width=4)
    d.text((w * 0.43 * SS, w * 0.04 * SS), '$', font=font(int(w * 0.28 * SS)), fill=(60, 110, 50))
    return _down(im)


# ================================================================ NUTELLA props (generic, no logos)
CHOC = (112, 66, 36)
CHOC_TOP = (148, 92, 52)
CHOC_CUT = (135, 82, 46)
FOIL = (205, 210, 218)

_LOAF = {}
def loaf(w=900, h=None, foil=True, cut_x=None):
    """Solid hazelnut-cocoa loaf. front face + top + right side. foil wraps the left end."""
    h = h or int(w * 0.95)
    key = (w, h, foil)
    if key in _LOAF:
        return _LOAF[key]
    im, d = _ss(w, h)
    s = SS
    dep = h * 0.2
    fx1 = w * 0.86
    rng = np.random.default_rng(7)
    # top
    d.polygon([(0, dep * s), (w * 0.14 * s, 0), (w * s, 0), (fx1 * s, dep * s)], fill=CHOC_TOP)
    # right side
    d.polygon([(fx1 * s, dep * s), (w * s, 0), (w * s, (h - dep) * s), (fx1 * s, h * s - 1)], fill=dk(CHOC, 0.78))
    # front
    d.rectangle([0, dep * s, fx1 * s, h * s - 1], fill=CHOC)
    for k in range(260):
        x = rng.uniform(0.02, 0.98) * fx1
        y = rng.uniform(dep + 10, h - 10)
        r = rng.uniform(3, 8)
        d.ellipse([(x - r) * s, (y - r * 0.8) * s, (x + r) * s, (y + r * 0.8) * s], fill=(165, 110, 65) if k % 3 else (90, 50, 25))
    # gloss
    d.line([(w * 0.2 * s, dep * 0.45 * s), (w * 0.85 * s, dep * 0.45 * s)], fill=lt(CHOC_TOP, 0.35), width=int(10 * s))
    d.line([(fx1 * 0.05 * s, (dep + 20) * s), (fx1 * 0.05 * s, (h - 30) * s)], fill=lt(CHOC, 0.2), width=int(8 * s))
    if foil:
        fw = w * 0.34
        pts = [(0, dep * s - 6), (w * 0.14 * s, 0), ((w * 0.14 + fw) * s, 0)]
        # crinkly right edge going down front
        for k in range(12):
            yy = dep + (h - dep) * k / 11
            xx = fw + (14 if k % 2 else -10)
            pts.append((xx * s, yy * s))
        pts += [(0, h * s - 1)]
        d.polygon(pts, fill=FOIL)
        for k in range(18):
            x0 = rng.uniform(0.02, 0.9) * fw
            y0 = rng.uniform(dep, h)
            d.line([(x0 * s, y0 * s), ((x0 + rng.uniform(-40, 40)) * s, (y0 + rng.uniform(20, 70)) * s)], fill=(235, 238, 245) if k % 2 else (160, 165, 175), width=int(4 * s))
        d.polygon([(w * 0.14 * s, 0), ((w * 0.14 + fw) * s, 0), ((w * 0.12 + fw) * s, dep * 0.5 * s), (w * 0.07 * s, dep * 0.5 * s)], fill=(235, 238, 244))
    out = _down(im)
    _LOAF[key] = out
    return out

def slab_sprite(w=120, h=700):
    """A cut slice seen from the side (thin block)."""
    im, d = _ss(w + 40, h)
    s = SS
    d.polygon([(0, 30 * s), (40 * s, 0), ((w + 40) * s, 0), (w * s, 30 * s)], fill=CHOC_TOP)
    d.rectangle([0, 30 * s, w * s, h * s - 1], fill=CHOC_CUT)
    d.polygon([(w * s, 30 * s), ((w + 40) * s - 1, 0), ((w + 40) * s - 1, (h - 30) * s), (w * s, h * s - 1)], fill=dk(CHOC, 0.8))
    rng = np.random.default_rng(3)
    for k in range(40):
        x, y, r = rng.uniform(6, w - 6), rng.uniform(40, h - 10), rng.uniform(3, 7)
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=(170, 115, 70))
    return _down(im)

_JAR = {}
def jar(w=300, lid=True, level=1.0):
    key = (w, lid, level)
    if key in _JAR:
        return _JAR[key]
    h = int(w * 1.3)
    im, d = _ss(w, h)
    s = SS
    lh = h * 0.18
    body = [w * 0.04 * s, lh * 0.85 * s, w * 0.96 * s, h * s - 1]
    d.rounded_rectangle(body, int(w * 0.16 * s), fill=(225, 235, 240))
    top = lh * 0.85 + (h - lh * 0.85) * (1 - level) + 12
    if level > 0:
        d.rounded_rectangle([w * 0.08 * s, min(top, h - 40) * s, w * 0.92 * s, (h - 8) * s], int(min(w * 0.13, (h - 8 - min(top, h - 40)) / 2 - 1) * s), fill=(95, 55, 28))
    # label (generic: hazelnut + bread drawing, no text)
    ly0, ly1 = h * 0.42, h * 0.80
    d.rectangle([w * 0.04 * s, ly0 * s, w * 0.96 * s, ly1 * s], fill=(250, 248, 242))
    d.rectangle([w * 0.04 * s, ly0 * s, w * 0.96 * s, (ly0 + 10) * s], fill=(200, 60, 50))
    d.rectangle([w * 0.04 * s, (ly1 - 10) * s, w * 0.96 * s, ly1 * s], fill=(200, 60, 50))
    cx, cy = w * 0.38, (ly0 + ly1) / 2
    d.rounded_rectangle([(cx - w * 0.2) * s, (cy - w * 0.12) * s, (cx + w * 0.12) * s, (cy + w * 0.16) * s], int(w * 0.05 * s), fill=(225, 175, 105))
    d.rounded_rectangle([(cx - w * 0.16) * s, (cy - w * 0.08) * s, (cx + w * 0.08) * s, (cy + w * 0.12) * s], int(w * 0.04 * s), fill=(110, 62, 32))
    hx, hy = w * 0.68, cy
    d.ellipse([(hx - w * 0.11) * s, (hy - w * 0.09) * s, (hx + w * 0.11) * s, (hy + w * 0.12) * s], fill=(170, 105, 55))
    d.chord([(hx - w * 0.11) * s, (hy - w * 0.02) * s, (hx + w * 0.11) * s, (hy + w * 0.14) * s], 0, 180, fill=(215, 175, 125))
    # glass shine
    d.rounded_rectangle([w * 0.12 * s, (lh + 10) * s, w * 0.2 * s, (ly0 - 8) * s], int(6 * s), fill=(255, 255, 255, 170))
    if lid:
        d.rounded_rectangle([0, 0, w * s - 1, lh * s], int(w * 0.06 * s), fill=(250, 250, 250), outline=(205, 205, 210), width=int(3 * s))
        for k in range(1, 14):
            x = w * k / 14 * s
            d.line([(x, 6 * s), (x, (lh - 6) * s)], fill=(220, 220, 226), width=int(2 * s))
    out = _down(im)
    _JAR[key] = out
    return out

_NUT = {}
def nut(r=40, rot=0):
    key = (r, rot)
    if key in _NUT:
        return _NUT[key]
    im, d = _ss(r * 2.4, r * 2.6)
    s = SS
    cx, cy = r * 1.2 * s, r * 1.35 * s
    R = r * s
    d.ellipse([cx - R, cy - R * 0.95, cx + R, cy + R * 1.05], fill=(165, 100, 50))
    d.polygon([(cx - R * 0.45, cy - R * 0.75), (cx, cy - R * 1.3), (cx + R * 0.45, cy - R * 0.75)], fill=(165, 100, 50))
    d.chord([cx - R, cy - R * 0.05, cx + R, cy + R * 1.05], 0, 180, fill=(220, 180, 130))
    for k in range(6):
        x = cx - R * 0.7 + k * R * 0.28
        d.line([(x, cy + R * 0.2), (x + R * 0.05, cy + R * 0.9)], fill=(190, 150, 100), width=max(2, int(R * 0.06)))
    d.ellipse([cx - R * 0.55, cy - R * 0.7, cx - R * 0.15, cy - R * 0.3], fill=(205, 145, 90))
    out = _down(im)
    if rot:
        out = out.rotate(rot, resample=Image.BICUBIC, expand=True)
    _NUT[key] = out
    return out

def nut_d(d, x, y, r, seed=0):
    """Fast inline hazelnut for heaps."""
    c = [(165, 100, 50), (150, 90, 45), (180, 112, 58)][seed % 3]
    d.ellipse([x - r, y - r * 0.9, x + r, y + r], fill=c)
    d.chord([x - r, y, x + r, y + r], 0, 180, fill=(215, 172, 120))
    d.ellipse([x - r * 0.5, y - r * 0.65, x - r * 0.15, y - r * 0.3], fill=lt(c, 0.3))

def bread(w=300, spread=0.0, slab=False):
    h = int(w * 0.9)
    im, d = _ss(w, h)
    s = SS
    crust = (190, 125, 60)
    d.rounded_rectangle([0, h * 0.25 * s, w * s - 1, h * s - 1], int(w * 0.08 * s), fill=crust)
    d.ellipse([0, 0, w * 0.55 * s, h * 0.55 * s], fill=crust)
    d.ellipse([w * 0.45 * s, 0, w * s - 1, h * 0.55 * s], fill=crust)
    m = w * 0.07
    d.rounded_rectangle([m * s, h * 0.27 * s, (w - m) * s, (h - m) * s], int(w * 0.06 * s), fill=(245, 220, 165))
    d.ellipse([m * s, m * s, (w * 0.55 - m * 0.3) * s, h * 0.5 * s], fill=(245, 220, 165))
    d.ellipse([(w * 0.45 + m * 0.3) * s, m * s, (w - m) * s, h * 0.5 * s], fill=(245, 220, 165))
    if slab:
        d.rounded_rectangle([w * 0.16 * s, h * 0.3 * s, w * 0.84 * s, h * 0.8 * s], int(10 * s), fill=CHOC_CUT, outline=dk(CHOC, 0.8), width=int(4 * s))
        rng = np.random.default_rng(1)
        for k in range(14):
            x, y = rng.uniform(0.2, 0.8) * w, rng.uniform(0.35, 0.75) * h
            d.ellipse([(x - 5) * s, (y - 4) * s, (x + 5) * s, (y + 4) * s], fill=(175, 118, 72))
    if spread > 0:
        pts = []
        for k in range(28):
            a = 2 * math.pi * k / 28
            rr = 1 + 0.08 * math.sin(a * 5)
            pts.append((w * 0.5 * s + math.cos(a) * w * 0.36 * spread * rr * s, h * 0.55 * s + math.sin(a) * h * 0.3 * spread * rr * s))
        d.polygon(pts, fill=(105, 60, 30))
        d.arc([w * 0.3 * s, h * 0.4 * s, w * 0.7 * s, h * 0.7 * s], 200, 320, fill=(150, 95, 55), width=int(6 * s))
    return _down(im)

def knife(L=520):
    im, d = _ss(L, L * 0.18)
    s = SS
    hh = L * 0.18
    d.rounded_rectangle([0, hh * 0.3 * s, L * 0.32 * s, hh * 0.8 * s], int(10 * s), fill=(45, 40, 40))
    for k in range(3):
        x = L * (0.07 + k * 0.09)
        d.ellipse([(x - 6) * s, (hh * 0.55 - 6) * s, (x + 6) * s, (hh * 0.55 + 6) * s], fill=(200, 200, 205))
    d.polygon([(L * 0.32 * s, hh * 0.2 * s), (L * s - 1, hh * 0.55 * s), (L * 0.32 * s, hh * 0.95 * s)], fill=(215, 220, 228))
    d.line([(L * 0.32 * s, hh * 0.3 * s), (L * 0.95 * s, hh * 0.55 * s)], fill=(250, 252, 255), width=int(4 * s))
    return _down(im)

def bowl(w=620, fill=0.0, swirl=0.0):
    h = int(w * 0.62)
    im, d = _ss(w, h)
    s = SS
    d.chord([0, -h * 0.55 * s, w * s - 1, h * s - 1], 0, 180, fill=(235, 238, 242))
    d.chord([w * 0.08 * s, -h * 0.4 * s, w * 0.92 * s, h * 0.9 * s], 30, 150, fill=(215, 220, 228))
    d.rectangle([w * 0.1 * s, h * 0.55 * s, w * 0.9 * s, h * 0.6 * s], fill=(90, 150, 210))
    d.ellipse([0, 0, w * s - 1, h * 0.3 * s], fill=(205, 210, 218))
    if fill > 0:
        d.ellipse([w * 0.06 * s, h * 0.03 * s, w * 0.94 * s, h * 0.27 * s], fill=(150, 95, 50) if swirl == 0 else (105, 62, 32))
    d.ellipse([0, 0, w * s - 1, h * 0.3 * s], outline=(250, 250, 252), width=int(8 * s))
    return _down(im)

def sparkle(d, x, y, r, col=(255, 240, 150)):
    d.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22), (x, y + r), (x - r * 0.22, y + r * 0.22), (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=col)

def heart_d(d, cx, cy, r, col=(240, 80, 120)):
    d.ellipse([cx - r * 0.95, cy - r * 0.75, cx + r * 0.05, cy + r * 0.25], fill=col)
    d.ellipse([cx - r * 0.05, cy - r * 0.75, cx + r * 0.95, cy + r * 0.25], fill=col)
    d.polygon([(cx - r * 0.9, cy - r * 0.15), (cx + r * 0.9, cy - r * 0.15), (cx, cy + r * 0.95)], fill=col)

# ================================================================ NUTELLA plates
def subway_wall(d, y1, base=(245, 242, 235), line=(205, 200, 192), tw=120, th=60):
    for y in range(0, y1, th):
        off = (y // th % 2) * tw // 2
        for x in range(-off, PW, tw):
            d.rectangle([x + 2, y + 2, x + tw - 2, y + th - 2], fill=base, outline=line, width=3)

def shelf(d, x0, x1, y, items, col=(150, 105, 65)):
    d.rectangle([x0, y, x1, y + 22], fill=col)
    d.rectangle([x0, y + 22, x1, y + 34], fill=dk(col, 0.7))
    x = x0 + 20
    for (iw, ih, c, kind) in items:
        if x + iw > x1 - 10:
            break
        if kind == 'jar':
            d.rounded_rectangle([x, y - ih, x + iw, y], 10, fill=c)
            d.rectangle([x - 4, y - ih - 18, x + iw + 4, y - ih + 4], fill=(240, 240, 240))
        elif kind == 'tin':
            d.rectangle([x, y - ih, x + iw, y], fill=c, outline=dk(c, 0.7), width=4)
            d.rectangle([x, y - ih * 0.65, x + iw, y - ih * 0.35], fill=lt(c, 0.6))
        elif kind == 'box':
            d.rectangle([x, y - ih, x + iw, y], fill=c, outline=dk(c, 0.7), width=4)
            d.ellipse([x + iw * 0.25, y - ih * 0.7, x + iw * 0.75, y - ih * 0.3], fill=lt(c, 0.5))
        elif kind == 'plant':
            d.rectangle([x, y - ih * 0.4, x + iw, y], fill=(200, 110, 70))
            for a in range(-50, 60, 25):
                r = math.radians(a - 90)
                d.ellipse([x + iw / 2 + math.cos(r) * iw * 0.6 - 18, y - ih * 0.4 + math.sin(r) * ih * 0.6 - 30, x + iw / 2 + math.cos(r) * iw * 0.6 + 18, y - ih * 0.4 + math.sin(r) * ih * 0.6 + 30], fill=(70, 150, 80))
        x += iw + 22

@cached
def counter_plate(variant=0):
    base = [(245, 242, 235), (232, 240, 236)][variant]
    im = Image.new('RGBA', (PW, PH), base)
    d = ImageDraw.Draw(im)
    subway_wall(d, 1500, base, dk(base, 0.85))
    if variant == 0:
        window(d, 820, 640, 1230, 1100, 'mountains', (255, 255, 255))
        shelf(d, 0, 700, 900, [(90, 140, (230, 170, 80), 'jar'), (80, 110, (200, 80, 70), 'jar'), (140, 170, (120, 170, 210), 'tin'),
                                (100, 120, (240, 210, 120), 'jar'), (120, 160, (90, 160, 100), 'plant')])
        d.rectangle([60, 1100, 640, 1120], fill=(120, 120, 125))
        for k, L in enumerate((170, 210, 150, 190)):
            x = 110 + k * 130
            d.line([(x, 1120), (x, 1120 + L * 0.3)], fill=(90, 90, 95), width=6)
            d.ellipse([x - 26, 1120 + L * 0.3, x + 26, 1120 + L * 0.3 + 70], fill=[(200, 90, 60), (90, 90, 95), (220, 170, 70), (110, 160, 200)][k])
    else:
        shelf(d, 80, 1220, 820, [(110, 150, (210, 170, 110), 'tin'), (90, 120, (190, 80, 70), 'jar'), (130, 160, (240, 220, 180), 'box'),
                                  (100, 130, (230, 180, 90), 'jar'), (110, 150, (150, 110, 80), 'tin'), (120, 170, (90, 160, 100), 'plant'), (90, 120, (180, 60, 60), 'jar')])
        shelf(d, 80, 1220, 1180, [(140, 200, (235, 230, 220), 'box'), (100, 140, (200, 150, 90), 'jar'), (100, 130, (160, 200, 230), 'tin'),
                                   (120, 160, (240, 200, 120), 'box'), (90, 120, (220, 120, 80), 'jar'), (110, 150, (190, 170, 140), 'tin')])
    return finish_plate(im, 0.35, 21 + variant)

def counter_front(img, y, top=(225, 222, 215), front=(95, 130, 150)):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 60], fill=top)
    d.line([(-20, y), (PW + 20, y)], fill=(250, 250, 250), width=6)
    d.rectangle([-20, y + 60, PW + 20, PH], fill=front)
    for x in range(0, PW + 1, 324):
        d.rectangle([x + 18, y + 90, x + 306, PH - 20], outline=dk(front, 0.8), width=6)
        d.rounded_rectangle([x + 140, y + 130, x + 184, y + 146], 6, fill=(210, 210, 215))

def board(img, cx, y, w=1000):
    d = ImageDraw.Draw(img)
    floor_shadow(img, cx, y + 70, w * 0.6, 0.3)
    d.rounded_rectangle([cx - w / 2, y - 10, cx + w / 2, y + 45], 18, fill=(200, 150, 95), outline=(150, 105, 60), width=5)

@cached
def shop_plate():
    im = Image.new('RGBA', (PW, PH), (235, 220, 190))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 64):
        d.rectangle([x, 0, x + 30, 1500], fill=(228, 210, 178))
    d.rectangle([40, 160, PW - 40, 1520], fill=(130, 88, 52))
    rows = [380, 680, 980, 1280]
    rng = np.random.default_rng(11)
    palette = [(200, 70, 60), (70, 120, 170), (230, 190, 80), (110, 150, 90), (235, 225, 205), (180, 120, 70)]
    for r, y in enumerate(rows):
        items = []
        for k in range(14):
            kind = ['tin', 'jar', 'box'][int(rng.integers(0, 3))]
            items.append((int(rng.integers(70, 110)), int(rng.integers(120, 220)), palette[int(rng.integers(0, 6))], kind))
        if r == 1:
            # the empty cocoa/chocolate gap in the middle row
            shelf(d, 60, 470, y, items[:4], (160, 112, 70))
            shelf(d, 470, 830, y, [], (160, 112, 70))
            shelf(d, 830, PW - 60, y, items[4:8], (160, 112, 70))
        else:
            shelf(d, 60, PW - 60, y, items, (160, 112, 70))
    d.line([(CX, 0), (CX, 90)], fill=(40, 40, 40), width=6)
    d.polygon([(CX - 90, 150), (CX + 90, 150), (CX + 50, 90), (CX - 50, 90)], fill=(60, 110, 80))
    for k in range(9):
        x = k * 150
        d.rectangle([x, 1520, x + 150, PH], fill=(225, 215, 195) if k % 2 == 0 else (120, 90, 70))
    for y in range(1520, PH, 140):
        d.line([(0, y), (PW, y)], fill=(90, 70, 55), width=3)
    return finish_plate(im, 0.4, 31)

def shop_counter(img, y=1560):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 50], fill=(170, 120, 75))
    d.rectangle([-20, y + 50, PW + 20, PH], fill=(120, 80, 45))
    for x in range(0, PW, 108):
        d.line([(x, y + 50), (x, PH)], fill=(95, 62, 35), width=5)
    # scale
    d.rectangle([900, y - 30, 1160, y], fill=(80, 80, 85))
    d.rectangle([1010, y - 160, 1050, y - 30], fill=(80, 80, 85))
    d.chord([900, y - 220, 1160, y - 120], 0, 180, fill=(190, 160, 60))
    d.ellipse([985, y - 300, 1075, y - 210], fill=(245, 245, 240), outline=(80, 80, 85), width=6)

@cached
def street_plate():
    arr = vgrad(PW, PH, [(0, '#7CC5EE'), (0.35, '#D6F0FB'), (1, '#D6F0FB')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.polygon([(0, 760), (300, 600), (650, 720), (980, 580), (PW, 700), (PW, 1000), (0, 1000)], fill=(120, 170, 110))
    for k in range(10):
        x = 60 + k * 130
        d.line([(x, 760 - (k % 3) * 30), (x, 820)], fill=(90, 120, 70), width=6)
        for j in range(6):
            d.ellipse([x - 40 + j * 14, 700 - (k % 3) * 30 + (j % 2) * 20, x - 10 + j * 14, 730 - (k % 3) * 30 + (j % 2) * 20], fill=(80, 140, 80))
    # buildings left and right
    for (x0, x1, top, col) in ((-20, 360, 420, (235, 180, 120)), (PW - 380, PW + 20, 360, (230, 160, 110)), (330, 520, 640, (240, 215, 170))):
        d.rectangle([x0, top, x1, 1600], fill=col)
        d.polygon([(x0 - 20, top), (x1 + 20, top), ((x0 + x1) / 2, top - 70)], fill=(185, 90, 60))
        for wy in range(top + 80, 1400, 230):
            for wx in range(int(x0) + 50, int(x1) - 90, 150):
                d.rectangle([wx, wy, wx + 90, wy + 140], fill=(70, 60, 60))
                d.rectangle([wx - 34, wy, wx, wy + 140], fill=(70, 130, 90))
                d.rectangle([wx + 90, wy, wx + 124, wy + 140], fill=(70, 130, 90))
    # market stall awning
    d.rectangle([400, 1000, 900, 1040], fill=(120, 80, 45))
    for k in range(8):
        x0 = 380 + k * 70
        d.polygon([(x0, 900), (x0 + 70, 900), (x0 + 70, 1010), (x0 + 35, 1050), (x0, 1010)], fill=(220, 70, 60) if k % 2 == 0 else (250, 245, 235))
    d.line([(410, 1040), (410, 1650)], fill=(120, 80, 45), width=16)
    d.line([(890, 1040), (890, 1650)], fill=(120, 80, 45), width=16)
    # cobblestones
    d.rectangle([0, 1600, PW, PH], fill=(150, 140, 130))
    rng = np.random.default_rng(4)
    y, g = 1600, 40
    while y < PH:
        x = -rng.uniform(0, 60)
        while x < PW:
            w = g * 2.2
            d.rounded_rectangle([x + 4, y + 4, x + w - 4, y + g - 4], 10, fill=(175 + int(rng.integers(-12, 12)), 165, 152))
            x += w
        y += g
        g *= 1.15
    return finish_plate(im, 0.35, 41)

def stall_table(img, y=1500, empty=True):
    d = ImageDraw.Draw(img)
    d.rectangle([300, y, 1000, y + 40], fill=(170, 120, 75))
    d.rectangle([320, y + 40, 980, y + 300], fill=(140, 95, 55))
    for k in range(3):
        bx = 340 + k * 220
        d.rectangle([bx, y - 110, bx + 190, y], fill=(200, 160, 105), outline=(140, 100, 60), width=6)
        if k == 1:
            for j in range(5):
                d.ellipse([bx + 70 + j * 10, y - 130 + (j % 2) * 6, bx + 90 + j * 10, y - 116 + (j % 2) * 6], fill=(95, 55, 30))
        elif k == 0:
            for j in range(9):
                d.ellipse([bx + 15 + j * 18, y - 140 - (j % 3) * 10, bx + 55 + j * 18, y - 100 - (j % 3) * 10], fill=(230, 90, 60))
        else:
            for j in range(8):
                d.ellipse([bx + 15 + j * 20, y - 140 - (j % 2) * 12, bx + 55 + j * 20, y - 100 - (j % 2) * 12], fill=(240, 200, 70))

@cached
def pastry_plate():
    im = Image.new('RGBA', (PW, PH), (250, 225, 225))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 100):
        d.rectangle([x, 0, x + 50, 1450], fill=(246, 214, 214))
    d.rectangle([0, 0, PW, 140], fill=(120, 60, 70))
    for k in range(10):
        x0 = k * 130
        d.chord([x0, 80, x0 + 130, 220], 0, 180, fill=(250, 245, 235) if k % 2 else (200, 80, 90))
    # back shelves with cakes
    for y in (720, 1060):
        d.rectangle([60, y, PW - 60, y + 24], fill=(250, 250, 250))
        for k in range(5):
            cx = 180 + k * 235
            d.rectangle([cx - 80, y - 110, cx + 80, y], fill=[(250, 220, 160), (240, 160, 180), (130, 80, 50), (250, 240, 230), (200, 120, 70)][k])
            d.rectangle([cx - 80, y - 130, cx + 80, y - 110], fill=(255, 250, 245))
            for j in range(4):
                d.ellipse([cx - 64 + j * 40, y - 150, cx - 40 + j * 40, y - 126], fill=(220, 40, 60))
            d.rectangle([cx - 100, y - 8, cx + 100, y], fill=(220, 220, 225))
    # framed picture
    d.rectangle([480, 260, 820, 520], fill=(250, 245, 230), outline=(160, 120, 60), width=16)
    d.polygon([(500, 500), (600, 360), (680, 440), (740, 380), (800, 500)], fill=(120, 170, 120))
    d.rectangle([0, 1450, PW, PH], fill=(235, 230, 225))
    for k in range(0, PW, 90):
        for j in range(1450, PH, 90):
            if (k // 90 + j // 90) % 2 == 0:
                d.rectangle([k, j, k + 90, j + 90], fill=(60, 60, 70))
    return finish_plate(im, 0.35, 51)

def display_case(img, y=1500):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, PH], fill=(245, 240, 235))
    d.rectangle([-20, y, PW + 20, y + 30], fill=(200, 160, 120))
    d.rectangle([20, y + 60, PW - 20, y + 420], fill=(205, 230, 240), outline=(170, 170, 180), width=8)
    for row in range(2):
        yy = y + 160 + row * 160
        d.rectangle([40, yy + 50, PW - 40, yy + 60], fill=(250, 250, 250))
        for k in range(7):
            cx = 120 + k * 175
            col = [(230, 180, 110), (150, 90, 50), (245, 210, 160), (240, 150, 170)][(k + row) % 4]
            d.ellipse([cx - 60, yy - 10, cx + 60, yy + 50], fill=col)
            d.ellipse([cx - 40, yy - 20, cx + 40, yy + 10], fill=lt(col, 0.4))
    d.line([(60, y + 80), (260, y + 400)], fill=(255, 255, 255), width=10)

@cached
def dining_plate():
    im = Image.new('RGBA', (PW, PH), (170, 200, 170))
    d = ImageDraw.Draw(im)
    for y in range(60, 1500, 140):
        for x in range((y // 140 % 2) * 70, PW, 140):
            d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(195, 220, 190))
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(240, 220, 150))
    d.rectangle([0, 1300, PW, 1500], fill=(150, 105, 70))
    window(d, 820, 360, 1180, 900, 'mountains', (250, 245, 230))
    # cupboard with plates
    d.rectangle([60, 360, 560, 1300], fill=(140, 95, 60))
    for y in (520, 760, 1000):
        d.rectangle([80, y, 540, y + 16], fill=(110, 72, 45))
        for k in range(4):
            d.ellipse([100 + k * 110, y - 120, 200 + k * 110, y - 4], fill=(250, 250, 245), outline=(80, 120, 190), width=8)
    d.rectangle([60, 330, 560, 370], fill=(110, 72, 45))
    d.rectangle([600, 1020, 760, 1180], fill=(250, 245, 230), outline=(110, 72, 45), width=12)
    d.ellipse([640, 1050, 720, 1130], fill=(220, 120, 110))
    wood_floor(d, 1500, (160, 112, 72))
    return finish_plate(im, 0.4, 61)

def cloth_table(img, y=1560):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, PH], fill=(250, 250, 250))
    sq = 70
    for x in range(-20, PW + 20, sq):
        for yy in range(y, PH, sq):
            if (x // sq + yy // sq) % 2 == 0:
                d.rectangle([x, yy, x + sq, yy + sq], fill=(215, 60, 60))
    d.rectangle([-20, y, PW + 20, y + 14], fill=(190, 45, 45))

@cached
def factory_plate():
    im = Image.new('RGBA', (PW, PH), (170, 180, 190))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 1550], fill=(185, 192, 200))
    for k in range(4):
        x0 = 40 + k * 310
        d.rectangle([x0, 140, x0 + 270, 600], fill=(220, 235, 245), outline=(100, 110, 120), width=12)
        for j in range(1, 3):
            d.line([(x0 + j * 90, 140), (x0 + j * 90, 600)], fill=(100, 110, 120), width=6)
        d.line([(x0, 370), (x0 + 270, 370)], fill=(100, 110, 120), width=6)
    d.rectangle([0, 660, PW, 700], fill=(120, 130, 140))
    d.line([(0, 740), (PW, 740)], fill=(200, 120, 60), width=24)
    d.line([(1150, 740), (1150, 1550)], fill=(200, 120, 60), width=24)
    # big steel vat
    d.rectangle([140, 820, 640, 1400], fill=(200, 205, 215), outline=(120, 125, 135), width=10)
    d.ellipse([140, 770, 640, 870], fill=(220, 225, 232), outline=(120, 125, 135), width=10)
    for y in (950, 1150, 1330):
        d.line([(140, y), (640, y)], fill=(150, 155, 165), width=8)
    d.ellipse([500, 980, 600, 1080], fill=(250, 250, 250), outline=(60, 60, 70), width=8)
    d.line([(550, 1030), (580, 1000)], fill=(220, 40, 40), width=6)
    d.rectangle([180, 1400, 230, 1560], fill=(120, 125, 135))
    d.rectangle([550, 1400, 600, 1560], fill=(120, 125, 135))
    # pipe from vat to filler
    d.line([(640, 1000), (820, 1000), (820, 1240)], fill=(150, 155, 165), width=40)
    d.rectangle([770, 1220, 870, 1300], fill=(120, 125, 135))
    d.rectangle([0, 1550, PW, PH], fill=(120, 125, 130))
    d.line([(0, 1600), (PW, 1600)], fill=(240, 200, 60), width=14)
    for k in range(-6, 7):
        d.line([(CX + k * 90, 1550), (CX + k * 330, PH)], fill=(105, 110, 115), width=4)
    return finish_plate(im, 0.4, 71)

def conveyor(img, y, t, speed=160):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 40], fill=(60, 62, 68))
    off = (t * speed) % 80
    for x in range(-80, PW + 80, 80):
        d.line([(x + off, y + 4), (x + off, y + 36)], fill=(95, 98, 105), width=6)
    d.rectangle([-20, y + 40, PW + 20, y + 70], fill=(150, 155, 165))
    for x in range(60, PW, 260):
        d.rectangle([x, y + 70, x + 30, y + 330], fill=(110, 115, 125))

@cached
def warehouse_plate():
    im = Image.new('RGBA', (PW, PH), (200, 185, 160))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 1300], fill=(190, 175, 150))
    for k in range(-2, 8):
        x = k * 220
        d.line([(x, 0), (x + 220, 260)], fill=(120, 110, 95), width=14)
        d.line([(x + 220, 0), (x, 260)], fill=(120, 110, 95), width=14)
    d.line([(0, 260), (PW, 260)], fill=(110, 100, 85), width=20)
    d.rectangle([380, 360, 920, 900], fill=(140, 200, 235), outline=(110, 100, 85), width=16)
    d.polygon([(380, 780), (560, 600), (700, 720), (820, 620), (920, 700), (920, 900), (380, 900)], fill=(110, 160, 100))
    # stacked sacks
    for row in range(4):
        for k in range(4 - row):
            x = 20 + k * 120 + row * 60
            y = 1300 - row * 90
            d.rounded_rectangle([x, y - 90, x + 115, y], 30, fill=(205, 180, 130), outline=(160, 135, 95), width=5)
    d.rectangle([0, 1300, PW, PH], fill=(160, 150, 135))
    rng = np.random.default_rng(9)
    # two hazelnut mountains in the back
    for (cx, cy, rw, rh) in ((900, 1360, 520, 520), (300, 1420, 380, 300)):
        for k in range(900):
            u = rng.uniform(-1, 1)
            v = rng.uniform(0, 1)
            if v > 1 - abs(u) ** 1.6 * 0.0 - (1 - abs(u) ** 2):
                continue
            x = cx + u * rw
            y = cy - v * rh * (1 - u * u)
            nut_d(d, x, y, 18, k)
    return finish_plate(im, 0.4, 81)

def nut_heap(img, cx, base, rw, rh, seed=1, r=26):
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    pts = []
    for k in range(int(rw * rh / 260)):
        u = rng.uniform(-1, 1)
        v = rng.uniform(0, 1) * (1 - u * u)
        pts.append((cx + u * rw, base - v * rh, k))
    pts.sort(key=lambda p: p[1])
    for (x, y, k) in pts:
        nut_d(d, x, y, r, k)

# ================================================================ characters (same person = same look)
NTEEN = dict(PRESETS['girl'])
PIETRO = dict(PRESETS['chef'])
SHOPKEEP = dict(PRESETS['grandma'], top=(120, 90, 160), apron=(240, 240, 230))
NKID = dict(PRESETS['kid'], skin='light', hair_color=(120, 80, 40), top=(90, 150, 220))
MAMMA = dict(PRESETS['woman'], hair='bun', skin='tan', hair_color=(60, 40, 30), top=(200, 90, 90), apron=(245, 245, 235))
VENDOR = dict(PRESETS['salesman'], top=(110, 130, 90))
WORKERN = dict(PRESETS['worker'], top=(245, 245, 245), hat=None, hair='short', apron=(90, 140, 200))
MICHELE = dict(PRESETS['boss'], skin='tan', hair_color=(40, 30, 25), top=(60, 80, 130), tie=(180, 120, 60))
PARTNER = dict(PRESETS['boss'], skin='light', hair='messy', hair_color=(160, 160, 165), top=(90, 70, 60), glasses=True, tie=(60, 120, 80))
FARMER = dict(PRESETS['worker'], skin='brown', top=(200, 120, 60), hat='cap', hat_color=(60, 110, 60))

def hold(img, sp, a, hand='hand_r', dx=0, dy=0, rot=0, scale=1.0):
    hx, hy = a[hand]
    put(img, sp, hx + dx, hy + dy, scale, rot)


# ================================================================ EMOJI props (generic, no logos)
FONT_CJK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'

BM = {
    'heart': ["............", "..##....##..", ".####..####.", "############", "############", "############",
              ".##########.", "..########..", "...######...", "....####....", ".....##.....", "............"],
    'sun': [".....##.....", ".#...##...#.", "..#......#..", "....####....", "...######...", "##.######.##",
            "##.######.##", "...######...", "....####....", "..#......#..", ".#...##...#.", ".....##....."],
    'smile': ["...######...", "..#......#..", ".#........#.", "#..##..##..#", "#..##..##..#", "#..........#",
              "#.#......#.#", "#..#....#..#", ".#..####..#.", "..#......#..", "...######...", "............"],
    'umbrella': [".....##.....", "...######...", "..########..", ".##########.", "############", "#..#..#..#.#",
                 ".....##.....", ".....##.....", ".....##.....", ".....##.....", "..#..##.....", "...##......."],
    'note': ["......####..", "......#..#..", "......#..#..", "......#..#..", "......#..#..", "......#..#..",
             "......#..#..", "..####...#..", ".#####..##..", ".#####.###..", "..###..##...", "............"],
    'cloud': ["............", "............", "....###.....", "...#####....", "..#######.#.", ".##########.",
              "############", "############", ".##########.", "............", "............", "............"],
    'moon': ["....####....", "...###......", "..###.......", ".###........", ".###........", ".###........",
             ".###........", ".###........", "..###.......", "...###......", "....####....", "............"],
    'phone': ["...######...", "...#....#...", "...#....#...", "...#....#...", "...#....#...", "...######...",
              "...#.##.#...", "...######...", "...#.##.#...", "...######...", "...#.##.#...", "...######..."],
}
BM_KEYS = list(BM)
ICOL = [(230, 50, 80), (240, 140, 30), (40, 40, 45), (60, 110, 210), (40, 40, 45), (90, 150, 220), (200, 150, 20), (40, 40, 45)]

_PX = {}
def pixel_icon(kind, cell=10, col=(230, 50, 80), n=None, bg=None, grid=None):
    """12x12 pixel art. n = number of pixels drawn so far (for the drawing animation)."""
    key = (kind, cell, tuple(col), n, bg, grid)
    if key in _PX:
        return _PX[key]
    rows = BM[kind]
    im = Image.new('RGBA', (cell * 12, cell * 12), bg if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = 0
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '#':
                if n is not None and k >= n:
                    continue
                d.rectangle([x * cell, y * cell, x * cell + cell - 1, y * cell + cell - 1], fill=col)
                k += 1
    if grid:
        for i in range(13):
            d.line([(i * cell, 0), (i * cell, cell * 12)], fill=grid, width=max(1, cell // 14))
            d.line([(0, i * cell), (cell * 12, i * cell)], fill=grid, width=max(1, cell // 14))
    _PX[key] = im
    return im

def npix(kind):
    return sum(r.count('#') for r in BM[kind])

_PG = {}
def pager(w=560, body=(70, 190, 200), heart=1.0, blank=False):
    """90s pager standing upright: clip on top, LCD with a pixel heart. heart = heart scale (pulse)."""
    key = (w, tuple(body), round(heart, 2), blank)
    if key in _PG:
        return _PG[key]
    h = int(w * 1.6)
    im, d = _ss(w, h)
    s = SS
    d.rounded_rectangle([0, int(h * 0.04) * s, w * s - 1, h * s - 1], int(w * 0.16) * s, fill=dk(body, 0.7))
    d.rounded_rectangle([int(w * 0.03) * s, int(h * 0.04) * s, int(w * 0.97) * s, int(h * 0.975) * s], int(w * 0.15) * s, fill=body)
    d.rounded_rectangle([int(w * 0.08) * s, int(h * 0.07) * s, int(w * 0.25) * s, int(h * 0.55) * s], int(w * 0.05) * s, fill=lt(body, 0.35))
    # screen bezel + LCD
    sx0, sy0, sx1, sy1 = int(w * 0.12), int(h * 0.13), int(w * 0.88), int(h * 0.52)
    d.rounded_rectangle([sx0 * s, sy0 * s, sx1 * s, sy1 * s], int(w * 0.05) * s, fill=(40, 45, 50))
    lx0, ly0, lx1, ly1 = sx0 + int(w * 0.05), sy0 + int(w * 0.05), sx1 - int(w * 0.05), sy1 - int(w * 0.05)
    d.rectangle([lx0 * s, ly0 * s, lx1 * s, ly1 * s], fill=(170, 200, 140))
    # faint LCD dot rows (digits area) along the top
    for k in range(8):
        x = lx0 + 14 + k * (lx1 - lx0 - 28) / 8
        d.rectangle([x * s, (ly0 + 12) * s, (x + (lx1 - lx0) / 12) * s, (ly0 + 30) * s], fill=(150, 180, 125))
    out = _down(im)
    dd = ImageDraw.Draw(out)
    if not blank:
        cell = max(2, int((lx1 - lx0) * 0.55 / 12 * heart))
        hp = pixel_icon('heart', cell, (40, 50, 40))
        out.alpha_composite(hp, (int((lx0 + lx1) / 2 - hp.width / 2), int((ly0 + ly1) / 2 - hp.height / 2 + 14)))
    else:
        f = font(int(w * 0.09))
        dd.text(((lx0 + lx1) / 2 - f.getlength('- - -') / 2, (ly0 + ly1) / 2 - w * 0.05), '- - -', font=f, fill=(60, 70, 55))
    # buttons
    for k in range(3):
        bx = w * (0.22 + k * 0.28)
        dd.ellipse([bx - w * 0.09, h * 0.64, bx + w * 0.09, h * 0.64 + w * 0.13], fill=dk(body, 0.55))
        dd.ellipse([bx - w * 0.08, h * 0.635, bx + w * 0.08, h * 0.635 + w * 0.11], fill=(235, 235, 230))
    dd.rounded_rectangle([w * 0.3, h * 0.8, w * 0.7, h * 0.86], 10, fill=dk(body, 0.6))
    for k in range(5):
        dd.line([(w * 0.33, h * 0.885 + k * 9), (w * 0.67, h * 0.885 + k * 9)], fill=dk(body, 0.6), width=3)
    # little red light
    dd.ellipse([w * 0.8, h * 0.075, w * 0.86, h * 0.105], fill=(255, 70, 70))
    _PG[key] = out
    return out

def small_pager(w=150, body=(240, 120, 170), blank=False):
    return pager(w, body, 1.0, blank)

def heart_sp(r=40, col=(240, 70, 110)):
    im, d = _ss(r * 2.2, r * 2.2)
    heart_d(d, r * 1.1 * SS, r * 1.0 * SS, r * SS, col)
    d.ellipse([r * 0.45 * SS, r * 0.45 * SS, r * 0.75 * SS, r * 0.7 * SS], fill=lt(col, 0.6))
    return _down(im)

def hearts_burst(img, cx, cy, t, t0, n=9, spread=420, r=46):
    if t < t0:
        return
    u = t - t0
    for k in range(n):
        a = math.radians(-160 + 140 * k / max(1, n - 1))
        sp = spread * (0.7 + 0.3 * ((k * 5) % 3) / 2)
        k2 = ease_out(min(1, u / 0.8))
        x = cx + math.cos(a) * sp * k2
        y = cy + math.sin(a) * sp * k2 - 60 * u
        sc = (0.5 + 0.5 * ease_back(clamp01(u / 0.3), 2.0)) * (1.0 - 0.3 * clamp01(u - 1.2))
        put(img, heart_sp(r, [(240, 70, 110), (255, 120, 160), (230, 40, 80)][k % 3]), x, y, sc, 12 * math.sin(u * 4 + k))

def phone97(w=200, n_icons=6):
    """late-90s candy-bar phone with antenna and a little mono LCD of pixel icons"""
    h = int(w * 2.6)
    im, d = _ss(w, h + w * 0.5)
    s = SS
    top = int(w * 0.5)
    d.rounded_rectangle([w * 0.72 * s, 0, w * 0.86 * s, (top + 30) * s], int(w * 0.06) * s, fill=(60, 60, 70))
    d.rounded_rectangle([0, top * s, w * s - 1, (top + h) * s - 1], int(w * 0.2) * s, fill=(150, 155, 170))
    d.rounded_rectangle([w * 0.05 * s, (top + h * 0.02) * s, w * 0.95 * s, (top + h * 0.98) * s], int(w * 0.18) * s, fill=(185, 190, 205))
    d.rounded_rectangle([w * 0.12 * s, (top + h * 0.1) * s, w * 0.88 * s, (top + h * 0.42) * s], int(w * 0.06) * s, fill=(50, 55, 60))
    d.rectangle([w * 0.18 * s, (top + h * 0.13) * s, w * 0.82 * s, (top + h * 0.39) * s], fill=(165, 200, 150))
    out = _down(im)
    cw = int(w * 0.64 / 3 / 12)
    for k in range(min(n_icons, 6)):
        ic = pixel_icon(BM_KEYS[k], max(1, cw), (40, 50, 40))
        out.alpha_composite(ic, (int(w * 0.2 + (k % 3) * w * 0.205), int(top + h * 0.15 + (k // 3) * h * 0.11)))
    dd = ImageDraw.Draw(out)
    for r_ in range(4):
        for c_ in range(3):
            x = w * (0.22 + c_ * 0.28)
            y = top + h * (0.52 + r_ * 0.1)
            dd.rounded_rectangle([x - w * 0.1, y, x + w * 0.1, y + h * 0.06], 8, fill=(235, 235, 240), outline=(120, 120, 130), width=2)
    return out

def round_face(d, cx, cy, r, kind=0):
    """generic round yellow face (own simple design)"""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 205, 60), outline=(220, 150, 30), width=max(2, int(r * 0.06)))
    ink = (70, 45, 30)
    if kind == 0:   # big smile
        d.ellipse([cx - r * 0.42, cy - r * 0.38, cx - r * 0.18, cy - r * 0.02], fill=ink)
        d.ellipse([cx + r * 0.18, cy - r * 0.38, cx + r * 0.42, cy - r * 0.02], fill=ink)
        d.chord([cx - r * 0.55, cy - r * 0.1, cx + r * 0.55, cy + r * 0.62], 0, 180, fill=ink)
    elif kind == 1:  # heart eyes
        heart_d(d, cx - r * 0.32, cy - r * 0.2, r * 0.26, (235, 50, 80))
        heart_d(d, cx + r * 0.32, cy - r * 0.2, r * 0.26, (235, 50, 80))
        d.arc([cx - r * 0.45, cy - r * 0.1, cx + r * 0.45, cy + r * 0.55], 20, 160, fill=ink, width=max(2, int(r * 0.1)))
    elif kind == 2:  # wink
        d.ellipse([cx - r * 0.42, cy - r * 0.38, cx - r * 0.18, cy - r * 0.02], fill=ink)
        d.arc([cx + r * 0.15, cy - r * 0.3, cx + r * 0.45, cy], 200, 340, fill=ink, width=max(2, int(r * 0.1)))
        d.arc([cx - r * 0.45, cy - r * 0.1, cx + r * 0.45, cy + r * 0.55], 20, 160, fill=ink, width=max(2, int(r * 0.1)))
    else:            # surprised
        d.ellipse([cx - r * 0.4, cy - r * 0.38, cx - r * 0.2, cy - r * 0.08], fill=ink)
        d.ellipse([cx + r * 0.2, cy - r * 0.38, cx + r * 0.4, cy - r * 0.08], fill=ink)
        d.ellipse([cx - r * 0.16, cy + r * 0.15, cx + r * 0.16, cy + r * 0.5], fill=ink)

def smartphone(w=260):
    h = int(w * 2.0)
    im, d = _ss(w, h)
    s = SS
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], int(w * 0.16) * s, fill=(35, 35, 45))
    d.rounded_rectangle([w * 0.05 * s, w * 0.05 * s, w * 0.95 * s, (h - w * 0.05) * s], int(w * 0.13) * s, fill=(130, 190, 240))
    d.rounded_rectangle([w * 0.38 * s, w * 0.08 * s, w * 0.62 * s, w * 0.14 * s], 10 * s, fill=(35, 35, 45))
    r = w * 0.14
    for k in range(6):
        cx = w * (0.28 + (k % 2) * 0.44)
        cy = h * (0.25 + (k // 2) * 0.24)
        round_face(d, cx * s, cy * s, r * s, k % 4)
    return _down(im)

def envelope(w=130, col=(250, 248, 240), seal=(235, 60, 90)):
    h = int(w * 0.66)
    im, d = _ss(w, h)
    s = SS
    d.rectangle([0, 0, w * s - 1, h * s - 1], fill=col, outline=(170, 160, 150), width=3 * s)
    d.line([(0, 0), (w * s / 2, h * s * 0.55), (w * s, 0)], fill=(170, 160, 150), width=3 * s)
    heart_d(d, w * s / 2, h * s * 0.55, w * 0.1 * s, seal)
    return _down(im)

def dictionary(w=420, flip=0.0):
    """big open book seen from the front, a page mid-flip (flip 0..1)"""
    h = int(w * 0.7)
    im, d = _ss(w, h)
    s = SS
    d.rounded_rectangle([0, h * 0.06 * s, w * s - 1, h * s - 1], 12 * s, fill=(150, 40, 50))
    d.polygon([(w * 0.03 * s, h * 0.04 * s), (w * 0.5 * s, h * 0.1 * s), (w * 0.5 * s, h * 0.92 * s), (w * 0.03 * s, h * 0.88 * s)], fill=(250, 245, 230))
    d.polygon([(w * 0.97 * s, h * 0.04 * s), (w * 0.5 * s, h * 0.1 * s), (w * 0.5 * s, h * 0.92 * s), (w * 0.97 * s, h * 0.88 * s)], fill=(245, 238, 220))
    for k in range(9):
        y = h * (0.2 + k * 0.075)
        d.line([(w * 0.08 * s, y * s), (w * 0.44 * s, (y + h * 0.01) * s)], fill=(160, 150, 140), width=3 * s)
        d.line([(w * 0.56 * s, (y + h * 0.01) * s), (w * 0.92 * s, y * s)], fill=(160, 150, 140), width=3 * s)
    # flipping page
    x = w * (0.95 - 0.9 * flip)
    d.polygon([(w * 0.5 * s, h * 0.1 * s), (x * s, (h * 0.02 - 0.06 * h * math.sin(flip * math.pi)) * s),
               (x * s, (h * 0.86 - 0.06 * h * math.sin(flip * math.pi)) * s), (w * 0.5 * s, h * 0.92 * s)], fill=(255, 252, 242), outline=(200, 190, 175))
    return _down(im)

def crt(w=700, content=None):
    """chunky beige late-90s monitor; content = RGBA image pasted into the screen"""
    h = int(w * 0.86)
    im, d = _ss(w, h + int(w * 0.2))
    s = SS
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], int(w * 0.05) * s, fill=(215, 208, 190), outline=(160, 150, 130), width=4 * s)
    d.rounded_rectangle([w * 0.07 * s, w * 0.06 * s, w * 0.93 * s, h * 0.82 * s], int(w * 0.04) * s, fill=(45, 50, 55))
    d.rectangle([w * 0.1 * s, w * 0.09 * s, w * 0.9 * s, h * 0.79 * s], fill=(235, 240, 245))
    d.polygon([(w * 0.3 * s, h * s), (w * 0.7 * s, h * s), (w * 0.78 * s, (h + w * 0.18) * s), (w * 0.22 * s, (h + w * 0.18) * s)], fill=(190, 182, 165))
    d.ellipse([w * 0.84 * s, h * 0.87 * s, w * 0.88 * s, h * 0.92 * s], fill=(90, 220, 110))
    for k in range(4):
        d.line([(w * (0.1 + k * 0.04) * s, h * 0.9 * s), (w * (0.12 + k * 0.04) * s, h * 0.9 * s)], fill=(160, 150, 130), width=4 * s)
    out = _down(im)
    if content is not None:
        sw, sh_ = int(w * 0.8), int(h * 0.79 - w * 0.09)
        c = content.resize((sw, sh_), Image.NEAREST) if content.size != (sw, sh_) else content
        out.alpha_composite(c, (int(w * 0.1), int(w * 0.09)))
    return out

def screen_content(w, h, mode, n=None, t=0.0):
    """what the designer's monitor shows. mode 'draw' = big grid heart being drawn, 'set' = many tiny icons"""
    im = Image.new('RGBA', (w, h), (235, 240, 245, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 26], fill=(40, 80, 160))
    for k in range(3):
        d.rectangle([w - 26 - k * 26, 5, w - 8 - k * 26, 21], fill=(200, 200, 210))
    if mode == 'draw':
        cell = int(min(w, h - 40) * 0.85 / 12)
        ic = pixel_icon('heart', cell, (220, 40, 70), n=n, bg=(255, 255, 255, 255), grid=(170, 175, 185))
        im.alpha_composite(ic, ((w - ic.width) // 2, 26 + (h - 26 - ic.height) // 2))
    else:
        cols, rows = 16, 11
        cw = (w - 20) / cols
        ch = (h - 40) / rows
        cell = max(1, int(min(cw, ch) * 0.8 / 12))
        shown = n if n is not None else cols * rows
        for k in range(min(shown, cols * rows)):
            c_, r_ = k % cols, k // cols
            kind = BM_KEYS[(k * 7 + r_) % len(BM_KEYS)]
            ic = pixel_icon(kind, cell, ICOL[BM_KEYS.index(kind)])
            im.alpha_composite(ic, (int(10 + c_ * cw + (cw - ic.width) / 2), int(32 + r_ * ch + (ch - ic.height) / 2)))
    return im

def icon_panel(w=520, h=360, frame=(60, 45, 35)):
    """a framed museum panel: grid of tiny pixel icons on white"""
    im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w + 59, h + 59], fill=frame)
    d.rectangle([22, 22, w + 37, h + 37], fill=(250, 250, 248))
    cols, rows = 13, 9
    cw, ch = (w - 40) / cols, (h - 40) / rows
    cell = max(1, int(min(cw, ch) * 0.85 / 12))
    for k in range(cols * rows):
        c_, r_ = k % cols, k // cols
        kind = BM_KEYS[(k * 5 + r_ * 3) % len(BM_KEYS)]
        ic = pixel_icon(kind, cell, ICOL[BM_KEYS.index(kind)])
        im.alpha_composite(ic, (int(42 + c_ * cw), int(42 + r_ * ch)))
    return im

def scroll(w=300, h=760, glyph='絵', painting=False, u=1.0):
    """hanging scroll; u = how far unrolled (0..1)"""
    hh = max(40, int(h * u))
    im, d = _ss(w, hh + 60)
    s = SS
    d.rectangle([w * 0.08 * s, 30 * s, w * 0.92 * s, (hh + 30) * s], fill=(120, 150, 120))
    d.rectangle([w * 0.16 * s, 50 * s, w * 0.84 * s, (hh + 10) * s], fill=(250, 244, 225))
    d.rounded_rectangle([0, 18 * s, w * s - 1, 42 * s], 10 * s, fill=(110, 70, 40))
    d.rounded_rectangle([0, (hh + 22) * s, w * s - 1, (hh + 48) * s], 10 * s, fill=(110, 70, 40))
    d.line([(w * 0.3 * s, 18 * s), (w * 0.5 * s, 0), (w * 0.7 * s, 18 * s)], fill=(80, 60, 40), width=4 * s)
    out = _down(im)
    if u > 0.55:
        layer = Image.new('RGBA', (w, h + 60), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        f = ImageFont_cjk(int(w * (0.5 if len(glyph) == 1 else 0.42)))
        if len(glyph) == 1:
            gw = f.getlength(glyph)
            ld.text(((w - gw) / 2, 90), glyph, font=f, fill=(25, 20, 20))
        else:
            for k, g in enumerate(glyph):
                gw = f.getlength(g)
                ld.text(((w - gw) / 2, 80 + k * int(w * 0.5)), g, font=f, fill=(25, 20, 20))
        if painting:
            px0, py0, px1, py1 = w * 0.22, h * 0.5, w * 0.78, h * 0.85
            ld.rectangle([px0, py0, px1, py1], fill=(225, 235, 240))
            ld.polygon([(px0, py1), (px0 + (px1 - px0) * 0.35, py0 + 40), (px0 + (px1 - px0) * 0.6, py1 - 50), (px0 + (px1 - px0) * 0.8, py0 + 80), (px1, py1)], fill=(90, 110, 140))
            ld.ellipse([px1 - 70, py0 + 15, px1 - 30, py0 + 55], fill=(230, 80, 60))
        out.alpha_composite(layer.crop((0, 0, w, hh + 60)))
    return out

from PIL import ImageFont
_CJK = {}
def ImageFont_cjk(size):
    if size not in _CJK:
        _CJK[size] = ImageFont.truetype(FONT_CJK, size)
    return _CJK[size]

def brush(L=300):
    im, d = _ss(40, L)
    s = SS
    d.rectangle([12 * s, 0, 28 * s, L * 0.75 * s], fill=(150, 100, 50))
    d.polygon([(8 * s, L * 0.75 * s), (32 * s, L * 0.75 * s), (20 * s, L * s)], fill=(30, 25, 25))
    return _down(im)

def marker(L=170, col=(40, 40, 45)):
    im, d = _ss(34, L)
    s = SS
    d.rounded_rectangle([4 * s, 0, 30 * s, L * 0.8 * s], 6 * s, fill=(240, 240, 240), outline=(120, 120, 120), width=2 * s)
    d.rectangle([4 * s, L * 0.55 * s, 30 * s, L * 0.8 * s], fill=col)
    d.polygon([(8 * s, L * 0.8 * s), (26 * s, L * 0.8 * s), (17 * s, L * s)], fill=col)
    return _down(im)

# ================================================================ EMOJI plates
@cached
def classroom_plate():
    im = Image.new('RGBA', (PW, PH), (238, 228, 200))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 1560], fill=(236, 226, 198))
    d.rectangle([0, 1180, PW, 1560], fill=(160, 190, 170))
    d.line([(0, 1180), (PW, 1180)], fill=(120, 150, 130), width=10)
    # whiteboard
    d.rectangle([90, 400, 1206, 1080], fill=(170, 175, 185))
    d.rectangle([110, 420, 1186, 1060], fill=(252, 253, 255))
    d.rectangle([90, 1080, 1206, 1110], fill=(150, 155, 165))
    for k, c in enumerate([(220, 50, 50), (40, 90, 200), (40, 150, 80)]):
        d.rounded_rectangle([700 + k * 70, 1060, 750 + k * 70, 1080], 6, fill=c)
    # clock-free wall details: flag-less pennant string + poster
    for k in range(10):
        x = 60 + k * 125
        d.polygon([(x, 180), (x + 110, 180), (x + 55, 270)], fill=[(240, 120, 150), (120, 190, 240), (250, 210, 90)][k % 3])
    d.line([(40, 180), (PW - 40, 180)], fill=(120, 100, 90), width=4)
    d.rectangle([1000, 260, 1200, 360], fill=(250, 250, 250), outline=(200, 190, 170), width=4)
    for k in range(4):
        d.rectangle([1020 + k * 45, 280, 1050 + k * 45, 340], fill=[(240, 90, 90), (90, 170, 240), (250, 200, 70), (120, 200, 120)][k])
    wood_floor(d, 1560, (190, 150, 110))
    return finish_plate(im, 0.35, 31)

def school_desk(img, cx, y, w=520):
    d = ImageDraw.Draw(img)
    floor_shadow(img, cx, y + 260, w * 0.6, 0.3)
    d.polygon([(cx - w / 2, y), (cx + w / 2, y), (cx + w / 2 + 30, y + 50), (cx - w / 2 - 30, y + 50)], fill=(225, 185, 130))
    d.rectangle([cx - w / 2 - 30, y + 50, cx + w / 2 + 30, y + 80], fill=(180, 140, 95))
    for x in (cx - w / 2, cx + w / 2 - 20):
        d.rectangle([x, y + 80, x + 20, y + 300], fill=(120, 120, 130))
    d.rectangle([cx - 120, y - 12, cx + 40, y + 6], fill=(250, 250, 250), outline=(180, 180, 190))
    d.rectangle([cx + 80, y - 30, cx + 200, y + 4], fill=(90, 140, 220))

@cached
def tokyo_plate():
    arr = vgrad(PW, PH, [(0, '#3B2C6B'), (0.3, '#E7768A'), (0.5, '#F6B27A'), (1, '#F6B27A')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(5)
    # far buildings
    x = -40
    while x < PW:
        bw = rng.integers(120, 220)
        bh = rng.integers(500, 1000)
        d.rectangle([x, 1450 - bh, x + bw, 1450], fill=(70, 60, 110))
        for wy in range(1450 - bh + 30, 1430, 50):
            for wx in range(x + 18, x + bw - 20, 40):
                if rng.random() < 0.55:
                    d.rectangle([wx, wy, wx + 18, wy + 24], fill=(255, 225, 150))
        x += bw + 10
    # near buildings with vertical glowing signs (no text)
    for (bx, bw, top, col) in ((0, 300, 520, (120, 80, 120)), (980, 316, 440, (90, 70, 130))):
        d.rectangle([bx, top, bx + bw, 1500], fill=col)
        for k in range(5):
            sy = top + 60 + k * 170
            sc = [(255, 90, 140), (90, 220, 255), (255, 210, 80), (140, 255, 160), (255, 140, 60)][k]
            sx = bx + bw - 80 if bx == 0 else bx + 20
            d.rounded_rectangle([sx, sy, sx + 60, sy + 140], 10, fill=sc, outline=(255, 255, 255), width=4)
            for j in range(3):
                d.rectangle([sx + 18, sy + 18 + j * 40, sx + 42, sy + 40 + j * 40], fill=lt(sc, 0.6))
    # vending machine
    d.rectangle([340, 1080, 560, 1500], fill=(230, 60, 70))
    d.rectangle([360, 1100, 540, 1300], fill=(220, 235, 245))
    for r_ in range(3):
        for c_ in range(4):
            d.rounded_rectangle([372 + c_ * 42, 1112 + r_ * 62, 400 + c_ * 42, 1160 + r_ * 62], 6, fill=[(90, 160, 230), (250, 200, 60), (120, 200, 120), (240, 120, 160)][c_])
    d.rectangle([380, 1400, 520, 1450], fill=(60, 30, 35))
    # street lamp
    d.rectangle([880, 820, 900, 1500], fill=(60, 60, 70))
    d.ellipse([850, 790, 930, 850], fill=(255, 240, 190))
    # sidewalk + crosswalk
    d.rectangle([0, 1500, PW, PH], fill=(120, 115, 130))
    d.rectangle([0, 1500, PW, 1540], fill=(170, 165, 175))
    for k in range(7):
        y0 = 1620 + k * 95
        d.polygon([(100 - k * 20, y0), (PW - 100 + k * 20, y0), (PW - 90 + k * 22, y0 + 50), (90 - k * 22, y0 + 50)], fill=(235, 235, 240))
    return finish_plate(im, 0.35, 32)

@cached
def designer_plate():
    im = Image.new('RGBA', (PW, PH), (70, 80, 110))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 110):
        d.rectangle([x, 0, x + 55, 1500], fill=(76, 86, 116))
    window(d, 90, 220, 540, 700, 'city', (210, 210, 220))
    d.rectangle([110, 240, 520, 680], fill=None)
    # shelf with binders and floppy disks
    d.rectangle([700, 420, 1240, 440], fill=(150, 105, 65))
    for k in range(9):
        d.rectangle([720 + k * 55, 250, 765 + k * 55, 420], fill=[(220, 80, 80), (80, 140, 220), (240, 200, 80), (90, 180, 120)][k % 4], outline=(40, 40, 50), width=3)
    d.rectangle([700, 700, 1240, 720], fill=(150, 105, 65))
    for k in range(6):
        d.rectangle([730 + k * 80, 620, 790 + k * 80, 700], fill=[(40, 40, 50), (60, 90, 160), (160, 50, 60)][k % 3])
        d.rectangle([745 + k * 80, 625, 775 + k * 80, 650], fill=(200, 200, 210))
    # cork board with paper sketches of tiny icons
    d.rectangle([140, 800, 560, 1120], fill=(190, 140, 90), outline=(120, 85, 50), width=10)
    for k in range(5):
        x, y = 170 + (k % 3) * 125, 830 + (k // 3) * 140
        d.rectangle([x, y, x + 100, y + 110], fill=(250, 250, 245))
        ic = pixel_icon(BM_KEYS[k + 1], 6, (60, 60, 70))
        im.alpha_composite(ic, (x + 14, y + 18))
        d.ellipse([x + 44, y - 6, x + 56, y + 6], fill=(220, 40, 40))
    d.rectangle([0, 1560, PW, PH], fill=(90, 85, 95))
    for k in range(-6, 7):
        d.line([(CX + k * 90, 1560), (CX + k * 320, PH)], fill=(80, 75, 85), width=4)
    return finish_plate(im, 0.45, 33)

def desk_front(img, y, top=(200, 160, 115), front=(150, 110, 75)):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 50], fill=top)
    d.line([(-20, y), (PW + 20, y)], fill=lt(top, 0.3), width=6)
    d.rectangle([-20, y + 50, PW + 20, PH], fill=front)
    for x in (60, 700):
        d.rectangle([x, y + 90, x + 520, y + 230], outline=dk(front, 0.8), width=6)
        d.rounded_rectangle([x + 230, y + 150, x + 290, y + 166], 6, fill=(210, 200, 180))

@cached
def museum_plate():
    im = Image.new('RGBA', (PW, PH), (240, 238, 232))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 160], fill=(225, 222, 215))
    for x in range(100, PW, 360):
        d.rectangle([x, 140, x + 160, 165], fill=(70, 70, 75))
    d.rectangle([0, 1480, PW, 1510], fill=(200, 195, 185))
    # spotlight cones
    for cx in (CX, 140, PW - 140):
        cone = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        ImageDraw.Draw(cone).polygon([(cx - 40, 165), (cx + 40, 165), (cx + 380, 1480), (cx - 380, 1480)], fill=(255, 248, 220, 70))
        cone = cone.filter(ImageFilter.GaussianBlur(30))
        im.alpha_composite(cone)
    # side frames (abstract paintings)
    d.rectangle([-60, 560, 230, 980], fill=(60, 45, 35))
    d.rectangle([-40, 580, 210, 960], fill=(90, 160, 200))
    d.ellipse([20, 640, 170, 790], fill=(240, 200, 70))
    d.rectangle([PW - 230, 600, PW + 60, 940], fill=(60, 45, 35))
    d.rectangle([PW - 210, 620, PW + 40, 920], fill=(230, 110, 90))
    d.rectangle([PW - 170, 700, PW - 60, 860], fill=(250, 230, 200))
    # label plaque under the centre panel
    d.rectangle([CX - 80, 1060, CX + 80, 1130], fill=(250, 250, 250), outline=(180, 175, 170), width=3)
    for k in range(3):
        d.line([(CX - 60, 1078 + k * 18), (CX + 60 - k * 30, 1078 + k * 18)], fill=(150, 150, 150), width=5)
    # wood floor + bench + rope posts
    wood_floor(d, 1510, (170, 130, 95))
    return finish_plate(im, 0.3, 34)

def museum_front(img, y=1700):
    d = ImageDraw.Draw(img)
    for x in (140, PW - 140):
        floor_shadow(img, x, y + 10, 80, 0.3)
        d.rectangle([x - 10, y - 260, x + 10, y], fill=(200, 170, 60))
        d.ellipse([x - 26, y - 290, x + 26, y - 240], fill=(220, 190, 70))
        d.ellipse([x - 50, y - 16, x + 50, y + 10], fill=(200, 170, 60))
    d.arc([140, y - 400, PW - 140, y - 120], 20, 160, fill=(170, 30, 50), width=18)

@cached
def stage_plate():
    im = Image.new('RGBA', (PW, PH), (110, 20, 40))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 90):
        d.rectangle([x, 0, x + 45, 1520], fill=(135, 30, 55))
        d.line([(x + 44, 0), (x + 44, 1520)], fill=(90, 15, 35), width=6)
    d.rectangle([0, 0, PW, 170], fill=(160, 35, 60))
    for x in range(0, PW, 130):
        d.chord([x - 10, 110, x + 140, 240], 0, 180, fill=(160, 35, 60))
    d.rectangle([0, 0, PW, 30], fill=(220, 180, 70))
    # string lights
    for k in range(16):
        x = 40 + k * 80
        y = 300 + 40 * math.sin(k * 0.8)
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=[(255, 230, 120), (255, 140, 180), (150, 220, 255)][k % 3])
    d.rectangle([0, 1520, PW, PH], fill=(80, 60, 70))
    d.rectangle([0, 1520, PW, 1560], fill=(60, 45, 55))
    for k in range(-6, 7):
        d.line([(CX + k * 90, 1560), (CX + k * 320, PH)], fill=(70, 52, 62), width=4)
    sp = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    ImageDraw.Draw(sp).ellipse([CX - 600, 1500, CX + 600, 2000], fill=(255, 240, 200, 70))
    im.alpha_composite(sp.filter(ImageFilter.GaussianBlur(40)))
    return finish_plate(im, 0.5, 35)

def podium(img, y=1720):
    d = ImageDraw.Draw(img)
    blocks = [(CX - 560, CX - 200, 380, '2', (190, 195, 205)), (CX - 200, CX + 200, 560, '1', (245, 200, 70)), (CX + 200, CX + 560, 260, '3', (215, 140, 80))]
    floor_shadow(img, CX, y + 20, 800, 0.35)
    for x0, x1, hgt, lab, c in blocks:
        d.rectangle([x0, y - hgt, x1, y], fill=c, outline=dk(c, 0.7), width=6)
        d.rectangle([x0, y - hgt, x1, y - hgt + 30], fill=lt(c, 0.35))
        f = font(150)
        d.text(((x0 + x1) / 2 - f.getlength(lab) / 2, y - hgt + 60), lab, font=f, fill=(255, 255, 255), stroke_width=6, stroke_fill=dk(c, 0.6))
    return {'1': (CX, y - 560), '2': (CX - 380, y - 380), '3': (CX + 380, y - 260)}

@cached
def phoneshop_plate():
    im = Image.new('RGBA', (PW, PH), (225, 235, 245))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 140], fill=(40, 120, 200))
    for x in range(30, PW, 200):
        d.rectangle([x, 40, x + 140, 100], fill=(250, 250, 255))
    # wall of display shelves holding generic phones
    for sy in (430, 760, 1090):
        d.rectangle([60, sy, PW - 60, sy + 24], fill=(250, 250, 250), outline=(170, 180, 190), width=3)
        for k in range(8):
            x = 110 + k * 140
            c = [(60, 60, 70), (200, 60, 80), (70, 130, 220), (230, 230, 235)][(k + sy // 330) % 4]
            d.rounded_rectangle([x, sy - 200, x + 80, sy - 10], 14, fill=c, outline=(40, 40, 50), width=3)
            d.rounded_rectangle([x + 10, sy - 185, x + 70, sy - 70], 6, fill=(150, 200, 235))
            d.rectangle([x + 20, sy + 4, x + 60, sy + 20], fill=(255, 220, 80))
    d.rectangle([0, 1500, PW, PH], fill=(200, 205, 215))
    for k in range(-6, 7):
        d.line([(CX + k * 90, 1500), (CX + k * 320, PH)], fill=(185, 190, 200), width=4)
    return finish_plate(im, 0.3, 36)

def glass_counter(img, y=1620):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 40], fill=(245, 248, 250))
    ov = Image.new('RGBA', (PW + 40, PH - y), (170, 210, 230, 120))
    paste_at(img, ov, -20, y + 40)
    d.line([(-20, y + 40), (PW + 20, y + 40)], fill=(255, 255, 255), width=6)
    for k in range(6):
        x = 80 + k * 210
        d.rounded_rectangle([x, y + 140, x + 90, y + 320], 14, fill=[(60, 60, 70), (230, 230, 235), (200, 60, 80)][k % 3])

@cached
def tatami_plate():
    im = Image.new('RGBA', (PW, PH), (235, 220, 185))
    d = ImageDraw.Draw(im)
    # shoji screens
    d.rectangle([0, 0, PW, 1460], fill=(110, 80, 50))
    for x0 in range(20, PW, 324):
        d.rectangle([x0, 60, x0 + 300, 1440], fill=(250, 245, 230))
        for gx in range(x0, x0 + 301, 75):
            d.line([(gx, 60), (gx, 1440)], fill=(140, 105, 70), width=8)
        for gy in range(60, 1441, 115):
            d.line([(x0, gy), (x0 + 300, gy)], fill=(140, 105, 70), width=8)
    d.rectangle([0, 1440, PW, 1480], fill=(100, 70, 45))
    # tatami floor
    d.rectangle([0, 1480, PW, PH], fill=(200, 195, 130))
    for k in range(-5, 6):
        d.line([(CX + k * 130, 1480), (CX + k * 420, PH)], fill=(170, 165, 105), width=4)
    d.line([(0, 1800), (PW, 1800)], fill=(60, 70, 50), width=14)
    return finish_plate(im, 0.35, 37)

def low_table(img, cx, y, w=640):
    d = ImageDraw.Draw(img)
    floor_shadow(img, cx, y + 140, w * 0.6, 0.3)
    d.polygon([(cx - w / 2, y), (cx + w / 2, y), (cx + w / 2 + 40, y + 60), (cx - w / 2 - 40, y + 60)], fill=(130, 60, 40))
    d.rectangle([cx - w / 2 - 40, y + 60, cx + w / 2 + 40, y + 90], fill=(95, 40, 25))
    for x in (cx - w / 2 - 10, cx + w / 2 - 10):
        d.rectangle([x, y + 90, x + 30, y + 160], fill=(95, 40, 25))
    d.rectangle([cx - 200, y + 8, cx + 40, y + 40], fill=(250, 248, 240))
    d.rounded_rectangle([cx + 90, y + 6, cx + 190, y + 40], 8, fill=(40, 40, 45))

# ================================================================ characters (same person = same look)
GIRL = dict(PRESETS['girl'], top=(240, 110, 160))
BFF = dict(PRESETS['boy'], top=(90, 170, 230), hat=None, hair='messy', hair_color=(60, 40, 30))
JP1 = dict(PRESETS['girl'], skin='light', hair='long', hair_color=(30, 25, 30), top=(250, 200, 70), bottom=(70, 70, 110))
JP2 = dict(PRESETS['girl'], skin='light', hair='ponytail', hair_color=(35, 25, 25), top=(120, 210, 190), bottom=(200, 80, 110))
EXEC2 = dict(PRESETS['boss'], skin='light', hair='side', hair_color=(30, 25, 25), top=(50, 60, 90), tie=(200, 60, 70))
KURITA = dict(PRESETS['boss'], skin='light', hair='short', hair_color=(30, 25, 25), top=(235, 235, 240), bottom=(60, 65, 85), tie=None, glasses=True)
GRAN = dict(PRESETS['grandma'])
CLERK = dict(PRESETS['salesman'], hat=None, top=(40, 120, 200), tie=(250, 200, 60))
TEACH = dict(PRESETS['grandma'], hair_color=(60, 50, 50), glasses=False, top=(120, 60, 80))

# ================================================================ scenes
def wx(sc, word, which='t0', nth=0):
    """exact (case-insensitive, punctuation stripped) word match"""
    k = 0
    for w in sc.words:
        if w['w'].strip(',.:;?!').lower() == word.lower():
            if k == nth:
                return w[which]
            k += 1
    raise KeyError(word)

PAGER_BODY = (70, 190, 200)


# ================================================================ POCKY props (generic stand-ins, no logos)
BISC = (226, 178, 105)
BISC_D = (190, 140, 75)
CHOC = (92, 50, 30)
CHOC_HI = (150, 95, 62)
CHOC_D = (60, 32, 20)

_ST = {}
def stick(L=900, th=60, bare=0.22, coat=1.0, bite=0.0, choc=CHOC):
    """Horizontal biscuit stick; bare handle on the LEFT, chocolate tip on the RIGHT.
    bare: fraction left uncoated (0 = fully coated). coat: 0..1 how much of the coated part is on.
    bite: fraction of length missing from the right (snapped / bitten)."""
    key = (int(L), int(th), round(bare, 3), round(coat, 3), round(bite, 3), choc)
    if key in _ST:
        return _ST[key]
    pad = 20
    Lb = L * (1 - bite)
    im, d = _ss(L + pad * 2, th * 1.6 + pad * 2)
    s = SS
    y0, y1 = (pad + th * 0.3) * s, (pad + th * 1.3) * s
    x0, x1 = pad * s, (pad + Lb) * s
    r = th * 0.42 * s
    d.rounded_rectangle([x0, y0, x1, y1], r, fill=BISC, outline=BISC_D, width=int(3 * s))
    # biscuit texture
    for k in range(int(L / 9)):
        xx = x0 + ((k * 53) % 997) / 997 * (x1 - x0)
        yy = y0 + (0.2 + 0.6 * ((k * 31) % 17) / 17) * (y1 - y0)
        d.ellipse([xx - 2.5 * s, yy - 2 * s, xx + 2.5 * s, yy + 2 * s], fill=BISC_D)
    d.line([x0 + r, y0 + 0.22 * (y1 - y0), x1 - r, y0 + 0.22 * (y1 - y0)], fill=lt(BISC, 0.45), width=int(5 * s))
    # chocolate coat (from the tip back toward the handle)
    if coat > 0:
        cl = (L * (1 - bare)) * coat
        cx0 = (pad + L - cl) * s
        cx0 = max(cx0, x0)
        if cx0 < x1:
            cy0, cy1 = y0 - 5 * s, y1 + 5 * s
            d.rounded_rectangle([cx0, cy0, x1 + 3 * s, cy1], r * 1.05, fill=choc)
            # wavy dipped edge
            n = 9
            for k in range(n + 1):
                yy = cy0 + (cy1 - cy0) * k / n
                ww = (10 + 9 * math.sin(k * 2.1)) * s
                d.ellipse([cx0 - ww, yy - 9 * s, cx0 + ww, yy + 9 * s], fill=choc)
            d.line([cx0 + 18 * s, cy0 + 0.25 * (cy1 - cy0), x1 - r * 0.6, cy0 + 0.25 * (cy1 - cy0)], fill=lt(choc, 0.28), width=int(7 * s))
            d.line([cx0 + 30 * s, cy0 + 0.18 * (cy1 - cy0), cx0 + (x1 - cx0) * 0.5, cy0 + 0.18 * (cy1 - cy0)], fill=lt(choc, 0.55), width=int(3 * s))
            d.line([cx0 + 12 * s, cy1 - 6 * s, x1 - r * 0.5, cy1 - 6 * s], fill=dk(choc, 0.7), width=int(5 * s))
    if bite > 0:
        # jagged snapped end
        pts = [(x1, y0 - 6 * s)]
        for k in range(7):
            pts.append((x1 + (10 if k % 2 else -6) * s, y0 + (y1 - y0) * (k + 0.5) / 7))
        pts.append((x1, y1 + 6 * s))
        pts.append((x1 + 40 * s, y1 + 6 * s))
        pts.append((x1 + 40 * s, y0 - 6 * s))
        d.polygon(pts, fill=(0, 0, 0, 0))
        d.line(pts[:-2], fill=BISC, width=int(8 * s))
    out = _down(im)
    _ST[key] = out
    return out

def put_stick(img, end, L, ang, grip=0.09, **kw):
    """Place a stick so the point 'grip' (fraction from the handle end) sits at 'end'. ang in degrees, CCW."""
    sp = stick(L, **kw)
    a = math.radians(ang)
    off = L * (0.5 - grip)
    cx = end[0] + off * math.cos(a)
    cy = end[1] - off * math.sin(a)
    put(img, sp, cx, cy, 1.0, ang)
    return cx, cy

def stick_point(center, L, ang, frac):
    """Point along a stick centred at 'center': frac 0 = handle end, 1 = tip."""
    a = math.radians(ang)
    o = L * (frac - 0.5)
    return center[0] + o * math.cos(a), center[1] - o * math.sin(a)

def put_sk(img, sp, end, L, ang, grip=0.08):
    a = math.radians(ang)
    off = (L + 40) * (0.5 - grip)
    put(img, sp, end[0] + off * math.cos(a), end[1] - off * math.sin(a), 1.0, ang)

def ring(img, cx, cy, r, t, t0, col=(240, 40, 50), width=16, pulse=True):
    if t < t0:
        return
    u = clamp01((t - t0) / 0.35)
    rr = r * (0.3 + 0.7 * ease_back(u, 2.2))
    if pulse and u >= 1:
        rr *= 1 + 0.05 * math.sin((t - t0) * 7)
    ov = Image.new('RGBA', (int(rr * 2 + 60), int(rr * 2 + 60)), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    c = ov.width / 2
    od.ellipse([c - rr, c - rr * 0.92, c + rr, c + rr * 0.92], outline=(255, 255, 255, 230), width=width + 10)
    od.ellipse([c - rr, c - rr * 0.92, c + rr, c + rr * 0.92], outline=col, width=width)
    paste_at(img, ov, int(cx - c), int(cy - c))

def arrow(img, x0, y0, x1, y1, t, t0, col=(240, 40, 50), w=22):
    if t < t0:
        return
    u = clamp01((t - t0) / 0.3)
    wob = 14 * math.sin((t - t0) * 9) * (u >= 1)
    ang = math.atan2(y1 - y0, x1 - x0)
    ex, ey = x0 + (x1 - x0) * ease_out(u) + wob * math.cos(ang), y0 + (y1 - y0) * ease_out(u) + wob * math.sin(ang)
    sx, sy = ex - (x1 - x0), ey - (y1 - y0)
    d = ImageDraw.Draw(img)
    for c_, ww in (((255, 255, 255), w + 12), (col, w)):
        d.line([(sx, sy), (ex - 40 * math.cos(ang), ey - 40 * math.sin(ang))], fill=c_, width=ww)
        hl = 70 + (6 if c_ == (255, 255, 255) else 0)
        p1 = (ex + 8 * math.cos(ang) * (c_ == (255, 255, 255)), ey + 8 * math.sin(ang) * (c_ == (255, 255, 255)))
        p2 = (ex - hl * math.cos(ang - 0.5), ey - hl * math.sin(ang - 0.5))
        p3 = (ex - hl * math.cos(ang + 0.5), ey - hl * math.sin(ang + 0.5))
        d.polygon([p1, p2, p3], fill=c_)

_BX = {}
def snack_box(w=300, body=(220, 40, 50), stripe=(250, 245, 240), open_=True, n=7):
    key = (w, body, stripe, open_, n)
    if key in _BX:
        return _BX[key]
    h = w * 1.55
    im, d = _ss(w * 1.1, h * 1.25)
    s = SS
    top = h * 0.25 * s
    x0, x1 = w * 0.05 * s, w * 1.05 * s
    # sticks poking out
    if open_:
        for k in range(n):
            sx = x0 + (x1 - x0) * (0.12 + 0.76 * k / max(1, n - 1))
            hh = (h * (0.1 + 0.12 * ((k * 5) % 3))) * s
            d.rounded_rectangle([sx - 9 * s, top - hh, sx + 9 * s, top + 60 * s], 9 * s, fill=CHOC)
            d.line([sx - 3 * s, top - hh + 12 * s, sx - 3 * s, top + 20 * s], fill=CHOC_HI, width=int(4 * s))
    d.rectangle([x0, top, x1, top + h * s], fill=body, outline=dk(body, 0.7), width=int(5 * s))
    d.polygon([(x0, top), (x1, top), (x1 - 20 * s, top - 30 * s), (x0 + 20 * s, top - 30 * s)], fill=lt(body, 0.25), outline=dk(body, 0.7))
    # front art: a big stick illustration + stripes (no wordmark)
    d.rectangle([x0, top + h * 0.12 * s, x1, top + h * 0.2 * s], fill=stripe)
    cx_, cy_ = (x0 + x1) / 2, top + h * 0.58 * s
    for k, dx in enumerate((-0.18, 0.0, 0.18)):
        a = math.radians(-60)
        L_ = h * 0.5 * s
        xa, ya = cx_ + dx * w * s - L_ / 2 * math.cos(a) * 0.5, cy_ + L_ / 2 * math.sin(a) * 0.5 + L_ * 0.25
        xb, yb = xa + L_ * 0.5 * math.cos(-a) * 0.9, ya - L_ * 0.85
        d.line([(xa, ya), (xb, yb)], fill=BISC, width=int(22 * s))
        xm, ym = xa + (xb - xa) * 0.25, ya + (yb - ya) * 0.25
        d.line([(xm, ym), (xb, yb)], fill=CHOC, width=int(26 * s))
    d.rectangle([x0, top + h * 0.88 * s, x1, top + h * 0.94 * s], fill=stripe)
    d.line([x0 + 10 * s, top + 8 * s, x0 + 10 * s, top + h * s - 8 * s], fill=lt(body, 0.3), width=int(8 * s))
    out = _down(im)
    _BX[key] = out
    return out

def skewer(L=520, th=70, n=3, seed=0):
    """Breaded fried food on a wooden skewer, bare stick on the LEFT (like a handle)."""
    im, d = _ss(L + 40, th * 1.6 + 40)
    s = SS
    cy = (20 + th * 0.8) * s
    d.rounded_rectangle([20 * s, cy - 7 * s, (L + 10) * s, cy + 7 * s], 6 * s, fill=(225, 195, 140), outline=(170, 135, 85), width=int(2 * s))
    x = (20 + L * 0.32) * s
    seg = (L * 0.66) / n * s
    for k in range(n):
        bx = x + seg * k
        col = (205, 140, 60) if k % 2 == 0 else (215, 155, 70)
        d.rounded_rectangle([bx + 4 * s, cy - th * 0.75 * s, bx + seg - 4 * s, cy + th * 0.75 * s], th * 0.35 * s, fill=col, outline=(150, 95, 40), width=int(3 * s))
        for j in range(22):
            px = bx + 10 * s + ((j * 37 + k * 11) % 97) / 97 * (seg - 20 * s)
            py = cy - th * 0.6 * s + ((j * 53 + k * 7) % 89) / 89 * th * 1.2 * s
            d.ellipse([px - 4 * s, py - 3 * s, px + 4 * s, py + 3 * s], fill=(235, 180, 95))
    return _down(im)

def trophy(w=300):
    im, d = _ss(w, w * 1.35)
    s = SS
    g, gd = (250, 205, 60), (200, 150, 30)
    W_ = w * s
    d.ellipse([W_ * 0.05, W_ * 0.12, W_ * 0.3, W_ * 0.5], outline=gd, width=int(14 * s))
    d.ellipse([W_ * 0.7, W_ * 0.12, W_ * 0.95, W_ * 0.5], outline=gd, width=int(14 * s))
    d.pieslice([W_ * 0.15, -W_ * 0.35, W_ * 0.85, W_ * 0.75], 0, 180, fill=g, outline=gd, width=int(5 * s))
    d.rectangle([W_ * 0.15, W_ * 0.0, W_ * 0.85, W_ * 0.2], fill=g, outline=gd, width=int(5 * s))
    d.rectangle([W_ * 0.44, W_ * 0.72, W_ * 0.56, W_ * 0.98], fill=gd)
    d.rectangle([W_ * 0.25, W_ * 0.98, W_ * 0.75, W_ * 1.1], fill=g, outline=gd, width=int(5 * s))
    d.rectangle([W_ * 0.18, W_ * 1.1, W_ * 0.82, W_ * 1.3], fill=(90, 60, 40))
    d.line([W_ * 0.3, W_ * 0.08, W_ * 0.3, W_ * 0.4], fill=(255, 240, 170), width=int(10 * s))
    return _down(im)

def burst(txt, size=120, col=(255, 220, 60)):
    f = ImageFont_cjk(size)
    tw = f.getlength(txt)
    w, h = int(tw + 260), int(size * 2.6)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for k in range(28):
        a = k / 28 * 2 * math.pi
        rr = (0.5 if k % 2 else 0.36)
        pts.append((w / 2 + math.cos(a) * w * rr, h / 2 + math.sin(a) * h * rr))
    d.polygon(pts, fill=col, outline=(30, 25, 30))
    d.text((w / 2 - tw / 2, h / 2 - size * 0.62), txt, font=f, fill=(230, 40, 50), stroke_width=8, stroke_fill=(255, 255, 255))
    return im

def crumbs(img, cx, cy, t, t0, n=12, col=BISC):
    if t < t0 or t > t0 + 1.0:
        return
    u = t - t0
    d = ImageDraw.Draw(img)
    for k in range(n):
        a = math.radians(-160 + 140 * k / (n - 1))
        v = 300 + 120 * ((k * 7) % 5) / 5
        x = cx + math.cos(a) * v * u
        y = cy + math.sin(a) * v * u + 1400 * u * u
        r = 9 - 3 * (k % 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col if k % 3 else CHOC)

def smears(img, hx, hy, k=1.0, n=6):
    d = ImageDraw.Draw(img)
    for j in range(int(n * clamp01(k) + 0.5)):
        ox = ((j * 37) % 70) - 35
        oy = ((j * 23) % 60) - 30
        r = 16 + (j % 3) * 6
        d.ellipse([hx + ox - r, hy + oy - r * 0.8, hx + ox + r, hy + oy + r * 0.8], fill=CHOC)
        d.ellipse([hx + ox - r * 0.4, hy + oy - r * 0.5, hx + ox, hy + oy - r * 0.15], fill=CHOC_HI)

def drip(img, x, y0, t, t0, L=120):
    if t < t0:
        return
    u = clamp01((t - t0) / 0.8)
    d = ImageDraw.Draw(img)
    yy = y0 + L * ease_in_out(u)
    d.line([(x, y0), (x, yy)], fill=CHOC, width=16)
    d.ellipse([x - 13, yy - 10, x + 13, yy + 18], fill=CHOC)

def calendar(w=360, month='NOV', day='11'):
    im, d = _ss(w, w * 1.1)
    s = SS
    W_, H_ = w * s, w * 1.1 * s
    d.rounded_rectangle([0, 0, W_ - 1, H_ - 1], 26 * s, fill=(255, 255, 255), outline=(170, 170, 180), width=int(4 * s))
    d.rounded_rectangle([0, 0, W_ - 1, H_ * 0.3], 26 * s, fill=(230, 60, 70))
    d.rectangle([0, H_ * 0.18, W_ - 1, H_ * 0.3], fill=(230, 60, 70))
    for x in (W_ * 0.28, W_ * 0.72):
        d.rounded_rectangle([x - 10 * s, -18 * s, x + 10 * s, 30 * s], 8 * s, fill=(90, 90, 100))
    f1 = font(int(w * 0.17 * s))
    d.text((W_ / 2 - f1.getlength(month) / 2, H_ * 0.03), month, font=f1, fill=(255, 255, 255))
    f2 = font(int(w * 0.48 * s))
    d.text((W_ / 2 - f2.getlength(day) / 2, H_ * 0.26), day, font=f2, fill=(40, 40, 50))
    return _down(im)

def vat(w=520, h=300, level=0.7, t=0.0):
    im, d = _ss(w, h)
    s = SS
    W_, H_ = w * s, h * s
    d.rounded_rectangle([0, H_ * 0.12, W_ - 1, H_ - 1], 30 * s, fill=(190, 195, 205), outline=(120, 125, 135), width=int(6 * s))
    d.ellipse([0, 0, W_ - 1, H_ * 0.26], fill=(160, 165, 175), outline=(120, 125, 135), width=int(6 * s))
    d.ellipse([18 * s, 10 * s, W_ - 18 * s, H_ * 0.24], fill=CHOC)
    for k in range(3):
        ph = t * 1.3 + k * 2.1
        x = W_ * (0.25 + 0.25 * k) + 30 * s * math.sin(ph)
        d.arc([x - 60 * s, H_ * 0.06, x + 60 * s, H_ * 0.2], 200, 340, fill=CHOC_HI, width=int(5 * s))
    d.line([30 * s, H_ * 0.35, 30 * s, H_ * 0.9], fill=(225, 228, 235), width=int(10 * s))
    return _down(im)

# characters
GIRL = dict(PRESETS['girl'], top=(240, 110, 160))
BOY = dict(PRESETS['boy'], top=(90, 170, 230), hat=None, hair='messy', hair_color=(60, 40, 30))
FW1 = dict(PRESETS['worker'], skin='light', top=(245, 245, 245), hat='cap', hat_color=(245, 245, 245), hair_color=(30, 25, 25), apron=(90, 150, 210))
FW2 = dict(PRESETS['scientist'], skin='light', hair='short', hair_color=(30, 25, 25), glasses=False)
COOK = dict(PRESETS['chef'], skin='light', hair_color=(30, 25, 25), mustache=False, apron=(60, 70, 110))
TEEN2 = dict(PRESETS['girl'], skin='brown', hair='curly', hair_color=(30, 20, 15), top=(250, 190, 60), bottom=(70, 90, 150))
SHOPKEEP = dict(PRESETS['salesman'], hat=None, top=(60, 120, 90), tie=(240, 200, 60))
HOST = dict(PRESETS['boss'], skin='medium', hair_color=(30, 25, 20), top=(40, 40, 60), tie=(220, 170, 40))

# ================================================================ scenes
# 0  Why does Pocky have a bare handle?
class P0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (self.we('bare') - 0.06, 'pop', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.12, 560, 1300), (self.we('bare') - 0.05, 1.18, 1.3, 470, 1500)]
    def plate(self):
        return bedroom_plate()
    def dyn(self, img, t):
        br = self.we('bare') - 0.06
        P(img, GIRL, 1040, 2010, t, 'think' if t < br else 'shocked', arm_l=95 + 6 * math.sin(t * 7), arm_r=150 if t >= br else 25,
          scale=0.95, look_dir=-1)
        put(img, snack_box(240), 1180, 1880, 1.0, -4)
        floor_shadow(img, 1180, 2015, 130, 0.3)
        L, ang = 1260, 64 + 1.5 * math.sin(t * 2.4)
        c = (500, 1500 - 10 * math.sin(t * 3))
        sh = stick(L, 92)
        shd = sh.copy()
        shd.putalpha(sh.getchannel('A').point(lambda v: int(v * 0.28)))
        shd = Image.merge('RGBA', (Image.new('L', sh.size, 0),) * 3 + (shd.getchannel('A'),)).filter(ImageFilter.GaussianBlur(10))
        put(img, shd, c[0] + 30, c[1] + 40, 1.0, ang)
        put(img, sh, c[0], c[1], 1.0, ang)
        hx, hy = stick_point(c, L, ang, 0.1)
        ring(img, hx, hy, 175, t, -0.4)
        arrow(img, hx + 380, hy - 120, hx + 170, hy - 40, t, br)

# 1  It's not to save chocolate.
class P1(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (self.we('not') - 0.03, 'buzzer', 0.45)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1250), (self.we('save'), 1.22, 1.28, 560, 1350)]
    def plate(self):
        return kitchen_plate()
    def dyn(self, img, t):
        nt = self.we('not') - 0.03
        table_front(img, 1560)
        # a bowl of melted chocolate + a stack of bars: the 'save chocolate' guess
        b = bowl(520, 1.0, t)
        put(img, b, 480, 1480)
        for k in range(3):
            d = ImageDraw.Draw(img)
            x0, y0 = 820 + k * 18, 1520 - k * 46
            d.rounded_rectangle([x0, y0, x0 + 300, y0 + 44], 10, fill=CHOC if k != 1 else (110, 62, 38), outline=CHOC_D, width=4)
            for j in range(1, 5):
                d.line([(x0 + j * 60, y0 + 6), (x0 + j * 60, y0 + 38)], fill=CHOC_D, width=3)
        put_stick(img, (430, 1300), 640, 18, grip=0.1, th=48)
        a = P(img, BOY, 1050, 2050, t, 'smile' if t < nt else 'sad', talk=t < nt and talk_frame(t), arm_l=60, arm_r=20, scale=0.88, look_dir=-1)
        if t >= nt:
            u = clamp01((t - nt) / 0.22)
            d = ImageDraw.Draw(img)
            cx, cy, r = 600, 1420, 330 * ease_back(u, 2)
            for c_, w_ in (((255, 255, 255), 58), ((230, 35, 45), 40)):
                d.line([(cx - r, cy - r * 0.8), (cx + r, cy + r * 0.8)], fill=c_, width=w_)
                d.line([(cx - r, cy + r * 0.8), (cx + r, cy - r * 0.8)], fill=c_, width=w_)

# 2  In 1966, a Japanese company called Glico started coating thin biscuit sticks in chocolate.
class P2(Sc):
    def events(self):
        e = [(0.04, 'swipe', 0.3), (self.we('1966') - 0.03, 'pop', 0.45), (self.we('Japanese') - 0.03, 'swipe', 0.3),
             (self.we('Glico') - 0.03, 'ding', 0.35), (self.we('coating') - 0.05, 'sizzle', 0.3), (self.we('biscuit') - 0.02, 'tick', 0.4)]
        return [x for x in e if x[1] in FX_OK]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1150), (self.we('Japanese') - 0.05, 1.2, 1.25, 330, 1250), (self.we('Glico') - 0.05, 1.08, 1.12, 900, 1200),
                (self.we('coating') - 0.05, 1.3, 1.36, CX, 1380), (self.we('biscuit') - 0.05, 1.45, 1.52, 400, 1500)]
    def plate(self):
        return factory_plate()
    def dyn(self, img, t):
        ct = self.we('coating') - 0.3
        P(img, FW1, 250, 1950, t, 'happy', talk=talk_frame(t) and t < ct, arm_l=20, arm_r=110 + 10 * math.sin(t * 4), scale=0.9, look_dir=1)
        P(img, FW2, 1060, 1950, t, 'think' if t < ct else 'happy', arm_l=130 + 6 * math.sin(t * 5), arm_r=30, scale=0.9, phase=1.7, look_dir=-1)
        y = 1380
        conveyor(img, y, t, 160)
        # chocolate stream from a hopper
        d = ImageDraw.Draw(img)
        d.polygon([(560, 820), (740, 820), (690, 960), (610, 960)], fill=(175, 180, 190), outline=(110, 115, 125))
        d.rectangle([520, 760, 780, 830], fill=(160, 165, 175), outline=(110, 115, 125), width=5)
        flow = 0.6 + 0.4 * math.sin(t * 11)
        d.rectangle([636 - 6 * flow, 960, 664 + 6 * flow, y - 18], fill=CHOC)
        d.line([(642, 970), (642, y - 30)], fill=CHOC_HI, width=5)
        for k in range(8):
            x = ((t * 160 + k * 190) % 1520) - 200
            coated = x > 650
            sp = stick(380, 50, bare=0.0, coat=1.0 if coated else 0.0)
            put(img, sp, x, y - 34)
        if t >= self.we('1966') - 0.03:
            chip_at(img, '1966', CX, 640, t, self.we('1966') - 0.03, dot=(230, 60, 70))

# 3  But chocolate melts on warm fingers, and nobody wants sticky hands.
class P3(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (self.we('melts') - 0.02, 'splat', 0.35), (self.we('fingers') - 0.02, 'splat', 0.3),
                (self.we('nobody') - 0.03, 'squeak', 0.4)]
    def shots(self):
        return [(0.0, 1.02, 1.06, CX, 1200), (self.we('melts') - 0.05, 1.35, 1.42, 780, 1150), (self.we('nobody') - 0.05, 1.0, 1.04, CX, 1200),
                (self.we('sticky') - 0.05, 1.3, 1.36, 760, 1180)]
    def plate(self):
        return living_plate()
    def dyn(self, img, t):
        ml, nb = self.we('melts'), self.we('nobody')
        ex = 'happy' if t < ml else ('nervous' if t < nb else 'shocked')
        wob = 10 * math.sin(t * 16) * (t >= nb)
        a = P(img, BOY, 400, 1990, t, ex, arm_l=20, arm_r=125 + wob, scale=1.0, look_dir=1)
        hx, hy = a['hand_r']
        put_stick(img, (hx, hy), 440, 48 + wob * 0.5, grip=0.06, bare=0.0, th=46)
        k = clamp01((t - ml) / 1.2)
        smears(img, hx, hy, k, 7)
        drip(img, hx + 14, hy + 20, t, ml + 0.3, 110)
        drip(img, hx - 18, hy + 26, t, ml + 0.8, 80)
        P(img, TEEN2, 1110, 1990, t, 'smile' if t < nb else 'shocked', arm_l=150 if t >= nb else 30, arm_r=20, scale=0.92, phase=2, look_dir=-1)

# 4  So they left one end bare, like a little handle.
class P4(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (self.we('left') - 0.05, 'splat', 0.35), (self.we('bare') - 0.05, 'pop', 0.45),
                (self.we('like') - 0.03, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1250), (self.we('bare') - 0.08, 1.25, 1.3, CX, 1050), (self.we('like') - 0.05, 1.12, 1.16, CX, 1150)]
    def plate(self):
        return factory_plate()
    def dyn(self, img, t):
        lf, br = self.we('left') - 0.1, self.we('bare') - 0.08
        # rack of sticks dips (only the lower part) into the vat, then lifts out
        u_dn = clamp01((t - 0.05) / max(0.3, lf - 0.05))
        u_up = clamp01((t - lf - 0.15) / 0.45)
        depth = ease_in_out(u_dn) * (1 - ease_in_out(u_up))
        coated = t >= lf
        L = 640
        rack_y = 640 + 330 * depth
        vt = vat(780, 380, 1.0, t)
        paste_at(img, vt, int(CX - vt.width / 2), 1300)
        d = ImageDraw.Draw(img)
        d.rectangle([CX - 380, rack_y - 40, CX + 380, rack_y], fill=(120, 125, 135), outline=(80, 85, 95), width=5)
        d.rectangle([CX - 14, 300, CX + 14, rack_y - 40], fill=(150, 155, 165))
        xs = [CX - 300 + k * 100 for k in range(7)]
        for x in xs:
            sp = stick(L, 44, bare=0.24, coat=1.0 if coated else 0.0)
            put(img, sp, x, rack_y + L / 2 - 10, 1.0, -90)   # handle at the top (held by the rack)
        # front lip of the vat hides the dipped part
        d.rounded_rectangle([CX - 390, 1360, CX + 390, 1680], 30, fill=(190, 195, 205), outline=(120, 125, 135), width=6)
        d.line([(CX - 360, 1400), (CX - 360, 1640)], fill=(225, 228, 235), width=10)
        if coated and t > lf + 0.2:
            for k, x in enumerate(xs[::2]):
                drip(img, x + 6, rack_y + L - 10, t, lf + 0.25 + 0.1 * k, 50)
        P(img, FW1, 1120, 2080, t, 'think' if t < br else 'proud', arm_l=140 if t >= br else 40, arm_r=20, scale=0.8, look_dir=-1)
        if t >= br:
            ring(img, CX, rack_y + L * 0.12, 420, t, br)

# 5  The idea was reportedly inspired by Japanese fried foods served on skewers.
class P5(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (self.we('Japanese') - 0.03, 'sizzle', 0.35), (self.we('served') - 0.05, 'pop', 0.4)]
    def shots(self):
        return [(0.0, 1.02, 1.06, CX, 1200), (self.we('inspired') - 0.05, 1.15, 1.2, 420, 1250), (self.we('served') - 0.05, 1.12, 1.16, CX, 1250)]
    def plate(self):
        return tokyo_plate()
    def dyn(self, img, t):
        jp, sv = self.we('Japanese'), self.we('served') - 0.05
        stall_table(img, 1560)
        d = ImageDraw.Draw(img)
        # fryer pot on the stall
        d.rounded_rectangle([360, 1420, 620, 1560], 20, fill=(70, 72, 80))
        d.ellipse([360, 1400, 620, 1445], fill=(220, 170, 70))
        for k in range(5):
            ph = (t * 3 + k * 0.37) % 1
            x = 390 + k * 50
            d.ellipse([x - 6 * ph - 3, 1420 - 50 * ph - 3, x + 6 * ph + 3, 1420 - 50 * ph + 3], outline=(250, 230, 180), width=3)
        a = P(img, COOK, 190, 2060, t, 'happy', talk=talk_frame(t) and t < sv, arm_l=20, arm_r=148 + 4 * math.sin(t * 4), scale=0.92)
        hx, hy = a['hand_r']
        sk = skewer(520)
        put_sk(img, sk, (hx, hy), 520, 76 + 3 * math.sin(t * 3))
        if t >= jp:
            b = P(img, GIRL, 1110, 2060, t, 'think' if t < sv else 'shocked', arm_l=148, arm_r=20, scale=0.92, phase=1.5, look_dir=-1)
            gx, gy = b['hand_l']
            put_stick(img, (gx, gy), 560, 104 - 3 * math.sin(t * 3), grip=0.08, th=48)
        if t >= sv:
            # dashed 'match' arcs from skewer handle to the stick handle
            ring(img, hx, hy - 20, 110, t, sv)
            if t >= jp:
                ring(img, gx, gy - 20, 110, t, sv + 0.15)

# 6  Even the name is a sound. Pocky comes from pokkin, the snap you hear when you bite one.
class P6(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (self.we('sound') - 0.03, 'pop', 0.35), (self.we('pokkin') - 0.02, 'crack', 0.6),
                (self.we('snap') - 0.02, 'crack', 0.5), (self.we('bite') - 0.02, 'crack', 0.45)]
    def shots(self):
        return [(0.0, 1.02, 1.06, CX, 1150), (self.we('pokkin') - 0.08, 1.3, 1.36, 540, 1150), (self.we('snap') - 0.05, 1.12, 1.16, CX, 1150),
                (self.we('bite') - 0.05, 1.32, 1.38, 520, 1150)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        pk, sn, bt = self.we('pokkin') - 0.02, self.we('snap') - 0.02, self.we('bite') - 0.02
        snaps = [pk, sn, bt]
        n = sum(1 for s in snaps if t >= s)
        last = max([s for s in snaps if t >= s], default=None)
        school_desk(img, 640, 1740, 620)
        a = P(img, GIRL, 470, 1990, t, 'happy' if n == 0 else ('shocked' if last is not None and t - last < 0.35 else 'happy'),
              talk=n > 0 and last is not None and t - last < 0.3, arm_l=20, arm_r=75 + 4 * math.sin(t * 5), scale=0.98, look_dir=1)
        hx, hy = a['hand_r']
        head = a['head']
        mx, my = head[0] + 25, head[1] + 75
        dist = math.hypot(mx - hx, my - hy)
        ang = math.degrees(math.atan2(-(my - hy), mx - hx))
        # the stick gets shorter with each snap
        bite = [0.0, 0.18, 0.32, 0.45][n]
        Ls = dist / 0.92 / (1 - bite) * 1.0
        put_stick(img, (hx, hy), Ls, ang, grip=0.08, th=48, bite=bite)
        for s in snaps:
            crumbs(img, head[0] + 60, head[1] + 70, t, s)
        P(img, BOY, 1050, 1990, t, 'happy' if n == 0 else 'proud', arm_l=150 if n else 60, arm_r=20, scale=0.9, phase=2, look_dir=-1)
        if t >= pk:
            u = clamp01((t - pk) / 0.25)
            bs = burst('ポッキン', 110)
            put(img, bs, 840, 820 + 10 * math.sin(t * 6), 0.6 + 0.4 * ease_back(u, 2.5), -6)

# 7  In Europe, it's sold under a totally different name: Mikado.
class P7(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (self.we('sold') - 0.03, 'cash', 0.35), (self.we('totally') - 0.03, 'swipe', 0.4)]
    def shots(self):
        return [(0.0, 1.02, 1.06, CX, 1150), (self.we('sold') - 0.05, 1.2, 1.25, 520, 1250), (self.we('totally') - 0.05, 1.3, 1.36, 640, 1250)]
    def plate(self):
        return street_plate()
    def dyn(self, img, t):
        sd, tt = self.we('sold') - 0.05, self.we('totally') - 0.05
        d = ImageDraw.Draw(img)
        # shop counter with rows of boxes
        d.rectangle([150, 1450, 1150, 1500], fill=(170, 120, 75))
        d.rectangle([170, 1500, 1130, 1800], fill=(140, 95, 55))
        for k in range(5):
            put(img, snack_box(130, (220, 40, 50) if t < tt else (40, 70, 160)), 230 + k * 120 + (60 if k > 1 else 0) * 0, 1350, 1.0)
        a = P(img, SHOPKEEP, 330, 2060, t, 'happy' if t < tt else 'proud', talk=talk_frame(t) and t < tt, arm_l=20, arm_r=120, scale=0.92)
        b = P(img, BOY, 1020, 2080, t, 'smile' if t < tt else 'shocked', arm_l=110 + 6 * math.sin(t * 5), arm_r=20, scale=0.9, phase=1, look_dir=-1)
        # the box in the shopkeeper's hand flips from red to blue on 'totally'
        hx, hy = a['hand_r']
        u = clamp01((t - tt) / 0.3)
        sq = abs(math.cos(u * math.pi))
        col = (220, 40, 50) if u < 0.5 else (40, 70, 160)
        bx = snack_box(230, col)
        bx = bx.resize((max(2, int(bx.width * max(0.05, sq))), bx.height))
        put(img, bx, hx + 90, hy - 160, 1.0, -5)

# 8  And in 2020, Guinness World Records named it the biggest chocolate-coated biscuit brand on Earth.
class P8(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (self.we('2020') - 0.03, 'pop', 0.4), (self.we('Guinness') - 0.03, 'riser', 0.3),
                (self.we('named') - 0.03, 'chime', 0.45), (self.we('biggest') - 0.03, 'party', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.04, CX, 1150), (self.we('Guinness') - 0.05, 1.15, 1.2, CX, 1000), (self.we('biggest') - 0.05, 1.05, 1.1, CX, 1150),
                (self.we('biscuit') - 0.05, 1.22, 1.28, CX, 1050)]
    def plate(self):
        return stage_plate()
    def dyn(self, img, t):
        nm, bg = self.we('named') - 0.03, self.we('biggest') - 0.03
        spots = podium(img, 1760)
        x1, y1 = spots['1']
        u = clamp01((t - 0.05) / 0.4)
        bx = snack_box(300)
        put(img, bx, x1, y1 - bx.height / 2 + 10 - 300 * (1 - ease_out(u)), 1.0, 3 * math.sin(t * 2))
        if t >= nm:
            v = clamp01((t - nm) / 0.3)
            tr = trophy(200)
            put(img, tr, spots['2'][0], spots['2'][1] - tr.height / 2 + 10, 0.4 + 0.6 * ease_back(v, 2))
        if t >= bg:
            d = ImageDraw.Draw(img)
            for k in range(40):
                ph = ((t - bg) * 0.6 + (k * 0.137) % 1) % 1
                x = (k * 97) % PW
                y = 300 + ph * 1500
                c = [(240, 80, 90), (250, 200, 60), (80, 170, 230), (120, 200, 90)][k % 4]
                d.rectangle([x - 9, y - 5, x + 9, y + 5], fill=c)
            for k in range(6):
                ang = k * math.pi / 3 + t
                sparkle(d, x1 + math.cos(ang) * 260, y1 - 250 + math.sin(ang) * 300, 26)
        P(img, HOST, 1080, 2080, t, 'happy' if t < bg else 'proud', talk=talk_frame(t) and t < bg, arm_l=140 + 8 * math.sin(t * 5), arm_r=20, scale=0.85, look_dir=-1)
        if t >= self.we('2020') - 0.03 and t < bg:
            chip_at(img, '2020', CX, 640, t, self.we('2020') - 0.03, dot=(250, 200, 60))

# 9  Plus, since the sticks look like ones, 11/11 is Pocky Day!
class P9(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (self.we('look') - 0.03, 'tick', 0.4), (self.we('ones') - 0.03, 'tick', 0.4),
                (self.we('11/11') - 0.03, 'bigpop', 0.45), (self.we('is') + 0.05, 'party', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.04, CX, 1150), (self.we('look') - 0.05, 1.15, 1.2, CX, 950), (self.we('11/11') - 0.05, 1.08, 1.12, CX, 1050)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        lk, el = self.we('look') - 0.05, self.we('11/11') - 0.05
        # four sticks fly onto the whiteboard and stand up as 1 1 / 1 1
        xs = [300, 440, 860, 1000]
        for k, x in enumerate(xs):
            s0 = lk + k * 0.18
            u = clamp01((t - s0) / 0.35)
            if t < s0:
                continue
            sx = x + (1 - ease_out(u)) * (-500 if k < 2 else 500)
            put(img, stick(520, 54, bare=0.22), sx, 760, 1.0, 90 + (1 - u) * 40)
        if t >= el:
            u = clamp01((t - el) / 0.25)
            d = ImageDraw.Draw(img)
            d.line([(700, 980 - 160 * ease_out(u)), (600, 980)], fill=(40, 70, 170), width=26)
            cal = calendar(300)
            put(img, cal, 1130, 640, 0.5 + 0.5 * ease_back(u, 2), 6)
        school_desk(img, 640, 1760, 600)
        P(img, TEEN2, 300, 2020, t, 'happy' if t < el else 'proud', arm_l=20, arm_r=150 if t >= el else 110, scale=0.9, look_dir=1)
        P(img, BOY, 1000, 2060, t, 'think' if t < el else 'happy', arm_l=150 if t >= el else 110, arm_r=150 if t >= el else 20, scale=0.85, phase=2, look_dir=-1)

# 10  So next time a friend asks you...
class P10(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (self.we('friend') - 0.03, 'pop', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1250), (self.we('friend') - 0.05, 1.0, 1.06, 560, 1300)]
    def plate(self):
        return bedroom_plate()
    def dyn(self, img, t):
        fr = self.we('friend') - 0.05
        P(img, TEEN2, 270, 2010, t, 'smile', talk=talk_frame(t) and t < fr, arm_l=20, arm_r=70, scale=0.92, look_dir=1)
        a = P(img, GIRL, 1040, 2010, t, 'think' if t >= fr else 'happy', arm_l=95 + 6 * math.sin(t * 7), arm_r=25, scale=0.95, look_dir=-1)
        put(img, snack_box(240), 1180, 1880, 1.0, -4)
        floor_shadow(img, 1180, 2015, 130, 0.3)
        u = clamp01((t - fr) / 0.5)
        L = 700 + 560 * ease_in_out(u)
        c = (560 - 60 * u, 1400 + 100 * u)
        ang = 64
        put(img, stick(int(L), int(52 + 40 * u)), c[0], c[1], 1.0, ang)
        if t >= fr + 0.3:
            hx, hy = stick_point(c, L, ang, 0.1)
            ring(img, hx, hy, 175, t, fr + 0.3)

FX_OK = {'ding', 'thud', 'sizzle', 'pop', 'boom', 'splat', 'rattle', 'riser', 'cash', 'tick', 'scratch', 'swipe', 'trombone', 'bigpop',
         'bloop', 'buzzer', 'wind', 'crack', 'rustle', 'tape', 'party', 'chime', 'squeak', 'swipe'}

# ================================================================ RULER props (generic, no logos)
RYEL = (255, 214, 72)
RBLU = (120, 200, 240)

_RU = {}
def ruler(L=1400, h=230, gap=70, ncm=15, col=RYEL, chip=0, zero_edge=False, zero_col=None, nums=True):
    """Horizontal ruler sprite. Returns (sprite, mm->x function). chip = depth (px) of chipped/worn material on the left end."""
    key = (L, h, gap, ncm, col, chip, zero_edge, zero_col, nums)
    if key in _RU:
        return _RU[key]
    g = 16 if zero_edge else gap
    ppm = (L - g - gap) / (ncm * 10.0)
    im, d = _ss(L, h + 26)
    s = SS
    # thickness (2.5D) under body
    d.rounded_rectangle([0, 22 * s, L * s, (h + 24) * s], 10 * s, fill=dk(col, 0.62))
    d.rounded_rectangle([0, 0, L * s, h * s], 10 * s, fill=col)
    d.rectangle([4 * s, h * 0.62 * s, (L - 4) * s, h * 0.68 * s], fill=lt(col, 0.35))
    d.rectangle([4 * s, h * 0.9 * s, (L - 4) * s, (h - 3) * s], fill=dk(col, 0.9))
    # margin shading on the blank ends (subtle, so the gap reads)
    ink = (35, 30, 30)
    fnt = font(int(h * 0.2 * s), FONT_BOLD)
    for mm in range(ncm * 10 + 1):
        x = (g + mm * ppm) * s
        if mm % 10 == 0:
            ln, w = h * 0.42, 5
        elif mm % 5 == 0:
            ln, w = h * 0.3, 4
        else:
            ln, w = h * 0.18, 3
        c = ink
        if mm == 0 and zero_col:
            c, w = zero_col, 9
        d.line([(x, 0), (x, ln * s)], fill=c, width=int(w * s * h / 230))
        if mm % 10 == 0 and nums:
            txt = str(mm // 10)
            tw = d.textlength(txt, font=fnt)
            d.text((x - tw / 2, h * 0.44 * s), txt, font=fnt, fill=c if mm == 0 else ink)
    out = _down(im)
    if chip > 0:
        # bite jagged chunks out of the left end
        a = out.getchannel('A')
        ad = ImageDraw.Draw(a)
        import random
        rnd = random.Random(chip * 7 + L)
        pts = [(-5, -5)]
        y = -5
        while y < h + 30:
            pts.append((chip * (0.55 + 0.6 * rnd.random()), y))
            y += 18 + rnd.random() * 26
        pts += [(chip * 0.8, h + 30), (-5, h + 30)]
        ad.polygon(pts, fill=0)
        # a few nicks on the top corner
        ad.polygon([(chip, -2), (chip + 26, -2), (chip + 8, 22)], fill=0)
        out.putalpha(a)
    f = lambda mm: g + mm * ppm
    _RU[key] = (out, f)
    return out, f

def put_ruler(img, sp, x_left, y_top, rot=0.0, shadow=True):
    """paste ruler with its top-left at (x_left, y_top) (rotation about its centre)."""
    cx, cy = x_left + sp.width / 2, y_top + sp.height / 2
    if shadow:
        shd = Image.new('RGBA', sp.size, (0, 0, 0, 0))
        shd.putalpha(sp.getchannel('A').point(lambda v: int(v * 0.3)))
        shd = shd.filter(ImageFilter.GaussianBlur(10))
        put(img, shd, cx + 18, cy + 26, 1.0, rot)
    put(img, sp, cx, cy, 1.0, rot)

def rpt(x_left, y_top, sp, rot, px, py):
    """point (px,py) in ruler-local coords -> image coords after rotation about centre."""
    cx, cy = x_left + sp.width / 2, y_top + sp.height / 2
    a = math.radians(-rot)
    dx, dy = px - sp.width / 2, py - sp.height / 2
    return cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)

_PC = {}
def pencil(L=700, th=70, col=(250, 190, 40)):
    key = (L, th, col)
    if key in _PC:
        return _PC[key]
    im, d = _ss(L, th)
    s = SS
    e = th * 0.9
    d.rounded_rectangle([0, 0, e * s, th * s], 12 * s, fill=(240, 130, 150))
    d.rectangle([e * 0.8 * s, 0, e * 1.5 * s, th * s], fill=(190, 190, 200))
    for k in range(3):
        x = (e * 0.9 + k * e * 0.2) * s
        d.line([(x, 0), (x, th * s)], fill=(140, 140, 150), width=3 * s)
    body_end = L - th * 1.6
    d.rectangle([e * 1.5 * s, 0, body_end * s, th * s], fill=col)
    d.rectangle([e * 1.5 * s, th * 0.36 * s, body_end * s, th * 0.5 * s], fill=lt(col, 0.4))
    d.rectangle([e * 1.5 * s, th * 0.78 * s, body_end * s, th * s], fill=dk(col, 0.85))
    d.polygon([(body_end * s, 0), (L * s, th * 0.5 * s), (body_end * s, th * s)], fill=(235, 200, 150))
    d.polygon([((L - th * 0.55) * s, th * 0.33 * s), (L * s, th * 0.5 * s), ((L - th * 0.55) * s, th * 0.67 * s)], fill=(60, 60, 65))
    out = _down(im)
    _PC[key] = out
    return out

def backpack(w=420, col=(90, 120, 220)):
    h = int(w * 1.25)
    im, d = _ss(w, h)
    s = SS
    d.rounded_rectangle([0.06 * w * s, 0.12 * h * s, 0.94 * w * s, h * s], int(0.22 * w * s), fill=col)
    d.rounded_rectangle([0.18 * w * s, 0.55 * h * s, 0.82 * w * s, 0.92 * h * s], int(0.1 * w * s), fill=dk(col, 0.85))
    d.line([(0.22 * w * s, 0.62 * h * s), (0.78 * w * s, 0.62 * h * s)], fill=(230, 230, 235), width=5 * s)
    d.arc([0.3 * w * s, 0.0, 0.7 * w * s, 0.3 * h * s], 180, 360, fill=dk(col, 0.6), width=int(0.05 * w * s))
    d.rounded_rectangle([0.06 * w * s, 0.12 * h * s, 0.94 * w * s, 0.3 * h * s], int(0.12 * w * s), fill=lt(col, 0.15))
    return _down(im)

def magnifier(r=230):
    im, d = _ss(r * 2 + 60, r * 3.4)
    s = SS
    c = (r + 30) * s
    d.line([(c, c), (c + r * 0.95 * s, c + r * 2.3 * s)], fill=(60, 40, 30), width=int(r * 0.28 * s))
    d.ellipse([c - (r + 24) * s, c - (r + 24) * s, c + (r + 24) * s, c + (r + 24) * s], fill=(70, 70, 80))
    return _down(im)

def lens_view(img, cx, cy, r, src_box, zoom, paste=True):
    """magnifier lens: crop src_box region of img (before lens), scale, circle-mask and paste at cx, cy"""
    x0, y0 = src_box
    side = int(2 * r / zoom)
    crop = img.crop((int(x0 - side / 2), int(y0 - side / 2), int(x0 + side / 2), int(y0 + side / 2))).resize((2 * r, 2 * r), Image.BICUBIC)
    m = Image.new('L', (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    crop.putalpha(m)
    hl = Image.new('RGBA', (2 * r, 2 * r), (0, 0, 0, 0))
    ImageDraw.Draw(hl).arc([18, 18, 2 * r - 18, 2 * r - 18], 200, 250, fill=(255, 255, 255, 170), width=14)
    crop.alpha_composite(hl)
    if paste:
        paste_at(img, crop, int(cx - r), int(cy - r))
    return crop

def check_mark(img, cx, cy, t, t0, size=120, col=(60, 190, 90)):
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 2.2)
    d = ImageDraw.Draw(img)
    r = size * u
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=col, width=10)
    d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=col, width=max(4, int(r * 0.18)), joint='curve')

def red_x(img, cx, cy, t, t0, r=200):
    if t < t0:
        return
    u = clamp01((t - t0) / 0.22)
    rr = r * ease_back(u, 2)
    d = ImageDraw.Draw(img)
    for c_, w_ in (((255, 255, 255), 54), ((230, 35, 45), 36)):
        d.line([(cx - rr, cy - rr * 0.8), (cx + rr, cy + rr * 0.8)], fill=c_, width=w_)
        d.line([(cx - rr, cy + rr * 0.8), (cx + rr, cy - rr * 0.8)], fill=c_, width=w_)

def bracket(img, x0, x1, y, t, t0, col=(60, 190, 90), h=60):
    if t < t0:
        return
    u = ease_out(clamp01((t - t0) / 0.3))
    xm = (x0 + x1) / 2
    a, b = xm - (xm - x0) * u, xm + (x1 - xm) * u
    d = ImageDraw.Draw(img)
    for c_, w_ in (((255, 255, 255), 22), (col, 12)):
        d.line([(a, y + h), (a, y), (b, y), (b, y + h)], fill=c_, width=w_, joint='curve')

def flakes(img, cx, cy, t, t0, n=10, col=RYEL, spread=220):
    if t < t0 or t > t0 + 1.3:
        return
    u = t - t0
    d = ImageDraw.Draw(img)
    for k in range(n):
        a = math.radians(190 + 160 * k / max(1, n - 1))
        v = spread * (0.6 + 0.5 * ((k * 7) % 5) / 5)
        x = cx + math.cos(a) * v * u * 1.5
        y = cy + math.sin(a) * v * u * 1.6 + 1100 * u * u
        r = 16 * (1 - u * 0.5)
        d.polygon([(x - r, y), (x, y - r * 0.7), (x + r * 0.8, y + r * 0.2), (x - r * 0.2, y + r * 0.8)], fill=dk(col, 0.85))

@cached
def desk_plate():
    """top-down desk surface with school stuff around the edges"""
    arr = wood(PW, PH, '#C8935A', '#8E5E33', seed=5, stretch=10, rings=26, contrast=0.4)
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    # notebook (lined paper) bottom right
    d.polygon([(700, 1700), (1260, 1640), (1330, 2330), (760, 2380)], fill=(250, 250, 245))
    for k in range(12):
        y = 1760 + k * 50
        d.line([(712, y + 6 - k * 0), (1270, y - 56 + 6)], fill=(150, 190, 230), width=3)
    d.line([(800, 1700), (850, 2370)], fill=(240, 130, 130), width=4)
    # sticky notes top
    d.polygon([(60, 330), (330, 300), (350, 560), (80, 590)], fill=(255, 240, 120))
    d.polygon([(980, 320), (1220, 350), (1200, 590), (960, 560)], fill=(250, 170, 200))
    # eraser + sharpener bottom left
    d.rounded_rectangle([90, 1820, 330, 1940], 18, fill=(250, 140, 160))
    d.rectangle([90, 1820, 170, 1940], fill=(90, 140, 220))
    d.rounded_rectangle([380, 2050, 520, 2150], 16, fill=(120, 200, 140))
    d.ellipse([420, 2070, 480, 2130], fill=(60, 100, 70))
    # paper clips
    for k in range(3):
        x = 420 + k * 60
        d.rounded_rectangle([x, 380, x + 34, 500], 16, outline=(170, 175, 185), width=6)
    return finish_plate(im, 0.45, 41)

@cached
def print_plate():
    """factory floor with a big printing machine"""
    im = factory_plate().copy()
    d = ImageDraw.Draw(im)
    # printing machine body
    d.rounded_rectangle([140, 640, 1160, 1060], 30, fill=(70, 110, 160), outline=(40, 60, 90), width=8)
    d.rectangle([180, 690, 600, 820], fill=(40, 45, 55))
    for k in range(5):
        d.ellipse([200 + k * 80, 860, 260 + k * 80, 920], fill=[(240, 60, 60), (250, 200, 60), (60, 190, 90), (240, 240, 240), (60, 140, 230)][k])
    d.rectangle([700, 700, 1100, 800], fill=(220, 225, 235), outline=(150, 155, 165), width=5)
    for k in range(6):
        d.rectangle([720 + k * 62, 720, 760 + k * 62, 780], fill=(120, 210, 140) if k < 4 else (240, 200, 80))
    return im

@cached
def cut_plate():
    """close-up workbench in the factory: steel table + cutting rail"""
    im = factory_plate().copy()
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1100, PW, PH], fill=(150, 156, 166))
    for x in range(0, PW, 108):
        d.line([(x, 1100), (x, PH)], fill=(135, 140, 150), width=3)
    d.rectangle([0, 1085, PW, 1110], fill=(110, 115, 125))
    # cutting rail
    d.rectangle([0, 560, PW, 640], fill=(80, 85, 95))
    d.rectangle([0, 640, PW, 660], fill=(50, 55, 62))
    for x in range(40, PW, 160):
        d.ellipse([x, 585, x + 30, 615], fill=(170, 175, 185))
    return im

def rotary_blade(r=120, ang=0.0):
    im, d = _ss(r * 2 + 20, r * 2 + 20)
    s = SS
    c = (r + 10) * s
    d.ellipse([c - r * s, c - r * s, c + r * s, c + r * s], fill=(215, 220, 228), outline=(120, 125, 135), width=6 * s)
    d.ellipse([c - r * 0.82 * s, c - r * 0.82 * s, c + r * 0.82 * s, c + r * 0.82 * s], outline=(240, 243, 248), width=4 * s)
    d.ellipse([c - r * 0.22 * s, c - r * 0.22 * s, c + r * 0.22 * s, c + r * 0.22 * s], fill=(90, 95, 105))
    for k in range(4):
        a = math.radians(ang + k * 90)
        d.line([(c + math.cos(a) * r * 0.3 * s, c + math.sin(a) * r * 0.3 * s), (c + math.cos(a) * r * 0.7 * s, c + math.sin(a) * r * 0.7 * s)], fill=(160, 165, 175), width=8 * s)
    return _down(im)

def sheet(n=4, L=1100, h=170, sp_=34, col=RBLU, progress=1.0, cuts=0.0):
    """big plastic sheet with n rulers printed; progress = how much is printed (0..1, left->right); cuts = fraction of cut lines drawn"""
    W_ = L + 120
    H_ = n * (h + sp_) + sp_
    im = Image.new('RGBA', (W_, H_ + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 20, W_, H_ + 24], 12, fill=dk(col, 0.62))
    d.rounded_rectangle([0, 0, W_, H_], 12, fill=col)
    pr = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    for k in range(n):
        r, _ = ruler(L, h, 60, 12, col, nums=True)
        r2 = r.crop((0, 0, r.width, h))
        # print only the ink: knock out body colour by drawing ruler marks on transparent
        pr.alpha_composite(r2, (60, sp_ + k * (h + sp_)))
    if progress < 1:
        m = Image.new('L', (W_, H_), 0)
        ImageDraw.Draw(m).rectangle([0, 0, int(W_ * progress), H_], fill=255)
        a = pr.getchannel('A')
        pr.putalpha(Image.fromarray(np.minimum(np.array(a), np.array(m))))
    im.alpha_composite(pr, (0, 0))
    if cuts > 0:
        for k in range(n + 1):
            y = sp_ / 2 + k * (h + sp_) - 2
            x1 = W_ * clamp01(cuts * 1.4 - k * 0.1)
            d.line([(0, y), (x1, y)], fill=(250, 250, 255), width=5)
            d.line([(0, y + 4), (x1, y + 4)], fill=(60, 70, 90), width=2)
    return im

# ================================================================ RULER scenes
def hero_ruler(img, t, x0=90, y0=850):
    sp, f = ruler(1150, 400, 150, 9)
    rot = 4 + 1.0 * math.sin(t * 2.2)
    y0 = y0 + 8 * math.sin(t * 3)
    put_ruler(img, sp, x0, y0, rot)
    gx, gy = rpt(x0, y0, sp, rot, 78, 180)
    return gx, gy

# 0  Why is there empty space before the zero on your ruler?
class R0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (wx(self, 'empty') - 0.06, 'pop', 0.45), (wx(self, 'zero') - 0.05, 'ding', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.08, 600, 1152), (wx(self, 'zero') - 0.05, 1.3, 1.4, 470, 1080)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        em = wx(self, 'empty') - 0.06
        school_desk(img, 640, 1760, 900)
        gx, gy = hero_ruler(img, t)
        ring(img, gx, gy, 170, t, -0.4)
        arrow(img, gx + 330, gy + 330, gx + 120, gy + 140, t, em)
        P(img, GIRL, 1020, 2150, t, 'think' if t < em else 'shocked', arm_l=150 + 6 * math.sin(t * 7), arm_r=25 if t < em else 150,
          scale=0.95, look_dir=-1)

# 1  It's not a mistake, and it's not wasted plastic.
class R1(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'mistake') - 0.05, 'buzzer', 0.4), (wx(self, 'wasted') - 0.05, 'buzzer', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1200), (wx(self, 'wasted') - 0.08, 1.25, 1.3, 480, 1050)]
    def plate(self):
        return hallway_plate()
    def dyn(self, img, t):
        mi, wa = wx(self, 'mistake') - 0.05, wx(self, 'wasted') - 0.05
        sp, f = ruler(1000, 240, 120, 8)
        x0, y0 = 140, 700
        put_ruler(img, sp, x0, y0, 0)
        P(img, BOY, 330, 2080, t, 'smile' if t < mi else ('nervous' if t < wa else 'shocked'), talk=talk_frame(t),
          arm_l=20, arm_r=150 + 4 * math.sin(t * 6), scale=0.92, look_dir=1)
        P(img, TEEN2, 1040, 2080, t, 'think' if t < wa else 'happy', arm_l=150 + 6 * math.sin(t * 5), arm_r=20, scale=0.9, phase=2, look_dir=-1)
        if t >= mi:
            red_x(img, x0 + 60, y0 + 120, t, mi, 110)
        if t >= wa:
            d = ImageDraw.Draw(img)
            for yy in range(int(y0 - 60), int(y0 + 300), 34):
                d.line([(x0 + 118, yy), (x0 + 118, yy + 18)], fill=(230, 35, 45), width=8)
            red_x(img, x0 + 118, y0 - 130, t, wa + 0.25, 80)

# 2  Rulers get dropped, bumped and tossed in backpacks, so the ends get chipped and worn down.
class R2(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'dropped') + 0.15, 'thud', 0.5), (wx(self, 'bumped') - 0.02, 'thud', 0.4),
                (wx(self, 'tossed') - 0.02, 'rustle', 0.45), (wx(self, 'chipped') - 0.03, 'crack', 0.5), (wx(self, 'worn') - 0.03, 'scratch', 0.35)]
    def shots(self):
        tb, ch = wx(self, 'tossed') - 0.05, wx(self, 'ends') - 0.05
        return [(0.0, 1.0, 1.05, CX, 1300), (wx(self, 'bumped') - 0.05, 1.2, 1.25, 760, 1450), (tb, 1.05, 1.1, 640, 1350),
                (ch, 1.35, 1.45, 430, 1150)]
    def plate(self):
        return hallway_plate()
    def dyn(self, img, t):
        dr, bu, to, ch = wx(self, 'dropped'), wx(self, 'bumped'), wx(self, 'tossed') - 0.05, wx(self, 'ends') - 0.05
        if t < to:
            u = clamp01((t - dr + 0.25) / 0.4)
            P(img, GIRL, 330, 2100, t, 'shocked' if t >= dr else 'happy', arm_l=20, arm_r=150 if t >= dr else 70, scale=0.95, look_dir=1)
            sp, f = ruler(860, 170, 100, 7)
            if t < bu:
                y = 1180 + 660 * u * u
                if u >= 1:
                    y = 1840 - 90 * abs(math.sin((t - dr - 0.15) * 7)) * math.exp(-(t - dr) * 2)
                put(img, sp, 760, y, 1.0, -25 * (1 - u) + 4)
            else:
                v = clamp01((t - bu) / 0.25)
                put(img, sp, 760 + 260 * ease_out(v), 1850 - 60 * math.sin(v * math.pi), 1.0, 4 + 30 * v)
                flakes(img, 1080, 1760, t, bu, 8)
        elif t < ch:
            u = t - to
            bp = backpack(560)
            sp, f = ruler(860, 170, 100, 7)
            put(img, sp, 640, 1260 + 160 * clamp01(u / 0.3), 1.0, -70)
            put(img, bp, 600 + 12 * math.sin(u * 30) * math.exp(-u * 3), 1640, 1.0, 4 * math.sin(u * 25) * math.exp(-u * 3))
            P(img, BOY, 1080, 2120, t, 'happy', arm_l=150, arm_r=20, scale=0.85, phase=1, look_dir=-1)
        else:
            chip = 50 if t < wx(self, 'worn') - 0.03 else 75
            sp, f = ruler(1250, 340, 150, 8, chip=chip)
            put_ruler(img, sp, 170, 980, 0)
            flakes(img, 220, 1140, t, wx(self, 'chipped') - 0.03, 12)
            ring(img, 250, 1150, 190, t, wx(self, 'chipped'))
            P(img, GIRL, 1080, 2150, t, 'sad', arm_l=20, arm_r=20, scale=0.85, look_dir=-1)

def edge_ruler(chip):
    return ruler(1000, 320, 0, 8, RBLU, chip=chip, zero_edge=True, zero_col=(230, 50, 60))

# 3  If the zero sat right on the edge, every chip would make your measurement wrong.
class R3(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'edge') - 0.03, 'pop', 0.4), (wx(self, 'chip') - 0.03, 'crack', 0.5),
                (wx(self, 'measurement') - 0.03, 'buzzer', 0.4)]
    def shots(self):
        return [(0.0, 1.22, 1.28, 690, 1080), (wx(self, 'chip') - 0.05, 1.5, 1.58, 520, 1000), (wx(self, 'measurement') - 0.05, 1.22, 1.26, 690, 1050)]
    def plate(self):
        return desk_plate()
    def dyn(self, img, t):
        ed, ch, wr = wx(self, 'edge') - 0.03, wx(self, 'chip') - 0.03, wx(self, 'measurement') - 0.03
        chip = 0 if t < ch else 55
        sp, f = edge_ruler(chip)
        x0, y0 = 210, 780
        put_ruler(img, sp, x0, y0, 0)
        if ed <= t < ch:
            ring(img, x0 + 70, y0 + 80, 110, t, ed)
        shift = chip * ease_out(clamp01((t - ch - 0.15) / 0.4))
        pc = pencil(700, 90)
        px = x0 + shift
        put(img, pc, px + pc.width / 2, y0 - 70)
        tipx = px + pc.width
        d = ImageDraw.Draw(img)
        d.line([(tipx, y0 - 130), (tipx, y0 + 120)], fill=(230, 50, 60) if t >= wr else (60, 60, 70), width=7)
        if t >= ch:
            flakes(img, x0 + 20, y0 + 140, t, ch, 10, RBLU)
        if t >= wr:
            red_x(img, tipx, y0 - 280, t, wr, 90)

# 4  Lose half a millimeter at the end, and your answer is off by half a millimeter.
class R4(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'half') - 0.03, 'pop', 0.4), (wx(self, 'answer') - 0.03, 'tick', 0.4),
                (wx(self, 'off') - 0.03, 'bloop', 0.4)]
    def shots(self):
        return [(0.0, 1.2, 1.26, 690, 950), (wx(self, 'answer') - 0.05, 1.22, 1.26, 690, 1000)]
    def plate(self):
        return desk_plate()
    def dyn(self, img, t):
        ha, an = wx(self, 'half') - 0.03, wx(self, 'answer') - 0.03
        sp, f = edge_ruler(55)
        x0, y0 = 210, 780
        put_ruler(img, sp, x0, y0, 0)
        pc = pencil(700, 90)
        put(img, pc, x0 + 55 + pc.width / 2, y0 - 70)
        tipx = x0 + 55 + pc.width
        d = ImageDraw.Draw(img)
        for yy in range(y0, y0 + 330, 30):
            d.line([(x0 + 4, yy), (x0 + 4, yy + 15)], fill=(230, 50, 60), width=6)
        if t >= an:
            # the reading is off by exactly the missing piece
            d.line([(tipx - 55, y0 - 130), (tipx - 55, y0 + 120)], fill=(60, 190, 90), width=7)
            d.line([(tipx, y0 - 130), (tipx, y0 + 120)], fill=(230, 50, 60), width=7)
            bracket(img, tipx - 55, tipx, y0 - 190, t, an, col=(230, 50, 60), h=50)
        if t >= ha:
            u = ease_back(clamp01((t - ha) / 0.35), 2)
            r = int(230 * u) + 1
            lx, ly = x0 + 300, y0 - 330
            if r > 20:
                lens = lens_view(img, lx, ly, r, (x0 + 40, y0 + 150), 2.0, paste=False)
                put(img, magnifier(r), lx, ly + r * 0.7 - 30, 1.0)
                paste_at(img, lens, int(lx - r), int(ly - r))

# 5  That little gap protects the zero line, so it stays perfect even when the edge doesn't.
class R5(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'gap') - 0.03, 'pop', 0.4), (wx(self, 'protects') - 0.03, 'chime', 0.35),
                (wx(self, 'perfect') - 0.03, 'ding', 0.4), (wx(self, 'edge') - 0.03, 'crack', 0.45)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1100), (wx(self, 'protects') - 0.05, 1.3, 1.38, 450, 1000), (wx(self, 'even') - 0.05, 1.1, 1.15, 560, 1100)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        ga, pr, ed = wx(self, 'gap') - 0.03, wx(self, 'protects') - 0.03, wx(self, 'edge') - 0.03
        school_desk(img, 640, 1760, 900)
        chip = 0 if t < ed else 70
        sp, f = ruler(1250, 340, 160, 8, chip=chip, zero_col=(60, 190, 90) if t >= pr else None)
        x0, y0 = 90, 820
        put_ruler(img, sp, x0, y0, 0)
        if t >= ga:
            bracket(img, x0 + 6, x0 + f(0), y0 - 70, t, ga)
        if t >= ed:
            flakes(img, x0 + 30, y0 + 160, t, ed, 12)
        check_mark(img, x0 + f(0) + 90, y0 - 150, t, wx(self, 'perfect') - 0.03, 80)
        P(img, GIRL, 1020, 2180, t, 'smile' if t < pr else 'proud', talk=talk_frame(t), arm_l=150 if t >= pr else 100, arm_r=20, scale=0.92, look_dir=-1)

# 6  And there's a second reason: rulers are printed on big sheets, then cut apart.
class R6(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'second') - 0.03, 'ding', 0.4), (wx(self, 'printed') - 0.03, 'rattle', 0.45),
                (wx(self, 'cut') - 0.03, 'scratch', 0.45)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1200), (wx(self, 'printed') - 0.05, 1.15, 1.2, CX, 1250), (wx(self, 'cut') - 0.05, 1.3, 1.35, 600, 1250)]
    def plate(self):
        return print_plate()
    def dyn(self, img, t):
        pr, cu = wx(self, 'printed') - 0.03, wx(self, 'cut') - 0.03
        prog = 0.5 + 0.5 * clamp01((t - pr) / 1.2)
        sh = sheet(4, 940, 150, 30, RBLU, progress=prog, cuts=clamp01((t - cu) / 0.6))
        cy = 1400
        put(img, sh, CX, cy)
        if t < pr + 1.3:
            rx = CX - sh.width / 2 + sh.width * prog
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([rx - 40, cy - sh.height / 2 - 40, rx + 40, cy + sh.height / 2 + 40], 30, fill=(60, 65, 75))
            d.rectangle([rx - 18, cy - sh.height / 2 - 40, rx + 18, cy + sh.height / 2 + 40], fill=(120, 125, 135))
        if t >= cu:
            bx = CX - sh.width / 2 + sh.width * clamp01((t - cu) / 0.6)
            for k in range(5):
                y = cy - sh.height / 2 + 15 + k * 180 - 12
                put(img, rotary_blade(50, t * 900), bx, y)
        P(img, FW1, 130, 2250, t, 'happy', talk=talk_frame(t) and t < pr, arm_l=20, arm_r=120 + 8 * math.sin(t * 5), scale=0.75, look_dir=1)
        P(img, FW2, 1170, 2250, t, 'think' if t < cu else 'happy', arm_l=130, arm_r=20, scale=0.75, phase=2, look_dir=-1)

# 7  Cutting exactly on the zero line is really hard, so factories leave a safety margin.
class R7(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'exactly') - 0.03, 'scratch', 0.4), (wx(self, 'hard') - 0.03, 'buzzer', 0.4),
                (wx(self, 'safety') - 0.03, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1152), (wx(self, 'line') - 0.05, 1.3, 1.36, 420, 1050), (wx(self, 'factories') - 0.05, 1.05, 1.1, CX, 1152)]
    def plate(self):
        return cut_plate()
    def dyn(self, img, t):
        ha, fa, sa = wx(self, 'hard') - 0.03, wx(self, 'factories') - 0.05, wx(self, 'safety') - 0.03
        sp, f = ruler(1250, 320, 160, 8, RBLU)
        x0, y0 = 140, 900
        put_ruler(img, sp, x0, y0, 0)
        zx = x0 + f(0)
        d = ImageDraw.Draw(img)
        if t < fa:
            wob = 26 * math.sin(t * 13) + 14 * math.sin(t * 29)
            bx = zx + wob
            d.line([(bx, 660), (bx, y0 + 340)], fill=(230, 50, 60) if t >= ha else (255, 255, 255), width=7)
            put(img, rotary_blade(110, t * 600), bx, y0 - 130)
            if t >= ha:
                red_x(img, zx + 300, y0 - 160, t, ha, 80)
        else:
            cx_ = x0 + 14
            d.line([(cx_, 660), (cx_, y0 + 340)], fill=(60, 190, 90), width=8)
            put(img, rotary_blade(110, t * 600), cx_ + 4 * math.sin(t * 8), y0 - 130)
            bracket(img, cx_, zx, y0 + 370, t, sa, h=-50)
            check_mark(img, (cx_ + zx) / 2, y0 + 500, t, sa + 0.15, 70)
        P(img, FW1, 1040, 2280, t, 'nervous' if t < fa else 'proud', arm_l=150 if t >= sa else 110, arm_r=20, scale=0.85, look_dir=-1)

# 8  So always start measuring at the line, not the edge.
class R8(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'line') - 0.03, 'ding', 0.45), (wx(self, 'not') - 0.03, 'pop', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1100), (wx(self, 'line') - 0.05, 1.3, 1.36, 470, 950)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        li, no = wx(self, 'line') - 0.03, wx(self, 'not') - 0.03
        school_desk(img, 640, 1760, 900)
        sp, f = ruler(1250, 320, 160, 8)
        x0, y0 = 60, 860
        put_ruler(img, sp, x0, y0, 0)
        zx = x0 + f(0)
        pc = pencil(700, 84, (90, 150, 230))
        slide = 160 * (1 - ease_out(clamp01(t / 0.9)))
        put(img, pc, zx + pc.width / 2 + slide, y0 - 70)
        d = ImageDraw.Draw(img)
        if t >= li:
            d.line([(zx, y0 - 150), (zx, y0 + 330)], fill=(60, 190, 90), width=8)
            check_mark(img, zx, y0 - 240, t, li, 70)
        if t >= no:
            red_x(img, x0 + 20, y0 + 420, t, no, 60)
        P(img, TEACH, 1040, 2200, t, 'proud' if t >= li else 'happy', talk=talk_frame(t), arm_l=150 if t >= li else 90, arm_r=20, scale=0.92, look_dir=-1)

# 9  Now you know why there's empty space before the zero on your ruler.
class R9(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'empty') - 0.03, 'pop', 0.4), (wx(self, 'zero') - 0.03, 'chime', 0.35)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1152), (wx(self, 'empty') - 0.05, 1.0, 1.08, 600, 1152)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        em = wx(self, 'empty') - 0.03
        school_desk(img, 640, 1760, 900)
        gx, gy = hero_ruler(img, t)
        if t >= em:
            ring(img, gx, gy, 170, t, em)
        P(img, BOY, 300, 2170, t, 'happy', talk=talk_frame(t) and t < em, arm_l=20, arm_r=60, scale=0.82, look_dir=1)
        P(img, GIRL, 1020, 2150, t, 'proud' if t < em else 'think', arm_l=150 if t >= em else 30, arm_r=25, scale=0.95, phase=1.3, look_dir=-1)

FX_OK = {'ding', 'thud', 'sizzle', 'pop', 'boom', 'splat', 'rattle', 'riser', 'cash', 'tick', 'scratch', 'swipe', 'trombone', 'bigpop',
         'bloop', 'buzzer', 'wind', 'crack', 'rustle', 'tape', 'party', 'chime', 'squeak', 'swipe'}


# ================================================================ PLASTIC CHAIR (generic monobloc stand-in)
CWHITE = (246, 246, 242)
CGREEN = (70, 170, 110)
CRED = (225, 70, 70)
CBLUE = (70, 130, 220)

_CH = {}
def chair(w=900, col=CWHITE, hole=True):
    """front 3/4 monobloc chair. returns sprite; hole centre at (0.5w, 0.69h_unit) where unit = w (sprite h = 1.3w)"""
    key = (w, col, hole)
    if key in _CH:
        return _CH[key]
    h = int(w * 1.3)
    im, d = _ss(w, h)
    X = lambda u: u * w * SS
    Y = lambda v: v * w * SS
    side, deep, hi = dk(col, 0.80), dk(col, 0.62), lt(col, 0.5)
    ol = dk(col, 0.55)
    # back legs (behind)
    for a, b in (((0.22, 0.60), (0.15, 1.17)), ((0.78, 0.60), (0.85, 1.17))):
        d.polygon([(X(a[0] - 0.035), Y(a[1])), (X(a[0] + 0.035), Y(a[1])), (X(b[0] + 0.025), Y(b[1])), (X(b[0] - 0.025), Y(b[1]))], fill=deep)
    # backrest
    d.rounded_rectangle([X(0.14), Y(0.02), X(0.86), Y(0.62)], radius=int(X(0.12)), fill=col, outline=ol, width=SS * 4)
    d.rounded_rectangle([X(0.17), Y(0.05), X(0.83), Y(0.12)], radius=int(X(0.04)), fill=hi)
    for k in range(3):
        y0 = 0.17 + k * 0.1
        d.rounded_rectangle([X(0.26), Y(y0), X(0.74), Y(y0 + 0.055)], radius=int(X(0.025)), fill=(0, 0, 0, 0))
        d.rounded_rectangle([X(0.26), Y(y0), X(0.74), Y(y0 + 0.018)], radius=int(X(0.01)), fill=dk(col, 0.5))
    # armrests / side panels
    for sx in (-1, 1):
        cx = 0.5 + sx * 0.36
        pts = [(cx, 0.36), (0.5 + sx * 0.49, 0.58), (0.5 + sx * 0.49, 0.86), (0.5 + sx * 0.42, 0.86), (0.5 + sx * 0.42, 0.62), (cx, 0.46)]
        d.polygon([(X(p[0]), Y(p[1])) for p in pts], fill=side, outline=ol)
        d.line([(X(cx), Y(0.36)), (X(0.5 + sx * 0.49), Y(0.58))], fill=hi, width=int(X(0.022)))
    # seat
    seat = [(0.17, 0.58), (0.83, 0.58), (0.93, 0.79), (0.07, 0.79)]
    d.polygon([(X(p[0]), Y(p[1])) for p in seat], fill=col, outline=ol)
    d.polygon([(X(0.07), Y(0.79)), (X(0.93), Y(0.79)), (X(0.92), Y(0.845)), (X(0.08), Y(0.845))], fill=side, outline=ol)
    d.line([(X(0.2), Y(0.6)), (X(0.8), Y(0.6))], fill=dk(col, 0.88), width=int(X(0.01)))
    # front legs
    for a, b in (((0.11, 0.84), (0.03, 1.29)), ((0.89, 0.84), (0.97, 1.29))):
        d.polygon([(X(a[0] - 0.045), Y(a[1])), (X(a[0] + 0.045), Y(a[1])), (X(b[0] + 0.032), Y(b[1])), (X(b[0] - 0.032), Y(b[1]))], fill=side, outline=ol)
        d.line([(X(a[0] - 0.02), Y(a[1] + 0.01)), (X(b[0] - 0.015), Y(b[1] - 0.02))], fill=hi, width=int(X(0.012)))
    if hole:
        hx, hy, rx, ry = 0.5, 0.69, 0.085, 0.038
        d.ellipse([X(hx - rx), Y(hy - ry), X(hx + rx), Y(hy + ry)], fill=(0, 0, 0, 0))
        d.arc([X(hx - rx), Y(hy - ry), X(hx + rx), Y(hy + ry)], 180, 360, fill=dk(col, 0.5), width=int(X(0.016)))
        d.arc([X(hx - rx), Y(hy - ry), X(hx + rx), Y(hy + ry)], 0, 180, fill=hi, width=int(X(0.006)))
    out = _down(im)
    _CH[key] = out
    return out

def chair_hole(cx, cy, w):
    """plate position of the hole for a chair put() at (cx, cy) with width w"""
    h = w * 1.3
    return cx, cy - h / 2 + 0.69 * w

def put_chair(img, cx, floor_y, w=900, col=CWHITE, hole=True, shadow=True, rot=0.0):
    sp = chair(w, col, hole)
    if shadow:
        floor_shadow(img, cx, floor_y + 10, w * 0.75, 0.3)
    cy = floor_y - sp.height / 2
    put(img, sp, cx, cy, 1.0, rot)
    return chair_hole(cx, cy, w)

def chair_stack(img, cx, floor_y, w, n, col=CWHITE, step=0.085, drop=None, t=0.0):
    """n chairs stacked; drop=(t0) animates the top one landing"""
    hx = hy = 0
    for k in range(n):
        y = floor_y - k * step * w
        if drop is not None and k == n - 1:
            u = clamp01((t - drop) / 0.3)
            y -= 400 * (1 - ease_out(u))
        hx, hy = put_chair(img, cx, y, w, col, True, shadow=(k == 0))
    return hx, hy

def seat_section(img, cx, y, w, col=CWHITE, hole=False, th=60, gap=80):
    """side cross-section of a seat shell (a shallow dish)"""
    d = ImageDraw.Draw(img)
    pts = []
    for k in range(41):
        u = -1 + 2 * k / 40
        pts.append((cx + u * w / 2, y + 90 * (1 - u * u) - 30))
    lip = [(pts[0][0] - 10, pts[0][1] + 90), pts[0]]
    lip2 = [pts[-1], (pts[-1][0] + 10, pts[-1][1] + 90)]
    segs = [pts] if not hole else [[p for p in pts if p[0] < cx - gap / 2], [p for p in pts if p[0] > cx + gap / 2]]
    for c_, ww in ((dk(col, 0.45), th + 10), (col, th)):
        for sg in segs + [lip, lip2]:
            d.line(sg, fill=c_, width=ww, joint='curve')
    for sg in segs:
        d.line([(x, yy - th * 0.3) for x, yy in sg], fill=lt(col, 0.5), width=6)
    return y + 40  # bottom of dish centre

def air_dot(img, x, y, r=22):
    d = ImageDraw.Draw(img)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 210, 255), outline=(255, 255, 255), width=4)

def suction_cup(w=320, col=(240, 80, 90)):
    im, d = _ss(w, w * 0.9)
    s = SS
    d.pieslice([0, w * 0.3 * s, w * s, w * 1.3 * s], 180, 360, fill=col + (215,), outline=dk(col, 0.6), width=5 * s)
    d.ellipse([w * 0.1 * s, w * 0.4 * s, w * 0.45 * s, w * 0.6 * s], fill=lt(col, 0.6) + (200,))
    d.rounded_rectangle([w * 0.42 * s, w * 0.05 * s, w * 0.58 * s, w * 0.36 * s], 8 * s, fill=dk(col, 0.8))
    d.ellipse([w * 0.36 * s, 0, w * 0.64 * s, w * 0.1 * s], fill=dk(col, 0.7))
    return _down(im)

def price_tag(w=300, txt='$'):
    im, d = _ss(w, w * 0.62)
    s = SS
    H_ = w * 0.62
    d.polygon([(w * 0.22 * s, 4 * s), (w * s - 4 * s, 4 * s), (w * s - 4 * s, (H_ - 4) * s), (w * 0.22 * s, (H_ - 4) * s), (4 * s, H_ / 2 * s)],
              fill=(255, 230, 90), outline=(170, 130, 30), width=5 * s)
    d.ellipse([w * 0.12 * s, (H_ / 2 - 14) * s, (w * 0.12 + 28 / w * w) * s, (H_ / 2 + 14) * s], fill=(255, 255, 255), outline=(170, 130, 30), width=3 * s)
    f = font(int(H_ * 0.7 * s))
    d.text((w * 0.62 * s, H_ / 2 * s), txt, font=f, fill=(40, 120, 60), anchor='mm')
    return _down(im)

def down_arrow(img, cx, cy, t, t0, col=(60, 190, 90), L=160):
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 2)
    yo = 18 * math.sin((t - t0) * 8)
    d = ImageDraw.Draw(img)
    for c_, ww in (((255, 255, 255), 14), (col, 0)):
        pass
    top, bot = cy - L / 2 * u + yo, cy + L / 2 * u + yo
    d.rectangle([cx - 26, top, cx + 26, bot - 50], fill=col, outline=(255, 255, 255), width=6)
    d.polygon([(cx - 70 * u, bot - 60), (cx + 70 * u, bot - 60), (cx, bot + 20)], fill=col, outline=(255, 255, 255))

def raindrops(img, t, x0=0, x1=PW, y0=0, y1=PH, n=70, seed=3, speed=2200, a=180):
    rng = np.random.RandomState(seed)
    xs = rng.uniform(x0, x1, n)
    ph = rng.uniform(0, 1, n)
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    span = y1 - y0
    for x, p in zip(xs, ph):
        y = y0 + ((p * span + t * speed) % span)
        d.line([(x - 6, y), (x, y + 46)], fill=(200, 225, 255, a), width=5)
    img.alpha_composite(ov)

def disc(w=120, col=CWHITE):
    im, d = _ss(w, w * 0.55)
    s = SS
    d.ellipse([0, w * 0.12 * s, w * s, w * 0.55 * s], fill=dk(col, 0.7))
    d.ellipse([0, 0, w * s, w * 0.43 * s], fill=col, outline=dk(col, 0.6), width=3 * s)
    return _down(im)

# ---------------------------------------------------------------- plates for the chair video
@cached
def patio_plate():
    """backyard party: sky, fence, string lights, bushes, grass, a small table"""
    im = Image.new('RGBA', (PW, PH), (150, 205, 245))
    d = ImageDraw.Draw(im)
    arr = vgrad(PW, 1300, [(0, '#78B9F0'), (1, '#C8E6FA')])
    im.paste(to_img(arr).convert('RGBA'), (0, 0))
    d = ImageDraw.Draw(im)
    for cx_, cy_, r in ((200, 220, 70), (330, 200, 90), (460, 230, 70), (950, 330, 60), (1060, 300, 85), (1170, 330, 60)):
        d.ellipse([cx_ - r, cy_ - r * 0.6, cx_ + r, cy_ + r * 0.6], fill=(250, 252, 255))
    # trees
    for tx, r in ((140, 260), (1150, 300), (650, 220)):
        d.ellipse([tx - r, 520 - r, tx + r, 520 + r * 0.8], fill=(70, 140, 80))
        d.ellipse([tx - r * 0.6, 470 - r * 0.8, tx + r * 0.5, 470 + r * 0.2], fill=(95, 165, 95))
    # fence
    d.rectangle([0, 760, PW, 1250], fill=(205, 160, 115))
    for x in range(0, PW, 92):
        d.polygon([(x + 4, 1250), (x + 4, 740), (x + 44, 700), (x + 86, 740), (x + 86, 1250)], fill=(220, 178, 130), outline=(160, 115, 75))
    d.rectangle([0, 840, PW, 880], fill=(185, 140, 95))
    d.rectangle([0, 1100, PW, 1140], fill=(185, 140, 95))
    # string lights
    pts = []
    for k in range(29):
        x = -20 + k * 48
        y = 640 + 70 * math.sin(math.pi * ((k % 14) / 14))
        pts.append((x, y))
    d.line(pts, fill=(60, 60, 60), width=4)
    for k, (x, y) in enumerate(pts[::2]):
        c_ = [(255, 220, 100), (255, 150, 170), (150, 220, 255), (180, 240, 150)][k % 4]
        d.ellipse([x - 16, y + 4, x + 16, y + 40], fill=c_, outline=(255, 255, 255))
    # bushes
    for x in range(-40, PW + 80, 170):
        d.ellipse([x, 1140, x + 230, 1330], fill=(60, 130, 70))
        d.ellipse([x + 40, 1110, x + 200, 1260], fill=(80, 155, 85))
        for k in range(3):
            d.ellipse([x + 50 + k * 50, 1170 + (k % 2) * 30, x + 72 + k * 50, 1192 + (k % 2) * 30], fill=[(250, 120, 160), (255, 220, 90), (250, 250, 250)][k])
    # grass
    d.rectangle([0, 1290, PW, PH], fill=(110, 185, 90))
    rng = np.random.RandomState(5)
    for k in range(500):
        x, y = rng.uniform(0, PW), rng.uniform(1300, PH)
        L = 10 + (y - 1300) / 50
        d.line([(x, y), (x + rng.uniform(-6, 6), y - L)], fill=(90, 165, 75) if k % 2 else (130, 200, 100), width=3)
    # patio stones
    for k in range(5):
        y = 1750 + k * 120
        for j in range(-2, 8):
            x = j * 260 + (k % 2) * 130
            d.rounded_rectangle([x, y, x + 240, y + 100], 18, fill=(200, 195, 185), outline=(160, 155, 145), width=3)
    return finish_plate(im, 0.35, 7)

@cached
def hall_plate():
    """school gym / party hall: wood floor, painted wall, bunting, stage curtain, windows"""
    im = Image.new('RGBA', (PW, PH), (235, 225, 205))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 1350], fill=(225, 220, 235))
    d.rectangle([0, 1000, PW, 1350], fill=(150, 160, 200))
    d.line([(0, 1000), (PW, 1000)], fill=(110, 120, 160), width=10)
    # stage with curtains
    d.rectangle([330, 300, 970, 1000], fill=(60, 40, 60))
    for k in range(7):
        x = 330 + k * 92
        d.rectangle([x, 300, x + 80, 1000], fill=(185, 40, 55) if k in (0, 1, 5, 6) else (70, 45, 70))
        d.line([(x + 40, 300), (x + 40, 1000)], fill=(150, 30, 45) if k in (0, 1, 5, 6) else (60, 40, 60), width=8)
    d.rectangle([300, 260, 1000, 320], fill=(150, 30, 45))
    d.rectangle([300, 1000, 1000, 1080], fill=(170, 120, 80))
    # windows
    window(d, 60, 380, 250, 760, 'city')
    window(d, 1050, 380, 1240, 760, 'city')
    # bunting
    for k in range(14):
        x = 10 + k * 95
        d.polygon([(x, 150), (x + 85, 150), (x + 42, 240)], fill=[(240, 90, 110), (90, 180, 240), (250, 210, 80), (120, 210, 130)][k % 4])
    d.line([(0, 150), (PW, 150)], fill=(90, 80, 80), width=5)
    # balloons
    for bx, by, c_ in ((90, 900, (240, 80, 120)), (170, 860, (90, 170, 240)), (1170, 880, (250, 200, 60)), (1100, 920, (130, 210, 120))):
        d.line([(bx, by + 60), (bx + 10, by + 260)], fill=(120, 120, 120), width=3)
        d.ellipse([bx - 50, by - 65, bx + 50, by + 65], fill=c_)
        d.ellipse([bx - 28, by - 45, bx - 10, by - 15], fill=lt(c_, 0.6))
    wood_floor(d, 1350, (205, 160, 105))
    # court line
    d.line([(0, 1900), (PW, 1820)], fill=(250, 250, 250), width=10)
    return finish_plate(im, 0.35, 13)

JANITOR = dict(PRESETS['worker'], hat=None, top=(80, 150, 120), hair='short')
WORKER = dict(PRESETS['worker'], skin='light', top=(240, 150, 60))

def sparkle(img, cx, cy, r, t, col=(255, 230, 90)):
    d = ImageDraw.Draw(img)
    k = 0.75 + 0.25 * math.sin(t * 9 + cx)
    rr = r * k
    d.polygon([(cx, cy - rr), (cx + rr * 0.25, cy - rr * 0.25), (cx + rr, cy), (cx + rr * 0.25, cy + rr * 0.25),
               (cx, cy + rr), (cx - rr * 0.25, cy + rr * 0.25), (cx - rr, cy), (cx - rr * 0.25, cy - rr * 0.25)], fill=col, outline=(255, 255, 255))

def panel(img, x0, y0, x1, y1, col=(232, 240, 250)):
    sh = Image.new('RGBA', (int(x1 - x0 + 80), int(y1 - y0 + 80)), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 50, sh.width - 40, sh.height - 30], 40, fill=(0, 0, 0, 90))
    paste_at(img, sh.filter(ImageFilter.GaussianBlur(16)), int(x0 - 40), int(y0 - 40))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x1, y1], 40, fill=col, outline=(255, 255, 255), width=10)
    for x in range(int(x0) + 60, int(x1), 60):
        d.line([(x, y0 + 10), (x, y1 - 10)], fill=dk(col, 0.95), width=2)
    for y in range(int(y0) + 60, int(y1), 60):
        d.line([(x0 + 10, y), (x1 - 10, y)], fill=dk(col, 0.95), width=2)

def hero_chair(img, t, cx=560, floor=1760, w=800):
    sway = 1.2 * math.sin(t * 2.0)
    return put_chair(img, cx, floor + 6 * math.sin(t * 3), w, CWHITE, True, rot=sway)

# 0  Why do plastic chairs have a hole in the middle?
class C0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (wx(self, 'hole') - 0.06, 'pop', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.08, 600, 1150), (wx(self, 'hole') - 0.05, 1.3, 1.42, 580, 1250)]
    def plate(self):
        return patio_plate()
    def dyn(self, img, t):
        ho = wx(self, 'hole') - 0.06
        hx, hy = hero_chair(img, t)
        ring(img, hx, hy, 140, t, -0.4)
        arrow(img, hx + 330, hy - 300, hx + 110, hy - 70, t, ho)
        P(img, GIRL, 1100, 2240, t, 'think' if t < ho else 'shocked', arm_l=150 + 6 * math.sin(t * 7), arm_r=25 if t < ho else 150,
          scale=0.92, look_dir=-1)

# 1  Most people think it's just for looks, but it's not.
class C1(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'looks') - 0.05, 'chime', 0.4), (wx(self, 'but') - 0.05, 'buzzer', 0.45)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1300), (wx(self, 'but') - 0.05, 1.3, 1.35, 640, 1250)]
    def plate(self):
        return living_plate()
    def dyn(self, img, t):
        lo, no = wx(self, 'looks') - 0.05, wx(self, 'but') - 0.05
        hx, hy = put_chair(img, 640, 1720, 640, CRED, True, rot=1.0 * math.sin(t * 2))
        if lo <= t < no:
            for k, (dx, dy) in enumerate(((-150, -120), (160, -90), (-40, -230), (220, 60), (-230, 40))):
                if t > lo + k * 0.08:
                    sparkle(img, hx + dx, hy + dy, 46, t)
        if t >= no:
            red_x(img, hx, hy, t, no, 120)
        P(img, TEEN2, 230, 2240, t, 'happy' if t < no else 'shocked', arm_l=20, arm_r=150 if lo <= t < no else 40, scale=0.85, look_dir=1)
        P(img, BOY, 1070, 2240, t, 'smile' if t < no else 'wink', talk=talk_frame(t), arm_l=150 if t >= no else 60, arm_r=20,
          scale=0.85, phase=1.5, look_dir=-1)

# 2  Schools, churches and party halls stack these chairs super high to save space.
class C2(Sc):
    def events(self):
        ev = [(0.04, 'swipe', 0.3)]
        for wd in ('Schools', 'churches', 'party', 'stack', 'chairs', 'super', 'high'):
            ev.append((wx(self, wd, 't1') - 0.04, 'thud', 0.25))
        return ev
    def keys(self):
        return [wx(self, wd) + 0.05 for wd in ('Schools', 'churches', 'party', 'stack', 'chairs', 'super', 'high')]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1300), (wx(self, 'stack') - 0.05, 1.05, 1.12, 560, 1200), (wx(self, 'high') - 0.1, 1.0, 1.04, 600, 1100)]
    def plate(self):
        return hall_plate()
    def dyn(self, img, t):
        ks = self.keys()
        n = 2 + sum(1 for k in ks if t >= k)
        last = max([k for k in ks if t >= k], default=None)
        chair_stack(img, 1120, 1950, 300, 9, CBLUE, step=0.13)
        chair_stack(img, 560, 1960, 440, n, CWHITE, step=0.13, drop=last, t=t)
        P(img, JANITOR, 180, 2250, t, 'happy' if n < 9 else 'proud', talk=False, arm_l=40, arm_r=150 if n < 9 else 100,
          scale=0.82, look_dir=1)

def section_scene(img, t, cx, y, top_y, hole=False, air_out=None, air_in=None, lift=0.0):
    """bottom seat at y; top seat at top_y (moving); air dots between"""
    w = 860
    seat_section(img, cx, y, w, CWHITE, hole)
    gap = y - top_y
    if air_out is not None:
        u = clamp01(air_out)
        for k in range(10):
            side = -1 if k % 2 == 0 else 1
            x0 = cx + side * (40 + (k // 2) * 70)
            x = x0 + side * u * (w / 2 + 160 - abs(x0 - cx))
            yy = y + 30 - max(8, gap * 0.5) + 8 * math.sin(k + t * 6)
            if u < 0.98:
                air_dot(img, x, yy, 16)
            else:
                air_dot(img, x, yy - 40 * (k % 3), 14)
    if air_in is not None:
        u = clamp01(air_in)
        for k in range(8):
            ph = (u * 2.2 + k / 8) % 1.0
            yy = y - 300 + ph * 380
            xx = cx + 30 * math.sin(k * 2.1) * (1 - ph)
            air_dot(img, xx, yy, 14)
            if ph > 0.75:
                sx = -1 if k % 2 else 1
                air_dot(img, xx + sx * (ph - 0.75) * 600, y + 30, 14)
    seat_section(img, cx, top_y, w, (235, 235, 230), hole)

# 3  But smooth plastic pressed together squeezes the air out from between them.
class C3(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'pressed') - 0.03, 'squeak', 0.3), (wx(self, 'squeezes') - 0.03, 'wind', 0.35),
                (wx(self, 'out') - 0.03, 'pop', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1150), (wx(self, 'squeezes') - 0.08, 1.15, 1.22, CX, 1040)]
    def plate(self):
        return hall_plate()
    def dyn(self, img, t):
        pr, sq = wx(self, 'pressed') - 0.03, wx(self, 'squeezes') - 0.03
        panel(img, 80, 560, 1216, 1360)
        y = 1080
        u = ease_in_out(clamp01((t - pr) / (sq - pr + 0.3)))
        top_y = y - 230 + 205 * u
        section_scene(img, t, CX, y, top_y, False, air_out=(t - sq) / 0.9 if t >= sq else 0.0)
        if t >= sq:
            arrow(img, CX - 300, y - 10, CX - 560, y - 10, t, sq + 0.2, col=(60, 140, 230))
            arrow(img, CX + 300, y - 10, CX + 560, y - 10, t, sq + 0.2, col=(60, 140, 230))
        else:
            arrow(img, CX, 620, CX, top_y - 60, t, pr, col=(240, 90, 60))
        P(img, BOY, 1050, 2260, t, 'think' if t < sq else 'shocked', arm_l=150 if t >= sq else 100, arm_r=20, scale=0.8, look_dir=-1)
        P(img, TEEN2, 240, 2260, t, 'smile', talk=talk_frame(t), arm_l=20, arm_r=120 + 10 * math.sin(t * 5), scale=0.8, phase=1, look_dir=1)

# 4  That makes suction, like a suction cup, and the chairs get stuck.
class C4(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'suction', 't1') - 0.05, 'squeak', 0.25), (wx(self, 'cup', 't1') - 0.05, 'pop', 0.35),
                (wx(self, 'get') - 0.05, 'buzzer', 0.25)]
    def shots(self):
        an = wx(self, 'and') - 0.05
        return [(0.0, 1.05, 1.12, 640, 1050), (an, 1.0, 1.06, CX, 1300)]
    def plate(self):
        return living_plate() if False else kitchen_plate()
    def dyn(self, img, t):
        an, st = wx(self, 'and') - 0.05, wx(self, 'stuck') - 0.03
        if t < an:
            su = wx(self, 'suction') - 0.03
            u = clamp01((t - su) / 0.3)
            sq = 1 + 0.12 * math.sin(clamp01((t - wx(self, 'cup') + 0.03) / 0.4) * math.pi)
            cp = suction_cup(520)
            sp = cp.resize((int(cp.width * sq), int(cp.height / sq)))
            put(img, sp, 640, 820 - 500 * (1 - ease_back(u, 1.8)) + (cp.height - sp.height) / 2)
            ring(img, 640, 940, 330, t, wx(self, 'cup') - 0.03, col=(60, 140, 230))
            P(img, GIRL, 1120, 2250, t, 'happy', talk=talk_frame(t), arm_l=150, arm_r=20, scale=0.85, look_dir=-1)
        else:
            u = t - an
            lift = 230 * ease_out(clamp01(u / 0.5)) + 14 * math.sin(u * 22) * (t >= st)
            floor = 1880 - lift
            chair_stack(img, 520, floor, 520, 2, CGREEN, step=0.13)
            if t >= st:
                ring(img, 520, floor - 0.13 * 520 * 0 - 520 * 0.62, 300, t, st, col=(240, 40, 50))
            P(img, BOY, 900, 2250, t, 'nervous' if t >= st else 'happy', arm_l=150 + 5 * math.sin(u * 20), arm_r=40, scale=0.92, look_dir=-1)

# 5  The hole lets air rush back in, so they pull right apart.
class C5(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'hole') - 0.03, 'pop', 0.4), (wx(self, 'rush') - 0.03, 'wind', 0.35),
                (wx(self, 'pull') - 0.03, 'squeak', 0.4), (wx(self, 'right') + 0.05, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1150), (wx(self, 'hole') + 0.1, 1.15, 1.2, CX, 1050), (wx(self, 'pull') - 0.05, 1.0, 1.04, CX, 1150)]
    def plate(self):
        return patio_plate()
    def dyn(self, img, t):
        ho, ru, pu = wx(self, 'hole') - 0.03, wx(self, 'rush') - 0.05, wx(self, 'pull') - 0.03
        panel(img, 80, 560, 1216, 1360)
        y = 1080
        lift = 260 * ease_out(clamp01((t - pu) / 0.45))
        section_scene(img, t, CX, y, y - 25 - lift, True, air_in=(t - ru) / 1.2 if t >= ru else None)
        if t < pu:
            ring(img, CX, y - 10, 90, t, ho, col=(240, 40, 50))
            arrow(img, CX, 640, CX, y - 130, t, ru, col=(60, 140, 230))
        else:
            arrow(img, CX + 340, y - 60, CX + 340, y - 330, t, pu, col=(60, 190, 90))
            check_mark(img, 1060, 700, t, pu + 0.3, 70)
        P(img, BOY, 1050, 2260, t, 'happy' if t < pu else 'proud', arm_l=150 if t >= pu else 90, arm_r=20, scale=0.8, look_dir=-1)
        P(img, GIRL, 240, 2260, t, 'think' if t < ru else 'happy', arm_l=20, arm_r=150 if t >= pu else 30, scale=0.8, phase=1, look_dir=1)

# 6  And when they're left outside in the rain, the water drains right through instead of making a puddle.
class C6(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'rain') - 0.05, 'wind', 0.45), (wx(self, 'drains') - 0.03, 'bloop', 0.45),
                (wx(self, 'through') - 0.03, 'bloop', 0.35), (wx(self, 'instead') - 0.03, 'buzzer', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.04, CX, 1300), (wx(self, 'water') - 0.05, 1.25, 1.32, 860, 1350), (wx(self, 'instead') - 0.05, 1.25, 1.32, 430, 1350)]
    def plate(self):
        im = patio_plate()
        arr = to_arr(im)
        arr = arr * np.array([0.72, 0.76, 0.86])
        return plate_img(arr)
    def dyn(self, img, t):
        ra, dr, ins = wx(self, 'rain') - 0.05, wx(self, 'drains') - 0.03, wx(self, 'instead') - 0.03
        lx, ly = put_chair(img, 400, 1900, 540, CGREEN, False)
        rx, ry = put_chair(img, 900, 1900, 540, CWHITE, True)
        d = ImageDraw.Draw(img)
        if t >= ra:
            raindrops(img, t, y0=200, y1=2300)
            pu = clamp01((t - ra) / 2.5)
            rr = 40 + 150 * pu
            d.ellipse([lx - rr, ly - rr * 0.32, lx + rr, ly + rr * 0.32], fill=(110, 170, 230), outline=(200, 230, 255), width=4)
            d.ellipse([rx - 30, ry - 10, rx + 30, ry + 10], fill=(110, 170, 230))
        if t >= dr:
            ph = (t * 3) % 1
            for k in range(4):
                yy = ry + 30 + ((ph + k / 4) % 1) * 420
                d.ellipse([rx - 14, yy - 22, rx + 14, yy + 22], fill=(120, 180, 240), outline=(220, 240, 255), width=3)
            sw = 60 + 20 * math.sin(t * 8)
            d.ellipse([rx - sw, ry + 470, rx + sw, ry + 500], fill=(110, 170, 230))
            check_mark(img, rx, ry - 330, t, dr, 70)
        if t >= ins:
            red_x(img, lx, ly - 330, t, ins, 90)
        P(img, KID1, 1170, 2280, t, 'happy' if t < ins else 'proud', arm_l=150, arm_r=20, scale=0.75, look_dir=-1)

# 7  The hole also means less plastic, so each chair is lighter and cheaper.
class C7(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'hole') - 0.03, 'pop', 0.45), (wx(self, 'less') - 0.03, 'tick', 0.4),
                (wx(self, 'lighter') - 0.03, 'squeak', 0.4), (wx(self, 'and') - 0.05, 'cash', 0.45)]
    def shots(self):
        return [(0.0, 1.1, 1.18, 560, 1250), (wx(self, 'so') - 0.05, 1.0, 1.05, CX, 1250)]
    def plate(self):
        return hall_plate()
    def dyn(self, img, t):
        ho, le, li, ch = wx(self, 'hole') - 0.03, wx(self, 'less') - 0.03, wx(self, 'lighter') - 0.03, wx(self, 'cheaper') - 0.05
        lift = 150 * ease_out(clamp01((t - li) / 0.4)) + (10 * math.sin(t * 6) if t >= li else 0)
        hx, hy = put_chair(img, 560, 1800 - lift, 660, CWHITE, t >= ho, shadow=True)
        if t >= ho:
            u = clamp01((t - ho) / 0.6)
            dx, dy = hx + 380 * ease_out(u), hy - 520 * math.sin(u * math.pi * 0.8)
            if t >= le:
                ring(img, dx, dy, 90, t, le, col=(60, 190, 90))
            put(img, disc(110), dx, dy, 1.0, t * 200 * (1 - u))
        P(img, GIRL, 1060, 2260, t, 'shocked' if t < li else 'proud', arm_l=150 if t >= li else 60, arm_r=20, scale=0.88, look_dir=-1)
        if t >= ch:
            u = ease_back(clamp01((t - ch) / 0.35), 2)
            put(img, price_tag(300), 260, 820, u + 0.001, 8 * math.sin(t * 4))
            down_arrow(img, 470, 820, t, ch + 0.1)

def conveyor(img, y, t, speed=260):
    d = ImageDraw.Draw(img)
    d.rectangle([0, y, PW, y + 60], fill=(60, 65, 75))
    d.rectangle([0, y + 60, PW, y + 90], fill=(40, 42, 48))
    off = (t * speed) % 80
    for x in range(-80, PW + 80, 80):
        d.line([(x + off, y + 8), (x + off, y + 52)], fill=(85, 90, 100), width=6)
    for x in range(60, PW, 200):
        d.rectangle([x, y + 90, x + 30, y + 330], fill=(110, 115, 125))

# 8  Factories make millions of them, so that tiny hole really adds up.
class C8(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'millions', 't1') - 0.05, 'rattle', 0.25), (wx(self, 'tiny') - 0.03, 'pop', 0.4),
                (wx(self, 'adds') - 0.03, 'cash', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1200), (wx(self, 'tiny') - 0.05, 1.05, 1.12, 380, 1350)]
    def plate(self):
        return factory_plate()
    def dyn(self, img, t):
        mi, ti = wx(self, 'millions') - 0.03, wx(self, 'tiny') - 0.03
        chair_stack(img, 1120, 1680, 260, 7, CRED, step=0.13)
        chair_stack(img, 900, 1640, 240, 6, CBLUE, step=0.13)
        cy = 1520
        conveyor(img, cy, t, 300 if t < mi else 520)
        sp = 300 if t < mi else 520
        cols = [CWHITE, CGREEN, CRED, CBLUE]
        for k in range(6):
            x = -200 + ((k * 300 + t * sp) % 1800)
            put_chair(img, x, cy + 8, 260, cols[k % 4], True, shadow=False)
        # bin of cut-out discs growing
        d = ImageDraw.Draw(img)
        bx, by = 330, 2050
        g = clamp01((t - ti) / max(0.5, self.dur - ti - 0.2)) if t >= ti else 0
        rng = np.random.RandomState(2)
        nd = int(8 + 50 * g)
        for k in range(nd):
            a = rng.uniform(-1, 1)
            hgt = 40 + 220 * g
            px = bx + a * 230 * (1 - 0.3 * rng.uniform())
            py = by - 10 - rng.uniform(0, 1) * hgt * (1 - abs(a) ** 2)
            put(img, disc(64, cols[k % 4]), px, py)
        d.polygon([(bx - 270, by - 40), (bx + 270, by - 40), (bx + 230, by + 170), (bx - 230, by + 170)], fill=(120, 130, 145), outline=(80, 85, 95))
        d.rectangle([bx - 270, by - 60, bx + 270, by - 30], fill=(150, 160, 175))
        if t >= ti:
            ring(img, bx, by - 120, 300, t, ti, col=(60, 190, 90))
        P(img, WORKER, 1020, 2280, t, 'happy' if t < ti else 'proud', talk=talk_frame(t) and t < ti, arm_l=150 if t >= ti else 70, arm_r=20,
          scale=0.82, look_dir=-1)

# 9  That's why plastic chairs have a hole in the middle.
class C9(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'hole') - 0.05, 'pop', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.06, 600, 1150), (wx(self, 'hole') - 0.05, 1.25, 1.35, 580, 1250)]
    def plate(self):
        return patio_plate()
    def dyn(self, img, t):
        ho = wx(self, 'hole') - 0.05
        hx, hy = hero_chair(img, t)
        if t >= ho:
            ring(img, hx, hy, 150, t, ho)
        P(img, BOY, 1120, 2260, t, 'proud' if t < ho else 'happy', talk=talk_frame(t) and t < ho, arm_l=150 if t < ho else 40, arm_r=20,
          scale=0.85, look_dir=-1)



# ================================================================ McFLURRY SPOON props (generic stand-ins, no logos)
SPW = (248, 248, 250)      # spoon plastic
SPW_D = (200, 202, 210)
CUPC = (252, 252, 252)
SWIRL1 = (70, 130, 220)
SWIRL2 = (150, 90, 210)
ICE = (255, 252, 244)
COOK = (55, 40, 35)
STEEL = (190, 196, 205)
STEEL_D = (130, 136, 148)

_SPN = {}
def spoon_sp(L=1000, spin=1.0, col=SPW, black=False):
    """Vertical spoon: hollow square-tube handle on TOP (opening visible), bowl at the BOTTOM.
    spin: -1..1 scales the bowl width (fake 3D rotation)."""
    key = (int(L), round(spin, 2), col, black)
    if key in _SPN:
        return _SPN[key]
    if black:
        col = (45, 45, 50)
    hw = L * 0.075
    w = L * 0.30
    h = L * 1.04
    im, d = _ss(w, h)
    s = SS
    cx = w / 2 * s
    top = L * 0.04 * s
    hb = top + L * 0.70 * s                       # handle bottom
    edge = dk(col, 0.82)
    # bowl
    bw = L * 0.11 * max(0.12, abs(spin))
    bh = L * 0.30
    by0 = hb - L * 0.04 * s
    d.ellipse([cx - bw * s, by0, cx + bw * s, by0 + bh * s], fill=col, outline=edge, width=int(4 * s))
    if abs(spin) > 0.3:
        d.ellipse([cx - bw * 0.6 * s, by0 + bh * 0.18 * s, cx + bw * 0.6 * s, by0 + bh * 0.8 * s], fill=dk(col, 0.93))
    # neck
    d.polygon([(cx - hw * 0.5 * s, hb - 10 * s), (cx + hw * 0.5 * s, hb - 10 * s), (cx + hw * 0.32 * s, by0 + 30 * s), (cx - hw * 0.32 * s, by0 + 30 * s)], fill=col)
    # handle (square tube)
    d.rectangle([cx - hw / 2 * s, top, cx + hw / 2 * s, hb], fill=col, outline=edge, width=int(4 * s))
    d.rectangle([cx - hw / 2 * s, top, cx - hw * 0.28 * s, hb], fill=dk(col, 0.9))
    d.line([(cx + hw * 0.22 * s, top + 20 * s), (cx + hw * 0.22 * s, hb - 20 * s)], fill=lt(col, 0.8), width=int(5 * s))
    # opening at the top (seen slightly from above)
    oh = hw * 0.42
    d.polygon([(cx - hw / 2 * s, top), (cx, top - oh * s), (cx + hw / 2 * s, top), (cx, top + oh * s)], fill=lt(col, 0.4), outline=edge)
    ih = 0.62
    d.polygon([(cx - hw / 2 * ih * s, top), (cx, top - oh * ih * s), (cx + hw / 2 * ih * s, top), (cx, top + oh * ih * s)], fill=(40, 40, 50))
    out = _down(im)
    _SPN[key] = out
    return out

def spoon_hole_off(L):
    """offset of the opening from the sprite centre (unrotated)."""
    h = int(L * 1.04)
    return 0.0, L * 0.04 - h / 2

def put_spoon(img, hx, hy, L, ang=0.0, spin=1.0, black=False, alpha=1.0):
    """Place spoon so the top opening sits at (hx, hy). ang: degrees, rotates CCW (positive = bowl swings right)."""
    sp = spoon_sp(L, spin, black=black)
    ox, oy = spoon_hole_off(L)
    th = math.radians(ang)
    rx = ox * math.cos(th) + oy * math.sin(th)
    ry = -ox * math.sin(th) + oy * math.cos(th)
    put(img, sp, hx - rx, hy - ry, 1.0, ang, alpha)

def spoon_point(hx, hy, L, ang, frac):
    """point along the spoon axis, frac 0 = opening, 1 = bowl tip."""
    th = math.radians(ang)
    dist = L * frac
    return hx + dist * math.sin(th), hy + dist * math.cos(th)

_CUP = {}
def cup_parts(w=420, mix=1.0, ph=0.0, black_spoon=False):
    """returns (mound sprite, body sprite, h_mound) for a generic swirl cup; mix 0 = toppings on top, 1 = mixed in."""
    key = (int(w), round(mix, 2), round(ph % (2 * math.pi), 1))
    if key in _CUP:
        return _CUP[key]
    s = SS
    hb = w * 1.05
    hm = w * 0.42
    # mound
    m, dm = _ss(w * 1.1, hm + 20)
    mw = w * 1.1 * s
    dm.ellipse([w * 0.05 * s, hm * 0.15 * s, mw - w * 0.05 * s, (hm + 20) * s + hm * 0.6 * s], fill=ICE, outline=(225, 215, 200), width=int(3 * s))
    dm.ellipse([w * 0.25 * s, 0, mw - w * 0.25 * s, hm * 0.9 * s], fill=ICE)
    rng = np.random.RandomState(4)
    for k in range(26):
        a = rng.uniform(0, 2 * math.pi) + ph * (0.3 + 0.7 * mix)
        rr = rng.uniform(0.05, 0.42) * w * (0.4 + 0.6 * mix)
        x = mw / 2 + math.cos(a) * rr * s
        y = (hm * 0.55 + math.sin(a) * rr * 0.28 + (1 - mix) * -hm * 0.2) * s
        r = rng.uniform(8, 16) * s * w / 420
        dm.rectangle([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=COOK if k % 3 else (240, 235, 225))
    for k in range(5):
        x = mw * (0.25 + 0.12 * k)
        dm.arc([x - 50 * s, hm * 0.25 * s, x + 50 * s, hm * 0.9 * s], 200, 330, fill=(240, 232, 215), width=int(5 * s))
    mound = _down(m)
    # body (tapered cup)
    b, db = _ss(w, hb)
    W_ = w * s
    pts = [(0, 0), (W_, 0), (W_ * 0.86, hb * s), (W_ * 0.14, hb * s)]
    db.polygon(pts, fill=CUPC)
    # generic swirl stripes
    for k in range(3):
        y0 = hb * (0.28 + 0.2 * k) * s
        pts2 = []
        for j in range(21):
            u = j / 20
            x = W_ * (0.02 + 0.96 * u)
            y = y0 + math.sin(u * 2 * math.pi + k) * 26 * s
            pts2.append((x, y))
        db.line(pts2, fill=SWIRL1 if k % 2 == 0 else SWIRL2, width=int(w * 0.07 * s))
    db.rectangle([0, 0, W_, hb * 0.07 * s], fill=(235, 235, 240))
    db.line([(W_ * 0.12, hb * 0.1 * s), (W_ * 0.22, hb * 0.92 * s)], fill=(255, 255, 255), width=int(14 * s))
    db.polygon(pts, outline=(170, 170, 180))
    # mask to cup shape
    mask = Image.new('L', b.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    b.putalpha(mask)
    body = _down(b)
    _CUP[key] = (mound, body, hm)
    return _CUP[key]

def put_cup(img, cx, top_y, w=420, mix=1.0, ph=0.0, spoon=None, shadow=True):
    """Cup whose rim is at top_y. spoon = dict(hx, hy, L, ang, spin, black) drawn between mound and body."""
    mound, body, hm = cup_parts(w, mix, ph)
    if shadow:
        floor_shadow(img, cx, top_y + body.height + 10, w * 0.6, 0.3)
    paste_at(img, mound, int(cx - mound.width / 2), int(top_y - hm * 0.9))
    if spoon:
        put_spoon(img, spoon['hx'], spoon['hy'], spoon['L'], spoon.get('ang', 0), spoon.get('spin', 1.0), spoon.get('black', False))
    paste_at(img, body, int(cx - body.width / 2), int(top_y))

def cup_with_spoon(img, cx, top_y, w, L, ang, t=0.0, mix=1.0, black=False, shadow=True):
    """spoon stuck in the cup; bowl buried ~0.25 L below the rim. returns opening position."""
    # bowl tip ~ at rim + 0.3 w; opening = tip - L*0.98 along axis
    th = math.radians(ang)
    tip = (cx + math.sin(th) * w * 0.05, top_y + w * 0.32)
    hx, hy = tip[0] - math.sin(th) * L * 0.98, tip[1] - math.cos(th) * L * 0.98
    put_cup(img, cx, top_y, w, mix, 0.0, dict(hx=hx, hy=hy, L=L, ang=ang, spin=1.0, black=black), shadow)
    return hx, hy

def machine(img, cx, top, h=900, spindle=True, steel_only=False):
    """generic blender/mixer machine: tall stainless body on the LEFT of cx, arm over cx with a spindle coming down.
    returns spindle peg bottom (x, y)."""
    d = ImageDraw.Draw(img)
    bx0, bx1 = cx - 520, cx - 160
    # body
    floor_shadow(img, (bx0 + bx1) / 2, top + h + 10, 300, 0.35)
    d.rounded_rectangle([bx0, top, bx1, top + h], 30, fill=STEEL, outline=STEEL_D, width=6)
    for k in range(6):
        x = bx0 + 40 + k * 55
        d.line([(x, top + 40), (x, top + h - 40)], fill=lt(STEEL, 0.25), width=6)
    d.rounded_rectangle([bx0 + 50, top + 80, bx1 - 50, top + 260], 20, fill=(60, 70, 85), outline=STEEL_D, width=6)
    for k in range(3):
        d.ellipse([bx0 + 80 + k * 75, top + 140, bx0 + 130 + k * 75, top + 190], fill=[(90, 220, 120), (250, 200, 60), (240, 80, 80)][k])
    # arm
    d.rounded_rectangle([bx0 + 40, top + 300, cx + 140, top + 420], 36, fill=STEEL, outline=STEEL_D, width=6)
    d.rounded_rectangle([cx - 90, top + 300, cx + 90, top + 470], 30, fill=lt(STEEL, 0.15), outline=STEEL_D, width=6)
    # drip tray / platform
    d.rounded_rectangle([bx0 + 20, top + h - 150, cx + 220, top + h - 80], 20, fill=STEEL_D, outline=dk(STEEL_D, 0.8), width=5)
    peg = (cx, top + 590)
    if spindle:
        d.rectangle([cx - 14, top + 470, cx + 14, top + 560], fill=(150, 156, 168), outline=(100, 105, 115), width=3)
        d.rectangle([cx - 24, top + 540, cx + 24, top + 595], fill=(120, 126, 138), outline=(80, 85, 95), width=3)
    return peg

def metal_mixer(L=520):
    """reusable metal spindle (the 2023 replacement)."""
    w = L * 0.3
    im, d = _ss(w, L)
    s = SS
    cx = w / 2 * s
    d.rectangle([cx - 14 * s, 0, cx + 14 * s, L * 0.75 * s], fill=STEEL, outline=STEEL_D, width=int(3 * s))
    d.line([(cx - 4 * s, 10 * s), (cx - 4 * s, L * 0.72 * s)], fill=(250, 250, 255), width=int(4 * s))
    for k in range(2):
        y = L * (0.78 + 0.1 * k) * s
        d.polygon([(cx - w * 0.45 * s, y), (cx + w * 0.45 * s, y - 25 * s), (cx + w * 0.45 * s, y + 10 * s), (cx - w * 0.45 * s, y + 35 * s)],
                  fill=lt(STEEL, 0.2), outline=STEEL_D)
    return _down(im)

def speed_lines(img, cx, cy, r, t, n=8, col=(255, 255, 255)):
    d = ImageDraw.Draw(img)
    for k in range(n):
        a = k / n * 2 * math.pi + t * 9
        x0, y0 = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.35
        x1, y1 = cx + math.cos(a + 0.5) * r, cy + math.sin(a + 0.5) * r * 0.35
        d.line([(x0, y0), (x1, y1)], fill=col, width=8)

def coupon(w=420):
    """phone screen with a FREE coupon (generic)."""
    h = int(w * 1.9)
    im, d = _ss(w, h)
    s = SS
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], int(w * 0.14) * s, fill=(35, 35, 45))
    d.rounded_rectangle([w * 0.05 * s, w * 0.05 * s, w * 0.95 * s, (h - w * 0.05) * s], int(w * 0.11) * s, fill=(255, 245, 225))
    d.rounded_rectangle([w * 0.12 * s, h * 0.12 * s, w * 0.88 * s, h * 0.62 * s], 24 * s, fill=(255, 255, 255), outline=(240, 90, 80), width=int(6 * s))
    f = font(int(w * 0.2 * s))
    tx = 'FREE'
    d.text((w / 2 * s - f.getlength(tx) / 2, h * 0.15 * s), tx, font=f, fill=(230, 50, 60))
    # tiny cup icon
    cxp, cyp, cw = w / 2 * s, h * 0.45 * s, w * 0.22 * s
    d.ellipse([cxp - cw * 0.6, cyp - cw * 0.55, cxp + cw * 0.6, cyp + cw * 0.05], fill=ICE, outline=(200, 190, 180))
    d.polygon([(cxp - cw * 0.6, cyp - cw * 0.2), (cxp + cw * 0.6, cyp - cw * 0.2), (cxp + cw * 0.45, cyp + cw * 0.9), (cxp - cw * 0.45, cyp + cw * 0.9)], fill=(250, 250, 250), outline=(200, 200, 210))
    d.line([(cxp - cw * 0.55, cyp + cw * 0.3), (cxp + cw * 0.55, cyp + cw * 0.3)], fill=SWIRL1, width=int(10 * s))
    # barcode
    for k in range(26):
        x = w * (0.18 + k * 0.024) * s
        d.rectangle([x, h * 0.7 * s, x + (6 if k % 3 else 3) * s, h * 0.84 * s], fill=(30, 30, 35))
    return _down(im)

def recycle_leaf(img, cx, cy, r, t, t0):
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 2)
    rr = r * u
    d = ImageDraw.Draw(img)
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(90, 190, 110), outline=(255, 255, 255), width=10)
    d.polygon([(cx - rr * 0.45, cy + rr * 0.35), (cx + rr * 0.1, cy - rr * 0.55), (cx + rr * 0.5, cy - rr * 0.5), (cx + rr * 0.35, cy + rr * 0.1)], fill=(255, 255, 255))
    d.line([(cx - rr * 0.45, cy + rr * 0.35), (cx + rr * 0.3, cy - rr * 0.35)], fill=(90, 190, 110), width=max(2, int(rr * 0.08)))

def no_plastic(img, cx, cy, r, t, t0):
    """bag-of-plastic-forks icon crossed out = less plastic"""
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 2)
    rr = r * u
    d = ImageDraw.Draw(img)
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 255, 255), outline=(230, 40, 50), width=max(4, int(rr * 0.12)))
    for k in range(3):
        x = cx + (k - 1) * rr * 0.3
        d.rounded_rectangle([x - rr * 0.07, cy - rr * 0.55, x + rr * 0.07, cy + rr * 0.55], int(rr * 0.05) + 1, fill=(200, 205, 215))
    d.line([(cx - rr * 0.7, cy - rr * 0.7), (cx + rr * 0.7, cy + rr * 0.7)], fill=(230, 40, 50), width=max(4, int(rr * 0.14)))

# ---------------------------------------------------------------- plates for the McFlurry video
def menu_board(d, x0, y0, x1, y1, seed=0):
    d.rounded_rectangle([x0, y0, x1, y1], 18, fill=(40, 40, 50), outline=(20, 20, 25), width=8)
    rng = np.random.RandomState(seed)
    cw = (x1 - x0) / 2
    for k in range(4):
        cx_ = x0 + cw * (0.5 + (k % 2))
        cy_ = y0 + (y1 - y0) * (0.3 + 0.45 * (k // 2))
        kind = (k + seed) % 4
        if kind == 0:   # burger
            d.ellipse([cx_ - 60, cy_ - 50, cx_ + 60, cy_ + 5], fill=(230, 160, 70))
            d.rectangle([cx_ - 64, cy_ - 2, cx_ + 64, cy_ + 14], fill=(110, 190, 80))
            d.rectangle([cx_ - 62, cy_ + 12, cx_ + 62, cy_ + 34], fill=(120, 70, 45))
            d.rounded_rectangle([cx_ - 60, cy_ + 32, cx_ + 60, cy_ + 54], 10, fill=(230, 160, 70))
        elif kind == 1:  # fries
            for j in range(6):
                d.rectangle([cx_ - 45 + j * 16, cy_ - 60 + (j % 2) * 12, cx_ - 33 + j * 16, cy_], fill=(250, 210, 80))
            d.polygon([(cx_ - 55, cy_ - 10), (cx_ + 55, cy_ - 10), (cx_ + 42, cy_ + 55), (cx_ - 42, cy_ + 55)], fill=(220, 60, 60))
        elif kind == 2:  # drink
            d.polygon([(cx_ - 45, cy_ - 45), (cx_ + 45, cy_ - 45), (cx_ + 35, cy_ + 55), (cx_ - 35, cy_ + 55)], fill=(240, 240, 245))
            d.rectangle([cx_ - 50, cy_ - 55, cx_ + 50, cy_ - 42], fill=(200, 200, 210))
            d.line([(cx_ + 10, cy_ - 55), (cx_ + 25, cy_ - 95)], fill=(230, 70, 70), width=8)
        else:            # cone
            d.polygon([(cx_ - 32, cy_), (cx_ + 32, cy_), (cx_, cy_ + 70)], fill=(220, 170, 100))
            d.ellipse([cx_ - 40, cy_ - 55, cx_ + 40, cy_ + 10], fill=(255, 250, 240))
        d.rounded_rectangle([cx_ - 50, cy_ + 72, cx_ + 50, cy_ + 86], 6, fill=(250, 200, 70))

@cached
def ff_front_plate():
    """fast-food counter, customer side: menu boards, tile wall, counter, register, checker floor."""
    im = Image.new('RGBA', (PW, PH), (245, 235, 220))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 900], fill=(250, 180, 70))
    d.rectangle([0, 0, PW, 110], fill=(225, 80, 60))
    for x in range(0, PW, 60):
        d.line([(x, 0), (x, 110)], fill=(205, 65, 50), width=4)
    menu_board(d, 40, 600, 420, 1000, 0)
    menu_board(d, 460, 600, 840, 1000, 1)
    menu_board(d, 880, 600, 1260, 1000, 2)
    # pendant lamps
    for x in (200, 650, 1100):
        d.line([(x, 110), (x, 300)], fill=(60, 60, 60), width=4)
        d.polygon([(x - 70, 360), (x + 70, 360), (x + 35, 290), (x - 35, 290)], fill=(230, 70, 60))
        d.ellipse([x - 26, 345, x + 26, 380], fill=(255, 240, 180))
    # tile wall
    for y in range(1000, 1500, 60):
        for x in range(-(y // 60 % 2) * 40, PW, 80):
            d.rectangle([x + 2, y + 2, x + 78, y + 58], fill=(250, 248, 242), outline=(215, 205, 195), width=2)
    # kitchen pass window behind counter with shelves + cups
    d.rectangle([520, 1080, 1220, 1440], fill=(205, 210, 218), outline=(160, 165, 175), width=8)
    for k in range(6):
        put_cup(im, 600 + k * 115, 1200, 90, shadow=False)
    d = ImageDraw.Draw(im)
    d.rectangle([520, 1290, 1220, 1305], fill=(150, 155, 165))
    # counter
    d.rectangle([-20, 1500, PW + 20, 1560], fill=(70, 70, 80))
    d.rectangle([-20, 1560, PW + 20, 1900], fill=(225, 80, 60))
    for x in range(0, PW, 108):
        d.rectangle([x + 8, 1600, x + 100, 1860], fill=(240, 105, 80))
    # register + napkins + straws
    d.rounded_rectangle([90, 1330, 330, 1500], 16, fill=(60, 65, 75))
    d.rounded_rectangle([120, 1350, 300, 1430], 10, fill=(130, 220, 170))
    d.rectangle([380, 1400, 470, 1500], fill=(245, 245, 245), outline=(190, 190, 195), width=4)
    # checker floor
    for r in range(8):
        y0 = 1900 + r * 60
        for c in range(-2, 24):
            if (r + c) % 2 == 0:
                d.rectangle([c * 70, y0, c * 70 + 70, y0 + 60], fill=(40, 40, 45))
            else:
                d.rectangle([c * 70, y0, c * 70 + 70, y0 + 60], fill=(240, 240, 235))
    return finish_plate(im, 0.33, 21)

@cached
def ff_kitchen_plate():
    """fast-food back kitchen: stainless wall, shelves with cups, order tickets, red tile floor."""
    im = Image.new('RGBA', (PW, PH), (200, 205, 212))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 216):
        d.rectangle([x, 0, x + 214, 1500], fill=(205 + (x // 216 % 2) * 8, 210 + (x // 216 % 2) * 8, 218))
        for y in range(60, 1500, 300):
            d.ellipse([x + 14, y, x + 24, y + 10], fill=(150, 155, 165))
            d.ellipse([x + 190, y, x + 200, y + 10], fill=(150, 155, 165))
    # ticket rail
    d.rectangle([60, 330, 1240, 350], fill=(150, 155, 165))
    for k in range(9):
        x = 90 + k * 128
        d.rectangle([x, 350, x + 100, 520 + (k % 3) * 20], fill=(255, 255, 250), outline=(200, 200, 200))
        for j in range(5):
            d.line([(x + 12, 380 + j * 24), (x + 88 - (j % 2) * 25, 380 + j * 24)], fill=(130, 130, 140), width=5)
    # shelves with cup stacks + toppings bins
    for y in (700, 960):
        d.rectangle([40, y, 1260, y + 22], fill=(150, 155, 165))
    for k in range(7):
        x = 90 + k * 170
        for j in range(4):
            d.polygon([(x - 45, 700 - 40 - j * 18), (x + 45, 700 - 40 - j * 18), (x + 38, 700 - j * 18), (x - 38, 700 - j * 18)],
                      fill=(250, 250, 250), outline=(190, 190, 200))
            d.line([(x - 42, 700 - 25 - j * 18), (x + 42, 700 - 25 - j * 18)], fill=SWIRL1 if j % 2 else SWIRL2, width=5)
    for k, c in enumerate([(60, 40, 35), (240, 200, 60), (230, 90, 140), (120, 70, 40), (250, 250, 250), (90, 170, 230)]):
        x = 80 + k * 200
        d.rounded_rectangle([x, 860, x + 160, 960], 12, fill=(230, 232, 238), outline=(150, 155, 165), width=4)
        rng = np.random.RandomState(k)
        for j in range(18):
            px, py = x + rng.uniform(15, 145), 870 + rng.uniform(5, 40)
            d.ellipse([px - 9, py - 7, px + 9, py + 7], fill=c)
    # back counter
    d.rectangle([0, 1380, PW, 1440], fill=(170, 175, 185))
    d.rectangle([0, 1440, PW, 1560], fill=(150, 156, 166))
    # red tile floor
    d.rectangle([0, 1560, PW, PH], fill=(190, 70, 60))
    for k in range(-10, 12):
        xb = CX + k * 140
        d.line([(CX + (xb - CX) * 0.5, 1560), (CX + (xb - CX) * 2.0, PH)], fill=(160, 55, 48), width=4)
    y, gap = 1560, 40
    while y < PH:
        d.line([(0, y), (PW, y)], fill=(160, 55, 48), width=4)
        gap *= 1.3
        y += gap
    return finish_plate(im, 0.35, 23)

@cached
def booth_plate():
    """restaurant dining room: big windows to the street, red booths, tables."""
    im = Image.new('RGBA', (PW, PH), (245, 235, 220))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 1500], fill=(250, 225, 170))
    # windows with street
    for x0 in (40, 680):
        d.rectangle([x0, 180, x0 + 580, 980], fill=(150, 205, 240), outline=(80, 80, 90), width=18)
        d.rectangle([x0 + 9, 640, x0 + 571, 980], fill=(150, 150, 160))
        for k in range(3):
            bx = x0 + 40 + k * 180
            d.rectangle([bx, 420 - k * 40, bx + 140, 640], fill=[(230, 150, 120), (200, 190, 230), (160, 210, 170)][k])
            for j in range(3):
                d.rectangle([bx + 20, 450 - k * 40 + j * 60, bx + 50, 490 - k * 40 + j * 60], fill=(255, 250, 220))
                d.rectangle([bx + 85, 450 - k * 40 + j * 60, bx + 115, 490 - k * 40 + j * 60], fill=(255, 250, 220))
        d.line([(x0 + 290, 180), (x0 + 290, 980)], fill=(80, 80, 90), width=12)
    # wall art strip
    d.rectangle([0, 1000, PW, 1060], fill=(225, 80, 60))
    # booths
    for x0 in (-60, 700):
        d.rounded_rectangle([x0, 1060, x0 + 640, 1500], 50, fill=(200, 50, 50), outline=(150, 35, 35), width=8)
        for k in range(4):
            d.line([(x0 + 80 + k * 160, 1090), (x0 + 80 + k * 160, 1470)], fill=(170, 40, 40), width=6)
    # floor
    for r in range(14):
        y0 = 1500 + r * 60
        for c in range(-2, 24):
            d.rectangle([c * 70, y0, c * 70 + 70, y0 + 60], fill=(40, 40, 45) if (r + c) % 2 == 0 else (240, 240, 235))
    return finish_plate(im, 0.33, 25)

@cached
def sink_plate():
    """kitchen dish area: stainless wall, big sink, dish rack, sprayer."""
    im = Image.new('RGBA', (PW, PH), (205, 210, 218))
    d = ImageDraw.Draw(im)
    for y in range(0, 1400, 70):
        for x in range(-(y // 70 % 2) * 50, PW, 100):
            d.rectangle([x + 2, y + 2, x + 98, y + 68], fill=(235, 240, 245), outline=(195, 200, 210), width=2)
    # shelf with stacked trays
    d.rectangle([60, 420, 1240, 440], fill=(150, 155, 165))
    for k in range(5):
        x = 100 + k * 230
        for j in range(5):
            d.rounded_rectangle([x, 410 - j * 16, x + 180, 420 - j * 16], 4, fill=[(220, 80, 70), (250, 190, 70)][j % 2])
    # sprayer hose
    d.line([(980, 440), (980, 900)], fill=(120, 125, 135), width=16)
    d.arc([880, 820, 1080, 1100], 270, 90, fill=(60, 60, 70), width=12)
    # sink counter
    d.rectangle([0, 1250, PW, 1600], fill=(180, 186, 196))
    d.rounded_rectangle([120, 1280, 1180, 1560], 30, fill=(140, 146, 156), outline=(110, 115, 125), width=8)
    d.rectangle([0, 1600, PW, PH], fill=(150, 156, 166))
    for x in range(0, PW, 216):
        d.line([(x, 1600), (x, PH)], fill=(130, 136, 146), width=5)
    return finish_plate(im, 0.35, 27)

CREW = dict(PRESETS['boy'], skin='medium', hair='short', hair_color=(30, 25, 20), top=(225, 70, 60), bottom=(50, 50, 60), hat='cap', hat_color=(250, 195, 60))
CREW2 = dict(PRESETS['girl'], skin='light', hair='ponytail', hair_color=(150, 95, 50), top=(225, 70, 60), bottom=(50, 50, 60))


# ================================================================ McFLURRY scenes
def hero_cup(img, t, cx=540, top=1560, w=580, L=820, ang=-14):
    sway = ang + 1.5 * math.sin(t * 2.2)
    return cup_with_spoon(img, cx, top + 5 * math.sin(t * 3), w, L, sway)

# 0  Why was the McFlurry spoon hollow?
class M0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (wx(self, 'spoon') - 0.06, 'pop', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.08, 600, 1150), (wx(self, 'spoon') - 0.05, 1.15, 1.25, 620, 1180)]
    def plate(self):
        return ff_front_plate()
    def dyn(self, img, t):
        ho = wx(self, 'hollow') - 0.06
        hx, hy = hero_cup(img, t)
        ring(img, hx, hy, 105, t, -0.4)
        arrow(img, hx + 330, hy + 260, hx + 90, hy + 60, t, -0.2 if t < ho else ho)
        P(img, GIRL, 1060, 2090, t, 'think' if t < ho else 'shocked', arm_l=150 + 6 * math.sin(t * 7), arm_r=25 if t < ho else 150,
          scale=1.0, look_dir=-1)

# 1  No, it wasn't a broken straw.
class M1(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'wasn\'t') - 0.05, 'squeak', 0.4), (wx(self, 'broken') - 0.05, 'buzzer', 0.45)]
    def shots(self):
        return [(0.0, 1.05, 1.1, 640, 1150), (wx(self, 'broken') - 0.05, 1.25, 1.3, 640, 1050)]
    def plate(self):
        return booth_plate()
    def dyn(self, img, t):
        so = wx(self, 'straw') - 0.05
        a = P(img, BFF, 640, 1990, t, 'nervous' if t < so else 'shocked', arm_l=60, arm_r=60, scale=1.0, bob=0.4)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([150, 1720, 1150, 1790], 20, fill=(250, 250, 250), outline=(200, 200, 205), width=5)
        d.rectangle([610, 1790, 670, 2304], fill=(150, 150, 160))
        hx, hy = a['head']
        mx, my = hx + 6, hy + 75
        L, cw, ang = 430, 260, -6
        th = math.radians(ang)
        tipx, tipy = mx + math.sin(th) * L * 0.98, my + math.cos(th) * L * 0.98
        top = tipy - cw * 0.32
        put_cup(img, tipx, top, cw, 1.0, 0.0, dict(hx=mx, hy=my, L=L, ang=ang), shadow=False)
        d = ImageDraw.Draw(img)
        for sx in (-1, 1):
            d.ellipse([tipx + sx * cw * 0.45 - 40, top + 120, tipx + sx * cw * 0.45 + 40, top + 200], fill=(246, 208, 178))
        if t < so:
            for k in range(3):
                ph = (t * 1.6 + k / 3) % 1
                r = 14 + 6 * k
                d.ellipse([hx + 160 + ph * 60 - r, hy - 60 - ph * 160 - r, hx + 160 + ph * 60 + r, hy - 60 - ph * 160 + r], outline=(80, 80, 90), width=5)
        red_x(img, mx, my + 150, t, so, 200)

# 2  Look at the top of the handle: there was a square hole.
class M2(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'handle') - 0.05, 'tick', 0.35), (wx(self, 'square') - 0.06, 'pop', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1150), (wx(self, 'there') - 0.05, 1.12, 1.18, 700, 1000)]
    def plate(self):
        return ff_kitchen_plate()
    def dyn(self, img, t):
        sq = wx(self, 'square') - 0.06
        # giant handle close-up, tilted so we look into the opening
        L = 2300
        hx, hy = 700, 820 - 20 * ease_out(clamp01(t / 0.6))
        put_spoon(img, hx, hy, L, -8 + 1.0 * math.sin(t * 2))
        if t >= sq:
            ring(img, hx, hy, 190, t, sq)
            arrow(img, hx - 420, hy + 380, hx - 150, hy + 110, t, sq + 0.15)
        a = P(img, SCI, 240, 2090, t, 'think' if t < sq else 'shocked', arm_l=20, arm_r=150 if t >= sq else 60, scale=1.0,
              look_dir=1, phase=1.0)

SCI = dict(PRESETS['scientist'])

# 3  That hole clipped right onto the McFlurry machine.
class M3(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'clipped') + 0.1, 'crack', 0.45), (wx(self, 'onto') - 0.05, 'ding', 0.3)]
    def shots(self):
        return [(0.0, 1.05, 1.1, 760, 1150), (wx(self, 'right') - 0.05, 1.35, 1.42, 860, 900)]
    def plate(self):
        return ff_kitchen_plate()
    def dyn(self, img, t):
        cl = wx(self, 'clipped') + 0.1
        peg = machine(img, 860, 300, 900)
        L = 620
        u = ease_out(clamp01((t - 0.0) / max(0.1, cl)))
        hy = peg[1] + 260 * (1 - u)
        put_spoon(img, peg[0], hy, L, 0)
        a = P(img, CREW, 300, 2090, t, 'think' if t < cl else 'happy', arm_l=30, arm_r=120 if t < cl else 150, scale=1.0, look_dir=1)
        if t >= cl:
            ring(img, peg[0], peg[1], 90, t, cl, col=(60, 190, 90))
            sparkle(img, peg[0] + 110, peg[1] - 60, 40, t)

# 4  Workers snapped the spoon onto a spinning mixer, and the spoon itself stirred in the toppings.
class M4(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'snapped') + 0.05, 'crack', 0.4), (wx(self, 'spinning') - 0.05, 'riser', 0.3),
                (wx(self, 'stirred') - 0.05, 'rattle', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.05, 760, 1150), (wx(self, 'spinning') - 0.05, 1.12, 1.18, 860, 1050),
                (wx(self, 'and') - 0.05, 1.4, 1.5, 860, 1150)]
    def plate(self):
        return ff_kitchen_plate()
    def dyn(self, img, t):
        sp = wx(self, 'spinning') - 0.05
        st = wx(self, 'and') - 0.05
        peg = machine(img, 860, 300, 900)
        L = 620
        on = t >= sp
        spin = math.cos(t * 30) if on else 1.0
        # cup rises under the spoon
        cup_top = peg[1] + L * 0.72 + 220 * (1 - ease_out(clamp01((t - 0.2) / 0.8)))
        mix = clamp01((t - st) / 2.0)
        mound, body, hm = cup_parts(360, mix, t * 12 if on else 0.0)
        paste_at(img, mound, int(peg[0] - mound.width / 2), int(cup_top - hm * 0.9))
        put_spoon(img, peg[0], peg[1], L, 0, spin)
        paste_at(img, body, int(peg[0] - body.width / 2), int(cup_top))
        if on:
            speed_lines(img, peg[0], cup_top - 20, 230, t)
            speed_lines(img, peg[0], peg[1] + 120, 70, t + 0.3, n=4)
        a = P(img, CREW, 300, 2090, t, 'happy' if t < st else 'proud', talk=talk_frame(t) and t < sp, arm_l=30, arm_r=110,
              scale=1.0, look_dir=1)

# 5  Then they popped it off and handed it to you, right in the cup.
class M5(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'popped') - 0.03, 'pop', 0.5), (wx(self, 'handed') - 0.05, 'swipe', 0.35),
                (wx(self, 'right') - 0.05, 'chime', 0.35)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1350), (wx(self, 'handed') - 0.05, 1.12, 1.18, 700, 1350)]
    def plate(self):
        return ff_front_plate()
    def dyn(self, img, t):
        po = wx(self, 'popped') - 0.03
        ha = wx(self, 'handed') - 0.05
        # worker behind the counter (drawn before counter overlay)
        u = ease_in_out(clamp01((t - ha) / 0.7))
        a = P(img, CREW, 330, 1850, t, 'happy', talk=talk_frame(t) and t < ha + 0.8, arm_l=20, arm_r=80 + 30 * u, scale=0.95, look_dir=1)
        d = ImageDraw.Draw(img)
        d.rectangle([-20, 1500, PW + 20, 1560], fill=(70, 70, 80))
        d.rectangle([-20, 1560, PW + 20, 1900], fill=(225, 80, 60))
        for x in range(0, PW, 108):
            d.rectangle([x + 8, 1600, x + 100, 1860], fill=(240, 105, 80))
        cx = 560 + 300 * u
        top = 1330 - 60 * math.sin(math.pi * u)
        hy = top - 300 if t >= po else top - 300 - 40 * (1 - clamp01((t - 0.0) / 0.3))
        cup_with_spoon(img, cx, top, 300, 560, -10 + 6 * u, mix=1.0)
        if po <= t < po + 0.5:
            hearts = False
            sparkle(img, cx - 60, top - 520, 50, t)
        P(img, TEEN2, 1090, 2090, t, 'smile' if t < ha else 'happy', arm_l=40 + 110 * u, arm_r=20, scale=1.0, look_dir=-1)

# 6  So there was no blade to wash: your spoon was the blade.
class M6(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'blade') - 0.05, 'splat', 0.3), (wx(self, 'wash') + 0.15, 'buzzer', 0.35),
                (wx(self, 'spoon') - 0.05, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1250), (wx(self, 'your') - 0.05, 1.15, 1.22, 700, 1150)]
    def plate(self):
        return sink_plate()
    def dyn(self, img, t):
        bo = wx(self, 'blade') - 0.05
        wo = wx(self, 'wash') + 0.15
        yo = wx(self, 'your') - 0.05
        if t < yo:
            # a metal blade in the sink with suds
            mm = metal_mixer(820)
            put(img, mm, 600, 1050, 1.0, 20 * math.sin(t * 3))
            d = ImageDraw.Draw(img)
            for k in range(12):
                x = 220 + k * 80
                y = 1330 + 20 * math.sin(t * 4 + k)
                d.ellipse([x - 40, y - 30, x + 40, y + 30], fill=(250, 252, 255), outline=(200, 215, 230), width=4)
            red_x(img, 600, 1050, t, wo, 240)
            P(img, CREW2, 1060, 2090, t, 'nervous', arm_l=150, arm_r=20, scale=1.0, look_dir=-1)
        else:
            u = ease_back(clamp01((t - yo) / 0.35), 1.6)
            L = 900
            put_spoon(img, 640, 700 + 60 * (1 - u), L, -15 * (1 - u) + 4 * math.sin(t * 3))
            check_mark(img, 900, 900, t, yo + 0.25, 110)
            sparkle(img, 450, 1000, 50, t)
            sparkle(img, 860, 1350, 40, t + 0.5)
            P(img, CREW2, 1060, 2090, t, 'happy', arm_l=150, arm_r=150, scale=1.0, look_dir=-1)

# 7  And so many people tried sipping through it that McDonald's gave away free McFlurries in 2021 to anyone who thought it was a straw.
class M7(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'sipping') - 0.05, 'squeak', 0.35), (wx(self, 'through') + 0.05, 'squeak', 0.3),
                (wx(self, 'gave') - 0.05, 'swipe', 0.35), (wx(self, 'free') - 0.04, 'cash', 0.45), (wx(self, '2021') - 0.05, 'pop', 0.4),
                (wx(self, 'anyone') - 0.05, 'party', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1300), (wx(self, 'gave') - 0.05, 1.08, 1.14, CX, 1200),
                (wx(self, 'anyone') - 0.05, 1.0, 1.05, CX, 1250)]
    def plate(self):
        return booth_plate()
    def dyn(self, img, t):
        go = wx(self, 'gave') - 0.05
        fo = wx(self, 'free') - 0.04
        yo = wx(self, '2021') - 0.05
        an = wx(self, 'anyone') - 0.05
        happy = t >= fo
        looks = [(TEEN2, 230), (BFF, 650), (GRAN, 1070)]
        for k, (lk, x) in enumerate(looks):
            if k == 2 and t < 0.5:
                pass
            sc = 0.78
            a = P(img, lk, x, 1960, t, 'nervous' if not happy else ('happy' if k != 1 else 'shocked'), arm_l=150, arm_r=150 if not happy else 30,
                  scale=sc, phase=k * 1.3, bob=0.6)
            hx, hy = a['head']
            if not happy:
                put_cup(img, hx + 20, hy + 420, 220, 1.0, 0.0, dict(hx=hx - 5, hy=hy + 60, L=470, ang=-6), shadow=False)
            else:
                put_cup(img, a['hand_l'][0] + 10, a['hand_l'][1] - 120, 220, 1.0, 0.0, dict(hx=a['hand_l'][0] - 60, hy=a['hand_l'][1] - 330, L=420, ang=-12), shadow=False)
        if t >= go:
            u = ease_back(clamp01((t - go) / 0.4), 1.8)
            put(img, coupon(360), 650, 700 + 200 * (1 - u), 0.6 + 0.4 * u, 4 * math.sin(t * 3))
        if t >= yo:
            u = ease_back(clamp01((t - yo) / 0.3), 2)
            put(img, calendar(320, 'MAY 2021', '4'), 1010, 650, 0.5 + 0.5 * u, -6)
        if t >= an:
            hearts_burst(img, 650, 700, t, an, n=9, spread=460, r=40)

GRAN = dict(PRESETS['grandma'])

# 8  Then in 2023, McDonald's in the U.S. swapped it for a metal mixer that's cleaned after every McFlurry, to cut plastic.
class M8(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, '2023') - 0.05, 'pop', 0.4), (wx(self, 'swapped') - 0.05, 'swipe', 0.4),
                (wx(self, 'metal') - 0.05, 'ding', 0.4), (wx(self, 'cleaned') - 0.05, 'rustle', 0.4), (wx(self, 'cut') - 0.05, 'chime', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.05, 760, 1150), (wx(self, 'swapped') - 0.05, 1.15, 1.2, 860, 950),
                (wx(self, 'cleaned') - 0.05, 1.05, 1.1, 650, 1150), (wx(self, 'cut') - 0.05, 1.05, 1.1, 800, 1150)]
    def plate(self):
        return ff_kitchen_plate()
    def dyn(self, img, t):
        yo = wx(self, '2023') - 0.05
        so = wx(self, 'swapped') - 0.05
        mo = wx(self, 'metal') - 0.05
        co = wx(self, 'cleaned') - 0.05
        cu = wx(self, 'cut') - 0.05
        peg = machine(img, 860, 300, 900)
        if t < so + 0.5:
            u = ease_in_out(clamp01((t - so) / 0.5))
            put_spoon(img, peg[0] + 500 * u, peg[1] - 200 * u * u, 620, -50 * u)
        mixer_in = ease_out(clamp01((t - mo) / 0.4))
        if t >= mo:
            if t < co:
                mm = metal_mixer(420)
                put(img, mm, peg[0], peg[1] + 210 - 120 * (1 - mixer_in), 1.0, 0)
        a = P(img, CREW2, 300, 2090, t, 'happy' if t < co else 'proud', talk=talk_frame(t) and t < so, arm_l=30,
              arm_r=110 if t < co else 140, scale=1.0, look_dir=1)
        if t >= co:
            # mixer held + being wiped clean
            mm = metal_mixer(600)
            hx, hy = a['hand_r']
            put(img, mm, hx + 60, hy - 200, 1.0, 10 * math.sin(t * 6))
            for k in range(3):
                sparkle(img, hx + 40 + (k - 1) * 90, hy - 220 + (k % 2) * 140, 34, t + k)
            d = ImageDraw.Draw(img)
            wy = hy - 200 + 120 * math.sin(t * 10)
            d.rounded_rectangle([hx - 20, wy - 40, hx + 110, wy + 40], 18, fill=(110, 190, 240), outline=(70, 140, 200), width=5)
        if t >= yo:
            u = ease_back(clamp01((t - yo) / 0.3), 2)
            put(img, calendar(300, 'OCT 2023', '24'), 1100, 720, 0.5 + 0.5 * u, 5)
        if t >= cu:
            no_plastic(img, 1120, 1250, 120, t, cu)

# 9  So that weird hollow spoon you remember was the mixer the whole time.
class M9(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'hollow') - 0.05, 'pop', 0.4), (wx(self, 'mixer') - 0.05, 'riser', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.06, 640, 1180), (wx(self, 'mixer') - 0.05, 1.15, 1.25, 700, 1150)]
    def plate(self):
        return ff_front_plate()
    def dyn(self, img, t):
        ho = wx(self, 'hollow') - 0.05
        mi = wx(self, 'mixer') - 0.05
        if t < mi:
            hx, hy = hero_cup(img, t)
            if t >= ho:
                ring(img, hx, hy, 105, t, ho)
        else:
            # flash back: spoon spinning on the mixer
            L = 900
            spin = math.cos(t * 30)
            mound, body, hm = cup_parts(520, 1.0, t * 12)
            top = 1500
            paste_at(img, mound, int(560 - mound.width / 2), int(top - hm * 0.9))
            put_spoon(img, 560, top - L * 0.68, L, 0, spin)
            paste_at(img, body, int(560 - body.width / 2), int(top))
            speed_lines(img, 560, top - 20, 320, t)
            d = ImageDraw.Draw(img)
            d.rectangle([540, 0, 580, top - L * 0.68 + 10], fill=STEEL, outline=STEEL_D, width=4)
            ring(img, 560, top - L * 0.68, 100, t, mi, col=(60, 190, 90))
        P(img, GIRL, 1060, 2090, t, 'shocked' if t >= mi else 'think', arm_l=150, arm_r=25 if t < mi else 150, scale=1.0, look_dir=-1)



# ================================================================ TAKIS video (2026-12-02): props + plates
FUEGO = (196, 52, 38)
FUEGO_D = (130, 25, 20)
FUEGO_HI = (240, 112, 72)
TAQ = (214, 150, 70)
TAQ_D = (160, 100, 40)
TAQ_HI = (245, 200, 120)
MEAT = (120, 62, 40)
PURPLE = (112, 48, 160)

_TUBE = {}
def tube_sp(L=900, th=None, base=FUEGO, dark=FUEGO_D, hi=FUEGO_HI, dust=True, filling=None, seed=3):
    """Rolled tortilla chip / taquito, lying horizontally, spiral end on the right."""
    th = th or int(L * 0.26)
    key = (L, th, base, dust, filling, seed)
    if key in _TUBE:
        return _TUBE[key]
    rng = np.random.RandomState(seed)
    pad = int(th * 0.35)
    w, h = L + pad * 2, th + pad * 2
    s = SS
    # body mask with rough edges
    m = Image.new('L', (w * s, h * s), 0)
    md = ImageDraw.Draw(m)
    top, bot = [], []
    n = 26
    for k in range(n + 1):
        x = pad + L * 0.04 + (L * 0.92) * k / n
        top.append((x * s, (pad + rng.uniform(-0.03, 0.03) * th) * s))
        bot.append((x * s, (pad + th + rng.uniform(-0.03, 0.03) * th) * s))
    lx = pad + L * 0.04
    rx = pad + L * 0.96
    left = [((lx - th * 0.22 * math.sin(math.pi * j / 10)) * s, (pad + th * j / 10) * s) for j in range(11)]
    pts = top + [((rx) * s, (pad + th) * s)] + bot[::-1] + left[::-1]
    md.polygon(top + [(rx * s, (pad + th * 0.5) * s)] + bot[::-1] + left[::-1], fill=255)
    md.ellipse([(rx - th * 0.26) * s, pad * s, (rx + th * 0.26) * s, (pad + th) * s], fill=255)
    # shading gradient across thickness
    yy = (np.arange(h * s) / s - pad) / th
    shade = np.clip(1.05 - 0.55 * (yy - 0.28) ** 2 * 3.2, 0.45, 1.15)
    rgb = np.zeros((h * s, w * s, 3), np.float32)
    for c in range(3):
        rgb[..., c] = (base[c] * shade)[:, None]
    hib = np.exp(-((yy - 0.22) / 0.07) ** 2)[:, None]
    for c in range(3):
        rgb[..., c] = rgb[..., c] * (1 - 0.45 * hib) + hi[c] * 0.45 * hib
    rgb = np.clip(rgb, 0, 255)
    im = Image.fromarray(np.dstack([rgb, np.array(m)]).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    # tortilla bumps / seasoning dust
    for k in range(int(L * 0.18)):
        x = rng.uniform(lx + 10, rx - 20)
        y = pad + rng.uniform(0.1, 0.9) * th
        r = rng.uniform(2, 6 if dust else 7)
        col = (dark if rng.rand() < 0.6 else (250, 190, 90)) if dust else (lt(base, 0.25) if rng.rand() < 0.5 else dk(base, 0.85))
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=col)
    # roll seam running along the length
    seam = [((lx + (rx - lx) * k / 20) * s, (pad + th * (0.70 + 0.02 * math.sin(k))) * s) for k in range(21)]
    d.line(seam, fill=dk(base, 0.62), width=int(5 * s))
    d.line([(x, y - 3 * s) for x, y in seam], fill=lt(base, 0.25), width=int(2 * s))
    # spiral end cap
    ex, ey, erx, ery = rx * s, (pad + th / 2) * s, th * 0.26 * s, th * 0.5 * s
    d.ellipse([ex - erx, ey - ery, ex + erx, ey + ery], fill=dk(base, 0.55), outline=dk(base, 0.45), width=int(4 * s))
    if filling:
        d.ellipse([ex - erx * 0.62, ey - ery * 0.62, ex + erx * 0.62, ey + ery * 0.62], fill=filling)
        for k in range(9):
            a = rng.uniform(0, 2 * math.pi)
            rr = rng.uniform(0.1, 0.55)
            px, py = ex + math.cos(a) * erx * rr, ey + math.sin(a) * ery * rr
            d.ellipse([px - 7 * s, py - 6 * s, px + 7 * s, py + 6 * s], fill=lt(filling, 0.25) if k % 2 else dk(filling, 0.7))
    else:
        d.ellipse([ex - erx * 0.25, ey - ery * 0.25, ex + erx * 0.25, ey + ery * 0.25], fill=(45, 15, 10) if dust else (90, 55, 25))
    spts = []
    for k in range(120):
        a = k / 119 * 2.6 * 2 * math.pi
        r = 0.25 + 0.75 * k / 119
        spts.append((ex + math.cos(a) * erx * r * 0.92, ey + math.sin(a) * ery * r * 0.92))
    d.line(spts, fill=lt(base, 0.15), width=int(9 * s), joint='curve')
    d.line(spts, fill=hi, width=int(3 * s), joint='curve')
    out = _down(im)
    # soft drop shadow
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    sh.putalpha(out.getchannel('A').point(lambda v: int(v * 0.35)))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    res = Image.new('RGBA', (out.width + 20, out.height + 30), (0, 0, 0, 0))
    res.alpha_composite(sh, (14, 24))
    res.alpha_composite(out, (0, 0))
    _TUBE[key] = res
    return res

def taki(L=900, seed=3):
    return tube_sp(L, seed=seed)

def taquito(L=900, seed=5):
    return tube_sp(L, base=TAQ, dark=TAQ_D, hi=TAQ_HI, dust=False, filling=MEAT, seed=seed)

def tube_end(cx, cy, L, ang):
    """position of the spiral end of a tube put() at (cx,cy) rotated ang degrees (PIL ccw)."""
    a = math.radians(ang)
    r = L * 0.46
    return cx + math.cos(a) * r, cy - math.sin(a) * r

_XS = {}
def xsec(r=200, base=FUEGO, filling=None, fill_k=1.0):
    key = (r, base, filling, round(fill_k, 2))
    if key in _XS:
        return _XS[key]
    w = int(r * 2.3)
    im, d = _ss(w, w)
    s = SS
    c = w * s / 2
    if filling and fill_k > 0:
        fr = r * 0.62 * fill_k * s
        d.ellipse([c - fr, c - fr, c + fr, c + fr], fill=filling)
        rng = np.random.RandomState(4)
        for k in range(int(26 * fill_k)):
            a, rr = rng.uniform(0, 6.28), rng.uniform(0, 0.85) * fr
            px, py = c + math.cos(a) * rr, c + math.sin(a) * rr
            d.ellipse([px - 9 * s, py - 7 * s, px + 9 * s, py + 7 * s], fill=lt(filling, 0.3) if k % 2 else dk(filling, 0.7))
    pts = []
    for k in range(240):
        a = k / 239 * 2.4 * 2 * math.pi
        rr = (0.45 + 0.55 * k / 239) * r * s
        if not filling:
            rr = (0.18 + 0.82 * k / 239) * r * s
        pts.append((c + math.cos(a) * rr, c + math.sin(a) * rr))
    d.line(pts, fill=dk(base, 0.5), width=int(r * 0.2 * s), joint='curve')
    d.line(pts, fill=base, width=int(r * 0.14 * s), joint='curve')
    d.line(pts, fill=lt(base, 0.35), width=int(r * 0.03 * s), joint='curve')
    _XS[key] = _down(im)
    return _XS[key]

_BAG = {}
def bag_sp(w=300, col=(220, 50, 50), label=None, chips=True, seed=1, label_col=(255, 255, 255)):
    """Generic chip bag (no logo): crimped pillow bag with a chip picture."""
    key = (w, col, label, chips, seed)
    if key in _BAG:
        return _BAG[key]
    h = int(w * 1.45)
    im, d = _ss(w, h)
    s = SS
    W_, H_ = w * s, h * s
    # crimp strips
    for yc in (0.02, 0.92):
        y0 = H_ * yc
        d.rectangle([W_ * 0.06, y0, W_ * 0.94, y0 + H_ * 0.06], fill=dk(col, 0.8))
        for k in range(18):
            x = W_ * 0.06 + (W_ * 0.88) * k / 18
            d.line([(x, y0), (x, y0 + H_ * 0.06)], fill=dk(col, 0.6), width=int(2 * s))
    body = [(W_ * 0.06, H_ * 0.08), (W_ * 0.94, H_ * 0.08), (W_ * 0.99, H_ * 0.5), (W_ * 0.94, H_ * 0.92), (W_ * 0.06, H_ * 0.92), (W_ * 0.01, H_ * 0.5)]
    d.polygon(body, fill=col)
    d.polygon([(W_ * 0.12, H_ * 0.1), (W_ * 0.3, H_ * 0.1), (W_ * 0.22, H_ * 0.9), (W_ * 0.1, H_ * 0.9)], fill=lt(col, 0.18))
    d.polygon([(W_ * 0.8, H_ * 0.1), (W_ * 0.94, H_ * 0.1), (W_ * 0.98, H_ * 0.5), (W_ * 0.94, H_ * 0.9), (W_ * 0.84, H_ * 0.9)], fill=dk(col, 0.85))
    # flame band
    d.polygon([(W_ * 0.04, H_ * 0.7), (W_ * 0.25, H_ * 0.6), (W_ * 0.45, H_ * 0.68), (W_ * 0.7, H_ * 0.58), (W_ * 0.96, H_ * 0.66),
               (W_ * 0.97, H_ * 0.9), (W_ * 0.06, H_ * 0.9)], fill=(250, 150, 40))
    d.polygon([(W_ * 0.05, H_ * 0.78), (W_ * 0.3, H_ * 0.7), (W_ * 0.5, H_ * 0.77), (W_ * 0.75, H_ * 0.68), (W_ * 0.96, H_ * 0.76),
               (W_ * 0.96, H_ * 0.9), (W_ * 0.06, H_ * 0.9)], fill=(250, 210, 60))
    if label:
        f = font(int(w * 0.2 * s))
        tw = f.getlength(label)
        if tw > W_ * 0.84:
            f = font(int(w * 0.2 * s * W_ * 0.84 / tw))
            tw = f.getlength(label)
        d.text((W_ / 2 - tw / 2, H_ * 0.16), label, font=f, fill=label_col, stroke_width=int(4 * s), stroke_fill=dk(col, 0.5))
    out = _down(im)
    if chips:
        ch = tube_sp(int(w * 0.62), seed=seed)
        for k in range(2):
            put(out, ch, w * (0.45 + 0.1 * k), h * (0.46 + 0.1 * k), 1.0, 25 - 12 * k)
    _BAG[key] = out
    return out

def chili_sp(L=300, col=(220, 30, 30)):
    im, d = _ss(L, L * 0.5)
    s = SS
    pts = []
    for k in range(21):
        u = k / 20
        x = L * (0.12 + 0.85 * u) * s
        y = L * (0.2 + 0.18 * u * u) * s
        pts.append((x, y - L * 0.11 * (1 - u) ** 0.8 * s))
    for k in range(20, -1, -1):
        u = k / 20
        x = L * (0.12 + 0.85 * u) * s
        y = L * (0.2 + 0.18 * u * u) * s
        pts.append((x, y + L * 0.11 * (1 - u) ** 0.8 * s))
    d.polygon(pts, fill=col, outline=dk(col, 0.6))
    d.line([(L * 0.2 * s, L * 0.14 * s), (L * 0.6 * s, L * 0.2 * s)], fill=lt(col, 0.5), width=int(L * 0.03 * s))
    d.polygon([(L * 0.02 * s, L * 0.12 * s), (L * 0.15 * s, L * 0.06 * s), (L * 0.16 * s, L * 0.32 * s), (L * 0.04 * s, L * 0.26 * s)], fill=(60, 150, 60))
    return _down(im)

def lime_sp(r=120):
    im, d = _ss(r * 2.2, r * 2.2)
    s = SS
    c = r * 1.1 * s
    R = r * s
    d.ellipse([c - R, c - R, c + R, c + R], fill=(70, 160, 50))
    d.ellipse([c - R * 0.88, c - R * 0.88, c + R * 0.88, c + R * 0.88], fill=(235, 245, 190))
    d.ellipse([c - R * 0.8, c - R * 0.8, c + R * 0.8, c + R * 0.8], fill=(170, 220, 90))
    for k in range(8):
        a = k * math.pi / 4
        d.line([(c, c), (c + math.cos(a) * R * 0.8, c + math.sin(a) * R * 0.8)], fill=(235, 245, 190), width=int(r * 0.07 * s))
    d.ellipse([c - R * 0.1, c - R * 0.1, c + R * 0.1, c + R * 0.1], fill=(235, 245, 190))
    return _down(im)

def flames(img, cx, cy, t, w=300, n=7):
    d = ImageDraw.Draw(img)
    for k in range(n):
        ph = (t * 1.7 + k / n) % 1
        x = cx + (k - n / 2) * w / n + 20 * math.sin(t * 6 + k)
        y = cy - ph * 260
        r = 40 * (1 - ph) + 8
        col = [(250, 90, 30), (255, 170, 40), (255, 220, 80)][k % 3]
        d.polygon([(x, y - r * 1.8), (x + r * 0.8, y), (x, y + r * 0.7), (x - r * 0.8, y)], fill=col)

def shelf_row(im, y, x0, x1, seed=0, w=150, cols=None):
    """a store shelf (board + price strip) with bags standing on it."""
    d = ImageDraw.Draw(im)
    rng = np.random.RandomState(seed)
    cols = cols or [(220, 50, 50), (60, 130, 220), (250, 190, 40), (60, 170, 90), (112, 48, 160), (240, 120, 40), (40, 180, 190)]
    x = x0
    while x < x1 - w * 0.6:
        c = cols[rng.randint(len(cols))]
        sp = bag_sp(w, c, None, True, seed=rng.randint(9))
        paste_at(im, sp, int(x), int(y - sp.height + 6))
        x += w * 0.92
    d = ImageDraw.Draw(im)
    d.rectangle([x0 - 20, y, x1 + 20, y + 26], fill=(235, 235, 240))
    d.rectangle([x0 - 20, y + 26, x1 + 20, y + 62], fill=(250, 215, 70))
    for k in range(int((x1 - x0) / 150)):
        xx = x0 + 30 + k * 150
        d.rectangle([xx, y + 32, xx + 80, y + 56], fill=(255, 255, 255))
        d.line([(xx + 10, y + 44), (xx + 60, y + 44)], fill=(60, 60, 70), width=6)

@cached
def aisle_plate():
    """convenience-store snack aisle: ceiling lights, shelves of chip bags, tiled floor."""
    im = Image.new('RGBA', (PW, PH), (235, 238, 242))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 160], fill=(215, 220, 228))
    for x in (120, 520, 920):
        d.rounded_rectangle([x, 50, x + 260, 100], 10, fill=(255, 255, 245), outline=(200, 205, 210), width=4)
    # aisle sign bar
    d.rectangle([0, 160, PW, 200], fill=(60, 130, 220))
    # shelving unit back panel
    d.rectangle([40, 230, PW - 40, 1700], fill=(205, 210, 218))
    for x in range(40, PW - 40, 70):
        for y in range(240, 1700, 70):
            d.ellipse([x + 30, y + 30, x + 38, y + 38], fill=(185, 190, 200))
    for k, y in enumerate((560, 860, 1160, 1460)):
        shelf_row(im, y, 70, PW - 70, seed=11 + k, w=150)
    d = ImageDraw.Draw(im)
    d.rectangle([20, 230, 60, 1760], fill=(150, 155, 165))
    d.rectangle([PW - 60, 230, PW - 20, 1760], fill=(150, 155, 165))
    d.rectangle([40, 1700, PW - 40, 1760], fill=(120, 125, 135))
    # floor tiles
    d.rectangle([0, 1760, PW, PH], fill=(225, 222, 215))
    for k in range(-8, 10):
        xb = CX + k * 150
        d.line([(CX + (xb - CX) * 0.6, 1760), (CX + (xb - CX) * 1.8, PH)], fill=(195, 190, 182), width=4)
    y, gap = 1760, 45
    while y < PH:
        d.line([(0, y), (PW, y)], fill=(195, 190, 182), width=4)
        gap *= 1.3
        y += gap
    return finish_plate(im, 0.33, 81)

def papel_picado(d, y, x0=0, x1=PW, n=9, seed=0):
    cols = [(240, 80, 120), (60, 170, 220), (250, 200, 50), (120, 200, 90), (170, 110, 220), (250, 130, 60)]
    d.line([(x0, y), (x1, y)], fill=(90, 70, 60), width=4)
    fw = (x1 - x0) / n
    for k in range(n):
        x = x0 + k * fw + 6
        c = cols[(k + seed) % len(cols)]
        d.polygon([(x, y), (x + fw - 12, y), (x + fw - 12, y + fw * 0.8), (x + (fw - 12) * 0.75, y + fw * 0.9),
                   (x + (fw - 12) * 0.5, y + fw * 0.8), (x + (fw - 12) * 0.25, y + fw * 0.9), (x, y + fw * 0.8)], fill=c)
        for j in range(3):
            cx_ = x + (fw - 12) * (0.25 + 0.25 * j)
            d.ellipse([cx_ - 9, y + fw * 0.3 - 9, cx_ + 9, y + fw * 0.3 + 9], fill=lt(c, 0.6))
        d.rectangle([x + (fw - 12) * 0.4, y + fw * 0.5, x + (fw - 12) * 0.6, y + fw * 0.6], fill=lt(c, 0.6))

@cached
def taqueria_plate():
    """small taqueria kitchen: warm wall, papel picado, chalk menu, clay pots, talavera counter, terracotta floor."""
    im = Image.new('RGBA', (PW, PH), (240, 170, 100))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 1500], fill=(238, 168, 96))
    rng = np.random.RandomState(7)
    for k in range(60):   # plaster texture
        x, y = rng.uniform(0, PW), rng.uniform(0, 1500)
        r = rng.uniform(20, 60)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(232, 160, 90))
    papel_picado(d, 120, n=8, seed=0)
    papel_picado(d, 360, n=8, seed=3)
    # chalk menu board
    d.rounded_rectangle([90, 600, 620, 1060], 14, fill=(50, 60, 55), outline=(120, 80, 50), width=16)
    for k in range(6):
        y = 660 + k * 64
        d.line([(130, y), (330 + (k * 37) % 120, y)], fill=(235, 235, 225), width=8)
        d.line([(480, y), (570, y)], fill=(250, 210, 90), width=8)
    # shelf with clay pots + plant
    d.rectangle([720, 900, 1240, 925], fill=(120, 80, 50))
    for k, (x, wv) in enumerate([(760, 120), (900, 150), (1070, 110)]):
        d.ellipse([x, 900 - wv * 0.9, x + wv, 905], fill=(190, 95, 55), outline=(140, 65, 35), width=5)
        d.rectangle([x + wv * 0.25, 900 - wv * 1.0, x + wv * 0.75, 900 - wv * 0.85], fill=(170, 85, 50))
    d.rectangle([1150, 760, 1210, 900], fill=(170, 85, 50))
    for k in range(6):
        a = math.radians(200 + k * 28)
        d.ellipse([1180 + math.cos(a) * 70 - 30, 740 + math.sin(a) * 60 - 18, 1180 + math.cos(a) * 70 + 30, 740 + math.sin(a) * 60 + 18], fill=(70, 150, 70))
    # window with cactus view
    d.rectangle([720, 560, 1200, 840], fill=(150, 210, 240), outline=(250, 245, 230), width=18)
    d.rectangle([729, 760, 1191, 831], fill=(230, 200, 140))
    for x in (820, 1060):
        d.rounded_rectangle([x, 640, x + 40, 790], 20, fill=(70, 150, 80))
        d.rounded_rectangle([x - 40, 690, x - 10, 740], 14, fill=(70, 150, 80))
        d.rounded_rectangle([x + 50, 670, x + 80, 720], 14, fill=(70, 150, 80))
    # talavera tile counter
    d.rectangle([0, 1440, PW, 1500], fill=(245, 240, 230))
    for x in range(0, PW, 90):
        for y in range(1500, 1800, 90):
            d.rectangle([x + 2, y + 2, x + 88, y + 88], fill=(250, 248, 240))
            d.ellipse([x + 25, y + 25, x + 65, y + 65], outline=(40, 80, 170), width=6)
            d.line([(x + 45, y + 8), (x + 45, y + 82)], fill=(40, 80, 170), width=3)
            d.line([(x + 8, y + 45), (x + 82, y + 45)], fill=(40, 80, 170), width=3)
    # terracotta floor
    d.rectangle([0, 1800, PW, PH], fill=(190, 100, 65))
    for k in range(-8, 10):
        xb = CX + k * 160
        d.line([(CX + (xb - CX) * 0.6, 1800), (CX + (xb - CX) * 1.8, PH)], fill=(160, 80, 50), width=5)
    y, gap = 1800, 50
    while y < PH:
        d.line([(0, y), (PW, y)], fill=(160, 80, 50), width=5)
        gap *= 1.3
        y += gap
    return finish_plate(im, 0.33, 83)

def cutting_board(img, cx, cy, w=900, h=360):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - w / 2 + 10, cy - h / 2 + 24, cx + w / 2 + 10, cy + h / 2 + 24], 40, fill=(90, 60, 35))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40, fill=(205, 160, 105), outline=(150, 105, 60), width=8)
    for k in range(5):
        y = cy - h / 2 + 50 + k * (h - 100) / 4
        d.line([(cx - w / 2 + 40, y), (cx + w / 2 - 40, y + 6)], fill=(190, 145, 92), width=4)

def plate_dish(img, cx, cy, w=520):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - w / 2 + 8, cy - w * 0.2 + 18, cx + w / 2 + 8, cy + w * 0.2 + 18], fill=(0, 0, 0, 60))
    d.ellipse([cx - w / 2, cy - w * 0.2, cx + w / 2, cy + w * 0.2], fill=(250, 250, 245), outline=(200, 200, 195), width=6)
    d.ellipse([cx - w * 0.36, cy - w * 0.13, cx + w * 0.36, cy + w * 0.13], outline=(60, 110, 190), width=6)

def roll_tortilla(img, cx, cy, W, u, fry=0.0):
    """tortilla seen from above at an angle, with a filling stripe, rolling from the near edge (u 0..1)."""
    H = W * 0.42
    th_full = W * 0.2
    col = tuple(int(a + (b - a) * fry) for a, b in zip((240, 215, 160), TAQ))
    roll_y = cy + H / 2 - (H * 0.95) * ease_in_out(u)
    # flat part (clipped above the roll)
    flat = Image.new('RGBA', img.size, (0, 0, 0, 0))
    fd = ImageDraw.Draw(flat)
    fd.ellipse([cx - W / 2, cy - H / 2, cx + W / 2, cy + H / 2], fill=(240, 215, 160), outline=(200, 170, 110), width=6)
    rng = np.random.RandomState(2)
    for k in range(40):
        a, rr = rng.uniform(0, 6.28), math.sqrt(rng.uniform(0, 1))
        px, py = cx + math.cos(a) * W / 2 * rr * 0.9, cy + math.sin(a) * H / 2 * rr * 0.9
        fd.ellipse([px - 9, py - 6, px + 9, py + 6], fill=(215, 175, 110))
    # filling stripe near the near edge
    fy = cy + H * 0.18
    fd.rounded_rectangle([cx - W * 0.38, fy - 30, cx + W * 0.38, fy + 30], 28, fill=MEAT)
    for k in range(16):
        px = cx - W * 0.35 + k * W * 0.7 / 15
        fd.ellipse([px - 14, fy - 18 + (k % 3) * 10, px + 14, fy + 2 + (k % 3) * 10], fill=lt(MEAT, 0.25))
    mask = Image.new('L', img.size, 0)
    ImageDraw.Draw(mask).rectangle([0, 0, img.size[0], int(roll_y)], fill=255)
    flat.putalpha(Image.fromarray(np.minimum(np.array(flat.getchannel('A')), np.array(mask))))
    img.alpha_composite(flat)
    if u > 0.02:
        th = th_full * (0.35 + 0.65 * ease_out(u))
        L = W * (0.95 - 0.05 * u)
        sp = tube_sp(int(L), int(th), base=col, dark=dk(col, 0.7), hi=lt(col, 0.4), dust=False, filling=MEAT, seed=6)
        put(img, sp, cx, roll_y - th * 0.3, 1.0, 0)

def frying_pan(img, cx, cy, w=700, t=0.0, on=True):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx + w * 0.42, cy - 26, cx + w * 1.0, cy + 26], 20, fill=(40, 40, 45))
    d.ellipse([cx - w / 2, cy - w * 0.22, cx + w / 2, cy + w * 0.22], fill=(55, 55, 60), outline=(30, 30, 35), width=12)
    d.ellipse([cx - w * 0.44, cy - w * 0.18, cx + w * 0.44, cy + w * 0.18], fill=(220, 170, 60))
    if on:
        for k in range(18):
            ph = (t * 2 + k * 0.37) % 1
            a = k * 2.4
            px = cx + math.cos(a) * w * 0.38 * ((k * 7) % 10) / 10
            py = cy + math.sin(a) * w * 0.15 * ((k * 3) % 10) / 10
            r = 6 + 10 * ph
            d.ellipse([px - r, py - r, px + r, py + r], outline=(255, 240, 180), width=4)

def steam(img, cx, cy, t, n=3, h=260):
    d = ImageDraw.Draw(img)
    for k in range(n):
        ph = (t * 0.9 + k / n) % 1
        x0 = cx + (k - (n - 1) / 2) * 110
        pts = [(x0 + 30 * math.sin(j * 0.6 + t * 4 + k), cy - ph * 120 - j * h / 12) for j in range(12)]
        d.line(pts, fill=(255, 255, 255, int(200 * (1 - ph))), width=12, joint='curve')

def sunglasses(img, hx, hy, w=170):
    d = ImageDraw.Draw(img)
    d.line([(hx - w / 2, hy), (hx + w / 2, hy)], fill=(20, 20, 25), width=10)
    for sx in (-1, 1):
        c = hx + sx * w * 0.27
        d.rounded_rectangle([c - w * 0.24, hy - 6, c + w * 0.24, hy + w * 0.24], 18, fill=(25, 25, 35))
        d.line([(c - w * 0.15, hy + 6), (c - w * 0.04, hy + 6)], fill=(150, 160, 200), width=5)

def pedestal(img, cx, top, w=420, h=520):
    d = ImageDraw.Draw(img)
    d.rectangle([cx - w / 2 + 14, top + 20, cx + w / 2 + 14, top + h + 20], fill=(0, 0, 0, 60))
    d.rectangle([cx - w / 2, top, cx + w / 2, top + h], fill=(250, 250, 248), outline=(205, 200, 195), width=6)
    d.rectangle([cx - w / 2 - 20, top - 30, cx + w / 2 + 20, top], fill=(235, 232, 228), outline=(205, 200, 195), width=6)

def letter_row(img, txt, cx, cy, size, hl=None, t=0.0, t_hl=99, col=(40, 40, 50), hl_col=(230, 50, 60), reveal=1.0):
    """draw marker-style word on a whiteboard; hl = (start, end) letters to highlight after t_hl."""
    f = font(size)
    tw = f.getlength(txt)
    d = ImageDraw.Draw(img)
    x = cx - tw / 2
    n = max(1, int(round(len(txt) * reveal)))
    for i, ch in enumerate(txt[:n]):
        c = hl_col if (hl and hl[0] <= i < hl[1] and t >= t_hl) else col
        d.text((x, cy - size * 0.6), ch, font=f, fill=c)
        x += f.getlength(ch)
    if hl:
        x0 = cx - tw / 2 + f.getlength(txt[:hl[0]])
        x1 = cx - tw / 2 + f.getlength(txt[:hl[1]])
        return x0, x1
    return None

TEENG = dict(PRESETS['girl'], top=(112, 48, 160))
CHEFM = dict(PRESETS['chef'], skin='tan', hair_color=(40, 30, 25), mustache=True)
ABUELA = dict(PRESETS['grandma'], skin='tan', hair_color=(200, 200, 205), top=(60, 140, 120), apron=(245, 240, 230))
COOLKID = dict(PRESETS['boy'], skin='medium', hair='messy', hair_color=(30, 25, 20), top=(240, 140, 40), hat=None)
FACT = dict(PRESETS['worker'], skin='tan', top=(245, 245, 245), hat='cap', hat_color=(220, 50, 50), apron=(90, 140, 200))
PROF = dict(PRESETS['scientist'], skin='light')


# ================================================================ TAKIS scenes
def hero_taki(img, t, cx=400, cy=1290, L=1500, ang=22):
    a = ang + 2.0 * math.sin(t * 1.8)
    sp = taki(L)
    put(img, sp, cx, cy + 8 * math.sin(t * 2.4), 1.0, a)
    return tube_end(cx, cy + 8 * math.sin(t * 2.4), L, a)

# 0  Why are Takis rolled up?
class T0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (wx(self, 'rolled') - 0.05, 'pop', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.1, 640, 1200)]
    def plate(self):
        return aisle_plate()
    def dyn(self, img, t):
        ro = wx(self, 'rolled') - 0.05
        ex, ey = hero_taki(img, t)
        ring(img, ex, ey, 170, t, -0.4)
        arrow(img, ex - 330, ey - 150, ex - 170, ey - 40, t, -0.2)
        P(img, TEENG, 1080, 2150, t, 'think' if t < ro else 'shocked', arm_l=150 + 6 * math.sin(t * 7), arm_r=25 if t < ro else 150,
          scale=1.0, look_dir=-1)

# 1  It's not just to look cool.
class T1(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'just') - 0.05, 'chime', 0.3), (wx(self, 'look') - 0.05, 'buzzer', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.1, 640, 1250), (wx(self, 'look') - 0.05, 1.2, 1.25, 640, 1150)]
    def plate(self):
        return bedroom_plate()
    def dyn(self, img, t):
        co = wx(self, 'look') - 0.05
        a = P(img, COOLKID, 640, 2160, t, 'happy' if t < co else 'nervous', arm_l=20, arm_r=95, scale=1.05, bob=0.6)
        hx, hy = a['head']
        sunglasses(img, hx, hy - 10, 190)
        rx, ry = a['hand_r']
        put(img, taki(420), rx + 60, ry - 60, 1.0, 40 + 8 * math.sin(t * 6))
        if t < co:
            for k in range(3):
                sparkle(img, hx + 170 + k * 40, hy - 120 + k * 90, 34, t + k)
        red_x(img, hx, hy + 10, t, co, 200)

# 2  They're copying a famous Mexican food called a taquito.
class T2(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'Mexican') - 0.05, 'chime', 0.35), (wx(self, 'called') - 0.06, 'pop', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1250), (wx(self, 'called') - 0.05, 1.12, 1.18, 700, 1250)]
    def plate(self):
        return taqueria_plate()
    def dyn(self, img, t):
        tq = wx(self, 'taquito') - 0.06
        mx = wx(self, 'Mexican') - 0.05
        a = P(img, CHEFM, 280, 2100, t, 'happy', talk=talk_frame(t) and t < tq, arm_l=20, arm_r=120 if t >= mx else 60, scale=1.0, look_dir=1)
        # plate of taquitos on the counter
        plate_dish(img, 800, 1420, 620)
        for k in range(3):
            put(img, taquito(440, seed=5 + k), 790 + (k - 1) * 40, 1340 + k * 45, 1.0, 8 - k * 6)
        d = ImageDraw.Draw(img)
        for k in range(4):
            px = 620 + k * 120
            d.ellipse([px - 26, 1470, px + 26, 1500], fill=[(250, 250, 240), (90, 170, 80), (220, 60, 50), (250, 250, 240)][k])
        steam(img, 800, 1260, t)
        if t >= tq:
            ring(img, 800, 1380, 260, t, tq, col=(250, 200, 40))
            sparkle(img, 1080, 1150, 46, t)
        if t >= mx:
            # small Taki pops next to it to compare
            u = ease_back(clamp01((t - mx) / 0.35), 2)
            put(img, taki(300), 1040, 1050, 0.4 + 0.6 * u, 20)
        # counter front
        d = ImageDraw.Draw(img)

# 3  A taquito is a small tortilla, rolled tight around a filling, and fried crispy.
class T3(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'tortilla') - 0.05, 'pop', 0.35), (wx(self, 'rolled') - 0.05, 'rustle', 0.4),
                (wx(self, 'filling') - 0.05, 'splat', 0.3), (wx(self, 'fried') - 0.05, 'sizzle', 0.55)]
    def shots(self):
        fr = wx(self, 'fried') - 0.05
        return [(0.0, 1.05, 1.1, 640, 1250), (wx(self, 'rolled') - 0.05, 1.15, 1.2, 640, 1200), (fr, 1.1, 1.18, 640, 1250)]
    def plate(self):
        return counter_plate(0)
    def dyn(self, img, t):
        ro = wx(self, 'rolled') - 0.05
        fi = wx(self, 'filling') - 0.05
        fr = wx(self, 'fried') - 0.05
        if t < fr:
            cutting_board(img, 640, 1200, 1000, 520)
            u = clamp01((t - ro) / max(0.4, fi - ro + 0.5))
            roll_tortilla(img, 640, 1200, 820, u)
            a = P(img, ABUELA, 1120, 2120, t, 'happy', talk=False, arm_l=130 + 15 * math.sin(t * 6), arm_r=20, scale=0.95, look_dir=-1)
        else:
            u = clamp01((t - fr) / 1.2)
            frying_pan(img, 600, 1250, 860, t)
            col = tuple(int(a + (b - a) * u) for a, b in zip(TAQ_HI, (190, 120, 50)))
            for k in range(2):
                sp = tube_sp(560, 120, base=col, dark=dk(col, 0.7), hi=lt(col, 0.4), dust=False, filling=MEAT, seed=6 + k)
                put(img, sp, 600 + (k - 0.5) * 30, 1200 + k * 90, 1.0, 4 - 6 * k + 3 * math.sin(t * 8 + k))
            steam(img, 600, 1060, t, 4)
            a = P(img, ABUELA, 1120, 2120, t, 'proud', arm_l=150, arm_r=20, scale=0.95, look_dir=-1)
            if u > 0.6:
                sparkle(img, 900, 1100, 40, t)

# 4  In 1999, the Mexican snack company Barcel made a chip shaped just like one.
class T4(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, '1999') - 0.05, 'pop', 0.4), (wx(self, 'snack') - 0.05, 'rattle', 0.35),
                (wx(self, 'chip') - 0.05, 'crack', 0.4), (wx(self, 'just') - 0.05, 'ding', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1200), (wx(self, 'made') - 0.05, 1.15, 1.2, 700, 1150)]
    def plate(self):
        return factory_plate()
    def dyn(self, img, t):
        yo = wx(self, '1999') - 0.05
        jo = wx(self, 'just') - 0.05
        d = ImageDraw.Draw(img)
        # conveyor belt
        by = 1120
        d.rectangle([0, by, PW, by + 70], fill=(60, 62, 70))
        d.rectangle([0, by + 70, PW, by + 110], fill=(120, 125, 135))
        for k in range(14):
            x = (k * 110 + t * 220) % (PW + 110) - 55
            d.line([(x, by + 8), (x, by + 62)], fill=(85, 88, 98), width=6)
        for x in (100, 500, 900, 1250):
            d.rectangle([x - 18, by + 110, x + 18, 1560], fill=(110, 115, 125))
        d = ImageDraw.Draw(img)
        for k in range(7):
            x = (k * 200 + t * 220) % (PW + 200) - 100
            put(img, taki(220, seed=k), x, by - 20, 1.0, 6 * math.sin(k))
        a = P(img, FACT, 300, 2120, t, 'happy' if t < jo else 'proud', talk=talk_frame(t) and t < yo + 1.0, arm_l=20, arm_r=110, scale=1.0, look_dir=1)
        if t >= yo:
            u = ease_back(clamp01((t - yo) / 0.3), 2)
            if t < jo:
                put(img, calendar(300, 'YEAR', '1999'), 880, 700, 0.5 + 0.5 * u, -5)
        if t >= jo:
            u = ease_back(clamp01((t - jo) / 0.35), 1.8)
            panel(img, 560, 560, 1220, 900, (255, 252, 240))
            put(img, taquito(260), 720, 730, 0.5 + 0.5 * u, 15)
            put(img, taki(260), 1060, 730, 0.5 + 0.5 * u, 15)
            d = ImageDraw.Draw(img)
            d.rectangle([865, 700, 915, 715], fill=(60, 190, 90))
            d.rectangle([865, 745, 915, 760], fill=(60, 190, 90))

# 5  Basically a tiny taquito, just without the filling inside.
class T5(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'tiny') - 0.05, 'pop', 0.4), (wx(self, 'without') - 0.05, 'bloop', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1150), (wx(self, 'without') - 0.05, 1.1, 1.16, CX, 1100)]
    def plate(self):
        return counter_plate(1)
    def dyn(self, img, t):
        ti = 0.0
        wo = wx(self, 'without') - 0.05
        cutting_board(img, 640, 1300, 1100, 380)
        # left: taquito, right: taki (smaller)
        put(img, taquito(520), 360, 1290, 1.0, 8)
        u = ease_back(clamp01((t - ti) / 0.35), 2) if t >= ti else 0.0
        if t >= ti:
            put(img, taki(300), 930, 1300, 0.4 + 0.6 * u, 8)
        # magnified cross-sections
        panel(img, 90, 560, 610, 1080, (255, 252, 242))
        panel(img, 690, 560, 1210, 1080, (255, 252, 242))
        put(img, xsec(200, TAQ, MEAT, 1.0), 350, 820)
        k = 1.0 - ease_in_out(clamp01((t - wo) / 0.6)) if t >= wo else 1.0
        if t >= ti:
            put(img, xsec(200, FUEGO, MEAT, k), 950, 820, 0.5 + 0.5 * u)
        if t >= wo + 0.6:
            ring(img, 950, 820, 120, t, wo + 0.6, col=(60, 190, 90))
        d = ImageDraw.Draw(img)
        d.line([(360, 1190), (350, 1090)], fill=(150, 150, 160), width=6)
        d.line([(930, 1220), (950, 1090)], fill=(150, 150, 160), width=6)
        P(img, BFF, 640, 2180, t, 'think' if t < wo else 'shocked', arm_l=60, arm_r=60, scale=0.9, bob=0.5)

# 6  Here's the twist: early bags weren't even spelled Takis.
class T6(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.35), (wx(self, 'twist') - 0.05, 'riser', 0.35), (wx(self, 'bags') - 0.05, 'pop', 0.4),
                (wx(self, 'weren\'t') - 0.05, 'scratch', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1150), (wx(self, 'bags') - 0.05, 1.12, 1.18, CX, 1050)]
    def plate(self):
        return museum_plate()
    def dyn(self, img, t):
        bo = wx(self, 'bags') - 0.05
        we = wx(self, "weren't") - 0.05
        pedestal(img, CX, 1260, 460, 560)
        bo = 0.1
        u = ease_back(clamp01((t - bo) / 0.4), 1.8) if t >= bo else 0.0
        if t >= bo:
            bag = bag_sp(380, (200, 60, 50), '?????', True, seed=2)
            put(img, bag, CX, 980 + 30 * (1 - u), 0.5 + 0.5 * u, 3 * math.sin(t * 2))
            for k in range(3):
                sparkle(img, CX - 230 + k * 230, 700 + (k % 2) * 80, 34, t + k)
        museum_front(img, 1700)
        P(img, TEENG, 270, 2160, t, 'think' if t < we else 'shocked', arm_l=20, arm_r=150 if t >= we else 40, scale=0.95, look_dir=1)
        P(img, BFF, 1030, 2160, t, 'smile' if t < we else 'shocked', arm_l=40, arm_r=20, scale=0.95, look_dir=-1, phase=1.3)

# 7  They said Taquis, with a Q-U, just like taquito.
class T7(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'Taquis') - 0.05, 'tick', 0.35), (wx(self, 'Q-U') - 0.05, 'pop', 0.45),
                (wx(self, 'like') - 0.06, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1000), (wx(self, 'Q-U') - 0.05, 1.15, 1.2, 650, 800)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        tq = wx(self, 'Taquis') - 0.05
        qu = wx(self, 'Q-U') - 0.05
        tt = wx(self, 'taquito') - 0.06
        r1 = clamp01((t + 0.1) / max(0.3, tq + 0.3))
        x01 = letter_row(img, 'TAQUIS', 650, 620, 190, hl=(2, 4), t=t, t_hl=qu, reveal=max(0.01, r1))
        if t >= qu:
            ring(img, (x01[0] + x01[1]) / 2, 630, 165, t, qu, width=12)
            letter_row(img, 'TAQUIS', 650, 620, 190, hl=(2, 4), t=t, t_hl=qu, reveal=1.0)
        if t >= tt:
            r2 = clamp01((t - tt) / 0.35)
            x02 = letter_row(img, 'TAQUITO', 650, 920, 170, hl=(2, 4), t=t, t_hl=tt, reveal=max(0.01, r2))
            ring(img, (x02[0] + x02[1]) / 2, 930, 150, t, tt + 0.1, col=(60, 190, 90), width=12)
            letter_row(img, 'TAQUITO', 650, 920, 170, hl=(2, 4), t=t, t_hl=tt, reveal=r2)
        a = P(img, PROF, 170, 2150, t, 'happy' if t < qu else 'proud', talk=talk_frame(t), arm_l=20, arm_r=150, scale=1.0, look_dir=1)
        school_desk(img, 900, 1900, 560)
        P(img, GIRL, 950, 2200, t, 'think' if t < tt else 'shocked', arm_l=30, arm_r=30, scale=0.85, look_dir=-1, bob=0.4)

# 8  Then in 2006 came Fuego, the chili and lime one in the purple bag, and it became the top seller.
class T8(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, '2006') - 0.05, 'pop', 0.4), (wx(self, 'Fuego') - 0.05, 'boom', 0.4),
                (wx(self, 'chili') - 0.05, 'pop', 0.35), (wx(self, 'lime') - 0.05, 'pop', 0.35), (wx(self, 'purple') - 0.05, 'bloop', 0.4),
                (wx(self, 'became') - 0.05, 'riser', 0.3), (wx(self, 'top') - 0.05, 'party', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1200), (wx(self, 'Fuego') - 0.05, 1.12, 1.18, 640, 1100),
                (wx(self, 'purple') - 0.05, 1.05, 1.1, 640, 1150), (wx(self, 'became') - 0.05, 1.0, 1.05, CX, 1200)]
    def plate(self):
        return aisle_plate()
    def dyn(self, img, t):
        yo = wx(self, '2006') - 0.05
        fo = wx(self, 'Fuego') - 0.05
        ch = wx(self, 'chili') - 0.05
        li = wx(self, 'lime') - 0.05
        pu = wx(self, 'purple') - 0.05
        be = wx(self, 'became') - 0.05
        to = wx(self, 'top') - 0.05
        if t >= yo:
            u = ease_back(clamp01((t - yo) / 0.3), 2)
            s_ = 0.5 + 0.5 * u if t < fo else max(0.0, 1 - (t - fo) / 0.3)
            if s_ > 0.02:
                put(img, calendar(320, 'YEAR', '2006'), CX, 950, s_, -4)
        if t >= fo:
            u = ease_back(clamp01((t - fo) / 0.4), 1.6)
            bx, by = 640, 1000 + 40 * math.sin(t * 2.2)
            flames(img, bx, by + 260, t, 420)
            put(img, bag_sp(460, PURPLE, None, True, seed=4), bx, by, 0.4 + 0.6 * u, 4 * math.sin(t * 2))
            if t >= pu:
                ring(img, bx, by, 330, t, pu, col=(250, 200, 40))
        if t >= ch:
            u = ease_back(clamp01((t - ch) / 0.3), 2)
            put(img, chili_sp(320), 260, 760 + 20 * math.sin(t * 3), 0.4 + 0.6 * u, 20)
        if t >= li:
            u = ease_back(clamp01((t - li) / 0.3), 2)
            put(img, lime_sp(110), 1050, 760 + 20 * math.sin(t * 3 + 1), 0.4 + 0.6 * u)
        if t >= to:
            u = ease_back(clamp01((t - to) / 0.35), 2)
            put(img, trophy(240), 1080, 1180, 0.4 + 0.6 * u, -6)
            hearts_burst(img, 640, 1000, t, to, n=9, spread=460, r=36)
        P(img, TEENG, 230, 2160, t, 'think' if t < fo else ('shocked' if t < be else 'happy'), arm_l=20, arm_r=150 if t >= fo else 40,
          scale=0.95, look_dir=1)
        P(img, COOLKID, 1060, 2160, t, 'smile' if t < be else 'proud', arm_l=150 if t >= to else 40, arm_r=20, scale=0.95, look_dir=-1, phase=1.1)

# 9  So every Taki is a mini taquito, and that's why Takis are rolled up.
class T9(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'Taki') - 0.05, 'pop', 0.4), (wx(self, 'taquito') - 0.06, 'ding', 0.4),
                (wx(self, 'that\'s') - 0.05, 'swipe', 0.35), (wx(self, 'rolled') - 0.05, 'pop', 0.4)]
    def shots(self):
        th = wx(self, "that's") - 0.05
        return [(0.0, 1.0, 1.05, CX, 1150), (th, 1.0, 1.1, 640, 1200)]
    def plate(self):
        return aisle_plate()
    def dyn(self, img, t):
        ta = wx(self, 'Taki') - 0.05
        tq = wx(self, 'taquito') - 0.06
        th = wx(self, "that's") - 0.05
        ro = wx(self, 'rolled') - 0.05
        if t < th:
            panel(img, 120, 700, 1180, 1400, (255, 252, 242))
            u = ease_back(clamp01((t - ta) / 0.3), 2) if t >= ta else 0.0
            put(img, taki(700), 650, 900, 1.0 + 0.12 * u * (1 - clamp01((t - ta) / 0.6)), 12)
            if t >= tq:
                v = ease_back(clamp01((t - tq) / 0.3), 2)
                put(img, taquito(700), 650, 1200, 0.4 + 0.6 * v, 12)
                d = ImageDraw.Draw(img)
                d.rectangle([600, 1030, 700, 1046], fill=(60, 190, 90))
                d.rectangle([600, 1066, 700, 1082], fill=(60, 190, 90))
            P(img, TEENG, 1100, 2160, t, 'happy', talk=talk_frame(t), arm_l=150, arm_r=20, scale=0.95, look_dir=-1)
        else:
            ex, ey = hero_taki(img, t)
            ring(img, ex, ey, 170, t, ro)
            P(img, TEENG, 1080, 2150, t, 'proud' if t < ro else 'shocked', arm_l=150, arm_r=25, scale=1.0, look_dir=-1)

TAKIS_SCENES = [T0, T1, T2, T3, T4, T5, T6, T7, T8, T9]


# ================================================================ PRINGLES video (2026-12-03): saddle-chip props (generic, no logos)
from PIL import Image, ImageDraw, ImageFilter

CRISP = (240, 192, 96)
CRISP_D = (196, 132, 52)
CRISP_RIM = (170, 108, 40)

def _rot(yaw, pitch, roll=0.0):
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    Ry = np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])
    return Ry @ Rx @ Rz

_CR = {}
def crisp_sp(w=600, yaw=0.0, pitch=55.0, roll=0.0, curve=0.30, seed=0, wedge=None, col=CRISP, rim=True):
    """Saddle-shaped (hyperbolic paraboloid) chip, rendered as a shaded 3D surface.
    yaw spins the chip about its normal, pitch tilts it toward the viewer (0 = top view, 90 = edge-on).
    wedge=(a0, a1) degrees keeps only that angular piece (a broken shard)."""
    key = (w, round(yaw), round(pitch), round(roll), round(curve, 2), seed, wedge, col, rim)
    if key in _CR:
        return _CR[key]
    ss = 2
    R = w * ss / 2.0
    n = int(w * ss * 0.85)
    u = np.linspace(-1, 1, n)
    U, V = np.meshgrid(u, u * 0.72)
    r2 = U ** 2 + (V / 0.72) ** 2
    m = r2 <= 1.0
    if wedge is not None:
        ang = np.degrees(np.arctan2(V / 0.72, U)) % 360
        a0, a1 = wedge
        rr = np.sqrt(r2)
        jag = 8 * np.sin(rr * 23 + seed)
        m &= ((ang - a0 + jag) % 360) < ((a1 - a0) % 360)
    x, y = U[m], V[m]
    z = curve * (x ** 2 - (y / 0.72) ** 2 * 0.72)
    nx, ny = -2 * curve * x, 2 * curve * y / 0.72
    nrm = np.stack([nx, ny, np.ones_like(x)], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    M = _rot(yaw, pitch, roll)
    P = np.stack([x, y, z], 1) @ M.T
    N = nrm @ M.T
    # light from upper-left-front; both sides shaded (|n|)
    L = np.array([-0.45, -0.55, 0.70]); L /= np.linalg.norm(L)
    dif = np.abs(N @ L)
    flip = N[:, 2] < 0
    rng = np.random.RandomState(seed)
    # texture in surface coords: bubbles + seasoning specks
    tex = (np.sin(x * 23 + 1.3 + seed) * np.sin(y * 29 + 0.7) + 0.6 * np.sin((x - y) * 47 + seed)) * 0.035
    base = np.array(col, float)
    shade = 0.42 + 0.72 * dif + tex
    shade[flip] *= 0.9
    C = base[None, :] * shade[:, None]
    rr = np.sqrt(x ** 2 + (y / 0.72) ** 2)
    edge = np.clip((rr - 0.80) / 0.2, 0, 1)
    C = C * (1 - 0.35 * edge[:, None]) + np.array(CRISP_D, float)[None, :] * 0.35 * edge[:, None]
    # specks (deterministic in surface coords)
    hh = np.sin(np.floor(x * 70) * 12.9898 + np.floor(y * 70) * 78.233 + seed) * 43758.5453
    hh = hh - np.floor(hh)
    C[hh < 0.025] = np.minimum(255, np.array(col, float) * 1.15)
    C[(hh > 0.97)] = np.array(CRISP_D, float) * 0.9
    if rim:
        C[rr > 0.965] = np.array(CRISP_RIM, float)
    C = np.clip(C, 0, 255)
    X = P[:, 0] * R
    Y = P[:, 1] * R
    Zd = P[:, 2]
    sz = int(w * ss * 1.15)
    xi = np.round(X + sz / 2).astype(int)
    yi = np.round(Y + sz / 2).astype(int)
    order = np.argsort(-Zd)  # far (larger z away?) -> near last
    # camera looks along +z after rotation? viewer at -z: nearer = smaller z
    xi, yi, C2 = xi[order], yi[order], C[order]
    img = np.zeros((sz, sz, 4), np.uint8)
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        xx = np.clip(xi + dx, 0, sz - 1); yy = np.clip(yi + dy, 0, sz - 1)
        img[yy, xx, :3] = C2
        img[yy, xx, 3] = 255
    im = Image.fromarray(img, 'RGBA')
    bb = im.getbbox()
    im = im.crop(bb) if bb else im
    im = im.resize((max(1, im.width // ss), max(1, im.height // ss)), Image.LANCZOS)
    _CR[key] = im
    return im


CAN_RED = (200, 38, 44)

_CAN = {}
def can_sp(w=220, h=560, col=CAN_RED, label=None, lid=True, badge=True, label_col=(255, 255, 255)):
    """Generic tall snack tube (no logo): paperboard cylinder, foil lip, clear lid, chip badge."""
    key = (w, h, col, label, lid, badge)
    if key in _CAN:
        return _CAN[key]
    s = SS
    eh = w * 0.22
    im, d = _ss(w, h + eh)
    W_, H_ = w * s, (h + eh) * s
    e = eh * s
    # body with cylinder shading (vertical strips)
    for k in range(60):
        x0 = W_ * k / 60
        u = (k + 0.5) / 60
        f = 0.62 + 0.5 * math.sin(math.pi * u) ** 0.7 + (0.18 if 0.22 < u < 0.3 else 0)
        c = tuple(min(255, int(v * f)) for v in col)
        d.rectangle([x0, e / 2, x0 + W_ / 60 + 1, H_ - e / 2], fill=c)
    d.ellipse([0, H_ - e, W_ - 1, H_ - 1], fill=dk(col, 0.6))
    for k in range(60):
        x0 = W_ * k / 60
        u = (k + 0.5) / 60
        f = 0.62 + 0.5 * math.sin(math.pi * u) ** 0.7 + (0.18 if 0.22 < u < 0.3 else 0)
        c = tuple(min(255, int(v * f)) for v in col)
        yb = H_ - e / 2 + (e / 2) * math.sqrt(max(0, 1 - (2 * u - 1) ** 2))
        d.rectangle([x0, H_ * 0.5, x0 + W_ / 60 + 1, yb], fill=c)
    # foil lip + lid
    d.ellipse([0, 0, W_ - 1, e], fill=(205, 210, 218), outline=(150, 155, 165), width=int(3 * s))
    if lid:
        d.ellipse([W_ * 0.04, e * 0.08, W_ * 0.96, e * 0.92], fill=(235, 238, 242), outline=(190, 195, 205), width=int(3 * s))
        d.ellipse([W_ * 0.2, e * 0.25, W_ * 0.6, e * 0.55], fill=(255, 255, 255))
    else:
        d.ellipse([W_ * 0.06, e * 0.12, W_ * 0.94, e * 0.88], fill=dk(col, 0.35))
    # white stripe band
    d.rectangle([0, H_ * 0.13, W_, H_ * 0.16], fill=(255, 255, 255))
    out = _down(im)
    if badge:
        bd = ImageDraw.Draw(out)
        bx, by, br = w / 2, (h + eh) * 0.42, w * 0.36
        bd.ellipse([bx - br, by - br * 0.8, bx + br, by + br * 0.8], fill=(255, 250, 235), outline=(250, 200, 60), width=max(3, int(w * 0.025)))
        put(out, crisp_sp(int(w * 0.52), 10, 50, seed=2), bx, by)
    if label:
        f = font(int(w * 0.13))
        lines = label.split('\n')
        y = (h + eh) * 0.62
        bd = ImageDraw.Draw(out)
        for ln in lines:
            sz = int(w * 0.13)
            f = font(sz)
            while f.getlength(ln) > w * 0.86 and sz > 8:
                sz -= 2
                f = font(sz)
            bd.text((w / 2 - f.getlength(ln) / 2, y), ln, font=f, fill=label_col, stroke_width=max(2, sz // 10), stroke_fill=dk(col, 0.5))
            y += sz * 1.15
    _CAN[key] = out
    return out

def can_cut(img, cx, top, w=420, h=1000, n=14, t=0.0, drop_t0=None, per=0.12, col=CAN_RED):
    """Cutaway tube showing chips stacked inside (edge-on saddles nest like spoons)."""
    d = ImageDraw.Draw(img)
    eh = w * 0.22
    # back wall interior
    d.rectangle([cx - w / 2, top + eh / 2, cx + w / 2, top + h], fill=dk(col, 0.45))
    d.ellipse([cx - w / 2, top, cx + w / 2, top + eh], fill=(205, 210, 218))
    d.ellipse([cx - w / 2 + 14, top + 8, cx + w / 2 - 14, top + eh - 8], fill=dk(col, 0.3))
    chip = crisp_sp(int(w * 0.86), 0, 76, seed=1)
    gap = w * 0.075
    base = top + h - chip.height / 2 - 8
    shown = n
    for k in range(n):
        y = base - k * gap
        if drop_t0 is not None:
            tk = drop_t0 + k * per
            if t < tk:
                break
            u = clamp01((t - tk) / 0.18)
            y = y - (1 - ease_out(u)) * 500
        put(img, chip, cx, y)
    d = ImageDraw.Draw(img)
    # front cut edges (walls) + bottom lip
    d.rectangle([cx - w / 2 - 6, top + eh / 2, cx - w / 2 + 18, top + h], fill=dk(col, 0.8))
    d.rectangle([cx + w / 2 - 18, top + eh / 2, cx + w / 2 + 6, top + h], fill=dk(col, 0.7))
    d.chord([cx - w / 2 - 6, top + h - eh / 2, cx + w / 2 + 6, top + h + eh / 2], 0, 180, fill=col)
    d.line([(cx - w / 2 - 6, top + h), (cx + w / 2 + 6, top + h)], fill=dk(col, 0.6), width=6)

def horse_saddle(w=360):
    im, d = _ss(w, w * 0.75)
    s = SS
    W_, H_ = w * s, w * 0.75 * s
    br, bd_ = (150, 90, 45), (105, 60, 30)
    d.polygon([(W_ * 0.02, H_ * 0.18), (W_ * 0.22, H_ * 0.32), (W_ * 0.5, H_ * 0.38), (W_ * 0.78, H_ * 0.3), (W_ * 0.98, H_ * 0.08),
               (W_ * 0.92, H_ * 0.48), (W_ * 0.5, H_ * 0.6), (W_ * 0.08, H_ * 0.52)], fill=br, outline=bd_)
    d.rounded_rectangle([W_ * 0.03, H_ * 0.08, W_ * 0.12, H_ * 0.3], int(8 * s), fill=bd_)
    d.polygon([(W_ * 0.3, H_ * 0.55), (W_ * 0.7, H_ * 0.55), (W_ * 0.66, H_ * 0.8), (W_ * 0.34, H_ * 0.8)], fill=bd_)
    d.line([(W_ * 0.5, H_ * 0.6), (W_ * 0.5, H_ * 0.88)], fill=(90, 90, 95), width=int(6 * s))
    d.rounded_rectangle([W_ * 0.42, H_ * 0.86, W_ * 0.58, H_ * 0.98], int(6 * s), outline=(190, 190, 200), width=int(6 * s))
    d.line([(W_ * 0.15, H_ * 0.34), (W_ * 0.5, H_ * 0.44), (W_ * 0.85, H_ * 0.3)], fill=(200, 140, 80), width=int(5 * s))
    return _down(im)

def mesh_saddle(img, cx, cy, R, yaw, pitch=58, curve=0.42, hl=0.0, col_x=(50, 170, 80), col_y=(50, 120, 220), n=9):
    """Wireframe hyperbolic paraboloid z = c(x^2 - y^2). hl 0..1 brightens the coloured curves."""
    M = _rot(yaw, pitch)
    d = ImageDraw.Draw(img)
    us = np.linspace(-1, 1, 24)
    def proj(x, y):
        P = np.stack([x, y, curve * (x ** 2 - y ** 2)], 1) @ M.T
        return [(cx + p[0] * R, cy + p[1] * R) for p in P]
    for k, v in enumerate(np.linspace(-1, 1, n)):
        mid = k == n // 2
        pts = proj(us, np.full_like(us, v))
        c = col_x if (mid and hl > 0) else (70, 70, 80)
        d.line(pts, fill=c, width=14 if (mid and hl > 0) else 5, joint='curve')
        pts = proj(np.full_like(us, v), us)
        c = col_y if (mid and hl > 0) else (70, 70, 80)
        d.line(pts, fill=c, width=14 if (mid and hl > 0) else 5, joint='curve')

def bulb(img, cx, cy, t, t0, r=70):
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 2.2)
    rr = r * u
    d = ImageDraw.Draw(img)
    for k in range(8):
        a = k * math.pi / 4 + 0.2
        L0, L1 = rr * 1.3, rr * (1.75 + 0.1 * math.sin(t * 10 + k))
        d.line([(cx + math.cos(a) * L0, cy + math.sin(a) * L0), (cx + math.cos(a) * L1, cy + math.sin(a) * L1)], fill=(255, 210, 40), width=10)
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 235, 90), outline=(220, 170, 30), width=6)
    d.rounded_rectangle([cx - rr * 0.45, cy + rr * 0.8, cx + rr * 0.45, cy + rr * 1.35], 8, fill=(150, 155, 165))

def stink(img, cx, cy, t, t0, n=3, col=(120, 170, 60)):
    if t < t0:
        return
    u = clamp01((t - t0) / 0.4)
    d = ImageDraw.Draw(img)
    for k in range(n):
        x0 = cx + (k - (n - 1) / 2) * 90
        pts = [(x0 + 22 * math.sin(j * 0.9 + t * 6 + k), cy - j * 22 * u) for j in range(10)]
        d.line(pts, fill=col, width=12, joint='curve')

def potato_sp(w=420):
    im, d = _ss(w, w * 0.7)
    s = SS
    W_, H_ = w * s, w * 0.7 * s
    d.ellipse([W_ * 0.02, H_ * 0.05, W_ * 0.98, H_ * 0.95], fill=(196, 150, 95), outline=(150, 105, 60), width=int(5 * s))
    d.ellipse([W_ * 0.15, H_ * 0.15, W_ * 0.55, H_ * 0.45], fill=(215, 172, 115))
    for (x, y) in ((0.3, 0.6), (0.6, 0.35), (0.75, 0.65), (0.45, 0.3)):
        d.ellipse([W_ * x - 6 * s, H_ * y - 4 * s, W_ * x + 6 * s, H_ * y + 4 * s], fill=(130, 90, 50))
    return _down(im)

def slice_sp(w=200, seed=0):
    im, d = _ss(w, w * 0.8)
    s = SS
    W_, H_ = w * s, w * 0.8 * s
    d.ellipse([0, 0, W_ - 1, H_ - 1], fill=(160, 115, 65))
    d.ellipse([W_ * 0.05, H_ * 0.06, W_ * 0.95, H_ * 0.94], fill=(250, 235, 185))
    return _down(im)

def dumbbell(w=300):
    im, d = _ss(w, w * 0.45)
    s = SS
    W_, H_ = w * s, w * 0.45 * s
    d.rounded_rectangle([W_ * 0.2, H_ * 0.4, W_ * 0.8, H_ * 0.6], int(6 * s), fill=(150, 155, 165))
    for x in (0.02, 0.8):
        d.rounded_rectangle([W_ * x, 0, W_ * (x + 0.18), H_ - 1], int(14 * s), fill=(55, 60, 70), outline=(30, 30, 35), width=int(4 * s))
        d.rectangle([W_ * (x + 0.03), H_ * 0.1, W_ * (x + 0.06), H_ * 0.9], fill=(90, 95, 105))
    return _down(im)

def stamp_sp(w=180):
    im, d = _ss(w, w * 1.3)
    s = SS
    W_, H_ = w * s, w * 1.3 * s
    d.ellipse([W_ * 0.3, 0, W_ * 0.7, H_ * 0.3], fill=(150, 90, 50))
    d.rectangle([W_ * 0.42, H_ * 0.2, W_ * 0.58, H_ * 0.62], fill=(130, 80, 45))
    d.rounded_rectangle([0, H_ * 0.6, W_ - 1, H_ * 0.85], int(8 * s), fill=(60, 60, 70))
    d.rectangle([W_ * 0.05, H_ * 0.85, W_ * 0.95, H_ - 1], fill=(200, 40, 45))
    return _down(im)

def mold_sp(w=260):
    return crisp_sp(w, 0, 62, seed=9, col=(180, 186, 196), rim=True)

# ---------------------------------------------------------------- plates
def can_row(im, y, x0, x1, seed=0, w=120):
    d = ImageDraw.Draw(im)
    rng = np.random.RandomState(seed)
    cols = [CAN_RED, (40, 150, 70), (60, 120, 210), (120, 70, 170), (240, 140, 40), (230, 190, 40), (40, 170, 190), (230, 90, 140)]
    x = x0
    while x < x1 - w * 0.7:
        c = cols[rng.randint(len(cols))]
        sp = can_sp(w, int(w * 2.4), c)
        paste_at(im, sp, int(x), int(y - sp.height + 4))
        x += w * 1.08
    d = ImageDraw.Draw(im)
    d.rectangle([x0 - 20, y, x1 + 20, y + 26], fill=(235, 235, 240))
    d.rectangle([x0 - 20, y + 26, x1 + 20, y + 62], fill=(250, 215, 70))
    for k in range(int((x1 - x0) / 150)):
        xx = x0 + 30 + k * 150
        d.rectangle([xx, y + 32, xx + 80, y + 56], fill=(255, 255, 255))
        d.line([(xx + 10, y + 44), (xx + 60, y + 44)], fill=(60, 60, 70), width=6)

@cached
def can_aisle_plate():
    """snack aisle with shelves of tall chip tubes (generic colours, no logos)."""
    im = Image.new('RGBA', (PW, PH), (235, 238, 242))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 160], fill=(215, 220, 228))
    for x in (120, 520, 920):
        d.rounded_rectangle([x, 50, x + 260, 100], 10, fill=(255, 255, 245), outline=(200, 205, 210), width=4)
    d.rectangle([0, 160, PW, 200], fill=(230, 70, 70))
    d.rectangle([40, 230, PW - 40, 1700], fill=(205, 210, 218))
    for x in range(40, PW - 40, 70):
        for y in range(240, 1700, 70):
            d.ellipse([x + 30, y + 30, x + 38, y + 38], fill=(185, 190, 200))
    for k, y in enumerate((620, 980, 1340, 1680)):
        can_row(im, y, 70, PW - 70, seed=21 + k, w=118)
    d = ImageDraw.Draw(im)
    d.rectangle([20, 230, 60, 1760], fill=(150, 155, 165))
    d.rectangle([PW - 60, 230, PW - 20, 1760], fill=(150, 155, 165))
    d.rectangle([0, 1760, PW, PH], fill=(225, 222, 215))
    for k in range(-8, 10):
        xb = CX + k * 150
        d.line([(CX + (xb - CX) * 0.6, 1760), (CX + (xb - CX) * 1.8, PH)], fill=(195, 190, 182), width=4)
    y, gap = 1760, 45
    while y < PH:
        d.line([(0, y), (PW, y)], fill=(195, 190, 182), width=4)
        gap *= 1.3
        y += gap
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    return finish_plate(im, 0.33, 91)

@cached
def lab_plate():
    """1950s food lab: mint tile wall, window, shelves of flasks, chart, bench, checker floor."""
    im = Image.new('RGBA', (PW, PH), (205, 232, 218))
    d = ImageDraw.Draw(im)
    for y in range(0, 1700, 64):
        for x in range((y // 64) % 2 * -32, PW, 64):
            d.rectangle([x + 2, y + 2, x + 62, y + 62], outline=(185, 214, 200), width=3)
    # window
    d.rectangle([80, 300, 520, 820], fill=(250, 250, 245))
    d.rectangle([100, 320, 500, 800], fill=(150, 205, 240))
    d.ellipse([340, 360, 440, 460], fill=(255, 240, 160))
    d.polygon([(100, 800), (220, 620), (330, 760), (420, 660), (500, 800)], fill=(110, 170, 110))
    d.line([(300, 320), (300, 800)], fill=(250, 250, 245), width=14)
    d.line([(100, 560), (500, 560)], fill=(250, 250, 245), width=14)
    # shelves with flasks
    cols = [(240, 90, 120), (80, 170, 240), (250, 200, 60), (120, 200, 100), (180, 120, 230)]
    for k, y in enumerate((420, 700)):
        d.rectangle([680, y, 1220, y + 22], fill=(150, 105, 65))
        for j in range(6):
            x = 710 + j * 85
            c = cols[(j + k * 2) % 5]
            if (j + k) % 2:
                d.polygon([(x + 20, y - 110), (x + 40, y - 110), (x + 40, y - 70), (x + 62, y), (x - 2, y), (x + 20, y - 70)], fill=(235, 245, 250), outline=(150, 170, 180))
                d.polygon([(x + 8, y - 30), (x + 52, y - 30), (x + 62, y), (x - 2, y)], fill=c)
            else:
                d.rounded_rectangle([x, y - 120, x + 50, y], 10, fill=(235, 245, 250), outline=(150, 170, 180), width=3)
                d.rectangle([x + 4, y - 60, x + 46, y - 4], fill=c)
    # chart of chip shapes on the wall
    d.rectangle([720, 860, 1180, 1160], fill=(255, 252, 240), outline=(170, 160, 140), width=6)
    for j in range(3):
        for i in range(4):
            sp = crisp_sp(80, 30 * i, 20 + 20 * j, seed=i + j)
            paste_at(im, sp, 750 + i * 105, 885 + j * 90)
    d = ImageDraw.Draw(im)
    # bench (back counter)
    d.rectangle([0, 1180, PW, 1230], fill=(60, 70, 80))
    d.rectangle([0, 1230, PW, 1700], fill=(225, 230, 228))
    for x in range(0, PW, 216):
        d.rectangle([x + 10, 1250, x + 206, 1680], outline=(190, 196, 194), width=5)
        d.rounded_rectangle([x + 90, 1440, x + 126, 1460], 6, fill=(150, 155, 160))
    for j, x in enumerate((140, 330, 1000)):
        d.rounded_rectangle([x, 1060, x + 70, 1180], 12, fill=(235, 245, 250), outline=(150, 170, 180), width=3)
        d.rectangle([x + 5, 1120, x + 65, 1175], fill=cols[j])
    # checker floor
    d.rectangle([0, 1700, PW, PH], fill=(240, 240, 235))
    sz = 110
    for r in range(0, 8):
        for c in range(-6, 18):
            if (r + c) % 2:
                y0 = 1700 + r * sz * (0.6 + r * 0.12)
                y1 = 1700 + (r + 1) * sz * (0.6 + (r + 1) * 0.12)
                x0a = CX + (c * sz - CX) * (1 + r * 0.15)
                x1a = CX + ((c + 1) * sz - CX) * (1 + r * 0.15)
                x0b = CX + (c * sz - CX) * (1 + (r + 1) * 0.15)
                x1b = CX + ((c + 1) * sz - CX) * (1 + (r + 1) * 0.15)
                d.polygon([(x0a, y0), (x1a, y0), (x1b, y1), (x0b, y1)], fill=(60, 70, 90))
    return finish_plate(im, 0.35, 92)

# ---------------------------------------------------------------- people
PGIRL = dict(PRESETS['girl'], top=(240, 70, 80))
PCOOL = dict(PRESETS['boy'], skin='medium', hair='messy', hair_color=(30, 25, 20), top=(60, 170, 220), hat=None)
MOM50 = dict(PRESETS['woman'], skin='light', hair='bun', hair_color=(150, 90, 50), top=(90, 170, 190), apron=(250, 240, 230), dress=True)
CHEMIST = dict(PRESETS['scientist'], skin='tan', hair='side', hair_color=(60, 45, 35))
TEACHER = dict(PRESETS['woman'], skin='dark', hair='curly', hair_color=(30, 22, 18), top=(240, 170, 60), dress=False, bottom=(60, 60, 90), glasses=True)
FWORKER = dict(PRESETS['worker'], skin='light', top=(245, 245, 245), hat='cap', hat_color=(200, 40, 45), apron=(90, 140, 200))
REGUL = dict(PRESETS['boss'], skin='medium', hair='short', hair_color=(90, 90, 95), top=(85, 90, 100), tie=(40, 60, 120), glasses=True, mustache=True)

# ================================================================ PRINGLES scenes
def sprite_tip(sp):
    A = np.asarray(sp.getchannel('A')) > 128
    cols = np.where(A.any(0))[0]
    x = cols[-1] - 3
    ys = np.where(A[:, x])[0]
    return x - sp.width / 2, ys.mean() - sp.height / 2

def hero_chip(img, t, cx=640, cy=1110, w=1180, rot=12, spin=0.0):
    """big hero chip; returns the screen position of its raised right tip (the saddle curve)."""
    yaw = 8 + 6 * math.sin(t * 1.3) + spin
    sp = crisp_sp(w, round(yaw), 52, seed=4)
    r = rot + 2 * math.sin(t * 1.7)
    y = cy + 10 * math.sin(t * 2.2)
    put(img, sp, cx, y, 1.0, r)
    dx, dy = sprite_tip(sp)
    a = math.radians(r)
    return cx + dx * math.cos(a) + dy * math.sin(a), y - dx * math.sin(a) + dy * math.cos(a)

# 0  Why are Pringles shaped like a saddle?
class Q0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (wx(self, 'shaped') - 0.05, 'pop', 0.4), (wx(self, 'like') - 0.06, 'ding', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.08, 640, 1180)]
    def plate(self):
        return can_aisle_plate()
    def dyn(self, img, t):
        sa = wx(self, 'like') - 0.06
        tx, ty = hero_chip(img, t)
        # ring on the raised tip (the curve)
        ring(img, tx - 90, ty + 20, 170, t, -0.4)
        arrow(img, tx - 380, ty + 330, tx - 200, ty + 140, t, -0.3)
        P(img, PGIRL, 1050, 2260, t, 'think' if t < sa else 'shocked', arm_l=140 + 6 * math.sin(t * 7), arm_r=25 if t < sa else 160,
          scale=1.0, look_dir=-1)
        if t >= sa:
            u = ease_back(clamp01((t - sa) / 0.3), 2.2)
            put(img, horse_saddle(460), 270, 1720, 0.4 + 0.6 * u, -6)

# 1  Nope, it's not just to look cool.
class Q1(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'just') - 0.05, 'chime', 0.3), (wx(self, 'look') - 0.05, 'buzzer', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.1, 640, 1250), (wx(self, 'look') - 0.05, 1.2, 1.25, 640, 1180)]
    def plate(self):
        return bedroom_plate()
    def dyn(self, img, t):
        co = wx(self, 'look') - 0.05
        a = P(img, PCOOL, 700, 2160, t, 'happy' if t < co else 'nervous', arm_l=120, arm_r=20, scale=1.05, bob=0.6)
        hx, hy = a['head']
        sunglasses(img, hx, hy - 10, 190)
        rx, ry = a['hand_l']
        put(img, crisp_sp(360, round(20 + 15 * math.sin(t * 3)), 50, seed=3), rx - 40, ry - 110, 1.0, -15)
        if t < co:
            for k in range(3):
                sparkle(img, rx - 160 + k * 60, ry - 300 + k * 60, 34, t + k)
        red_x(img, hx, hy + 10, t, co, 200)

# 2  In the 1950s, people complained their bagged chips showed up broken and stale.
class Q2(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'complained') - 0.05, 'buzzer', 0.25), (wx(self, 'bagged') - 0.05, 'rustle', 0.45),
                (wx(self, 'broken') - 0.05, 'crack', 0.5), (wx(self, 'and') - 0.1, 'bloop', 0.3)]
    def shots(self):
        br = wx(self, 'broken') - 0.05
        return [(0.0, 1.0, 1.05, CX, 1200), (wx(self, 'bagged') - 0.05, 1.12, 1.16, 760, 1300), (br, 1.2, 1.24, 820, 1300)]
    def plate(self):
        return kitchen_plate()
    def dyn(self, img, t):
        cp = wx(self, 'complained') - 0.05
        bg = wx(self, 'bagged') - 0.05
        br = wx(self, 'broken') - 0.05
        st = wx(self, 'and') - 0.1
        expr = 'happy' if t < cp else ('angry' if t < br else ('shocked' if t < st else 'sad'))
        a = P(img, MOM50, 400, 2200, t, expr, talk=talk_frame(t) and cp <= t < bg + 0.6, arm_l=20, arm_r=150, scale=1.0, look_dir=1)
        # small table with a bowl on the right
        d = ImageDraw.Draw(img)
        d.rectangle([760, 1720, 1240, 1760], fill=(205, 160, 110))
        d.rectangle([760, 1760, 1240, 1800], fill=(160, 110, 70))
        for x in (790, 1190):
            d.rectangle([x, 1800, x + 24, 2120], fill=(140, 95, 60))
        d.chord([840, 1600, 1160, 1730], 0, 180, fill=(250, 250, 245), outline=(190, 190, 200), width=6)
        # she holds the bag up and tips it: broken pieces pour into the bowl
        hx, hy = a['hand_r']
        tip = ease_in_out(clamp01((t - bg) / 0.5)) if t >= bg else 0.0
        put(img, bag_sp(340, (60, 130, 210), None, False, seed=2), hx + 170 + 100 * tip, hy - 120 + 40 * tip, 1.0, -tip * 110)
        if t >= bg + 0.3:
            for k in range(10):
                tk = bg + 0.35 + k * 0.12
                if t < tk:
                    continue
                u = clamp01((t - tk) / 0.45)
                x = hx + 330 + ((k * 53) % 160) + 120 * u
                y = hy - 60 + (1680 - hy + 60) * u * u - (k % 3) * 18 * (u >= 1)
                sp = crisp_sp(150, k * 37, 40, seed=k, wedge=((k * 71) % 360, (k * 71) % 360 + 100 + (k % 3) * 40))
                put(img, sp, x, y, 1.0, k * 33 + 200 * (1 - u))
        stink(img, hx + 300, hy - 160, t, st)

# 3  So a chemist at Procter and Gamble tried a wild idea: chips stacked in a tube.
class Q3(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'chemist') - 0.05, 'pop', 0.35), (wx(self, 'idea') - 0.05, 'ding', 0.45),
                (wx(self, 'stacked') - 0.05, 'rattle', 0.35), (wx(self, 'in') - 0.08, 'thud', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.06, 600, 1250), (wx(self, 'chips') - 0.05, 1.1, 1.16, 760, 1150)]
    def plate(self):
        return lab_plate()
    def dyn(self, img, t):
        idd = wx(self, 'idea') - 0.05
        ch = wx(self, 'chips') - 0.05
        tu = wx(self, 'in') - 0.08
        a = P(img, CHEMIST, 380, 2170, t, 'think' if t < idd else ('happy' if t < tu else 'proud'), talk=talk_frame(t) and t < ch,
              arm_l=20, arm_r=40 if t < idd else 150, scale=1.0, look_dir=1)
        hx, hy = a['head']
        bulb(img, hx + 40, hy - 260, t, idd)
        if t < idd + 0.25:
            # the old way: a bag full of broken bits on the bench
            put(img, bag_sp(320, (60, 130, 210), None, False, seed=2), 930, 900, 1.0, -8)
            for k in range(5):
                put(img, crisp_sp(130, k * 50, 40, seed=k, wedge=(k * 60, k * 60 + 130)), 820 + k * 60, 1130 - (k % 2) * 20, 1.0, k * 40)
            if t >= idd - 0.6:
                red_x(img, 930, 950, t, idd - 0.6, 150)
        else:
            u = ease_back(clamp01((t - idd - 0.25) / 0.3), 2)
            if u < 1:
                put(img, can_sp(380, 900, lid=False, badge=False), 930, 1030, 0.3 + 0.7 * u)
            else:
                can_cut(img, 930, 560, 380, 900, n=11, t=t, drop_t0=ch, per=0.1)
        if t >= tu:
            ring(img, 930, 1010, 330, t, tu, col=(250, 200, 40))

# 4  But to stack, every chip had to be the exact same shape.
class Q4(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'stack') - 0.05, 'crack', 0.4), (wx(self, 'every') + 0.3, 'buzzer', 0.3),
                (wx(self, 'exact') - 0.05, 'rattle', 0.3), (wx(self, 'same') - 0.05, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1150), (wx(self, 'exact') - 0.05, 1.1, 1.14, CX, 1120)]
    def plate(self):
        return lab_plate()
    def dyn(self, img, t):
        sk = wx(self, 'stack') - 0.05
        fl = wx(self, 'every') + 0.3
        ex = wx(self, 'exact') - 0.05
        sm = wx(self, 'same') - 0.05
        panel(img, 70, 560, 1226, 1330, (255, 252, 242))
        d = ImageDraw.Draw(img)
        d.line([(110, 1240), (590, 1240)], fill=(120, 110, 100), width=10)
        d.line([(706, 1240), (1186, 1240)], fill=(120, 110, 100), width=10)
        # left: random shapes wobble, then topple
        fall = ease_in_out(clamp01((t - fl) / 0.5)) if t >= fl else 0.0
        for k in range(6):
            y = 1190 - k * 80
            wob = (6 + k * 3) * math.sin(t * 7 + k) * (1 - fall)
            sp = crisp_sp(170 + (k * 37) % 90, (k * 67) % 180, 30 + (k * 23) % 50, seed=k, wedge=None if k % 2 else ((k * 50) % 360, (k * 50) % 360 + 250))
            x = 340 + (k % 3 - 1) * 30 + fall * (60 + k * 45)
            yy = y + fall * (k * 75)
            put(img, sp, x, min(yy, 1200), 1.0, wob + fall * (40 + k * 25))
        red_x(img, 340, 900, t, fl + 0.1, 140)
        # right: identical saddles nest into a tidy stack
        if t >= ex - 0.2:
            chip = crisp_sp(300, 0, 74, seed=1)
            for k in range(9):
                tk = ex - 0.2 + k * 0.07
                if t < tk:
                    break
                u = ease_out(clamp01((t - tk) / 0.15))
                put(img, chip, 946, 1195 - k * 40 - (1 - u) * 300)
        check_mark(img, 946, 700, t, sm, 90)
        P(img, PGIRL, 648, 2260, t, 'think' if t < sm else 'happy', arm_l=30 if t < sm else 150, arm_r=30 if t < sm else 150, scale=0.85, bob=0.5)

# 5  That curve is a hyperbolic paraboloid, and it makes a thin chip way stronger.
class Q5(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'curve') - 0.05, 'pop', 0.35), (wx(self, 'hyperbolic') - 0.05, 'riser', 0.3),
                (wx(self, 'thin') - 0.05, 'swipe', 0.25), (wx(self, 'way') - 0.12, 'thud', 0.5)]
    def shots(self):
        th = wx(self, 'thin') - 0.05
        return [(0.0, 1.0, 1.06, CX, 1100), (th, 1.08, 1.12, 700, 1150)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        hy_ = wx(self, 'hyperbolic') - 0.05
        th = wx(self, 'thin') - 0.05
        so = wx(self, 'way') - 0.12
        hl = 1.0 if t >= hy_ else 0.0
        if t < th:
            mesh_saddle(img, 660, 760, 330, 20 + t * 14, 58, 0.42, hl)
            if t >= hy_:
                arrow(img, 1060, 780, 1060, 560, t, hy_ + 0.2, col=(50, 170, 80))
                arrow(img, 660, 1000, 660, 1110, t, hy_ + 0.5, col=(50, 120, 220))
        a = P(img, TEACHER, 300, 2240, t, 'happy' if t < so else 'proud', talk=talk_frame(t) and t < th, arm_l=20,
              arm_r=135 if t < so else 170, scale=0.95, look_dir=1)
        if t >= th:
            # real thin chip on the desk; a weight lands on it and it holds
            put(img, crisp_sp(640, 0, 74, seed=4), 680, 960)
            if t >= so - 0.25:
                u = ease_out(clamp01((t - so + 0.25) / 0.25))
                sq = 1.0 if u < 1 else 1 + 0.04 * math.sin((t - so) * 30) * max(0, 1 - (t - so) * 3)
                put(img, dumbbell(300), 680, 870 - (1 - u) * 450, sq)
            check_mark(img, 1060, 640, t, so + 0.25, 85)

# 6  Here's the twist: Pringles aren't sliced potatoes.
class Q6(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'twist') - 0.05, 'riser', 0.35), (wx(self, 'sliced') - 0.25, 'tick', 0.4),
                (wx(self, "aren't") - 0.05, 'scratch', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1200), (wx(self, "aren't") - 0.05, 1.15, 1.2, 600, 1200)]
    def plate(self):
        return counter_plate(0)
    def dyn(self, img, t):
        ar = wx(self, "aren't") - 0.05
        cutting_board(img, 560, 1080, 900, 420)
        put(img, potato_sp(380), 440, 1050)
        # knife chops, slices pile up
        n = int(clamp01(t / 1.6) * 6)
        for k in range(n):
            put(img, slice_sp(150), 700 + k * 34, 1110 - k * 8, 1.0, -10 + k * 4)
        kx = 610 + 10 * math.sin(t * 14)
        ky = 930 + 40 * abs(math.sin(t * 7))
        put(img, knife(480), kx + 120, ky, 1.0, -60)
        red_x(img, 680, 1070, t, ar, 220)
        P(img, PGIRL, 990, 2230, t, 'think' if t < ar else 'shocked', arm_l=60 if t < ar else 160, arm_r=20 if t < ar else 160,
          scale=0.95, look_dir=-1)

# 7  They're dough made from dried potato flakes, pressed onto curved molds and fried.
class Q7(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'dough') - 0.05, 'bloop', 0.4), (wx(self, 'flakes') - 0.05, 'rustle', 0.4),
                (wx(self, 'pressed') - 0.05, 'thud', 0.45), (wx(self, 'molds') - 0.05, 'pop', 0.35), (wx(self, 'and') - 0.08, 'sizzle', 0.55)]
    def shots(self):
        pr = wx(self, 'pressed') - 0.05
        fr = wx(self, 'and') - 0.08
        return [(0.0, 1.0, 1.05, CX, 1100), (pr, 1.08, 1.12, CX, 1050), (fr, 1.12, 1.18, 700, 1080)]
    def plate(self):
        return factory_plate()
    def dyn(self, img, t):
        pr = wx(self, 'pressed') - 0.05
        fr = wx(self, 'and') - 0.08
        d = ImageDraw.Draw(img)
        if t < pr:
            # hopper drops flakes into a dough sheet that rolls along a belt
            d.polygon([(760, 420), (1100, 420), (980, 640), (880, 640)], fill=(170, 176, 186), outline=(110, 115, 125))
            d.rectangle([880, 640, 980, 680], fill=(140, 146, 156))
            for k in range(22):
                ph = (t * 1.6 + k / 22) % 1
                x = 905 + ((k * 37) % 50) + 10 * math.sin(k)
                y = 680 + ph * 300
                d.ellipse([x - 9, y - 6, x + 9, y + 6], fill=(245, 225, 170))
            conveyor(img, 1040, t, 200)
            d = ImageDraw.Draw(img)
            d.rectangle([0, 990, PW, 1042], fill=(238, 215, 160))
            for k in range(8):
                x = (k * 170 + t * 200) % (PW + 170) - 85
                if x < 900:
                    d.ellipse([x - 70, 998, x + 70, 1034], outline=(200, 160, 100), width=5)
            rl = ImageDraw.Draw(img)
            rl.ellipse([560, 880, 760, 990], fill=(200, 205, 212), outline=(120, 125, 135), width=6)
        elif t < fr:
            conveyor(img, 1040, t, 0)
            for k in range(4):
                x = 230 + k * 280
                put(img, mold_sp(250), x, 990)
                u = clamp01((t - pr - k * 0.12) / 0.25)
                put(img, crisp_sp(250, 0, 62, seed=k), x, 960 - (1 - ease_out(u)) * 250)
            # press plate comes down
            u = abs(math.sin((t - pr) * 4))
            d = ImageDraw.Draw(img)
            d.rectangle([90, 700 + 140 * u, 1210, 750 + 140 * u], fill=(120, 125, 135))
            d.rectangle([620, 440, 680, 700 + 140 * u], fill=(150, 155, 165))
        else:
            # fryer
            d.rectangle([180, 880, 1120, 1180], fill=(170, 176, 186), outline=(110, 115, 125), width=8)
            d.rectangle([210, 910, 1090, 1030], fill=(220, 160, 50))
            for k in range(26):
                ph = (t * 2.5 + k * 0.37) % 1
                x = 230 + (k * 97) % 840
                r = 6 + 12 * ph
                d.ellipse([x - r, 940 - r + (k % 3) * 25, x + r, 940 + r + (k % 3) * 25], outline=(255, 240, 180), width=4)
            for k in range(4):
                put(img, crisp_sp(220, 0, 62, seed=k), 320 + k * 220, 930 + 6 * math.sin(t * 9 + k))
            steam(img, 650, 840, t, 4)
        P(img, FWORKER, 1030, 2200, t, 'happy' if t < fr else 'proud', talk=False, arm_l=110 + 10 * math.sin(t * 5), arm_r=20,
          scale=0.9, look_dir=-1)

# 8  So in 1975, regulators said they couldn't just be called potato chips.
class Q8(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, '1975') - 0.05, 'pop', 0.4), (wx(self, 'regulators') - 0.05, 'riser', 0.3),
                (wx(self, "couldn't") - 0.05, 'thud', 0.55), (wx(self, 'called') - 0.05, 'buzzer', 0.35)]
    def shots(self):
        cn = wx(self, "couldn't") - 0.05
        return [(0.0, 1.0, 1.05, CX, 1150), (wx(self, 'regulators') - 0.05, 1.08, 1.12, 620, 1100), (cn, 1.15, 1.2, 700, 1100)]
    def plate(self):
        return office_plate()
    def dyn(self, img, t):
        yr = wx(self, '1975') - 0.05
        rg = wx(self, 'regulators') - 0.05
        cn = wx(self, "couldn't") - 0.05
        ca = wx(self, 'called') - 0.05
        if t >= yr:
            u = ease_back(clamp01((t - yr) / 0.3), 2)
            put(img, calendar(260, 'YEAR', '1975'), 400, 720, 0.5 + 0.5 * u, -5)
        a = P(img, REGUL, 400, 2220, t, 'smile' if t < rg else ('angry' if t < ca else 'proud'), talk=talk_frame(t) and rg <= t < ca,
              arm_l=20, arm_r=120 if t >= rg else 40, scale=1.0, look_dir=1)
        pedestal(img, 880, 1330, 360, 1000)
        put(img, can_sp(200, 480, label='POTATO\nCHIPS'), 880, 1330 - 262)
        # regulator's stamp hovers, then slams onto the can's label
        if t >= rg:
            yy = 920 if t >= cn else 660 - 50 * math.sin((t - rg) * 6)
            if t < ca:
                put(img, stamp_sp(170), 880, yy)
        red_x(img, 880, 1080, t, ca, 150)

# 9  They became potato crisps, and every single one is molded into a saddle.
class Q9(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'crisps') - 0.05, 'ding', 0.4), (wx(self, 'every') - 0.05, 'pop', 0.35),
                (wx(self, 'molded') - 0.05, 'swipe' if False else 'riser', 0.3), (wx(self, 'into') - 0.05, 'pop', 0.4)]
    def shots(self):
        mo = wx(self, 'molded') - 0.05
        return [(0.0, 1.0, 1.05, CX, 1150), (mo, 1.0, 1.08, 640, 1180)]
    def plate(self):
        return can_aisle_plate()
    def dyn(self, img, t):
        cr = wx(self, 'crisps') - 0.05
        ev = wx(self, 'every') - 0.05
        mo = wx(self, 'molded') - 0.05
        if t < mo:
            put(img, can_sp(280, 700, label='POTATO\nCRISPS' if t >= cr else None), 420, 1010)
            if t >= cr:
                sparkle(img, 600, 700, 50, t)
            # chips pop out of the open tube
            if t >= ev:
                for k in range(4):
                    tk = ev + k * 0.15
                    if t < tk:
                        continue
                    u = clamp01((t - tk) / 0.5)
                    put(img, crisp_sp(200, k * 30, 50, seed=k), 420 + (k - 1.5) * 130 * u, 640 - 260 * math.sin(u * math.pi * 0.8), 1.0, k * 20)
            P(img, PGIRL, 980, 2230, t, 'happy', talk=False, arm_l=120, arm_r=30, scale=1.0, look_dir=-1)
        else:
            tx, ty = hero_chip(img, t)
            ring(img, tx - 90, ty + 20, 170, t, mo + 0.45)
            P(img, PGIRL, 1050, 2260, t, 'proud', arm_l=140, arm_r=160, scale=1.0, look_dir=-1)

# ================================================================ PEN CAP props (generic stand-ins, no logos)
CAPB = (40, 95, 205)
INKB = (30, 60, 170)

_CAPS = {}
def cap_sp(w=300, h=900, col=CAPB, hole=True, clip=True, bite=0.0):
    """generic ballpoint pen cap, 3/4 view from slightly above: top ellipse (with the tiny hole), tapered body, side clip."""
    key = (w, h, col, hole, clip, round(bite, 2))
    if key in _CAPS:
        return _CAPS[key]
    s = SS
    eh = w * 0.34
    pad = w * 0.3
    im, d = _ss(w + pad * 2, h + eh)
    W_, e = w * s, eh * s
    x0 = pad * s
    H_ = (h + eh) * s
    n = 50
    wt = 0.8
    xl = x0 + W_ * (1 - wt) / 2
    for k in range(n):
        u = (k + 0.5) / n
        f = 0.55 + 0.6 * math.sin(math.pi * u) ** 0.8 + (0.22 if 0.24 < u < 0.33 else 0)
        c = tuple(min(255, int(v * f)) for v in col)
        xt = xl + W_ * wt * k / n
        xb = x0 + W_ * k / n
        d.polygon([(xt, e * wt / 2), (xt + W_ * wt / n + 1, e * wt / 2), (xb + W_ / n + 1, H_ - e / 2), (xb, H_ - e / 2)], fill=c)
    d.ellipse([x0, H_ - e, x0 + W_, H_ - 1], fill=dk(col, 0.5))
    d.ellipse([x0 + W_ * 0.14, H_ - e * 0.78, x0 + W_ * 0.86, H_ - e * 0.22], fill=(20, 22, 30))
    if bite > 0:
        for k in range(4):
            bx = x0 + W_ * (0.15 + k * 0.22)
            d.ellipse([bx - W_ * 0.07, H_ - e * 0.9 - W_ * 0.05 * bite, bx + W_ * 0.07, H_ - e * 0.4], fill=dk(col, 0.4))
    d.ellipse([xl, 0, xl + W_ * wt, e * wt], fill=lt(col, 0.25), outline=dk(col, 0.7), width=int(3 * s))
    d.ellipse([xl + W_ * 0.08, e * 0.1, xl + W_ * 0.42, e * 0.4], fill=lt(col, 0.45))
    if hole:
        hw, hh = W_ * 0.27, e * 0.42
        cx_, cy_ = x0 + W_ / 2, e * wt / 2
        d.ellipse([cx_ - hw / 2, cy_ - hh / 2, cx_ + hw / 2, cy_ + hh / 2], fill=(12, 14, 22), outline=dk(col, 0.55), width=int(3 * s))
    if clip:
        cx0 = xl + W_ * wt * 0.84
        d.rounded_rectangle([cx0, e * 0.25, cx0 + W_ * 0.2, e * 0.8], int(W_ * 0.05), fill=dk(col, 0.85))
        d.rounded_rectangle([cx0 + W_ * 0.06, e * 0.5, cx0 + W_ * 0.22, H_ * 0.62], int(W_ * 0.08), fill=lt(col, 0.1), outline=dk(col, 0.6), width=int(3 * s))
        d.ellipse([cx0 + W_ * 0.02, H_ * 0.58, cx0 + W_ * 0.27, H_ * 0.66], fill=lt(col, 0.15), outline=dk(col, 0.6), width=int(3 * s))
        d.line([(cx0 + W_ * 0.11, e * 0.7), (cx0 + W_ * 0.11, H_ * 0.56)], fill=lt(col, 0.45), width=int(5 * s))
    out = _down(im)
    _CAPS[key] = out
    return out

def cap_hole_xy(cx, cy, w, h, scale=1.0):
    """screen position of the cap's top hole when cap_sp(w, h) is put() centered at (cx, cy)"""
    eh = w * 0.34
    return cx, cy + (eh * 0.4 - (h + eh) / 2) * scale

_PENS = {}
def pen_sp(L=1000, th=110, side_hole=True, ink=0.8, capped=False, col=CAPB):
    """generic clear stick pen, horizontal, writing tip on the LEFT; clear barrel shows the ink tube."""
    key = (L, th, side_hole, round(ink, 2), capped, col)
    if key in _PENS:
        return _PENS[key]
    s = SS
    im, d = _ss(L, th * 1.6)
    Ls, T = L * s, th * s
    cy = T * 0.8
    tipL = Ls * 0.13
    bx0, bx1 = tipL, Ls - Ls * 0.04
    # ink tube inside (behind the clear barrel)
    d.rectangle([tipL * 0.6, cy - T * 0.09, bx1 - Ls * 0.02, cy + T * 0.09], fill=(235, 238, 245))
    d.rectangle([tipL * 0.6, cy - T * 0.09, tipL * 0.6 + (bx1 - tipL * 0.6) * ink, cy + T * 0.09], fill=INKB)
    # clear barrel: translucent with highlights
    bar = Image.new('RGBA', im.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    hx = [(bx0, cy - T * 0.5), (bx1, cy - T * 0.5), (bx1, cy + T * 0.5), (bx0, cy + T * 0.5)]
    bd.polygon(hx, fill=(200, 225, 245, 95), outline=(150, 175, 200, 255))
    bd.line([(bx0, cy - T * 0.22), (bx1, cy - T * 0.22)], fill=(255, 255, 255, 170), width=int(8 * s))
    bd.line([(bx0, cy + T * 0.25), (bx1, cy + T * 0.25)], fill=(150, 180, 210, 120), width=int(3 * s))
    bd.line([(bx0, cy - T * 0.38), (bx1, cy - T * 0.38)], fill=(255, 255, 255, 120), width=int(3 * s))
    im.alpha_composite(bar)
    d = ImageDraw.Draw(im)
    # end plug (right)
    d.rounded_rectangle([bx1 - Ls * 0.01, cy - T * 0.42, Ls - 1, cy + T * 0.42], int(T * 0.15), fill=col, outline=dk(col, 0.6), width=int(3 * s))
    # tip cone (white plastic) + metal point (left)
    d.polygon([(bx0, cy - T * 0.5), (bx0, cy + T * 0.5), (tipL * 0.35, cy + T * 0.13), (tipL * 0.35, cy - T * 0.13)], fill=(245, 245, 248), outline=(180, 180, 190))
    d.polygon([(tipL * 0.35, cy - T * 0.12), (tipL * 0.35, cy + T * 0.12), (2, cy)], fill=(190, 195, 205), outline=(120, 125, 135))
    if side_hole:
        hxp = bx0 + (bx1 - bx0) * 0.55
        r = T * 0.11
        d.ellipse([hxp - r, cy - T * 0.36 - r, hxp + r, cy - T * 0.36 + r], fill=(20, 25, 35), outline=(120, 140, 160), width=int(2 * s))
    if capped:
        cl = Ls * 0.24
        d.rounded_rectangle([0, cy - T * 0.58, cl, cy + T * 0.58], int(T * 0.25), fill=col, outline=dk(col, 0.6), width=int(3 * s))
        d.rounded_rectangle([cl * 0.1, cy - T * 0.8, cl * 0.9, cy - T * 0.58], int(T * 0.1), fill=lt(col, 0.1), outline=dk(col, 0.6), width=int(3 * s))
    out = _down(im)
    _PENS[key] = out
    return out

def pen_side_hole_xy(cx, cy, L, th):
    """screen position of the side hole when pen_sp(L, th) is put() centered at (cx, cy)"""
    tipL = L * 0.13
    bx0, bx1 = tipL, L - L * 0.04
    hxp = bx0 + (bx1 - bx0) * 0.55
    return cx - L / 2 + hxp, cy - th * 0.8 + th * 0.8 - th * 0.36

def marker_sp(w=420, h=330, col=(250, 150, 40)):
    """fat marker cap (too big to swallow), 3/4 view"""
    return cap_sp(w, h, col, hole=False, clip=False)

def air_flow(img, pts, t, n=10, col=(120, 200, 255), r=14, speed=0.8):
    """dots travelling along a polyline"""
    d = ImageDraw.Draw(img)
    seg = [math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]) for k in range(len(pts) - 1)]
    tot = sum(seg)
    for k in range(n):
        u = ((t * speed + k / n) % 1) * tot
        for j, sl in enumerate(seg):
            if u <= sl:
                f = u / max(1, sl)
                x = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f
                y = pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f
                break
            u -= sl
        d.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=(255, 255, 255))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)

def thought(img, cx, cy, w, h, t, t0):
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 2)
    d = ImageDraw.Draw(img)
    ww, hh = w * u, h * u
    d.ellipse([cx - ww / 2 - 6, cy - hh / 2 - 6, cx + ww / 2 + 6, cy + hh / 2 + 6], fill=(60, 60, 70))
    d.ellipse([cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2], fill=(255, 255, 255))
    for k, (dx, dy, r) in enumerate(((-w * 0.25, h * 0.62, 30), (-w * 0.36, h * 0.82, 18))):
        d.ellipse([cx + dx * u - r * u, cy + dy * u - r * u, cx + dx * u + r * u, cy + dy * u + r * u], fill=(255, 255, 255), outline=(60, 60, 70), width=4)

def globe(img, cx, cy, r, t):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=(60, 60, 70))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(80, 160, 230))
    off = (t * 60) % (r * 2)
    for k in range(-1, 3):
        x = cx - r + off + k * r * 1.2 - r
        d.ellipse([x, cy - r * 0.5, x + r * 0.7, cy + r * 0.1], fill=(90, 190, 110))
        d.ellipse([x + r * 0.3, cy + r * 0.05, x + r * 0.8, cy + r * 0.6], fill=(90, 190, 110))
    m = Image.new('L', img.size, 0)
    # re-mask continents outside the circle by redrawing the frame ring
    d.ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], outline=(60, 60, 70), width=8)

def hero_cap(img, t, cx=560, cy=1290, w=430, h=1080, bite=0.0):
    sc = 1.0 + 0.015 * math.sin(t * 2.0)
    yy = cy + 8 * math.sin(t * 1.7)
    floor_shadow(img, cx, yy + (h + w * 0.34) / 2 * sc + 30, w * 0.8, 0.35)
    put(img, cap_sp(w, h, bite=bite), cx, yy, sc)
    return cap_hole_xy(cx, yy, w, h, sc)

SGIRL = dict(PRESETS['girl'], top=(250, 120, 170))
SBOY = dict(PRESETS['boy'], skin='medium', hair='messy', hair_color=(30, 25, 20), top=(70, 170, 120), hat=None)
SKID2 = dict(PRESETS['girl'], skin='brown', hair='curly', hair_color=(30, 20, 15), top=(250, 190, 60), bottom=(70, 90, 150))
NURSE = dict(PRESETS['woman'], skin='light', hair='bun', hair_color=(120, 80, 50), top=(120, 200, 200), dress=False, bottom=(120, 200, 200))
OFFICIAL = dict(PRESETS['boss'], skin='dark', hair='short', hair_color=(30, 25, 25), top=(70, 75, 95), tie=(200, 60, 60), glasses=True)

# 0  Why does your pen cap have a tiny hole in the top?
class N0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (wx(self, 'tiny') - 0.05, 'pop', 0.4), (wx(self, 'hole') - 0.04, 'ding', 0.4), (wx(self, 'top') - 0.05, 'tick', 0.3)]
    def shots(self):
        return [(0.0, 1.0, 1.1, 600, 1120)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        ho = wx(self, 'hole') - 0.04
        school_desk(img, 560, 1990, 860)
        hx, hy = hero_cap(img, t, 520, 1400, 330, 1180)
        ring(img, hx, hy, 105, t, -0.4)
        arrow(img, hx + 330, hy + 260, hx + 120, hy + 70, t, -0.3)
        P(img, SGIRL, 1080, 2280, t, 'think' if t < ho else 'shocked', arm_l=150 + 6 * math.sin(t * 7), arm_r=20 if t < ho else 160,
          scale=1.0, look_dir=-1)

# 1  Nope, it's not to keep the ink from drying out.
class N1(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'ink') - 0.05, 'bloop', 0.35), (wx(self, 'drying') - 0.05, 'wind', 0.3), (wx(self, 'out') - 0.02, 'buzzer', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.1, 640, 1250), (wx(self, 'drying') - 0.05, 1.15, 1.2, 640, 1100)]
    def plate(self):
        return bedroom_plate()
    def dyn(self, img, t):
        ik = wx(self, 'ink') - 0.05
        no = wx(self, 'out') - 0.02
        a = P(img, SBOY, 380, 2230, t, 'think' if t < no else 'nervous', talk=False, arm_l=20, arm_r=120, scale=1.0, look_dir=1)
        rx, ry = a['hand_r']
        put(img, pen_sp(520, 60, capped=True), rx + 120, ry - 30, 1.0, 25)
        thought(img, 860, 860, 560, 420, t, 0.15)
        if t >= 0.35:
            # inside the bubble: a dried-out pen tip scratching a blank line
            put(img, pen_sp(500, 80, ink=0.15), 900 + 30 * math.sin(t * 9), 800, 1.0, 20)
            d = ImageDraw.Draw(img)
            d.line([(640, 970), (1080, 970)], fill=(150, 150, 165), width=6)
            if t >= ik:
                for k in range(5):
                    x = 680 + k * 80
                    d.line([(x, 945), (x + 40, 935)], fill=(170, 180, 220), width=5)
        red_x(img, 860, 860, t, no, 230)

# 2  Pen caps get chewed on a lot in class, and once in a while, someone breathes one in by accident.
class N2(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'chewed') - 0.03, 'crack', 0.35), (wx(self, 'lot') - 0.05, 'crack', 0.3),
                (wx(self, 'once') - 0.05, 'tick', 0.3), (wx(self, 'breathes') - 0.05, 'riser', 0.4), (wx(self, 'accident') - 0.05, 'thud', 0.4)]
    def shots(self):
        br = wx(self, 'breathes') - 0.05
        return [(0.0, 1.0, 1.05, CX, 1250), (wx(self, 'once') - 0.05, 1.08, 1.12, 520, 1200), (br, 1.25, 1.3, 520, 1050)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        ch = wx(self, 'chewed') - 0.03
        on = wx(self, 'once') - 0.05
        br = wx(self, 'breathes') - 0.05
        # classmate in the back, at her desk
        P(img, SKID2, 1060, 2050, t, 'happy' if t < br else 'shocked', arm_l=20 if t < br else 150, arm_r=20 if t < br else 150, scale=0.75, look_dir=-1)
        school_desk(img, 1060, 1720, 380)
        a = P(img, SBOY, 500, 2300, t, 'happy' if t < on else ('think' if t < br else 'shocked'), arm_l=20, arm_r=150, scale=1.05, bob=0.4, look_dir=1)
        school_desk(img, 520, 1900, 700)
        hx, hy = a['head']
        # pen held to the mouth, cap bobbing as he chews
        chew = abs(math.sin(t * 9)) * 14 if ch <= t < br else 0
        if t < br:
            put(img, pen_sp(460, 58, capped=True), hx + 220, hy + 70 + chew, 1.0, 12)
        else:
            u = ease_out(clamp01((t - br) / 0.35))
            put(img, pen_sp(460, 58, capped=False), hx + 300, hy + 140, 1.0, 12)
            put(img, cap_sp(70, 150), hx + 60 + 50 * (1 - u), hy + 60, 1.0, 80 * (1 - u))
            ring(img, hx + 60, hy + 60, 120, t, br + 0.3)
        if t >= ch:
            for k in range(3):
                if ch <= t < br:
                    sparkle(img, hx + 120 + k * 50, hy - 60 - k * 30, 20, t + k, col=(255, 255, 255))

# 3  That tiny hole lets air pass through the cap, so it can't fully block their airway.
class N3(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'hole') - 0.05, 'pop', 0.35), (wx(self, 'air') - 0.05, 'wind', 0.45),
                (wx(self, "can't") - 0.05, 'thud', 0.35), (wx(self, 'airway') - 0.05, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1150), (wx(self, 'air') - 0.05, 1.08, 1.12, 640, 1000)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        ar = wx(self, 'air') - 0.05
        ok = wx(self, 'airway') - 0.05
        panel(img, 120, 420, 1176, 1300, (250, 252, 255))
        d = ImageDraw.Draw(img)
        # a simple tube (the pipe air travels through) with the cap sitting inside it
        d.rounded_rectangle([200, 700, 1100, 1020], 160, fill=(255, 215, 215), outline=(220, 120, 130), width=10)
        put(img, cap_sp(200, 220, clip=False), 650, 860, 1.0, 90)
        if t >= ar:
            air_flow(img, [(230, 860), (530, 860), (780, 860), (1080, 860)], t, n=9, r=15, speed=0.9)
        else:
            ring(img, 650 - 140, 860, 70, t, wx(self, 'hole') - 0.05)
        check_mark(img, 1020, 560, t, ok, 85)
        P(img, NURSE, 300, 2250, t, 'happy' if t < ok else 'proud', talk=talk_frame(t), arm_l=20, arm_r=140 + 8 * math.sin(t * 4), scale=0.95, look_dir=1)
        P(img, SBOY, 1000, 2250, t, 'think' if t < ar else 'happy', arm_l=20, arm_r=20, scale=0.85, look_dir=-1)

# 4  Wait, then why is there a hole on the side of a clear pen?
class N4(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'Wait') - 0.02, 'scratch', 0.4), (wx(self, 'side') - 0.05, 'pop', 0.4), (wx(self, 'clear') - 0.05, 'ding', 0.35)]
    def shots(self):
        sd = wx(self, 'side') - 0.05
        return [(0.0, 1.0, 1.06, CX, 1250), (sd, 1.18, 1.24, 700, 950)]
    def plate(self):
        return living_plate()
    def dyn(self, img, t):
        sd = wx(self, 'side') - 0.05
        a = P(img, SGIRL, 380, 2260, t, 'shocked' if t < 0.6 else ('think' if t < sd else 'shocked'), arm_l=20, arm_r=150, scale=1.05, look_dir=1)
        L, th = 860, 120
        cx, cy = 760, 900 + 6 * math.sin(t * 2)
        put(img, pen_sp(L, th), cx, cy)
        sx, sy = pen_side_hole_xy(cx, cy, L, th)
        ring(img, sx, sy, 70, t, sd)
        arrow(img, sx + 160, sy - 260, sx + 30, sy - 70, t, sd + 0.15)

# 5  That one really is for the pen: it balances the air pressure, so the ink flows and doesn't leak.
class N5(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'pen') - 0.05, 'ding', 0.35), (wx(self, 'balances') - 0.05, 'wind', 0.45),
                (wx(self, 'flows') - 0.05, 'squeak', 0.35), (wx(self, 'leak') - 0.05, 'chime', 0.4)]
    def shots(self):
        fl = wx(self, 'flows') - 0.05
        return [(0.0, 1.0, 1.05, CX, 1100), (wx(self, 'balances') - 0.05, 1.1, 1.14, 760, 900), (fl, 1.05, 1.1, 640, 1000)]
    def plate(self):
        return lab_plate()
    def dyn(self, img, t):
        ba = wx(self, 'balances') - 0.05
        fl = wx(self, 'flows') - 0.05
        lk = wx(self, 'leak') - 0.05
        panel(img, 80, 480, 1216, 1290, (255, 252, 242))
        L, th = 1040, 150
        cx, cy = 650, 760
        ink = 0.85 - 0.15 * clamp01((t - fl) / 1.5) if t >= fl else 0.85
        put(img, pen_sp(L, th, ink=ink), cx, cy)
        sx, sy = pen_side_hole_xy(cx, cy, L, th)
        if t >= ba:
            air_flow(img, [(sx, sy - 200), (sx, sy + 20), (sx + 260, sy + 70)], t, n=6, r=13, speed=1.0)
        # tip writes on paper
        d = ImageDraw.Draw(img)
        d.rectangle([140, 960, 1150, 1180], fill=(255, 255, 255), outline=(210, 210, 220), width=4)
        for k in range(3):
            d.line([(160, 1010 + k * 60), (1130, 1010 + k * 60)], fill=(180, 210, 240), width=3)
        if t >= fl:
            u = clamp01((t - fl) / 1.2)
            pts = [(200 + x, 1060 + 22 * math.sin(x / 28)) for x in range(0, int(800 * u), 8)]
            if len(pts) > 1:
                d.line(pts, fill=INKB, width=9)
        check_mark(img, 1100, 560, t, lk, 80)
        P(img, CHEMIST, 1020, 2270, t, 'happy' if t < lk else 'proud', talk=talk_frame(t), arm_l=140 + 6 * math.sin(t * 5), arm_r=20, scale=0.95, look_dir=-1)

# 6  The cap hole is actually an international safety rule from 1993.
class N6(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'international') - 0.05, 'riser', 0.3), (wx(self, 'rule') - 0.05, 'thud', 0.5), (wx(self, '1993') - 0.05, 'pop', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1150), (wx(self, 'rule') - 0.05, 1.1, 1.15, 700, 1050)]
    def plate(self):
        return office_plate()
    def dyn(self, img, t):
        it = wx(self, 'international') - 0.05
        ru = wx(self, 'rule') - 0.05
        yr = wx(self, '1993') - 0.05
        a = P(img, OFFICIAL, 360, 2240, t, 'smile' if t < ru else 'proud', talk=talk_frame(t), arm_l=20, arm_r=130 if t >= it else 40, scale=1.0, look_dir=1)
        pedestal(img, 900, 1360, 360, 950)
        put(img, cap_sp(150, 380), 900, 1140)
        if t >= it:
            globe(img, 900, 680, 150, t)
        if t >= ru:
            chip_at(img, 'ISO 11540', 900, 920, t, ru, dot=(60, 150, 230))
            check_mark(img, 1090, 1100, t, ru + 0.2, 70)
        if t >= yr:
            u = ease_back(clamp01((t - yr) / 0.3), 2)
            put(img, calendar(240, 'YEAR', '1993'), 640, 1000, 0.5 + 0.5 * u, -6)

# 7  And caps too big to swallow don't even need one.
class N7(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'big') - 0.05, 'bigpop', 0.35), (wx(self, "don't") - 0.05, 'pop', 0.3), (wx(self, 'one') - 0.05, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1150)]
    def plate(self):
        return shop_plate()
    def dyn(self, img, t):
        bg = wx(self, 'big') - 0.05
        on = wx(self, 'one') - 0.05
        shop_counter(img, 1560)
        u = ease_back(clamp01((t - bg) / 0.35), 2) if t >= bg else 0.0
        put(img, cap_sp(110, 300), 360, 1240)
        if u > 0:
            put(img, marker_sp(430, 330), 820, 1240 - 20 * u, 0.4 + 0.6 * u)
            ring(img, 820, 1080, 110, t, bg + 0.3, col=(60, 190, 90))
        check_mark(img, 1060, 900, t, on, 80)
        P(img, SGIRL, 600, 2280, t, 'think' if t < bg else ('shocked' if t < on else 'happy'), arm_l=150 if t >= bg else 20, arm_r=150 if t >= on else 20, scale=0.9, bob=0.6)

# 8  It's a tiny safety vent, hiding on top of almost every pen cap.
class N8(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'vent') - 0.05, 'wind', 0.4), (wx(self, 'top') - 0.05, 'ding', 0.4), (wx(self, 'every') - 0.05, 'pop', 0.35)]
    def shots(self):
        tp = wx(self, 'top') - 0.05
        return [(0.0, 1.0, 1.05, CX, 1200), (tp, 1.0, 1.1, 600, 1120)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        vt = wx(self, 'vent') - 0.05
        tp = wx(self, 'top') - 0.05
        school_desk(img, 560, 1990, 860)
        if t < tp:
            d = ImageDraw.Draw(img)
            d.rectangle([80, 1494, 1040, 1520], fill=(200, 150, 100))
            d.rectangle([80, 1520, 1040, 1540], fill=(150, 105, 65))
            for x in (120, 980):
                d.polygon([(x, 1540), (x + 40, 1540), (x + 40, 1600)], fill=(130, 90, 55))
            for k, c in enumerate([(220, 50, 50), CAPB, (40, 40, 45), (60, 160, 90)]):
                x = 230 + k * 250
                put(img, cap_sp(150, 420, col=c), x, 1260 + 8 * math.sin(t * 3 + k))
                hx, hy = cap_hole_xy(x, 1260 + 8 * math.sin(t * 3 + k), 150, 420)
                if t >= vt:
                    air_flow(img, [(hx, hy + 120), (hx, hy - 160)], t + k * 0.3, n=4, r=10, speed=1.2)
            P(img, SGIRL, 1080, 2320, t, 'happy', arm_l=140, arm_r=20, scale=0.85, look_dir=-1)
        else:
            hx, hy = hero_cap(img, t, 520, 1400, 330, 1180)
            ring(img, hx, hy, 105, t, tp + 0.1)
            P(img, SGIRL, 1080, 2280, t, 'proud', arm_l=150, arm_r=160, scale=1.0, look_dir=-1)


# ================================================================ Why School Buses Are Yellow (2026-12-05)
BUSY = (250, 190, 20)        # school-bus yellow-orange
BUSY_D = (205, 140, 10)
BLK = (28, 28, 32)
GLASS = (55, 70, 95)

_BUS = {}
def bus_side(L=1100, col=BUSY, letters=True, stripes=None, spin=0, text_col=BLK):
    """side view of a conventional school bus facing LEFT. stripes: list of colors (top->bottom bands) instead of one body color"""
    key = ('s', L, col, letters, tuple(stripes) if stripes else None, spin % 4, text_col)
    if key in _BUS:
        return _BUS[key]
    H_ = L * 0.44
    im, d = _ss(L, H_ * 1.08)
    s = SS
    Lw, Hh = L * s, H_ * s
    dcol = dk(col, 0.8)
    # hood
    d.rounded_rectangle([0.01 * Lw, 0.44 * Hh, 0.2 * Lw, 0.86 * Hh], int(0.05 * Hh), fill=col, outline=dcol, width=int(4 * s))
    d.rectangle([0.0, 0.62 * Hh, 0.035 * Lw, 0.84 * Hh], fill=(60, 60, 66))           # grille edge
    d.ellipse([0.025 * Lw, 0.5 * Hh, 0.065 * Lw, 0.58 * Hh], fill=(255, 250, 220), outline=BLK, width=int(3 * s))
    # body
    d.rounded_rectangle([0.16 * Lw, 0.03 * Hh, 0.995 * Lw, 0.86 * Hh], int(0.08 * Hh), fill=col, outline=dcol, width=int(5 * s))
    if stripes:
        n = len(stripes)
        y0, y1 = 0.46 * Hh, 0.84 * Hh
        for k, c in enumerate(stripes):
            d.rectangle([0.165 * Lw, y0 + (y1 - y0) * k / n, 0.99 * Lw, y0 + (y1 - y0) * (k + 1) / n], fill=c)
            if k == 0:
                d.rectangle([0.165 * Lw, 0.05 * Hh, 0.99 * Lw, 0.12 * Hh], fill=c)
    # roof highlight
    d.rounded_rectangle([0.18 * Lw, 0.045 * Hh, 0.98 * Lw, 0.08 * Hh], int(0.02 * Hh), fill=lt(col, 0.35))
    # windows (door first)
    d.rectangle([0.17 * Lw, 0.16 * Hh, 0.245 * Lw, 0.8 * Hh], fill=dk(col, 0.88), outline=BLK, width=int(4 * s))
    d.rectangle([0.18 * Lw, 0.18 * Hh, 0.235 * Lw, 0.44 * Hh], fill=GLASS)
    d.rectangle([0.18 * Lw, 0.5 * Hh, 0.235 * Lw, 0.76 * Hh], fill=GLASS)
    d.line([(0.2075 * Lw, 0.17 * Hh), (0.2075 * Lw, 0.79 * Hh)], fill=BLK, width=int(4 * s))
    n = 8
    for k in range(n):
        x0 = 0.27 * Lw + k * (0.7 * Lw / n)
        x1 = x0 + 0.7 * Lw / n - 0.015 * Lw
        d.rounded_rectangle([x0, 0.16 * Hh, x1, 0.42 * Hh], int(0.02 * Hh), fill=GLASS, outline=BLK, width=int(4 * s))
        d.line([(x0, 0.29 * Hh), (x1, 0.29 * Hh)], fill=BLK, width=int(3 * s))
        d.polygon([(x0 + 0.01 * Lw, 0.17 * Hh), (x0 + 0.03 * Lw, 0.17 * Hh), (x0 + 0.012 * Lw, 0.28 * Hh), (x0 + 0.004 * Lw, 0.28 * Hh)], fill=(150, 170, 200))
    # black rub rails
    for y in (0.5, 0.62, 0.74):
        d.rectangle([0.25 * Lw, y * Hh, 0.99 * Lw, y * Hh + 0.02 * Hh], fill=BLK)
    if letters:
        f = font(int(0.1 * Hh))
        txt = 'SCHOOL BUS'
        d.text((0.6 * Lw - f.getlength(txt) / 2, 0.035 * Hh), txt, font=f, fill=text_col) if not stripes else None
    # stop arm (folded) and red lights
    oc = [(0.255 * Lw + 0.03 * Lw * math.cos(math.radians(22.5 + 45 * k)), 0.32 * Hh + 0.03 * Lw * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    d.polygon(oc, fill=(215, 40, 40), outline=(255, 255, 255))
    d.ellipse([0.17 * Lw, 0.05 * Hh, 0.2 * Lw, 0.12 * Hh], fill=(230, 60, 50))
    # bumper + wheels
    d.rounded_rectangle([-0.0, 0.8 * Hh, 0.06 * Lw, 0.9 * Hh], int(0.02 * Hh), fill=BLK)
    d.rounded_rectangle([0.95 * Lw, 0.8 * Hh, 1.0 * Lw - 1, 0.9 * Hh], int(0.02 * Hh), fill=BLK)
    for cx in (0.12 * Lw, 0.8 * Lw):
        r = 0.15 * Hh
        cy = 0.88 * Hh
        d.pieslice([cx - r * 1.25, cy - r * 1.25, cx + r * 1.25, cy + r * 1.25], 180, 360, fill=dk(col, 0.45))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(35, 35, 40))
        d.ellipse([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55], fill=(180, 180, 190))
        for k in range(5):
            a = math.radians(72 * k + spin * 18)
            bx, by = cx + math.cos(a) * r * 0.32, cy + math.sin(a) * r * 0.32
            d.ellipse([bx - r * 0.07, by - r * 0.07, bx + r * 0.07, by + r * 0.07], fill=(90, 90, 100))
    out = _down(im)
    _BUS[key] = out
    return out

def bus_front(w=760, col=BUSY, flash=0, letters=True):
    key = ('f', w, col, flash, letters)
    if key in _BUS:
        return _BUS[key]
    h = w * 1.1
    im, d = _ss(w, h)
    s = SS
    Ww, Hh = w * s, h * s
    dcol = dk(col, 0.78)
    # mirrors on arms
    for sx in (-1, 1):
        x = Ww / 2 + sx * 0.49 * Ww
        d.line([(Ww / 2 + sx * 0.42 * Ww, 0.3 * Hh), (x, 0.25 * Hh)], fill=BLK, width=int(6 * s))
        d.rounded_rectangle([x - 0.03 * Ww, 0.18 * Hh, x + 0.03 * Ww, 0.33 * Hh], int(0.02 * Ww), fill=BLK)
    # upper body
    d.rounded_rectangle([0.06 * Ww, 0.0, 0.94 * Ww, 0.64 * Hh], int(0.07 * Ww), fill=col, outline=dcol, width=int(5 * s))
    d.rounded_rectangle([0.1 * Ww, 0.012 * Hh, 0.9 * Ww, 0.03 * Hh], int(0.01 * Ww), fill=lt(col, 0.4))
    # lights + letters panel
    fl = [(230, 60, 50), (255, 170, 30)]
    for sx in (-1, 1):
        for j, xo in enumerate((0.36, 0.28)):
            cx = Ww / 2 + sx * xo * Ww
            on = (flash % 2 == (1 if sx > 0 else 0))
            c = fl[j] if on else dk(fl[j], 0.5)
            d.ellipse([cx - 0.035 * Ww, 0.055 * Hh, cx + 0.035 * Ww, 0.055 * Hh + 0.07 * Ww], fill=c, outline=BLK, width=int(3 * s))
    if letters:
        f = font(int(0.075 * Ww))
        d.rounded_rectangle([0.33 * Ww, 0.05 * Hh, 0.67 * Ww, 0.13 * Hh], int(0.01 * Ww), fill=lt(col, 0.15))
        for k, txt in enumerate(('SCHOOL', 'BUS')):
            pass
        txt = 'SCHOOL BUS'
        f = font(int(0.052 * Ww))
        d.text((Ww / 2 - f.getlength(txt) / 2, 0.06 * Hh), txt, font=f, fill=BLK)
    # windshield
    d.rounded_rectangle([0.11 * Ww, 0.16 * Hh, 0.89 * Ww, 0.44 * Hh], int(0.03 * Ww), fill=BLK)
    for x0, x1 in ((0.13, 0.49), (0.51, 0.87)):
        d.rounded_rectangle([x0 * Ww, 0.175 * Hh, x1 * Ww, 0.425 * Hh], int(0.02 * Ww), fill=GLASS)
        d.polygon([((x0 + 0.05) * Ww, 0.18 * Hh), ((x0 + 0.13) * Ww, 0.18 * Hh), ((x0 + 0.04) * Ww, 0.42 * Hh), ((x0 - 0.0) * Ww + 4, 0.42 * Hh)], fill=(110, 130, 160))
    # driver silhouette seat
    d.rounded_rectangle([0.58 * Ww, 0.3 * Hh, 0.7 * Ww, 0.43 * Hh], int(0.03 * Ww), fill=(40, 50, 70))
    # fenders + wheels
    for sx in (-1, 1):
        cx = Ww / 2 + sx * 0.33 * Ww
        d.rounded_rectangle([cx - 0.11 * Ww, 0.84 * Hh, cx + 0.11 * Ww, 0.995 * Hh], int(0.03 * Ww), fill=(30, 30, 35))
        d.pieslice([cx - 0.17 * Ww, 0.6 * Hh, cx + 0.17 * Ww, 0.95 * Hh], 180, 360, fill=BLK)
    # hood
    d.polygon([(0.22 * Ww, 0.58 * Hh), (0.78 * Ww, 0.58 * Hh), (0.82 * Ww, 0.86 * Hh), (0.18 * Ww, 0.86 * Hh)], fill=col, outline=dcol)
    d.polygon([(0.3 * Ww, 0.6 * Hh), (0.7 * Ww, 0.6 * Hh), (0.72 * Ww, 0.62 * Hh), (0.28 * Ww, 0.62 * Hh)], fill=lt(col, 0.35))
    # grille + headlights
    d.rounded_rectangle([0.36 * Ww, 0.65 * Hh, 0.64 * Ww, 0.85 * Hh], int(0.015 * Ww), fill=(70, 70, 78), outline=(200, 200, 205), width=int(5 * s))
    for k in range(6):
        y = 0.675 * Hh + k * 0.03 * Hh
        d.line([(0.38 * Ww, y), (0.62 * Ww, y)], fill=(35, 35, 40), width=int(5 * s))
    for sx in (-1, 1):
        cx = Ww / 2 + sx * 0.22 * Ww
        d.ellipse([cx - 0.05 * Ww, 0.68 * Hh, cx + 0.05 * Ww, 0.68 * Hh + 0.1 * Ww], fill=(255, 250, 225), outline=(170, 170, 180), width=int(5 * s))
    # bumper
    d.rounded_rectangle([0.12 * Ww, 0.86 * Hh, 0.88 * Ww, 0.93 * Hh], int(0.015 * Ww), fill=BLK)
    out = _down(im)
    _BUS[key] = out
    return out

def wagon_sp(L=900, phase=0):
    """horse-drawn farm wagon facing LEFT (horse at left). phase 0/1 = leg pose"""
    key = ('w', L, phase)
    if key in _BUS:
        return _BUS[key]
    H_ = L * 0.5
    im, d = _ss(L, H_)
    s = SS
    Lw, Hh = L * s, H_ * s
    hc, hd, mane = (150, 95, 55), (110, 65, 35), (60, 40, 25)
    # far legs
    sw = (0.02 if phase else -0.02) * Lw
    for x in (0.08, 0.24):
        d.rounded_rectangle([x * Lw - sw, 0.5 * Hh, x * Lw + 0.03 * Lw - sw, 0.93 * Hh], int(0.01 * Lw), fill=hd)
    # tail
    d.polygon([(0.3 * Lw, 0.38 * Hh), (0.36 * Lw, 0.45 * Hh), (0.34 * Lw, 0.75 * Hh), (0.31 * Lw, 0.72 * Hh)], fill=mane)
    # body
    d.ellipse([0.04 * Lw, 0.3 * Hh, 0.33 * Lw, 0.62 * Hh], fill=hc)
    # neck + head
    d.polygon([(0.06 * Lw, 0.42 * Hh), (0.12 * Lw, 0.36 * Hh), (0.07 * Lw, 0.1 * Hh), (0.0 * Lw + 6, 0.16 * Hh)], fill=hc)
    d.polygon([(0.09 * Lw, 0.36 * Hh), (0.12 * Lw, 0.34 * Hh), (0.08 * Lw, 0.1 * Hh), (0.06 * Lw, 0.12 * Hh)], fill=mane)
    d.rounded_rectangle([0.0 * Lw + 4, 0.06 * Hh, 0.08 * Lw, 0.2 * Hh], int(0.03 * Lw), fill=hc)
    d.polygon([(0.06 * Lw, 0.07 * Hh), (0.075 * Lw, 0.0 + 6), (0.08 * Lw, 0.08 * Hh)], fill=hd)
    d.ellipse([0.03 * Lw, 0.09 * Hh, 0.045 * Lw, 0.12 * Hh], fill=(20, 20, 20))
    # harness
    d.line([(0.08 * Lw, 0.38 * Hh), (0.2 * Lw, 0.4 * Hh)], fill=(70, 45, 30), width=int(8 * s))
    # near legs
    for x in (0.06, 0.26):
        d.rounded_rectangle([x * Lw + sw, 0.52 * Hh, x * Lw + 0.032 * Lw + sw, 0.95 * Hh], int(0.01 * Lw), fill=hc)
        d.rectangle([x * Lw + sw, 0.92 * Hh, x * Lw + 0.032 * Lw + sw, 0.97 * Hh], fill=(40, 30, 25))
    # shafts
    d.line([(0.2 * Lw, 0.45 * Hh), (0.42 * Lw, 0.6 * Hh)], fill=(120, 80, 45), width=int(8 * s))
    # wagon box
    wood_c = (170, 110, 60)
    d.rectangle([0.4 * Lw, 0.42 * Hh, 0.99 * Lw, 0.68 * Hh], fill=wood_c, outline=(110, 70, 40), width=int(5 * s))
    for k in range(1, 4):
        y = 0.42 * Hh + k * 0.065 * Hh
        d.line([(0.4 * Lw, y), (0.99 * Lw, y)], fill=(130, 85, 45), width=int(3 * s))
    for x in (0.42, 0.7, 0.97):
        d.rectangle([x * Lw - 6 * s, 0.42 * Hh, x * Lw + 6 * s, 0.68 * Hh], fill=(110, 70, 40))
    # spoked wheels
    for cx, r in ((0.5 * Lw, 0.2 * Hh), (0.88 * Lw, 0.24 * Hh)):
        cy = 0.98 * Hh - r
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(80, 50, 30), width=int(10 * s))
        for k in range(8):
            a = math.radians(k * 22.5 + phase * 11)
            d.line([(cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r)], fill=(120, 80, 45), width=int(5 * s))
        d.ellipse([cx - r * 0.15, cy - r * 0.15, cx + r * 0.15, cy + r * 0.15], fill=(80, 50, 30))
    out = _down(im)
    _BUS[key] = out
    return out

def paint_can(w=520, col=BUSY, label=('GLOSSY', 'YELLOW'), lid=0.0):
    h = w * 1.15
    im, d = _ss(w, h * 1.3)
    s = SS
    Ww, Hh = w * s, h * s
    off = 0.3 * Hh
    d.rectangle([0.04 * Ww, off + 0.1 * Hh, 0.96 * Ww, off + 0.95 * Hh], fill=(200, 205, 212))
    d.ellipse([0.04 * Ww, off + 0.88 * Hh, 0.96 * Ww, off + 1.0 * Hh - 2], fill=(170, 175, 185))
    d.rectangle([0.04 * Ww, off + 0.9 * Hh, 0.96 * Ww, off + 0.94 * Hh], fill=(170, 175, 185))
    for x in (0.1, 0.2):
        d.rectangle([x * Ww, off + 0.12 * Hh, x * Ww + 0.03 * Ww, off + 0.92 * Hh], fill=(235, 238, 242))
    # label
    d.rectangle([0.04 * Ww, off + 0.3 * Hh, 0.96 * Ww, off + 0.8 * Hh], fill=(250, 250, 248))
    d.rectangle([0.04 * Ww, off + 0.3 * Hh, 0.96 * Ww, off + 0.42 * Hh], fill=col)
    d.rectangle([0.04 * Ww, off + 0.72 * Hh, 0.96 * Ww, off + 0.8 * Hh], fill=col)
    for k, txt in enumerate(label):
        f = font(int(0.13 * Ww))
        d.text((Ww / 2 - f.getlength(txt) / 2, off + (0.44 + k * 0.13) * Hh), txt, font=f, fill=BLK)
    # paint drip from rim
    d.ellipse([0.04 * Ww, off + 0.03 * Hh, 0.96 * Ww, off + 0.17 * Hh], fill=(170, 175, 185))
    d.ellipse([0.09 * Ww, off + 0.05 * Hh, 0.91 * Ww, off + 0.15 * Hh], fill=col)
    d.rounded_rectangle([0.7 * Ww, off + 0.1 * Hh, 0.75 * Ww, off + 0.26 * Hh], int(0.025 * Ww), fill=col)
    # lid floating up
    ly = off + 0.03 * Hh - lid * 0.28 * Hh
    if lid > 0:
        d.ellipse([0.02 * Ww, ly, 0.98 * Ww, ly + 0.14 * Hh], fill=(185, 190, 200), outline=(140, 145, 155), width=int(4 * s))
    out = _down(im)
    return out

STRIPS = [(255, 240, 90), (255, 225, 60), (252, 205, 35), BUSY, (248, 165, 30), (242, 130, 30), (232, 95, 35), (215, 65, 40)]

def paint_strip(w=110, h=560, col=BUSY):
    im, d = _ss(w, h)
    s = SS
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], int(10 * s), fill=(255, 255, 255), outline=(200, 200, 205), width=int(3 * s))
    d.rounded_rectangle([8 * s, 8 * s, w * s - 8 * s, h * s - 60 * s], int(6 * s), fill=col)
    d.ellipse([w * s / 2 - 8 * s, h * s - 40 * s, w * s / 2 + 8 * s, h * s - 24 * s], fill=(120, 120, 130))
    return _down(im)

# ---------------------------------------------------------------- settings
def house(d, x0, x1, top, base, col, roof, door=(160, 70, 60), lit=False):
    d.rectangle([x0, top, x1, base], fill=col)
    for k in range(0, int(x1 - x0), 22):
        d.line([(x0, top + 20 + k * 1.0), (x1, top + 20 + k * 1.0)], fill=dk(col, 0.95), width=2) if top + 20 + k < base else None
    d.polygon([(x0 - 40, top), (x1 + 40, top), ((x0 + x1) / 2, top - (x1 - x0) * 0.4)], fill=roof)
    win = (255, 225, 130) if lit else (130, 170, 210)
    for wx_ in (x0 + 40, x1 - 150):
        d.rectangle([wx_, top + 70, wx_ + 110, top + 190], fill=(250, 250, 250))
        d.rectangle([wx_ + 10, top + 80, wx_ + 100, top + 180], fill=win)
        d.line([(wx_ + 55, top + 80), (wx_ + 55, top + 180)], fill=(250, 250, 250), width=6)
    dx = (x0 + x1) / 2
    if base - top > 300:
        d.rectangle([dx - 50, base - 190, dx + 50, base], fill=door)
        d.ellipse([dx + 25, base - 100, dx + 37, base - 88], fill=(240, 210, 90))

def tree(d, x, base, r=110, col=(80, 150, 80)):
    d.rectangle([x - 16, base - r * 1.6, x + 16, base], fill=(110, 75, 45))
    for dx, dy, rr in ((0, -r * 2.0, r), (-r * 0.6, -r * 1.55, r * 0.75), (r * 0.6, -r * 1.55, r * 0.75)):
        d.ellipse([x + dx - rr, base + dy - rr, x + dx + rr, base + dy + rr], fill=col)
    d.ellipse([x - r * 0.5, base - r * 2.6, x + r * 0.1, base - r * 2.1], fill=lt(col, 0.2))

@cached
def suburb_plate(dawn=False):
    if dawn:
        arr = vgrad(PW, PH, [(0, '#2B3466'), (0.28, '#B5627A'), (0.42, '#F2A65E'), (1, '#F2A65E')])
    else:
        arr = vgrad(PW, PH, [(0, '#8CCBF0'), (0.4, '#FBE7C6'), (1, '#FBE7C6')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    if not dawn:
        for cx, cy in ((260, 300), (950, 220)):
            for k in range(4):
                d.ellipse([cx - 120 + k * 60, cy - 40 - (k % 2) * 30, cx + k * 60, cy + 40], fill=(255, 255, 255))
    else:
        d.ellipse([820, 900, 1100, 1180], fill=(255, 210, 120))
    shade = 0.55 if dawn else 1.0
    d.rectangle([0, 1000, PW, 1520], fill=dk((150, 195, 120), shade))
    houses = [(-60, 330, 760, (245, 225, 190), (170, 80, 70)), (420, 820, 700, (190, 215, 235), (90, 100, 130)), (900, 1330, 780, (240, 200, 210), (120, 80, 90))]
    for x0, x1, top, c, r in houses:
        house(d, x0, x1, top, 1180, dk(c, shade), dk(r, shade), lit=dawn)
    for x in (380, 860):
        tree(d, x, 1200, 95, dk((80, 150, 80), shade))
    # hedge + fence
    d.rectangle([0, 1180, PW, 1260], fill=dk((90, 150, 90), shade))
    for x in range(0, PW, 46):
        d.rectangle([x, 1200, x + 24, 1300], fill=dk((250, 250, 245), shade))
    d.rectangle([0, 1230, PW, 1244], fill=dk((250, 250, 245), shade))
    # sidewalk + curb
    d.polygon([(0, 1300), (PW, 1300), (PW, 1500), (0, 1500)], fill=dk((215, 210, 200), shade))
    for x in range(-200, PW + 200, 230):
        d.line([(x + 40, 1300), (x, 1500)], fill=dk((185, 180, 170), shade), width=4)
    d.rectangle([0, 1500, PW, 1530], fill=dk((175, 170, 165), shade))
    # road
    d.rectangle([0, 1530, PW, PH], fill=dk((75, 78, 85), shade))
    for x in range(-40, PW, 260):
        d.rectangle([x, 1980, x + 150, 2005], fill=dk((250, 215, 80), shade))
    # bus stop sign
    d.rectangle([1200, 880, 1214, 1500], fill=(120, 125, 135))
    d.rounded_rectangle([1130, 860, 1284, 990], 14, fill=(250, 250, 250), outline=(40, 120, 200), width=8)
    f = font(36)
    d.text((1207 - f.getlength('BUS') / 2, 875), 'BUS', font=f, fill=(40, 120, 200))
    d.text((1207 - f.getlength('STOP') / 2, 922), 'STOP', font=f, fill=(40, 120, 200))
    return finish_plate(im, 0.45 if dawn else 0.35, 51)

@cached
def country_plate():
    arr = vgrad(PW, PH, [(0, '#9CCFEA'), (0.4, '#F4E6C4'), (1, '#F4E6C4')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    for cx, cy in ((300, 330), (1000, 260)):
        for k in range(4):
            d.ellipse([cx - 120 + k * 60, cy - 40 - (k % 2) * 30, cx + k * 60, cy + 40], fill=(255, 255, 255))
    d.polygon([(0, 900), (380, 760), (760, 880), (1100, 740), (PW, 820), (PW, 1300), (0, 1300)], fill=(150, 175, 100))
    # barn
    d.rectangle([840, 760, 1140, 1040], fill=(185, 60, 50))
    d.polygon([(810, 770), (990, 620), (1170, 770)], fill=(120, 50, 45))
    d.rectangle([930, 880, 1050, 1040], fill=(240, 235, 225))
    d.line([(930, 880), (1050, 1040)], fill=(185, 60, 50), width=10)
    d.line([(1050, 880), (930, 1040)], fill=(185, 60, 50), width=10)
    # silo
    d.rectangle([1160, 700, 1260, 1040], fill=(200, 200, 205))
    d.ellipse([1160, 650, 1260, 750], fill=(170, 170, 180))
    # wheat rows
    d.rectangle([0, 1040, PW, 1400], fill=(225, 190, 100))
    for k in range(14):
        y = 1050 + k * 26
        d.line([(0, y), (PW, y)], fill=(200, 160, 80), width=3)
    tree(d, 160, 1060, 100, (90, 140, 70))
    # fence
    for x in range(-10, PW, 120):
        d.rectangle([x, 1330, x + 22, 1470], fill=(140, 100, 65))
    for y in (1360, 1420):
        d.rectangle([0, y, PW, y + 16], fill=(160, 115, 75))
    # dirt road
    d.rectangle([0, 1470, PW, PH], fill=(185, 150, 105))
    rng = np.random.default_rng(7)
    for _ in range(140):
        x, y = rng.uniform(0, PW), rng.uniform(1500, PH)
        r = rng.uniform(3, 9)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(160, 125, 85))
    for y in (1800, 1880):
        d.line([(0, y), (PW, y + 10)], fill=(165, 130, 90), width=10)
    return finish_plate(im, 0.35, 61)

@cached
def snow_plate():
    arr = vgrad(PW, PH, [(0, '#AFC6DC'), (0.45, '#E6EEF5'), (1, '#E6EEF5')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.polygon([(0, 950), (400, 820), (800, 930), (PW, 800), (PW, 1500), (0, 1500)], fill=(245, 248, 252))
    rng = np.random.default_rng(3)
    for k in range(11):
        x = 40 + k * 125 + rng.uniform(-20, 20)
        base = 1180 + (k % 3) * 40
        hgt = 380 + (k % 4) * 60
        d.rectangle([x - 14, base - 60, x + 14, base], fill=(100, 75, 55))
        for j in range(3):
            y0 = base - 60 - j * hgt * 0.28
            wdt = 150 - j * 35
            d.polygon([(x - wdt, y0), (x + wdt, y0), (x, y0 - hgt * 0.42)], fill=(40, 95, 70))
            d.polygon([(x - wdt * 0.5, y0 - hgt * 0.2), (x, y0 - hgt * 0.42), (x + wdt * 0.5, y0 - hgt * 0.2)], fill=(250, 252, 255))
    # house with lit window far right
    house(d, 960, 1250, 900, 1200, (200, 120, 90), (90, 90, 110))
    d.polygon([(920, 900), (1290, 900), (1105, 785)], fill=(250, 252, 255))
    d.rectangle([0, 1200, PW, 1560], fill=(248, 250, 253))
    d.rectangle([0, 1530, PW, PH], fill=(105, 110, 120))
    for x in range(-40, PW, 260):
        d.rectangle([x, 1980, x + 150, 2005], fill=(250, 215, 80))
    # snowbanks
    for x in range(-100, PW + 100, 180):
        d.ellipse([x, 1480, x + 260, 1590], fill=(250, 252, 255))
    return finish_plate(im, 0.3, 71)

@cached
def paintshop_plate():
    im = Image.new('RGBA', (PW, PH), (232, 222, 205))
    d = ImageDraw.Draw(im)
    # pegboard wall
    d.rectangle([0, 0, PW, 1560], fill=(215, 190, 150))
    for y in range(40, 1560, 50):
        for x in range(30, PW, 50):
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(180, 150, 110))
    # big cork board where strips get pinned
    d.rectangle([70, 280, 1226, 1060], fill=(150, 110, 70))
    d.rectangle([90, 300, 1206, 1040], fill=(205, 165, 115))
    rng = np.random.default_rng(2)
    for _ in range(400):
        x, y = rng.uniform(95, 1200), rng.uniform(305, 1035)
        d.point((x, y), fill=(175, 135, 90))
    # shelf with paint cans
    d.rectangle([60, 1200, 1236, 1225], fill=(140, 95, 60))
    for k, c in enumerate([(230, 70, 60), (60, 130, 210), (250, 200, 40), (70, 170, 100), (240, 240, 240), (150, 90, 180)]):
        x = 110 + k * 190
        d.rectangle([x, 1090, x + 130, 1200], fill=(195, 200, 208))
        d.rectangle([x, 1120, x + 130, 1170], fill=c)
        d.ellipse([x, 1075, x + 130, 1105], fill=(170, 175, 185))
    wood_floor(d, 1560, (170, 125, 85))
    return finish_plate(im, 0.35, 81)

def workbench(img, y):
    d = ImageDraw.Draw(img)
    floor_shadow(img, CX, y + 330, 700, 0.35)
    d.polygon([(60, y), (PW - 60, y), (PW, y + 80), (0, y + 80)], fill=(185, 135, 85))
    d.rectangle([0, y + 80, PW, y + 130], fill=(140, 95, 55))
    d.rectangle([40, y + 130, PW - 40, y + 400], fill=(120, 80, 48))
    for x in (60, 450, 850):
        d.rectangle([x + 20, y + 160, x + 360, y + 370], fill=(135, 92, 56), outline=(100, 65, 38), width=5)
        d.rounded_rectangle([x + 150, y + 250, x + 230, y + 272], 8, fill=(200, 200, 205))
    rng = np.random.default_rng(5)
    for _ in range(14):
        x, w = rng.uniform(80, PW - 140), rng.uniform(20, 60)
        d.ellipse([x, y + 20, x + w, y + 20 + w * 0.3], fill=(250, 190, 20))

def long_table(img, y, x0=100, x1=1196):
    d = ImageDraw.Draw(img)
    floor_shadow(img, (x0 + x1) / 2, y + 260, (x1 - x0) * 0.5, 0.3)
    d.polygon([(x0 + 40, y), (x1 - 40, y), (x1, y + 70), (x0, y + 70)], fill=(150, 100, 60))
    d.rectangle([x0, y + 70, x1, y + 110], fill=(110, 70, 40))
    for x in (x0 + 30, x1 - 60):
        d.rectangle([x, y + 110, x + 30, y + 320], fill=(90, 60, 35))
    for k in range(4):
        px = x0 + 150 + k * 260
        d.polygon([(px, y + 15), (px + 120, y + 15), (px + 130, y + 50), (px - 10, y + 50)], fill=(250, 250, 245))

def snowfall(img, t, n=40, seed=1):
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    xs, ph, sp, r = rng.uniform(0, PW, n), rng.uniform(0, 1, n), rng.uniform(120, 220, n), rng.uniform(5, 11, n)
    for k in range(n):
        y = (ph[k] * PH + t * sp[k]) % PH
        x = xs[k] + 20 * math.sin(t * 1.5 + k)
        d.ellipse([x - r[k], y - r[k], x + r[k], y + r[k]], fill=(255, 255, 255))

def dust(img, x, y, t, n=5):
    d = ImageDraw.Draw(img)
    for k in range(n):
        ph = (t * 1.6 + k / n) % 1
        r = 20 + 50 * ph
        d.ellipse([x + 120 * ph - r, y - 30 * ph - r, x + 120 * ph + r, y - 30 * ph + r], fill=(215, 190, 150, int(170 * (1 - ph))))

PROF = dict(PRESETS['scientist'], coat=False, top=(120, 90, 60), tie=(160, 40, 40), hair='side', hair_color=(90, 70, 50), glasses=True)
OFF1 = dict(PRESETS['boss'], top=(60, 70, 100))
OFF2 = dict(PRESETS['woman'], top=(150, 60, 70), dress=False, bottom=(60, 60, 80))
OFF3 = dict(PRESETS['salesman'], hat=None)
KIDA = dict(PRESETS['kid'])
KIDB = dict(PRESETS['girl'], child=True, top=(120, 170, 230))
MAYOR = dict(PRESETS['grandma'], top=(40, 70, 150))

# 0  Why are school buses always yellow?
class B0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (wx(self, 'school') - 0.05, 'tick', 0.3), (wx(self, 'buses') - 0.05, 'pop', 0.35), (wx(self, 'yellow') - 0.05, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.1, 600, 1180)]
    def plate(self):
        return suburb_plate(False)
    def dyn(self, img, t):
        ye = wx(self, 'yellow') - 0.05
        bu = wx(self, 'buses') - 0.05
        fl = int(t * 3) % 2 if t >= wx(self, 'school') - 0.05 else 2
        floor_shadow(img, 540, 1930, 520, 0.45)
        put(img, bus_front(900, flash=fl), 540, 1440 + 5 * math.sin(t * 9))
        ring(img, 540, 1300, 520, t, ye, col=(240, 40, 50), width=20)
        arrow(img, 220, 760, 380, 930, t, bu)
        P(img, SGIRL, 1110, 2290, t, 'think' if t < ye else 'shocked', arm_l=150 + 6 * math.sin(t * 7), arm_r=20 if t < ye else 160, scale=1.0, look_dir=-1)

# 1  Nope, it's not because yellow is a happy color.
class B1(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'Nope') - 0.02, 'buzzer', 0.35), (wx(self, 'happy') - 0.05, 'chime', 0.4), (wx(self, 'color') + 0.05, 'pop', 0.4)]
    def shots(self):
        return [(0.0, 1.02, 1.08, 640, 1250), (wx(self, 'happy') - 0.05, 1.12, 1.16, 760, 1000)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        hp = wx(self, 'happy') - 0.05
        no = wx(self, 'color') + 0.05
        P(img, SBOY, 330, 2270, t, 'happy' if t < no else 'nervous', arm_l=20, arm_r=140, scale=1.0, look_dir=1)
        school_desk(img, 360, 1930, 560)
        thought(img, 820, 880, 600, 500, t, 0.1)
        if t >= 0.35:
            d = ImageDraw.Draw(img)
            sc_ = 1 + 0.08 * math.sin(t * 6) if t >= hp else 1.0
            r = 120 * sc_
            for k in range(12):
                a = math.radians(k * 30 + t * 40)
                d.line([(820 + math.cos(a) * r * 1.2, 880 + math.sin(a) * r * 1.2), (820 + math.cos(a) * r * 1.6, 880 + math.sin(a) * r * 1.6)], fill=(250, 190, 30), width=14)
            d.ellipse([820 - r, 880 - r, 820 + r, 880 + r], fill=(255, 215, 50), outline=(230, 160, 20), width=6)
            if t >= hp:
                d.ellipse([780, 840, 800, 865], fill=BLK)
                d.ellipse([840, 840, 860, 865], fill=BLK)
                d.arc([770, 850, 870, 930], 20, 160, fill=BLK, width=10)
        red_x(img, 820, 880, t, no, 240)

# 2  In the 1930s, kids rode to school in buses of every color, and some even in horse-drawn wagons.
class B2(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, '1930s') - 0.05, 'pop', 0.35), (wx(self, 'buses') - 0.1, 'swipe', 0.4),
                (wx(self, 'every') - 0.05, 'pop', 0.3), (wx(self, 'color') - 0.05, 'pop', 0.3), (wx(self, 'horse-drawn') - 0.15, 'rattle', 0.45), (wx(self, 'wagons') - 0.05, 'ding', 0.35)]
    def shots(self):
        hd = wx(self, 'horse-drawn') - 0.15
        return [(0.0, 1.0, 1.04, CX, 1250), (wx(self, 'buses') - 0.1, 1.04, 1.08, CX, 1350), (hd, 1.0, 1.06, CX, 1350)]
    def plate(self):
        return country_plate()
    def dyn(self, img, t):
        yr = wx(self, '1930s') - 0.05
        bs = wx(self, 'buses') - 0.1
        hd = wx(self, 'horse-drawn') - 0.15
        if t < bs:
            P(img, KIDA, 420, 1980, t, 'happy', talk=False, arm_l=20, arm_r=40, scale=0.8, look_dir=1)
            P(img, KIDB, 760, 1990, t, 'happy', arm_l=140 + 8 * math.sin(t * 6), arm_r=20, scale=0.8, phase=1, look_dir=-1)
            chip_at(img, '1930s', CX, 700, t, yr, dot=(200, 140, 60))
        elif t < hd:
            u = t - bs
            cols = [(200, 60, 50), (60, 140, 90), (70, 110, 190), (140, 100, 70)]
            ev = wx(self, 'every') - 0.05
            for k, c in enumerate(cols):
                tk = k * 0.3
                if u < tk:
                    continue
                x = PW + 560 - (u - tk) * 1500
                x = PW + 250 - (u - tk) * 1500
                y = 1850
                floor_shadow(img, x, y + 220, 480, 0.3)
                put(img, bus_side(900, col=c, letters=False, spin=int(t * 15)), x, y + 4 * math.sin(t * 12 + k))
            chip_at(img, '1930s', CX, 700, t, yr, dot=(200, 140, 60))
        else:
            u = ease_out(clamp01((t - hd) / 0.6))
            x = 1400 - 760 * u
            ph = int(t * 6) % 2
            # kids riding in the wagon (wagon box hides their legs)
            for k, (lk, dx) in enumerate(((KIDA, 0.12), (KIDB, 0.3))):
                P(img, lk, x + dx * 1150 + 30, 1850, t, 'happy', arm_l=140 if k == 1 else 20, arm_r=20, scale=0.72, bob=0.6, phase=k)
            put(img, wagon_sp(1150, ph), x, 1760 + 6 * math.sin(t * 10))
            dust(img, x + 580, 2010, t)

# 3  So in 1939, a Columbia professor brought officials from all 48 states together.
class B3(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, '1939') - 0.05, 'pop', 0.35), (wx(self, 'professor') - 0.05, 'ding', 0.35),
                (wx(self, 'officials') - 0.05, 'swipe', 0.35), (wx(self, '48') - 0.05, 'bigpop', 0.35), (wx(self, 'together') - 0.05, 'thud', 0.35)]
    def shots(self):
        of = wx(self, 'officials') - 0.05
        return [(0.0, 1.05, 1.1, 450, 1300), (of, 1.0, 1.05, CX, 1250)]
    def plate(self):
        return office_plate()
    def dyn(self, img, t):
        yr = wx(self, '1939') - 0.05
        pr = wx(self, 'professor') - 0.05
        of = wx(self, 'officials') - 0.05
        n48 = wx(self, '48') - 0.05
        tg = wx(self, 'together') - 0.05
        if t >= of:
            looks = [OFF1, OFF2, OFF3, KIDA and dict(PRESETS['worker'], hat=None)]
            for k, lk in enumerate(looks):
                tk = of + k * 0.15
                if t < tk:
                    continue
                u = ease_out(clamp01((t - tk) / 0.3))
                x = 520 + k * 200 + (1 - u) * 600
                P(img, lk, x, 1800, t, 'happy' if t < tg else 'smile', talk=(k == 1 and talk_frame(t)), arm_l=20, arm_r=20 if t < tg else 130, scale=0.72, phase=k, look_dir=-1)
            long_table(img, 1560, 420, 1290)
        a = P(img, PROF, 270 if t >= of else 420, 2250, t, 'happy' if t < pr else 'proud', talk=talk_frame(t), arm_l=20, arm_r=140 if t >= pr else 30, scale=1.0, look_dir=1)
        if yr <= t < pr:
            u = ease_back(clamp01((t - yr) / 0.3), 2)
            put(img, calendar(260, 'YEAR', '1939'), 860, 960, 0.5 + 0.5 * u, -6)
        if pr <= t < n48:
            chip_at(img, 'Frank Cyr', 520, 860, t, pr, dot=(60, 150, 230))
        if t >= n48:
            chip_at(img, '48 STATES', 800, 900, t, n48, dot=(230, 70, 70))

# 4  He hung paint strips on the wall, from lemon yellow to deep orange-red.
class B4(Sc):
    def events(self):
        ev = [(0.04, 'swipe', 0.3), (wx(self, 'strips') - 0.05, 'tape', 0.35)]
        for k in range(len(STRIPS)):
            ev.append((self.strip_t(k), 'tick' if k % 2 else 'tape', 0.25))
        ev += [(wx(self, 'lemon') - 0.05, 'ding', 0.35), (wx(self, 'orange-red') - 0.05, 'chime', 0.35)]
        return ev
    def strip_t(self, k):
        s0 = wx(self, 'paint') - 0.05
        s1 = wx(self, 'orange-red')
        return s0 + (s1 - s0) * k / len(STRIPS)
    def shots(self):
        return [(0.0, 1.0, 1.04, CX, 1150), (wx(self, 'lemon') - 0.05, 1.08, 1.12, 500, 950), (wx(self, 'orange-red') - 0.1, 1.08, 1.12, 800, 950)]
    def plate(self):
        return paintshop_plate()
    def dyn(self, img, t):
        le = wx(self, 'lemon') - 0.05
        orr = wx(self, 'orange-red') - 0.05
        for k, c in enumerate(STRIPS):
            tk = self.strip_t(k)
            if t < tk:
                continue
            u = ease_back(clamp01((t - tk) / 0.25), 2)
            x = 190 + k * 131
            put(img, paint_strip(110, 560, c), x, 680 - 60 * (1 - u), 1.0, 3 * math.sin(k * 2.1))
            d = ImageDraw.Draw(img)
            d.ellipse([x - 12, 400 - 12 - 60 * (1 - u), x + 12, 400 + 12 - 60 * (1 - u)], fill=(220, 50, 50))
        if t >= le:
            ring(img, 190, 680, 110, t, le, col=(60, 150, 230), width=12)
        if t >= orr:
            ring(img, 190 + 7 * 131, 680, 110, t, orr, col=(60, 150, 230), width=12)
        reach = 0 if t < le else clamp01((t - le) / max(0.3, orr - le))
        P(img, PROF, 300 + 640 * ease_in_out(reach), 2280, t, 'think' if t < le else 'happy', talk=talk_frame(t), arm_l=20, arm_r=150 + 6 * math.sin(t * 5), scale=1.0, look_dir=1 if reach < 0.6 else -1)

# 5  But some towns actually wanted red, white and blue buses!
class B5(Sc):
    def events(self):
        return [(0.02, 'scratch', 0.4), (wx(self, 'towns') - 0.05, 'swipe', 0.35), (wx(self, 'red') - 0.05, 'pop', 0.3),
                (wx(self, 'white') - 0.05, 'pop', 0.3), (wx(self, 'blue') - 0.05, 'pop', 0.3), (wx(self, 'buses') - 0.05, 'boom', 0.3)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1300), (wx(self, 'red') - 0.05, 1.08, 1.12, 640, 1450)]
    def plate(self):
        return street_plate()
    def dyn(self, img, t):
        tw = wx(self, 'towns') - 0.05
        rd = wx(self, 'red') - 0.05
        wh = wx(self, 'white') - 0.05
        bl = wx(self, 'blue') - 0.05
        u = ease_out(clamp01((t - tw) / 0.7)) if t >= tw else 0
        x = PW + 700 - (PW + 700 - 640) * u
        bands = [(205, 50, 50)]
        if t >= wh:
            bands.append((250, 250, 250))
        if t >= bl:
            bands.append((50, 80, 170))
        stripes = bands if t >= rd else None
        floor_shadow(img, x, 2080, 520, 0.35)
        put(img, bus_side(1050, col=(250, 250, 250) if stripes else (200, 200, 205), letters=False, stripes=stripes, spin=int(t * 15) if u < 1 else 0), x, 1860 + (4 * math.sin(t * 12) if u < 1 else 0))
        P(img, MAYOR, 110, 2310, t, 'proud' if t >= rd else 'happy', talk=talk_frame(t), arm_l=20, arm_r=160 if t >= rd else 40, scale=0.7, look_dir=1)
        P(img, SBOY, 1200, 2310, t, 'shocked' if t >= rd else 'think', arm_l=150 if t >= bl else 20, arm_r=20, scale=0.68, look_dir=-1)

# 6  They picked a yellow-orange, because with black letters, it's easiest to see in early morning and late afternoon.
class B6(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'picked') - 0.05, 'ding', 0.4), (wx(self, 'because') - 0.05, 'swipe', 0.4),
                (wx(self, 'black') - 0.05, 'pop', 0.35), (wx(self, 'easiest') - 0.05, 'chime', 0.35), (wx(self, 'early') - 0.05, 'riser', 0.3), (wx(self, 'afternoon') - 0.05, 'ding', 0.35)]
    def shots(self):
        bc = wx(self, 'because') - 0.05
        return [(0.0, 1.05, 1.1, 640, 900), (bc, 1.0, 1.04, CX, 1450), (wx(self, 'black') - 0.05, 1.12, 1.16, 640, 1450), (wx(self, 'easiest') - 0.05, 1.0, 1.06, CX, 1350)]
    def plate(self):
        return suburb_plate(True)
    def dyn(self, img, t):
        pk = wx(self, 'picked') - 0.05
        bc = wx(self, 'because') - 0.05
        bk = wx(self, 'black') - 0.05
        es = wx(self, 'easiest') - 0.05
        if t < bc:
            # cut-in: the strip board in the paint shop, one strip chosen
            img.paste(paintshop_plate(), (0, 0))
            for k, c in enumerate(STRIPS):
                x = 190 + k * 131
                lift = -80 * ease_back(clamp01((t - pk) / 0.3), 2) if (k == 3 and t >= pk) else 0
                put(img, paint_strip(110, 560, c), x, 680 + lift, 1.25 if (k == 3 and t >= pk) else 1.0)
            ring(img, 190 + 3 * 131, 600, 150, t, pk, col=(60, 190, 90))
            check_mark(img, 190 + 3 * 131 + 120, 360, t, pk + 0.15, 70)
            P(img, PROF, 1020, 2280, t, 'proud' if t >= pk else 'think', talk=talk_frame(t), arm_l=150, arm_r=20, scale=1.0, look_dir=-1)
            return
        # dim street at dawn: dark cars fade into the gloom, the yellow bus pops
        d = ImageDraw.Draw(img)
        for k, x in enumerate((180, 1120)):
            d.rounded_rectangle([x - 150, 1590, x + 150, 1700], 30, fill=(55, 55, 70))
            d.rounded_rectangle([x - 90, 1540, x + 90, 1600], 20, fill=(45, 45, 60))
            for wxp in (x - 90, x + 90):
                d.ellipse([wxp - 32, 1670, wxp + 32, 1734], fill=(20, 20, 25))
        u = ease_out(clamp01((t - bc) / 0.6))
        x = PW + 600 - (PW + 600 - 640) * u
        # headlight glow
        glow = Image.new('RGBA', (900, 500), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([0, 100, 900, 400], fill=(255, 230, 160, 70))
        paste_at(img, glow.filter(ImageFilter.GaussianBlur(40)), int(x - 950), int(1640))
        floor_shadow(img, x, 2090, 520, 0.4)
        put(img, bus_side(1000, spin=int(t * 15) if u < 1 else 0), x, 1870 + (4 * math.sin(t * 12) if u < 1 else 0))
        if t >= bk:
            ly = 1870 - 0.189 * 1000
            ring(img, x + 100, ly, 175, t, bk, col=(240, 40, 50), width=14)
            arrow(img, x + 420, ly - 330, x + 250, ly - 140, t, bk + 0.1)
        if t >= es:
            P(img, KIDB, 1180, 2300, t, 'happy', arm_l=150 + 10 * math.sin(t * 8), arm_r=20, scale=0.85, look_dir=-1)
            check_mark(img, 1180, 1660, t, wx(self, 'afternoon') - 0.05, 70)

# 7  Minnesota held out the longest, until 1974.
class B7(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'Minnesota') - 0.05, 'wind', 0.4), (wx(self, 'held') - 0.05, 'thud', 0.35), (wx(self, 'longest') - 0.05, 'tick', 0.3), (wx(self, '1974') - 0.05, 'bigpop', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1400), (wx(self, '1974') - 0.05, 1.08, 1.12, 700, 1200)]
    def plate(self):
        return snow_plate()
    def dyn(self, img, t):
        hd = wx(self, 'held') - 0.05
        yr = wx(self, '1974') - 0.05
        orange = (240, 140, 30)
        col = orange if t < yr else tuple(int(orange[i] + (BUSY[i] - orange[i]) * clamp01((t - yr) / 0.5)) for i in range(3))
        floor_shadow(img, 600, 2110, 540, 0.35)
        put(img, bus_side(1050, col=col), 560, 1880)
        P(img, dict(PRESETS['boy'], top=(200, 60, 60)),
          1160, 2310, t, 'think' if t < hd else ('angry' if t < yr else 'happy'), arm_l=20 if t < hd else 150, arm_r=20, scale=0.8, look_dir=-1)
        if t >= yr:
            u = ease_back(clamp01((t - yr) / 0.3), 2)
            put(img, calendar(300, 'YEAR', '1974'), 700, 900, 0.5 + 0.5 * u, -6)
        snowfall(img, t)

# 8  And the color has an official name: National School Bus Glossy Yellow.
class B8(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'official') - 0.05, 'thud', 0.45), (wx(self, 'name') - 0.05, 'pop', 0.3),
                (wx(self, 'National') - 0.05, 'riser', 0.35), (wx(self, 'Glossy') - 0.05, 'bigpop', 0.4), (wx(self, 'Yellow') - 0.02, 'chime', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1250), (wx(self, 'National') - 0.05, 1.1, 1.15, 700, 1150)]
    def plate(self):
        return paintshop_plate()
    def dyn(self, img, t):
        of = wx(self, 'official') - 0.05
        na = wx(self, 'National') - 0.05
        gl = wx(self, 'Glossy') - 0.05
        workbench(img, 1420)
        lid = ease_out(clamp01((t - gl) / 0.4)) if t >= gl else 0
        sp = paint_can(640, BUSY, ('SCHOOL BUS', 'YELLOW'), lid)
        put(img, sp, 780, 1420 - sp.height / 2 + 40, 1.0 + 0.02 * math.sin(t * 3))
        if t >= gl:
            for k in range(5):
                sparkle(img, 540 + k * 120, 560 - (k % 2) * 80, 34, t + k)
        if t >= of:
            u = ease_back(clamp01((t - of) / 0.25), 2.5)
            st = Image.new('RGBA', (420, 170), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st)
            sd.rounded_rectangle([6, 6, 414, 164], 20, outline=(210, 40, 40), width=12)
            f = font(70)
            sd.text((210 - f.getlength('OFFICIAL') / 2, 40), 'OFFICIAL', font=f, fill=(210, 40, 40))
            put(img, st, 330, 640, 1.8 - 0.8 * u, 12)
        P(img, OFFICIAL, 230, 2290, t, 'smile' if t < na else 'proud', talk=talk_frame(t), arm_l=20, arm_r=140 if t >= of else 30, scale=1.0, look_dir=1)

# 9  So next time one drives by, you'll know exactly why.
class B9(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (0.1, 'swipe', 0.45), (wx(self, 'drives') - 0.05, 'squeak', 0.3), (wx(self, 'know') - 0.05, 'ding', 0.35), (wx(self, 'why') - 0.05, 'pop', 0.4)]
    def shots(self):
        kn = wx(self, 'know') - 0.05
        return [(0.0, 1.0, 1.04, CX, 1350), (kn, 1.0, 1.08, 600, 1180)]
    def plate(self):
        return suburb_plate(False)
    def dyn(self, img, t):
        dr = wx(self, 'drives') - 0.1
        kn = wx(self, 'know') - 0.05
        if t < kn:
            u = ease_out(clamp01((t - 0.0) / max(0.5, kn - 0.1)))
            x = PW + 600 - (PW + 600 - 560) * u
            P(img, SGIRL, 1150, 2310, t, 'happy', arm_l=150 + 15 * math.sin(t * 10), arm_r=20, scale=0.85, look_dir=-1)
            floor_shadow(img, x, 2090, 520, 0.4)
            put(img, bus_side(1000, spin=int(t * 15) if u < 0.97 else 0), x, 1870 + (4 * math.sin(t * 12) if u < 0.97 else 0))
        else:
            fl = int(t * 3) % 2
            floor_shadow(img, 540, 1930, 520, 0.45)
            put(img, bus_front(900, flash=fl), 540, 1440 + 5 * math.sin(t * 9))
            ring(img, 540, 1300, 520, t, wx(self, 'why') - 0.05, col=(240, 40, 50), width=20)
            P(img, SGIRL, 1110, 2290, t, 'proud', arm_l=150, arm_r=160, scale=1.0, look_dir=-1)

BUS_SCENES = [B0, B1, B2, B3, B4, B5, B6, B7, B8, B9]

# ============================================================================ Why Is Almost Everything a Rectangle? (2026-12-06)
RRED = (240, 40, 50)
RGRN = (60, 190, 90)
CARD = (196, 150, 100)
CARD_D = (160, 115, 70)
CARD_L = (222, 184, 138)

def rect_trace(img, x0, y0, x1, y1, t, t0, col=RRED, width=16, dur=0.5, corners=True):
    """Animated outline drawn around a rectangle, then right-angle corner marks."""
    if t < t0:
        return
    u = ease_in_out(clamp01((t - t0) / dur))
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    seg = [abs(pts[i + 1][0] - pts[i][0]) + abs(pts[i + 1][1] - pts[i][1]) for i in range(4)]
    tot = sum(seg)
    L = tot * u
    path = [pts[0]]
    for i in range(4):
        if L <= 0:
            break
        f = min(1.0, L / seg[i])
        path.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f))
        L -= seg[i]
    d = ImageDraw.Draw(img)
    for c_, w_ in (((255, 255, 255), width + 12), (col, width)):
        d.line(path, fill=c_, width=w_, joint='curve')
    if corners and u >= 1:
        k = clamp01((t - t0 - dur) / 0.25)
        m = 60 * ease_back(k, 2)
        for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
            if m > 2:
                d.rectangle([min(cx, cx + sx * m), min(cy, cy + sy * m), max(cx, cx + sx * m), max(cy, cy + sy * m)],
                            outline=(255, 220, 60), width=8)

_PH5 = {}
def phone_big(w=600, screen=True, glow=0.0):
    key = (w, screen, round(glow, 2))
    if key in _PH5:
        return _PH5[key]
    h = int(w * 2.05)
    im, d = _ss(w, h)
    s = SS
    R = int(w * 0.14) * s
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], R, fill=(28, 28, 36))
    d.rounded_rectangle([4 * s, 4 * s, w * s - 4 * s, h * s - 4 * s], R - 4 * s, outline=(95, 95, 110), width=3 * s)
    m = int(w * 0.045) * s
    sw, sh = w * s - 2 * m, h * s - 2 * m
    wall = Image.new('RGBA', (sw, sh))
    wd = ImageDraw.Draw(wall)
    for y in range(0, sh, 4):
        k = y / sh
        c = (int(250 - 60 * k), int(150 - 40 * k + 40 * k * k), int(200 + 40 * k))
        wd.rectangle([0, y, sw, y + 4], fill=c)
    # soft blobs on the wallpaper
    for (bx, by, br, bc) in ((0.2, 0.25, 0.35, (255, 200, 220, 90)), (0.85, 0.6, 0.4, (150, 120, 240, 90)), (0.4, 0.9, 0.3, (255, 170, 120, 80))):
        wd.ellipse([sw * bx - sw * br, sh * by - sw * br, sw * bx + sw * br, sh * by + sw * br], fill=bc)
    wall = wall.filter(ImageFilter.GaussianBlur(30 * s))
    mask = Image.new('L', (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], R - m, fill=255)
    im.paste(wall, (m, m), mask)
    if screen:
        cols = [(250, 90, 90), (80, 170, 240), (250, 190, 50), (90, 200, 120), (170, 110, 230), (250, 130, 60),
                (60, 200, 200), (240, 100, 170), (120, 130, 250), (250, 220, 90), (100, 190, 90), (230, 80, 120),
                (80, 140, 220), (250, 160, 90), (150, 210, 70), (200, 90, 220)]
        iw = w * 0.17
        for k in range(16):
            cx = w * (0.19 + (k % 4) * 0.207)
            cy = h * (0.15 + (k // 4) * 0.12)
            c = cols[k]
            d.rounded_rectangle([(cx - iw / 2) * s, (cy - iw / 2) * s, (cx + iw / 2) * s, (cy + iw / 2) * s], int(iw * 0.26) * s, fill=c)
            g = k % 4
            gx, gy, gr = cx * s, cy * s, iw * 0.24 * s
            if g == 0:
                d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=(255, 255, 255), width=int(5 * s))
            elif g == 1:
                d.polygon([(gx - gr, gy + gr), (gx, gy - gr), (gx + gr, gy + gr)], fill=(255, 255, 255))
            elif g == 2:
                d.rounded_rectangle([gx - gr, gy - gr * 0.7, gx + gr, gy + gr * 0.7], int(gr * 0.3), fill=(255, 255, 255))
            else:
                d.ellipse([gx - gr * 0.5, gy - gr * 0.5, gx + gr * 0.5, gy + gr * 0.5], fill=(255, 255, 255))
        # dock
        d.rounded_rectangle([w * 0.09 * s, h * 0.86 * s, w * 0.91 * s, h * 0.96 * s], int(w * 0.07) * s, fill=(255, 255, 255, 90))
        for k in range(4):
            cx = w * (0.21 + k * 0.193)
            d.rounded_rectangle([(cx - iw * 0.45) * s, h * 0.875 * s, (cx + iw * 0.45) * s, (h * 0.875 + iw * 0.9) * s], int(iw * 0.24) * s, fill=cols[k * 3 + 1])
    # camera pill
    d.rounded_rectangle([w * 0.36 * s, h * 0.022 * s, w * 0.64 * s, h * 0.045 * s], int(w * 0.04) * s, fill=(15, 15, 20))
    out = _down(im)
    _PH5[key] = out
    return out

@cached
def room_plate():
    """Teen bedroom: door, bookshelf, bed, window, posters, rug."""
    im = Image.new('RGBA', (PW, PH), (196, 178, 226))
    d = ImageDraw.Draw(im)
    # wallpaper stripes
    for x in range(0, PW, 90):
        d.rectangle([x, 0, x + 44, 1500], fill=(188, 170, 220))
    # fairy lights
    for k in range(16):
        x = 40 + k * 80
        y = 210 + 30 * math.sin(k * 0.9)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=[(255, 230, 120), (255, 160, 190), (150, 220, 255)][k % 3])
    d.line([(40 + k * 80, 210 + 30 * math.sin(k * 0.9)) for k in range(16)], fill=(90, 80, 110), width=3)
    # baseboard + floor
    wood_floor(d, 1500, (178, 130, 88))
    d.rectangle([0, 1470, PW, 1510], fill=(245, 242, 250))
    # door (left)
    d.rectangle([40, 640, 420, 1480], fill=(250, 248, 245))
    d.rectangle([66, 664, 394, 1480], fill=(236, 222, 205))
    for (y0, y1) in ((700, 1030), (1080, 1440)):
        d.rectangle([100, y0, 360, y1], outline=(212, 196, 176), width=10)
    d.ellipse([340, 1080, 372, 1112], fill=(210, 170, 70))
    # bookshelf (middle-right, up high)
    d.rectangle([520, 620, 900, 1180], fill=(150, 104, 66))
    d.rectangle([540, 640, 880, 1160], fill=(112, 76, 46))
    rng = np.random.default_rng(12)
    bcols = [(230, 80, 90), (80, 150, 220), (250, 200, 70), (110, 190, 130), (170, 110, 210), (250, 140, 80), (240, 240, 235)]
    for sy in (640, 815, 990):
        d.rectangle([540, sy + 160, 880, sy + 172], fill=(150, 104, 66))
        x = 552
        while x < 860:
            bw = int(rng.uniform(26, 44))
            bh = int(rng.uniform(110, 150))
            c = bcols[int(rng.integers(0, len(bcols)))]
            d.rectangle([x, sy + 160 - bh, x + bw, sy + 160], fill=c)
            d.rectangle([x + 5, sy + 160 - bh + 18, x + bw - 5, sy + 160 - bh + 26], fill=dk(c, 0.8))
            x += bw + 3
    # window (upper right)
    window(d, 990, 420, 1240, 760, 'city')
    # poster
    d.rectangle([560, 330, 820, 540], fill=(255, 245, 230))
    d.rectangle([580, 350, 800, 520], fill=(120, 200, 220))
    d.ellipse([640, 380, 740, 480], fill=(255, 200, 90))
    # bed (right, lower)
    d.rounded_rectangle([930, 1060, 1300, 1260], 30, fill=(250, 248, 245))
    d.rectangle([900, 1240, 1310, 1420], fill=(250, 170, 200))
    d.rectangle([900, 1240, 1310, 1270], fill=(255, 205, 225))
    d.rounded_rectangle([960, 1150, 1180, 1250], 40, fill=(255, 255, 255))
    for x in range(920, 1300, 60):
        d.line([(x, 1290), (x + 30, 1410)], fill=(240, 150, 185), width=6)
    d.rectangle([900, 1420, 1310, 1500], fill=(150, 104, 66))
    # rug
    d.ellipse([180, 1800, 1120, 2120], fill=(250, 200, 120))
    d.ellipse([240, 1830, 1060, 2090], outline=(240, 170, 90), width=12)
    return finish_plate(im, 0.38, 61)

ROOM_DOOR = (40, 640, 420, 1480)
ROOM_BOOKS = (520, 620, 900, 1180)
ROOM_BED = (900, 1060, 1310, 1500)

@cached
def pizzeria_plate():
    im = Image.new('RGBA', (PW, PH), (170, 70, 55))
    d = ImageDraw.Draw(im)
    # brick wall
    for r in range(0, 30):
        y = r * 56
        off = 0 if r % 2 == 0 else 60
        for x in range(-120 + off, PW + 120, 120):
            c = (176 + (x * 7 + r * 13) % 22, 74 + (x * 3 + r) % 16, 58)
            d.rectangle([x + 4, y + 4, x + 116, y + 52], fill=c)
    # oven arch
    d.rectangle([700, 640, 1240, 1300], fill=(120, 120, 128))
    d.pieslice([760, 700, 1180, 1120], 180, 360, fill=(40, 30, 28))
    d.rectangle([760, 910, 1180, 1120], fill=(40, 30, 28))
    glow = Image.new('RGBA', (420, 240), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([30, 60, 390, 230], fill=(255, 150, 40, 200))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)), (760, 900))
    for k in range(5):
        fx = 830 + k * 70
        d.polygon([(fx, 1110), (fx + 30, 990 - (k % 2) * 40), (fx + 60, 1110)], fill=(255, 190, 60))
    # menu board (no text, just lines/pictures)
    d.rectangle([60, 420, 600, 860], fill=(45, 50, 48))
    d.rectangle([60, 420, 600, 860], outline=(150, 104, 66), width=18)
    for k in range(4):
        y = 500 + k * 85
        d.ellipse([110, y - 26, 162, y + 26], fill=(240, 190, 90))
        d.line([(190, y), (440, y)], fill=(235, 235, 225), width=10)
        d.line([(480, y), (550, y)], fill=(250, 210, 90), width=10)
    # lamps
    for x in (300, 970):
        d.line([(x, 0), (x, 260)], fill=(40, 40, 40), width=6)
        d.pieslice([x - 90, 230, x + 90, 350], 180, 360, fill=(40, 120, 80))
    # counter
    d.rectangle([0, 1480, PW, 1560], fill=(230, 225, 215))
    d.rectangle([0, 1560, PW, PH], fill=(60, 120, 85))
    for x in range(0, PW, 110):
        d.rectangle([x + 8, 1600, x + 100, PH], outline=(50, 100, 70), width=6)
    # stacked boxes on the wall shelf
    d.rectangle([60, 1040, 600, 1060], fill=(120, 85, 55))
    for k in range(5):
        y = 1040 - (k + 1) * 46
        d.rectangle([110 + k * 3, y, 540 - k * 3, y + 42], fill=CARD if k % 2 else CARD_L, outline=CARD_D, width=3)
    return finish_plate(im, 0.42, 63)

@cached
def truckbay_plate():
    im = Image.new('RGBA', (PW, PH), (205, 200, 190))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 140):
        d.rectangle([x, 0, x + 8, 1600], fill=(185, 180, 170))
    # roll-up door frame with truck rear inside
    d.rectangle([140, 520, 1160, 1620], fill=(90, 90, 98))
    d.rectangle([180, 560, 1120, 1600], fill=(60, 60, 66))
    for y in range(560, 640, 20):
        d.line([(180, y), (1120, y)], fill=(130, 130, 140), width=8)
    # truck box (rear view)
    d.rectangle([210, 660, 1090, 1540], fill=(240, 240, 238))
    d.rectangle([250, 700, 1050, 1480], fill=(70, 62, 58))   # open cargo area
    for x in range(270, 1050, 60):
        d.line([(x, 700), (x, 1480)], fill=(80, 72, 66), width=4)
    d.rectangle([200, 1540, 1100, 1600], fill=(70, 70, 76))
    d.rectangle([230, 1500, 330, 1540], fill=(230, 60, 50))
    d.rectangle([970, 1500, 1070, 1540], fill=(230, 60, 50))
    # floor
    d.rectangle([0, 1620, PW, PH], fill=(150, 150, 155))
    for k in range(12):
        y = 1620 + int(684 * (k / 12) ** 1.6)
        d.line([(0, y), (PW, y)], fill=(140, 140, 145), width=3)
    d.rectangle([0, 1640, PW, 1670], fill=(250, 200, 40))
    for x in range(0, PW, 80):
        d.polygon([(x, 1640), (x + 40, 1640), (x + 10, 1670), (x - 30, 1670)], fill=(30, 30, 30))
    return finish_plate(im, 0.4, 65)

def cbox_face(w, h, tape=True):
    sp = Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)
    d.rectangle([0, 0, w - 1, h - 1], fill=CARD, outline=CARD_D, width=4)
    if tape:
        d.rectangle([w * 0.42, 0, w * 0.58, h * 0.45], fill=(215, 190, 150))
    d.line([(w * 0.12, h * 0.75), (w * 0.38, h * 0.75)], fill=CARD_D, width=4)
    return sp

def cookie(d, cx, cy, r, seed=0):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(210, 150, 80), outline=(170, 110, 55), width=5)
    rng = np.random.default_rng(seed)
    for _ in range(6):
        a, rr = rng.uniform(0, 6.28), rng.uniform(0.1, 0.7) * r
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        d.ellipse([x - r * 0.11, y - r * 0.09, x + r * 0.11, y + r * 0.09], fill=(80, 45, 25))

TRAY = (170, 640, 1126, 1300)   # outer frame (top-down)
TIN = (210, 680, 1086, 1260)    # inner area 876 x 580

def tray(img, glow_gap=0.0):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = TRAY
    sh = Image.new('RGBA', (x1 - x0 + 80, y1 - y0 + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([40, 40, x1 - x0 + 40, y1 - y0 + 40], fill=(0, 0, 0, 110))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (x0 - 20, y0 - 10))
    d.rectangle(TRAY, fill=(205, 210, 220))
    d.rectangle([x0 + 10, y0 + 10, x1 - 10, y1 - 10], outline=(235, 238, 245), width=8)
    d.rectangle(TIN, fill=(150, 156, 168))
    if glow_gap > 0:
        ov = Image.new('RGBA', (TIN[2] - TIN[0], TIN[3] - TIN[1]), RRED + (int(230 * glow_gap),))
        img.alpha_composite(ov, (TIN[0], TIN[1]))

CIRC_R = 72
def circle_slots():
    out = []
    for r in range(4):
        for c in range(6):
            out.append((TIN[0] + CIRC_R + c * 2 * CIRC_R + 6, TIN[1] + CIRC_R + r * 2 * CIRC_R + 4))
    return out

def rect_slots():
    out = []
    w, h = (TIN[2] - TIN[0]) / 4, (TIN[3] - TIN[1]) / 4
    for r in range(4):
        for c in range(4):
            out.append((TIN[0] + c * w, TIN[1] + r * h, w, h))
    return out

BLOCK_COLS = [(240, 90, 100), (80, 160, 230), (250, 200, 70), (110, 195, 130), (175, 115, 220), (250, 145, 80)]

def pizza_sp(r=300, slices=True):
    im, d = _ss(2 * r + 20, 2 * r + 20)
    s = SS
    c = (r + 10) * s
    d.ellipse([c - r * s, c - r * s, c + r * s, c + r * s], fill=(214, 150, 70))
    rr = r * 0.86 * s
    d.ellipse([c - rr, c - rr, c + rr, c + rr], fill=(200, 60, 40))
    rr2 = r * 0.82 * s
    d.ellipse([c - rr2, c - rr2, c + rr2, c + rr2], fill=(250, 205, 100))
    rng = np.random.default_rng(4)
    for _ in range(9):
        a, q = rng.uniform(0, 6.28), rng.uniform(0.15, 0.68)
        x, y = c + math.cos(a) * q * r * s, c + math.sin(a) * q * r * s
        pr = r * 0.11 * s
        d.ellipse([x - pr, y - pr, x + pr, y + pr], fill=(190, 50, 40))
        d.ellipse([x - pr * 0.4, y - pr * 0.5, x - pr * 0.05, y - pr * 0.15], fill=(220, 90, 70))
    if slices:
        for k in range(4):
            a = math.radians(k * 45 + 10)
            d.line([(c - math.cos(a) * rr2, c - math.sin(a) * rr2), (c + math.cos(a) * rr2, c + math.sin(a) * rr2)], fill=(230, 175, 80), width=4 * s)
    return _down(im)

def pbox_3d(w=640, lid=0.0):
    """Closed/open pizza box, 3/4 view. lid 0 = closed, 1 = open."""
    dep = w * 0.42
    hgt = w * 0.13
    W_ = int(w + dep * 0.55 + 20)
    H_ = int(dep * 0.55 + hgt + w * 0.9 + 20)
    im, d = _ss(W_, H_)
    s = SS
    ox, oy = 10, H_ - hgt - 10
    # front face
    fr = [(ox, oy), (ox + w, oy), (ox + w, oy + hgt), (ox, oy + hgt)]
    sk = (dep * 0.55, -dep * 0.55)
    top = [(ox, oy), (ox + w, oy), (ox + w + sk[0], oy + sk[1]), (ox + sk[0], oy + sk[1])]
    side = [(ox + w, oy), (ox + w + sk[0], oy + sk[1]), (ox + w + sk[0], oy + sk[1] + hgt), (ox + w, oy + hgt)]
    S_ = lambda P_: [(x * s, y * s) for x, y in P_]
    d.polygon(S_(side), fill=CARD_D)
    if lid <= 0:
        d.polygon(S_(top), fill=CARD_L, outline=CARD_D)
        # vents + printed generic pizza circle
        cx, cy = ox + w / 2 + sk[0] / 2, oy + sk[1] / 2
        d.ellipse([(cx - w * 0.2) * s, (cy - dep * 0.2) * s, (cx + w * 0.2) * s, (cy + dep * 0.2) * s], outline=(200, 60, 45), width=6 * s)
    else:
        d.polygon(S_(top), fill=(140, 100, 60))
        # lid rises from back edge
        bx0, bx1 = (ox + sk[0], oy + sk[1]), (ox + w + sk[0], oy + sk[1])
        L = dep * 0.78
        a = math.radians(90 * lid)
        dx, dy = sk[0] / dep * math.cos(a) * -L, -L * math.sin(a) + sk[1] / dep * math.cos(a) * -L
        lid_p = [bx0, bx1, (bx1[0] + dx, bx1[1] + dy), (bx0[0] + dx, bx0[1] + dy)]
        d.polygon(S_(lid_p), fill=CARD, outline=CARD_D)
    d.polygon(S_(fr), fill=CARD, outline=CARD_D)
    return _down(im)

def pbox_flat(w=380, h=None):
    """Front view of a closed box (for stacks)."""
    h = h or w * 0.2
    sp = Image.new('RGBA', (int(w + 6), int(h + 26)), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)
    d.polygon([(0, 20), (w, 20), (w + 6, 0), (6, 0)], fill=CARD_L)
    d.rectangle([0, 20, w, h + 20], fill=CARD, outline=CARD_D, width=3)
    d.line([(w * 0.1, 20 + h * 0.55), (w * 0.9, 20 + h * 0.55)], fill=CARD_D, width=3)
    return sp

def box_net(img, cx, cy, s, fold):
    """Top-down cardboard net: centre square + 4 flaps; fold 0 flat -> 1 folded up (flaps foreshorten)."""
    d = ImageDraw.Draw(img)
    hs = s / 2
    fl = s * 0.32           # side flap length
    lidL = s                # lid length (attached at top)
    def shade(c, k):
        return tuple(int(v * (1 - 0.35 * k)) for v in c)
    # lid (top), folds last
    fl_l = clamp01((fold - 0.5) / 0.5)
    fs = clamp01(fold / 0.5)
    c1 = math.cos(fs * math.pi / 2)
    # left/right/bottom flaps
    d.rectangle([cx - hs - fl * c1, cy - hs, cx - hs, cy + hs], fill=shade(CARD, fs), outline=CARD_D, width=4)
    d.rectangle([cx + hs, cy - hs, cx + hs + fl * c1, cy + hs], fill=shade(CARD, fs), outline=CARD_D, width=4)
    d.rectangle([cx - hs, cy + hs, cx + hs, cy + hs + fl * c1], fill=shade(CARD, fs), outline=CARD_D, width=4)
    # base
    d.rectangle([cx - hs, cy - hs, cx + hs, cy + hs], fill=CARD_L, outline=CARD_D, width=5)
    if fs > 0:
        # flap walls seen from above as thin rims
        rim = fl * math.sin(fs * math.pi / 2) * 0.12
        d.rectangle([cx - hs, cy - hs, cx + hs, cy + hs], outline=CARD_D, width=int(4 + rim))
    # lid: flat above (pointing up), folds down over base
    if fl_l < 0.5:
        k = math.cos(fl_l * math.pi)
        d.rectangle([cx - hs, cy - hs - lidL * k, cx + hs, cy - hs], fill=shade(CARD, fl_l), outline=CARD_D, width=4)
        # dashed fold lines
        for y in (cy - hs,):
            for x in range(int(cx - hs), int(cx + hs), 40):
                d.line([(x, y), (x + 20, y)], fill=(120, 80, 45), width=4)
    else:
        k = -math.cos(fl_l * math.pi)
        d.rectangle([cx - hs, cy - hs, cx + hs, cy - hs + s * k], fill=CARD, outline=CARD_D, width=5)

def pixel_lens(img, cx, cy, r, t, hl_row=None, hl_col=None, cell=78):
    """Magnifier showing a grid of RGB pixels (rows and columns)."""
    n = int(2 * r / cell) + 2
    g = Image.new('RGBA', (n * cell, n * cell), (12, 12, 16, 255))
    gd = ImageDraw.Draw(g)
    for rr in range(n):
        for cc in range(n):
            k = (rr + cc) / (2 * n)
            base = (int(250 - 60 * k), int(150 - 40 * k), int(200 + 40 * k))
            if 3 <= rr <= 5 and 2 <= cc <= 4:
                base = (90, 200, 120)
            x0, y0 = cc * cell, rr * cell
            sw = (cell - 12) / 3
            for j, ch in enumerate(((255, 40, 40), (40, 230, 60), (50, 90, 255))):
                v = base[j] / 255
                col = tuple(int(c * (0.25 + 0.75 * v)) for c in ch)
                gd.rounded_rectangle([x0 + 6 + j * sw + 1, y0 + 6, x0 + 6 + (j + 1) * sw - 1, y0 + cell - 6], 4, fill=col)
    off = (n * cell - 2 * r) / 2
    if hl_row is not None:
        u, row = hl_row
        gd.rectangle([0, row * cell, n * cell * u, (row + 1) * cell], outline=(255, 220, 60), width=10)
    if hl_col is not None:
        u, col_ = hl_col
        gd.rectangle([col_ * cell, 0, (col_ + 1) * cell, n * cell * u], outline=(255, 220, 60), width=10)
    g = g.crop((int(off), int(off), int(off + 2 * r), int(off + 2 * r)))
    mask = Image.new('L', (2 * r, 2 * r), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    sh = Image.new('RGBA', (2 * r + 80, 2 * r + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([40, 50, 2 * r + 40, 2 * r + 50], fill=(0, 0, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (int(cx - r - 40), int(cy - r - 40)))
    img.paste(g, (int(cx - r), int(cy - r)), mask)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(60, 60, 70), width=26)
    d.ellipse([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], outline=(200, 200, 210), width=6)
    a = math.radians(45)
    d.line([(cx + math.cos(a) * r, cy + math.sin(a) * r), (cx + math.cos(a) * (r + 230), cy + math.sin(a) * (r + 230))], fill=(60, 60, 70), width=56)

RGIRL = dict(PRESETS['girl'], top=(240, 110, 160))
RBOY = dict(PRESETS['boy'], skin='medium', hair='messy', hair_color=(30, 25, 20), top=(70, 170, 220), hat=None)
DESIGNER = dict(PRESETS['boss'], skin='light', hair='messy', hair_color=(60, 45, 35), top=(90, 90, 100), tie=None, glasses=True)
MOVER = dict(PRESETS['worker'], skin='tan', top=(230, 120, 50), hat='cap', hat_color=(40, 90, 160))
PCHEF = dict(PRESETS['chef'], skin='light', hair_color=(40, 30, 25))
TEACH2 = dict(PRESETS['woman'], skin='dark', hair='curly', hair_color=(30, 22, 18), top=(60, 150, 140), dress=False, bottom=(60, 60, 90), glasses=True)

PHONE_W = 600
def hero_phone(img, t, cx=500, cy=1290, w=PHONE_W, rot=-4):
    sp = phone_big(w)
    floor_shadow(img, cx + 30, cy + sp.height / 2 + 40, w * 0.8, 0.4)
    put(img, sp, cx, cy + 8 * math.sin(t * 2.2), 1.0, rot + 1.2 * math.sin(t * 1.7))
    return sp

# 0  Why is almost everything a rectangle?
class X0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (wx(self, 'almost') - 0.05, 'tick', 0.3), (wx(self, 'everything') - 0.05, 'pop', 0.35),
                (wx(self, 'rectangle') - 0.08, 'scratch', 0.3), (wx(self, 'rectangle') + 0.25, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.1, 580, 1200)]
    def plate(self):
        return room_plate()
    def dyn(self, img, t):
        rc = wx(self, 'rectangle') - 0.08
        ev = wx(self, 'everything') - 0.05
        sp = hero_phone(img, t, 520, 1330, PHONE_W, 0)
        x0, y0 = 520 - sp.width / 2 - 14, 1330 - sp.height / 2 - 14
        x1, y1 = 520 + sp.width / 2 + 14, 1330 + sp.height / 2 + 14
        ring(img, x0 + 40, y1 - 40, 100, t, 0.15, col=RRED, width=14)
        ring(img, x1 - 40, y1 - 40, 100, t, ev, col=RRED, width=14)
        rect_trace(img, x0, y0, x1, y1, t, rc, dur=0.55)
        P(img, RGIRL, 1110, 2290, t, 'think' if t < rc else 'shocked', arm_l=150 + 6 * math.sin(t * 7), arm_r=20 if t < rc else 160,
          scale=0.95, look_dir=-1)

# 1  Your phone, your books, your door, even your bed.
class X1(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'phone') - 0.05, 'pop', 0.35), (wx(self, 'books') - 0.05, 'pop', 0.35),
                (wx(self, 'door') - 0.05, 'pop', 0.35), (wx(self, 'bed') - 0.05, 'bigpop', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.08, 640, 1250), (wx(self, 'books') - 0.05, 1.12, 1.15, 720, 1000),
                (wx(self, 'door') - 0.05, 1.12, 1.15, 330, 1150), (wx(self, 'bed') - 0.05, 1.0, 1.03, CX, 1250)]
    def plate(self):
        return room_plate()
    def dyn(self, img, t):
        ph = wx(self, 'phone') - 0.05
        bk = wx(self, 'books') - 0.05
        dr = wx(self, 'door') - 0.05
        bd = wx(self, 'bed') - 0.05
        look = 1 if t < dr else (-1 if t < bd else 1)
        a = P(img, RGIRL, 640, 2200, t, 'happy' if t < bd else 'shocked', talk=talk_frame(t), arm_l=20 if t < dr else 140, arm_r=140 if t < dr else 20,
              scale=0.85, look_dir=look)
        # phone in her raised hand
        hx, hy = a['hand_r'] if t < dr else a['hand_l']
        ps = phone_big(170)
        put(img, ps, hx, hy - 120, 1.0, 0)
        if t >= ph:
            rect_trace(img, hx - 95, hy - 120 - ps.height / 2 - 10, hx + 95, hy - 120 + ps.height / 2 + 10, t, ph, dur=0.25, width=12, corners=False)
        rect_trace(img, *ROOM_BOOKS, t, bk, dur=0.35, width=14, corners=False)
        rect_trace(img, *ROOM_DOOR, t, dr, dur=0.35, width=14, corners=False)
        rect_trace(img, *ROOM_BED, t, bd, dur=0.35, width=14, corners=False)

# 2  And no, it's not because designers are boring.
class X2(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'no') - 0.02, 'buzzer', 0.35), (wx(self, 'designers') - 0.05, 'pop', 0.35),
                (wx(self, 'boring') - 0.05, 'bloop', 0.4), (wx(self, 'boring') + 0.35, 'thud', 0.4)]
    def shots(self):
        return [(0.0, 1.02, 1.06, 640, 1200), (wx(self, 'boring') - 0.05, 1.1, 1.14, 760, 1000)]
    def plate(self):
        return designer_plate()
    def dyn(self, img, t):
        ds = wx(self, 'designers') - 0.05
        br = wx(self, 'boring') - 0.05
        d = ImageDraw.Draw(img)
        # desk + monitor with shapes
        desk_front(img, 1700)
        d.rounded_rectangle([700, 1180, 1180, 1520], 20, fill=(35, 35, 45))
        d.rectangle([724, 1204, 1156, 1496], fill=(245, 245, 250))
        d.rectangle([900, 1520, 980, 1640], fill=(60, 60, 70))
        d.rectangle([840, 1640, 1040, 1680], fill=(60, 60, 70))
        if t >= ds:
            d.ellipse([760, 1250, 900, 1390], outline=(240, 90, 140), width=10)
            d.polygon([(960, 1440), (1030, 1260), (1100, 1440)], outline=(80, 160, 230), width=10)
            d.rectangle([790, 1410, 940, 1470], fill=(250, 200, 70))
        P(img, DESIGNER, 380, 2560, t, 'happy' if t < br else 'sad', talk=talk_frame(t), arm_l=20, arm_r=120 + 8 * math.sin(t * 6), scale=1.0, look_dir=1)
        thought(img, 820, 800, 560, 420, t, 0.15)
        if t >= 0.3:
            k = 1 if t < br else 0.92 + 0.04 * math.sin(t * 3)
            d.rectangle([680, 680, 960, 900], fill=(200, 200, 205) if t >= br else (230, 230, 235), outline=(150, 150, 160), width=10)
            if t >= br:
                # yawning face on the dull rectangle
                d.line([(740, 760), (790, 760)], fill=(90, 90, 100), width=8)
                d.line([(850, 760), (900, 760)], fill=(90, 90, 100), width=8)
                d.ellipse([795, 800, 845, 860], fill=(90, 90, 100))
        red_x(img, 820, 800, t, br + 0.35, 230)

# 3  Try pushing circles together, and there are always little gaps left between them.
class X3(Sc):
    def events(self):
        ev = [(0.04, 'swipe', 0.3)]
        for k in range(0, 24, 4):
            ev.append((self.ct(k), 'tick', 0.25))
        ev += [(wx(self, 'gaps') - 0.05, 'buzzer', 0.3), (wx(self, 'between') - 0.05, 'pop', 0.3)]
        return ev
    def ct(self, k):
        s0 = wx(self, 'circles') - 0.1
        s1 = wx(self, 'always') - 0.1
        return s0 + (s1 - s0) * (k // 4) / 6
    def shots(self):
        return [(0.0, 1.0, 1.03, CX, 1150), (wx(self, 'gaps') - 0.05, 1.25, 1.3, 560, 960)]
    def plate(self):
        return desk_plate()
    def dyn(self, img, t):
        gp = wx(self, 'gaps') - 0.05
        glow = 0
        if t >= gp:
            glow = 0.55 + 0.35 * math.sin((t - gp) * 9)
        tray(img, glow)
        d = ImageDraw.Draw(img)
        for k, (cx, cy) in enumerate(circle_slots()):
            tk = self.ct(k)
            if t < tk:
                continue
            u = ease_out(clamp01((t - tk) / 0.35))
            x = cx + (1 - u) * 900
            cookie(d, x, cy, CIRC_R - 1, k)
        P(img, RBOY, 1060, 2420, t, 'think' if t < gp else 'nervous', arm_l=150 + 8 * math.sin(t * 6), arm_r=20, scale=0.85, look_dir=-1)

# 4  But rectangles slide together with zero gaps, so boxes fill trucks and tiles cover floors.
class X4(Sc):
    def events(self):
        ev = [(0.02, 'swipe', 0.3)]
        for k in range(0, 16, 4):
            ev.append((self.bt(k), 'tick', 0.25))
        ev += [(wx(self, 'zero') - 0.05, 'ding', 0.4), (wx(self, 'boxes') - 0.1, 'swipe', 0.35)]
        for k in range(4):
            ev.append((self.boxt(k), 'thud', 0.3))
        ev += [(wx(self, 'tiles') - 0.08, 'swipe', 0.3), (wx(self, 'floors') - 0.05, 'tape', 0.3), (wx(self, 'floors') + 0.15, 'tick', 0.3)]
        return ev
    def bt(self, k):
        s0 = 0.1
        s1 = wx(self, 'zero') - 0.15
        return s0 + (s1 - s0) * (k // 4) / 4
    def boxt(self, k):
        s0 = wx(self, 'boxes') - 0.05
        s1 = wx(self, 'tiles') - 0.2
        return s0 + (s1 - s0) * k / 4
    def shots(self):
        bx = wx(self, 'boxes') - 0.1
        return [(0.0, 1.0, 1.03, CX, 1150), (bx, 1.0, 1.04, CX, 1150), (wx(self, 'tiles') - 0.08, 1.05, 1.08, CX, 1700)]
    def plate(self):
        return desk_plate()
    def dyn(self, img, t):
        bx = wx(self, 'boxes') - 0.1
        tl = wx(self, 'tiles') - 0.08
        ze = wx(self, 'zero') - 0.05
        if t < bx:
            tray(img)
            d = ImageDraw.Draw(img)
            for k, (x0, y0, w, h) in enumerate(rect_slots()):
                tk = self.bt(k)
                if t < tk:
                    continue
                u = ease_out(clamp01((t - tk) / 0.3))
                x = x0 + (1 - u) * 900
                c = BLOCK_COLS[k % len(BLOCK_COLS)]
                d.rectangle([x, y0, x + w, y0 + h], fill=c, outline=dk(c, 0.8), width=4)
                d.rectangle([x + 14, y0 + 14, x + w - 14, y0 + 30], fill=lt(c, 0.35))
            if t >= ze:
                check_mark(img, 1010, 620, t, ze, 110)
            P(img, RBOY, 1060, 2420, t, 'happy' if t < ze else 'proud', arm_l=150, arm_r=20 if t < ze else 150, scale=0.85, look_dir=-1)
            return
        img.paste(truckbay_plate(), (0, 0))
        # boxes fill the truck in rows
        bw, bh = 200, 195
        for k in range(16):
            tk = self.boxt(k // 4) + (k % 4) * 0.06
            if t < tk:
                continue
            r, c = 3 - k // 4, k % 4
            u = ease_out(clamp01((t - tk) / 0.22))
            x = 250 + c * bw
            y = 700 + r * bh - (1 - u) * 260
            img.alpha_composite(cbox_face(bw, bh), (int(x), int(y)))
        if t >= tl:
            # tiles cover the floor in a wave
            d = ImageDraw.Draw(img)
            u = (t - tl) / max(0.4, self.dur - (tl) - 0.1)
            rows = 7
            for r in range(rows):
                ya = 1700 + 604 * (r / rows) ** 1.25
                yb = 1700 + 604 * ((r + 1) / rows) ** 1.25
                wa = 120 + 220 * (r / rows)
                wb = 120 + 220 * ((r + 1) / rows)
                for c in range(-6, 7):
                    if (r + abs(c)) / 12 > u * 1.2:
                        continue
                    col = (240, 240, 235) if (r + c) % 2 == 0 else (90, 150, 200)
                    d.polygon([(CX + c * wa, ya), (CX + (c + 1) * wa, ya), (CX + (c + 1) * wb, yb), (CX + c * wb, yb)], fill=col, outline=(60, 60, 70))
        P(img, MOVER, 1060, 2250, t, 'happy' if t < tl else 'proud', talk=False, arm_l=150 + 10 * math.sin(t * 8), arm_r=20, scale=0.78, look_dir=-1)

# 5  Now look at your phone screen: it's made of tiny dots called pixels, lined up in rows and columns.
class X5(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'screen') - 0.05, 'pop', 0.3), (wx(self, 'tiny') - 0.1, 'riser', 0.35),
                (wx(self, 'pixels') - 0.05, 'bigpop', 0.4), (wx(self, 'rows') - 0.05, 'swipe', 0.3), (wx(self, 'columns') - 0.05, 'swipe', 0.3)]
    def shots(self):
        tn = wx(self, 'tiny') - 0.1
        return [(0.0, 1.0, 1.05, CX, 1250), (tn, 1.0, 1.06, 600, 1050)]
    def plate(self):
        return living_plate()
    def dyn(self, img, t):
        sc_ = wx(self, 'screen') - 0.05
        tn = wx(self, 'tiny') - 0.1
        px = wx(self, 'pixels') - 0.05
        rw = wx(self, 'rows') - 0.05
        cl = wx(self, 'columns') - 0.05
        sp = hero_phone(img, t, 470, 1250, 560, -3)
        if t >= sc_:
            ring(img, 470, 1250, 330, t, sc_, col=RRED, width=14) if t < tn else None
        P(img, RGIRL, 1110, 2300, t, 'happy' if t < px else 'shocked', talk=False, arm_l=150 + 6 * math.sin(t * 6), arm_r=20, scale=0.9, look_dir=-1)
        if t >= tn:
            u = ease_back(clamp01((t - tn) / 0.35), 1.8)
            r = int(360 * u)
            if r > 20:
                hr = (clamp01((t - rw) / 0.35), 3) if t >= rw else None
                hc = (clamp01((t - cl) / 0.35), 3) if t >= cl else None
                pixel_lens(img, 560, 1000, r, t, hl_row=hr, hl_col=hc, cell=112)

# 6  And rows and columns make, you guessed it, a rectangle.
class X6(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'rows') - 0.05, 'tick', 0.3), (wx(self, 'columns') - 0.05, 'tick', 0.3),
                (wx(self, 'guessed') - 0.05, 'riser', 0.3), (wx(self, 'rectangle') - 0.05, 'bigpop', 0.45), (wx(self, 'rectangle') + 0.3, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.04, CX, 1150), (wx(self, 'rectangle') - 0.05, 1.06, 1.1, CX, 900)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        rw = wx(self, 'rows') - 0.05
        cl = wx(self, 'columns') - 0.05
        rc = wx(self, 'rectangle') - 0.05
        d = ImageDraw.Draw(img)
        nx, ny, cell = 10, 6, 84
        gx0, gy0 = CX - nx * cell / 2, 520
        cols = [(250, 90, 90), (80, 170, 240), (250, 190, 50), (90, 200, 120), (170, 110, 230), (250, 130, 60)]
        for r in range(ny):
            for c in range(nx):
                if t < rw:
                    continue
                if t < cl and r > 0:
                    continue
                if t >= cl:
                    tk = cl + r * 0.07
                    if t < tk:
                        continue
                else:
                    if t < rw + c * 0.035:
                        continue
                col = cols[(r + c * 2) % len(cols)]
                d.rounded_rectangle([gx0 + c * cell + 6, gy0 + r * cell + 6, gx0 + (c + 1) * cell - 6, gy0 + (r + 1) * cell - 6], 10, fill=col)
        rect_trace(img, gx0 - 6, gy0 - 6, gx0 + nx * cell + 6, gy0 + ny * cell + 6, t, rc, dur=0.45, width=16)
        P(img, TEACH2, 250, 2520, t, 'smile' if t < rc else 'proud', talk=talk_frame(t), arm_l=20, arm_r=150 + 8 * math.sin(t * 5), scale=0.95, look_dir=1)
        P(img, RGIRL, 1050, 2560, t, 'think' if t < rc else 'shocked', arm_l=150 if t >= rc else 20, arm_r=20 if t < rc else 160, scale=0.85, look_dir=-1, phase=1)

# 7  Here's the wildest part: even a round pizza comes in a square box.
class X7(Sc):
    def events(self):
        return [(0.02, 'scratch', 0.4), (wx(self, 'wildest') - 0.05, 'riser', 0.3), (wx(self, 'round') - 0.05, 'pop', 0.35),
                (wx(self, 'pizza') - 0.05, 'sizzle', 0.25), (wx(self, 'square') - 0.05, 'thud', 0.4), (wx(self, 'box') - 0.05, 'bigpop', 0.4)]
    def shots(self):
        rd = wx(self, 'round') - 0.05
        return [(0.0, 1.0, 1.04, CX, 1200), (rd, 1.1, 1.14, 600, 1250), (wx(self, 'square') - 0.05, 1.04, 1.08, 600, 1250)]
    def plate(self):
        return pizzeria_plate()
    def dyn(self, img, t):
        rd = wx(self, 'round') - 0.05
        sq = wx(self, 'square') - 0.05
        P(img, PCHEF, 1080, 1700, t, 'happy' if t < sq else 'wink', talk=talk_frame(t), arm_l=140 + 8 * math.sin(t * 5), arm_r=20, scale=0.85, look_dir=-1)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 1480, PW, 1560], fill=(230, 225, 215))
        d.rectangle([0, 1560, PW, 1720], fill=(60, 120, 85))
        if t < sq:
            pz = pizza_sp(300)
            floor_shadow(img, 600, 1500, 380, 0.35)
            put(img, pz.resize((pz.width, int(pz.height * 0.55))), 600, 1360 + 4 * math.sin(t * 3), 1.0, 0)
            if t < rd:
                for k in range(3):
                    sx = 500 + k * 100
                    ph = (t * 0.9 + k / 3) % 1
                    d.line([(sx + 15 * math.sin(ph * 6), 1250 - ph * 200), (sx + 15 * math.sin(ph * 6 + 1), 1200 - ph * 200)], fill=(255, 255, 255, int(200 * (1 - ph))), width=8)
            ring(img, 600, 1360, 360, t, rd, col=RRED, width=14)
        else:
            u = clamp01((t - sq) / 0.3)
            bx = pbox_3d(780, 1 - u)
            floor_shadow(img, 600, 1520, 460, 0.35)
            put(img, bx, 600, 1520 - bx.height / 2, 1.0, 0)
            ring(img, 640, 1400, 420, t, sq + 0.35, col=RRED, width=14)
        P(img, RGIRL, 230, 2560, t, 'think' if t < sq else 'shocked', arm_l=20, arm_r=150 if t >= rd else 20, scale=0.85, look_dir=1)

# 8  That's because a square box folds from one flat sheet of cardboard, and stacks with no wasted space.
class X8(Sc):
    def events(self):
        ev = [(0.04, 'swipe', 0.3), (wx(self, 'folds') - 0.05, 'rustle', 0.4), (wx(self, 'one') - 0.05, 'pop', 0.35),
              (wx(self, 'cardboard') - 0.05, 'tape', 0.35), (wx(self, 'stacks') - 0.05, 'swipe', 0.3)]
        for k in range(6):
            ev.append((self.st(k), 'thud', 0.25))
        ev.append((wx(self, 'space') - 0.05, 'ding', 0.4))
        return ev
    def st(self, k):
        s0 = wx(self, 'stacks') - 0.05
        s1 = wx(self, 'space') - 0.1
        return s0 + (s1 - s0) * k / 6
    def shots(self):
        stx = wx(self, 'stacks') - 0.05
        return [(0.0, 1.0, 1.04, CX, 1150), (wx(self, 'one') - 0.05, 1.08, 1.12, 560, 1000), (stx, 1.0, 1.04, CX, 1200)]
    def plate(self):
        return pizzeria_plate()
    def dyn(self, img, t):
        fo = wx(self, 'folds') - 0.05
        on = wx(self, 'one') - 0.05
        cb = wx(self, 'cardboard') - 0.05
        stx = wx(self, 'stacks') - 0.05
        sp_ = wx(self, 'space') - 0.05
        d = ImageDraw.Draw(img)
        if t < stx:
            # flat sheet on a big cutting board (top-down insert)
            d.rounded_rectangle([110, 520, 1186, 1440], 30, fill=(235, 225, 205), outline=(160, 120, 80), width=14)
            fold = 0.0
            if t >= cb:
                fold = clamp01((t - cb) / max(0.4, stx - cb - 0.1))
            box_net(img, 648, 1080, 380, fold)
            if t >= on and fold == 0:
                rect_trace(img, 648 - 190 - 122, 1080 - 190 - 380, 648 + 190 + 122, 1080 + 190 + 122, t, on, col=RGRN, width=12, dur=0.35, corners=False)
            P(img, PCHEF, 1130, 2320, t, 'happy', talk=talk_frame(t), arm_l=150 + 8 * math.sin(t * 5), arm_r=20, scale=0.85, look_dir=-1)
        else:
            # stack grows on the counter
            for k in range(6):
                tk = self.st(k)
                if t < tk:
                    continue
                u = ease_out(clamp01((t - tk) / 0.22))
                sp = pbox_flat(460, 110)
                y = 1490 - (k + 1) * 118 - (1 - u) * 300
                put(img, sp, 520, y + sp.height / 2, 1.0, 0)
            if t >= sp_:
                check_mark(img, 900, 680, t, sp_, 100)
            P(img, PCHEF, 1040, 1700, t, 'proud', talk=talk_frame(t), arm_l=150, arm_r=20, scale=0.8, look_dir=-1)
            d.rectangle([0, 1480, PW, 1560], fill=(230, 225, 215))
            d.rectangle([0, 1560, PW, PH], fill=(60, 120, 85))
            P(img, RBOY, 230, 2560, t, 'shocked' if t < sp_ else 'happy', arm_l=20, arm_r=150, scale=0.85, look_dir=1)

# 9  Gaps, grids and pizza, that's why almost everything is a rectangle.
class X9(Sc):
    def events(self):
        return [(0.04, 'swipe', 0.3), (wx(self, 'Gaps') - 0.03, 'pop', 0.35), (wx(self, 'grids') - 0.05, 'pop', 0.35),
                (wx(self, 'pizza') - 0.05, 'pop', 0.35), (wx(self, 'why') - 0.05, 'swipe', 0.35), (wx(self, 'rectangle') - 0.05, 'ding', 0.45)]
    def shots(self):
        wy = wx(self, 'why') - 0.05
        return [(0.0, 1.0, 1.04, CX, 1200), (wy, 1.0, 1.08, 580, 1250)]
    def plate(self):
        return room_plate()
    def dyn(self, img, t):
        gp = wx(self, 'Gaps') - 0.03
        gr = wx(self, 'grids') - 0.05
        pz = wx(self, 'pizza') - 0.05
        wy = wx(self, 'why') - 0.05
        rc = wx(self, 'rectangle') - 0.05
        if t < wy:
            d = ImageDraw.Draw(img)
            # three framed pictures pop onto the wall/bed: cookie tray, pixel grid, pizza box
            items = [(gp, 350, 900), (gr, 850, 900), (pz, 600, 1250)]
            for k, (tk, cx, cy) in enumerate(items):
                if t < tk:
                    continue
                u = ease_back(clamp01((t - tk) / 0.3), 2)
                card = Image.new('RGBA', (380, 300), (0, 0, 0, 0))
                cd = ImageDraw.Draw(card)
                cd.rounded_rectangle([0, 0, 379, 299], 24, fill=(255, 255, 255), outline=(60, 60, 70), width=6)
                if k == 0:
                    cd.rectangle([30, 30, 350, 270], fill=(150, 156, 168))
                    for rr in range(3):
                        for cc in range(4):
                            cookie(cd, 70 + cc * 80, 70 + rr * 80, 38, rr * 4 + cc)
                elif k == 1:
                    for rr in range(4):
                        for cc in range(6):
                            cd.rounded_rectangle([40 + cc * 50, 40 + rr * 55, 84 + cc * 50, 88 + rr * 55], 6, fill=BLOCK_COLS[(rr + cc) % 6])
                else:
                    bx = pbox_3d(300, 0)
                    bx = bx.crop(bx.getbbox())
                    card.alpha_composite(bx, (int(190 - bx.width / 2), int(160 - bx.height / 2)))
                put(img, card, cx, cy, 0.4 + 0.6 * u, (-5, 4, -2)[k])
            P(img, RGIRL, 1080, 2300, t, 'happy', talk=talk_frame(t), arm_l=150 + 10 * math.sin(t * 6), arm_r=20, scale=0.9, look_dir=-1)
        else:
            sp = hero_phone(img, t, 520, 1290, PHONE_W, 0)
            x0, y0 = 520 - sp.width / 2 - 14, 1290 - sp.height / 2 - 14
            x1, y1 = 520 + sp.width / 2 + 14, 1290 + sp.height / 2 + 14
            rect_trace(img, x0, y0, x1, y1, t, rc, dur=0.4)
            P(img, RGIRL, 1110, 2290, t, 'proud', arm_l=150, arm_r=160, scale=0.95, look_dir=-1)


# ================================================================ Why Old Cars Had Giant Steering Wheels (2026-12-07)
IVORY = (238, 228, 204)
IVORY_D = (176, 160, 128)
CHROME = (214, 220, 228)
CHROME_D = (130, 138, 150)
TEAL = (86, 178, 172)
MINT = (150, 215, 190)
CHERRY = (214, 64, 70)
PINKC = (240, 150, 175)
CREAM = (245, 222, 150)
YEL = (255, 214, 60)
GRN = (70, 200, 110)

WGIRL = dict(PRESETS['girl'], top=(240, 110, 160))
WDRIVER = dict(PRESETS['salesman'], hat='fedora', hat_color=(90, 70, 55), top=(120, 90, 70), tie=(170, 50, 60))
WMECH = dict(PRESETS['worker'], hat='cap', hat_color=(60, 110, 170), top=(70, 110, 170), skin='brown')
WENG = dict(PRESETS['scientist'], coat=False, top=(230, 225, 210), tie=(70, 90, 140), hair='side', hair_color=(90, 60, 40), mustache=True, skin='light')
DAVIS = dict(PRESETS['boss'], skin='light', hair='side', hair_color=(80, 60, 45), top=(110, 95, 80), tie=(120, 50, 50), glasses=True, mustache=True)
WKID = dict(PRESETS['boy'], skin='medium', hair='messy', hair_color=(30, 25, 20), top=(70, 170, 220), hat=None)
WSALES = dict(PRESETS['salesman'], hat=None, top=(60, 70, 110), tie=(200, 60, 70))


def ww(sc, word, nth=0):
    try:
        return wx(sc, word, nth=nth)
    except KeyError:
        return sc.we(word)


# ---------------------------------------------------------------- steering wheels
_SW = {}
def steering_wheel(D, style='old', rot=0):
    key = (D, style, int(round(rot)) % 360)
    if key in _SW:
        return _SW[key]
    pad = 30
    im, d = _ss(D + 2 * pad, D + 2 * pad)
    s = SS
    c = (D / 2 + pad) * s
    R = D / 2 * s
    def circ(r, **kw):
        d.ellipse([c - r, c - r, c + r, c + r], **kw)
    if style == 'old':
        rw = D * 0.05 * s
        # spokes (thin chrome rods, 3 o'clock / 9 o'clock low + 6 o'clock)
        for ang in (200, 340, 90):
            a = math.radians(ang)
            x1, y1 = c + math.cos(a) * (R - rw / 2), c + math.sin(a) * (R - rw / 2)
            d.line([(c, c), (x1, y1)], fill=CHROME_D, width=int(D * 0.034 * s))
            d.line([(c, c), (x1, y1)], fill=CHROME, width=int(D * 0.022 * s))
        # horn ring
        circ(R * 0.62, outline=CHROME_D, width=int(D * 0.02 * s))
        circ(R * 0.62 - D * 0.004 * s, outline=CHROME, width=int(D * 0.011 * s))
        # rim with finger grips + highlight
        circ(R + 2 * s, outline=IVORY_D, width=int(rw + 4 * s))
        circ(R, outline=IVORY, width=int(rw))
        for k in range(36):
            a = math.radians(k * 10)
            x, y = c + math.cos(a) * (R - rw / 2), c + math.sin(a) * (R - rw / 2)
            d.line([(x + math.cos(a) * rw * 0.4, y + math.sin(a) * rw * 0.4), (x + math.cos(a) * rw * 0.5, y + math.sin(a) * rw * 0.5)], fill=IVORY_D, width=2 * s)
        d.arc([c - R + rw * 0.3, c - R + rw * 0.3, c + R - rw * 0.3, c + R - rw * 0.3], 200, 290, fill=(255, 252, 240), width=int(rw * 0.28))
        # hub
        circ(D * 0.13 * s, fill=CHROME_D)
        circ(D * 0.115 * s, fill=CHROME)
        circ(D * 0.085 * s, fill=IVORY)
        circ(D * 0.05 * s, fill=(200, 60, 60))
        circ(D * 0.03 * s, fill=(240, 120, 110))
    else:
        rw = D * 0.12 * s
        for ang in (180, 0, 90):
            a = math.radians(ang)
            x1, y1 = c + math.cos(a) * (R - rw / 2), c + math.sin(a) * (R - rw / 2)
            d.line([(c, c), (x1, y1)], fill=(70, 72, 80), width=int(D * 0.16 * s))
            d.line([(c, c), (x1, y1)], fill=(150, 155, 165), width=int(D * 0.03 * s))
        circ(R, outline=(36, 36, 42), width=int(rw))
        d.arc([c - R + rw * 0.25, c - R + rw * 0.25, c + R - rw * 0.25, c + R - rw * 0.25], 200, 300, fill=(90, 90, 100), width=int(rw * 0.2))
        d.rounded_rectangle([c - D * 0.2 * s, c - D * 0.15 * s, c + D * 0.2 * s, c + D * 0.17 * s], int(D * 0.08 * s), fill=(48, 48, 56))
        circ(D * 0.05 * s, fill=(110, 115, 125))
    sp = _down(im)
    if rot:
        sp = sp.rotate(-rot, resample=Image.BICUBIC)
    _SW[key] = sp
    return sp


def put_wheel(img, D, cx, cy, rot=0, style='old', shadow=True):
    if shadow:
        sh = Image.new('RGBA', (D + 120, D + 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([60, 60, D + 60, D + 60], outline=(0, 0, 0, 90), width=int(D * 0.06))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        paste_at(img, sh, int(cx - sh.width / 2 + 18), int(cy - sh.height / 2 + 26))
    sp = steering_wheel(D, style, rot)
    paste_at(img, sp, int(cx - sp.width / 2), int(cy - sp.height / 2))


def size_arrow(img, cx, cy, half, t, t0, col=YEL, ang=0.0, w=18):
    if t < t0:
        return
    u = ease_out(clamp01((t - t0) / 0.35))
    d = ImageDraw.Draw(img)
    ca, sa = math.cos(ang), math.sin(ang)
    h = half * u
    p0, p1 = (cx - ca * h, cy - sa * h), (cx + ca * h, cy + sa * h)
    for c_, w_ in (((30, 30, 35), w + 12), (col, w)):
        d.line([p0, p1], fill=c_, width=w_)
        for (px, py), sg in ((p0, -1), (p1, 1)):
            hl = 60 + (8 if c_ != col else 0)
            tip = (px + sg * ca * (8 if c_ != col else 0), py + sg * sa * (8 if c_ != col else 0))
            q1 = (px - sg * hl * math.cos(ang - sg * 0.0) + sa * hl * 0.6, py - sg * hl * math.sin(ang) - ca * hl * 0.6)
            q2 = (px - sg * hl * math.cos(ang) - sa * hl * 0.6, py - sg * hl * math.sin(ang) + ca * hl * 0.6)
            d.polygon([tip, q1, q2], fill=c_)


def sweat(img, x, y, t, t0=0.0, n=3):
    if t < t0:
        return
    d = ImageDraw.Draw(img)
    for k in range(n):
        ph = ((t - t0) * 1.4 + k / n) % 1
        px = x + (k - 1) * 46 + (k - 1) * 30 * ph
        py = y + 160 * ph
        a = 1 - ph
        r = 16
        col = (120, 190, 240)
        d.polygon([(px, py - r * 1.9), (px - r, py), (px + r, py)], fill=col)
        d.ellipse([px - r, py - r, px + r, py + r], fill=col, outline=(60, 120, 190), width=3)


def strain_lines(img, x, y, t, r=110):
    d = ImageDraw.Draw(img)
    for k in range(5):
        a = math.radians(-150 + k * 30)
        j = 10 * math.sin(t * 30 + k)
        d.line([(x + math.cos(a) * (r + j), y + math.sin(a) * (r + j)), (x + math.cos(a) * (r + 50 + j), y + math.sin(a) * (r + 50 + j))], fill=(40, 30, 35), width=8)


def curved_arrow(img, cx, cy, r, a0, a1, t, t0, col=YEL, w=22, dur=0.4):
    """arc arrow from angle a0 to a1 (degrees, screen coords)"""
    if t < t0:
        return
    u = ease_out(clamp01((t - t0) / dur))
    a_end = a0 + (a1 - a0) * u
    d = ImageDraw.Draw(img)
    lo, hi = (a0, a_end) if a_end >= a0 else (a_end, a0)
    for c_, w_ in (((30, 30, 35), w + 12), (col, w)):
        d.arc([cx - r, cy - r, cx + r, cy + r], lo, hi, fill=c_, width=w_)
    if u > 0.2:
        ar = math.radians(a_end)
        sg = 1 if a1 >= a0 else -1
        tx, ty = cx + math.cos(ar) * r, cy + math.sin(ar) * r
        tang = ar + sg * math.pi / 2
        hl = 62
        tip = (tx + math.cos(tang) * hl * 0.6, ty + math.sin(tang) * hl * 0.6)
        q1 = (tx + math.cos(ar) * hl * 0.6, ty + math.sin(ar) * hl * 0.6)
        q2 = (tx - math.cos(ar) * hl * 0.6, ty - math.sin(ar) * hl * 0.6)
        d.polygon([(tip[0] + math.cos(tang) * 8, tip[1] + math.sin(tang) * 8), (q1[0] + math.cos(ar) * 8, q1[1] + math.sin(ar) * 8),
                   (q2[0] - math.cos(ar) * 8, q2[1] - math.sin(ar) * 8)], fill=(30, 30, 35))
        d.polygon([tip, q1, q2], fill=col)


def wchip(img, items, t, cx=CX, cy=560):
    """items: list of (t0, text). Shows only the latest started one (one chip at a time)."""
    cur = None
    for (t0, txt) in items:
        if t >= t0:
            cur = (t0, txt)
    if cur:
        sp = chip(cur[1], 80, dot=(240, 90, 160))
        u = clamp01((t - cur[0]) / 0.25)
        paste_center(img, sp, cx, cy, scale=0.6 + 0.4 * ease_back(u, 2.2), alpha=clamp01(u * 3))


# ---------------------------------------------------------------- 1950s car, side view (front faces LEFT)
_CS = {}
def car_side(L=1000, col=TEAL, roof=None, glass_a=150, wheel_rot=0):
    key = (L, col, roof, glass_a, int(wheel_rot) % 360)
    if key in _CS:
        return _CS[key]
    Hh = int(L * 0.40)
    im, d = _ss(L, Hh)
    s = SS * L
    X = lambda u: u * s
    roof = roof or lt(col, 0.55)
    dc = dk(col, 0.7)
    # cabin
    d.polygon([(X(0.27), X(0.185)), (X(0.35), X(0.075)), (X(0.63), X(0.07)), (X(0.74), X(0.185))], fill=roof, outline=dk(roof, 0.7), width=int(X(0.004)))
    # glass (semi transparent so a driver behind shows through)
    gl = (170, 215, 235, glass_a)
    d.polygon([(X(0.30), X(0.18)), (X(0.365), X(0.09)), (X(0.475), X(0.09)), (X(0.475), X(0.18))], fill=gl)
    d.polygon([(X(0.495), X(0.18)), (X(0.495), X(0.09)), (X(0.615), X(0.088)), (X(0.705), X(0.18))], fill=gl)
    d.line([(X(0.37), X(0.10)), (X(0.42), X(0.10))], fill=(255, 255, 255, 160), width=int(X(0.006)))
    # body
    d.rounded_rectangle([X(0.02), X(0.17), X(0.985), X(0.315)], int(X(0.06)), fill=col, outline=dc, width=int(X(0.004)))
    # fenders
    for wxp in (0.2, 0.79):
        d.ellipse([X(wxp - 0.13), X(0.165), X(wxp + 0.13), X(0.33)], fill=col, outline=dc, width=int(X(0.004)))
    d.rounded_rectangle([X(0.03), X(0.2), X(0.975), X(0.305)], int(X(0.05)), fill=col)
    # tail fin
    d.polygon([(X(0.86), X(0.2)), (X(0.985), X(0.13)), (X(0.985), X(0.2))], fill=col, outline=dc)
    # chrome side spear
    d.line([(X(0.08), X(0.225)), (X(0.93), X(0.225))], fill=CHROME_D, width=int(X(0.012)))
    d.line([(X(0.08), X(0.222)), (X(0.93), X(0.222))], fill=CHROME, width=int(X(0.006)))
    # two-tone lower panel
    d.rounded_rectangle([X(0.3), X(0.235), X(0.7), X(0.29)], int(X(0.02)), fill=lt(col, 0.6))
    # door lines + handles
    for xd in (0.485,):
        d.line([(X(xd), X(0.18)), (X(xd), X(0.30))], fill=dc, width=int(X(0.004)))
    d.rounded_rectangle([X(0.43), X(0.205), X(0.46), X(0.213)], int(X(0.004)), fill=CHROME)
    d.rounded_rectangle([X(0.64), X(0.205), X(0.67), X(0.213)], int(X(0.004)), fill=CHROME)
    # bumpers
    d.rounded_rectangle([X(0.0), X(0.26), X(0.1), X(0.3)], int(X(0.02)), fill=CHROME, outline=CHROME_D, width=int(X(0.003)))
    d.rounded_rectangle([X(0.9), X(0.26), X(1.0), X(0.3)], int(X(0.02)), fill=CHROME, outline=CHROME_D, width=int(X(0.003)))
    # headlight + tail light
    d.ellipse([X(0.02), X(0.19), X(0.06), X(0.235)], fill=(255, 245, 200), outline=CHROME_D, width=int(X(0.004)))
    d.rounded_rectangle([X(0.965), X(0.15), X(0.985), X(0.2)], int(X(0.008)), fill=(230, 50, 50))
    # wheels
    for wxp in (0.2, 0.79):
        cx, cy, r = X(wxp), X(0.315), X(0.078)
        d.ellipse([cx - r * 1.08, cy - r * 1.08, cx + r * 1.08, cy + r * 1.02], fill=(25, 25, 30))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(35, 35, 40))
        d.ellipse([cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7], fill=(245, 245, 240))
        d.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45], fill=CHROME, outline=CHROME_D, width=int(X(0.003)))
        for k in range(4):
            a = math.radians(wheel_rot + k * 90)
            d.line([(cx + math.cos(a) * r * 0.1, cy + math.sin(a) * r * 0.1), (cx + math.cos(a) * r * 0.4, cy + math.sin(a) * r * 0.4)], fill=CHROME_D, width=int(X(0.005)))
    sp = _down(im)
    _CS[key] = sp
    return sp

CAR_WHEELS = ((0.2, 0.315), (0.79, 0.315))


def put_car(img, L, x, ground, col=TEAL, wheel_rot=0, glass_a=150, roof=None, shadow=True):
    sp = car_side(L, col, roof, glass_a, wheel_rot)
    if shadow:
        floor_shadow(img, x, ground + 6, L * 0.6, 0.45)
    top = ground - L * 0.395
    paste_at(img, sp, int(x - L / 2), int(top))
    return x - L / 2, top


# ---------------------------------------------------------------- car front view
_CF = {}
def car_front(w=800, col=TEAL, tire_w=0.13, squash=0.0):
    key = (w, col, round(tire_w, 3), round(squash, 2))
    if key in _CF:
        return _CF[key]
    Hh = int(w * 0.78)
    im, d = _ss(w, Hh)
    s = SS * w
    X = lambda u: u * s
    sq = squash * 0.05
    dc = dk(col, 0.7)
    # tires (behind body)
    for side in (-1, 1):
        cx = X(0.5 + side * 0.36)
        tw = X(tire_w)
        d.rounded_rectangle([cx - tw / 2, X(0.5), cx + tw / 2, X(0.75)], int(X(0.03)), fill=(30, 30, 34))
        for k in range(6):
            yy = X(0.52 + k * 0.04)
            d.line([(cx - tw / 2 + X(0.01), yy), (cx + tw / 2 - X(0.01), yy)], fill=(55, 55, 60), width=int(X(0.006)))
    o = X(sq)
    # cabin + windshield
    d.polygon([(X(0.2), X(0.33) + o), (X(0.27), X(0.12) + o), (X(0.73), X(0.12) + o), (X(0.8), X(0.33) + o)], fill=lt(col, 0.55), outline=dc, width=int(X(0.004)))
    d.polygon([(X(0.24), X(0.31) + o), (X(0.295), X(0.15) + o), (X(0.705), X(0.15) + o), (X(0.76), X(0.31) + o)], fill=(170, 215, 235))
    d.line([(X(0.32), X(0.18) + o), (X(0.42), X(0.18) + o)], fill=(240, 250, 255), width=int(X(0.008)))
    # body
    d.rounded_rectangle([X(0.04), X(0.3) + o, X(0.96), X(0.6) + o], int(X(0.08)), fill=col, outline=dc, width=int(X(0.004)))
    # fenders bulges
    for side in (-1, 1):
        cx = X(0.5 + side * 0.36)
        d.ellipse([cx - X(0.14), X(0.3) + o, cx + X(0.14), X(0.5) + o], fill=col)
    # headlights
    for side in (-1, 1):
        cx = X(0.5 + side * 0.36)
        d.ellipse([cx - X(0.07), X(0.33) + o, cx + X(0.07), X(0.47) + o], fill=CHROME, outline=CHROME_D, width=int(X(0.004)))
        d.ellipse([cx - X(0.05), X(0.35) + o, cx + X(0.05), X(0.45) + o], fill=(255, 248, 210))
    # grille (generic bars)
    d.rounded_rectangle([X(0.25), X(0.42) + o, X(0.75), X(0.55) + o], int(X(0.04)), fill=(60, 62, 70), outline=CHROME, width=int(X(0.012)))
    for k in range(1, 4):
        yy = X(0.42 + k * 0.0325) + o
        d.line([(X(0.27), yy), (X(0.73), yy)], fill=CHROME, width=int(X(0.008)))
    # bumper
    d.rounded_rectangle([X(0.02), X(0.56) + o, X(0.98), X(0.62) + o], int(X(0.03)), fill=CHROME, outline=CHROME_D, width=int(X(0.004)))
    sp = _down(im)
    _CF[key] = sp
    return sp


# ---------------------------------------------------------------- plates
@cached
def dash_plate(col=TEAL):
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    # outside view through windshield: 1950s street
    for y in range(0, 1300, 6):
        k = y / 1300
        d.rectangle([0, y, PW, y + 6], fill=(int(140 + 90 * k), int(195 + 40 * k), int(240 - 10 * k)))
    for (cx, cy, r) in ((260, 300, 70), (360, 280, 90), (980, 380, 80), (1080, 360, 60)):
        d.ellipse([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55], fill=(255, 255, 255))
    bl = [(0, 700, 260, (220, 150, 110)), (260, 760, 470, (240, 205, 150)), (470, 690, 700, (180, 120, 110)),
          (700, 780, 900, (230, 190, 120)), (900, 720, 1296, (200, 160, 140))]
    for (x0, y0, x1, c) in bl:
        d.rectangle([x0, y0, x1, 1150], fill=c)
        for wx_ in range(x0 + 30, x1 - 40, 70):
            for wy in range(y0 + 40, 1080, 90):
                d.rectangle([wx_, wy, wx_ + 36, wy + 50], fill=(120, 170, 200))
    d.rectangle([340, 1000, 640, 1060], fill=(220, 70, 70))
    for k in range(6):
        d.rectangle([340 + k * 50, 1000, 365 + k * 50, 1060], fill=(250, 245, 240))
    d.rectangle([0, 1150, PW, 1300], fill=(110, 110, 118))
    for k in range(5):
        d.rectangle([80 + k * 280, 1210, 200 + k * 280, 1226], fill=(240, 220, 120))
    im = im.filter(ImageFilter.GaussianBlur(5))
    d = ImageDraw.Draw(im)
    # windshield frame (thick dark pillars + curved top)
    d.rectangle([0, 0, PW, 120], fill=(44, 40, 44))
    d.polygon([(0, 0), (150, 0), (40, 1250), (0, 1250)], fill=(44, 40, 44))
    d.polygon([(PW, 0), (PW - 150, 0), (PW - 40, 1250), (PW, 1250)], fill=(44, 40, 44))
    d.ellipse([-200, 40, PW + 200, 260], fill=(44, 40, 44))
    d.rectangle([0, 0, PW, 150], fill=(44, 40, 44))
    # rear-view mirror
    d.rectangle([636, 150, 660, 250], fill=(60, 60, 66))
    d.rounded_rectangle([520, 240, 776, 320], 30, fill=CHROME, outline=CHROME_D, width=6)
    d.rounded_rectangle([536, 252, 760, 308], 22, fill=(150, 185, 205))
    # dashboard
    d.rounded_rectangle([-40, 1230, PW + 40, 1700], 70, fill=col)
    d.rectangle([0, 1300, PW, 2304], fill=dk(col, 0.82))
    d.rectangle([0, 1245, PW, 1275], fill=CHROME)
    d.rectangle([0, 1270, PW, 1280], fill=CHROME_D)
    # gauges + radio + glovebox
    d.ellipse([140, 1340, 460, 1600], fill=CHROME_D)
    d.ellipse([155, 1352, 445, 1588], fill=(250, 245, 230))
    for k in range(9):
        a = math.radians(200 + k * 17.5)
        d.line([(300 + math.cos(a) * 110, 1470 + math.sin(a) * 90), (300 + math.cos(a) * 130, 1470 + math.sin(a) * 106)], fill=(40, 40, 45), width=6)
    d.line([(300, 1470), (220, 1420)], fill=(220, 50, 50), width=8)
    d.rounded_rectangle([560, 1360, 820, 1470], 20, fill=CHROME, outline=CHROME_D, width=6)
    for k in range(9):
        d.line([(585 + k * 26, 1380), (585 + k * 26, 1450)], fill=CHROME_D, width=6)
    d.ellipse([570, 1490, 630, 1550], fill=CHROME)
    d.ellipse([750, 1490, 810, 1550], fill=CHROME)
    d.rounded_rectangle([890, 1350, 1220, 1540], 26, fill=lt(col, 0.15), outline=dk(col, 0.6), width=6)
    d.rounded_rectangle([1020, 1420, 1090, 1445], 10, fill=CHROME)
    # bench seat back at bottom
    d.rounded_rectangle([-60, 1900, PW + 60, 2400], 90, fill=(230, 220, 195))
    for k in range(8):
        d.line([(k * 180, 1920), (k * 180 + 20, 2304)], fill=(205, 192, 165), width=8)
    d.rectangle([0, 1700, PW, 1720], fill=dk(col, 0.6))
    return finish_plate(im, 0.42, 7)


@cached
def carshow_plate():
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, 1350, 6):
        k = y / 1350
        d.rectangle([0, y, PW, y + 6], fill=(int(120 + 110 * k), int(185 + 50 * k), int(240 - 5 * k)))
    for (cx, cy, r) in ((200, 330, 90), (330, 300, 70), (1000, 420, 110), (1120, 400, 70)):
        d.ellipse([cx - r, cy - r * 0.5, cx + r, cy + r * 0.5], fill=(255, 255, 255))
    # trees + hills
    d.ellipse([-300, 980, 900, 1500], fill=(120, 185, 110))
    d.ellipse([500, 1000, 1700, 1500], fill=(105, 170, 100))
    for tx in (120, 330, 980, 1180):
        d.rectangle([tx - 14, 1000, tx + 14, 1200], fill=(110, 80, 55))
        d.ellipse([tx - 110, 820, tx + 110, 1060], fill=(80, 155, 85))
    # diner sign / building
    d.rounded_rectangle([420, 760, 900, 1220], 20, fill=(240, 235, 225), outline=(200, 190, 175), width=8)
    d.rectangle([420, 760, 900, 830], fill=(220, 70, 80))
    for k in range(7):
        d.rectangle([420 + k * 70, 760, 455 + k * 70, 830], fill=(250, 245, 240))
    for k in range(3):
        d.rectangle([460 + k * 150, 900, 580 + k * 150, 1060], fill=(140, 190, 215), outline=CHROME_D, width=6)
    d.rectangle([600, 1080, 720, 1220], fill=(150, 90, 70))
    # asphalt lot
    d.rectangle([0, 1250, PW, PH], fill=(120, 120, 126))
    for k in range(-3, 6):
        d.line([(k * 300 + 80, 1250), (k * 300 - 300, PH)], fill=(235, 235, 235), width=14)
    # bunting
    for row, yb in ((0, 640),):
        pts = [(x, yb + 60 * math.sin(x / PW * math.pi)) for x in range(0, PW + 1, 8)]
        d.line(pts, fill=(80, 80, 90), width=5)
        cols = [(240, 80, 100), (255, 200, 60), (90, 170, 230), (110, 200, 140), (250, 140, 190)]
        for k, x in enumerate(range(20, PW, 70)):
            y = yb + 60 * math.sin(x / PW * math.pi)
            d.polygon([(x - 26, y), (x + 26, y), (x, y + 60)], fill=cols[k % 5])
    im2 = im.copy()
    # background cars (soft)
    put_car(im2, 620, 230, 1330, CHERRY, shadow=False)
    put_car(im2, 620, 1110, 1330, CREAM, shadow=False)
    im = Image.alpha_composite(im, im2.filter(ImageFilter.GaussianBlur(2)))
    return finish_plate(im, 0.38, 9)


@cached
def garage_plate():
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    # back wall: corrugated
    d.rectangle([0, 0, PW, 1320], fill=(196, 200, 205))
    for x in range(0, PW, 36):
        d.line([(x, 0), (x, 1320)], fill=(176, 180, 186), width=8)
    # big window strip
    for k in range(4):
        x0 = 90 + k * 290
        d.rectangle([x0, 330, x0 + 250, 640], fill=(60, 62, 70))
        for i in range(2):
            for j in range(2):
                d.rectangle([x0 + 10 + i * 120, 340 + j * 150, x0 + 120 + i * 120, 480 + j * 150], fill=(170, 210, 230))
    # tool wall + workbench
    d.rectangle([60, 760, 620, 1180], fill=(190, 150, 100), outline=(150, 110, 70), width=8)
    for i in range(10):
        for j in range(7):
            d.ellipse([90 + i * 54, 790 + j * 54, 98 + i * 54, 798 + j * 54], fill=(140, 105, 70))
    tools = [(120, 830, 'wrench'), (220, 820, 'hammer'), (330, 830, 'wrench'), (440, 840, 'saw'), (540, 830, 'hammer')]
    for (tx, ty, kind) in tools:
        if kind == 'wrench':
            d.line([(tx, ty), (tx, ty + 220)], fill=(150, 155, 165), width=18)
            d.ellipse([tx - 30, ty - 30, tx + 30, ty + 30], outline=(150, 155, 165), width=14)
        elif kind == 'hammer':
            d.line([(tx, ty), (tx, ty + 230)], fill=(160, 110, 60), width=16)
            d.rectangle([tx - 50, ty - 20, tx + 50, ty + 20], fill=(90, 95, 105))
        else:
            d.polygon([(tx - 40, ty), (tx + 40, ty), (tx + 30, ty + 230), (tx - 10, ty + 230)], fill=(170, 175, 185))
    d.rectangle([40, 1180, 660, 1220], fill=(150, 100, 60))
    d.rectangle([60, 1220, 90, 1330], fill=(110, 75, 45))
    d.rectangle([610, 1220, 640, 1330], fill=(110, 75, 45))
    # tire stack + oil cans on right
    for k in range(4):
        y = 1310 - k * 90
        d.ellipse([880, y - 50, 1180, y + 40], fill=(35, 35, 40), outline=(60, 60, 66), width=8)
    d.rectangle([700, 1180, 780, 1310], fill=(220, 60, 60))
    d.rectangle([790, 1200, 860, 1310], fill=(60, 120, 200))
    # sign
    d.rounded_rectangle([700, 160, 1200, 280], 20, fill=(240, 200, 70), outline=(120, 90, 30), width=8)
    d.rectangle([740, 205, 1160, 235], fill=(120, 90, 30))
    # floor: concrete with oil stains
    d.rectangle([0, 1320, PW, PH], fill=(150, 150, 154))
    for k in range(-4, 8):
        d.line([(k * 260, 1320), (k * 260 - 500, PH)], fill=(135, 135, 140), width=6)
    d.line([(0, 1700), (PW, 1700)], fill=(135, 135, 140), width=6)
    for (cx, cy, r) in ((300, 1900, 120), (1000, 2150, 90)):
        d.ellipse([cx - r, cy - r * 0.35, cx + r, cy + r * 0.35], fill=(118, 118, 124))
    d.rectangle([0, 1320, PW, 1335], fill=(240, 200, 60))
    return finish_plate(im, 0.4, 11)


@cached
def oldshop_plate():
    """1920s workshop, sepia-tinted"""
    base = factory_plate().convert('RGB')
    arr = np.asarray(base).astype(np.float32)
    g = arr.mean(axis=2, keepdims=True)
    sep = np.concatenate([g * 1.08 + 18, g * 0.92 + 8, g * 0.72], axis=2)
    out = np.clip(arr * 0.35 + sep * 0.65, 0, 255).astype(np.uint8)
    im = Image.fromarray(out).convert('RGBA')
    d = ImageDraw.Draw(im)
    # hanging lamps
    for x in (300, 1000):
        d.line([(x, 0), (x, 300)], fill=(60, 50, 40), width=6)
        d.polygon([(x - 90, 380), (x + 90, 380), (x + 40, 300), (x - 40, 300)], fill=(90, 80, 60))
        d.ellipse([x - 30, 360, x + 30, 410], fill=(255, 235, 170))
    return im


@cached
def showroom_plate():
    base = hall_plate()
    d = ImageDraw.Draw(base)
    # spotlights on floor
    ov = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse([150, 1500, 1150, 1950], fill=(255, 250, 220, 70))
    ov = ov.filter(ImageFilter.GaussianBlur(40))
    return Image.alpha_composite(base, ov)


def calendar(img, cx, cy, year, t, flip=0.0):
    d = ImageDraw.Draw(img)
    w, h = 420, 470
    d.rounded_rectangle([cx - w / 2 + 10, cy - h / 2 + 14, cx + w / 2 + 10, cy + h / 2 + 14], 24, fill=(0, 0, 0, 90))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 24, fill=(250, 248, 240), outline=(70, 70, 80), width=8)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 110], 24, fill=(220, 60, 70))
    d.rectangle([cx - w / 2, cy - h / 2 + 80, cx + w / 2, cy - h / 2 + 110], fill=(220, 60, 70))
    for k in (-1, 1):
        d.rounded_rectangle([cx + k * 110 - 12, cy - h / 2 - 34, cx + k * 110 + 12, cy - h / 2 + 30], 8, fill=(90, 90, 100))
    ts = text_img(str(year), 150, fill=(40, 40, 50))
    paste_center(img, ts, cx, cy + 60)
    if flip > 0:
        # page flying off
        a = ease_in_out(flip)
        pg = Image.new('RGBA', (w, h - 110), (245, 242, 232, int(255 * (1 - a))))
        pg = pg.rotate(-40 * a, expand=True)
        paste_at(img, pg, int(cx - w / 2 + 300 * a), int(cy - h / 2 + 110 - 260 * a))


def pump_box(img, cx, cy, t, on=True):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - 110, cy - 90, cx + 110, cy + 90], 30, fill=(80, 90, 105), outline=(40, 45, 55), width=8)
    d.ellipse([cx - 60, cy - 60, cx + 60, cy + 60], fill=(140, 150, 165), outline=(40, 45, 55), width=6)
    a = t * 8 if on else 0
    for k in range(4):
        aa = a + k * math.pi / 2
        d.line([(cx, cy), (cx + math.cos(aa) * 50, cy + math.sin(aa) * 50)], fill=(40, 45, 55), width=10)


def fluid_line(img, pts, t, col=(70, 150, 240), w=26, flow=True):
    d = ImageDraw.Draw(img)
    d.line(pts, fill=(40, 45, 55), width=w + 10, joint='curve')
    d.line(pts, fill=(170, 200, 230), width=w, joint='curve')
    if flow:
        segs = []
        tot = 0
        for (a, b) in zip(pts[:-1], pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            segs.append((a, b, L))
            tot += L
        for k in range(int(tot / 60)):
            s_ = (k * 60 + t * 260) % tot
            for (a, b, L) in segs:
                if s_ <= L:
                    x = a[0] + (b[0] - a[0]) * s_ / L
                    y = a[1] + (b[1] - a[1]) * s_ / L
                    d.ellipse([x - w * 0.35, y - w * 0.35, x + w * 0.35, y + w * 0.35], fill=col)
                    break
                s_ -= L


# ================================================================ scenes
# 0  Why did old cars have such giant steering wheels?
class G0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (ww(self, 'old') - 0.05, 'tick', 0.3), (ww(self, 'giant') - 0.06, 'riser', 0.3),
                (ww(self, 'giant') + 0.05, 'pop', 0.4), (ww(self, 'wheels') + 0.1, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.12, 600, 1230)]
    def plate(self):
        return dash_plate(TEAL)
    def dyn(self, img, t):
        gi = ww(self, 'giant') - 0.05
        rot = 10 * math.sin(t * 2.0)
        put_wheel(img, 1060, 560, 1330, rot)
        # steering column
        ring(img, 560, 1330, 575, t, -0.4, col=RRED, width=16)
        size_arrow(img, 560, 1330, 470, t, gi, ang=math.radians(-8))
        P(img, WGIRL, 1075, 2330, t, 'think' if t < gi else 'shocked', arm_l=150 + 8 * math.sin(t * 7), arm_r=20 if t < gi else 165,
          scale=0.92, look_dir=-1)


# 1  And no, it wasn't just for style.
class G1(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'no') - 0.02, 'buzzer', 0.35), (ww(self, 'style') - 0.05, 'chime', 0.3),
                (ww(self, 'style') + 0.3, 'thud', 0.35)]
    def shots(self):
        return [(0.0, 1.02, 1.06, CX, 1250), (ww(self, 'style') - 0.05, 1.12, 1.15, 760, 1150)]
    def plate(self):
        return carshow_plate()
    def dyn(self, img, t):
        no = ww(self, 'no') - 0.02
        st = ww(self, 'style') - 0.05
        put_car(img, 1180, 600, 1660, PINKC, wheel_rot=0)
        a = P(img, WGIRL, 960, 2330, t, 'happy' if t < no else ('nervous' if t < st else 'shocked'), talk=talk_frame(t), arm_l=20,
              arm_r=150 if t < no else 30, scale=0.9, look_dir=-1)
        # heart-eyed sparkle over the shiny chrome until the "no"
        d = ImageDraw.Draw(img)
        if t < no + 0.2:
            for k in range(4):
                ph = (t * 1.6 + k / 4) % 1
                x = 300 + k * 160
                y = 1450 - 200 * ph
                heart_d(d, x, y, 26 * (1 - ph * 0.5), (240, 80, 120))
        # chrome sunglasses in her hand = "style"
        hx, hy = a['hand_r'] if t < no else a['hand_l']
        d.rounded_rectangle([hx - 80, hy - 70, hx - 8, hy - 30], 16, fill=(30, 30, 40), outline=(240, 90, 160), width=6)
        d.rounded_rectangle([hx + 8, hy - 70, hx + 80, hy - 30], 16, fill=(30, 30, 40), outline=(240, 90, 160), width=6)
        d.line([(hx - 8, hy - 56), (hx + 8, hy - 56)], fill=(240, 90, 160), width=6)
        red_x(img, 600, 1250, t, no + 0.05, 260)


# 2  Old cars had no power steering, so turning the front tires took pure muscle.
class G2(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'no') - 0.03, 'buzzer', 0.3), (ww(self, 'turning') - 0.05, 'squeak', 0.35),
                (ww(self, 'tires') - 0.05, 'rattle', 0.3), (ww(self, 'muscle') - 0.05, 'thud', 0.45)]
    def shots(self):
        tr = ww(self, 'turning') - 0.05
        mu = ww(self, 'muscle') - 0.05
        return [(0.0, 1.0, 1.04, CX, 1300), (tr, 1.18, 1.22, 470, 1650), (mu, 1.25, 1.3, 560, 1500)]
    def plate(self):
        return suburb_plate()
    def dyn(self, img, t):
        tr = ww(self, 'turning') - 0.05
        mu = ww(self, 'muscle') - 0.05
        no = ww(self, 'no') - 0.03
        L = 1250
        x, ground = 648, 2000
        # driver behind the glass
        sh = 3 * math.sin(t * 40) if t >= tr else 0
        spr, anc = person(**WDRIVER, expr='angry' if t >= tr else 'nervous', arm_l=70, arm_r=70, scale=0.62, look=-1)
        spr = spr.crop((0, 0, spr.width, int(spr.height * 0.62)))
        dx0 = x - L / 2 + L * 0.405
        paste_at(img, spr, int(dx0 + sh - spr.width / 2), int(ground - L * 0.395 + L * 0.14 - anc['head'][1]))
        x0, top = put_car(img, L, x, ground, CHERRY, wheel_rot=0, glass_a=120)
        # front wheel turning (arrow)
        fx, fy = x0 + L * 0.2, top + L * 0.315
        curved_arrow(img, fx, fy, 150, 200, 320, t, tr, col=YEL)
        ring(img, fx, fy, 135, t, ww(self, 'tires') - 0.05, col=RRED, width=12)
        # tiny "no power" crossed-out pump bubble
        if t >= no:
            d = ImageDraw.Draw(img)
            u = ease_back(clamp01((t - no) / 0.3), 2)
            bx, by = 800, 900
            d.ellipse([bx - 120 * u, by - 120 * u, bx + 120 * u, by + 120 * u], fill=(255, 255, 255), outline=(60, 60, 70), width=6)
            if u > 0.6:
                pump_box(img, bx, by, 0, on=False)
                red_x(img, bx, by, t, no + 0.15, 90)
        if t >= mu:
            sweat(img, x - L / 2 + L * 0.405 + 60, 1530, t, mu)
            strain_lines(img, x - L / 2 + L * 0.405, 1680, t, 100)


# 3  As cars got heavier, with wider tires, steering got even harder.
class G3(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'heavier') - 0.05, 'boom', 0.4), (ww(self, 'wider') - 0.05, 'squeak', 0.35),
                (ww(self, 'harder') - 0.05, 'bloop', 0.35)]
    def shots(self):
        hv = ww(self, 'heavier') - 0.05
        wd = ww(self, 'wider') - 0.05
        hd = ww(self, 'harder') - 0.05
        return [(0.0, 1.0, 1.03, CX, 1250), (hv, 1.04, 1.07, CX, 1300), (wd, 1.15, 1.18, CX, 1500), (hd, 1.05, 1.08, 800, 1250)]
    def plate(self):
        return garage_plate()
    def dyn(self, img, t):
        hv = ww(self, 'heavier') - 0.05
        wd = ww(self, 'wider') - 0.05
        hd = ww(self, 'harder') - 0.05
        sq = 0.0
        if t >= hv:
            u = clamp01((t - hv) / 0.25)
            sq = ease_out(u) + 0.25 * math.sin((t - hv) * 25) * math.exp(-(t - hv) * 6)
        tw = 0.11
        if t >= wd:
            tw = 0.11 + 0.07 * ease_back(clamp01((t - wd) / 0.35), 2)
        w = 980
        sp = car_front(w, TEAL, tw, sq)
        floor_shadow(img, 560, 1880, w * 0.6, 0.5)
        paste_at(img, sp, int(560 - w / 2), int(1880 - w * 0.75))
        # weight blocks dropped on the roof
        if t >= hv - 0.3:
            u = ease_in_out(clamp01((t - hv + 0.3) / 0.3))
            d = ImageDraw.Draw(img)
            yb = 1880 - w * 0.75 + w * 0.12 + w * 0.05 * sq - 120
            yy = yb - 600 * (1 - u)
            d.rounded_rectangle([470, yy - 70, 650, yy + 10], 40, outline=(30, 30, 36), width=26)
            d.polygon([(420, yy + 120), (700, yy + 120), (650, yy - 20), (470, yy - 20)], fill=(55, 57, 66), outline=(25, 25, 30))
        if t >= wd:
            for side in (-1, 1):
                cx = 560 + side * w * 0.36
                size_arrow(img, cx, 1880 - w * 0.12, w * tw * 0.5 + 60, t, wd, col=YEL, w=14)
        am = P(img, WMECH, 1060, 2330, t, 'happy' if t < hv else ('shocked' if t < hd else 'nervous'), talk=talk_frame(t), arm_l=150 if t < hd else 165,
          arm_r=20 if t < hd else 165, scale=0.86, look_dir=-1)
        if t >= hd:
            sweat(img, am['head'][0] + 110, am['head'][1] - 170, t, hd)


# 4  So carmakers made the wheels bigger, because a bigger wheel works like a longer lever.
class G4(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'bigger') - 0.05, 'bigpop', 0.4), (ww(self, 'bigger', 1) - 0.05, 'pop', 0.3),
                (ww(self, 'lever') - 0.08, 'swipe' if False else 'riser', 0.3), (ww(self, 'lever') + 0.25, 'ding', 0.4)]
    def shots(self):
        bg = ww(self, 'bigger') - 0.05
        lv = ww(self, 'longer') - 0.1
        return [(0.0, 1.0, 1.03, CX, 1200), (bg, 1.05, 1.08, 600, 1200), (lv, 1.0, 1.04, CX, 1180)]
    def plate(self):
        return paintshop_plate()
    def dyn(self, img, t):
        bg = ww(self, 'bigger') - 0.05
        lv = ww(self, 'longer') - 0.1
        d = ImageDraw.Draw(img)
        # drafting table
        d.polygon([(120, 1700), (1000, 1700), (940, 1780), (180, 1780)], fill=(150, 110, 70))
        d.rectangle([200, 1780, 230, 2150], fill=(110, 80, 50))
        d.rectangle([890, 1780, 920, 2150], fill=(110, 80, 50))
        if t < lv:
            D = 520 if t < bg else int(520 + 440 * ease_back(clamp01((t - bg) / 0.4), 1.6))
            put_wheel(img, D, 560, 1250, 8 * math.sin(t * 3))
            if t >= bg:
                size_arrow(img, 560, 1250, D / 2 - 40, t, bg + 0.2)
            P(img, WENG, 1070, 2330, t, 'think' if t < bg else 'proud', talk=talk_frame(t), arm_l=150 + 10 * math.sin(t * 6), arm_r=20,
              scale=0.86, look_dir=-1)
        else:
            # the radius of the wheel IS the lever: highlight it and turn the rim
            tl = t - lv
            D = 960
            rr = -40 * ease_in_out(clamp01(tl / 1.4))
            put_wheel(img, D, 560, 1250, rr)
            a = math.radians(rr - 150)
            ex, ey = 560 + math.cos(a) * D * 0.46, 1250 + math.sin(a) * D * 0.46
            u = ease_out(clamp01(tl / 0.3))
            lx, ly = 560 + (ex - 560) * u, 1250 + (ey - 1250) * u
            d.line([(560, 1250), (lx, ly)], fill=(30, 30, 35), width=46)
            d.line([(560, 1250), (lx, ly)], fill=YEL, width=30)
            d.ellipse([536, 1226, 584, 1274], fill=(30, 30, 35))
            if tl > 0.3:
                d.ellipse([ex - 44, ey - 44, ex + 44, ey + 44], fill=(226, 170, 125), outline=(40, 30, 35), width=6)
                curved_arrow(img, 560, 1250, D * 0.46 + 70, 200, 250, t, lv + 0.35, col=GRN, w=20, dur=0.5)
            P(img, WENG, 1070, 2330, t, 'happy' if tl < 0.6 else 'proud', talk=talk_frame(t), arm_l=165, arm_r=20,
              scale=0.86, look_dir=-1)


# 5  Your hands move farther, but each turn takes way less force.
class G5(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'hands') - 0.05, 'pop', 0.3), (ww(self, 'farther') - 0.05, 'swipe', 0.35),
                (ww(self, 'less') - 0.05, 'chime', 0.4), (ww(self, 'force') + 0.1, 'ding', 0.35)]
    def shots(self):
        fa = ww(self, 'farther') - 0.05
        ls = ww(self, 'less') - 0.05
        return [(0.0, 1.0, 1.03, CX, 1200), (fa, 1.05, 1.08, 760, 1250), (ls, 1.04, 1.07, 560, 1250)]
    def plate(self):
        return garage_plate()
    def dyn(self, img, t):
        fa = ww(self, 'farther') - 0.05
        ls = ww(self, 'less') - 0.05
        d = ImageDraw.Draw(img)
        # two wheels on stands
        for (cx, D) in ((330, 380), (860, 700)):
            d.rectangle([cx - 20, 1100, cx + 20, 1820], fill=(90, 95, 105))
            d.rectangle([cx - 120, 1800, cx + 120, 1840], fill=(70, 75, 85))
        rs = 25 * math.sin(t * 3) if t < ls else 12 * math.sin(t * 2)
        put_wheel(img, 380, 330, 1390, rs, style='old')
        rb = 40 * math.sin(t * 2.4)
        put_wheel(img, 700, 860, 1170, rb, style='old')
        # path of the hands
        if t >= fa:
            curved_arrow(img, 860, 1170, 400, 190, 300, t, fa, col=YEL, w=20, dur=0.6)
            curved_arrow(img, 330, 1390, 240, 220, 290, t, fa, col=YEL, w=16, dur=0.4)
        # force arrows
        if t >= ls:
            arrow(img, 150, 1000, 215, 1170, t, ls, col=RRED, w=50)
            arrow(img, 640, 680, 680, 790, t, ls + 0.1, col=GRN, w=14)
        ak = P(img, WKID, 300, 2330, t, 'nervous' if t < ls else 'angry', arm_l=160, arm_r=160, scale=0.72, bob=0.4)
        if t >= ls:
            sweat(img, ak['head'][0] + 95, ak['head'][1] - 150, t, ls)
        P(img, WGIRL, 960, 2330, t, 'happy', talk=talk_frame(t), arm_l=160 if t > 0.3 else 20, arm_r=150, scale=0.8, look_dir=-1)


# 6  An engineer named Francis Davis built power steering back in the 1920s.
class G6(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'Francis') - 0.05, 'pop', 0.4), (ww(self, 'built') - 0.05, 'rattle', 0.3),
                (ww(self, '1920s') - 0.05, 'bigpop', 0.4)]
    def shots(self):
        fr = ww(self, 'Francis') - 0.05
        bt = ww(self, 'built') - 0.05
        return [(0.0, 1.0, 1.03, CX, 1200), (fr, 1.1, 1.13, 800, 1150), (bt, 1.0, 1.04, 560, 1250)]
    def plate(self):
        return oldshop_plate()
    def dyn(self, img, t):
        fr = ww(self, 'Francis') - 0.05
        bt = ww(self, 'built') - 0.05
        dc = ww(self, '1920s') - 0.05
        # 1920s boxy car (dark, upright) on the left
        d = ImageDraw.Draw(img)
        bx, gy = 470, 1900
        floor_shadow(img, bx, gy, 520, 0.5)
        d.rectangle([bx - 360, gy - 420, bx + 120, gy - 160], fill=(50, 52, 60), outline=(25, 25, 30), width=8)
        d.rectangle([bx - 330, gy - 400, bx - 130, gy - 260], fill=(170, 190, 200))
        d.rectangle([bx - 110, gy - 400, bx + 90, gy - 260], fill=(170, 190, 200))
        d.rectangle([bx + 120, gy - 300, bx + 380, gy - 160], fill=(50, 52, 60), outline=(25, 25, 30), width=8)
        d.rectangle([bx + 330, gy - 300, bx + 380, gy - 170], fill=CHROME)
        for wxp in (bx - 250, bx + 260):
            d.ellipse([wxp - 110, gy - 220, wxp + 110, gy], fill=(30, 30, 35))
            d.ellipse([wxp - 60, gy - 170, wxp + 60, gy - 50], fill=(200, 180, 140))
            for k in range(8):
                a = math.radians(k * 45 + t * 40)
                d.line([(wxp, gy - 110), (wxp + math.cos(a) * 60, gy - 110 + math.sin(a) * 60)], fill=(90, 70, 50), width=6)
        # the prototype pump bolted on, with hoses
        if t >= bt:
            u = ease_back(clamp01((t - bt) / 0.3), 2)
            pump_box(img, bx + 250, gy - 380, t, on=True)
            fluid_line(img, [(bx + 250, gy - 300), (bx + 250, gy - 230), (bx + 60, gy - 230)], t)
        # blueprint pinned on the wall
        d.rectangle([780, 640, 1180, 940], fill=(40, 80, 160), outline=(230, 230, 240), width=8)
        for k in range(5):
            d.line([(810, 680 + k * 50), (1150, 680 + k * 50)], fill=(120, 160, 230), width=3)
        d.ellipse([880, 700, 1040, 860], outline=(230, 240, 255), width=8)
        d.line([(960, 780), (1100, 900)], fill=(230, 240, 255), width=6)
        P(img, DAVIS, 1030, 2330, t, 'think' if t < fr else ('happy' if t < dc else 'proud'), talk=talk_frame(t),
          arm_l=150 + 8 * math.sin(t * 6) if t >= bt else 20, arm_r=20, scale=0.88, look_dir=-1)
        wchip(img, [(fr, 'Francis Davis')], t, cx=700, cy=1080)


# 7  But it took until 1951 to reach a car you could buy: the Chrysler Imperial.
class G7(Sc):
    def events(self):
        ev = [(0.03, 'swipe', 0.3)]
        tk = ww(self, 'took') - 0.05
        yr = ww(self, '1951') - 0.05
        for k in range(8):
            ev.append((tk + (yr - tk) * k / 8, 'tick', 0.25))
        ev += [(yr, 'ding', 0.45), (ww(self, 'car') - 0.05, 'swipe', 0.3), (ww(self, 'Chrysler') - 0.05, 'party', 0.35),
               (ww(self, 'Imperial') + 0.1, 'chime', 0.3)]
        return ev
    def shots(self):
        cr = ww(self, 'car') - 0.15
        return [(0.0, 1.12, 1.15, 640, 1000), (cr, 1.0, 1.04, CX, 1350)]
    def plate(self):
        return showroom_plate()
    def dyn(self, img, t):
        tk = ww(self, 'took') - 0.05
        yr = ww(self, '1951') - 0.05
        cr = ww(self, 'car') - 0.15
        ch = ww(self, 'Chrysler') - 0.05
        if t < yr:
            u = clamp01((t - tk) / max(0.1, yr - tk))
            year = 1926 + int(25 * u)
            fl = ((t - tk) * 8) % 1 if t >= tk else 0
        else:
            year, fl = 1951, 0
        calendar(img, 640, 860, year, t, fl if t < yr else 0)
        if t >= yr:
            sparkle(img, 860, 680, 40, t)
            sparkle(img, 420, 1060, 30, t)
        # long 1950s showroom car (generic) + salesman + customer
        sh = 0 if t < cr else 0
        put_car(img, 1180, 640, 1820, CREAM, glass_a=200, roof=(250, 245, 235))
        P(img, WSALES, 190, 2400, t, 'happy', talk=False, arm_l=20, arm_r=150 if t >= cr else 30, scale=0.8, look_dir=1)
        P(img, WGIRL, 1100, 2400, t, 'happy' if t < ch else 'shocked', talk=talk_frame(t), arm_l=150 if t >= ch else 20,
          arm_r=165 if t >= ch else 20, scale=0.85, look_dir=-1)
        wchip(img, [(ch, 'Chrysler Imperial')], t, cx=CX, cy=1200)


# 8  Now a hydraulic pump did the heavy lifting, so wheels could finally shrink.
class G8(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'pump') - 0.05, 'bloop', 0.4), (ww(self, 'heavy') - 0.05, 'rattle', 0.3),
                (ww(self, 'shrink') - 0.05, 'squeak', 0.4), (ww(self, 'shrink') + 0.35, 'ding', 0.4)]
    def shots(self):
        pm = ww(self, 'pump') - 0.05
        sk = ww(self, 'shrink') - 0.1
        return [(0.0, 1.0, 1.03, CX, 1250), (pm, 1.12, 1.15, 700, 1350), (sk, 1.08, 1.12, 520, 1050)]
    def plate(self):
        return garage_plate()
    def dyn(self, img, t):
        pm = ww(self, 'pump') - 0.05
        hv = ww(self, 'heavy') - 0.05
        sk = ww(self, 'shrink') - 0.1
        d = ImageDraw.Draw(img)
        # cutaway: wheel -> column -> steering box -> tire, pump feeding it
        D = 640 if t < sk else int(640 - 230 * ease_back(clamp01((t - sk) / 0.4), 1.5))
        wx_, wy = 470, 900
        rot = 50 * math.sin(t * 1.6)
        # column
        d.line([(wx_, wy), (600, 1480)], fill=(30, 30, 35), width=44)
        d.line([(wx_, wy), (600, 1480)], fill=CHROME, width=28)
        # steering box + tie rod + tire
        d.rounded_rectangle([520, 1430, 700, 1560], 24, fill=(110, 115, 125), outline=(40, 45, 55), width=8)
        tx = 240
        d.line([(520, 1500), (tx + 80, 1500)], fill=(60, 65, 75), width=26)
        tr = 14 * math.sin(t * 1.6)
        tire = Image.new('RGBA', (220, 380), (0, 0, 0, 0))
        td = ImageDraw.Draw(tire)
        td.rounded_rectangle([20, 10, 200, 370], 50, fill=(30, 30, 35))
        for k in range(8):
            td.line([(30, 40 + k * 42), (190, 40 + k * 42)], fill=(60, 60, 66), width=8)
        put(img, tire, tx, 1500, 1.0, tr)
        # pump + hoses
        pump_box(img, 880, 1250, t, on=t >= pm)
        fluid_line(img, [(880, 1340), (880, 1470), (700, 1470)], t, flow=t >= pm)
        fluid_line(img, [(990, 1250), (1000, 1250), (1000, 1530), (700, 1530)], t * -1, flow=t >= pm)
        ring(img, 880, 1250, 170, t, pm, col=RRED, width=12)
        put_wheel(img, D, wx_, wy, rot)
        if t >= sk:
            for k in range(6):
                a = math.radians(k * 60 + 20)
                r0, r1 = D / 2 + 40, D / 2 + 90
                d.line([(wx_ + math.cos(a) * r1, wy + math.sin(a) * r1), (wx_ + math.cos(a) * r0, wy + math.sin(a) * r0)], fill=YEL, width=12)
        a = P(img, WGIRL, 1075, 2380, t, 'happy' if t < sk else 'proud', talk=talk_frame(t), arm_l=150 + 10 * math.sin(t * 5) if t >= hv else 20,
              arm_r=20, scale=0.78, look_dir=-1)


# 9  And that's why old cars needed such giant steering wheels.
class G9(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'old') - 0.05, 'pop', 0.3), (ww(self, 'giant') - 0.05, 'bigpop', 0.4),
                (ww(self, 'wheels') + 0.15, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.1, 600, 1230)]
    def plate(self):
        return dash_plate(TEAL)
    def dyn(self, img, t):
        gi = ww(self, 'giant') - 0.05
        rot = 35 * math.sin(t * 2.2)
        put_wheel(img, 1060, 560, 1330, rot)
        size_arrow(img, 560, 1330, 470, t, gi, ang=math.radians(-8))
        P(img, WGIRL, 1075, 2330, t, 'happy' if t < gi else 'proud', talk=talk_frame(t), arm_l=150 + 10 * math.sin(t * 6), arm_r=20 if t < gi else 160,
          scale=0.92, look_dir=-1)


SCENES = [G0, G1, G2, G3, G4, G5, G6, G7, G8, G9]


# ======================================================================================
# Why Soda Cans Have a Dome on the Bottom (2026-12-08) - generic aluminum cans, no logos
# ======================================================================================
CTEAL = (40, 175, 190)
CPINK = (238, 110, 160)
CORNG = (245, 150, 50)
CPURP = (140, 90, 210)
CLIME = (120, 200, 80)
SILV = (200, 205, 212)
SODA = (120, 62, 30)
SGIRL = dict(PRESETS['girl'], top=(240, 110, 160), bottom=(70, 100, 180))
SBOY = dict(PRESETS['boy'], skin='medium', hat='cap', hat_color=(40, 170, 190), top=(250, 190, 60))
SSCI = dict(PRESETS['scientist'], skin='brown', hair='short', hair_color=(30, 25, 20))
SWORK = dict(PRESETS['worker'], skin='light', top=(240, 150, 60), hair_color=(150, 90, 40))
SKID = dict(PRESETS['kid'], top=(120, 200, 240))
SBOSS = dict(PRESETS['woman'], dress=False, top=(60, 70, 120), bottom=(40, 45, 60), hair='bun', hair_color=(60, 40, 30))

_CAN = {}
def can_sprite(w, col=CTEAL, L=None, tilt=0.28, end='lid'):
    """Aluminum can seen slightly from one end. end='lid' -> upright can (lid on top);
    end='dome' -> upside-down can showing its domed bottom on top. Returns RGBA sprite."""
    L = int(L if L is not None else w * 1.55)
    key = (w, col, L, round(tilt, 3), end)
    if key in _CAN:
        return _CAN[key]
    R = w / 2.0
    pad = 12
    Wd = int(w + 2 * pad)
    ry_top = R * tilt
    Hd = int(L + 2 * ry_top + 2 * pad)
    cx = Wd / 2.0
    y_top = pad + ry_top
    y_bot = y_top + L
    if end == 'lid':
        r_top, tap_top, r_bot, tap_bot = 0.80 * R, 0.16 * w, 0.86 * R, 0.08 * w
    else:
        r_top, tap_top, r_bot, tap_bot = 0.86 * R, 0.08 * w, 0.80 * R, 0.16 * w
    Y, X = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    yy = Y[:, 0]
    hw = np.full(Hd, R, np.float32)
    a = np.clip((yy - y_top) / tap_top, 0, 1)
    hw = np.where(yy < y_top + tap_top, r_top + (R - r_top) * (a * (2 - a)), hw)
    b = np.clip((y_bot - yy) / tap_bot, 0, 1)
    hw = np.where(yy > y_bot - tap_bot, r_bot + (R - r_bot) * (b * (2 - b)), hw)
    dx = X - cx
    nx = dx / hw[:, None]
    body = (np.abs(nx) <= 1) & (Y >= y_top) & (Y <= y_bot)
    cap = ((dx / r_bot) ** 2 + ((Y - y_bot) / (r_bot * tilt)) ** 2 <= 1) & (Y > y_bot)
    mask = body | cap
    nxc = np.clip(nx, -1, 1)
    nz = np.sqrt(np.clip(1 - nxc ** 2, 0, 1))
    lam = 0.45 + 0.55 * nz * (0.8 - 0.35 * nxc)
    spec = np.exp(-((nxc + 0.45) / 0.12) ** 2) * 0.9 + np.exp(-((nxc - 0.62) / 0.06) ** 2) * 0.35
    silver_zone = (Y < y_top + tap_top + 4) | (Y > y_bot - tap_bot - 4)
    base = np.array(col, np.float32)[None, None, :] * np.ones((Hd, Wd, 1), np.float32)
    # generic design: white wave band + lighter bubbles
    ymid = y_top + L * (0.55 if end == 'lid' else 0.45)
    wave = ymid + L * 0.06 * np.sin(nxc * 3.2)
    band = np.abs(Y - wave) < L * 0.045
    base[band] = (250, 250, 248)
    for (u, v, r) in ((-0.5, 0.25, 0.07), (0.1, 0.2, 0.05), (0.45, 0.3, 0.08), (-0.2, 0.78, 0.06), (0.35, 0.8, 0.045)):
        vv = v if end == 'lid' else 1 - v
        bb = (((nxc - u) * R) ** 2 + (Y - (y_top + L * vv)) ** 2) < (r * w) ** 2
        base[bb] = base[bb] * 0.55 + 255 * 0.45
    base[silver_zone] = SILV
    rgb = base * lam[..., None] + 255 * spec[..., None] * 0.55
    # lower cap a bit darker (underside)
    rgb[cap & ~body] *= 0.75
    rgb = np.clip(rgb, 0, 255)
    alpha = mask.astype(np.float32) * 255
    arr = np.dstack([rgb, alpha]).astype(np.uint8)
    im = Image.fromarray(arr, 'RGBA')
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    # end cap on top
    erx, ery = r_top, r_top * tilt
    if end == 'lid':
        d = ImageDraw.Draw(im)
        d.ellipse([cx - erx, y_top - ery, cx + erx, y_top + ery], fill=(225, 228, 234), outline=(150, 155, 165), width=max(2, int(w * 0.012)))
        d.ellipse([cx - erx * 0.84, y_top - ery * 0.84, cx + erx * 0.84, y_top + ery * 0.84], fill=(190, 195, 204))
        d.ellipse([cx - erx * 0.8, y_top - ery * 0.8, cx + erx * 0.8, y_top + ery * 0.76], fill=(212, 216, 223))
        # tab + opening outline
        d.rounded_rectangle([cx - erx * 0.25, y_top - ery * 0.62, cx + erx * 0.25, y_top - ery * 0.12], int(w * 0.02), outline=(150, 155, 165), width=max(2, int(w * 0.008)))
        d.rounded_rectangle([cx - erx * 0.18, y_top - ery * 0.05, cx + erx * 0.18, y_top + ery * 0.55], int(w * 0.03), fill=(170, 175, 184), outline=(130, 135, 145), width=max(2, int(w * 0.008)))
        d.ellipse([cx - erx * 0.06, y_top + ery * 0.05, cx + erx * 0.06, y_top + ery * 0.25], fill=(120, 125, 135))
    else:
        dome_cap(im, cx, y_top, erx, ery)
    _CAN[key] = im
    return im


def dome_cap(im, cx, cy, rx, ry):
    """Domed (concave) can bottom seen from below: standing ring + shaded dome + center stamp."""
    x0, y0 = int(cx - rx - 2), int(cy - ry - 2)
    w, h = int(2 * rx + 4), int(2 * ry + 4)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (X + x0 - cx) / rx
    v = (Y + y0 - cy) / ry
    r2 = u * u + v * v
    inside = r2 <= 1
    ring_in = 0.78
    rgb = np.zeros((h, w, 3), np.float32)
    # standing ring (outer annulus): bright rounded metal
    rr = np.sqrt(r2)
    t = np.clip((rr - ring_in) / (1 - ring_in), 0, 1)
    ringL = 0.75 + 0.35 * np.sin(t * math.pi) - 0.15 * v
    ring = np.array([214, 218, 225], np.float32)[None, None, :] * ringL[..., None]
    # dome: concave surface z = -c(1 - r^2) inside ring_in
    us, vs = u / ring_in, v / ring_in
    c = 1.5
    nx, ny, nz = -2 * c * us, -2 * c * vs, np.ones_like(us)
    nn = np.sqrt(nx * nx + ny * ny + nz * nz)
    L = np.array([-0.45, -0.55, 0.7])
    L = L / np.linalg.norm(L)
    dot = (nx * L[0] + ny * L[1] + nz * L[2]) / nn
    domeL = 0.25 + 0.85 * np.clip(dot, 0, 1)
    rd0 = np.sqrt(us * us + vs * vs)
    # inner shadow cast by the ring onto the upper part of the hollow
    domeL *= 1 - 0.5 * np.clip(-vs, 0, 1) * np.exp(-((rd0 - 0.9) / 0.22) ** 2)
    dome = np.array([185, 190, 200], np.float32)[None, None, :] * domeL[..., None]
    # concentric subtle rings
    rd = np.sqrt(us * us + vs * vs)
    for q in (0.32, 0.55):
        dome *= (1 - 0.12 * np.exp(-((rd - q) / 0.025) ** 2))[..., None]
    stamp = rd < 0.14
    dome[stamp] *= 0.88
    rgb = np.where((rr > ring_in)[..., None], ring, dome)
    # dark crease between ring and dome
    rgb *= (1 - 0.45 * np.exp(-((rr - ring_in) / 0.03) ** 2))[..., None]
    rgb = np.clip(rgb, 0, 255)
    alpha = (inside * 255).astype(np.float32)
    arr = np.dstack([rgb, alpha]).astype(np.uint8)
    cap = Image.fromarray(arr, 'RGBA').filter(ImageFilter.GaussianBlur(0.7))
    im.alpha_composite(cap, (x0, y0))
    d = ImageDraw.Draw(im)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(140, 145, 155), width=max(2, int(rx * 0.02)))


def put_can(img, w, cx, floor, col=CTEAL, L=None, tilt=0.28, end='lid', rot=0.0, shadow=True, sq=1.0):
    sp = can_sprite(w, col, L, tilt, end)
    if sq != 1.0:
        sp = sp.resize((sp.width, max(1, int(sp.height * sq))), Image.BILINEAR)
    if shadow:
        floor_shadow(img, cx, floor + 10, w * 0.8, 0.45)
    if rot:
        big = Image.new('RGBA', (sp.width * 2, sp.height * 2), (0, 0, 0, 0))
        big.alpha_composite(sp, (sp.width // 2, sp.height - sp.height + sp.height // 2 + sp.height // 2 - sp.height // 2))
        # rotate about bottom center
        big = Image.new('RGBA', (sp.width * 3, sp.height * 2), (0, 0, 0, 0))
        big.alpha_composite(sp, (sp.width, 0))
        big = big.rotate(rot, resample=Image.BICUBIC, center=(sp.width * 1.5 + (sp.width * 0.4 if rot < 0 else -sp.width * 0.4), sp.height))
        paste_at(img, big, int(cx - big.width / 2), int(floor - sp.height))
        return
    paste_at(img, sp, int(cx - sp.width / 2), int(floor - sp.height))
    return (cx, floor - sp.height)


def ering(img, cx, cy, rx, ry, t, t0, col=(240, 40, 50), width=16):
    if t < t0:
        return
    u = clamp01((t - t0) / 0.35)
    k = (0.3 + 0.7 * ease_back(u, 2.2)) * (1 + 0.04 * math.sin((t - t0) * 7) * (u >= 1))
    d = ImageDraw.Draw(img)
    a, b = rx * k, ry * k
    d.ellipse([cx - a, cy - b, cx + a, cy + b], outline=(255, 255, 255), width=width + 10)
    d.ellipse([cx - a + 5, cy - b + 5, cx + a - 5, cy + b - 5], outline=col, width=width)


def bubbles(img, x0, x1, y_top, y_bot, t, n=26, seed=3, r=12, col=(255, 230, 190)):
    d = ImageDraw.Draw(img)
    for k in range(n):
        ph = ((k * 0.6180339 + seed * 0.13) % 1 + t * (0.35 + 0.25 * ((k * 7) % 5) / 5)) % 1
        x = x0 + (x1 - x0) * ((k * 0.37 + seed * 0.21) % 1) + 8 * math.sin(t * 4 + k)
        y = y_bot - (y_bot - y_top) * ph
        rr = r * (0.5 + 0.6 * ((k * 3) % 4) / 4)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col, width=3)


def can_profile(w, mode='dome', bulge=0.0, thick=0.0, swell=0.0):
    """Cross-section outline points (closed) in local coords: x centered, y=0 at the floor."""
    h = w * 1.75
    R = w / 2 * (1 + swell)
    rn = w * 0.41
    right = [(0.0, -h), (rn, -h)]
    for k in range(1, 7):
        a = k / 6
        right.append((rn + (R - rn) * (a * (2 - a)), -h + w * 0.2 * a))
    if mode == 'dome':
        right.append((R, -w * 0.12))
        for k in range(1, 6):
            a = k / 5
            right.append((R - (R - w * 0.36) * a, -w * 0.12 + w * 0.12 * (a * (2 - a))))
        n = 10
        for k in range(1, n + 1):
            x = w * 0.36 * (1 - k / n)
            q = (x / (w * 0.36)) ** 2
            right.append((x, -w * 0.2 * (1 - q)))
    else:
        right.append((R, -thick))
        n = 10
        for k in range(0, n + 1):
            x = R * (1 - k / n)
            q = (x / R) ** 2
            right.append((x, bulge * w * 0.16 * (1 - q)))
    left = [(-x, y) for (x, y) in reversed(right[1:-1])]
    return right + left, h


def cut_can_sprite(w, mode='dome', bulge=0.0, thick=0.0, swell=0.0, fill=0.86, wall=10, paint=CTEAL):
    """Cutaway can (cross-section). Returns (sprite, ox, oy) where (ox, oy) is the floor center in the sprite."""
    pad = 60
    pts, h = can_profile(w, mode, bulge, thick, swell)
    Wd = int(w * (1 + swell) + 2 * pad)
    Hd = int(h + w * 0.2 + 2 * pad + thick)
    ox, oy = Wd / 2, h + pad
    im, d = _ss(Wd, Hd)
    P2 = [((x + ox) * SS, (y + oy) * SS) for (x, y) in pts]
    # inside air (pale) then soda
    d.polygon(P2, fill=(232, 236, 240))
    soda = Image.new('L', im.size, 0)
    ImageDraw.Draw(soda).polygon(P2, fill=255)
    lim = Image.new('L', im.size, 0)
    ImageDraw.Draw(lim).rectangle([0, (oy - h * fill) * SS, im.width, im.height], fill=255)
    from PIL import ImageChops
    m = ImageChops.multiply(soda, lim)
    col = Image.new('RGBA', im.size, SODA + (255,))
    im.paste(col, (0, 0), m)
    d = ImageDraw.Draw(im)
    # foam line
    d.line([((ox - w * 0.48) * SS, (oy - h * fill) * SS), ((ox + w * 0.48) * SS, (oy - h * fill) * SS)], fill=(240, 220, 180), width=8 * SS)
    # thick bottom slab
    if thick > 0:
        d.rectangle([(ox - w / 2) * SS, (oy - thick) * SS, (ox + w / 2) * SS, (oy + 2) * SS], fill=(105, 112, 124), outline=(40, 45, 55), width=6 * SS)
        d.line([((ox - w / 2 + 14) * SS, (oy - thick + 14) * SS), ((ox + w / 2 - 14) * SS, (oy - thick + 14) * SS)], fill=(190, 196, 206), width=5 * SS)
    # metal wall
    d.line(P2 + [P2[0]], fill=(60, 70, 80), width=(wall + 14) * SS, joint='curve')
    d.line(P2 + [P2[0]], fill=paint, width=(wall + 8) * SS, joint='curve')
    d.line(P2 + [P2[0]], fill=(225, 229, 235), width=max(2, wall - 4) * SS, joint='curve')
    # lid tab
    d.rounded_rectangle([(ox - 20) * SS, (oy - h - 18) * SS, (ox + 40) * SS, (oy - h - 2) * SS], 6 * SS, fill=(190, 195, 204), outline=(110, 115, 125), width=3 * SS)
    out = _down(im)
    return out, ox, oy


def put_cut(img, w, cx, floor, mode='dome', bulge=0.0, thick=0.0, swell=0.0, rot=0.0, shadow=True, paint=CTEAL):
    sp, ox, oy = cut_can_sprite(w, mode, bulge, thick, swell, paint=paint)
    if shadow:
        floor_shadow(img, cx, floor + 10, w * 0.8, 0.4)
    if rot:
        # rotate around the floor contact point
        sp = sp.rotate(rot, resample=Image.BICUBIC, center=(ox, oy))
    paste_at(img, sp, int(cx - ox), int(floor - oy))
    return cx - ox, floor - oy


def push_arrows(img, cx, cy, rx, ry, t, t0, n=8, col=(240, 40, 50), L=120, w=20, stagger=0.05, a0=0):
    for k in range(n):
        a = a0 + k * 2 * math.pi / n
        x0, y0 = cx + math.cos(a) * rx * 0.45, cy + math.sin(a) * ry * 0.45
        x1, y1 = cx + math.cos(a) * (rx * 0.45 + L), cy + math.sin(a) * (ry * 0.45 + L)
        arrow(img, x0, y0, x1, y1, t, t0 + k * stagger, col=col, w=w)


def gauge(img, cx, cy, r, val, t):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14], fill=(90, 95, 105))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(252, 250, 244), outline=(60, 62, 70), width=6)
    for k in range(11):
        a = math.radians(135 + k * 27)
        l = 0.8 if k % 5 else 0.7
        d.line([(cx + math.cos(a) * r * l, cy + math.sin(a) * r * l), (cx + math.cos(a) * r * 0.92, cy + math.sin(a) * r * 0.92)],
               fill=(220, 50, 50) if k >= 9 else (50, 50, 60), width=8 if k % 5 == 0 else 5)
    f = font(int(r * 0.2))
    for k, s in ((0, '0'), (5, '50'), (10, '100')):
        a = math.radians(135 + k * 27)
        tw = f.getlength(s)
        d.text((cx + math.cos(a) * r * 0.55 - tw / 2, cy + math.sin(a) * r * 0.55 - r * 0.13), s, font=f, fill=(50, 50, 60))
    ft = font(int(r * 0.17))
    d.text((cx - ft.getlength('PSI') / 2, cy + r * 0.35), 'PSI', font=ft, fill=(90, 90, 100))
    a = math.radians(135 + 270 * val / 100 + 1.5 * math.sin(t * 30) * (val > 5))
    d.line([(cx, cy), (cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82)], fill=(220, 40, 40), width=12)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(60, 62, 70))


# ---------------------------------------------------------------- settings
@cached
def cooler_plate():
    """corner store: glass-door soda coolers full of generic cans, tiled floor."""
    im = Image.new('RGBA', (PW, PH), (236, 232, 222))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 150], fill=(210, 214, 220))
    for x in (100, 500, 900):
        d.rounded_rectangle([x, 50, x + 280, 96], 10, fill=(255, 255, 245), outline=(200, 205, 210), width=4)
    d.rectangle([0, 150, PW, 200], fill=(40, 150, 170))
    d.rectangle([30, 220, PW - 30, 1720], fill=(70, 75, 85))
    cols = [CTEAL, CPINK, CORNG, CPURP, CLIME, (230, 70, 70), (250, 210, 60)]
    for door in range(3):
        x0 = 50 + door * 400
        d.rectangle([x0, 240, x0 + 380, 1700], fill=(205, 225, 235))
        for row, y in enumerate((560, 880, 1200, 1520)):
            d.rectangle([x0 + 10, y, x0 + 370, y + 16], fill=(150, 155, 165))
            for j in range(4):
                c = cols[(row * 3 + j + door * 2) % len(cols)]
                sp = can_sprite(78, c, L=170, tilt=0.25)
                paste_at(im, sp, int(x0 + 22 + j * 88), int(y - sp.height + 4))
        d = ImageDraw.Draw(im)
        # glass sheen + handle
        ov = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.polygon([(x0 + 40, 240), (x0 + 140, 240), (x0 + 20, 900), (x0, 900)], fill=(255, 255, 255, 60))
        od.polygon([(x0 + 220, 240), (x0 + 260, 240), (x0 + 120, 1100), (x0 + 80, 1100)], fill=(255, 255, 255, 45))
        im.alpha_composite(ov)
        d = ImageDraw.Draw(im)
        d.rectangle([x0, 240, x0 + 380, 1700], outline=(160, 165, 175), width=14)
        d.rounded_rectangle([x0 + 340, 800, x0 + 360, 1100], 8, fill=(220, 225, 232))
    d.rectangle([0, 1720, PW, PH], fill=(228, 224, 214))
    for k in range(-8, 10):
        xb = CX + k * 150
        d.line([(CX + (xb - CX) * 0.6, 1720), (CX + (xb - CX) * 1.8, PH)], fill=(200, 194, 184), width=4)
    y, gap = 1720, 45
    while y < PH:
        d.line([(0, y), (PW, y)], fill=(200, 194, 184), width=4)
        gap *= 1.3
        y += gap
    im = im.filter(ImageFilter.GaussianBlur(1.0))
    return finish_plate(im, 0.33, 31)


@cached
def bridge_plate():
    """park by a river with an old stone arch bridge."""
    arr = vgrad(PW, PH, [(0, '#7EC8F0'), (0.42, '#D6F0FA'), (0.43, '#8CC86E'), (1, '#4E9A4A')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    for (cx, cy, s) in ((260, 230, 1.0), (980, 360, 0.8)):
        for dx, dy, r in ((0, 0, 70), (60, -25, 60), (120, 5, 65), (-55, 15, 50)):
            d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s], fill=(255, 255, 255))
    # far hills + trees
    d.ellipse([-300, 820, 700, 1200], fill=(110, 170, 100))
    d.ellipse([500, 850, 1600, 1250], fill=(100, 160, 95))
    for k in range(9):
        tx = 60 + k * 150
        d.ellipse([tx - 60, 860 - (k % 3) * 30, tx + 60, 980], fill=(60, 120, 70))
    # river
    d.polygon([(0, 1500), (PW, 1430), (PW, 1700), (0, 1780)], fill=(80, 150, 200))
    for k in range(8):
        y = 1500 + k * 30
        d.line([(80 + k * 90, y), (220 + k * 90, y - 6)], fill=(170, 215, 240), width=5)
    # stone arch bridge
    stone = (176, 160, 140)
    bx0, bx1, deck = 100, 1200, 1000
    d.rectangle([bx0, deck, bx1, 1520], fill=stone)
    acx, acy, ar = 650, 1520, 360
    d.pieslice([acx - ar, acy - ar, acx + ar, acy + ar], 180, 360, fill=(70, 110, 140))
    # voussoir stones along the arch
    for k in range(15):
        a0 = math.radians(180 + k * 12)
        a1 = math.radians(180 + (k + 1) * 12)
        pts = [(acx + math.cos(a0) * ar, acy + math.sin(a0) * ar), (acx + math.cos(a0) * (ar + 90), acy + math.sin(a0) * (ar + 90)),
               (acx + math.cos(a1) * (ar + 90), acy + math.sin(a1) * (ar + 90)), (acx + math.cos(a1) * ar, acy + math.sin(a1) * ar)]
        d.polygon(pts, fill=(196, 182, 160) if k % 2 else (186, 170, 148), outline=(120, 108, 92))
    for y in range(deck + 40, 1520, 60):
        off = 0 if (y // 60) % 2 else 50
        for x in range(bx0 + off, bx1, 100):
            if math.hypot(x + 50 - acx, y + 30 - acy) > ar + 100:
                d.rectangle([x, y, x + 96, y + 56], outline=(140, 126, 108), width=3)
    d.rectangle([bx0 - 20, deck - 60, bx1 + 20, deck], fill=(150, 136, 118))
    for x in range(bx0, bx1, 90):
        d.rectangle([x, deck - 110, x + 40, deck - 60], fill=(150, 136, 118))
    # grass bank front
    d.polygon([(0, 1700), (PW, 1640), (PW, PH), (0, PH)], fill=(96, 170, 84))
    for k in range(60):
        x = (k * 97) % PW
        y = 1760 + (k * 53) % 520
        d.line([(x, y), (x + 8, y - 26)], fill=(70, 140, 64), width=5)
    return finish_plate(im, 0.33, 41)


@cached
def low_counter_plate():
    im = kitchen_plate()
    table_front(im, 2040, (150, 105, 70), (215, 175, 125))
    return im


@cached
def counter_kitchen_plate():
    im = kitchen_plate()
    table_front(im, 1760, (150, 105, 70), (215, 175, 125))
    return im


def put_scaled(img, sp, cx, cy, s):
    sp2 = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.BILINEAR)
    paste_at(img, sp2, int(cx - sp2.width / 2), int(cy - sp2.height / 2))


# ================================================================ scenes
HERO_W = 760
HERO_L = 760

def hero_bottom(img, t, cx=540, floor=1880, col=CTEAL, rot=0.0):
    """Big upside-down can standing on its lid: dome bottom faces the camera. Returns dome center + radii."""
    sp = can_sprite(HERO_W, col, HERO_L, 0.6, 'dome')
    floor_shadow(img, cx, floor + 10, HERO_W * 0.85, 0.5)
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=False, center=(sp.width / 2, sp.height))
    paste_at(img, sp, int(cx - sp.width / 2), int(floor - sp.height))
    R = HERO_W / 2
    ytop = floor - sp.height + 12 + R * 0.6
    return cx, ytop, 0.86 * R, 0.86 * R * 0.6


# 0  Why is the bottom of every soda can curved in like this?
class D0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (ww(self, 'bottom') - 0.05, 'pop', 0.35), (ww(self, 'curved') - 0.06, 'riser', 0.3),
                (ww(self, 'curved') + 0.1, 'ding', 0.4), (ww(self, 'this?') - 0.03, 'bloop', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.1, 600, 1230)]
    def plate(self):
        return low_counter_plate()
    def dyn(self, img, t):
        cv = ww(self, 'curved') - 0.05
        cx, cy, rx, ry = hero_bottom(img, t, 520, 2090)
        ering(img, cx, cy, rx * 0.86, ry * 0.86, t, 0.0, width=18)
        if t >= cv:
            arrow(img, cx - 470, cy + 330, cx - 150, cy + 60, t, cv, col=(255, 214, 60), w=26)
        P(img, SGIRL, 1080, 2330, t, 'think' if t < cv else 'shocked', talk=talk_frame(t) if t > 0.05 else False,
          arm_l=150 + 8 * math.sin(t * 7), arm_r=20 if t < cv else 165, scale=0.88, look_dir=-1)


# 1  And no, it's not just so the cans can stack.
class D1(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'no,') - 0.03, 'buzzer', 0.3), (ww(self, 'cans') - 0.05, 'pop', 0.3),
                (ww(self, 'stack.') - 0.08, 'thud', 0.35), (ww(self, 'stack.') + 0.05, 'thud', 0.3)]
    def shots(self):
        st = ww(self, 'cans') - 0.1
        return [(0.0, 1.0, 1.04, CX, 1300), (st, 1.1, 1.14, 520, 1450)]
    def plate(self):
        return cooler_plate()
    def dyn(self, img, t):
        no = ww(self, 'no,') - 0.03
        cn = ww(self, 'cans') - 0.05
        sk = ww(self, 'stack.') - 0.1
        d = ImageDraw.Draw(img)
        # little display table
        d.rounded_rectangle([140, 1880, 900, 1940], 14, fill=(200, 150, 100), outline=(140, 100, 60), width=6)
        d.rectangle([180, 1940, 220, 2304], fill=(140, 100, 60))
        d.rectangle([820, 1940, 860, 2304], fill=(140, 100, 60))
        w, L = 230, 330
        sp = can_sprite(w, CPINK, L, 0.28)
        hgt = sp.height - int(w / 2 * 0.28) - 6
        base = [(330, 1880), (560, 1880), (790, 1880)]
        for (x, f) in base[:2] + base[2:]:
            put_can(img, w, x, f, CPINK if x != 560 else CORNG, L, 0.28, shadow=False)
        # top cans drop in and nest on the rims below
        for k, x in enumerate((445, 675)):
            t0 = sk + k * 0.12
            if t < cn:
                continue
            u = clamp01((t - t0) / 0.25) if t >= t0 else 0
            y = 1880 - hgt - 500 * (1 - ease_out(u)) if t >= t0 else None
            if y is None:
                continue
            put_can(img, w, x, y, CTEAL, L, 0.28, shadow=False)
        P(img, SBOY, 1080, 2330, t, 'smile' if t < no else ('wink' if t < sk else 'happy'), talk=talk_frame(t), arm_l=150 if t < sk else 120,
          arm_r=20, scale=0.86, look_dir=-1)
        if no <= t < sk:
            red_x(img, 560, 1300, t, no + 0.05, 170)


# 2  Soda is full of carbon dioxide, and that gas pushes out hard.
class D2(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'carbon') - 0.05, 'sizzle', 0.35), (ww(self, 'gas') - 0.05, 'bloop', 0.3),
                (ww(self, 'pushes') - 0.05, 'boom', 0.4), (ww(self, 'hard.') - 0.05, 'thud', 0.4)]
    def shots(self):
        ps = ww(self, 'pushes') - 0.1
        return [(0.0, 1.0, 1.04, CX, 1250), (ps, 1.1, 1.14, 520, 1250)]
    def plate(self):
        return lab_plate()
    def dyn(self, img, t):
        cb = ww(self, 'carbon') - 0.05
        ps = ww(self, 'pushes') - 0.05
        sw = 0.0
        if t >= ps:
            u = t - ps
            sw = 0.035 * clamp01(u / 0.2) + 0.012 * math.sin(u * 22) * math.exp(-u * 3)
        w = 540
        FL = 1930
        x0, y0 = put_cut(img, w, 520, FL, 'dome', swell=sw)
        h = w * 1.75
        if t >= cb:
            bubbles(img, 520 - w * 0.4, 520 + w * 0.4, FL - h * 0.84, FL - w * 0.25, t, n=30, seed=5, r=14)
        if t >= ps:
            push_arrows(img, 520, FL - h * 0.5, w * 0.9, h * 0.75, t, ps, n=8, L=150, w=22, stagger=0.03)
        P(img, SSCI, 1080, 2330, t, 'happy' if t < ps else 'shocked', talk=talk_frame(t), arm_l=150 + 6 * math.sin(t * 6), arm_r=20,
          scale=0.84, look_dir=-1)


# 3  Inside a sealed can, that's up to 90 pounds per square inch.
class D3(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'sealed') - 0.05, 'crack', 0.35), (ww(self, 'up') - 0.05, 'riser', 0.3),
                (ww(self, '90') - 0.05, 'bigpop', 0.45), (ww(self, 'inch.') - 0.05, 'ding', 0.35)]
    def shots(self):
        n9 = ww(self, '90') - 0.15
        return [(0.0, 1.0, 1.04, CX, 1250), (n9, 1.12, 1.16, 700, 1100)]
    def plate(self):
        return factory_plate()
    def dyn(self, img, t):
        se = ww(self, 'sealed') - 0.05
        up = ww(self, 'up') - 0.05
        n9 = ww(self, '90') - 0.05
        d = ImageDraw.Draw(img)
        # workbench
        d.rectangle([60, 1850, 1000, 1900], fill=(110, 115, 125))
        d.rectangle([100, 1900, 140, 2304], fill=(90, 95, 105))
        d.rectangle([920, 1900, 960, 2304], fill=(90, 95, 105))
        put_can(img, 400, 420, 1850, CTEAL, 620, 0.3, shadow=False)
        # sealing press coming down on the lid
        lid_y = 1850 - can_sprite(400, CTEAL, 620, 0.3).height + 40
        pu = 0.0
        if t < se:
            pu = 1.0
        else:
            q = t - se
            pu = max(0.0, 1 - q / 0.12) if q < 0.12 else min(1.0, (q - 0.25) / 0.3) if q > 0.25 else 0.0
        py = lid_y - 30 - 260 * pu
        d.rectangle([395, 0, 445, py - 60], fill=(120, 125, 135))
        d.rounded_rectangle([270, py - 70, 570, py], 16, fill=(90, 95, 105), outline=(50, 55, 65), width=6)
        # hose from can to gauge + gauge
        if t >= se + 0.15:
            fluid_line(img, [(560, 1500), (700, 1500), (700, 1260)], t, col=(200, 220, 240), w=20, flow=False)
        val = 0
        if t >= up:
            val = 90 * ease_out(clamp01((t - up) / max(0.2, n9 - up + 0.15)))
        gauge(img, 720, 1080, 190, val, t)
        P(img, SWORK, 1100, 2330, t, 'happy' if t < n9 else 'shocked', talk=talk_frame(t), arm_l=150 if t >= up else 30, arm_r=20,
          scale=0.82, look_dir=-1)
        chip_at(img, '90 PSI', 720, 780, t, n9, dot=(240, 60, 60))


# 4  About six times the air pressure around you.
class D4(Sc):
    def events(self):
        ev = [(0.03, 'swipe', 0.3)]
        sx = ww(self, 'six') - 0.05
        for k in range(6):
            ev.append((sx + k * 0.1, 'pop', 0.25))
        ev += [(ww(self, 'air') - 0.05, 'wind', 0.3), (ww(self, 'you.') - 0.03, 'ding', 0.35)]
        return ev
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1250)]
    def plate(self):
        return living_plate()
    def dyn(self, img, t):
        sx = ww(self, 'six') - 0.05
        ar = ww(self, 'air') - 0.05
        # the can with six arrows pushing out of it
        put_can(img, 330, 880, 1900, CPINK, 520, 0.28)
        cx, cy = 880, 1900 - 300
        for k in range(6):
            a = math.radians(-90 + (k - 2.5) * 32)
            arrow(img, cx + math.cos(a) * 120, cy - 120 + math.sin(a) * 120, cx + math.cos(a) * 330, cy - 120 + math.sin(a) * 330,
                  t, sx + k * 0.1, col=(240, 50, 60), w=20)
        # one gentle air arrow on the girl
        a = P(img, SGIRL, 300, 2330, t, 'happy' if t < ar else 'shocked', talk=False, arm_l=20, arm_r=120 if t >= sx else 20,
              scale=0.82, look_dir=1)
        if t >= ar:
            arrow(img, a['head'][0], a['head'][1] - 420, a['head'][0], a['head'][1] - 210, t, ar, col=(80, 170, 240), w=20)
        chip_at(img, '× 6', 880, 1020, t, sx + 0.55, dot=(240, 60, 60))


# 5  And the walls are less than a tenth of a millimeter thick!
class D5(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'walls') - 0.05, 'swipe', 0.3), (ww(self, 'tenth') - 0.05, 'pop', 0.35),
                (ww(self, 'thick!') - 0.05, 'bigpop', 0.4)]
    def shots(self):
        wl = ww(self, 'walls') - 0.1
        return [(0.0, 1.0, 1.03, CX, 1250), (wl, 1.08, 1.12, 640, 1050)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        wl = ww(self, 'walls') - 0.05
        tn = ww(self, 'tenth') - 0.05
        th = ww(self, 'thick!') - 0.05
        d = ImageDraw.Draw(img)
        d.rectangle([80, 1820, 1220, 1870], fill=(190, 140, 90))
        d.rectangle([80, 1870, 1220, 1900], fill=(150, 105, 65))
        put_can(img, 300, 300, 1820, CPURP, 460, 0.28, shadow=False)
        # magnifier: zoomed cross-section of the can wall next to a 1 mm ruler
        mx, my, mr = 700, 1000, 330
        u = ease_back(clamp01((t - wl) / 0.35), 1.8) if t >= wl else 0
        if u > 0:
            r = mr * u
            d.line([(mx - r * 0.7, my + r * 0.7), (mx - r * 1.25, my + r * 1.25)], fill=(60, 50, 45), width=int(40 * u) + 1)
            d.ellipse([mx - r - 20, my - r - 20, mx + r + 20, my + r + 20], fill=(60, 62, 70))
            d.ellipse([mx - r, my - r, mx + r, my + r], fill=(236, 246, 252))
            if u > 0.8:
                # ruler: 1 mm split into tenths
                x0, x1 = mx - 250, mx + 250
                d.rectangle([x0, my + 60, x1, my + 180], fill=(250, 225, 120), outline=(150, 120, 50), width=4)
                for k in range(11):
                    xx = x0 + (x1 - x0) * k / 10
                    d.line([(xx, my + 60), (xx, my + (150 if k in (0, 10) else 110))], fill=(60, 50, 30), width=6 if k in (0, 10) else 3)
                f = font(46)
                d.text((x0 - 10, my + 125), '0', font=f, fill=(60, 50, 30))
                d.text((x1 - 70, my + 125), '1 mm', font=f, fill=(60, 50, 30))
                # the wall: a thin sliver, narrower than one tenth
                if t >= tn:
                    v = ease_out(clamp01((t - tn) / 0.3))
                    wx0 = x0 + 6
                    wwid = (x1 - x0) / 10 * 0.75
                    d.rectangle([wx0, my - 230 + 220 * (1 - v), wx0 + wwid, my + 50], fill=(205, 210, 218), outline=(110, 115, 125), width=3)
                    d.rectangle([wx0 + wwid, my - 230 + 220 * (1 - v), wx0 + wwid + 60, my + 50], fill=SODA)
                    bracket(img, x0, x0 + (x1 - x0) / 10, my + 40, t, tn + 0.2, col=(230, 50, 60), h=-30)
            ImageDraw.Draw(img).ellipse([mx - r, my - r, mx + r, my + r], outline=(40, 42, 50), width=int(18 * u) + 1)
        P(img, SSCI, 1110, 2330, t, 'think' if t < th else 'shocked', talk=talk_frame(t), arm_l=150 if t >= wl else 20,
          arm_r=20 if t < th else 160, scale=0.8, look_dir=-1)
        chip_at(img, '< 0.1 mm', 700, 580, t, th, dot=(240, 60, 60))


# 6  A flat bottom would bulge out, and the can would rock.
class D6(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'flat') - 0.05, 'pop', 0.3), (ww(self, 'bulge') - 0.05, 'squeak', 0.4),
                (ww(self, 'rock.') - 0.05, 'rattle', 0.35), (ww(self, 'rock.') + 0.3, 'rattle', 0.3)]
    def shots(self):
        bg = ww(self, 'bulge') - 0.1
        return [(0.0, 1.0, 1.03, CX, 1300), (bg, 1.1, 1.14, 520, 1550)]
    def plate(self):
        return counter_kitchen_plate()
    def dyn(self, img, t):
        bg = ww(self, 'bulge') - 0.05
        rk = ww(self, 'rock.') - 0.1
        b = 0.0
        if t >= bg:
            b = ease_back(clamp01((t - bg) / 0.35), 1.8)
        rot = 0.0
        if t >= rk:
            rot = 9 * math.sin((t - rk) * 9)
        w = 460
        put_cut(img, w, 520, 1790, 'flat', bulge=b, rot=rot, shadow=True, paint=CPINK)
        h = w * 1.75
        if bg <= t:
            for k in range(5):
                x = 520 - w * 0.35 + k * w * 0.175
                arrow(img, x, 1790 - 150, x, 1790 + 10 + 60 * b * (1 - ((x - 520) / (w / 2)) ** 2), t, bg + 0.05 * k, col=(240, 50, 60), w=16)
        a = P(img, SGIRL, 1090, 2330, t, 'smile' if t < bg else ('shocked' if t < rk else 'nervous'), talk=talk_frame(t),
              arm_l=150 if t >= bg else 20, arm_r=20 if t < rk else 160, scale=0.86, look_dir=-1)
        if t >= rk:
            sweat(img, a['head'][0] + 100, a['head'][1] - 160, t, rk)


# 7  To stay flat, the bottom would need way thicker metal.
class D7(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'flat,') - 0.05, 'pop', 0.3), (ww(self, 'thicker') - 0.05, 'boom', 0.45),
                (ww(self, 'metal.') - 0.02, 'thud', 0.45)]
    def shots(self):
        tk = ww(self, 'thicker') - 0.1
        return [(0.0, 1.0, 1.03, CX, 1300), (tk, 1.08, 1.12, 560, 1500)]
    def plate(self):
        return factory_plate()
    def dyn(self, img, t):
        tk = ww(self, 'thicker') - 0.05
        th = 0.0
        if t >= tk:
            th = 210 * ease_back(clamp01((t - tk) / 0.35), 1.6)
        w = 470
        sink = 10 * clamp01((t - tk) / 0.2) if t >= tk else 0
        put_cut(img, w, 520, 1880 + sink, 'flat', thick=th)
        if t >= tk:
            size_arrow(img, 520 + w / 2 + 70, 1880 - th / 2, max(20, th / 2), t, tk + 0.1, col=YEL, ang=math.pi / 2, w=14)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 1890, PW, 1915], fill=(80, 85, 95))
        a = P(img, SWORK, 1080, 2330, t, 'happy' if t < tk else 'nervous', talk=talk_frame(t), arm_l=150 if t < tk else 165,
              arm_r=20 if t < tk else 160, scale=0.86, look_dir=-1)
        if t >= tk:
            sweat(img, a['head'][0] + 100, a['head'][1] - 160, t, tk)


# 8  But a dome pushes back like an arch, spreading the force around the curve.
class D8(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'dome') - 0.05, 'pop', 0.35), (ww(self, 'pushes') - 0.05, 'thud', 0.4),
                (ww(self, 'arch,') - 0.05, 'chime', 0.4), (ww(self, 'spreading') - 0.05, 'swipe', 0.35),
                (ww(self, 'curve.') - 0.05, 'ding', 0.4)]
    def shots(self):
        ac = ww(self, 'arch,') - 0.15
        sp = ww(self, 'spreading') - 0.1
        return [(0.0, 1.06, 1.1, 640, 1700), (ac, 1.0, 1.03, CX, 1250), (sp, 1.1, 1.14, 600, 1750)]
    def plate(self):
        return bridge_plate()
    def dyn(self, img, t):
        dm = ww(self, 'dome') - 0.05
        pu = ww(self, 'pushes') - 0.05
        ac = ww(self, 'arch,') - 0.05
        sp = ww(self, 'spreading') - 0.05
        d = ImageDraw.Draw(img)
        # yellow trace along the bridge arch
        if t >= ac:
            u = ease_out(clamp01((t - ac) / 0.5))
            a1 = 180 + 180 * u
            d.arc([650 - 400, 1520 - 400, 650 + 400, 1520 + 400], 180, a1, fill=(255, 255, 255), width=34)
            d.arc([650 - 400, 1520 - 400, 650 + 400, 1520 + 400], 180, a1, fill=YEL, width=22)
        # giant cutaway of the can bottom on a stand in the foreground
        cx, fy, w = 600, 2080, 980
        d.rounded_rectangle([cx - w * 0.6, fy, cx + w * 0.6, fy + 40], 12, fill=(120, 95, 70))
        sp_, ox, oy = cut_can_sprite(w, 'dome')
        crop = sp_.crop((0, int(oy - w * 0.55), sp_.width, sp_.height))
        paste_at(img, crop, int(cx - ox), int(fy - w * 0.55))
        if t >= dm:
            ering(img, cx, fy - w * 0.12, w * 0.4, w * 0.16, t, dm, col=(240, 50, 60), width=14)
        if t >= pu:
            for k in (-1, 0, 1):
                arrow(img, cx + k * 120, fy - w * 0.55, cx + k * 110, fy - w * 0.22 + abs(k) * 12, t, pu + 0.05 * abs(k), col=(240, 50, 60), w=22)
        if t >= sp:
            for s in (-1, 1):
                pts = []
                for k in range(12):
                    q = k / 11
                    x = cx + s * w * 0.36 * q
                    y = fy - w * 0.2 * (1 - q * q) - 34
                    pts.append((x, y))
                n = max(2, int(len(pts) * ease_out(clamp01((t - sp - 0.1 * (s > 0)) / 0.5))))
                d.line(pts[:n], fill=(255, 255, 255), width=34, joint='curve')
                d.line(pts[:n], fill=GRN, width=22, joint='curve')
                if n == len(pts):
                    arrow(img, pts[-2][0], pts[-2][1], pts[-1][0] + s * 30, pts[-1][1] + 50, t, sp + 0.5, col=GRN, w=22)
        P(img, SSCI, 1110, 2400, t, 'happy' if t < ac else 'proud', talk=talk_frame(t), arm_l=150 + 6 * math.sin(t * 5), arm_r=20,
          scale=0.8, look_dir=-1)


# 9  So the can stays strong using less metal, across billions of cans a year.
class D9(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'strong') - 0.05, 'chime', 0.35), (ww(self, 'less') - 0.05, 'pop', 0.3),
                (ww(self, 'billions') - 0.05, 'riser', 0.3), (ww(self, 'billions') + 0.2, 'rattle', 0.35), (ww(self, 'year.') - 0.03, 'cash', 0.35)]
    def shots(self):
        bl = ww(self, 'billions') - 0.15
        return [(0.0, 1.06, 1.1, 600, 1300), (bl, 1.0, 1.04, CX, 1250)]
    def plate(self):
        return factory_plate()
    def dyn(self, img, t):
        sg = ww(self, 'strong') - 0.05
        bl = ww(self, 'billions') - 0.05
        cols = [CTEAL, CPINK, CORNG, CPURP, CLIME]
        rows = 1 if t < bl else (2 if t < bl + 0.3 else 3)
        for r in range(rows - 1, -1, -1):
            y = 1700 + r * 220 - (rows - 1) * 120
            sc_ = 1.0 - 0.18 * (rows - 1 - r) if rows > 1 else 1.0
            conveyor(img, y, t, speed=220)
            wcan = int(150 * (0.8 + 0.2 * r / 2))
            off = (t * 220) % 200
            for k in range(-1, 8):
                x = -60 + k * 200 + off
                put_can(img, wcan, x, y, cols[(k + r) % 5], int(wcan * 1.55), 0.25, shadow=False)
        if t < bl:
            # a single hero can with a green check
            put_can(img, 340, 470, 1900, CTEAL, 520, 0.28)
            if t >= sg:
                d = ImageDraw.Draw(img)
                u = ease_back(clamp01((t - sg) / 0.3), 2)
                cx, cy = 700, 1150
                d.ellipse([cx - 90 * u, cy - 90 * u, cx + 90 * u, cy + 90 * u], fill=(255, 255, 255), outline=(60, 160, 80), width=10)
                if u > 0.7:
                    d.line([(cx - 45, cy), (cx - 10, cy + 40), (cx + 50, cy - 40)], fill=(60, 170, 80), width=20, joint='curve')
        P(img, SBOSS, 1110, 2400, t, 'happy' if t < bl else 'proud', talk=talk_frame(t), arm_l=150 if t >= bl else 20, arm_r=20,
          scale=0.8, look_dir=-1)


# 10  And that's why the bottom of every soda can is curved in like this.
class D10(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'bottom') - 0.05, 'pop', 0.35), (ww(self, 'curved') - 0.05, 'ding', 0.4),
                (ww(self, 'this.') - 0.03, 'bigpop', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.1, 600, 1230)]
    def plate(self):
        return low_counter_plate()
    def dyn(self, img, t):
        bt = ww(self, 'bottom') - 0.05
        cv = ww(self, 'curved') - 0.05
        cx, cy, rx, ry = hero_bottom(img, t, 520, 2090)
        ering(img, cx, cy, rx * 0.86, ry * 0.86, t, bt, width=18)
        if t >= cv:
            arrow(img, cx - 470, cy + 330, cx - 150, cy + 60, t, cv, col=(255, 214, 60), w=26)
            sparkle(img, cx - 260, cy - 80, 34, t)
            sparkle(img, cx + 300, cy + 60, 26, t)
        P(img, SGIRL, 1080, 2330, t, 'happy' if t < cv else 'proud', talk=talk_frame(t), arm_l=150 + 8 * math.sin(t * 7),
          arm_r=20 if t < cv else 160, scale=0.88, look_dir=-1)


SCENES = [D0, D1, D2, D3, D4, D5, D6, D7, D8, D9, D10]


# ======================================================================================
# Why Plug Prongs Have Little Holes (2026-12-09) - generic US two-prong plugs, no logos
# ======================================================================================
PL_WHITE = (246, 245, 240)
PL_BLACK = (55, 58, 66)
METAL = (208, 212, 220)
METAL_D = (110, 116, 128)
BRASS = (222, 178, 80)
BRASS_D = (150, 110, 40)
PGIRL = dict(PRESETS['girl'], top=(150, 110, 230), bottom=(70, 100, 180), hair_color=(70, 40, 25))
PBOY = dict(PRESETS['boy'], skin='medium', hat='cap', hat_color=(240, 150, 40), top=(60, 160, 200))
PGRAN = dict(PRESETS['grandma'], top=(200, 120, 90))
PELEC = dict(PRESETS['worker'], skin='brown', hat='hardhat', hat_color=(250, 200, 40), top=(240, 150, 50))
PEXEC = dict(PRESETS['boss'], skin='tan', hair='side', hair_color=(40, 30, 25), glasses=True, top=(60, 80, 120), tie=(220, 170, 50))
PWORK = dict(PRESETS['worker'], skin='light', hair_color=(150, 90, 40), top=(70, 120, 190))

_PS = {}
def prong_sprite(w, h, hole_r, hole_y, col=METAL):
    """One flat blade, tip at the top, with a see-through hole. Sprite size (w+8, h+8)."""
    key = (int(w), int(h), int(hole_r), int(hole_y), col)
    if key in _PS:
        return _PS[key]
    im, d = _ss(w + 8, h + 8)
    s = SS
    x0, y0, x1, y1 = 4 * s, 4 * s, (w + 4) * s, (h + 4) * s
    d.rounded_rectangle([x0, y0, x1, y1], int(w * 0.22 * s), fill=dk(col, 0.62))
    e = max(2, w * 0.06) * s
    d.rounded_rectangle([x0 + e, y0 + e, x1 - e, y1 - e], int(w * 0.18 * s), fill=col)
    d.rectangle([x0 + w * 0.16 * s, y0 + 16 * s, x0 + w * 0.3 * s, y1 - 10 * s], fill=lt(col, 0.6))
    d.rectangle([x1 - w * 0.22 * s, y0 + 16 * s, x1 - w * 0.08 * s, y1 - 10 * s], fill=dk(col, 0.85))
    cx, cy = (w / 2 + 4) * s, (hole_y + 4) * s
    r = hole_r * s
    d.ellipse([cx - r - 7 * s, cy - r - 7 * s, cx + r + 7 * s, cy + r + 7 * s], fill=dk(col, 0.7))
    out = _down(im)
    # punch the hole: transparent so whatever is behind shows through
    a = np.array(out)
    Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    rr = np.sqrt((X - (w / 2 + 4)) ** 2 + (Y - (hole_y + 4)) ** 2)
    a[..., 3] = np.where(rr < hole_r - 0.5, 0, np.where(rr < hole_r + 0.5, (a[..., 3] * (rr - hole_r + 0.5)).astype(np.uint8), a[..., 3]))
    out = Image.fromarray(a, 'RGBA')
    _PS[key] = out
    return out


_PLG = {}
def plug_sprite(s=1.0, body=PL_WHITE, cord=700):
    """Front view of a US two-prong plug, prongs up. Returns (sprite, info) with hole centers and size."""
    key = (round(s, 3), body, cord)
    if key in _PLG:
        return _PLG[key]
    pw_n, pw_w, ph = 72 * s, 92 * s, 470 * s
    gap = 230 * s
    bw, bh = 460 * s, 400 * s
    hole_y = 112 * s
    hr = 25 * s
    Wd = int(bw + 60 * s)
    Hd = int(ph + bh + 150 * s + cord * s)
    cx = Wd / 2
    top_body = ph - 30 * s
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    # cord (behind body)
    cl, cd = _ss(Wd, Hd)
    S2 = SS
    cy0 = top_body + bh + 100 * s
    pts = [(cx, cy0)]
    for k in range(1, 13):
        q = k / 12
        pts.append((cx + 40 * s * math.sin(q * 2.2), cy0 + (Hd - cy0) * q))
    cd.line([(x * S2, y * S2) for x, y in pts], fill=dk(body, 0.55), width=int(70 * s * S2), joint='curve')
    cd.line([(x * S2, y * S2) for x, y in pts], fill=dk(body, 0.85), width=int(54 * s * S2), joint='curve')
    cd.line([((x - 12 * s) * S2, y * S2) for x, y in pts], fill=lt(body, 0.4) if body != PL_WHITE else (255, 255, 255), width=int(10 * s * S2), joint='curve')
    # strain relief
    cd.polygon([((cx - 110 * s) * S2, (top_body + bh - 10 * s) * S2), ((cx + 110 * s) * S2, (top_body + bh - 10 * s) * S2),
                ((cx + 52 * s) * S2, (cy0 + 30 * s) * S2), ((cx - 52 * s) * S2, (cy0 + 30 * s) * S2)], fill=dk(body, 0.8))
    for k in range(4):
        yy = top_body + bh + (10 + k * 30) * s
        hw_ = 105 * s - k * 14 * s
        cd.line([((cx - hw_) * S2, yy * S2), ((cx + hw_) * S2, yy * S2)], fill=dk(body, 0.65), width=int(6 * s * S2))
    im.alpha_composite(_down(cl))
    # prongs
    hx = []
    for k, (xc, pw) in enumerate(((cx - gap / 2, pw_n), (cx + gap / 2, pw_w))):
        sp = prong_sprite(pw, ph, hr, hole_y)
        im.alpha_composite(sp, (int(xc - sp.width / 2), 0))
        hx.append((xc, hole_y + 4))
    # body
    bl, bd = _ss(Wd, Hd)
    x0, x1 = (cx - bw / 2) * S2, (cx + bw / 2) * S2
    y0, y1 = top_body * S2, (top_body + bh) * S2
    bd.rounded_rectangle([x0, y0 + 10 * s * S2, x1, y1 + 10 * s * S2], int(80 * s * S2), fill=dk(body, 0.55))
    bd.rounded_rectangle([x0, y0, x1, y1], int(80 * s * S2), fill=dk(body, 0.78))
    bd.rounded_rectangle([x0 + 14 * s * S2, y0 + 8 * s * S2, x1 - 14 * s * S2, y1 - 26 * s * S2], int(70 * s * S2), fill=body)
    bd.rounded_rectangle([x0 + 40 * s * S2, y0 + 24 * s * S2, x0 + 110 * s * S2, y1 - 60 * s * S2], int(30 * s * S2), fill=lt(body, 0.5) if body != PL_WHITE else (255, 255, 255))
    # grip ridges on both sides
    for k in range(6):
        yy = y0 + (120 + k * 34) * s * S2
        for sx in (-1, 1):
            xa = cx * S2 + sx * (bw / 2 - 30 * s) * S2
            bd.line([(xa - 18 * s * S2, yy), (xa + 18 * s * S2, yy)], fill=dk(body, 0.8), width=int(8 * s * S2))
    im.alpha_composite(_down(bl))
    info = {'holes': hx, 'w': Wd, 'h': Hd, 'tip': 4, 'hr': hr, 'body_top': top_body, 'body_bot': top_body + bh}
    _PLG[key] = (im, info)
    return im, info


def put_plug(img, s, cx, top, body=PL_WHITE, rot=0, cord=700, shadow=False):
    """Paste plug with prong tips at y=top (rot=0). rot=90 -> prongs point LEFT, (cx, top) = left tip center.
    Returns the hole centers in image coordinates."""
    sp, info = plug_sprite(s, body, cord)
    if rot == 0:
        x0, y0 = int(cx - sp.width / 2), int(top)
        paste_at(img, sp, x0, y0)
        return [(x0 + hx, y0 + hy) for hx, hy in info['holes']]
    r = sp.rotate(90, expand=True)  # prongs now point left
    # after CCW rotation: new_x = y, new_y = W - x
    x0, y0 = int(cx), int(top - r.height / 2)
    paste_at(img, r, x0, y0)
    return [(x0 + hy, y0 + (sp.width - hx)) for hx, hy in info['holes']]


def plug_in_hand(img, hand, s, body=PL_WHITE, rot=90):
    sp, info = plug_sprite(s, body, 220)
    if rot == 90:
        # hold by the body: body center sits at the hand
        bx = (info['body_top'] + info['body_bot']) / 2
        return put_plug(img, s, hand[0] - bx, hand[1], body, 90, 220)
    by = (info['body_top'] + info['body_bot']) / 2
    return put_plug(img, s, hand[0], hand[1] - by, body, 0, 220)


_OUT = {}
def outlet_sprite(w=260, old=False):
    key = (w, old)
    if key in _OUT:
        return _OUT[key]
    h = int(w * 1.6)
    im, d = _ss(w + 20, h + 20)
    s = SS
    plate = (120, 70, 40) if old else (250, 250, 246)
    d.rounded_rectangle([10 * s, 16 * s, (w + 10) * s, (h + 16) * s], 22 * s, fill=(0, 0, 0, 70))
    d.rounded_rectangle([6 * s, 6 * s, (w + 6) * s, (h + 6) * s], 22 * s, fill=dk(plate, 0.8))
    d.rounded_rectangle([10 * s, 8 * s, (w + 2) * s, (h + 0) * s], 20 * s, fill=plate)
    cx = (w / 2 + 6) * s
    for k, fy in enumerate((0.3, 0.72)):
        y = (h * fy + 6) * s
        if old:
            r = w * 0.3 * s
            d.ellipse([cx - r, y - r, cx + r, y + r], fill=dk(plate, 0.85))
            d.ellipse([cx - r + 6 * s, y - r + 4 * s, cx + r - 6 * s, y + r - 8 * s], fill=lt(plate, 0.08))
            for sx in (-1, 1):
                d.rounded_rectangle([cx + sx * w * 0.12 * s - 7 * s, y - w * 0.11 * s, cx + sx * w * 0.12 * s + 7 * s, y + w * 0.11 * s], 4 * s, fill=(30, 20, 15))
        else:
            fw, fh = w * 0.62 * s, w * 0.56 * s
            d.rounded_rectangle([cx - fw / 2, y - fh / 2, cx + fw / 2, y + fh / 2], int(w * 0.12 * s), fill=(236, 236, 230), outline=(205, 205, 198), width=3 * s)
            d.rounded_rectangle([cx - w * 0.15 * s - 7 * s, y - w * 0.15 * s, cx - w * 0.15 * s + 7 * s, y + w * 0.06 * s], 4 * s, fill=(40, 40, 45))
            d.rounded_rectangle([cx + w * 0.15 * s - 8 * s, y - w * 0.17 * s, cx + w * 0.15 * s + 8 * s, y + w * 0.06 * s], 4 * s, fill=(40, 40, 45))
            gr = w * 0.07 * s
            d.chord([cx - gr, y + w * 0.08 * s, cx + gr, y + w * 0.08 * s + 2.2 * gr], 180, 360, fill=(40, 40, 45))
            d.rectangle([cx - gr, y + w * 0.08 * s + 1.1 * gr, cx + gr, y + w * 0.08 * s + 1.6 * gr], fill=(40, 40, 45))
    # center screw
    y = (h * 0.51 + 6) * s
    r = w * 0.06 * s
    d.ellipse([cx - r, y - r, cx + r, y + r], fill=(205, 205, 200) if not old else (180, 150, 110), outline=(120, 120, 120), width=2 * s)
    d.line([(cx - r * 0.7, y), (cx + r * 0.7, y)], fill=(110, 110, 110), width=3 * s)
    out = _down(im)
    _OUT[key] = out
    return out


def put_outlet(img, cx, cy, w=260, old=False):
    sp = outlet_sprite(w, old)
    paste_at(img, sp, int(cx - sp.width / 2), int(cy - sp.height / 2))


def xray(img, cx, cy, R, ins, mode, t, t_click=None, squeeze=0.0, u_open=1.0, ghost=False):
    """Magnifier showing the inside of an outlet slot. Plug enters from the right (prongs point left).
    mode 'bump': a brass bump that snaps into the prong hole; mode 'clip': springy clips squeezing the blade."""
    if u_open <= 0:
        return
    D = int(2 * R)
    can = Image.new('RGBA', (D, D), (236, 240, 246, 255))
    d = ImageDraw.Draw(can)
    face_x = D * 0.56
    # outlet inside (cavity) left of the face
    d.rectangle([0, 0, face_x, D], fill=(78, 82, 92))
    for k in range(9):
        d.line([(0, k * D / 8 - 40), (face_x, k * D / 8 + 40)], fill=(70, 74, 84), width=10)
    # wall / plate edge
    d.rectangle([face_x - 26, 0, face_x + 18, D], fill=(250, 250, 246) if mode != 'old' else (120, 70, 40))
    d.rectangle([face_x + 18, 0, face_x + 26, D], fill=(200, 200, 195))
    s = D / 900
    sp, info = plug_sprite(s * 1.0, PL_WHITE, 400)
    r = sp.rotate(90, expand=True)
    gap = 230 * s
    yc = D / 2
    # prong tips land at x_tip_full when fully in
    x_tip_full = D * 0.08
    x_tip = x_tip_full + (1 - ins) * D * 0.4
    holes = []
    # slot openings in the plate
    for sg in (-1, 1):
        y = yc + sg * gap / 2
        d.rectangle([face_x - 26, y - 62 * s, face_x + 26, y + 62 * s], fill=(50, 52, 60))
    # contacts
    clip_col = BRASS
    for sg in (-1, 1):
        y = yc + sg * gap / 2
        pw = (72 if sg < 0 else 92) * s
        if mode in ('bump', 'old'):
            d.rectangle([D * 0.08, y - pw / 2 - 26, face_x - 30, y - pw / 2 - 8], fill=clip_col, outline=BRASS_D, width=3)
            d.rectangle([D * 0.08, y + pw / 2 + 8, face_x - 30, y + pw / 2 + 26], fill=clip_col, outline=BRASS_D, width=3)
        else:
            bow = 16 * (1 - squeeze)
            for side in (-1, 1):
                yy = y + side * (pw / 2 + 10 + bow * (ins > 0.3))
                pts = []
                for k in range(13):
                    q = k / 12
                    x = D * 0.1 + (face_x - 40 - D * 0.1) * q
                    pts.append((x, yy + side * (34 * math.sin(math.pi * q) ** 2 * (1 - 0.6 * squeeze))))
                d.line(pts, fill=BRASS_D, width=22, joint='curve')
                d.line(pts, fill=clip_col, width=14, joint='curve')
    # prong body of the plug
    hp = put_plug(can, s * 1.0, x_tip, yc, PL_WHITE, 90, 400)
    hole_full = None
    if mode in ('bump', 'old'):
        # bump fixed on the front contact plate where the hole ends up when fully in
        for (hx, hy) in hp:
            bx = hx - (x_tip - x_tip_full)
            br = info['hr'] * 0.95
            seated = ins >= 0.999
            if seated:
                d.ellipse([bx - br, hy - br, bx + br, hy + br], fill=BRASS_D)
                d.ellipse([bx - br * 0.8, hy - br * 0.85, bx + br * 0.7, hy + br * 0.6], fill=BRASS)
                d.ellipse([bx - br * 0.5, hy - br * 0.6, bx - br * 0.05, hy - br * 0.15], fill=(255, 235, 170))
            else:
                # bump pressed flat against the blade, sliding over its surface
                d.ellipse([bx - br, hy - br, bx + br, hy + br], fill=(BRASS[0], BRASS[1], BRASS[2]), outline=BRASS_D, width=4)
            holes.append((bx, hy))
    if mode == 'clip' and ghost:
        for (hx, hy) in hp:
            d.ellipse([hx - 30, hy - 30, hx + 30, hy + 30], outline=(255, 255, 255), width=4)
    # click flash
    if t_click is not None and t >= t_click and t < t_click + 0.4:
        q = (t - t_click) / 0.4
        for (bx, by) in holes:
            for k in range(8):
                a = k * math.pi / 4
                r0, r1 = 40 + 40 * q, 70 + 60 * q
                d.line([(bx + math.cos(a) * r0, by + math.sin(a) * r0), (bx + math.cos(a) * r1, by + math.sin(a) * r1)], fill=(255, 220, 60), width=8)
    # squeeze arrows
    if mode == 'clip' and squeeze > 0:
        for sg in (-1, 1):
            y = yc + sg * gap / 2
            for side in (-1, 1):
                x = D * 0.3
                y1 = y + side * (60 * s + 30)
                y0 = y1 + side * 70 * squeeze
                d.line([(x, y0), (x, y1 + side * 12)], fill=(240, 50, 60), width=12)
                d.polygon([(x - 18, y1 + side * 20), (x + 18, y1 + side * 20), (x, y1 - side * 6)], fill=(240, 50, 60))
    # mask to circle and frame
    m = Image.new('L', (D, D), 0)
    ImageDraw.Draw(m).ellipse([0, 0, D - 1, D - 1], fill=255)
    can.putalpha(m)
    k = ease_back(clamp01(u_open), 1.8)
    if k < 0.999:
        can = can.resize((max(1, int(D * k)), max(1, int(D * k))), Image.BILINEAR)
    dd = ImageDraw.Draw(img)
    rr = R * k
    dd.ellipse([cx - rr - 22, cy - rr - 16, cx + rr + 22, cy + rr + 28], fill=(0, 0, 0, 60))
    dd.ellipse([cx - rr - 20, cy - rr - 20, cx + rr + 20, cy + rr + 20], fill=(52, 56, 66))
    paste_at(img, can, int(cx - can.width / 2), int(cy - can.height / 2))
    dd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 255, 255), width=8)
    return [(cx - R + x * k, cy - R + y * k) for x, y in holes]


@cached
def laundry_plate():
    """basement laundry room: brick wall, shelves, washer + dryer on a concrete floor."""
    im = basement_plate()
    d = ImageDraw.Draw(im)
    return im


def washer(img, x0, y0, w=430, h=560, t=0.0, col=(244, 244, 240)):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0 + 14, y0 + 20, x0 + w + 14, y0 + h + 20], 22, fill=(0, 0, 0, 60))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 22, fill=dk(col, 0.8))
    d.rounded_rectangle([x0 + 6, y0 + 4, x0 + w - 6, y0 + h - 10], 20, fill=col)
    d.rectangle([x0 + 6, y0 + 4, x0 + w - 6, y0 + 110], fill=(225, 228, 232))
    d.ellipse([x0 + w - 120, y0 + 30, x0 + w - 60, y0 + 90], fill=(190, 195, 205), outline=(120, 125, 135), width=4)
    for k in range(3):
        d.rounded_rectangle([x0 + 40 + k * 70, y0 + 48, x0 + 90 + k * 70, y0 + 72], 8, fill=(120, 200, 230) if k == 0 else (200, 205, 212))
    r = w * 0.32
    cx, cy = x0 + w / 2, y0 + 110 + (h - 110) / 2
    d.ellipse([cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18], fill=(170, 175, 185))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(80, 120, 160))
    d.ellipse([cx - r * 0.8, cy - r * 0.8, cx + r * 0.8, cy + r * 0.8], fill=(110, 160, 200))
    d.arc([cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7], 200, 260, fill=(220, 240, 255), width=10)


def zip_tie(img, h1, h2, u, t, t_tag=None):
    """Plastic tie threaded through both holes (h1, h2 are hole centers), with a hanging warning tag."""
    if u <= 0:
        return
    d = ImageDraw.Draw(img)
    (x1, y1), (x2, y2) = h1, h2
    # band drawn progressively from hole 1 to hole 2, looping around the outsides
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    pts = []
    for k in range(41):
        q = k / 40
        a = math.pi * 2 * q
        # elongated loop through both holes
        px = mx + ux * math.cos(a) * (L / 2 + 40) + nx * math.sin(a) * 26
        py = my + uy * math.cos(a) * (L / 2 + 40) + ny * math.sin(a) * 26
        pts.append((px, py))
    n = max(2, int(len(pts) * clamp01(u)))
    d.line(pts[:n], fill=(20, 20, 24), width=22, joint='curve')
    d.line(pts[:n], fill=(60, 62, 70), width=14, joint='curve')
    if u >= 1 and t_tag is not None and t >= t_tag:
        # lock head + tail + swinging tag
        hx, hy = pts[30]
        d.rectangle([hx - 22, hy - 18, hx + 22, hy + 18], fill=(40, 42, 48))
        sw = math.sin((t - t_tag) * 6) * math.exp(-(t - t_tag) * 1.2) * 0.5
        ln = 150 * ease_out(clamp01((t - t_tag) / 0.3))
        ex, ey = hx + math.sin(sw) * ln, hy + math.cos(sw) * ln
        d.line([(hx, hy), (ex, ey)], fill=(40, 42, 48), width=8)
        if ln > 100:
            tw, th = 230, 150
            tag = Image.new('RGBA', (tw + 10, th + 10), (0, 0, 0, 0))
            td = ImageDraw.Draw(tag)
            td.rounded_rectangle([5, 5, tw + 5, th + 5], 16, fill=(255, 210, 40), outline=(40, 40, 40), width=6)
            td.ellipse([tw / 2 - 8, 14, tw / 2 + 8, 30], fill=(40, 40, 40))
            f = font(42)
            for k, s_ in enumerate(('DO NOT', 'PLUG IN')):
                td.text((tw / 2 + 5 - f.getlength(s_) / 2, 40 + k * 48), s_, font=f, fill=(30, 30, 30))
            tag = tag.rotate(-math.degrees(sw), resample=Image.BICUBIC, expand=True)
            paste_at(img, tag, int(ex - tag.width / 2), int(ey - 20))


def ring_at(img, x, y, r, t, t0, col=(240, 40, 50)):
    ering(img, x, y, r, r, t, t0, col=col, width=14)


def check(img, cx, cy, t, t0, r=90):
    if t < t0:
        return
    d = ImageDraw.Draw(img)
    u = ease_back(clamp01((t - t0) / 0.3), 2)
    d.ellipse([cx - r * u, cy - r * u, cx + r * u, cy + r * u], fill=(255, 255, 255), outline=(60, 160, 80), width=10)
    if u > 0.7:
        d.line([(cx - r * 0.5, cy), (cx - r * 0.1, cy + r * 0.42), (cx + r * 0.55, cy - r * 0.42)], fill=(60, 170, 80), width=20, joint='curve')


# ================================================================ scenes
HS = 1.25  # hero plug scale

def hero_plug(img, t, cx=520, top=760, wob=True):
    yb = 4 * math.sin(t * 3) if wob else 0
    floor_shadow(img, cx, 2250, 600, 0.3)
    return put_plug(img, HS, cx, top + yb, PL_WHITE, 0, 900)


# 0  Why do plug prongs have little holes in them?
class Q0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (ww(self, 'prongs') - 0.05, 'pop', 0.35), (ww(self, 'holes') - 0.05, 'ding', 0.4),
                (ww(self, 'them?') - 0.03, 'bloop', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.12, 600, 1200)]
    def plate(self):
        return bedroom_plate()
    def dyn(self, img, t):
        ho = ww(self, 'holes') - 0.05
        hs = hero_plug(img, t)
        for k, (x, y) in enumerate(hs):
            ring_at(img, x, y, 70, t, -0.4 + 0.08 * k)
        if t >= ho:
            arrow(img, hs[0][0] - 330, hs[0][1] + 330, hs[0][0] - 90, hs[0][1] + 90, t, ho, col=(255, 214, 60), w=26)
        P(img, PGIRL, 1090, 2330, t, 'think' if t < ho else 'shocked', talk=talk_frame(t) if t > 0.05 else False,
          arm_l=120 + 8 * math.sin(t * 7), arm_r=20 if t < ho else 160, scale=0.9, look_dir=-1)


# 1  Most people think they click onto little bumps inside the outlet, so the plug won't fall out.
class Q1(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'click') - 0.03, 'tick', 0.5), (ww(self, 'bumps') - 0.08, 'bigpop', 0.35),
                (ww(self, 'outlet,') - 0.03, 'tick', 0.55), (ww(self, 'outlet,') + 0.05, 'thud', 0.3),
                (ww(self, 'fall') - 0.05, 'rattle', 0.3), (ww(self, 'out.') + 0.05, 'ding', 0.35)]
    def shots(self):
        lb = ww(self, 'little') - 0.15
        return [(0.0, 1.0, 1.05, CX, 1350), (lb, 1.12, 1.18, 560, 1180)]
    def plate(self):
        return counter_kitchen_plate()
    def dyn(self, img, t):
        cl = ww(self, 'click') - 0.05
        lb = ww(self, 'little') - 0.1
        ol = ww(self, 'outlet,') - 0.05
        fa = ww(self, 'fall') - 0.05
        put_outlet(img, 250, 1480, 230)
        # boy holds a plug and pushes it toward the outlet
        push = ease_in_out(clamp01((t - cl) / 0.5)) if t >= cl else 0
        a = P(img, PBOY, 1040, 2330, t, 'smile' if t < lb else ('happy' if t < fa else 'proud'), talk=talk_frame(t),
              arm_l=60 + 30 * push, arm_r=20, scale=0.88, look_dir=-1)
        if t < lb:
            plug_in_hand(img, a['hand_l'], 0.38)
        # x-ray of the slot
        if t >= lb:
            ins = ease_out(clamp01((t - lb - 0.15) / max(0.2, ol - lb - 0.15)))
            if t >= fa:
                ins = 1 - 0.06 * abs(math.sin((t - fa) * 14)) * math.exp(-(t - fa) * 2.5)
            xray(img, 560, 1120, 400, ins, 'bump', t, t_click=ol, u_open=(t - lb) / 0.3)


# 2  And old outlets really did have bumps like that.
class Q2(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'old') - 0.05, 'pop', 0.35), (ww(self, 'bumps') - 0.05, 'tick', 0.5),
                (ww(self, 'that.') - 0.03, 'chime', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1250)]
    def plate(self):
        return counter_plate(0)
    def dyn(self, img, t):
        od = ww(self, 'old') - 0.05
        bp_ = ww(self, 'bumps') - 0.05
        th = ww(self, 'that.') - 0.05
        put_outlet(img, 260, 1250, 250, old=True)
        if t >= od:
            ring_at(img, 260, 1250, 240, t, od, col=(255, 214, 60))
        if t >= bp_:
            xray(img, 660, 980, 330, 1.0, 'old', t, t_click=bp_ + 0.05, u_open=(t - bp_) / 0.3)
        P(img, PGRAN, 1080, 2330, t, 'happy' if t < th else 'proud', talk=talk_frame(t), arm_l=120 + 6 * math.sin(t * 6), arm_r=20,
          scale=0.86, look_dir=-1)
        check(img, 960, 640, t, th)


# 3  But most outlets today just use springy metal clips that squeeze the prongs.
class Q3(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'today') - 0.05, 'buzzer', 0.25), (ww(self, 'springy') - 0.05, 'squeak', 0.4),
                (ww(self, 'clips') - 0.05, 'tick', 0.45), (ww(self, 'squeeze') - 0.05, 'thud', 0.4), (ww(self, 'prongs.') - 0.02, 'pop', 0.3)]
    def shots(self):
        sp = ww(self, 'springy') - 0.15
        return [(0.0, 1.0, 1.04, CX, 1300), (sp, 1.1, 1.16, 600, 1150)]
    def plate(self):
        return kitchen_plate()
    def dyn(self, img, t):
        td = ww(self, 'today') - 0.05
        sp = ww(self, 'springy') - 0.05
        sq = ww(self, 'squeeze') - 0.05
        d = ImageDraw.Draw(img)
        put_outlet(img, 200, 1400, 220)
        ins = ease_out(clamp01((t - sp) / 0.6)) if t >= sp else 0.0
        squeeze = ease_out(clamp01((t - sq) / 0.3)) if t >= sq else 0.0
        if t >= td:
            xray(img, 580, 1100, 410, ins, 'clip', t, squeeze=squeeze, u_open=(t - td) / 0.3)
        a = P(img, PELEC, 1090, 2330, t, 'smile' if t < sq else 'proud', talk=talk_frame(t), arm_l=130 + 8 * math.sin(t * 6),
              arm_r=20, scale=0.86, look_dir=-1)


# 4  So if the outlet doesn't need them, why keep the holes?
class Q4(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'need') - 0.05, 'buzzer', 0.25), (ww(self, 'why') - 0.05, 'riser', 0.3),
                (ww(self, 'holes?') - 0.05, 'bloop', 0.4)]
    def shots(self):
        wy = ww(self, 'why') - 0.1
        return [(0.0, 1.0, 1.04, CX, 1300), (wy, 1.25, 1.32, 780, 1000)]
    def plate(self):
        return bedroom_plate()
    def dyn(self, img, t):
        nd = ww(self, 'need') - 0.05
        wy = ww(self, 'why') - 0.05
        ho = ww(self, 'holes?') - 0.05
        put_outlet(img, 220, 1500, 200)
        if t >= nd:
            red_x(img, 220, 1500, t, nd, 120)
        a = P(img, PGIRL, 700, 2330, t, 'think' if t < ho else 'shocked', talk=talk_frame(t), arm_l=20, arm_r=150,
              scale=0.92, look_dir=1)
        hs = plug_in_hand(img, (a['hand_r'][0], a['hand_r'][1] - 40), 0.62, rot=0)
        for k, (x, y) in enumerate(hs):
            ring_at(img, x, y, 44, t, ho + 0.06 * k)


def doc_page(img, cx, cy, w, h, t, t_opt, t_man):
    d = ImageDraw.Draw(img)
    x0, y0 = cx - w / 2, cy - h / 2
    d.rectangle([x0 + 14, y0 + 18, x0 + w + 14, y0 + h + 18], fill=(0, 0, 0, 60))
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(252, 252, 248), outline=(190, 190, 185), width=4)
    f = font(46)
    d.text((x0 + 40, y0 + 30), 'PLUG STANDARD', font=f, fill=(40, 50, 90))
    d.line([(x0 + 40, y0 + 100), (x0 + w - 40, y0 + 100)], fill=(40, 50, 90), width=5)
    for k in range(4):
        d.line([(x0 + 40, y0 + 140 + k * 34), (x0 + w - 40 - (k % 2) * 120, y0 + 140 + k * 34)], fill=(200, 200, 205), width=10)
    # blueprint of a blade with a dashed hole
    bx, by, bw, bh = cx - 70, y0 + 320, 140, 380
    d.rectangle([bx, by, bx + bw, by + bh], outline=(40, 90, 170), width=6)
    hx, hy, hr = cx, by + 100, 36
    for k in range(12):
        a0 = k * 30
        d.arc([hx - hr, hy - hr, hx + hr, hy + hr], a0, a0 + 18, fill=(40, 90, 170), width=6)
    d.line([(bx - 60, hy), (bx - 12, hy)], fill=(40, 90, 170), width=4)
    d.line([(bx + bw + 12, by), (bx + bw + 60, by)], fill=(40, 90, 170), width=4)
    d.line([(bx + bw + 36, by), (bx + bw + 36, by + bh)], fill=(40, 90, 170), width=4)
    for k in range(3):
        d.line([(x0 + 40, y0 + h - 160 + k * 34), (x0 + w - 40 - k * 80, y0 + h - 160 + k * 34)], fill=(200, 200, 205), width=10)
    if t >= t_opt:
        u = clamp01((t - t_opt) / 0.18)
        sc_ = 1.8 - 0.8 * ease_out(u)
        st = text_img('OPTIONAL', int(64 * sc_), fill=(220, 40, 50))
        bx_ = Image.new('RGBA', (st.width + 40, st.height + 30), (0, 0, 0, 0))
        ImageDraw.Draw(bx_).rounded_rectangle([4, 4, bx_.width - 4, bx_.height - 4], 12, outline=(220, 40, 50), width=int(8 * sc_))
        bx_.alpha_composite(st, (20, 12))
        bx_ = bx_.rotate(12, resample=Image.BICUBIC, expand=True)
        paste_at(img, bx_, int(hx + 40 - bx_.width / 2 + 120), int(hy - bx_.height / 2 - 20))
    if t >= t_man:
        u = ease_out(clamp01((t - t_man) / 0.4))
        yy = y0 + 140 + 3 * 34
        d.rectangle([x0 + 34, yy - 22, x0 + 34 + (w - 120) * u, yy + 22], fill=(255, 230, 80))
        ft = font(36)
        d.text((x0 + 44, yy - 24), 'FOR MANUFACTURING', font=ft, fill=(40, 40, 40))
    return hx, hy


# 5  The plug standard says they're optional, and they're for manufacturing.
class Q5(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'standard') - 0.05, 'rustle', 0.45), (ww(self, 'optional,') - 0.02, 'thud', 0.5),
                (ww(self, 'manufacturing.') - 0.05, 'scratch', 0.35)]
    def shots(self):
        op = ww(self, 'optional,') - 0.15
        mf = ww(self, 'manufacturing.') - 0.15
        return [(0.0, 1.0, 1.04, CX, 1250), (op, 1.12, 1.15, 600, 1150), (mf, 1.14, 1.18, 560, 1000)]
    def plate(self):
        return office_plate()
    def dyn(self, img, t):
        stn = ww(self, 'standard') - 0.05
        op = ww(self, 'optional,') - 0.05
        mf = ww(self, 'manufacturing.') - 0.05
        d = ImageDraw.Draw(img)
        # desk
        d.rectangle([0, 1820, PW, 1880], fill=(150, 105, 70))
        d.rectangle([0, 1880, PW, 1920], fill=(110, 75, 50))
        u = ease_out(clamp01((t - stn) / 0.3)) if t >= stn else 0
        yoff = 260 * (1 - u)
        doc_page(img, 560, 1150 + yoff, 700, 900, t, op, mf)
        P(img, PEXEC, 1110, 2380, t, 'think' if t < op else ('shocked' if t < mf else 'happy'), talk=talk_frame(t),
          arm_l=140 if t >= op else 30, arm_r=20, scale=0.82, look_dir=-1)


def mold_scene(img, t, pin_in, fill, open_, pin_out, cx=560):
    """Cutaway of a plug mold: two blades held still by a pin through their holes, plastic poured around them."""
    d = ImageDraw.Draw(img)
    s = 1.05
    gap = 230 * s
    blade_top = 900
    ph = 470 * s
    hole_y = 112 * s
    cav_top, cav_bot = blade_top + ph - 30 * s, blade_top + ph - 30 * s + 400 * s
    bw = 460 * s
    # machine housing + frame
    d.rectangle([cx - 490, 740, cx + 490, 1910], fill=(200, 206, 216), outline=(120, 126, 136), width=8)
    for k in range(14):
        d.line([(cx - 470, 830 + k * 75), (cx + 470, 830 + k * 75)], fill=(212, 218, 228), width=4)
    d.rectangle([cx - 470, 760, cx + 470, 800], fill=(90, 95, 105))
    d.rectangle([cx - 470, 1860, cx + 470, 1900], fill=(90, 95, 105))
    for sx in (-1, 1):
        d.rectangle([cx + sx * 450 - 20, 760, cx + sx * 450 + 20, 1900], fill=(110, 115, 125))
    # mold halves (cutaway steel), split apart when open
    o = 170 * ease_out(clamp01(open_))
    for sx in (-1, 1):
        x_in = cx + sx * (bw / 2 + 4) + sx * o
        x_out = cx + sx * 430
        xa, xb = min(x_in, x_out), max(x_in, x_out)
        d.rectangle([xa, cav_top - 60, xb, cav_bot + 50], fill=(150, 158, 170), outline=(80, 86, 96), width=6)
        for k in range(6):
            y = cav_top - 40 + k * 90
            d.line([(xa + 10, y), (xb - 10, y + 50)], fill=(170, 178, 190), width=6)
    # bottom of mold
    d.rectangle([cx - bw / 2 - 4 - o * 0, cav_bot, cx + bw / 2 + 4, cav_bot + 50], fill=(150, 158, 170), outline=(80, 86, 96), width=6)
    # cavity background
    if open_ <= 0:
        d.rectangle([cx - bw / 2, cav_top, cx + bw / 2, cav_bot], fill=(60, 64, 74))
    # pin (behind the blades so it shows through the holes)
    py = blade_top + hole_y + 4
    if pin_out < 1:
        x_end = cx - 480 + (gap + 520) * ease_out(clamp01(pin_in)) - 900 * ease_out(clamp01(pin_out))
        x_end = max(cx - 500, x_end)
        d.rectangle([cx - 520, py - 18, x_end, py + 18], fill=(70, 74, 84))
        d.rectangle([cx - 520, py - 10, x_end, py - 2], fill=(180, 186, 196))
        d.ellipse([x_end - 18, py - 18, x_end + 18, py + 18], fill=(90, 94, 104))
    # blades
    for xc, pw in ((cx - gap / 2, 72 * s), (cx + gap / 2, 92 * s)):
        sp = prong_sprite(pw, ph, 25 * s, hole_y)
        paste_at(img, sp, int(xc - sp.width / 2), int(blade_top))
    # plastic filling the cavity / finished body
    if fill > 0:
        if open_ > 0:
            # finished body
            bl, bd = _ss(bw + 20, 400 * s + 20)
            bd.rounded_rectangle([10 * SS, 10 * SS, (bw + 10) * SS, (400 * s + 10) * SS], int(80 * s * SS), fill=PL_WHITE, outline=dk(PL_WHITE, 0.75), width=6 * SS)
            bd.rounded_rectangle([40 * SS, 30 * SS, 110 * SS, (400 * s - 60) * SS], 30 * SS, fill=(255, 255, 255))
            paste_at(img, _down(bl), int(cx - bw / 2 - 10), int(cav_top - 10))
        else:
            lvl = cav_bot - (cav_bot - cav_top) * clamp01(fill)
            d.rectangle([cx - bw / 2, lvl, cx + bw / 2, cav_bot], fill=(240, 238, 228))
            for k in range(5):
                wx_ = cx - bw / 2 + k * bw / 5
                d.arc([wx_, lvl - 14, wx_ + bw / 5, lvl + 14], 180, 360, fill=(255, 255, 250), width=6)
    # nozzle pouring
    if 0 < fill < 1 and open_ <= 0:
        d.rectangle([cx + 170, 640, cx + 230, 820], fill=(90, 95, 105))
        d.polygon([(cx + 160, 820), (cx + 240, 820), (cx + 215, 860), (cx + 185, 860)], fill=(70, 74, 84))
        lvl = cav_bot - (cav_bot - cav_top) * clamp01(fill)
        d.rectangle([cx + 192, 860, cx + 208, lvl], fill=(240, 238, 228))
    return [(cx - gap / 2, py), (cx + gap / 2, py)]


# 6  At the factory, the holes can help hold the metal prongs perfectly still while the plastic part of the plug is molded around them.
class Q6(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'holes') - 0.05, 'whoosh' if False else 'swipe', 0.35), (ww(self, 'hold') - 0.02, 'tick', 0.5),
                (ww(self, 'still') - 0.03, 'thud', 0.4), (ww(self, 'plastic') - 0.05, 'sizzle', 0.35),
                (ww(self, 'molded') - 0.05, 'crack', 0.35), (ww(self, 'them.') - 0.05, 'bigpop', 0.4)]
    def shots(self):
        ho = ww(self, 'holes') - 0.15
        pl = ww(self, 'plastic') - 0.15
        md = ww(self, 'molded') - 0.15
        return [(0.0, 1.0, 1.03, CX, 1300), (ho, 1.15, 1.2, 560, 1080), (pl, 1.05, 1.09, 600, 1300), (md, 1.0, 1.04, CX, 1300)]
    def plate(self):
        return factory_plate()
    def dyn(self, img, t):
        ho = ww(self, 'holes') - 0.05
        st = ww(self, 'still') - 0.05
        pl = ww(self, 'plastic') - 0.05
        md = ww(self, 'molded') - 0.05
        th = ww(self, 'them.') - 0.05
        pin_in = clamp01((t - ho) / 0.6) if t >= ho else 0
        fill = clamp01((t - pl) / max(0.3, md - pl)) if t >= pl else 0
        open_ = clamp01((t - md - 0.3) / 0.35) if t >= md + 0.3 else 0
        pin_out = clamp01((t - th) / 0.4) if t >= th else 0
        hs = mold_scene(img, t, pin_in, fill, open_, pin_out)
        if ho <= t < pl:
            for k, (x, y) in enumerate(hs):
                ring_at(img, x, y, 60, t, ho + 0.1 * k, col=(255, 214, 60))
        if st <= t < pl:
            d = ImageDraw.Draw(img)
            for sx in (-1, 1):
                d.rounded_rectangle([560 + sx * 330 - 40, 1010, 560 + sx * 330 + 40, 1090], 12, fill=(70, 200, 110), outline=(30, 110, 60), width=6)
        if t >= th:
            sparkle(img, 300, 1300, 40, t)
            sparkle(img, 830, 1250, 30, t)
        P(img, PWORK, 1130, 2380, t, 'happy' if t < md else 'proud', talk=talk_frame(t), arm_l=140 + 10 * math.sin(t * 5), arm_r=20,
          scale=0.78, look_dir=-1)


# 7  And here's the sneaky part.
class Q7(Sc):
    punch = 0.12
    def events(self):
        return [(0.03, 'whoosh' if False else 'swipe', 0.35), (ww(self, 'sneaky') - 0.05, 'riser', 0.35), (ww(self, 'part.') - 0.02, 'bloop', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.2, 640, 1250)]
    def plate(self):
        return hallway_plate()
    def dyn(self, img, t):
        sn = ww(self, 'sneaky') - 0.05
        a = P(img, PBOY, 600, 1950, t, 'smile' if t < sn else 'wink', talk=talk_frame(t), arm_l=20, arm_r=150, scale=1.05, look_dir=0.5)
        plug_in_hand(img, (a['hand_r'][0], a['hand_r'][1] - 30), 0.5, rot=0)
        if t >= sn:
            sparkle(img, a['head'][0] - 260, a['head'][1] - 200, 40, t)
            sparkle(img, a['head'][0] + 280, a['head'][1] - 120, 30, t)


# 8  Makers can loop a tiny plastic tie with a warning tag through them, and as long as it's there, the plug can't go into the wall.
class Q8(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'loop') - 0.05, 'tape', 0.45), (ww(self, 'tie') - 0.02, 'tick', 0.5),
                (ww(self, 'tag') - 0.05, 'pop', 0.35), (ww(self, 'long') - 0.1, 'swipe', 0.3),
                (ww(self, "can't") - 0.05, 'thud', 0.45), (ww(self, 'wall.') - 0.05, 'buzzer', 0.35), (ww(self, 'wall.') + 0.25, 'thud', 0.35)]
    def shots(self):
        lg = ww(self, 'long') - 0.15
        return [(0.0, 1.45, 1.5, 760, 1720), (lg, 1.0, 1.04, CX, 1450)]
    def plate(self):
        return basement_plate()
    def dyn(self, img, t):
        lp = ww(self, 'loop') - 0.05
        tg = ww(self, 'tag') - 0.05
        lg = ww(self, 'long') - 0.1
        pl = ww(self, 'plug') - 0.05
        ct = ww(self, "can't") - 0.05
        washer(img, 760, 1100, 440, 580, t)
        put_outlet(img, 200, 1500, 170)
        # attempt to plug in: push toward the outlet, bounce back off the tie
        push = 0.0
        if t >= pl:
            q = t - pl
            push = ease_in_out(clamp01(q / 0.35))
            if t >= ct:
                q2 = t - ct
                push = max(0.55, 1 - 0.45 * clamp01(q2 / 0.15)) if q2 < 0.6 else 0.55 + 0.1 * math.sin(q2 * 20) * math.exp(-q2 * 4)
                push = min(push, 1.0)
        bx = 760 - 430 * push
        a = P(img, PBOY, 1060, 2330, t, 'smile' if t < pl else ('nervous' if t >= ct else 'happy'), talk=False,
              arm_l=70 + 25 * push, arm_r=20, scale=0.86, look_dir=-1)
        hand = (min(a['hand_l'][0], bx + 200), a['hand_l'][1])
        hand = (bx + 200, a['hand_l'][1])
        hs = plug_in_hand(img, hand, 0.45)
        u = clamp01((t - lp) / max(0.3, tg - lp)) if t >= lp else 0
        zip_tie(img, hs[0], hs[1], u, t, t_tag=tg)
        if t >= ct + 0.1:
            sweat(img, a['head'][0] + 90, a['head'][1] - 150, t, ct)
            red_x(img, 300, 1500, t, ct + 0.15, 90)


# 9  So the holes are for the makers, not the outlet. That's why plug prongs have little holes in them.
class Q9(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'makers,') - 0.05, 'chime', 0.4), (ww(self, 'outlet.') - 0.05, 'buzzer', 0.25),
                (ww(self, "That's") - 0.08, 'swipe', 0.35), (ww(self, 'holes', 'nth') if False else ww(self, 'little') - 0.05, 'pop', 0.35),
                (ww(self, 'them.') - 0.03, 'bigpop', 0.35)]
    def shots(self):
        ts = ww(self, "That's") - 0.08
        return [(0.0, 1.0, 1.04, CX, 1300), (ts, 1.0, 1.12, 600, 1200)]
    def plate(self):
        return bedroom_plate()
    def dyn(self, img, t):
        mk = ww(self, 'makers,') - 0.05
        ou = ww(self, 'outlet.') - 0.05
        ts = ww(self, "That's") - 0.08
        lt_ = ww(self, 'little') - 0.05
        if t < ts:
            put_outlet(img, 1120, 1480, 200)
            hs = put_plug(img, 0.95, 620, 820, PL_WHITE, 0, 900)
            for k, (x, y) in enumerate(hs):
                ring_at(img, x, y, 55, t, 0.1 + 0.08 * k, col=(255, 214, 60))
            P(img, PWORK, 200, 2330, t, 'happy' if t < mk else 'proud', talk=talk_frame(t), arm_l=20, arm_r=150 if t >= mk else 30,
              scale=0.8, look_dir=1)
            check(img, 620, 690, t, mk, 80)
            if t >= ou:
                red_x(img, 1120, 1480, t, ou, 110)
        else:
            hs = hero_plug(img, t)
            for k, (x, y) in enumerate(hs):
                ring_at(img, x, y, 70, t, lt_ + 0.08 * k)
            P(img, PGIRL, 1090, 2330, t, 'happy', talk=talk_frame(t), arm_l=120 + 8 * math.sin(t * 7), arm_r=160, scale=0.9, look_dir=-1)


SCENES = [Q0, Q1, Q2, Q3, Q4, Q5, Q6, Q7, Q8, Q9]


# ======================================================================================
# Why Bathroom Stall Doors Don't Reach the Floor (2026-12-10) - generic public restroom, no logos
# ======================================================================================
INK = (40, 30, 35)
ST_COL = (78, 158, 170)       # powder-coated partition
ST_EDGE = (52, 112, 122)
ST_HI = (128, 196, 204)
CHROME = (205, 210, 218)
CHROME_D = (120, 126, 138)
BGIRL = dict(PRESETS['girl'], top=(240, 110, 150), bottom=(70, 100, 180), hair_color=(80, 45, 28))
BFRIEND = dict(PRESETS['girl'], skin='brown', hair='curly', hair_color=(30, 20, 15), top=(250, 190, 60), bottom=(60, 70, 120))
BJAN = dict(PRESETS['worker'], skin='medium', hat='cap', hat_color=(60, 90, 150), top=(90, 120, 160), bottom=(50, 60, 80))
BBOY = dict(PRESETS['boy'], skin='tan', hat='cap', hat_color=(60, 170, 120), top=(240, 150, 50))
BINSP = dict(PRESETS['scientist'], skin='tan', hair='side', hair_color=(60, 40, 30), coat=False, top=(70, 90, 140), tie=(220, 170, 50))
BBUILD = dict(PRESETS['worker'], skin='light', hair_color=(150, 90, 40), top=(240, 150, 50), hat_color=(250, 200, 40))
BWOMAN = dict(PRESETS['woman'], top=(60, 160, 130))

HZ = 1880       # back-wall / floor line seen through the gaps
FRONT = 2040    # where the stall fronts meet the floor


def rest_wall(d, y1, base=(236, 232, 222), grout=(205, 198, 186), tw=108, th=108, accent_row=True):
    d.rectangle([0, 0, PW, y1], fill=base)
    for y in range(0, y1, th):
        for x in range(0, PW, tw):
            d.rectangle([x + 3, y + 3, x + tw - 3, y + th - 3], fill=lt(base, 0.25), outline=grout, width=3)
    if accent_row:
        ya = y1 - th * 3
        for x in range(0, PW, tw):
            d.rectangle([x + 3, ya + 3, x + tw - 3, ya + th - 3], fill=(120, 190, 200), outline=grout, width=3)


def rest_floor(d, y0, y1, cx=CX, a=(225, 225, 230), b=(160, 165, 178)):
    """Checkerboard floor in perspective from y0 (far) to y1 (near)."""
    rows = 9
    for r in range(rows):
        q0, q1 = r / rows, (r + 1) / rows
        ya = y0 + (y1 - y0) * q0 ** 1.6
        yb = y0 + (y1 - y0) * q1 ** 1.6
        for k in range(-14, 15):
            def X(q, kk):
                sc = 0.35 + 1.65 * q
                return cx + kk * 150 * sc
            pts = [(X(q0 ** 1.6, k), ya), (X(q0 ** 1.6, k + 1), ya), (X(q1 ** 1.6, k + 1), yb), (X(q1 ** 1.6, k), yb)]
            d.polygon(pts, fill=a if (k + r) % 2 == 0 else b)


def ceiling_glow(im, xs, y=0):
    for x in xs:
        g = Image.new('RGBA', (700, 500), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([50, -200, 650, 300], fill=(255, 250, 225, 90))
        g = g.filter(ImageFilter.GaussianBlur(60))
        im.alpha_composite(g, (int(x - 350), y))
        ImageDraw.Draw(im).rounded_rectangle([x - 180, y, x + 180, y + 26], 10, fill=(255, 252, 235), outline=(200, 200, 190), width=3)


@cached
def restroom_plate(variant=0):
    """Front view of a row of stalls: tiled back wall, floor, light fixtures. Doors are drawn in dyn."""
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    wall = [(236, 232, 222), (226, 236, 240), (240, 230, 236)][variant % 3]
    rest_wall(d, HZ, wall)
    rest_floor(d, HZ, PH, a=(228, 228, 232), b=[(150, 160, 175), (140, 175, 180), (175, 150, 165)][variant % 3])
    # baseboard
    d.rectangle([0, HZ - 26, PW, HZ], fill=dk(wall, 0.7))
    ceiling_glow(im, [300, 1000])
    return finish_plate(im, 0.42, 31 + variant)


def door_panel(w, h, col=ST_COL, latch='free', seed=0):
    im, d = _ss(w, h)
    s = SS
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], 14 * s, fill=dk(col, 0.72))
    d.rounded_rectangle([5 * s, 5 * s, (w - 5) * s, (h - 5) * s], 12 * s, fill=col)
    # soft vertical sheen
    d.rectangle([w * 0.12 * s, 14 * s, w * 0.2 * s, (h - 14) * s], fill=lt(col, 0.18))
    d.rectangle([w * 0.82 * s, 14 * s, w * 0.86 * s, (h - 14) * s], fill=dk(col, 0.9))
    # coat hook bump + latch with indicator
    lx, ly = (w - 90) * s, h * 0.47 * s
    d.rounded_rectangle([lx - 46 * s, ly - 60 * s, lx + 46 * s, ly + 60 * s], 12 * s, fill=CHROME, outline=CHROME_D, width=3 * s)
    ic = (220, 60, 60) if latch == 'busy' else (70, 180, 90)
    d.rounded_rectangle([lx - 30 * s, ly - 40 * s, lx + 30 * s, ly - 8 * s], 6 * s, fill=ic)
    d.ellipse([lx - 14 * s, ly + 10 * s, lx + 14 * s, ly + 38 * s], fill=CHROME_D)
    # hinges
    for hy in (0.12, 0.85):
        d.rounded_rectangle([0, h * hy * s, 22 * s, (h * hy + 70) * s], 6 * s, fill=CHROME, outline=CHROME_D, width=2 * s)
    return _down(im)


def pilaster(img, x, w, top, bot, col=ST_COL):
    d = ImageDraw.Draw(img)
    d.rectangle([x - w / 2, top, x + w / 2, bot - 70], fill=dk(col, 0.86), outline=dk(col, 0.6), width=4)
    d.rectangle([x - w / 2 + 6, top, x - w / 2 + 16, bot - 70], fill=lt(col, 0.2))
    # chrome shoe at the floor
    d.rounded_rectangle([x - w / 2 - 6, bot - 80, x + w / 2 + 6, bot], 6, fill=CHROME, outline=CHROME_D, width=3)
    d.line([(x - w / 2, bot - 40), (x + w / 2, bot - 40)], fill=lt(CHROME, 0.5), width=4)


def door_shadow(img, x0, x1, ybot, a=0.32):
    sh = Image.new('RGBA', (int(x1 - x0 + 160), 160), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([80, 50, sh.width - 80, 110], fill=(0, 0, 0, int(255 * a)))
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    paste_at(img, sh, int(x0 - 80), int(ybot - 20))


def gap_shade(img, xa, xb, y0, y1, a=150):
    h = int(y1 - y0)
    if h <= 0:
        return
    g = np.zeros((h, int(xb - xa), 4), np.uint8)
    g[..., 3] = (a * (1 - 0.55 * np.linspace(0, 1, h)) ** 1.0).astype(np.uint8)[:, None]
    img.alpha_composite(Image.fromarray(g, 'RGBA'), (int(xa), int(y0)))


def stall_row(img, x0, pitch, n, top, dbot, floor, latch=None, swing=None, col=ST_COL, pw=70, before=None):
    """Front view of n stalls starting at x0 (left pilaster centre). Door bottom at dbot, pilasters reach floor."""
    latch = latch or {}
    d = ImageDraw.Draw(img)
    for k in range(n):
        gap_shade(img, max(0, x0 + k * pitch), min(PW, x0 + (k + 1) * pitch), dbot - 40, floor - 60)
    if before:
        before(img)
    # top rail
    d.rectangle([x0 - pw, top - 36, x0 + pitch * n + pw, top - 12], fill=CHROME, outline=CHROME_D, width=3)
    for k in range(n):
        xa = x0 + k * pitch + pw / 2
        xb = x0 + (k + 1) * pitch - pw / 2
        door_shadow(img, xa, xb, floor - 30)
        dp = door_panel(int(xb - xa - 8), int(dbot - top), col, latch.get(k, 'free'))
        sw = (swing or {}).get(k, 0.0)
        if sw:
            dp = dp.resize((max(4, int(dp.width * (1 - 0.75 * sw))), dp.height), Image.BILINEAR)
        paste_at(img, dp, int(xa + 4), int(top))
    for k in range(n + 1):
        pilaster(img, x0 + k * pitch, pw, top - 12, floor, col)


def sneakers(img, cx, y, col=(240, 90, 120), s=1.0, tap=0.0):
    d = ImageDraw.Draw(img)
    for k, dx in enumerate((-70 * s, 70 * s)):
        lift = tap if k == 1 else 0
        x = cx + dx
        d.ellipse([x - 70 * s, y - 20 * s - lift, x + 70 * s, y + 18 * s - lift], fill=(250, 250, 250))
        d.rounded_rectangle([x - 62 * s, y - 70 * s - lift, x + 52 * s, y - 6 * s - lift], 30 * s, fill=col)
        d.rectangle([x - 40 * s, y - 92 * s - lift, x + 10 * s, y - 60 * s - lift], fill=(70, 90, 150))
        d.line([(x - 30 * s, y - 50 * s - lift), (x + 20 * s, y - 50 * s - lift)], fill=(255, 255, 255), width=int(6 * s))


def toilet_base(img, cx, floor):
    d = ImageDraw.Draw(img)
    d.polygon([(cx - 70, floor - 150), (cx + 70, floor - 150), (cx + 45, floor), (cx - 45, floor)], fill=(225, 226, 232), outline=(150, 155, 165))
    d.ellipse([cx - 60, floor - 14, cx + 60, floor + 10], fill=(200, 202, 210))


def hero_stall(img, t, latch='free', feet=False, tap=0.0, before=None):
    """One huge stall door centred, neighbours cut off at the edges. Returns gap centre."""
    top, dbot = 600, 1700
    floor_y = 2080
    pitch = 860
    x0 = CX - pitch / 2
    def inside(im):
        toilet_base(im, CX + 40, 1880)
        if feet:
            sneakers(im, CX - 20, 1960, tap=tap)
        if before:
            before(im)
    stall_row(img, x0 - pitch, pitch, 3, top, dbot, floor_y, latch={1: latch}, pw=90, before=inside)
    return CX, (dbot + floor_y) / 2


def mop(img, hand, ang, L=620, t=0.0):
    hx, hy = hand
    a = math.radians(ang)
    ex, ey = hx + math.sin(a) * L, hy + math.cos(a) * L
    d = ImageDraw.Draw(img)
    d.line([(hx - math.sin(a) * 120, hy - math.cos(a) * 120), (ex, ey)], fill=(200, 150, 80), width=18)
    for k in range(-6, 7):
        wig = 8 * math.sin(t * 14 + k)
        d.line([(ex, ey), (ex + k * 16 + wig, ey + 70)], fill=(235, 235, 225), width=14)
    return ex, ey + 60


def bucket(img, cx, floor):
    d = ImageDraw.Draw(img)
    floor_shadow(img, cx, floor, 220, 0.3)
    d.polygon([(cx - 110, floor - 210), (cx + 110, floor - 210), (cx + 90, floor), (cx - 90, floor)], fill=(250, 200, 40), outline=(180, 140, 20))
    d.ellipse([cx - 110, floor - 230, cx + 110, floor - 190], fill=(130, 190, 230), outline=(180, 140, 20), width=5)
    d.arc([cx - 90, floor - 320, cx + 90, floor - 150], 200, 340, fill=(90, 90, 100), width=8)
    for k in range(4):
        d.ellipse([cx - 150 + k * 18, floor + 10, cx - 120 + k * 18, floor + 30], fill=(40, 40, 40, 255))


def wet_sign(img, cx, floor, t=0.0):
    d = ImageDraw.Draw(img)
    floor_shadow(img, cx, floor, 200, 0.25)
    d.polygon([(cx - 110, floor), (cx - 30, floor - 330), (cx + 30, floor - 330), (cx + 110, floor)], fill=(255, 210, 40), outline=(160, 120, 10))
    d.polygon([(cx - 40, floor - 210), (cx, floor - 280), (cx + 40, floor - 210)], fill=(30, 30, 30))
    d.text((cx - 6, floor - 262), '!', font=font(56), fill=(255, 210, 40))


def water_spray(img, x0, y0, x1, y1, t, t0, dur=99):
    if t < t0 or t > t0 + dur:
        return
    d = ImageDraw.Draw(img)
    pud = Image.new('RGBA', (800, 140), (0, 0, 0, 0))
    ImageDraw.Draw(pud).ellipse([20, 20, 780, 120], fill=(185, 225, 250, int(150 * clamp01((t - t0) / 0.6))))
    img.alpha_composite(pud.filter(ImageFilter.GaussianBlur(6)), (int(x1 - 400), int(y1 - 50)))
    for k in range(40):
        ph = ((k * 0.37 + (t - t0) * 2.2) % 1)
        q = ph
        x = x0 + (x1 - x0) * q + 30 * math.sin(k * 3.1)
        y = y0 + (y1 - y0) * q - 180 * math.sin(math.pi * q) + 20 * math.cos(k * 2.3)
        r = 14 + 8 * ((k * 5) % 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(170, 215, 245))
    for k in range(5):
        u = ((t - t0) * 0.8 + k * 0.2) % 1
        x = x1 - 300 + 600 * k / 4
        d.ellipse([x - 120 * u, y1 + 20 - 20 * u, x + 120 * u, y1 + 20 + 20 * u], outline=(190, 225, 250), width=5)


def air_wisp(img, pts, t, col=(120, 200, 255), w=16, speed=1.0, n=3, alpha=255):
    """Animated dashes running along a polyline."""
    d = ImageDraw.Draw(img)
    seg = []
    for i in range(len(pts) - 1):
        seg.append((pts[i], pts[i + 1], math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])))
    L = sum(s[2] for s in seg)
    def at(q):
        dist = q * L
        for a, b, l in seg:
            if dist <= l:
                u = dist / max(1, l)
                return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            dist -= l
        return pts[-1]
    for k in range(n):
        q0 = ((t * 0.45 * speed) + k / n) % 1
        ps = [at(min(1, q0 + j * 0.012)) for j in range(14)]
        d.line(ps, fill=col + (alpha,) if len(col) == 3 else col, width=w, joint='curve')
        if q0 + 0.17 < 1:
            x, y = ps[-1]
            x2, y2 = ps[-3]
            ang = math.atan2(y - y2, x - x2)
            d.polygon([(x + 22 * math.cos(ang), y + 22 * math.sin(ang)), (x - 18 * math.cos(ang - 1.2), y - 18 * math.sin(ang - 1.2)),
                       (x - 18 * math.cos(ang + 1.2), y - 18 * math.sin(ang + 1.2))], fill=col)


def stink(img, cx, cy, t, s=1.0, col=(150, 200, 90), a=1.0):
    if a <= 0:
        return
    d = ImageDraw.Draw(img)
    for k in range(3):
        pts = []
        for j in range(12):
            q = j / 11
            pts.append((cx + (k - 1) * 70 * s + 22 * s * math.sin(q * 8 + t * 5 + k), cy - q * 220 * s))
        d.line(pts, fill=col + (int(255 * a),), width=int(14 * s), joint='curve')


def side_stall(img, x0, x1, top, floor, gap, col=ST_COL, door_open=0.0):
    """Side cutaway of one stall: back wall, toilet, front partition with gap underneath (gap px)."""
    d = ImageDraw.Draw(img)
    # stall interior box (cutaway)
    d.rectangle([x0, top, x1, floor - gap], fill=dk(col, 0.95), outline=dk(col, 0.6), width=6)
    d.rectangle([x0 + 18, top + 18, x1 - 18, floor - gap - 18], fill=lt(col, 0.55))
    # toilet (simple generic shape) at the back
    tx = x0 + 120
    d.rounded_rectangle([x0 + 30, floor - 430, x0 + 110, floor - 230], 14, fill=(250, 250, 252), outline=(170, 175, 185), width=4)
    d.rounded_rectangle([tx - 20, floor - 250, tx + 170, floor - 190], 26, fill=(250, 250, 252), outline=(170, 175, 185), width=4)
    d.polygon([(tx + 10, floor - 190), (tx + 120, floor - 190), (tx + 80, floor), (tx + 30, floor)], fill=(240, 240, 244), outline=(170, 175, 185))
    # legs/shoes of partition
    for x in (x0, x1):
        d.rounded_rectangle([x - 16, floor - gap - 4, x + 16, floor], 6, fill=CHROME, outline=CHROME_D, width=3)


# ---------------------------------------------------------------- scenes
# 0  Why do bathroom stall doors stop so far above the floor?
class R0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (ww(self, 'stall') - 0.05, 'pop', 0.35), (ww(self, 'stop') - 0.05, 'ding', 0.4),
                (ww(self, 'floor?') - 0.03, 'bloop', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.1, 560, 1300), (ww(self, 'above') - 0.1, 1.18, 1.26, 600, 1600)]
    def plate(self):
        return restroom_plate(0)
    def dyn(self, img, t):
        sp = ww(self, 'stop') - 0.05
        gx, gy = hero_stall(img, t)
        ering(img, gx - 40, gy, 380, 150, t, -0.4, col=(240, 40, 50), width=16)
        if t >= sp:
            arrow(img, gx - 360, gy - 360, gx - 150, gy - 120, t, sp, col=(255, 214, 60), w=26)
        P(img, BGIRL, 1080, 2330, t, 'think' if t < sp else 'shocked', talk=talk_frame(t) if t > 0.05 else False,
          arm_l=125 + 8 * math.sin(t * 7), arm_r=20 if t < sp else 160, scale=0.92, look_dir=-1)


def warehouse_doors_plate():
    im = warehouse_plate()
    return im


@cached
def partition_shop_plate():
    """Partition factory floor: corrugated wall, high windows, racks of coloured panels, concrete floor."""
    im = Image.new('RGBA', (PW, PH), (175, 182, 190))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 36):
        d.rectangle([x, 0, x + 18, 1500], fill=(160, 168, 178))
    for k in range(3):
        x = 80 + k * 420
        d.rectangle([x, 120, x + 330, 380], fill=(170, 215, 240), outline=(90, 96, 108), width=12)
        d.line([(x + 165, 120), (x + 165, 380)], fill=(90, 96, 108), width=8)
    ceiling_glow(im, [300, 1000], 0)
    # racks with panels standing on edge
    cols = [ST_COL, (230, 150, 170), (120, 140, 200), (240, 200, 90), (150, 190, 120)]
    for r, (x0, x1) in enumerate(((40, 600), (700, 1260))):
        d.rectangle([x0, 560, x1, 1460], fill=(120, 126, 138))
        for k in range(14):
            x = x0 + 20 + k * 38
            if x + 30 > x1:
                break
            c = cols[(k + r * 2) % 5]
            d.rectangle([x, 620 + (k % 3) * 10, x + 30, 1440], fill=c, outline=dk(c, 0.6), width=3)
        d.rectangle([x0 - 10, 540, x1 + 10, 575], fill=(240, 140, 40))
        d.rectangle([x0 - 10, 1440, x1 + 10, 1475], fill=(240, 140, 40))
    d.rectangle([0, 1500, PW, PH], fill=(150, 152, 156))
    for y in (1700, 2000):
        d.line([(0, y), (PW, y)], fill=(130, 132, 136), width=4)
    d.line([(0, 1560), (PW, 1560)], fill=(250, 210, 50), width=14)
    return finish_plate(im, 0.4, 83)


# 1  It's not because they ran out of door.
class R1(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'ran') - 0.05, 'rattle', 0.35), (ww(self, 'door.') - 0.02, 'buzzer', 0.3)]
    def shots(self):
        return [(0.0, 1.0, 1.07, CX, 1350)]
    def plate(self):
        return partition_shop_plate()
    def dyn(self, img, t):
        rn = ww(self, 'ran') - 0.05
        dr = ww(self, 'door.') - 0.05
        # stack of spare stall doors leaning on the wall
        for k in range(6):
            dp = door_panel(330, 900, [ST_COL, (230, 150, 170), (120, 140, 200)][k % 3])
            dp = dp.rotate(4 - k * 1.2, resample=Image.BICUBIC, expand=True)
            paste_at(img, dp, 90 + k * 34, 1200 - k * 8)
        floor_shadow(img, 300, 2140, 420, 0.35)
        sq = ease_out(clamp01((t - rn) / 0.4)) if t >= rn else 0
        a = P(img, BBUILD, 930, 2330, t, 'smile' if t < rn else ('happy' if t < dr else 'wink'), talk=talk_frame(t),
              arm_l=95 + 70 * sq + 6 * math.sin(t * 8), arm_r=95 + 70 * sq - 6 * math.sin(t * 8), scale=0.9, look_dir=-1)
        if t >= dr:
            red_x(img, 330, 1650, t, dr, 230)


# 2  First, cleaning. A janitor can mop or hose the whole floor at once.
class R2(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'cleaning.') - 0.05, 'ding', 0.35), (ww(self, 'mop') - 0.05, 'swipe', 0.45),
                (ww(self, 'hose') - 0.05, 'sizzle', 0.4), (ww(self, 'once.') - 0.03, 'chime', 0.35)]
    def shots(self):
        hs = ww(self, 'hose') - 0.12
        return [(0.0, 1.0, 1.05, CX, 1350), (hs, 1.12, 1.18, 600, 1600)]
    def plate(self):
        return restroom_plate(1)
    def dyn(self, img, t):
        mp = ww(self, 'mop') - 0.05
        hs = ww(self, 'hose') - 0.05
        stall_row(img, -40, 520, 3, 640, 1650, 2010, pw=70)
        wet_sign(img, 160, 2250)
        if t < hs:
            u = (t - mp) if t >= mp else 0
            sw = 22 * math.sin(u * 5.5)
            a = P(img, BJAN, 820 + 120 * math.sin(u * 2.0), 2330, t, 'happy', talk=talk_frame(t), arm_l=150 + sw * 0.4, arm_r=120 + sw * 0.4,
                  scale=0.88, look_dir=-1)
            hx = (a['hand_l'][0] + a['hand_r'][0]) / 2
            hy = (a['hand_l'][1] + a['hand_r'][1]) / 2
            # mop head reaches far under the doors
            ex, ey = mop(img, (hx, hy), -58 + sw, 640, t)
            bucket(img, 1150, 2260)
        else:
            a = P(img, BJAN, 1000, 2330, t, 'proud', talk=talk_frame(t), arm_l=120, arm_r=20, scale=0.88, look_dir=-1)
            d = ImageDraw.Draw(img)
            hx, hy = a['hand_l']
            d.line([(hx, hy), (hx + 120, hy + 400), (1296, 2200)], fill=(60, 140, 80), width=22, joint='curve')
            d.rounded_rectangle([hx - 50, hy - 25, hx + 20, hy + 25], 10, fill=(200, 60, 60))
            water_spray(img, hx - 50, hy, 560, 1990, t, hs)
        # shine on the floor under the doors after cleaning
        if t >= ww(self, 'whole') - 0.05:
            for k, x in enumerate((180, 520, 860)):
                sparkle(img, x, 1930, 34, t + k * 0.3)


# 3  Second, air. Fresh air flows in under the door, so smells don't get trapped.
class R3(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'air.') - 0.05, 'wind', 0.45), (ww(self, 'flows') - 0.05, 'wind', 0.35),
                (ww(self, 'smells') - 0.05, 'bloop', 0.35), (ww(self, 'trapped.') - 0.03, 'ding', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1300)]
    def plate(self):
        return restroom_plate(2)
    def dyn(self, img, t):
        ar = ww(self, 'air.') - 0.05
        fl = ww(self, 'flows') - 0.05
        sm = ww(self, 'smells') - 0.05
        gx, gy = hero_stall(img, t)
        a_st = 1.0 - clamp01((t - sm - 0.3) / 0.9) if t >= sm else 1.0
        stink(img, 560, 560, t, 1.1, a=a_st)
        # fresh air: in along the floor, under the door, up and out over the top
        if t >= ar:
            sp = 1.3 if t >= fl else 0.7
            for k in range(3):
                air_wisp(img, [(-40, 2230 - k * 50), (250, 2000 - k * 35), (520, 1860 - k * 25)], t + k * 0.33, speed=sp, w=24)
            if t >= fl:
                for k in range(2):
                    air_wisp(img, [(420 + k * 200, 640), (440 + k * 200, 420), (520 + k * 200, 200)], t + k * 0.5, col=(150, 215, 255), speed=1.0, n=2, w=20)
        if t >= sm + 0.7:
            check(img, 900, 900, t, sm + 0.7, 80)
        P(img, BBOY, 1090, 2330, t, 'nervous' if t < ar else ('smile' if t < sm else 'happy'), talk=talk_frame(t),
          arm_l=150 + 10 * math.sin(t * 6), arm_r=20, scale=0.85, look_dir=-1)


# 4  Plus, you can spot feet and know a stall is taken, no knocking.
class R4(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'feet') - 0.05, 'pop', 0.45), (ww(self, 'taken,') - 0.05, 'buzzer', 0.25),
                (ww(self, 'knocking.') - 0.05, 'tick', 0.5)]
    def shots(self):
        ft = ww(self, 'feet') - 0.12
        return [(0.0, 1.0, 1.04, CX, 1350), (ft, 1.15, 1.2, 520, 1600)]
    def plate(self):
        return restroom_plate(0)
    def dyn(self, img, t):
        ft = ww(self, 'feet') - 0.05
        tk = ww(self, 'taken,') - 0.05
        stall_row(img, -60, 560, 3, 640, 1650, 2010, latch={0: 'busy'}, pw=70,
                  before=lambda im: sneakers(im, 230, 1915, col=(90, 170, 240), s=0.85, tap=12 * max(0, math.sin(t * 9))))
        if t >= ft:
            ering(img, 230, 1880, 210, 110, t, ft, col=(255, 200, 40))
        walk = ease_in_out(clamp01(t / 0.9))
        P(img, BFRIEND, 1300 - 260 * walk, 2330, t, 'smile' if t < tk else 'proud', talk=talk_frame(t),
          arm_l=20 if t < tk else 120, arm_r=20, scale=0.88, look_dir=-1)
        if t >= tk:
            check_mark(img, 790, 1250, t, tk + 0.25, 90)


# 5  Here's the twist. If someone inside ever needs help, people outside can notice fast.
class R5(Sc):
    def events(self):
        return [(0.03, 'riser', 0.3), (ww(self, 'twist.') - 0.05, 'bigpop', 0.4), (ww(self, 'help,') - 0.05, 'rattle', 0.35),
                (ww(self, 'notice') - 0.05, 'ding', 0.4), (ww(self, 'fast.') - 0.05, 'swipe', 0.4)]
    def shots(self):
        hp = ww(self, 'help,') - 0.12
        return [(0.0, 1.06, 1.1, CX, 1350), (hp, 1.0, 1.06, CX, 1350)]
    def plate(self):
        return restroom_plate(1)
    def dyn(self, img, t):
        tw = ww(self, 'twist.') - 0.05
        hp = ww(self, 'help,') - 0.05
        nt = ww(self, 'notice') - 0.05
        fs = ww(self, 'fast.') - 0.05
        gx, gy = hero_stall(img, t, latch='busy')
        d = ImageDraw.Draw(img)
        if t >= hp:
            # a waving hand under the gap
            u = ease_out(clamp01((t - hp) / 0.3))
            wav = 14 * math.sin(t * 12)
            hx, hy = gx - 160 + wav, 2010 - 90 * u
            d.rounded_rectangle([hx - 60, hy - 30, hx + 60, hy + 90], 34, fill=(226, 170, 125), outline=INK, width=5)
            for k in range(4):
                d.rounded_rectangle([hx - 58 + k * 31, hy - 95, hx - 34 + k * 31, hy - 10], 12, fill=(226, 170, 125), outline=INK, width=4)
            d.rounded_rectangle([hx + 50, hy - 10, hx + 95, hy + 20], 12, fill=(226, 170, 125), outline=INK, width=4)
            if t >= hp + 0.15:
                ering(img, hx, hy, 190, 150, t, hp + 0.15, col=(255, 200, 40))
        run = ease_in_out(clamp01((t - nt) / 0.6)) if t >= nt else 0
        P(img, BWOMAN, 1150 - 250 * run, 2330, t, 'think' if t < hp else ('shocked' if t < fs else 'proud'),
          talk=talk_frame(t), arm_l=150 if t >= nt else 20, arm_r=20 if t < hp else 140, scale=0.9, look_dir=-1)


# 6  And short doors are cheaper. One standard size fits almost anywhere.
def coin_stack(img, cx, base, n, t, t0):
    d = ImageDraw.Draw(img)
    for k in range(n):
        tk = t0 + k * 0.05
        if t < tk:
            break
        y = base - k * 30
        d.ellipse([cx - 70, y - 20, cx + 70, y + 20], fill=(250, 200, 60), outline=(170, 120, 20), width=4)


class R6(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'cheaper.') - 0.05, 'cash', 0.45), (ww(self, 'standard') - 0.05, 'pop', 0.4),
                (ww(self, 'fits') - 0.05, 'tick', 0.45), (ww(self, 'anywhere.') - 0.05, 'chime', 0.4)]
    def shots(self):
        st = ww(self, 'standard') - 0.12
        return [(0.0, 1.0, 1.05, CX, 1300), (st, 1.0, 1.05, CX, 1300)]
    def plate(self):
        return partition_shop_plate()
    def dyn(self, img, t):
        ch = ww(self, 'cheaper.') - 0.05
        st = ww(self, 'standard') - 0.05
        ft = ww(self, 'fits') - 0.05
        d = ImageDraw.Draw(img)
        if t < st:
            # tall custom full-height door vs short standard door, with coin stacks
            floor_shadow(img, 330, 2150, 400, 0.3)
            paste_at(img, door_panel(360, 1350, (200, 120, 150)), 150, 790)
            floor_shadow(img, 830, 2150, 400, 0.3)
            paste_at(img, door_panel(360, 1000, ST_COL), 650, 840)
            if t >= ch:
                coin_stack(img, 330, 760, 12, t, ch)
                coin_stack(img, 830, 810, 3, t, ch)
                check_mark(img, 1060, 700, t, ch + 0.5, 80)
        else:
            # the same panel drops into three different bathrooms
            for k, (x, c) in enumerate(((220, (240, 230, 236)), (650, (226, 236, 240)), (1080, (236, 232, 222)))):
                d.rounded_rectangle([x - 190, 820, x + 190, 1400], 20, fill=c, outline=(120, 110, 100), width=8)
                rest_floor(d, 1320, 1400, x, (228, 228, 232), (150, 160, 175)) if False else None
                d.rectangle([x - 182, 1320, x + 182, 1392], fill=(170, 175, 188))
                u = ease_out(clamp01((t - st - k * 0.25) / 0.35))
                dp = door_panel(220, 380, ST_COL)
                paste_at(img, dp, int(x - 110), int(560 + 300 * u))
                if t >= ft + k * 0.2:
                    check_mark(img, x + 140, 800, t, ft + k * 0.2, 54)
            P(img, BINSP, 650, 2330, t, 'proud', talk=talk_frame(t), arm_l=130 + 8 * math.sin(t * 6), arm_r=130 - 8 * math.sin(t * 6),
              scale=0.8)
        if t < st:
            P(img, BBUILD, 1130, 2330, t, 'smile' if t < ch else 'happy', talk=talk_frame(t), arm_l=110 + 8 * math.sin(t * 6), arm_r=20,
              scale=0.8, look_dir=-1)


# 7  The biggest surprise? In wheelchair stalls, U.S. rules usually require a gap of at least nine inches under the walls, so feet and footrests fit.
def wheelchair(img, cx, floor, t, s=1.0, roll=0.0):
    d = ImageDraw.Draw(img)
    R = 190 * s
    wx_, wy = cx - 40 * s, floor - R
    floor_shadow(img, cx + 60 * s, floor + 10, 360 * s, 0.3)
    # frame + seat + back
    d.line([(wx_ - 60 * s, wy - 260 * s), (wx_ - 40 * s, wy - 20 * s)], fill=(60, 64, 74), width=int(18 * s))
    d.rounded_rectangle([wx_ - 70 * s, wy - 120 * s, wx_ + 170 * s, wy - 80 * s], 12, fill=(40, 90, 160))
    d.rounded_rectangle([wx_ - 80 * s, wy - 300 * s, wx_ - 40 * s, wy - 110 * s], 12, fill=(40, 90, 160))
    # leg rest + footrest reaching forward
    fx, fy = wx_ + 290 * s, floor - 40 * s
    d.line([(wx_ + 160 * s, wy - 100 * s), (fx - 20 * s, fy)], fill=(60, 64, 74), width=int(16 * s))
    d.rounded_rectangle([fx - 50 * s, fy - 12 * s, fx + 60 * s, fy + 12 * s], 6, fill=(30, 32, 38))
    # caster
    d.line([(wx_ + 170 * s, wy - 80 * s), (wx_ + 190 * s, floor - 40 * s)], fill=(60, 64, 74), width=int(12 * s))
    d.ellipse([wx_ + 160 * s, floor - 60 * s, wx_ + 220 * s, floor], fill=(40, 40, 46))
    # big wheel with spokes
    d.ellipse([wx_ - R, wy - R, wx_ + R, wy + R], outline=(40, 40, 46), width=int(26 * s))
    d.ellipse([wx_ - R + 26 * s, wy - R + 26 * s, wx_ + R - 26 * s, wy + R - 26 * s], outline=(190, 195, 205), width=int(8 * s))
    for k in range(8):
        a = roll + k * math.pi / 8
        d.line([(wx_ - math.cos(a) * (R - 30 * s), wy - math.sin(a) * (R - 30 * s)),
                (wx_ + math.cos(a) * (R - 30 * s), wy + math.sin(a) * (R - 30 * s))], fill=(170, 175, 185), width=int(5 * s))
    d.ellipse([wx_ - 20 * s, wy - 20 * s, wx_ + 20 * s, wy + 20 * s], fill=(120, 125, 135))
    return fx + 60 * s, fy


class R7(Sc):
    def events(self):
        return [(0.03, 'riser', 0.35), (ww(self, 'surprise?') - 0.05, 'bigpop', 0.45), (ww(self, 'wheelchair') - 0.05, 'swipe', 0.4),
                (ww(self, 'require') - 0.05, 'tape', 0.35), (ww(self, '9') - 0.05, 'ding', 0.5),
                (ww(self, 'footrests') - 0.05, 'tick', 0.5), (ww(self, 'fit.') - 0.03, 'chime', 0.4)]
    def shots(self):
        wc = ww(self, 'wheelchair') - 0.12
        nn = ww(self, '9') - 0.12
        return [(0.0, 1.08, 1.12, CX, 1300), (wc, 1.0, 1.04, CX, 1300), (nn, 1.14, 1.2, 760, 1650)]
    def plate(self):
        return restroom_plate(2)
    def dyn(self, img, t):
        wc = ww(self, 'wheelchair') - 0.05
        rq = ww(self, 'require') - 0.05
        nn = ww(self, '9') - 0.05
        fr = ww(self, 'footrests') - 0.05
        d = ImageDraw.Draw(img)
        floor = 2080
        gap_top = 1780
        # side partition of the big accessible stall (seen edge-on) with the toe-clearance gap
        px0, px1 = 860, 1296
        d.rectangle([px0, 560, px1, gap_top], fill=ST_COL, outline=ST_EDGE, width=6)
        d.rectangle([px0 + 14, 580, px0 + 30, gap_top - 20], fill=ST_HI)
        d.rounded_rectangle([px0 - 8, gap_top - 10, px0 + 30, floor], 6, fill=CHROME, outline=CHROME_D, width=3)
        # accessibility symbol plaque replaced by a simple blue sign with a wheel (generic)
        d.rounded_rectangle([1020, 760, 1200, 940], 16, fill=(40, 90, 170))
        d.ellipse([1060, 820, 1160, 920], outline=(255, 255, 255), width=12)
        d.ellipse([1090, 775, 1120, 805], fill=(255, 255, 255))
        roll_in = ease_out(clamp01((t - wc) / 1.6)) if t >= wc else 0.0
        cx = -420 + 1060 * roll_in
        fx, fy = wheelchair(img, cx, floor, t, 1.0, roll=-roll_in * 6)
        if t < wc:
            P(img, BGIRL, 560, 2330, t, 'shocked', talk=talk_frame(t), arm_l=150, arm_r=150, scale=0.85)
        else:
            P(img, BINSP, 170, 2330, t, 'smile' if t < nn else 'proud', talk=talk_frame(t),
              arm_l=20, arm_r=120 + 8 * math.sin(t * 6), scale=0.85, look_dir=1)
        if t >= rq:
            # measuring bracket for the gap
            u = ease_out(clamp01((t - rq) / 0.5))
            yb = floor - (floor - gap_top) * u
            d.line([(1150, floor), (1150, yb)], fill=(255, 214, 60), width=14)
            d.line([(1110, floor), (1190, floor)], fill=(255, 214, 60), width=12)
            if u >= 1:
                d.line([(1110, gap_top), (1190, gap_top)], fill=(255, 214, 60), width=12)
        if t >= nn:
            chip_at(img, 'AT LEAST 9 INCHES', 880, 1250, t, nn, dot=(255, 200, 40))
        if t >= fr:
            ering(img, fx - 40, fy - 10, 130, 80, t, fr, col=(60, 190, 90))


# 8  That's why bathroom stall doors stop so far above the floor.
class R8(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'bathroom') - 0.05, 'pop', 0.35), (ww(self, 'floor.') - 0.05, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.18, 1.0, 600, 1500)]
    def plate(self):
        return restroom_plate(0)
    def dyn(self, img, t):
        ab = ww(self, 'above') - 0.05
        gx, gy = hero_stall(img, t)
        if t >= ab:
            ering(img, gx - 40, gy, 380, 150, t, ab, col=(240, 40, 50), width=16)
        P(img, BGIRL, 1080, 2330, t, 'happy' if t < ab else 'think', talk=talk_frame(t), arm_l=125 + 8 * math.sin(t * 7),
          arm_r=20, scale=0.92, look_dir=-1)


SCENES = [R0, R1, R2, R3, R4, R5, R6, R7, R8]


# ======================================================================================
# Why Nuts and Bolts Have Six Sides (2026-12-11) - generic hardware, no logos
# ======================================================================================
STEEL = (180, 186, 196)
STEEL_D = (92, 98, 110)
STEEL_L = (232, 236, 242)
HOT = (255, 130, 40)
NGIRL = dict(PRESETS['girl'], top=(250, 120, 160), bottom=(70, 100, 180), hair_color=(80, 45, 28))
NFRIEND = dict(PRESETS['girl'], skin='brown', hair='curly', hair_color=(30, 20, 15), top=(120, 200, 170), bottom=(60, 70, 120))
NPLUMB = dict(PRESETS['worker'], skin='medium', hat='cap', hat_color=(40, 90, 160), top=(60, 110, 180), bottom=(50, 60, 80), mustache=True)
NSMITH = dict(PRESETS['worker'], skin='light', hat=None, hair='short', hair_color=(120, 70, 40), top=(200, 190, 170), bottom=(70, 55, 45),
              apron=(120, 80, 50), mustache=True)
NMECH = dict(PRESETS['worker'], skin='tan', hat='cap', hat_color=(230, 90, 40), top=(90, 100, 110), bottom=(50, 55, 65))
NFIRE = dict(PRESETS['worker'], skin='brown', hat='hardhat', hat_color=(210, 40, 40), top=(40, 45, 55), bottom=(40, 45, 55))
NBOY = dict(PRESETS['boy'], skin='tan', hat='cap', hat_color=(60, 170, 120), top=(240, 150, 50))


def mixc(a, b, u):
    return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))


def glint(d, x, y, r, col=(255, 255, 255)):
    d.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22), (x, y + r),
               (x - r * 0.22, y + r * 0.22), (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=col)


def nverts(n, cx, cy, R, rot):
    return [(cx + math.cos(math.radians(rot + k * 360 / n)) * R, cy + math.sin(math.radians(rot + k * 360 / n)) * R) for k in range(n)]


_NUT = {}
def poly_nut(n, R, rot=0.0, worn=0.0, col=STEEL, hole=True, hot=0.0):
    """Face-on nut sprite (n sides, circumradius R, vertex at angle rot). Sprite centre = nut centre."""
    key = (n, int(R), round(rot % (360 / n), 1), round(worn, 2), col, hole, round(hot, 2))
    if key in _NUT:
        return _NUT[key]
    pad = 40
    sz = int(2 * R + 2 * pad)
    im, d = _ss(sz, sz)
    s = SS
    c = sz * s / 2
    rr = R * s
    V = nverts(n, c, c, rr, rot)
    base = mixc(col, HOT, hot)
    # bevel facets (shade by facet normal, light from upper-left)
    for k in range(n):
        a = math.radians(rot + (k + 0.5) * 360 / n)
        b = 0.5 + 0.5 * math.cos(a - math.radians(225))
        fc = mixc(dk(base, 0.55), lt(base, 0.55), b)
        d.polygon([(c, c), V[k], V[(k + 1) % n]], fill=fc)
    # flat top face
    Vi = nverts(n, c, c, rr * 0.86, rot)
    d.polygon(Vi, fill=base)
    ins = rr * 0.86 * math.cos(math.pi / n)
    d.ellipse([c - ins, c - ins, c + ins, c + ins], fill=lt(base, 0.12), outline=dk(base, 0.82), width=3 * s)
    # soft sheen
    d.ellipse([c - ins * 0.8, c - ins * 0.9, c - ins * 0.05, c - ins * 0.35], fill=lt(base, 0.32))
    if hole:
        h = rr * 0.4
        d.ellipse([c - h, c - h, c + h, c + h], fill=dk(base, 0.42))
        for k in range(4):
            q = h * (0.92 - k * 0.12)
            d.arc([c - q, c - q, c + q, c + q], 200, 340, fill=dk(base, 0.7), width=3 * s)
            d.arc([c - q, c - q, c + q, c + q], 20, 160, fill=lt(base, 0.1), width=3 * s)
        q = h * 0.5
        d.ellipse([c - q, c - q, c + q, c + q], fill=(28, 28, 34))
    d.polygon(V, outline=dk(base, 0.4), width=4 * s)
    im = _down(im)
    if worn > 0:
        m = Image.new('L', im.size, 0)
        r2 = R * (1 - 0.075 * worn)
        ImageDraw.Draw(m).ellipse([sz / 2 - r2, sz / 2 - r2, sz / 2 + r2, sz / 2 + r2], fill=255)
        a = np.minimum(np.array(im.split()[3]), np.array(m))
        im.putalpha(Image.fromarray(a.astype(np.uint8)))
        dd = ImageDraw.Draw(im)
        for k in range(n):
            ang = math.radians(rot + k * 360 / n)
            x, y = sz / 2 + math.cos(ang) * r2 * 0.97, sz / 2 + math.sin(ang) * r2 * 0.97
            for j in range(3):
                dx, dy = -math.sin(ang) * (j - 1) * 9, math.cos(ang) * (j - 1) * 9
                dd.line([(x + dx - math.cos(ang) * 18, y + dy - math.sin(ang) * 18), (x + dx, y + dy)], fill=(245, 245, 250), width=3)
    # drop shadow
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    al = np.array(im.split()[3]).astype(np.float32) * 0.45
    sh.putalpha(Image.fromarray(al.astype(np.uint8)))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 0))
    out = out.transform(out.size, Image.AFFINE, (1, 0, -14, 0, 1, -22))
    out.alpha_composite(im)
    if len(_NUT) > 300:
        _NUT.clear()
    _NUT[key] = out
    return out


def put_nut(img, n, cx, cy, R, rot=0.0, **kw):
    sp = poly_nut(n, R, rot, **kw)
    img.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))


def nut_flat(n, R):
    return 2 * R * math.cos(math.pi / n) if n % 2 == 0 else R * (1 + math.cos(math.pi / n))


_WR = {}
def wrench_base(F, L, col=(196, 202, 212)):
    key = (int(F), int(L), col)
    if key in _WR:
        return _WR[key]
    Rh = 0.85 * F
    half = int(L + 0.6 * F + 40)
    sz = 2 * half
    im, d = _ss(sz, sz)
    s = SS
    c = half * s
    hw = 0.3 * F
    od = dk(col, 0.5)
    # ring end
    re_ = 0.55 * F
    d.ellipse([c - (L + re_) * s, c - re_ * s, c - (L - re_) * s, c + re_ * s], fill=col, outline=od, width=4 * s)
    # handle (slightly tapered)
    d.polygon([(c - L * s, c - hw * 0.85 * s), (c - 0.8 * F * s, c - hw * s), (c - 0.8 * F * s, c + hw * s), (c - L * s, c + hw * 0.85 * s)],
              fill=col, outline=od)
    d.line([(c - L * s, c - hw * 0.85 * s), (c - 0.8 * F * s, c - hw * s)], fill=od, width=4 * s)
    d.line([(c - L * s, c + hw * 0.85 * s), (c - 0.8 * F * s, c + hw * s)], fill=od, width=4 * s)
    if L - re_ * 1.1 > 1.3 * F + 20:
        d.rounded_rectangle([c - (L - re_ * 1.1) * s, c - hw * 0.35 * s, c - 1.3 * F * s, c + hw * 0.35 * s], int(hw * 0.35 * s),
                            fill=dk(col, 0.86))
    d.line([(c - (L - re_) * s, c - hw * 0.62 * s), (c - 1.0 * F * s, c - hw * 0.72 * s)], fill=lt(col, 0.6), width=5 * s)
    # head
    hc = c - 0.25 * F * s
    d.ellipse([hc - Rh * s, c - Rh * s, hc + Rh * s, c + Rh * s], fill=col, outline=od, width=4 * s)
    d.arc([hc - Rh * 0.8 * s, c - Rh * 0.8 * s, hc + Rh * 0.8 * s, c + Rh * 0.8 * s], 200, 300, fill=lt(col, 0.6), width=6 * s)
    im = _down(im)
    # cut slot + ring hole
    m = Image.new('L', im.size, 255)
    md = ImageDraw.Draw(m)
    md.rectangle([half - 0.62 * F, half - F / 2, half + 2 * F, half + F / 2], fill=0)
    md.ellipse([half - L - 0.32 * F, half - 0.32 * F, half - L + 0.32 * F, half + 0.32 * F], fill=0)
    a = np.minimum(np.array(im.split()[3]), np.array(m))
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    dd = ImageDraw.Draw(im)
    dd.line([(half - 0.62 * F, half - F / 2), (half - 0.62 * F, half + F / 2)], fill=od, width=4)
    for sy in (-1, 1):
        x1 = half - 0.25 * F + math.sqrt(max(0, Rh ** 2 - (F / 2) ** 2))
        dd.line([(half - 0.62 * F, half + sy * F / 2), (x1, half + sy * F / 2)], fill=od, width=4)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.putalpha(Image.fromarray((np.array(im.split()[3]).astype(np.float32) * 0.4).astype(np.uint8)))
    sh = sh.filter(ImageFilter.GaussianBlur(12)).transform(im.size, Image.AFFINE, (1, 0, -12, 0, 1, -20))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.alpha_composite(sh)
    out.alpha_composite(im)
    _WR[key] = out
    return out


_WRR = {}
def put_wrench(img, cx, cy, F, L, ang, col=(196, 202, 212), scale=1.0):
    """Jaw centre at (cx, cy); the handle points along angle ang+180 (degrees, clockwise on screen)."""
    key = (int(F), int(L), col, round(ang * 2) / 2)
    if key not in _WRR:
        if len(_WRR) > 120:
            _WRR.clear()
        _WRR[key] = wrench_base(F, L, col).rotate(-key[3], resample=Image.BICUBIC)
    sp = _WRR[key]
    if scale != 1.0:
        sp = sp.resize((int(sp.width * scale), int(sp.height * scale)), Image.BILINEAR)
    img.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))


def handle_end(cx, cy, L, ang):
    a = math.radians(ang + 180)
    return cx + math.cos(a) * L, cy + math.sin(a) * L


def wedge(img, cx, cy, r, a0, a1, col=(255, 210, 50), alpha=110, outline=True):
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    lo, hi = min(a0, a1), max(a0, a1)
    if hi - lo < 0.5:
        return
    d.pieslice([cx - r, cy - r, cx + r, cy + r], lo, hi, fill=col + (alpha,))
    if outline:
        d.pieslice([cx - r, cy - r, cx + r, cy + r], lo, hi, outline=(255, 255, 255, 230), width=8)
    img.alpha_composite(ov)


def trace_edges(img, n, cx, cy, R, rot, t, t0, dt, col=(255, 214, 60), w=18):
    if t < t0:
        return 0
    V = nverts(n, cx, cy, R, rot)
    d = ImageDraw.Draw(img)
    done = 0
    for k in range(n):
        tk = t0 + k * dt
        if t < tk:
            break
        u = clamp01((t - tk) / max(0.01, dt))
        a, b = V[k], V[(k + 1) % n]
        e = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        d.line([a, e], fill=(255, 255, 255), width=w + 10)
        d.line([a, e], fill=col, width=w)
        done += 1
    return done


def P_hold(img, look, x, floor, target, t, side='l', expr='happy', talk=False, other=20, scale=0.9, look_dir=0.0, rng=(20, 160)):
    """Draw a person whose hand lands on target by picking the best arm angle; the small residual moves the body."""
    best = None
    for a in range(rng[0], rng[1] + 1, 4):
        al, ar = (a, other) if side == 'l' else (other, a)
        spr, anc = person(**look, expr=expr, talk=talk, arm_l=al, arm_r=ar, scale=scale, look=look_dir)
        fx, fy = anc['feet']
        hx, hy = anc['hand_' + side]
        px, py = x + hx - fx, floor + hy - fy
        dd = (px - target[0]) ** 2 + (py - target[1]) ** 2
        if best is None or dd < best[0]:
            best = (dd, spr, anc, px, py)
    _, spr, anc, px, py = best
    dx, dy = target[0] - px, target[1] - py
    ox, oy = paste_person(img, spr, anc, x + dx, floor + dy)
    return {k: (v[0] + ox, v[1] + oy) for k, v in anc.items() if k != 'height'}


def fist(img, x, y, r=40, skin=(196, 135, 95)):
    d = ImageDraw.Draw(img)
    d.ellipse([x - r, y - r, x + r, y + r], fill=skin, outline=dk(skin, 0.7), width=4)
    for k in range(3):
        d.arc([x - r * 0.9, y - r * 0.6 + k * r * 0.4, x + r * 0.3, y - r * 0.1 + k * r * 0.4], 300, 60, fill=dk(skin, 0.7), width=4)


def bang(img, x, y, t, t0, r=90, col=(255, 230, 80)):
    if t < t0 or t > t0 + 0.45:
        return
    u = (t - t0) / 0.45
    rr = r * (0.6 + 0.6 * ease_out(u))
    d = ImageDraw.Draw(img)
    pts = []
    for k in range(16):
        a = math.radians(k * 22.5)
        q = rr if k % 2 == 0 else rr * 0.5
        pts.append((x + math.cos(a) * q, y + math.sin(a) * q))
    d.polygon(pts, fill=col, outline=(255, 255, 255))
    for k in range(6):
        a = math.radians(k * 60 + 20)
        d.line([(x + math.cos(a) * rr * 1.1, y + math.sin(a) * rr * 1.1), (x + math.cos(a) * rr * 1.5, y + math.sin(a) * rr * 1.5)],
               fill=(255, 255, 255), width=8)


def sparks(img, x, y, t, t0, n=14, spread=320):
    if t < t0 or t > t0 + 0.6:
        return
    u = t - t0
    d = ImageDraw.Draw(img)
    for k in range(n):
        a = math.radians(190 + 160 * ((k * 0.618) % 1))
        v = spread * (0.6 + 0.6 * ((k * 7) % 5) / 5)
        px = x + math.cos(a) * v * u * 2.2
        py = y + math.sin(a) * v * u * 2.2 + 700 * u * u
        d.line([(px, py), (px - math.cos(a) * 22, py - math.sin(a) * 22)], fill=(255, 220, 90), width=6)


def sunglasses(img, head, r):
    hx, hy = head
    d = ImageDraw.Draw(img)
    ey = hy - r * 0.02
    for sx in (-1, 1):
        d.rounded_rectangle([hx + sx * r * 0.42 - r * 0.33, ey - r * 0.2, hx + sx * r * 0.42 + r * 0.33, ey + r * 0.22], int(r * 0.12),
                            fill=(25, 25, 35), outline=(10, 10, 15), width=4)
        d.line([(hx + sx * r * 0.3 - r * 0.15, ey - r * 0.1), (hx + sx * r * 0.3, ey - r * 0.16)], fill=(150, 150, 170), width=5)
    d.line([(hx - r * 0.1, ey - r * 0.1), (hx + r * 0.1, ey - r * 0.1)], fill=(10, 10, 15), width=8)


def bolt_side(d, x, y, w, L, col=STEEL, ang=0):
    """Bolt lying on a surface seen from the side: hex head at x, shank to the right."""
    hh = w * 0.95
    d.rectangle([x, y - hh / 2, x + w * 0.45, y + hh / 2], fill=col, outline=dk(col, 0.5), width=3)
    d.line([(x + w * 0.15, y - hh / 2), (x + w * 0.15, y + hh / 2)], fill=dk(col, 0.7), width=3)
    d.line([(x + w * 0.3, y - hh / 2), (x + w * 0.3, y + hh / 2)], fill=lt(col, 0.5), width=3)
    sw = w * 0.52
    d.rectangle([x + w * 0.45, y - sw / 2, x + w * 0.45 + L, y + sw / 2], fill=dk(col, 0.92), outline=dk(col, 0.5), width=3)
    for k in range(int(L * 0.45 / 14), int(L / 14)):
        xx = x + w * 0.45 + k * 14
        d.line([(xx, y - sw / 2), (xx + 8, y + sw / 2)], fill=dk(col, 0.6), width=3)


# ---------------------------------------------------------------- settings
@cached
def bench_plate(variant=0):
    """Home workshop: painted wall, pegboard with tools, shelf of jars of nuts, hanging lamp, wooden bench."""
    wall = [(92, 128, 122), (118, 110, 150), (150, 120, 92)][variant % 3]
    im = Image.new('RGBA', (PW, PH), wall + (255,))
    d = ImageDraw.Draw(im)
    for y in range(0, 1560, 90):
        d.line([(0, y), (PW, y)], fill=dk(wall, 0.94), width=3)
    # lamp
    d.line([(CX, 0), (CX, 120)], fill=(40, 40, 45), width=8)
    d.polygon([(CX - 150, 260), (CX + 150, 260), (CX + 60, 120), (CX - 60, 120)], fill=(230, 80, 60), outline=(150, 50, 40))
    ceiling_glow(im, [CX], 250)
    # pegboard
    d.rectangle([60, 640, PW - 60, 1460], fill=(196, 156, 104), outline=(150, 112, 70), width=10)
    for i in range(22):
        for j in range(15):
            d.ellipse([92 + i * 52, 668 + j * 52, 100 + i * 52, 676 + j * 52], fill=(150, 112, 72))
    # wrenches in a row, small to big
    for k in range(7):
        x = 140 + k * 70
        Lw = 240 + k * 30
        d.line([(x, 720), (x, 720 + Lw)], fill=(170, 176, 186), width=20 + k * 2)
        d.ellipse([x - 26 - k * 2, 690 - k * 2, x + 26 + k * 2, 742 + k * 2], fill=(170, 176, 186))
        d.rectangle([x - 9 - k, 680 - k * 2, x + 9 + k, 712], fill=(196, 156, 104))
        d.ellipse([x - 18, 720 + Lw - 18, x + 18, 720 + Lw + 18], outline=(170, 176, 186), width=12)
    # hammer, pliers, screwdrivers
    d.line([(760, 700), (760, 1060)], fill=(170, 115, 60), width=26)
    d.rounded_rectangle([690, 680, 830, 740], 10, fill=(80, 84, 94))
    for k, c in enumerate([(220, 60, 60), (60, 120, 210), (240, 190, 50)]):
        x = 900 + k * 80
        d.rounded_rectangle([x - 18, 700, x + 18, 860], 14, fill=c)
        d.line([(x, 860), (x, 1060)], fill=(190, 195, 205), width=10)
    d.line([(1150, 700), (1100, 1050)], fill=(220, 60, 60), width=22)
    d.line([(1150, 700), (1200, 1050)], fill=(220, 60, 60), width=22)
    d.ellipse([1125, 680, 1175, 730], fill=(150, 155, 165))
    # shelf of jars full of nuts
    d.rectangle([60, 1200, PW - 60, 1230], fill=(120, 80, 48))
    for k in range(6):
        x = 120 + k * 180
        d.rounded_rectangle([x, 1060, x + 130, 1200], 18, fill=(215, 230, 235), outline=(170, 185, 190), width=4)
        d.rectangle([x + 6, 1036, x + 124, 1066], fill=[(220, 70, 60), (60, 130, 200), (240, 180, 50)][k % 3])
        for j in range(9):
            px, py = x + 22 + (j % 3) * 42, 1110 + (j // 3) * 30
            d.polygon(nverts(6, px, py, 16, j * 13), fill=(160, 166, 176), outline=(100, 106, 116))
    # bench
    d.polygon([(0, 1600), (PW, 1600), (PW, 1760), (0, 1760)], fill=(196, 146, 92))
    for k in range(9):
        y = 1610 + k * 17
        d.line([(0, y), (PW, y + 6 * math.sin(k))], fill=(180, 130, 80), width=3)
    d.rectangle([0, 1760, PW, 1810], fill=(140, 95, 55))
    d.rectangle([0, 1810, PW, PH], fill=(118, 80, 48))
    for x in (40, 450, 860):
        d.rectangle([x, 1850, x + 390, 2080], fill=(132, 90, 55), outline=(95, 62, 36), width=6)
        d.rounded_rectangle([x + 150, 1950, x + 240, 1975], 8, fill=(200, 200, 205))
    return finish_plate(im, 0.42, 51 + variant)


def bench_props(img, x0=80):
    d = ImageDraw.Draw(img)
    bolt_side(d, x0, 1690, 70, 220)
    bolt_side(d, x0 + 820, 1720, 60, 160)
    for k, (x, y) in enumerate(((x0 + 380, 1700), (x0 + 470, 1720), (x0 + 1050, 1690))):
        d.ellipse([x - 34, y - 14, x + 34, y + 14], fill=(160, 166, 176), outline=(90, 96, 108), width=3)
        d.ellipse([x - 12, y - 5, x + 12, y + 5], fill=(60, 60, 66))


@cached
def hexroom_plate():
    """Teen bedroom: pastel wall with hexagon shelves, window, string lights, desk, rug."""
    im = Image.new('RGBA', (PW, PH), (205, 196, 236, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 64):
        d.line([(x, 0), (x, 1640)], fill=(198, 188, 230), width=26)
    # window with sky + curtains
    d.rectangle([700, 640, 1180, 1160], fill=(250, 250, 250))
    d.rectangle([724, 664, 1156, 1136], fill=(150, 205, 245))
    d.ellipse([760, 900, 980, 1000], fill=(255, 255, 255))
    d.line([(940, 664), (940, 1136)], fill=(250, 250, 250), width=16)
    d.polygon([(660, 620), (760, 620), (730, 1220), (650, 1220)], fill=(250, 150, 180))
    d.polygon([(1120, 620), (1220, 620), (1230, 1220), (1150, 1220)], fill=(250, 150, 180))
    # string lights
    for k in range(16):
        x = 20 + k * 82
        y = 640 + 40 * math.sin(k * 0.8) - 60
        d.line([(x, y), (x + 82, 640 + 40 * math.sin((k + 1) * 0.8) - 60)], fill=(90, 80, 90), width=3)
        d.ellipse([x - 12, y, x + 12, y + 28], fill=[(255, 230, 120), (255, 170, 200), (170, 230, 255)][k % 3])
    # hexagon shelves on the left wall
    for (hx, hy) in ((190, 820), (370, 820), (280, 980), (460, 980), (190, 1140)):
        V = nverts(6, hx, hy, 100, 30)
        d.polygon(V, fill=(250, 240, 225), outline=(200, 160, 110))
        Vi = nverts(6, hx, hy, 82, 30)
        d.polygon(Vi, fill=(232, 215, 195))
    d.rectangle([160, 840, 220, 900], fill=(110, 180, 120))
    d.ellipse([150, 790, 230, 850], fill=(90, 170, 100))
    for k in range(4):
        d.rectangle([330 + k * 18, 790 + (k % 2) * 8, 344 + k * 18, 870], fill=[(230, 90, 90), (90, 140, 220), (240, 200, 60), (160, 110, 200)][k])
    d.ellipse([250, 950, 310, 1010], fill=(255, 200, 80))
    # desk
    d.rectangle([520, 1500, 1296, 1540], fill=(240, 240, 245))
    d.rectangle([540, 1540, 570, 1700], fill=(220, 220, 228))
    d.rectangle([1240, 1540, 1270, 1700], fill=(220, 220, 228))
    d.rounded_rectangle([900, 1340, 1120, 1500], 14, fill=(60, 60, 70))
    d.rounded_rectangle([912, 1352, 1108, 1488], 10, fill=(120, 190, 230))
    # floor + rug
    d.rectangle([0, 1640, PW, PH], fill=(215, 175, 130))
    for k in range(-10, 11):
        d.line([(CX + k * 120, 1640), (CX + k * 260, PH)], fill=(195, 155, 112), width=4)
    d.ellipse([60, 1900, 1240, 2260], fill=(250, 200, 215), outline=(255, 230, 238), width=16)
    return finish_plate(im, 0.36, 61)


@cached
def sink_plate():
    """Kitchen: tiled wall, countertop with sink and faucet, open cabinet below with pipes inside."""
    im = Image.new('RGBA', (PW, PH), (240, 238, 230, 255))
    d = ImageDraw.Draw(im)
    subway_wall(d, 1060, base=(238, 240, 236), line=(200, 205, 200))
    d.rectangle([0, 0, PW, 420], fill=(150, 185, 170))
    d.rectangle([0, 400, PW, 430], fill=(120, 150, 138))
    for x in (40, 680):
        d.rectangle([x + 10, 0, x + 570, 390], fill=(170, 205, 190), outline=(120, 150, 138), width=6)
        d.rounded_rectangle([x + 270, 300, x + 310, 360], 8, fill=(220, 200, 150))
    # window
    d.rectangle([380, 520, 920, 980], fill=(250, 250, 250))
    d.rectangle([400, 540, 900, 960], fill=(160, 210, 245))
    d.polygon([(400, 860), (560, 760), (720, 840), (900, 740), (900, 960), (400, 960)], fill=(130, 190, 120))
    d.line([(650, 540), (650, 960)], fill=(250, 250, 250), width=14)
    # counter + faucet
    d.rectangle([0, 1040, PW, 1110], fill=(70, 70, 78))
    d.rectangle([0, 1028, PW, 1046], fill=(110, 110, 118))
    d.rounded_rectangle([430, 860, 470, 1040], 14, fill=CHROME, outline=CHROME_D, width=3)
    d.arc([430, 820, 610, 960], 180, 360, fill=CHROME, width=34)
    d.rounded_rectangle([580, 880, 610, 940], 8, fill=CHROME_D)
    for x in (1000, 1110):
        d.rounded_rectangle([x, 900, x + 70, 1030], 18, fill=[(240, 170, 60), (110, 190, 220)][x == 1110])
    # cabinet box
    d.rectangle([0, 1110, PW, 2110], fill=(225, 200, 160))
    d.rectangle([60, 1150, 900, 2060], fill=(52, 42, 36))
    d.polygon([(60, 1150), (900, 1150), (820, 1220), (140, 1220)], fill=(40, 32, 28))
    d.polygon([(60, 1150), (140, 1220), (140, 1990), (60, 2060)], fill=(62, 50, 42))
    d.polygon([(900, 1150), (820, 1220), (820, 1990), (900, 2060)], fill=(62, 50, 42))
    d.rectangle([140, 1220, 820, 1990], fill=(86, 70, 58))
    d.polygon([(60, 2060), (900, 2060), (820, 1990), (140, 1990)], fill=(110, 90, 72))
    # supply valves + braided hoses
    for x in (240, 700):
        d.line([(x, 1700), (x, 1230)], fill=(190, 190, 196), width=14)
        d.ellipse([x - 26, 1680, x + 26, 1732], fill=CHROME, outline=CHROME_D, width=3)
        d.rounded_rectangle([x - 12, 1650, x + 12, 1690], 4, fill=[(60, 120, 220), (220, 60, 60)][x == 700])
    # drain: tailpiece + P-trap to the wall
    pc, po = (245, 245, 240), (180, 180, 176)
    d.line([(450, 1150), (450, 1420)], fill=po, width=58)
    d.line([(450, 1150), (450, 1420)], fill=pc, width=46)
    d.arc([450 - 23 - 0, 1320, 650 + 23, 1520], 0, 180, fill=po, width=58)
    d.arc([450 - 23 + 6, 1326, 650 + 17, 1514], 0, 180, fill=pc, width=46)
    d.line([(650, 1420), (650, 1330)], fill=po, width=58)
    d.line([(650, 1420), (650, 1330)], fill=pc, width=46)
    d.line([(650, 1330), (820, 1330)], fill=po, width=58)
    d.line([(650, 1330), (820, 1330)], fill=pc, width=46)
    # bracket plate where the bolt goes
    d.rounded_rectangle([290, 1560, 510, 1760], 16, fill=(150, 150, 158), outline=(100, 100, 108), width=6)
    # cleaning bottles + bucket inside
    d.rounded_rectangle([170, 1840, 240, 1990], 16, fill=(90, 190, 220))
    d.rounded_rectangle([250, 1870, 310, 1990], 14, fill=(240, 120, 160))
    d.polygon([(600, 1880), (780, 1880), (760, 1990), (620, 1990)], fill=(250, 190, 50))
    # open doors
    d.polygon([(0, 1150), (60, 1150), (60, 2060), (0, 2110)], fill=(240, 220, 185))
    d.polygon([(900, 1150), (1060, 1110), (1060, 2150), (900, 2060)], fill=(240, 220, 185), outline=(200, 175, 135))
    d.rounded_rectangle([1010, 1500, 1030, 1620], 8, fill=CHROME_D)
    # floor
    d.rectangle([0, 2110, PW, PH], fill=(200, 160, 120))
    for k in range(-8, 9):
        d.line([(CX + k * 150, 2110), (CX + k * 260, PH)], fill=(180, 140, 102), width=4)
    return finish_plate(im, 0.42, 71)


@cached
def forge_plate():
    """Old blacksmith shop: stone wall, glowing forge + hood, tool rack, anvil, dirt floor."""
    im = Image.new('RGBA', (PW, PH), (88, 72, 64, 255))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(9)
    y = 0
    while y < 1600:
        x = -rng.uniform(0, 80)
        h = rng.uniform(70, 110)
        while x < PW:
            w = rng.uniform(110, 190)
            c = int(rng.integers(-14, 14))
            d.rounded_rectangle([x + 4, y + 4, x + w - 4, y + h - 4], 18, fill=(112 + c, 96 + c, 86 + c))
            x += w
        y += h
    # forge
    d.polygon([(40, 300), (520, 300), (440, 900), (120, 900)], fill=(70, 60, 56))
    d.rectangle([60, 900, 520, 1300], fill=(98, 84, 76), outline=(60, 50, 46), width=8)
    d.rectangle([110, 930, 470, 1080], fill=(40, 24, 18))
    g = Image.new('RGBA', (700, 600), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([100, 120, 600, 480], fill=(255, 140, 40, 200))
    g = g.filter(ImageFilter.GaussianBlur(70))
    im.alpha_composite(g, (-60, 700))
    for k in range(9):
        x = 130 + k * 38
        d.ellipse([x, 1010 - (k % 3) * 14, x + 46, 1060], fill=[(255, 120, 30), (255, 200, 60), (230, 70, 30)][k % 3])
    # tools on the wall
    d.rectangle([640, 560, 1240, 590], fill=(90, 60, 40))
    for k in range(6):
        x = 690 + k * 95
        d.line([(x, 590), (x, 900 + (k % 2) * 60)], fill=(60, 58, 60), width=14)
        if k % 2 == 0:
            d.ellipse([x - 30, 870, x + 30, 930], outline=(60, 58, 60), width=12)
        else:
            d.rectangle([x - 34, 940, x + 34, 980], fill=(60, 58, 60))
    # water barrel
    d.rounded_rectangle([1040, 1180, 1270, 1560], 30, fill=(130, 90, 55), outline=(90, 60, 36), width=8)
    for yy in (1250, 1480):
        d.rectangle([1040, yy, 1270, yy + 22], fill=(70, 70, 76))
    # floor
    d.rectangle([0, 1560, PW, PH], fill=(120, 96, 72))
    for k in range(60):
        x, yy = rng.uniform(0, PW), rng.uniform(1580, PH)
        d.ellipse([x, yy, x + rng.uniform(10, 40), yy + rng.uniform(4, 12)], fill=(100, 80, 60))
    # anvil (centre)
    ac = (60, 62, 70)
    Y = 1745
    d.polygon([(250, Y), (820, Y), (900, Y + 40), (820, Y + 100), (250, Y + 100), (170, Y + 40)], fill=ac)
    d.polygon([(170, Y + 40), (50, Y + 25), (250, Y + 60)], fill=ac)
    d.rectangle([380, Y + 100, 700, Y + 200], fill=dk(ac, 0.85))
    d.polygon([(320, Y + 200), (760, Y + 200), (820, Y + 280), (260, Y + 280)], fill=ac)
    d.line([(250, Y + 6), (820, Y + 6)], fill=(120, 124, 134), width=8)
    d.rectangle([260, Y + 280, 820, Y + 400], fill=(110, 75, 45))
    return finish_plate(im, 0.5, 81)


@cached
def sidewalk_plate():
    """US street: blue sky, houses, lawn strip, concrete sidewalk with joints, curb, road."""
    arr = vgrad(PW, PH, [(0, '#6FB8EC'), (0.45, '#CFEAF8'), (1, '#CFEAF8')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    for (cx, cy) in ((260, 420), (980, 300)):
        for ox, r in ((-80, 60), (0, 85), (80, 60)):
            d.ellipse([cx + ox - r, cy - r, cx + ox + r, cy + r * 0.8], fill=(255, 255, 255))
    houses = [(-60, 460, 760, (240, 200, 150), (180, 80, 70)), (420, 900, 820, (170, 200, 220), (90, 100, 130)),
              (880, 1360, 740, (245, 230, 180), (160, 90, 60))]
    for (x0, x1, top, col, roof) in houses:
        d.rectangle([x0, top, x1, 1380], fill=col)
        d.polygon([(x0 - 40, top), (x1 + 40, top), ((x0 + x1) / 2, top - 200)], fill=roof)
        for wx in range(int(x0) + 60, int(x1) - 100, 170):
            d.rectangle([wx, top + 90, wx + 110, top + 230], fill=(250, 250, 250))
            d.rectangle([wx + 10, top + 100, wx + 100, top + 220], fill=(120, 170, 210))
        d.rectangle([(x0 + x1) / 2 - 60, 1160, (x0 + x1) / 2 + 60, 1380], fill=dk(col, 0.6))
    # hedge + lawn
    for k in range(14):
        d.ellipse([k * 100 - 30, 1300, k * 100 + 110, 1420], fill=(70, 150, 80))
    d.rectangle([0, 1380, PW, 1500], fill=(110, 185, 90))
    # sidewalk
    d.rectangle([0, 1500, PW, 2050], fill=(205, 205, 200))
    for x in range(-200, PW + 400, 330):
        d.line([(x, 1500), (x - 120, 2050)], fill=(170, 170, 166), width=5)
    d.line([(0, 1760), (PW, 1760)], fill=(185, 185, 180), width=3)
    # curb + road
    d.rectangle([0, 2050, PW, 2110], fill=(225, 225, 220))
    d.rectangle([0, 2110, PW, PH], fill=(70, 72, 78))
    d.rectangle([0, 2240, PW, 2256], fill=(240, 200, 60))
    return finish_plate(im, 0.34, 91)


def hydrant(img, cx, base, h=900, col=(214, 40, 40)):
    """Generic fire hydrant, front view; returns the top operating nut centre."""
    d = ImageDraw.Draw(img)
    w = h * 0.36
    floor_shadow(img, cx, base + 10, w * 1.2, 0.4)
    # base flange
    d.rounded_rectangle([cx - w * 0.75, base - h * 0.08, cx + w * 0.75, base], 12, fill=dk(col, 0.8), outline=dk(col, 0.55), width=5)
    for k in range(5):
        x = cx - w * 0.6 + k * w * 0.3
        d.ellipse([x - 10, base - h * 0.06, x + 10, base - h * 0.06 + 20], fill=(200, 200, 205))
    # barrel
    d.rounded_rectangle([cx - w * 0.5, base - h * 0.72, cx + w * 0.5, base - h * 0.08], 20, fill=col, outline=dk(col, 0.55), width=5)
    d.rectangle([cx - w * 0.38, base - h * 0.7, cx - w * 0.26, base - h * 0.1], fill=lt(col, 0.3))
    # side nozzles with caps
    for sx in (-1, 1):
        nx = cx + sx * w * 0.5
        d.rectangle([min(nx, nx + sx * w * 0.3), base - h * 0.56, max(nx, nx + sx * w * 0.3), base - h * 0.44], fill=col, outline=dk(col, 0.55), width=4)
        cxn = nx + sx * w * 0.36
        d.rounded_rectangle([cxn - w * 0.1, base - h * 0.6, cxn + w * 0.1, base - h * 0.4], 10, fill=(235, 235, 235), outline=(150, 150, 155), width=4)
    # front pumper nozzle
    d.ellipse([cx - w * 0.26, base - h * 0.48, cx + w * 0.26, base - h * 0.24], fill=(235, 235, 235), outline=(150, 150, 155), width=5)
    d.ellipse([cx - w * 0.12, base - h * 0.42, cx + w * 0.12, base - h * 0.3], fill=(200, 200, 205))
    # collar + dome bonnet
    d.rounded_rectangle([cx - w * 0.62, base - h * 0.78, cx + w * 0.62, base - h * 0.7], 10, fill=dk(col, 0.85), outline=dk(col, 0.55), width=4)
    d.chord([cx - w * 0.55, base - h * 0.98, cx + w * 0.55, base - h * 0.62], 180, 360, fill=dk(col, 0.92), outline=dk(col, 0.55), width=5)
    d.arc([cx - w * 0.42, base - h * 0.93, cx + w * 0.2, base - h * 0.7], 200, 260, fill=lt(col, 0.4), width=10)
    # operating nut (pentagon, seen from the side as a small block)
    top = base - h * 0.8
    d.polygon([(cx - w * 0.16, top - h * 0.0), (cx + w * 0.16, top), (cx + w * 0.13, top - h * 0.08), (cx - w * 0.13, top - h * 0.08)],
              fill=(200, 200, 205), outline=(110, 110, 118))
    d.line([(cx, top), (cx, top - h * 0.08)], fill=(150, 150, 158), width=4)
    return cx, top - h * 0.04


def lens(img, cx, cy, r, inner, t, t0):
    """Circular zoom bubble showing `inner` (callable drawing into a square image of size 2r, centre r,r)."""
    if t < t0:
        return 0
    u = ease_back(clamp01((t - t0) / 0.35), 1.8)
    rr = max(4, int(r * u))
    sq = Image.new('RGBA', (2 * r, 2 * r), (225, 225, 220, 255))
    inner(sq)
    sq = sq.resize((2 * rr, 2 * rr), Image.BILINEAR)
    m = Image.new('L', sq.size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * rr - 1, 2 * rr - 1], fill=255)
    sq.putalpha(m)
    sh = Image.new('RGBA', (2 * rr + 80, 2 * rr + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([40, 55, 2 * rr + 40, 2 * rr + 55], fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    img.alpha_composite(sh, (int(cx - rr - 40), int(cy - rr - 40)))
    img.alpha_composite(sq, (int(cx - rr), int(cy - rr)))
    d = ImageDraw.Draw(img)
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 255, 255), width=18)
    d.ellipse([cx - rr - 6, cy - rr - 6, cx + rr + 6, cy + rr + 6], outline=(40, 40, 50), width=5)
    return u


# ---------------------------------------------------------------- scenes
NC = (648, 1170)   # hero nut centre in the bench scenes
NR = 470

# 0  Why do almost all nuts and bolts have exactly six sides?
class N0(Sc):
    punch = 0.0
    def events(self):
        ex = ww(self, 'exactly')
        sd = ww(self, 'sides?')
        dt = (sd + 0.25 - ex) / 6
        return [(0.0, 'bigpop', 0.5), (ww(self, 'nuts') - 0.05, 'pop', 0.3)] + \
               [(ex + k * dt, 'tick', 0.45) for k in range(6)] + [(sd + 0.3, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.1, CX, 1152)]
    def plate(self):
        im = bench_plate(0)
        bench_props(im)
        return im
    def dyn(self, img, t):
        ex = ww(self, 'exactly')
        sd = ww(self, 'sides?')
        dt = (sd + 0.25 - ex) / 6
        rot = 30 * math.sin(t * 0.6) * 0.15
        put_nut(img, 6, NC[0], NC[1] + 6 * math.sin(t * 2), NR, rot)
        trace_edges(img, 6, NC[0], NC[1] + 6 * math.sin(t * 2), NR, rot, t, ex, dt)
        if t < ex:
            ering(img, NC[0], NC[1], NR + 50, NR - 15, t, -0.4, col=(240, 40, 50), width=16)
        d = ImageDraw.Draw(img)
        if t > sd + 0.3:
            for k in range(6):
                a = math.radians(rot + k * 60 + 30)
                glint(d, NC[0] + math.cos(a) * NR * 0.95, NC[1] + math.sin(a) * NR * 0.95, 30 + 8 * math.sin(t * 9 + k))
        shocked = t >= ex
        P(img, NGIRL, 1080, 2600, t, 'shocked' if shocked else 'think', talk=talk_frame(t) if t > 0.05 else False,
          arm_l=140 + 6 * math.sin(t * 7), arm_r=150 if shocked else 30, scale=0.95, look_dir=-1)


# 1  It's not just because hexagons look cool.
class N1(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'not') - 0.05, 'buzzer', 0.22), (ww(self, 'hexagons') - 0.05, 'chime', 0.35),
                (ww(self, 'cool.') - 0.05, 'swipe', 0.35), (ww(self, 'cool.') + 0.15, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1250)]
    def plate(self):
        return hexroom_plate()
    def dyn(self, img, t):
        hx = ww(self, 'hexagons') - 0.05
        cl = ww(self, 'cool.') - 0.05
        nt = ww(self, 'not') - 0.05
        d = ImageDraw.Draw(img)
        if t >= hx:
            for k, (sx, sy) in enumerate(((190, 820), (370, 820), (280, 980), (460, 980), (190, 1140))):
                glint(d, sx + 70, sy - 70, 24 + 10 * math.sin(t * 8 + k), (255, 250, 200))
        a = P(img, NGIRL, 430, 2600, t, 'happy' if t < cl else 'proud', talk=False, arm_l=20, arm_r=165, scale=0.95, look_dir=1)
        hxy = a['hand_r']
        put_nut(img, 6, hxy[0] + 10, hxy[1] - 330, 190, t * 40)
        glint(d, hxy[0] + 150, hxy[1] - 500, 34 + 10 * math.sin(t * 10))
        if t >= cl:
            u = ease_out(clamp01((t - cl) / 0.25))
            hd = a['head']
            sunglasses(img, (hd[0], hd[1] - 300 * (1 - u)), 135 * 0.95)
        P(img, NFRIEND, 1010, 2600, t, 'smile' if t < nt else 'think', talk=talk_frame(t), arm_l=150 + 18 * math.sin(t * 14) if t >= nt else 30,
          arm_r=20, scale=0.92, look_dir=-1)


SINK_NUT = (400, 1650)
# 2  Picture a wrench in a tight spot, with barely any room to swing.
class N2(Sc):
    def events(self):
        br = ww(self, 'barely') - 0.05
        sw = ww(self, 'swing.') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'wrench') - 0.05, 'rattle', 0.35), (ww(self, 'tight') - 0.05, 'pop', 0.3),
                (br + 0.2, 'thud', 0.55), (sw + 0.18, 'thud', 0.6)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1250), (ww(self, 'barely') - 0.15, 1.16, 1.2, 560, 1500)]
    def plate(self):
        return sink_plate()
    def swing(self, t):
        br = ww(self, 'barely') - 0.05
        sw = ww(self, 'swing.') - 0.05
        a = 205
        for t0 in (br, sw):
            if t0 <= t < t0 + 0.6:
                u = (t - t0)
                a = 205 - 18 * math.sin(min(u / 0.2, 1) * math.pi / 2) if u < 0.2 else 187 + 18 * ease_out(clamp01((u - 0.2) / 0.4))
        return a
    def dyn(self, img, t):
        br = ww(self, 'barely') - 0.05
        sw = ww(self, 'swing.') - 0.05
        F = nut_flat(6, 80)
        ang = self.swing(t)
        put_nut(img, 6, SINK_NUT[0], SINK_NUT[1], 80, ang)
        L = 430
        put_wrench(img, SINK_NUT[0], SINK_NUT[1], F, L, ang)
        hx, hy = handle_end(SINK_NUT[0], SINK_NUT[1], L - 40, ang)
        for t0 in (br, sw):
            bang(img, 640, 1500, t, t0 + 0.18, 70)
        bumped = t >= br + 0.18
        P_hold(img, NPLUMB, 1060, 2440, (hx, hy), t, side='l', expr='nervous' if not bumped else ('angry' if t < sw + 0.8 else 'shocked'),
               talk=talk_frame(t), other=30, scale=0.95, look_dir=-1)


BENCH_NUT = (520, 980)
# 3  With six sides, you only turn one sixth of a circle, then grab the next flat.
class N3(Sc):
    def events(self):
        tn = ww(self, 'turn') - 0.05
        gr = ww(self, 'grab') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'six') - 0.05, 'pop', 0.35), (tn, 'rattle', 0.4), (ww(self, 'circle,') + 0.1, 'ding', 0.4),
                (gr, 'swipe', 0.3), (gr + 0.35, 'tick', 0.55), (ww(self, 'flat.') - 0.02, 'chime', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.08, CX, 1150)]
    def plate(self):
        im = bench_plate(1)
        return im
    def state(self, t):
        tn = ww(self, 'turn') - 0.05
        ce = ww(self, 'circle,') + 0.1
        gr = ww(self, 'grab') - 0.05
        if t < tn:
            return 0.0, 0.0, 0.0
        if t < ce:
            return 60 * ease_in_out(clamp01((t - tn) / (ce - tn))), 0.0, 0.0
        if t < gr:
            return 60.0, 0.0, 0.0
        u = clamp01((t - gr) / 0.4)
        lift = math.sin(u * math.pi)
        return 60.0, 60 * ease_in_out(u), lift
    def dyn(self, img, t):
        tn = ww(self, 'turn') - 0.05
        gr = ww(self, 'grab') - 0.05
        fl = ww(self, 'flat.') - 0.05
        R = 260
        F = nut_flat(6, R)
        L = 600
        nut_rot, back, lift = self.state(t)
        a0 = 210   # handle points down-left at start (210+180=30 deg)
        ang = a0 + nut_rot - back
        cx, cy = BENCH_NUT
        if t >= tn:
            wedge(img, cx, cy, 640, a0 + 180, a0 + 180 + min(60, nut_rot if t < gr else 60), alpha=95)
        put_nut(img, 6, cx, cy, R, 30 + nut_rot)
        if t >= gr + 0.35:
            trace_edges(img, 6, cx, cy, R, 30 + nut_rot, t, gr + 0.35, 0.0001)
        put_wrench(img, cx, cy, F, L, ang, scale=1.0 + 0.06 * lift)
        hx, hy = handle_end(cx, cy, L - 30, ang)
        fist(img, hx, hy, 46)
        ImageDraw.Draw(img).line([(hx + 20, hy + 20), (hx + 400, hy + 500)], fill=NMECH['top'], width=70)
        fist(img, hx, hy, 46)
        if t >= ww(self, 'circle,') + 0.1:
            chip_at(img, '60°', cx + 470, cy + 120, t, ww(self, 'circle,') + 0.1, dot=(255, 200, 40))


# 4  Early bolts were often square, because squares were easier to make by hand.
class N4(Sc):
    def hits(self):
        return [ww(self, 'square,') - 0.02, ww(self, 'squares') - 0.02, ww(self, 'make') - 0.02, ww(self, 'hand.') - 0.02]
    def events(self):
        return [(0.03, 'swipe', 0.3), (0.2, 'sizzle', 0.25)] + [(h, 'thud', 0.45) for h in self.hits()] + [(h + 0.02, 'tick', 0.4) for h in self.hits()]
    def shots(self):
        return [(0.0, 1.1, 1.16, CX, 1000)]
    def plate(self):
        return forge_plate()
    def dyn(self, img, t):
        hits = self.hits()
        # hammer phase: raise between hits, slam at each hit
        ph = 1.0
        for h in hits:
            if h - 0.35 <= t < h:
                ph = 1 - (h - t) / 0.35
            elif h <= t < h + 0.12:
                ph = 1.0
        lastp = max([h for h in hits if h <= t], default=None)
        up = 1 - ph if lastp is None or t - lastp > 0.12 else 0.0
        if lastp is None and t < hits[0] - 0.35:
            up = 1.0
        hot = 1.0 - 0.15 * len([h for h in hits if h <= t])
        put_nut(img, 4, 560, 1668, 105, 45, hot=hot)
        for k, (x, y) in enumerate(((180, 1960), (250, 1975), (1000, 1930))):
            put_nut(img, 4, x, y, 50, 45 + k * 7)
        a = P(img, NSMITH, 1140, 2480, t, 'proud' if lastp else 'smile', talk=talk_frame(t), arm_l=110 + 55 * up, arm_r=25, scale=0.95, look_dir=-1)
        hx, hy = a['hand_l']
        # hammer: handle from the hand toward the anvil top
        tgt = (575 + 60 * up, 1590 - 600 * up)
        ang = math.atan2(tgt[1] - hy, tgt[0] - hx)
        d = ImageDraw.Draw(img)
        hl = min(460, max(260, math.hypot(tgt[0] - hx, tgt[1] - hy)))
        ex, ey = hx + math.cos(ang) * hl, hy + math.sin(ang) * hl
        d.line([(hx, hy), (ex, ey)], fill=(150, 100, 55), width=26)
        px, py = -math.sin(ang), math.cos(ang)
        hw = 70
        d.polygon([(ex + px * hw - math.cos(ang) * 40, ey + py * hw - math.sin(ang) * 40), (ex + px * hw + math.cos(ang) * 40, ey + py * hw + math.sin(ang) * 40),
                   (ex - px * hw + math.cos(ang) * 40, ey - py * hw + math.sin(ang) * 40), (ex - px * hw - math.cos(ang) * 40, ey - py * hw - math.sin(ang) * 40)],
                  fill=(70, 72, 80), outline=(40, 40, 46))
        fist(img, hx, hy, 40, (246, 208, 178))
        for h in hits:
            sparks(img, 560, 1600, t, h)


# 5  But a square needs a whole quarter turn before you can grab it again.
class N5(Sc):
    def events(self):
        qt = ww(self, 'quarter') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'square') - 0.05, 'pop', 0.35), (qt, 'riser', 0.3), (qt + 0.55, 'thud', 0.6),
                (ww(self, 'again.') - 0.05, 'buzzer', 0.3)]
    def shots(self):
        return [(0.0, 1.0, 1.04, CX, 1250), (ww(self, 'quarter') - 0.1, 1.16, 1.2, 560, 1500)]
    def plate(self):
        return sink_plate()
    def dyn(self, img, t):
        sq = ww(self, 'square') - 0.05
        qt = ww(self, 'quarter') - 0.05
        ag = ww(self, 'again.') - 0.05
        R = 95
        F = nut_flat(4, R)
        L = 430
        base = 205
        if t < qt + 0.3:
            ang = base
        elif t < qt + 0.55:
            ang = base - 18 * ease_in_out((t - qt - 0.3) / 0.25)
        else:
            ang = base - 18 + 4 * math.sin((t - qt - 0.55) * 30) * max(0, 1 - (t - qt - 0.55) * 3)
        nrot = 45 + (ang - base)
        put_nut(img, 4, SINK_NUT[0], SINK_NUT[1], R, nrot)
        if t >= sq:
            ering(img, SINK_NUT[0], SINK_NUT[1], 140, 140, t, sq, col=(255, 200, 40), width=12)
        if t >= qt:
            u = clamp01((t - qt) / 0.35)
            wedge(img, SINK_NUT[0], SINK_NUT[1], 470, base + 180 - 90 * ease_out(u), base + 180, col=(240, 50, 60), alpha=105)
            chip_at(img, '90°', SINK_NUT[0] + 160, SINK_NUT[1] - 260, t, qt + 0.2, dot=(240, 50, 60))
        put_wrench(img, SINK_NUT[0], SINK_NUT[1], F, L, ang)
        hx, hy = handle_end(SINK_NUT[0], SINK_NUT[1], L - 40, ang)
        bang(img, 640, 1500, t, qt + 0.55, 80)
        if t >= ag:
            red_x(img, 600, 1420, t, ag, 110)
        P_hold(img, NPLUMB, 1060, 2440, (hx, hy), t, side='l', expr='think' if t < qt + 0.55 else 'angry',
               talk=talk_frame(t), other=30 if t < ag else 120, scale=0.95, look_dir=-1)


OCT = (560, 1000)
# 6  So why not eight sides? The corners get too flat, and the wrench slips.
class N6(Sc):
    def events(self):
        ei = ww(self, 'eight')
        sd = ww(self, 'sides?')
        dt = (sd + 0.2 - ei) / 8
        sl = ww(self, 'slips.') - 0.08
        return [(0.03, 'swipe', 0.3)] + [(ei + k * dt, 'tick', 0.4) for k in range(8)] + \
               [(ww(self, 'corners') - 0.05, 'scratch', 0.4), (ww(self, 'flat,') - 0.05, 'squeak', 0.35), (sl, 'swipe', 0.45),
                (sl + 0.35, 'thud', 0.45), (sl + 0.1, 'bloop', 0.3)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1150), (ww(self, 'corners') - 0.12, 1.14, 1.2, 600, 1100)]
    def plate(self):
        im = bench_plate(2)
        bench_props(im, 60)
        return im
    def dyn(self, img, t):
        ei = ww(self, 'eight')
        sd = ww(self, 'sides?')
        dt = (sd + 0.2 - ei) / 8
        co = ww(self, 'corners') - 0.05
        fl = ww(self, 'flat,') - 0.05
        sl = ww(self, 'slips.') - 0.08
        R = 240
        worn = clamp01((t - co) / 0.8) if t >= co else 0.0
        rot = 22.5
        put_nut(img, 8, OCT[0], OCT[1], R, rot, worn=worn * 1.4)
        trace_edges(img, 8, OCT[0], OCT[1], R, rot, t, ei, dt) if t < co else None
        if co <= t < sl:
            a = math.radians(rot)
            ering(img, OCT[0] + math.cos(a) * R * 0.95, OCT[1] + math.sin(a) * R * 0.95, 95, 95, t, co, col=(240, 40, 50), width=12)
        F = nut_flat(8, R)
        L = 560
        base = 235
        if t < sl:
            ang = base + (3 * math.sin(t * 20) if t >= fl else 0)
            put_wrench(img, OCT[0], OCT[1], F, L, ang)
            hx, hy = handle_end(OCT[0], OCT[1], L - 40, ang)
            P_hold(img, NMECH, 1100, 2600, (hx, hy), t, side='l', expr='think' if t < fl else 'nervous', talk=talk_frame(t), other=25,
                   scale=0.95, look_dir=-1)
        else:
            u = clamp01((t - sl) / 0.4)
            ang = base - 25 - 60 * ease_out(u)
            jx = OCT[0] + 260 * ease_out(u)
            jy = OCT[1] + 700 * ease_out(u) ** 1.6
            put_wrench(img, jx, jy, F, L, ang)
            P(img, NMECH, 1100, 2600, t, 'shocked', talk=talk_frame(t), arm_l=150, arm_r=150, scale=0.95, look_dir=-1)
            if t < sl + 0.5:
                d = ImageDraw.Draw(img)
                for k in range(4):
                    d.line([(OCT[0] + R * 0.9, OCT[1] - 80 + k * 50), (OCT[0] + R * 1.4, OCT[1] - 120 + k * 60)], fill=(255, 255, 255), width=10)


HYD = (430, 2020)
# 7  The biggest surprise? Many fire hydrants use a five sided nut on purpose, so regular wrenches won't fit.
class N7(Sc):
    def events(self):
        fv = ww(self, 'five') - 0.05
        rg = ww(self, 'regular') - 0.05
        return [(0.03, 'riser', 0.3), (ww(self, 'surprise?') - 0.05, 'bigpop', 0.45), (ww(self, 'hydrants') - 0.05, 'pop', 0.35),
                (fv, 'bloop', 0.4)] + [(fv + 0.1 + k * 0.13, 'tick', 0.4) for k in range(5)] + \
               [(ww(self, 'purpose,') - 0.05, 'ding', 0.35), (rg, 'rattle', 0.4), (ww(self, 'fit.') - 0.05, 'buzzer', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1200), (ww(self, 'five') - 0.15, 1.05, 1.1, CX, 1150)]
    def plate(self):
        return sidewalk_plate()
    def dyn(self, img, t):
        hy_ = ww(self, 'hydrants') - 0.05
        fv = ww(self, 'five') - 0.05
        rg = ww(self, 'regular') - 0.05
        ft = ww(self, 'fit.') - 0.05
        nx, ny = hydrant(img, HYD[0], HYD[1], 880)
        if hy_ <= t < fv:
            ering(img, nx, ny, 120, 80, t, hy_, col=(255, 200, 40), width=12)
        # firefighter + boy
        P(img, NFIRE, 980, 2440, t, 'smile' if t < ft else 'wink', talk=talk_frame(t) if t < fv else False, arm_l=150 if t < hy_ + 0.6 else 40,
          arm_r=20, scale=0.92, look_dir=-1)
        if t >= fv:
            d = ImageDraw.Draw(img)
            d.polygon([(nx, ny - 20), (CX - 170, 1050), (CX + 170, 1050)], fill=(255, 255, 255, 255))
            def inner(sq):
                r = sq.width // 2
                dd = ImageDraw.Draw(sq)
                dd.ellipse([r - 300, r - 300, r + 300, r + 300], fill=(214, 40, 40))
                dd.ellipse([r - 240, r - 240, r + 240, r + 240], fill=(235, 235, 235))
                R5 = 150
                rot5 = -90 + (25 * math.sin((t - rg) * 9) if t >= rg else 0)
                put_nut(sq, 5, r, r, R5, -90, hole=False)
                trace_edges(sq, 5, r, r, R5, -90, t, fv + 0.1, 0.13, w=14)
                if t >= rg:
                    F = nut_flat(6, R5) * 1.15
                    ang = 215 + (22 * math.sin((t - rg) * 9))
                    put_wrench(sq, r + 10 * math.sin((t - rg) * 17), r, F, 420, ang)
                    if t >= ft:
                        red_x(sq, r, r, t, ft, 150)
            lens(img, CX, 900, 330, inner, t, fv)


# 8  That's why almost all nuts and bolts have exactly six sides.
class N8(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'nuts') - 0.05, 'rattle', 0.35), (ww(self, 'six') - 0.05, 'chime', 0.4),
                (ww(self, 'sides.') + 0.15, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.05, 1.0, CX, 1152)]
    def plate(self):
        im = bench_plate(0)
        bench_props(im)
        return im
    def dyn(self, img, t):
        sx = ww(self, 'six') - 0.05
        cy = NC[1] + 6 * math.sin(t * 2)
        rot = 40 * ease_in_out(clamp01(t / 2.0))
        put_nut(img, 6, NC[0], cy, NR, rot)
        if t >= sx:
            trace_edges(img, 6, NC[0], cy, NR, rot, t, sx, 0.07)
            check(img, NC[0], cy, t, sx + 0.4, 120)
        P(img, NGIRL, 1080, 2440, t, 'happy', talk=talk_frame(t), arm_l=140 + 6 * math.sin(t * 7), arm_r=160, scale=0.95, look_dir=-1)


SCENES = [N0, N1, N2, N3, N4, N5, N6, N7, N8]


# ======================================================================================
# Why Manhole Covers Are Round (2026-12-12) - generic street hardware, no logos
# ======================================================================================
IRON = (78, 80, 88)
IRON_D = (44, 45, 52)
IRON_L = (132, 136, 146)
MGIRL = dict(PRESETS['girl'], top=(250, 130, 170), bottom=(70, 100, 180), hair_color=(80, 45, 28))
MFRIEND = dict(PRESETS['girl'], skin='brown', hair='curly', hair_color=(30, 20, 15), top=(255, 200, 70), bottom=(60, 70, 120))
MWORK = dict(PRESETS['worker'], skin='tan', hat='hardhat', hat_color=(255, 170, 30), top=(255, 120, 40), bottom=(50, 60, 80), mustache=True)
MWORK2 = dict(PRESETS['worker'], skin='brown', hat='hardhat', hat_color=(250, 240, 230), top=(60, 120, 200), bottom=(45, 50, 65))
MBOSS = dict(PRESETS['boss'], skin='light', hair='side', hair_color=(60, 45, 35), glasses=True)
MCAND = dict(PRESETS['woman'], skin='tan', hair='ponytail', hair_color=(60, 35, 25), top=(70, 110, 170), bottom=(50, 55, 70), dress=False)

_MC = {}
def cover_face(D, shape='round', rot=0.0, col=IRON):
    """Face-on (top view) manhole cover, D px across (round: diameter, square: side). Square centre = sprite centre."""
    key = (int(D), shape, round(rot % 360, 1), col)
    if key in _MC:
        return _MC[key]
    pad = int(D * 0.08) + 6
    sz = int(D + 2 * pad)
    big = sz * SS
    im = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = big / 2
    R = D * SS / 2
    m = Image.new('L', (big, big), 0)
    md = ImageDraw.Draw(m)
    if shape == 'round':
        md.ellipse([c - R, c - R, c + R, c + R], fill=255)
    else:
        md.rectangle([c - R, c - R, c + R, c + R], fill=255)
    body = Image.new('RGBA', (big, big), col + (255,))
    bd = ImageDraw.Draw(body)
    # raised diamond tread pattern
    step = max(10, int(D * SS / 11))
    for gx in range(-big, 2 * big, step):
        for gy in range(-big, 2 * big, step):
            x, y = gx + (step // 2 if (gy // step) % 2 else 0), gy
            s = step * 0.3
            bd.polygon([(x, y - s), (x + s, y), (x, y + s), (x - s, y)], fill=lt(col, 0.18))
            bd.line([(x - s, y), (x, y - s)], fill=lt(col, 0.35), width=max(1, SS * 2))
    # inner rings / border
    if shape == 'round':
        for f, w in ((0.97, 0.05), (0.62, 0.025)):
            bd.ellipse([c - R * f, c - R * f, c + R * f, c + R * f], outline=dk(col, 0.7), width=int(R * w))
        bd.ellipse([c - R * 0.58, c - R * 0.58, c + R * 0.58, c + R * 0.58], fill=col)
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            bd.line([(c + math.cos(a) * R * 0.2, c + math.sin(a) * R * 0.2), (c + math.cos(a) * R * 0.56, c + math.sin(a) * R * 0.56)],
                    fill=lt(col, 0.25), width=int(R * 0.05))
        bd.ellipse([c - R * 0.2, c - R * 0.2, c + R * 0.2, c + R * 0.2], fill=lt(col, 0.12), outline=dk(col, 0.7), width=int(R * 0.03))
    else:
        for f, w in ((0.95, 0.05), (0.6, 0.025)):
            bd.rectangle([c - R * f, c - R * f, c + R * f, c + R * f], outline=dk(col, 0.7), width=int(R * w))
        bd.rectangle([c - R * 0.56, c - R * 0.56, c + R * 0.56, c + R * 0.56], fill=col)
        bd.line([(c - R * 0.56, c - R * 0.56), (c + R * 0.56, c + R * 0.56)], fill=lt(col, 0.25), width=int(R * 0.05))
        bd.line([(c - R * 0.56, c + R * 0.56), (c + R * 0.56, c - R * 0.56)], fill=lt(col, 0.25), width=int(R * 0.05))
    # two pick holes
    for sx in (-1, 1):
        hx = c + sx * R * 0.78
        bd.rounded_rectangle([hx - R * 0.06, c - R * 0.025, hx + R * 0.06, c + R * 0.025], int(R * 0.02), fill=(20, 20, 24))
    # light from top-left
    sh = np.zeros((big, big), np.float32)
    yy, xx = np.mgrid[0:big, 0:big]
    sh = 1.08 - 0.22 * ((xx + yy) / (2 * big))
    arr = np.array(body).astype(np.float32)
    arr[..., :3] = np.clip(arr[..., :3] * sh[..., None], 0, 255)
    body = Image.fromarray(arr.astype(np.uint8))
    body.putalpha(m)
    im.alpha_composite(body)
    d = ImageDraw.Draw(im)
    if shape == 'round':
        d.ellipse([c - R, c - R, c + R, c + R], outline=IRON_D, width=int(R * 0.035))
        d.arc([c - R * 0.985, c - R * 0.985, c + R * 0.985, c + R * 0.985], 160, 290, fill=lt(col, 0.45), width=int(R * 0.02))
    else:
        d.rectangle([c - R, c - R, c + R, c + R], outline=IRON_D, width=int(R * 0.035))
        d.line([(c - R * 0.98, c + R * 0.9), (c - R * 0.98, c - R * 0.98), (c + R * 0.9, c - R * 0.98)], fill=lt(col, 0.45), width=int(R * 0.02))
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC)
    out = _down(im)
    _MC[key] = out
    return out


def put_cover(img, cx, cy, D, sq=1.0, shape='round', rot=0.0, alpha=1.0, col=IRON, shadow=0.0):
    sp = cover_face(D, shape, rot, col)
    if sq != 1.0:
        sp = sp.resize((sp.width, max(2, int(sp.height * sq))), Image.LANCZOS)
    if shadow:
        sh = Image.new('RGBA', sp.size, (0, 0, 0, 0))
        sh.putalpha(sp.getchannel('A').point(lambda v: int(v * shadow)))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        paste_at(img, sh, int(cx - sp.width / 2 + 14), int(cy - sp.height / 2 + 22))
    if alpha < 1:
        sp = sp.copy()
        sp.putalpha(sp.getchannel('A').point(lambda v: int(v * alpha)))
    paste_at(img, sp, int(cx - sp.width / 2), int(cy - sp.height / 2))


def street_ground(d, y0, cx=CX, lane=True, seed=0):
    """Asphalt road in mild perspective from y0 down, with lane paint and cracks."""
    d.rectangle([0, y0, PW, PH], fill=(88, 90, 98))
    rng = np.random.RandomState(seed)
    for _ in range(900):
        x, y = rng.randint(0, PW), rng.randint(y0, PH)
        g = rng.randint(70, 120)
        d.point((x, y), fill=(g, g, g + 6))
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(g, g, g + 6))
    if lane:
        for k in range(6):
            yy = y0 + 60 + k * 220
            d.polygon([(cx - 330 - 10 * k, yy), (cx - 300 - 10 * k, yy), (cx - 290 - 14 * k, yy + 130), (cx - 324 - 14 * k, yy + 130)], fill=(240, 210, 70))
    for k in range(5):
        x = rng.randint(100, PW - 100)
        y = rng.randint(y0 + 100, PH - 50)
        pts = [(x, y)]
        for j in range(5):
            x += rng.randint(-40, 40)
            y += rng.randint(10, 40)
            pts.append((x, y))
        d.line(pts, fill=(60, 62, 68), width=4)


@cached
def manhole_street_plate(variant=0):
    """Top-of-frame: sidewalk, storefronts, curb; below: asphalt road where the cover sits."""
    arr = vgrad(PW, PH, [(0, '#8CCBF0'), (0.3, '#DDF1FA'), (1, '#DDF1FA')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    # storefront row
    shops = [(-30, 420, (236, 196, 150), (210, 80, 70)), (420, 860, (180, 210, 225), (60, 130, 120)), (860, PW + 30, (245, 225, 175), (90, 110, 180))]
    if variant == 1:
        shops = [(-30, 520, (210, 190, 230), (230, 120, 60)), (520, PW + 30, (240, 205, 160), (70, 150, 110))]
    for (x0, x1, col, aw) in shops:
        d.rectangle([x0, 80, x1, 760], fill=col)
        d.rectangle([x0, 80, x1, 110], fill=dk(col, 0.8))
        for wx in range(int(x0) + 50, int(x1) - 120, 170):
            d.rectangle([wx, 160, wx + 120, 330], fill=(250, 250, 250))
            d.rectangle([wx + 8, 168, wx + 112, 322], fill=(130, 180, 215))
            d.line([(wx + 60, 168), (wx + 60, 322)], fill=(250, 250, 250), width=6)
        # awning + shop window
        for k in range(int((x1 - x0) / 70) + 1):
            xa = x0 + k * 70
            d.polygon([(xa, 400), (xa + 70, 400), (xa + 70, 470), (xa + 35, 500), (xa, 470)], fill=aw if k % 2 == 0 else (250, 248, 240))
        d.rectangle([x0 + 40, 520, x1 - 160, 760], fill=(90, 130, 160))
        d.line([(x0 + 60, 540), (x0 + 160, 700)], fill=(170, 210, 230), width=10)
        d.rectangle([x1 - 140, 540, x1 - 50, 760], fill=dk(col, 0.55))
    # sidewalk + curb
    d.rectangle([0, 760, PW, 900], fill=(205, 205, 198))
    for x in range(-100, PW + 200, 260):
        d.line([(x, 760), (x - 40, 900)], fill=(178, 178, 172), width=4)
    d.rectangle([0, 900, PW, 940], fill=(228, 228, 222))
    d.rectangle([0, 940, PW, 960], fill=(150, 150, 146))
    # street lamp + hydrant-free pole + planter
    d.rectangle([90, 220, 110, 900], fill=(60, 70, 80))
    d.rounded_rectangle([60, 200, 170, 240], 12, fill=(60, 70, 80))
    d.ellipse([120, 230, 170, 262], fill=(255, 240, 180))
    d.rectangle([1120, 790, 1250, 900], fill=(160, 100, 70))
    for k in range(6):
        d.ellipse([1110 + k * 22, 720 + (k % 2) * 20, 1170 + k * 22, 800], fill=(70, 150, 80))
    street_ground(d, 960, seed=variant + 3)
    # puddle + leaves
    d.ellipse([90, 2040, 380, 2120], fill=(120, 150, 175))
    d.ellipse([130, 2055, 260, 2080], fill=(170, 200, 220))
    for k, (x, y) in enumerate(((1040, 1080), (230, 1250), (1100, 2150), (640, 2230))):
        d.ellipse([x - 22, y - 10, x + 22, y + 10], fill=(200, 120, 50) if k % 2 else (220, 170, 60))
    return finish_plate(im, 0.32, 41 + variant)


def cone(img, cx, base, h=300):
    d = ImageDraw.Draw(img)
    floor_shadow(img, cx + 20, base + 8, h * 0.7, 0.35)
    w = h * 0.4
    d.rounded_rectangle([cx - w * 0.75, base - h * 0.07, cx + w * 0.75, base], 8, fill=(240, 110, 30))
    d.polygon([(cx - w * 0.55, base - h * 0.07), (cx + w * 0.55, base - h * 0.07), (cx + w * 0.1, base - h), (cx - w * 0.1, base - h)], fill=(250, 120, 35))
    for f0, f1 in ((0.32, 0.42), (0.58, 0.66)):
        def xw(f):
            return w * 0.55 - (w * 0.45) * f
        d.polygon([(cx - xw(f0), base - h * f0), (cx + xw(f0), base - h * f0), (cx + xw(f1), base - h * f1), (cx - xw(f1), base - h * f1)], fill=(250, 250, 250))
    d.line([(cx - w * 0.1, base - h), (cx - w * 0.45, base - h * 0.1)], fill=(255, 170, 100), width=6)


def hole_top(img, cx, cy, D, sq, shape='round', lip=0.1, rot=0.0):
    """Open manhole seen from above: concrete frame, lip ledge, dark shaft. D = cover size; opening = D*(1-lip)."""
    d = ImageDraw.Draw(img)
    def shp(dd, s, fill, outline=None, width=0):
        r = s / 2
        if shape == 'round':
            dd.ellipse([cx - r, cy - r * sq, cx + r, cy + r * sq], fill=fill, outline=outline, width=width)
        else:
            pts = []
            for k in range(4):
                a = math.radians(rot + 45 + k * 90)
                pts.append((cx + math.cos(a) * r * 1.4142, cy + math.sin(a) * r * 1.4142 * sq))
            dd.polygon(pts, fill=fill, outline=outline)
    shp(d, D * 1.16, (150, 150, 146))            # concrete collar
    shp(d, D * 1.03, (60, 60, 64))              # gap
    shp(d, D * 1.0, (128, 126, 120))            # lip / ledge (iron frame)
    shp(d, D * (1 - lip), (18, 16, 20))         # shaft
    # ladder rungs inside shaft
    r = D * (1 - lip) / 2
    for k in range(3):
        yy = cy - r * sq * 0.3 + k * r * sq * 0.35
        d.line([(cx - r * 0.25, yy), (cx + r * 0.25, yy)], fill=(70, 66, 60), width=max(4, int(D * 0.02)))
    return r


def hole_pit_glow(img, cx, cy, r, sq):
    sh = Image.new('RGBA', (int(r * 2.4), int(r * 2.4 * sq) + 4), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([r * 0.2, r * 0.2 * sq, r * 2.2, r * 2.2 * sq], fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(20))
    paste_at(img, sh, int(cx - r * 1.2), int(cy - r * 1.2 * sq))


def width_bar(img, x0, x1, y, t, t0, col=(240, 50, 60), tick=36, w=12):
    if t < t0:
        return
    u = ease_out(clamp01((t - t0) / 0.3))
    xm = (x0 + x1) / 2
    a, b = xm - (xm - x0) * u, xm + (x1 - xm) * u
    d = ImageDraw.Draw(img)
    for c_, ww_ in (((255, 255, 255), w + 10), (col, w)):
        d.line([(a, y), (b, y)], fill=c_, width=ww_)
        d.line([(a, y - tick), (a, y + tick)], fill=c_, width=ww_)
        d.line([(b, y - tick), (b, y + tick)], fill=c_, width=ww_)


def edge_bar(img, cx, cy, L, ang, th, col=IRON, sq=1.0, alpha=1.0):
    """A lid tipped up on its edge, seen from above: a thick bar of length L at angle ang (deg)."""
    a = math.radians(ang)
    ux, uy = math.cos(a) * L / 2, math.sin(a) * L / 2 * sq
    nx, ny = -math.sin(a) * th / 2, math.cos(a) * th / 2 * sq
    pts = [(cx - ux + nx, cy - uy + ny), (cx + ux + nx, cy + uy + ny), (cx + ux - nx, cy + uy - ny), (cx - ux - nx, cy - uy - ny)]
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.polygon([(p[0] + 18, p[1] + 26) for p in pts], fill=(0, 0, 0, int(90 * alpha)))
    lay = lay.filter(ImageFilter.GaussianBlur(10))
    d = ImageDraw.Draw(lay)
    d.polygon(pts, fill=col + (int(255 * alpha),), outline=IRON_D + (int(255 * alpha),))
    d.line([pts[0], pts[1]], fill=lt(col, 0.4) + (int(255 * alpha),), width=6)
    img.alpha_composite(lay)


@cached
def cutaway_plate():
    """Side cross-section of a street: asphalt, soil layers, concrete shaft with a lip; sky above."""
    arr = vgrad(PW, PH, [(0, '#8CCBF0'), (0.25, '#DDF1FA'), (0.26, '#DDF1FA'), (1, '#DDF1FA')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    # background buildings
    for (x0, x1, top, col) in ((-20, 300, 260, (225, 190, 150)), (300, 620, 340, (190, 210, 225)), (620, 960, 220, (240, 220, 180)), (960, PW + 20, 300, (210, 180, 210))):
        d.rectangle([x0, top, x1, 900], fill=col)
        for wy in range(top + 50, 860, 130):
            for wx in range(int(x0) + 40, int(x1) - 80, 110):
                d.rectangle([wx, wy, wx + 70, wy + 90], fill=(120, 170, 210))
    GY = 900
    d.rectangle([0, GY, PW, GY + 70], fill=(70, 72, 80))         # asphalt
    d.rectangle([0, GY + 70, PW, GY + 110], fill=(150, 140, 120))  # gravel
    for x in range(0, PW, 18):
        d.ellipse([x, GY + 78 + (x * 7) % 20, x + 12, GY + 90 + (x * 7) % 20], fill=(120, 110, 95))
    d.rectangle([0, GY + 110, PW, PH], fill=(150, 105, 70))         # soil
    rng = np.random.RandomState(4)
    for _ in range(140):
        x, y = rng.randint(0, PW), rng.randint(GY + 130, PH)
        r = rng.randint(6, 22)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(125, 88, 58))
    for y in (1500, 1900):
        d.line([(0, y), (PW, y + 30)], fill=(130, 92, 60), width=8)
    # roots / pipe
    d.rounded_rectangle([0, 2000, PW, 2120], 40, fill=(150, 150, 160))
    d.rectangle([0, 2010, PW, 2030], fill=(185, 185, 195))
    return finish_plate(im, 0.3, 77)


GY = 900
SHAFT = (CX, 330, 70)   # centre x, opening half-width, wall thickness


def shaft_walls(img, cx=CX, half=330, wall=70, lip=46):
    """Cutaway shaft: lid recess (GY..GY+60, half+lip wide), ledge = lip at GY+60, shaft below (half wide)."""
    d = ImageDraw.Draw(img)
    R = GY + 60
    d.rectangle([cx - half - lip, GY, cx + half + lip, R], fill=(25, 22, 26))
    d.rectangle([cx - half, R, cx + half, PH], fill=(25, 22, 26))
    for sx in (-1, 1):
        xi, xl, xo = cx + sx * half, cx + sx * (half + lip), cx + sx * (half + lip + wall)
        d.rectangle([min(xi, xo), R, max(xi, xo), PH], fill=(170, 168, 160))
        d.rectangle([min(xl, xo), GY - 2, max(xl, xo), R], fill=(120, 118, 112))
        d.rectangle([min(xi, xl), R, max(xi, xl), R + 12], fill=(205, 203, 195))
        for y in range(R + 140, PH, 140):
            d.line([(min(xi, xo), y), (max(xi, xo), y)], fill=(140, 138, 130), width=4)
    for y in range(R + 160, PH, 150):
        d.line([(cx - 120, y), (cx + 120, y)], fill=(120, 100, 70), width=14)
    d.line([(cx - 120, R + 120), (cx - 120, PH)], fill=(110, 90, 60), width=12)
    d.line([(cx + 120, R + 120), (cx + 120, PH)], fill=(110, 90, 60), width=12)


def lid_side(img, cx, y_bottom, w, th=56, tilt=0.0, col=IRON):
    """Lid seen edge-on in the cutaway: a slab of width w, bottom at y_bottom, rotated by tilt (deg)."""
    a = math.radians(tilt)
    pts0 = [(-w / 2, -th), (w / 2, -th), (w / 2, 0), (-w / 2, 0)]
    pts = [(cx + x * math.cos(a) - y * math.sin(a), y_bottom + x * math.sin(a) + y * math.cos(a)) for x, y in pts0]
    d = ImageDraw.Draw(img)
    d.polygon(pts, fill=col, outline=(240, 240, 240), width=6)
    top0 = pts[0]
    top1 = pts[1]
    d.line([top0, top1], fill=lt(col, 0.4), width=8)
    for k in range(1, 9):
        f = k / 9
        x = top0[0] + (top1[0] - top0[0]) * f
        y = top0[1] + (top1[1] - top0[1]) * f
        d.line([(x - 6, y + 2), (x + 6, y + 2)], fill=lt(col, 0.2), width=6)


@cached
def office_mh_plate():
    im = Image.new('RGBA', (PW, PH), (232, 228, 220))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 120], fill=(245, 245, 242))
    window(d, 90, 230, 760, 1000, 'city', (210, 210, 215))
    # bookshelf right
    d.rectangle([860, 200, 1240, 1250], fill=(150, 105, 70))
    for k, y in enumerate((330, 560, 790, 1020)):
        d.rectangle([880, y, 1220, y + 20], fill=(120, 80, 50))
        x = 895
        cols = [(200, 70, 60), (60, 120, 190), (240, 190, 60), (90, 160, 100), (160, 90, 170), (230, 120, 60)]
        j = 0
        while x < 1190:
            bw = 24 + (j * 13 + k * 7) % 22
            bh = 120 + (j * 31 + k * 11) % 70
            d.rectangle([x, y - bh, x + bw, y], fill=cols[(j + k) % len(cols)])
            x += bw + 5
            j += 1
    # plant
    d.rectangle([60, 1150, 200, 1330], fill=(210, 120, 80))
    for a in range(-70, 71, 20):
        r = math.radians(a - 90)
        d.ellipse([130 + math.cos(r) * 120 - 34, 1110 + math.sin(r) * 170 - 70, 130 + math.cos(r) * 120 + 34, 1110 + math.sin(r) * 170 + 70], fill=(60, 150, 80))
    d.rectangle([0, 1330, PW, PH], fill=(120, 110, 125))
    for k in range(-8, 9):
        d.line([(CX + k * 70, 1330), (CX + k * 260, PH)], fill=(108, 98, 114), width=4)
    return finish_plate(im, 0.33, 23)


def interview_desk(img, y=1880):
    d = ImageDraw.Draw(img)
    floor_shadow(img, CX, y + 420, 900, 0.3)
    d.rectangle([60, y, PW - 60, y + 46], fill=(190, 140, 95))
    d.line([(60, y), (PW - 60, y)], fill=(225, 185, 140), width=6)
    d.rectangle([90, y + 46, PW - 90, PH], fill=(150, 105, 70))
    d.rectangle([140, y + 90, 560, y + 300], outline=(125, 85, 55), width=6)
    d.rectangle([740, y + 90, 1160, y + 300], outline=(125, 85, 55), width=6)
    # laptop (generic) + mug + papers
    d.polygon([(980, y - 10), (1200, y - 10), (1182, y - 180), (998, y - 180)], fill=(70, 75, 90))
    d.polygon([(1008, y - 28), (1172, y - 28), (1160, y - 165), (1020, y - 165)], fill=(150, 200, 235))
    d.rectangle([960, y - 12, 1220, y + 4], fill=(120, 125, 140))
    d.rounded_rectangle([200, y - 110, 290, y], 12, fill=(240, 240, 240), outline=(170, 170, 170), width=4)
    d.arc([270, y - 90, 330, y - 30], 270, 90, fill=(240, 240, 240), width=12)
    d.polygon([(420, y - 6), (640, y - 6), (660, y - 40), (440, y - 40)], fill=(250, 250, 250), outline=(200, 200, 200))


def speech_card(img, cx, cy, w, h, t, t0, inner):
    """Card / thought bubble holding a drawing (inner(img, cx, cy, s))."""
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 2)
    ww_, hh = w * u, h * u
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([cx - ww_ / 2 + 12, cy - hh / 2 + 18, cx + ww_ / 2 + 12, cy + hh / 2 + 18], 40, fill=(0, 0, 0, 70))
    lay = lay.filter(ImageFilter.GaussianBlur(12))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - ww_ / 2, cy - hh / 2, cx + ww_ / 2, cy + hh / 2], 40, fill=(255, 255, 255), outline=(40, 40, 50), width=6)
    if u > 0.6:
        inner(img, cx, cy, u)


def qmark(img, x, y, t, t0, s=1.0, col=(255, 200, 40)):
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 2)
    f = font(int(150 * s * u) + 4)
    d = ImageDraw.Draw(img)
    d.text((x, y + 8 * math.sin(t * 6)), '?', font=f, fill=col, stroke_width=8, stroke_fill=(40, 40, 50), anchor='mm')


# ---------------------------------------------------------------- scenes
HC = (CX, 1030)     # hero cover centre (street top view)
HD = 1060            # hero cover diameter
HSQ = 0.7          # perspective squash


# 0  Why are manhole covers almost always round?
class M0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (ww(self, 'manhole') - 0.05, 'thud', 0.45), (ww(self, 'covers') - 0.02, 'pop', 0.3),
                (ww(self, 'always') - 0.05, 'swipe', 0.3), (ww(self, 'round?') - 0.03, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.08, CX, 1120)]
    def plate(self):
        im = manhole_street_plate(0)
        return im
    def dyn(self, img, t):
        mh = ww(self, 'manhole') - 0.05
        al = ww(self, 'always') - 0.05
        rd = ww(self, 'round?') - 0.03
        cy = HC[1]
        cone(img, 120, 1480, 260)
        put_cover(img, HC[0], cy, HD, HSQ, rot=t * 6, shadow=0.5)
        ering(img, HC[0], cy, HD / 2 + 22, HD / 2 * HSQ + 30, t, -0.35, col=(240, 40, 50), width=16)
        if t >= al:
            # dashed tracer running around the rim
            d = ImageDraw.Draw(img)
            u = clamp01((t - al) / 0.8)
            for k in range(int(36 * u)):
                a0 = math.radians(k * 10 - 90)
                a1 = math.radians(k * 10 - 84)
                rx, ry = HD / 2 + 10, HD / 2 * HSQ + 8
                d.line([(HC[0] + math.cos(a0) * rx, cy + math.sin(a0) * ry), (HC[0] + math.cos(a1) * rx, cy + math.sin(a1) * ry)],
                       fill=(255, 214, 60), width=14)
        if t >= rd:
            d = ImageDraw.Draw(img)
            for k in range(4):
                a = math.radians(k * 90 + 45 + t * 30)
                glint(d, HC[0] + math.cos(a) * HD * 0.53, cy + math.sin(a) * HD * 0.53 * HSQ, 30 + 8 * math.sin(t * 9 + k))
        shocked = t >= mh + 0.2
        P(img, MGIRL, 1010, 2560, t, 'shocked' if t >= rd else ('think' if not shocked else 'nervous'),
          talk=talk_frame(t) if t > 0.05 else False, arm_l=128 + 5 * math.sin(t * 7), arm_r=150 if t >= rd else 25, scale=0.95, look_dir=-1)


# 1  It's not just because circles look nice.
class M1(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'not') - 0.05, 'buzzer', 0.22), (ww(self, 'circles') - 0.05, 'chime', 0.35),
                (ww(self, 'nice.') - 0.02, 'party', 0.3), (ww(self, 'nice.') + 0.3, 'buzzer', 0.3)]
    def shots(self):
        return [(0.0, 1.02, 1.1, CX, 1180)]
    def plate(self):
        return manhole_street_plate(1)
    def dyn(self, img, t):
        nt = ww(self, 'not') - 0.05
        ci = ww(self, 'circles') - 0.05
        nc = ww(self, 'nice.') - 0.02
        cy = 1040
        put_cover(img, CX, cy, 760, 0.6, rot=-t * 8, shadow=0.5)
        d = ImageDraw.Draw(img)
        if t >= ci:
            for k in range(7):
                a = math.radians(k * 51 + t * 40)
                glint(d, CX + math.cos(a) * 470, cy + math.sin(a) * 300, 22 + 10 * math.sin(t * 8 + k), (255, 250, 200))
            # heart sparkles float up
            for k in range(3):
                ph = ((t - ci) * 0.8 + k / 3) % 1
                hx, hy = CX - 300 + k * 300, cy - 200 - 260 * ph
                r = 34
                col = (240, 90, 140)
                d.ellipse([hx - r, hy - r * 0.8, hx, hy + r * 0.2], fill=col)
                d.ellipse([hx, hy - r * 0.8, hx + r, hy + r * 0.2], fill=col)
                d.polygon([(hx - r * 0.95, hy - r * 0.2), (hx + r * 0.95, hy - r * 0.2), (hx, hy + r * 0.9)], fill=col)
        if t >= nc + 0.3:
            red_x(img, CX, cy, t, nc + 0.3, 220)
        P(img, MFRIEND, 300, 2560, t, 'happy' if t < nc + 0.3 else 'sad', talk=False, arm_l=150 + 10 * math.sin(t * 9) if t >= ci else 30,
          arm_r=140 if t >= ci else 20, scale=0.9, look_dir=1, phase=1.0)
        P(img, MGIRL, 1010, 2560, t, 'smile' if t < nt + 0.2 else ('think' if t < nc + 0.3 else 'wink'), talk=talk_frame(t),
          arm_l=150 + 18 * math.sin(t * 14) if t >= nt else 30, arm_r=20, scale=0.92, look_dir=-1)


# 2  The lid rests on a little lip, so the hole is a bit smaller than the lid.
class M2(Sc):
    def events(self):
        rs = ww(self, 'rests') - 0.05
        return [(0.03, 'swipe', 0.3), (rs + 0.35, 'thud', 0.6), (ww(self, 'lip,') - 0.05, 'pop', 0.4),
                (ww(self, 'hole') - 0.05, 'swipe', 0.3), (ww(self, 'smaller') - 0.05, 'tick', 0.45), (ww(self, 'lid.', 1) - 0.05, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1100), (ww(self, 'little') - 0.1, 1.2, 1.25, 420, 1050)]
    def plate(self):
        im = cutaway_plate()
        shaft_walls(im)
        return im
    def dyn(self, img, t):
        rs = ww(self, 'rests') - 0.05
        lp = ww(self, 'lip,') - 0.05
        ho = ww(self, 'hole') - 0.05
        sm = ww(self, 'smaller') - 0.05
        li = ww(self, 'lid.', 1) - 0.05
        half, lip = 330, 46
        lw = 2 * (half + lip) - 8
        u = ease_out(clamp01((t - 0.0) / max(0.1, rs + 0.35)))
        lw = 2 * (half + lip) - 10
        yb = GY + 60 - 560 * (1 - u)
        lid_side(img, CX, yb, lw, 60, tilt=0, col=(128, 132, 144))
        if t >= lp:
            for sx in (-1, 1):
                ering(img, CX + sx * (half + lip / 2), GY + 66, 70, 60, t, lp, col=(255, 200, 40), width=12)
        if t >= ho:
            width_bar(img, CX - half, CX + half, GY + 250, t, ho, col=(240, 50, 60))
        if t >= sm:
            width_bar(img, CX - lw / 2, CX + lw / 2, GY - 160, t, li - 0.25 if li - 0.25 > sm else sm + 0.2, col=(60, 190, 90))
        # worker standing on the street, left
        a = P(img, MWORK, 1090, GY + 10, t, 'smile' if t < lp else 'proud', talk=talk_frame(t), arm_l=95 if t >= lp else 40, arm_r=20,
              scale=0.62, look_dir=-1)


SQ = (CX, 1000)
SQD = 760
SQS = 0.62


# 3  Now try a square lid. Tip it up, turn it diagonally, and it drops right in.
class M3(Sc):
    def events(self):
        tp = ww(self, 'Tip') - 0.05
        tn = ww(self, 'turn') - 0.05
        dr = ww(self, 'drops') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'square') - 0.05, 'pop', 0.4), (tp, 'squeak', 0.35), (tn, 'rattle', 0.4),
                (ww(self, 'diagonally,') + 0.2, 'tick', 0.45), (dr, 'swipe', 0.45), (dr + 0.45, 'boom', 0.55), (ww(self, 'in.') + 0.1, 'buzzer', 0.3)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1150), (ww(self, 'drops') - 0.1, 1.12, 1.18, CX, 1080)]
    def plate(self):
        im = manhole_street_plate(1)
        hole_top(im, SQ[0], SQ[1], SQD, SQS, 'square', lip=0.12)
        cone(im, 160, 1320, 280)
        cone(im, 1140, 1330, 280)
        return im
    def dyn(self, img, t):
        sq = ww(self, 'square') - 0.05
        tp = ww(self, 'Tip') - 0.05
        tn = ww(self, 'turn') - 0.05
        dg = ww(self, 'diagonally,') + 0.2
        dr = ww(self, 'drops') - 0.05
        cx, cy = SQ
        if t < tp:
            lift = 1 - ease_out(clamp01((t - sq) / 0.35)) if t >= sq else 1.0
            put_cover(img, cx, cy - 40 - 300 * lift, SQD, SQS, 'square', shadow=0.5)
        elif t < tn:
            u = ease_in_out(clamp01((t - tp) / 0.45))
            th = SQD * (1 - u) + 70 * u
            if u < 0.98:
                sp = cover_face(SQD, 'square')
                sp = sp.resize((sp.width, max(4, int(sp.height * SQS * (1 - u) + 70))), Image.LANCZOS)
                paste_at(img, sp, int(cx - sp.width / 2), int(cy - 40 - sp.height / 2))
            else:
                edge_bar(img, cx, cy - 40, SQD, 0, 70, sq=1.0)
        elif t < dr:
            u = ease_in_out(clamp01((t - tn) / max(0.2, dg - tn)))
            ang = 45 * u
            # effective on-screen angle in the squashed view
            edge_bar(img, cx, cy - 40 * (1 - u), SQD, math.degrees(math.atan2(math.sin(math.radians(ang)) * SQS, math.cos(math.radians(ang)))), 70)
            if t >= dg:
                d = ImageDraw.Draw(img)
                o = SQD * (1 - 0.12) / 2
                for k in range(12):
                    f0, f1 = k / 12, (k + 0.5) / 12
                    p0 = (cx - o + 2 * o * f0, cy - o * SQS + 2 * o * SQS * f0)
                    p1 = (cx - o + 2 * o * f1, cy - o * SQS + 2 * o * SQS * f1)
                    d.line([p0, p1], fill=(255, 214, 60), width=10)
        else:
            u = clamp01((t - dr) / 0.45)
            s = 1 - 0.7 * u * u
            if u < 1:
                lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
                edge_bar(lay, cx, cy + 40 * u, SQD * s, math.degrees(math.atan2(SQS, 1.0)), 70 * s, col=dk(IRON, 1 - 0.6 * u))
                img.alpha_composite(lay)
            bang(img, cx, cy, t, dr + 0.45, 120, (255, 255, 255))
        if t >= ww(self, 'in.') + 0.1:
            red_x(img, cx, cy, t, ww(self, 'in.') + 0.1, 160)
        P(img, MWORK, 1000, 2600, t, 'think' if t < dr + 0.45 else 'shocked', talk=talk_frame(t),
          arm_l=120 + 8 * math.sin(t * 8) if t < dr else 160, arm_r=30 if t < dr else 160, scale=0.92, look_dir=-1)
        P(img, MGIRL, 280, 2600, t, 'smile' if t < dr + 0.45 else 'shocked', talk=False, arm_l=20, arm_r=40 if t < dr + 0.45 else 150,
          scale=0.85, look_dir=1, phase=2.0)


# 4  A circle is the same width every way you turn it, so it can never fall through.
class M4(Sc):
    def events(self):
        tn = ww(self, 'turn') - 0.05
        nv = ww(self, 'never') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'circle') - 0.05, 'pop', 0.4), (ww(self, 'same') - 0.05, 'tick', 0.4),
                (ww(self, 'width') - 0.05, 'tick', 0.4), (tn, 'rattle', 0.4), (nv, 'thud', 0.55), (ww(self, 'through.') - 0.02, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1150)]
    def plate(self):
        im = manhole_street_plate(0)
        hole_top(im, SQ[0], SQ[1], SQD, SQS, 'round', lip=0.12)
        cone(im, 160, 1320, 280)
        return im
    def dyn(self, img, t):
        sm = ww(self, 'same') - 0.05
        tn = ww(self, 'turn') - 0.05
        nv = ww(self, 'never') - 0.05
        th_ = ww(self, 'through.') - 0.02
        cx, cy = SQ
        if t < sm:
            put_cover(img, cx, cy - 300 + 260 * ease_out(clamp01(t / 0.5)), SQD, SQS, 'round', rot=t * 20, shadow=0.5)
            ang = 0
        else:
            ang = (t - sm) * 70 if t < nv else (nv - sm) * 70
            ea = math.degrees(math.atan2(math.sin(math.radians(ang)) * SQS, math.cos(math.radians(ang))))
            bob = 18 * math.sin((t - sm) * 7) if t < nv else 0
            edge_bar(img, cx, cy - 60 + bob, SQD, ea, 70)
            # contact points stay on the lip
            d = ImageDraw.Draw(img)
            a = math.radians(ang)
            for s in (-1, 1):
                px, py = cx + s * math.cos(a) * SQD / 2, cy - 60 + bob + s * math.sin(a) * SQD / 2 * SQS
                d.ellipse([px - 26, py - 26, px + 26, py + 26], fill=(60, 200, 100), outline=(255, 255, 255), width=6)
            width_bar(img, cx - SQD / 2, cx + SQD / 2, cy + SQD / 2 * SQS + 90, t, sm, col=(60, 190, 90))
        if t >= nv:
            check(img, cx, cy - 60, t, th_, 110)
        P(img, MGIRL, 1010, 2600, t, 'think' if t < nv else 'happy', talk=talk_frame(t),
          arm_l=120 + 8 * math.sin(t * 6), arm_r=20 if t < nv else 160, scale=0.92, look_dir=-1)


# 5  And these lids are heavy, often over a hundred pounds of iron.
class M5(Sc):
    def events(self):
        hv = ww(self, 'heavy,') - 0.05
        return [(0.03, 'swipe', 0.3), (hv, 'thud', 0.6), (hv + 0.5, 'squeak', 0.3), (ww(self, 'hundred') - 0.05, 'pop', 0.4),
                (ww(self, 'iron.') - 0.05, 'thud', 0.5)]
    def shots(self):
        return [(0.0, 1.05, 1.12, CX, 1350)]
    def plate(self):
        im = manhole_street_plate(1)
        hole_top(im, 470, 1880, 560, 0.5, 'round', lip=0.12)
        cone(im, 1180, 1500, 300)
        return im
    def dyn(self, img, t):
        hv = ww(self, 'heavy,') - 0.05
        hu = ww(self, 'hundred') - 0.05
        # lid lifted on its edge by worker with a hook: shown as a tilted ellipse
        strain = t >= hv
        lift = 0.0 if t < hv else min(1.0, (t - hv) / 1.2) * (0.6 + 0.1 * math.sin(t * 20))
        lx, ly = 560, 1650 - 120 * lift
        sp = cover_face(560, 'round')
        sp = sp.resize((sp.width, int(sp.height * (0.5 + 0.35 * lift))), Image.LANCZOS).rotate(-8 * lift, resample=Image.BICUBIC, expand=True)
        floor_shadow(img, lx + 30, 1900, 500, 0.45)
        paste_at(img, sp, int(lx - sp.width / 2), int(ly - sp.height / 2))
        a = P(img, MWORK2, 1000, 2420, t, 'nervous' if strain else 'smile', talk=talk_frame(t), arm_l=60 + 18 * lift, arm_r=70 + 18 * lift,
              scale=0.9, look_dir=-1, bob=0.4 if strain else 1.0)
        # lifting hook from hand to the lid's pick hole
        d = ImageDraw.Draw(img)
        hx, hy = a['hand_l']
        tx, ty = lx + 210, ly - 10
        d.line([(hx, hy), (tx, ty)], fill=(60, 60, 66), width=14)
        d.arc([tx - 30, ty - 10, tx + 10, ty + 40], 90, 270, fill=(60, 60, 66), width=12)
        if strain:
            sweat(img, a['head'][0] + 20, a['head'][1] - 150, t, hv)
            for k in range(3):
                x = a['head'][0] - 170 + k * 170
                d.line([(x, a['head'][1] - 210 - 10 * math.sin(t * 30 + k)), (x + 12, a['head'][1] - 260)], fill=(255, 255, 255), width=10)
        if t >= hu:
            chip_at(img, '100+ lb', 560, 1150, t, hu, dot=(240, 90, 60))


# 6  A round one can just be rolled, like a giant coin.
class M6(Sc):
    def events(self):
        rl = ww(self, 'rolled,') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'round') - 0.05, 'pop', 0.35), (rl, 'swipe', 0.45), (rl + 0.1, 'rattle', 0.35),
                (ww(self, 'coin.') - 0.05, 'cash', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1250)]
    def plate(self):
        im = manhole_street_plate(0)
        cone(im, 1180, 1420, 260)
        return im
    def dyn(self, img, t):
        rl = ww(self, 'rolled,') - 0.05
        co = ww(self, 'coin.') - 0.05
        # cover on its edge, rolling right-to-left across the road (front view = disc)
        D = 780
        x0, x1 = 860, 400
        u = clamp01((t - rl + 0.2) / max(0.5, self.dur - rl))
        x = x0 + (x1 - x0) * u
        roll = -(x - x0) / (D / 2) * 57.3
        floor = 2200
        cyc = floor - D / 2
        floor_shadow(img, x, floor + 6, D * 0.5, 0.45)
        sp = cover_face(D, 'round', rot=roll)
        sp = sp.resize((int(sp.width * 0.5), sp.height), Image.LANCZOS)
        paste_at(img, sp, int(x - sp.width / 2), int(cyc - sp.height / 2))
        if t >= rl:
            speed_lines(img, x + 230, cyc, 160, t, n=5)
            d = ImageDraw.Draw(img)
            for k in range(4):
                yy = cyc - 200 + k * 130
                d.line([(x + 170, yy), (x + 330 + 40 * math.sin(t * 20 + k), yy)], fill=(255, 255, 255), width=10)
        a = P(img, MWORK, x + 360, 2560, t, 'happy', talk=talk_frame(t), arm_l=110, arm_r=30, scale=0.88, look_dir=-1)
        if t >= co:
            # giant coin pop for comparison
            u2 = ease_back(clamp01((t - co) / 0.3), 2)
            r = 140 * u2
            cx_, cy_ = 300, 1050
            d = ImageDraw.Draw(img)
            d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=(240, 190, 60), outline=(170, 120, 30), width=10)
            d.ellipse([cx_ - r * 0.75, cy_ - r * 0.75, cx_ + r * 0.75, cy_ + r * 0.75], outline=(255, 225, 120), width=8)
            glint(d, cx_ + r * 0.5, cy_ - r * 0.5, 30)
            d.text((cx_, cy_), '¢', font=font(max(10, int(170 * u2))), fill=(170, 120, 30), anchor='mm')


# 7  Plus, workers never have to line up any corners to put it back.
class M7(Sc):
    def events(self):
        pb = ww(self, 'back.') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'workers') - 0.05, 'pop', 0.35), (ww(self, 'line') - 0.05, 'tick', 0.4),
                (ww(self, 'corners') - 0.05, 'buzzer', 0.25), (pb - 0.25, 'swipe', 0.35), (pb + 0.15, 'thud', 0.6), (pb + 0.3, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1150)]
    def plate(self):
        im = manhole_street_plate(1)
        hole_top(im, SQ[0], SQ[1], SQD, SQS, 'round', lip=0.12)
        cone(im, 160, 1320, 280)
        cone(im, 1140, 1330, 280)
        return im
    def dyn(self, img, t):
        cn = ww(self, 'corners') - 0.05
        pb = ww(self, 'back.') - 0.05
        cx, cy = SQ
        land = pb + 0.15
        if t < land:
            u = clamp01((t - 0.0) / max(0.3, land))
            put_cover(img, cx, cy - 330 * (1 - ease_in_out(u)) - 10, SQD, SQS, 'round', rot=t * 140, shadow=0.45)
        else:
            put_cover(img, cx, cy, SQD, SQS, 'round', rot=land * 140)
            check(img, cx + 300, cy - 260, t, pb + 0.3, 90)
        if cn <= t < pb - 0.2:
            # little crossed-out square corner icon
            d = ImageDraw.Draw(img)
            u = ease_back(clamp01((t - cn) / 0.25), 2)
            s = 120 * u
            x0, y0 = 1010, 640
            d.rectangle([x0 - s, y0 - s, x0 + s, y0 + s], outline=(255, 255, 255), width=14)
            for (px, py) in ((x0 - s, y0 - s), (x0 + s, y0 - s), (x0 - s, y0 + s), (x0 + s, y0 + s)):
                d.ellipse([px - 20, py - 20, px + 20, py + 20], fill=(255, 214, 60))
            red_x(img, x0, y0, t, cn + 0.15, 110)
        P(img, MWORK, 1010, 2600, t, 'smile' if t < land else 'proud', talk=talk_frame(t), arm_l=130 if t < land else 160,
          arm_r=20, scale=0.92, look_dir=-1)
        P(img, MWORK2, 290, 2600, t, 'happy', talk=False, arm_l=20, arm_r=40 if t < land else 160, scale=0.88, look_dir=1, phase=1.5)


# 8  The biggest surprise? Microsoft famously asked this as a job interview question.
class M8(Sc):
    def events(self):
        return [(0.03, 'riser', 0.3), (ww(self, 'surprise?') - 0.05, 'bigpop', 0.45), (ww(self, 'Microsoft') - 0.05, 'swipe', 0.35),
                (ww(self, 'asked') - 0.05, 'pop', 0.4), (ww(self, 'job') - 0.05, 'tick', 0.4), (ww(self, 'question.') - 0.02, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1250), (ww(self, 'asked') - 0.1, 1.08, 1.12, CX, 1200)]
    def plate(self):
        return office_mh_plate()
    def dyn(self, img, t):
        ak = ww(self, 'asked') - 0.05
        qu = ww(self, 'question.') - 0.02
        # interviewer (back right) and candidate (front left)
        P(img, MBOSS, 700, 2500, t, 'smile' if t < ak else 'wink', talk=talk_frame(t) if t < qu else False,
          arm_l=120 if t >= ak else 30, arm_r=20, scale=0.92, look_dir=-1)
        interview_desk(img, 1960)
        a = P(img, MCAND, 330, 2700, t, 'smile' if t < ak else ('think' if t < qu else 'shocked'), talk=False,
              arm_l=20, arm_r=40 if t < qu else 150, scale=0.92, look_dir=1, phase=1.0)
        def inner(im, cx, cy, u):
            put_cover(im, cx, cy + 10, 300, 0.62, rot=t * 20)
            qmark(im, cx + 200, cy - 110, t, ak + 0.2, 0.7)
        speech_card(img, 760, 920, 520, 380, t, ak, inner)
        if t >= ak:
            d = ImageDraw.Draw(img)
            d.polygon([(860, 1110), (930, 1110), (960, 1240)], fill=(255, 255, 255), outline=(40, 40, 50))
        if t >= qu:
            qmark(img, a['head'][0] + 160, a['head'][1] - 260, t, qu, 0.9, (255, 255, 255))


# 9  So now you know why manhole covers are almost always round.
class M9(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'manhole') - 0.05, 'thud', 0.45), (ww(self, 'round.') - 0.05, 'chime', 0.4),
                (ww(self, 'round.') + 0.3, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.06, 1.0, CX, 1120)]
    def plate(self):
        return manhole_street_plate(0)
    def dyn(self, img, t):
        rd = ww(self, 'round.') - 0.05
        cone(img, 120, 1480, 260)
        put_cover(img, HC[0], HC[1], HD, HSQ, rot=t * 6, shadow=0.5)
        if t >= rd:
            check(img, HC[0] + 380, HC[1] - 300, t, rd + 0.3, 100)
        P(img, MGIRL, 1010, 2560, t, 'happy' if t < rd else 'proud', talk=talk_frame(t), arm_l=130 + 5 * math.sin(t * 7),
          arm_r=160 if t >= rd else 25, scale=0.95, look_dir=-1)
        P(img, MWORK, 260, 2600, t, 'smile', talk=False, arm_l=20, arm_r=150 if t >= rd else 30, scale=0.85, look_dir=1, phase=2.0)


SCENES = [M0, M1, M2, M3, M4, M5, M6, M7, M8, M9]


# ======================================================================================
# The real Flamin' Hot Cheetos story (2026-12-13) - generic puffs and bags, no logos/mascots
# ======================================================================================
PUFF_O = (246, 142, 36)
PUFF_R = (214, 38, 30)
PUFF_PALE = (238, 214, 160)
FJAN = dict(PRESETS['worker'], skin='tan', hair='short', hair_color=(35, 25, 20), hat='cap', hat_color=(50, 70, 110),
            top=(95, 120, 150), bottom=(70, 85, 110), mustache=True)
FGIRL = dict(PRESETS['girl'], top=(250, 120, 170), bottom=(70, 100, 180), hair_color=(80, 45, 28))
FFRIEND = dict(PRESETS['girl'], skin='brown', hair='curly', hair_color=(30, 20, 15), top=(255, 200, 70), bottom=(60, 70, 120))
FCEO = dict(PRESETS['boss'], skin='light', hair='side', hair_color=(120, 120, 125), glasses=True)
FTEAM1 = dict(PRESETS['woman'], skin='light', hair='long', hair_color=(150, 90, 40), top=(70, 120, 200), bottom=(50, 55, 70), dress=False)
FTEAM2 = dict(PRESETS['scientist'], skin='brown', hair='short', hair_color=(30, 25, 20))
FTEAM3 = dict(PRESETS['boss'], skin='tan', hair='short', hair_color=(50, 35, 25), top=(150, 60, 60), tie=(240, 200, 60))

_PF = {}
def puff(L=400, col=PUFF_O, seed=1, dust=True):
    """Generic curly corn puff: lumpy, bent, with seasoning specks."""
    key = (int(L), col, seed, dust)
    if key in _PF:
        return _PF[key]
    rng = np.random.RandomState(seed)
    w, h = int(L * 1.15), int(L * 0.75)
    im, d = _ss(w, h)
    s = SS
    pts = []
    n = 26
    bend = rng.uniform(0.18, 0.3)
    for k in range(n):
        u = k / (n - 1)
        x = (0.1 + 0.8 * u) * w * s
        y = (0.55 - bend * math.sin(u * math.pi) * 1.4 + 0.06 * math.sin(u * 11 + seed)) * h * s
        pts.append((x, y))
    rads = [L * s * (0.11 + 0.05 * rng.rand()) * (0.75 + 0.25 * math.sin(k / (n - 1) * math.pi)) for k in range(n)]
    for (x, y), r in zip(pts, rads):
        d.ellipse([x - r * 1.08, y - r * 1.08 + 4 * s, x + r * 1.08, y + r * 1.08 + 4 * s], fill=dk(col, 0.7))
    for (x, y), r in zip(pts, rads):
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    for (x, y), r in zip(pts, rads):
        d.ellipse([x - r * 0.55, y - r * 0.75, x + r * 0.2, y - r * 0.2], fill=lt(col, 0.25))
    if dust:
        spk = dk(col, 0.62) if col != PUFF_PALE else (225, 195, 135)
        for _ in range(int(L * 0.5)):
            k = rng.randint(n)
            x, y = pts[k]
            r = rads[k] * rng.uniform(0, 0.9)
            a = rng.uniform(0, 6.28)
            px, py = x + math.cos(a) * r, y + math.sin(a) * r
            rr = rng.uniform(1.5, 4) * s * L / 400
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=spk)
    _PF[key] = _down(im)
    return _PF[key]


_HB = {}
def hot_bag(w=600, col=(200, 30, 35), label='HOT!'):
    """Generic red spicy-puff bag (no logo, no mascot)."""
    key = (int(w), col, label)
    if key in _HB:
        return _HB[key]
    h = int(w * 1.4)
    im, d = _ss(w, h)
    s = SS
    W_, H_ = w * s, h * s
    for yc in (0.0, 0.93):
        y0 = H_ * yc
        d.rectangle([W_ * 0.05, y0, W_ * 0.95, y0 + H_ * 0.07], fill=dk(col, 0.8))
        for k in range(20):
            x = W_ * 0.05 + W_ * 0.9 * k / 20
            d.line([(x, y0), (x, y0 + H_ * 0.07)], fill=dk(col, 0.6), width=int(2 * s))
    body = [(W_ * 0.05, H_ * 0.07), (W_ * 0.95, H_ * 0.07), (W_ * 0.99, H_ * 0.5), (W_ * 0.95, H_ * 0.93), (W_ * 0.05, H_ * 0.93), (W_ * 0.01, H_ * 0.5)]
    d.polygon(body, fill=col)
    d.polygon([(W_ * 0.1, H_ * 0.09), (W_ * 0.26, H_ * 0.09), (W_ * 0.2, H_ * 0.91), (W_ * 0.09, H_ * 0.91)], fill=lt(col, 0.18))
    d.polygon([(W_ * 0.82, H_ * 0.09), (W_ * 0.95, H_ * 0.09), (W_ * 0.98, H_ * 0.5), (W_ * 0.95, H_ * 0.91), (W_ * 0.85, H_ * 0.91)], fill=dk(col, 0.85))
    # flame band at bottom
    fl = []
    for k in range(9):
        x = W_ * (0.04 + 0.92 * k / 8)
        fl.append((x, H_ * (0.62 if k % 2 == 0 else 0.7)))
    d.polygon(fl + [(W_ * 0.96, H_ * 0.92), (W_ * 0.04, H_ * 0.92)], fill=(250, 140, 30))
    fl2 = [(x, y + H_ * 0.07) for x, y in fl]
    d.polygon(fl2 + [(W_ * 0.96, H_ * 0.92), (W_ * 0.04, H_ * 0.92)], fill=(255, 205, 50))
    # label banner
    d.rounded_rectangle([W_ * 0.16, H_ * 0.12, W_ * 0.84, H_ * 0.3], int(30 * s), fill=(255, 225, 60), outline=dk(col, 0.5), width=int(5 * s))
    f = font(int(w * 0.13 * s))
    tw = f.getlength(label)
    d.text((W_ / 2 - tw / 2, H_ * 0.13), label, font=f, fill=col, stroke_width=int(3 * s), stroke_fill=(255, 255, 255))
    out = _down(im)
    for k, (fx, fy, rot) in enumerate(((0.38, 0.46, 20), (0.6, 0.5, -15), (0.48, 0.58, 5))):
        put(out, puff(int(w * 0.42), PUFF_R, seed=10 + k), w * fx, h * fy, 1.0, rot)
    _HB[key] = out
    return out


def thought(img, cx, cy, r, t, t0, inner=None, tail=None):
    """Cloud thought bubble with optional drawing and tail toward (x,y)."""
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 2)
    d = ImageDraw.Draw(img)
    if tail:
        for k, f in enumerate((0.35, 0.6, 0.8)):
            x = tail[0] + (cx - tail[0]) * f * 0.8
            y = tail[1] + (cy - tail[1]) * f * 0.8
            rr = (16 + 12 * k) * u
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255), outline=(40, 40, 50), width=5)
    R = r * u
    for k in range(9):
        a = k * 2 * math.pi / 9
        px, py = cx + math.cos(a) * R * 0.78, cy + math.sin(a) * R * 0.62
        d.ellipse([px - R * 0.38, py - R * 0.38, px + R * 0.38, py + R * 0.38], fill=(40, 40, 50))
    for k in range(9):
        a = k * 2 * math.pi / 9
        px, py = cx + math.cos(a) * R * 0.78, cy + math.sin(a) * R * 0.62
        d.ellipse([px - R * 0.35, py - R * 0.35, px + R * 0.35, py + R * 0.35], fill=(255, 255, 255))
    d.ellipse([cx - R * 0.85, cy - R * 0.68, cx + R * 0.85, cy + R * 0.68], fill=(255, 255, 255))
    if inner and u > 0.7:
        inner(img, cx, cy, u)


def elote(img, cx, cy, L=300, rot=-30):
    lay, d = _ss(L, L)
    s = SS
    c = L * s / 2
    d.rectangle([c - L * s * 0.03, c + L * s * 0.15, c + L * s * 0.03, c + L * s * 0.48], fill=(205, 170, 120))
    d.ellipse([c - L * s * 0.15, c - L * s * 0.45, c + L * s * 0.15, c + L * s * 0.22], fill=(245, 210, 70), outline=(190, 150, 40), width=int(4 * s))
    rng = np.random.RandomState(3)
    for k in range(40):
        x = c + rng.uniform(-0.11, 0.11) * L * s
        y = c + rng.uniform(-0.38, 0.16) * L * s
        r = rng.uniform(3, 7) * s * L / 300
        d.ellipse([x - r, y - r, x + r, y + r], fill=(210, 40, 30) if k % 2 else (250, 250, 240))
    sp = _down(lay)
    put(img, sp, cx, cy, 1.0, rot)


def shaker(img, cx, cy, ang=0, s=1.0, col=(210, 40, 30)):
    lay, d = _ss(160 * s, 260 * s)
    S_ = SS
    w, h = 160 * s * S_, 260 * s * S_
    d.rounded_rectangle([w * 0.18, h * 0.22, w * 0.82, h * 0.97], int(20 * S_), fill=(250, 248, 240), outline=(60, 60, 70), width=int(5 * S_))
    d.rectangle([w * 0.18, h * 0.5, w * 0.82, h * 0.97], fill=col)
    d.rounded_rectangle([w * 0.22, h * 0.03, w * 0.78, h * 0.24], int(14 * S_), fill=(200, 200, 205), outline=(60, 60, 70), width=int(5 * S_))
    for k in range(3):
        d.ellipse([w * (0.33 + 0.15 * k) - 6 * S_, h * 0.1 - 6 * S_, w * (0.33 + 0.15 * k) + 6 * S_, h * 0.1 + 6 * S_], fill=(60, 60, 70))
    put(img, _down(lay), cx, cy, 1.0, ang)


def mop(img, hand, t, L=520):
    d = ImageDraw.Draw(img)
    hx, hy = hand
    ex = hx - 60 + 50 * math.sin(t * 5)
    ey = hy + L
    d.line([(hx, hy - 120), (ex, ey)], fill=(170, 120, 70), width=18)
    for k in range(9):
        a = math.radians(200 + k * 17)
        d.line([(ex, ey), (ex + math.cos(a) * -90 + (k - 4) * 8, ey + 70 + 10 * (k % 2))], fill=(235, 235, 225), width=14)
    d.rectangle([hx - 10, hy + L * 0.95 + 70, hx + 210, hy + L + 110], fill=(255, 200, 40))  # wet-floor-ish bucket base
    d.rectangle([hx + 40, hy + L - 30, hx + 200, hy + L + 95], fill=(240, 190, 40), outline=(150, 110, 20), width=6)


def popcorn_tub(img, cx, cy, s=1.0):
    d = ImageDraw.Draw(img)
    w, h = 220 * s, 280 * s
    for k in range(9):
        x = cx - w * 0.45 + k * w * 0.11
        y = cy - h / 2 - 20 * s - 18 * s * (k % 3)
        d.ellipse([x - 32 * s, y - 28 * s, x + 32 * s, y + 28 * s], fill=(255, 245, 210), outline=(220, 200, 150), width=3)
    d.polygon([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w * 0.38, cy + h / 2), (cx - w * 0.38, cy + h / 2)], fill=(250, 250, 250))
    for k in range(5):
        x0 = cx - w / 2 + k * w / 5
        if k % 2 == 0:
            d.polygon([(x0, cy - h / 2), (x0 + w / 5, cy - h / 2), (x0 + w / 5 - w * 0.025 * (2 - k + 0.5), cy + h / 2), (x0 - w * 0.025 * (2 - k), cy + h / 2)], fill=(220, 50, 50))


def clapper(img, cx, cy, t, t0, s=1.0):
    d = ImageDraw.Draw(img)
    w, h = 360 * s, 260 * s
    d.rectangle([cx - w / 2, cy - h / 2 + 60 * s, cx + w / 2, cy + h / 2], fill=(35, 35, 40), outline=(240, 240, 240), width=6)
    for k in range(3):
        d.line([(cx - w / 2 + 20, cy - h / 2 + 120 * s + k * 50 * s), (cx + w / 2 - 20, cy - h / 2 + 120 * s + k * 50 * s)], fill=(240, 240, 240), width=4)
    ang = 0 if t >= t0 + 0.12 else (25 if t < t0 else 25 * (1 - (t - t0) / 0.12))
    a = math.radians(-ang)
    ox, oy = cx - w / 2, cy - h / 2 + 60 * s
    pts0 = [(0, 0), (w, 0), (w, -50 * s), (0, -50 * s)]
    pts = [(ox + x * math.cos(a) - y * math.sin(a), oy + x * math.sin(a) + y * math.cos(a)) for x, y in pts0]
    d.polygon(pts, fill=(240, 240, 240), outline=(35, 35, 40))
    for k in range(5):
        x = k * w / 5
        q = [(x, 0), (x + w / 10, 0), (x + w / 5, -50 * s), (x + w / 10, -50 * s)]
        d.polygon([(ox + px * math.cos(a) - py * math.sin(a), oy + px * math.sin(a) + py * math.cos(a)) for px, py in q], fill=(35, 35, 40))


def file_cabinet(img, x0, y0, w=300, h=700, open_=0.0):
    d = ImageDraw.Draw(img)
    floor_shadow(img, x0 + w / 2, y0 + h + 10, w * 0.9, 0.3)
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(150, 160, 170), outline=(90, 95, 105), width=8)
    for k in range(3):
        yy = y0 + 20 + k * (h - 40) / 3
        dx = 120 * open_ if k == 0 else 0
        d.rectangle([x0 + 18 + dx, yy, x0 + w - 18 + dx, yy + (h - 40) / 3 - 18], fill=(175, 185, 195), outline=(90, 95, 105), width=6)
        d.rounded_rectangle([x0 + w / 2 - 50 + dx, yy + 40, x0 + w / 2 + 50 + dx, yy + 64], 10, fill=(90, 95, 105))
        if k == 0 and open_ > 0:
            for j in range(6):
                d.rectangle([x0 + 40 + dx + j * 36, yy - 40, x0 + 66 + dx + j * 36, yy + 10], fill=(240, 220, 150) if j % 2 else (250, 245, 235), outline=(160, 140, 90), width=3)


def folder(img, cx, cy, t, t0, w=420, stamp=None, s0=None):
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 2)
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    W_, H_ = w * u, w * 0.72 * u
    d.rounded_rectangle([cx - W_ / 2 + 14, cy - H_ / 2 + 18, cx + W_ / 2 + 14, cy + H_ / 2 + 18], 16, fill=(0, 0, 0, 80))
    d.rounded_rectangle([cx - W_ / 2, cy - H_ / 2 - 30 * u, cx - W_ / 2 + 150 * u, cy - H_ / 2 + 10], 12, fill=(230, 185, 90))
    d.rounded_rectangle([cx - W_ / 2, cy - H_ / 2, cx + W_ / 2, cy + H_ / 2], 16, fill=(240, 200, 105), outline=(170, 130, 60), width=6)
    d.rectangle([cx - W_ * 0.4, cy - H_ * 0.52, cx + W_ * 0.42, cy - H_ * 0.3], fill=(252, 250, 244))
    for k in range(4):
        d.line([(cx - W_ * 0.35, cy - H_ * 0.15 + k * H_ * 0.15), (cx + W_ * (0.35 - 0.1 * (k % 2)), cy - H_ * 0.15 + k * H_ * 0.15)], fill=(170, 130, 60), width=8)
    img.alpha_composite(lay)


def texas(img, cx, cy, s=1.0, col=(240, 140, 60)):
    pts = [(-0.4, -0.85), (0.0, -0.85), (0.0, -0.4), (0.2, -0.38), (0.45, -0.33), (0.62, -0.3), (0.65, 0.05), (0.72, 0.25),
           (0.6, 0.4), (0.35, 0.55), (0.2, 0.7), (0.12, 1.0), (-0.05, 0.95), (-0.2, 0.7), (-0.35, 0.45), (-0.48, 0.3),
           (-0.62, 0.35), (-0.78, 0.2), (-0.95, -0.05), (-0.4, -0.05)]
    d = ImageDraw.Draw(img)
    P_ = [(cx + x * 240 * s, cy + y * 240 * s) for x, y in pts]
    d.polygon([(x + 10, y + 12) for x, y in P_], fill=(0, 0, 0, 60))
    d.polygon(P_, fill=col, outline=(255, 255, 255))
    d.line(P_ + [P_[0]], fill=(255, 255, 255), width=8)
    # star roughly at north Texas
    sx, sy = cx + 0.25 * 240 * s, cy - 0.15 * 240 * s
    st = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = (34 if k % 2 == 0 else 14) * s
        st.append((sx + math.cos(a) * r, sy + math.sin(a) * r))
    d.polygon(st, fill=(255, 230, 70), outline=(150, 80, 20))


def year_badge(img, cx, cy, year, t, t0, col=(220, 60, 70)):
    """Calendar that pops in (uses calendar())."""
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 2)
    lay = Image.new('RGBA', (520, 620), (0, 0, 0, 0))
    calendar(lay, 260, 330, year, t)
    put(img, lay, cx, cy, 0.6 + 0.4 * u, 4 * math.sin(t * 3))


def timeline(img, y, t, marks, x0=110, x1=1186):
    """marks: list of (year, t_on, icon_fn) -> dots on a line."""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0 - 40, y - 150, x1 + 40, y + 190], 30, fill=(255, 255, 255, 235), outline=(40, 40, 50), width=6)
    d.line([(x0, y), (x1, y)], fill=(60, 60, 70), width=14)
    n = len(marks)
    for k, (yr, ton, icon, col) in enumerate(marks):
        x = x0 + 80 + k * (x1 - x0 - 160) / (n - 1)
        on = t >= ton
        r = 34 if on else 22
        d.ellipse([x - r, y - r, x + r, y + r], fill=col if on else (200, 200, 205), outline=(40, 40, 50), width=6)
        f = font(64)
        d.text((x, y + 100), str(yr), font=f, fill=(40, 40, 50) if on else (170, 170, 175), anchor='mm')
        if on and icon:
            icon(img, x, y - 90, clamp01((t - ton) / 0.3))


# ---------------------------------------------------------------- scenes
BAGC = (CX, 1060)


# 0  Who really invented Flamin' Hot Cheetos?
class F0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (ww(self, 'really') - 0.05, 'swipe', 0.3), (ww(self, 'invented') - 0.05, 'pop', 0.4),
                (ww(self, "Flamin'") - 0.05, 'sizzle', 0.4), (ww(self, 'Cheetos?') - 0.03, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.1, CX, 1150)]
    def plate(self):
        return room_plate()
    def dyn(self, img, t):
        inv = ww(self, 'invented') - 0.05
        fl = ww(self, "Flamin'") - 0.05
        ch = ww(self, 'Cheetos?') - 0.03
        floor_shadow(img, 540, 1800, 700, 0.4)
        put(img, hot_bag(720), 520 + 6 * math.sin(t * 2), 1290, 1.0, -6 + 2 * math.sin(t * 2.5))
        if t >= fl:
            flames(img, 520, 1720, t, w=600, n=8)
        # giant single puff front-right, circled from frame 0
        u = 1.0 + 0.12 * math.exp(-max(0.0, t - inv) * 6) * (t >= inv)
        px, py = 900, 1010
        put(img, puff(580, PUFF_R, seed=3), px, py, u, 28 + 4 * math.sin(t * 3))
        ering(img, px, py, 340, 230, t, -0.3, col=(255, 214, 40), width=16)
        arrow(img, 1200, 1400, 1100, 1250, t, -0.3, col=(255, 214, 40))
        if t >= ch:
            d = ImageDraw.Draw(img)
            for k in range(3):
                a = math.radians(k * 120 + t * 90)
                glint(d, px + math.cos(a) * 340, py + math.sin(a) * 230, 26 + 8 * math.sin(t * 9 + k))
        P(img, FGIRL, 1020, 2600, t, 'think' if t < ch else 'shocked', talk=talk_frame(t),
          arm_l=128 + 6 * math.sin(t * 7), arm_r=20 if t < ch else 150, scale=0.95, look_dir=-1)


# 1  Most people say it was a factory janitor.
class F1(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'people') - 0.05, 'pop', 0.35), (ww(self, 'factory') - 0.05, 'rattle', 0.3),
                (ww(self, 'janitor.') - 0.03, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.02, 1.08, CX, 1250), (ww(self, 'factory') - 0.1, 1.12, 1.16, 760, 1300)]
    def plate(self):
        im = factory_plate()
        return im
    def dyn(self, img, t):
        pe = ww(self, 'people') - 0.05
        fa = ww(self, 'factory') - 0.05
        ja = ww(self, 'janitor.') - 0.03
        conveyor(img, 1500, t, 220)
        for k in range(7):
            x = (k * 190 + t * 220) % (PW + 200) - 100
            put(img, puff(170, PUFF_O, seed=k + 1), x, 1450, 1.0, (k * 37) % 60 - 30)
        a = P(img, FJAN, 820, 2620, t, 'smile' if t < ja else 'happy', talk=False, arm_l=40 + 10 * math.sin(t * 5),
              arm_r=40 + 10 * math.sin(t * 5), scale=0.92, look_dir=-1, phase=1.0)
        d = ImageDraw.Draw(img)
        hx, hy = a['hand_l']
        ex = hx - 120 + 60 * math.sin(t * 5)
        d.line([(hx + 40, hy - 260), (ex, 2290)], fill=(170, 120, 70), width=20)
        for k in range(9):
            d.line([(ex, 2280), (ex - 110 + k * 27, 2304)], fill=(235, 235, 225), width=16)
        if t >= ja:
            for k in range(4):
                a2 = math.radians(k * 90 + t * 60)
                glint(d, a['head'][0] + math.cos(a2) * 250, a['head'][1] - 120 + math.sin(a2) * 140, 24)
        if t >= pe:
            u = ease_back(clamp01((t - pe) / 0.3), 2)
            P(img, FFRIEND, 230, 2640, t, 'happy', talk=talk_frame(t), arm_l=20, arm_r=150 if t >= ja else 110,
              scale=0.85 * max(0.2, u), look_dir=1, phase=2.0)


# 2  Richard Montañez says a machine broke, leaving a batch of Cheetos with no cheese dust.
class F2(Sc):
    def events(self):
        br = ww(self, 'broke,') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'Richard') - 0.05, 'pop', 0.4), (ww(self, 'machine') - 0.05, 'rattle', 0.45),
                (br, 'crack', 0.5), (br + 0.15, 'boom', 0.35), (ww(self, 'batch') - 0.05, 'bloop', 0.4),
                (ww(self, 'no') - 0.05, 'buzzer', 0.3), (ww(self, 'dust.') - 0.03, 'tick', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1200), (ww(self, 'broke,') - 0.1, 1.1, 1.14, 520, 1150),
                (ww(self, 'batch') - 0.1, 1.15, 1.2, 600, 1350)]
    def plate(self):
        return factory_plate()
    def dyn(self, img, t):
        ri = ww(self, 'Richard') - 0.05
        br = ww(self, 'broke,') - 0.05
        ba = ww(self, 'batch') - 0.05
        no = ww(self, 'no') - 0.05
        broken = t >= br
        # seasoning drum (tumbler) over the conveyor
        d = ImageDraw.Draw(img)
        sh = (8 * math.sin(t * 60)) if broken and t < br + 0.8 else 0
        dx = 600 + sh
        d.rectangle([dx - 330, 900, dx + 330, 1300], fill=(205, 210, 218), outline=(110, 115, 125), width=10)
        d.ellipse([dx - 90, 1000, dx + 90, 1180], fill=(60, 64, 72))
        ang = 0 if broken else t * 6
        for k in range(4):
            a = ang + k * math.pi / 2
            d.line([(dx, 1090), (dx + math.cos(a) * 80, 1090 + math.sin(a) * 80)], fill=(255, 150, 40) if not broken else (120, 120, 120), width=14)
        d.rectangle([dx + 200, 940, dx + 300, 1000], fill=(60, 200, 90) if not broken else (230, 40, 40))
        d.polygon([(dx - 120, 1300), (dx + 120, 1300), (dx + 60, 1400), (dx - 60, 1400)], fill=(170, 175, 185), outline=(110, 115, 125))
        if not broken:
            for k in range(14):
                yy = 1400 + ((t * 300 + k * 23) % 100)
                d.ellipse([dx - 50 + (k * 37) % 100 - 6, yy - 6, dx - 50 + (k * 37) % 100 + 6, yy + 6], fill=(250, 150, 30))
        else:
            steam(img, dx, 900, t, 3, 280)
            bang(img, dx + 250, 960, t, br, 120)
        conveyor(img, 1500, t if not broken else br + (t - br) * 0.4, 220)
        for k in range(7):
            tt = t if not broken else br + (t - br) * 0.4
            x = (k * 190 + tt * 220) % (PW + 200) - 100
            col = PUFF_O if (x < dx - 60 and not (t >= ba)) else PUFF_PALE
            if not broken:
                col = PUFF_O if x > dx else PUFF_PALE
            put(img, puff(170, col, seed=k + 1), x, 1450, 1.0, (k * 37) % 60 - 30)
        if t >= no:
            # pale puff close-up with crossed-out dust
            put(img, puff(420, PUFF_PALE, seed=4), 340, 760, 1.0, 15)
            ering(img, 340, 760, 270, 190, t, no, col=(255, 214, 40), width=14)
        chip_at(img, 'RICHARD MONTAÑEZ', 640, 720 if t < no else 600, t, ri, dot=(60, 130, 230)) if t < no else None
        P(img, FJAN, 1050, 2620, t, 'smile' if t < br else ('shocked' if t < ba else 'think'), talk=talk_frame(t),
          arm_l=60 if t < br else 150, arm_r=30 if t < br else 150, scale=0.9, look_dir=-1)


# 3  He says he spiced them up like Mexican street corn and pitched them to the CEO.
class F3(Sc):
    def events(self):
        sp = ww(self, 'spiced') - 0.05
        return [(0.03, 'swipe', 0.3), (sp, 'rattle', 0.45), (sp + 0.5, 'sizzle', 0.4), (ww(self, 'Mexican') - 0.05, 'pop', 0.4),
                (ww(self, 'corn') - 0.03, 'chime', 0.35), (ww(self, 'pitched') - 0.05, 'swipe', 0.35), (ww(self, 'CEO.') - 0.03, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1250), (ww(self, 'pitched') - 0.1, 1.04, 1.1, 700, 1150)]
    def plate(self):
        im = counter_kitchen_plate()
        return im
    def dyn(self, img, t):
        sp = ww(self, 'spiced') - 0.05
        mx = ww(self, 'Mexican') - 0.05
        pi = ww(self, 'pitched') - 0.05
        red = clamp01((t - sp - 0.3) / 1.2)
        # bowl of puffs on the counter
        d = ImageDraw.Draw(img)
        floor_shadow(img, 470, 1640, 560, 0.35)
        for k in range(6):
            col = tuple(int(PUFF_PALE[i] + (PUFF_R[i] - PUFF_PALE[i]) * clamp01(red * 1.4 - k * 0.08)) for i in range(3))
            put(img, puff(220, col, seed=20 + k), 330 + (k % 3) * 140, 1470 - (k // 3) * 70, 1.0, (k * 47) % 80 - 40)
        d.chord([180, 1360, 760, 1700], 0, 180, fill=(70, 150, 200), outline=(40, 90, 130), width=8)
        a = P(img, FJAN, 960, 2560, t, 'happy' if t < pi else 'proud', talk=talk_frame(t),
              arm_l=110 + (14 * math.sin(t * 16) if sp <= t < pi else 0), arm_r=25 if t < pi else 150, scale=0.92, look_dir=-1)
        if t >= sp and t < pi + 0.3:
            hx, hy = a['hand_l']
            shaker(img, hx - 20, hy - 40, 150 + 10 * math.sin(t * 16), 1.0)
            for k in range(14):
                ph = (t * 2 + k / 14) % 1
                x = hx - 80 - 140 * ph + 30 * math.sin(k)
                y = hy + 20 + 260 * ph
                d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(200, 35, 25))
        if t >= mx:
            thought(img, 380, 780, 260, t, mx, inner=lambda im, cx, cy, u: elote(im, cx, cy, 380, -25), tail=(780, 1250))
        if t >= pi:
            def inner(im, cx, cy, u):
                spr, anc = person(**FCEO, expr='shocked' if t > pi + 0.8 else 'smile', talk=False, arm_l=20, arm_r=40, scale=0.38)
                paste_person(im, spr, anc, cx, cy + 270)
            speech_card(img, 330, 1130, 470, 420, t, pi, inner) if False else None
            # phone call: CEO in a pop-up window top-right
            u = ease_back(clamp01((t - pi) / 0.3), 2)
            cx, cy = 1000, 860
            ww_, hh = 420 * u, 470 * u
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([cx - ww_ / 2, cy - hh / 2, cx + ww_ / 2, cy + hh / 2], 40, fill=(250, 250, 245), outline=(40, 40, 50), width=8)
            if u > 0.7:
                d.rounded_rectangle([cx - ww_ / 2 + 20, cy - hh / 2 + 20, cx + ww_ / 2 - 20, cy + hh / 2 - 20], 30, fill=(205, 225, 240))
                spr, anc = person(**FCEO, expr='shocked' if t > pi + 0.8 else 'smile', talk=False, arm_l=20, arm_r=40, scale=0.34)
                lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
                paste_person(lay, spr, anc, cx, cy + 330)
                m = Image.new('L', img.size, 0)
                ImageDraw.Draw(m).rounded_rectangle([cx - ww_ / 2 + 20, cy - hh / 2 + 20, cx + ww_ / 2 - 20, cy + hh / 2 - 20], 30, fill=255)
                lay.putalpha(Image.fromarray(np.minimum(np.array(lay.getchannel('A')), np.array(m))))
                img.alpha_composite(lay)
                d = ImageDraw.Draw(img)
                d.text((cx, cy - hh / 2 + 60), 'CEO', font=font(56), fill=(40, 40, 50), anchor='mm', stroke_width=6, stroke_fill=(255, 255, 255))
            # phone in janitor's hand
            hx, hy = a['hand_r']
            d.rounded_rectangle([hx - 40, hy - 150, hx + 40, hy], 16, fill=(40, 40, 50), outline=(200, 200, 210), width=5)
            for k in range(3):
                r = 50 + 34 * k + 10 * ((t * 3) % 1)
                d.arc([hx - r, hy - 75 - r, hx + r, hy - 75 + r], -60, 0, fill=(255, 255, 255), width=8)


# 4  It even became a movie by Eva Longoria.
class F4(Sc):
    def events(self):
        mv = ww(self, 'movie') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'even') - 0.05, 'riser', 0.3), (mv, 'tape', 0.4), (mv + 0.12, 'thud', 0.4),
                (ww(self, 'Eva') - 0.05, 'party', 0.35), (ww(self, 'Longoria.') + 0.2, 'chime', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1200)]
    def plate(self):
        im = stage_plate()
        d = ImageDraw.Draw(im)
        # theater seats rows at bottom
        for r in range(3):
            y = 1750 + r * 190
            for k in range(-1, 8):
                x = k * 190 + (95 if r % 2 else 0)
                d.rounded_rectangle([x, y, x + 170, y + 230], 40, fill=(150, 30, 40), outline=(90, 15, 25), width=6)
                d.rounded_rectangle([x + 15, y + 30, x + 155, y + 120], 30, fill=(175, 45, 55))
        return im
    def dyn(self, img, t):
        mv = ww(self, 'movie') - 0.05
        ev = ww(self, 'Eva') - 0.05
        # curtain opens to show a screen
        u = ease_in_out(clamp01((t - 0.1) / 0.8))
        d = ImageDraw.Draw(img)
        sx0, sy0, sx1, sy1 = 140, 640, 1156, 1360
        d.rectangle([sx0 - 20, sy0 - 20, sx1 + 20, sy1 + 20], fill=(30, 30, 35))
        d.rectangle([sx0, sy0, sx1, sy1], fill=(250, 240, 220))
        # on screen: janitor cartoon with flames + bag
        scr = Image.new('RGBA', (sx1 - sx0, sy1 - sy0), (255, 200, 120, 255))
        sd = ImageDraw.Draw(scr)
        for k in range(12):
            sd.rectangle([k * 90, 0, k * 90 + 45, scr.height], fill=(255, 185, 105))
        flames(scr, scr.width / 2, scr.height + 40, t, w=900, n=9)
        put(scr, hot_bag(300), 300, 380, 1.0, -8 + 4 * math.sin(t * 3))
        spr, anc = person(**FJAN, expr='proud', talk=False, arm_l=150, arm_r=150 if t % 0.8 < 0.4 else 120, scale=0.55)
        paste_person(scr, spr, anc, 700, scr.height + 200)
        paste_at(img, scr, sx0, sy0)
        # curtains sliding
        cw = int((PW / 2) * (1 - u)) + 60
        for side in (0, 1):
            x0 = 0 if side == 0 else PW - cw
            d.rectangle([x0, 0, x0 + cw, 1720], fill=(150, 25, 40))
            for k in range(0, cw, 50):
                d.line([(x0 + k, 0), (x0 + k, 1720)], fill=(120, 15, 30), width=14)
        clapper(img, 250, 1760, t, mv, 0.9)
        popcorn_tub(img, 1060, 1780, 0.9)
        if t >= ev:
            chip_at(img, '2023 MOVIE', CX, 570, t, ev, dot=(240, 90, 60))
        P(img, FGIRL, 1030, 2850, t, 'happy' if t < ev else 'shocked', talk=False, arm_l=150 if t >= mv else 30, arm_r=20,
          scale=0.9, look_dir=-1)
        P(img, FFRIEND, 300, 2850, t, 'happy', talk=False, arm_l=20, arm_r=150 if t >= ev else 40, scale=0.9, look_dir=1, phase=1.5)


# 5  But in 2021, Frito-Lay said its records tell a different story.
class F5(Sc):
    def events(self):
        rc = ww(self, 'records') - 0.05
        return [(0.03, 'scratch', 0.35), (ww(self, '2021,') - 0.05, 'pop', 0.4), (ww(self, 'Frito-Lay') - 0.05, 'swipe', 0.3),
                (rc, 'rustle', 0.5), (rc + 0.2, 'thud', 0.35), (ww(self, 'different') - 0.05, 'bigpop', 0.4)]
    def shots(self):
        return [(0.0, 1.02, 1.08, CX, 1250), (ww(self, 'records') - 0.1, 1.08, 1.12, 560, 1150)]
    def plate(self):
        return office_mh_plate()
    def dyn(self, img, t):
        yr = ww(self, '2021,') - 0.05
        rc = ww(self, 'records') - 0.05
        df = ww(self, 'different') - 0.05
        file_cabinet(img, 120, 1040, 340, 820, clamp01((t - rc + 0.3) / 0.4))
        year_badge(img, 1000, 760, 2021, t, yr)
        a = P(img, FTEAM1, 640, 2560, t, 'smile' if t < df else 'wink', talk=False, arm_l=110 if t >= rc else 30,
              arm_r=40, scale=0.92, look_dir=-1)
        if t >= rc:
            folder(img, 560, 960, t, rc + 0.2, 440)
            d = ImageDraw.Draw(img)
            for k in range(5):
                ph = clamp01((t - rc - 0.2) / 1.6)
                x = 560 + (k - 2) * 160 * ph + 20 * math.sin(t * 4 + k)
                y = 960 - 300 * ph + 60 * k * ph
                pg = Image.new('RGBA', (110, 140), (252, 250, 244, 255))
                pd = ImageDraw.Draw(pg)
                for j in range(4):
                    pd.line([(14, 25 + j * 28), (96, 25 + j * 28)], fill=(150, 150, 160), width=6)
                put(img, pg, x, y, 1.0, (k - 2) * 25 * ph + 10 * math.sin(t * 5 + k))
        if t >= df:
            bang(img, 300, 720, t, df, 110, (255, 214, 40))
        P(img, FGIRL, 1080, 2700, t, 'smile' if t < df else 'shocked', talk=False, arm_l=40 if t < df else 150,
          arm_r=40 if t < df else 150, scale=0.88, look_dir=-1, phase=2.0)


# 6  A team at its Texas headquarters started on Flamin' Hot in 1989.
class F6(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'team') - 0.05, 'pop', 0.4), (ww(self, 'Texas') - 0.05, 'chime', 0.35),
                (ww(self, 'headquarters') - 0.05, 'swipe', 0.3), (ww(self, "Flamin'") - 0.05, 'sizzle', 0.45), (ww(self, '1989.') - 0.03, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1200), (ww(self, "Flamin'") - 0.1, 1.08, 1.12, 640, 1250)]
    def plate(self):
        im = lab_plate()
        return im
    def dyn(self, img, t):
        tx = ww(self, 'Texas') - 0.05
        fl = ww(self, "Flamin'") - 0.05
        yr = ww(self, '1989.') - 0.03
        if t >= tx:
            u = ease_back(clamp01((t - tx) / 0.3), 2)
            texas(img, 900, 820, 0.9 * u)
        # table with test puffs and seasoning
        d = ImageDraw.Draw(img)
        floor_shadow(img, CX, 1700, 1000, 0.35)
        d.rectangle([160, 1290, PW - 160, 1350], fill=(230, 232, 236), outline=(140, 145, 155), width=6)
        d.rectangle([200, 1350, 240, 1700], fill=(140, 145, 155))
        d.rectangle([PW - 240, 1350, PW - 200, 1700], fill=(140, 145, 155))
        heat = clamp01((t - fl) / 0.8) if t >= fl else 0
        for k in range(5):
            col = tuple(int(PUFF_O[i] + (PUFF_R[i] - PUFF_O[i]) * heat) for i in range(3))
            put(img, puff(190, col, seed=30 + k), 420 + k * 120, 1250 - (k % 2) * 30, 1.0, (k * 53) % 70 - 35)
        shaker(img, 300, 1180, 0, 0.9)
        shaker(img, 1000, 1180, 0, 0.9, (240, 140, 40))
        if t >= fl:
            flames(img, 650, 1280, t, w=560, n=7)
        P(img, FTEAM1, 280, 2560, t, 'happy' if t < fl else 'proud', talk=talk_frame(t), arm_l=20, arm_r=130 if t >= fl else 60, scale=0.8, look_dir=1)
        P(img, FTEAM2, 650, 2620, t, 'think' if t < fl else 'shocked', talk=False, arm_l=110, arm_r=110 if t >= fl else 40, scale=0.8, phase=1.2)
        P(img, FTEAM3, 1030, 2560, t, 'smile' if t < fl else 'happy', talk=False, arm_l=130 if t >= yr else 40, arm_r=20, scale=0.8, look_dir=-1, phase=2.4)
        if t >= yr:
            year_badge(img, 300, 820, 1989, t, yr)


# 7  And they were already being tested in stores in 1990.
class F7(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'already') - 0.05, 'pop', 0.35), (ww(self, 'tested') - 0.05, 'cash', 0.4),
                (ww(self, 'stores') - 0.05, 'rustle', 0.4), (ww(self, '1990.') - 0.03, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1150)]
    def plate(self):
        im = aisle_plate()
        return im
    def dyn(self, img, t):
        ts = ww(self, 'tested') - 0.05
        st = ww(self, 'stores') - 0.05
        yr = ww(self, '1990.') - 0.03
        # red spicy bags slide onto the front shelf
        for k in range(4):
            t0 = 0.1 + k * 0.18
            u = ease_out(clamp01((t - t0) / 0.35))
            x = 250 + k * 270
            put(img, hot_bag(240), x, 1050 - 500 * (1 - u), 1.0, 3 * math.sin(t * 2 + k))
        d = ImageDraw.Draw(img)
        if t >= ts:
            u = ease_back(clamp01((t - ts) / 0.3), 2)
            d.rounded_rectangle([CX - 210 * u, 1270 - 60 * u, CX + 210 * u, 1270 + 60 * u], 20, fill=(255, 225, 60), outline=(40, 40, 50), width=6)
            if u > 0.7:
                d.text((CX, 1270), 'NEW!', font=font(80), fill=(220, 40, 40), anchor='mm')
        a = P(img, FFRIEND, 360, 2560, t, 'happy' if t < st else 'proud', talk=False, arm_l=20, arm_r=150 if t >= st else 60,
              scale=0.92, look_dir=1)
        if t >= st:
            hx, hy = a['hand_r']
            put(img, hot_bag(220), hx + 40, hy - 120, 1.0, -15 + 5 * math.sin(t * 6))
        P(img, FGIRL, 1000, 2560, t, 'smile' if t < st else 'happy', talk=False, arm_l=120 if t >= ts else 30, arm_r=20,
          scale=0.92, look_dir=-1, phase=1.0)
        if t >= yr:
            year_badge(img, 1010, 520 + 300, 1990, t, yr)


# 8  The twist? That CEO didn't even join Frito-Lay until 1991.
class F8(Sc):
    def events(self):
        tw = ww(self, 'twist?') - 0.05
        jn = ww(self, 'join') - 0.05
        return [(0.03, 'riser', 0.3), (tw, 'bigpop', 0.45), (ww(self, 'CEO') - 0.05, 'pop', 0.4), (ww(self, "didn't") - 0.05, 'buzzer', 0.25),
                (jn, 'swipe', 0.35), (ww(self, '1991.') - 0.03, 'boom', 0.45), (ww(self, '1991.') + 0.35, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1200), (ww(self, 'join') - 0.1, 1.06, 1.1, CX, 1150)]
    def plate(self):
        return office_plate()
    def dyn(self, img, t):
        tw = ww(self, 'twist?') - 0.05
        ce = ww(self, 'CEO') - 0.05
        jn = ww(self, 'join') - 0.05
        yr = ww(self, '1991.') - 0.03
        def ic_flame(im, x, y, u):
            put(im, hot_bag(150), x, y - 40, 0.4 + 0.6 * ease_back(u, 2), 0)
        def ic_team(im, x, y, u):
            put(im, puff(170, PUFF_R, seed=5), x, y - 10, 0.4 + 0.6 * ease_back(u, 2), 20)
        def ic_ceo(im, x, y, u):
            spr, anc = person(**FCEO, expr='happy', talk=False, arm_l=20, arm_r=150, scale=0.2)
            paste_person(im, spr, anc, x, y + 40)
        marks = [(1989, 0.0, ic_team, (240, 140, 40)), (1990, 0.25, ic_flame, (220, 40, 40)), (1991, yr, ic_ceo, (60, 130, 230))]
        timeline(img, 860, t, marks)
        # CEO walks in from right through door
        u = ease_out(clamp01((t - jn) / 0.8)) if t >= jn else 0
        cx = 1500 - 520 * u
        a = P(img, FCEO, cx, 2560, t, 'smile' if t < yr else 'happy', talk=False, arm_l=40 + 80 * (t >= yr), arm_r=20, scale=0.9, look_dir=-1,
              bob=1.5 if 0 < u < 1 else 1.0)
        if t >= jn:
            hx, hy = a['hand_r']
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([hx - 70, hy, hx + 70, hy + 110], 14, fill=(110, 70, 40), outline=(60, 35, 20), width=6)
        P(img, FGIRL, 290, 2600, t, 'think' if t < tw + 0.3 else ('shocked' if t >= yr else 'nervous'), talk=talk_frame(t),
          arm_l=20, arm_r=150 if t >= yr else 110, scale=0.92, look_dir=1)


# 9  Montañez says his part just never got written down. So who do you think really invented Flamin' Hot Cheetos?
class F9(Sc):
    def events(self):
        so = ww(self, 'So') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'part') - 0.05, 'pop', 0.35), (ww(self, 'written') - 0.05, 'scratch', 0.35),
                (ww(self, 'down.') - 0.03, 'buzzer', 0.25), (so, 'swipe', 0.4), (ww(self, 'think') - 0.05, 'pop', 0.35),
                (ww(self, "Flamin'") - 0.05, 'sizzle', 0.4), (ww(self, 'Cheetos?') - 0.03, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.02, 1.06, CX, 1250), (ww(self, 'So') - 0.1, 1.0, 1.08, CX, 1150)]
    def plate(self):
        return room_plate()
    def dyn(self, img, t):
        pa = ww(self, 'part') - 0.05
        wr = ww(self, 'written') - 0.05
        so = ww(self, 'So') - 0.05
        th = ww(self, 'think') - 0.05
        fl = ww(self, "Flamin'") - 0.05
        ch = ww(self, 'Cheetos?') - 0.03
        if t < so:
            # janitor holding a blank page
            a = P(img, FJAN, 760, 2560, t, 'smile' if t < wr else 'sad', talk=talk_frame(t), arm_l=110, arm_r=110, scale=0.95, look_dir=-1)
            d = ImageDraw.Draw(img)
            if t >= pa:
                u = ease_back(clamp01((t - pa) / 0.3), 2)
                cx, cy = 560, 1000
                d.rectangle([cx - 200 * u, cy - 260 * u, cx + 200 * u, cy + 260 * u], fill=(252, 250, 244), outline=(150, 150, 160), width=6)
                if t >= wr:
                    qmark(img, cx, cy, t, wr, 1.0, (200, 200, 205))
            P(img, FGIRL, 300, 2700, t, 'think', talk=False, arm_l=20, arm_r=120, scale=0.85, look_dir=1, phase=1.0)
        else:
            # loop back: the bag big, two sides flanking, girl puzzled
            floor_shadow(img, CX, 1640, 640, 0.4)
            put(img, hot_bag(640), CX, 1080, 1.0, -4 + 2 * math.sin(t * 2.5))
            if t >= fl:
                flames(img, CX, 1540, t, w=520, n=7)
            if t >= th:
                qmark(img, 300, 760, t, th, 1.2)
                qmark(img, 1000, 760, t, th + 0.15, 1.2)
            if t >= ch:
                put(img, puff(460, PUFF_R, seed=3), 930, 860, 1.0, 28)
                ering(img, 930, 860, 280, 190, t, ch, col=(255, 214, 40), width=14)
            P(img, FJAN, 210, 2560, t, 'smile', talk=False, arm_l=20, arm_r=120, scale=0.8, look_dir=1, phase=0.5)
            P(img, FTEAM1, 1100, 2560, t, 'smile', talk=False, arm_l=120, arm_r=20, scale=0.8, look_dir=-1, phase=1.5)
            P(img, FGIRL, CX, 2700, t, 'think' if t < ch else 'shocked', talk=talk_frame(t), arm_l=40, arm_r=150 if t >= th else 60, scale=0.9)


SCENES = [F0, F1, F2, F3, F4, F5, F6, F7, F8, F9]


# ================================================================ Milk Chocolate Was Invented by a Candle Maker (2026-12-14)
CHOC_MILK = (156, 98, 58)
CHOC_DARK = (72, 40, 26)
MOLD = (120, 170, 110)

_CB = {}
def choc_bar(w=500, col=CHOC_MILK, rows=6, cols=3, wrap=0.0, bite=0, mold=0.0, sleeve=(200, 45, 70)):
    """Vertical generic chocolate bar. wrap: fraction of the bottom covered by foil + paper sleeve.
    bite: number of top-right pieces broken off. mold: 0..1 fuzzy green spots."""
    key = (int(w), col, rows, cols, round(wrap, 2), bite, round(mold, 2), sleeve)
    if key in _CB:
        return _CB[key]
    h = int(w * 1.9)
    pad = int(w * 0.1)
    im, d = _ss(w + 2 * pad, h + 2 * pad)
    s = SS
    x0, y0, x1, y1 = pad * s, pad * s, (pad + w) * s, (pad + h) * s
    d.rounded_rectangle([x0, y0, x1, y1], int(w * 0.05 * s), fill=dk(col, 0.62))
    m = w * 0.05 * s
    gw = (x1 - x0 - 2 * m) / cols
    gh = (y1 - y0 - 2 * m) / rows
    for r in range(rows):
        for c in range(cols):
            a0, b0 = x0 + m + c * gw, y0 + m + r * gh
            a1, b1 = a0 + gw - m * 0.5, b0 + gh - m * 0.5
            bv = gw * 0.13
            d.rectangle([a0, b0, a1, b1], fill=dk(col, 0.8))
            d.polygon([(a0, b0), (a1, b0), (a1 - bv, b0 + bv), (a0 + bv, b0 + bv)], fill=lt(col, 0.22))
            d.polygon([(a0, b0), (a0 + bv, b0 + bv), (a0 + bv, b1 - bv), (a0, b1)], fill=lt(col, 0.12))
            d.rectangle([a0 + bv, b0 + bv, a1 - bv, b1 - bv], fill=col)
            d.line([(a0 + bv * 1.6, b0 + bv * 1.6), (a0 + gw * 0.45, b0 + bv * 1.6)], fill=lt(col, 0.35), width=int(4 * s))
    if bite:
        # break off top-right pieces with a jagged edge
        for k in range(bite):
            c = cols - 1 - (k % cols)
            r = k // cols
            a0, b0 = x0 + m + c * gw - m * 0.3, y0 + r * gh
            d.rectangle([a0, 0, x1 + 4 * s, b0 + gh + m * 0.6], fill=(0, 0, 0, 0))
        jag = []
        c = cols - 1 - ((bite - 1) % cols)
        bx = x0 + m + c * gw - m * 0.3
        by = y0 + ((bite - 1) // cols + 1) * gh + m * 0.6
        for j in range(9):
            jag.append((bx + j * (x1 - bx) / 8, by + (14 if j % 2 else -6) * s))
        d.polygon([(bx, by - 30 * s)] + jag + [(x1, by - 30 * s)], fill=(0, 0, 0, 0))
        d.line(jag, fill=dk(col, 0.55), width=int(6 * s))
    if mold > 0:
        rng = np.random.RandomState(7)
        n = int(26 * mold)
        for k in range(n):
            cx_ = x0 + rng.uniform(0.1, 0.9) * (x1 - x0)
            cy_ = y0 + rng.uniform(0.05, 0.75) * (y1 - y0)
            rr = rng.uniform(16, 42) * s * (0.6 + 0.4 * mold)
            for j in range(7):
                a = j * 0.9 + k
                d.ellipse([cx_ + math.cos(a) * rr * 0.5 - rr * 0.6, cy_ + math.sin(a) * rr * 0.5 - rr * 0.6,
                           cx_ + math.cos(a) * rr * 0.5 + rr * 0.6, cy_ + math.sin(a) * rr * 0.5 + rr * 0.6], fill=MOLD + (200,))
            d.ellipse([cx_ - rr * 0.5, cy_ - rr * 0.5, cx_ + rr * 0.5, cy_ + rr * 0.5], fill=(200, 225, 190, 230))
    if wrap > 0:
        fy = y1 - (y1 - y0) * wrap
        foil = []
        for j in range(13):
            foil.append((x0 - 10 * s + j * (x1 - x0 + 20 * s) / 12, fy - (30 if j % 2 else 0) * s - 20 * s))
        d.polygon(foil + [(x1 + 10 * s, y1 + 10 * s), (x0 - 10 * s, y1 + 10 * s)], fill=(205, 210, 218))
        for j in range(12):
            xa = x0 + j * (x1 - x0) / 12
            d.line([(xa, fy), (xa + 20 * s, y1)], fill=(235, 238, 244), width=int(5 * s))
        sy = fy + (y1 - fy) * 0.22
        d.rounded_rectangle([x0 - 14 * s, sy, x1 + 14 * s, y1 + 14 * s], int(14 * s), fill=sleeve)
        d.rectangle([x0 - 14 * s, sy + 26 * s, x1 + 14 * s, sy + 40 * s], fill=lt(sleeve, 0.45))
        f = font(int(w * 0.17 * s))
        if y1 - sy > w * 0.3 * s:
            d.text(((x0 + x1) / 2, sy + (y1 - sy) * 0.55), 'MILK', font=f, fill=(255, 248, 235), anchor='mm',
                   stroke_width=int(4 * s), stroke_fill=dk(sleeve, 0.6))
    out = _down(im)
    _CB[key] = out
    return out


_GL = {}
def glow_sprite(r, col=(255, 200, 90), a=150):
    key = (int(r), col, a)
    if key not in _GL:
        g = Image.new('RGBA', (int(r * 2), int(r * 2)), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([r * 0.35, r * 0.35, r * 1.65, r * 1.65], fill=col + (a,))
        _GL[key] = g.filter(ImageFilter.GaussianBlur(r * 0.28))
    return _GL[key]


def flame(img, cx, cy, s, t, seed=0, glow=True):
    """Teardrop flame whose bottom sits at (cx, cy)."""
    fl = 1 + 0.08 * math.sin(t * 23 + seed * 3) + 0.05 * math.sin(t * 37 + seed)
    sway = 6 * s * math.sin(t * 11 + seed)
    if glow:
        g = glow_sprite(150 * s)
        paste_at(img, g, int(cx - g.width / 2), int(cy - 40 * s - g.height / 2))
    d = ImageDraw.Draw(img)
    hgt = 90 * s * fl
    pts = []
    for k in range(25):
        a = k / 24 * 2 * math.pi
        x = math.sin(a) * 24 * s * (1 - 0.6 * (0.5 - 0.5 * math.cos(a)) ** 0)
        y = -(0.5 - 0.5 * math.cos(a))
        pts.append((x, y))
    outer = [(cx + 26 * s * math.sin(k / 24 * 2 * math.pi) * (0.25 + 0.75 * math.sin(k / 24 * math.pi) ** 0.5) * (1 if k <= 12 else 1)
              + sway * (1 - (0.5 + 0.5 * math.cos(k / 24 * 2 * math.pi))),
              cy - hgt * (0.5 - 0.5 * math.cos(k / 24 * 2 * math.pi)) ** 1.3) for k in range(25)]
    d.polygon(outer, fill=(255, 150, 40))
    inner = [(cx + (x - cx) * 0.55 + sway * 0.2, cy - (cy - y) * 0.6 - 4 * s) for x, y in outer]
    d.polygon(inner, fill=(255, 235, 140))
    d.ellipse([cx - 7 * s, cy - 14 * s, cx + 7 * s, cy + 2 * s], fill=(120, 170, 255))


def candle(img, cx, base, h=320, w=90, col=(250, 240, 215), lit=True, t=0.0, seed=0, smoke=None):
    d = ImageDraw.Draw(img)
    top = base - h
    d.rounded_rectangle([cx - w / 2, top, cx + w / 2, base], int(w * 0.12), fill=col, outline=dk(col, 0.75), width=4)
    d.rectangle([cx - w / 2 + 6, top + 10, cx - w / 2 + w * 0.22, base - 6], fill=lt(col, 0.4))
    d.ellipse([cx - w / 2, top - w * 0.12, cx + w / 2, top + w * 0.12], fill=lt(col, 0.2), outline=dk(col, 0.75), width=3)
    rng = np.random.RandomState(seed + 3)
    for k in range(3):
        x = cx - w / 2 + w * (0.2 + 0.3 * k) + rng.uniform(-6, 6)
        L = h * rng.uniform(0.12, 0.3)
        d.rounded_rectangle([x - w * 0.07, top - 2, x + w * 0.07, top + L], int(w * 0.07), fill=lt(col, 0.1))
        d.ellipse([x - w * 0.09, top + L - w * 0.1, x + w * 0.09, top + L + w * 0.08], fill=lt(col, 0.1))
    d.line([(cx, top), (cx + 2, top - w * 0.25)], fill=(50, 40, 35), width=max(3, int(w * 0.06)))
    if lit:
        flame(img, cx + 2, top - w * 0.18, w / 90, t, seed)
    elif smoke is not None and 0 <= t - smoke < 1.4:
        u = t - smoke
        for k in range(8):
            y = top - w * 0.25 - k * 26 - u * 90
            x = cx + 20 * math.sin(k * 0.8 + u * 5)
            a = int(170 * (1 - u / 1.4) * (1 - k / 9))
            d.ellipse([x - 10 - k * 2, y - 10 - k * 2, x + 10 + k * 2, y + 10 + k * 2], fill=(200, 200, 205, a))


def oil_lamp(img, cx, base, s=1.0, t=0.0, lit=True):
    d = ImageDraw.Draw(img)
    if lit:
        g = glow_sprite(330 * s, (255, 220, 120), 170)
        paste_at(img, g, int(cx - g.width / 2), int(base - 300 * s - g.height / 2))
    brass, dbr = (214, 164, 70), (150, 105, 35)
    d.polygon([(cx - 90 * s, base), (cx + 90 * s, base), (cx + 60 * s, base - 40 * s), (cx - 60 * s, base - 40 * s)], fill=brass, outline=dbr)
    d.rectangle([cx - 18 * s, base - 110 * s, cx + 18 * s, base - 40 * s], fill=brass, outline=dbr)
    d.ellipse([cx - 95 * s, base - 230 * s, cx + 95 * s, base - 95 * s], fill=(205, 230, 235, 230), outline=dbr, width=int(5 * s))
    d.ellipse([cx - 80 * s, base - 170 * s, cx + 80 * s, base - 105 * s], fill=(235, 190, 90, 200))
    d.rectangle([cx - 55 * s, base - 250 * s, cx + 55 * s, base - 222 * s], fill=brass, outline=dbr)
    ch = [(cx - 40 * s, base - 250 * s), (cx - 52 * s, base - 320 * s), (cx - 26 * s, base - 380 * s), (cx - 26 * s, base - 470 * s),
          (cx + 26 * s, base - 470 * s), (cx + 26 * s, base - 380 * s), (cx + 52 * s, base - 320 * s), (cx + 40 * s, base - 250 * s)]
    if lit:
        flame(img, cx, base - 262 * s, 0.9 * s, t, 5, glow=False)
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).polygon(ch, fill=(230, 245, 250, 90), outline=(255, 255, 255, 220))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    d.line([(cx - 30 * s, base - 300 * s), (cx - 18 * s, base - 440 * s)], fill=(255, 255, 255, 200), width=int(6 * s))
    d.arc([cx + 60 * s, base - 200 * s, cx + 150 * s, base - 90 * s], -90, 90, fill=dbr, width=int(10 * s))


def milk_jug(img, cx, cy, s=1.0, rot=0.0, pour=None, t=0.0, target=None):
    lay, d = _ss(360 * s, 420 * s)
    S_ = SS
    W_, H_ = 360 * s * S_, 420 * s * S_
    d.polygon([(W_ * 0.22, H_ * 0.18), (W_ * 0.78, H_ * 0.18), (W_ * 0.86, H_ * 0.9), (W_ * 0.14, H_ * 0.9)], fill=(250, 250, 246),
              outline=(150, 160, 175), width=int(6 * S_))
    d.polygon([(W_ * 0.17, H_ * 0.5), (W_ * 0.83, H_ * 0.5), (W_ * 0.845, H_ * 0.62), (W_ * 0.155, H_ * 0.62)], fill=(80, 130, 200))
    d.polygon([(W_ * 0.22, H_ * 0.18), (W_ * 0.05, H_ * 0.08), (W_ * 0.3, H_ * 0.13)], fill=(250, 250, 246), outline=(150, 160, 175))
    d.ellipse([W_ * 0.22, H_ * 0.13, W_ * 0.78, H_ * 0.24], fill=(255, 255, 255), outline=(150, 160, 175), width=int(5 * S_))
    d.arc([W_ * 0.7, H_ * 0.28, W_ * 1.0, H_ * 0.7], -80, 80, fill=(250, 250, 246), width=int(22 * S_))
    d.arc([W_ * 0.7, H_ * 0.28, W_ * 1.0, H_ * 0.7], -80, 80, fill=(150, 160, 175), width=int(4 * S_))
    put(img, _down(lay), cx, cy, 1.0, rot)


def cond_can(s=1.0):
    lay, d = _ss(240 * s, 300 * s)
    S_ = SS
    W_, H_ = 240 * s * S_, 300 * s * S_
    d.rectangle([W_ * 0.06, H_ * 0.1, W_ * 0.94, H_ * 0.92], fill=(190, 195, 205))
    d.rectangle([W_ * 0.06, H_ * 0.22, W_ * 0.94, H_ * 0.82], fill=(250, 248, 238))
    d.rectangle([W_ * 0.06, H_ * 0.22, W_ * 0.94, H_ * 0.32], fill=(60, 110, 190))
    d.rectangle([W_ * 0.06, H_ * 0.72, W_ * 0.94, H_ * 0.82], fill=(60, 110, 190))
    d.ellipse([W_ * 0.06, H_ * 0.04, W_ * 0.94, H_ * 0.16], fill=(215, 220, 228), outline=(140, 145, 155), width=int(4 * S_))
    d.ellipse([W_ * 0.06, H_ * 0.86, W_ * 0.94, H_ * 0.98], fill=(160, 165, 175))
    f = font(int(34 * s * S_))
    d.text((W_ / 2, H_ * 0.45), 'MILK', font=f, fill=(60, 110, 190), anchor='mm')
    # little cow-free milk drop icon
    d.ellipse([W_ * 0.42, H_ * 0.53, W_ * 0.58, H_ * 0.67], fill=(150, 190, 240))
    d.polygon([(W_ * 0.43, H_ * 0.58), (W_ * 0.57, H_ * 0.58), (W_ * 0.5, H_ * 0.5)], fill=(150, 190, 240))
    return _down(lay)


def mug(img, cx, cy, s=1.0, drink=(120, 72, 42), t=0.0, steam_on=True):
    d = ImageDraw.Draw(img)
    floor_shadow(img, cx, cy + 150 * s, 260 * s, 0.3)
    d.arc([cx + 70 * s, cy - 70 * s, cx + 190 * s, cy + 80 * s], -80, 80, fill=(235, 90, 80), width=int(26 * s))
    d.rounded_rectangle([cx - 120 * s, cy - 120 * s, cx + 120 * s, cy + 140 * s], int(30 * s), fill=(235, 90, 80), outline=(170, 55, 50), width=int(6 * s))
    d.ellipse([cx - 120 * s, cy - 150 * s, cx + 120 * s, cy - 90 * s], fill=(250, 120, 110), outline=(170, 55, 50), width=int(6 * s))
    d.ellipse([cx - 104 * s, cy - 140 * s, cx + 104 * s, cy - 100 * s], fill=drink)
    d.rectangle([cx - 100 * s, cy - 60 * s, cx - 80 * s, cy + 100 * s], fill=(250, 140, 130))
    if steam_on:
        steam(img, cx, cy - 160 * s, t, 3, 240 * s)


def swiss_flag(img, cx, cy, size=140, t=0.0, pole=True):
    d = ImageDraw.Draw(img)
    if pole:
        d.line([(cx - size * 0.6, cy - size * 0.5), (cx - size * 0.6, cy + size * 2.2)], fill=(120, 90, 60), width=10)
    lay = Image.new('RGBA', (size, size), (220, 30, 40, 255))
    ld = ImageDraw.Draw(lay)
    a, b = size * 0.2, size * 0.4
    ld.rectangle([size / 2 - a / 2, size / 2 - b, size / 2 + a / 2, size / 2 + b], fill=(255, 255, 255))
    ld.rectangle([size / 2 - b, size / 2 - a / 2, size / 2 + b, size / 2 + a / 2], fill=(255, 255, 255))
    put(img, lay, cx, cy, 1.0, 4 * math.sin(t * 4))


def xmark(img, cx, cy, t, t0, r=160):
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.25), 2)
    d = ImageDraw.Draw(img)
    R = r * u
    for sgn in (1, -1):
        d.line([(cx - R, cy - R * sgn), (cx + R, cy + R * sgn)], fill=(255, 255, 255), width=46)
    for sgn in (1, -1):
        d.line([(cx - R, cy - R * sgn), (cx + R, cy + R * sgn)], fill=(225, 40, 50), width=30)


def heart_pop(img, cx, cy, t, t0, r=60, col=(235, 70, 110)):
    if t < t0:
        return
    u = (t - t0)
    d = ImageDraw.Draw(img)
    rr = r * ease_back(clamp01(u / 0.3), 2)
    y = cy - 40 * u
    charm_draw(d, cx, y, rr, 'heart', col)


def squiggle(img, cx, cy, t, n=4, r=170, col=(120, 200, 90)):
    d = ImageDraw.Draw(img)
    for k in range(n):
        a = math.radians(-150 + k * 40)
        pts = []
        for j in range(8):
            rr = r + j * 12
            pts.append((cx + math.cos(a) * rr + 10 * math.sin(j * 1.8 + t * 12), cy + math.sin(a) * rr + 10 * math.cos(j * 1.8 + t * 12)))
        d.line(pts, fill=col, width=10, joint='curve')


# characters
DANIEL = dict(skin='light', hair='short', hair_color=(95, 60, 35), top=(245, 238, 222), bottom=(70, 60, 55),
              apron=(140, 95, 55), mustache=True)
FANNY = dict(PRESETS['woman'], skin='light', hair='bun', hair_color=(110, 70, 40), top=(250, 248, 245), bottom=(250, 248, 245), dress=True)
CAILLER = dict(PRESETS['chef'], skin='light', hair_color=(170, 170, 175), apron=(110, 70, 40))
HENRI = dict(skin='light', hair='side', hair_color=(130, 120, 110), top=(55, 85, 70), bottom=(50, 50, 60), mustache=True,
             hat='fedora', hat_color=(45, 40, 40), glasses=True)
MGIRL = dict(PRESETS['girl'], top=(250, 130, 175), bottom=(70, 100, 180), hair_color=(85, 50, 30))
CUSTOMER = dict(PRESETS['grandma'], glasses=False, hair_color=(120, 80, 50), top=(90, 120, 170), hat=None)
CHOCMAKER = dict(PRESETS['chef'], skin='brown', mustache=False, apron=(110, 70, 40))


# ---------------------------------------------------------------- settings
def planks(d, y0, y1, base=(176, 122, 78)):
    for k in range(y0, y1, 72):
        d.rectangle([0, k, PW, k + 68], fill=(base[0] + (k // 72 % 3) * 7, base[1] + (k // 72 % 2) * 4, base[2]))
        d.line([(0, k + 68), (PW, k + 68)], fill=dk(base, 0.7), width=4)
        for x in range((k * 37) % 300, PW, 430):
            d.line([(x, k), (x, k + 68)], fill=dk(base, 0.78), width=3)


@cached
def candle_shop_plate():
    im = Image.new('RGBA', (PW, PH), (176, 122, 78))
    d = ImageDraw.Draw(im)
    planks(d, 0, 1700)
    window(d, 70, 260, 430, 760, 'mountains', (240, 232, 210))
    # ceiling beam + hanging candle bundles
    d.rectangle([0, 110, PW, 170], fill=(110, 72, 42))
    for k, x in enumerate((560, 760, 960, 1160)):
        d.line([(x, 170), (x, 330)], fill=(90, 70, 50), width=5)
        for j in (-1, 1):
            d.rounded_rectangle([x + j * 22 - 14, 300, x + j * 22 + 14, 560 - 30 * (k % 2)], 8,
                                fill=[(250, 240, 210), (240, 200, 120), (230, 120, 110), (250, 240, 210)][k])
    # shelves of candles
    cols = [(250, 240, 215), (245, 205, 120), (225, 120, 110), (150, 190, 140), (250, 240, 215), (200, 160, 220)]
    for r, sy in enumerate((800, 1080, 1360)):
        d.rectangle([500, sy, PW, sy + 26], fill=(110, 72, 42))
        d.rectangle([500, sy + 26, PW, sy + 40], fill=(80, 50, 30))
        x = 530
        k = r
        while x < PW - 40:
            h = 120 + ((k * 53) % 5) * 26
            w = 46 + ((k * 31) % 3) * 16
            c = cols[k % len(cols)]
            d.rounded_rectangle([x, sy - h, x + w, sy], 8, fill=c, outline=dk(c, 0.75), width=3)
            d.rectangle([x + 6, sy - h + 8, x + 14, sy - 6], fill=lt(c, 0.4))
            d.line([(x + w / 2, sy - h), (x + w / 2, sy - h - 16)], fill=(50, 40, 35), width=4)
            x += w + 18
            k += 1
    # left: tall candle-dipping rack
    d.rectangle([60, 900, 420, 930], fill=(110, 72, 42))
    for k in range(6):
        x = 90 + k * 56
        d.line([(x, 930), (x, 960)], fill=(90, 70, 50), width=4)
        d.rounded_rectangle([x - 14, 960, x + 14, 1240 - 20 * (k % 3)], 10, fill=(250, 240, 215))
    d.rectangle([0, 1700, PW, PH], fill=(120, 80, 50))
    wood_floor(d, 1700, (140, 95, 60))
    return finish_plate(im, 0.42, 21)


def shop_counter(img, y=1560, col=(120, 78, 45)):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 40], fill=lt(col, 0.25))
    d.rectangle([-20, y + 40, PW + 20, PH], fill=col)
    for x in range(40, PW, 240):
        d.rectangle([x, y + 90, x + 190, PH - 60], outline=dk(col, 0.75), width=8)
    d.line([(-20, y), (PW + 20, y)], fill=lt(col, 0.45), width=6)


@cached
def workshop_plate():
    im = Image.new('RGBA', (PW, PH), (170, 95, 70))
    d = ImageDraw.Draw(im)
    for y in range(0, 1700, 64):
        off = 0 if (y // 64) % 2 == 0 else 70
        for x in range(-off, PW, 140):
            c = (170 + ((x * 13 + y * 7) % 25), 92 + ((x + y) % 15), 68)
            d.rectangle([x + 4, y + 4, x + 136, y + 60], fill=c)
    d.rectangle([0, 0, PW, 1700], outline=None)
    window(d, 820, 220, 1200, 680, 'mountains', (235, 225, 205))
    # shelves with stacked chocolate slabs and jars
    for sy in (900, 1180):
        d.rectangle([700, sy, PW, sy + 26], fill=(95, 60, 35))
        for k in range(5):
            x = 730 + k * 110
            for j in range(3):
                d.rectangle([x, sy - 26 - j * 30, x + 90, sy - 4 - j * 30], fill=(95 - j * 8, 55, 32), outline=(60, 35, 20), width=3)
    for k, c in enumerate([(220, 200, 160), (200, 150, 90), (240, 230, 200)]):
        x = 90 + k * 140
        d.rounded_rectangle([x, 760, x + 110, 900], 14, fill=c, outline=(120, 100, 80), width=4)
        d.rectangle([x + 10, 740, x + 100, 770], fill=(150, 110, 70))
    d.rectangle([60, 900, 520, 926], fill=(95, 60, 35))
    # copper kettle on the left
    d.ellipse([40, 1060, 520, 1300], fill=(205, 120, 70), outline=(140, 75, 40), width=8)
    d.rectangle([60, 1180, 500, 1560], fill=(200, 115, 65))
    d.ellipse([60, 1460, 500, 1640], fill=(180, 100, 55))
    d.rectangle([90, 1200, 130, 1540], fill=(235, 160, 110))
    d.ellipse([40, 1060, 520, 1300], outline=(140, 75, 40), width=8)
    d.ellipse([70, 1080, 490, 1280], fill=(90, 50, 30))
    # hanging molds
    for k in range(3):
        x = 600 + k * 70
        d.line([(x, 200), (x, 330)], fill=(80, 70, 60), width=4)
        d.rounded_rectangle([x - 26, 330, x + 26, 460], 8, fill=(190, 195, 205), outline=(120, 125, 135), width=4)
    d.rectangle([0, 1700, PW, PH], fill=(90, 80, 75))
    for y in range(1700, PH, 120):
        for x in range(-((y // 120) % 2) * 120, PW, 240):
            d.rectangle([x + 4, y + 4, x + 236, y + 116], fill=(105 + (x + y) % 20, 95, 90))
    return finish_plate(im, 0.42, 22)


def marble_table(img, y=1500):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 60], fill=(238, 236, 230))
    for k in range(9):
        x = (k * 173) % PW
        d.line([(x, y + 8), (x + 90, y + 50)], fill=(200, 198, 195), width=3)
    d.rectangle([-20, y + 60, PW + 20, y + 90], fill=(190, 188, 182))
    d.rectangle([-20, y + 90, PW + 20, PH], fill=(120, 78, 48))
    for x in range(60, PW, 300):
        d.rectangle([x, y + 140, x + 220, PH - 60], outline=(90, 58, 34), width=8)


def chalet(d, x0, base, w, h, wall=(160, 105, 60), trim=(250, 245, 235)):
    d.rectangle([x0, base - h, x0 + w, base], fill=wall)
    for k in range(int(base - h), int(base), 40):
        d.line([(x0, k), (x0 + w, k)], fill=dk(wall, 0.8), width=3)
    d.polygon([(x0 - 60, base - h + 10), (x0 + w / 2, base - h - w * 0.45), (x0 + w + 60, base - h + 10)], fill=(90, 55, 35))
    d.polygon([(x0 - 40, base - h + 4), (x0 + w / 2, base - h - w * 0.4), (x0 + w + 40, base - h + 4)], fill=(240, 245, 250))
    for j in range(2):
        for i in range(2):
            wx_ = x0 + w * (0.18 + 0.44 * i)
            wy = base - h + 60 + j * h * 0.42
            d.rectangle([wx_, wy, wx_ + w * 0.22, wy + h * 0.2], fill=(170, 210, 235), outline=trim, width=8)
            d.rectangle([wx_ - 26, wy, wx_ - 6, wy + h * 0.2], fill=(200, 60, 50))
            d.rectangle([wx_ + w * 0.22 + 6, wy, wx_ + w * 0.22 + 26, wy + h * 0.2], fill=(200, 60, 50))
            d.rectangle([wx_ - 10, wy + h * 0.2, wx_ + w * 0.22 + 10, wy + h * 0.2 + 30], fill=(120, 75, 45))
            for f in range(4):
                fx = wx_ + f * w * 0.07
                d.ellipse([fx, wy + h * 0.2 - 16, fx + 24, wy + h * 0.2 + 6], fill=[(235, 60, 90), (255, 200, 60)][f % 2])
    d.rectangle([x0 - 30, base - h * 0.48, x0 + w + 30, base - h * 0.44], fill=(120, 75, 45))


@cached
def swiss_street_plate():
    arr = vgrad(PW, PH, [(0, '#76C3EE'), (0.35, '#CDEBFA'), (0.5, '#E9F6FC'), (1, '#E9F6FC')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.polygon([(0, 900), (220, 520), (420, 760), (700, 380), (980, 720), (1150, 560), (PW, 700), (PW, 1200), (0, 1200)], fill=(120, 140, 170))
    d.polygon([(220, 520), (160, 620), (200, 600), (250, 640), (280, 600)], fill=(250, 252, 255))
    d.polygon([(700, 380), (610, 520), (660, 500), (720, 540), (790, 500)], fill=(250, 252, 255))
    d.polygon([(1150, 560), (1100, 640), (1160, 620), (1200, 650)], fill=(250, 252, 255))
    d.polygon([(0, 1150), (PW, 1050), (PW, 1500), (0, 1500)], fill=(110, 170, 90))
    for k in range(12):
        tx = 40 + k * 115
        ty = 1120 - (k * 9) % 40
        d.polygon([(tx, ty - 120), (tx - 40, ty), (tx + 40, ty)], fill=(50, 110, 70))
    for y, (x0, w, h) in ((1640, (20, 520, 760)), (1640, (760, 520, 760))):
        chalet(d, x0, y, w, h)
    d.rectangle([0, 1640, PW, PH], fill=(170, 165, 160))
    for y in range(1640, PH, 70):
        for x in range(-((y // 70) % 2) * 60, PW, 120):
            d.rounded_rectangle([x + 4, y + 4, x + 116, y + 66], 16, fill=(185 + (x * 3 + y) % 20, 178, 170))
    # fence between the houses
    for k in range(6):
        x = 560 + k * 36
        d.rectangle([x, 1440, x + 22, 1650], fill=(240, 235, 225), outline=(160, 150, 140), width=3)
    d.rectangle([550, 1490, 760, 1506], fill=(240, 235, 225))
    d.rectangle([550, 1580, 760, 1596], fill=(240, 235, 225))
    return finish_plate(im, 0.35, 23)


def factory_bld(d, cx, base, w, h, col=(185, 95, 75), chim=2):
    x0 = cx - w / 2
    for k in range(chim):
        x = x0 + w * (0.15 + 0.35 * k)
        d.rectangle([x, base - h - 220, x + 60, base - h + 10], fill=dk(col, 0.8))
        d.rectangle([x - 6, base - h - 240, x + 66, base - h - 210], fill=dk(col, 0.6))
    n = max(2, int(w / 160))
    for k in range(n):
        xa = x0 + k * w / n
        d.polygon([(xa, base - h), (xa + w / n, base - h), (xa + w / n, base - h - 90)], fill=dk(col, 0.85))
    d.rectangle([x0, base - h, x0 + w, base], fill=col, outline=dk(col, 0.6), width=6)
    for j in range(2):
        for k in range(n * 2):
            wx_ = x0 + 30 + k * (w - 60) / (n * 2)
            d.rectangle([wx_, base - h + 50 + j * h * 0.4, wx_ + (w - 60) / (n * 2) - 26, base - h + 50 + j * h * 0.4 + h * 0.25],
                        fill=(250, 220, 140), outline=dk(col, 0.6), width=4)


def bar_hero(img, t, cx=540, cy=1340, w=640, bite=1, wrap=0.34, rot=-7, z=1.0):
    floor_shadow(img, cx + 20, cy + w * 1.0, w * 0.8, 0.35)
    put(img, choc_bar(w, CHOC_MILK, wrap=wrap, bite=bite), cx, cy + 8 * math.sin(t * 2.2), z, rot + 2 * math.sin(t * 1.7))


# ---------------------------------------------------------------- scenes
# 0  The milk chocolate we know was invented by a guy who made candles.
class C0(Sc):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (ww(self, 'chocolate') - 0.02, 'crack', 0.45), (ww(self, 'invented') - 0.05, 'chime', 0.35),
                (ww(self, 'guy') - 0.05, 'swipe', 0.35), (ww(self, 'candles') - 0.05, 'bloop', 0.4), (ww(self, 'candles') + 0.1, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.1, 640, 1180)]
    def plate(self):
        im = kitchen_plate()
        table_front(im, 1780)
        return im
    def dyn(self, img, t):
        ch = ww(self, 'chocolate') - 0.02
        inv = ww(self, 'invented') - 0.05
        gy = ww(self, 'guy') - 0.05
        cd = ww(self, 'candles') - 0.05
        bar_hero(img, t, bite=1 if t >= ch else 0)
        # circle the pale milk-chocolate pieces from frame 0
        ering(img, 540, 1190, 350, 440, t, -0.5, col=(255, 214, 40), width=16)
        if t >= ch and t < ch + 0.5:
            sparks(img, 800, 760, t, ch, 10, 200)
        if t >= inv:
            d = ImageDraw.Draw(img)
            for k in range(4):
                a = math.radians(k * 90 + 45 + t * 70)
                glint(d, 540 + math.cos(a) * 400, 1190 + math.sin(a) * 500, 24 + 8 * math.sin(t * 9 + k))
        if t >= gy:
            u = ease_out(clamp01((t - gy) / 0.35))
            P(img, DANIEL, -300 + 520 * u, 2620, t, 'happy' if t < cd else 'proud', talk=False, arm_l=20,
              arm_r=150 if t >= cd else 60, scale=0.85, look_dir=1)
        if t >= cd:
            u = ease_back(clamp01((t - cd) / 0.3), 2)
            candle(img, 1020, 1780, 420 * u, 120, (250, 240, 215), True, t, 2)
        arrow(img, 1200, 1560, 940, 1330, t, -0.5, col=(255, 214, 40))
        P(img, MGIRL, 1040, 2640, t, 'think' if t < cd else 'shocked', talk=False,
          arm_l=128 + 6 * math.sin(t * 7), arm_r=20 if t < cd else 150, scale=0.95, look_dir=-1)


# 1  Not a chef. Not a chocolate maker. Candles.
class C1(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'chef') - 0.05, 'pop', 0.4), (ww(self, 'chef') + 0.25, 'buzzer', 0.3),
                (ww(self, 'chocolate') - 0.05, 'pop', 0.4), (ww(self, 'maker') + 0.15, 'buzzer', 0.3),
                (ww(self, 'candles') - 0.05, 'bigpop', 0.45), (ww(self, 'candles') + 0.15, 'chime', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.04, CX, 1250), (ww(self, 'candles') - 0.1, 1.06, 1.12, 900, 1300)]
    def plate(self):
        return cabin_plate()
    def dyn(self, img, t):
        cf = ww(self, 'chef') - 0.05
        cm = ww(self, 'chocolate') - 0.05
        mk = ww(self, 'maker') + 0.15
        cd = ww(self, 'candles') - 0.05
        if True:
            s_ = ease_back(clamp01((t + 0.3) / 0.3), 2)
            a0 = P(img, PRESETS['chef'] | {}, 230, 2120, t, 'smile' if t < cf + 0.3 else 'sad', arm_l=150, arm_r=20, scale=0.8 * max(0.2, s_), phase=0.5)
            xmark(img, a0['head'][0], a0['head'][1] + 40, t, cf + 0.3, 150)
        if t >= cm:
            s_ = ease_back(clamp01((t - cm) / 0.3), 2)
            a = P(img, CHOCMAKER, 600, 2120, t, 'smile' if t < mk else 'sad', arm_l=20, arm_r=120, scale=0.8 * max(0.2, s_), phase=1.5)
            put(img, choc_bar(110, CHOC_DARK), a['hand_r'][0] + 10, a['hand_r'][1] - 80, 1.0, 20)
            xmark(img, a['head'][0], a['head'][1] + 40, t, mk, 150)
        if t >= cd:
            s_ = ease_back(clamp01((t - cd) / 0.3), 2)
            for k, (x, h) in enumerate(((820, 260), (1190, 330), (640, 200))):
                candle(img, x, 1180, h * s_, 80, [(250, 240, 215), (240, 200, 120), (225, 120, 110)][k], True, t, k)
            a = P(img, DANIEL, 1000, 2160, t, 'proud', talk=False, arm_l=150, arm_r=30, scale=0.92 * max(0.2, s_), look_dir=-1)
            candle(img, a['hand_l'][0], a['hand_l'][1] + 20, 200, 70, (250, 240, 215), True, t, 4)


# 2  Daniel Peter ran a candle business in Switzerland, until cheap oil lamps stole his customers.
class C2(Sc):
    def events(self):
        oil = ww(self, 'oil') - 0.05
        st = ww(self, 'stole') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'daniel') - 0.05, 'pop', 0.4), (ww(self, 'candle') - 0.03, 'cash', 0.35),
                (ww(self, 'switzerland') - 0.05, 'chime', 0.35), (ww(self, 'until') - 0.05, 'scratch', 0.3),
                (oil, 'bloop', 0.4), (st, 'wind', 0.35), (st + 0.1, 'buzzer', 0.22)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1200), (ww(self, 'switzerland') - 0.1, 1.05, 1.08, 520, 1150),
                (ww(self, 'oil') - 0.15, 1.04, 1.1, 800, 1250)]
    def plate(self):
        return candle_shop_plate()
    def dyn(self, img, t):
        dn = ww(self, 'daniel') - 0.05
        sw = ww(self, 'switzerland') - 0.05
        un = ww(self, 'until') - 0.05
        oil = ww(self, 'oil') - 0.05
        st = ww(self, 'stole') - 0.05
        if t >= sw:
            u = ease_back(clamp01((t - sw) / 0.3), 2)
            swiss_flag(img, 250, 470, int(150 * max(0.2, u)), t, pole=False)
        P(img, DANIEL, 470, 1990, t, 'happy' if t < un else ('nervous' if t < st else 'sad'), talk=talk_frame(t) and False,
          arm_l=30, arm_r=110 if t < un else 40, scale=0.92, look_dir=1 if t >= oil else 0)
        shop_counter(img, 1600)
        for k, x in enumerate((160, 300, 640, 760)):
            candle(img, x, 1600, 200 + (k % 2) * 60, 70, [(250, 240, 215), (240, 200, 120), (225, 120, 110), (150, 190, 140)][k],
                   t < st + 0.1 * k, t, k, smoke=st + 0.1 * k)
        chip_at(img, 'DANIEL PETER', 470, 720, t, dn, dot=(200, 120, 60)) if t < sw else None
        if t >= oil:
            u = ease_out(clamp01((t - oil) / 0.5))
            x = 1500 - 430 * u
            a = P(img, CUSTOMER, x, 2100, t, 'happy', talk=False, arm_l=75, arm_r=20, scale=0.92, look_dir=-1, bob=1.4)
            oil_lamp(img, a['hand_l'][0] - 40, a['hand_l'][1] + 60, 0.7, t)
        elif t >= un:
            oil_lamp(img, 1080, 1600, 0.85 * ease_back(clamp01((t - un) / 0.3), 2), t, lit=False)


# 3  Luckily, he'd married the daughter of a chocolate maker, so he switched to chocolate.
class C3(Sc):
    def events(self):
        sw = ww(self, 'switched') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'married') - 0.05, 'chime', 0.4), (ww(self, 'married') + 0.2, 'party', 0.3),
                (ww(self, 'daughter') - 0.05, 'pop', 0.35), (ww(self, 'maker') - 0.05, 'pop', 0.4), (sw, 'whoosh', 0.4) if False else (sw, 'swipe', 0.45),
                (sw + 0.25, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1200), (ww(self, 'maker') - 0.15, 1.05, 1.08, 900, 1200),
                (ww(self, 'switched') - 0.1, 1.08, 1.13, 520, 1250)]
    def plate(self):
        return workshop_plate()
    def dyn(self, img, t):
        mr = ww(self, 'married') - 0.05
        dg = ww(self, 'daughter') - 0.05
        mk = ww(self, 'maker') - 0.05
        sw = ww(self, 'switched') - 0.05
        # father, the chocolate maker, with a tray of chocolate
        if t >= dg - 0.2:
            u = ease_out(clamp01((t - dg + 0.2) / 0.4))
            a = P(img, CAILLER, 1500 - 420 * u, 2120, t, 'happy' if t < mk else 'proud', arm_l=110, arm_r=110, scale=0.85, look_dir=-1, phase=2)
            hx = (a['hand_l'][0] + a['hand_r'][0]) / 2
            hy = a['hand_l'][1]
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([hx - 190, hy - 30, hx + 190, hy + 10], 10, fill=(190, 195, 205), outline=(120, 125, 135), width=5)
            for k in range(4):
                put(img, choc_bar(70, CHOC_DARK), hx - 135 + k * 90, hy - 80, 1.0, 90)
        P(img, FANNY, 640, 2100, t, 'happy' if t < mr else 'smile', arm_l=40, arm_r=30, scale=0.88, look_dir=-1, phase=1)
        a = P(img, DANIEL, 300, 2100, t, 'happy' if t < sw else 'proud', arm_l=140 if t >= sw else 40, arm_r=40, scale=0.9, look_dir=1)
        hx, hy = a['hand_l']
        if t < sw:
            candle(img, hx, hy + 20, 200, 70, (250, 240, 215), True, t, 1)
        else:
            u = ease_back(clamp01((t - sw) / 0.3), 2)
            put(img, choc_bar(int(150 * max(0.3, u)), CHOC_DARK), hx, hy - 120, 1.0, 10 * math.sin(t * 6))
            d = ImageDraw.Draw(img)
            for k in range(3):
                aa = math.radians(k * 120 + t * 90)
                glint(d, hx + math.cos(aa) * 170, hy - 120 + math.sin(aa) * 170, 22)
        if t >= mr:
            heart_pop(img, 470, 900, t, mr, 80)
            heart_pop(img, 360, 1000, t, mr + 0.15, 50, (250, 120, 150))
            heart_pop(img, 590, 1010, t, mr + 0.3, 45)


# 4  Back then, chocolate was dark and bitter, and he wanted to soften it with milk.
class C4(Sc):
    def events(self):
        mk = ww(self, 'milk') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'dark') - 0.05, 'thud', 0.4), (ww(self, 'bitter') - 0.05, 'buzzer', 0.3),
                (ww(self, 'wanted') - 0.05, 'pop', 0.35), (mk, 'bloop', 0.45), (mk + 0.2, 'splat', 0.25)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1200), (ww(self, 'bitter') - 0.1, 1.1, 1.14, 520, 1300), (ww(self, 'wanted') - 0.1, 1.0, 1.06, CX, 1200)]
    def plate(self):
        im = workshop_plate()
        marble_table(im, 1560)
        return im
    def dyn(self, img, t):
        dkk = ww(self, 'dark') - 0.05
        bt = ww(self, 'bitter') - 0.05
        wt = ww(self, 'wanted') - 0.05
        mk = ww(self, 'milk') - 0.05
        # dark slab broken on the table + dark drink
        put(img, choc_bar(300, CHOC_DARK, bite=2), 860, 1330, 1.0 + 0.06 * math.exp(-max(0, t - dkk) * 6) * (t >= dkk), 78)
        mug(img, 1080, 1420, 0.8, (60, 34, 22), t)
        a = P(img, DANIEL, 360, 2030, t, 'smile' if t < bt else ('angry' if t < wt else 'think'), talk=False,
              arm_l=30, arm_r=150 if bt <= t < wt else 40, scale=0.95, look_dir=1)
        if bt <= t < wt:
            hx, hy = a['hand_r']
            put(img, choc_bar(70, CHOC_DARK), hx, hy - 30, 1.0, 30)
            squiggle(img, a['head'][0], a['head'][1], t)
        if t >= mk:
            u = ease_out(clamp01((t - mk) / 0.3))
            milk_jug(img, 760 + 300 * (1 - u), 900, 1.1, -25 * u)
            d = ImageDraw.Draw(img)
            for k in range(3):
                aa = math.radians(k * 120 + t * 90)
                glint(d, 760 + math.cos(aa) * 230, 900 + math.sin(aa) * 230, 22)
        elif t >= wt:
            u = ease_back(clamp01((t - wt) / 0.3), 2)
            thought(img, 820, 820, 230, t, wt, inner=lambda im, cx, cy, uu: milk_jug(im, cx, cy, 0.7), tail=(470, 1150))


# 5  But milk is mostly water, and his chocolate kept going moldy.
class C5(Sc):
    def events(self):
        md = ww(self, 'moldy') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'milk') - 0.05, 'pop', 0.35), (ww(self, 'water') - 0.05, 'bloop', 0.45),
                (ww(self, 'chocolate') - 0.05, 'pop', 0.35), (ww(self, 'going') - 0.05, 'riser', 0.3), (md, 'splat', 0.45), (md + 0.2, 'buzzer', 0.22)]
    def shots(self):
        return [(0.0, 1.04, 1.1, 450, 1150), (ww(self, 'chocolate') - 0.12, 1.06, 1.12, 860, 1200)]
    def plate(self):
        im = workshop_plate()
        marble_table(im, 1640)
        return im
    def dyn(self, img, t):
        wa = ww(self, 'water') - 0.05
        ch = ww(self, 'chocolate') - 0.05
        go = ww(self, 'going') - 0.05
        # big glass of milk: water fills it at "water"
        d = ImageDraw.Draw(img)
        gx, gtop, gbot, gw = 440, 760, 1660, 470
        floor_shadow(img, gx, gbot + 20, gw, 0.35)
        d.polygon([(gx - gw / 2, gtop), (gx + gw / 2, gtop), (gx + gw * 0.42, gbot), (gx - gw * 0.42, gbot)], fill=(250, 250, 245))
        if t >= wa:
            u = ease_in_out(clamp01((t - wa) / 0.6))
            lvl = gbot - (gbot - gtop - 40) * 0.87 * u
            lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            ld.polygon([(gx - gw * 0.42 - (gw * 0.08) * (gbot - lvl) / (gbot - gtop), lvl), (gx + gw * 0.42 + (gw * 0.08) * (gbot - lvl) / (gbot - gtop), lvl),
                        (gx + gw * 0.42, gbot), (gx - gw * 0.42, gbot)], fill=(80, 160, 240, 200))
            img.alpha_composite(lay)
            d = ImageDraw.Draw(img)
            for k in range(6):
                ph = (t * 0.7 + k / 6) % 1
                bx = gx - 150 + (k * 61) % 300
                by = gbot - 40 - (gbot - lvl - 80) * ph
                d.ellipse([bx - 12, by - 12, bx + 12, by + 12], outline=(255, 255, 255), width=4)
            # droplet icons
            for k in range(3):
                dx = gx - 120 + k * 120
                dy = 640 - 20 * math.sin(t * 5 + k)
                if t >= wa + 0.2 * k:
                    d.ellipse([dx - 30, dy - 10, dx + 30, dy + 50], fill=(80, 160, 240), outline=(255, 255, 255), width=5)
                    d.polygon([(dx - 26, dy + 10), (dx + 26, dy + 10), (dx, dy - 50)], fill=(80, 160, 240))
        d.polygon([(gx - gw / 2, gtop), (gx + gw / 2, gtop), (gx + gw * 0.42, gbot), (gx - gw * 0.42, gbot)], outline=(170, 190, 210), width=10)
        d.line([(gx - gw * 0.36, gtop + 40), (gx - gw * 0.3, gbot - 60)], fill=(255, 255, 255), width=14)
        # chocolate bar on the table going moldy
        if t >= ch:
            m = clamp01((t - go) / 1.0) if t >= go else 0.0
            u = ease_back(clamp01((t - ch) / 0.3), 2)
            put(img, choc_bar(400, CHOC_MILK, mold=round(m * 10) / 10), 960, 1060, max(0.3, u), -75)
        P(img, DANIEL, 1060, 2560, t, 'think' if t < go else 'shocked', talk=False, arm_l=150 if t >= go else 40, arm_r=40 if t < go else 150,
          scale=0.85, look_dir=-1)


# 6  Then his neighbor helped out, a guy named Henri Nestlé.
class C6(Sc):
    def events(self):
        return [(0.03, 'swipe', 0.3), (ww(self, 'neighbor') - 0.05, 'pop', 0.4), (ww(self, 'helped') - 0.05, 'whoosh', 0.3) if False else (ww(self, 'helped') - 0.05, 'swipe', 0.35),
                (ww(self, 'helped') + 0.2, 'chime', 0.35), (ww(self, 'henri') - 0.05, 'pop', 0.4), (ww(self, 'nestlé') - 0.03, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1300), (ww(self, 'henri') - 0.1, 1.08, 1.12, 900, 1300)]
    def plate(self):
        return swiss_street_plate()
    def dyn(self, img, t):
        nb = ww(self, 'neighbor') - 0.05
        hp = ww(self, 'helped') - 0.05
        hn = ww(self, 'henri') - 0.05
        a = P(img, DANIEL, 330, 2560, t, 'sad' if t < hp else 'happy', talk=False, arm_l=30, arm_r=40 if t < hp + 0.3 else 120, scale=0.9, look_dir=1)
        if t < hp + 0.3:
            put(img, choc_bar(140, CHOC_MILK, mold=1.0), a['hand_l'][0], a['hand_l'][1] - 60, 1.0, -10)
        if t >= nb:
            u = ease_out(clamp01((t - nb) / 0.4))
            b = P(img, HENRI, 1450 - 470 * u, 2560, t, 'happy' if t < hn else 'proud', talk=False, arm_l=40 if t < hp else 120, arm_r=30,
                  scale=0.9, look_dir=-1, phase=1.3)
            if t >= hp:
                v = ease_in_out(clamp01((t - hp) / 0.45))
                hx, hy = b['hand_l']
                tx, ty = a['hand_r']
                x = hx + (tx + 60 - hx) * v
                y = hy - 100 + (ty - 120 - hy + 100) * v - 120 * math.sin(v * math.pi)
                put(img, cond_can(0.9), x, y, 1.0, -10 * v)
            else:
                hx, hy = b['hand_l']
                put(img, cond_can(0.9), hx, hy - 100, 1.0, 0)
        if t >= hn:
            chip_at(img, 'HENRI NESTLÉ', 900, 1220, t, hn, dot=(60, 130, 230))


# 7  Yep, that Nestlé.
class C7(Sc):
    punch = 0.12
    def events(self):
        return [(0.0, 'bigpop', 0.45), (ww(self, 'nestlé') - 0.05, 'boom', 0.35)]
    def shots(self):
        return [(0.0, 1.05, 1.12, CX, 1152)]
    def plate(self):
        return bedroom_plate()
    def dyn(self, img, t):
        ns = ww(self, 'nestlé') - 0.05
        bang(img, CX, 900, t, 0.0, 520, (255, 214, 40))
        bang(img, CX, 900, t, ns, 560, (255, 170, 60))
        a = P(img, MGIRL, CX, 2160, t, 'shocked', talk=False, arm_l=150, arm_r=150 if t >= ns else 120, scale=1.0)
        hx, hy = a['hand_l']
        put(img, choc_bar(200, CHOC_MILK, wrap=0.45, bite=1), hx - 20, hy - 140, 1.0, 15 + 5 * math.sin(t * 9))
        put(img, cond_can(0.8), a['hand_r'][0] + 20, a['hand_r'][1] - 110, 1.0, -12 + 5 * math.sin(t * 9))


# 8  In 1875, Peter cracked it with condensed milk, and at first it was a sweet powder you'd drink.
class C8(Sc):
    def events(self):
        cr = ww(self, 'cracked') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, '1875') - 0.05, 'tick', 0.4), (ww(self, '1875') + 0.6, 'ding', 0.35),
                (cr, 'crack', 0.4), (cr + 0.1, 'bigpop', 0.4), (ww(self, 'condensed') - 0.05, 'bloop', 0.45),
                (ww(self, 'first') - 0.05, 'swipe', 0.35), (ww(self, 'powder') - 0.05, 'rustle', 0.45), (ww(self, 'drink') - 0.03, 'chime', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.04, CX, 1200), (ww(self, 'cracked') - 0.1, 1.06, 1.1, 560, 1250),
                (ww(self, 'first') - 0.1, 1.0, 1.06, 760, 1250), (ww(self, 'drink') - 0.15, 1.08, 1.14, 760, 1250)]
    def plate(self):
        im = workshop_plate()
        marble_table(im, 1600)
        return im
    def dyn(self, img, t):
        yr = ww(self, '1875') - 0.05
        cr = ww(self, 'cracked') - 0.05
        cn = ww(self, 'condensed') - 0.05
        fs = ww(self, 'first') - 0.05
        pw = ww(self, 'powder') - 0.05
        dr = ww(self, 'drink') - 0.03
        if t < fs:
            year_badge(img, 1010, 780, 1875, t, yr)
            # copper pot on the table, Daniel stirring
            d = ImageDraw.Draw(img)
            a = P(img, DANIEL, 300, 2030, t, 'think' if t < cr else 'happy', talk=False,
                  arm_l=20, arm_r=95 + 10 * math.sin(t * 8), scale=0.95, look_dir=1)
            px, py = 740, 1400
            d.ellipse([px - 260, py - 70, px + 260, py + 60], fill=(205, 120, 70), outline=(140, 75, 40), width=8)
            mixc = CHOC_DARK if t < cn else tuple(int(CHOC_DARK[i] + (CHOC_MILK[i] - CHOC_DARK[i]) * clamp01((t - cn) / 1.0)) for i in range(3))
            d.ellipse([px - 230, py - 55, px + 230, py + 40], fill=mixc)
            for k in range(5):
                aa = t * 3 + k * 1.25
                d.arc([px - 60 - k * 34, py - 30 - k * 5, px + 60 + k * 34, py + 20 + k * 5], math.degrees(aa) % 360, math.degrees(aa) % 360 + 60,
                      fill=lt(mixc, 0.3), width=6)
            d.chord([px - 260, py - 10, px + 260, py + 260], 0, 180, fill=(200, 115, 65), outline=(140, 75, 40), width=8)
            hx, hy = a['hand_r']
            d.line([(hx, hy), (px - 40 + 40 * math.sin(t * 8), py - 10)], fill=(150, 100, 60), width=18)
            if t >= cn:
                u = ease_out(clamp01((t - cn) / 0.3))
                cx_, cy_ = 900, 1180 - 60 * (1 - u)
                put(img, cond_can(1.0), cx_, cy_, 1.0, 120 * u)
                if t >= cn + 0.25:
                    pts = [(cx_ - 90 + 6 * math.sin(t * 9 + j), cy_ + 60 + j * 22) for j in range(6)]
                    d = ImageDraw.Draw(img)
                    d.line(pts[:min(6, int((t - cn - 0.25) * 40) + 2)], fill=(252, 246, 225), width=30, joint='curve')
            bang(img, 740, 1150, t, cr, 140, (255, 214, 40))
        else:
            # sweet powder you drink
            d = ImageDraw.Draw(img)
            a = P(img, DANIEL, 1020, 2030, t, 'happy' if t < dr else 'proud', talk=False, arm_l=40 if t < dr else 140, arm_r=30,
                  scale=0.92, look_dir=-1)
            # tin of powder
            tx, ty = 330, 1400
            d.rectangle([120, 1400, 840, 1610], fill=(150, 100, 60), outline=(95, 60, 35), width=8)
            for k in range(3):
                d.line([(130, 1460 + k * 50), (830, 1460 + k * 50)], fill=(120, 80, 45), width=5)
            floor_shadow(img, tx, ty + 20, 300, 0.35)
            d.rectangle([tx - 150, ty - 260, tx + 150, ty], fill=(190, 140, 80), outline=(120, 85, 45), width=8)
            d.rectangle([tx - 150, ty - 190, tx + 150, ty - 90], fill=(250, 240, 220))
            d.text((tx, ty - 140), 'COCOA', font=font(56), fill=(120, 75, 40), anchor='mm')
            d.ellipse([tx - 150, ty - 290, tx + 150, ty - 230], fill=(205, 155, 95), outline=(120, 85, 45), width=6)
            if t >= pw:
                u = ease_back(clamp01((t - pw) / 0.3), 2)
                d.chord([600 - 170 * u, 1330 - 140 * u, 600 + 170 * u, 1330 + 70 * u], 180, 360, fill=(190, 140, 95))
                for k in range(16):
                    ph = (t * 1.5 + k / 16) % 1
                    x = 600 - 120 + (k * 37) % 240
                    y = 1170 - 60 * ph
                    d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(200, 155, 105, int(255 * (1 - ph))))
                d.ellipse([430, 1282, 770, 1318], fill=(140, 140, 150))
            if t >= dr:
                hx, hy = a['hand_l']
                mug(img, hx - 40, hy - 60, 0.7, (150, 100, 65), t)



# 9  Years later, his company became part of Nestlé. And it all started because...
class C9(Sc):
    def events(self):
        an = ww(self, 'and') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'company') - 0.05, 'pop', 0.4), (ww(self, 'became') - 0.05, 'whoosh', 0.35) if False else (ww(self, 'became') - 0.05, 'swipe', 0.4),
                (ww(self, 'part') + 0.1, 'thud', 0.45), (ww(self, 'nestlé') - 0.03, 'ding', 0.4), (an, 'riser', 0.35), (ww(self, 'because') - 0.05, 'pop', 0.4)]
    def shots(self):
        an = ww(self, 'and') - 0.05
        return [(0.0, 1.0, 1.06, CX, 1250), (an, 1.0, 1.08, 640, 1180)]
    def plate(self):
        return swiss_street_plate()
    def dyn(self, img, t):
        cp = ww(self, 'company') - 0.05
        bc = ww(self, 'became') - 0.05
        pt = ww(self, 'part') + 0.1
        an = ww(self, 'and') - 0.05
        if t < an:
            # cover the houses with a factory skyline
            d = ImageDraw.Draw(img)
            d.rectangle([0, 1100, PW, 1660], fill=(150, 195, 120))
            v = ease_in_out(clamp01((t - bc) / 0.6)) if t >= bc else 0
            if t < pt:
                u = ease_back(clamp01((t - cp) / 0.3), 2) if t >= cp else 0.0
                if u > 0.2:
                    factory_bld(d, 330 + 120 * v, 1660, 440 * u, 560 * u, (190, 110, 80), 2)
                factory_bld(d, 980 - 120 * v, 1660, 460, 600, (120, 130, 160), 2)
            else:
                u = ease_back(clamp01((t - pt) / 0.3), 2)
                factory_bld(d, CX, 1660, 900 * (0.8 + 0.2 * u), 680 * (0.8 + 0.2 * u), (160, 120, 100), 3)
                bang(img, CX, 900, t, pt, 160, (255, 214, 40))
            steam(img, 300, 820, t, 2, 300)
            chip_at(img, '1929', CX, 760, t, pt, dot=(220, 60, 70))
            P(img, MGIRL, 1050, 2620, t, 'smile' if t < pt else 'shocked', talk=False, arm_l=130 if t >= pt else 40, arm_r=30, scale=0.9, look_dir=-1)
        else:
            # loop back to the opening: the bar, the candle, the puzzled girl
            img.alpha_composite(kitchen_plate())
            table_front(img, 1780)
            bar_hero(img, t, bite=1)
            ering(img, 540, 1190, 350, 440, t, an + 0.1, col=(255, 214, 40), width=16)
            candle(img, 1020, 1780, 420, 120, (250, 240, 215), True, t, 2)
            P(img, MGIRL, 1040, 2640, t, 'think', talk=False, arm_l=128 + 6 * math.sin(t * 7), arm_r=20, scale=0.95, look_dir=-1)


SCENES = [C0, C1, C2, C3, C4, C5, C6, C7, C8, C9]


# ================================================================ Why Your Cat Can Live Indoors (kitty litter, 2026-12-15)
ORANGE = (238, 150, 70)
GREYCAT = (150, 150, 160)
CLAY = (196, 186, 170)
SAND = (226, 196, 140)
ASH = (128, 126, 128)
KRAFT = (196, 150, 98)

_CAT = {}
def cat_sit(w=500, col=ORANGE, expr='open', tail=0.0, look=0.0, stripes=True, belly=(255, 246, 232)):
    """Front-facing sitting cartoon cat. Sprite is w x 1.3w; bottom-centre = where it sits.
    expr: open, happy, shocked, closed, think. tail: -1..1 sway."""
    key = (int(w), col, expr, round(tail, 1), round(look, 1), stripes, belly)
    if key in _CAT:
        return _CAT[key]
    H_ = int(w * 1.3)
    im, d = _ss(w * 1.5, H_)
    s = SS
    W2 = w * 1.5 * s
    cx = W2 / 2
    hh = H_ * s
    ink = dk(col, 0.45)
    # tail (behind body)
    tp = []
    for k in range(12):
        u = k / 11
        ang = math.radians(-20 + 120 * u) if True else 0
        x = cx + w * s * (0.30 + 0.32 * u) + math.sin(u * 3.0) * w * s * 0.05 * tail * 3
        y = hh * 0.96 - hh * 0.62 * u ** 1.2 + tail * w * s * 0.08 * u
        tp.append((x, y))
    d.line(tp, fill=ink, width=int(w * 0.13 * s), joint='curve')
    d.line(tp, fill=col, width=int(w * 0.10 * s), joint='curve')
    ex_, ey_ = tp[-1]
    d.ellipse([ex_ - w * 0.05 * s, ey_ - w * 0.05 * s, ex_ + w * 0.05 * s, ey_ + w * 0.05 * s], fill=dk(col, 0.8))
    # body
    bx0, by0, bx1, by1 = cx - w * 0.36 * s, hh * 0.36, cx + w * 0.36 * s, hh * 0.99
    d.ellipse([bx0, by0, bx1, by1], fill=col, outline=ink, width=int(5 * s))
    d.ellipse([cx - w * 0.2 * s, hh * 0.45, cx + w * 0.2 * s, hh * 0.97], fill=belly)
    if stripes:
        for k in range(3):
            y = hh * (0.55 + 0.11 * k)
            for sx in (-1, 1):
                d.arc([cx + sx * w * 0.36 * s - w * 0.14 * s, y - w * 0.05 * s, cx + sx * w * 0.36 * s + w * 0.14 * s, y + w * 0.05 * s],
                      0 if sx < 0 else 180, 180 if sx < 0 else 360, fill=dk(col, 0.72), width=int(10 * s))
    # front legs + paws
    for sx in (-1, 1):
        lx = cx + sx * w * 0.11 * s
        d.rounded_rectangle([lx - w * 0.075 * s, hh * 0.68, lx + w * 0.075 * s, hh * 0.97], int(w * 0.07 * s), fill=col, outline=ink, width=int(4 * s))
        d.ellipse([lx - w * 0.095 * s, hh * 0.92, lx + w * 0.095 * s, hh * 0.995], fill=belly, outline=ink, width=int(4 * s))
        for j in (-1, 0, 1):
            d.line([(lx + j * w * 0.03 * s, hh * 0.94), (lx + j * w * 0.03 * s, hh * 0.98)], fill=ink, width=int(3 * s))
    # head
    hy = hh * 0.29
    r = w * 0.33 * s
    for sx in (-1, 1):
        ear = [(cx + sx * r * 0.95, hy - r * 0.15), (cx + sx * r * 0.8, hy - r * 1.18), (cx + sx * r * 0.2, hy - r * 0.78)]
        d.polygon(ear, fill=col, outline=ink, width=int(5 * s))
        inner = [(cx + sx * r * 0.82, hy - r * 0.3), (cx + sx * r * 0.76, hy - r * 0.98), (cx + sx * r * 0.36, hy - r * 0.72)]
        d.polygon(inner, fill=(245, 160, 170))
    d.ellipse([cx - r * 1.08, hy - r * 0.92, cx + r * 1.08, hy + r * 0.88], fill=col, outline=ink, width=int(5 * s))
    if stripes:
        for k in (-1, 0, 1):
            d.line([(cx + k * r * 0.22, hy - r * 0.9), (cx + k * r * 0.18, hy - r * 0.55)], fill=dk(col, 0.72), width=int(12 * s))
    # muzzle
    d.ellipse([cx - r * 0.48, hy + r * 0.12, cx + r * 0.02, hy + r * 0.62], fill=belly)
    d.ellipse([cx - r * 0.02, hy + r * 0.12, cx + r * 0.48, hy + r * 0.62], fill=belly)
    d.polygon([(cx - r * 0.13, hy + r * 0.12), (cx + r * 0.13, hy + r * 0.12), (cx, hy + r * 0.26)], fill=(240, 120, 140))
    # mouth
    if expr == 'shocked':
        d.ellipse([cx - r * 0.13, hy + r * 0.34, cx + r * 0.13, hy + r * 0.66], fill=(120, 40, 50), outline=ink, width=int(4 * s))
    else:
        d.arc([cx - r * 0.24, hy + r * 0.16, cx, hy + r * 0.42], 0, 160, fill=ink, width=int(5 * s))
        d.arc([cx, hy + r * 0.16, cx + r * 0.24, hy + r * 0.42], 20, 180, fill=ink, width=int(5 * s))
        if expr == 'happy':
            d.chord([cx - r * 0.12, hy + r * 0.3, cx + r * 0.12, hy + r * 0.56], 0, 180, fill=(235, 100, 120))
    # whiskers
    for sx in (-1, 1):
        for j in (-1, 0, 1):
            d.line([(cx + sx * r * 0.42, hy + r * 0.34 + j * r * 0.06), (cx + sx * r * 1.15, hy + r * 0.26 + j * r * 0.16)], fill=ink, width=int(3 * s))
    # eyes
    for sx in (-1, 1):
        exx, eyy = cx + sx * r * 0.42, hy - r * 0.12
        if expr in ('happy', 'closed'):
            d.arc([exx - r * 0.2, eyy - r * 0.12, exx + r * 0.2, eyy + r * 0.2], 200, 340, fill=ink, width=int(7 * s))
        else:
            er = r * (0.25 if expr == 'shocked' else 0.21)
            d.ellipse([exx - er, eyy - er * 1.15, exx + er, eyy + er * 1.15], fill=(250, 250, 240), outline=ink, width=int(4 * s))
            d.ellipse([exx - er * 0.86, eyy - er, exx + er * 0.86, eyy + er], fill=(150, 200, 90))
            pr = er * (0.25 if expr == 'shocked' else 0.42)
            px = exx + look * er * 0.4
            py = eyy - (er * 0.3 if expr == 'think' else 0)
            d.ellipse([px - pr, py - pr * 1.6, px + pr, py + pr * 1.6], fill=(25, 20, 25))
            d.ellipse([px - pr * 0.9 + er * 0.25, py - er * 0.55, px - pr * 0.1 + er * 0.25, py - er * 0.2], fill=(255, 255, 255))
    out = _down(im)
    _CAT[key] = out
    return out


def put_cat(img, x, base, w=500, **kw):
    sp = cat_sit(w, **kw)
    floor_shadow(img, x, base, w * 0.6, 0.3)
    paste_at(img, sp, int(x - sp.width / 2), int(base - sp.height))
    return (x, base - sp.height * 0.71)  # approx head centre


_CW = {}
def cat_walk(w=420, col=ORANGE, ph=0.0, flip=False):
    """Side-view walking cat facing right (flip=True faces left). Sprite w x 0.8w, bottom-centre = feet."""
    key = (int(w), col, int(ph * 8) % 8, flip)
    if key in _CW:
        return _CW[key]
    H_ = int(w * 0.8)
    im, d = _ss(w, H_)
    s = SS
    W_, hh = w * s, H_ * s
    ink = dk(col, 0.45)
    a = (int(ph * 8) % 8) / 8 * 2 * math.pi
    # tail
    tp = [(W_ * 0.2 - k * W_ * 0.03, hh * 0.45 - k * hh * 0.06 + math.sin(k * 0.8 + a) * 6 * s) for k in range(7)]
    d.line(tp, fill=ink, width=int(w * 0.07 * s), joint='curve')
    d.line(tp, fill=col, width=int(w * 0.05 * s), joint='curve')
    # legs
    for k, (lx, off) in enumerate(((0.3, 0), (0.38, math.pi), (0.66, math.pi), (0.74, 0))):
        sw = math.sin(a + off) * W_ * 0.05
        c_ = col if k in (1, 2) else dk(col, 0.85)
        d.line([(W_ * lx, hh * 0.55), (W_ * lx + sw, hh * 0.95)], fill=ink, width=int(w * 0.075 * s))
        d.line([(W_ * lx, hh * 0.55), (W_ * lx + sw, hh * 0.95)], fill=c_, width=int(w * 0.055 * s))
        d.ellipse([W_ * lx + sw - w * 0.04 * s, hh * 0.92, W_ * lx + sw + w * 0.05 * s, hh * 0.99], fill=c_, outline=ink, width=int(3 * s))
    # body
    d.ellipse([W_ * 0.18, hh * 0.33, W_ * 0.82, hh * 0.68], fill=col, outline=ink, width=int(4 * s))
    for k in range(3):
        x = W_ * (0.36 + 0.11 * k)
        d.line([(x, hh * 0.35), (x - 8 * s, hh * 0.5)], fill=dk(col, 0.72), width=int(9 * s))
    # head
    hx, hy, r = W_ * 0.82, hh * 0.3, w * 0.15 * s
    for dx in (-0.55, 0.35):
        d.polygon([(hx + dx * r - r * 0.35, hy - r * 0.6), (hx + dx * r, hy - r * 1.45), (hx + dx * r + r * 0.4, hy - r * 0.6)], fill=col, outline=ink, width=int(3 * s))
    d.ellipse([hx - r, hy - r * 0.9, hx + r, hy + r * 0.85], fill=col, outline=ink, width=int(4 * s))
    d.ellipse([hx + r * 0.25, hy + r * 0.05, hx + r * 1.05, hy + r * 0.62], fill=(255, 246, 232))
    d.ellipse([hx + r * 0.85, hy + r * 0.05, hx + r * 1.1, hy + r * 0.25], fill=(240, 120, 140))
    d.ellipse([hx + r * 0.2, hy - r * 0.38, hx + r * 0.52, hy - r * 0.02], fill=(25, 20, 25))
    d.ellipse([hx + r * 0.28, hy - r * 0.32, hx + r * 0.38, hy - r * 0.2], fill=(255, 255, 255))
    out = _down(im)
    if flip:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    _CW[key] = out
    return out


def litter_box(img, cx, top, w=700, fill='clay', col=(90, 170, 210), old=False, t=0.0, mess=0.0):
    """Box seen slightly from above. top = y of the back rim. Returns y of the front rim."""
    d = ImageDraw.Draw(img)
    h = w * 0.42
    floor_shadow(img, cx, top + h + 10, w * 0.75, 0.35)
    lc = {'clay': CLAY, 'sand': SAND, 'ash': ASH}[fill]
    if old:
        col = (150, 105, 65)
    back = [(cx - w * 0.5, top), (cx + w * 0.5, top), (cx + w * 0.44, top + h * 0.35), (cx - w * 0.44, top + h * 0.35)]
    d.polygon(back, fill=dk(col, 0.7))
    # litter surface
    surf = [(cx - w * 0.46, top + h * 0.08), (cx + w * 0.46, top + h * 0.08), (cx + w * 0.42, top + h * 0.42), (cx - w * 0.42, top + h * 0.42)]
    d.polygon(surf, fill=lc)
    rng = np.random.RandomState(int(w) + len(fill))
    for k in range(int(w * 0.5)):
        u, v = rng.uniform(0, 1), rng.uniform(0, 1)
        x = cx + (u - 0.5) * (w * 0.9 - v * w * 0.06)
        y = top + h * (0.1 + 0.3 * v)
        r = rng.uniform(2, 6) * (w / 700)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=dk(lc, rng.uniform(0.75, 0.95)) if k % 3 else lt(lc, 0.3))
    # front wall
    front = [(cx - w * 0.5, top + h * 0.35), (cx + w * 0.5, top + h * 0.35), (cx + w * 0.46, top + h), (cx - w * 0.46, top + h)]
    d.polygon(front, fill=col, outline=dk(col, 0.6))
    d.line([(cx - w * 0.5, top + h * 0.35), (cx + w * 0.5, top + h * 0.35)], fill=lt(col, 0.45), width=int(w * 0.025))
    if old:
        for k in range(1, 3):
            y = top + h * 0.35 + (h * 0.65) * k / 3
            d.line([(cx - w * 0.48, y), (cx + w * 0.48, y)], fill=dk(col, 0.6), width=5)
        for x in (cx - w * 0.4, cx + w * 0.4):
            d.ellipse([x - 8, top + h * 0.5 - 8, x + 8, top + h * 0.5 + 8], fill=(80, 70, 60))
    else:
        d.rounded_rectangle([cx - w * 0.38, top + h * 0.5, cx - w * 0.3, top + h * 0.9], 8, fill=lt(col, 0.3))
    if mess > 0:
        for k in range(int(30 * mess)):
            x = cx + rng.uniform(-0.7, 0.7) * w
            y = top + h + rng.uniform(-10, 60)
            r = rng.uniform(4, 10)
            d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=lc)
    return top + h * 0.35


_BAG = {}
def paper_bag(w=300, label=None, fold=True, col=KRAFT, price=None):
    key = (int(w), label, fold, col, price)
    if key in _BAG:
        return _BAG[key]
    H_ = int(w * 1.45)
    im, d = _ss(w * 1.2, H_)
    s = SS
    W_, hh = w * 1.2 * s, H_ * s
    x0, x1 = W_ * 0.08, W_ * 0.92
    d.polygon([(x0, hh * 0.12), (x1, hh * 0.12), (x1 + 4 * s, hh * 0.98), (x0 - 4 * s, hh * 0.98)], fill=col, outline=dk(col, 0.6))
    d.rectangle([x0, hh * 0.12, x0 + (x1 - x0) * 0.14, hh * 0.98], fill=dk(col, 0.88))
    if fold:
        d.polygon([(x0, hh * 0.12), (x1, hh * 0.12), (x1 - 6 * s, hh * 0.02), (x0 + 6 * s, hh * 0.02)], fill=lt(col, 0.15), outline=dk(col, 0.6))
        d.line([(x0, hh * 0.12), (x1, hh * 0.12)], fill=dk(col, 0.6), width=int(5 * s))
        for k in range(5):
            x = x0 + (x1 - x0) * (0.12 + 0.18 * k)
            d.line([(x, hh * 0.03), (x + 4 * s, hh * 0.11)], fill=dk(col, 0.75), width=int(3 * s))
    for k in range(6):
        y = hh * (0.3 + 0.11 * k)
        d.line([(x0 + 14 * s, y), (x0 + 30 * s, y + 6 * s)], fill=dk(col, 0.8), width=int(3 * s))
    if label:
        lx0, lx1 = x0 + (x1 - x0) * 0.16, x1 - (x1 - x0) * 0.06
        ly0, ly1 = hh * 0.34, hh * 0.74
        d.rectangle([lx0, ly0, lx1, ly1], fill=(250, 244, 228), outline=(60, 50, 40), width=int(4 * s))
        words = label.split(' ')
        f = font(int(w * 0.17 * s), FONT_BLACK)
        while max(f.getlength(x) for x in words) > (lx1 - lx0) * 0.88:
            f = font(int(f.size * 0.92), FONT_BLACK)
        lh = f.size * 1.08
        y = (ly0 + ly1) / 2 - lh * len(words) / 2 + lh / 2
        for k, wd in enumerate(words):
            d.text(((lx0 + lx1) / 2, y + k * lh), wd, font=f, fill=(200, 50, 50) if k == 0 else (40, 60, 120), anchor='mm')
        # tiny cat face doodle
        cxx, cyy, rr = (lx0 + lx1) / 2, ly1 - (ly1 - ly0) * 0.02 + rr_off(w, s), w * 0.06 * s
    out = _down(im)
    _BAG[key] = out
    return out


def rr_off(w, s):
    return 0


def price_tag(img, x, y, txt, t, t0, ang0=0.0):
    if t < t0:
        return
    u = t - t0
    sw = 18 * math.exp(-u * 2.2) * math.sin(u * 10) + ang0
    sc = ease_back(clamp01(u / 0.25), 2.2)
    f = font(int(86))
    tw = f.getlength(txt)
    tg = Image.new('RGBA', (int(tw + 120), 190), (0, 0, 0, 0))
    td = ImageDraw.Draw(tg)
    td.polygon([(0, 95), (55, 10), (tg.width - 6, 10), (tg.width - 6, 180), (55, 180)], fill=(255, 225, 70), outline=(120, 90, 20))
    td.ellipse([30, 82, 54, 106], fill=(120, 90, 20))
    td.text((70 + tw / 2, 95), txt, font=f, fill=(40, 30, 20), anchor='mm')
    d = ImageDraw.Draw(img)
    put(img, tg, x, y, max(0.05, sc), sw)


def frozen_pile(img, cx, base, w=760, t=0.0, crack=None):
    d = ImageDraw.Draw(img)
    h = w * 0.55
    floor_shadow(img, cx, base + 5, w * 0.7, 0.3)
    pts = []
    for k in range(25):
        u = k / 24
        x = cx - w / 2 + w * u
        y = base - h * (math.sin(u * math.pi) ** 0.8) * (1 + 0.06 * math.sin(u * 17))
        pts.append((x, y))
    d.polygon(pts + [(cx + w / 2, base), (cx - w / 2, base)], fill=(205, 180, 130), outline=(150, 125, 85))
    rng = np.random.RandomState(4)
    for k in range(160):
        u = rng.uniform(0.05, 0.95)
        yy = base - rng.uniform(0, 1) * h * (math.sin(u * math.pi) ** 0.8) * 0.95
        x = cx - w / 2 + w * u
        d.ellipse([x - 3, yy - 2, x + 3, yy + 2], fill=(170, 145, 100))
    # icy sheen + snow cap
    cap = [(x, y - 4) for x, y in pts[5:20]]
    capb = [(x, y + 40 + 14 * math.sin(i * 1.7)) for i, (x, y) in enumerate(pts[5:20])][::-1]
    d.polygon(cap + capb, fill=(250, 252, 255), outline=(200, 215, 235))
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.polygon(pts + [(cx + w / 2, base), (cx - w / 2, base)], fill=(150, 200, 255, 70))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    for k in range(4):
        x = cx - w * 0.3 + k * w * 0.18
        y = base - h * 0.55 + (k % 2) * 30
        d.line([(x, y), (x + 40, y - 40)], fill=(255, 255, 255), width=8)
    # icicles along base
    for k in range(9):
        x = cx - w * 0.4 + k * w * 0.1
        L = 30 + (k * 13) % 30
        d.polygon([(x - 10, base - 6), (x + 10, base - 6), (x, base + L - 30)], fill=(220, 238, 255))
    if crack is not None and t >= crack:
        u = clamp01((t - crack) / 0.15)
        pp = [(cx, base - h * 0.85)]
        for k in range(5):
            pp.append((cx + (k % 2 * 2 - 1) * 26, base - h * 0.85 + (k + 1) * h * 0.12 * u))
        d.line(pp, fill=(255, 255, 255), width=10)
        d.line(pp, fill=(90, 120, 160), width=4)


def shovel(img, x, y, ang, L=520):
    lay = Image.new('RGBA', (220, L + 200), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rectangle([102, 20, 118, L], fill=(150, 105, 60), outline=(90, 60, 30))
    ld.rounded_rectangle([75, 0, 145, 30], 10, fill=(60, 50, 45))
    ld.polygon([(50, L - 10), (170, L - 10), (165, L + 150), (110, L + 190), (55, L + 150)], fill=(170, 175, 185), outline=(90, 95, 105))
    put(img, lay, x, y, 1.0, ang)


def paw_prints(img, pts, t, t_list, col=(70, 68, 70)):
    d = ImageDraw.Draw(img)
    for (x, y), tt in zip(pts, t_list):
        if t < tt:
            continue
        a = clamp01((t - tt) / 0.12)
        r = 24 * (0.6 + 0.4 * a)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.8], fill=col)
        for j in range(4):
            aa = math.radians(-150 + j * 40)
            px, py = x + math.cos(aa) * r * 1.35, y + math.sin(aa) * r * 1.1
            d.ellipse([px - r * 0.33, py - r * 0.3, px + r * 0.33, py + r * 0.3], fill=col)


def granule_fall(img, x0, x1, y0, y1, t, t0, dur=1.0, col=CLAY, n=40):
    if t < t0 or t > t0 + dur + 0.4:
        return
    d = ImageDraw.Draw(img)
    for k in range(n):
        ph = ((k * 0.618) % 1)
        st = t0 + ph * dur
        if t < st:
            continue
        u = (t - st) / 0.45
        if u > 1:
            continue
        x = x0 + (x1 - x0) * ((k * 0.37) % 1)
        y = y0 + (y1 - y0) * u * u
        d.ellipse([x - 6, y - 5, x + 6, y + 5], fill=dk(col, 0.85) if k % 2 else col)


def bills(img, cx, base, n, t=0.0, w=230):
    d = ImageDraw.Draw(img)
    for k in range(n):
        y = base - k * 22
        x = cx + (k * 17 % 9) - 4
        d.rounded_rectangle([x - w / 2, y - 26, x + w / 2, y], 6, fill=(120, 175, 110), outline=(60, 110, 60), width=3)
        d.rectangle([x - w * 0.12, y - 22, x + w * 0.12, y - 4], fill=(240, 235, 210))
        d.ellipse([x - 10, y - 20, x + 10, y - 6], fill=(120, 175, 110))


def money_rain(img, t, t0, n=22, seed=3):
    if t < t0:
        return
    rng = np.random.RandomState(seed)
    for k in range(n):
        x = rng.uniform(60, PW - 60)
        st = t0 + rng.uniform(0, 0.8)
        if t < st:
            continue
        y = 300 + (t - st) * rng.uniform(380, 620)
        if y > 2100:
            continue
        b = Image.new('RGBA', (140, 70), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        bd.rounded_rectangle([2, 2, 138, 68], 6, fill=(130, 185, 115), outline=(60, 110, 60), width=3)
        bd.ellipse([52, 14, 88, 56], fill=(240, 235, 210))
        put(img, b, x + 30 * math.sin(t * 3 + k), y, 1.0, (t * 120 + k * 40) % 360 * (1 if k % 2 else -1))


def big_check(img, cx, cy, sc=1.0, rot=0.0):
    w, h = 820, 360
    c = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(c)
    cd.rounded_rectangle([0, 0, w - 1, h - 1], 18, fill=(235, 248, 238), outline=(60, 120, 80), width=8)
    cd.rectangle([0, 50, w, 70], fill=(150, 210, 170))
    f = font(92)
    cd.text((w / 2, 175), '$200,000,000', font=f, fill=(30, 80, 50), anchor='mm')
    cd.line([(60, 290), (480, 290)], fill=(60, 120, 80), width=5)
    cd.line([(560, 290), (760, 290)], fill=(60, 120, 80), width=5)
    put(img, c, cx, cy, sc, rot)


# characters (1940s look, original designs)
KAY = dict(skin='light', hair='bun', hair_color=(120, 75, 45), top=(70, 120, 150), bottom=(70, 120, 150), dress=True)
KAY_COAT = dict(KAY, top=(170, 60, 60), bottom=(170, 60, 60), hat='fedora', hat_color=(90, 40, 40))
ED = dict(skin='light', hair='side', hair_color=(60, 40, 28), top=(200, 170, 120), bottom=(70, 70, 90), apron=(110, 140, 90))
ED_OLD = dict(skin='light', hair='side', hair_color=(200, 200, 205), top=(50, 55, 75), bottom=(40, 45, 60), tie=(170, 40, 50), glasses=True)
TEEN = dict(PRESETS['girl'], top=(150, 110, 220), bottom=(70, 100, 180), hair_color=(70, 45, 30))
OWNER = dict(PRESETS['boss'], top=(120, 90, 70), tie=None, apron=(60, 110, 160), hair_color=(150, 150, 150), mustache=True)
SHOPPER = dict(PRESETS['woman'], skin='tan', top=(230, 140, 60), bottom=(230, 140, 60))
LADY40 = dict(PRESETS['grandma'], glasses=False, hair_color=(90, 60, 40), top=(80, 140, 110), bottom=(80, 140, 110))


@cached
def night_yard_plate():
    im = Image.new('RGBA', (PW, PH), (25, 35, 75))
    d = ImageDraw.Draw(im)
    for y in range(0, 1500, 10):
        u = y / 1500
        d.rectangle([0, y, PW, y + 10], fill=(int(20 + 30 * u), int(28 + 40 * u), int(70 + 50 * u)))
    rng = np.random.RandomState(11)
    for k in range(70):
        x, y = rng.uniform(0, PW), rng.uniform(0, 1100)
        r = rng.uniform(1.5, 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 230))
    d.ellipse([930, 640, 1150, 860], fill=(250, 245, 215))
    d.ellipse([970, 680, 1010, 720], fill=(230, 225, 195))
    d.ellipse([1060, 760, 1090, 790], fill=(230, 225, 195))
    # neighbours' rooftops
    for x0, w, c in ((-60, 420, (45, 50, 80)), (900, 480, (50, 55, 85))):
        d.rectangle([x0, 1180, x0 + w, 1500], fill=c)
        d.polygon([(x0 - 30, 1180), (x0 + w / 2, 1000), (x0 + w + 30, 1180)], fill=dk(c, 0.8))
        d.rectangle([x0 + 80, 1260, x0 + 160, 1350], fill=(250, 210, 120))
        d.rectangle([x0 + w - 170, 1260, x0 + w - 90, 1350], fill=(250, 210, 120))
    tree(d, 640, 1450, 150, (35, 70, 55))
    # grass
    d.rectangle([0, 1500, PW, PH], fill=(45, 85, 60))
    for k in range(240):
        x, y = rng.uniform(0, PW), rng.uniform(1520, PH)
        d.line([(x, y), (x + 6, y - 22)], fill=(60, 110, 75), width=4)
    # wooden fence
    for x in range(0, PW, 92):
        d.polygon([(x + 6, 1560), (x + 80, 1560), (x + 80, 1240), (x + 43, 1210), (x + 6, 1240)], fill=(140, 110, 85), outline=(90, 70, 55))
    d.rectangle([0, 1300, PW, 1325], fill=(120, 92, 70))
    d.rectangle([0, 1480, PW, 1505], fill=(120, 92, 70))
    return finish_plate(im, 0.5, 31)


def back_door(img, x, base, opened=1.0):
    d = ImageDraw.Draw(img)
    d.rectangle([x - 280, base - 900, x + 280, base], fill=(225, 215, 190), outline=(150, 140, 120), width=6)
    d.rectangle([x - 180, base - 760, x + 180, base], fill=(255, 220, 140))
    w = 360 * (1 - 0.75 * opened)
    d.polygon([(x - 180, base - 760), (x - 180 + w, base - 730), (x - 180 + w, base + 10), (x - 180, base)], fill=(130, 80, 55), outline=(80, 50, 35))
    d.rectangle([x - 320, base, x + 320, base + 60], fill=(170, 160, 150))


class _K(Sc):
    def bob(self, t, f=4.0, a=6):
        return a * math.sin(t * f)


# 0  Why can your cat even live inside your house?
class K0(_K):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (ww(self, 'cat') - 0.03, 'squeak', 0.35), (ww(self, 'live') - 0.05, 'pop', 0.35),
                (ww(self, 'inside') - 0.03, 'chime', 0.3), (ww(self, 'house') - 0.03, 'ding', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.12, 600, 1260)]
    def plate(self):
        return living_plate()
    def dyn(self, img, t):
        ct = ww(self, 'cat') - 0.05
        lv = ww(self, 'live') - 0.05
        hs = ww(self, 'house') - 0.05
        fr = litter_box(img, 540, 1560, 900, 'clay', t=t)
        put_cat(img, 540, 1770 + self.bob(t, 3, 4), 640, expr='open' if t < lv else 'happy', tail=math.sin(t * 3), look=0.6 if t < ct else 0)
        litter_box_front(img, 540, 1560, 900)
        ering(img, 540, 1700, 500, 230, t, -0.5, col=(255, 214, 40), width=16)
        arrow(img, 1240, 2000, 1010, 1820, t, -0.5, col=(255, 214, 40))
        a = P(img, TEEN, 1110, 2480, t, 'think' if t < lv else 'shocked', arm_l=125 + 8 * math.sin(t * 6), arm_r=20 if t < hs else 160,
              scale=0.98, look_dir=-1)
        if t >= lv:
            d = ImageDraw.Draw(img)
            for k in range(3):
                aa = math.radians(k * 120 + t * 80)
                glint(d, 540 + math.cos(aa) * 380, 1300 + math.sin(aa) * 330, 22)


def litter_box_front(img, cx, top, w=700, col=(90, 170, 210), old=False):
    """Redraw just the front wall so the cat sits INSIDE the box."""
    d = ImageDraw.Draw(img)
    h = w * 0.42
    if old:
        col = (150, 105, 65)
    front = [(cx - w * 0.5, top + h * 0.35), (cx + w * 0.5, top + h * 0.35), (cx + w * 0.46, top + h), (cx - w * 0.46, top + h)]
    d.polygon(front, fill=col, outline=dk(col, 0.6))
    d.line([(cx - w * 0.5, top + h * 0.35), (cx + w * 0.5, top + h * 0.35)], fill=lt(col, 0.45), width=int(w * 0.025))
    if old:
        for k in range(1, 3):
            y = top + h * 0.35 + (h * 0.65) * k / 3
            d.line([(cx - w * 0.48, y), (cx + w * 0.48, y)], fill=dk(col, 0.6), width=5)
    else:
        d.rounded_rectangle([cx - w * 0.38, top + h * 0.5, cx - w * 0.3, top + h * 0.9], 8, fill=lt(col, 0.3))


# 1  It's not because cats changed. It's the box.
class K1(_K):
    def events(self):
        bx = ww(self, 'box') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'cats') - 0.05, 'squeak', 0.3), (ww(self, 'changed') + 0.15, 'buzzer', 0.3),
                (bx, 'bigpop', 0.45), (bx + 0.2, 'ding', 0.4)]
    def shots(self):
        bx = ww(self, 'box') - 0.12
        return [(0.0, 1.0, 1.04, CX, 1250), (bx, 1.1, 1.16, 760, 1500)]
    def plate(self):
        return laundry_plate()
    def dyn(self, img, t):
        cg = ww(self, 'changed') + 0.1
        bx = ww(self, 'box') - 0.05
        # cat on the left: "before" and "after" look the same
        put_cat(img, 330, 1930, 470, col=GREYCAT, expr='open' if t < cg else 'closed', tail=math.sin(t * 4), look=0.4)
        if t >= cg and t < bx:
            xmark(img, 330, 1450, t, cg, 170)
        s_ = ease_back(clamp01((t - bx) / 0.3), 2.2) if t >= bx else 0.0
        bw = 560 + 140 * s_
        litter_box(img, 820, 1720 - 40 * s_, bw, 'clay', t=t)
        if t >= bx:
            ering(img, 820, 1720 - 40 * s_ + bw * 0.15, bw * 0.62, bw * 0.3, t, bx, col=(255, 214, 40))
            sparks(img, 820, 1600, t, bx, 14, 300)
        P(img, PRESETS['boy'], 1060, 2150, t, 'think' if t < bx else 'happy', arm_l=30 if t < bx else 140 + 6 * math.sin(t * 8),
          arm_r=20, scale=0.92, look_dir=-1)


# 2  Back in the 1940s, most cats were kept outside.
class K2(_K):
    def events(self):
        ot = ww(self, 'outside') - 0.05
        return [(0.03, 'swipe', 0.35), (ww(self, '1940s') - 0.05, 'chime', 0.35), (ww(self, 'cats') - 0.05, 'squeak', 0.3),
                (ww(self, 'kept') - 0.05, 'pop', 0.3), (ot, 'thud', 0.4), (ot + 0.2, 'wind', 0.3)]
    def shots(self):
        return [(0.0, 1.04, 1.0, CX, 1300), (ww(self, 'kept') - 0.1, 1.04, 1.1, 700, 1450)]
    def plate(self):
        return night_yard_plate()
    def dyn(self, img, t):
        dc = ww(self, '1940s') - 0.05
        ct = ww(self, 'cats') - 0.05
        kp = ww(self, 'kept') - 0.05
        ot = ww(self, 'outside') - 0.05
        chip_at(img, '1940s', CX, 760, t, dc, dot=(240, 180, 60)) if t < kp else None
        # cats on the fence
        for k, (x, c) in enumerate(((180, GREYCAT), (420, (80, 70, 70)))):
            if t >= ct + k * 0.15:
                u = ease_back(clamp01((t - ct - k * 0.15) / 0.3), 2)
                sp = cat_sit(int(250 * max(0.2, u)), col=c, expr='open', tail=math.sin(t * 3 + k), look=0.5 - k)
                paste_at(img, sp, int(x - sp.width / 2), int(1225 - sp.height))
        back_door(img, 900, 1950, opened=1.0 if t < ot else 1 - clamp01((t - ot) / 0.25))
        if t < ot + 0.1:
            P(img, LADY40, 960, 2200, t, 'smile', arm_l=20, arm_r=40, scale=0.9, look_dir=-1)
        # orange cat being put out on the step
        x = 900 - 500 * ease_out(clamp01((t - kp) / 0.6)) if t >= kp else 900
        put_cat(img, x, 2030, 380, expr='open' if t < ot else 'shocked', tail=math.sin(t * 5), look=0.8)


# 3  Indoor boxes used sand or ashes, and cats tracked it everywhere.
class K3(_K):
    def events(self):
        tr = ww(self, 'tracked') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'sand') - 0.05, 'rustle', 0.4), (ww(self, 'ashes') - 0.05, 'pop', 0.35),
                (tr, 'tick', 0.35), (tr + 0.3, 'tick', 0.35), (tr + 0.6, 'tick', 0.35), (ww(self, 'everywhere') - 0.05, 'buzzer', 0.25)]
    def shots(self):
        tr = ww(self, 'tracked') - 0.12
        return [(0.0, 1.06, 1.1, 500, 1500), (tr, 1.0, 1.04, CX, 1350)]
    def plate(self):
        return kitchen_plate()
    def dyn(self, img, t):
        sd = ww(self, 'sand') - 0.05
        ah = ww(self, 'ashes') - 0.05
        tr = ww(self, 'tracked') - 0.05
        ev = ww(self, 'everywhere') - 0.05
        fill = 'sand' if t < ah else 'ash'
        litter_box(img, 340, 1560, 600, fill, old=True, t=t)
        # bucket of ashes / sack of sand
        d = ImageDraw.Draw(img)
        if t >= sd:
            u = ease_back(clamp01((t - sd) / 0.3), 2)
            put(img, paper_bag(240, None, True, (215, 185, 130)), 700, 1560, max(0.1, u), -6)
        if t >= ah:
            u = ease_back(clamp01((t - ah) / 0.3), 2)
            s = max(0.1, u)
            d.polygon([(760 - 90 * s, 1600 - 160 * s), (760 + 90 * s, 1600 - 160 * s), (760 + 70 * s, 1600 + 40 * s), (760 - 70 * s, 1600 + 40 * s)],
                      fill=(150, 150, 160), outline=(90, 90, 100))
            d.ellipse([760 - 90 * s, 1600 - 180 * s, 760 + 90 * s, 1600 - 140 * s], fill=(80, 78, 80))
            d.arc([760 - 80 * s, 1600 - 260 * s, 760 + 80 * s, 1600 - 100 * s], 200, 340, fill=(90, 90, 100), width=6)
        # paw-print trail
        pts = [(380 + k * 130, 1960 + (k % 2) * 70 + 10 * math.sin(k)) for k in range(7)]
        tl = [tr + k * 0.28 for k in range(7)]
        paw_prints(img, pts, t, tl, col=(85, 82, 85))
        if t >= tr:
            k = clamp01((t - tr) / (0.28 * 7))
            x = 360 + k * 900
            put(img, cat_walk(460, GREYCAT, t * 3), x, 1860, 1.0) if k < 1 else None
        elif True:
            put_cat(img, 340, 1720, 440, col=GREYCAT, expr='open', tail=math.sin(t * 3), look=0.6)
            litter_box_front(img, 340, 1560, 600, old=True)
        P(img, LADY40, 1060, 2120, t, 'nervous' if t < tr else ('shocked' if t < ev else 'angry'), arm_l=60 if t < ev else 150,
          arm_r=20 if t < ev else 150, scale=0.9, look_dir=-1)


# 4  Then, in 1947, a Michigan woman named Kay Draper found her sand pile frozen.
class K4(_K):
    def events(self):
        fz = ww(self, 'frozen') - 0.05
        return [(0.03, 'swipe', 0.35), (ww(self, '1947') - 0.05, 'chime', 0.35), (ww(self, 'kay') - 0.05, 'pop', 0.4),
                (ww(self, 'pile') - 0.05, 'thud', 0.4), (fz, 'crack', 0.5), (fz + 0.3, 'wind', 0.3)]
    def shots(self):
        return [(0.0, 1.02, 1.06, CX, 1300), (ww(self, 'kay') - 0.12, 1.06, 1.1, 820, 1400), (ww(self, 'frozen') - 0.12, 1.12, 1.18, 480, 1600)]
    def plate(self):
        return snow_plate()
    def dyn(self, img, t):
        yr = ww(self, '1947') - 0.05
        ky = ww(self, 'kay') - 0.05
        pl = ww(self, 'pile') - 0.05
        fz = ww(self, 'frozen') - 0.05
        frozen_pile(img, 420, 1900, 720, t, crack=fz)
        if t < ky:
            chip_at(img, '1947', CX, 760, t, yr, dot=(120, 180, 240))
        else:
            chip_at(img, 'KAY DRAPER', CX, 760, t, ky, dot=(240, 90, 110))
        # Kay with a shovel: stab at the pile at 'frozen' -> bounce
        hit = clamp01((t - fz) / 0.2) if t >= fz else 0.0
        bounce = math.sin(clamp01((t - fz - 0.2) / 0.4) * math.pi) if t >= fz + 0.2 else 0.0
        a = P(img, KAY_COAT, 960, 2060, t, 'happy' if t < pl else ('think' if t < fz else 'shocked'),
              arm_l=70 + 30 * hit - 40 * bounce, arm_r=60 + 20 * hit, scale=0.95, look_dir=-1)
        hx, hy = a['hand_l']
        shovel(img, hx - 60 - 80 * hit + 50 * bounce, hy + 120 + 60 * hit - 60 * bounce, 35 + 15 * hit - 20 * bounce, 520)
        if t >= fz + 0.15:
            sparks(img, 560, 1650, t, fz + 0.15, 12, 260)
        snowfall(img, t, 45, 3)


def inset(img, plate_fn, cx, cy, w, h, t, t0, dyn=None):
    """Picture-in-picture panel that pops in at t0."""
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.3), 1.8)
    pl = plate_fn().convert('RGBA')
    sc = w / PW
    pane = pl.resize((int(PW * sc), int(PH * sc)), Image.BILINEAR)
    top = int((pane.height - h) * 0.62)
    pane = pane.crop((0, top, pane.width, top + h))
    if dyn:
        dyn(pane, t, sc, top)
    fr = Image.new('RGBA', (w + 28, h + 28), (255, 255, 255, 255))
    fr.paste(pane, (14, 14))
    ImageDraw.Draw(fr).rectangle([0, 0, w + 27, h + 27], outline=(40, 40, 50), width=5)
    put(img, fr, cx, cy, max(0.05, u), 3 * math.sin((t - t0) * 2))


# 5  Her neighbor, Ed Lowe, gave her clay that factories used to soak up grease.
class K5(_K):
    def events(self):
        fc = ww(self, 'factories') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'ed') - 0.05, 'pop', 0.4), (ww(self, 'gave') - 0.05, 'rustle', 0.4),
                (ww(self, 'clay') - 0.05, 'bloop', 0.4), (fc, 'swipe', 0.4), (ww(self, 'soak') - 0.05, 'sizzle', 0.3),
                (ww(self, 'grease') + 0.05, 'ding', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.04, CX, 1300), (ww(self, 'gave') - 0.12, 1.06, 1.1, CX, 1450), (ww(self, 'factories') - 0.12, 1.0, 1.04, CX, 1100)]
    def plate(self):
        return garage_plate()
    def dyn(self, img, t):
        ed = ww(self, 'ed') - 0.05
        gv = ww(self, 'gave') - 0.05
        fc = ww(self, 'factories') - 0.05
        sk = ww(self, 'soak') - 0.05
        # stacked sacks of clay
        for k, (x, y) in enumerate(((150, 1760), (290, 1770), (220, 1600))):
            put(img, paper_bag(230, None, True, (210, 200, 185)), x, y, 1.0, (k - 1) * 4)
        if fc - 0.4 > t >= ed:
            chip_at(img, 'ED LOWE', 400, 760, t, ed, dot=(110, 140, 90))
        give = ease_in_out(clamp01((t - gv) / 0.6)) if t >= gv else 0.0
        a = P(img, ED, 430, 2060, t, 'happy' if t < gv else 'smile', arm_l=20, arm_r=40 + 60 * give, scale=0.95, look_dir=1)
        b = P(img, KAY_COAT, 1000, 2060, t, 'nervous' if t < gv else 'happy', arm_l=20 + 70 * give, arm_r=20, scale=0.92, look_dir=-1)
        bx = a['hand_r'][0] + (b['hand_l'][0] - a['hand_r'][0]) * give
        by = a['hand_r'][1] + (b['hand_l'][1] - a['hand_r'][1]) * give
        put(img, paper_bag(200, None, True, (210, 200, 185)), bx, by - 60, 1.0, 6 * math.sin(t * 5))

        def fac(pane, tt, sc, top):
            d = ImageDraw.Draw(pane)
            cxp, cyp = pane.width * 0.5, pane.height * 0.72
            soak = clamp01((tt - sk) / 0.9) if tt >= sk else 0.0
            r = 210 * (1 - 0.85 * soak)
            d.ellipse([cxp - r * 1.4, cyp - r * 0.45, cxp + r * 1.4, cyp + r * 0.45], fill=(30, 28, 35))
            d.ellipse([cxp - r * 0.6, cyp - r * 0.25, cxp - r * 0.1, cyp - r * 0.05], fill=(90, 80, 110))
            if tt >= sk - 0.3:
                rng = np.random.RandomState(2)
                for k in range(int(90 * clamp01((tt - sk + 0.3) / 0.5))):
                    x = cxp + rng.uniform(-1.3, 1.3) * 210
                    y = cyp + rng.uniform(-0.45, 0.45) * 210
                    d.ellipse([x - 7, y - 5, x + 7, y + 5], fill=CLAY if k % 2 else dk(CLAY, 0.85))
                granule_fall(pane, cxp - 160, cxp + 160, 0, cyp, tt, sk - 0.3, 0.8)
            a2 = P(pane, PRESETS['worker'], int(pane.width * 0.86), int(pane.height * 1.25), tt, 'happy' if tt >= sk else 'nervous',
                   arm_l=120, arm_r=20, scale=0.55, look_dir=-1)
        inset(img, factory_plate, CX, 980, 900, 620, t, fc, fac)


# 6  It worked so well, she came back for more.
class K6(_K):
    def events(self):
        cm = ww(self, 'came') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'worked') - 0.05, 'chime', 0.35), (ww(self, 'well') - 0.05, 'ding', 0.35),
                (cm, 'swipe', 0.35), (ww(self, 'more') - 0.05, 'bigpop', 0.35)]
    def shots(self):
        return [(0.0, 1.08, 1.12, 520, 1500), (ww(self, 'came') - 0.1, 1.0, 1.04, CX, 1350)]
    def plate(self):
        return cabin_plate()
    def dyn(self, img, t):
        wl = ww(self, 'well') - 0.05
        cm = ww(self, 'came') - 0.05
        mr = ww(self, 'more') - 0.05
        litter_box(img, 420, 1640, 640, 'clay', old=True, t=t)
        put_cat(img, 420, 1790 + self.bob(t, 3, 3), 440, expr='happy' if t >= wl - 0.3 else 'open', tail=math.sin(t * 2.5), look=0.3)
        litter_box_front(img, 420, 1640, 640, old=True)
        d = ImageDraw.Draw(img)
        for k in range(4):
            aa = math.radians(k * 90 + t * 60)
            glint(d, 420 + math.cos(aa) * 330, 1600 + math.sin(aa) * 260, 18 + 6 * math.sin(t * 8 + k))
        # clean floor: shiny streak
        d.line([(620, 2000), (900, 1980)], fill=(255, 255, 255, 140), width=10)
        walk = ease_in_out(clamp01((t - cm) / 0.9)) if t >= cm else 0.0
        a = P(img, KAY, 980 + 260 * walk, 2060, t, 'happy' if t < cm else 'proud', arm_l=40, arm_r=30 + 100 * (t >= mr), scale=0.92,
              look_dir=-1 if t < cm else 1, bob=1.0 + 1.5 * (0 < walk < 1))
        put(img, paper_bag(170, None, False, (210, 200, 185)), a['hand_l'][0], a['hand_l'][1] + 40, 1.0, 10 * math.sin(t * 6))
        if t >= mr:
            heart_pop(img, a['head'][0] - 100, a['head'][1] - 200, t, mr, 60)


# 7  So Ed bagged it, called it Kitty Litter, and charged 65 cents.
class K7(_K):
    def events(self):
        kl = ww(self, 'kitty') - 0.05
        pr = ww(self, '65') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'bagged') - 0.05, 'rustle', 0.45), (ww(self, 'bagged') + 0.25, 'tape', 0.35),
                (kl, 'bigpop', 0.45), (kl + 0.3, 'chime', 0.35), (pr, 'cash', 0.45), (ww(self, 'cents') + 0.1, 'ding', 0.3)]
    def shots(self):
        kl = ww(self, 'kitty') - 0.12
        return [(0.0, 1.0, 1.04, CX, 1350), (kl, 1.08, 1.14, 820, 1200)]
    def plate(self):
        return basement_plate()
    def dyn(self, img, t):
        bg = ww(self, 'bagged') - 0.05
        kl = ww(self, 'kitty') - 0.05
        pr = ww(self, '65') - 0.05
        d = ImageDraw.Draw(img)
        # workbench
        d.rectangle([0, 1640, PW, 1680], fill=(170, 120, 75))
        d.rectangle([0, 1680, PW, 1760], fill=(130, 90, 55))
        # clay heap
        d.ellipse([60, 1520, 420, 1700], fill=CLAY, outline=dk(CLAY, 0.7), width=4)
        rng = np.random.RandomState(6)
        for k in range(80):
            x, y = rng.uniform(90, 390), rng.uniform(1540, 1660)
            d.ellipse([x - 5, y - 4, x + 5, y + 4], fill=dk(CLAY, 0.82))
        a = P(img, ED, 300, 2120, t, 'happy' if t < kl else 'proud', arm_l=150 if t >= kl else 60 + 50 * abs(math.sin(t * 6)),
              arm_r=40 + 40 * abs(math.sin(t * 6 + 1)), scale=0.95, look_dir=1)
        # filled bags appear one by one
        nb = 0 if t < bg else min(3, 1 + int((t - bg) / 0.35))
        for k in range(nb):
            put(img, paper_bag(170, None, True), 520 + k * 120, 1560, 1.0, (k - 1) * 3)
        granule_fall(img, 500, 560, 1420, 1540, t, bg, 1.0)
        if t >= kl:
            u = ease_back(clamp01((t - kl) / 0.3), 2)
            bag = paper_bag(380, 'KITTY LITTER', True)
            put(img, bag, 880, 1060 - 20 * (1 - u), max(0.1, u), -4 + 2 * math.sin(t * 3))
            price_tag(img, 1080, 760, '65¢', t, pr, -12)


# 8  Sand was way cheaper, so at first he just gave bags away free.
class K8(_K):
    def events(self):
        fr = ww(self, 'free') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'sand') - 0.05, 'rustle', 0.35), (ww(self, 'cheaper') - 0.05, 'buzzer', 0.3),
                (ww(self, 'gave') - 0.05, 'swipe', 0.35), (ww(self, 'bags') - 0.05, 'pop', 0.35), (fr, 'party', 0.4)]
    def shots(self):
        return [(0.0, 1.06, 1.1, 420, 1250), (ww(self, 'gave') - 0.12, 1.0, 1.04, CX, 1350)]
    def plate(self):
        return oldshop_plate()
    def dyn(self, img, t):
        ch = ww(self, 'cheaper') - 0.05
        gv = ww(self, 'gave') - 0.05
        fr = ww(self, 'free') - 0.05
        shop_counter(img, 1700)
        d = ImageDraw.Draw(img)
        d.rectangle([60, 1250, 760, 1280], fill=(110, 72, 42))
        d.rectangle([60, 1280, 760, 1300], fill=(80, 50, 30))
        put(img, paper_bag(220, None, True, (225, 195, 135)), 230, 1095, 1.0, -3)
        put(img, paper_bag(220, 'KITTY LITTER', True), 560, 1095, 1.0, 3)
        if t >= ch:
            sm = text_img('CHEAP', 60, (255, 255, 255), 6, (60, 150, 80))
            put(img, sm, 230, 860, ease_back(clamp01((t - ch) / 0.3), 2) * 0.9 + 0.1, -5)
        if t >= ch:
            # sand sack gets the smaller price; arrows suggest 'cheaper'
            u = ease_back(clamp01((t - ch) / 0.3), 2)
            pass
        P(img, OWNER, 340, 2140, t, 'smile' if t < ch else 'nervous', arm_l=20, arm_r=20 if t < ch else 100, scale=0.85, look_dir=1)
        gw = ease_out(clamp01((t - gv) / 0.5)) if t >= gv else 0.0
        a = P(img, ED, 760, 2100, t, 'happy', arm_l=20, arm_r=30 + 90 * gw, scale=0.92, look_dir=1)
        if t >= gv:
            put(img, paper_bag(150, None, True), a['hand_r'][0] + 30, a['hand_r'][1] - 30, 1.0, 8)
        if t >= gv + 0.2:
            u = ease_out(clamp01((t - gv - 0.2) / 0.5))
            b = P(img, SHOPPER, 1450 - 280 * u, 2120, t, 'happy' if t < fr else 'shocked', arm_l=60 + 50 * (t >= fr), arm_r=20 + 130 * (t >= fr),
                  scale=0.9, look_dir=-1, bob=1.3)
        if t >= fr:
            u = ease_back(clamp01((t - fr) / 0.3), 2)
            sg = text_img('FREE!', 120, (255, 255, 255), 10, (210, 40, 60))
            put(img, sg, 900, 900, max(0.1, u), -6 + 3 * math.sin(t * 6))
            hearts_burst(img, 1100, 1400, t, fr, 7, 360, 36)


# 9  In 1990, his company sold for around $200 million.
class K9(_K):
    def events(self):
        sd = ww(self, 'sold') - 0.05
        return [(0.03, 'swipe', 0.35), (ww(self, '1990') - 0.05, 'chime', 0.35), (ww(self, 'company') - 0.05, 'pop', 0.35),
                (sd, 'cash', 0.45), (ww(self, '$200') - 0.05, 'bigpop', 0.45), (ww(self, '$200') + 0.2, 'party', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.04, CX, 1300), (ww(self, '$200') - 0.12, 1.08, 1.14, CX, 1250)]
    def plate(self):
        return office_plate()
    def dyn(self, img, t):
        yr = ww(self, '1990') - 0.05
        sd = ww(self, 'sold') - 0.05
        mn = ww(self, '$200') - 0.05
        if t < sd:
            chip_at(img, '1990', CX, 760, t, yr, dot=(90, 170, 110))
        d = ImageDraw.Draw(img)
        d.rectangle([180, 1720, 1120, 1760], fill=(120, 80, 50))
        d.rectangle([220, 1760, 1080, 2304], fill=(95, 62, 38))
        for k in range(4):
            bills(img, 300 + k * 90, 1715, int(4 + 10 * clamp01((t - sd) / 0.8)) if t >= sd else 2)
        shake = clamp01((t - sd) / 0.2) if t >= sd else 0
        a = P(img, ED_OLD, 360, 2060, t, 'happy' if t < mn else 'proud', arm_l=20 if t < mn else 160, arm_r=40 + 50 * shake, scale=0.92, look_dir=1)
        b = P(img, PRESETS['boss'], 950, 2060, t, 'smile', arm_l=40 + 50 * shake, arm_r=20, scale=0.92, look_dir=-1)
        if t >= mn:
            u = ease_back(clamp01((t - mn) / 0.3), 2)
            big_check(img, CX, 960, max(0.1, u), -4 + 2 * math.sin(t * 3))
            money_rain(img, t, mn)


# 10 All from one frozen sand pile. And that's why your cat can live inside.
class K10(_K):
    def events(self):
        nd = ww(self, 'and') - 0.05
        return [(0.03, 'swipe', 0.3), (ww(self, 'frozen') - 0.05, 'crack', 0.4), (ww(self, 'pile') - 0.05, 'wind', 0.3),
                (nd, 'swipe', 0.4), (ww(self, 'cat') - 0.05, 'squeak', 0.35), (ww(self, 'inside') - 0.05, 'chime', 0.4)]
    def shots(self):
        nd = ww(self, 'and') - 0.1
        return [(0.0, 1.0, 1.04, CX, 1350), (nd, 1.0, 1.12, 600, 1260)]
    def plate(self):
        return living_plate()
    def dyn(self, img, t):
        fz = ww(self, 'frozen') - 0.05
        nd = ww(self, 'and') - 0.05
        lv = ww(self, 'live') - 0.05
        if t < nd:
            # memory of the frozen sand pile
            def snowy(pane, tt, sc, top):
                frozen_pile(pane, pane.width // 2, int(pane.height * 0.85), 520, tt, crack=fz)
                snowfall(pane, tt, 25, 5)
            inset(img, snow_plate, CX, 1150, 960, 900, t, -0.3, snowy)
            put_cat(img, 300, 2150, 380, expr='open', tail=math.sin(t * 3), look=0.7)
            P(img, TEEN, 1050, 2500, t, 'think', arm_l=120, arm_r=20, scale=0.95, look_dir=-1)
        else:
            litter_box(img, 540, 1560, 900, 'clay', t=t)
            put_cat(img, 540, 1770 + self.bob(t, 3, 4), 640, expr='happy', tail=math.sin(t * 3), look=0.0)
            litter_box_front(img, 540, 1560, 900)
            a = P(img, TEEN, 1110, 2480, t, 'happy' if t < lv else 'proud', arm_l=125 + 8 * math.sin(t * 6), arm_r=20, scale=0.98, look_dir=-1)
            if t >= lv:
                heart_pop(img, 540, 1050, t, lv, 70)
                heart_pop(img, 420, 1120, t, lv + 0.15, 45, (250, 120, 150))


SCENES = [K0, K1, K2, K3, K4, K5, K6, K7, K8, K9, K10]


# ================================================================ Why Is It Called Ovaltine? (2026-12-16)
JAR_BLUE = (52, 96, 176)
POWDER = (176, 124, 78)
EGG = (250, 240, 220)
GOLD = (255, 214, 40)


def word_sprite(txt, size, fill=(255, 255, 255), stroke=8, stroke_fill=(30, 30, 40)):
    return text_img(txt, size, fill=fill, stroke=stroke, stroke_fill=stroke_fill)


def jar(img, cx, top, w=560, name='OVALTINE', t=0.0, rot=0.0, lid=JAR_BLUE, band=JAR_BLUE, egg_on=None):
    """Generic malt-drink jar (no logo): blue lid, glass with powder, blue band with the name in plain letters.
    Returns label rect (x0, y0, x1, y1) in img coords (ignoring rot)."""
    h = w * 1.35
    lay, d = _ss(w + 40, h + 40)
    s = SS
    x0, x1 = 20 * s, (w + 20) * s
    y0, y1 = 20 * s, (h + 20) * s
    lid_h = h * 0.16 * s
    # glass body
    d.rounded_rectangle([x0, y0 + lid_h * 0.8, x1, y1], int(w * 0.12 * s), fill=(232, 238, 240), outline=(120, 130, 140), width=int(6 * s))
    d.rounded_rectangle([x0 + 14 * s, y0 + lid_h * 1.4, x1 - 14 * s, y1 - 14 * s], int(w * 0.1 * s), fill=POWDER)
    rng = np.random.RandomState(4)
    for k in range(70):
        px, py = rng.uniform(x0 + 30 * s, x1 - 30 * s), rng.uniform(y0 + lid_h * 1.6, y1 - 30 * s)
        d.ellipse([px - 5 * s, py - 5 * s, px + 5 * s, py + 5 * s], fill=dk(POWDER, 0.85))
    # lid
    d.rounded_rectangle([x0 + 10 * s, y0, x1 - 10 * s, y0 + lid_h], int(18 * s), fill=lid, outline=dk(lid, 0.6), width=int(5 * s))
    for k in range(1, 12):
        xx = x0 + 10 * s + (x1 - x0 - 20 * s) * k / 12
        d.line([(xx, y0 + 10 * s), (xx, y0 + lid_h - 10 * s)], fill=dk(lid, 0.8), width=int(4 * s))
    # glass shine
    d.rounded_rectangle([x0 + 34 * s, y0 + lid_h * 1.5, x0 + 64 * s, y1 - 60 * s], int(14 * s), fill=(255, 255, 255, 110))
    # label band
    ly0, ly1 = y0 + h * 0.36 * s, y0 + h * 0.72 * s
    d.rectangle([x0 + 3 * s, ly0, x1 - 3 * s, ly1], fill=(250, 246, 232))
    d.rectangle([x0 + 3 * s, ly0 + 18 * s, x1 - 3 * s, ly1 - 18 * s], fill=band)
    size = int(w * 0.2)
    while size > 20 and font(size * s).getlength(name) > (w - 130) * s:
        size -= 2
    d.text(((x0 + x1) / 2, (ly0 + ly1) / 2 - 10 * s), name, font=font(size * s), fill=(255, 255, 255), anchor='mm')
    sp = _down(lay)
    floor_shadow(img, cx, top + h + 6, w * 0.95, 0.35)
    put(img, sp, cx, top + h / 2, 1.0, rot)
    tw = font(size).getlength(name)
    lcy = top + h * 0.54 - 10
    return (cx - tw / 2, lcy - size * 0.55, cx + tw / 2, lcy + size * 0.45, size)


def egg_draw(img, cx, cy, r, rot=0.0, col=EGG):
    if r < 10:
        return
    lay, d = _ss(r * 2.2, r * 2.8)
    s = SS
    W_, H_ = r * 2.2 * s, r * 2.8 * s
    d.ellipse([W_ * 0.08, H_ * 0.06, W_ * 0.92, H_ * 0.94], fill=col, outline=dk(col, 0.72), width=int(5 * s))
    d.ellipse([W_ * 0.24, H_ * 0.18, W_ * 0.42, H_ * 0.42], fill=(255, 255, 255, 200))
    put(img, _down(lay), cx, cy, 1.0, rot)


def grain_sack(img, cx, base, w=300, label='MALT'):
    if w < 10:
        return
    d = ImageDraw.Draw(img)
    h = w * 1.1
    floor_shadow(img, cx, base, w, 0.3)
    d.polygon([(cx - w * 0.45, base), (cx + w * 0.45, base), (cx + w * 0.4, base - h * 0.85), (cx + w * 0.2, base - h),
               (cx - w * 0.2, base - h), (cx - w * 0.4, base - h * 0.85)], fill=(214, 184, 130), outline=(150, 120, 75))
    d.ellipse([cx - w * 0.25, base - h * 1.08, cx + w * 0.25, base - h * 0.92], fill=(236, 196, 96), outline=(170, 130, 60), width=3)
    rng = np.random.RandomState(2)
    for k in range(18):
        px, py = cx + rng.uniform(-w * 0.2, w * 0.2), base - h + rng.uniform(-w * 0.05, w * 0.05)
        d.ellipse([px - 9, py - 5, px + 9, py + 5], fill=(226, 170, 70))
    d.text((cx, base - h * 0.45), label, font=font(int(w * 0.2)), fill=(120, 85, 45), anchor='mm')


def cocoa_tin(img, cx, base, w=200):
    if w < 10:
        return
    d = ImageDraw.Draw(img)
    h = w * 1.2
    floor_shadow(img, cx, base, w, 0.3)
    d.rectangle([cx - w / 2, base - h, cx + w / 2, base], fill=(110, 60, 35), outline=(70, 38, 20), width=4)
    d.rectangle([cx - w / 2, base - h * 0.7, cx + w / 2, base - h * 0.3], fill=(240, 220, 180))
    d.text((cx, base - h * 0.5), 'COCOA', font=font(int(w * 0.2)), fill=(110, 60, 35), anchor='mm')
    d.ellipse([cx - w / 2, base - h - w * 0.12, cx + w / 2, base - h + w * 0.12], fill=(150, 90, 55), outline=(70, 38, 20), width=4)


def mix_bowl(img, cx, cy, w=520, t=0.0, fill=0.0):
    d = ImageDraw.Draw(img)
    floor_shadow(img, cx, cy + w * 0.42, w * 0.9, 0.3)
    d.chord([cx - w / 2, cy - w * 0.5, cx + w / 2, cy + w * 0.45], 0, 180, fill=(235, 235, 240), outline=(150, 155, 165), width=6)
    col = (int(250 - 80 * fill), int(240 - 120 * fill), int(220 - 150 * fill))
    d.ellipse([cx - w / 2, cy - w * 0.1, cx + w / 2, cy + w * 0.1], fill=(200, 205, 215), outline=(150, 155, 165), width=6)
    d.ellipse([cx - w * 0.45, cy - w * 0.07, cx + w * 0.45, cy + w * 0.08], fill=col)
    a = t * 6
    d.arc([cx - w * 0.3, cy - w * 0.05, cx + w * 0.3, cy + w * 0.06], math.degrees(a) % 360, math.degrees(a) % 360 + 140, fill=dk(col, 0.8), width=6)
    # spoon
    sx, sy = cx + math.cos(a) * w * 0.18, cy + math.sin(a) * w * 0.03
    d.line([(sx, sy), (sx + 60, sy - 320)], fill=(170, 120, 70), width=18)


def pop_word(img, txt, cx, cy, t, t0, size=120, fill=(255, 255, 255), rot=0.0):
    if t < t0:
        return
    u = ease_back(clamp01((t - t0) / 0.28), 2.2)
    put(img, word_sprite(txt, size, fill), cx, cy, max(0.05, u), rot)


def ship(img, x, base, w=900, t=0.0, crates=3):
    d = ImageDraw.Draw(img)
    bob = 8 * math.sin(t * 2.5)
    b = base + bob
    # funnel + cabin
    d.rectangle([x - w * 0.12, b - w * 0.42, x + w * 0.02, b - w * 0.18], fill=(200, 60, 50), outline=(120, 35, 30), width=5)
    d.rectangle([x - w * 0.12, b - w * 0.44, x + w * 0.02, b - w * 0.4], fill=(30, 30, 35))
    for k in range(4):
        sm = (t * 0.7 + k * 0.25) % 1
        r = 30 + 60 * sm
        d.ellipse([x - w * 0.05 - r - sm * 160, b - w * 0.46 - sm * 260 - r, x - w * 0.05 + r - sm * 160, b - w * 0.46 - sm * 260 + r],
                  fill=(225, 225, 230, int(200 * (1 - sm))))
    d.rectangle([x - w * 0.3, b - w * 0.2, x + w * 0.15, b - w * 0.08], fill=(245, 240, 230), outline=(140, 130, 120), width=4)
    for k in range(5):
        xx = x - w * 0.27 + k * w * 0.085
        d.ellipse([xx, b - w * 0.175, xx + w * 0.04, b - w * 0.135], fill=(150, 200, 230), outline=(90, 90, 100), width=3)
    for k in range(crates):
        cx_ = x + w * 0.2 + k * w * 0.09
        d.rectangle([cx_, b - w * 0.16, cx_ + w * 0.08, b - w * 0.08], fill=(196, 150, 90), outline=(120, 85, 45), width=4)
        d.line([(cx_, b - w * 0.16), (cx_ + w * 0.08, b - w * 0.08)], fill=(120, 85, 45), width=3)
    hull = [(x - w * 0.5, b - w * 0.08), (x + w * 0.5, b - w * 0.08), (x + w * 0.42, b + w * 0.06), (x - w * 0.44, b + w * 0.06)]
    d.polygon(hull, fill=(40, 50, 70), outline=(20, 25, 35))
    d.rectangle([x - w * 0.47, b + w * 0.0, x + w * 0.46, b + w * 0.025], fill=(200, 60, 50))


def crate(img, cx, cy, w=260, label='OVOMALTINE', rot=0.0):
    lay, d = _ss(w, w * 0.8)
    s = SS
    W_, H_ = w * s, w * 0.8 * s
    d.rectangle([0, 0, W_ - 1, H_ - 1], fill=(200, 155, 95), outline=(120, 85, 45), width=int(8 * s))
    for k in range(1, 4):
        d.line([(0, H_ * k / 4), (W_, H_ * k / 4)], fill=(160, 115, 65), width=int(4 * s))
    f = font(int(w * 0.12 * s))
    d.text((W_ / 2, H_ * 0.5), label, font=f, fill=(90, 55, 30), anchor='mm')
    put(img, _down(lay), cx, cy, 1.0, rot)


def uk_flag(img, cx, cy, w=200, t=0.0):
    h = w * 0.5
    lay = Image.new('RGBA', (int(w), int(h)), (20, 50, 130, 255))
    d = ImageDraw.Draw(lay)
    d.line([(0, 0), (w, h)], fill=(255, 255, 255), width=int(h * 0.2))
    d.line([(0, h), (w, 0)], fill=(255, 255, 255), width=int(h * 0.2))
    d.line([(0, 0), (w, h)], fill=(200, 30, 45), width=int(h * 0.07))
    d.line([(0, h), (w, 0)], fill=(200, 30, 45), width=int(h * 0.07))
    d.rectangle([w / 2 - h * 0.17, 0, w / 2 + h * 0.17, h], fill=(255, 255, 255))
    d.rectangle([0, h / 2 - h * 0.17, w, h / 2 + h * 0.17], fill=(255, 255, 255))
    d.rectangle([w / 2 - h * 0.1, 0, w / 2 + h * 0.1, h], fill=(200, 30, 45))
    d.rectangle([0, h / 2 - h * 0.1, w, h / 2 + h * 0.1], fill=(200, 30, 45))
    put(img, lay, cx, cy, 1.0, 4 * math.sin(t * 4))


def oval_frame(img, cx, cy, rx, ry, inner=(170, 210, 235), col=(200, 160, 70)):
    if rx < 10:
        return
    d = ImageDraw.Draw(img)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col, outline=dk(col, 0.6), width=6)
    d.ellipse([cx - rx * 0.82, cy - ry * 0.85, cx + rx * 0.82, cy + ry * 0.85], fill=inner, outline=dk(col, 0.7), width=4)
    d.ellipse([cx - rx * 0.5, cy - ry * 0.6, cx - rx * 0.2, cy - ry * 0.2], fill=lt(inner, 0.5))


def football(img, cx, cy, w=300, rot=-20):
    if w < 10:
        return
    lay, d = _ss(w, w * 0.62)
    s = SS
    W_, H_ = w * s, w * 0.62 * s
    d.ellipse([0, 0, W_ - 1, H_ - 1], fill=(150, 80, 40), outline=(90, 45, 20), width=int(6 * s))
    d.line([(W_ * 0.3, H_ * 0.5), (W_ * 0.7, H_ * 0.5)], fill=(255, 255, 255), width=int(8 * s))
    for k in range(5):
        x = W_ * (0.36 + k * 0.07)
        d.line([(x, H_ * 0.42), (x, H_ * 0.58)], fill=(255, 255, 255), width=int(6 * s))
    put(img, _down(lay), cx, cy, 1.0, rot)


@cached
def pharmacy_plate():
    im = Image.new('RGBA', (PW, PH), (214, 226, 210))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 90):
        d.rectangle([x, 0, x + 44, 1650], fill=(206, 220, 202))
    # big wooden shelf unit with apothecary bottles
    d.rectangle([60, 260, PW - 60, 1420], fill=(120, 78, 45), outline=(80, 50, 30), width=8)
    cols = [(120, 70, 40), (60, 110, 80), (60, 90, 160), (240, 235, 225), (150, 60, 60)]
    for r, sy in enumerate((520, 780, 1040, 1300)):
        d.rectangle([80, sy, PW - 80, sy + 24], fill=(90, 58, 34))
        x = 110
        k = r * 2
        while x < PW - 150:
            c = cols[k % len(cols)]
            bw, bh = 70 + (k * 17) % 30, 120 + (k * 31) % 70
            if k % 3 == 0:
                d.rounded_rectangle([x, sy - bh, x + bw, sy], 14, fill=c, outline=dk(c, 0.6), width=3)
                d.rectangle([x + bw * 0.2, sy - bh - 26, x + bw * 0.8, sy - bh + 4], fill=(60, 50, 45))
            else:
                d.ellipse([x, sy - bh * 0.8, x + bw, sy], fill=c, outline=dk(c, 0.6), width=3)
                d.rectangle([x + bw * 0.35, sy - bh, x + bw * 0.65, sy - bh * 0.7], fill=c, outline=dk(c, 0.6), width=3)
            d.rectangle([x + bw * 0.15, sy - bh * 0.5, x + bw * 0.85, sy - bh * 0.3], fill=(250, 245, 230))
            x += bw + 26
            k += 1
    # sign with a green cross
    d.rounded_rectangle([430, 60, 866, 220], 20, fill=(250, 248, 240), outline=(90, 60, 35), width=8)
    d.rectangle([620, 85, 676, 195], fill=(40, 160, 80))
    d.rectangle([593, 112, 703, 168], fill=(40, 160, 80))
    d.rectangle([0, 1650, PW, PH], fill=(150, 110, 75))
    wood_floor(d, 1650, (150, 110, 75))
    return finish_plate(im, 0.42, 31)


@cached
def record_office_plate():
    im = Image.new('RGBA', (PW, PH), (120, 82, 52))
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 216):
        d.rectangle([x + 10, 120, x + 206, 900], fill=(132, 90, 58), outline=(95, 62, 38), width=6)
        d.rectangle([x + 10, 960, x + 206, 1600], fill=(132, 90, 58), outline=(95, 62, 38), width=6)
    d.rectangle([0, 900, PW, 960], fill=(95, 62, 38))
    window(d, 380, 200, 900, 820, 'city', (235, 225, 205))
    # rain on the window
    for k in range(40):
        x = 400 + (k * 97) % 480
        y = 230 + (k * 53) % 560
        d.line([(x, y), (x - 6, y + 30)], fill=(220, 230, 245), width=3)
    # filing cabinets
    for x in (40, 1040):
        d.rectangle([x, 1000, x + 220, 1650], fill=(110, 115, 105), outline=(70, 72, 66), width=6)
        for k in range(4):
            y = 1020 + k * 155
            d.rectangle([x + 16, y, x + 204, y + 140], fill=(125, 130, 120), outline=(70, 72, 66), width=4)
            d.rectangle([x + 90, y + 60, x + 130, y + 76], fill=(200, 190, 150))
        for k in range(3):
            d.rectangle([x + 20 + k * 60, 950 - k * 18, x + 70 + k * 60, 1000], fill=[(240, 235, 220), (220, 200, 160), (240, 235, 220)][k],
                        outline=(150, 140, 120), width=3)
    d.rectangle([0, 1650, PW, PH], fill=(90, 50, 40))
    for y in range(1650, PH, 90):
        d.line([(0, y), (PW, y)], fill=(75, 40, 32), width=4)
    return finish_plate(im, 0.42, 32)


def desk(img, y=1720, col=(110, 70, 40)):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 50], fill=lt(col, 0.2), outline=dk(col, 0.7), width=4)
    d.rectangle([60, y + 50, PW - 60, PH], fill=col)
    d.rectangle([120, y + 110, 520, PH - 40], outline=dk(col, 0.7), width=8)
    d.rectangle([PW - 520, y + 110, PW - 120, PH - 40], outline=dk(col, 0.7), width=8)


def form_paper(img, cx, cy, w=820, rot=0.0, name=None, type_n=None):
    h = w * 1.18
    lay, d = _ss(w, h)
    s = SS
    W_, H_ = w * s, h * s
    d.rectangle([0, 0, W_ - 1, H_ - 1], fill=(250, 246, 232), outline=(170, 160, 140), width=int(5 * s))
    d.text((W_ / 2, H_ * 0.09), 'TRADE MARK', font=font(int(w * 0.075 * s)), fill=(40, 40, 50), anchor='mm')
    d.text((W_ / 2, H_ * 0.16), 'APPLICATION FORM', font=font(int(w * 0.045 * s)), fill=(90, 90, 100), anchor='mm')
    d.line([(W_ * 0.08, H_ * 0.21), (W_ * 0.92, H_ * 0.21)], fill=(40, 40, 50), width=int(4 * s))
    d.text((W_ * 0.08, H_ * 0.28), 'NAME OF PRODUCT:', font=font(int(w * 0.042 * s)), fill=(90, 90, 100), anchor='lm')
    d.rectangle([W_ * 0.08, H_ * 0.32, W_ * 0.92, H_ * 0.46], outline=(120, 120, 130), width=int(4 * s))
    for k in range(4):
        y = H_ * (0.56 + k * 0.09)
        d.text((W_ * 0.08, y - H_ * 0.03), ['APPLICANT:', 'ADDRESS:', 'GOODS:', 'DATE:'][k], font=font(int(w * 0.035 * s)), fill=(120, 120, 130), anchor='lm')
        d.line([(W_ * 0.08, y), (W_ * 0.92, y)], fill=(170, 170, 180), width=int(3 * s))
        sq = [(0.1, 0.4), (0.1, 0.6), (0.1, 0.5), (0.1, 0.25)][k]
        for j in range(int(sq[1] * 12)):
            x = W_ * (0.36 + j * 0.045)
            d.line([(x, y - H_ * 0.02), (x + W_ * 0.03, y - H_ * 0.035)], fill=(70, 80, 140), width=int(3 * s))
    if name:
        txt = name if type_n is None else name[:type_n]
        size = int(w * 0.085)
        f = font(size * s)
        d.text((W_ * 0.12, H_ * 0.395), txt, font=f, fill=(40, 50, 120), anchor='lm')
    put(img, _down(lay), cx, cy, 1.0, rot)


class _V(Sc):
    def bob(self, t, f=4.0, a=6):
        return a * math.sin(t * f)


# 0  Why is the chocolate malt drink called Ovaltine?
class V0(_V):
    punch = 0.0
    def events(self):
        return [(0.0, 'bigpop', 0.5), (ww(self, 'chocolate') - 0.03, 'pop', 0.3), (ww(self, 'drink') - 0.03, 'bloop', 0.35),
                (ww(self, 'called') - 0.03, 'chime', 0.3), (ww(self, 'Ovaltine') - 0.03, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.12, 560, 1250)]
    def plate(self):
        im = kitchen_plate()
        table_front(im, 1900)
        return im
    def dyn(self, img, t):
        ov = ww(self, 'Ovaltine') - 0.05
        dr = ww(self, 'drink') - 0.05
        z = 1.0 + 0.02 * math.sin(t * 3)
        lab = jar(img, 560, 770, 770, 'OVALTINE', t, rot=-2 + 1.2 * math.sin(t * 2))
        x0, y0, x1, y1, sz = lab
        ering(img, 560, (y0 + y1) / 2, (x1 - x0) / 2 + 70, sz * 0.85, t, -0.5, col=GOLD, width=16)
        # extra emphasis on "OVAL" at the name
        if t >= ov:
            fw = font(sz).getlength('OVAL')
            ering(img, x0 + fw / 2, (y0 + y1) / 2, fw / 2 + 24, sz * 0.62, t, ov, col=(240, 60, 60), width=12)
        arrow(img, 1240, 1640, 1000, 1400, t, -0.5, col=GOLD)
        P(img, TEEN, 1090, 2620, t, 'think' if t < ov else 'shocked', arm_l=128 + 6 * math.sin(t * 7), arm_r=20 if t < ov else 150,
          scale=0.95, look_dir=-1)


# 1  It has nothing to do with ovals.
class V1(_V):
    def events(self):
        ov = ww(self, 'ovals') - 0.05
        return [(0.03, 'swipe', 0.35), (ww(self, 'nothing') - 0.05, 'pop', 0.35), (ww(self, 'do') - 0.05, 'pop', 0.35),
                (ov, 'pop', 0.35), (ov + 0.3, 'buzzer', 0.35)]
    def shots(self):
        return [(0.0, 1.0, 1.05, CX, 1250)]
    def plate(self):
        return living_plate()
    def dyn(self, img, t):
        n = ww(self, 'nothing') - 0.05
        dd = ww(self, 'do') - 0.05
        ov = ww(self, 'ovals') - 0.05
        items = [(n, 340, 820), (dd, 960, 820), (ov, 650, 1180)]
        for k, (t0, x, y) in enumerate(items):
            if t < t0:
                continue
            u = ease_back(clamp01((t - t0) / 0.3), 2)
            if k == 0:
                oval_frame(img, x, y, 170 * u, 230 * u)
            elif k == 1:
                football(img, x, y + 10 * math.sin(t * 5), 340 * u, -20 + 10 * math.sin(t * 3))
            else:
                dd_ = ImageDraw.Draw(img)
                dd_.ellipse([x - 230 * u, y - 120 * u, x + 230 * u, y + 120 * u], fill=(250, 250, 248), outline=(170, 170, 180), width=6)
                dd_.ellipse([x - 170 * u, y - 80 * u, x + 170 * u, y + 80 * u], outline=(120, 160, 210), width=8)
        if t >= ov + 0.3:
            for t0, x, y in items:
                xmark(img, x, y, t, ov + 0.3, 150)
        P(img, PRESETS['boy'], 300, 2520, t, 'happy' if t < ov + 0.3 else 'shocked', talk=talk_frame(t) if t < ov + 0.3 else False,
          arm_l=30, arm_r=140 + 8 * math.sin(t * 6), scale=0.92, look_dir=1)
        P(img, TEEN, 1020, 2560, t, 'think' if t < ov + 0.3 else 'nervous', arm_l=130, arm_r=20, scale=0.92, look_dir=-1, phase=1.3)


# 2  In 1904, a chemist in Bern, Switzerland, mixed malt with milk, eggs and cocoa.
class V2(_V):
    def events(self):
        return [(0.03, 'whoosh' if False else 'swipe', 0.35), (ww(self, '1904') - 0.05, 'chime', 0.35), (ww(self, 'chemist') - 0.05, 'pop', 0.35),
                (ww(self, 'Switzerland') - 0.05, 'ding', 0.3), (ww(self, 'mixed') - 0.05, 'rustle', 0.35),
                (ww(self, 'malt') - 0.05, 'thud', 0.4), (ww(self, 'milk') - 0.05, 'bloop', 0.4), (ww(self, 'eggs') - 0.05, 'crack', 0.4),
                (ww(self, 'cocoa') - 0.05, 'pop', 0.4)]
    def shots(self):
        mx = ww(self, 'mixed') - 0.15
        return [(0.0, 1.0, 1.05, CX, 1150), (mx, 1.08, 1.14, 640, 1500)]
    def plate(self):
        im = lab_plate()
        table_front(im, 1900, (200, 200, 205), (230, 230, 235))
        return im
    def dyn(self, img, t):
        sw = ww(self, 'Switzerland') - 0.05
        mx = ww(self, 'mixed') - 0.05
        ml, mk, eg, cc = [ww(self, w_) - 0.05 for w_ in ('malt', 'milk', 'eggs', 'cocoa')]
        chip_at(img, '1904 · BERN', CX, 700, t, ww(self, '1904') - 0.05, dot=(220, 40, 50))
        swiss_flag(img, 1110, 980, 150, t) if t >= sw else None
        fill = clamp01((t - ml) / 2.5) if t >= ml else 0
        P(img, PRESETS['scientist'], 1010, 2560, t, 'happy' if t < mx else 'proud', talk=talk_frame(t) if t < mx else False,
          arm_l=110 + 25 * math.sin(t * 8) if t >= mx else 20, arm_r=120 if t >= cc else 30, scale=0.9, look_dir=-1)
        mix_bowl(img, 560, 1720, 600, t if t >= mx else 0, fill)
        if t >= ml:
            u = ease_back(clamp01((t - ml) / 0.3), 2)
            grain_sack(img, 230, 1900, 300 * u)
        if t >= mk:
            u = ease_out(clamp01((t - mk) / 0.4))
            milk_jug(img, 860, 1250 - 60 * u, 0.8, rot=35 * u, t=t)
            if u > 0.6:
                d = ImageDraw.Draw(img)
                d.line([(760, 1230), (640, 1660)], fill=(255, 255, 255), width=22)
        if t >= eg:
            for k in range(2):
                u = clamp01((t - eg - k * 0.15) / 0.4)
                egg_draw(img, 560 + k * 120, 900 + 640 * ease_in_out(u), 60, 40 * u)
        if t >= cc:
            u = ease_back(clamp01((t - cc) / 0.3), 2)
            cocoa_tin(img, 860, 1960, 190 * u)


# 3  At first, it was sold in pharmacies to help sick and weak people get stronger.
class V3(_V):
    def events(self):
        st = ww(self, 'stronger') - 0.05
        return [(0.03, 'swipe', 0.35), (ww(self, 'sold') - 0.05, 'cash', 0.35), (ww(self, 'pharmacies') - 0.05, 'ding', 0.35),
                (ww(self, 'sick') - 0.05, 'bloop', 0.3), (ww(self, 'weak') - 0.05, 'squeak', 0.3), (st, 'bigpop', 0.45), (st + 0.15, 'party', 0.35)]
    def shots(self):
        sk = ww(self, 'sick') - 0.15
        st = ww(self, 'stronger') - 0.15
        return [(0.0, 1.0, 1.04, CX, 1150), (sk, 1.08, 1.12, 860, 1350), (st, 1.0, 1.04, CX, 1250)]
    def plate(self):
        im = pharmacy_plate()
        shop_counter(im, 1700, (120, 78, 45))
        return im
    def dyn(self, img, t):
        sd = ww(self, 'sold') - 0.05
        sk = ww(self, 'sick') - 0.05
        st = ww(self, 'stronger') - 0.05
        an = P(img, dict(PRESETS['scientist'], hair='side', hair_color=(80, 55, 35), glasses=False, mustache=True), 330, 2350, t,
               'happy', talk=talk_frame(t) if t < sk else False, arm_l=20, arm_r=150, scale=0.82)
        hx, hy = an['hand_r']
        jx = hx + (230 * ease_out(clamp01((t - sk) / 0.6)) if t >= sk else 0)
        jar(img, jx, hy - 660, 340, 'OVOMALTINE', t, rot=4 + 3 * math.sin(t * 3))
        strong = t >= st
        P(img, dict(PRESETS['grandma']), 1000, 2420, t, 'sad' if not strong else 'proud',
          arm_l=150 if strong else 40, arm_r=160 if strong else 20, scale=0.9, look_dir=-1, bob=2.0 if strong else 0.4)
        if not strong and t >= sk:
            squiggle(img, 1000, 1300, t, 4, 170, (120, 200, 90))
        if strong:
            sparks(img, 1000, 1350, t, st, 16, 360)


# 4  Its name was Ovomaltine: ovo, Latin for egg, plus malt.
class V4(_V):
    def events(self):
        return [(0.03, 'swipe', 0.35), (ww(self, 'Ovomaltine') - 0.03, 'bigpop', 0.45), (ww(self, 'ovo,') - 0.03, 'pop', 0.4),
                (ww(self, 'Latin') - 0.05, 'chime', 0.3), (ww(self, 'egg') - 0.05, 'crack', 0.4), (ww(self, 'plus') - 0.05, 'pop', 0.35),
                (ww(self, 'malt.') - 0.05, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1100)]
    def plate(self):
        return classroom_plate()
    def dyn(self, img, t):
        om = ww(self, 'Ovomaltine') - 0.05
        ov = ww(self, 'ovo,') - 0.05
        eg = ww(self, 'egg') - 0.05
        pl = ww(self, 'plus') - 0.05
        mt = ww(self, 'malt.') - 0.05
        d = ImageDraw.Draw(img)
        f = font(150)
        word = 'OVOMALTINE'
        tw = f.getlength(word)
        x0 = CX - tw / 2
        y = 640
        if t >= om:
            n = min(len(word), int((t - om) / 0.05) + 1)
            d.text((x0, y), word[:n], font=f, fill=(40, 60, 140), anchor='lm')
        w_ovo = f.getlength('OVO')
        w_malt = f.getlength('OVOMALT') - w_ovo
        if t >= ov:
            ering(img, x0 + w_ovo / 2, y + 5, w_ovo / 2 + 20, 105, t, ov, col=(240, 60, 60), width=12)
        if t >= eg:
            u = ease_back(clamp01((t - eg) / 0.3), 2)
            egg_draw(img, x0 + w_ovo / 2, y + 230, 62 * u, 8 * math.sin(t * 4))
            pop_word(img, 'EGG', x0 + w_ovo / 2, y + 370, t, eg, 56, (230, 60, 60))
        if t >= mt:
            ering(img, x0 + w_ovo + w_malt / 2, y + 5, w_malt / 2 + 20, 105, t, mt, col=(240, 150, 40), width=12)
            grain_sack(img, x0 + w_ovo + w_malt / 2, y + 400, 190 * ease_back(clamp01((t - mt) / 0.3), 2))
        if t >= pl:
            pop_word(img, '+', x0 + w_ovo + 20, y + 270, t, pl, 130, GOLD)
        P(img, PRESETS['scientist'], 1060, 2620, t, 'happy' if t < eg else 'proud', talk=talk_frame(t),
          arm_l=150 + 8 * math.sin(t * 5), arm_r=20, scale=0.88, look_dir=-1)
        P(img, dict(PRESETS['kid']), 250, 2520, t, 'think' if t < eg else 'shocked', arm_l=20, arm_r=120, scale=0.9, look_dir=1, phase=2)


# 5  Then in 1909, it was shipped to Britain.
class V5(_V):
    def events(self):
        sh = ww(self, 'shipped') - 0.05
        return [(0.03, 'swipe', 0.35), (ww(self, '1909') - 0.05, 'chime', 0.35), (sh, 'thud', 0.4), (sh + 0.2, 'whoosh' if False else 'wind', 0.35),
                (ww(self, 'Britain') - 0.05, 'ding', 0.4)]
    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1150)]
    def plate(self):
        return harbor_plate()
    def dyn(self, img, t):
        sh = ww(self, 'shipped') - 0.05
        br = ww(self, 'Britain') - 0.05
        sx = 560 + (380 * ease_in_out(clamp01((t - sh) / 1.6)) if t >= sh else 0)
        ship(img, sx, 1250, 900, t)
        # crate swings from dock onto the ship before "shipped"
        u = clamp01(t / max(0.1, sh))
        crate(img, 1050 - 300 * ease_in_out(u) + (sx - 560), 1660 - 520 * math.sin(u * math.pi * 0.5) + 20 * math.sin(t * 4), 250)
        chip_at(img, '1909', CX, 640, t, ww(self, '1909') - 0.05, dot=(40, 110, 190))
        if t >= br:
            uk_flag(img, 1120, 960, 220, t)
            swiss_flag(img, 170, 980, 130, t)
            arrow(img, 300, 1000, 960, 980, t, br, col=GOLD)
        P(img, PRESETS['worker'], 1040, 2560, t, 'happy', arm_l=150 if t < sh else 60, arm_r=150 if t < sh else 120, scale=0.85, look_dir=-1)


# 6  And Ovaltine's British makers say the name got misspelled on the trademark form.
class V6(_V):
    def events(self):
        ms = ww(self, 'misspelled') - 0.05
        return [(0.03, 'swipe', 0.35), (ww(self, 'British') - 0.05, 'pop', 0.35), (ww(self, 'say') - 0.05, 'pop', 0.3),
                (ww(self, 'name') - 0.05, 'scratch', 0.35), (ms, 'buzzer', 0.35), (ww(self, 'form.') - 0.05, 'rustle', 0.35)]
    def shots(self):
        ms = ww(self, 'misspelled') - 0.15
        return [(0.0, 1.0, 1.04, CX, 1150), (ms, 1.1, 1.16, 640, 1200)]
    def plate(self):
        return record_office_plate()
    def dyn(self, img, t):
        nm = ww(self, 'name') - 0.05
        ms = ww(self, 'misspelled') - 0.05
        typed = 0 if t < nm else min(10, int((t - nm) / 0.07) + 1)
        name = 'OVOMALTINE'
        if t >= ms:
            name = 'OVALTINE'
            typed = 8
        form_paper(img, 640, 1100, 640, rot=-2, name=name, type_n=typed)
        if t >= ms:
            ering(img, 650, 1035, 290, 72, t, ms, col=(240, 60, 60), width=14)
        desk(img, 1760)
        P(img, dict(PRESETS['salesman'], glasses=True, hat='fedora'), 1030, 2500, t, 'happy' if t < ms else 'nervous',
          talk=False, arm_l=140 + 10 * math.sin(t * 14) if nm <= t < ms else 60, arm_r=20, scale=0.85, look_dir=-1)
        P(img, TEEN, 250, 2650, t, 'think' if t < ms else 'shocked', arm_l=20, arm_r=150 if t >= ms else 110, scale=0.88, look_dir=1, phase=1)


# 7  Two letters vanished, and Ovomaltine became Ovaltine.
class V7(_V):
    def events(self):
        vn = ww(self, 'vanished') - 0.05
        bc = ww(self, 'became') - 0.05
        return [(0.03, 'swipe', 0.35), (ww(self, 'Two') - 0.03, 'pop', 0.4), (vn, 'whoosh' if False else 'swipe', 0.45), (vn + 0.35, 'thud', 0.35),
                (bc, 'riser', 0.3), (ww(self, 'Ovaltine.') - 0.05, 'bigpop', 0.5)]
    def shots(self):
        return [(0.0, 1.1, 1.18, CX, 1050)]
    def plate(self):
        return desk_plate()
    def dyn(self, img, t):
        tw_ = ww(self, 'Two') - 0.05
        vn = ww(self, 'vanished') - 0.05
        bc = ww(self, 'became') - 0.05
        ot = ww(self, 'Ovaltine.') - 0.05
        f = font(132)
        word = 'OVOMALTINE'
        widths = [f.getlength(c) for c in word]
        full = sum(widths)
        final_w = full - widths[2] - widths[3]
        y = 1060
        x = CX - full / 2
        slide = ease_in_out(clamp01((t - bc) / 0.5)) if t >= bc else 0
        # paper card behind
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([CX - full / 2 - 60, y - 200, CX + full / 2 + 60, y + 170], 24, fill=(250, 246, 232), outline=(170, 160, 140), width=6)
        xs = []
        acc = 0
        for i, c in enumerate(word):
            xs.append(CX - full / 2 + acc)
            acc += widths[i]
        acc2 = 0
        tgt = {}
        for i, c in enumerate(word):
            if i in (2, 3):
                continue
            tgt[i] = CX - final_w / 2 + acc2
            acc2 += widths[i]
        for i, c in enumerate(word):
            if i in (2, 3):
                if t < vn:
                    col = (220, 40, 50) if t >= tw_ else (40, 50, 120)
                    put(img, word_sprite(c, 132, col, 6), xs[i] + widths[i] / 2, y, 1.0 + (0.12 * math.sin(t * 14) if t >= tw_ else 0), 0)
                else:
                    u = (t - vn)
                    if u < 1.2:
                        put(img, word_sprite(c, 132, (220, 40, 50), 6), xs[i] + widths[i] / 2 + (i - 2.5) * 200 * u,
                            y + 900 * u * u, 1.0, 200 * u * (1 if i == 3 else -1), alpha=clamp01(1.2 - u))
                continue
            xx = xs[i] + (tgt[i] - xs[i]) * slide
            col = (40, 50, 120) if t < ot else (30, 120, 60)
            put(img, word_sprite(c, 132, col, 6), xx + widths[i] / 2, y, 1.0, 0)
        if t >= tw_ and t < vn:
            ering(img, xs[2] + (widths[2] + widths[3]) / 2, y, (widths[2] + widths[3]) / 2 + 20, 120, t, tw_, col=GOLD, width=12)
        if t >= ot:
            sparks(img, CX, y, t, ot, 18, 520)
        P(img, dict(PRESETS['salesman'], glasses=True, hat='fedora'), 300, 2560, t, 'nervous' if t < ot else 'shocked', arm_l=30,
          arm_r=150 if t >= vn else 40, scale=0.86, look_dir=1)
        P(img, TEEN, 1020, 2600, t, 'think' if t < vn else 'shocked', arm_l=150 if t >= ot else 20, arm_r=20, scale=0.86, look_dir=-1, phase=2)


# 8  The typo stuck in English-speaking countries, but in Switzerland, it's still Ovomaltine.
class V8(_V):
    def events(self):
        return [(0.03, 'swipe', 0.35), (ww(self, 'stuck') - 0.05, 'tape', 0.4), (ww(self, 'English-speaking') - 0.05, 'pop', 0.4),
                (ww(self, 'but') - 0.05, 'swipe', 0.35), (ww(self, 'Switzerland') - 0.05, 'pop', 0.4), (ww(self, 'Ovomaltine') - 0.05, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.0, 1.04, CX, 1150)]
    def plate(self):
        im = Image.new('RGBA', (PW, PH), (0, 0, 0, 255))
        a = kitchen_plate().convert('RGBA').crop((0, 0, PW // 2, PH))
        b = swiss_street_plate().convert('RGBA').crop((PW // 4, 0, PW // 4 + PW // 2, PH))
        im.paste(a, (0, 0))
        im.paste(b, (PW // 2, 0))
        ImageDraw.Draw(im).rectangle([PW // 2 - 8, 0, PW // 2 + 8, PH], fill=(255, 255, 255))
        return im
    def dyn(self, img, t):
        en = ww(self, 'English-speaking') - 0.05
        sw = ww(self, 'Switzerland') - 0.05
        om = ww(self, 'Ovomaltine') - 0.05
        if t >= en:
            u = ease_back(clamp01((t - en) / 0.3), 2)
            jar(img, 330, 900 - 40 * u, 420, 'OVALTINE', t, rot=-4)
            uk_flag(img, 200, 560, 160, t)
            d = ImageDraw.Draw(img)
            fl = [(40, 110, 190), (200, 30, 45), (255, 255, 255)]
        else:
            jar(img, 330, 900, 420, 'OVALTINE', t, rot=-4)
        P(img, PRESETS['boy'], 360, 2600, t, 'happy', talk=False, arm_l=20, arm_r=140 if t >= en else 30, scale=0.8, look_dir=1)
        if t >= sw:
            swiss_flag(img, 1100, 560, 130, t)
            jar(img, 970, 880, 420, 'OVOMALTINE', t, rot=4, lid=(230, 230, 235))
        if t >= om:
            ering(img, 970, 880 + 420 * 1.35 * 0.54 - 10, 230, 70, t, om, col=GOLD, width=12)
        P(img, dict(PRESETS['girl'], hair='bun', hair_color=(200, 150, 80), top=(220, 40, 50)), 960, 2620, t,
          'happy' if t < om else 'proud', arm_l=150 if t >= om else 30, arm_r=20, scale=0.8, look_dir=-1, phase=1.5)


# 9  So the egg is still hiding in the name, and that's why it's called Ovaltine.
class V9(_V):
    def events(self):
        eg = ww(self, 'egg') - 0.05
        return [(0.03, 'swipe', 0.35), (eg, 'crack', 0.4), (ww(self, 'hiding') - 0.05, 'pop', 0.4), (ww(self, 'name,') - 0.05, 'chime', 0.35),
                (ww(self, 'why') - 0.05, 'pop', 0.3), (ww(self, 'Ovaltine.') - 0.05, 'ding', 0.45)]
    def shots(self):
        return [(0.0, 1.06, 1.0, 560, 1250)]
    def plate(self):
        im = kitchen_plate()
        table_front(im, 1900)
        return im
    def dyn(self, img, t):
        eg = ww(self, 'egg') - 0.05
        hd = ww(self, 'hiding') - 0.05
        ot = ww(self, 'Ovaltine.') - 0.05
        lab = jar(img, 560, 770, 770, 'OVALTINE', t, rot=-2 + 1.2 * math.sin(t * 2))
        x0, y0, x1, y1, sz = lab
        fw = font(sz).getlength('OV')
        if t >= eg:
            ering(img, x0 + fw / 2, (y0 + y1) / 2, fw / 2 + 26, sz * 0.62, t, eg, col=(240, 60, 60), width=12)
        if t >= hd:
            u = ease_back(clamp01((t - hd) / 0.35), 2)
            egg_draw(img, x0 + fw / 2 + 60, y0 - 200 - 60 * u + 10 * math.sin(t * 5), 95 * u, 12 * math.sin(t * 4))
            pop_word(img, 'OVO = EGG', 660, y0 - 470, t, hd + 0.2, 100, GOLD)
        mug(img, 1080, 1760, 0.9, t=t)
        P(img, TEEN, 1090, 2620, t, 'happy' if t < ot else 'proud', talk=False, arm_l=128 + 6 * math.sin(t * 7) if t < ot else 150,
          arm_r=20, scale=0.95, look_dir=-1)


SCENES = [V0, V1, V2, V3, V4, V5, V6, V7, V8, V9]


from tb_scenes import SCENES  # 2026-12-19 tea bags
from fr_scenes import SCENES  # 2026-12-20 Fritos
from fl_scenes import SCENES  # 2026-12-21 Flake

"""Props and settings for 'Why Does a Flake Bar Crumble Everywhere?' (2026-12-21). Generic stand-ins, no logos."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX, plate_img
from scenes import dk, lt, put, floor_shadow, finish_plate, wood_floor
from cartoon import person, PRESETS, paste_person, talk_frame
from kk_assets import Ov
from dh_assets import P, u_, soft_light, shade_rect, cache, number_chip, GOLD, REDC

SSF = 2
MILK = (170, 106, 58)       # milk chocolate
MILK_L = (198, 136, 82)
MILK_D = (108, 62, 32)
MILK_X = (214, 160, 104)    # broken inside (lighter flakes)
WRAP = (252, 212, 40)       # generic yellow wrapper
WRAP_D = (214, 160, 20)

# ---------------------------------------------------------------- people
TEEN = dict(PRESETS['girl'])
BRO = dict(PRESETS['boy'], skin='brown', hat=None, hair='curly', hair_color=(30, 22, 18), top=(70, 170, 160), bottom=(60, 70, 120))
WORKER = dict(skin='light', hair='bun', hair_color=(120, 72, 40), top=(250, 250, 246), bottom=(236, 236, 232), dress=True,
              apron=(255, 255, 255), hat='cap', hat_color=(252, 252, 250))
WORKER2 = dict(skin='tan', hair='short', hair_color=(50, 36, 28), top=(250, 250, 246), bottom=(230, 230, 226),
               apron=(255, 255, 255), hat='cap', hat_color=(252, 252, 250))
BOSS = dict(skin='light', hair='side', hair_color=(150, 140, 132), top=(58, 54, 66), bottom=(48, 46, 56), tie=(150, 40, 50),
            mustache=True, glasses=True)
VENDOR = dict(skin='tan', hair='short', hair_color=(60, 40, 30), top=(250, 250, 250), bottom=(70, 80, 120), apron=(240, 120, 160),
              hat='cap', hat_color=(240, 120, 160), mustache=True)
DAD60 = dict(skin='light', hair='side', hair_color=(90, 60, 40), top=(200, 140, 60), bottom=(90, 80, 70), tie=(120, 60, 30))
MOM60 = dict(skin='light', hair='bun', hair_color=(230, 190, 110), top=(80, 160, 150), bottom=(60, 130, 120), dress=True)
KID60 = dict(PRESETS['kid'], skin='light', hair='short', hair_color=(160, 100, 50), top=(220, 70, 70), child=True)
BEACH_KID = dict(PRESETS['kid'], top=(90, 170, 240), hat='cap', hat_color=(250, 200, 50))
BEACH_GIRL = dict(PRESETS['woman'], skin='tan', hair='ponytail', hair_color=(60, 40, 28), top=(250, 150, 90), bottom=(60, 90, 150),
                  dress=False)
GRANDPA = dict(skin='light', hair='side', hair_color=(220, 220, 225), top=(110, 130, 100), bottom=(80, 80, 90), glasses=True,
               hat='fedora', hat_color=(150, 130, 100))


def _ssi(w, h):
    im = Image.new('RGBA', (max(1, int(w * SSF)), max(1, int(h * SSF))), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _dn(im):
    return im.resize((max(1, im.width // SSF), max(1, im.height // SSF)), Image.LANCZOS)


def _mask_poly(size, pts):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def ftext(d, xy, txt, size, fill, anchor='mm', serif=False, stroke=0, stroke_fill=None):
    f = font(size, FONT_SERIF) if serif else font(size)
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)


# ================================================================ the Flake (generic: rippled folded bar)
def _bar_outline(L, Wd, bite, seed):
    """outline points of a rippled bar lying along +x; right end jagged if bitten (bite = fraction of length gone)."""
    rng = np.random.default_rng(seed)
    pts_top, pts_bot = [], []
    end = L * (1 - bite)
    n = 60
    for k in range(n + 1):
        x = 18 + (end - 36) * k / n
        pts_top.append((x, Wd * 0.10 + Wd * 0.03 * math.sin(k * 1.7) + rng.uniform(-1, 1) * Wd * 0.012))
        pts_bot.append((x, Wd * 0.90 + Wd * 0.03 * math.sin(k * 1.3 + 1) + rng.uniform(-1, 1) * Wd * 0.012))
    right = []
    if bite > 0.001:
        m = 9
        for k in range(m + 1):
            y = Wd * 0.10 + (Wd * 0.80) * k / m
            right.append((end + rng.uniform(-0.09, 0.06) * Wd * (1 if k % 2 else 0.6), y))
    else:
        for k in range(7):
            a = -math.pi / 2 + math.pi * k / 6
            right.append((end - 18 + math.cos(a) * Wd * 0.16, Wd * 0.5 + math.sin(a) * Wd * 0.40))
    left = []
    for k in range(7):
        a = math.pi / 2 + math.pi * k / 6
        left.append((18 + Wd * 0.16 + math.cos(a) * Wd * 0.16, Wd * 0.5 + math.sin(a) * Wd * 0.40))
    return pts_top + right + pts_bot[::-1] + left


def flake_bar(L=900, Wd=170, bite=0.0, seed=3, wrapper=0.0, crack=False):
    """Long rippled milk-chocolate bar. wrapper: fraction of the left end still inside a yellow wrapper (0 = none)."""
    key = ('flake', L, Wd, round(bite, 3), seed, round(wrapper, 3), crack)

    def mk():
        im, d = _ssi(L + 20, Wd + 20)
        s = SSF
        pts = [((x + 10) * s, (y + 10) * s) for x, y in _bar_outline(L, Wd, bite, seed)]
        size = im.size
        mask = _mask_poly(size, pts)
        body = Image.new('RGBA', size, (0, 0, 0, 0))
        bd = ImageDraw.Draw(body)
        # cylinder shading across the width
        for yy in range(size[1]):
            v = (yy / s - 10) / Wd
            k = 1.18 - 0.55 * abs(v - 0.32) ** 1.2
            if v > 0.8:
                k *= 0.82
            c = tuple(int(min(255, ch * k)) for ch in MILK)
            bd.line([(0, yy), (size[0], yy)], fill=c + (255,))
        # ripples: many wavy folds along the length
        rng = np.random.default_rng(seed + 11)
        nr = 9
        for r in range(nr):
            y0 = Wd * (0.14 + 0.72 * r / (nr - 1))
            ph = rng.uniform(0, 6.28)
            per = rng.uniform(26, 40)
            amp = Wd * rng.uniform(0.025, 0.045)
            line_d, line_l = [], []
            for x in range(0, L + 1, 6):
                y = y0 + amp * math.sin(x / per + ph) + amp * 0.5 * math.sin(x / (per * 0.37) + ph * 2)
                line_d.append(((x + 10) * s, (y + 10) * s))
                line_l.append(((x + 10) * s, (y + 10 - Wd * 0.03) * s))
            bd.line(line_l, fill=lt(MILK_L, 0.25) + (150,), width=int(3 * s))
            bd.line(line_d, fill=MILK_D + (140,), width=int(3 * s))
        # glossy highlight along the top
        bd.line([((x + 10) * s, (Wd * 0.27 + 10 + Wd * 0.02 * math.sin(x / 50)) * s) for x in range(30, int(L * (1 - bite)) - 30, 10)],
                fill=(255, 236, 210, 90), width=int(Wd * 0.08 * s))
        # short flaky nicks
        for k in range(int(L / 14)):
            x = rng.uniform(20, L * (1 - bite) - 20)
            y = rng.uniform(Wd * 0.15, Wd * 0.85)
            l = rng.uniform(8, 20)
            bd.line([((x + 10) * s, (y + 10) * s), ((x + 10 + l) * s, (y + 10 + rng.uniform(-3, 3)) * s)], fill=MILK_D + (160,), width=int(2 * s))
        # broken end: lighter flaky layers
        if bite > 0.001:
            end = L * (1 - bite)
            for k in range(14):
                y = Wd * (0.14 + 0.72 * k / 13)
                x = end - rng.uniform(6, 26)
                bd.line([((x - 30 + 10) * s, (y + 10) * s), ((x + 10) * s, (y + 10 + rng.uniform(-4, 4)) * s)], fill=MILK_X + (255,),
                        width=int(rng.uniform(4, 8) * s))
        out = Image.new('RGBA', size, (0, 0, 0, 0))
        out.paste(body, (0, 0), mask)
        od = ImageDraw.Draw(out)
        od.line(pts + [pts[0]], fill=MILK_D + (255,), width=int(3 * s))
        if crack:
            cx = int(L * 0.55)
            od.line([((cx + 10) * s, 10 * s + Wd * 0.1 * s), ((cx + 22) * s, (10 + Wd * 0.5) * s), ((cx + 4) * s, (10 + Wd * 0.9) * s)],
                    fill=MILK_D + (255,), width=int(4 * s))
        if wrapper > 0.001:
            wl = L * wrapper
            wp = [(0, -2), (wl, -6)]
            k = 0
            y = -6
            while y < Wd + 22:
                y += Wd * 0.14
                k += 1
                wp.append((wl + (16 if k % 2 else -8), min(Wd + 24, y)))
            wp += [(0, Wd + 24)]
            wp = [((x + 6) * s, (y + 2) * s) for x, y in wp]
            od.polygon(wp, fill=WRAP + (255,), outline=WRAP_D + (255,))
            od.line(wp + [wp[0]], fill=WRAP_D + (255,), width=int(4 * s))
            # foil crinkles + plain brown ribbon stripe (no logo, no text)
            for j in range(6):
                xx = (wl * (0.1 + 0.14 * j) + 6) * s
                od.line([(xx, 4 * s), (xx + 14 * s, (Wd + 18) * s)], fill=lt(WRAP, 0.5) + (200,), width=int(4 * s))
            od.line([(8 * s, (Wd * 0.62) * s), ((wl * 0.5) * s, (Wd * 0.5) * s), ((wl - 10) * s, (Wd * 0.66) * s)],
                    fill=(150, 80, 40, 255), width=int(10 * s))
            od.line([(8 * s, (Wd * 0.34) * s), ((wl - 10) * s, (Wd * 0.28) * s)], fill=(255, 245, 190, 220), width=int(6 * s))
        return _dn(out)
    return cache(key, mk)


def crumb_sp(r=14, seed=0, light=False):
    key = ('crumb', r, seed, light)

    def mk():
        rng = np.random.default_rng(seed)
        im, d = _ssi(r * 2 + 4, r * 2 + 4)
        n = rng.integers(4, 7)
        pts = []
        for k in range(n):
            a = 2 * math.pi * k / n + rng.uniform(-0.3, 0.3)
            rr = r * rng.uniform(0.45, 1.0)
            pts.append(((r + 2 + math.cos(a) * rr) * SSF, (r + 2 + math.sin(a) * rr * 0.7) * SSF))
        c = MILK_X if light else (MILK if seed % 3 else MILK_L)
        d.polygon(pts, fill=c + (255,), outline=MILK_D + (255,))
        d.line([pts[0], pts[len(pts) // 2]], fill=MILK_D + (200,), width=SSF * 2)
        return _dn(im)
    return cache(key, mk)


def crumbs_burst(img, cx, cy, t, t0, n=26, spread=520, r=16, seed=4, grav=1700, up=1.0):
    """crumbs fly out from (cx, cy) at t0 and fall with gravity."""
    if t < t0:
        return
    u = t - t0
    rng = np.random.default_rng(seed)
    for k in range(n):
        a = rng.uniform(-math.pi * 0.98, -math.pi * 0.02) if up else rng.uniform(0, 2 * math.pi)
        v = rng.uniform(0.35, 1.0) * spread * 1.8
        x = cx + math.cos(a) * v * u
        y = cy + math.sin(a) * v * u + grav * u * u
        if y > PH + 60:
            continue
        put(img, crumb_sp(int(r * rng.uniform(0.6, 1.4)), k % 9, k % 4 == 0), x, y, 1.0, (u * 500 + k * 37) % 360)


def crumbs_rain(img, x0, x1, y0, y1, t, n=30, seed=7, r=13, speed=900):
    """continuous falling crumbs between y0 and y1."""
    rng = np.random.default_rng(seed)
    for k in range(n):
        ph = (rng.random() + t * speed / (y1 - y0) * rng.uniform(0.7, 1.3)) % 1
        x = rng.uniform(x0, x1) + 20 * math.sin(t * 3 + k)
        y = y0 + (y1 - y0) * ph
        put(img, crumb_sp(int(r * rng.uniform(0.6, 1.3)), k % 9, k % 3 == 0), x, y, 1.0, (t * 300 + k * 50) % 360)


def crumb_pile(img, cx, y, w, seed=2, n=40, r=12):
    rng = np.random.default_rng(seed)
    for k in range(n):
        x = cx + rng.normal(0, w * 0.3)
        yy = y - abs(rng.normal(0, 10)) - max(0, 30 - abs(x - cx) * 30 / max(1, w * 0.6))
        put(img, crumb_sp(int(r * rng.uniform(0.6, 1.3)), k % 9, k % 3 == 0), x, yy, 1.0, rng.uniform(0, 360))


def put_flake(img, cx, cy, L, Wd, rot, bite=0.0, wrapper=0.0, seed=3, shadow=True, crack=False):
    sp = flake_bar(int(L), int(Wd), bite, seed, wrapper, crack)
    if shadow:
        sh = Image.new('RGBA', sp.size, (0, 0, 0, 0))
        m = sp.getchannel('A').point(lambda v: int(v * 0.45))
        blk = Image.new('RGBA', sp.size, (30, 16, 8, 255))
        sh.paste(blk, (0, 0), m)
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        put(img, sh, cx + 18, cy + 26, 1.0, rot)
    put(img, sp, cx, cy, 1.0, rot)


def bar_end(cx, cy, L, rot, bite=0.0):
    """plate coords of the right (bitten) end of a bar put at (cx, cy) with rotation rot (degrees, PIL ccw)."""
    a = math.radians(rot)
    r = L * (1 - bite) / 2 - L * 0.0 * bite
    off = L * (0.5 - bite) - 10
    return cx + math.cos(a) * off, cy - math.sin(a) * off


# ================================================================ cross-section + folding ribbon
def xsec_sp(R=300, prog=1.0, seed=5):
    """cross-section of the bar: an oval packed with thin folded layers (zig-zag ribbon)."""
    key = ('xsec', R, round(prog, 2), seed)

    def mk():
        im, d = _ssi(R * 2 + 20, R * 1.6 + 20)
        s = SSF
        cx, cy = (R + 10) * s, (R * 0.8 + 10) * s
        rx, ry = R * s, R * 0.8 * s
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=MILK_D + (255,))
        m = Image.new('L', im.size, 0)
        ImageDraw.Draw(m).ellipse([cx - rx + 10 * s, cy - ry + 10 * s, cx + rx - 10 * s, cy + ry - 10 * s], fill=255)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.rectangle([0, 0, im.size[0], im.size[1]], fill=MILK_D + (255,))
        n = 14
        shown = int(round(n * prog))
        for k in range(shown):
            y = cy - ry + (2 * ry) * (k + 0.5) / n
            col = MILK_L if k % 2 == 0 else MILK
            pts = []
            for j in range(0, 41):
                x = cx - rx + 2 * rx * j / 40
                pts.append((x, y + (ry / n) * 0.55 * math.sin(j * 1.1 + k * 0.9)))
            ld.line(pts, fill=col + (255,), width=int(2 * ry / n * 0.62))
            ld.line([(p[0], p[1] - ry / n * 0.22) for p in pts], fill=lt(col, 0.3) + (255,), width=int(2 * s))
        im.paste(lay, (0, 0), m)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(70, 38, 18, 255), width=int(8 * s))
        return _dn(im)
    return cache(key, mk)


def ribbon_fold(img, cx, cy, w, prog, t, thick=34, folds=7, col=MILK):
    """a ribbon of chocolate folding back and forth (accordion, side view); prog 0..1 = how much is laid down.
    cy = bottom layer centre. A falling feed stream comes from above to the current tip."""
    d = ImageDraw.Draw(img)
    h = thick * 1.08
    pts = []
    for k in range(folds):
        y = cy - k * h
        xa, xb = (cx - w / 2, cx + w / 2) if k % 2 == 0 else (cx + w / 2, cx - w / 2)
        for j in range(21):
            pts.append((xa + (xb - xa) * j / 20, y + 3 * math.sin(j * 0.9 + k)))
        if k < folds - 1:
            r = h / 2
            sg = 1 if k % 2 == 0 else -1
            for j in range(1, 10):
                a = -math.pi / 2 + math.pi * j / 10
                pts.append((xb + sg * r * math.cos(a), y - r - r * math.sin(a)))
    n = max(2, int(len(pts) * clamp01(prog)))
    P_ = pts[:n]
    d.line(P_, fill=MILK_D, width=int(thick + 8), joint='curve')
    d.line(P_, fill=col, width=int(thick), joint='curve')
    d.line([(x, y - thick * 0.25) for x, y in P_], fill=lt(col, 0.35), width=5, joint='curve')
    if prog < 1:
        tx, ty = P_[-1]
        top = cy - folds * h - 300
        feed = [(tx + 8 * math.sin(t * 9 + u * 5) * (1 - u), ty + (top - ty) * u) for u in [k / 10 for k in range(11)]]
        d.line(feed, fill=MILK_D, width=int(thick * 0.55) + 6)
        d.line(feed, fill=col, width=int(thick * 0.55))
    return P_[-1]


# ================================================================ factory props
def mold_tray(w=760, fill=0.0, over=0.0, cav=(4, 2)):
    """metal mould tray in 3/4 view. fill 0..1 cavities filled; over 0..1 chocolate spilling over the front edge."""
    key = ('mold', w, round(fill, 2), round(over, 2), cav)

    def mk():
        h = w * 0.62
        im, d = _ssi(w + 40, h + w * 0.5)
        s = SSF
        sk = w * 0.18
        tl, tr = ((20 + sk) * s, 20 * s), ((20 + w) * s, 20 * s)
        br, bl = ((20 + w - sk) * s, (20 + h * 0.62) * s), (20 * s, (20 + h * 0.62) * s)
        th = w * 0.07 * s
        # front + side faces
        d.polygon([bl, br, (br[0], br[1] + th), (bl[0], bl[1] + th)], fill=(130, 136, 148, 255))
        d.polygon([br, tr, (tr[0], tr[1] + th), (br[0], br[1] + th)], fill=(110, 116, 128, 255))
        d.polygon([tl, tr, br, bl], fill=(190, 196, 206, 255), outline=(110, 116, 128, 255))
        d.line([tl, tr], fill=(235, 240, 246, 255), width=int(4 * s))
        nx, ny = cav
        for j in range(ny):
            for i in range(nx):
                # cavity corners on the top parallelogram
                def P2(u, v):
                    x0 = tl[0] + (tr[0] - tl[0]) * u
                    x1 = bl[0] + (br[0] - bl[0]) * u
                    y0 = tl[1] + (bl[1] - tl[1]) * v
                    return (x0 + (x1 - x0) * v, y0)
                u0, u1 = (i + 0.14) / nx, (i + 0.86) / nx
                v0, v1 = (j + 0.18) / ny, (j + 0.82) / ny
                q = [P2(u0, v0), P2(u1, v0), P2(u1, v1), P2(u0, v1)]
                d.polygon(q, fill=(90, 94, 104, 255))
                if fill > 0:
                    f = min(1.0, fill)
                    qq = [P2(u0, v0 + (v1 - v0) * (1 - f) * 0.2), P2(u1, v0 + (v1 - v0) * (1 - f) * 0.2), P2(u1, v1), P2(u0, v1)]
                    d.polygon(qq, fill=MILK + (255,))
                    d.line([qq[0], qq[1]], fill=MILK_L + (255,), width=int(4 * s))
        if over > 0:
            # glossy sheet over the top + tongue spilling over the front edge
            a = min(1.0, over * 1.5)
            mid = (bl[0] + br[0]) / 2
            sp = [(bl[0] + w * 0.12 * s, bl[1]), (br[0] - w * 0.08 * s, br[1])]
            drop = w * 0.42 * over * s
            # glossy pool on top, a band over the front edge, then drips of different lengths
            d.polygon([(sp[0][0] + 20 * s, sp[0][1] - h * 0.3 * s * a), (sp[1][0] + 10 * s, sp[1][1] - h * 0.34 * s * a),
                       (sp[1][0], sp[1][1] + th * 0.6), (sp[0][0], sp[0][1] + th * 0.6)], fill=MILK + (255,))
            rng = np.random.default_rng(7)
            for k in range(11):
                x = sp[0][0] + (sp[1][0] - sp[0][0]) * (k + 0.5) / 11 + rng.uniform(-8, 8) * s
                ww = rng.uniform(16, 34) * s
                L = drop * rng.uniform(0.25, 1.0)
                d.rounded_rectangle([x - ww / 2, sp[0][1], x + ww / 2, sp[0][1] + th * 0.6 + L], int(ww / 2), fill=MILK + (255,))
                d.ellipse([x - ww * 0.75, sp[0][1] + th * 0.6 + L - ww * 0.9, x + ww * 0.75, sp[0][1] + th * 0.6 + L + ww * 0.5], fill=MILK + (255,))
                d.line([(x - ww * 0.2, sp[0][1] + th * 0.5), (x - ww * 0.2, sp[0][1] + th * 0.6 + L * 0.8)], fill=MILK_L + (255,), width=int(3 * s))
            d.line([(sp[0][0] + 40 * s, sp[0][1] - h * 0.22 * s * a), (sp[1][0] - 40 * s, sp[1][1] - h * 0.26 * s * a)],
                   fill=MILK_L + (255,), width=int(6 * s))
        return _dn(im)
    return cache(key, mk)


def jug_sp(w=260, col=(240, 236, 226)):
    key = ('jug', w)

    def mk():
        im, d = _ssi(w * 1.4, w * 1.3)
        s = SSF
        d.polygon([(w * 0.2 * s, w * 0.15 * s), (w * 1.0 * s, w * 0.15 * s), (w * 1.1 * s, w * 1.2 * s), (w * 0.1 * s, w * 1.2 * s)],
                  fill=col + (255,), outline=(150, 146, 140, 255))
        d.polygon([(w * 0.2 * s, w * 0.15 * s), (0, w * 0.02 * s), (w * 0.3 * s, w * 0.3 * s)], fill=col + (255,), outline=(150, 146, 140, 255))
        d.arc([w * 0.95 * s, w * 0.3 * s, w * 1.35 * s, w * 0.9 * s], 270, 90, fill=(150, 146, 140, 255), width=int(w * 0.07 * s))
        d.rectangle([w * 0.18 * s, w * 0.15 * s, w * 1.02 * s, w * 0.24 * s], fill=(70, 100, 160, 255))
        d.rectangle([w * 0.12 * s, w * 1.08 * s, w * 1.08 * s, w * 1.16 * s], fill=(70, 100, 160, 255))
        return _dn(im)
    return cache(key, mk)


def pour_stream(img, x0, y0, x1, y1, t, w=22, col=MILK):
    d = ImageDraw.Draw(img)
    pts = []
    for k in range(13):
        u = k / 12
        pts.append((x0 + (x1 - x0) * u * u + 6 * math.sin(t * 12 + u * 6), y0 + (y1 - y0) * u))
    d.line(pts, fill=MILK_D, width=w + 6)
    d.line(pts, fill=col, width=w)
    d.line([(p[0] - w * 0.25, p[1]) for p in pts], fill=lt(col, 0.3), width=max(2, w // 5))


def thin_streams(img, xs, y0, y1, t, w=9, seed=1):
    """several thin wiggly streams of chocolate falling from y0 to y1."""
    d = ImageDraw.Draw(img)
    for i, x in enumerate(xs):
        pts = []
        for k in range(16):
            u = k / 15
            pts.append((x + 10 * math.sin(t * 7 + u * 9 + i * 1.7) * u, y0 + (y1 - y0) * u))
        d.line(pts, fill=MILK_D, width=w + 4)
        d.line(pts, fill=MILK, width=w)
        d.line([(p[0] - 2, p[1]) for p in pts], fill=MILK_L, width=max(2, w // 4))


def fold_pile(img, cx, base, w, n, t=0.0, seed=2):
    """little heap of folded ripples (the first accidental Flake)."""
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    for k in range(int(n)):
        y = base - k * 15
        ww = w * (1 - k / max(1, n) * 0.55)
        x0 = cx - ww / 2 + rng.uniform(-10, 10)
        pts = []
        for j in range(25):
            x = x0 + ww * j / 24
            pts.append((x, y + 7 * math.sin(j * 1.3 + k)))
        c = MILK if k % 2 == 0 else MILK_L
        d.line(pts, fill=MILK_D, width=20)
        d.line(pts, fill=c, width=14)
        d.line([(p[0], p[1] - 4) for p in pts], fill=lt(c, 0.35), width=3)


def cocoa_sack(w=260, col=(200, 170, 120)):
    key = ('sack', w, col)

    def mk():
        im, d = _ssi(w, w * 1.15)
        s = SSF
        d.rounded_rectangle([w * 0.05 * s, w * 0.15 * s, w * 0.95 * s, w * 1.12 * s], int(w * 0.18 * s), fill=col + (255,),
                            outline=dk(col, 0.7) + (255,), width=int(4 * s))
        d.polygon([(w * 0.25 * s, w * 0.2 * s), (w * 0.5 * s, 0), (w * 0.75 * s, w * 0.2 * s)], fill=dk(col, 0.9) + (255,))
        d.line([(w * 0.3 * s, w * 0.22 * s), (w * 0.7 * s, w * 0.22 * s)], fill=(120, 90, 60, 255), width=int(6 * s))
        for k in range(6):
            y = w * (0.4 + 0.11 * k) * s
            d.line([(w * 0.12 * s, y), (w * 0.88 * s, y + 6 * s)], fill=dk(col, 0.85) + (255,), width=int(2 * s))
        # cocoa bean drawing (no text)
        d.ellipse([w * 0.36 * s, w * 0.5 * s, w * 0.64 * s, w * 0.86 * s], fill=(110, 62, 34, 255))
        d.line([(w * 0.5 * s, w * 0.52 * s), (w * 0.5 * s, w * 0.84 * s)], fill=(160, 100, 60, 255), width=int(4 * s))
        return _dn(im)
    return cache(key, mk)


# ================================================================ other props
def old_bar(w=560):
    """old, chalky grey-bloomed chocolate bar with cracks + a cobweb (the 'wrong guess')."""
    key = ('oldbar', w)

    def mk():
        h = w * 0.42
        im, d = _ssi(w + 40, h + 80)
        s = SSF
        d.rounded_rectangle([20 * s, 40 * s, (20 + w) * s, (40 + h) * s], int(20 * s), fill=(130, 98, 76, 255), outline=(80, 58, 42, 255), width=int(5 * s))
        rng = np.random.default_rng(4)
        for k in range(4):
            for j in range(2):
                x0 = 20 + 18 + k * (w - 36) / 4
                y0 = 40 + 16 + j * (h - 32) / 2
                d.rounded_rectangle([(x0 + 6) * s, (y0 + 6) * s, (x0 + (w - 36) / 4 - 6) * s, (y0 + (h - 32) / 2 - 6) * s], int(10 * s),
                                    fill=(146, 112, 88, 255), outline=(96, 70, 52, 255), width=int(3 * s))
        for k in range(160):
            x, y = rng.uniform(30, w + 10), rng.uniform(50, h + 30)
            r = rng.uniform(4, 14)
            d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=(200, 190, 180, int(rng.uniform(60, 140))))
        for k in range(5):
            x = rng.uniform(60, w - 40)
            pts = [(x * s, 44 * s)]
            y = 44
            while y < h + 36:
                y += rng.uniform(16, 30)
                x += rng.uniform(-18, 18)
                pts.append((x * s, min(h + 36, y) * s))
            d.line(pts, fill=(60, 40, 28, 255), width=int(4 * s))
        # cobweb in the top-left corner
        cx, cy = 20 * s, 40 * s
        for k in range(6):
            a = math.radians(5 + k * 16)
            d.line([(cx, cy), (cx + math.cos(a) * 200 * s, cy + math.sin(a) * 200 * s)], fill=(250, 250, 250, 220), width=int(2 * s))
        for r in (50, 95, 140, 185):
            pts = [(cx + math.cos(math.radians(5 + k * 16)) * r * s, cy + math.sin(math.radians(5 + k * 16)) * r * s) for k in range(6)]
            d.line(pts, fill=(250, 250, 250, 200), width=int(2 * s))
        return _dn(im)
    return cache(key, mk)


def milk_bottle(w=200):
    key = ('milkb', w)

    def mk():
        im, d = _ssi(w, w * 2.3)
        s = SSF
        d.rounded_rectangle([w * 0.08 * s, w * 0.75 * s, w * 0.92 * s, w * 2.25 * s], int(w * 0.2 * s), fill=(250, 250, 252, 255),
                            outline=(170, 180, 195, 255), width=int(4 * s))
        d.polygon([(w * 0.3 * s, w * 0.2 * s), (w * 0.7 * s, w * 0.2 * s), (w * 0.92 * s, w * 0.85 * s), (w * 0.08 * s, w * 0.85 * s)],
                  fill=(250, 250, 252, 255), outline=(170, 180, 195, 255))
        d.rectangle([w * 0.28 * s, w * 0.08 * s, w * 0.72 * s, w * 0.24 * s], fill=(80, 150, 230, 255))
        d.rounded_rectangle([w * 0.2 * s, w * 1.2 * s, w * 0.8 * s, w * 1.7 * s], int(w * 0.08 * s), fill=(80, 150, 230, 255))
        d.ellipse([w * 0.38 * s, w * 1.32 * s, w * 0.62 * s, w * 1.58 * s], fill=(255, 255, 255, 255))
        d.line([(w * 0.22 * s, w * 0.95 * s), (w * 0.22 * s, w * 2.0 * s)], fill=(255, 255, 255, 255), width=int(8 * s))
        return _dn(im)
    return cache(key, mk)


def soft_cone(w=300, flake=True, flake2=False, lick=0.0):
    """soft-serve cone with a Flake stuck in (a '99')."""
    key = ('cone', w, flake, flake2, round(lick, 2))

    def mk():
        im, d = _ssi(w * 1.4, w * 2.4)
        s = SSF
        cx = w * 0.7 * s
        top = w * 1.05 * s
        # cone
        d.polygon([(cx - w * 0.42 * s, top), (cx + w * 0.42 * s, top), (cx, w * 2.35 * s)], fill=(222, 166, 90, 255),
                  outline=(160, 110, 50, 255))
        for k in range(-6, 7):
            d.line([(cx + k * w * 0.1 * s, top), (cx + (k * w * 0.1 + w * 0.5) * s * 0.6, top + w * 0.9 * s)], fill=(180, 125, 60, 255), width=int(3 * s))
            d.line([(cx + k * w * 0.1 * s, top), (cx + (k * w * 0.1 - w * 0.5) * s * 0.6, top + w * 0.9 * s)], fill=(180, 125, 60, 255), width=int(3 * s))
        mm = _mask_poly(im.size, [(cx - w * 0.42 * s, top), (cx + w * 0.42 * s, top), (cx, w * 2.35 * s)])
        clean = Image.new('RGBA', im.size, (0, 0, 0, 0))
        clean.paste(im, (0, 0), mm)
        im = clean
        d = ImageDraw.Draw(im)
        # flake behind the swirl (stuck in at an angle)
        if flake:
            fb = flake_bar(int(w * 1.05), int(w * 0.2), 0.0, 9)
            fb = fb.resize((fb.width * SSF, fb.height * SSF), Image.BICUBIC).rotate(62, expand=True, resample=Image.BICUBIC)
            im.alpha_composite(fb, (int(cx - w * 0.05 * s), int(top - w * 1.15 * s)))
        if flake2:
            fb = flake_bar(int(w * 1.0), int(w * 0.2), 0.0, 13)
            fb = fb.resize((fb.width * SSF, fb.height * SSF), Image.BICUBIC).rotate(112, expand=True, resample=Image.BICUBIC)
            im.alpha_composite(fb, (int(cx - w * 0.62 * s), int(top - w * 1.12 * s)))
        d = ImageDraw.Draw(im)
        # soft serve swirl (3 tiers + tip)
        tiers = [(w * 0.5, 0.0), (w * 0.4, w * 0.24), (w * 0.3, w * 0.45), (w * 0.17, w * 0.62)]
        for k, (rw, dy) in enumerate(tiers):
            y = top - dy * s
            d.ellipse([cx - rw * s, y - w * 0.2 * s, cx + rw * s, y + w * 0.08 * s], fill=(255, 252, 240, 255), outline=(220, 210, 190, 255),
                      width=int(3 * s))
            d.arc([cx - rw * 0.8 * s, y - w * 0.16 * s, cx + rw * 0.6 * s, y + w * 0.02 * s], 200, 330, fill=(230, 222, 204, 255), width=int(4 * s))
        d.polygon([(cx - w * 0.08 * s, top - w * 0.7 * s), (cx + w * 0.06 * s, top - w * 0.92 * s), (cx + w * 0.1 * s, top - w * 0.7 * s)],
                  fill=(255, 252, 240, 255))
        return _dn(im)
    return cache(key, mk)


def ice_van(w=900, t=0.0):
    """generic seaside ice cream van (no brand), with '99' price card on the window."""
    key = ('van', w)

    def mk():
        h = w * 0.62
        im, d = _ssi(w + 40, h + 120)
        s = SSF
        body = (250, 248, 244)
        d.rounded_rectangle([20 * s, 70 * s, (20 + w) * s, (70 + h * 0.82) * s], int(40 * s), fill=body + (255,), outline=(150, 150, 160, 255), width=int(5 * s))
        # cab
        d.rounded_rectangle([(20 + w * 0.72) * s, (70 + h * 0.18) * s, (20 + w) * s, (70 + h * 0.82) * s], int(36 * s), fill=(240, 130, 170, 255))
        d.rounded_rectangle([(20 + w * 0.76) * s, (70 + h * 0.24) * s, (20 + w * 0.96) * s, (70 + h * 0.46) * s], int(16 * s), fill=(170, 220, 245, 255))
        # pink + mint stripes
        d.rectangle([20 * s, (70 + h * 0.6) * s, (20 + w * 0.72) * s, (70 + h * 0.68) * s], fill=(240, 130, 170, 255))
        d.rectangle([20 * s, (70 + h * 0.68) * s, (20 + w * 0.72) * s, (70 + h * 0.74) * s], fill=(130, 210, 190, 255))
        # serving window + awning
        d.rounded_rectangle([60 * s, (70 + h * 0.12) * s, (20 + w * 0.66) * s, (70 + h * 0.52) * s], int(14 * s), fill=(90, 70, 80, 255))
        for k in range(8):
            x0 = 50 + k * (w * 0.64) / 8
            c = (240, 130, 170) if k % 2 == 0 else (255, 255, 255)
            d.polygon([(x0 * s, (70 + h * 0.06) * s), ((x0 + w * 0.08) * s, (70 + h * 0.06) * s), ((x0 + w * 0.08 + 8) * s, (70 + h * 0.16) * s),
                       ((x0 + 8) * s, (70 + h * 0.16) * s)], fill=c + (255,))
            d.ellipse([(x0 + 8) * s, (70 + h * 0.13) * s, (x0 + w * 0.08 + 8) * s, (70 + h * 0.19) * s], fill=c + (255,))
        # price card "99"
        d.rounded_rectangle([(20 + w * 0.48) * s, (70 + h * 0.22) * s, (20 + w * 0.64) * s, (70 + h * 0.46) * s], int(10 * s),
                            fill=(255, 230, 80, 255), outline=(200, 60, 60, 255), width=int(4 * s))
        ftext(d, ((20 + w * 0.56) * s, (70 + h * 0.34) * s), '99', int(w * 0.085 * s), (200, 40, 50))
        # big cone on the roof
        cx = (20 + w * 0.34) * s
        d.polygon([(cx - w * 0.05 * s, 72 * s), (cx + w * 0.05 * s, 72 * s), (cx, (72 - h * 0.0) * s - 0)], fill=(222, 166, 90, 255))
        d.polygon([(cx - w * 0.06 * s, 70 * s), (cx + w * 0.06 * s, 70 * s), (cx, -0 * s + 70 * s - w * 0.0)], fill=(222, 166, 90, 255))
        d.polygon([(cx - w * 0.055 * s, 20 * s), (cx + w * 0.055 * s, 20 * s), (cx, 72 * s)], fill=(222, 166, 90, 255), outline=(160, 110, 50, 255))
        d.ellipse([cx - w * 0.07 * s, -10 * s + 0, cx + w * 0.07 * s, 34 * s], fill=(255, 210, 225, 255), outline=(220, 150, 180, 255), width=int(3 * s))
        # wheels
        for x in (w * 0.2, w * 0.82):
            d.ellipse([(20 + x - h * 0.17) * s, (70 + h * 0.66) * s, (20 + x + h * 0.17) * s, (70 + h * 1.0) * s], fill=(40, 40, 46, 255))
            d.ellipse([(20 + x - h * 0.08) * s, (70 + h * 0.75) * s, (20 + x + h * 0.08) * s, (70 + h * 0.91) * s], fill=(200, 200, 210, 255))
        return _dn(im)
    return cache(key, mk)


def sign99(w=520, tilt=0.0):
    key = ('s99', w)

    def mk():
        im, d = _ssi(w, w * 0.8)
        s = SSF
        d.rounded_rectangle([10 * s, 10 * s, (w - 10) * s, (w * 0.8 - 10) * s], int(30 * s), fill=(255, 230, 80, 255), outline=(200, 50, 60, 255),
                            width=int(12 * s))
        ftext(d, (w * 0.5 * s, w * 0.4 * s), '99', int(w * 0.42 * s), (200, 40, 50), stroke=int(6 * s), stroke_fill=(255, 255, 255))
        return _dn(im)
    return cache(key, mk)


def tv60(w=560):
    """wooden 1960s TV cabinet; screen rect returned via tv60_screen."""
    key = ('tv60', w)

    def mk():
        h = w * 0.95
        im, d = _ssi(w, h + w * 0.2)
        s = SSF
        d.rounded_rectangle([0, 0, w * s, h * s], int(40 * s), fill=(150, 96, 56, 255), outline=(96, 60, 34, 255), width=int(8 * s))
        for k in range(6):
            d.line([(14 * s, (60 + k * h * 0.15) * s), ((w - 14) * s, (66 + k * h * 0.15) * s)], fill=(132, 84, 48, 255), width=int(3 * s))
        x0, y0, x1, y1 = tv60_screen(w)
        d.rounded_rectangle([(x0 - 16) * s, (y0 - 16) * s, (x1 + 16) * s, (y1 + 16) * s], int(46 * s), fill=(60, 56, 52, 255))
        d.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], int(40 * s), fill=(40, 44, 48, 255))
        for k in range(2):
            cx = (w * 0.86) * s
            cy = (h * (0.3 + 0.22 * k)) * s
            d.ellipse([cx - 26 * s, cy - 26 * s, cx + 26 * s, cy + 26 * s], fill=(220, 200, 150, 255), outline=(120, 90, 50, 255), width=int(4 * s))
        for k in range(5):
            y = (h * 0.66 + k * 16) * s
            d.line([(w * 0.79 * s, y), (w * 0.93 * s, y)], fill=(96, 60, 34, 255), width=int(5 * s))
        for x in (w * 0.12, w * 0.88):
            d.polygon([(x * s - 14 * s, h * s), (x * s + 14 * s, h * s), (x * s + 26 * s, (h + w * 0.2) * s), (x * s + 8 * s, (h + w * 0.2) * s)],
                      fill=(96, 60, 34, 255))
        # antenna
        return _dn(im)
    return cache(key, mk)


def tv60_screen(w):
    h = w * 0.95
    return (w * 0.08, h * 0.1, w * 0.72, h * 0.86)


def lightbulb(img, cx, cy, r, t, t0):
    if t < t0:
        return
    from dh_scenes import pop_u
    u = pop_u(t, t0)
    R = r * u
    ov = Ov(img, cx - R * 2.2, cy - R * 2.2, cx + R * 2.2, cy + R * 2.2)
    ov.d.ellipse(ov.b([cx - R * 1.9, cy - R * 1.9, cx + R * 1.9, cy + R * 1.9]), fill=(255, 240, 150, 110))
    ov.commit(blur=R * 0.4)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 236, 110), outline=(200, 160, 40), width=6)
    d.rectangle([cx - R * 0.45, cy + R * 0.8, cx + R * 0.45, cy + R * 1.4], fill=(170, 176, 190), outline=(110, 116, 130), width=4)
    for k in range(8):
        a = k * math.pi / 4 + 0.2
        d.line([(cx + math.cos(a) * R * 1.3, cy + math.sin(a) * R * 1.3), (cx + math.cos(a) * R * 1.7, cy + math.sin(a) * R * 1.7)],
               fill=(255, 220, 60), width=10)


def seagull(img, x, y, s, t, ph=0.0):
    d = ImageDraw.Draw(img)
    f = math.sin(t * 9 + ph) * 0.5
    d.line([(x - 50 * s, y - 20 * s * f), (x - 18 * s, y - 6 * s), (x, y)], fill=(60, 60, 70), width=max(3, int(7 * s)))
    d.line([(x + 50 * s, y - 20 * s * f), (x + 18 * s, y - 6 * s), (x, y)], fill=(60, 60, 70), width=max(3, int(7 * s)))


def rays(img, cx, cy, t, c1=(255, 214, 90), n=18, R=1600, a=0.33):
    ov = Ov(img, 0, 0, PW, PH)
    for k in range(n):
        a0 = t * 0.3 + k * 2 * math.pi / n
        ov.d.polygon([(cx, cy), (cx + math.cos(a0) * R, cy + math.sin(a0) * R), (cx + math.cos(a0 + 0.13) * R, cy + math.sin(a0 + 0.13) * R)],
                     fill=c1 + (int(255 * a),))
    ov.commit(blur=4)


def sepia(img, k=1.0):
    """warm old-photo tint applied in place (RGB or RGBA image)."""
    arr = np.asarray(img.convert('RGB'), np.float32)
    g = arr.mean(-1, keepdims=True)
    sep = np.concatenate([g * 1.08 + 18, g * 0.92 + 8, g * 0.72], -1)
    out = arr * (1 - k) + sep * k
    im2 = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    if img.mode == 'RGBA':
        im2 = im2.convert('RGBA')
    img.paste(im2)


# ================================================================ settings (plates 1296 x 2304)
def bedroom_plate():
    """modern teen bedroom: mint + blush walls, fairy lights, posters, window at dusk, bed, desk lamp, plants, rug."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#a7dcd0'), (0.55, '#c5ebe1'), (1, '#86c2b4')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        # blush lower wall + chair rail
        d.rectangle([0, 1050, PW, 1560], fill=(246, 196, 196))
        d.rectangle([0, 1040, PW, 1064], fill=(250, 240, 236))
        for x in range(0, PW, 64):
            d.line([(x, 1070), (x, 1560)], fill=(236, 180, 182), width=4)
        # window at dusk with curtains
        d.rectangle([700, 250, 1180, 900], fill=(252, 248, 244))
        sky = vgrad(440, 610, [(0, '#5b6fd6'), (0.55, '#f39aa8'), (1, '#ffd08a')])
        im.paste(to_img(sky), (720, 270))
        d.rectangle([720, 760, 1160, 880], fill=(90, 110, 140))
        rng = np.random.default_rng(8)
        for k in range(8):
            bx = 720 + k * 56
            bh = rng.uniform(80, 220)
            d.rectangle([bx, 880 - bh, bx + 48, 880], fill=(70, 86, 120))
            for yy in range(int(880 - bh + 14), 870, 28):
                if rng.random() < 0.55:
                    d.rectangle([bx + 10, yy, bx + 20, yy + 12], fill=(255, 226, 140))
        d.ellipse([1040, 330, 1100, 390], fill=(255, 250, 230))
        d.line([(940, 270), (940, 880)], fill=(252, 248, 244), width=14)
        d.line([(720, 560), (1160, 560)], fill=(252, 248, 244), width=14)
        for x0, x1 in ((630, 730), (1150, 1250)):
            d.rectangle([x0, 220, x1, 1000], fill=(250, 250, 250))
            for xx in range(x0 + 14, x1, 22):
                d.line([(xx, 220), (xx, 1000)], fill=(225, 225, 232), width=5)
        d.rectangle([600, 200, 1290, 226], fill=(200, 160, 120))
        # posters + polaroids
        d.rectangle([80, 260, 360, 640], fill=(255, 214, 90), outline=(255, 255, 255), width=12)
        d.ellipse([130, 300, 310, 480], fill=(250, 120, 150))
        d.polygon([(110, 610), (220, 420), (340, 610)], fill=(90, 120, 200))
        d.rectangle([400, 330, 590, 560], fill=(120, 110, 210), outline=(255, 255, 255), width=10)
        for k in range(5):
            d.line([(420, 370 + k * 40), (570, 370 + k * 40)], fill=(255, 255, 255), width=8)
        for k, (x, y, r) in enumerate(((120, 720, -6), (260, 740, 5), (400, 700, -3))):
            pol = Image.new('RGBA', (120, 140), (255, 255, 255, 255))
            ImageDraw.Draw(pol).rectangle([10, 10, 110, 100], fill=[(250, 170, 120), (130, 200, 240), (180, 230, 150)][k])
            put(im, pol, x + 60, y + 70, 1.0, r)
        # fairy lights
        for k in range(21):
            x = 20 + k * 64
            d.line([(x, 150 + 34 * math.sin(k * 0.7)), (x + 64, 150 + 34 * math.sin((k + 1) * 0.7))], fill=(60, 80, 80), width=3)
        # shelf with plants + books
        d.rectangle([60, 900, 560, 928], fill=(200, 150, 110))
        for k in range(7):
            c = [(240, 110, 120), (90, 160, 230), (250, 200, 80), (150, 120, 210)][k % 4]
            d.rectangle([80 + k * 36, 770 + (k % 3) * 18, 110 + k * 36, 900], fill=c, outline=dk(c, 0.7))
        d.rectangle([380, 820, 470, 900], fill=(250, 250, 246), outline=(200, 200, 200), width=3)
        for k in range(7):
            a = -math.pi / 2 + (k - 3) * 0.38
            d.ellipse([425 + math.cos(a) * 60 - 30, 800 + math.sin(a) * 60 - 16, 425 + math.cos(a) * 60 + 30, 800 + math.sin(a) * 60 + 16],
                      fill=(90, 170, 100))
        # floor
        wood_floor(d, 1560, (196, 150, 112))
        d.ellipse([-160, 1950, PW + 160, 2460], fill=(250, 210, 220))
        d.ellipse([-80, 2000, PW + 80, 2410], fill=(255, 228, 234))
        # bed along the left
        d.rounded_rectangle([-80, 1240, 560, 1700], 50, fill=(240, 240, 248))
        d.rounded_rectangle([-80, 1380, 600, 1760], 40, fill=(120, 140, 220))
        for k in range(6):
            d.line([(-80, 1430 + k * 50), (600, 1430 + k * 50)], fill=(140, 160, 235), width=8)
        d.rounded_rectangle([20, 1270, 280, 1420], 50, fill=(255, 255, 255))
        d.rounded_rectangle([300, 1290, 520, 1420], 50, fill=(250, 190, 200))
        # desk + lamp on the right
        d.rectangle([860, 1300, 1290, 1340], fill=(250, 246, 240))
        d.rectangle([880, 1340, 910, 1640], fill=(230, 226, 220))
        d.rectangle([1240, 1340, 1270, 1640], fill=(230, 226, 220))
        d.line([(1180, 1300), (1150, 1120), (1060, 1060)], fill=(250, 140, 160), width=14)
        d.polygon([(1010, 1080), (1100, 1020), (1120, 1090)], fill=(250, 140, 160))
        d.rounded_rectangle([900, 1210, 1040, 1300], 10, fill=(70, 74, 90))
        d.rectangle([910, 1220, 1030, 1286], fill=(120, 200, 240))
        im = finish_plate(im, 0.38, 31).convert('RGBA')
        shade_rect(im, 0, 1560, PW, 1700, (0, 0, 0), 0.28, 0.0)
        ov = Ov(im, 0, 0, PW, 300)
        for k in range(22):
            x = 20 + k * 64
            y = 150 + 34 * math.sin(k * 0.7)
            c = [(255, 220, 120), (255, 160, 190), (160, 230, 255)][k % 3]
            ov.d.ellipse(ov.b([x - 28, y - 18, x + 28, y + 40]), fill=c + (90,))
        ov.commit(blur=10)
        dd = ImageDraw.Draw(im)
        for k in range(22):
            x = 20 + k * 64
            y = 150 + 34 * math.sin(k * 0.7)
            c = [(255, 220, 120), (255, 160, 190), (160, 230, 255)][k % 3]
            dd.ellipse([x - 9, y + 4, x + 9, y + 26], fill=c)
        soft_light(im, 1060, 1140, 300, (255, 236, 190), 0.3)
        soft_light(im, 940, 560, 420, (255, 190, 170), 0.16)
        return im
    return cache('FL_bedroom', mk)


def pantry_plate():
    """dusty old pantry: plank walls, sagging shelves with jars and tins, cobwebs, one dim bulb."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#8c7258'), (0.5, '#a88a6c'), (1, '#6e573f')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        for x in range(0, PW, 108):
            d.line([(x, 0), (x, PH)], fill=(52, 40, 32), width=6)
            for y in (300, 900, 1500, 2000):
                d.ellipse([x + 40, y, x + 52, y + 12], fill=(40, 30, 24))
        rng = np.random.default_rng(5)
        for y in (520, 1000, 1480):
            d.polygon([(0, y), (PW, y + 14), (PW, y + 44), (0, y + 30)], fill=(120, 90, 64))
            x = 40
            while x < PW - 100:
                kind = rng.integers(0, 3)
                if kind == 0:
                    h = rng.uniform(140, 220)
                    d.rounded_rectangle([x, y - h, x + 110, y], 20, fill=(170, 190, 170), outline=(110, 130, 110), width=4)
                    d.rectangle([x + 10, y - h - 20, x + 100, y - h + 10], fill=(140, 120, 90))
                    d.rectangle([x + 20, y - h * 0.6, x + 90, y - h * 0.3], fill=(230, 220, 190))
                elif kind == 1:
                    h = rng.uniform(120, 180)
                    c = [(160, 70, 60), (70, 100, 140), (180, 150, 70)][int(rng.integers(0, 3))]
                    d.rectangle([x, y - h, x + 100, y], fill=c, outline=dk(c, 0.6), width=4)
                    d.ellipse([x, y - h - 14, x + 100, y - h + 14], fill=lt(c, 0.2))
                else:
                    d.rectangle([x, y - 90, x + 150, y], fill=(190, 160, 110), outline=(130, 100, 60), width=4)
                x += rng.uniform(140, 210)
        # cobwebs in corners
        for (cx, cy, sx, sy) in ((0, 0, 1, 1), (PW, 0, -1, 1), (0, 1000, 1, 1)):
            for k in range(7):
                a = math.radians(4 + k * 13)
                d.line([(cx, cy), (cx + sx * math.cos(a) * 320, cy + sy * math.sin(a) * 320)], fill=(220, 220, 220), width=3)
            for r in (80, 150, 220, 290):
                pts = [(cx + sx * math.cos(math.radians(4 + k * 13)) * r, cy + sy * math.sin(math.radians(4 + k * 13)) * r) for k in range(7)]
                d.line(pts, fill=(210, 210, 210), width=3)
        d.line([(648, 0), (648, 180)], fill=(30, 26, 24), width=6)
        d.ellipse([618, 170, 678, 240], fill=(255, 230, 150))
        d.rectangle([0, 1900, PW, PH], fill=(70, 52, 40))
        im = finish_plate(im, 0.42, 41).convert('RGBA')
        soft_light(im, 648, 700, 800, (255, 226, 170), 0.3)
        # dust motes
        ov = Ov(im, 0, 0, PW, PH)
        for k in range(80):
            x, y = rng.uniform(0, PW), rng.uniform(0, PH)
            r = rng.uniform(2, 6)
            ov.d.ellipse(ov.b([x - r, y - r, x + r, y + r]), fill=(255, 240, 210, 70))
        ov.commit()
        return im
    return cache('FL_pantry', mk)


def desk_plate():
    """close desk setup for the 'science' shot: pegboard wall, notes, desk top with lamp light, grid mat."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#f6e7d8'), (0.5, '#fbefe4'), (1, '#e6d2bf')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        # pegboard
        d.rectangle([60, 120, PW - 60, 1060], fill=(232, 210, 180), outline=(200, 176, 146), width=8)
        for y in range(160, 1040, 44):
            for x in range(100, PW - 80, 44):
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(196, 170, 140))
        # sticky notes, ruler, scissors shapes, chart
        rng = np.random.default_rng(3)
        for k in range(7):
            x, y = rng.uniform(120, PW - 260), rng.uniform(180, 900)
            c = [(255, 236, 120), (250, 170, 190), (160, 220, 250), (180, 240, 170)][k % 4]
            note = Image.new('RGBA', (150, 150), c + (255,))
            nd = ImageDraw.Draw(note)
            for j in range(3):
                nd.line([(18, 40 + j * 30), (130, 40 + j * 30)], fill=dk(c, 0.7), width=5)
            put(im, note, x + 75, y + 75, 1.0, rng.uniform(-8, 8))
        d.rounded_rectangle([780, 200, 1180, 520], 14, fill=(255, 255, 255), outline=(180, 180, 190), width=6)
        for k, hgt in enumerate((90, 160, 120, 220, 260)):
            d.rectangle([820 + k * 70, 480 - hgt, 870 + k * 70, 480], fill=[(240, 120, 140), (120, 170, 240), (250, 200, 80)][k % 3])
        # desk
        d.rectangle([0, 1100, PW, PH], fill=(214, 172, 130))
        for y in range(1120, PH, 60):
            d.line([(0, y), (PW, y + rng.uniform(-6, 6))], fill=(196, 152, 110), width=3)
        # green cutting mat
        d.rounded_rectangle([80, 1300, PW - 80, 2200], 30, fill=(70, 150, 120), outline=(50, 120, 96), width=6)
        for x in range(120, PW - 100, 60):
            d.line([(x, 1320), (x, 2180)], fill=(96, 176, 146), width=2)
        for y in range(1340, 2180, 60):
            d.line([(100, y), (PW - 100, y)], fill=(96, 176, 146), width=2)
        im = finish_plate(im, 0.42, 43).convert('RGBA')
        shade_rect(im, 0, 1100, PW, 1260, (0, 0, 0), 0.25, 0.0)
        soft_light(im, 648, 1500, 700, (255, 244, 210), 0.25)
        return im
    return cache('FL_desk', mk)


def factory_ext_plate():
    """1920 English chocolate works: red-brick blocks, tall chimneys, lawn, trees, path, bunting, blue sky."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#7fb8ec'), (0.45, '#cfe6f7'), (0.46, '#9bc46c'), (1, '#6d9c46')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        # clouds
        for (x, y, s) in ((200, 200, 1.0), (900, 320, 1.3), (520, 120, 0.8)):
            for k in range(5):
                d.ellipse([x + (k - 2) * 70 * s - 70 * s, y - 50 * s + abs(k - 2) * 12 * s, x + (k - 2) * 70 * s + 70 * s, y + 50 * s], fill=(255, 255, 255))
        # chimneys
        for x, h in ((260, 760), (1040, 700)):
            d.rectangle([x - 40, 1040 - h, x + 40, 1040], fill=(150, 70, 56))
            d.rectangle([x - 50, 1040 - h - 30, x + 50, 1040 - h], fill=(120, 56, 46))
            for y in range(1040 - h, 1040, 30):
                d.line([(x - 40, y), (x + 40, y)], fill=(128, 60, 48), width=2)
        # main brick block
        d.rectangle([60, 640, PW - 60, 1060], fill=(176, 84, 64))
        for y in range(640, 1060, 22):
            off = 0 if (y // 22) % 2 == 0 else 30
            for x in range(60 - 30 + off, PW - 60, 60):
                d.rectangle([max(60, x), y, min(PW - 60, x + 56), y + 18], outline=(150, 70, 52), width=2)
        d.polygon([(40, 650), (PW / 2, 520), (PW - 40, 650)], fill=(110, 70, 60))
        d.rectangle([40, 640, PW - 40, 668], fill=(240, 230, 210))
        for row in range(2):
            for k in range(8):
                x = 110 + k * 138
                y = 700 + row * 180
                d.rounded_rectangle([x, y, x + 86, y + 130], 40, fill=(250, 240, 220))
                d.rounded_rectangle([x + 8, y + 8, x + 78, y + 122], 36, fill=(150, 190, 220))
                d.line([(x + 43, y + 8), (x + 43, y + 122)], fill=(250, 240, 220), width=5)
                d.line([(x + 8, y + 60), (x + 78, y + 60)], fill=(250, 240, 220), width=5)
        # door + clock
        d.rounded_rectangle([578, 900, 718, 1060], 60, fill=(90, 60, 50))
        d.ellipse([608, 560, 688, 640], fill=(255, 252, 240), outline=(60, 50, 40), width=5)
        d.line([(648, 600), (648, 572)], fill=(30, 30, 30), width=4)
        d.line([(648, 600), (668, 600)], fill=(30, 30, 30), width=4)
        # lawn, path, hedges, trees
        d.polygon([(560, 1060), (736, 1060), (1000, PH), (300, PH)], fill=(220, 200, 160))
        for x in range(0, PW, 70):
            d.ellipse([x - 10, 1040, x + 70, 1110], fill=(70, 130, 60))
        for (x, y, r) in ((140, 1260, 170), (1150, 1300, 190), (60, 1700, 220), (1240, 1760, 230)):
            d.rectangle([x - 18, y, x + 18, y + r * 1.2], fill=(110, 76, 50))
            for k in range(5):
                a = k * 2 * math.pi / 5
                d.ellipse([x + math.cos(a) * r * 0.4 - r * 0.6, y - r * 0.5 + math.sin(a) * r * 0.3 - r * 0.6,
                           x + math.cos(a) * r * 0.4 + r * 0.6, y - r * 0.5 + math.sin(a) * r * 0.3 + r * 0.6], fill=(70, 140, 70))
            d.ellipse([x - r * 0.5, y - r * 0.9, x + r * 0.5, y - r * 0.1], fill=(96, 170, 90))
        # flower beds
        for k in range(40):
            x = rng_x = (k * 97) % PW
            y = 1150 + (k * 53) % 300
            if 480 < x < 820:
                continue
            c = [(250, 90, 110), (255, 220, 80), (250, 250, 250), (200, 120, 230)][k % 4]
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=c)
        im = finish_plate(im, 0.32, 51).convert('RGBA')
        return im
    return cache('FL_fext', mk)


def factory_int_plate():
    """1920s moulding room: cream tiles, tall arched windows with light, belt shafts, long steel table, stacked trays, sacks."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#e9dfc6'), (0.5, '#f3ead6'), (1, '#c9b998')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        # green tile dado
        d.rectangle([0, 980, PW, 1480], fill=(120, 170, 140))
        for y in range(980, 1480, 50):
            for x in range(0, PW, 50):
                d.rectangle([x, y, x + 48, y + 48], outline=(100, 150, 120), width=2)
        d.rectangle([0, 960, PW, 990], fill=(90, 130, 104))
        # arched windows
        for x in (90, 520, 950):
            d.rounded_rectangle([x, 170, x + 260, 900], 130, fill=(250, 246, 236))
            d.rounded_rectangle([x + 16, 186, x + 244, 884], 116, fill=(196, 226, 244))
            for k in range(1, 4):
                d.line([(x + 16, 186 + k * 175), (x + 244, 186 + k * 175)], fill=(250, 246, 236), width=8)
            d.line([(x + 130, 186), (x + 130, 884)], fill=(250, 246, 236), width=8)
        # overhead line shaft + belts
        d.rectangle([0, 110, PW, 136], fill=(110, 106, 100))
        for x in (300, 740, 1180):
            d.ellipse([x - 40, 90, x + 40, 160], fill=(80, 76, 72))
            d.line([(x - 34, 124), (x - 60, 1000)], fill=(70, 50, 40), width=10)
            d.line([(x + 34, 124), (x + 10, 1000)], fill=(70, 50, 40), width=10)
        # floor
        d.rectangle([0, 1480, PW, PH], fill=(176, 160, 140))
        for y in range(1480, PH, 90):
            d.line([(0, y), (PW, y)], fill=(156, 140, 120), width=4)
        for k in range(-8, 9):
            d.line([(648 + k * 60, 1480), (648 + k * 200, PH)], fill=(160, 144, 124), width=3)
        # stacked trays on a rack (right) + sacks (left)
        d.rectangle([1040, 1080, 1270, 1500], fill=(120, 124, 134))
        for k in range(6):
            y = 1110 + k * 64
            d.rectangle([1052, y, 1258, y + 22], fill=(196, 200, 210), outline=(110, 114, 124), width=3)
            for j in range(4):
                d.rectangle([1066 + j * 48, y + 4, 1100 + j * 48, y + 18], fill=(120, 70, 40))
        im = finish_plate(im, 0.36, 61).convert('RGBA')
        put(im, cocoa_sack(230), 150, 1380)
        put(im, cocoa_sack(210, (190, 160, 112)), 330, 1400)
        put(im, cocoa_sack(200, (206, 178, 128)), 230, 1230)
        for x in (220, 650, 1080):
            soft_light(im, x, 560, 360, (255, 250, 230), 0.22)
        ov = Ov(im, 0, 0, PW, PH)
        for x in (90, 520, 950):
            ov.d.polygon([(x + 20, 300), (x + 240, 300), (x + 520, 1900), (x + 160, 1900)], fill=(255, 250, 220, 40))
        ov.commit(blur=20)
        return im
    return cache('FL_fint', mk)


def steel_table(img, y, x0=40, x1=PW - 40):
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y, x1, y + 40], fill=(200, 206, 216), outline=(130, 136, 148), width=4)
    d.rectangle([x0, y + 40, x1, y + 90], fill=(150, 156, 168))
    d.line([(x0, y + 4), (x1, y + 4)], fill=(240, 244, 250), width=4)
    for x in (x0 + 40, x1 - 70):
        d.rectangle([x, y + 90, x + 30, PH], fill=(130, 136, 148))
    shade_rect(img, x0, y + 90, x1, y + 260, (0, 0, 0), 0.25, 0.0)


def office_plate():
    """1920 manager's office: wood panelling, green wallpaper, window, framed pictures, big desk front."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#5d7f62'), (0.5, '#6f9474'), (1, '#4a6a50')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        for x in range(0, PW, 90):
            d.line([(x, 0), (x, 1100)], fill=(86, 118, 92), width=12)
        d.rectangle([0, 1100, PW, 1700], fill=(120, 76, 48))
        for x in range(0, PW, 216):
            d.rectangle([x + 20, 1140, x + 196, 1660], outline=(96, 60, 36), width=8)
        d.rectangle([0, 1086, PW, 1110], fill=(150, 100, 64))
        # window
        d.rectangle([760, 260, 1160, 820], fill=(120, 80, 50))
        d.rectangle([780, 280, 1140, 800], fill=(180, 214, 236))
        for x in range(800, 1140, 90):
            d.rectangle([x, 560, x + 60, 800], fill=(176, 90, 70))
        d.line([(960, 280), (960, 800)], fill=(120, 80, 50), width=10)
        d.line([(780, 540), (1140, 540)], fill=(120, 80, 50), width=10)
        # frames
        for (x, y, w, h) in ((120, 300, 240, 300), (420, 360, 200, 240)):
            d.rectangle([x, y, x + w, y + h], fill=(200, 160, 70), outline=(140, 100, 40), width=10)
            d.rectangle([x + 22, y + 22, x + w - 22, y + h - 22], fill=(230, 220, 196))
            d.ellipse([x + w * 0.3, y + h * 0.2, x + w * 0.7, y + h * 0.55], fill=(150, 130, 110))
            d.rectangle([x + w * 0.25, y + h * 0.55, x + w * 0.75, y + h - 30], fill=(80, 70, 70))
        # hat stand
        d.rectangle([1210, 900, 1226, 1700], fill=(90, 60, 40))
        d.ellipse([1170, 880, 1270, 940], fill=(60, 56, 60))
        d.rectangle([0, 1700, PW, PH], fill=(110, 40, 40))
        for y in range(1720, PH, 70):
            d.line([(0, y), (PW, y)], fill=(130, 56, 50), width=6)
        im = finish_plate(im, 0.42, 71).convert('RGBA')
        soft_light(im, 960, 540, 380, (255, 250, 220), 0.2)
        return im
    return cache('FL_office', mk)


def big_desk(img, y):
    d = ImageDraw.Draw(img)
    d.rectangle([120, y, PW - 120, y + 50], fill=(140, 90, 52), outline=(96, 60, 34), width=6)
    d.rectangle([150, y + 50, PW - 150, PH], fill=(120, 76, 44))
    for x in (190, 700):
        d.rectangle([x, y + 100, x + 400, y + 300], outline=(96, 60, 34), width=6)
        d.ellipse([x + 185, y + 185, x + 215, y + 215], fill=(220, 190, 110))
    shade_rect(img, 150, y + 50, PW - 150, y + 200, (0, 0, 0), 0.3, 0.0)


def living60_plate():
    """1960s living room: orange geometric wallpaper, sideboard, lamp, plant, sunburst clock, shag rug."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#e9a14a'), (0.5, '#f0b867'), (1, '#c98238')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        for y in range(40, 1400, 160):
            for x in range(40 + ((y // 160) % 2) * 80, PW, 160):
                d.ellipse([x - 50, y - 50, x + 50, y + 50], outline=(220, 130, 50), width=10)
                d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(250, 210, 140))
        # sunburst wall decoration
        cx, cy = 980, 360
        for k in range(16):
            a = k * math.pi / 8
            d.line([(cx, cy), (cx + math.cos(a) * 150, cy + math.sin(a) * 150)], fill=(200, 150, 60), width=8)
        d.ellipse([cx - 60, cy - 60, cx + 60, cy + 60], fill=(250, 220, 120), outline=(180, 120, 40), width=6)
        # lamp + plant
        d.line([(160, 1500), (160, 760)], fill=(60, 50, 40), width=10)
        d.polygon([(70, 760), (250, 760), (210, 620), (110, 620)], fill=(250, 240, 210), outline=(200, 180, 140))
        d.rectangle([1080, 1300, 1220, 1500], fill=(200, 90, 60))
        for k in range(9):
            a = -math.pi / 2 + (k - 4) * 0.3
            d.line([(1150, 1300), (1150 + math.cos(a) * 240, 1300 + math.sin(a) * 240)], fill=(70, 140, 70), width=22)
        d.rectangle([0, 1500, PW, PH], fill=(120, 90, 60))
        im = finish_plate(im, 0.42, 81).convert('RGBA')
        d = ImageDraw.Draw(im)
        rng = np.random.default_rng(9)
        d.ellipse([-100, 1800, PW + 100, 2400], fill=(220, 200, 160))
        for k in range(600):
            x, y = rng.uniform(0, PW), rng.uniform(1840, 2360)
            if ((x - PW / 2) / (PW / 2 + 80)) ** 2 + ((y - 2100) / 280) ** 2 < 1:
                d.line([(x, y), (x + rng.uniform(-6, 6), y - 14)], fill=(200, 178, 136), width=3)
        soft_light(im, 160, 700, 300, (255, 240, 190), 0.3)
        return im
    return cache('FL_l60', mk)


def seaside_plate():
    """British seaside promenade: blue sky, sea, pier, beach huts, railings, bunting, paving."""
    def mk():
        arr = vgrad(PW, PH, [(0, '#5fb2ee'), (0.32, '#bfe3f8'), (0.33, '#2f8fc4'), (0.5, '#58b4d8'), (0.51, '#f1dca8'), (1, '#d6bf86')])
        im = to_img(arr).convert('RGBA')
        d = ImageDraw.Draw(im)
        for (x, y, s) in ((260, 240, 1.0), (980, 160, 1.2)):
            for k in range(5):
                d.ellipse([x + (k - 2) * 66 * s - 66 * s, y - 46 * s + abs(k - 2) * 10 * s, x + (k - 2) * 66 * s + 66 * s, y + 46 * s], fill=(255, 255, 255))
        d.ellipse([1080, 90, 1200, 210], fill=(255, 240, 150))
        # pier on the horizon
        d.rectangle([700, 700, PW, 724], fill=(110, 90, 80))
        for x in range(720, PW, 50):
            d.line([(x, 724), (x, 780)], fill=(90, 70, 60), width=6)
        d.rectangle([1040, 600, 1200, 700], fill=(250, 250, 250))
        d.polygon([(1030, 600), (1120, 540), (1210, 600)], fill=(220, 80, 80))
        # waves
        for y in range(780, 1150, 60):
            for x in range(-40, PW, 120):
                d.arc([x, y, x + 120, y + 40], 200, 340, fill=(220, 240, 250), width=4)
        # beach huts
        for k, c in enumerate(((240, 120, 150), (110, 190, 230), (250, 210, 80), (130, 210, 160), (240, 150, 90), (180, 140, 220))):
            x = 30 + k * 210
            d.rectangle([x, 1200, x + 170, 1430], fill=c)
            for j in range(5):
                d.line([(x + 15 + j * 34, 1200), (x + 15 + j * 34, 1430)], fill=dk(c, 0.85), width=6)
            d.polygon([(x - 14, 1200), (x + 85, 1120), (x + 184, 1200)], fill=(250, 250, 250))
            d.rectangle([x + 55, 1290, x + 115, 1430], fill=dk(c, 0.7))
        # promenade railings + paving
        d.rectangle([0, 1440, PW, PH], fill=(200, 196, 190))
        for y in range(1440, PH, 80):
            d.line([(0, y), (PW, y)], fill=(176, 172, 166), width=4)
        for k in range(-10, 11):
            d.line([(648 + k * 70, 1440), (648 + k * 220, PH)], fill=(184, 180, 174), width=3)
        d.rectangle([0, 1440, PW, 1460], fill=(60, 120, 120))
        d.rectangle([0, 1340, PW, 1356], fill=(60, 120, 120))
        for x in range(10, PW, 60):
            d.line([(x, 1356), (x, 1440)], fill=(60, 120, 120), width=8)
        # bunting
        for row, (y0, sag) in enumerate(((330, 60), (470, 40))):
            pts = [(x, y0 + sag * math.sin(math.pi * x / PW)) for x in range(0, PW + 1, 30)]
            d.line(pts, fill=(80, 80, 90), width=3)
            for k in range(0, PW, 70):
                y = y0 + sag * math.sin(math.pi * k / PW)
                c = [(230, 60, 70), (255, 255, 255), (60, 100, 200), (250, 200, 50)][(k // 70 + row) % 4]
                d.polygon([(k, y), (k + 50, y + 2), (k + 25, y + 60)], fill=c)
        # lamp post
        d.rectangle([1220, 760, 1240, 1440], fill=(50, 90, 90))
        d.ellipse([1196, 720, 1264, 790], fill=(250, 240, 200), outline=(50, 90, 90), width=6)
        im = finish_plate(im, 0.3, 91).convert('RGBA')
        return im
    return cache('FL_sea2', mk)


def union_flag(img, x, y, w, t):
    """small waving Union flag on a pole top at (x, y)."""
    h = w * 0.5
    fl = Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(fl)
    B, R, Wt = (20, 40, 110), (200, 30, 45), (255, 255, 255)
    d.rectangle([0, 0, w, h], fill=B)
    d.line([(0, 0), (w, h)], fill=Wt, width=int(h * 0.2)); d.line([(0, h), (w, 0)], fill=Wt, width=int(h * 0.2))
    d.line([(0, 0), (w, h)], fill=R, width=int(h * 0.07)); d.line([(0, h), (w, 0)], fill=R, width=int(h * 0.07))
    d.rectangle([w / 2 - h * 0.17, 0, w / 2 + h * 0.17, h], fill=Wt); d.rectangle([0, h / 2 - h * 0.17, w, h / 2 + h * 0.17], fill=Wt)
    d.rectangle([w / 2 - h * 0.1, 0, w / 2 + h * 0.1, h], fill=R); d.rectangle([0, h / 2 - h * 0.1, w, h / 2 + h * 0.1], fill=R)
    # wave: shift columns vertically
    arr = np.asarray(fl).copy()
    out = np.zeros((arr.shape[0] + 30, arr.shape[1], 4), np.uint8)
    for c in range(arr.shape[1]):
        off = int(12 + 10 * math.sin(c / w * 6 - t * 7) * (c / w))
        out[off:off + arr.shape[0], c] = arr[:, c]
    dd = ImageDraw.Draw(img)
    dd.rectangle([x - 6, y, x + 6, y + h * 3], fill=(80, 80, 90))
    paste_at(img, Image.fromarray(out), int(x + 6), int(y - 10))


def old_flake(L=760, Wd=150):
    """the 'wrong guess': a stale grey-bloomed Flake with cracks and a cobweb."""
    key = ('oldflake', L, Wd)

    def mk():
        sp = flake_bar(L, Wd, 0.05, 6).copy()
        arr = np.asarray(sp).astype(np.float32)
        g = arr[..., :3].mean(-1, keepdims=True)
        arr[..., :3] = arr[..., :3] * 0.45 + (g * 0.8 + 60) * 0.55
        sp = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(sp)
        rng = np.random.default_rng(3)
        m = sp.getchannel('A')
        for k in range(140):
            x, y = rng.uniform(10, sp.width - 10), rng.uniform(10, sp.height - 10)
            if m.getpixel((int(x), int(y))) < 200:
                continue
            r = rng.uniform(3, 9)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 230, 222, 230))
        for k in range(4):
            x = rng.uniform(L * 0.15, L * 0.85)
            d.line([(x, 14), (x + rng.uniform(-20, 20), Wd * 0.5), (x + rng.uniform(-20, 20), Wd - 4)], fill=(60, 44, 36, 255), width=4)
        out = Image.new('RGBA', (sp.width + 120, sp.height + 120), (0, 0, 0, 0))
        out.alpha_composite(sp, (60, 60))
        d = ImageDraw.Draw(out)
        cx, cy = 40, 40
        for k in range(6):
            aa = math.radians(5 + k * 16)
            d.line([(cx, cy), (cx + math.cos(aa) * 220, cy + math.sin(aa) * 220)], fill=(250, 250, 250, 220), width=3)
        for r in (60, 110, 160, 210):
            pts = [(cx + math.cos(math.radians(5 + k * 16)) * r, cy + math.sin(math.radians(5 + k * 16)) * r) for k in range(6)]
            d.line(pts, fill=(250, 250, 250, 200), width=3)
        return out
    return cache(key, mk)

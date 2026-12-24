"""Why Are Candy Canes Shaped Like a Hook? - 11 scenes."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX
from scenes import Sc, P, put, floor_shadow, xmark, sparks, ering, dk, lt, person, talk_frame, sweat, chip_at
from kk_scenes import W_, star, twinkles, speech
from kk_assets import snow, confetti, outlined, pop_text
from xb_scenes import _X, shake
from cc_assets import *
from functools import lru_cache
from cc_assets import _cane

_B = {}


def hat_on(img, an, scale, flip=False, rot=0.0):
    w = int(290 * scale)
    sp = memo(('hat', w, flip), lambda: shade(santa_hat(w, flip), 22 * scale))
    x, y = an['head']
    off = sp.width / 2 - w * 0.49
    drop(img, sp, x + (off if not flip else -off) - sp.width / 2, y - 168 * scale - sp.height / 2, (2, 9, 7, .35))


def memo(k, fn):
    if k not in _B:
        _B[k] = fn()
    return _B[k]


def bg(img, k, fn):
    img.paste(memo(k, fn), (0, 0))


def heart(img, x, y, r, col=(236, 60, 96)):
    lit(img, lambda d: [d.ellipse([x - r, y - r * .8, x + r * .06, y + r * .25], fill=col), d.ellipse([x - r * .06, y - r * .8, x + r, y + r * .25], fill=col), d.polygon([(x - r * .95, y - r * .1), (x + r * .95, y - r * .1), (x, y + r)], fill=col)], r * .5, (3, 8, 6, .35), light=.6)


def hats(img, *a):
    for an, s in a:
        hat_on(img, an, s)


# ---- the hook composition (also the last frame, so the video loops)
def hero(img, t, ring=0.12, ex=('shocked', 'think'), kids=True):
    pt = 8 * math.sin(t * 9)
    if kids:
        a1 = P(img, GIRL, 165, 2120, t, expr=ex[0], arm_l=30, arm_r=150 + pt, scale=1.02, look_dir=.8)
    sp = cane(1560)
    put_cane(img, sp, 690, 694 + sp.height / 2, 1.0, 1.6 * math.sin(t * 4))
    if kids:
        a2 = P(img, BOY, 1130, 2120, t, expr=ex[1], arm_l=158 - pt, arm_r=30, scale=1.02, look_dir=-.8, phase=1.4)
    if kids:
        hats(img, (a1, 1.02))
        hat_on(img, a2, 1.02, flip=True)
    if ring is not None:
        ering(img, 700, 908, 350, 212, t + .2, ring, (255, 214, 50), 22)


# 0 ----- Why are candy canes shaped like a hook?
class C0(_X):
    punch = 0.0

    def tms(self):
        return W_(self, 'canes') + .1, W_(self, 'like') - .02, W_(self, 'hook') - .06

    def shots(self):
        a, b, c = self.tms()
        return [(0, 1.0, 1.10, CX, 1120), (a, 1.55, 1.72, 720, 1010), (b, 1.22, 1.30, 900, 1100), (c, 1.0, 1.14, CX, 1120)]

    def events(self):
        a, b, c = self.tms()
        return [(.02, 'chime', .4), (.2, 'pop', .35), (a, 'swipe', .35), (a + .1, 'ding', .3), (b, 'swipe', .3), (c, 'swipe', .3), (c + .06, 'bigpop', .35)]

    def plate(self):
        return cozy_plate()

    def dyn(self, img, t):
        a, b, c = self.tms()
        if t < c:
            hero(img, t, kids=not a <= t < b)
            if a <= t < b:
                twinkles(img, 740, 880, 420, t, 7, 3)
            return
        # pirate gag: a candy hook for a hand
        an = P(img, BOY, 470, 2220, t, expr='shocked', arm_l=30, arm_r=112 + 8 * math.sin(t * 14), scale=1.34, look_dir=.9)
        hat_on(img, an, 1.34)
        x, y = an['hand_r']
        put_cane(img, cane(520), x + 50, y - 110, .3 + .7 * ease_back(u_(t, c, .2), 2), -10 + 8 * math.sin(t * 14))
        lit(img, lambda d: [d.rounded_rectangle([x - 62, y - 40 + k * 32, x + 34, y - 10 + k * 32], 15, fill=(246, 208, 178)) for k in range(3)], 12, (3, 7, 6, .4))


# 1 ----- Flip one over, and it's a J. Lots of people say that's for Jesus.
class C1(_X):
    def tms(self):
        return W_(self, 'one') - .05, W_(self, 'J') - .10, W_(self, 'Lots') - .06, W_(self, 'say') - .04, W_(self, "that's") - .02, W_(self, 'Jesus') - .06

    def shots(self):
        a, b, c, e, f, g = self.tms()
        return [(0, 1.0, 1.05, CX, 1130), (a, 1.05, 1.12, CX, 1090), (b, 1.1, 1.2, CX, 1060), (c, 1.0, 1.05, CX, 1260), (e, 1.42, 1.5, 400, 1300), (f, 1.05, 1.15, CX, 1060), (g, 1.28, 1.42, CX, 960)]

    def events(self):
        a, b, c, e, f, g = self.tms()
        return [(.02, 'pop', .3), (a, 'whoosh', .3), (b, 'bigpop', .4), (b + .08, 'ding', .35), (c, 'swipe', .3), (e, 'swipe', .25), (f, 'swipe', .25), (g, 'chime', .4)]

    def plate(self):
        return shop_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g = self.tms()
        if t < b:
            u = ease_back(clamp01((t - a) / (b - a - .12)), 1.5) if t > a else 0
            for k in range(3):
                if 0 < u < .97:
                    o = Ov(img, 0, 500, PW, 1700)
                    q = -90 - 180 * u + 14 * k
                    o.d.arc([CX - 520 + 40 * k, 1170 - 520 + 40 * k - 500, CX + 520 - 40 * k, 1170 + 520 - 40 * k - 500], q, q + 70, fill=(255, 255, 255, 170 - 40 * k), width=18)
                    o.commit()
            put_cane(img, cane(1040), CX, 1205, .4 + .6 * ease_back(u_(t, -.05, .2), 2), 180 * u)
            return
        if t < c:
            put_cane(img, cane(960).rotate(180), 390, 1000, 1, 3 * math.sin(t * 8))
            u = ease_back(u_(t, b, .2), 2.4)
            put(img, outlined('J', 820, (255, 214, 60), 22), 930, 960, max(.05, u), -6 + 4 * math.sin(t * 8))
            twinkles(img, 900, 960, 420, t, 8, 5)
            return
        if t < f:
            bg(img, 'vil', village_plate)
            snow(img, t, 50)
            for k, (look, x, ex, fl) in enumerate(((DAD, 650, 'happy', 1950), (GRAN, 1040, 'smile', 2105), (GIRL, 270, 'happy', 2105))):
                s = .96
                an = P(img, look, x, fl, t, expr=ex, talk=talk_frame(t + k * .37), arm_l=160 + 6 * math.sin(t * 7) if k == 2 else 9, arm_r=9 if k == 2 else 160 + 6 * math.sin(t * 7 + k), scale=s, phase=k * 1.3, look_dir=.5 * (-1) ** k)
                hx, hy = an['hand_l' if k == 2 else 'hand_r']
                put_cane(img, cane(330).rotate(180), hx, hy - 70, 1, 6 * math.sin(t * 6 + k))
                if k in (0, 2):
                    hat_on(img, an, s)
            return
        bg(img, 'ch', church_plate)
        glow_at(img, CX, 900, 620, (255, 226, 140), .55 + .1 * math.sin(t * 5))
        put_cane(img, cane(940).rotate(180), CX, 980 + 12 * math.sin(t * 3), 1, 4 * math.sin(t * 2.6))
        twinkles(img, CX, 900, 520, t, 10, 9)


# 2 ----- Sweet story! But nobody has ever found proof.
def magnifier(img, x, y, r, eye=None):
    lit(img, lambda d: d.line([(x + r * .7, y + r * .7), (x + r * 1.75, y + r * 1.75)], fill=(120, 72, 44), width=int(r * .34)), r * .15, (8, 14, 9, .4))
    lit(img, lambda d: d.ellipse([x - r, y - r, x + r, y + r], fill=(226, 186, 90)), r * .16, (6, 14, 10, .4))
    lit(img, lambda d: d.ellipse([x - r * .84, y - r * .84, x + r * .84, y + r * .84], fill=(246, 214, 186) if eye else (214, 236, 246)), r * .3, None, dark=.18, light=.3)
    d = ImageDraw.Draw(img)
    if eye:
        d.ellipse([x - r * .66, y - r * .6, x + r * .66, y + r * .6], fill=(255, 255, 255), outline=INK, width=7)
        q = eye * r * .22
        d.ellipse([x - r * .32 + q, y - r * .32, x + r * .32 + q, y + r * .32], fill=(78, 128, 82))
        d.ellipse([x - r * .18 + q, y - r * .18, x + r * .18 + q, y + r * .18], fill=INK)
        d.ellipse([x - r * .2 + q, y - r * .22, x - r * .02 + q, y - r * .05], fill=(255, 255, 255))
    d.arc([x - r * .7, y - r * .7, x + r * .7, y + r * .7], 190, 250, fill=(255, 255, 255), width=int(r * .08))


def desk(img, top=1560):
    def f(d):
        d.rounded_rectangle([60, top, PW - 60, top + 56], 16, fill=(150, 94, 58))
    lit(img, lambda d: d.rectangle([110, top + 50, PW - 110, PH], fill=(112, 68, 44)), 24, None)
    lit(img, f, 16, (0, 16, 10, .5))


def pile(img, x, base, n, seed):
    rng = np.random.default_rng(seed)
    cols = [(150, 52, 46), (54, 92, 84), (184, 132, 62), (70, 74, 120), (120, 78, 48)]
    for k in range(n):
        w, dx, c = rng.uniform(210, 290), rng.uniform(-24, 24), cols[(k + seed) % 5]
        y = base - k * 54
        lit(img, lambda d: d.rounded_rectangle([x - w / 2 + dx, y - 52, x + w / 2 + dx, y], 10, fill=c), 12, (3, 6, 6, .4))
        lit(img, lambda d: d.rectangle([x + w / 2 + dx - 26, y - 44, x + w / 2 + dx - 4, y - 8], fill=(246, 234, 204)), 5, None)


def flying_book(img, x, y, rot, c, s=1.0):
    im = memo(('fb', c), lambda: _fb(c))
    put(img, im, x, y, s, rot)


def _fb(c):
    im = Image.new('RGBA', (320, 220), (0, 0, 0, 0))
    lit(im, lambda d: [d.polygon([(10, 40), (160, 90), (160, 210), (10, 160)], fill=c), d.polygon([(310, 40), (160, 90), (160, 210), (310, 160)], fill=dk(c, .85))], 14, None)
    lit(im, lambda d: [d.polygon([(22, 22), (160, 76), (160, 192), (22, 140)], fill=(250, 238, 208)), d.polygon([(298, 22), (160, 76), (160, 192), (298, 140)], fill=(240, 226, 192))], 12, (2, 4, 4, .3))
    d = ImageDraw.Draw(im)
    for k in range(5):
        d.line([(40, 52 + k * 18), (140, 90 + k * 18)], fill=(170, 150, 120), width=4)
        d.line([(280, 52 + k * 18), (180, 90 + k * 18)], fill=(170, 150, 120), width=4)
    return im


class C2(_X):
    def tms(self):
        return W_(self, 'But') - .06, W_(self, 'has') - .05, W_(self, 'found') - .10, W_(self, 'proof') + .12

    def shots(self):
        a, b, c, e = self.tms()
        return [(0, 1.05, 1.14, CX, 1150), (a, 1.0, 1.08, CX, 1160), (b, 1.42, 1.52, CX, 1090), (c, 1.05, 1.18, CX, 1200), (e, 1.0, 1.08, CX, 1130)]

    def events(self):
        a, b, c, e = self.tms()
        return [(.02, 'chime', .35), (.15, 'pop', .25), (a, 'rustle', .45), (a + .02, 'swipe', .3), (b, 'pop', .3), (c, 'swipe', .3), (c + .05, 'scratch', .3), (e, 'bloop', .35), (e + .12, 'rustle', .3)]

    def plate(self):
        return cozy_plate()

    def dyn(self, img, t):
        a, b, c, e = self.tms()
        if t < a:
            an = P(img, GRAN, 560, 2230, t, expr='happy', arm_l=28, arm_r=150, scale=1.42)
            hx, hy = an['hand_r']
            put_cane(img, cane(520).rotate(180), hx, hy - 110, 1, 8 * math.sin(t * 9))
            for k in range(5):
                q = (t * 1.3 + k * .2) % 1
                heart(img, 200 + 230 * k + 24 * math.sin(t * 6 + k), 1080 - 520 * q, 30 + 34 * math.sin(math.pi * q))
            return
        bg(img, 'ar', archive_plate)
        if t < c:
            cols = [(150, 52, 46), (54, 92, 84), (184, 132, 62), (70, 74, 120)]
            an = P(img, HIST, CX, 2140, t, expr='think' if t < b else 'nervous', arm_l=100 + 40 * math.sin(t * 17), arm_r=100 - 40 * math.sin(t * 17), scale=1.22, look_dir=.8 * math.sin(t * 6))
            if t >= b:
                hx, hy = an['head']
                magnifier(img, hx + 70, hy - 6, 118, .1 + math.sin(t * 7))
            desk(img, 1590)
            pile(img, 250, 1592, 6, 1)
            pile(img, 1060, 1592, 8, 3)
            for k in range(7):
                q = ((t - a) * 1.25 + k / 7) % 1
                sd = 1 if k % 2 else -1
                x = CX + sd * (330 + 330 * q + 40 * (k % 3))
                flying_book(img, x, 1450 - 1500 * q + 1250 * q * q, 500 * q * (1 if k % 2 else -1), cols[k % 4], .85)
            return
        sp = file_drawer(1060)
        u = ease_back(u_(t, c, .25), 1.4)
        drop(img, sp, CX - sp.width / 2, 610 + 260 * (1 - u) + 30, (12, 26, 18, .5))
        if t >= e - .1:
            q = t - e + .1
            moth(img, CX + 190 * math.sin(q * 7), 800 - 330 * min(1, q * 2.4), t, 1.35)


# 3 ----- Legend two: in 1670, a German choir leader bent them like shepherds' staffs, to keep kids quiet in church.
@lru_cache(maxsize=4)
def staff(H=1100):
    arr = np.array(cane(H, 1.0, False, fat=.62)).astype(np.float32)
    arr[..., :3] *= np.array([.66, .43, .25])
    return Image.fromarray(arr.astype(np.uint8))


def leader(img, x, fl, t, s, **kw):
    an = P(img, LEADER, x, fl, t, scale=s, **kw)
    collar(img, an, s, True)
    return an


def kid(img, k, x, fl, t, s, **kw):
    an = P(img, CHOIR[k], x, fl, t, scale=s, phase=k * 1.7, **kw)
    q = s * .78
    hx, hy = an['head']
    lit(img, lambda d: [d.ellipse([hx + j * 28 * q - 28 * q, hy + 118 * q, hx + j * 28 * q + 28 * q, hy + 172 * q], fill=(252, 252, 252)) for j in range(-3, 4)], 12 * q, (2, 5, 5, .35))
    return an


def bend_close(img, t, k, stripes=True, H=1250, y=1080, skin=(226, 170, 125), sleeve=(120, 178, 214), warm=True):
    """Close-up: two hands bend a stick; k = bend 0..1"""
    j = 5 * math.sin(t * 40) * (1 if .05 < k < .95 else 0)
    R, r, L = H * .155, H * .052, H * .79
    x0 = 470
    sp, o = _cane(L, R, r, round(k, 2), stripes, (0, 1))
    base = y + 560
    if warm:
        glow_at(img, x0 + 120, base - L - 60, 420, (255, 150, 70), .5)
    drop(img, sp, x0 + o[0] + j, base + o[1], (16, 26, 16, .42))
    pts = cane_pts(L, R, k)
    ex, ey = pts[-14]
    ang = math.degrees(math.atan2(pts[-1][1] - pts[-20][1], pts[-1][0] - pts[-20][0]))
    big_hand(img, x0 + ex + 20, base + ey, .72, 1, skin, sleeve, 0 if k < .3 else 0)
    big_hand(img, x0 + j, base - L * .62, .72, -1, skin, sleeve)


class C3(_X):
    def tms(self):
        return (W_(self, '1670') - .06, W_(self, 'German') - .05, W_(self, 'leader') - .05, W_(self, 'bent') - .10, W_(self, "shepherds'") - .10,
                W_(self, 'staffs') - .05, W_(self, 'keep') - .05, W_(self, 'quiet') - .08, W_(self, 'church') - .10)

    def shots(self):
        a, b, c, e, f, g, h, i, j = self.tms()
        return [(0, 1.0, 1.12, CX, 1160), (.62, 1.4, 1.5, 860, 1060), (a, 1.0, 1.10, CX, 1120), (a + .62, 1.36, 1.55, 700, 860), (b, 1.0, 1.06, CX, 1230), (c, 1.55, 1.68, CX, 1010), (e, 1.0, 1.14, CX, 1080),
                (f, 1.0, 1.06, CX, 1240), (g, 1.12, 1.2, 800, 1120), (h, 1.02, 1.1, CX, 1340), (i, 1.6, 1.7, 670, 1584), (j, 1.0, 1.08, CX, 1230)]

    def events(self):
        a, b, c, e, f, g, h, i, j = self.tms()
        return [(.02, 'rustle', .4), (.2, 'thud', .3), (.62, 'pop', .3), (a, 'wind', .4), (a + .62, 'swipe', .25), (b, 'swipe', .3), (b + .1, 'squeak', .3), (b + .35, 'squeak', .25), (c, 'pop', .3), (e, 'swipe', .3), (e + .1, 'squeak', .4), (f, 'swipe', .3), (g, 'bigpop', .3),
                (h, 'pop', .35), (h + .15, 'pop', .3), (h + .3, 'pop', .3), (i, 'swipe', .25), (j, 'chime', .35)]

    def plate(self):
        return archive_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i, j = self.tms()
        if t < a:
            desk(img, 1480)
            sp = memo('bk', self.book)
            u = ease_back(u_(t, 0, .24), 1.5)
            floor_shadow(img, CX, 1560, 560, .5)
            put(img, sp, CX, 1150 + 60 * (1 - u), .72 + .28 * u, 2 * math.sin(t * 5))
            for k in range(14):
                q = (t * .8 + k * .37) % 1
                glow_at(img, 200 + (k * 173) % 900, 1300 - 800 * q, 16, (255, 226, 150), round(.8 * math.sin(math.pi * q), 1))
            return
        if t < b:
            bg(img, 'vil', village_plate)
            snow(img, t, 70)
            # little choir kids run to church
            for k in range(3):
                kid(img, k, 230 + 200 * k + 260 * (t - a), 2010 + 40 * (k % 2) - 26 * abs(math.sin(t * 13 + k)), t, .62, expr='happy', arm_l=70 + 40 * math.sin(t * 13 + k), arm_r=70 - 40 * math.sin(t * 13 + k))
            chip_at(img, 'COLOGNE, GERMANY', 700 if t > a + .62 else CX, 590 if t > a + .62 else 640, t, a + .1)
            return
        if t < e or t >= h:
            bg(img, 'ch', church_plate)
        if t < e:
            m = t >= c
            leader(img, CX, 1870, t, 1.06, expr='angry' if m else 'nervous', arm_l=110 + 36 * math.sin(t * 12), arm_r=110 - 36 * math.sin(t * 12), look_dir=.6 * math.sin(t * 9))
            if m:
                x, y = CX, 1000
                for k in range(3):
                    q = (t * 2 + k / 3) % 1
                    for sx in (-1, 1):
                        glow_at(img, x + sx * (190 + 60 * q), y - 150 - 120 * q, int(46 + 40 * q), (255, 255, 255), round(.8 * (1 - q), 1))
            for k, x in enumerate((250, 660, 1060)):
                kid(img, k, x, (2540 if not m else 2330) - 40 * abs(math.sin(t * 11 + k * 1.4)), t, 1.0, expr='happy', talk=talk_frame(t + k * .3), arm_l=150 + 24 * math.sin(t * 13 + k) if k == 0 else 9, arm_r=150 - 24 * math.sin(t * 15 + k) if k != 0 else 9)
            if not m:
                speech(img, 260, 1220, 'BLAH!', t, b + .08, 84)
                speech(img, 1030, 1240, 'HEE HEE!', t, b + .3, 74, 'right')
            return
        if t < f:
            bg(img, 'chb', lambda: dof(church_plate(), PH, 9, 0))
            bend_close(img, t, ease_in_out(u_(t, e + .06, .5)), False, skin=(246, 208, 178), sleeve=(112, 38, 70))
            return
        if t < h:
            bg(img, 'hill', hill_plate)
            sheep(img, 210, 1890, .82, t, 1)
            sheep(img, 1090, 2010, 1.0, t, 0, True, baa=talk_frame(t))
            an = P(img, SHEP, 240, 2060, t, expr='happy', arm_l=24, arm_r=96, scale=1.12, look_dir=.6)
            hx, hy = an['hand_r']
            sp = staff(1180)
            drop(img, sp, hx - 40, hy - 520, (12, 20, 12, .4))
            lit(img, lambda d: [d.rounded_rectangle([hx - 50, hy - 40 + 30 * k, hx + 52, hy - 12 + 30 * k], 14, fill=(226, 170, 125)) for k in range(3)], 12, (3, 7, 5, .4))
            if t >= g:
                u = ease_back(u_(t, g, .2), 2.2)
                put_cane(img, cane(540, 1, False), 1172, 1130, max(.05, u), 5 * math.sin(t * 8))
                twinkles(img, 1130, 1040, 240, t, 6, 4)
            sheep(img, 700, 2210, 1.15, t, 2)
            return
        # quiet kids with white canes
        an = leader(img, CX, 1870, t, 1.06, expr='proud' if t >= j else 'smile', arm_l=30, arm_r=30)
        for k, x in enumerate((250, 660, 1060)):
            an = kid(img, k, x, 2540 if t < i or t >= j else 2320, t, 1.0, expr='happy', arm_l=9, arm_r=9)
            hx, hy = an['head']
            u = ease_back(u_(t, h + .13 * k, .2), 2)
            if u > 0:
                put_cane(img, cane(330, 1, False), hx + 92, hy + 150 + 7 * math.sin(t * 10 + k), max(.05, u), -14)
                x_, y_ = hx + 74, hy + 210
                lit(img, lambda d: [d.rounded_rectangle([x_ - 38, y_ - 30 + 25 * q, x_ + 40, y_ - 8 + 25 * q], 11, fill=((246, 208, 178), (226, 170, 125), (246, 208, 178))[k]) for q in range(3)], 9, (2, 6, 5, .4))
        if t >= j:
            for k in range(3):
                q = (t * 1.2 + k / 3) % 1
                put(img, memo('note', lambda: outlined('♪', 150, (255, 226, 120), 9)), 300 + 340 * k, 900 - 260 * q, .7 + .4 * q, 14 * math.sin(t * 5 + k), 1 - q)

    def book(self):
        sp = old_book(1120).copy()
        # left page: tiny church; right page: a plain white cane
        lit(sp, lambda d: [d.rectangle([210, 400, 290, 610], fill=(170, 130, 100)), d.polygon([(196, 404), (250, 230), (304, 404)], fill=(110, 84, 110)), d.rectangle([280, 470, 430, 610], fill=(186, 146, 112)), d.polygon([(268, 474), (310, 396), (410, 396), (444, 474)], fill=(110, 84, 110))], 12, (2, 5, 5, .3))
        lit(sp, lambda d: [d.polygon(_g(x, y, w, h), fill=(255, 214, 110)) for x, y, w, h in ((250, 440, 34, 66), (330, 510, 34, 66), (390, 510, 34, 66))], 5, None)
        d = ImageDraw.Draw(sp)
        for k in range(3):
            d.line([(130, 660 + k * 24), (480 - 60 * (k == 2), 660 + k * 24)], fill=(170, 140, 110), width=6)
            d.line([(660, 660 + k * 24), (1000 - 60 * (k == 2), 660 + k * 24)], fill=(170, 140, 110), width=6)
        lit(sp, lambda d: d.ellipse([650, 130, 1010, 630], fill=(196, 104, 92)), 30, None, dark=.2, light=.1)
        put_cane(sp, cane(430, 1, False), 830, 380, 1, 0)
        return sp


def _g(x, y, w, h):
    from cc_assets import _gothic
    return _gothic(x, y, w, h)


# 4 ----- Shush! Except that story only shows up almost 300 years later.
def flip_year(img, txt, cx, cy, blur=0.0):
    n = len(txt)
    w = 172
    x0 = cx - n * (w + 12) / 2
    lit(img, lambda d: d.rounded_rectangle([x0 - 34, cy - 172, x0 + n * (w + 12) + 24, cy + 172], 34, fill=(128, 78, 48)), 24, (10, 22, 16, .5))
    f = font(236)
    for k, ch in enumerate(txt):
        x = x0 + k * (w + 12)
        lit(img, lambda d: d.rounded_rectangle([x, cy - 142, x + w, cy + 142], 22, fill=(36, 36, 46)), 18, (2, 5, 5, .4), light=.3)
        d = ImageDraw.Draw(img)
        d.text((x + w / 2 - f.getlength(ch) / 2, cy - 178), ch, font=f, fill=(255, 246, 224))
        d.rectangle([x, cy - 3, x + w, cy + 3], fill=(14, 14, 20))


class C4(_X):
    def tms(self):
        return W_(self, 'Except') - .06, W_(self, 'story') - .02, W_(self, 'shows') - .06, W_(self, '300') - .05, W_(self, 'years') - .08

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0, 1.0, 1.1, CX, 1150), (a, 1.0, 1.06, CX, 1160), (b, 1.36, 1.46, CX, 1040), (c, 1.0, 1.06, CX, 1140), (e, 1.12, 1.2, CX, 1130), (f, 1.0, 1.16, CX, 1180)]

    def events(self):
        a, b, c, e, f = self.tms()
        ev = [(.02, 'wind', .3), (a, 'scratch', .4), (b, 'pop', .3), (c, 'swipe', .3), (e, 'riser', .3), (f, 'bigpop', .35), (f + .1, 'chime', .25)]
        return ev + [(c + .1 + k * .1, 'tick', .4) for k in range(int((f - c) / .1) - 1)]

    def plate(self):
        return church_plate()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < a:
            an = leader(img, CX, 2330, t, 1.62, expr='smile', arm_l=12, arm_r=12, look_dir=0)
            hx, hy = an['head']
            y = hy + 90 + 5 * math.sin(t * 20)
            lit(img, lambda d: d.rounded_rectangle([hx - 26, y - 60, hx + 34, y + 240], 30, fill=(250, 214, 186)), 26, (6, 14, 10, .45))
            lit(img, lambda d: d.rounded_rectangle([hx - 90, y + 130, hx + 130, y + 330], 80, fill=(246, 208, 178)), 50, (6, 14, 10, .45))
            lit(img, lambda d: [d.rounded_rectangle([hx + 24, y + 128 + 48 * k, hx + 136, y + 172 + 48 * k], 22, fill=(250, 214, 186)) for k in range(4)], 18, (3, 8, 6, .4))
            lit(img, lambda d: d.rounded_rectangle([hx - 14, y - 52, hx + 22, y - 12], 16, fill=(255, 232, 214)), 8, None)
            return
        if t < f:
            bg(img, 'ar', archive_plate)
        if t < c:
            an = P(img, HIST, CX, 2160, t, expr='think', talk=False, arm_l=30, arm_r=140 + 10 * math.sin(t * 10), scale=1.26, look_dir=.8 if t < b else -.6)
            desk(img, 1590)
            pile(img, 230, 1592, 7, 2)
            pile(img, 1080, 1592, 4, 4)
            hold(img, an['hand_r'], 440, -12 + 8 * math.sin(t * 10), False, fist=(246, 208, 178), s=1.26)
            return
        if t < f:
            u = ease_in_out(u_(t, c + .05, f - c - .18))
            an = P(img, HIST, 330, 2140, t, expr='shocked' if t >= e else 'think', arm_l=150, arm_r=9, scale=1.02, look_dir=.3)
            an2 = P(img, BOY, 990, 2140, t, expr='shocked', arm_l=9, arm_r=150, scale=1.02, look_dir=-.3, phase=1)
            y = 1670 + 280 * u
            jy = 10 * math.sin(t * 50) * (u < 1)
            flip_year(img, str(int(y)) if u < 1 else '1950s', CX, 730 + jy)
            return
        bg(img, 'fif', fifties_plate)
        tv = memo('tv', self.tv)
        floor_shadow(img, CX, 1690, 420, .4)
        drop(img, tv, CX - tv.width / 2, 610 + 20 * math.sin((t - f) * 30) * math.exp(-(t - f) * 9), (14, 26, 18, .45))
        for k in range(3):
            o = Ov(img, 0, 700, PW, 1500)
            o.d.arc([CX - 560 - 60 * k, 860 - 700, CX - 460, 1360 - 700], 130, 230, fill=(255, 255, 255, 200 - 50 * k), width=12)
            o.commit()
        a1 = P(img, GIRL, 300, 2570, t, expr='shocked', arm_l=40, arm_r=9, scale=.95, look_dir=.4)
        a2 = P(img, GRAN, 1010, 2570, t, expr='happy', arm_l=9, arm_r=40, scale=.95, look_dir=-.4, phase=1.2)

    def tv(self):
        w = 960
        im = tv_set(w).copy()
        h = w * .74
        y = h * .34
        scr = village_plate().resize((int(w * .65), int(w * .65 * PH / PW))).crop((0, 380, int(w * .65), 380 + int(h * .76)))
        leader(scr, 190, 700, .3, .56, expr='happy', arm_l=30, arm_r=110)
        put_cane(scr, cane(360, 1, False), 440, 280)
        arr = np.array(scr.convert('RGB')).astype(np.float32)
        g = arr.mean(2, keepdims=True)
        arr = g * np.array([1.06, 1.0, .86])
        arr[::6] *= .8
        m = Image.new('L', scr.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, scr.width - 1, scr.height - 1], 90, fill=235)
        im.paste(Image.fromarray(np.clip(arr * 1.12, 0, 255).astype(np.uint8)), (int(w * .08), int(y + h * .12)), m)
        o = Ov(im, 0, 0, im.width, im.height)
        o.d.polygon([(w * .16, y + h * .2), (w * .30, y + h * .2), (w * .18, y + h * .6), (w * .12, y + h * .6)], fill=(255, 255, 255, 60))
        o.commit(4)
        return im


# 5 ----- Truth is, nobody knows for sure. But the best guess is super simple: a hook hangs on a tree!
def hang(img, x, y, H, rot, br_y, face=None, clip=True):
    """Cane hanging by its hook from the branch at (x, y)."""
    sp = cane(H, 1.0, True, face)
    R, r = H * .155, H * .052
    px, py = r + 6 + R, r + 6 + r          # inner top of the arch in the sprite
    big = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    a = math.radians(rot)
    dx, dy = px - sp.width / 2, py - sp.height / 2
    ox, oy = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
    drop(img, big, x - ox - big.width / 2, y - oy - big.height / 2, (18, 26, 16, .42))


BRY = 780


def branch(img, front=None):
    sp = branch_sprite(1400, 3, 300)
    if front is None:
        drop(img, sp, -40, BRY - 306, (10, 24, 16, .4))
    else:
        x0, x1 = front
        cr = sp.crop((x0 + 40, 0, x1 + 40, sp.height)).copy()
        m = np.array(cr).copy()
        n = m.shape[1]
        k = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 26, 0, 1)
        rng = np.random.default_rng(1)
        kv = np.clip((390 - np.arange(m.shape[0])) / 40, 0, 1)[:, None]
        m[..., 3] = (m[..., 3] * k[None, :] * kv).astype(np.uint8)
        paste_at(img, Image.fromarray(m), x0, BRY - 306)


class C5(_X):
    def tms(self):
        return W_(self, 'nobody') - .05, W_(self, 'for') - .05, W_(self, 'But') - .06, W_(self, 'guess') - .05, W_(self, 'super') - .06, W_(self, 'a') - .08, W_(self, 'hangs') - .02, W_(self, 'tree') - .10

    def shots(self):
        a, b, c, e, f, g, h, i = self.tms()
        return [(0, 1.5, 1.55, 340, 1210), (a, 1.0, 1.06, CX, 1200), (b, 1.42, 1.5, 950, 1190), (c, 1.0, 1.05, CX, 1180), (e, 1.36, 1.44, 560, 1240), (f, 1.0, 1.08, CX, 1080), (g, 1.0, 1.06, CX, 1080), (h, 1.3, 1.42, 640, 950), (i, 1.0, 1.14, CX, 1130)]

    def events(self):
        a, b, c, e, f, g, h, i = self.tms()
        return [(.02, 'bloop', .3), (a, 'pop', .3), (b, 'squeak', .25), (c, 'swipe', .3), (e, 'ding', .4), (f, 'swipe', .3), (f + .5, 'wind', .3), (f + .85, 'thud', .3), (g, 'whoosh', .3), (h, 'bigpop', .4), (h + .1, 'chime', .4), (i, 'swipe', .3), (i + .06, 'ding', .35)]

    def plate(self):
        return cozy_plate(0)

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i = self.tms()
        if t < c:
            s = 8 * math.sin(t * 9)
            for k, (look, x, fl, sc, ex) in enumerate(((DAD, 660, 2060, 1.02, 'think'), (HIST, 300, 2190, 1.08, 'nervous'), (GRAN, 1000, 2190, 1.08, 'think'))):
                P(img, look, x, fl, t, expr=ex, arm_l=52 + s if k == 1 else 10, arm_r=52 + s if k == 2 else 10, scale=sc, phase=k, look_dir=(.7, .5, -.7)[k] * math.cos(t * 3 + k))
            return
        if t < i:
            bg(img, 'br', branch_plate)
            branch(img)
            drop(img, bauble(100), 60, BRY + 30, (10, 20, 12, .4))
            drop(img, bauble(84, (236, 186, 70)), 1060, BRY + 40, (10, 20, 12, .4))
        if t < f:
            an = P(img, GIRL, 520, 2230, t, expr='think' if t < e else 'happy', arm_l=30, arm_r=140 if t >= e else 60, scale=1.14, look_dir=.5)
            hat_on(img, an, 1.14)
            bulb_idea(img, 960, 1080, t, e, 1.25)
            return
        if t < g:
            # a straight stick can't hang: it tips off the branch
            q = t - f
            w = 10 * math.sin(q * 26) * (q < .42)
            fall = max(0, q - .42)
            put_cane(img, cane(780, 0), 640 + 120 * fall, BRY - 70 + 2600 * fall * fall, 1, 90 + w - 220 * fall)
            an = P(img, GIRL, 300, 2590, t, expr='shocked' if q > .42 else 'happy', arm_l=150, arm_r=9, scale=1.0, look_dir=.6)
            a2 = P(img, BOY, 1010, 2590, t, expr='shocked' if q > .42 else 'happy', arm_l=9, arm_r=150, scale=1.0, look_dir=-.6)
            hats(img, (an, 1.0))
            return
        if t < i:
            u = ease_out(u_(t, g, h - g))
            rot = 46 * (1 - u) if t < h else 17 * math.sin((t - h) * 9) * math.exp(-(t - h) * 1.7)
            hang(img, 640 + 420 * (1 - u), BRY - 26 - 620 * (1 - u) ** 1.5, 900, rot, BRY)
            if t >= h - .05:
                twinkles(img, 700, BRY + 60, 460, t, 10, 7)
            return
        bg(img, 'cz1', lambda: cozy_plate(0))
        full_tree(img, t, i)
        an = P(img, GIRL, 170, 2500, t, expr='happy', arm_l=30, arm_r=165 + 6 * math.sin(t * 12), scale=.86, look_dir=.8)
        a2 = P(img, BOY, 1130, 2500, t, expr='happy', arm_l=165 + 6 * math.sin(t * 12), arm_r=30, scale=.86, look_dir=-.8, phase=1)
        hats(img, (an, .86))
        hat_on(img, a2, .86, flip=True)


def full_tree(img, t, t0):
    sp = memo('bigtree', lambda: tree_sprite(True, 1.16))
    floor_shadow(img, CX, 2030, 420, .5)
    paste_at(img, sp, int(CX - sp.width / 2), int(2060 - sp.height + 116))
    for k, (x, y, H) in enumerate(((600, 760, 190), (760, 900, 210), (500, 1000, 220), (690, 1110, 240), (420, 1240, 250), (880, 1230, 250), (600, 1370, 270), (320, 1500, 280), (980, 1500, 280), (780, 1560, 290), (500, 1640, 290))):
        u = ease_back(u_(t, t0 + .03 * k, .16), 2)
        if u > 0:
            put_cane(img, cane(H), x, y, max(.05, u), 9 * math.sin(t * 5 + k))


# 6 ----- And that hook was a nightmare to make. Workers bent every cane by hand,
def tray(img, y, t, n=5, H=360, bends=None, faces=None, hop=None):
    for k in range(n):
        x = 180 + k * (936 / (n - 1))
        b = 1.0 if bends is None else bends[k]
        dy = 0 if hop is None else hop(k)
        sp = cane(H, b, True, None if faces is None else faces[k])
        floor_shadow(img, x, y + 6, H * .2, .35)
        put_cane(img, sp, x + 20, y - sp.height / 2 - dy)


class C6(_X):
    def tms(self):
        return W_(self, 'nightmare') - .08, W_(self, 'make') - .08, W_(self, 'Workers') - .06, W_(self, 'bent') - .06, W_(self, 'cane') - .06, W_(self, 'hand') - .10

    def shots(self):
        a, b, c, e, f, g = self.tms()
        return [(0, 1.0, 1.08, CX, 1100), (a, 1.4, 1.55, 600, 960), (b, 1.0, 1.05, CX, 1120), (c, 1.0, 1.06, CX, 1130), (e, 1.0, 1.10, CX, 1080), (f, 1.12, 1.2, CX, 1040), (g, 1.36, 1.46, 420, 1120)]

    def hits_(self):
        return (self.tms()[0] + .05,)

    def events(self):
        a, b, c, e, f, g = self.tms()
        return [(.02, 'wind', .4), (a, 'boom', .4), (a + .05, 'squeak', .3), (b, 'swipe', .3), (c, 'swipe', .3), (c + .1, 'sizzle', .3), (e, 'squeak', .35), (f, 'squeak', .35), (f, 'swipe', .25), (g, 'bloop', .3)]

    def plate(self):
        return works_plate(1)

    def dyn(self, img, t):
        a, b, c, e, f, g = self.tms()
        if t < c:
            sc = t >= a
            j = 9 * math.sin(t * 60) if sc else 0
            glow_at(img, 620, 1000, 620, (255, 90, 90), .45 + .15 * math.sin(t * 20))
            put_cane(img, cane(1250, 1, True, 'scared' if sc else 'sad', (.4 * math.sin(t * 9), 0), fat=1.25), 640 + j, 1220)
            if t >= b:
                # shadowy bent rejects crowd in
                for k, (x, bd) in enumerate(((150, .35), (330, 1.5), (960, .15), (1150, 1.35))):
                    u = ease_back(u_(t, b + .05 * k, .2), 1.6)
                    put_cane(img, cane(760, bd, True, 'scared'), x, 1480 + 700 * (1 - u), 1, (-14, 8, -9, 14)[k] + 5 * math.sin(t * 12 + k))
            return
        bg(img, 'wk', works_plate)
        if t < e or t >= g:
            tired = t >= g
            a1 = P(img, WORK_A, 370, 2050, t, expr='nervous' if tired else 'think', arm_l=30, arm_r=40 + 14 * math.sin(t * 16), scale=1.1, look_dir=.5)
            a2 = P(img, WORK_B, 940, 2050, t, expr='nervous', arm_l=40 + 14 * math.sin(t * 16 + 2), arm_r=30, scale=1.1, look_dir=-.5, phase=1.5)
            sweat(img, a1['head'][0] + 150, a1['head'][1] - 60, t)
            sweat(img, a2['head'][0] - 150, a2['head'][1] - 60, t + .3)
            bench(img, 1480)
            u = clamp01((t - c) / 1.0)
            tray(img, 1660, t, 5, 270, [clamp01(u * 5 - k) if not tired else 1 for k in range(5)])
            steamy(img, t)
            return
        bg(img, 'wkb', lambda: dof(works_plate(), PH, 9, 0))
        if t < f:
            bend_close(img, t, ease_in_out(u_(t, e + .03, f - e - .08)))
        else:
            bend_close(img, t, ease_in_out(u_(t, f + .02, g - f - .08)), skin=(150, 98, 64), sleeve=(230, 150, 90))
        steamy(img, t)


def steamy(img, t):
    for k in range(5):
        q = (t * .9 + k / 5) % 1
        glow_at(img, 260 + 200 * k + 30 * math.sin(t * 3 + k), 1450 - 620 * q, int(60 + 60 * q), (255, 255, 255), round(.35 * math.sin(math.pi * q), 1))


# 7 ----- and at one Georgia factory, about one in five snapped!
class C7(_X):
    def tms(self):
        return W_(self, 'Georgia') + .15, W_(self, 'about') - .10, W_(self, 'one', 1) - .06, W_(self, 'five') - .04, W_(self, 'snapped') - .02

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0, 1.0, 1.06, CX, 1160), (a, 1.5, 1.62, 640, 770), (b, 1.0, 1.05, CX, 1160), (c, 1.35, 1.42, CX, 1240), (e, 1.0, 1.04, CX, 1160), (f, 1.24, 1.42, CX, 1140)]

    def hits_(self):
        return (self.tms()[4] + .04,)

    def events(self):
        a, b, c, e, f = self.tms()
        return [(.02, 'whoosh', .25), (a, 'pop', .35), (b, 'swipe', .3), (b + .08, 'pop', .25), (b + .16, 'pop', .25), (b + .24, 'pop', .25), (c, 'squeak', .3), (f, 'crack', .6), (f + .03, 'thud', .4)]

    def plate(self):
        return outside_plate()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < b:
            for k in range(6):
                q = (t * .45 + k / 6) % 1
                glow_at(img, 985 + 170 * q, 400 - 420 * q, int(60 + 110 * q), (255, 255, 255), round(.8 * math.sin(math.pi * min(1, q + .12)), 1))
            a1 = P(img, WORK_A, 440, 2130, t, expr='happy', arm_l=150 + 14 * math.sin(t * 14), arm_r=8, scale=1.0)
            P(img, OWNER, 850, 2130, t, expr='happy', arm_l=8, arm_r=150 + 14 * math.sin(t * 14), scale=1.0, phase=1)
            chip_at(img, 'ALBANY, GEORGIA', 600 if t >= a else CX, 530 if t >= a else 480, t, .15)
            return
        bg(img, 'wk', works_plate)
        a1 = P(img, WORK_B, CX, 1720, t, expr='nervous' if t < f else 'shocked', arm_l=30 if t < f else 150, arm_r=30 if t < f else 150, scale=1.0)
        bench(img, 1500)
        Y, H = 1615, 480
        for k in range(5):
            x = 170 + k * 226
            u = ease_back(u_(t, b + .06 * k, .2), 1.6)
            if u <= 0:
                continue
            fc = 'happy' if t < c else ('scared' if (t >= f or k == 2) else 'sad')
            floor_shadow(img, x, Y + 4, 110, .4)
            if k == 2 and t >= f:
                q = t - f
                lo = cane(H, 1, True, None, cut=(0, .50), fat=1.2)
                hi = cane(H, 1, True, None, cut=(.53, 1), fat=1.2)
                put_cane(img, lo, x, Y - lo.height / 2, 1, 5 * math.sin(q * 30) * math.exp(-q * 5))
                put_cane(img, hi, x + 80 + 260 * q, Y - 400 - 1100 * q + 2100 * q * q, 1.12, -420 * q)
                for j in range(16):
                    an = j * 2.4
                    v = 500 + 60 * (j % 7)
                    px, py = x + math.cos(an) * v * q, Y - 260 + math.sin(an) * v * q + 900 * q * q
                    r = 9 + 5 * (j % 3)
                    lit(img, lambda d: d.polygon([(px - r, py), (px, py - r * 1.5), (px + r, py + r * .5)], fill=(222, 30, 48) if j % 2 else (255, 250, 246)), 5, (2, 5, 4, .3))
                if q < .16:
                    d = ImageDraw.Draw(img)
                    pts = [(x + math.cos(j * .3927) * (250 if j % 2 else 120), Y - 260 + math.sin(j * .3927) * (250 if j % 2 else 120)) for j in range(16)]
                    d.polygon(pts, fill=(255, 226, 80))
                    pts = [(x + math.cos(j * .3927) * (150 if j % 2 else 76), Y - 260 + math.sin(j * .3927) * (150 if j % 2 else 76)) for j in range(16)]
                    d.polygon(pts, fill=(255, 255, 255))
                continue
            j = 6 * math.sin(t * 50) if (k == 2 and t >= e) else 0
            hp = 40 * abs(math.sin(t * 9 + k)) if t < c else 0
            sp = cane(H, 1, True, fc, (((2 - k) * .5) if t >= c else 0, 0), fat=1.2)
            put_cane(img, sp, x + 24 + j, Y - sp.height / 2 - hp - 900 * max(0, 1 - u))


# 8 ----- Then the owner's brother-in-law, a priest, invented a machine to bend them.
def broken_pile(img, cx, base, n=16, seed=2, H=360):
    rng = np.random.default_rng(seed)
    for k in range(n):
        x = cx + rng.normal(0, 150)
        y = base - 30 - rng.uniform(0, 150) * max(0, 1 - abs(x - cx) / 330)
        a, b = ((0, .42), (.45, 1), (.2, .6))[k % 3]
        put_cane(img, cane(H, 1, True, cut=(a, b)), x, y, 1, rng.uniform(40, 140))


def priest(img, x, fl, t, s, **kw):
    an = P(img, PRIEST, x, fl, t, scale=s, **kw)
    collar(img, an, s)
    return an


def machine(img, x, y, w, t, bendk, sp_=None):
    j = 4 * math.sin(t * 47)
    m = bender(w)
    x0, y0 = x - w / 2 + j, y
    drop(img, m, x0, y0, (14, 26, 18, .5))
    h = m.height
    # needle
    d = ImageDraw.Draw(img)
    a = -2.6 + 1.4 * abs(math.sin(t * 7))
    cx, cy = x0 + w * .815, y0 + h * .365
    d.line([(cx, cy), (cx + math.cos(a) * w * .062, cy + math.sin(a) * w * .062)], fill=INK, width=9)
    # window: cane being bent round a roller
    H = w * .285
    sp, o = _cane(H * .55, H * .155, H * .055, round(bendk, 2), True, (0, 1))
    bx, by = x0 + w * .30, y0 + h * .585
    gear(img, x0 + w * .30 + H * .155, y0 + h * .585 - H * .56, H * .10, t * 9, (214, 220, 230))
    drop(img, sp, bx + o[0], by + o[1], (5, 9, 6, .5))
    e = cane_pts(H * .55, H * .155, bendk)[-4]
    lit(img, lambda q: q.ellipse([bx + e[0] - 5, by + e[1] - 34, bx + e[0] + 63, by + e[1] + 34], fill=(226, 176, 80)), 26, (3, 8, 6, .4), light=.6)
    gear(img, x0 + w * .53, y0 + h * .50, w * .062, t * 7)
    gear(img, x0 + w * .60, y0 + h * .37, w * .05, -t * 8.6 + .3, (200, 110, 70))


class C8(_X):
    def tms(self):
        return W_(self, 'brother-in-law') - .06, W_(self, 'priest') - .12, W_(self, 'invented') - .06, W_(self, 'machine') - .10, W_(self, 'bend') - .10

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0, 1.1, 1.18, 480, 1130), (a, 1.0, 1.06, CX, 1150), (b, 1.42, 1.54, 880, 1120), (c, 1.0, 1.1, CX, 1150), (e, 1.0, 1.06, CX, 1080), (f, 1.32, 1.42, CX, 1200)]

    def hits_(self):
        return (self.tms()[3] + .1,)

    def events(self):
        a, b, c, e, f = self.tms()
        return [(.05, 'bloop', .3), (a, 'whoosh', .3), (a + .2, 'pop', .3), (b, 'ding', .35), (c, 'swipe', .3), (c + .1, 'tick', .5), (c + .25, 'tick', .5), (c + .4, 'tick', .5), (e, 'thud', .45), (e + .1, 'chime', .35), (f, 'swipe', .25), (f + .08, 'squeak', .35)]

    def plate(self):
        return works_plate()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < c:
            P(img, OWNER, 400, 2060, t, expr='sad' if t < a + .3 else 'shocked', arm_l=40, arm_r=60 if t < a else 40, scale=1.12, look_dir=.8 if t >= a else .2)
            if t < a:
                sweat(img, 560, 1010, t)
            else:
                u = ease_back(u_(t, a, .28), 1.3)
                priest(img, 900 + 700 * (1 - u), 2060, t, 1.12, expr='happy', talk=t < b and talk_frame(t), arm_l=36, arm_r=140 + 14 * math.sin(t * 13), look_dir=-.6)
            u = ease_back(u_(t, a + .3, .24), 2)
            if t >= a + .3:
                put(img, memo('fam', self.fam), 650, 640, max(.05, u), 3 * math.sin(t * 6))
            bench(img, 1520)
            memo('bp', lambda: 1)
            pl = memo('bpl', self.pl)
            paste_at(img, pl, 0, 1200)
            if t >= b:
                twinkles(img, 890, 1010, 360, t, 7, 11)
            return
        if t < e:
            priest(img, CX, 2010, t, 1.14, expr='think' if t < c + .3 else 'happy', arm_l=70 + 40 * math.sin(t * 22), arm_r=130, look_dir=-.5)
            bench(img, 1500)
            paste_at(img, memo('bpl', self.pl), 200, 1190)
            bp = memo('blue', self.blue)
            drop(img, bp, 850 - bp.width / 2 - 20, 420, (8, 16, 12, .5))
            gear(img, 1010, 1470, 110, t * 5)
            gear(img, 1160, 1560, 76, -t * 7 + .2, (200, 110, 70))
            sparks(img, 340, 1430, (t - c) % .3, 0, 14, 420)
            glow_at(img, 340, 1430, 150, (255, 210, 110), .5 + .4 * math.sin(t * 60))
            bulb_idea(img, 230, 760, t, c + .28, .9)
            return
        if t < f:
            priest(img, 1150, 1560, t, .92, expr='happy', arm_l=30, arm_r=165 + 14 * math.sin(t * 14), look_dir=-.7)
            P(img, OWNER, 150, 1560, t, expr='shocked', arm_l=165, arm_r=30, scale=.92, look_dir=.7, phase=1)
        bench(img, 1500)
        k = ((t - e) * 1.9) % 1
        u = ease_back(u_(t, e - .02, .2), 1.4)
        if t >= f:
            k = clamp01((t - f - .03) / .24)
        machine(img, CX, 640 - 300 * (1 - u), 1040, t, ease_in_out(k))
        if t >= f + .27:
            twinkles(img, 500, 990, 230, t, 8, 5)

    def fam(self):
        im = Image.new('RGBA', (640, 520), (0, 0, 0, 0))
        lit(im, lambda d: d.rounded_rectangle([10, 10, 630, 510], 26, fill=(214, 164, 70)), 22, None, light=.6)
        ph = Image.new('RGBA', (540, 420), (246, 220, 196))
        lit(ph, lambda d: [d.ellipse([k * 90 - 40, -50, k * 90 + 60, 50], fill=(236, 120, 140) if k % 2 else (255, 246, 240)) for k in range(7)], 16, None)
        P(ph, OWNER, 120, 730, .3, expr='happy', arm_l=9, arm_r=9, scale=.60)
        P(ph, dict(PRESETS['woman'], skin='light', hair='long', hair_color=(66, 46, 36), top=(255, 252, 250)), 275, 700, .1, expr='happy', arm_l=9, arm_r=9, scale=.56)
        priest(ph, 430, 730, .5, .60, expr='happy', arm_l=9, arm_r=9)
        im.paste(ph, (50, 50))
        return im

    def pl(self):
        im = Image.new('RGBA', (PW, 500), (0, 0, 0, 0))
        broken_pile(im, 440, 390, 20)
        return im

    def blue(self):
        im = Image.new('RGBA', (820, 330), (0, 0, 0, 0))
        lit(im, lambda d: d.polygon([(60, 20), (760, 20), (815, 320), (5, 320)], fill=(48, 100, 180)), 10, None)
        d = ImageDraw.Draw(im)
        for k in range(1, 9):
            d.line([(60 + 78 * k, 24), (5 + 90 * k, 316)], fill=(84, 136, 210), width=3)
        for y in (80, 140, 200, 260):
            d.line([(50 - (y - 20) * .18, y), (770 + (y - 20) * .18, y)], fill=(84, 136, 210), width=3)
        d.arc([210, 70, 370, 230], 180, 360, fill=(255, 255, 255), width=14)
        d.line([(217, 150), (200, 290)], fill=(255, 255, 255), width=14)
        d.line([(363, 150), (366, 200)], fill=(255, 255, 255), width=14)
        d.ellipse([480, 80, 640, 220], outline=(255, 255, 255), width=8)
        d.ellipse([540, 130, 580, 170], outline=(255, 255, 255), width=8)
        d.line([(400, 150), (470, 150)], fill=(255, 255, 255), width=8)
        d.polygon([(470, 136), (470, 164), (494, 150)], fill=(255, 255, 255))
        return im


# 9 ----- Soon, they were making hundreds of thousands a day.
def mountain():
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    rng = np.random.default_rng(12)
    it = []
    for k in range(230):
        x = rng.uniform(-60, PW + 60)
        top = 1330 + 420 * (abs(x - CX) / 700) ** 1.6
        it.append((top + rng.uniform(0, 1) ** .7 * (PH - top), x))
    for y, x in sorted(it):
        put_cane(im, cane([300, 340, 380][int(rng.integers(0, 3))], green=rng.random() < .16), x, y, 1, rng.uniform(0, 360))
    return im


class C9(_X):
    def tms(self):
        return W_(self, 'they') - .05, W_(self, 'making') + .05, W_(self, 'hundreds') - .06, W_(self, 'thousands') - .06, W_(self, 'day') - .10

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0, 1.0, 1.05, CX, 1090), (a, 1.0, 1.05, CX, 1090), (b, 1.42, 1.5, 420, 1330), (c, 1.0, 1.05, CX, 1150), (e, 1.0, 1.08, CX, 1180), (f, 1.3, 1.42, 700, 1010)]

    def events(self):
        a, b, c, e, f = self.tms()
        return [(.02, 'whoosh', .25)] + [(.1 + .12 * k, 'pop', .3) for k in range(8)] + [(c, 'rustle', .45), (c + .1, 'riser', .25), (e, 'party', .35), (e + .05, 'pop', .3), (f, 'swipe', .25)]

    def plate(self):
        return works_plate()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < c:
            machine(img, CX + 40, 430, 860, t, ease_in_out((t * 3.2) % 1))
            for y, sp_, H in ((1420, 620, 330), (1830, 820, 420)):
                conv(img, y, t, sp_)
                n = 9
                for k in range(n):
                    x = ((k * 180 + t * sp_) % (n * 180)) - 150
                    s = cane(H)
                    put_cane(img, s, x, y - s.height / 2 + 12 - 10 * abs(math.sin(t * 16 + k)))
            return
        for k in range(26):
            q = (t * 1.3 + k * .381) % 1
            put_cane(img, cane(230 + 60 * (k % 3), green=k % 6 == 0), (k * 223) % PW, -200 + 1800 * q, 1, 360 * q * (1 if k % 2 else -1) + k * 40, shadow=False)
        if t < e:
            m = memo('mt', mountain)
            u = ease_out(u_(t, c, e - c))
            paste_at(img, m, 0, int(900 * (1 - u)))
        else:
            for k, (fn, x, y, s) in enumerate(((OWNER, 300, 1880, .92), (WORK_A, 960, 1880, .92))):
                P(img, fn, x, y - 40 * abs(math.sin(t * 9 + k)), t, expr='happy', arm_l=150 + 14 * math.sin(t * 15), arm_r=150 - 14 * math.sin(t * 15), scale=s, phase=k)
            an = priest(img, CX, 1700 - 30 * abs(math.sin(t * 9 + 2)), t, 1.0, expr='happy', arm_l=150, arm_r=150 + 10 * math.sin(t * 13))
            hold(img, an['hand_r'], 420, -8 + 8 * math.sin(t * 13), fist=(246, 208, 178), s=1.0)
            paste_at(img, memo('mt', mountain), 0, 30)
        if t >= e:
            confetti(img, t, e, 60)


def conv(img, y, t, speed):
    lit(img, lambda d: d.rounded_rectangle([-40, y, PW + 40, y + 84], 30, fill=(66, 70, 84)), 26, (0, 20, 14, .5))
    d = ImageDraw.Draw(img)
    for k in range(-1, 15):
        x = k * 100 + (t * speed) % 100
        d.line([(x, y + 4), (x - 12, y + 22)], fill=(40, 42, 54), width=9)
    for k in range(8):
        x = 70 + k * 172
        lit(img, lambda q: q.ellipse([x - 28, y + 26, x + 28, y + 80], fill=(176, 182, 196)), 14, None)
        a = t * 9 + k
        d.line([(x - 18 * math.cos(a), y + 53 - 18 * math.sin(a)), (x + 18 * math.cos(a), y + 53 + 18 * math.sin(a))], fill=(90, 96, 110), width=7)


# 10 ---- So when you see one on the tree, ask your family: (loops into the question)
class C10(_X):
    def tms(self):
        fam = [w for w in self.words if w['w'].startswith('family')][0]
        return W_(self, 'see') - .04, W_(self, 'tree') - .06, W_(self, 'ask') - .06, W_(self, 'family') - .06, fam['t1'] + .04

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0, 1.0, 1.08, CX, 1140), (a, 1.16, 1.24, 660, 1130), (b, 1.0, 1.08, CX, 1130), (c, 1.0, 1.05, CX, 1230), (e, 1.42, 1.52, 920, 1220), (f, 1.22, 1.0, CX, 1120)]

    def events(self):
        a, b, c, e, f = self.tms()
        return [(.05, 'chime', .3), (a, 'pop', .3), (b, 'swipe', .3), (c, 'swipe', .3), (e, 'pop', .3), (e + .1, 'squeak', .25), (f, 'swipe', .3)]

    def plate(self):
        return branch_plate()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < b:
            branch(img)
            drop(img, bauble(100), 60, BRY + 30, (10, 20, 12, .4))
            hang(img, 640, BRY - 26, 900, 9 * math.sin(t * 5), BRY)
            drop(img, bauble(84, (236, 186, 70)), 1060, BRY + 40, (10, 20, 12, .4))
            twinkles(img, 700, BRY + 100, 460, t, 8, 7)
            u = ease_back(u_(t, 0, .25), 1.4)
            a1 = P(img, GIRL, 240, 2600 + 500 * (1 - u), t, expr='happy', arm_l=30, arm_r=165, scale=1.05, look_dir=.8)
            a2 = P(img, BOY, 1080, 2600 + 500 * (1 - u), t, expr='shocked', arm_l=165, arm_r=30, scale=1.05, look_dir=-.8, phase=1)
            hats(img, (a1, 1.05))
            hat_on(img, a2, 1.05, flip=True)
            return
        if t < c:
            bg(img, 'cz1', lambda: cozy_plate(0))
            full_tree(img, t, b - 1)
            return
        bg(img, 'cz', cozy_plate)
        if t < f:
            sh = t >= e
            for k, (look, x, fl, s, ex) in enumerate(((DAD, 790, 2010, 1.0, 'think'), (GRAN, 1090, 2130, 1.04, 'shocked' if sh else 'think'))):
                P(img, look, x, fl, t, expr=ex, arm_l=10, arm_r=(52 if k else 24) if sh else 10, scale=s, phase=k, look_dir=-.8)
            an = P(img, GIRL, 270, 2160, t, expr='happy', talk=talk_frame(t), arm_l=30, arm_r=158, scale=1.08, look_dir=.8)
            hat_on(img, an, 1.08)
            hold(img, an['hand_r'], 430, 6 * math.sin(t * 9), fist=(226, 170, 125), s=1.08)
            return
        hero(img, t, None, ('shocked', 'think'))


SCENES = [C0, C1, C2, C3, C4, C5, C6, C7, C8, C9, C10]

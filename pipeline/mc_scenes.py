"""Why Do Some Old Teacups Have a Secret Shelf? - 11 scenes. A ray-traced mustache cup is the star."""
import math
import numpy as np
from PIL import Image, ImageDraw
from engine import *
from base_scenes import CX
from scenes import xmark, sparks, ering, sweat, chip_at
from kk_scenes import W_, twinkles, speech
from xb_scenes import _X
from mc_assets import *
from cc_scenes import heart
from cc_assets import bulb_idea


def bg(img, k, fn):
    img.paste(memo(k, fn), (0, 0))


def talk_(t):
    return int(t * 8) % 2 == 0


def burst(img, x, y, t, t0, n=10, R=330, col=(255, 226, 90)):
    q = t - t0
    if 0 <= q < .4:
        lit(img, lambda d: [d.polygon([(x + math.cos(a) * R * (q * 1.25 + .75), y + S_(a) * R * (q * 1.25 + .75)), (x + math.cos(a + .07) * R * (.5 + q), y + S_(a + .07) * R * (.5 + q)), (x + math.cos(a - .07) * R * (.5 + q), y + S_(a - .07) * R * (.5 + q))], fill=col) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]], 8, None, light=.5)


ELEV = 50
WOOD = (150, 88, 54)


def table_top(img):
    table(img, 860, WOOD)


def hero_cup(img, t, item=None, dy=0, rot=0, s=1.0, tea=.62):
    table_top(img)
    f = cupat(img, 625, 1120 + dy, 1330, ELEV, rot=rot, s=s, tea=tea)
    if item:
        item(img, f)
    return f


# ---- the hook composition (also the last frame, so the video loops)
def hero(img, t, ring=0.02, ex=('shocked', 'think')):
    pt = 7 * S_(t * 9)
    hero_cup(img, t, dy=75, rot=1.2 * S_(t * 5), s=.96)
    ering(img, 625, 1160, 462, 228, t + .3, ring, (255, 214, 50), 26)
    P(img, GIRL, 190, 2575, t, expr=ex[0], arm_l=30, arm_r=156 + pt, scale=1.02, look_dir=.7)
    P(img, BOY, 1085, 2575, t, expr=ex[1], arm_l=152 - pt, arm_r=30, scale=1.02, look_dir=-.8, phase=1.4)


def pointer(img, x, y, rot=0, s=1.0, look='tan', sleeve=(250, 190, 60)):
    """Giant pointing hand coming from the lower right; fingertip at (x, y)."""
    def mk():
        im = Image.new('RGBA', (1000, 1000), (0, 0, 0, 0))
        c = SK[look]
        lit(im, lambda d: d.line([(520, 560), (980, 980)], fill=sleeve, width=230), 100, None)
        lit(im, lambda d: d.line([(500, 540), (640, 680)], fill=dk(sleeve, .85), width=250), 60, (6, 12, 10, .4))
        lit(im, lambda d: d.rounded_rectangle([300, 320, 540, 580], 100, fill=c), 90, (8, 14, 12, .4))
        lit(im, lambda d: [d.line([(130, 130), (380, 390)], fill=c, width=86), d.ellipse([87, 87, 173, 173], fill=c)], 44, (8, 14, 10, .4))
        lit(im, lambda d: [d.rounded_rectangle([290 + 26 * k, 420 + 50 * k, 420 + 26 * k, 492 + 50 * k], 34, fill=c) for k in range(3)], 34, (6, 9, 7, .4))
        lit(im, lambda d: [d.line([(450, 360), (300, 330)], fill=c, width=70), d.ellipse([265, 295, 335, 365], fill=c)], 34, (5, 9, 7, .4))
        lit(im, lambda d: d.polygon([(100, 118), (128, 96), (164, 134), (138, 160)], fill=lt(c, .5)), 10, None)
        return im
    sp = memo(('ptr', look, sleeve), mk)
    if s != 1:
        sp = sp.resize((int(1000 * s), int(1000 * s)), Image.BILINEAR)
    drop(img, sp, x - 105 * s, y - 105 * s, (16, 26, 18, .45))


# 0 ----- Why do some old teacups have a secret shelf inside?
class M0(_X):
    punch = 0.0

    def tms(self):
        return W_(self, 'some') - .05, W_(self, 'teacups') - .06, W_(self, 'have') + .02, W_(self, 'secret') - .06, W_(self, 'shelf') - .08, W_(self, 'inside') - .06

    def shots(self):
        a, b, c, e, f, g = self.tms()
        return [(0, 1.08, 1.22, 630, 1180), (a, 1.0, 1.05, CX, 1150), (b, 1.0, 1.06, CX, 1130), (c, 1.24, 1.32, 630, 1080), (e, 1.1, 1.2, CX, 1130), (f, 1.34, 1.44, 640, 1150), (g, 1.62, 1.95, 632, 1130)]

    def hits_(self):
        return (self.tms()[4] + .12,)

    def events(self):
        a, b, c, e, f, g = self.tms()
        return [(.02, 'chime', .4), (.25, 'pop', .3), (a, 'swipe', .3), (b, 'swipe', .25), (b + .1, 'ding', .3), (c, 'swipe', .25), (e, 'riser', .22), (f, 'pop', .3), (f + .12, 'tick', .5), (f + .3, 'tick', .5), (g, 'swipe', .3)]

    def plate(self):
        return antique_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g = self.tms()
        if t < a:
            hero(img, t)
        elif t < b:
            an = P(img, GIRL, 330, 2230, t, expr='shocked', arm_l=20, arm_r=-30, scale=1.3, look_dir=.9)
            hx, hy = an['head']
            u = ease_back(u_(t, a, .2), 1.7)
            cupat(img, 850, 1200 + 160 * (1 - u), 800, 34, sh=False, rot=4 * S_(t * 9))
            arm_to(img, hx + 135 * 1.3, hy + 200 * 1.3, 840, 1425 + 160 * (1 - u), 1.3, GIRL['top'], SK['tan'], 10)
        elif t < c:
            table_top(img)
            for k, (x, y, s) in enumerate(((290, 1010, 560), (1000, 1010, 560), (645, 1330, 800))):
                q = ease_back(u_(t, b + .07 * k, .2), 1.6)
                cupat(img, x, y - 500 * (1 - q), s, 42, body=(CUPC[1], CUPC[2], TEAL)[k])
        elif t < e:
            hero_cup(img, t)
            twinkles(img, 625, 1080, 520, t, 9, 3)
        elif t < f:
            table_top(img)
            glow_at(img, CX, 1140, 720, (255, 226, 150), .7)
            cupat(img, CX, 1050, 1230, 80, rot=-6 + 10 * u_(t, e, .5))
        else:
            fx = hero_cup(img, t, dy=6 * abs(S_((t - f) * 17)) * (t < f + .5))
            x, y = fx(-.02, .88, .40)
            tap = abs(S_((t - f) * 17)) * 46 if t < g else 20 + 14 * S_(t * 9)
            if t > g:
                glow_at(img, x, y + 60, 330, (255, 246, 190), .55)
            pointer(img, x + 60 + tap, y + 10 + tap, s=1.0)


# 1 ----- A tea strainer? A cookie holder? Nope! It's for your mustache.
class M1(_X):
    def tms(self):
        return W_(self, 'cookie') - .14, W_(self, 'Nope') - .04, W_(self, "It's") - .06, W_(self, 'your') - .04, W_(self, 'mustache') - .10, W_(self, 'mustache') + .32

    def shots(self):
        a, b, c, e, f, g = self.tms()
        return [(0, 1.18, 1.26, 630, 1060), (.55, 1.42, 1.5, 640, 1090), (a, 1.12, 1.2, 630, 1040), (a + .5, 1.36, 1.44, 625, 1050), (b, 1.04, 1.12, CX, 1110), (c, 1.0, 1.06, CX, 1130), (e, 1.12, 1.2, CX, 1130), (f, 1.0, 1.10, 630, 1100), (g, 1.28, 1.40, 625, 1050)]

    def hits_(self):
        return (self.tms()[1], self.tms()[4] + .13)

    def events(self):
        a, b, c, e, f, g = self.tms()
        return [(.02, 'rustle', .35), (.55, 'swipe', .25), (a, 'swipe', .25), (a + .16, 'thud', .3), (a + .5, 'pop', .25), (b, 'buzzer', .3), (c, 'swipe', .3), (e, 'pop', .25), (f + .12, 'thud', .5), (f + .14, 'bigpop', .3), (g, 'chime', .35)]

    def plate(self):
        return antique_plate()

    def leaves(self, img, f, t):
        rng = np.random.default_rng(4)
        L = []
        for k in range(64):
            x, z = rng.uniform(-.62, .62), rng.uniform(.20, .62)
            t0 = rng.uniform(0, .75)
            q = min(1, (t - t0) / .20)
            if q <= 0 or (abs(x) < .33 and .55 < z < .75):
                continue
            X, Y = f(x, .90, z)
            L.append((X + 30 * S_(q * 6) * (1 - q), Y - 700 * (1 - q), rng.uniform(0, 3.1) + 5 * (1 - q), rng.uniform(17, 27), k))
        lit(img, lambda d: [d.polygon([(x + math.cos(a) * r, y + S_(a) * r * .7), (x - S_(a) * r * .34, y + math.cos(a) * r * .3), (x - math.cos(a) * r, y - S_(a) * r * .7), (x + S_(a) * r * .34, y - math.cos(a) * r * .3)], fill=((70, 104, 60), (104, 78, 44), (58, 82, 50))[k % 3]) for x, y, a, r, k in L], 6, (3, 7, 5, .45), light=.4)

    def dyn(self, img, t):
        a, b, c, e, f, g = self.tms()
        if t < a:
            f_ = hero_cup(img, t, tea=.30)
            self.leaves(img, f_, t)
        elif t < b:
            f_ = hero_cup(img, t)
            for k, (x, dl) in enumerate(((-.34, 0), (.34, .12), (0, .3))):
                q = u_(t, a + dl, .17)
                X, Y = f_(x, 1.0 + .16 * (k == 2), .42)
                bo = 34 * abs(S_((t - a - dl - .17) * 16)) * math.exp(-(t - a - dl - .17) * 9) if q >= 1 else 0
                if t > a + dl:
                    put(img, cookie(150), X, Y - 900 * (1 - q) - bo, 1, 12 * k + 200 * (1 - q))
        elif t < c:
            q = t - b
            hero_cup(img, t, dy=-60 * S_(math.pi * min(1, q / .2)), rot=5 * S_(q * 40) * math.exp(-q * 7))
            for k in range(9):
                vx, vy = (-900, 800, -300, 1100, 380, -1200, 620, -560, 100)[k], (1900, 2100, 2500, 1700, 2300, 1600, 2600, 2300, 2700)[k]
                put(img, cookie(150), 630 + vx * q, 940 - vy * q + 2600 * q * q, .8 if k < 5 else .45, 600 * q * (-1) ** k)
            xmark(img, 630, 1050, t, b + .02, 330)
        elif t < f:
            a1 = P(img, BOY, 965, 2140, t, expr='think' if t < e else 'shocked', arm_l=4, arm_r=44 if t < e else 140, scale=1.14, look_dir=-.8, phase=1)
            P(img, GIRL, 335, 2140, t, expr='smile' if t < e else 'shocked', talk=False, arm_l=140 if t > e else 44, arm_r=4, scale=1.14, look_dir=.8 if t < e else 0)
        else:
            q = u_(t, f, .13)
            hit = t - f - .13
            sq = .10 * math.exp(-max(0, hit) * 8) * math.cos(max(0, hit) * 34) if hit > 0 else 0
            f_ = hero_cup(img, t, dy=26 * sq * 5 if hit > 0 else 0)
            X, Y = f_(0, .97, .44)
            if hit > 0:
                burst(img, X, Y, t, f + .13, 14, 760)
            put_stache(img, X, Y - 1100 * (1 - q) - 20 * abs(S_(t * 7)) * (hit > .4), 900, 1.0 - .35 * abs(sq) * 8 * (hit > 0) if hit < .5 else 1 - .12 * abs(S_(t * 9)), 3 * S_(t * 7), face='scared' if hit < .12 else 'happy', look=(.5 * S_(t * 5), .2), shadow=(8, 26, 18, .5))
            if t > g:
                twinkles(img, X, Y - 40, 560, t, 10, 5)


# 2 ----- In the 1800s, big fancy mustaches were a huge deal.
class M2(_X):
    def tms(self):
        return W_(self, '1800s') - .08, W_(self, '1800s') + .62, W_(self, 'big') - .08, W_(self, 'fancy') - .06, W_(self, 'mustaches') - .08, W_(self, 'were') - .06, W_(self, 'huge') - .08, W_(self, 'deal') - .06

    def shots(self):
        a, b, c, e, f, g, h, i = self.tms()
        return [(0, 1.0, 1.12, CX, 1130), (a, 1.0, 1.06, CX, 1140), (b, 1.22, 1.32, CX, 1080), (c, 1.0, 1.06, CX, 1140), (e, 1.0, 1.06, CX, 1140), (f, 1.0, 1.06, CX, 1140), (g, 1.0, 1.05, CX, 1140), (h, 1.0, 1.08, CX, 1130), (i, 1.24, 1.34, CX, 1010)]

    def hits_(self):
        return (self.tms()[6] + .1,)

    def events(self):
        a, b, c, e, f, g, h, i = self.tms()
        return [(.02, 'whoosh', .35), (a, 'ding', .35), (b, 'swipe', .25), (c, 'bloop', .35), (e, 'bloop', .35), (f, 'bloop', .35), (g, 'swipe', .3), (h, 'party', .3), (h + .1, 'thud', .35), (i, 'pop', .3)]

    def plate(self):
        return street_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i = self.tms()
        if t < c:
            u = [ease_back(u_(t, .02 + .09 * k, .24), 1.5) for k in range(3)]
            tip = 26 * abs(S_((t - a) * 6)) if t > a else 0
            for k, (lk, hk, x, fl, s) in enumerate(((GENT2, 'topg', 215, 2060, .98), (GENT3, 'bowler', 1085, 2060, .98), (GENT1, 'top', CX, 2190, 1.18))):
                gent(img, lk, x, fl + 500 * (1 - u[k]), t, s, hk, 1 - .16 * abs(S_(t * 8 + k)), expr='happy', arm_l=24 if k != 0 else 150 - tip, arm_r=24 if k != 1 else 150 - tip, phase=k)
            return
        if t < g:
            k = 0 if t < e else 1 if t < f else 2
            t0 = (c, e, f)[k]
            lk, hk = ((GENT1, 'top'), (GENT3, 'bowler'), (GENT2, 'topg'))[k]
            q = ease_back(u_(t, t0, .2), 2.4)
            big_gent(img, lk, CX, 1120, t, (1, .75, 1)[k] * min(1, q), 2.05, hk, int((330, 390, 440)[k] * (.6 + .4 * q)), expr='smile' if k != 1 else 'wink', look=(0, .6, -.6)[k])
            twinkles(img, CX, 1230, 560, t, 7, 4 + k)
            return
        # trophy stage: best mustache
        bgk = 'rays2'
        bg(img, bgk, lambda: halftone(rays_plate((236, 150, 52), (250, 184, 76), 24, CX, 1050, .1, .4), CX, 1050, a=.24))
        u = ease_back(u_(t, g, .22), 1.6)
        for k, (x, y, hh, lk, c_) in enumerate(((290, 1830, 480, GENT2, (190, 200, 214)), (1006, 1890, 420, GENT3, (206, 140, 90)), (CX, 1700, 620, GENT1, (246, 200, 84)))):
            gent(img, lk, x, y + 300 * (1 - u), t, .84 if k < 2 else .98, None, 1 - .14 * abs(S_(t * 9 + k)), 270 + 60 * (k == 2), expr='happy', arm_l=150 + 14 * S_(t * 13 + k), arm_r=150 - 14 * S_(t * 13 + k), phase=k)
            w = 200 if k < 2 else 215
            lit(img, lambda d: d.rounded_rectangle([x - w, y - 24, x + w, PH + 40], 16, fill=c_), 40, (8, 14, 14, .45), light=.6)
            put(img, outlined(str((2, 3, 1)[k]), 190, (255, 255, 255), 12, dk(c_, .5)), x, y + 170)
        if t >= h:
            confetti(img, t, h, 90)
        if t >= i:
            twinkles(img, CX, 930, 420, t, 9, 3)


# 3 ----- Men shaped them with wax, so they curled up like this.
def tins_table(img):
    table(img, 1120, (120, 70, 44), seed=5)


class M3(_X):
    def tms(self):
        return W_(self, 'shaped') - .08, W_(self, 'with') - .04, W_(self, 'wax') - .08, W_(self, 'so') - .08, W_(self, 'curled') - .06, W_(self, 'like') - .06, W_(self, 'this') - .02

    def shots(self):
        a, b, c, e, f, g, h = self.tms()
        return [(0, 1.0, 1.06, CX, 1140), (a, 1.0, 1.05, CX, 1150), (b, 1.26, 1.34, CX, 1200), (c, 1.08, 1.22, CX, 1060), (e, 1.0, 1.04, CX, 1150), (f, 1.22, 1.32, CX, 1190), (g, 1.0, 1.05, CX, 1130), (h, 1.38, 1.5, CX, 1090)]

    def events(self):
        a, b, c, e, f, g, h = self.tms()
        return [(.02, 'swipe', .25), (a, 'squeak', .25), (a + .25, 'squeak', .25), (c, 'bigpop', .35), (c + .1, 'chime', .3), (e, 'swipe', .25), (f, 'bloop', .4), (f + .14, 'bloop', .35), (g, 'whoosh', .25), (h, 'ding', .4)]

    def plate(self):
        return barber_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h = self.tms()
        if t < a:
            gent(img, GENT1, 850, 2200, t, 1.16, None, .3, expr='smile', arm_l=20, arm_r=20, look_dir=-.6)
            an = gent(img, BARB, 290, 2170, t, 1.12, None, 1, 220, expr='happy', arm_l=20, arm_r=100 + 10 * S_(t * 12), look_dir=.7)
            pole(img, 1180, 560, 1080, t)
            return
        if c <= t < e:
            tins_table(img)
            glow_at(img, CX, 1130, 640, (255, 230, 150), .7)
            u = ease_back(u_(t, c, .2), 2)
            sp = wax_tin(760)
            cup_shadow(img, CX, 1230, 860)
            put(img, sp, CX, 920, max(.2, u), 3 * S_(t * 8))
            put_stache(img, CX - 20, 880 - 60 * abs(S_((t - c) * 8)), 520, .5, 4 * S_(t * 12), face='happy', look=(0, .7), s=max(.2, u))
            twinkles(img, CX, 880, 560, t, 9, 7)
            return
        if t < g:
            if t < c:
                cv = .32 + .10 * S_(t * 16)
            else:
                q = u_(t, f, .22)
                cv = .42 + .58 * ease_back(q, 2.6) if t > f else .42
            x, y = big_gent(img, GENT1, CX, 1090, t, cv, 2.2, None, 330, expr='smile' if t < f else 'proud', arm_l=-30 if t < f else 15, arm_r=-30 if t < f else 15)
            if t < f:                 # two hands twirl the tips
                r = 26
                for s in (-1, 1):
                    hx, hy = x + s * (330 + r * math.cos(t * 17)), y + 95 + r * S_(t * 17)
                    lit(img, lambda d: d.line([(hx, hy), (x + s * 690, y + 560)], fill=GENT1['top'], width=170), 80, (10, 16, 14, .45))
                    lit(img, lambda d: d.line([(hx, hy), (x + s * 470, y + 230)], fill=(250, 250, 250), width=150), 60, (6, 10, 9, .4))
                    fist(img, hx + s * 30, hy + 20, 2.2, SK['light'])
                    lit(img, lambda d: [d.line([(hx + s * 40, hy), (hx - s * 40, hy - 30)], fill=SK['light'], width=54), d.line([(hx + s * 40, hy + 40), (hx - s * 36, hy + 26)], fill=SK['light'], width=54)], 26, (5, 9, 7, .4))
            else:
                for s in (-1, 1):
                    burst(img, x + s * 310, y - 10, t, f + .12, 8, 210)
                twinkles(img, x, y + 60, 520, t, 8, 9)
            return
        # proud pose, full figure with spotlight
        glow_at(img, CX, 1040, 760, (255, 236, 180), .8)
        u = ease_back(u_(t, g, .2), 1.5)
        gent(img, GENT1, CX, 2170 + 300 * (1 - u), t, 1.3, 'top', 1 - .15 * abs(S_(t * 9)), 330, expr='wink' if t > h else 'proud', arm_l=54, arm_r=54, face=None)
        pole(img, 130, 640, 1300, t)
        pole(img, 1166, 640, 1300, t)
        twinkles(img, CX, 1010, 470, t, 9, 2)


# 4 ----- But wax and hot tea? Bad combo! The wax melted, and the whole thing drooped.
def sip_cup(img, x, y, s, t, elev=12, st=True, **kw):
    f = cupat(img, x, y, int(520 * s), elev, sh=False, shelf=False, saucer=False, **kw)
    if st:
        steam(img, x, y - 150 * s, t, 4, 420, .5)
    return f


class M4(_X):
    def tms(self):
        return W_(self, 'hot') - .08, W_(self, 'Bad') - .08, W_(self, 'combo') - .06, W_(self, 'The') - .08, W_(self, 'melted') - .06, W_(self, 'whole') - .08, W_(self, 'drooped') - .08

    def shots(self):
        a, b, c, e, f, g, h = self.tms()
        return [(0, 1.0, 1.06, CX, 1140), (a, 1.12, 1.2, 760, 1080), (a + .45, 1.3, 1.4, 860, 1020), (b, 1.0, 1.06, CX, 1140), (c, 1.36, 1.46, CX, 1010), (e, 1.0, 1.06, CX, 1150), (f, 1.3, 1.4, CX, 1190), (g, 1.0, 1.05, CX, 1150), (h, 1.0, 1.08, CX, 1130), (h + .4, 1.2, 1.28, 600, 1130)]

    def hits_(self):
        return (self.tms()[1] + .05,)

    def events(self):
        a, b, c, e, f, g, h = self.tms()
        return [(.02, 'pop', .3), (a, 'swipe', .25), (a + .08, 'pop', .3), (a + .45, 'sizzle', .25), (b, 'buzzer', .28), (c, 'swipe', .25), (e, 'sizzle', .35), (f, 'splat', .3), (g, 'squeak', .3), (g + .3, 'squeak', .3), (h, 'bloop', .4), (h + .4, 'pop', .3)]

    def plate(self):
        return parlor_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h = self.tms()
        if t < b:
            table(img, 1130, cloth=(120, 170, 210), seed=6)
            u = ease_back(u_(t, .02, .2), 1.7)
            cup_shadow(img, 330, 1240, 520, .4)
            put(img, wax_tin(480), 330, 1090 - 500 * (1 - u), 1, 3 * S_(t * 8))
            if t > a:
                v = ease_back(u_(t, a, .2), 1.7)
                cupat(img, 900, 1130 - 600 * (1 - v), 800, 34, shelf=False, tea=.74)
                steam(img, 880, 960, t, 5, 460, .6, 70)
            put(img, outlined('+', 260, (255, 226, 90), 14), 590, 1010 + 14 * S_(t * 9), ease_back(u_(t, .2, .2), 2))
            return
        if t < e:
            u = ease_back(u_(t, b, .18), 1.6)
            an = gent(img, GENT3, CX, 2170, t, 1.3, 'bowler', .85, 330, expr='shocked' if t < c else 'nervous', arm_l=130 + 8 * S_(t * 14), arm_r=130 - 8 * S_(t * 14), face=None)
            hx, hy = an['head']
            put(img, wax_tin(300), 235, 1230, u, -10)
            cupat(img, 1070, 1260, int(460), 26, sh=False, s=max(.2, u), shelf=False, tea=.72, rot=8)
            steam(img, 1060, 1160, t, 3, 260, .5, 40)
            if t > c:
                sweat(img, hx + 200, hy - 120, t, c)
            return
        if t < h:
            q = u_(t, e + .1, h - e - .25)
            cv = 1 - .92 * ease_in_out(q)
            ex = 'smile' if t < f else 'shocked' if t < g else 'sad'
            x, y = big_gent(img, GENT3, CX, 1050, t, cv, 2.2, 'bowler' if t < 0 else None, 340, expr=ex, look=0, arm_r=-30, wet=1 if t > f else 0, mrot=2 * S_(t * 22) * (q > 0))
            cy = y + 470 - 60 * S_(math.pi * u_(t, e, f - e)) + (230 * ease_in_out(u_(t, g - .05, .3)))
            cupat(img, x, cy, 980, 14, sh=False, shelf=False, saucer=False, tea=.8)
            steam(img, x, cy - 250, t, 5, 560, .55, 110)
            fist(img, x + 420, cy - 20, 2.5, SK['tan'])
            lit(img, lambda d: d.line([(x + 470, cy + 50), (x + 700, cy + 420)], fill=GENT3['top'], width=190), 80, (10, 16, 14, .45))
            if t > e + .3:            # wax drips
                for k in range(6):
                    p = ((t - e) * 1.25 + k / 6) % 1
                    s = -1 if k % 2 else 1
                    sx = x + s * (120 + 40 * (k // 2)) * (1.7 - .55 * q)
                    drip(img, sx, y + 130 + 170 * q + 420 * p * p, 13 + 6 * (k % 3))
            return
        bg(img, 'sadp', lambda: parlor_plate(1))
        u = ease_back(u_(t, h, .22), 1.6)
        an = gent(img, GENT3, 540, 2180, t, 1.36, 'bowler', 0, 340, expr='sad', arm_l=12, arm_r=12, mdy=-4)
        hx, hy = an['hand_r']
        cupat(img, hx + 165, hy + 6, 430, 26, sh=False, tea=.6, shelf=False, saucer=False, flip=True)
        fist(img, hx + 6, hy, 1.36, SK['tan'])
        for k in range(14):
            x = (k * 197 + 60) % PW
            y = (k * 331 + t * 1900) % 2300
            ImageDraw.Draw(img).line([(x, y), (x - 8, y + 60)], fill=(170, 196, 236), width=4)


# 5 ----- So an English potter, probably Harvey Adams, put a little shelf inside the cup.
def wheel(img, x, y, t):
    lit(img, lambda d: d.polygon([(x - 330, y + 40), (x + 330, y + 40), (x + 290, y + 700), (x - 290, y + 700)], fill=(134, 88, 58)), 40, (10, 18, 16, .45))
    lit(img, lambda d: d.rounded_rectangle([x - 380, y, x + 380, y + 70], 16, fill=(164, 110, 72)), 20, (0, 14, 12, .45))
    lit(img, lambda d: d.rectangle([x - 40, y - 40, x + 40, y + 10], fill=(110, 112, 124)), 30, None, light=.6)
    lit(img, lambda d: d.ellipse([x - 230, y - 80, x + 230, y - 10], fill=(150, 152, 164)), 16, (0, 12, 10, .5), light=.6)
    d = ImageDraw.Draw(img)
    for k in range(4):
        a = t * 11 + k * 1.57
        d.line([(x + math.cos(a) * 90, y - 48 + S_(a) * 13), (x + math.cos(a) * 214, y - 48 + S_(a) * 30)], fill=(196, 198, 208), width=5)


class M5(_X):
    def tms(self):
        return W_(self, 'potter') - .08, W_(self, 'probably') - .08, W_(self, 'Harvey') - .06, W_(self, 'put') - .10, W_(self, 'little') - .06, W_(self, 'shelf') - .06, W_(self, 'inside') - .06, W_(self, 'cup') - .06

    def shots(self):
        a, b, c, e, f, g, h, i = self.tms()
        return [(0, 1.0, 1.05, CX, 1150), (a, 1.28, 1.38, 740, 1200), (b, 1.0, 1.08, CX, 1130), (c, 1.2, 1.26, 640, 1040), (c + .5, 1.0, 1.06, CX, 1130), (e, 1.06, 1.14, CX, 1120), (f, 1.2, 1.28, 640, 1010), (g, 1.12, 1.18, CX, 1120), (h, 1.0, 1.08, CX, 1140), (i, 1.16, 1.24, 648, 1100)]

    def hits_(self):
        return (self.tms()[5] + .10,)

    def events(self):
        a, b, c, e, f, g, h, i = self.tms()
        return [(.02, 'swipe', .25), (.1, 'rattle', .2), (a, 'squeak', .2), (b, 'swipe', .25), (c, 'pop', .25), (c + .5, 'ding', .45), (e, 'swipe', .25), (f, 'pop', .3), (g + .1, 'thud', .45), (g + .14, 'chime', .35), (h, 'whoosh', .3), (i, 'swipe', .25)]

    def plate(self):
        return pottery_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i = self.tms()
        if t < b:
            an = gent(img, POTTER, 760, 1990, t, 1.24, None, .6, 260, expr='smile', arm_l=-30, arm_r=-30, look_dir=.5)
            hx, hy = an['head']
            wheel(img, 760, 1600, t)
            q = .5 + .5 * S_(t * 9)
            clay = (236, 226, 210)
            wv = 8 * S_(t * 20)
            lit(img, lambda d: [d.polygon([(760 - 190 + wv, 1310 - 20 * q), (760 + 190 + wv, 1310 - 20 * q), (760 + 150, 1460), (760 + 80, 1558), (760 - 80, 1558), (760 - 150, 1460)], fill=clay)], 70, (6, 12, 10, .4))
            lit(img, lambda d: d.ellipse([570 + wv, 1276 - 20 * q, 950 + wv, 1346 - 20 * q], fill=dk(clay, .72)), 14, None)
            arm_to(img, hx - 168, hy + 250, 572, 1420 + 14 * S_(t * 10), 1.24, POTTER['top'], SK['light'], 60, -1)
            arm_to(img, hx + 168, hy + 250, 948, 1420 - 14 * S_(t * 10), 1.24, POTTER['top'], SK['light'], 60, 1)
            return
        if t < e:
            idea = t > c + .5
            an = gent(img, POTTER, 470, 2160, t, 1.32, None, .6 + .4 * ease_back(u_(t, c + .5, .2), 2), 300, expr='think' if not idea else 'happy', arm_l=24, arm_r=138 if not idea else 158 + 10 * S_(t * 14), look_dir=.6)
            hx, hy = an['head']
            if idea:
                glow_at(img, hx + 380, hy - 230, 330, (255, 236, 140), .9)
                bulb_idea(img, hx + 380, hy - 230, t, c + .5, 1.7)
            else:                 # thinking about the droopy mustache
                lit(img, lambda d: [d.ellipse([hx + 210, hy - 60, hx + 250, hy - 24], fill=(255, 255, 255)), d.ellipse([hx + 250, hy - 140, hx + 310, hy - 84], fill=(255, 255, 255))], 14, (3, 6, 6, .3), dark=.15)
                lit(img, lambda d: [d.ellipse([hx + 180, hy - 480, hx + 620, hy - 170], fill=(255, 255, 255))], 60, (6, 10, 10, .35), dark=.15)
                put_stache(img, hx + 400, hy - 390, 250, .15 + .1 * S_(t * 9), face='sad')
            return
        if t < h:
            table(img, 900, (206, 184, 160), seed=8)
            hit = t - g - .10
            sq = 14 * math.exp(-max(0, hit) * 8) * math.cos(max(0, hit) * 40) if hit > 0 else 0
            cupat(img, 625, 1120 + sq, 1330, ELEV, shelf=hit > 0)
            if hit <= 0:
                q = u_(t, g, .10)
                sp = cup(1330, elev=ELEV, parts='shelf', tea=0, saucer=False)
                bx = ease_back(u_(t, e, .24), 1.3)
                y = 1120 - 430 * (1 - q) - 900 * (1 - bx) + 16 * S_(t * 8) * (1 - q)
                drop(img, sp, 625 - 665, y - 665, (0, int(60 * (1 - q)) + 10, 24, .4))
                d = ImageDraw.Draw(img)
                if t > f and q == 0:
                    X, Y = cup_pt(0, .88, .4, 1330, ELEV, 625, y)
                    twinkles(img, X, Y, 480, t, 8, 2)
                    for s in (-1, 1):
                        yy = Y + 120 + 24 * S_(t * 12)
                        d.polygon([(X + s * 300 - 34, yy), (X + s * 300 + 34, yy), (X + s * 300, yy + 60)], fill=(255, 226, 90))
            else:
                burst(img, 625, 1090, t, g + .10, 14, 720)
            return
        table(img, 700, (206, 184, 160), seed=9)
        glow_at(img, CX, 1130, 760, (255, 232, 170), .6)
        cupat(img, CX, 990, 1300, 80, rot=8 - 14 * u_(t, h, .8))
        twinkles(img, CX, 1130, 620, t, 8, 12)


# 6 ----- Your mustache rests on top, and the tea slips through a hole. Genius!
TILTS = [0, -5, -10, -15, -20, -25, -30]
CS, CXX, CYY = 1080, 400, 1170


def cutpt(x, y, tilt):
    a = math.radians(tilt)
    dx, dy = x, y - .5
    X, Y = dx * math.cos(a) - dy * S_(a), .5 + dx * S_(a) + dy * math.cos(a)
    return cup_pt(X, Y, 0, CS, 8, CXX, CYY)


def profile(img, mx, my, rot=0, blinkk=False, joy=False):
    """Giant side-view face looking left; the mouth is at (mx, my)."""
    def mk():
        im = Image.new('RGBA', (1300, 1500), (0, 0, 0, 0))
        ox, oy = 330, 900
        c = SK['tan']
        pts = [(560, -900), (330, -800), (170, -640), (130, -480), (150, -390), (118, -330), (40, -240), (-52, -160), (-66, -112), (-30, -76), (40, -70), (44, -48), (10, -30), (0, -8), (34, 6), (6, 22), (10, 52), (50, 74), (46, 120), (70, 190), (150, 240), (300, 260), (400, 330), (400, 700), (1100, 700), (1100, -900)]
        from scenes import catmull
        P2 = catmull([(x + ox, y + oy) for x, y in pts], 8)
        lit(im, lambda d: d.polygon(P2, fill=c), 90, None, dark=.38, light=.30)
        lit(im, lambda d: d.polygon([(ox + x, oy + y) for x, y in bez((190, -700), (420, -560), (430, -300), 16) + [(560, -120), (700, 60), (1100, 60), (1100, -920), (420, -920)]], fill=GENT1['hair_color']), 60, (-6, 12, 14, .4))
        lit(im, lambda d: d.ellipse([ox + 480, oy - 330, ox + 620, oy - 130], fill=c), 40, (-4, 10, 10, .4))
        lit(im, lambda d: d.ellipse([ox + 512, oy - 290, ox + 584, oy - 180], fill=dk(c, .8)), 20, None)
        lit(im, lambda d: d.polygon([(ox + 330, oy + 330), (ox + 420, oy + 290), (ox + 1000, oy + 420), (ox + 1000, oy + 620), (ox + 300, oy + 620)], fill=(250, 250, 250)), 30, (-4, 8, 8, .4))
        lit(im, lambda d: d.polygon([(ox + 240, oy + 460), (ox + 1000, oy + 420), (ox + 1000, oy + 660), (ox + 200, oy + 660)], fill=GENT1['top']), 50, (-4, 10, 10, .4))
        d = ImageDraw.Draw(im)
        d.line(bez((ox + 190, oy - 440), (ox + 250, oy - 490), (ox + 340, oy - 440), 12), fill=dk(GENT1['hair_color'], .8), width=34, joint='curve')
        o = Ov(im, ox + 170, oy - 220, ox + 400, oy - 60)
        o.d.ellipse([40, 30, 190, 120], fill=(240, 120, 110, 130))
        o.commit(14)
        return im
    sp = memo('prof', mk).copy()
    d = ImageDraw.Draw(sp)
    ox, oy = 330, 900
    if joy or blinkk:
        d.arc([ox + 200, oy - 380, ox + 310, oy - 290], 200, 340, fill=INK, width=18)
    else:
        d.ellipse([ox + 196, oy - 402, ox + 304, oy - 280], fill=(255, 255, 255), outline=INK, width=9)
        d.ellipse([ox + 200, oy - 366, ox + 258, oy - 300], fill=(110, 66, 36))
        d.ellipse([ox + 208, oy - 354, ox + 246, oy - 312], fill=INK)
        d.ellipse([ox + 212, oy - 350, ox + 226, oy - 336], fill=(255, 255, 255))
    k = .80
    sp = sp.resize((int(1300 * k), int(1500 * k)), Image.LANCZOS)
    drop(img, sp, mx - ox * k, my - oy * k, (-14, 18, 20, .4))


def prof_stache(img, x, y, tx, ty, wig=0):
    """Side-view mustache: from the lip (x, y), lying on the shelf to (tx, ty), tip curling up."""
    p = _crp([(x + 22, y - 4), (x - 42, y - 22), ((x + tx) / 2, (y + ty) / 2 - 30), (tx + 20, ty - 26), (tx - 70, ty - 40), (tx - 120, ty - 110 + wig), (tx - 70, ty - 160 + wig), (tx - 34, ty - 124 + wig)])
    w = _crp([(28, 0), (38, 0), (40, 0), (34, 0), (25, 0), (16, 0), (11, 0), (7, 0)])[:, 0]
    col = GENT1['hair_color']
    lit(img, lambda d: [d.ellipse([a - r, b - r, a + r, b + r], fill=col) for (a, b), r in zip(p, w)], 40, (4, 14, 10, .5), dark=.5, light=.45)
    d = ImageDraw.Draw(img)
    g = np.gradient(p, axis=0)
    n = np.stack([-g[:, 1], g[:, 0]], 1) / np.maximum(np.hypot(g[:, 0], g[:, 1]), 1e-6)[:, None]
    for k, o in enumerate((-.6, -.3, 0, .3, .6)):
        q = p + n * (w * o)[:, None]
        d.line([tuple(v) for v in q[6 + 5 * k:-10]], fill=lt(col, .28) if k % 2 else dk(col, .6), width=5, joint='curve')


def _crp(pts):
    from mc_assets import _cr
    return _cr([np.array(p, float) for p in pts], 12)


class M6(_X):
    def tms(self):
        return W_(self, 'mustache') - .06, W_(self, 'rests') - .06, W_(self, 'top') - .04, W_(self, 'and') - .06, W_(self, 'slips') - .06, W_(self, 'through') - .04, W_(self, 'hole') - .06, W_(self, 'Genius') - .08, W_(self, 'Genius') + .30

    def shots(self):
        a, b, c, e, f, g, h, i, j = self.tms()
        return [(0, 1.0, 1.05, CX, 1140), (a, 1.0, 1.05, CX, 1080), (b, 1.22, 1.28, 730, 1010), (c, 1.34, 1.42, 740, 1010), (e, 1.0, 1.05, CX, 1100), (f, 1.2, 1.28, 730, 1100), (g, 1.42, 1.5, 730, 1130), (h, 1.12, 1.3, CX, 1180), (i, 1.0, 1.06, CX, 1130), (j, 1.36, 1.46, CX, 1040)]

    def events(self):
        a, b, c, e, f, g, h, i, j = self.tms()
        return [(.02, 'swipe', .3), (a, 'whoosh', .25), (b + .02, 'thud', .3), (c, 'ding', .35), (e, 'swipe', .25), (f, 'bloop', .3), (g, 'bloop', .3), (h, 'pop', .3), (i, 'bigpop', .35), (i + .06, 'chime', .4), (j, 'pop', .25)]

    def plate(self):
        def mk():
            im = parlor_plate()
            im = dof(im, PH, 16, 1)
            return halftone(im, 560, 1100, col=(255, 236, 200), a=.0, glow=.55)
        return memo('p6', mk).copy()

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i, j = self.tms()
        if t >= i:
            bg(img, 'rays6', lambda: halftone(rays_plate((38, 140, 150), (62, 170, 176), 24, CX, 1050, .1, .4), CX, 1050, a=.24))
            u = ease_back(u_(t, i, .2), 1.6)
            an = gent(img, GENT1, CX, 2200 + 260 * (1 - u), t, 1.36, 'top', 1 - .16 * abs(S_(t * 10)), 340, expr='happy' if t < j else 'wink', arm_l=150 + 12 * S_(t * 13), arm_r=-30)
            hx, hy = an['head']
            cx, cy = 860, 1600 + 16 * S_(t * 9)
            cupat(img, cx, cy, 600, 32, sh=False, saucer=False)
            arm_to(img, hx + 180, hy + 270, cx + 236, cy - 40, 1.36, GENT1['top'], SK['light'], 40, 1)
            confetti(img, t, i, 80)
            return
        if t >= h:                 # look straight down: the hole itself
            bg(img, 'p6b', parlor_plate)
            table(img, 560, cloth=(120, 170, 210), seed=6)
            cupat(img, CX, 1040, 1330, 78)
            X, Y = cup_pt(0, .87, .655, 1330, 78, CX, 1040)
            for k in range(3):     # tea welling up through the hole
                z = ((t - h) * 2.2 + k / 3) % 1
                ImageDraw.Draw(img).ellipse([X - 130 * z, Y - 30 * z, X + 130 * z, Y + 30 * z], outline=mix((255, 190, 110), (150, 76, 26), z), width=6)
            ering(img, X, Y, 225, 92, t, h, (255, 226, 60), 20)
            return
        q = ease_in_out(u_(t, e + .05, g - e))
        n = q * (len(TILTS) - 1)
        tl = TILTS[int(round(n))]
        sp = cup(CS, elev=8, cut=True, shelf_az=-90, handle=False, saucer=tl == 0, tilt=tl, tea=.60 - .02 * q)
        lift = 0
        inn = ease_back(u_(t, a, .26), 1.2)
        mx, my = cutpt(.90, 1.03, tl)
        nx, ny = mx + 16 + 520 * (1 - inn), my + 6 - 160 * (1 - inn)
        if t < a:
            nx, ny = PW + 700, my
        profile(img, nx, ny, 0, joy=c < t < e or t > h)
        drop(img, sp, CXX - CS / 2, CYY - CS / 2, None)
        tx, ty = cutpt(.40, .95, tl)
        bo = -34 * abs(S_((t - b) * 14)) * math.exp(-(t - b) * 6) if t > b else -70
        if t >= a:
            prof_stache(img, nx + 6, ny - 34, tx + (nx - mx), ty + bo * .8 + 10, 10 * S_(t * 9))
        if b < t < e:
            twinkles(img, tx + 60, ty - 60, 300, t, 7, 4)
        if t > f:                  # tea path: up through the hole to the mouth
            p = np.array(bez(cutpt(.10, .45, tl), cutpt(.62, .62, tl), cutpt(.66, .84, tl), 14) + bez(cutpt(.66, .84, tl), cutpt(.74, .99, tl), (nx - 6, ny + 4), 10))
            n = max(3, int(len(p) * ease_out(u_(t, f, .4))))
            q_ = p[:n]
            v = q_[-1] - q_[-3]
            v = v / max(1e-6, np.hypot(*v))
            e_, m_ = q_[-1], np.array([-v[1], v[0]])
            for wd_, cc, k_ in ((50, (255, 246, 226), 66), (32, (232, 118, 34), 46)):
                lit(img, lambda d: [d.line([tuple(w) for w in q_], fill=cc, width=wd_, joint='curve'), d.polygon([tuple(e_ + v * k_ * 1.15), tuple(e_ + m_ * k_ - v * 8), tuple(e_ - m_ * k_ - v * 8)], fill=cc)], 12, (2, 6, 5, .35), light=.5)
            for k in range(5):
                z = ((t - f) * 2 + k / 5) % 1
                x, y = p[min(n - 1, int(z * n))]
                ImageDraw.Draw(img).ellipse([x - 8, y - 8, x + 8, y + 8], fill=(255, 250, 226))
            if t > g:
                hx, hy = cutpt(.665, .87, tl)
                ering(img, hx, hy, 84, 84, t, g, (255, 226, 60), 11)


# 7 ----- They even made cups for left-handed people!
class M7(_X):
    def tms(self):
        return W_(self, 'made') - .08, W_(self, 'for') - .06, W_(self, 'left-handed') - .10, W_(self, 'left-handed') + .36, W_(self, 'people') - .06

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0, 1.0, 1.05, CX, 1140), (a, 1.18, 1.26, CX, 1080), (b, 1.0, 1.05, CX, 1130), (c, 1.0, 1.08, CX, 1130), (e, 1.3, 1.38, 430, 1130), (f, 1.0, 1.08, CX, 1130)]

    def events(self):
        a, b, c, e, f = self.tms()
        return [(.02, 'swipe', .25), (a, 'pop', .3), (b, 'swipe', .25), (c, 'whoosh', .35), (c + .2, 'bigpop', .3), (e, 'pop', .25), (f, 'chime', .4)]

    def plate(self):
        return china_plate()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < e:
            table(img, 960, cloth=(244, 150, 176), seed=12)
            if t < b:
                for k, x in enumerate((230, 1066, CX)):
                    u = ease_back(u_(t, .02 + .07 * k, .2), 1.7)
                    cupat(img, x, (1080, 1080, 1230)[k] - 600 * (1 - u) - 26 * abs(S_(t * 10 + k)), (560, 560, 860)[k], 44, body=(CUPC[1], CUPC[3], TEAL)[k])
                return
            # handle flips to the other side
            q = u_(t, c, .24)
            k = math.cos(math.pi * ease_in_out(q))
            sp = cup(1130, elev=46)
            if k < 0:
                sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            w = max(30, int(1130 * abs(k)))
            sp = sp.resize((w, 1130), Image.BILINEAR)
            cup_shadow(img, CX, 1270, 1140 * max(.4, abs(k)))
            drop(img, sp, CX - w / 2, 1130 - 565 - 120 * S_(math.pi * q), None)
            if q >= 1:
                burst(img, 200, 1020, t, c + .24, 9, 240)
                ering(img, 205, 1045, 160, 175, t, c + .22, (110, 220, 90), 20)
            else:
                ering(img, 1091, 1045, 160, 175, t, b, (255, 214, 50), 18)
            return
        # two happy lefties
        u = ease_back(u_(t, e, .2), 1.5)
        for k, (lk, x, hk) in enumerate(((GENT2, 440, 'topg'), (GENT3, 1010, 'bowler'))):
            fl = 2180 + 260 * (1 - u) + 30 * k
            an = gent(img, lk, x, fl, t, 1.18, hk, 1 - .15 * abs(S_(t * 9 + k)), 290, expr='happy', arm_l=-30, arm_r=20 if k == 0 else 150 + 14 * S_(t * 13), phase=k)
            hx, hy = an['head']
            cx, cy = x - 150, 1665 + 18 * S_(t * 8 + k)
            cupat(img, cx + 40, cy, 470, 30, sh=False, saucer=False, flip=True, body=(TEAL, CUPC[1])[k])
            arm_to(img, hx - 150, hy + 235, cx - 150, cy - 40, 1.18, lk['top'], SK[lk['skin']], 40, -1)
        if t > f:
            twinkles(img, CX, 1010, 560, t, 9, 8)


# 8 ----- And get this: for over fifty years, British soldiers weren't allowed to shave their mustaches off!
class M8(_X):
    def tms(self):
        return W_(self, 'this') - .06, W_(self, 'for') - .08, W_(self, 'fifty') - .06, W_(self, 'British') - .08, W_(self, 'soldiers') - .06, W_(self, "weren't") - .08, W_(self, 'allowed') - .04, W_(self, 'shave') - .08, W_(self, 'mustaches') - .08, W_(self, 'off') - .10

    def shots(self):
        a, b, c, e, f, g, h, i, j, k = self.tms()
        return [(0, 1.0, 1.08, CX, 1140), (a, 1.24, 1.32, CX, 1180), (b, 1.0, 1.05, CX, 1140), (c, 1.0, 1.08, CX, 1130), (c + .45, 1.14, 1.22, CX, 1120), (e, 1.0, 1.05, CX, 1150), (f, 1.3, 1.38, 480, 1150), (f + .28, 1.3, 1.38, 860, 1150), (g, 1.0, 1.06, CX, 1140), (h, 1.14, 1.2, 640, 1090), (i, 1.0, 1.06, CX, 1140), (i + .25, 1.12, 1.2, 640, 1170), (j, 1.0, 1.06, CX, 1140), (k, 1.0, 1.10, CX, 1130)]

    def hits_(self):
        t = self.tms()
        return (t[5] + .05, t[8] + .05)

    def events(self):
        a, b, c, e, f, g, h, i, j, k = self.tms()
        return [(.02, 'bloop', .3), (a, 'pop', .25), (b, 'whoosh', .3), (c, 'ding', .35), (c + .45, 'pop', .25), (e, 'rattle', .3), (f, 'swipe', .2), (f + .28, 'swipe', .2), (g, 'buzzer', .28), (h, 'swipe', .25), (i, 'riser', .25), (j, 'thud', .4), (k, 'party', .3)]

    def plate(self):
        return parade_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i, j, k = self.tms()
        if t < b:
            x, y = big_gent(img, SOLD1, CX, 1180, t, 1 - .2 * abs(S_(t * 9)), 2.0, 'bear', 330, expr='smile' if t < a else 'wink', look=.9 * S_(t * 6))
            return
        if t < e:
            # wall calendar flipping through the years
            glow_at(img, CX, 1080, 720, (255, 244, 200), .8)
            lit(img, lambda d: d.rounded_rectangle([250, 700, 1046, 1450], 30, fill=(255, 252, 246)), 24, (14, 26, 22, .45), dark=.2)
            lit(img, lambda d: d.rounded_rectangle([250, 660, 1046, 850], 30, fill=(208, 46, 50)), 28, (0, 12, 10, .4))
            lit(img, lambda d: [d.rounded_rectangle([340 + 200 * n, 610, 372 + 200 * n, 730], 14, fill=(180, 186, 200)) for n in range(4)], 14, (4, 8, 7, .45), light=.7)
            q = u_(t, b + .05, c + .42 - b)
            yr = int(1860 + 56 * ease_in_out(q))
            jump = 1 + .12 * math.exp(-max(0, t - c - .42) * 9) * (t > c + .42)
            put(img, outlined(str(yr), 260, (44, 52, 90), 6, (255, 252, 246), shadow=False), CX, 1090 - 10 * S_(q * 60), jump)
            put_stache(img, CX, 1290, 400, 1 - .15 * abs(S_(t * 9)), col=(60, 40, 34))
            put(img, outlined('1860 to 1916', 84, (255, 246, 226), 5, (130, 20, 30), shadow=False), CX, 768, 1)
            for n, (lk, x) in enumerate(((SOLD2, 130), (SOLD3, 1166))):
                gent(img, lk, x, 2160, t, 1.0, 'bear', 1, 250, expr='smile', arm_l=16, arm_r=16, look_dir=.8 - 1.6 * n, phase=n)
            return
        if t < g:
            for n in range(5):
                x = 60 + 294 * n
                st = 44 * S_(t * 12 + (n % 2) * math.pi)
                gent(img, (SOLD1, SOLD2, SOLD3)[n % 3], x, 1810 - 18 * abs(S_(t * 12)), t, .84, 'bear', 1, 250, expr='smile', arm_l=-8 + .1 * max(0, st), arm_r=-8 + .1 * max(0, -st), bob=0)
            for n in range(4):
                x = 200 + 300 * n
                st = 44 * S_(t * 12 + 1.5 + (n % 2) * math.pi)
                gent(img, (SOLD3, SOLD1, SOLD2)[n % 3], x, 2120 - 22 * abs(S_(t * 12 + 1.5)), t, 1.08, 'bear', 1, 260, expr='smile', arm_l=-8 + .1 * max(0, st), arm_r=-8 + .1 * max(0, -st), bob=0)
            return
        if t < i:
            gent(img, SOLD2, 1020, 2190, t, 1.10, 'bear', .9, 280, expr='nervous', arm_l=14, arm_r=14, look_dir=-.8)
            an = gent(img, SARGE, 330, 2170, t, 1.26, None, 1 - .2 * abs(S_(t * 16)), 340, expr='angry', talk=talk_(t), arm_l=20, arm_r=172 + 8 * S_(t * 16), look_dir=.8)
            hx, hy = an['head']
            w = int(330)
            lit(img, lambda d: [d.pieslice([hx - 176, hy - 250, hx + 176, hy + 50], 180, 360, fill=(36, 42, 66)), d.rectangle([hx - 176, hy - 130, hx + 176, hy - 92], fill=(208, 42, 44))], 50, (0, 8, 8, .4))
            lit(img, lambda d: d.pieslice([hx - 160, hy - 130, hx + 160, hy - 40], 0, 180, fill=(24, 26, 40)), 14, (0, 8, 7, .4), light=.6)
            speech(img, 800, 850, 'NO!', t, g + .05, 150)
            return
        if t < k:
            q = u_(t, i, j - i)
            sc = 'nervous' if t < j else 'shocked'
            x, y = big_gent(img, SOLD1, 500, 1100, t, (.85 + .15 * S_(t * 30)) if t < j else 1 - .2 * abs(S_(t * 12)), 1.95, 'bear', 330, expr=sc if t < j else 'happy', look=.9, sway=.4 + (t < j), mrot=2 * S_(t * 34))
            rx = 1500 - 400 * ease_out(q) + 14 * S_(t * 30)
            if t < j:
                sp = razor(480).transpose(Image.FLIP_LEFT_RIGHT).rotate(14, resample=Image.BICUBIC, expand=True)
                drop(img, sp, rx - 330, y - 70, (14, 26, 18, .45))
                sweat(img, x - 330, y - 160, t, i)
            else:
                sp = razor(480).transpose(Image.FLIP_LEFT_RIGHT).rotate(14, resample=Image.BICUBIC, expand=True)
                drop(img, sp, rx - 330 + 14 + 10 * S_(t * 50), y - 60, (14, 26, 18, .45))
                xmark(img, 1050, y + 90, t, j + .02, 165)
            return
        for n, (lk, x, s, fl) in enumerate(((SOLD2, 230, 1.04, 2090), (SOLD3, 1066, 1.04, 2090), (SOLD1, CX, 1.26, 2220))):
            gent(img, lk, x, fl - 50 * abs(S_(t * 11 + n)), t, s, 'bear', 1 - .25 * abs(S_(t * 11 + n)), 300, expr='happy', arm_l=150 + 12 * S_(t * 13), arm_r=150 - 12 * S_(t * 13), phase=n)
        confetti(img, t, k, 80)


# 9 ----- Then big mustaches went out of style, and so did the cups.
class M9(_X):
    def tms(self):
        return W_(self, 'mustaches') - .08, W_(self, 'went') - .04, W_(self, 'out') - .08, W_(self, 'style') - .08, W_(self, 'and') - .08, W_(self, 'did') - .06, W_(self, 'cups') - .10

    def shots(self):
        a, b, c, e, f, g, h = self.tms()
        return [(0, 1.0, 1.05, CX, 1140), (a, 1.26, 1.36, CX, 1110), (b, 1.0, 1.06, CX, 1130), (c, 1.0, 1.06, CX, 1130), (e, 1.0, 1.05, CX, 1130), (e + .3, 1.3, 1.4, CX, 1010), (f, 1.0, 1.06, CX, 1130), (g, 1.12, 1.2, CX, 1100), (h, 1.0, 1.10, CX, 1120)]

    def events(self):
        a, b, c, e, f, g, h = self.tms()
        return [(.02, 'swipe', .25), (a, 'squeak', .3), (b, 'pop', .4), (b + .1, 'whoosh', .3), (c, 'whoosh', .3), (e, 'ding', .35), (e + .3, 'pop', .25), (f, 'swipe', .25), (f + .15, 'pop', .3), (f + .3, 'pop', .3), (g, 'pop', .3), (h, 'wind', .35), (h + .05, 'chime', .25)]

    def plate(self):
        return barber_plate(1920)

    def dyn(self, img, t):
        a, b, c, e, f, g, h = self.tms()
        if t < c:
            off = t >= b
            q = t - b
            cv = 1 if t < a else .9 + .1 * S_(t * 30)
            x, y = big_gent(img, SMOOTH, CX, 1060, t, cv, 2.1, None, 340, st=not off, expr='smile' if t < a else 'shocked', look=0, mrot=0 if t < a else 6 * S_(t * 34))
            if off:
                burst(img, x, y + 110, t, b, 10, 330)
                flying_stache(img, x + 120 * S_(q * 9), y + 110 - 1500 * q * q - 300 * q, 620, t, (80, 50, 34), 'scared', 10 * S_(t * 14))
            return
        if t < f:
            for n, (lk, x, s, hk) in enumerate(((dict(GENT2, top=(150, 180, 210)), 240, 1.04, 'boater'), (dict(GENT3, top=(230, 170, 150)), 1056, 1.04, 'boater'), (SMOOTH, CX, 1.24, 'boater'))):
                gent(img, lk, x, 2110 + 70 * (n == 2), t, s, hk, st=False, expr='shocked' if t < e else 'happy', arm_l=24 if n != 0 else 140, arm_r=24 if n != 1 else 140 + 10 * S_(t * 12), look_dir=0, phase=n)
            if t < e + .3:
                for n, (x, cc) in enumerate(((240, (40, 28, 24)), (1056, (150, 84, 40)), (CX, (76, 48, 32)))):
                    q = t - c
                    flying_stache(img, x + 60 * S_(q * 8 + n), 1010 - 900 * q - 60 * n, 330, t, cc, 'sad', 8 * S_(t * 12 + n), ph=n)
            else:
                twinkles(img, CX, 1010, 420, t, 9, 6)
            pole(img, 86, 620, 1130, t)
            return
        if t < h:
            bg(img, 'chn', china_plate)
            table(img, 1380, cloth=(244, 150, 176), seed=12)
            for n in range(5):
                x, y, s = ((220, 1080, 470), (1070, 1080, 470), (CX, 1000, 470), (380, 1400, 620), (930, 1400, 620))[n]
                t0 = f + .12 + .16 * n
                if t < t0:
                    cupat(img, x, y + 6 * S_(t * 30 + n) * (t > t0 - .1), s, 34, body=CUPC[n])
                else:
                    q = u_(t, t0, .3)
                    if q < 1:
                        lit(img, lambda d: [d.ellipse([x + math.cos(m) * 170 * q - 70 * (1 - q) - 10, y + S_(m) * 130 * q - 70 * (1 - q) - 10, x + math.cos(m) * 170 * q + 70 * (1 - q) + 10, y + S_(m) * 130 * q + 70 * (1 - q) + 10], fill=(255, 255, 255)) for m in np.linspace(0, 5.6, 8)], 26, None, dark=.15)
            return
        bg(img, 'att', attic_plate)
        # museum pedestal with a glass case
        lit(img, lambda d: d.polygon([(390, 1420), (906, 1420), (950, 2210), (346, 2210)], fill=(206, 198, 190)), 60, (16, 22, 20, .5))
        lit(img, lambda d: d.rounded_rectangle([346, 1380, 950, 1450], 14, fill=(230, 222, 212)), 20, (0, 16, 12, .5))
        cup_shadow(img, CX, 1400, 460, .4)
        cupat(img, CX - 10, 1215, 590, 28, tea=0, sh=False)
        o = Ov(img, 340, 820, 960, 1390)
        o.d.rounded_rectangle([4, 4, 614, 566], 16, fill=(190, 220, 240, 34), outline=(230, 244, 255, 210), width=7)
        o.d.polygon([(60, 10), (190, 10), (20, 420), (20, 120)], fill=(255, 255, 255, 60))
        o.commit(1)
        for n in range(26):
            x, y = (n * 173 + 40 * S_(t + n)) % PW, (n * 317 - t * 60) % 1700 + 300
            glow_at(img, x, y, 12 + n % 3 * 4, (255, 240, 200), .8)


# 10 ---- So if you ever find a weird old cup, ask your friends: (loops into the question)
class M10(_X):
    def tms(self):
        w = [w for w in self.words if w['w'].startswith('friends')][0]
        return W_(self, 'ever') - .06, W_(self, 'find') - .04, W_(self, 'weird') - .08, W_(self, 'cup') - .06, W_(self, 'ask') - .08, W_(self, 'friends') - .04, w['t1'] + .02

    def shots(self):
        a, b, c, e, f, g, h = self.tms()
        return [(0, 1.0, 1.05, CX, 1140), (a, 1.3, 1.38, 420, 1120), (b, 1.0, 1.06, CX, 1140), (c, 1.0, 1.08, CX, 1110), (e, 1.3, 1.4, 760, 1080), (f, 1.0, 1.05, CX, 1140), (g, 1.3, 1.38, CX, 1150), (h, 1.26, 1.08, 630, 1180)]

    def events(self):
        a, b, c, e, f, g, h = self.tms()
        return [(.02, 'swipe', .3), (a, 'pop', .25), (b, 'rustle', .3), (c, 'chime', .35), (e, 'pop', .25), (f, 'swipe', .3), (g, 'pop', .3), (h, 'swipe', .3), (h + .1, 'chime', .3)]

    def plate(self):
        return antique_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h = self.tms()
        if t < c:
            an = P(img, GIRL, 400, 2140, t, expr='think' if t < a else 'smile' if t < b else 'shocked', arm_l=24, arm_r=96 + 12 * S_(t * 14), scale=1.2, look_dir=.9)
            u = ease_back(u_(t, b, .2), 1.5)
            # old cardboard box
            bx, by = 900, 1500
            lit(img, lambda d: [d.polygon([(bx - 290, by), (bx - 430, by - 120), (bx - 200, by - 150), (bx - 200, by)], fill=(206, 158, 106)), d.polygon([(bx + 290, by), (bx + 400, by - 130), (bx + 200, by - 150), (bx + 200, by)], fill=(206, 158, 106)), d.rectangle([bx - 290, by - 10, bx + 290, by + 60], fill=(110, 74, 48))], 14, (6, 10, 10, .4))
            if t >= b:
                glow_at(img, bx, by - 260, 420, (255, 236, 160), .8)
                cupat(img, bx, by - 260 * u + 60, 560, 34, sh=False, rot=5 * S_(t * 9), tea=0)
            lit(img, lambda d: d.rectangle([bx - 300, by, bx + 300, by + 520], fill=(196, 146, 94)), 30, (10, 18, 16, .45))
            lit(img, lambda d: d.rectangle([bx - 46, by, bx + 46, by + 210], fill=(226, 196, 146)), 8, None)
            put(img, outlined('OLD STUFF', 84, (96, 58, 40), 3, (96, 58, 40), shadow=False), bx, by + 320)
            return
        if t < f:
            table_top(img)
            glow_at(img, 640, 1100, 760, (255, 232, 160), .7)
            u = ease_back(u_(t, c, .2), 1.5)
            cupat(img, 630, 1130, 1300, 40, s=max(.3, u), rot=-4 + 6 * u_(t, c, .8), tea=0)
            twinkles(img, 630, 1080, 640, t, 11, 8)
            return
        if t < h:
            sh = t >= g
            P(img, KIDC, 250, 2110, t, expr='think' if not sh else 'shocked', arm_l=20, arm_r=(20 if not sh else 120), scale=1.06, look_dir=.8, phase=2)
            P(img, BOY, 1050, 2110, t, expr='think' if not sh else 'shocked', arm_l=(20 if not sh else 120), arm_r=20, scale=1.06, look_dir=-.8, phase=1)
            an = P(img, GIRL, CX, 2220, t, expr='happy' if not sh else 'smile', talk=talk_(t), arm_l=-30, arm_r=-30, scale=1.22)
            hx, hy = an['head']
            cupat(img, CX, 1700, 560, 40, sh=False, rot=4 * S_(t * 8))
            for s in (-1, 1):
                arm_to(img, hx + s * 160, hy + 240, CX + s * 215, 1730, 1.22, GIRL['top'], SK['tan'], 50, s)
            return
        hero(img, t + 10, h + 9.9)


SCENES = [M0, M1, M2, M3, M4, M5, M6, M7, M8, M9, M10]

"""Why Do Jeans Have a Tiny Pocket Inside the Pocket? - 11 scenes. The tiny pocket is the main character."""
import math
import numpy as np
from PIL import Image, ImageDraw
from engine import *
from base_scenes import CX
from scenes import xmark, sparks, ering, sweat, chip_at
from kk_scenes import W_, twinkles, speech
from xb_scenes import _X
from jn_assets import *
from cc_scenes import heart, desk

S_ = math.sin


def bg(img, k, fn):
    img.paste(memo(k, fn), (0, 0))


def stars_burst(img, x, y, t, t0, n=9, R=330, col=(255, 226, 90)):
    q = t - t0
    if 0 <= q < .4:
        lit(img, lambda d: [d.polygon([(x + math.cos(a) * R * (q / .4 * .5 + .75), y + math.sin(a) * R * (q / .4 * .5 + .75)), (x + math.cos(a + .07) * R * (.5 + q), y + math.sin(a + .07) * R * (.5 + q)), (x + math.cos(a - .07) * R * (.5 + q), y + math.sin(a - .07) * R * (.5 + q))], fill=col) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]], 8, None, light=.5)


# ---- the hook composition (also the last frame, so the video loops)
def hero(img, t, ring=0.05, ex=('shocked', 'think'), up=0):
    pt = 7 * S_(t * 9)
    pocket_hero(img, t, face='happy' if .3 < t < 5 else 'sleep', look=(.9 * S_((t - .3) * 9), .2))
    if ring is not None:
        ering(img, 590, 1118, 475, 318, t + .3, ring, (255, 214, 50), 24)
    P(img, GIRL, 200, 2560 - up, t, expr=ex[0], arm_l=30, arm_r=156 + pt, scale=1.0, look_dir=.7)
    P(img, BOY, 985, 2560 - up, t, expr=ex[1], arm_l=150 - pt, arm_r=30, scale=1.0, look_dir=-.9, phase=1.4)


# 0 ----- Why do your jeans have a tiny pocket inside the pocket?
class J0(_X):
    punch = 0.0

    def tms(self):
        return W_(self, 'jeans') - .06, W_(self, 'tiny') - .08, W_(self, 'inside') - .06, W_(self, 'pocket', 1) - .02

    def shots(self):
        a, b, c, e = self.tms()
        return [(0, 1.12, 1.24, 605, 1160), (a, 1.0, 1.05, CX, 1150), (a + .32, 1.45, 1.75, 830, 1180), (b, 1.18, 1.3, 595, 1045), (c, 1.18, 1.24, 595, 965), (e, 1.24, 1.32, 592, 930)]

    def events(self):
        a, b, c, e = self.tms()
        return [(.02, 'chime', .4), (.3, 'pop', .35), (a, 'swipe', .3), (a + .08, 'pop', .3), (a + .32, 'swipe', .25), (b, 'swipe', .3), (b + .16, 'squeak', .4), (b + .42, 'squeak', .3), (c, 'swipe', .3), (c + .1, 'bigpop', .35), (e, 'pop', .4)]

    def plate(self):
        return bedroom_plate()

    def dyn(self, img, t):
        a, b, c, e = self.tms()
        if t < a:
            hero(img, t)
        elif t < b:
            u = ease_back(u_(t, a, .18), 1.8)
            sw = 3 * S_(t * 9)
            an = P(img, GIRL, 300, 2230, t, expr='shocked', arm_l=20, arm_r=136, scale=1.24, look_dir=.9)
            hx, hy = an['hand_r']
            sp = jeans('front', BLUE, H=1240)
            put(img, sp, hx + 205, hy + 520 + 60 * (1 - u), 1, sw)
            lit(img, lambda d: [d.rounded_rectangle([hx - 56, hy - 34 + 27 * k, hx + 52, hy - 9 + 27 * k], 13, fill=(226, 170, 125)) for k in range(3)], 12, (4, 8, 6, .45))
        elif t < c:
            q = t - b
            y = 1010 + min(0, -260 + 1500 * q) + 14 * S_(t * 30)
            pocket_hero(img, t, item=lambda im: poke_small(im, 590 + 10 * S_(t * 17), y + 30, wig=16 * S_(t * 26)), face='scared' if q > .2 else 'sleep', look=(0, -.8), sq=.03 * abs(S_(t * 18)), wob=8 * S_(t * 34))
        else:
            q = u_(t, c, .22)
            q2 = u_(t, e, .2)

            def item(im):
                y2 = 1010 - 350 * ease_back(q, 1.6)
                if q2 > 0:
                    y3 = y2 - 120 * ease_back(q2, 1.8)
                    drop(im, tiny(190, 'happy', (0, .5)), 590 - 95 + 8 * S_(t * 9), y3 - 20)
                drop(im, tiny(400, 'happy' if q2 <= 0 else 'joy', (0, -.6)), 590 - 200, y2, (8, 14, 12, .5))
            pocket_hero(img, t, item=item, face='happy', look=(0, -.9), sq=.05 * S_(math.pi * q))


# 1 ----- Coins? Gum? Lip balm? Nope! It wasn't made for any of that.
class J1(_X):
    def tms(self):
        return W_(self, 'Coins') - .04, W_(self, 'Gum') - .06, W_(self, 'Lip') - .06, W_(self, 'Nope') - .05, W_(self, 'It') - .06, W_(self, 'made') - .05, W_(self, 'any') - .05

    def shots(self):
        a, b, c, e, f, g, h = self.tms()
        return [(0, 1.12, 1.20, 600, 1060), (b, 1.18, 1.26, 580, 1040), (c, 1.12, 1.22, 610, 1040), (e, 1.4, 1.6, 590, 1130), (f, 1.0, 1.08, CX, 1130), (g, 1.36, 1.44, 860, 1220), (h, 1.0, 1.1, CX, 1150)]

    def hits_(self):
        return (self.tms()[3],)

    def events(self):
        a, b, c, e, f, g, h = self.tms()
        return [(.03, 'cash', .3), (b, 'swipe', .25), (b + .1, 'thud', .3), (c, 'swipe', .25), (c + .1, 'pop', .35), (e, 'buzzer', .28), (f, 'whoosh', .25), (f + .12, 'pop', .3), (g, 'pop', .3), (h, 'swipe', .3), (h + .12, 'rustle', .3)]

    def plate(self):
        return bedroom_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h = self.tms()
        if t < b:
            def it(im):
                for k in range(4):
                    q = u_(t, .02 + .07 * k, .22)
                    x = 400 + 122 * k
                    drop(im, coin(92, [(226, 182, 74), (206, 212, 222), (214, 130, 80), (226, 182, 74)][k]), x - 92, 800 - 50 * (k % 2) - 900 * (1 - ease_out(q)) + 10 * S_(t * 20 + k))
            pocket_hero(img, t, item=it, face='happy', look=(0, -.8), sq=.05 * S_(math.pi * u_(t, .2, .25)))
        elif t < c:
            q = ease_back(u_(t, b, .2), 1.6)
            pocket_hero(img, t, item=lambda im: put(im, gum(), 590, 830 - 800 * (1 - q), 1.1, -8 + 5 * S_(t * 9)), face='happy', look=(0, -.8), sq=.05 * S_(math.pi * u_(t, b + .1, .25)))
        elif t < e:
            q = ease_back(u_(t, c, .2), 1.6)

            def it(im):
                put(im, balm(), 470, 830 - 800 * (1 - q), 1.1, 9 + 4 * S_(t * 9))
                put(im, balm(120), 730, 850 - 900 * (1 - ease_back(u_(t, c + .12, .2), 1.6)), 1.1, -8 + 4 * S_(t * 9))
            pocket_hero(img, t, item=it, face='sad', look=(0, -.9), sq=.05 * S_(math.pi * u_(t, c + .1, .25)))
        elif t < f:
            q = t - e

            def it(im):
                for k, sp in enumerate((gum(), balm(), coin(92), coin(92, (206, 212, 222)), balm(120), coin(92, (214, 130, 80)))):
                    vx = (-900, 700, -300, 1100, 200, 600)[k]
                    put(im, sp, 590 + vx * q, 760 - 2100 * q + 1800 * q * q, 1, 700 * q * (1 if k % 2 else -1))
            pocket_hero(img, t, item=it, face='angry', wob=20 * S_(t * 60) * math.exp(-q * 6), sq=.08 * math.exp(-q * 7))
        elif t < h:
            hit = t > f + .1
            a1 = P(img, BOY, 860, 2130, t, expr='shocked' if t < g else 'nervous', arm_l=24, arm_r=130 if t < g else 60, scale=1.2, look_dir=-.3)
            P(img, GIRL, 320, 2130, t, expr='shocked' if t < g else 'think', arm_l=100 if t < g else 20, arm_r=20, scale=1.14, look_dir=.8, phase=1)
            hx, hy = a1['head']
            if t < g:
                for k in range(8):
                    q = (t - f) * 1.7 - k * .10
                    if q > 0:
                        put(img, (coin(70), gum(), balm(), coin(70, (206, 212, 222)))[k % 4], 120 + 150 * k, -150 + 1500 * q, .7, 400 * q + 60 * k)
            else:
                put(img, gum(), hx, hy - 262, .62, 5 * S_(t * 8))
                put(img, balm(), hx + 205, hy + 150, .6, -30)
                put(img, coin(60), hx - 190, hy + 190, .9, 0)
        else:
            u = ease_out(u_(t, h, .5))
            for k, (sp, x, y) in enumerate(((gum(), 250, 1050), (coin(120), CX, 960), (balm(), 1050, 1050))):
                P(img, (GIRL, BOY, GRAN)[k], x, 2470, t, expr=('sad', 'think', 'sad')[k], arm_l=9, arm_r=9, scale=.98, phase=k)
            for k, (sp, x, y) in enumerate(((gum(), 250, 1010), (coin(120), CX, 960), (balm(), 1050, 1010))):
                floor_shadow(img, x, 1240, 130, .2)
                put(img, sp, x, y + 10 * S_(t * 8 + k), .9, 5 * S_(t * 6 + k))
                xmark(img, x, y, t, h + .08 * k + .05, 130)


# 2 ----- Go back to 1873, when blue jeans were brand new work pants.
class J2(_X):
    def tms(self):
        return W_(self, '1873') - .10, W_(self, '1873') + .62, W_(self, 'blue') - .06, W_(self, 'brand') - .06, W_(self, 'work') - .06, W_(self, 'pants') - .02

    def shots(self):
        a, b, c, e, f, g = self.tms()
        return [(0, 1.0, 1.25, CX, 1080), (a, 1.12, 1.0, CX, 1130), (b, 1.12, 1.2, CX, 1090), (c, 1.0, 1.06, CX, 1130), (e, 1.3, 1.42, CX, 1000), (f, 1.0, 1.08, CX, 1170), (g, 1.16, 1.26, 540, 1300)]

    def events(self):
        a, b, c, e, f, g = self.tms()
        return [(.02, 'whoosh', .4), (.1, 'tick', .4), (.22, 'tick', .4), (.34, 'tick', .4), (a, 'bigpop', .35), (a + .05, 'wind', .3), (b, 'swipe', .25), (c, 'swipe', .3), (e, 'chime', .4), (f, 'swipe', .3), (f + .2, 'crack', .35), (g, 'crack', .35)]

    def plate(self):
        return west_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g = self.tms()
        if t < a:
            bg(img, 'warp', warp_plate)
            q = t / a
            for k in range(20):
                an = k * 2.4 + t * 2
                r = (220 + (k * 97 + t * 2600) % 1000)
                o = 6 + r / 60
                x, y = CX + math.cos(an) * r, 1080 + math.sin(an) * r
                ImageDraw.Draw(img).line([(x, y), (x + math.cos(an) * o * 7, y + math.sin(an) * o * 7)], fill=(236, 226, 255), width=int(o * .6))
            put(img, jeans('front', BLUE, H=1000), CX, 1080, 1.15 - .75 * q, -520 * q * q - 10)
            for k, yr in enumerate(('2026', '1985', '1940', '1900')):
                p = (q * 1.5 - k * .24)
                if 0 < p < .75:
                    put(img, outlined(yr, 210, (255, 226, 110), 14), CX + (-330, 330, -320, 330)[k] * (1 - p * .8), 620 + 60 * (k % 2) + 560 * p, max(.1, 1.25 - 1.6 * p), 20 * (1 if k % 2 else -1) * p)
            return
        if t < c:
            u = ease_back(u_(t, a, .22), 1.4)
            a1 = P(img, MINER, 380, 2130 + 90 * (1 - u), t, expr='happy', talk=False, arm_l=150 + 12 * S_(t * 13), arm_r=24, scale=1.12, look_dir=.4)
            P(img, MINER2, 920, 2130 + 90 * (1 - u), t, expr='happy', arm_l=24, arm_r=150 + 12 * S_(t * 12), scale=1.12, look_dir=-.4, phase=1.5)
            dust(img, t, 2160)
            return
        if t < f:
            glow_at(img, CX, 1100, 620, (255, 236, 170), .7)
            if t < e:
                P(img, MINER, 190, 2200, t, expr='happy', arm_l=20, arm_r=112, scale=1.08, look_dir=.9)
                P(img, MINER2, 1110, 2200, t, expr='shocked' if t > e else 'happy', arm_l=112, arm_r=20, scale=1.08, look_dir=-.9, phase=1.5)
            u = ease_back(u_(t, c, .22), 2)
            put(img, jeans('front', INDIGO, H=1240), CX, 1160, max(.1, u), 4 * S_(t * 7))
            if t > e:
                twinkles(img, CX, 1080, 460, t, 10, 4, (255, 246, 190))
            return
        # digging
        s = ((t - f) * 2.7) % 1
        sw = 60 * (1 - s) if s < .75 else 60 * (s - .75) * 4
        P(img, MINER2, 1010, 2050, t, expr='happy', arm_l=30, arm_r=30, scale=.9, look_dir=-.6)
        rock(img, 240, 2130, 1.25)
        an = P(img, MINER, 700, 2180, t, expr='happy' if s < .6 else 'shocked', arm_l=70 + 70 * (1 - s if s < .75 else (s - .75) * 4), arm_r=60, scale=1.2, look_dir=-.7)
        hx, hy = an['hand_l']
        put(img, memo('pick', pickaxe), hx - 60, hy - 60, 1.05, 60 - sw)
        if .55 < s < .95:
            sparks(img, 330, 1900, (s - .55) * .37, 0, 16, 520)
            stars_burst(img, 330, 1880, s - .55, 0, 8, 190)


def dust(img, t, y):
    for k in range(5):
        q = (t * .7 + k / 5) % 1
        glow_at(img, 160 + 250 * k + 60 * q, y - 60 * q, int(60 + 70 * q), (246, 214, 166), round(.5 * (1 - q), 1))


def rock(img, x, y, s=1.0):
    lit(img, lambda d: d.polygon([(x - 210 * s, y), (x - 170 * s, y - 150 * s), (x - 60 * s, y - 230 * s), (x + 70 * s, y - 210 * s), (x + 170 * s, y - 110 * s), (x + 210 * s, y)], fill=(150, 132, 128)), 60 * s, (8, 12, 14, .45))
    lit(img, lambda d: [d.polygon([(x + a * s, y + b * s), (x + (a + 34) * s, y + (b - 22) * s), (x + (a + 50) * s, y + (b + 16) * s), (x + (a + 16) * s, y + (b + 34) * s)], fill=(250, 206, 80)) for a, b in ((-110, -110), (-10, -160), (60, -80), (-60, -50))], 10 * s, (2, 4, 4, .4), light=.8)


# 3 ----- Nobody had a phone, so to check the time, you pulled out a pocket watch.
class J3(_X):
    def tms(self):
        return W_(self, 'phone') - .10, W_(self, 'so') - .06, W_(self, 'time') - .10, W_(self, 'pulled') - .08, W_(self, 'pocket') - .08, W_(self, 'watch') - .04

    def shots(self):
        a, b, c, e, f, g = self.tms()
        return [(0, 1.0, 1.08, CX, 1150), (a, 1.12, 1.2, CX, 1050), (b, 1.42, 1.5, 700, 1080), (c, 1.0, 1.06, CX, 1080), (e, 1.0, 1.1, CX, 1120), (f, 1.0, 1.10, CX, 1120), (g, 1.32, 1.46, CX, 1060)]

    def events(self):
        a, b, c, e, f, g = self.tms()
        return [(.02, 'swipe', .3), (.15, 'pop', .3), (a, 'buzzer', .25), (b, 'swipe', .25), (c, 'bloop', .25), (e, 'whoosh', .35), (f, 'swipe', .2), (f + .05, 'chime', .4), (g, 'tick', .5), (g + .15, 'tick', .5), (g + .3, 'tick', .5)]

    def plate(self):
        return west_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g = self.tms()
        if t < b:
            u = ease_back(u_(t, .02, .25), 1.6)
            P(img, MINER, 240, 2160, t, expr='think' if t < a else 'shocked', arm_l=20, arm_r=95, scale=1.08, look_dir=.9)
            P(img, MINER2, 1060, 2160, t, expr='think' if t < a else 'shocked', arm_l=95, arm_r=20, scale=1.08, look_dir=-.9, phase=1.5)
            put(img, phone(760), CX, 980 - 900 * (1 - u) + 14 * S_(t * 6), 1, 6 * S_(t * 5))
            xmark(img, CX, 980, t, a + .02, 300)
            return
        if t < e:
            # squinting at the sun
            glow_at(img, 300, 640, 330, (255, 240, 170), 1.0)
            lit(img, lambda d: [d.polygon([(300 + math.cos(q) * 210, 640 + math.sin(q) * 210), (300 + math.cos(q + .16) * 140, 640 + math.sin(q + .16) * 140), (300 + math.cos(q - .16) * 140, 640 + math.sin(q - .16) * 140)], fill=(255, 206, 70)) for q in np.linspace(t, t + 2 * math.pi, 13)[:-1]] + [d.ellipse([176, 516, 424, 764], fill=(255, 220, 90))], 50, None, light=.5)
            obj_face(ImageDraw.Draw(img), 300, 620, 26, 'happy', (.8, .8), cheeks=False)
            P(img, MINER, 720, 2140, t, expr='think' if t < c else 'nervous', arm_l=140 + 8 * S_(t * 10), arm_r=60, scale=1.24, look_dir=-1)
            return
        if t < f:
            u = ease_out(u_(t, e, .3))
            an = P(img, MINER, 420, 2190, t, expr='happy', arm_l=20, arm_r=20 + 142 * u, scale=1.3, look_dir=.8)
            hx, hy = an['hand_r']
            tx, ty = hx + 150 * u + 16 * S_(t * 9), hy + 60 + 170 * u
            chain(img, bez((560, 1880), (900, 2050), (tx, ty - 200), 24), 13)
            watch_at(img, tx, ty + 60, 190, 8 * S_(t * 9), .55 + .45 * u, t=t)
            chain(img, bez((hx, hy), (hx + 90 * u, hy - 60 * u), (tx, ty - 215), 12), 13)
            twinkles(img, tx, ty, 290, t, 6, 3)
            return
        # giant watch swinging
        r = 9 * S_((t - f) * 6)
        glow_at(img, CX, 1080, 640, (255, 236, 170), .6)
        k = ease_back(u_(t, f, .22), 1.5)
        x = CX + 60 * S_((t - f) * 6)
        q = watch_at(img, x, 1120, 400, r, max(.2, k), t=t, hm=(10, 9))
        chain(img, [(CX, -40), q], 24)
        twinkles(img, CX, 1090, 560, t, 8, 6)


# 4 ----- So the very first Levi's came with a tiny pocket, just for your watch!
class J4(_X):
    def tms(self):
        return W_(self, 'first') - .05, W_(self, 'came') - .05, W_(self, 'tiny') - .14, W_(self, 'just') - .10, W_(self, 'watch') - .10, W_(self, 'watch') + .30

    def shots(self):
        a, b, c, e, f, g = self.tms()
        return [(0, 1.0, 1.05, CX, 1130), (a, 1.34, 1.42, 360, 1130), (b, 1.0, 1.08, CX, 1100), (c, 1.0, 1.10, 600, 1130), (e, 1.0, 1.06, 600, 1010), (f, 1.12, 1.24, 590, 1010), (g, 1.36, 1.44, 590, 950)]

    def hits_(self):
        return (self.tms()[2] + .14,)

    def events(self):
        a, b, c, e, f, g = self.tms()
        return [(.02, 'swipe', .25), (a, 'pop', .3), (b, 'rustle', .4), (c + .13, 'thud', .5), (c + .3, 'tick', .4), (c + .4, 'tick', .4), (c + .5, 'tick', .4), (e, 'whoosh', .3), (f, 'bigpop', .3), (f + .08, 'chime', .4), (g, 'pop', .25)]

    def plate(self):
        return tailor_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g = self.tms()
        if t < c:
            m = t >= b
            P(img, TAILOR, 360 if not m else 240, 2090, t, expr='happy', talk=False, arm_l=30, arm_r=(50 + 20 * S_(t * 22)) if not m else 118, scale=1.16, look_dir=.8)
            if not m:
                desk(img, 1590)
                sewing(img, 860, 1600, t)
                spools(img, 1600)
            else:
                glow_at(img, 780, 1150, 600, (255, 230, 170), .6)
                u = ease_back(u_(t, b, .2), 1.7)
                put(img, jeans('front', INDIGO, H=1260, old=True), 800, 1190, max(.2, u), 4 * S_(t * 8))
                twinkles(img, 800, 1080, 480, t, 8, 4)
            return
        if t < e:
            q = u_(t, c, .14)
            s = 1 + 1.3 * (1 - q)
            pocket_hero(img, t, INDIGO, sc=s, oy=-300 * (1 - q), rot=16 * (1 - q), face='sleep' if t < c + .34 else 'happy', look=(0, .2))
            stars_burst(img, 590, 1180, t, c + .13, 12, 720)
            if t > c + .2:
                x = 262 + 656 * u_(t, c + .2, e - c - .3)
                needle(img, x, 958 - 40 * abs(S_(t * 44)))
            return
        q = u_(t, e, f - e + .05)
        y = 860 - 900 * (1 - ease_out(q)) + (10 * S_(t * 9))
        jo = t >= f

        def it(im):
            top = watch_at(im, 590, y, 250, 5 * S_(t * 7), t=t, face='joy' if jo else 'happy', look=(0, .9))
            chain(im, bez(top, (900, top[1] - 160), (1250, 560), 24), 17)
        pocket_hero(img, t, INDIGO, item=it, face='joy' if jo else 'happy', look=(0, -.9), sq=.06 * S_(math.pi * u_(t, f - .05, .25)))
        if jo:
            for k in range(7):
                p = ((t - f) * 1.3 + k / 7) % 1
                heart(img, 190 + 135 * k + 20 * S_(t * 6 + k), 900 - 560 * p, 22 + 34 * S_(math.pi * p))


def needle(img, x, y):
    lit(img, lambda d: [d.polygon([(x - 9, y - 330), (x + 9, y - 330), (x + 2, y), (x - 2, y)], fill=(222, 228, 238))], 8, (10, 14, 8, .45), light=.8)
    lit(img, lambda d: d.rounded_rectangle([x - 34, y - 470, x + 34, y - 300], 12, fill=(60, 60, 72)), 26, (8, 14, 10, .45), light=.6)


def sewing(img, x, y, t):
    c = (44, 46, 60)
    b = 16 * abs(S_(t * 26))
    lit(img, lambda d: d.rounded_rectangle([x - 300, y - 60, x + 300, y], 16, fill=(150, 92, 56)), 18, (0, 12, 12, .5))
    lit(img, lambda d: [d.rounded_rectangle([x + 110, y - 400, x + 230, y - 56], 40, fill=c), d.rounded_rectangle([x - 250, y - 410, x + 230, y - 290], 54, fill=c), d.rounded_rectangle([x - 256, y - 400, x - 160, y - 210], 26, fill=c)], 40, (8, 14, 12, .5), light=.7)
    lit(img, lambda d: [d.rectangle([x - 216, y - 214, x - 200, y - 90 + b], fill=(214, 220, 230)), d.rounded_rectangle([x - 236, y - 92 + b, x - 180, y - 76 + b], 5, fill=(214, 220, 230))], 7, None, light=.7)
    lit(img, lambda d: d.ellipse([x + 180, y - 460, x + 380, y - 260], outline=(196, 74, 62), width=30), 14, (6, 12, 10, .45))
    q = ImageDraw.Draw(img)
    for k in range(3):
        a = t * 14 + k * 2.09
        q.line([(x + 280, y - 360), (x + 280 + math.cos(a) * 76, y - 360 + math.sin(a) * 76)], fill=(150, 52, 46), width=14)
    lit(img, lambda d: d.rounded_rectangle([x - 60, y - 382, x + 70, y - 352], 14, fill=(226, 180, 84)), 9, None, light=.7)
    d2 = memo('fold', lambda: Image.fromarray(cloth(560, 90, [[(6, 26), (300, 10), (552, 30), (540, 84), (14, 84)]], denim_arr(560, 90, INDIGO, 3, 6), 20, stitches=[[(20, 66), (540, 66)]], sw=5, sl=15)))
    drop(img, d2, x - 480 + (t * 60) % 40, y - 128, (0, 10, 8, .5))


def spools(img, y):
    for k, c in enumerate(((232, 156, 70), (196, 72, 62), (70, 130, 120))):
        x = 1000 + 110 * k
        lit(img, lambda d: d.rounded_rectangle([x - 34, y + 20 - 90, x + 34, y + 20], 10, fill=c), 26, (5, 8, 8, .4))
        lit(img, lambda d: [d.rounded_rectangle([x - 44, y - 82, x + 44, y - 62], 7, fill=(214, 170, 110)), d.rounded_rectangle([x - 44, y + 12, x + 44, y + 32], 7, fill=(214, 170, 110))], 8, (0, 4, 4, .4))


# 5 ----- But here's the weird part: it's older than your left back pocket!
def grandpa(img, x, y, w, t, talk=False):
    """Tiny pocket as a very old gentleman."""
    rot = 4 * S_(t * 6)
    im = Image.new('RGBA', (int(w * 1.7), int(w * 2.0)), (0, 0, 0, 0))
    cx, top = im.width / 2, w * .62
    drop(im, tiny(w, 'happy', (.4, .2), talk, INDIGO), cx - w / 2, top, None)
    e, ex, ey = w * .098, cx, top + w * .52
    lit(im, lambda d: [d.ellipse([ex + s * w * .126 - w * .13, ey - w * .13, ex + s * w * .126 + w * .13, ey + w * .13], outline=(214, 164, 70), width=int(w * .026)) for s in (-1, 1)], w * .012, (2, 4, 3, .4))
    lit(im, lambda d: [d.ellipse([ex + s * w * .13 - w * .15, ey + w * .13, ex + s * w * .13 + w * .15, ey + w * .25], fill=(244, 244, 248)) for s in (-1, 1)], w * .06, (2, 6, 5, .4))
    lit(im, lambda d: [d.line([(ex + s * w * .04, ey - w * .22), (ex + s * w * .24, ey - w * .19)], fill=(244, 244, 248), width=int(w * .05)) for s in (-1, 1)], w * .02, (2, 4, 3, .3))
    lit(im, lambda d: [d.rounded_rectangle([cx - w * .27, top - w * .50, cx + w * .27, top + w * .02], w * .05, fill=(56, 48, 70)), d.rounded_rectangle([cx - w * .43, top - w * .05, cx + w * .43, top + w * .06], w * .05, fill=(56, 48, 70))], w * .1, (3, 9, 8, .45))
    lit(im, lambda d: d.rectangle([cx - w * .27, top - w * .15, cx + w * .27, top - w * .05], fill=(196, 62, 66)), w * .05, None)
    legs(img, x, y + w * .70, w * .15, w * .30, t)
    im = im.rotate(rot, resample=Image.BICUBIC)
    drop(img, im, x - im.width / 2, y - im.height / 2)
    # cane
    hx = x + w * .72
    pts = [(hx + w * .22, y + w * .10)] + bez((hx + w * .22, y + w * .02), (hx + w * .11, y - w * .16), (hx, y + w * .02), 12) + [(hx, y + w * 1.02)]
    lit(img, lambda d: d.line(pts, fill=(140, 86, 50), width=int(w * .07), joint='curve'), w * .035, (6, 10, 8, .4))


def legs(img, x, y, dx, h, t, shoe=(70, 48, 44)):
    j = 10 * S_(t * 11)
    lit(img, lambda d: [d.line([(x + s * dx, y), (x + s * dx, y + h + s * j)], fill=(60, 84, 140), width=int(dx * .5)) for s in (-1, 1)], dx * .24, (4, 8, 6, .4))
    lit(img, lambda d: [d.ellipse([x + s * dx * 1.25 - dx * .85, y + h + s * j - dx * .5, x + s * dx * 1.25 + dx * .85, y + h + s * j + dx * .4], fill=shoe) for s in (-1, 1)], dx * .4, (4, 10, 8, .45), light=.5)


class J5(_X):
    def tms(self):
        return W_(self, 'weird') - .06, W_(self, "it's") - .08, W_(self, 'older') + .22, W_(self, 'left') - .08, W_(self, 'pocket') - .06

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0, 1.12, 1.24, 620, 1060), (.36, 1.34, 1.42, 610, 1040), (a, 1.85, 2.1, 590, 1130), (b, 1.0, 1.08, CX, 1120), (c, 1.32, 1.40, CX, 1200), (e, 1.0, 1.05, CX, 1080), (f, 1.24, 1.36, 900, 1130)]

    def events(self):
        a, b, c, e, f = self.tms()
        return [(.05, 'bloop', .35), (.36, 'swipe', .25), (a, 'riser', .3), (a + .3, 'squeak', .25), (b, 'swipe', .3), (b + .08, 'bigpop', .35), (c, 'bloop', .3), (e, 'swipe', .3), (e + .08, 'pop', .3), (f, 'squeak', .4)]

    def plate(self):
        return bedroom_plate()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < b:
            lk = (.9 * S_(t * 7), 0) if t < a else (0, .1)
            pocket_hero(img, t, face='happy', look=lk, talk=t >= a and talk_(t), sq=.02 * S_(t * 14))
            speech(img, 770 if t < a else 700, 735 if t < a else 790, 'PSST!', t, .04, 110)
            return
        if t < e:
            bg(img, 'tl', tailor_plate)
            glow_at(img, 590, 1050, 560, (255, 224, 160), .7)
            u = ease_back(u_(t, b, .22), 1.7)
            floor_shadow(img, CX - 30, 1736, 300, .5)
            grandpa(img, CX - 30, 1150 + 400 * (1 - u), 540, t, talk_(t))
            return
        u = ease_back(u_(t, e, .22), 1.8)
        floor_shadow(img, 330, 1700, 300, .3)
        floor_shadow(img, 920, 1700, 340, .3)
        grandpa(img, 310, 1240, 420, t)
        s = max(.1, u)
        sp = memo('bb', lambda: self.baby())
        y = 1130 - 40 * abs(S_(t * 11))
        legs(img, 900, y + 330 * s, 80, 170, t, (255, 150, 180))
        put(img, sp, 900, y, s, 5 * S_(t * 11))

    def baby(self):
        im = Image.new('RGBA', (760, 940), (0, 0, 0, 0))
        p = back_pocket(BLUE, s=2.5, period=8, big=True)
        x0, y0 = 380 - p.width / 2, 240
        drop(im, p, x0, y0, None)
        d = ImageDraw.Draw(im)
        obj_face(d, 380, 500, 62, 'scared', (-.7, 0), cheeks=False)
        bonnet(im, 380, 330, 620)
        d = ImageDraw.Draw(im)
        for s in (-1, 1):
            lit(im, lambda q: q.ellipse([380 + s * 170 - 44, 560, 380 + s * 170 + 44, 620], fill=(255, 150, 160)), 18, None, dark=.1)
        pacifier(im, 380, 650, 92)
        return im


def talk_(t):
    return int(t * 8) % 2 == 0


# 6 ----- The first jeans only had one pocket in the back. The left one showed up around 1901.
def rope(img, y=600, t=0):
    pts = bez((54, y + 30), (CX, y + 90 + 6 * S_(t * 3)), (PW - 54, y + 30), 30)
    lit(img, lambda d: d.line(pts, fill=(236, 222, 190), width=12), 5, (4, 10, 6, .4))


def pegs(img, xs, y):
    for x in xs:
        lit(img, lambda d: d.rounded_rectangle([x - 14, y - 40, x + 14, y + 60], 8, fill=(214, 164, 100)), 10, (3, 5, 5, .4))
        lit(img, lambda d: d.rectangle([x - 16, y + 2, x + 16, y + 14], fill=(170, 176, 188)), 5, None)


def hung(img, sp, x, y, rot):
    """Jeans pinned at the top centre (x, y), swinging by rot degrees."""
    big = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    a = math.radians(rot)
    dy = -sp.height / 2 + 20
    ox, oy = dy * math.sin(a), dy * math.cos(a)
    drop(img, big, x - ox - big.width / 2, y - oy - big.height / 2, (22, 26, 18, .4))


class J6(_X):
    def tms(self):
        return W_(self, 'only') - .06, W_(self, 'one') - .06, W_(self, 'back') - .10, W_(self, 'left') - .22, W_(self, 'showed') - .06, W_(self, 'around') - .06, W_(self, '1901') + .28

    def shots(self):
        a, b, c, e, f, g, h = self.tms()
        return [(0, 1.0, 1.05, CX, 1130), (a, 1.3, 1.36, 700, 1010), (b, 1.55, 1.7, 800, 1010), (c, 1.40, 1.52, 500, 1010), (e, 1.0, 1.05, CX, 1080), (f, 1.34, 1.46, 540, 1010), (g, 1.0, 1.06, CX, 1150), (h, 1.42, 1.54, CX, 1010)]

    def hits_(self):
        return (self.tms()[4] + .12,)

    def events(self):
        a, b, c, e, f, g, h = self.tms()
        return [(.02, 'wind', .35), (.1, 'pop', .25), (a, 'swipe', .25), (b, 'ding', .4), (c, 'bloop', .35), (e, 'whoosh', .35), (e + .35, 'squeak', .25), (f + .12, 'thud', .5), (g, 'party', .35), (h, 'pop', .3)]

    def plate(self):
        return field_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h = self.tms()
        two = t >= f + .12
        r = 2.4 * S_(t * 3.4)
        rope(img, 590, t)
        x, y, H = CX, 640, 1290
        k = H / 1400
        hung(img, jeans('back', INDIGO, (1 if two else 0, 1), H=H, old=True), x, y, r)
        pegs(img, (x - 200, x + 200), 648)
        lx, ly = x + (302 - 450) * k, y + 445 * k - 20 * 1        # left pocket centre
        rx, ry = x + (598 - 450) * k, ly
        if t < a:
            P(img, FARMW, 165, 2120, t, expr='happy', arm_l=20, arm_r=140 + 10 * S_(t * 9), scale=1.02, look_dir=.8)
            P(img, MINER2, 1140, 2120, t, expr='happy', arm_l=140 + 10 * S_(t * 9), arm_r=20, scale=1.02, look_dir=-.8, phase=1)
        elif t < c:
            if t >= b:
                ering(img, rx, ry, 170, 175, t, b, (255, 214, 50), 18)
        elif t < e:
            q = u_(t, c, .3)
            pts = [(lx - 100, ly - 112), (lx + 100, ly - 112), (lx + 90, ly + 62), (lx, ly + 112), (lx - 90, ly + 62), (lx - 100, ly - 112)]
            pp = np.array(pts)
            S = np.r_[0, np.cumsum(np.hypot(*np.diff(pp, axis=0).T))]
            d = ImageDraw.Draw(img)
            n = int(S[-1] / 34 * q)
            for j in range(n):
                s0 = (j * 34 + t * 60) % S[-1]
                A = [np.interp(s0, S, pp[:, i]) for i in (0, 1)]
                B = [np.interp(min(S[-1], s0 + 20), S, pp[:, i]) for i in (0, 1)]
                d.line([tuple(A), tuple(B)], fill=(255, 255, 255), width=9)
        elif t < f + .12:
            q = u_(t, e, f - e - .02)
            q3 = u_(t, f, .12)
            px = -140 + 420 * ease_out(q)
            py = 1010 - 60 * abs(S_(q * 9))
            px, py = px + (lx - px) * q3, py + (ly - py) * q3 - 160 * S_(math.pi * q3)
            s = 1.35 - .35 * q3
            sp = memo('newp', self.newp)
            put(img, sp, px, py, s * k * .5, 10 * S_(t * 14) * (1 - q3))
        if two:
            if t < g:
                stars_burst(img, lx, ly, t, f + .12, 12, 420)
            d = ImageDraw.Draw(img)
            obj_face(d, lx, ly - 4, 27, 'happy', (.8, 0), cheeks=False)
            obj_face(d, rx, ry - 4, 27, 'happy', (-.8, 0), cheeks=False)
        if t >= g:
            confetti(img, t, g, 70)
        if g <= t < h:
            P(img, FARMW, 165, 2120 - 40 * abs(S_(t * 10)), t, expr='happy', arm_l=150 + 12 * S_(t * 14), arm_r=20, scale=1.02, look_dir=.8)
            P(img, MINER2, 1140, 2120 - 40 * abs(S_(t * 10 + 1)), t, expr='happy', arm_l=20, arm_r=150 + 12 * S_(t * 14), scale=1.02, look_dir=-.8, phase=1)

    def newp(self):
        """The late back pocket with a face, waving little arms."""
        im = Image.new('RGBA', (860, 760), (0, 0, 0, 0))
        lit(im, lambda d: [d.line([(190, 330), (90, 250), (60, 130)], fill=dk(INDIGO, 1.4), width=34, joint='curve'), d.line([(670, 330), (770, 250), (800, 130)], fill=dk(INDIGO, 1.4), width=34, joint='curve'), d.ellipse([24, 80, 100, 156], fill=(255, 255, 255)), d.ellipse([762, 80, 838, 156], fill=(255, 255, 255))], 18, None)
        p = back_pocket(INDIGO, s=2.4, period=8, big=True)
        drop(im, p, 430 - p.width / 2, 100, None)
        obj_face(ImageDraw.Draw(im), 430, 330, 60, 'happy', (.6, 0), True, cheeks=False)
        return im


# 7 ----- Then in World War Two, metal was precious, so the tiny pocket lost its rivets.
def rivet_guy(img, x, y, r, rot=0):
    """A rivet doing its duty: tiny face, tiny helmet, salute."""
    im = Image.new('RGBA', (int(r * 3.4), int(r * 3.4)), (0, 0, 0, 0))
    c = im.width / 2
    lit(im, lambda d: d.line([(c + r * .8, c + r * .3), (c + r * 1.4, c - r * .1), (c + r * .78, c - r * .52)], fill=(190, 104, 58), width=max(4, int(r * .2)), joint='curve'), r * .1, None)
    rv = rivet(int(r))
    drop(im, rv, c - rv.width / 2, c - rv.height / 2, None)
    obj_face(ImageDraw.Draw(im), c, c + r * .02, r * .23, 'happy', (.2, -.2), cheeks=False)
    lit(im, lambda d: [d.pieslice([c - r * .86, c - r * 1.22, c + r * .86, c + r * .38], 180, 360, fill=(104, 122, 78)), d.rounded_rectangle([c - r * 1.02, c - r * .50, c + r * 1.02, c - r * .32], r * .09, fill=(84, 100, 62))], r * .3, (2, 5, 4, .4))
    put(img, im, x, y, 1, rot)


class J7(_X):
    def tms(self):
        return W_(self, 'War') - .05, W_(self, 'metal') - .08, W_(self, 'precious') - .06, W_(self, 'so') - .08, W_(self, 'pocket') - .06, W_(self, 'lost') - .06, W_(self, 'rivets') - .06, W_(self, 'rivets') + .28

    def shots(self):
        a, b, c, e, f, g, h, i = self.tms()
        return [(0, 1.0, 1.05, CX, 1130), (a, 1.36, 1.44, 330, 1150), (b, 1.0, 1.08, CX, 1120), (c, 1.32, 1.44, CX, 1020), (e, 1.0, 1.05, 640, 1060), (f, 1.3, 1.38, 590, 1120), (g, 1.04, 1.08, 660, 1010), (h, 1.08, 1.14, 670, 1000), (i, 1.4, 1.5, 590, 1100)]

    def hits_(self):
        return (self.tms()[5], self.tms()[6])

    def events(self):
        a, b, c, e, f, g, h, i = self.tms()
        return [(.02, 'rattle', .35), (a, 'swipe', .25), (b, 'swipe', .25), (c, 'chime', .4), (e, 'whoosh', .3), (f, 'riser', .3), (g, 'pop', .45), (g + .3, 'ding', .35), (h, 'pop', .45), (h + .3, 'ding', .35), (i, 'bloop', .35)]

    def plate(self):
        return war_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i = self.tms()
        if t < b:
            floor_shadow(img, CX, 2036, 520, .6)
            memo_sc = memo('scr', self.scr)
            for k in range(7):
                q = (t * 1.5 + k / 7) % 1
                sd = 1 if k % 2 else -1
                r = memo(('nut', k % 3), lambda: self.nut(k % 3))
                put(img, r, CX + sd * 560 * (1 - q), 1420 - 900 * q * (1 - q) * 2.2 + 280 * q, .8, 420 * q)
            P(img, RIVW, 250, 2110, t, expr='happy', arm_r=24, arm_l=(150 if int(t * 5) % 2 else 125), scale=1.08, look_dir=.7)
            P(img, SOLD, 1050, 2110, t, expr='happy', arm_r=(125 if int(t * 5) % 2 else 150), arm_l=24, scale=1.08, look_dir=-.7, phase=1)
            paste_at(img, memo_sc, 0, 0)
            crate(img, CX, 1780, 2030, 560)
            return
        if t < e:
            glow_at(img, CX, 1050, 640, (255, 226, 130), .9)
            for k, (lk, x) in enumerate(((RIVW, 170), (SOLD, 1126))):
                P(img, lk, x, 2170, t, expr='shocked' if t < c else 'happy', arm_l=20 if k == 0 else 108, arm_r=108 if k == 0 else 20, scale=1.06, look_dir=.9 - 1.8 * k, phase=k)
            # velvet pillow on a stand
            lit(img, lambda d: d.polygon([(480, 1430), (816, 1430), (860, 2100), (436, 2100)], fill=(236, 226, 206)), 60, (10, 16, 14, .45))
            lit(img, lambda d: d.rounded_rectangle([440, 1396, 856, 1450], 16, fill=(250, 242, 226)), 18, (0, 12, 10, .45))
            lit(img, lambda d: d.rounded_rectangle([420, 1250, 876, 1410], 74, fill=(168, 36, 66)), 70, (0, 12, 10, .5), light=.5)
            lit(img, lambda d: [d.ellipse([396, 1300, 446, 1350], fill=(244, 196, 80)), d.ellipse([850, 1300, 900, 1350], fill=(244, 196, 80))], 18, None, light=.7)
            put(img, rivet(200), CX, 1080 + 14 * S_(t * 6), .55 + .45 * ease_back(u_(t, b, .2), 1.8), 0)
            twinkles(img, CX, 1080, 400, t, 9, 8)
            return
        riv = (0 if t >= g else 1, 0 if t >= h else 1)
        fc = 'happy' if t < f else 'scared'
        if t >= i:
            fc = 'sad'
        near = 1 if f < t < i else 0
        pocket_hero(img, t, INDIGO, face=fc, look=((-.7 if t < h else .9) if t >= g else 0, -.8 if t < i else -.4), riv=riv, wob=near * 6 * S_(t * 50), sq=.02 * near)
        # scrap bucket lowered on a rope
        d0 = ease_back(u_(t, e + .06, .3), 1.2)
        bx, by = 1020, -260 + 1010 * d0 + 6 * S_(t * 9)
        lit(img, lambda d: d.line([(bx, -40), (bx, by - 170)], fill=(214, 180, 120), width=14), 6, (5, 10, 6, .4))
        lit(img, lambda d: d.arc([bx - 130, by - 190, bx + 130, by + 110], 180, 360, fill=(150, 158, 172), width=14), 6, (4, 8, 6, .4), light=.7)
        lit(img, lambda d: d.ellipse([bx - 146, by - 60, bx + 146, by + 10], fill=(70, 78, 92)), 10, (6, 12, 10, .4))
        for k, (t0, x0) in enumerate(((g, 314), (h, 866))):
            q = u_(t, t0, .30)
            if t >= t0 and q < 1:
                x = x0 + (bx - x0) * q
                y = 960 + (by - 40 - 960) * q - (420 - 160 * k) * S_(math.pi * q)
                rivet_guy(img, x, y, 40 + 58 * S_(math.pi * min(1, q * 1.2)), 25 * (1 - 2 * q))
                if q < .8:
                    stars_burst(img, x0, 960, t, t0, 8, 200)
            elif t >= t0:
                rivet_guy(img, bx - 60 + 118 * k, by - 62 + 12 * S_(t * 14 + k * 2), 56, 8 * S_(t * 9 + k))
        lit(img, lambda d: d.polygon([(bx - 146, by - 26), (bx + 146, by - 26), (bx + 112, by + 210), (bx - 112, by + 210)], fill=(168, 176, 190)), 70, (8, 18, 14, .5), light=.7)
        lit(img, lambda d: [d.rounded_rectangle([bx - 152, by - 34, bx + 152, by - 4], 12, fill=(196, 204, 216)), d.rounded_rectangle([bx - 122, by + 150, bx + 122, by + 172], 8, fill=(150, 158, 172))], 10, (0, 5, 4, .4), light=.7)
        put(img, outlined('METAL', 62, (206, 60, 56), 7, (255, 255, 255), shadow=False), bx, by + 76)

    def scr(self):
        im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        scrap(im, CX, 1850, 15, 3, 210)
        return im

    def nut(self, k):
        im = Image.new('RGBA', (180, 180), (0, 0, 0, 0))
        if k == 0:
            lit(im, lambda d: d.polygon([(90 + math.cos(a) * 78, 90 + math.sin(a) * 78) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], fill=(186, 192, 204)), 20, None, light=.6)
            lit(im, lambda d: d.ellipse([58, 58, 122, 122], fill=(70, 78, 92)), 8, None)
        elif k == 1:
            lit(im, lambda d: [d.ellipse([10, 40, 110, 140], fill=(206, 146, 96)), d.rounded_rectangle([100, 80, 176, 100], 9, fill=(150, 100, 66))], 30, None, light=.6)
            lit(im, lambda d: d.ellipse([26, 56, 94, 124], fill=(150, 100, 66)), 12, None)
        else:
            lit(im, lambda d: d.rounded_rectangle([50, 30, 130, 150], 14, fill=(170, 178, 192)), 32, None, light=.7)
        return im


# 8 ----- But the pocket itself? Never left.
WASH = [((46, 46, 56), 'happy'), ((126, 168, 214), 'joy'), ((214, 112, 150), 'joy')]


class J8(_X):
    def tms(self):
        return W_(self, 'pocket') - .05, W_(self, 'itself') + .10, W_(self, 'Never') - .08, W_(self, 'left') - .12, W_(self, 'left') + .16

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0, 1.0, 1.05, 600, 1060), (a, 1.36, 1.46, 590, 1110), (b, 1.7, 1.9, 590, 1140), (c, 1.12, 1.2, 600, 1090), (e, 1.0, 1.06, 600, 1090), (f, 1.24, 1.32, 590, 1090)]

    def events(self):
        a, b, c, e, f = self.tms()
        return [(.02, 'swipe', .25), (a, 'pop', .25), (b, 'riser', .25), (c, 'bigpop', .35), (e, 'pop', .35), (f, 'pop', .35), (f + .04, 'chime', .3)]

    def plate(self):
        return hero_layers(INDIGO)[0].copy()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < c:
            pocket_hero(img, t, INDIGO, face='scared' if t >= b else 'sad', look=(.95 * S_(t * 8), 0) if t < b else (0, 0), riv=(0, 0), wob=5 * S_(t * 40) * (t >= b))
            if t >= a:
                sweat(img, 880, 1040, t)
            return
        k = 0 if t < e else 1 if t < f else 2
        t0 = (c, e, f)[k]
        pocket_hero(img, t, WASH[k][0], face=WASH[k][1], look=(0, 0), sq=.09 * math.exp(-(t - t0) * 9) * math.cos((t - t0) * 30))
        twinkles(img, 590, 1130, 520, t, 9, 3 + k)


# 9 ----- And today, your phone tells the time, and it doesn't even fit in there!
class J9(_X):
    def tms(self):
        return W_(self, 'phone') - .08, W_(self, 'time') - .08, W_(self, 'and', 1) - .06, W_(self, 'even') - .08, W_(self, 'fit') - .04, W_(self, 'there') + .06

    def shots(self):
        a, b, c, e, f, g = self.tms()
        return [(0, 1.0, 1.06, CX, 1140), (a, 1.0, 1.08, CX, 1100), (b, 1.36, 1.5, CX, 860), (c, 1.04, 1.1, 600, 1030), (e, 1.12, 1.16, 600, 1020), (f, 1.26, 1.34, 590, 1060), (g, 1.0, 1.08, CX, 1130)]

    def hits_(self):
        return (self.tms()[3] + .12, self.tms()[4] + .06)

    def events(self):
        a, b, c, e, f, g = self.tms()
        return [(.02, 'swipe', .3), (a, 'pop', .3), (b, 'ding', .4), (c, 'whoosh', .3), (e + .1, 'thud', .45), (f + .06, 'thud', .45), (f + .1, 'squeak', .35), (g, 'bloop', .35)]

    def plate(self):
        return bedroom_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g = self.tms()
        if t < a:
            an = P(img, GIRL, 520, 2170, t, expr='happy', talk=False, arm_l=20, arm_r=128 + 10 * S_(t * 11), scale=1.22, look_dir=.8)
            hx, hy = an['hand_r']
            put(img, phone(420), hx + 10, hy - 110, 1, 6 * S_(t * 9))
            return
        if t < c:
            glow_at(img, CX, 1050, 700, (255, 190, 226), .8)
            u = ease_back(u_(t, a, .22), 1.6)
            put(img, phone(1300), CX, 1130 + 700 * (1 - u), 1, 3 * S_(t * 7))
            twinkles(img, CX, 960, 560, t, 7, 12)
            return
        if t < g:
            ph = phone(1240, 'happy' if t < e else 'scared')
            # two failed slams onto the pocket
            if t < e:
                y = 40 + 14 * S_(t * 12)
                rot = 0
            elif t < f:
                q = u_(t, e, .12)
                y = 40 + 290 * q - 120 * S_(math.pi * u_(t, e + .12, .14))
                rot = 4 * S_(t * 40)
            else:
                q = u_(t, f, .07)
                y = 200 + 150 * q
                rot = 9 * q + 2 * S_(t * 50)
            hit = t > e + .1
            pocket_hero(img, t, item=lambda im: put(im, ph, 590, y, 1, rot), face='happy' if not hit else 'scared', look=(0, -.9), wob=10 * S_(t * 50) if hit else 0, sq=-.05 if hit else 0)
            if hit:
                for t0 in (e + .1, f + .06):
                    for x0 in (280, 900):
                        stars_burst(img, x0, 890, t, t0, 9, 230)
                sweat(img, 960, 1060, t)
            return
        a1 = P(img, GIRL, 300, 2200, t, expr='think', arm_l=60 + 8 * S_(t * 9), arm_r=14, scale=1.12, look_dir=.8)
        P(img, BOY, 1010, 2200, t, expr='shocked', arm_l=14, arm_r=100, scale=1.12, look_dir=-.8, phase=1)
        q = t - g
        put(img, tiny(300, 'joy', col=BLUE), CX, 1090 - 50 * abs(S_(t * 11)), 1, 5 * S_(t * 9))
        put(img, phone(430, 'sad'), CX + 10, 1660 + 8 * S_(q * 9), 1, 78)


# 10 ---- So next time you put on jeans, ask somebody: (loops into the question)
class J10(_X):
    def tms(self):
        w = [w for w in self.words if w['w'].startswith('somebody')][0]
        return W_(self, 'time') - .02, W_(self, 'put') - .06, W_(self, 'jeans') - .06, W_(self, 'ask') - .08, W_(self, 'somebody') - .04, w['t1'] + .02

    def shots(self):
        a, b, c, e, f, g = self.tms()
        return [(0, 1.0, 1.05, CX, 1130), (a, 1.36, 1.42, 440, 1120), (b, 1.0, 1.06, CX, 1160), (c, 1.3, 1.4, 640, 1500), (e, 1.0, 1.05, CX, 1150), (f, 1.4, 1.5, 940, 1110), (g, 1.3, 1.12, 605, 1160)]

    def events(self):
        a, b, c, e, f, g = self.tms()
        return [(.02, 'swipe', .3), (a, 'pop', .25), (b, 'whoosh', .3), (b + .2, 'pop', .3), (c, 'chime', .3), (e, 'swipe', .3), (f, 'pop', .3), (g, 'swipe', .3), (g + .1, 'chime', .3)]

    def plate(self):
        return bedroom_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g = self.tms()
        if t < b:
            an = P(img, GIRL, 440, 2190, t, expr='happy', talk=talk_(t), arm_l=150 + 10 * S_(t * 10), arm_r=40, scale=1.2, look_dir=.8)
            put(img, tiny(330, 'happy', (-.7, 0), talk_(t + .06)), 960, 1080 + 24 * S_(t * 6), ease_back(u_(t, 0, .22), 1.8), 6 * S_(t * 7))
            return
        if t < e:
            # hopping into the jeans
            q = u_(t, b, .34)
            hop = 90 * abs(S_((t - b) * 9))
            wearing(img, GIRL, 640, 2230 - hop, t, .12 + .88 * ease_back(q, 1.3) if q < 1 else 1.0, 1.3, expr='happy', arm_l=48 + 20 * S_(t * 14), arm_r=48 - 20 * S_(t * 14))
            if q >= 1:
                twinkles(img, 640, 1850, 420, t, 9, 6)
            return
        if t < g:
            P(img, GRAN, 960, 2150, t, expr='think' if t < f else 'shocked', arm_l=20, arm_r=(24 if t < f else 130), scale=1.14, look_dir=-.8)
            if t < f:
                P(img, GIRL, 300, 2200, t, expr='happy', talk=talk_(t), arm_l=100 + 12 * S_(t * 11), arm_r=36, scale=1.14, look_dir=.8, phase=1)
            return
        hero(img, t + 10, g + 9.9)


SCENES = [J0, J1, J2, J3, J4, J5, J6, J7, J8, J9, J10]

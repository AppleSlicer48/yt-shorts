"""3 Things That Were Invented for Something Else - 12 scenes: high heels, lava lamp, water blaster."""
import math
import numpy as np
from PIL import Image, ImageDraw
from engine import *
from base_scenes import CX
from scenes import xmark, ering, sweat
from kk_scenes import W_, twinkles, speech
from xb_scenes import _X
from cc_assets import bulb_idea
from iv_assets import *


def bg(img, k, fn):
    img.paste(memo(k, fn), (0, 0))


def talk_(t):
    return int(t * 8) % 2 == 0


def eb(t, t0, d=.2, s=1.7):
    return ease_back(u_(t, t0, d), s)


def burst(img, x, y, t, t0, n=12, R=330, col=(255, 226, 90)):
    q = t - t0
    if 0 <= q < .4:
        lit(img, lambda d: [d.polygon([(x + C_(a) * R * (q * 1.25 + .75), y + S_(a) * R * (q * 1.25 + .75)), (x + C_(a + .07) * R * (.5 + q), y + S_(a + .07) * R * (.5 + q)), (x + C_(a - .07) * R * (.5 + q), y + S_(a - .07) * R * (.5 + q))], fill=col) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]], 8, None, light=.5)


def dust(img, x, y, t, s=1.0, n=7):
    o = Ov(img, x - 420 * s, y - 200 * s, x + 260 * s, y + 90 * s)
    for k in range(n):
        q = (t * 2.2 + k / n) % 1
        r = (26 + 60 * q) * s
        a, b = (400 - 340 * q + 30 * S_(k * 3)) * s, (190 - 90 * q * (k % 3) * .6) * s
        o.d.ellipse([a - r, b - r, a + r, b + r], fill=(250, 220, 170, int(190 * (1 - q))))
    o.commit(9)


def rays(img, key, c1, c2):
    bg(img, ('rays', key), lambda: halftone(rays_plate(c1, c2, 24, CX, 1050, .1, .4), CX, 1050, a=.24))


def pedestal(img, y, w=1010, col=(250, 240, 246)):
    def mk():
        im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        x0, x1 = CX - w / 2, CX + w / 2
        lit(im, lambda d: [d.rectangle([x0 + 34, y, x1 - 34, PH + 60], fill=dk(col, .93))], 200, (0, 0, 24, .4), dark=.5)
        lit(im, lambda d: [d.rectangle([x0, y, x1, y + 74], fill=col), d.ellipse([x0, y + 20, x1, y + 126], fill=col)], 60, (0, 20, 16, .45), light=.5)
        lit(im, lambda d: d.ellipse([x0, y - 58, x1, y + 58], fill=lt(col, .5)), 10, None, dark=.12)
        d = ImageDraw.Draw(im)
        d.arc([x0 + 12, y + 14, x1 - 12, y + 116], 4, 176, fill=GOLD, width=12)
        return im
    img.alpha_composite(memo(('ped', y, w, col), mk))


def badge(img, n, x, y, t, t0, t1, s=1.0):
    if not t0 <= t < t1:
        return
    u = eb(t, t0, .2, 2.4)
    R = 118
    def mk():
        im = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
        lit(im, lambda d: d.ellipse([150 - R, 150 - R, 150 + R, 150 + R], fill=(255, 255, 255)), 20, (5, 12, 10, .45), dark=.25)
        lit(im, lambda d: d.ellipse([150 - R + 16, 150 - R + 16, 150 + R - 16, 150 + R - 16], fill=(230, 40, 76)), 44, None, light=.5)
        put(im, outlined(str(n), 150, (255, 255, 255), 8, (120, 10, 40), shadow=False), 150, 146)
        return im
    put(img, memo(('bdg', n), mk), x, y, max(.05, u) * s, -10 + 5 * S_(t * 7))


def long_leg(img, sp, x, y):
    """Court shoe whose stocking leg runs out of the top of the frame."""
    c = int(sp.height * .13)
    drop(img, sp.crop((0, c, sp.width, sp.height)), x, y + c, (10, 14, 14, .35))
    if y + c > 0:
        st = sp.crop((0, c, sp.width, c + 2)).resize((sp.width, int(y + c) + 62), Image.BILINEAR)
        img.alpha_composite(st.crop((0, 60, st.width, st.height)), (int(round(x)), 0)) if x >= 0 else img.alpha_composite(st.crop((int(-x), 60, st.width, st.height)), (0, 0))


# ---- the hook composition (also the last frame, so the video loops)
def hero(img, t, ring=.02, ex=('shocked', 'think')):
    pt = 7 * S_(t * 9)
    pedestal(img, 1390)
    glow_at(img, CX, 960, 720, (255, 236, 214), .55)
    heel_at(img, 690, 1380, 1010, rot=1.3 * S_(t * 5))
    ering(img, 1079, 1178, 116, 226, t + .3, ring, (255, 214, 50), 24)
    P(img, GIRL, 176, 2560, t, expr=ex[0], arm_l=30, arm_r=156 + pt, scale=1.02, look_dir=.7)
    P(img, BOY, 1120, 2560, t, expr=ex[1], arm_l=152 - pt, arm_r=30, scale=1.02, look_dir=-.8, phase=1.4)


# 0 ----- What were high heels really invented for?
class I0(_X):
    punch = 0.0

    def tms(self):
        return W_(self, 'high') - .06, W_(self, 'heels') + .08, W_(self, 'really') - .02, W_(self, 'invented') - .06, W_(self, 'for') - .10

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0, 1.0, 1.09, 720, 1130), (a, 1.0, 1.05, CX, 1150), (b, 1.42, 1.6, 1010, 1130), (c, 1.0, 1.06, CX, 1130), (e, 1.0, 1.08, CX, 1130), (f, 1.06, 1.24, 720, 1130)]

    def hits_(self):
        return (self.tms()[1] + .02,)

    def events(self):
        a, b, c, e, f = self.tms()
        return [(.02, 'chime', .4), (.2, 'pop', .3), (a, 'swipe', .3), (b, 'tick', .5), (b + .14, 'tick', .5), (c, 'swipe', .3), (e, 'pop', .3), (e + .12, 'pop', .3), (e + .24, 'pop', .3), (f, 'swipe', .3)]

    def plate(self):
        return shoe_plate()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < a:
            hero(img, t)
        elif t < b:
            an = P(img, GIRL, 360, 2240, t, expr='shocked', arm_l=20, arm_r=-30, scale=1.36, look_dir=.9)
            hx, hy = an['head']
            u = eb(t, a)
            heel_at(img, 900, 1420 + 200 * (1 - u), 700, rot=-6 + 4 * S_(t * 9), shadow=False)
            arm_to(img, hx + 135 * 1.36, hy + 200 * 1.36, 800, 1440 + 200 * (1 - u), 1.36, GIRL['top'], SK['tan'], 20)
        elif t < c:
            hero(img, t)
            tap = 10 * S_(t * 40)
            twinkles(img, 1090, 1150, 300, t, 6, 3)
        elif t < e:
            pedestal(img, 1390, 900, (255, 226, 130))
            q = u_(t, c, e - c)
            k = math.cos(q * 6.6)          # spins like on a turntable
            sp = heel(960)
            if k < 0:
                sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            wd = max(60, int(960 * abs(k)))
            sp = sp.resize((wd, 960), Image.BILINEAR)
            glow_at(img, CX, 1000, 700, (255, 240, 200), .7)
            drop(img, sp, CX - wd / 2, 1392 - 826, (8, 14, 12, .3))
            twinkles(img, CX, 960, 620, t, 8, 5)
        elif t < f:
            for k, (x, y, w, cc, fl) in enumerate(((250, 930, 420, (40, 176, 186), 0), (1050, 930, 420, (255, 178, 40), 1), (CX, 1372, 800, RED, 0))):
                u = eb(t, e + .10 * k, .2)
                heel_at(img, x, y - 420 * (1 - u), w, cc, flip=bool(fl), rot=3 * S_(t * 8 + k), shadow=u > .9)
        else:
            hero(img, t, ex=('think', 'shocked'))


# 1 ----- Fashion? Nope! For riding horses!
class I1(_X):
    def tms(self):
        return W_(self, 'Nope') - .06, W_(self, 'For') - .10, W_(self, 'riding') - .02, W_(self, 'horses') - .06, W_(self, 'horses') + .30

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0, 1.0, 1.10, CX, 1130), (a, 1.12, 1.20, CX, 1120), (b, 1.25, 1.27, CX, 1382), (c, 1.27, 1.36, CX + 10, 1360), (e, 1.0, 1.08, CX, 1130), (f, 1.24, 1.34, CX, 1080)]

    def hits_(self):
        return (self.tms()[0] + .04, self.tms()[1] + .16)

    def events(self):
        a, b, c, e, f = self.tms()
        return [(.02, 'chime', .4), (.1, 'pop', .3), (a, 'buzzer', .32), (b, 'whoosh', .4), (b + .16, 'thud', .4), (c, 'rattle', .25), (c + .2, 'rattle', .25), (e, 'bigpop', .3), (f, 'pop', .3)]

    def plate(self):
        return persia_plate()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < b:
            bg(img, 'stage1', lambda: halftone(rays_plate((226, 70, 130), (246, 112, 160), 24, CX, 1050, .1, .4), CX, 1050, a=.24))
            glam = dict(PRESETS['woman'], skin='brown', top=(120, 70, 210))
            if t < a:
                P(img, glam, CX, 2190, t, expr='proud', arm_l=150, arm_r=54, scale=1.4, look_dir=.3)
                heel_at(img, 300, 1000, 460, rot=-8 + 6 * S_(t * 10), shadow=False)
                heel_at(img, 1050, 1000 + 500 * (1 - eb(t, .12)), 460, (255, 200, 50), rot=8 - 6 * S_(t * 10), shadow=False, flip=True)
                twinkles(img, CX, 1000, 620, t, 14, 3)
            else:
                P(img, glam, CX, 2720, t, expr='shocked', arm_l=140, arm_r=140, scale=1.25)
                heel_at(img, CX, 1290, 880, rot=7 * S_(t * 34) * math.exp(-(t - a) * 7), shadow=False)
                xmark(img, CX, 960, t, a + .02, 330)
            return
        x = -400 + (CX - 20 + 400) * ease_out(u_(t, b, .34))
        if t < c:
            dust(img, x - 160, 1650, t, 1.2)
            horse_at(img, x, 1290, .8, ph=t * 15, rider=RIDER, expr='happy', arm=150)
            badge(img, 1, 1030, 640, t, b + .06, c, .8)
        elif t < e:
            y = 1290 - 30 * abs(S_(t * 11))
            dust(img, CX - 180, 1650, t, 1.2)
            horse_at(img, CX - 20, y, .8, ph=t * 15, rider=RIDER, expr='happy', arm=150)
            badge(img, 1, 1030, 640, t, b + .06, e, .8)
        elif t < f:            # the horse tries them on
            u = eb(t, e)
            yy = 1240 + 300 * (1 - u)
            for hx in (560 - 215 * 1.08, 560 + 215 * 1.08):
                heel_at(img, hx + 105, yy + 640, 330, dk(RED, .7), flip=True)
            horse_at(img, 560, yy, 1.08, ph=0, run=0, look='shock', blanket=False)
            for hx in (560 - 245 * 1.08, 560 + 245 * 1.08):
                sp = front_shell(heel(330)).transpose(Image.FLIP_LEFT_RIGHT)
                drop(img, sp, hx + 105 - 165, yy + 660 - 284, (8, 14, 12, .3))
        else:
            horse_at(img, -90, 1660, 1.7, ph=0, run=0, look='shock', blanket=False)
            heel_at(img, 575, 800 - 26 * abs(S_(t * 11)), 400, rot=6 * S_(t * 9), shadow=False)
            twinkles(img, 575, 720, 330, t, 7, 3)


def flank(img, t, inn, ringed=False, bounce=0.0, up=0.0):
    """Close-up: boot going into the stirrup on the horse's side. inn 0..1."""
    def mk():
        im = persia_plate()
        im = dof(im, PH, 12, 1)
        c = (168, 98, 56)
        lit(im, lambda d: d.polygon(cm([(-300, 300), (300, 320), (900, 300), (1600, 340)]) + cm([(1600, 1230), (1100, 1330), (648, 1370), (200, 1340), (-300, 1240)]), fill=c), 260, (0, 30, 40, .4), dark=.5, light=.2)
        lit(im, lambda d: d.polygon([(180, 280), (1120, 280), (1170, 1020), (130, 1020)], fill=(190, 46, 60)), 60, (6, 18, 18, .45))
        lit(im, lambda d: [d.rectangle([136, 930, 1164, 990], fill=GOLD)] + [d.polygon([(x, 660), (x + 74, 750), (x, 840), (x - 74, 750)], fill=GOLD) for x in (250, 450, 850, 1050)] + [d.ellipse([x - 30, 1012, x + 30, 1090], fill=GOLD) for x in range(170, 1160, 98)], 20, (2, 7, 7, .4), light=.5)
        return im
    bg(img, 'flank', mk)
    dy = bounce * 34 * S_(t * 22)
    st = stirrup(560)
    drop(img, st, 560, 380 + dy, (12, 20, 18, .45))
    b = boot(800).transpose(Image.FLIP_LEFT_RIGHT)
    bx, by = 270 - 620 * (1 - inn), 235 + dy - 90 * (1 - inn) - up
    drop(img, b, bx, by, (12, 20, 18, .45))
    # front of the ring passes over the boot
    lit(img, lambda d: d.rounded_rectangle([606, 380 + 1288 * .56 + dy, 1076, 380 + 1384 * .56 + dy], 20, fill=(214, 218, 230)), 18, (4, 10, 9, .4), light=.8)
    return bx, by


def page(k):
    im = Image.new('RGBA', (190, 210), (0, 0, 0, 0))
    lit(im, lambda d: d.rounded_rectangle([10, 10, 180, 200], 10, fill=(255, 252, 244)), 12, None, dark=.2)
    lit(im, lambda d: d.rounded_rectangle([10, 10, 180, 62], 10, fill=((226, 60, 70), (60, 130, 220), (70, 170, 110))[k]), 12, None)
    d = ImageDraw.Draw(im)
    for a in range(5):
        for b in range(4):
            d.rectangle([28 + 29 * a, 78 + 29 * b, 46 + 29 * a, 96 + 29 * b], fill=(200, 196, 206))
    return im


# 2 ----- About a thousand years ago, men in Persia wore them to keep their feet steady in the stirrups.
class I2(_X):
    def tms(self):
        return W_(self, 'thousand') + .10, W_(self, 'ago') - .06, W_(self, 'men') - .08, W_(self, 'Persia') - .08, W_(self, 'wore') - .06, W_(self, 'keep') - .08, W_(self, 'feet') - .04, W_(self, 'steady') - .06, W_(self, 'stirrups') - .10, W_(self, 'stirrups') + .40

    def shots(self):
        a, b, c, e, f, g, h, i, j, k = self.tms()
        return [(0, 1.0, 1.05, CX, 1140), (a, 1.12, 1.22, CX, 1000), (b, 1.0, 1.08, CX, 1100), (c, 1.0, 1.08, CX, 1130), (e, 1.22, 1.3, CX, 1080), (f, 1.0, 1.1, CX, 1090), (g, 1.0, 1.06, CX, 1100), (h, 1.16, 1.24, 700, 1080), (i, 1.25, 1.32, CX, 1382), (j, 1.0, 1.08, CX, 1100), (k, 1.34, 1.46, 560, 1040)]

    def hits_(self):
        return (self.tms()[5] + .26,)

    def events(self):
        a, b, c, e, f, g, h, i, j, k = self.tms()
        return [(.02, 'whoosh', .35), (.3, 'tick', .4), (.45, 'tick', .4), (.6, 'tick', .4), (a, 'riser', .2), (b, 'ding', .35), (c, 'rattle', .3), (e, 'pop', .3), (f, 'chime', .35), (g, 'swipe', .25), (g + .26, 'thud', .45), (h, 'tick', .4), (i, 'rattle', .3), (i + .3, 'rattle', .3), (j, 'swipe', .3), (k, 'ding', .4)]

    def plate(self):
        return persia_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i, j, k = self.tms()
        if t < c:                 # clock spinning backwards over the desert town
            q = ease_in_out(u_(t, .05, b + .06 - .05))
            u = eb(t, .02, .24)
            y = 960 + 400 * (1 - u) + 5 * S_(t * 40) * (q < 1)
            yr = 2026 - 1026 * q
            glow_at(img, CX, int(y), 640, (255, 246, 210), .7)
            lit(img, lambda d: [d.rounded_rectangle([90, y - 290, 1206, y + 290], 70, fill=(150, 88, 50))], 60, (10, 26, 22, .5), light=.5)
            lit(img, lambda d: [d.rounded_rectangle([128, y - 252, 1168, y + 252], 46, fill=GOLD)], 30, None, light=.6)
            for m in range(4):        # rolling number wheels
                pl = 10 ** (3 - m)
                v = yr / pl
                fr_ = v % 1 if m == 3 or q < 1 else 0
                if m < 3:
                    fr_ = max(0.0, (v % 1 - .9) * 10)
                def cell(v=v, fr_=fr_):
                    c = Image.new('RGBA', (232, 430), (252, 246, 232, 255))
                    a = int(math.floor(v)) % 10
                    f_ = fr_ if q < 1 else 0
                    for o, g in ((0, a), (1, (a + 1) % 10), (-1, (a - 1) % 10)):
                        sp = outlined(str(g), 330, (70, 40, 50), 4, (70, 40, 50), shadow=False)
                        put(c, sp, 116, 206 + (o - f_) * 400 * 1)
                    ar = np.array(c).astype(np.float32)
                    k = 1 - .62 * np.abs(np.linspace(-1, 1, 430)) ** 3
                    ar[..., :3] *= k[:, None, None]
                    return Image.fromarray(ar.astype(np.uint8))
                drop(img, cell(), 160 + 250 * m, y - 215, (3, 6, 7, .4))
            if t >= b:
                burst(img, CX, int(y), t, b, 18, 760, (255, 240, 170))
            else:
                for m in range(9):    # calendar pages fly past
                    p = (t * 1.7 + m / 9) % 1
                    x, yy = PW + 150 - 1600 * p, 330 + 150 * (m * 5 % 9) + 60 * S_(t * 6 + m)
                    pg = memo(('page', m % 3), lambda: page(m % 3))
                    if yy < y - 330 or yy > y + 420:
                        put(img, pg, x, yy, 1, 40 * S_(t * 5 + m * 2))
            P(img, GIRL, 200, 2520, t, expr='shocked', arm_l=20, arm_r=150 + 8 * S_(t * 12), scale=1.0, look_dir=.6)
            P(img, KIDC, 1100, 2520, t, expr='shocked', arm_l=150 - 8 * S_(t * 12), arm_r=20, scale=1.0, look_dir=-.6, phase=1)
        elif t < e:
            for n, (x0, y, s) in enumerate(((250, 1180, .50), (980, 1230, .56), (560, 1560, .92))):
                x = x0 + 150 * (t - c)
                yy = y - 26 * abs(S_(t * 11 + n))
                dust(img, x - 150 * s, y + 400 * s, t + n * .3, s * 1.3)
                horse_at(img, x, yy, s, ph=t * 14 + n * 2, rider=(dict(RIDER, top=(208, 90, 60)), dict(RIDER, skin='medium', top=(120, 80, 180)), RIDER)[n], expr='happy', arm=(30, 140, 150)[n], col=((120, 74, 50), (220, 200, 176), (168, 98, 56))[n])
        elif t < f:
            sp, (hx, hy) = bust(RIDER, 1.9, expr='wink' if t > e + .2 else 'smile', arm_l=15, arm_r=15)
            y = 1010 + 8 * S_(t * 9)
            drop(img, sp, CX - hx, y - hy, (14, 20, 20, .45))
            turban(img, CX, y, 1.9)
            twinkles(img, CX, y, 520, t, 7, 3)
        elif t < g:
            rays(img, 'p', (24, 120, 118), (44, 156, 146))
            u = eb(t, f)
            b_ = boot(940)
            drop(img, b_, CX - 480, 210 + 300 * (1 - u), (14, 26, 22, .4))
            if t > f + .2:
                ering(img, CX - 480 + 775 * .94, 210 + 1080 * .94, 160, 160, t, f + .2, (255, 226, 60), 24)
        elif t < i:
            q = ease_in_out(u_(t, g, .26))
            flank(img, t, q)
            if t > g + .26:
                burst(img, 820, 1080, t, g + .26, 12, 420)
        elif t < j:
            x, y = CX - 30, 1290 - 44 * abs(S_(t * 11))
            dust(img, x - 160, 1650, t, 1.2)
            horse_at(img, x, y, .8, ph=t * 15, rider=RIDER, expr='proud', arm=150)
        else:
            flank(img, t, 1, bounce=.7 if t < k else .2)
            hx, hy = 270 + 225 * .8, 235 + 1080 * .8
            ering(img, hx, hy, 150, 150, t, j + .1, (255, 226, 60), 22)


# 3 ----- Then fancy European guys copied the look. Even the king of France wore heels!
class I3(_X):
    def tms(self):
        return W_(self, 'European') - .08, W_(self, 'guys') - .06, W_(self, 'copied') - .08, W_(self, 'look') - .10, W_(self, 'look') + .32, W_(self, 'Even') - .10, W_(self, 'king') - .10, W_(self, 'France') - .06, W_(self, 'wore') - .08, W_(self, 'heels') - .08, W_(self, 'heels') + .34

    def shots(self):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        return [(0, 1.0, 1.06, CX, 1140), (a, 1.3, 1.38, 330, 1130), (b, 1.3, 1.38, 960, 1130), (c, 1.0, 1.08, CX, 1130), (e, 1.0, 1.06, CX, 1130), (f, 1.12, 1.2, CX, 1130), (g, 1.0, 1.04, CX, 1140), (h, 1.0, 1.08, CX, 1130), (i, 1.3, 1.4, CX, 960), (j, 1.0, 1.05, CX, 1120), (k, 1.16, 1.26, 700, 1130), (l, 1.0, 1.08, CX, 1130)]

    def hits_(self):
        t = self.tms()
        return (t[6] + .05, t[9] + .08)

    def events(self):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        return [(.02, 'whoosh', .3), (a, 'pop', .25), (b, 'pop', .25), (c, 'swipe', .25), (e, 'tick', .5), (e + .15, 'tick', .5), (e + .3, 'tick', .5), (f, 'chime', .3), (g, 'riser', .22), (h, 'bigpop', .35), (h + .08, 'party', .3), (i, 'ding', .4), (j, 'swipe', .25), (k, 'thud', .35), (k + .08, 'chime', .3), (l, 'pop', .3)]

    def plate(self):
        return palace_plate()

    def trio(self, img, t, u=(1, 1, 1), ex=('smile', 'proud', 'happy'), bob=0):
        for n, (lk, x, s, fl, wc) in enumerate(((DUKE1, 300, 1.02, 1880, (226, 214, 196)), (DUKE2, 996, 1.02, 1880, (90, 56, 40)))):
            noble(img, lk, x, fl + 500 * (1 - u[n]) - bob * abs(S_(t * 10 + n)), t, s, wc, expr=ex[n], arm_l=54 if n else 20, arm_r=20 if n else 54, phase=n)

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        if t < c:
            self.trio(img, t, (eb(t, .02, .24), eb(t, .12, .24)), ('proud', 'smile') if t < a else ('wink', 'proud'), 14)
        elif t < e:           # they stare at the rider's boots
            self.trio(img, t, ex=('shocked', 'shocked'))
            u = eb(t, c)
            glow_at(img, CX, 1080, 380, (255, 240, 190), .8)
            sp = boot(440)
            drop(img, sp, CX - 220, 800 + 400 * (1 - u) + 14 * S_(t * 10), (10, 18, 16, .45))
        elif t < g:           # a row of royal heels steps out
            lit(img, lambda d: d.rectangle([-60, 1385, PW + 60, PH + 60], fill=(178, 32, 50)), 40, (0, -10, 20, .4))
            lit(img, lambda d: [d.rectangle([-60, 1385, PW + 60, 1420], fill=(214, 52, 70)), d.rectangle([-60, 1640, PW + 60, 1668], fill=GOLD)], 12, (0, 10, 9, .4), light=.5)
            for n, (x, rb) in enumerate(((60, (60, 110, 210)), (420, (214, 36, 44)), (790, (60, 160, 90)))):
                q = u_(t, e + .15 * n, .16)
                y = 560 - 340 * (1 - ease_out(q)) if q < 1 else 560
                if t > f:
                    y -= 46 * abs(S_((t - f) * 12 + n * .8))
                sp = court_shoe(560, ribbon=rb, hc=rb if n != 1 else (214, 36, 44))
                sh = Ov(img, x, 1345, x + 620, 1465)
                sh.d.ellipse([20, 30, 580, 90], fill=(40, 20, 10, 110)); sh.commit(12)
                long_leg(img, sp, x - 20, y)
        elif t < h:           # curtain
            q = ease_in_out(u_(t, g + .05, h - g))
            self.king(img, t, 1.24, 'smile')
            for s in (-1, 1):
                w = (PW / 2 + 60) * (1 - .55 * q)
                x0 = -40 if s < 0 else PW + 40
                lit(img, lambda d: [d.polygon([(x0 - s * w * (m / 6), -20), (x0 - s * w * ((m + 1.25) / 6), -20), (x0 - s * w * ((m + 1.1) / 6), PH + 20), (x0 - s * w * ((m - .1) / 6), PH + 20)], fill=(188, 34, 54) if m % 2 else (170, 26, 46)) for m in range(6)], 40, (0, 0, 18, .45))
        elif t < j:
            self.king(img, t, 1.24, 'proud' if t < i else 'wink')
            if t < i:
                confetti(img, t, h, 70)
            twinkles(img, CX, 950, 560, t, 9, 4)
        elif t < l:
            rays(img, 'kg', (56, 62, 160), (82, 92, 196))
            glow_at(img, CX, 1000, 700, (255, 230, 160), .75)
            u = eb(t, j)
            sp = court_shoe(880, col=(255, 250, 240))
            pedestal(img, 1350, 1040, (250, 214, 120))
            long_leg(img, sp, CX - 460, 1350 - 880 * 1.445 + 500 * (1 - u) - 30 * abs(S_((t - j) * 9)) * (t > k))
            if t > k:
                X, Y = CX - 460 + 800 * .88, 1350 - 880 * .11
                ering(img, X, Y, 150, 170, t, k, (255, 226, 60), 24)
                twinkles(img, CX, 1050, 600, t, 9, 8)
        else:
            noble(img, DUKE1, 210, 1930, t, .92, (226, 214, 196), expr='happy', arm_l=30, arm_r=130 + 10 * S_(t * 14))
            noble(img, DUKE2, 1090, 1930, t, .92, (90, 56, 40), expr='happy', arm_l=130 + 10 * S_(t * 14), arm_r=30, phase=1)
            self.king(img, t, 1.2, 'happy', bob=60)
            confetti(img, t, l, 60)

    def king(self, img, t, s, ex, bob=0):
        glow_at(img, CX, 1000, 700, (255, 236, 170), .7)
        # fur-trimmed cape
        y = 2040 - bob * abs(S_(t * 11))
        lit(img, lambda d: d.polygon(cm([(CX - 170 * s, y - 660 * s), (CX - 250 * s, y - 300 * s), (CX - 300 * s, y - 20)]) + cm([(CX + 300 * s, y - 20), (CX + 250 * s, y - 300 * s), (CX + 170 * s, y - 660 * s)]), fill=(180, 30, 50)), 70, (10, 16, 16, .4))
        lit(img, lambda d: [d.ellipse([CX + (j / 8) * 300 * s - 34, y - 60, CX + (j / 8) * 300 * s + 34, y + 10], fill=(255, 252, 244)) for j in range(-8, 9)], 24, (0, 5, 6, .3))
        noble(img, KING, CX, y, t, s, (74, 46, 34), crown=True, expr=ex, arm_l=54, arm_r=140 + 8 * S_(t * 10))


# 4 ----- And your lava lamp? It started out as an egg timer!
def nightstand(img, y=1420, col=(150, 96, 190)):
    def mk():
        im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        lit(im, lambda d: d.rounded_rectangle([210, y + 20, 1086, PH + 40], 24, fill=col), 60, (0, 10, 24, .5))
        for j in range(2):
            lit(im, lambda d: d.rounded_rectangle([260, y + 110 + 330 * j, 1036, y + 400 + 330 * j], 22, fill=lt(col, .16)), 20, (0, 8, 10, .45))
            lit(im, lambda d: d.ellipse([CX - 36, y + 220 + 330 * j, CX + 36, y + 292 + 330 * j], fill=GOLD), 26, (0, 10, 9, .5), light=.6)
        lit(im, lambda d: d.rounded_rectangle([170, y, 1126, y + 62], 18, fill=lt(col, .28)), 22, (0, 18, 16, .5), light=.5)
        return im
    img.alpha_composite(memo(('ns', y, col), mk))


class I4(_X):
    def tms(self):
        return W_(self, 'lava') - .10, W_(self, 'lamp') + .02, W_(self, 'It') - .12, W_(self, 'started') + .02, W_(self, 'as') - .10, W_(self, 'egg') - .10, W_(self, 'timer') + .02

    def shots(self):
        a, b, c, e, f, g, h = self.tms()
        return [(0, 1.0, 1.05, CX, 1140), (a, 1.1, 1.2, CX, 1000), (b, 1.5, 1.62, CX, 1000), (c, 1.0, 1.06, CX, 1140), (e, 1.0, 1.06, CX, 1120), (f, 1.0, 1.05, CX, 1120), (g, 1.0, 1.08, CX, 1130), (h, 1.28, 1.4, 860, 1000)]

    def hits_(self):
        return (self.tms()[5] + .06,)

    def events(self):
        a, b, c, e, f, g, h = self.tms()
        return [(.02, 'whoosh', .35), (a, 'bloop', .4), (b, 'bloop', .4), (b + .22, 'bloop', .35), (c, 'swipe', .25), (e, 'riser', .25), (f, 'whoosh', .3), (g, 'bigpop', .4), (g + .08, 'ding', .4), (h, 'pop', .3)]

    def plate(self):
        return night_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h = self.tms()
        if t < c:
            nightstand(img)
            u = eb(t, .02, .24)
            lava_lamp(img, CX, 1436, 1010, t * 1.6 + 2, s=max(.3, u))
            badge(img, 2, 250, 560, t, .1, b)
            if t < a:
                P(img, GIRL, 170, 2570, t, expr='smile', arm_l=20, arm_r=130, scale=1.05, look_dir=.8)
            return
        if t < e:
            nightstand(img)
            lava_lamp(img, CX, 1436, 800, t * 1.6 + 2, face='scared')
            P(img, GIRL, 240, 2330, t, expr='shocked', arm_l=130, arm_r=30, scale=1.22, look_dir=.8)
            P(img, BOY, 1070, 2330, t, expr='think', arm_l=30, arm_r=140, scale=1.22, look_dir=-.8, phase=1)
            return
        rays(img, 'eg', (90, 50, 170), (122, 76, 204))
        if t < g:                    # it spins back into its old self
            q = u_(t, e, g - e)
            k = math.cos(q * 9.42)
            tmp = Image.new('RGBA', (760, 1100), (0, 0, 0, 0))
            glow_at(img, CX, 980, 700, (255, 150, 210) if q < .5 else (255, 230, 170), .8)
            if q < .5:
                lava_lamp(tmp, 380, 1060, 1010, t * 1.6 + 2, glow=False)
            else:
                egg_timer(tmp, 380, 1060, 980, .3, t)
            w = max(40, int(760 * abs(k)))
            img.alpha_composite(tmp.resize((w, 1100), Image.BILINEAR), (int(CX - w / 2), 330))
            return
        glow_at(img, CX, 1000, 700, (255, 230, 170), .8)
        u = eb(t, g)
        egg_timer(img, 420, 1400, 960, .35 + .1 * S_(t * 6), t, 'happy', (.8, 0))
        sp = egg(500, 'happy' if t < h else 'joy', (-.8, 0), talk_(t))
        put(img, sp, 930, 1010 + 500 * (1 - u) - 30 * abs(S_(t * 9)), 1, 6 * S_(t * 8))
        burst(img, 930, 1010, t, g + .06, 14, 480)


# 5 ----- In an English pub, a man saw a blob of wax in a glass, heating up next to a boiling egg.
def cooker(img, t, rise=0.0, man=None, face='sleep', eggf='scared', boil=1.0, y=1235, w=900, h=250, H=900, egg_look=(-.6, 0)):
    if man:
        P(img, PUBG, 1060, 1840, t, expr=man, arm_l=20, arm_r=130 + 10 * S_(t * 12), scale=1.2, look_dir=-.9)
    stove(img, y + h + 90, t, w=760)
    pan_back(img, CX - 40, y, w)
    egg_timer(img, CX - 210, y + 60, H, rise, t, face, (.6 * S_(t * 2), 0))
    sp = egg(300, eggf, egg_look)
    put(img, sp, CX + 190 + 5 * S_(t * 31) * boil, y - 110 - 26 * abs(S_(t * 9)) * boil, 1, 5 * S_(t * 13) * boil)
    pan_front(img, CX - 40, y, w, h, t, boil)
    steam(img, CX + 200, y - 260, t, 4, 380, .45, 70)


class I5(_X):
    def tms(self):
        return W_(self, 'English') - .06, W_(self, 'pub') - .08, W_(self, 'man') - .10, W_(self, 'saw') - .08, W_(self, 'blob') - .10, W_(self, 'wax') - .06, W_(self, 'glass') - .10, W_(self, 'heating') - .10, W_(self, 'up') - .02, W_(self, 'boiling') - .12, W_(self, 'egg') - .08

    def shots(self):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        return [(0, 1.0, 1.06, CX, 1140), (a, 1.36, 1.46, 960, 1000), (b, 1.0, 1.05, CX, 1140), (c, 1.18, 1.26, 560, 1120), (e, 1.0, 1.06, CX, 1080), (f, 1.0, 1.08, CX - 20, 1060), (g, 1.5, 1.64, 440, 1040), (h, 1.0, 1.08, CX, 1060), (i, 1.24, 1.32, CX, 1420), (j, 1.0, 1.06, CX, 1140), (k, 1.4, 1.5, 830, 1050), (l, 1.62, 1.72, 840, 1040)]

    def events(self):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        return [(.02, 'whoosh', .3), (a, 'thud', .4), (b, 'swipe', .25), (c, 'pop', .25), (e, 'bigpop', .3), (f, 'swipe', .25), (g, 'bloop', .4), (h, 'tick', .4), (i, 'sizzle', .35), (j, 'sizzle', .25), (k, 'bloop', .35), (k + .2, 'bloop', .3), (l, 'pop', .35)]

    def plate(self):
        return pub_plate()

    def bar(self, img):
        table(img, 1660, (150, 92, 56), seed=4)

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        if t < f:
            if t < e:
                P(img, KEEP, 960, 2020, t, expr='happy', arm_l=30, arm_r=140 + 8 * S_(t * 9), scale=1.05, look_dir=-.6)
                P(img, PUBG, 400, 2110 + 500 * (1 - eb(t, .02, .24)), t, expr='smile' if t < c else 'think', arm_l=20, arm_r=30, scale=1.25, look_dir=.6, phase=1)
                self.bar(img)
                for x in (620, 1130):
                    glass(img, x, 1760, t)
                if t < b and t >= a:      # dart lands
                    q = u_(t, a, .1)
                    x, y = 1052 + 300 * (1 - q), 672 - 60 * (1 - q)
                    lit(img, lambda d: [d.line([(x, y), (x + 110, y - 40)], fill=(230, 190, 90), width=16), d.polygon([(x + 96, y - 52), (x + 160, y - 84), (x + 140, y - 26)], fill=(230, 60, 60))], 7, (6, 12, 7, .45))
                return
            big_gent(img, PUBG, CX, 1010, t, st=False, scale=2.1, expr='shocked', look=.5 * S_(t * 8))
            return
        if h <= t < i:             # he can't believe it
            big_gent(img, PUBG, 850, 1010, t, st=False, scale=1.8, expr='think', look=-1)
            egg_timer(img, 330, 1400, 980, 0, t, 'sleep')
            return
        cooker(img, t, 0, man='shocked' if j <= t < k else None, face='sleep', boil=1.0 if t >= i else .5, eggf='scared' if t >= k else 'happy', egg_look=(-.6, 0) if t < k else (0, -.4))
        if t >= k:
            sweat(img, CX + 190, 900, t, k, 3)


def glass(img, x, y, t, w=130):
    """Pink lemonade with a lemon slice and a straw."""
    lit(img, lambda d: d.line([(x + 6, y - w * .6), (x + w * .5, y - w * 2.5)], fill=(255, 255, 255), width=18), 8, (4, 8, 7, .4))
    lit(img, lambda d: d.polygon([(x - w * .5, y - w * 1.75), (x + w * .5, y - w * 1.75), (x + w * .38, y), (x - w * .38, y)], fill=(226, 238, 244)), 34, (8, 12, 12, .45), light=.6)
    lit(img, lambda d: d.polygon([(x - w * .44, y - w * 1.5), (x + w * .44, y - w * 1.5), (x + w * .34, y - 8), (x - w * .34, y - 8)], fill=(250, 110, 140)), 34, None, light=.6)
    lit(img, lambda d: d.ellipse([x - w * .86, y - w * 2.1, x - w * .16, y - w * 1.4], fill=(255, 214, 60)), 10, (4, 8, 7, .4))
    lit(img, lambda d: d.ellipse([x - w * .77, y - w * 2.01, x - w * .25, y - w * 1.49], fill=(255, 240, 150)), 10, None)


# 6 ----- When the wax floated up, your egg was done.
class I6(_X):
    def tms(self):
        return W_(self, 'wax') - .08, W_(self, 'floated') + .02, W_(self, 'up') - .04, W_(self, 'your') - .10, W_(self, 'egg') + .02, W_(self, 'done') - .10, W_(self, 'done') + .28

    def shots(self):
        a, b, c, e, f, g, h = self.tms()
        return [(0, 1.1, 1.16, 500, 1080), (a, 1.36, 1.44, 440, 1050), (b, 1.2, 1.24, 440, 940), (c, 1.4, 1.5, 440, 800), (e, 1.0, 1.06, CX, 1130), (f, 1.24, 1.32, CX, 1080), (g, 1.0, 1.08, CX, 1130), (h, 1.26, 1.34, 560, 1000)]

    def hits_(self):
        return (self.tms()[3] + .05,)

    def events(self):
        a, b, c, e, f, g, h = self.tms()
        return [(.02, 'bloop', .35), (a, 'bloop', .4), (b, 'riser', .3), (b + .1, 'bloop', .4), (c, 'ding', .5), (e, 'crack', .4), (f, 'chime', .35), (g, 'pop', .35), (h, 'party', .25)]

    def plate(self):
        return pub_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h = self.tms()
        if t < e:
            r = ease_in_out(u_(t, a, c - a + .05))
            cooker(img, t, r, man='shocked' if b <= t < c else None, face='sleep' if t < a else 'happy' if t < c else 'joy', eggf='happy', egg_look=(-.8, -.6))
            if t >= c:
                burst(img, CX - 210, 720, t, c, 14, 520)
            return
        if t < g:
            table(img, 1500, (150, 92, 56), seed=4)
            glow_at(img, CX, 1050, 660, (255, 236, 170), .75)
            u = eb(t, e)
            # soft-boiled egg in a cup, lid pops off
            lit(img, lambda d: [d.polygon([(CX - 60, 1390), (CX + 60, 1390), (CX + 150, 1560), (CX - 150, 1560)], fill=(70, 150, 220))], 40, (10, 20, 18, .45), light=.5)
            sp = egg(560)
            cut = int(sp.height * .32)
            drop(img, sp.crop((0, cut, sp.width, sp.height)), CX - 280, 1420 - sp.height + cut, (8, 14, 12, .3))
            y = 1420 - sp.height + cut
            lit(img, lambda d: d.ellipse([CX - 226, y - 48, CX + 226, y + 50], fill=(255, 252, 244)), 24, None, dark=.2)
            lit(img, lambda d: d.ellipse([CX - 160, y - 34, CX + 160, y + 36], fill=(255, 176, 30)), 40, (0, 4, 4, .25), light=.6)
            lit(img, lambda d: [d.ellipse([CX - 130, y - 28, CX - 40, y - 8], fill=(255, 246, 210))], 8, None)
            top = sp.crop((0, 0, sp.width, cut))
            put(img, top, CX + 230 * u, y - 60 - 190 * u - 20 * S_(t * 9), 1, -34 * u)
            lit(img, lambda d: [d.pieslice([CX - 300, 1140, CX + 300, 1560], 0, 180, fill=(70, 150, 220))], 70, (0, 14, 14, .4), light=.5)
            lit(img, lambda d: [d.ellipse([CX + (j - 2) * 104 - 26, 1424 - 5 * (j - 2) ** 2, CX + (j - 2) * 104 + 26, 1476 - 5 * (j - 2) ** 2], fill=(255, 255, 255)) for j in range(5)], 14, (1, 3, 3, .3))
            steam(img, CX, y - 60, t, 4, 380, .6, 70)
            if t > f:       # toast soldier dips in
                q = eb(t, f)
                x0, y0 = CX - 70, y - 20 + 30 * S_(t * 10)
                sp2 = Image.new('RGBA', (150, 520), (0, 0, 0, 0))
                lit(sp2, lambda d: d.rounded_rectangle([14, 10, 136, 510], 26, fill=(196, 126, 60)), 20, None)
                lit(sp2, lambda d: d.rounded_rectangle([30, 26, 120, 494], 18, fill=(246, 206, 130)), 14, None)
                lit(sp2, lambda d: d.rounded_rectangle([18, 420, 132, 508], 26, fill=(255, 176, 30)), 20, None, light=.6)
                put(img, sp2, x0 - 120 + 40 * S_(t * 9), y0 - 210 - 500 * (1 - q), 1, 24)
            return
        P(img, KEEP, 1080, 2060, t, expr='happy', arm_l=24, arm_r=150 + 8 * S_(t * 13), scale=1.05, look_dir=-.6, phase=1)
        an = P(img, PUBG, 460, 2120, t, expr='happy' if t < h else 'joy' if False else 'happy', arm_l=150 + 10 * S_(t * 14), arm_r=-30, scale=1.3)
        hx, hy = an['head']
        table(img, 1700, (150, 92, 56), seed=4)
        ex, ey = hx + 330, hy + 330 - 14 * abs(S_(t * 9))
        put(img, egg(270, 'happy', (-.6, -.3)), ex, ey, 1, 6 * S_(t * 8))
        arm_to(img, hx + 135 * 1.3, hy + 200 * 1.3, ex - 10, ey + 190, 1.3, PUBG['top'], SK['light'], 40)
        twinkles(img, ex, ey, 260, t, 7, 4)


# ---- kids with water toys
def shooter(img, look, x, floor, t, s, flip=False, expr='happy', w=520, face=None, **kw):
    an = P(img, look, x, floor, t, expr=expr, arm_l=-30, arm_r=-30, scale=s, look_dir=-.8 if flip else .8, **kw)
    hx, hy = an['head']
    sd = -1 if flip else 1
    sp = blaster(int(w * s), .7, face)
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    gx, gy = hx + sd * 150 * s, hy + 300 * s + 6 * S_(t * 9)
    drop(img, sp, gx - sp.width / 2, gy - sp.height / 2, (8, 14, 12, .45))
    sk = SK[look['skin']]
    grip = (gx - sd * (.23 * w) * s, gy + .16 * w * s)
    pump = (gx + sd * (.23 * w) * s, gy + .06 * w * s)
    arm_to(img, hx - sd * 140 * s, hy + 215 * s, *grip, s, look['top'], sk, 46, -sd)
    arm_to(img, hx + sd * 140 * s, hy + 215 * s, *pump, s, look['top'], sk, 34, sd)
    return gx + sd * .49 * w * s, gy - .065 * w * s


# 7 ----- But the wildest one is the Super Soaker.
class I7(_X):
    def tms(self):
        return W_(self, 'wildest') - .08, W_(self, 'one') - .04, W_(self, 'is') - .04, W_(self, 'Super') - .10, W_(self, 'Soaker') - .06, W_(self, 'Soaker') + .34

    def shots(self):
        a, b, c, e, f, g = self.tms()
        return [(0, 1.0, 1.06, CX, 1140), (a, 1.36, 1.46, 640, 900), (b, 1.0, 1.06, CX, 1140), (c, 1.0, 1.08, CX, 1130), (e, 1.0, 1.08, CX, 1100), (f, 1.0, 1.05, CX, 1130), (g, 1.2, 1.28, CX, 1100)]

    def hits_(self):
        return (self.tms()[3] + .08,)

    def events(self):
        a, b, c, e, f, g = self.tms()
        return [(.02, 'swipe', .3), (a, 'pop', .3), (b, 'swipe', .25), (c, 'riser', .3), (e, 'bigpop', .4), (e + .08, 'chime', .4), (f + .1, 'splat', .16), (g, 'splat', .2)]

    def plate(self):
        return yard_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g = self.tms()
        if t < c:
            u = eb(t, .02, .22)
            P(img, KIDC, 250, 1900, t, expr='smile' if t < a else 'shocked', arm_l=20, arm_r=140, scale=1.05, look_dir=.6, phase=1)
            P(img, BOY, 1050, 1900, t, expr='smile' if t < a else 'shocked', arm_l=140, arm_r=20, scale=1.05, look_dir=-.6, phase=2)
            P(img, GIRL, CX, 2040 + 400 * (1 - u), t, expr='wink' if t < b else 'happy', arm_l=150 + 12 * S_(t * 13), arm_r=150 - 12 * S_(t * 13), scale=1.3)
        elif t < f:
            rays(img, 'bl', (250, 130, 60), (255, 172, 84))
            glow_at(img, CX, 980, 720, (255, 250, 210), .8)
            if t < e:                 # silhouette tease
                sp = blaster(1100).copy()
                q = np.array(sp); q[..., :3] = (60, 30, 60)
                put(img, Image.fromarray(q), CX, 1000, .9 + .1 * u_(t, c, .3), -8 + 3 * S_(t * 14))
            else:
                put(img, blaster(1150), CX, 1000, eb(t, e, .2, 2.2), -8 + 3 * S_(t * 6))
                burst(img, CX, 1000, t, e, 16, 700, (255, 255, 255))
                twinkles(img, CX, 980, 640, t, 10, 7)
                badge(img, 3, 250, 560, t, e + .08, f)
        else:
            m = shooter(img, GIRL, 280, 1960, t, 1.16, expr='happy')
            q = u_(t, f + .02, .14)
            stream(img, m, (985, 1000), 74, t, q, 26)
            P(img, BOY, 1110, 1980, t, expr='shocked', arm_l=168, arm_r=140, scale=1.14, look_dir=-.8, phase=1)
            if q >= 1:
                stream(img, (890, 1030), (985, 1000), 74, t, 1, 0)


# 8 ----- An engineer named Lonnie Johnson was building a cooling system that ran on water.
class I8(_X):
    def tms(self):
        return W_(self, 'engineer') - .04, W_(self, 'named') - .06, W_(self, 'Lonnie') - .08, W_(self, 'Johnson') - .04, W_(self, 'was') - .06, W_(self, 'building') + .06, W_(self, 'cooling') - .10, W_(self, 'system') - .02, W_(self, 'that') - .08, W_(self, 'water') - .10

    def shots(self):
        a, b, c, e, f, g, h, i, j, k = self.tms()
        return [(0, 1.0, 1.05, CX, 1140), (a, 1.2, 1.28, 420, 1080), (b, 1.0, 1.04, CX, 1140), (c, 1.0, 1.08, CX, 1120), (e, 1.18, 1.26, CX, 1020), (f, 1.0, 1.06, CX, 1140), (g, 1.24, 1.32, 760, 1130), (h, 1.0, 1.08, CX, 1100), (i, 1.24, 1.32, 700, 1000), (j, 1.0, 1.06, CX, 1120), (k, 1.4, 1.54, 860, 1020)]

    def events(self):
        a, b, c, e, f, g, h, i, j, k = self.tms()
        return [(.02, 'whoosh', .3), (a, 'pop', .25), (b, 'swipe', .2), (c, 'bigpop', .3), (e, 'ding', .35), (f, 'rattle', .3), (g, 'tick', .5), (g + .18, 'tick', .5), (g + .36, 'tick', .5), (h, 'wind', .4), (h + .05, 'chime', .3), (i, 'pop', .25), (j, 'bloop', .35), (k, 'bloop', .4), (k + .2, 'bloop', .35)]

    def plate(self):
        return lab_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i, j, k = self.tms()
        if t < c or f <= t < h:
            work = t >= f
            table(img, 1520, (150, 104, 70), seed=6)
            an = P(img, LON, 360, 2000, t, expr='smile' if not work else 'think', arm_l=20, arm_r=(30 if t < a else 150) if not work else -30, scale=1.25, look_dir=.7)
            hx, hy = an['head']
            table(img, 1610, (150, 104, 70), seed=6)
            machine(img, 880, 1690, t, .92)
            if work:
                wx, wy = 770 + 40 * S_(t * 16), 1200 + 30 * C_(t * 16)
                lit(img, lambda d: [d.line([(wx, wy), (wx + 150, wy - 90)], fill=(206, 212, 226), width=34), d.arc([wx + 120, wy - 170, wx + 230, wy - 60], 330, 640, fill=(206, 212, 226), width=30)], 13, (6, 12, 10, .45), light=.8)
                arm_to(img, hx + 135 * 1.25, hy + 200 * 1.25, wx, wy, 1.25, LON['top'], SK['brown'], 30)
            return
        if t < f:
            rays(img, 'ln', (40, 130, 180), (70, 164, 210))
            big_gent(img, LON, CX, 990, t, st=False, scale=2.05, expr='happy' if t < e else 'wink')
            if t < e:
                twinkles(img, CX, 960, 560, t, 9, 3)
            return
        bg(img, 'ice', lambda: rays_plate((96, 170, 224), (128, 196, 240), 24, CX, 1050, .1, .4))
        glow_at(img, CX, 1000, 700, (230, 250, 255), .8)
        table(img, 1400, (120, 150, 190), seed=6)
        machine(img, CX, 1450, t, 1.24)
        rng = np.random.default_rng(4)
        if t < j:
            for n in range(16):
                x, y0, r = rng.uniform(40, 1250), rng.uniform(0, 1), rng.uniform(26, 64)
                snowflake(img, x + 40 * S_(t * 2 + n), 300 + ((y0 + t * .5) % 1) * 1500, r, t * 1.5 + n)
        else:
            for n in range(5):
                q = ((t - j) * 1.8 + n / 5) % 1
                x, y = 1172 - 6 * S_(q * 9), 1290 + 330 * q * q
                lit(img, lambda d: [d.ellipse([x - 24, y - 24, x + 24, y + 24], fill=(90, 180, 250)), d.polygon([(x - 20, y - 12), (x + 20, y - 12), (x, y - 60)], fill=(90, 180, 250))], 18, (4, 9, 8, .35), light=.8)
            drops(img, 1172, 1600, t, j + .1, 16, 500, 6)


# 9 ----- He tested it at his bathroom sink, and boom! Water shot across the whole room.
class I9(_X):
    def tms(self):
        return W_(self, 'tested') + .12, W_(self, 'his') - .08, W_(self, 'sink') - .08, W_(self, 'and') - .10, W_(self, 'boom') - .06, W_(self, 'boom') + .34, W_(self, 'Water') - .10, W_(self, 'across') - .10, W_(self, 'whole') - .10, W_(self, 'room') - .06, W_(self, 'room') + .28

    def shots(self):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        return [(0, 1.0, 1.05, CX, 1140), (a, 1.24, 1.3, 440, 1120), (b, 1.0, 1.06, CX, 1140), (c, 1.2, 1.3, 760, 1130), (e, 1.5, 1.66, 850, 1010), (f, 1.0, 1.10, CX, 1120), (g, 1.0, 1.06, CX, 1090), (h, 1.0, 1.05, CX, 1140), (i, 1.24, 1.32, 860, 1100), (j, 1.0, 1.05, CX, 1140), (k, 1.0, 1.08, CX, 1120), (l, 1.16, 1.24, CX, 1080)]

    def hits_(self):
        t = self.tms()
        return (t[4] + .02, t[4] + .16, t[7] + .05)

    def events(self):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        return [(.02, 'swipe', .25), (a, 'pop', .25), (b, 'squeak', .25), (c, 'tick', .4), (e, 'riser', .35), (f, 'boom', .5), (f + .04, 'splat', .45), (g, 'pop', .3), (h, 'whoosh', .45), (i, 'splat', .4), (i + .15, 'squeak', .35), (j, 'whoosh', .35), (k, 'splat', .3), (l, 'pop', .3)]

    def plate(self):
        return bath_plate()

    def man(self, img, t, ex, wet=False, x=330, s=1.22, arm=None):
        an = P(img, LON, x, 2010, t, expr=ex, arm_l=20, arm_r=30 if arm is None else arm, scale=s, look_dir=.7)
        if wet:
            hx, hy = an['head']
            lit(img, lambda d: [d.ellipse([hx + a - r, hy + b - r * 1.3, hx + a + r, hy + b + r], fill=(130, 206, 250)) for a, b, r in ((-90, -90 + 40 * ((t * 1.5) % 1), 15), (60, -120 + 50 * ((t * 1.2 + .4) % 1), 13), (110, 40 + 60 * ((t * 1.7 + .2) % 1), 14), (-40, 120 + 60 * ((t * 1.4 + .7) % 1), 15), (30, 230 + 60 * ((t * 1.3 + .5) % 1), 17))], 9, (2, 5, 4, .3), light=.8)
        return an

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        if t < f:
            an = self.man(img, t, 'smile' if t < b else 'think', arm=-30)
            hx, hy = an['head']
            nx, ny = sink(img, 790, 1360, .86)
            hh = 1500 - 150
            arm_to(img, hx + 135 * 1.22, hy + 200 * 1.22, 640 + 10 * S_(t * 20) * (t > b), 1250, 1.22, LON['top'], SK['brown'], 40)
            if t >= c:
                for n in range(3):
                    q = ((t - c) * 2.6 + n / 3) % 1
                    r = 12 + 6 * (t > e)
                    lit(img, lambda d: d.ellipse([nx + 10 + 60 * q - r, ny + 240 * q * q - r, nx + 10 + 60 * q + r, ny + 240 * q * q + r], fill=(100, 190, 250)), 9, (2, 5, 5, .3), light=.8)
            return
        if t < g:
            bg(img, 'boom', lambda: halftone(rays_plate((30, 130, 220), (80, 180, 250), 20, CX, 1000, .1, .3), CX, 1000, a=.3))
            q = t - f
            burst(img, CX, 1000, t, f, 18, 900, (255, 255, 255))
            sk = sink(img, CX - 260, 1420, .9)
            stream(img, sk, (1500, 500), 170, t, min(1, q / .12), 0, True)
            drops(img, sk[0] + 60, sk[1], t, f, 40, 1500, 8)
            return
        if t < h:
            big_gent(img, LON, CX, 1010, t, st=False, scale=2.05, expr='shocked', look=.9)
            drops(img, 300, 900, t, g - .1, 26, 1100, 9)
            drops(img, 1000, 700, t, g - .05, 26, 1100, 10)
            return
        if t < l:
            wet = t >= j
            an = self.man(img, t, 'shocked' if t < k else 'happy', wet, 250, 1.12, 130 if t < k else 150 + 10 * S_(t * 13))
            nx, ny = sink(img, 560, 1390, .74)
            q = u_(t, h, .16)
            tx, ty = 1230, 1040 + (0 if t < j else 60 * S_(t * 6))
            stream(img, (nx, ny), (tx, ty), 96, t, q, 10)
            # the duck gets it
            if t >= h + .16:
                p = t - h - .16
                if t < j:
                    dx, dy = 1110 - 60 * p, 960 - 260 * abs(S_(p * 5))
                else:
                    dx, dy = 900 + 200 * S_(t * 4), 720 - 160 * abs(S_(t * 7))
                put(img, duck(300), dx, dy, 1, 300 * p)
            if t >= k:         # puddle on the floor
                lit(img, lambda d: [d.ellipse([500, 2060, 1280, 2230], fill=(120, 200, 246)), d.ellipse([420, 2130, 800, 2250], fill=(120, 200, 246))], 24, None, light=.6)
            if t > i:
                drops(img, 1180, 1010, t, i, 26, 1000, 11)
            return
        self.man(img, t, 'happy', True, CX, 1.36, 60)
        put(img, duck(270), CX - 6, 705 - 10 * abs(S_(t * 9)), 1, 6 * S_(t * 8))
        twinkles(img, CX, 980, 540, t, 8, 5)


# 10 ---- He thought: that would make a great water gun! And it became the number one toy in America.
class I10(_X):
    def tms(self):
        return W_(self, 'thought') - .02, W_(self, 'that') - .06, W_(self, 'make') - .06, W_(self, 'great') - .06, W_(self, 'gun') - .06, W_(self, 'And') - .12, W_(self, 'became') + .02, W_(self, 'number') - .10, W_(self, 'toy') - .08, W_(self, 'America') - .08, W_(self, 'America') + .34

    def shots(self):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        return [(0, 1.0, 1.05, CX, 1140), (a, 1.2, 1.28, 480, 1060), (b, 1.0, 1.06, CX, 1140), (c, 1.0, 1.06, CX, 1080), (e, 1.0, 1.08, CX, 1090), (f, 1.0, 1.05, CX, 1140), (g, 1.0, 1.05, CX, 1140), (g + .32, 1.22, 1.3, 940, 1080), (h, 1.22, 1.3, 330, 1130), (i, 1.0, 1.10, CX, 1120), (j, 1.3, 1.4, CX, 920), (k, 1.0, 1.06, CX, 1140), (l, 1.1, 1.18, CX, 1080)]

    def hits_(self):
        t = self.tms()
        return (t[3] + .04, t[7] + .06)

    def events(self):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        return [(.02, 'swipe', .25), (a, 'pop', .25), (b, 'ding', .45), (c, 'swipe', .25), (e, 'bigpop', .4), (e + .06, 'chime', .3), (f, 'splat', .4), (g, 'whoosh', .35), (g + .32, 'splat', .35), (h, 'splat', .3), (i, 'thud', .45), (i + .06, 'party', .35), (j, 'ding', .4), (k, 'whoosh', .3), (l, 'splat', .3)]

    def plate(self):
        return bath_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g, h, i, j, k, l = self.tms()
        if t < c:
            idea = t >= b
            an = P(img, LON, 480, 2060, t, expr='think' if not idea else 'happy', arm_l=24, arm_r=138 if not idea else 158 + 10 * S_(t * 14), scale=1.34, look_dir=.6)
            hx, hy = an['head']
            if idea:
                glow_at(img, int(hx + 390), int(hy - 200), 340, (255, 236, 140), .9)
                bulb_idea(img, hx + 390, hy - 200, t, b, 1.8)
            else:
                put(img, duck(230), 960, 1190, 1, 6 * S_(t * 8))
                drops(img, 960, 1200, t, .1, 14, 500, 3)
            return
        if t < f:
            rays(img, 'wg', (30, 120, 200), (60, 156, 230))
            glow_at(img, CX, 980, 700, (230, 248, 255), .8)
            if t < e:            # nozzle + bottle + pipe fly together
                q = ease_in_out(u_(t, c, e - c))
                sp = blaster(1100)
                parts = ((0, 0, .5, 1, -1), (.5, 0, 1, 1, 1))
                for x0, y0, x1, y1, sd in parts:
                    cr = sp.crop((int(sp.width * x0), 0, int(sp.width * x1), sp.height))
                    drop(img, cr, CX - 550 + sp.width * x0 + sd * 340 * (1 - q), 1000 - sp.height / 2 + sd * 160 * (1 - q), (10, 16, 14, .4))
            else:
                put(img, blaster(1150), CX, 1000, 1 + .12 * math.exp(-(t - e) * 9), -7 + 4 * S_(t * 9))
                burst(img, CX, 1000, t, e, 16, 700, (255, 255, 255))
                twinkles(img, CX, 960, 640, t, 10, 4)
            return
        if t < i or t >= k:
            bg(img, 'yard', yard_plate)
            if t < g:
                m = shooter(img, LON, 360, 1980, t, 1.24, expr='happy')
                stream(img, m, (1420, 900), 84, t, u_(t, f, .14), 10)
                return
            m1 = shooter(img, GIRL, 180, 1960, t, 1.02, w=430, expr='happy' if t < h else 'wink')
            m2 = shooter(img, BOY, 1116, 1960, t, 1.02, flip=True, w=430, expr='shocked' if t < h else 'happy', phase=1)
            stream(img, m1, (1040, 1130 + 24 * S_(t * 8)), 56, t, u_(t, g, .14), 0, seed=3)
            stream(img, m2, (262, 1090 + 24 * S_(t * 7)), 56, t, u_(t, g + .1, .14), 0, seed=4)
            if t >= k:
                m3 = shooter(img, KIDC, CX - 40, 2150, t, 1.16, expr='happy', phase=2)
                stream(img, m3, (1420, 760), 62, t, u_(t, k, .14), -20, seed=6)
                confetti(img, t, k - .2, 70)
            return
        rays(img, 'no1', (236, 150, 52), (250, 184, 76))
        u = eb(t, i)
        for n, (x, y, c_) in enumerate(((270, 1660, (190, 200, 214)), (1026, 1720, (206, 140, 90)), (CX, 1370, (246, 200, 84)))):
            y += 300 * (1 - u)
            w = 205
            lit(img, lambda d: d.rounded_rectangle([x - w, y, x + w, PH + 40], 16, fill=c_), 44, (8, 14, 14, .45), light=.6)
            put(img, outlined(str((2, 3, 1)[n]), 250, (255, 255, 255), 14, dk(c_, .5)), x, y + (190 if n < 2 else 330))
        bo = 24 * abs(S_(t * 9))
        put(img, duck(330), 280, 1660 + 300 * (1 - u) - 140 - bo * .5, 1)
        beach_ball(img, 1026, 1720 + 300 * (1 - u) - 140 - bo * .7, 140, t)
        glow_at(img, CX, 1080, 560, (255, 250, 210), .85)
        put(img, blaster(820, face='happy'), CX, 1130 + 300 * (1 - u) - bo, 1, -5 + 3 * S_(t * 8))
        c = crown_sp(230)
        put(img, shade(c, 16, .3, .5), CX - 122, 850 + 300 * (1 - u) - bo, 1, -6)
        confetti(img, t, i, 90)
        twinkles(img, CX, 980, 560, t, 9, 6)


def beach_ball(img, x, y, r, t):
    def mk():
        im = Image.new('RGBA', (int(r * 2.2), int(r * 2.2)), (0, 0, 0, 0))
        c = r * 1.1
        L = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        for k in range(6):
            d.pieslice([c - r, c - r, c + r, c + r], k * 60, k * 60 + 60, fill=((240, 70, 80), (255, 255, 255), (70, 150, 240), (255, 255, 255), (255, 200, 60), (255, 255, 255))[k])
        d.ellipse([c - r * .2, c - r * .2, c + r * .2, c + r * .2], fill=(255, 255, 255))
        return shade(L, r * .9, .5, .4)
    put(img, memo(('bb', r), mk), x, y, 1, 14 * S_(t * 6))


# 11 ---- So next time you put on your shoes, ask yourself: (loops into the question)
class I11(_X):
    def tms(self):
        w = [w for w in self.words if w['w'].startswith('yourself')][0]
        return W_(self, 'time') - .06, W_(self, 'put') - .08, W_(self, 'shoes') - .10, W_(self, 'ask') - .10, w['t0'] + .12, w['t1'] + .02

    def shots(self):
        a, b, c, e, f, g = self.tms()
        return [(0, 1.0, 1.06, CX, 1140), (a, 1.22, 1.3, 440, 1080), (b, 1.0, 1.07, CX, 1120), (c, 1.0, 1.08, CX, 1130), (e, 1.0, 1.06, CX, 1140), (f, 1.26, 1.34, CX, 1040), (g, 1.2, 1.0, 720, 1130)]

    def events(self):
        a, b, c, e, f, g = self.tms()
        return [(.02, 'swipe', .3), (a, 'pop', .25), (b, 'rustle', .3), (c, 'chime', .35), (c + .1, 'pop', .3), (c + .2, 'pop', .3), (e, 'swipe', .3), (f, 'pop', .3), (g, 'swipe', .3), (g + .1, 'chime', .3)]

    def plate(self):
        return shoe_plate()

    def dyn(self, img, t):
        a, b, c, e, f, g = self.tms()
        if t < b:
            P(img, GIRL, 420, 2180, t, expr='happy' if t < a else 'think', arm_l=24, arm_r=140 + 10 * S_(t * 12), scale=1.3, look_dir=.8)
            heel_at(img, 960, 1420 + 400 * (1 - eb(t, .04)), 560, rot=6 * S_(t * 9), shadow=False)
        elif t < c:                 # a foot slips into the shoe
            pedestal(img, 1400, 1060, (255, 220, 236))
            q = ease_in_out(u_(t, b, .24))
            dx, dy = 0, -340 * (1 - q)
            sk = SK['tan']
            pts = cm([(900, -500), (905, 100), (930, 420), (880, 560), (760, 720), (640, 860), (520, 990), (420, 1090), (330, 1170), (250, 1230), (240, 1280), (420, 1300), (640, 1130), (840, 900), (1000, 740), (1085, 650), (1110, 540), (1090, 380), (1130, 100), (1180, -500)])
            def sock():
                L = Image.new('RGBA', (PW, 1900), (0, 0, 0, 0))
                ImageDraw.Draw(L).polygon([(x, y + 500) for x, y in pts], fill=(255, 250, 244))
                a_ = np.array(L)
                yy, xx = np.mgrid[0:1900, 0:PW]
                v = np.where(yy < 1040, yy, 1040 + (yy - 1040) * .75 + (1000 - xx) * .55)
                m = (v // 74).astype(int) % 2 == 0
                a_[m & (a_[..., 3] > 0), :3] = (40, 176, 186)
                return shade(Image.fromarray(a_), 100, .42, .3)
            sp_ = memo('sock', sock)
            y0 = int(-500 + dy)
            img.alpha_composite(sp_.crop((0, -y0, PW, sp_.height)), (0, 0))
            sp = heel(1170)
            ar = np.array(sp)
            # hide the inside of the shoe where the foot goes: draw only the outer shell in front
            drop(img, sp if q < .02 else front_shell(sp), 650 - 585, 1400 - 1006, (8, 14, 12, .3))
        elif t < e:
            for k, (x, y, w, cc, fl) in enumerate(((235, 960, 420, (40, 176, 186), 0), (1060, 960, 420, (255, 178, 40), 1))):
                u = eb(t, c + .10 * k, .2)
                heel_at(img, x, y - 420 * (1 - u), w, cc, flip=bool(fl), rot=3 * S_(t * 8 + k), shadow=False)
            u = eb(t, c + .2, .2)
            drop(img, boot(520), CX - 260, 740 + 500 * (1 - u), (10, 18, 16, .45))
        elif t < g:
            P(img, KIDC, 250, 2110, t, expr='think' if t < f else 'shocked', arm_l=20, arm_r=20 if t < f else 130, scale=1.06, look_dir=.8, phase=2)
            P(img, BOY, 1050, 2110, t, expr='think' if t < f else 'shocked', arm_l=20 if t < f else 130, arm_r=20, scale=1.06, look_dir=-.8, phase=1)
            P(img, GIRL, CX, 2210, t, expr='smile', talk=talk_(t), arm_l=54, arm_r=54, scale=1.28)
        else:
            hero(img, t + 10, g + 9.9)


def front_shell(sp):
    """Heel sprite without its inside, so a foot drawn before it sits in the shoe."""
    def mk():
        k = sp.width / 1000
        m = Image.new('L', sp.size, 255)
        near = cm([(905, 150), (880, 210), (800, 300), (700, 420), (570, 560), (440, 660), (330, 690), (300, 670)])
        ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in near + [(250, 560), (500, 200), (800, 0), (910, 100)]], fill=0)
        im = sp.copy()
        a = np.array(im); a[..., 3] = (a[..., 3].astype(np.float32) * np.array(m) / 255).astype(np.uint8)
        return Image.fromarray(a)
    return memo(('fs', sp.width), mk)


SCENES = [I0, I1, I2, I3, I4, I5, I6, I7, I8, I9, I10, I11]

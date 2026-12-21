"""Why Does a Flake Bar Crumble Everywhere? - scenes (10 sentences, fast pacing: 4-8 shots per sentence)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX
from scenes import Sc, put, floor_shadow, xmark, sparks, ering, arrow, sweat, wx
from dh_scenes import D, pop_u, head_of
from dh_assets import P, u_, soft_light, thought_bubble, number_chip, burst_stars, star_d, GOLD, REDC
from kk_assets import confetti, pop_text, Ov
from fr_assets import twinkle, conveyor
from tb_assets import magnifier_sp
from fl_assets import *
from cartoon import talk_frame


class L_(D):
    """base: shot index + first set plate + cut whooshes"""
    def k(self, t):
        sh = self.shots()
        k = 0
        for i, s in enumerate(sh):
            if t >= s[0]:
                k = i
        return k

    def plate(self):
        return self.sets[0][1]().copy()

    def cuts(self, kinds=('whoosh', 'swipe'), g=0.22):
        return [(s[0] - 0.02, kinds[i % len(kinds)], g) for i, s in enumerate(self.shots()[1:])]


def face(look, x, floor, scale, z, oy=740):
    """camera shot so that the head of a person lands at output y oy (well above the caption band)."""
    hx, hy = head_of(look, x, floor, scale)
    return (z, z * 1.05, hx, hy + (960 - oy) * S / z)


def at(fx, fy, z0, z1=None):
    return (z0, z1 if z1 is not None else z0 * 1.06, fx, fy)


# ---------------------------------------------------------------- set plates with furniture
def S_bed():
    return bedroom_plate()


def S_pantry():
    return pantry_plate()


def S_desk():
    return desk_plate()


def S_fext():
    return factory_ext_plate()


def S_fint():
    def mk():
        im = factory_int_plate().copy()
        steel_table(im, 1620)
        return im
    return cache('FL_fint_t', mk)


def S_fint_bare():
    return factory_int_plate()


def S_office():
    def mk():
        im = office_plate().copy()
        return im
    return cache('FL_office2', mk)


def S_l60():
    return living60_plate()


def S_sea():
    return seaside_plate()


def S_rays():
    def mk():
        arr = vgrad(PW, PH, [(0, '#ffd36b'), (0.5, '#ffb15c'), (1, '#f07a4a')])
        im = to_img(arr).convert('RGBA')
        return im
    return cache('FL_rays', mk)


# ================================================================ 0
# Why does a Flake bar crumble everywhere the second you bite it?
BAR0 = (544, 1454, 1300, 300, 60)        # cx, cy, L, Wd, rot
TEEN0 = (1110, 2030, 1.1)


def bar0_end(bite=0.06):
    cx, cy, L, Wd, rot = BAR0
    return bar_end(cx, cy, L, rot, bite)


def scene0_room(sc, img, t, ring_t=-1.0, burst_t=None, expr='shocked', arm=None, bite=0.06, talk=False, rain=True, pile=0.0):
    cx, cy, L, Wd, rot = BAR0
    wob = 1.6 * math.sin(t * 3.0)
    if pile > 0:
        crumb_pile(img, 360, 2200, 380 * pile, seed=3, n=int(20 + 40 * pile))
        crumb_pile(img, 900, 2240, 300 * pile, seed=8, n=int(10 + 30 * pile))
    put_flake(img, cx, cy + 6 * math.sin(t * 2.4), L, Wd, rot + wob, bite=bite, wrapper=0.32)
    ex, ey = bar0_end(bite)
    if rain:
        crumbs_rain(img, ex - 160, ex + 160, ey, PH, t, n=18, seed=5, r=24, speed=800)
    if burst_t is not None:
        crumbs_burst(img, ex, ey, t, burst_t, n=44, spread=600, r=30, seed=int(burst_t * 10) % 7 + 1)
    if ring_t is not None:
        ering(img, ex - 10, ey + 10, 220, 175, t, ring_t, col=REDC, width=20)
    x, fl, s = TEEN0
    an = P(img, TEEN, x, fl, t, expr, talk=talk, arm_l=arm if arm is not None else 128 + 8 * math.sin(t * 8), arm_r=25, scale=s,
           look_dir=-1)
    return an


def bite_closeup(sc, img, t, t_bite, expr='shocked', b0=0.04, b1=0.16, rot=12, L=700):
    """girl with the bar at her mouth; at t_bite a chunk breaks off and crumbs explode."""
    x, fl, s = TEEN0
    P(img, TEEN, x, fl, t, expr, talk=False, arm_l=70, arm_r=25, scale=s, look_dir=-1)
    hx, hy = head_of(TEEN, x, fl, s)
    mx, my = hx - 95 * s, hy + 80 * s
    bite = b0 + (b1 - b0) * ease_out(u_(t, t_bite, 0.1))
    a = math.radians(rot)
    off = L * (0.5 - bite) - 10
    cx, cy = mx - math.cos(a) * off, my + math.sin(a) * off
    put_flake(img, cx, cy, L, 165, rot + 2 * math.sin(t * 5), bite=bite, wrapper=0.3)
    crumbs_burst(img, mx - 60, my + 20, t, t_bite, n=36, spread=520, r=28, seed=11)
    crumbs_rain(img, hx - 320, hx + 320, hy + 100, PH, t, n=16, seed=13, r=22, speed=700)
    return hx, hy


class L0(L_):
    sets = [(0.0, S_bed)]

    @property
    def punches(self):
        return ['Flake', 'crumble', 'everywhere', 'bite']

    def shots(self):
        ex, ey = bar0_end()
        x, fl, s = TEEN0
        return [(0.0, 1.06, 1.17, 690, 1260),
                (0.44, 1.55, 1.66, ex - 40, ey + 150),
                (self.T('crumble', d=0.05),) + face(TEEN, x, fl, s, 1.75),
                (self.T('everywhere', d=0.05), 1.0, 1.06, 648, 1240),
                (self.T('second', d=0.05), 1.55, 1.65, ex + 60, ey + 170),
                (self.T('bite', d=0.05),) + face(TEEN, x, fl, s, 1.55, 760)]

    def events(self):
        return [(0.0, 'thud', 0.4), (0.03, 'pop', 0.28), (0.2, 'crack', 0.25)] + self.cuts() + \
               [(self.T('Flake') + 0.04, 'crack', 0.3), (self.T('crumble') + 0.03, 'rustle', 0.35),
                (self.T('everywhere') + 0.05, 'rattle', 0.25), (self.T('second') + 0.06, 'crack', 0.38)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            scene0_room(self, img, t, ring_t=-0.5, burst_t=-0.12)
            ex, ey = bar0_end()
            hx, hy = TEEN0[0] - 260, 1300
            arrow(img, 990, 980, ex + 150, ey + 40, t, -0.5, col=GOLD)
        elif k == 1:
            scene0_room(self, img, t, ring_t=-0.5, burst_t=self.T('Flake', d=0.02))
            ex, ey = bar0_end()
            twinkle(img, ex + 120, ey - 120, 40, t)
        elif k == 2:
            t0 = self.T('crumble', d=0.0)
            hx, hy = bite_closeup(self, img, t, t0, 'happy' if t < t0 else 'shocked')
            sweat(img, hx + 150, hy - 120, t, t0 + 0.1, 2)
        elif k == 3:
            u = u_(t, self.T('everywhere', d=0.05), 0.6)
            scene0_room(self, img, t, ring_t=None, expr='shocked', arm=160, pile=0.5 + 0.5 * u)
            crumbs_rain(img, 0, PW, 300, PH, t, n=60, seed=12, r=24, speed=1000)
            crumbs_burst(img, 300, 1500, t, self.T('everywhere'), n=20, spread=500, seed=3)
            crumbs_burst(img, 1000, 1300, t, self.T('everywhere') + 0.12, n=20, spread=500, seed=4)
        elif k == 4:
            t0 = self.T('second', d=0.05)
            bite = 0.06 + 0.06 * ease_out(u_(t, t0 + 0.1, 0.12))
            scene0_room(self, img, t, ring_t=None, burst_t=t0 + 0.1, bite=bite, expr='shocked', arm=120)
            ex, ey = bar0_end()
            sparks(img, ex, ey, t, t0 + 0.1, 16, 380)
        else:
            t0 = self.T('bite', d=0.05)
            bite_closeup(self, img, t, t0 + 0.05, 'shocked', b0=0.16, b1=0.28)


# ================================================================ 1
# You'd think it's just old, dried-out chocolate.
TEEN1 = (900, 2050, 1.05)


class L1(L_):
    sets = [(0.0, S_bed)]

    @property
    def punches(self):
        return ['think', 'old,', 'dried-out']

    def shots(self):
        x, fl, s = TEEN1
        return [(0.0, 1.12, 1.2, 760, 1200),
                (self.T('old,', d=0.05), 1.05, 1.15, 648, 1080),
                (self.T('dried-out', d=0.05), 1.6, 1.72, 640, 1070),
                (self.T('chocolate', d=0.05),) + face(TEEN, x, fl, s, 1.7)]

    def events(self):
        return self.cuts() + [(0.06, 'bloop', 0.3), (self.T('old,') + 0.05, 'squeak', 0.22), (self.T('dried-out') + 0.08, 'wind', 0.3),
                              (self.T('dried-out') + 0.12, 'crack', 0.3)]

    def dyn(self, img, t):
        k = self.k(t)
        x, fl, s = TEEN1
        if k == 0:
            put_flake(img, 300, 1880, 700, 140, 8, bite=0.1, wrapper=0.3)
            crumb_pile(img, 360, 1990, 200, seed=4, n=26)
            P(img, TEEN, x, fl, t, 'think', talk=talk_frame(t), arm_l=150, arm_r=30 + 8 * math.sin(t * 6), scale=s, look_dir=-1)
            u = thought_bubble(img, 600, 820, 740, 580, t, 0.08, tail=(820, 1150))
            if u > 0.4:
                put(img, old_flake(int(520 * min(1.0, u)), int(110 * min(1.0, u))), 600, 830, 1.0, 8 + 3 * math.sin(t * 4))
            return
        img.paste(S_pantry())
        if k == 1:
            t0 = self.T('old,', d=0.05)
            put(img, old_flake(900, 190), 648, 960 + 6 * math.sin(t * 3), 1.0, 6)
            # dust puff + a tiny swinging cobweb strand
            ov = Ov(img, 200, 700, 1100, 1300)
            for j in range(6):
                ph = (t - t0) * 0.8 + j * 0.17
                r = 60 + 120 * (ph % 1)
                ov.d.ellipse(ov.b([648 + (j - 2.5) * 120 - r, 1080 - r * 0.6, 648 + (j - 2.5) * 120 + r, 1080 + r * 0.6]),
                             fill=(220, 210, 190, int(110 * (1 - ph % 1))))
            ov.commit(blur=14)
            d = ImageDraw.Draw(img)
            d.line([(980, 0), (980 + 30 * math.sin(t * 2), 760)], fill=(230, 230, 230), width=3)
            d.ellipse([968 + 30 * math.sin(t * 2), 750, 994 + 30 * math.sin(t * 2), 780], fill=(40, 30, 30))
        else:
            t0 = self.T('dried-out', d=0.05)
            sh = 8 * math.sin(t * 40) * (1 - u_(t, t0 + 0.1, 0.4))
            put(img, old_flake(900, 190), 648 + sh, 960, 1.0, 6)
            crumbs_burst(img, 648, 900, t, t0 + 0.08, n=22, spread=420, r=14, seed=2)
            pop_text(img, 'EXPIRED', 700, 1000, t, t0 + 0.2, 120, fill=(230, 50, 60), rot=12)
            ov = Ov(img, 0, 480, PW, 1480)
            u = u_(t, t0 + 0.05, 0.7)
            for j in range(8):
                a = j * math.pi / 4
                r = 80 + 380 * u
                ov.d.ellipse(ov.b([648 + math.cos(a) * r - 120, 960 + math.sin(a) * r * 0.6 - 80, 648 + math.cos(a) * r + 120,
                                   960 + math.sin(a) * r * 0.6 + 80]), fill=(230, 220, 200, int(150 * (1 - u))))
            ov.commit(blur=16)
            if k == 3:
                img.paste(S_bed())
                put_flake(img, 300, 1880, 700, 140, 8, bite=0.1, wrapper=0.3)
                P(img, TEEN, x, fl, t, 'think', talk=talk_frame(t), arm_l=60 + 30 * abs(math.sin(t * 5)), arm_r=60 + 30 * abs(math.sin(t * 5)),
                  scale=s, look_dir=-0.5)


# ================================================================ 2
# Nope. It's super thin layers of milk chocolate, all folded up.
TEEN2 = (1080, 2250, 0.9)


class L2(L_):
    sets = [(0.0, S_pantry)]

    @property
    def punches(self):
        return ['Nope.', 'super', 'thin', 'milk', 'folded']

    def shots(self):
        return [(0.0, 1.15, 1.22, 648, 1100),
                (self.T('super', d=0.05), 1.05, 1.12, 648, 1250),
                (self.T('thin', d=0.05), 1.05, 1.12, 600, 1250),
                (self.T('layers', d=0.05), 1.3, 1.42, 600, 1150),
                (self.T('milk', d=0.05), 1.2, 1.28, 648, 1000),
                (self.T('folded', d=0.06), 1.2, 1.3, 600, 1150)]

    def events(self):
        return self.cuts() + [(0.02, 'buzzer', 0.28), (0.05, 'scratch', 0.25), (self.T('thin') + 0.05, 'pop', 0.3),
                              (self.T('layers') + 0.05, 'tick', 0.3), (self.T('milk') + 0.1, 'splat', 0.22),
                              (self.T('folded') + 0.05, 'bloop', 0.3)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            put(img, old_flake(900, 190), 648 + 10 * math.sin(t * 30) * (1 - u_(t, 0, 0.4)), 960, 1.0, 6)
            xmark(img, 648, 960, t, 0.03, 360)
            return
        img.paste(S_desk())
        x, fl, s = TEEN2
        if k == 1:
            t0 = self.T('super', d=0.05)
            put_flake(img, 600, 1200, 1100, 210, 3, bite=0.08)
            mx = 280 + 520 * ease_in_out(u_(t, t0, 0.9))
            inner = Image.new('RGBA', (360, 360), (0, 0, 0, 0))
            fb = flake_bar(1100, 210, 0.08, 3).resize((2200, 420))
            inner.paste(fb, (int(-(mx - 50) * 2 + 180 - 40), 180 - 210), fb)
            put(img, magnifier_sp(180, inner), mx + 90, 1200 + 90)
        elif k in (2, 3):
            t0 = self.T('thin', d=0.05)
            u = pop_u(t, t0)
            prog = u_(t, t0, 0.5)
            put(img, xsec_sp(380, prog), 600, 1050, max(0.05, u), 0)
            if k == 3:
                t1 = self.T('layers', d=0.05)
                arrow(img, 1040, 760, 820, 960, t, t1 + 0.05, col=GOLD)
                twinkle(img, 440, 900, 40, t)
                twinkle(img, 760, 1260, 30, t, 2)
        elif k == 4:
            t0 = self.T('milk', d=0.05)
            put(img, xsec_sp(380, 1.0), 600, 1000, 0.8)
            tilt = -70 * ease_out(u_(t, t0, 0.25))
            put(img, milk_bottle(200), 980, 470, 1.0, tilt)
            if t > t0 + 0.2:
                d = ImageDraw.Draw(img)
                pts = [(820 + 10 * math.sin(t * 14 + j), 480 + j * 44) for j in range(11)]
                d.line(pts, fill=(200, 210, 225), width=40)
                d.line(pts, fill=(255, 255, 255), width=30)
                splash_milk(img, 820, 930, t, t0 + 0.25)
        else:
            t0 = self.T('folded', d=0.06)
            prog = 0.15 + 0.85 * ease_in_out(u_(t, t0 - 0.15, 0.8))
            ribbon_fold(img, 600, 1420, 560, prog, t, thick=44, folds=8)
            twinkle(img, 360, 1150, 40, t)
            twinkle(img, 900, 900, 34, t, 1.2)


def splash_milk(img, cx, cy, t, t0):
    if t < t0 or t > t0 + 0.8:
        return
    u = t - t0
    d = ImageDraw.Draw(img)
    for k in range(14):
        a = math.radians(200 + 140 * k / 13)
        v = 300 * (0.6 + 0.4 * ((k * 7) % 5) / 5)
        x = cx + math.cos(a) * v * u * 1.6
        y = cy + math.sin(a) * v * u * 2.2 + 900 * u * u
        r = max(3, 20 * (1 - u))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=(210, 220, 230))


# ================================================================ 3
# And that idea started as a mess.
TEEN3 = (760, 2050, 1.05)


class L3(L_):
    sets = [(0.0, S_bed)]

    @property
    def punches(self):
        return ['idea', 'mess.']

    def shots(self):
        x, fl, s = TEEN3
        return [(0.0,) + face(TEEN, x, fl, s, 1.45, 820),
                (self.T('started', d=0.05), 1.1, 0.98, 700, 1150),
                (self.T('mess.', d=0.06), 1.5, 1.6, 600, 1536)]

    def events(self):
        return self.cuts() + [(self.T('idea') + 0.03, 'ding', 0.35), (self.T('started'), 'riser', 0.3), (self.T('mess.') + 0.04, 'splat', 0.5)]

    def dyn(self, img, t):
        k = self.k(t)
        x, fl, s = TEEN3
        if k == 0:
            an = P(img, TEEN, x, fl, t, 'happy' if t > self.T('idea') else 'think', talk=talk_frame(t), arm_l=30, arm_r=150, scale=s)
            hx, hy = head_of(TEEN, x, fl, s)
            lightbulb(img, hx + 30, hy - 330, 80, t, self.T('idea', d=0.02))
            put_flake(img, an['hand_r'][0] + 30, an['hand_r'][1] - 120, 520, 100, 80, bite=0.1, shadow=False)
            return
        if k == 1:
            # rewind: the bedroom turns into an old photo with VHS rewind streaks, then '1920'
            t0 = self.T('started', d=0.05)
            an = P(img, TEEN, x, fl, t, 'shocked', arm_l=150, arm_r=150, scale=s)
            put_flake(img, 330, 1900, 600, 120, 20 + (t - t0) * 720, bite=0.1, wrapper=0.3)
            sepia(img, 0.7 * u_(t, t0, 0.35))
            d = ImageDraw.Draw(img)
            rng = np.random.default_rng(int(t * 30))
            for j in range(7):
                y = rng.uniform(200, 2200)
                d.rectangle([0, y, PW, y + rng.uniform(6, 22)], fill=(250, 245, 230))
            # rewind symbol (two triangles)
            for j in range(2):
                bx = 300 + j * 120
                d.polygon([(bx, 700), (bx + 110, 640), (bx + 110, 760)], fill=(255, 255, 255), outline=(30, 30, 30))
            put(img, number_chip('1920', 110), 760, 700, pop_u(t, t0 + 0.15))
            return
        # mess: the moulding room, a big chocolate splat on the table, worker shocked
        img.paste(S_fint())
        t0 = self.T('mess.', d=0.06)
        P(img, WORKER, 900, 1700, t, 'shocked', arm_l=150, arm_r=160, scale=0.95, look_dir=-1)
        steel_front(img, 1620)
        put(img, mold_tray(620, 1.0, 0.9), 520, 1540)
        u = pop_u(t, t0, 0.22)
        if u > 0:
            d = ImageDraw.Draw(img)
            rng = np.random.default_rng(3)
            for j in range(12):
                a = j * 2 * math.pi / 12
                r = 260 * u * rng.uniform(0.6, 1.2)
                d.ellipse([520 + math.cos(a) * r - 50 * u, 1480 + math.sin(a) * r * 0.4 - 30 * u, 520 + math.cos(a) * r + 50 * u,
                           1480 + math.sin(a) * r * 0.4 + 30 * u], fill=MILK)
            d.ellipse([520 - 240 * u, 1480 - 70 * u, 520 + 240 * u, 1480 + 70 * u], fill=MILK)
            d.ellipse([440 - 60 * u, 1450 - 20 * u, 440 + 60 * u, 1450 + 10 * u], fill=MILK_L)
        crumbs_burst(img, 520, 1440, t, t0 + 0.02, n=16, spread=400, r=20, seed=5)


def steel_front(img, y):
    """redraw just the table top edge so a tray can sit on it after people stand behind"""
    d = ImageDraw.Draw(img)
    d.rectangle([40, y, PW - 40, y + 40], fill=(200, 206, 216), outline=(130, 136, 148), width=4)
    d.rectangle([40, y + 40, PW - 40, y + 90], fill=(150, 156, 168))
    d.line([(40, y + 4), (PW - 40, y + 4)], fill=(240, 244, 250), width=4)


# ================================================================ 4
# In 1920, a Cadbury worker in England was filling chocolate molds.
WK4 = (820, 1700, 0.95)


def walkers(img, t):
    for j, (look, x0, v) in enumerate(((WORKER, 520, 60), (WORKER2, 760, -50))):
        x = x0 + v * t
        P(img, look, x, 1500 + 120 * j, t, 'happy', arm_l=20 + 25 * math.sin(t * 7 + j), arm_r=20 - 25 * math.sin(t * 7 + j), scale=0.42,
          phase=j)


class L4(L_):
    sets = [(0.0, S_fext)]

    @property
    def punches(self):
        return ['1920,', 'worker', 'England', 'filling', 'molds.']

    def shots(self):
        x, fl, s = WK4
        return [(0.0, 1.0, 1.1, 648, 1150),
                (self.T('a', d=0.06), 1.9, 2.05, 648, 980),
                (self.T('Cadbury', d=0.05), 1.0, 1.05, 648, 1300),
                (self.T('worker', d=0.05),) + face(WORKER, x, fl, s, 1.7),
                (self.T('England', d=0.05), 2.1, 2.25, 960, 860),
                (self.T('filling', d=0.05), 1.2, 1.28, 600, 1300),
                (self.T('molds.', d=0.05), 1.65, 1.8, 520, 1380)]

    def events(self):
        return self.cuts() + [(self.T('1920,') + 0.05, 'bigpop', 0.32), (0.4, 'chime', 0.2), (self.T('worker') + 0.04, 'pop', 0.28),
                              (self.T('England') + 0.06, 'ding', 0.28), (self.T('filling') + 0.1, 'sizzle', 0.18)]

    def dyn(self, img, t):
        k = self.k(t)
        if k in (0, 1):
            sepia(img, 0.25)
            walkers(img, t)
            # chimney smoke
            ov = Ov(img, 0, 0, PW, 500)
            for xx in (260, 1040):
                for j in range(4):
                    ph = (t * 0.5 + j / 4) % 1
                    r = 40 + 60 * ph
                    ov.d.ellipse(ov.b([xx + 80 * ph - r, 280 - 320 * ph - r, xx + 80 * ph + r, 280 - 320 * ph + r]),
                                 fill=(235, 235, 235, int(200 * (1 - ph))))
            ov.commit(blur=6)
            if k == 1:
                for j in range(3):
                    seagull_bird(img, 300 + 200 * j + 60 * t, 360 + 40 * j, t, j)
            return
        if k == 4:
            img.paste(S_fext())
            sepia(img, 0.25)
            union_flag(img, 880, 700, 220, t)
            walkers(img, t + 1.5)
            for j in range(3):
                seagull_bird(img, 200 + 260 * j + 70 * t, 300 + 50 * j, t, j)
            return
        img.paste(S_fint())
        x, fl, s = WK4
        t0 = self.T('filling', d=0.05)
        pouring = k >= 5
        fill = 0.2 + 0.8 * u_(t, t0, 1.0) if pouring else 0.2
        an = P(img, WORKER, x, fl, t, 'happy', talk=False, arm_l=110 if pouring else 40 + 10 * math.sin(t * 5),
               arm_r=30, scale=s, look_dir=-1)
        P(img, WORKER2, 260, 1690, t, 'happy', arm_l=30, arm_r=70 + 20 * math.sin(t * 6), scale=0.8, phase=1.2)
        steel_front(img, 1620)
        put(img, mold_tray(620, fill, 0.0), 520, 1540)
        if pouring:
            hx, hy = an['hand_l']
            put(img, jug_sp(220), hx - 40, hy - 60, 1.0, 35)
            pour_stream(img, hx - 170, hy - 30, 520 + 60 * math.sin(t * 2), 1480, t, w=26)
        if k == 6:
            twinkle(img, 420, 1450, 36, t)
            twinkle(img, 640, 1470, 28, t, 1.6)


def seagull_bird(img, x, y, t, ph):
    seagull(img, x, y, 0.8, t, ph)


# ================================================================ 5
# The extra chocolate spilled over, fell in thin streams, and cooled into flaky folds.
WK5 = (930, 1700, 0.95)


class L5(L_):
    sets = [(0.0, S_fint)]

    @property
    def punches(self):
        return ['extra', 'spilled', 'fell', 'streams,', 'cooled', 'flaky']

    def shots(self):
        x, fl, s = WK5
        return [(0.0, 1.45, 1.55, 560, 1380),
                (self.T('spilled', d=0.05), 1.3, 1.4, 600, 1420),
                (self.T('over,', d=0.05),) + face(WORKER, x, fl, s, 1.8),
                (self.T('fell', d=0.05), 1.12, 1.2, 640, 1380),
                (self.T('streams,', d=0.05), 1.6, 1.7, 600, 1050),
                (self.T('cooled', d=0.05), 1.2, 1.3, 640, 1360),
                (self.T('flaky', d=0.05), 1.4, 1.5, 760, 1340)]

    def events(self):
        return self.cuts() + [(self.T('extra') + 0.05, 'bloop', 0.25), (self.T('spilled') + 0.05, 'splat', 0.45),
                              (self.T('over,') + 0.05, 'pop', 0.25), (self.T('fell') + 0.05, 'sizzle', 0.15),
                              (self.T('cooled') + 0.05, 'wind', 0.35), (self.T('flaky') + 0.05, 'chime', 0.3)]

    def dyn(self, img, t):
        k = self.k(t)
        x, fl, s = WK5
        if k in (0, 1, 2):
            t_sp = self.T('spilled', d=0.05)
            over = 0.08 + 0.25 * u_(t, 0.2, 0.9) + 0.6 * ease_out(u_(t, t_sp, 0.5))
            an = P(img, WORKER, x, fl, t, 'shocked' if k >= 1 else 'happy', talk=False,
                   arm_l=110 if k == 0 else 160, arm_r=30 if k == 0 else 160, scale=s, look_dir=-1)
            steel_front(img, 1620)
            put(img, mold_tray(620, 1.0, over), 520, 1540)
            if k == 0:
                hx, hy = an['hand_l']
                put(img, jug_sp(220), hx - 40, hy - 60, 1.0, 35)
                pour_stream(img, hx - 170, hy - 30, 520, 1480, t, w=26)
            if k == 1:
                crumbs_burst(img, 520, 1560, t, t_sp + 0.05, n=12, spread=300, r=18, seed=8)
            if k == 2:
                hx, hy = head_of(WORKER, x, fl, s)
                sweat(img, hx + 140, hy - 120, t, self.T('over,'), 2)
            return
        # side view of the tray edge: thin streams falling and folding into a pile
        img.paste(S_fint_bare())
        d = ImageDraw.Draw(img)
        steel_table(img, 1460)
        # the overfilled mould tray above, chocolate dripping off its front edge
        put(img, mold_tray(900, 1.0, 0.55), 640, 700)
        t_fell = self.T('fell', d=0.05)
        t_cool = self.T('cooled', d=0.05)
        xs = [340, 460, 580, 700, 820]
        grow = u_(t, t_fell, 2.6)
        g = ease_out(u_(t, t_fell, 0.45))
        thin_streams(img, xs, 820, 820 + (580 - 120 * grow) * g, t, w=12 if k != 4 else 14)
        drips(img, xs, 820, 820 + (580 - 120 * grow) * g, t)
        if k >= 5:
            prog = 0.3 + 0.7 * ease_in_out(u_(t, t_cool, 1.0))
            ribbon_fold(img, 640, 1420, 640, prog, t, thick=30, folds=7)
            # cool breeze from the open window: frosty swirls + sparkles
            ov = Ov(img, 0, 700, PW, 1500)
            for j in range(4):
                ph = (t * 0.9 + j / 4) % 1
                xx = -100 + ph * (PW + 200)
                ov.d.arc(ov.b([xx - 160, 900 + j * 120 - 60, xx + 160, 900 + j * 120 + 60]), 200, 340, fill=(190, 230, 255, 200), width=10)
            ov.commit(blur=2)
            twinkle(img, 300, 1100, 34, t, col=(200, 235, 255))
            twinkle(img, 1000, 1200, 30, t, 1.3, col=(200, 235, 255))
        else:
            fold_pile(img, 640, 1450, 560, 1 + 4 * grow, t)
        if k in (3, 5):
            P(img, WORKER2, 1040, 2700, t, 'shocked' if k == 3 else 'happy', arm_l=150, arm_r=30, scale=1.0, look_dir=-1)
        if k == 6:
            t_fl = self.T('flaky', d=0.05)
            P(img, WORKER, 1080, 1900, t, 'happy', arm_l=150, arm_r=30, scale=0.9, look_dir=-1)
            ering(img, 640, 1320, 380, 190, t, t_fl + 0.15, col=GOLD, width=18)
            burst_stars(img, 640, 1210, t, t_fl + 0.1, 8, 360)


# ================================================================ 6
# That spill gave Cadbury the idea for a whole new bar: the Flake!
class L6(L_):
    sets = [(0.0, S_fint)]

    @property
    def punches(self):
        return ['spill', 'idea', 'whole', 'Flake!']

    def shots(self):
        return [(0.0, 1.1, 1.18, 648, 1250),
                (self.T('Cadbury', d=0.05), 1.05, 1.12, 648, 1300),
                (self.T('idea', d=0.05),) + face(BOSS, 760, 1960, 1.0, 1.6, 800),
                (self.T('whole', d=0.05), 1.1, 1.18, 648, 1250),
                (self.T('Flake!', d=0.06), 1.0, 1.1, 648, 1250)]

    def events(self):
        return self.cuts() + [(self.T('spill') + 0.04, 'whoosh', 0.25), (self.T('idea') + 0.03, 'ding', 0.4),
                              (self.T('whole') + 0.06, 'pop', 0.3), (self.T('new') + 0.06, 'pop', 0.3),
                              (self.T('Flake!') + 0.03, 'party', 0.45)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            # worker hurries across with the flaky heap on a tray
            x = 200 + 700 * ease_in_out(u_(t, 0.0, 0.8))
            an = P(img, WORKER, x, 2000, t, 'happy', talk=talk_frame(t), arm_l=55, arm_r=55, scale=1.0, bob=2.5, look_dir=1)
            hx = (an['hand_l'][0] + an['hand_r'][0]) / 2
            hy = an['hand_l'][1]
            d = ImageDraw.Draw(img)
            d.rectangle([hx - 200, hy - 10, hx + 200, hy + 14], fill=(196, 200, 210), outline=(110, 114, 124), width=4)
            fold_pile(img, hx, hy - 20, 300, 6, t)
            twinkle(img, hx + 150, hy - 150, 34, t)
            return
        if k in (1, 2):
            img.paste(S_office())
            t_i = self.T('idea', d=0.05)
            P(img, BOSS, 760, 1960, t, 'happy' if t > t_i else 'think', talk=talk_frame(t) and t > t_i, arm_l=150 if t > t_i else 40,
              arm_r=40, scale=1.0, look_dir=-1)
            big_desk(img, 1640)
            d = ImageDraw.Draw(img)
            d.rectangle([380, 1610, 820, 1636], fill=(196, 200, 210), outline=(110, 114, 124), width=4)
            fold_pile(img, 600, 1600, 380, 6, t)
            put(img, jug_sp(110), 1000, 1580)
            if k == 1:
                P(img, WORKER, 250, 2100, t, 'happy', talk=talk_frame(t), arm_l=20, arm_r=120, scale=0.95, look_dir=1)
            hx, hy = head_of(BOSS, 760, 1960, 1.0)
            lightbulb(img, hx + 20, hy - 340, 90, t, t_i + 0.02)
            return
        if k == 3:
            # the new bars come off the line
            img.paste(S_fint_bare())
            t0 = self.T('whole', d=0.05)
            P(img, WORKER2, 980, 1390, t, 'happy', arm_l=30, arm_r=150, scale=0.75, look_dir=-1)
            P(img, WORKER, 300, 1390, t, 'proud', arm_l=150, arm_r=30, scale=0.75, look_dir=1, phase=1)
            y = conveyor(img, 1350, t, speed=300)
            for j in range(4):
                xx = -400 + ((t - t0) * 520 + j * 380) % 1800
                put_flake(img, xx, y - 40, 340, 70, 0, seed=j + 2, shadow=False)
            sparks(img, 648, 1250, t, self.T('new') + 0.03, 14, 360)
            return
        img.paste(S_rays())
        t0 = self.T('Flake!', d=0.06)
        rays(img, 648, 1150, t, c1=(255, 240, 190), a=0.35)
        u = pop_u(t, t0, 0.3)
        put_flake(img, 648, 1100, int(1000 * max(0.1, u)), int(210 * max(0.1, u)), 28 + 3 * math.sin(t * 3), wrapper=0.33)
        confetti(img, t, t0 + 0.05, n=60, seed=5, cx=648, cy=1000, spread=900)
        twinkle(img, 300, 800, 50, t)
        twinkle(img, 1000, 1500, 44, t, 1.4)


# ================================================================ 7
# Later, ads bragged it was the crumbliest, flakiest chocolate.
TV7 = (1000, 1260, 520)     # cx, cy, w


def tv_with_ad(img, cx, cy, w, t, crumb_t=None):
    sp = tv60(w)
    x0p, y0p = cx - sp.width / 2, cy - sp.height / 2
    put(img, sp, cx, cy)
    sx0, sy0, sx1, sy1 = tv60_screen(w)
    sx0 += x0p; sx1 += x0p; sy0 += y0p; sy1 += y0p
    scr = Image.new('RGBA', (int(sx1 - sx0), int(sy1 - sy0)), (255, 214, 110, 255))
    rays(scr, scr.width / 2, scr.height / 2, t, c1=(255, 250, 220), n=14, R=600, a=0.5)
    put_flake(scr, scr.width / 2, scr.height / 2 + 6 * math.sin(t * 4), int(scr.width * 0.95), int(scr.width * 0.19), 20 + 4 * math.sin(t * 3),
              wrapper=0.3, shadow=False)
    crumbs_rain(scr, 0, scr.width, 0, scr.height, t, n=10, seed=4, r=8, speed=300)
    # old-TV scanlines + rounded mask
    sd = ImageDraw.Draw(scr)
    for yy in range(0, scr.height, 6):
        sd.line([(0, yy), (scr.width, yy)], fill=(0, 0, 0, 30))
    m = Image.new('L', scr.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, scr.width - 1, scr.height - 1], int(w * 0.07), fill=255)
    scr.putalpha(m)
    paste_at(img, scr, int(sx0), int(sy0))
    if crumb_t is not None:
        crumbs_burst(img, (sx0 + sx1) / 2, (sy0 + sy1) / 2, t, crumb_t, n=30, spread=600, r=20, seed=7, up=0)
    return (sx0 + sx1) / 2, (sy0 + sy1) / 2


class L7(L_):
    sets = [(0.0, S_l60)]

    @property
    def punches(self):
        return ['ads', 'crumbliest,', 'flakiest']

    def shots(self):
        cx, cy, w = TV7
        return [(0.0, 1.05, 1.12, 648, 1250),
                (self.T('ads', d=0.05), 1.7, 1.8, cx - 40, cy + 60),
                (self.T('crumbliest,', d=0.05), 2.2, 2.4, cx - 40, cy + 20),
                (self.T('flakiest', d=0.05), 1.3, 1.38, 520, 1200)]

    def events(self):
        return self.cuts() + [(0.05, 'chime', 0.22), (self.T('ads') + 0.05, 'tape', 0.25), (self.T('crumbliest,') + 0.05, 'crack', 0.35),
                              (self.T('flakiest') + 0.05, 'rustle', 0.35)]

    def dyn(self, img, t):
        k = self.k(t)
        cx, cy, w = TV7
        if k in (1, 2):
            tv_with_ad(img, cx, cy, w, t, crumb_t=self.T('crumbliest,', d=0.0) if k == 2 else None)
            return
        # family on the sofa watching
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([20, 1340, 780, 1720], 60, fill=(110, 150, 90))
        tv_with_ad(img, cx, cy, w, t)
        shocked = k == 3
        t_f = self.T('flakiest', d=0.05)
        P(img, DAD60, 170, 1850, t, 'shocked' if shocked else 'happy', arm_l=30, arm_r=150 if shocked else 30, scale=0.85, look_dir=1)
        P(img, MOM60, 400, 1850, t, 'happy', talk=talk_frame(t) and shocked, arm_l=30, arm_r=120 if shocked else 40, scale=0.85, look_dir=1,
          phase=0.8)
        P(img, KID60, 620, 1840, t, 'happy' if shocked else 'shocked', arm_l=150, arm_r=150 if shocked else 40, scale=0.8, look_dir=1,
          phase=1.6)
        d.rounded_rectangle([0, 1600, 800, 1800], 50, fill=(126, 168, 104))
        if shocked:
            crumbs_rain(img, 0, 900, 900, 2000, t, n=26, seed=11, r=14, speed=700)
            crumb_pile(img, 400, 1780, 400, seed=6, n=30)
            burst_stars(img, 620, 1100, t, t_f + 0.05, 7, 260)


# ================================================================ 8
# Here's the twist: in the UK, they stick Flakes in ice cream cones called 99s... and nobody's sure why.
VEN8 = (420, 1760, 0.72)    # vendor inside the van window: x, floor, scale
VAN8 = (600, 1300, 1100)


def van_scene(img, t, vendor_expr='happy', arm_r=40, arm_l=30, talk=False):
    vx, vy, vw = VAN8
    sp = ice_van(vw)
    # van body with the window cut showing the vendor: draw van then re-draw vendor's upper body through the window
    put(img, sp, vx, vy)
    win = (vx - sp.width / 2 + 40, vy - sp.height / 2 + 70 + vw * 0.62 * 0.12, vx - sp.width / 2 + 20 + vw * 0.66,
           vy - sp.height / 2 + 70 + vw * 0.62 * 0.52)
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    an = P(lay, VENDOR, VEN8[0], VEN8[1], t, vendor_expr, talk=talk, arm_l=arm_l, arm_r=arm_r, scale=VEN8[2], shadow=False)
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([win[0] + 6, win[1] + 6, win[2] - 6, win[3] - 4], 14, fill=255)
    cut = Image.new('RGBA', img.size, (0, 0, 0, 0))
    cut.paste(lay, (0, 0), m)
    img.alpha_composite(cut)
    # counter ledge in front of the vendor
    d = ImageDraw.Draw(img)
    d.rectangle([win[0] - 10, win[3] - 6, win[2] + 10, win[3] + 22], fill=(240, 130, 170), outline=(200, 90, 130), width=4)
    return an, win


class L8(L_):
    sets = [(0.0, S_sea)]

    def cam(self, t):
        z, fx, fy, rot = L_.cam(self, t)
        e = 1 - ease_out(u_(t, 0.0, 0.45))
        return z * (1 + 0.25 * e), fx, fy, rot + 14 * e

    @property
    def punches(self):
        return ['twist:', 'UK,', 'Flakes', '99s...', "nobody's"]

    def shots(self):
        return [(0.0, 1.0, 1.08, 648, 1250),
                (self.T('UK,', d=0.05), 1.3, 1.4, 760, 1100),
                (self.T('stick', d=0.05), 1.7, 1.8, 600, 1220),
                (self.T('ice', d=0.05), 1.55, 1.65, 648, 1250),
                (self.T('99s...', d=0.06), 1.1, 1.2, 648, 1150),
                (self.T('99s...') + 0.65, 1.05, 1.1, 648, 1350),
                (self.T("nobody's", d=0.05),) + face(VENDOR, 420, 1760, 0.72, 1.8, 700),
                (self.T('sure', d=0.05), 1.5, 1.6, 648, 1180)]

    def events(self):
        return self.cuts() + [(0.02, 'whoosh', 0.3), (self.T('twist:') + 0.03, 'boom', 0.25), (self.T('UK,') + 0.05, 'chime', 0.28),
                              (self.T('Flakes') + 0.05, 'pop', 0.3), (self.T('99s...') + 0.05, 'bigpop', 0.35),
                              (self.T('99s...') + 0.7, 'party', 0.25), (self.T("nobody's") + 0.05, 'trombone', 0.25)]

    def people(self, img, t, react=False):
        P(img, BEACH_KID, 1000, 2300, t, 'happy', arm_l=150 if react else 30, arm_r=30, scale=0.75, phase=0.3, look_dir=-1)
        P(img, BEACH_GIRL, 1160, 2380, t, 'happy', talk=talk_frame(t) and react, arm_l=110, arm_r=20, scale=0.85, phase=1.1, look_dir=-1)

    def dyn(self, img, t):
        k = self.k(t)
        for j in range(3):
            seagull(img, (200 + 380 * j + 90 * t) % (PW + 200) - 100, 260 + 60 * j + 20 * math.sin(t * 2 + j), 1.0, t, j)
        union_flag(img, 1080, 640, 190 if k != 1 else 230, t)
        if k in (0, 1, 5):
            an, win = van_scene(img, t, 'happy', arm_r=120 if k == 5 else 40, talk=talk_frame(t))
            if k == 5:
                put(img, soft_cone(170), an['hand_r'][0] + 20, an['hand_r'][1] - 120, 1.0, 6 * math.sin(t * 5))
            self.people(img, t, react=k == 5)
            if k == 5:
                put(img, soft_cone(120), 1040, 1720 + 8 * math.sin(t * 6), 1.0, 10)
                put(img, soft_cone(130), 1290, 1700, 1.0, -8)
                confetti(img, t, self.T('99s...') + 0.65, n=40, seed=3, cx=648, cy=900, spread=700)
            if k == 1:
                twinkle(img, 300, 420, 40, t)
            return
        if k == 2:
            # close: a Flake pushed into the soft serve
            t0 = self.T('stick', d=0.05)
            u = ease_out(u_(t, t0 + 0.1, 0.35))
            d = ImageDraw.Draw(img)
            put(img, soft_cone(520, flake=False), 600, 1300)
            fx = 760 + 260 * (1 - u)
            fy = 760 - 300 * (1 - u)
            put_flake(img, fx, fy, 560, 110, 62, shadow=False)
            # vendor's hand (a simple sleeve + hand shape)
            d.ellipse([fx + 120 - 60, fy - 280 - 50, fx + 120 + 60, fy - 280 + 50], fill=(226, 170, 125))
            d.rounded_rectangle([fx + 130, fy - 330, fx + 600, fy - 230], 40, fill=(250, 250, 250))
            sparks(img, 700, 900, t, t0 + 0.4, 12, 280)
            return
        if k == 3:
            put(img, soft_cone(520), 648, 1300, 1.0, 4 * math.sin(t * 3))
            twinkle(img, 420, 820, 50, t)
            twinkle(img, 900, 1000, 40, t, 1.3)
            return
        if k == 4:
            t0 = self.T('99s...', d=0.06)
            van_scene(img, t, 'proud', arm_r=40)
            put(img, sign99(560), 648, self.py(t, 640), pop_u(t, t0 + 0.04))
            burst_stars(img, 648, self.py(t, 640), t, t0 + 0.05, 8, 330)
            return
        if k == 6:
            an, win = van_scene(img, t, 'nervous', arm_l=95 + 8 * math.sin(t * 9), arm_r=95 + 8 * math.sin(t * 9))
            P(img, GRANDPA, 1050, 2080, t, 'think', arm_l=40, arm_r=150, scale=0.9, look_dir=-1)
            put(img, soft_cone(140), 1180, 1500, 1.0, -10)
            return
        # sure why: magnifier sweeping over the 99 card
        van_scene(img, t, 'nervous', arm_l=120, arm_r=120)
        t0 = self.T('sure', d=0.05)
        put(img, sign99(520), 648, self.py(t, 640))
        mx = 400 + 400 * math.sin((t - t0) * 3)
        put(img, magnifier_sp(130), mx, self.py(t, 700))


# ================================================================ 9
# So when your Flake crumbles everywhere, that's the 1920 spill, doing it again.
class L9(L_):
    sets = [(0.0, S_bed)]

    @property
    def punches(self):
        return ['Flake', 'crumbles', 'everywhere,', 'spill,', 'again.']

    def shots(self):
        ex, ey = bar0_end()
        x, fl, s = TEEN0
        return [(0.0, 1.0, 1.06, 648, 1240),
                (self.T('Flake', d=0.05), 1.55, 1.66, ex - 40, ey + 260),
                (self.T('crumbles', d=0.05),) + face(TEEN, x, fl, s, 1.6),
                (self.T('everywhere,', d=0.05), 1.0, 1.06, 648, 1240),
                (self.T("that's", d=0.05), 1.06, 1.22, 648, 1150),
                (self.T('spill,', d=0.05),) + face(TEEN, x, fl, s, 1.5, 780),
                (self.T('again.', d=0.08), 1.06, 1.16, 640, 1260)]

    def events(self):
        return self.cuts() + [(self.T('Flake') + 0.05, 'crack', 0.3), (self.T('crumbles') + 0.04, 'rustle', 0.35),
                              (self.T("that's") + 0.02, 'riser', 0.22), (self.T('spill,') + 0.05, 'pop', 0.25)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            scene0_room(self, img, t, ring_t=None, expr='happy', arm=60, talk=talk_frame(t))
        elif k == 1:
            scene0_room(self, img, t, ring_t=None, burst_t=self.T('Flake', d=0.0), expr='happy', arm=60)
        elif k == 2:
            scene0_room(self, img, t, ring_t=None, expr='shocked', arm=150)
            x, fl, s = TEEN0
            hx, hy = head_of(TEEN, x, fl, s)
            crumbs_rain(img, hx - 260, hx + 260, hy - 500, hy + 300, t, n=20, seed=9, r=16, speed=900)
        elif k == 3:
            scene0_room(self, img, t, ring_t=None, expr='shocked', arm=160, pile=1.0)
            crumbs_rain(img, 0, PW, 300, PH, t, n=50, seed=12, r=15, speed=1000)
        elif k == 4:
            # payoff: an old 1920 'photo' of the spill pops up above her crumbling Flake
            t0 = self.T("that's", d=0.05)
            scene0_room(self, img, t, ring_t=None, expr='shocked', arm=150, rain=True)
            mem = S_fint_bare().copy()
            d = ImageDraw.Draw(mem)
            steel_table(mem, 1460)
            put(mem, mold_tray(900, 1.0, 0.55), 640, 700)
            thin_streams(mem, [340, 460, 580, 700, 820], 820, 1300, t, w=14)
            drips(mem, [340, 460, 580, 700, 820], 820, 1300, t)
            ribbon_fold(mem, 640, 1420, 640, 0.5 + 0.45 * u_(t, t0, 1.2), t, thick=34, folds=7)
            mem = mem.crop((80, 420, 1216, 1560))
            sepia(mem, 0.45)
            from PIL import ImageEnhance
            mem = ImageEnhance.Brightness(mem).enhance(1.25)
            ph = Image.new('RGBA', (mem.width + 80, mem.height + 170), (250, 246, 236, 255))
            ph.paste(mem.convert('RGBA'), (40, 40))
            ph = ph.resize((int(ph.width * 0.74), int(ph.height * 0.74)))
            u = pop_u(t, t0 + 0.02, 0.3)
            put(img, ph, 600, 820, max(0.05, u), -4 + 2 * math.sin(t * 2))
            crumbs_rain(img, 300, 900, 1200, PH, t, n=20, seed=21, r=22, speed=900)
        elif k == 5:
            scene0_room(self, img, t, ring_t=None, expr='happy', arm=60, talk=talk_frame(t))
        else:
            # back to the opening framing so the loop is seamless
            scene0_room(self, img, t, ring_t=self.T('again.', d=0.02), burst_t=self.T('again.', d=0.0), expr='shocked')


SCENES = [L0, L1, L2, L3, L4, L5, L6, L7, L8, L9]


def drips(img, xs, y0, y1, t):
    """glossy blobs sliding down each stream so the streams read as falling liquid."""
    d = ImageDraw.Draw(img)
    for i, x in enumerate(xs):
        for j in range(3):
            ph = (t * 1.3 + j / 3 + i * 0.21) % 1
            y = y0 + (y1 - y0) * ph
            xx = x + 10 * math.sin(t * 7 + ph * 9 + i * 1.7) * ph
            d.ellipse([xx - 11, y - 16, xx + 11, y + 10], fill=MILK, outline=MILK_D, width=3)
            d.ellipse([xx - 5, y - 10, xx + 1, y - 3], fill=MILK_L)

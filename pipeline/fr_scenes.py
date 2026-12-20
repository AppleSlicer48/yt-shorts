"""Fritos Started With a $100 Deal - scenes (10 sentences, fast pacing: 3-6 shots per sentence)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX
from scenes import Sc, put, floor_shadow, xmark, sparks, ering, arrow, sweat, wx
from dh_scenes import D, pop_u, head_of
from dh_assets import P, u_, soft_light, thought_bubble, number_chip, burst_stars, check_d, star_d, GOLD, REDC
from kk_assets import confetti, pop_text, Ov
from fr_assets import *
from fr_assets import _ssi, _dn
from cartoon import talk_frame


class F_(D):
    """base: shot index helper + first set plate"""
    def k(self, t):
        sh = self.shots()
        k = 0
        for i, s in enumerate(sh):
            if t >= s[0]:
                k = i
        return k

    def plate(self):
        return self.sets[0][1]().copy()

    def cuts(self, kinds=('whoosh', 'swipe'), g=0.26):
        return [(s[0] - 0.02, kinds[i % len(kinds)], g) for i, s in enumerate(self.shots()[1:])]


def face(look, x, floor, scale, z, dy=70):
    hx, hy = head_of(look, x, floor, scale)
    return (z, z * 1.05, hx, hy + dy)


# ---------------------------------------------------------------- set plates (with static furniture)
def S_living():
    def mk():
        im = living_plate().copy()
        coffee_table(im, 1900)
        # snack bowls + soda cans on the table
        d = ImageDraw.Draw(im)
        for x, c in ((1000, (220, 60, 60)), (1100, (60, 140, 220))):
            d.rounded_rectangle([x - 34, 1790, x + 34, 1905], 14, fill=c, outline=dk(c, 0.6), width=4)
            d.rectangle([x - 34, 1800, x + 34, 1812], fill=(200, 200, 210))
        return im
    return cache('S_living', mk)


def S_corp():
    return corp_plate()


def S_fountain():
    def mk():
        im = fountain_plate().copy()
        fountain_counter(im, 1500)
        put(im, sundae(170), 260, 1420)
        put(im, sundae(150), 1150, 1430)
        put(im, cash_register(230), 980, 1390)
        return im
    return cache('S_fountain', mk)


def S_street():
    return street32_plate()


def S_cook():
    def mk():
        im = cook_plate().copy()
        work_table(im, 1640)
        return im
    return cache('S_cook', mk)


def S_deal():
    def mk():
        im = deal_plate().copy()
        d = ImageDraw.Draw(im)
        # coffee mug (top view), pencil, a bowl of chips, scattered corn kernels
        d.ellipse([980, 330, 1200, 550], fill=(250, 250, 246), outline=(190, 190, 196), width=8)
        d.ellipse([1010, 360, 1170, 520], fill=(110, 66, 40))
        d.rounded_rectangle([1180, 420, 1260, 460], 18, fill=(250, 250, 246), outline=(190, 190, 196), width=6)
        d.line([(120, 1900), (520, 2050)], fill=(250, 200, 60), width=26)
        d.polygon([(520, 2050), (570, 2068), (512, 2072)], fill=(235, 200, 160))
        d.ellipse([60, 260, 420, 560], fill=(200, 80, 60), outline=(150, 50, 40), width=8)
        d.ellipse([90, 285, 390, 535], fill=(230, 110, 80))
        rng = np.random.default_rng(3)
        for j in range(14):
            put(im, corn_chip(90, j % 6), 130 + rng.uniform(0, 200), 320 + rng.uniform(0, 180), 1.0, rng.uniform(0, 360))
        for j in range(18):
            x, y = rng.uniform(60, 1240), rng.uniform(1750, 2250)
            d.ellipse([x - 12, y - 9, x + 12, y + 9], fill=(250, 210, 80), outline=(200, 150, 40))
        floor_shadow(im, 1090, 560, 160, 0.3)
        return im
    return cache('S_deal2', mk)


def S_pawn():
    def mk():
        im = pawn_plate().copy()
        bars(im, 640, PW + 20, 1080, 1560)
        pawn_counter(im, 1560)
        return im
    return cache('S_pawn', mk)


def S_kitchen():
    def mk():
        im = kitchen32_plate().copy()
        return im
    return cache('S_kitchen32', mk)


def S_kitchen_table():
    def mk():
        im = kitchen32_plate().copy()
        work_table(im, 1700, cloth=False)
        return im
    return cache('S_kitchen32t', mk)


def S_factory():
    return factory_plate()


def S_lab():
    return lab_plate()


def S_hq():
    return hq_plate()


def lightbulb(img, cx, cy, r, t, t0):
    if t < t0:
        return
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


def flying_chips(img, cx, cy, t, t0, n=10, spread=520, size=110, seed=2, cheese=False):
    if t < t0:
        return
    u = t - t0
    rng = np.random.default_rng(seed)
    for k in range(n):
        a = rng.uniform(-math.pi * 0.92, -math.pi * 0.08)
        v = rng.uniform(0.55, 1.0) * spread * 2.0
        x = cx + math.cos(a) * v * u
        y = cy + math.sin(a) * v * u + 1300 * u * u
        if y > PH + 100:
            continue
        sp = cheese_puff(size, k % 5) if cheese else corn_chip(size, k % 6)
        put(img, sp, x, y, 1.0, (u * 400 + k * 40) % 360)


# ================================================================ 0
# Wait, did Fritos really start with a $100 deal?
BAG0 = (450, 1370, 720)          # cx, cy, w
TAG0 = (300, 1320)
TEEN0 = (1010, 1765, 1.0)        # x, floor, scale


def scene0_room(sc, img, t, ring_t=0.05, arrow_t=0.15, expr='shocked', talk=False, spill_t=None, arm=None, wob=True):
    bx, by, bw = BAG0
    rot = 2.5 * math.sin(t * 3.2) if wob else 0
    floor_shadow(img, bx, 1900, bw * 0.55, 0.35)
    if spill_t is not None:
        flying_chips(img, bx, by - bw * 0.62, t, spill_t, n=12, spread=520, size=120)
    put(img, chip_bag(bw, open_top=True), bx, by + 6 * math.sin(t * 4), 1.0, rot)
    # string + tag
    tx, ty = TAG0
    sw = 6 * math.sin(t * 3.5)
    d = ImageDraw.Draw(img)
    d.line([(bx - bw * 0.42, by - bw * 0.2), (tx - 110 + sw, ty - 20)], fill=(250, 250, 240), width=8)
    put(img, price_tag(360), tx + sw, ty, 1.0, -10 + sw)
    if ring_t is not None:
        ering(img, tx + 10 + sw, ty, 260, 170, t, ring_t, col=REDC, width=20)
    x, fl, s = TEEN0
    an = P(img, TEEN, x, fl, t, expr, talk=talk, arm_l=arm if arm is not None else 118 + 8 * math.sin(t * 8), arm_r=25, scale=s,
           look_dir=-1)
    if arrow_t is not None:
        hx, hy = an['hand_l']
        arrow(img, hx - 10, hy - 10, tx + 170, ty + 10, t, arrow_t, col=GOLD)
    return an


class F0(F_):
    punch = 0.0
    sets = [(0.0, S_living)]

    @property
    def punches(self):
        return ['Fritos', 'really', '$100']

    def shots(self):
        x, fl, s = TEEN0
        return [(0.0, 1.06, 1.2, 648, 1213),
                (0.38, 1.38, 1.44, 470, 1300),
                (self.T('Fritos', d=0.06), 1.55, 1.65, 480, 1240),
                (self.T('really', d=0.05),) + face(TEEN, x, fl, s, 1.75, 150),
                (self.T('$100', d=0.07), 1.5, 1.6, 440, 1390)]

    def events(self):
        return [(0.0, 'thud', 0.45), (0.04, 'bigpop', 0.32), (0.16, 'whoosh', 0.22)] + self.cuts() + \
               [(self.T('Fritos') + 0.05, 'pop', 0.3), (self.T('really') + 0.05, 'bloop', 0.3), (self.T('$100') + 0.05, 'cash', 0.45)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            scene0_room(self, img, t, ring_t=-0.5, arrow_t=-0.5, spill_t=-0.18)
        elif k == 1:
            scene0_room(self, img, t, ring_t=-0.5, arrow_t=None, spill_t=0.2)
            twinkle(img, TAG0[0] + 150, TAG0[1] - 70, 40, t)
        elif k == 2:
            scene0_room(self, img, t, ring_t=None, arrow_t=None, spill_t=self.T('Fritos', d=0.04), expr='happy', arm=60)
            sparks(img, BAG0[0], BAG0[1] - 500, t, self.T('Fritos'), 14, 360)
        elif k == 3:
            scene0_room(self, img, t, ring_t=None, arrow_t=None, expr='shocked', arm=150 + 10 * math.sin(t * 10), wob=False)
            x, fl, s = TEEN0
            hx, hy = head_of(TEEN, x, fl, s)
            sweat(img, hx + 150, hy - 120, t, self.T('really'), 2)
            flying_chips(img, hx - 200, hy + 150, t, self.T('really', d=0.02), 9, 520, 120, seed=5)
        else:
            t0 = self.T('$100', d=0.07)
            scene0_room(self, img, t, ring_t=t0 + 0.02, arrow_t=None, expr='shocked', arm=120)
            u = u_(t, t0, 0.3)
            tx, ty = TAG0
            put(img, bill_100(300), tx + 800 - 420 * ease_out(u), ty + 160 - 120 * ease_out(u), 1.0, -30 + 40 * ease_out(u) + 4 * math.sin(t * 6))
            twinkle(img, tx + 120, ty - 60, 40, t)
            twinkle(img, tx - 110, ty + 80, 30, t, 1.5)


# ================================================================ 1
# You'd think a giant snack company invented them.
BOSS = (640, 1780, 0.95)


def mini_factory(img, cx, cy, s, t):
    d = ImageDraw.Draw(img)
    d.rectangle([cx - 200 * s, cy - 40 * s, cx + 200 * s, cy + 110 * s], fill=(150, 156, 170), outline=(90, 96, 110), width=5)
    for k in range(3):
        x = cx - 140 * s + k * 120 * s
        d.rectangle([x - 22 * s, cy - 170 * s, x + 22 * s, cy - 40 * s], fill=(120, 126, 140))
        for j in range(3):
            ph = (t * 0.8 + j / 3 + k * 0.2) % 1
            r = (18 + 30 * ph) * s
            d.ellipse([x - r + 20 * ph * s, cy - 190 * s - ph * 120 * s - r, x + r + 20 * ph * s, cy - 190 * s - ph * 120 * s + r],
                      fill=(225, 228, 235))
    for k in range(4):
        d.rectangle([cx - 170 * s + k * 90 * s, cy, cx - 120 * s + k * 90 * s, cy + 50 * s], fill=(250, 220, 120))
    put(img, chip_bag(int(110 * s)), cx + 150 * s, cy - 110 * s, 1.0, 10 * math.sin(t * 4))


class F1(F_):
    punch = 0.0
    sets = [(0.0, S_living)]

    @property
    def punches(self):
        return ['giant', 'company', 'invented']

    def shots(self):
        return [(0.0, 1.3, 1.36, 820, 1150),
                (self.T('giant', d=0.05), 1.0, 1.06, 648, 1150),
                (self.T('company', d=0.05), 1.5, 1.58, 640, 1180),
                (self.T('invented', d=0.06), 1.75, 1.82, 990, 1040)]

    def events(self):
        return self.cuts() + [(0.05, 'bloop', 0.3), (self.T('giant'), 'boom', 0.25), (self.T('company') + 0.05, 'pop', 0.3),
                              (self.T('invented') + 0.08, 'ding', 0.35)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            # teen on the couch thinking, thought bubble with a smoking mega-factory
            P(img, TEEN, 980, 1800, t, 'think', talk=talk_frame(t), arm_l=150, arm_r=30 + 8 * math.sin(t * 6), scale=1.05, look_dir=-1)
            put(img, chip_bag(300), 700, 1760, 1.0, -8)
            u = thought_bubble(img, 600, 900, 760, 600, t, 0.0, tail=(900, 1180))
            if u > 0.4:
                mini_factory(img, 600, 930, min(1.0, u) * 1.15, t)
            return
        img.paste(S_corp())
        if k in (1, 2):
            for j, (look, x, ph) in enumerate(((SUIT2, 230, 0.4), (SUIT3, 1070, 1.1))):
                P(img, look, x, 1800, t, 'happy', talk=False, arm_l=60 + 50 * abs(math.sin(t * 8 + ph)), arm_r=60 + 50 * abs(math.sin(t * 8 + ph)),
                  scale=0.85, phase=ph)
            x, fl, s = BOSS
            an = P(img, SUIT1, x, fl, t, 'proud', talk=talk_frame(t), arm_l=20, arm_r=165, scale=s)
            hx, hy = an['hand_r']
            put(img, chip_bag(260), hx, hy - 150, 1.0, 8 * math.sin(t * 5))
            if k == 2:
                sparks(img, hx, hy - 260, t, self.T('company'), 12, 300)
            d = ImageDraw.Draw(img)
            d.rectangle([-60, 1700, PW + 60, 1770], fill=(110, 80, 60))
            d.rectangle([-60, 1770, PW + 60, 1900], fill=(60, 44, 36))
        else:
            sci = dict(PRESETS['scientist'])
            an = P(img, sci, 760, 1800, t, 'proud', talk=talk_frame(t), arm_l=30, arm_r=150, scale=0.95)
            hx, hy = an['hand_r']
            put(img, corn_chip(240, 1), hx + 40, hy - 60, 1.0, -20 + 8 * math.sin(t * 6))
            lightbulb(img, 700, 700, 90, t, self.T('invented', d=0.02))
            d = ImageDraw.Draw(img)
            d.rectangle([-60, 1700, PW + 60, 1770], fill=(110, 80, 60))
            d.rectangle([-60, 1770, PW + 60, 1900], fill=(60, 44, 36))


# ================================================================ 2
# Nope. In 1932, Elmer Doolin ran a little ice cream shop in San Antonio.
ELM2 = (640, 1500, 1.0)   # behind the counter: floor hidden by counter (counter top at 1500)


def fountain_people(img, t, elmer_expr='happy', talk=False, arm_r=None):
    # customers on stools (seen from behind the counter side: they sit in front)
    x, fl, s = ELM2
    an = P(img, ELMER, x, 1500 + 520, t, elmer_expr, talk=talk, arm_l=30 + 10 * math.sin(t * 5),
           arm_r=arm_r if arm_r is not None else 40, scale=1.0, shadow=False)
    return an


class F2(F_):
    punch = 0.0
    sets = [(0.0, S_corp)]

    @property
    def punches(self):
        return ['Nope.', '1932,', 'Elmer', 'ice', 'San']

    def shots(self):
        return [(0.0, 1.06, 1.0, 648, 1150),
                (self.T('In', d=0.03), 1.05, 1.12, 648, 1250),
                (1.3, 1.0, 1.06, 648, 1200),
                (self.T('Elmer', d=0.06), 1.7, 1.78, 640, 1150),
                (self.T('ice', d=0.06), 1.9, 2.0, 600, 1300),
                (self.T('San', d=0.06), 1.12, 1.18, 648, 1260)]

    def events(self):
        return self.cuts() + [(0.0, 'scratch', 0.4), (0.05, 'buzzer', 0.22), (self.T('1932,') + 0.05, 'bigpop', 0.32),
                              (0.9, 'wind', 0.2), (self.T('Elmer') + 0.05, 'pop', 0.3), (self.T('ice') + 0.1, 'bloop', 0.3),
                              (self.T('San') + 0.05, 'chime', 0.3)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            # boardroom freezes: big red X + NOPE
            for look, x, ph in ((SUIT2, 230, 0.4), (SUIT3, 1070, 1.1)):
                P(img, look, x, 1800, t, 'shocked', arm_l=150, arm_r=150, scale=0.85, phase=ph)
            an = P(img, SUIT1, 640, 1780, t, 'shocked', arm_l=20, arm_r=120, scale=0.95)
            d = ImageDraw.Draw(img)
            d.rectangle([-60, 1700, PW + 60, 1770], fill=(110, 80, 60))
            d.rectangle([-60, 1770, PW + 60, 1900], fill=(60, 44, 36))
            xmark(img, 648, 1050, t, 0.02, 330)
            pop_text(img, 'NOPE!', 648, 760, t, 0.06, 190, fill=(255, 255, 255), stroke=14, stroke_fill=(200, 30, 40))
        elif k == 1:
            img.paste(S_street())
            t1 = self.T('In', d=0.03)
            # vintage car drives past + two pedestrians
            calendar32(img, 290, 900, t, t1 + 0.15)
            P(img, ELMER_SHIRT, 620 + 80 * (t - t1), 1800, t, 'happy', arm_l=15 + 15 * math.sin(t * 6), arm_r=15 - 15 * math.sin(t * 6), scale=0.9,
              look_dir=1)
            put_vcar(img, 900, -500 + 1500 * (t - t1), 2120, (60, 90, 70), wheel_rot=t * 12, bounce=4 * math.sin(t * 20))
            sparks(img, 300, 900, t, self.T('1932,'), 14, 360)
        elif k == 2:
            img.paste(S_fountain())
            ceiling_fan(img, 648, 200, 260, t)
            fountain_people(img, t, 'happy', False, arm_r=60 + 20 * math.sin(t * 6))
            for look, x, ph in ((KID, 300, 0.2), (MOM, 1000, 1.3)):
                P(img, look, x, 2160, t, 'happy', arm_l=110 + 10 * math.sin(t * 7 + ph), arm_r=20, scale=0.85, phase=ph)
            put(img, ice_scoop_cone(90), 385, 1760 + 6 * math.sin(t * 7), 1.0, 10)
        elif k == 3:
            img.paste(S_fountain())
            ceiling_fan(img, 648, 200, 260, t)
            an = fountain_people(img, t, 'happy', talk_frame(t), arm_r=120 + 10 * math.sin(t * 6))
            put(img, ice_scoop_cone(110), an['hand_r'][0] + 20, an['hand_r'][1] - 90, 1.0, 8 * math.sin(t * 6))
            twinkle(img, 900, 980, 36, t)
        elif k == 4:
            img.paste(S_fountain())
            an = fountain_people(img, t, 'proud', False, arm_r=95)
            hx, hy = an['hand_r']
            put(img, sundae(260), 420, 1330 + 4 * math.sin(t * 5))
            put(img, ice_scoop_cone(150), hx + 30, hy - 120, 1.0, -8 + 6 * math.sin(t * 6))
            twinkle(img, 360, 1150, 40, t)
            twinkle(img, 480, 1220, 30, t, 2)
        else:
            img.paste(S_street())
            # Elmer waves from the doorway, sun shines, sign chip
            an = P(img, ELMER, 380, 1780, t, 'happy', talk=talk_frame(t), arm_l=20, arm_r=150 + 20 * math.sin(t * 10), scale=0.95)
            put_vcar(img, 900, 1500 - 900 * (t - self.T('San', d=0.06)), 2150, (150, 40, 40), wheel_rot=-t * 12, bounce=4 * math.sin(t * 20))
            put(img, number_chip('TEXAS', 80), 760, self.py(t, 560), pop_u(t, self.T('San') + 0.05))


# ================================================================ 3
# He found a Mexican cook selling his corn chip business to move back home.
COOK3 = (900, 1950, 1.0)
POT3 = (760, 1600)


class F3(F_):
    punch = 0.0
    sets = [(0.0, S_cook)]

    @property
    def punches(self):
        return ['found', 'cook', 'corn', 'business', 'move']

    def shots(self):
        x, fl, s = COOK3
        return [(0.0, 1.3, 1.36, 648, 1300),
                (self.T('cook', d=0.05),) + face(COOK, x, fl, s, 1.9, 160),
                (self.T('corn', d=0.05), 1.8, 1.88, 780, 1450),
                (self.T('business', d=0.06), 1.2, 1.26, 640, 1180),
                (self.T('move', d=0.05), 1.25, 1.3, 640, 1150)]

    def events(self):
        return self.cuts() + [(0.0, 'sizzle', 0.25), (0.25, 'squeak', 0.2), (self.T('cook') + 0.05, 'pop', 0.3),
                              (self.T('corn'), 'sizzle', 0.35), (self.T('business') + 0.02, 'thud', 0.4),
                              (self.T('move') + 0.05, 'whoosh', 0.25), (self.T('back') + 0.05, 'pop', 0.3)]

    def pot(self, img, t, chips=8):
        sp = fry_pot(440, chips, t)
        put(img, sp, POT3[0], POT3[1] - 90)
        sizzle(img, POT3[0], POT3[1] - 200, 180, t)

    def dyn(self, img, t):
        k = self.k(t)
        x, fl, s = COOK3
        if k == 0:
            # Elmer walks in from the left, cook frying at the table
            ex = 120 + 360 * ease_out(u_(t, 0.0, 0.7))
            P(img, ELMER_SUIT, ex, 1960, t, 'happy' if t < 0.6 else 'shocked', arm_l=15 + 25 * math.sin(t * 9), arm_r=15 - 25 * math.sin(t * 9),
              scale=1.0, look_dir=1, bob=2.0)
            P(img, COOK, x, fl, t, 'happy', talk=False, arm_l=110 + 12 * math.sin(t * 8), arm_r=30, scale=s, look_dir=-1)
            work_table(img, 1640)
            self.pot(img, t)
            put(img, salt_shaker(90), 1150, 1580)
        elif k == 1:
            an = P(img, COOK, x, fl, t, 'proud', talk=False, arm_l=150, arm_r=150, scale=s, look_dir=-1)
            work_table(img, 1640)
            self.pot(img, t, 10)
            hx, hy = an['hand_l']
            put(img, corn_chip(150, 3), hx - 20, hy - 60, 1.0, 20 * math.sin(t * 5))
            hx, hy = an['hand_r']
            put(img, corn_chip(150, 4), hx + 20, hy - 60, 1.0, -20 * math.sin(t * 5))
        elif k == 2:
            P(img, COOK, x, fl, t, 'happy', arm_l=120, arm_r=30, scale=s, look_dir=-1)
            work_table(img, 1640)
            self.pot(img, t, 12)
            # a slotted spoon lifting chips
            u = u_(t, self.T('corn', d=0.05), 0.6)
            d = ImageDraw.Draw(img)
            sx, sy = 640 + 80 * u, 1480 - 120 * u
            d.line([(sx, sy), (sx - 260, sy - 260)], fill=(120, 126, 140), width=16)
            d.ellipse([sx - 70, sy - 30, sx + 70, sy + 30], fill=(170, 176, 190), outline=(110, 116, 130), width=5)
            for j in range(3):
                put(img, corn_chip(90, j), sx - 40 + j * 40, sy - 20, 1.0, j * 20)
            sparks(img, sx, sy - 40, t, self.T('chip'), 12, 260)
        elif k == 3:
            t0 = self.T('business', d=0.06)
            P(img, ELMER_SUIT, 420, 1960, t, 'shocked', arm_l=150, arm_r=20, scale=1.0, look_dir=1)
            P(img, COOK, x, fl, t, 'smile', talk=talk_frame(t), arm_l=100, arm_r=20, scale=s, look_dir=-1)
            work_table(img, 1640)
            # sign swings down
            u = u_(t, t0, 0.25)
            sw = 10 * math.sin((t - t0) * 9) * math.exp(-(t - t0) * 2.5)
            put(img, sale_sign(520), 640, -300 + 1000 * ease_out(u), 1.0, sw)
            self.pot(img, t, 6)
        else:
            t0 = self.T('move', d=0.05)
            an = P(img, COOK, 860, fl, t, 'smile', talk=talk_frame(t), arm_l=60, arm_r=20, scale=s, look_dir=-1)
            work_table(img, 1640)
            # suitcase on the table, sombrero-free: a folded blanket goes in
            put(img, suitcase(420), 460, 1520 + 4 * math.sin(t * 6))
            u = thought_bubble(img, 760, 720, 720, 520, t, t0 + 0.05, tail=(860, 1120))
            if u > 0.4:
                sc_ = min(1.0, u)
                d = ImageDraw.Draw(img)
                # little home: adobe house under the sun with a heart
                d.rectangle([600, 740, 820, 860], fill=(230, 190, 140))
                d.polygon([(580, 745), (710, 650), (840, 745)], fill=(190, 80, 60))
                d.rectangle([690, 790, 730, 860], fill=(120, 80, 50))
                d.ellipse([860, 640, 930, 710], fill=(255, 220, 90))
                d.line([(560, 860), (960, 860)], fill=(140, 170, 80), width=10)
                star_d(d, 900, 800, 30, (240, 80, 110))
                put(img, number_chip('MEXICO', 54), 760, 560, pop_u(t, self.T('back')))


# ================================================================ 4
# For $100, Elmer got the recipe, the customers, and a tweaked potato ricer.
ELM4 = (360, 1960, 1.0)
COOK4 = (940, 1960, 1.0)


class F4(F_):
    punch = 0.0
    sets = [(0.0, S_deal)]

    @property
    def punches(self):
        return ['$100,', 'Elmer', 'recipe,', 'customers,', 'tweaked', 'ricer.']

    def shots(self):
        return [(0.0, 1.15, 1.22, 648, 1150),
                (self.T('Elmer', d=0.05), 1.2, 1.26, 648, 1180),
                (self.T('recipe,', d=0.05), 1.55, 1.62, 648, 1100),
                (self.T('customers,', d=0.05), 1.5, 1.56, 648, 1120),
                (self.T('tweaked', d=0.05), 1.35, 1.42, 620, 1180),
                (self.T('ricer.', d=0.06), 1.25, 1.3, 648, 1150)]

    def events(self):
        return self.cuts() + [(0.0, 'whoosh', 0.25), (self.T('$100,') + 0.1, 'cash', 0.45), (self.T('Elmer') + 0.1, 'thud', 0.3),
                              (self.T('recipe,'), 'pop', 0.32), (self.T('customers,'), 'rustle', 0.3)] + \
               [(self.T('customers,') + 0.1 + j * 0.1, 'tick', 0.2) for j in range(5)] + \
               [(self.T('tweaked') + 0.1, 'squeak', 0.3), (self.T('potato') + 0.05, 'splat', 0.2), (self.T('ricer.') - 0.2, 'chime', 0.3)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            t0 = self.T('$100,', d=0.08)
            # stack: bill slaps down on the table, spins to rest
            u = u_(t, t0, 0.3)
            put(img, bill_100(760), 648 - 450 * (1 - ease_out(u)), 1150, 1.0 + 0.5 * (1 - ease_out(u)), -25 * (1 - ease_out(u)) + 3 * math.sin(t * 3))
            burst_stars(img, 648, 1150, t, t0 + 0.28, 10, 420)
            twinkle(img, 860, 1060, 50, t)
            twinkle(img, 420, 1240, 36, t, 1.7)
        elif k == 1:
            img.paste(S_cook())
            t0 = self.T('Elmer', d=0.05)
            u = ease_out(u_(t, t0, 0.3))
            a1 = P(img, ELMER_SUIT, ELM4[0] + 60 * u, ELM4[1], t, 'happy', talk=talk_frame(t), arm_l=20, arm_r=70 + 20 * u, scale=1.0, look_dir=1)
            a2 = P(img, COOK, COOK4[0] - 60 * u, COOK4[1], t, 'happy', arm_l=70 + 20 * u, arm_r=20, scale=1.0, look_dir=-1)
            hx = (a1['hand_r'][0] + a2['hand_l'][0]) / 2
            hy = (a1['hand_r'][1] + a2['hand_l'][1]) / 2 + 8 * math.sin(t * 16)
            d = ImageDraw.Draw(img)
            d.ellipse([hx - 50, hy - 40, hx + 50, hy + 40], fill=(226, 190, 150), outline=(150, 110, 80), width=5)
            burst_stars(img, hx, hy, t, t0 + 0.25, 8, 220)
            put(img, bill_100(240), a2['hand_r'][0] + 20, a2['hand_r'][1] - 30, 1.0, 20)
            work_table(img, 1640)
        elif k == 2:
            t0 = self.T('recipe,', d=0.05)
            put(img, bill_100(300), 1060, 1500, 1.0, 12)
            put(img, recipe_card(640, u_(t, t0 + 0.1, 0.5)), 648, 1100, pop_u(t, t0), -3 + 2 * math.sin(t * 3))
            check_d(ImageDraw.Draw(img), 960, 880, 70)
        elif k == 3:
            t0 = self.T('customers,', d=0.05)
            put(img, recipe_card(380), 1060, 1550, 1.0, 10)
            n = int(clamp01((t - t0 - 0.1) / 0.55) * 7)
            put(img, customer_list(520, 7, n), 640, 1100 + 400 * (1 - ease_out(u_(t, t0, 0.3))), 1.0, -4)
        elif k == 4:
            t0 = self.T('tweaked', d=0.05)
            sq = 0.5 - 0.5 * math.cos(clamp01((t - t0) / 0.9) * math.pi * 2)
            put(img, customer_list(260), 1080, 1680, 1.0, 12)
            put(img, potato_ricer(760, sq), 640, 1050)
            # dough strips pushing out of the cup bottom
            L = 40 + 240 * clamp01((t - t0) / 0.9)
            for j in range(3):
                put(img, dough_strip(L, 30), 378 + j * 44, 1250 + L / 2)
            ering(img, 420, 1140, 230, 200, t, t0 + 0.15, col=GOLD, width=16)
        else:
            img.paste(S_cook())
            t0 = self.T('ricer.', d=0.06)
            an = P(img, ELMER_SUIT, 640, 1960, t, 'proud', talk=False, arm_l=165, arm_r=150, scale=1.0)
            hx, hy = an['hand_l']
            put(img, potato_ricer(420, 0.0), hx + 120, hy - 230, 1.0, 4 * math.sin(t * 6))
            burst_stars(img, 640, 700, t, t0 + 0.05, 10, 380)
            work_table(img, 1640)
            put(img, recipe_card(300), 300, 1600, 1.0, -6)
            put(img, customer_list(220), 1000, 1610, 1.0, 8)


# ================================================================ 5
# But he was short on cash, so his mom pawned her wedding ring!
MOM5 = (380, 1940, 1.0)


def pockets(img, an, t, s=1.0):
    d = ImageDraw.Draw(img)
    hx, hy = an['head']
    for sx in (-1, 1):
        x = hx + sx * 150 * s
        y = hy + 410 * s
        wob = 6 * math.sin(t * 12 + sx)
        d.polygon([(x - 50 * s, y), (x + 50 * s, y), (x + 30 * s + wob, y + 90 * s), (x - 30 * s + wob, y + 90 * s)], fill=(250, 250, 250),
                  outline=(170, 170, 180))


def moth(img, x, y, t):
    d = ImageDraw.Draw(img)
    f = abs(math.sin(t * 22))
    d.ellipse([x - 10, y - 26, x + 10, y + 26], fill=(150, 130, 110))
    for sx in (-1, 1):
        d.ellipse([x + sx * 10 - (40 if sx < 0 else 0) * 1, y - 34 * f - 10, x + sx * 10 + (40 if sx > 0 else 0), y + 20], fill=(200, 186, 160),
                  outline=(150, 130, 110), width=3)


class F5(F_):
    punch = 0.0
    sets = [(0.0, S_kitchen)]

    @property
    def punches(self):
        return ['short', 'mom', 'pawned', 'ring!']

    def shots(self):
        x, fl, s = MOM5
        return [(0.0, 1.45, 1.5, 648, 1330),
                (self.T('cash,', d=0.05), 1.4, 1.48, 640, 1200),
                (self.T('mom', d=0.05),) + face(MOM, x, fl, s, 1.9, 140),
                (self.T('pawned', d=0.05), 1.08, 1.14, 648, 1200),
                (self.T('wedding', d=0.06), 2.4, 2.55, 880, 1400)]

    def events(self):
        return self.cuts() + [(self.T('short'), 'trombone', 0.28), (self.T('cash,') + 0.05, 'rustle', 0.25),
                              (self.T('mom') + 0.05, 'pop', 0.3), (self.T('pawned') + 0.1, 'cash', 0.4), (self.T('wedding') + 0.05, 'chime', 0.4)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            an = P(img, ELMER_SHIRT, 640, 1960, t, 'nervous', talk=talk_frame(t), arm_l=35, arm_r=35, scale=1.05)
            pockets(img, an, t, 1.05)
            hx, hy = an['head']
            sweat(img, hx + 140, hy - 140, t, 0.1, 3)
            moth(img, hx - 260 + 120 * t, hy + 400 - 300 * t, t)
        elif k == 1:
            # Elmer shakes his piggy bank upside down: only a moth comes out
            t0 = self.T('cash,', d=0.05)
            an = P(img, ELMER_SHIRT, 640, 2000, t, 'sad', arm_l=150, arm_r=150, scale=1.0)
            hx = (an['hand_l'][0] + an['hand_r'][0]) / 2
            hy = (an['hand_l'][1] + an['hand_r'][1]) / 2
            shake = 26 * math.sin(t * 30)
            piggy(img, hx + shake, hy - 170, 0.9, 180 + 8 * math.sin(t * 30))
            moth(img, hx + 160 + 60 * math.sin(t * 6), hy - 60 - 300 * u_(t, t0 + 0.1, 0.9), t)
        elif k == 2:
            x, fl, s = MOM5
            an = P(img, MOM_APRON, x, fl, t, 'smile', talk=False, arm_l=20, arm_r=160, scale=s, look_dir=1)
            hx, hy = an['hand_r']
            put(img, wedding_ring(150), hx + 10, hy - 70, 1.0, 10)
            twinkle(img, hx + 30, hy - 150, 40, t)
            twinkle(img, hx - 60, hy - 60, 28, t, 1.3)
            P(img, ELMER_SHIRT, 1060, 1960, t, 'shocked', arm_l=20, arm_r=20, scale=1.0, look_dir=-1)
        elif k == 3:
            img.paste(S_pawn())
            t0 = self.T('pawned', d=0.05)
            P(img, MOM, 330, 2000, t, 'happy', talk=False, arm_l=20, arm_r=95, scale=0.95, look_dir=1)
            an = P(img, PAWNER, 960, 1960, t, 'happy', talk=talk_frame(t), arm_l=90, arm_r=20, scale=0.95, look_dir=-1)
            bars(img, 640, PW + 20, 1080, 1560)
            pawn_counter(img, 1560)
            # ring slides across, cash slides back
            u = ease_out(u_(t, t0, 0.35))
            put(img, wedding_ring(130), 560 + 220 * u, 1510)
            u2 = ease_out(u_(t, t0 + 0.25, 0.35))
            for j in range(3):
                put(img, bill_small(260, ''), 900 - 380 * u2 + j * 24, 1480 + j * 14, 1.0, -8 + j * 6)
        else:
            img.paste(S_pawn())
            t0 = self.T('wedding', d=0.06)
            pawn_counter(img, 1560)
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([700, 1440, 1060, 1560], 30, fill=(100, 30, 50))
            put(img, wedding_ring(220), 880, 1420 + 4 * math.sin(t * 5))
            ering(img, 880, 1400, 190, 190, t, self.T('ring!', d=0.05), col=GOLD, width=16)
            twinkle(img, 860, 1300, 50, t)
            twinkle(img, 990, 1400, 30, t, 2)
            soft_light(img, 880, 1400, 260, (255, 240, 180), 0.25)


# ================================================================ 6
# They fried the chips in her kitchen and sold them for a nickel a bag.
STOVE_POT = (1080, 980)


class F6(F_):
    punch = 0.0
    sets = [(0.0, S_kitchen)]

    @property
    def punches(self):
        return ['fried', 'chips', 'kitchen', 'sold', 'nickel']

    def shots(self):
        return [(0.0, 1.1, 1.16, 760, 1180),
                (self.T('chips', d=0.05), 2.0, 2.1, 1060, 980),
                (self.T('kitchen', d=0.05), 1.0, 1.05, 648, 1150),
                (self.T('sold', d=0.05), 1.2, 1.26, 648, 1180),
                (self.T('nickel', d=0.06), 1.8, 1.9, 720, 1140)]

    def events(self):
        return self.cuts() + [(0.0, 'sizzle', 0.35), (self.T('chips'), 'sizzle', 0.3), (self.T('kitchen') + 0.1, 'rustle', 0.3),
                              (self.T('sold') + 0.05, 'pop', 0.3), (self.T('nickel'), 'ding', 0.4)]

    def stove_pot(self, img, t, chips=8, w=420):
        put(img, fry_pot(w, chips, t), STOVE_POT[0], STOVE_POT[1] - w * 0.2)
        sizzle(img, STOVE_POT[0], STOVE_POT[1] - w * 0.35, w * 0.4, t)

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            an = P(img, MOM_APRON, 800, 1980, t, 'happy', talk=False, arm_l=30, arm_r=110 + 10 * math.sin(t * 7), scale=1.0, look_dir=1)
            hx, hy = an['hand_r']
            self.stove_pot(img, t, 6)
            put(img, potato_ricer(360, 0.5 + 0.5 * math.sin(t * 5)), hx + 90, hy - 40, 1.0, -30)
            for j in range(3):
                put(img, dough_strip(80 + 40 * ((t * 2 + j * 0.3) % 1), 24), STOVE_POT[0] - 40 + j * 30, STOVE_POT[1] - 140)
            P(img, ELMER_SHIRT, 430, 1980, t, 'happy', talk=talk_frame(t), arm_l=20, arm_r=60, scale=0.95, look_dir=1)
        elif k == 1:
            self.stove_pot(img, t, 14, 520)
            flying_chips(img, STOVE_POT[0], STOVE_POT[1] - 120, t, self.T('chips', d=0.0), 6, 300, 90)
        elif k == 2:
            img.paste(S_kitchen_table())
            t0 = self.T('kitchen', d=0.05)
            # bags filling up on the table, mom scooping, Elmer sealing
            P(img, MOM_APRON, 330, 2000, t, 'happy', arm_l=30, arm_r=100 + 15 * math.sin(t * 9), scale=0.95, look_dir=1)
            P(img, ELMER_SHIRT, 980, 2000, t, 'happy', talk=talk_frame(t), arm_l=100 + 15 * math.sin(t * 9 + 1), arm_r=30, scale=0.95, look_dir=-1)
            work_table(img, 1700, cloth=False)
            d = ImageDraw.Draw(img)
            d.chord([440, 1560, 840, 1760], 0, 180, fill=(230, 230, 236), outline=(160, 160, 170), width=5)
            for j in range(10):
                put(img, corn_chip(80, j), 480 + (j % 5) * 70, 1640 - (j // 5) * 30, 1.0, j * 30)
            n = 1 + int(clamp01((t - t0) / 0.5) * 4)
            for j in range(n):
                put(img, chip_bag(130, 'CORN CHIPS', vintage=True), 120 + j * 120 if j < 2 else 900 + (j - 2) * 120, 1620, pop_u(t, t0 + j * 0.12))
        elif k == 3:
            img.paste(S_street())
            t0 = self.T('sold', d=0.05)
            an = P(img, ELMER_SHIRT, 450, 1900, t, 'happy', talk=talk_frame(t), arm_l=20, arm_r=100, scale=0.95, look_dir=1)
            P(img, KID, 860, 1920, t, 'happy', arm_l=100 + 20 * math.sin(t * 8), arm_r=20, scale=0.85, look_dir=-1)
            hx, hy = an['hand_r']
            u = ease_out(u_(t, t0, 0.35))
            put(img, chip_bag(170, 'CORN CHIPS', vintage=True), hx + 40 + 150 * u, hy - 40, 1.0, 10 * math.sin(t * 6))
            # wooden crate of bags
            d = ImageDraw.Draw(img)
            d.rectangle([100, 1830, 340, 1960], fill=(170, 120, 70), outline=(110, 70, 40), width=6)
            for j in range(3):
                put(img, chip_bag(90, 'CORN CHIPS', vintage=True), 150 + j * 70, 1800)
        else:
            img.paste(S_street())
            t0 = self.T('nickel', d=0.06)
            an = P(img, ELMER_SHIRT, 450, 1900, t, 'proud', arm_l=20, arm_r=95, scale=0.95, look_dir=1)
            put(img, chip_bag(260, 'CORN CHIPS', price='5¢', vintage=True), 930, 1230, 1.0, 6)
            # coin flips in the air and lands
            u = u_(t, t0, 0.55)
            y = 1150 - 420 * math.sin(math.pi * u)
            sq = abs(math.cos(u * math.pi * 4)) if u < 1 else 1
            sp = nickel(120)
            sp = sp.resize((sp.width, max(4, int(sp.height * (0.15 + 0.85 * sq)))))
            put(img, sp, 640, y)
            if u >= 1:
                ering(img, 640, 1150, 160, 160, t, t0 + 0.55, col=GOLD, width=14)


# ================================================================ 7
# Here's the twist: Elmer barely ate salt, so he snacked on Fritos before the salt went on.
HOP7 = 900
BELT7 = 1560


class F7(F_):
    punch = 0.0
    sets = [(0.0, S_living)]

    @property
    def punches(self):
        return ['twist:', 'barely', 'salt,', 'snacked', 'before', 'salt']

    def shots(self):
        return [(0.0, 1.0, 1.06, 648, 1150),
                (self.T('Elmer', d=0.06), 1.3, 1.36, 648, 1150),
                (self.T('salt,', d=0.05), 1.7, 1.8, 620, 1420),
                (self.T('snacked', d=0.06), 1.05, 1.1, 648, 1180),
                (self.T('before', d=0.06), 1.7, 1.78, 420, 1250),
                (self.T('salt', nth=1, d=0.06), 1.6, 1.68, 880, 1200)]

    def events(self):
        return self.cuts() + [(0.02, 'riser', 0.25), (self.T('twist:'), 'bigpop', 0.4), (self.T('barely') + 0.05, 'bloop', 0.28),
                              (self.T('salt,') + 0.05, 'buzzer', 0.25), (self.T('snacked') + 0.1, 'crack', 0.3),
                              (self.T('Fritos') + 0.05, 'crack', 0.25), (self.T('before') + 0.05, 'pop', 0.28)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            rays_bg(img, t, (255, 200, 80), (255, 150, 110))
            an = P(img, TEEN, 640, 2140, t, 'shocked', arm_l=150 + 10 * math.sin(t * 10), arm_r=150 - 10 * math.sin(t * 10), scale=1.15)
            pop_text(img, 'TWIST!', 648, 760, t, self.T('twist:', d=0.02), 230, fill=(255, 255, 255), stroke=18, stroke_fill=(200, 40, 60), rot=-4)
            flying_chips(img, 648, 1100, t, self.T('twist:'), 10, 600, 110)
        elif k == 1:
            img.paste(S_kitchen_table())
            an = P(img, ELMER_SHIRT, 640, 2060, t, 'happy', talk=talk_frame(t), arm_l=30, arm_r=110 + 10 * math.sin(t * 8), scale=1.05)
            work_table(img, 1700, cloth=False)
            put(img, salad_bowl(420), 560, 1600)
            hx, hy = an['hand_r']
            d = ImageDraw.Draw(img)
            d.line([(hx, hy), (hx - 60, hy + 160)], fill=(190, 196, 206), width=10)
            d.ellipse([hx - 30, hy - 30, hx + 30, hy + 30], fill=(90, 170, 70))
            put(img, number_chip('HEALTH NUT', 72), 648, self.py(t, 560), pop_u(t, self.T('barely')))
            put(img, salt_shaker(120), 1040, 1610)
        elif k == 2:
            img.paste(S_kitchen_table())
            t0 = self.T('salt,', d=0.05)
            work_table(img, 1700, cloth=False)
            # his hand pushes the salt shaker away
            u = ease_out(u_(t, t0 + 0.05, 0.4))
            an = P(img, ELMER_SHIRT, 400, 2140, t, 'smile', talk=False, arm_l=20, arm_r=70 + 25 * u, scale=1.0, look_dir=1)
            work_table(img, 1700, cloth=False)
            hx, hy = an['hand_r']
            put(img, salt_shaker(240), 700 + 200 * u, 1520, 1.0, -10 * u)
            put(img, salad_bowl(300), 330, 1650)
            no_sign(img, 700 + 200 * u, 1500, 230, t, t0 + 0.15)
        else:
            img.paste(S_factory())
            t0 = self.T('snacked', d=0.06)
            conveyor(img, BELT7, t, 260)
            # chips on the belt: unsalted on the left, salted after the hopper
            for j in range(16):
                x = ((j * 95 + t * 260) % (PW + 200)) - 100
                put(img, corn_chip(110, j % 6, salted=x > HOP7), x, BELT7 - 22, 1.0, (j * 37) % 30 - 15)
            salt_hopper(img, HOP7, 1160, t, pour=True)
            munch = abs(math.sin(t * 4.5))
            an = P(img, ELMER_SUIT, 330, 2240, t, 'happy' if munch < 0.7 else 'wink', talk=munch > 0.7, arm_l=30,
                   arm_r=80 + 70 * munch, scale=1.0, look_dir=1)
            hx, hy = an['hand_r']
            put(img, corn_chip(100, 2, salted=False), hx + 20, hy - 30, 1.0, 20)
            if k == 4:
                arrow(img, 560, 1300, 450, BELT7 - 60, t, self.T('before', d=0.0), col=GOLD)
                put(img, number_chip('NO SALT YET', 64), 560, self.py(t, 1460), pop_u(t, self.T('before') + 0.05))
            if k == 5:
                twinkle(img, HOP7 + 60, BELT7 - 80, 40, t)
                twinkle(img, HOP7 + 180, BELT7 - 60, 30, t, 2)
                ering(img, HOP7 + 120, BELT7 - 40, 220, 120, t, self.T('salt', nth=1) + 0.02, col=(250, 250, 255), width=12)


# ================================================================ 8
# And his company later invented Cheetos, then joined Lay's to become Frito-Lay.
class F8(F_):
    punch = 0.0
    sets = [(0.0, S_factory)]

    @property
    def punches(self):
        return ['company', 'invented', 'Cheetos,', 'joined', 'become']

    def shots(self):
        return [(0.0, 1.3, 1.36, 648, 1560),
                (self.T('invented', d=0.05), 1.15, 1.2, 648, 1150),
                (self.T('Cheetos,', d=0.06), 1.8, 1.9, 700, 1150),
                (self.T('joined', d=0.05), 1.3, 1.36, 648, 1600),
                (self.T('become', d=0.06), 1.06, 1.12, 648, 1300)]

    def events(self):
        return self.cuts() + [(0.0, 'rattle', 0.25), (self.T('invented') + 0.05, 'boom', 0.3), (self.T('Cheetos,') + 0.05, 'crack', 0.3),
                              (self.T('joined') + 0.15, 'thud', 0.35), (self.T('become') + 0.05, 'riser', 0.25), (self.T('Frito-Lay.') - 0.1, 'party', 0.35)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            conveyor(img, 1560, t, 320)
            for j in range(9):
                x = ((j * 170 + t * 320) % (PW + 300)) - 150
                put(img, chip_bag(130, 'CORN CHIPS', vintage=True), x, 1470, 1.0, 4 * math.sin(t * 5 + j))
            P(img, ELMER_SUIT, 640, 2250, t, 'proud', talk=talk_frame(t), arm_l=150, arm_r=150, scale=1.05)
            for j in range(3):
                P(img, dict(PRESETS['worker'], hat='cap', hat_color=(250, 250, 250), top=(250, 250, 250)), 160 + j * 480, 1990 if j != 1 else 1950, t,
                  'happy', arm_l=90 + 20 * math.sin(t * 7 + j), arm_r=30, scale=0.6, phase=j) if j != 1 else None
        elif k == 1:
            img.paste(S_lab())
            t0 = self.T('invented', d=0.05)
            an = P(img, LABCOOK, 760, 2020, t, 'shocked', arm_l=70, arm_r=70, scale=1.05, look_dir=-1)
            d = ImageDraw.Draw(img)
            hl, hr = an['hand_l'], an['hand_r']
            d.rectangle([hl[0] - 40, hl[1] - 20, hr[0] + 40, hl[1] + 6], fill=(150, 156, 170), outline=(100, 106, 120), width=4)
            for j in range(6):
                put(img, cheese_puff(90, j), hl[0] + 10 + j * (hr[0] - hl[0]) / 6, hl[1] - 30, 1.0, j * 20)
            flying_chips(img, (hl[0] + hr[0]) / 2, hl[1] - 60, t, t0 + 0.1, 10, 500, 120, cheese=True)
            d.rectangle([0, 1700, PW, 1760], fill=(200, 204, 214))
            d.rectangle([0, 1760, PW, 1900], fill=(160, 166, 180))
        elif k == 2:
            img.paste(S_lab())
            t0 = self.T('Cheetos,', d=0.06)
            an = P(img, TEEN, 1000, 2000, t, 'happy', talk=False, arm_l=150, arm_r=30, scale=1.1, look_dir=-1)
            hx, hy = an['hand_l']
            d = ImageDraw.Draw(img)
            for j in range(3):
                d.ellipse([hx - 30 + j * 22, hy - 60, hx - 10 + j * 22, hy - 10], fill=CHEESE)
            put(img, chip_bag(360, 'CHEESE PUFFS', col=(250, 120, 30), band=(120, 40, 160), art='puff'), 610, 1180, pop_u(t, t0), -6 + 3 * math.sin(t * 4))
            flying_chips(img, 400, 900, t, t0 + 0.05, 8, 420, 110, cheese=True)
        elif k == 3:
            img.paste(S_hq())
            t0 = self.T('joined', d=0.05)
            u = ease_out(u_(t, t0, 0.3))
            a1 = P(img, ELMER_SUIT, 340 + 60 * u, 2160, t, 'happy', talk=talk_frame(t), arm_l=20, arm_r=70 + 20 * u, scale=1.0, look_dir=1)
            a2 = P(img, LAYMAN, 960 - 60 * u, 2160, t, 'happy', arm_l=70 + 20 * u, arm_r=120, scale=1.0, look_dir=-1)
            hx = (a1['hand_r'][0] + a2['hand_l'][0]) / 2
            hy = (a1['hand_r'][1] + a2['hand_l'][1]) / 2 + 8 * math.sin(t * 16)
            d = ImageDraw.Draw(img)
            d.ellipse([hx - 50, hy - 40, hx + 50, hy + 40], fill=(240, 200, 165), outline=(150, 110, 80), width=5)
            burst_stars(img, hx, hy, t, t0 + 0.25, 8, 220)
            put(img, chip_bag(220, 'POTATO CHIPS', col=(240, 220, 60), band=(40, 120, 200), art='potato'), a2['hand_r'][0] + 10, a2['hand_r'][1] - 40, 1.0, 10)
            put(img, chip_bag(220, 'CORN CHIPS', vintage=True), a1['hand_l'][0] - 40, 1900, 1.0, -8)
        else:
            img.paste(S_hq())
            t0 = self.T('become', d=0.06)
            # sign drops onto the roof frame
            u = ease_back(u_(t, t0 + 0.1, 0.35), 1.6)
            d = ImageDraw.Draw(img)
            y = -200 + 850 * u
            d.rectangle([190, y - 90, 1106, y + 90], fill=(250, 246, 236), outline=(200, 40, 40), width=14)
            ftext(d, (648, y), 'FRITO-LAY', 150, (200, 40, 40))
            P(img, ELMER_SUIT, 380, 2160, t, 'happy', arm_l=160, arm_r=140 + 15 * math.sin(t * 10), scale=1.0)
            P(img, LAYMAN, 920, 2160, t, 'happy', arm_l=140 + 15 * math.sin(t * 10 + 1), arm_r=160, scale=1.0)
            confetti(img, t, t0 + 0.4, 80, 7, 648, 900, 900)


# ================================================================ 9
# All from one $100 deal.
class F9(F_):
    punch = 0.0
    sets = [(0.0, S_living)]

    @property
    def punches(self):
        return ['one', '$100']

    def shots(self):
        return [(0.0, 1.3, 1.36, 700, 1180),
                (self.T('$100', d=0.05), 1.12, 1.2, 648, 1213)]

    def events(self):
        return self.cuts() + [(0.02, 'pop', 0.3), (self.T('one'), 'cash', 0.35)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            an = P(img, TEEN, 760, 1800, t, 'proud', talk=talk_frame(t), arm_l=150, arm_r=150, scale=1.05)
            hl, hr = an['hand_l'], an['hand_r']
            put(img, chip_bag(300), hl[0] - 40, hl[1] - 120, 1.0, -10 + 5 * math.sin(t * 5))
            put(img, bill_100(320), hr[0] + 60, hr[1] - 40, 1.0, 12 + 5 * math.sin(t * 6))
            pop_text(img, '$100', 700, 760, t, self.T('one', d=0.0), 200, fill=(120, 230, 120), stroke=16, stroke_fill=(30, 80, 40))
        else:
            # same framing as the very first frame: the loop lands back on the question
            scene0_room(self, img, t, ring_t=self.T('$100', d=0.0), arrow_t=self.T('$100') + 0.1, expr='happy', arm=118)


SCENES = [F0, F1, F2, F3, F4, F5, F6, F7, F8, F9]


LADY = dict(skin='tan', hair='bun', hair_color=(40, 28, 24), top=(190, 110, 130), bottom=(150, 80, 100), dress=True, hat=None)


def calendar32(img, cx, cy, t, t0):
    """wall calendar on the building: page flips to 1932"""
    d = ImageDraw.Draw(img)
    w, h = 300, 360
    d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(252, 250, 240), outline=(90, 70, 60), width=6)
    d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 80], fill=(200, 50, 50))
    for x in (cx - 80, cx + 80):
        d.ellipse([x - 12, cy - h / 2 - 20, x + 12, cy - h / 2 + 4], fill=(90, 90, 100))
    yr = '1932'
    ftext(d, (cx, cy - h / 2 + 40), 'YEAR', 44, (255, 255, 255))
    ftext(d, (cx, cy + 50), yr, 110, (40, 40, 50), serif=True)
    if t0 <= t < t0 + 0.25:
        u = (t - t0) / 0.25
        d.polygon([(cx - w / 2, cy - h / 2 + 80), (cx + w / 2, cy - h / 2 + 80), (cx + w / 2, cy - h / 2 + 80 + (h - 80) * (1 - u)),
                   (cx - w / 2, cy - h / 2 + 80 + (h - 80) * (1 - u))], fill=(240, 236, 220), outline=(150, 140, 120))


def piggy(img, cx, cy, s=1.0, rot=0.0):
    key = ('piggy', round(s, 2))

    def mk():
        im, d = _ssi(420, 320)
        k = 2
        d.ellipse([40 * k, 40 * k, 360 * k, 260 * k], fill=(246, 160, 180), outline=(200, 110, 130), width=8)
        d.ellipse([330 * k, 120 * k, 410 * k, 200 * k], fill=(240, 140, 165), outline=(200, 110, 130), width=6)
        d.ellipse([352 * k, 145 * k, 364 * k, 165 * k], fill=(180, 90, 110))
        d.ellipse([380 * k, 145 * k, 392 * k, 165 * k], fill=(180, 90, 110))
        d.polygon([(250 * k, 50 * k), (300 * k, 0), (300 * k, 70 * k)], fill=(240, 140, 165))
        d.ellipse([280 * k, 100 * k, 300 * k, 120 * k], fill=(40, 30, 35))
        d.rectangle([150 * k, 52 * k, 230 * k, 64 * k], fill=(120, 60, 80))
        for x in (100, 270):
            d.rectangle([x * k, 240 * k, (x + 40) * k, 300 * k], fill=(240, 140, 165), outline=(200, 110, 130), width=5)
        return _dn(im)
    sp = cache(key, mk)
    put(img, sp, cx, cy, s, rot)

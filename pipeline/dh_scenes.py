"""Was Duncan Hines a Real Person? - scenes (10 sentences, fast pacing: 2-5 shots per sentence)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX
from scenes import Sc, put, floor_shadow, xmark, sparks, ering, arrow, sweat, wx, record_office_plate, kitchen_plate, \
    hallway_plate, desk_plate, print_plate, dining_plate, frying_pan, mix_bowl, steam
from dh_assets import *
from dh_assets import _C
from kk_assets import rays_cached


def wt(sc, word, nth=0):
    try:
        return wx(sc, word, nth=nth)
    except KeyError:
        return sc.we(word)


def head_of(look, x, floor, scale):
    spr, anc = person(**look, scale=scale)
    return x - anc['feet'][0] + anc['head'][0], floor - anc['feet'][1] + anc['head'][1]


def face_focus(look, x, floor, scale, z):
    """camera focus so that the face sits well above the caption band at zoom z"""
    hx, hy = head_of(look, x, floor, scale)
    return hx, hy + 120 * scale * 1.0 + 60 / z


_SET = {}
def setp(name, fn):
    if name not in _SET:
        _SET[name] = fn()
    return _SET[name]


# ---------------------------------------------------------------- set plates (cached, with static props)
def S_kitchen():
    def mk():
        im = teen_kitchen_plate().copy()
        counter_front(im, 1790)
        fruit_bowl(im, 1060, 1770)
        utensil_jar(im, 140, 1790)
        soft_light(im, 420, 300, 300, (255, 220, 150), 0.3)
        soft_light(im, 880, 300, 300, (255, 220, 150), 0.3)
        return im
    return setp('kitchen', mk)


def S_hall():
    def mk():
        im = hallway_plate().copy()
        d = ImageDraw.Draw(im)
        # posters on the lockers area / trophy shelf
        for k, (x, c, txt) in enumerate(((140, (250, 210, 70), 'BAKE SALE'), (1000, (120, 200, 240), 'SCIENCE FAIR'))):
            d.rectangle([x - 110, 620, x + 110, 900], fill=c, outline=(255, 255, 255), width=8)
            stext(d, (x, 690), txt.split()[0], 40, (40, 40, 60))
            stext(d, (x, 740), txt.split()[1], 40, (40, 40, 60))
            d.ellipse([x - 50, 780, x + 50, 870], fill=lt(c, 0.5))
        shade_rect(im, 0, 1600, PW, PH, (0, 0, 0), 0.0, 0.25)
        return im
    return setp('hall', mk)


def S_main():
    return setp('main', lambda: mainstreet_plate().copy())


def S_road():
    return setp('road', lambda: road_plate().copy())


def S_map():
    def mk():
        im = desk_plate().copy()
        d = ImageDraw.Draw(im)
        # coffee mug + hat on the desk
        coffee_d(d, 1080, 1950, 180)
        d.ellipse([60, 260, 420, 420], fill=(95, 82, 70))
        d.ellipse([140, 200, 340, 360], fill=(110, 95, 82))
        d.rectangle([140, 300, 340, 330], fill=(60, 50, 45))
        return im
    return setp('map', mk)


def S_office():
    def mk():
        im = record_office_plate().copy()
        office_counter_front(im, 1660)
        return im
    return setp('office', mk)


def S_diner():
    def mk():
        im = diner_plate().copy()
        diner_lamps(im)
        return im
    return setp('diner', mk)


def S_xmas():
    return setp('xmas', lambda: xmas_room_plate().copy())


def S_desk():
    def mk():
        im = desk_plate().copy()
        d = ImageDraw.Draw(im)
        # holly sprig, candle, ribbon spool
        for a in (-0.6, 0.6, 2.2):
            d.ellipse([1080 + math.cos(a) * 60 - 70, 300 + math.sin(a) * 40 - 30, 1080 + math.cos(a) * 60 + 70, 300 + math.sin(a) * 40 + 30], fill=(40, 130, 70))
        for k in range(3):
            d.ellipse([1050 + k * 26, 285, 1080 + k * 26, 315], fill=(220, 30, 40))
        d.ellipse([90, 1900, 330, 2060], fill=(220, 40, 50), outline=(150, 25, 35), width=6)
        d.ellipse([170, 1950, 250, 2010], fill=(250, 240, 220))
        soft_light(im, 650, 900, 700, (255, 230, 180), 0.18)
        return im
    return setp('desk', mk)


def S_print():
    return setp('print', lambda: print_plate().copy())


def S_store():
    return setp('store', lambda: storefront_plate().copy())


def S_grocery():
    return setp('grocery', lambda: grocery_plate().copy())


def S_cook():
    def mk():
        im = kitchen_plate().copy()
        d = ImageDraw.Draw(im)
        # stove + counter
        d.rectangle([-20, 1720, PW + 20, 1780], fill=(230, 225, 215), outline=(180, 175, 165), width=4)
        d.rectangle([-20, 1780, PW + 20, PH], fill=(150, 100, 70))
        for x in range(0, PW, 324):
            d.rectangle([x + 20, 1830, x + 304, PH - 30], outline=(120, 80, 55), width=8)
        d.rectangle([700, 1780, 1180, 2304], fill=(240, 240, 242), outline=(180, 180, 185), width=6)
        d.rectangle([740, 1900, 1140, 2200], fill=(50, 50, 55), outline=(180, 180, 185), width=8)
        for k in range(4):
            d.ellipse([735 + k * 110, 1800, 785 + k * 110, 1850], fill=(60, 60, 65))
        # flour bag + eggs carton on the counter
        d.polygon([(110, 1720), (300, 1720), (280, 1450), (130, 1450)], fill=(245, 240, 225), outline=(190, 180, 160))
        stext(d, (205, 1580), 'FLOUR', 46, (120, 90, 60))
        d.rectangle([340, 1660, 600, 1720], fill=(200, 180, 150), outline=(150, 130, 100), width=3)
        for k in range(4):
            d.ellipse([350 + k * 62, 1630, 405 + k * 62, 1690], fill=(250, 245, 235))
        return im
    return setp('cook', mk)


# ---------------------------------------------------------------- scene base
class D(Sc):
    sets = []        # [(t0, set_fn)]
    punches = []     # words that get a quick zoom punch
    punch = 0.07
    drift = 10

    def plate(self):
        return self.sets[0][1]().copy() if self.sets else S_kitchen().copy()

    def set_index(self, t):
        k = 0
        for i, (t0, _) in enumerate(self.sets):
            if t >= t0:
                k = i
        return k

    def base(self, img, t):
        k = self.set_index(t)
        if k > 0:
            img.paste(self.sets[k][1]())
        return k

    def T(self, word, nth=0, d=0.04):
        return wt(self, word, nth) - d

    def cam(self, t):
        z, fx, fy, rot = Sc.cam(self, t)
        extra = 0.0
        for w in self.punches:
            tk = self.T(w) if isinstance(w, str) else w
            if t >= tk:
                e1 = ease_out(u_(t, tk, 0.16))
                e2 = ease_in_out(u_(t, tk + 0.18, 0.7))
                extra += 0.12 * e1 - 0.07 * e2
        z *= 1 + extra
        fx += self.drift * math.sin(t * 1.3 + self.idx)
        fy += self.drift * 0.6 * math.cos(t * 1.1 + self.idx)
        return z, fx, fy, rot

    def shot_at(self, t):
        sh = self.shots()
        k = 0
        for i, x in enumerate(sh):
            if t >= x[0]:
                k = i
        z, fx, fy = sh[k][1], sh[k][3], sh[k][4]
        ew, eh = (W / 2) * S / z, (H / 2) * S / z
        return z, min(max(fx, ew), PW - ew), min(max(fy, eh), PH - eh)

    def py(self, t, oy):
        z, fx, fy = self.shot_at(t)
        return fy + (oy - 960) * S / z

    def px(self, t, ox):
        z, fx, fy = self.shot_at(t)
        return fx + (ox - 540) * S / z

    def fl(self, t, head_oy, s):
        """floor y so that the head of a person of scale s lands at output y head_oy"""
        return self.py(t, head_oy) + 825 * s

    def cut_events(self, kind='swipe', g=0.3):
        return [(s[0] - 0.02, kind, g) for s in self.shots()[1:]]


def pop_u(t, t0, dur=0.28, s=2.2):
    return ease_back(u_(t, t0, dur), s) if t >= t0 else 0.0


_OW = {}
def outline_word(txt, size, fill=(255, 255, 255), stroke=12, stroke_fill=(35, 30, 40)):
    key = (txt, size, fill)
    if key not in _OW:
        _OW[key] = text_img(txt, size, fill=fill, stroke=stroke, stroke_fill=stroke_fill, shadow_px=6)
    return _OW[key]


def bib(img, an, s=1.0):
    d = ImageDraw.Draw(img)
    hx, hy = an['head']
    d.polygon([(hx - 90 * s, hy + 175 * s), (hx + 90 * s, hy + 175 * s), (hx, hy + 340 * s)], fill=(255, 255, 255), outline=(200, 200, 205))


# ================================================================ 0
# Wait, was Duncan Hines, the name on your cake mix, a real person?
BOX0 = (500, 1262, 620)   # cx, cy, w  (box bottom sits on the counter at 1790)


def box_name_center(cx, cy, w):
    sp = cake_mix_box(int(w))
    side = int(w * 0.16)
    h = int(w * 1.5)
    left, top = cx - sp.width / 2, cy - sp.height / 2
    return left + w / 2, top + side + h * 0.16, w / 2, h * 0.11


def kitchen_box(sc, img, t, ring_t=-0.5, arrow_t=-0.5, expr='think', talk=False, teen=True, underline_t=None, arm=None, slam=None, who=None):
    cx, cy, w = BOX0
    sc_ = 1.0
    if slam is not None and t < slam + 0.2:
        sc_ = 1.0 + 0.1 * (1 - ease_out(u_(t, slam, 0.2)))
    put_box(img, cx, cy + 4 * math.sin(t * 3), w, rot=-1.5 + 1.0 * math.sin(t * 2.2), scale=sc_)
    ncx, ncy, rx, ry = box_name_center(cx, cy, w)
    ering(img, ncx, ncy, rx + 40, ry + 46, t, ring_t, col=REDC, width=16)
    if underline_t is not None and t >= underline_t:
        d = ImageDraw.Draw(img)
        u = ease_out(u_(t, underline_t, 0.3))
        d.line([(ncx - rx * 0.8, ncy + ry * 0.95), (ncx - rx * 0.8 + rx * 1.6 * u, ncy + ry * 0.95)], fill=GOLD, width=14)
    if teen:
        look = who or TEEN
        sc2 = 0.95
        an = P(img, look, 1010 if who is None else 960, sc.fl(t, 870, sc2), t, expr, talk=talk, arm_l=arm if arm is not None else 112 + 6 * math.sin(t * 7),
               arm_r=20 if who is None else 120, scale=sc2, look_dir=-1)
        if who is not None:
            d = ImageDraw.Draw(img)
            rx_, ry_ = an['hand_r']
            d.line([(rx_, ry_), (rx_ + 40, ry_ - 190)], fill=(200, 200, 205), width=12)
            cake_slice_d(d, rx_ + 50, ry_ - 215, 80)
        hx, hy = an['hand_l']
        arrow(img, hx - 40, hy - 40, ncx + rx + 30, ncy + 40, t, arrow_t, col=GOLD)
    return ncx, ncy, rx, ry


class Q0(D):
    punch = 0.0
    sets = [(0.0, S_kitchen)]

    @property
    def punches(self):
        return ['Hines', 'name', 'cake', 'real']

    def shots(self):
        return [(0.0, 1.02, 1.2, 640, 1220),
                (self.T('Hines', d=0.07), 1.85, 1.95, 440, 1150),
                (self.T('name', d=0.08), 1.22, 1.27, 640, 1250),
                (self.T('real', d=0.1), 1.9, 1.96, 800, 1300)]

    def events(self):
        return [(0.0, 'thud', 0.45), (0.02, 'bigpop', 0.35), (self.T('Duncan'), 'pop', 0.35), (self.T('Hines', d=0.09), 'whoosh', 0.3),
                (self.T('name', d=0.1), 'swipe', 0.3), (self.T('cake'), 'bloop', 0.35), (self.T('real', d=0.12), 'whoosh', 0.3),
                (self.T('real'), 'ding', 0.35)]

    def dyn(self, img, t):
        nm = self.T('name')
        rl = self.T('real', d=0.1)
        ck = self.T('cake')
        if t < rl:
            kitchen_box(self, img, t, expr='shocked' if t < 0.5 else ('think' if t < nm else 'happy'), talk=t >= nm and talk_frame(t),
                        underline_t=self.T('Hines'), slam=0.0)
            if t >= ck:
                food_plate(img, 'cake', 960, 1700, 300, pop_u(t, ck))
                sparks(img, 960, 1620, t, ck, 10, 200)
        else:
            fr = rays_cached((255, 214, 90), (255, 160, 190), 22, 800, 1150)
            img.paste(fr[int(t * 12) % len(fr)])
            P(img, TEEN, self.px(t, 560), self.fl(t, 660, 1.0), t, 'shocked', arm_l=160, arm_r=160, scale=1.0, look_dir=0)


# ================================================================ 1
# Most people guess he's made up, like Betty Crocker.
class Q1(D):
    sets = [(0.0, S_hall)]

    @property
    def punches(self):
        return ['guess', 'up', 'Betty']

    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1250),
                (self.T('made', d=0.06), 1.7, 1.78, 640, 760),
                (self.T('like', d=0.06), 1.25, 1.3, 640, 1180)]

    def events(self):
        return self.cut_events() + [(self.T('people'), 'pop', 0.3), (self.T('guess'), 'bloop', 0.35), (self.T('made'), 'scratch', 0.3),
                                    (self.T('Betty'), 'pop', 0.4), (self.T('Crocker') + 0.3, 'thud', 0.45)]

    def dyn(self, img, t):
        md = self.T('made')
        lk = self.T('like', d=0.06)
        cr = self.T('Crocker')
        if t < lk:
            u = thought_bubble(img, 640, 760, 640, 470, t, 0.05, tail=(380, 1250))
            if u > 0.2:
                put_box(img, 500, 760, 200 * u, rot=-6, shadow=False)
                if t >= md:
                    d = ImageDraw.Draw(img)
                    k = u_(t, md, 0.45)
                    fx, fy, r = 770, 740, 95
                    d.arc([fx - r, fy - r, fx + r, fy + r], 0, int(360 * k), fill=(40, 40, 50), width=9)
                    if k > 0.4:
                        d.ellipse([fx - 40, fy - 30, fx - 20, fy - 6], fill=(40, 40, 50))
                        d.ellipse([fx + 20, fy - 30, fx + 40, fy - 6], fill=(40, 40, 50))
                    if k > 0.7:
                        d.arc([fx - 50, fy - 20, fx + 50, fy + 55], 20, 160, fill=(40, 40, 50), width=9)
                    if k > 0.9:
                        d.arc([fx - 80, fy - 140, fx + 80, fy - 50], 200, 340, fill=(40, 40, 50), width=9)
                    ang = 360 * k
                    px_, py_ = fx + math.cos(math.radians(ang)) * r, fy + math.sin(math.radians(ang)) * r
                    put(img, pencil_sprite(220), px_ + 40, py_ - 90, 1.0, -30)
            far = t < md
            sh = 25 * abs(math.sin(t * 5))
            P(img, TEEN, 330, self.fl(t, 1010 if far else 1500, 0.9), t, 'think', arm_l=110 + sh, arm_r=110 + sh, scale=0.9, look_dir=1, bob=2.0)
            P(img, FRIEND, 960, self.fl(t, 1020 if far else 1510, 0.9), t, 'think' if t < md else 'happy', talk=talk_frame(t) and t >= md, arm_l=20 if not far else 100 + sh,
              arm_r=150 if t >= md else 100 + sh, scale=0.9, look_dir=-1, phase=1.2, bob=2.0)
        else:
            u = pop_u(t, lk)
            floor_shadow(img, 610, 1450, 300, 0.25)
            put(img, portrait(420), 600, 1000 + 20 * (1 - u), max(0.05, u), 2 * math.sin(t * 3))
            if t >= cr + 0.28:
                k = u_(t, cr + 0.28, 0.18)
                put(img, stamp_sp('MADE UP', 440), 600, 1080, 1.8 - 0.8 * ease_out(k), -14, clamp01(k * 2))
            P(img, TEEN, 1060, self.fl(t, 1500, 0.9), t, 'smile' if t < cr else 'wink', arm_l=110, arm_r=20, scale=0.9, look_dir=-1)


# ================================================================ 2
# Nope! He was a real guy from Kentucky, a traveling salesman.
class Q2(D):
    sets = [(0.0, S_main)]

    @property
    def punches(self):
        return ['real', 'Kentucky', 'salesman']

    def shots(self):
        return [(0.0, 1.05, 1.1, CX, 1300),
                (self.T('real', d=0.08), 1.6, 1.66, 760, 1400),
                (self.T('Kentucky', d=0.1), 1.15, 1.2, 640, 1300),
                (self.T('traveling', d=0.08), 1.2, 1.26, 640, 1350)]

    def events(self):
        return self.cut_events() + [(0.03, 'buzzer', 0.3), (0.12, 'bigpop', 0.4), (self.T('guy'), 'ding', 0.35),
                                    (self.T('Kentucky'), 'pop', 0.4), (self.T('Kentucky') + 0.25, 'chime', 0.3),
                                    (self.T('traveling'), 'thud', 0.35)]

    def dyn(self, img, t):
        rl = self.T('real', d=0.08)
        ky = self.T('Kentucky', d=0.1)
        tv = self.T('traveling', d=0.08)
        sm = self.T('salesman')
        if t < rl:
            spring = 1 - ease_back(u_(t, 0.0, 0.35), 2.5)
            P(img, DUNCAN, 760, self.fl(t, 820, 0.95) + 600 * spring, t, 'happy', talk=talk_frame(t) and t < 0.5,
              arm_l=20, arm_r=150 + 15 * math.sin(t * 10) if t > 0.3 else 60, scale=0.95, look_dir=-0.5)
            if t < 0.75:
                fly = ease_in_out(u_(t, 0.25, 0.5))
                put(img, portrait(360), 330 - 700 * fly, self.py(t, 560) - 150 * fly, 1.0, 8 + 40 * fly)
                xmark(img, 330 - 700 * fly, self.py(t, 560) - 150 * fly, t, 0.02, 170)
        elif t < ky:
            P(img, DUNCAN, self.px(t, 540), self.fl(t, 720, 0.95), t, 'proud', arm_l=20, arm_r=150 + 15 * math.sin(t * 10), scale=0.95)
            sparks(img, self.px(t, 540), self.py(t, 520), t, rl + 0.05, 12, 380)
        elif t < tv:
            put(img, welcome_sign(450), 430, self.py(t, 980) + 60 * (1 - pop_u(t, ky)), max(0.05, pop_u(t, ky)))
            P(img, DUNCAN, 880, self.fl(t, 820, 0.95), t, 'happy', talk=talk_frame(t), arm_l=110, arm_r=20, scale=0.95, look_dir=-1)
            put(img, number_chip('BOWLING GREEN, KY', 56), 560, self.py(t, 360), pop_u(t, ky + 0.15) * 0.95)
        else:
            gy = self.py(t, 1480)
            put_vcar(img, 900, 430, gy, col=(120, 40, 48), wheel_rot=0)
            gx = 860 - 80 * ease_out(u_(t, tv, 0.6))
            up = t >= sm
            an = P(img, DUNCAN, gx, self.fl(t, 800, 0.92), t, 'happy' if not up else 'proud', arm_l=20, arm_r=150 if up else 25,
                   scale=0.92, look_dir=-1)
            hx, hy = an['hand_r']
            put(img, sample_case(280), hx, hy + (100 if not up else -110), 1.0, 4 * math.sin(t * 5))
            if up:
                sparks(img, hx, hy - 120, t, sm, 10, 260)


# ================================================================ 3
# He drove all over the country selling printing supplies, and he ate out constantly.
class Q3(D):
    @property
    def sets(self):
        return [(0.0, S_road), (self.T('country', d=0.07), S_map), (self.T('selling', d=0.07), S_office), (self.T('and', d=0.08), S_diner)]

    @property
    def punches(self):
        return ['drove', 'printing', 'supplies', 'ate', 'constantly']

    def shots(self):
        s = self.sets
        return [(0.0, 1.45, 1.52, 640, 1900),
                (s[1][0], 1.25, 1.35, 640, 1150),
                (s[2][0], 1.04, 1.08, 640, 1300),
                (s[3][0], 1.2, 1.28, 640, 1350)]

    def events(self):
        return self.cut_events('whoosh', 0.3) + [(0.05, 'riser', 0.25), (self.T('country') + 0.1, 'tick', 0.3), (self.T('printing'), 'pop', 0.35),
                                                 (self.T('supplies'), 'rattle', 0.35), (self.T('supplies') + 0.3, 'pop', 0.3),
                                                 (self.T('ate'), 'thud', 0.4), (self.T('out'), 'thud', 0.4), (self.T('constantly') + 0.1, 'thud', 0.4)]

    def dyn(self, img, t):
        k = self.base(img, t)
        if k == 0:
            road_dyn(img, t, 1100)
            b = 4 * math.sin(t * 22)
            cxp = 640 + 20 * math.sin(t)
            put_vcar(img, 980, cxp, 2010, col=(120, 40, 48), wheel_rot=t * 900, bounce=b)
            spr, anc = person(**DUNCAN, expr='happy', talk=False, arm_l=15, arm_r=15, scale=0.42, look=-1)
            hx, hy = anc['head']
            crop = spr.crop((int(hx - 90), int(hy - 120), int(hx + 90), int(hy + 95)))
            x0 = cxp - 490 + 0.52 * 980
            paste_at(img, crop, int(x0 - 90), int(2010 - 0.515 * 980 + b + 0.115 * 980 - 10))
            d = ImageDraw.Draw(img)
            for j in range(6):
                ph = (t * 2 + j / 6) % 1
                x = cxp + 500 + ph * 300
                r = 20 + 40 * ph
                d.ellipse([x - r, 1990 - r - ph * 60, x + r, 1990 + r - ph * 60], fill=(200, 185, 160))
        elif k == 1:
            t1 = self.sets[1][0]
            r = clamp01(0.2 + (t - t1) / 0.5 * 0.8)
            put(img, road_map(900, round(r, 2), 1 + int(r * 6)), 640, 1150, 1.0, -3)
            mx, my = map_route_pt(900, r)
            put(img, vintage_car(140, (120, 40, 48)), 640 - 450 + mx, 1150 - 562 + my - 30, 1.0, 0)
        elif k == 2:
            t2 = self.sets[2][0]
            pr = self.T('printing')
            su = self.T('supplies')
            P(img, DINER1, 300, self.fl(t, 840, 0.85), t, 'happy', arm_l=20, arm_r=40, scale=0.85, look_dir=1, phase=0.7)
            P(img, DUNCAN, 930, self.fl(t, 800, 0.88), t, 'happy', talk=talk_frame(t), arm_l=110, arm_r=30, scale=0.88, look_dir=-1)
            cy_ = self.py(t, 1300)
            office_counter_front(img, cy_)
            put(img, sample_case(560, round(ease_out(u_(t, t2, 0.35)), 2)), 640, cy_ - 230, 1.0, 0)
            if t >= pr:
                for j, (x, oy, rot) in enumerate(((420, 640, -12), (620, 590, 6), (820, 630, -4))):
                    u = pop_u(t, pr + j * 0.08)
                    if u > 0.02:
                        put(img, notebook(170), x, self.py(t, oy), u, rot)
            if t >= su:
                for j in range(8):
                    u = u_(t, su + j * 0.05, 0.5)
                    if u <= 0:
                        continue
                    ang = -2.7 + j * 0.33
                    x = 640 + math.cos(ang) * 430 * ease_out(u)
                    y = cy_ - 300 + math.sin(ang) * 380 * ease_out(u) + 250 * u * u
                    sp = paper_clip(110) if j % 2 == 0 else letter_opener(220)
                    put(img, sp, x, y, 1.0, j * 40 + t * 200)
        else:
            hy0 = self.py(t, 740)
            an = P(img, DUNCAN_NOHAT, 640, self.fl(t, 740, 0.95), t, 'happy', arm_l=60 + 30 * math.sin(t * 8),
                   arm_r=60 - 30 * math.sin(t * 8), scale=0.95)
            bib(img, an, 0.95)
            ty = hy0 + 300
            diner_table(img, ty)
            items = [('chicken', self.T('ate'), 330, 90), ('waffle', self.T('out'), 950, 90), ('pie', self.T('constantly'), 640, 160),
                     ('eggs', self.T('constantly') + 0.25, 1080, 190)]
            for kind, t0, x, dy in items:
                if t >= t0:
                    food_plate(img, kind, x, ty + dy - 80 * (1 - pop_u(t, t0)), 330, 1.0)
            coffee_d(ImageDraw.Draw(img), 180, ty + 150, 110)


# ================================================================ 4
# So he kept notes on every restaurant that was actually good.
class Q4(D):
    sets = [(0.0, S_diner)]

    @property
    def punches(self):
        return ['notes', 'restaurant', 'good']

    def shots(self):
        return [(0.0, 1.35, 1.4, 640, 1300),
                (self.T('every', d=0.06), 1.9, 1.95, 640, 1080),
                (self.T('was', d=0.06), 1.3, 1.35, 640, 1300)]

    def events(self):
        ev = self.cut_events()
        ev += [(self.T('kept'), 'rustle', 0.3), (self.T('notes'), 'tick', 0.3)]
        for j in range(5):
            ev.append((self.T('every') + 0.05 + j * 0.2, 'tick', 0.25))
        ev += [(self.T('actually'), 'pop', 0.35), (self.T('actually') + 0.35, 'party', 0.35)]
        return ev

    def dyn(self, img, t):
        ev = self.T('every', d=0.06)
        ws = self.T('was', d=0.06)
        ac = self.T('actually')
        if t < ev:
            hy0 = self.py(t, 720)
            an = P(img, DUNCAN_NOHAT, 640, self.fl(t, 720, 0.95), t, 'think', arm_l=35, arm_r=55 + 12 * math.sin(t * 14), scale=0.95)
            diner_table(img, hy0 + 290)
            put(img, notebook(300, 2), 560, hy0 + 420, 1.0, -8)
            put(img, pencil_sprite(220), 700 + 20 * math.sin(t * 14), hy0 + 330, 1.0, -30)
        elif t < ws:
            n = 3 + int((t - ev) / 0.15)
            put(img, notebook(620, min(6, n)), 640, 1080, 1.0, -2)
            put(img, pencil_sprite(300), 980 + 30 * math.sin(t * 16), 760 + 75 * min(6, n), 1.0, -35)
        else:
            happy = t >= ac
            hy0 = self.py(t, 720)
            an = P(img, DUNCAN_NOHAT, 640, self.fl(t, 720, 0.95), t, 'happy' if not happy else 'proud',
                   arm_l=150 if happy else 40, arm_r=60 + (70 if happy else 0), scale=0.95)
            bib(img, an, 0.95)
            diner_table(img, hy0 + 300)
            food_plate(img, 'pie', 640, hy0 + 420, 340)
            hx, hy = an['hand_l']
            if happy:
                put(img, notebook(240, 6, 3), hx - 40, hy - 110, 1.0, -10)
                burst_stars(img, an['head'][0], an['head'][1] - 40, t, ac + 0.3, 9, 330)
            else:
                d = ImageDraw.Draw(img)
                rx_, ry_ = an['hand_r']
                d.line([(rx_, ry_), (rx_ - 40, ry_ - 160)], fill=(200, 200, 205), width=10)


# ================================================================ 5
# In 1935, he tucked a list of 167 favorites into his Christmas cards.
class Q5(D):
    @property
    def sets(self):
        return [(0.0, S_xmas), (self.T('tucked', d=0.07), S_desk)]

    @property
    def punches(self):
        return ['1935', '167', 'favorites', 'Christmas']

    def shots(self):
        tk = self.T('tucked', d=0.07)
        return [(0.0, 1.0, 1.06, CX, 1152),
                (0.9, 1.55, 1.62, 820, 1300),
                (tk, 1.3, 1.38, 640, 1200),
                (self.T('167', d=0.07), 1.2, 1.25, 700, 1150),
                (self.T('into', d=0.07), 1.15, 1.22, 640, 1250)]

    def events(self):
        ev = self.cut_events()
        ev += [(self.T('1935'), 'chime', 0.35), (self.T('tucked'), 'rustle', 0.35), (self.T('list'), 'tape', 0.3),
               (self.T('167'), 'riser', 0.25), (self.T('favorites'), 'ding', 0.35)]
        for j in range(5):
            ev.append((self.T('Christmas') - 0.4 + j * 0.15, 'pop', 0.25))
        return ev

    def dyn(self, img, t):
        k = self.base(img, t)
        tk = self.T('tucked')
        n7 = self.T('167', d=0.07)
        fv = self.T('favorites')
        it = self.T('into', d=0.07)
        if k == 0:
            fire_glow(img, t)
            d = ImageDraw.Draw(img)
            rng = np.random.RandomState(9)
            for j in range(20):
                x, y = 1080 + rng.uniform(-200, 200) * (0.3 + j / 30), 900 + j * 28
                on = (int(t * 4) + j) % 2 == 0
                c = [(255, 90, 90), (255, 230, 90), (110, 190, 255)][j % 3]
                d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=c if on else dk(c, 0.5))
            for j in range(26):
                x = 400 + (j * 83 + t * 30) % 480
                y = 230 + (j * 47 + t * 120) % 540
                d.ellipse([x, y, x + 12, y + 12], fill=(255, 255, 255))
            face = t >= 0.9
            an = P(img, DUNCAN_NOHAT, 700 if not face else self.px(t, 520), self.fl(t, 880 if not face else 720, 0.95), t,
                   'happy' if not face else 'proud', talk=talk_frame(t) and face, arm_l=20, arm_r=140 + 10 * math.sin(t * 5),
                   scale=0.95, look_dir=0.3)
            hx, hy = an['hand_r']
            put(img, blue_pamphlet(150), hx + 30, hy - 120, 1.0, 8 + 4 * math.sin(t * 4))
            if t >= self.T('1935'):
                put(img, number_chip('1935', 74), self.px(t, 540), self.py(t, 330), pop_u(t, self.T('1935')))
        else:
            if t < it:
                put(img, xmas_card(640) if t < n7 else xmas_card(520), 560 if t < n7 else 360, 1200, 1.0, 0)
            if t < n7:
                u = ease_in_out(u_(t, tk, 0.6))
                put(img, blue_pamphlet(230), 900 - 160 * u, 640 + 520 * u, 1.0, 20 * (1 - u))
            elif t < it:
                uf = ease_out(u_(t, n7, 0.7))
                put(img, blue_pamphlet(300, round(uf, 2)), 930, 1220, 1.0, 3)
                cnt = int(1 + 166 * ease_out(u_(t, n7, 1.0)))
                put(img, number_chip(f'{cnt} RESTAURANTS', 64), 640, 700, pop_u(t, n7))
                if t >= fv:
                    d = ImageDraw.Draw(img)
                    for j in range(7):
                        if t >= fv + j * 0.06:
                            star_d(d, 800 + (j % 2) * 40, 860 + j * 100, 28)
            else:
                nn = 1 + int((t - it) / 0.1)
                for j in range(min(16, nn)):
                    x = 640 + ((j * 53) % 9 - 4) * 40
                    y = 1480 - j * 34
                    put(img, envelope_sp(360), x, y, 1.0, ((j * 37) % 11 - 5) * 2)
                ch = self.T('Christmas')
                if t >= ch:
                    for j in range(8):
                        u = u_(t, ch + j * 0.07, 0.9)
                        if 0 < u < 1:
                            put(img, envelope_sp(200), 640 + (j - 3.5) * 140 * u * 2, 1100 - 900 * ease_out(u), 1.0, (j - 3) * 20 * u)


# ================================================================ 6
# Everyone wanted one, so it became a guidebook, and restaurants hung signs saying, Recommended by Duncan Hines.
class Q6(D):
    @property
    def sets(self):
        return [(0.0, S_main), (self.T('so', d=0.07), S_print), (self.T('and', d=0.08), S_store)]

    @property
    def punches(self):
        return ['wanted', 'guidebook', 'hung', 'Recommended', 'Hines']

    def shots(self):
        s = self.sets
        return [(0.0, 1.05, 1.1, CX, 1250),
                (s[1][0], 1.1, 1.15, 640, 1300),
                (self.T('guidebook', d=0.06), 1.7, 1.75, 640, 1180),
                (s[2][0], 1.05, 1.1, 640, 1200),
                (self.T('Recommended', d=0.08), 1.75, 1.82, 470, 1080),
                (self.T('Duncan', d=0.08), 1.04, 1.08, 640, 1220)]

    def events(self):
        ev = self.cut_events()
        ev += [(self.T('Everyone'), 'party', 0.25), (self.T('wanted'), 'pop', 0.35), (self.T('became'), 'rattle', 0.3),
               (self.T('guidebook'), 'bigpop', 0.4), (self.T('hung') + 0.15, 'thud', 0.4), (self.T('signs'), 'squeak', 0.3),
               (self.T('Recommended'), 'ding', 0.3), (self.T('Duncan') + 0.05, 'cash', 0.3)]
        return ev

    def dyn(self, img, t):
        k = self.base(img, t)
        if k == 0:
            wa = self.T('wanted')
            for j, (lk, x) in enumerate(((DINER1, 170), (DINER2, 400), (DINER3, 620))):
                rush = ease_out(u_(t, wa - 0.3 + j * 0.08, 0.5))
                P(img, lk, x - 120 + 120 * rush, self.fl(t, 930 + j * 20, 0.8), t, 'happy', talk=talk_frame(t + j * 0.3), arm_l=40,
                  arm_r=130 + 20 * math.sin(t * 9 + j), scale=0.8, look_dir=1, phase=j, bob=2.0)
            an = P(img, DUNCAN, 1010, self.fl(t, 760, 0.9), t, 'shocked' if t > wa else 'happy', arm_l=150, arm_r=30, scale=0.9, look_dir=-1)
            hx, hy = an['hand_l']
            put(img, blue_pamphlet(140), hx, hy - 110, 1.0, -6)
            for j in range(7):
                u = u_(t, wa - 0.2 + j * 0.1, 0.6)
                if 0 < u < 1:
                    put(img, envelope_sp(150), 100 + 900 * u, 700 - 300 * math.sin(u * math.pi) + j * 30, 1.0, 360 * u)
        elif k == 1:
            gb = self.T('guidebook')
            t1 = self.sets[1][0]
            n = int((t - t1) / 0.12)
            for j in range(min(n, 9)):
                put(img, guidebook(220), 380 + (j % 3) * 260, 1700 - (j // 3) * 120, 1.0, ((j * 31) % 9 - 4) * 2)
            u = ((t - t1) % 0.12) / 0.12
            if t < gb:
                put(img, guidebook(220), 640 - 300 * u, 1250 + 350 * u, 1.0, 30 * u)
            else:
                put(img, guidebook(480), 640, 1150 + 10 * math.sin(t * 3), pop_u(t, gb), -4 + 2 * math.sin(t * 2))
                sparks(img, 640, 1080, t, gb, 14, 420)
        else:
            hg = self.T('hung')
            rc = self.T('Recommended', d=0.08)
            dn = self.T('Duncan', d=0.08)
            if t >= hg:
                u = u_(t, hg, 0.45)
                y = 760 + 200 * ease_back(u, 2.4)
                sw = 6 * math.sin((t - hg) * 9) * math.exp(-(t - hg) * 2.5)
                put(img, rec_sign(560), 440, y, 1.0, sw)
                if t >= rc and t < dn:
                    ov = Ov(img, 150, y - 140, 730, y + 160)
                    xh = 700 * u_(t, rc, 0.9) - 60
                    ov.d.polygon([(xh, 0), (xh + 70, 0), (xh - 30, 300), (xh - 100, 300)], fill=(255, 255, 255, 110))
                    ov.commit()
            if t >= dn:
                for j, (lk, x) in enumerate(((DINER2, 820), (DINER1, 1030), (DINER3, 1230))):
                    walk = ease_out(u_(t, dn + j * 0.08, 0.4))
                    P(img, lk, x + 200 * (1 - walk), self.fl(t, 960 + j * 25, 0.82), t, 'happy', arm_l=30, arm_r=150 if j == 1 else 30, scale=0.82,
                      look_dir=-1, phase=j, bob=1.6)
                burst_stars(img, 440, 960, t, dn + 0.3, 8, 360)
            elif t < rc:
                P(img, WAITRESS, 1010, self.fl(t, 820, 0.85), t, 'happy', talk=talk_frame(t), arm_l=150 if t >= hg else 60, arm_r=20,
                  scale=0.85, look_dir=-1)


# ================================================================ 7
# His name got so trusted that in 1951, it went on a cake mix.
class Q7(D):
    @property
    def sets(self):
        return [(0.0, S_main), (self.T('that', d=0.07), S_grocery)]

    @property
    def punches(self):
        return ['trusted', '1951', 'cake']

    def shots(self):
        tt = self.T('that', d=0.07)
        it = self.T('it', d=0.06)
        return [(0.0, 1.15, 1.2, 640, 1250),
                (0.75, 1.6, 1.65, 640, 1300),
                (tt, 1.02, 1.3, 600, 1150),
                (it - 0.45, 1.55, 1.6, 640, 1050),
                (it + 0.3, 1.2, 1.25, 640, 1150)]

    def events(self):
        ev = self.cut_events()
        ev += [(self.T('name'), 'pop', 0.3), (self.T('trusted'), 'party', 0.35), (self.T('1951'), 'chime', 0.35),
               (self.T('it'), 'whoosh', 0.35), (self.T('went') + 0.1, 'thud', 0.4), (self.T('cake'), 'ding', 0.35)]
        return ev

    def dyn(self, img, t):
        k = self.base(img, t)
        tr = self.T('trusted')
        if k == 0:
            close = t >= 0.75
            if not close:
                for j, (lk, x) in enumerate(((DINER1, 170), (DINER3, 1120))):
                    P(img, lk, x, self.fl(t, 930, 0.8), t, 'happy', arm_l=160 if j == 0 else 30, arm_r=30 if j == 0 else 160, scale=0.8,
                      look_dir=1 if j == 0 else -1, phase=j, bob=1.8)
            an = P(img, DUNCAN, 640, self.fl(t, 760 if not close else 720, 0.95), t, 'proud', arm_l=150 if t >= tr else 40, arm_r=30, scale=0.95)
            hx, hy = an['hand_l']
            put(img, guidebook(170), hx, hy - 120, 1.0, -8)
            if t >= tr:
                burst_stars(img, an['head'][0], an['head'][1] - 60, t, tr, 10, 420)
                d = ImageDraw.Draw(img)
                for j in range(3):
                    star_d(d, an['head'][0] - 120 + j * 120, an['head'][1] - 300 + 10 * math.sin(t * 6 + j), 40)
        else:
            it = self.T('it', d=0.06)
            ck = self.T('cake')
            if t >= self.T('1951') and t < it + 0.3:
                put(img, number_chip('1951', 84), self.px(t, 540), self.py(t, 380), pop_u(t, self.T('1951')))
            if t < it + 0.3:
                P(img, dict(DINER1, top=(240, 150, 170)), self.px(t, 870), self.fl(t, 940, 0.85), t, 'happy' if t < it else 'shocked',
                  arm_l=130 if t >= it else 20, arm_r=20, scale=0.85, look_dir=-1)
            if t >= it:
                u = ease_out(u_(t, it, 0.3))
                soft_light(img, 640, 1000, 420, (255, 240, 170), 0.5 * u)
                put_box(img, 640 + 800 * (1 - u), 1000, 380, rot=-3 + 2 * math.sin(t * 3), shadow=False)
                if t >= ck:
                    sparks(img, 640, 950, t, ck, 14, 360)
                    ering(img, 640, 1000, 280, 360, t, ck, col=GOLD, width=12)
                P(img, dict(DINER1, top=(240, 150, 170)), self.px(t, 900), self.fl(t, 1520, 0.85), t, 'shocked', arm_l=160, arm_r=160, scale=0.85,
                  look_dir=-1) if t >= it + 0.3 else None


# ================================================================ 8
# But here's the twist: he could barely cook.
class Q8(D):
    sets = [(0.0, S_cook)]

    @property
    def punches(self):
        return ['twist', 'barely']

    def shots(self):
        return [(0.0, 1.0, 1.06, 640, 1152),
                (self.T('he', d=0.06), 1.3, 1.36, 700, 1500),
                (self.T('cook', d=0.03), 1.55, 1.6, 600, 1200)]

    def events(self):
        return self.cut_events() + [(0.02, 'scratch', 0.4), (self.T('twist'), 'bigpop', 0.35), (self.T('could'), 'sizzle', 0.4),
                                    (self.T('barely'), 'crack', 0.4), (self.T('barely') + 0.12, 'boom', 0.3), (self.T('cook') + 0.25, 'trombone', 0.35)]

    def dyn(self, img, t):
        bl = self.T('barely')
        cd = self.T('could')
        mess = t >= bl
        face = t >= self.T('cook', d=0.03)
        if t >= cd:
            smoke(img, 960, 1700, t, cd, 6)
        frying_pan(img, 960, 1760, 380, t, on=t < cd)
        if t >= cd:
            ImageDraw.Draw(img).ellipse([800, 1700, 1120, 1820], fill=(40, 30, 25))
        hx_ = 520 if not face else self.px(t, 540)
        an = P(img, DUNCAN_APRON, hx_, self.fl(t, 820 if not face else 640, 1.05), t,
               'proud' if t < cd else ('shocked' if t < bl + 0.5 else 'nervous'),
               arm_l=60 + 40 * math.sin(t * 9) if t < bl else 150, arm_r=90 if t < bl else 160, scale=1.05, look_dir=0.6 if t < bl else 0)
        lx, ly = an['hand_l']
        if not mess:
            mix_bowl(img, lx + 60, ly - 40, 320, t)
        elif not face:
            mix_bowl(img, lx + 60, ly - 40, 320, 0)
            flour_cloud(img, an['head'][0] - 40, an['head'][1] + 40, t, bl, 420)
            d = ImageDraw.Draw(img)
            hx, hy = an['head']
            for j in range(9):
                a = j * 0.7
                d.ellipse([hx + math.cos(a) * 90 - 22, hy + math.sin(a) * 80 - 18, hx + math.cos(a) * 90 + 22, hy + math.sin(a) * 80 + 18], fill=(250, 250, 248))
            sweat(img, hx + 150, hy - 100, t, bl + 0.3)


# ================================================================ 9
# So the name on your cake mix belonged to a guy famous for eating, not baking.
class Q9(D):
    @property
    def sets(self):
        return [(0.0, S_kitchen), (self.T('belonged', d=0.07), S_diner), (self.T('not', d=0.08), S_kitchen)]

    @property
    def punches(self):
        return ['name', 'cake', 'guy', 'eating', 'baking']

    def shots(self):
        s = self.sets
        return [(0.0, 1.15, 1.2, 640, 1220),
                (s[1][0], 1.2, 1.26, 640, 1350),
                (self.T('famous', d=0.06), 1.7, 1.75, 640, 1250),
                (s[2][0], 1.1, 1.16, 640, 1220)]

    def events(self):
        return self.cut_events() + [(self.T('name'), 'pop', 0.35), (self.T('guy'), 'ding', 0.3),
                                    (self.T('eating'), 'bloop', 0.35), (self.T('not') + 0.02, 'pop', 0.35)]

    def dyn(self, img, t):
        k = self.base(img, t)
        nm = self.T('name')
        if k == 0:
            kitchen_box(self, img, t, ring_t=nm, arrow_t=nm + 0.15, expr='happy', talk=talk_frame(t))
        elif k == 1:
            et = self.T('eating')
            face = t >= self.T('famous', d=0.06)
            hy0 = self.py(t, 720 if not face else 820)
            an = P(img, DUNCAN_NOHAT, 640, self.fl(t, 720 if not face else 820, 0.95), t, 'happy' if t < et else 'proud', talk=t >= et and talk_frame(t * 0.7),
                   arm_l=40, arm_r=120 + 25 * math.sin(t * 7), scale=0.95)
            bib(img, an, 0.95)
            rx_, ry_ = an['hand_r']
            d = ImageDraw.Draw(img)
            d.line([(rx_, ry_), (rx_ - 70, ry_ - 170)], fill=(200, 200, 205), width=10)
            cake_slice_d(d, rx_ - 80, ry_ - 190, 70)
            diner_table(img, hy0 + 300)
            food_plate(img, 'cake', 640, hy0 + 420, 380)
            food_plate(img, 'chicken', 260, hy0 + 470, 300)
            food_plate(img, 'pie', 1030, hy0 + 470, 300)
            if t >= et:
                hx, hy = an['head']
                for j in range(3):
                    star_d(d, hx - 200 + j * 200, hy - 260 + 15 * math.sin(t * 8 + j), 34)
        else:
            kitchen_box(self, img, t, ring_t=self.sets[2][0] + 0.05, arrow_t=9e9, expr='wink', who=DUNCAN, arm=40)


SCENES = [Q0, Q1, Q2, Q3, Q4, Q5, Q6, Q7, Q8, Q9]

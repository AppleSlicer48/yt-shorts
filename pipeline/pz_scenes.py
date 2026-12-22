"""Why Does Your Pizza Have a Tiny Table? - 11 scenes."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX
from scenes import Sc, P, put, floor_shadow, xmark, sparks, ering, dk, lt, person, talk_frame, sweat
from kk_scenes import W_, star, twinkles, speech
from xb_scenes import _X, shake, flying_person
from xb_assets import night, warm_wash
from pz_assets import *
from scenes import catmull
from xb_assets import thick
from pz_assets import _C
from polish import shade, lit, drop, dof, halftone, light_shafts

_B = {}


def rays(a, b, cy=1080):
    k = (a, b, cy)
    if k not in _B:
        _B[k] = halftone(rays_plate(a, b, 22, CX, cy), CX, cy)
    return _B[k]


def table_front(img):
    """Repaint the wooden table top over the lower halves of people standing behind it."""
    if 'tf' not in _B:
        _B['tf'] = table_plate().convert('RGBA').crop((0, 1080, PW, PH))
    paste_at(img, _B['tf'], 0, 1080)


def blurred_room():
    if 'room' not in _B:
        b = dof(table_plate(), PH, 9, 0)
        b = light_shafts(b, [[(500, 0), (900, 0), (1000, PH), (260, PH)]], a=0.20, blur=90)
        _B['room'] = b
    return _B['room']


def put_box(img, cx, top, w=1150, lid=False, cheese=True, table=True, tw=None, tface=None, ty=0.0, trot=0.0, look=(0, 0), pizza=True):
    """Box + pizza + tiny table. top = y of the box floor's back edge region (sprite y offset handled)."""
    sp = boxed(w, lid, cheese, pizza)
    x0, y0 = int(cx - w * 0.56), int(top - w * 0.55)
    floor_shadow(img, cx, y0 + sp.height - 6, w * 0.6, 0.4)
    paste_at(img, sp, x0, y0)
    fx, fy = cx, y0 + w * 0.80
    if table:
        tw = tw or int(w * 0.27)
        t_ = tiny_table(tw, tface, look)
        sh = Image.new('RGBA', (int(tw * 1.3), int(tw * 0.5)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([tw * 0.1, tw * 0.1, tw * 1.2, tw * 0.4], fill=(110, 50, 20, 110))
        paste_at(img, sh.filter(ImageFilter.GaussianBlur(10)), int(fx - sh.width / 2), int(fy - tw * 0.40))
        if trot:
            put(img, t_, fx, fy - t_.height / 2 - ty, 1.0, trot)
        else:
            drop(img, t_, fx - t_.width / 2, fy - t_.height - ty, (10, 14, 10, 0.45))
    return fx, fy


def ask_scene(img, t, ea='shocked', eb='think', la=60, lb=60, point=0.0, zoom_tab=False, talk=None, th=0.0):
    """The hook composition: two kids behind the table, giant pizza with the tiny table."""
    an = P(img, TEEN, 290, 1560, t, expr=ea, talk=talk == 0 and talk_frame(t), arm_l=168, arm_r=34, scale=0.98, look_dir=0.7)
    an2 = P(img, BRO, 1010, 1560, t, expr=eb, talk=talk == 1 and talk_frame(t), arm_l=34, arm_r=168, scale=0.98, look_dir=-0.7, phase=1.4)
    table_front(img)
    put_box(img, CX, 1165, 1130, False, True, True, 370, None, th)
    steam(img, CX, 1220, t, 5, 460, 70, 620, 0.5)
    return an, an2


# 0 ----------------------------------------------------------- Why does your pizza come with a tiny table?
class T0(_X):
    punch = 0.0

    def tms(self):
        return W_(self, 'come') - 0.05, W_(self, 'tiny') - 0.05

    def shots(self):
        a, b = self.tms()
        return [(0.0, 1.0, 1.14, CX, 1130), (a, 1.58, 1.76, CX, 1190), (b, 1.04, 1.12, CX, 1120)]

    def events(self):
        a, b = self.tms()
        return [(0.02, 'bloop', 0.35), (0.28, 'pop', 0.35), (a, 'swipe', 0.35), (a + 0.12, 'ding', 0.35), (b, 'swipe', 0.3), (b + 0.06, 'pop', 0.4), (b + 0.42, 'squeak', 0.3)]

    def plate(self):
        return table_plate()

    def dyn(self, img, t):
        a, b = self.tms()
        if t < b:
            ask_scene(img, t)
            ering(img, CX, 1180, 265, 225, t, 0.16, (255, 60, 60), 20)
            return
        img.paste(blurred_room(), (0, 0))
        an = P(img, TEEN, CX, 2230, t, expr='shocked', arm_l=60, arm_r=60, scale=1.45, bob=0.5)
        u = ease_back(u_(t, b, 0.22), 2.0)
        w = 560
        put(img, tiny_table(w), CX, 1500 + 14 * math.sin(t * 5), max(0.05, u), 5 * math.sin(t * 6))
        for k in range(3):
            q = outlined('?', 210, (255, 255, 255), 12)
            x, y = ((190, 620), (1110, 560), (1090, 1010))[k]
            put(img, q, x, y + 16 * math.sin(t * 6 + k), max(0.05, ease_back(u_(t, b + 0.08 * k, 0.2), 2)), (-14, 12, 18)[k])


# 1 ----------------------------------------------------------- And no, it's not for ants.
def ant_table(img, t, sad=False, spill=0.0):
    ant(img, 260, 1500, 1.45, t, 0, hat='top', fork=True, happy=not sad)
    ant(img, 1036, 1500, 1.45, t, 1.7, flip=True, hat='bow', happy=not sad, talk=not sad and talk_frame(t))
    floor_shadow(img, CX, 1700, 420, 0.35)
    tb = tiny_table(700)
    paste_at(img, tb, CX - tb.width // 2, 1080)
    d = ImageDraw.Draw(img)
    # tablecloth, plates, candle, crumbs of pizza
    d.ellipse([CX - 250, 1130, CX + 250, 1290], fill=(236, 70, 70))
    for k in range(10):
        a = k / 10 * 6.28
        d.ellipse([CX + math.cos(a) * 214 - 20, 1210 + math.sin(a) * 66 - 9, CX + math.cos(a) * 214 + 20, 1210 + math.sin(a) * 66 + 9], fill=(255, 255, 255))
    for sx in (-1, 1):
        x = CX + sx * 150
        d.ellipse([x - 78, 1190, x + 78, 1240], fill=(214, 220, 232))
        d.ellipse([x - 74, 1184, x + 74, 1232], fill=(252, 252, 255))
        d.polygon([(x - 40, 1214), (x + 34, 1198), (x + 14, 1226)], fill=CHEESE, outline=(206, 140, 60))
        d.ellipse([x - 4, 1202, x + 16, 1214], fill=(206, 56, 44))
    d.rectangle([CX - 13, 1080, CX + 13, 1200], fill=(250, 246, 236))
    d.ellipse([CX - 40, 1190, CX + 40, 1218], fill=(226, 186, 90))
    glow_at(img, CX, 1050, 130, (255, 214, 110), 0.7)
    d = ImageDraw.Draw(img)
    f = 6 * math.sin(t * 17)
    d.polygon([(CX - 16, 1076), (CX + f, 1010), (CX + 16, 1076)], fill=(255, 170, 60))
    d.polygon([(CX - 8, 1076), (CX + f * 0.6, 1040), (CX + 8, 1076)], fill=(255, 240, 160))


class T1(_X):
    def tms(self):
        return W_(self, 'not') - 0.10, W_(self, 'ants') - 0.05

    def shots(self):
        a, b = self.tms()
        return [(0.0, 1.0, 1.1, CX, 1200), (a, 1.55, 1.62, 330, 1130), (b, 1.05, 1.12, CX, 1180)]

    def events(self):
        a, b = self.tms()
        return [(0.02, 'swipe', 0.3), (0.12, 'chime', 0.35), (a, 'swipe', 0.3), (a + 0.12, 'squeak', 0.35), (b, 'buzzer', 0.45), (b + 0.34, 'trombone', 0.35)]

    def plate(self):
        return ant_plate()

    def dyn(self, img, t):
        a, b = self.tms()
        ant_table(img, t, sad=t >= b)
        if t >= b:
            xmark(img, CX, 1150, t, b, 420)


# 2 ----------------------------------------------------------- Hot pizza makes steam, steam makes the box go soft, and the lid sinks down...
def lid_face(img, lid, t, expr, mask=False, s=34, look=(0, 0.6), talk=False):
    x, y = lid[12]
    im = Image.new('RGBA', (420, 340), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if mask:
        d.rounded_rectangle([210 - 118, 104, 210 + 118, 200], 42, fill=(26, 24, 32))
        d.polygon([(320, 130), (404, 96), (396, 150)], fill=(26, 24, 32))
        d.polygon([(320, 150), (400, 176), (376, 214)], fill=(26, 24, 32))
    obj_face(d, 210, 152, s, expr, look, talk)
    paste_at(img, im, int(x - 210), int(y - 178))


class T2(_X):
    def tms(self):
        return W_(self, 'steam', 0) - 0.06, W_(self, 'steam', 1) - 0.06, W_(self, 'go') - 0.05, W_(self, 'the', 1) - 0.12, W_(self, 'down') - 0.05

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0.0, 1.05, 1.18, CX, 1180), (a, 1.0, 1.06, CX, 1110), (b, 1.3, 1.4, CX, 900), (c, 1.05, 1.1, CX, 1060), (e, 1.12, 1.3, CX, 1080), (f, 1.5, 1.7, CX, 1160)]

    def hits_(self):
        return (self.tms()[4] + 0.40,)

    def events(self):
        a, b, c, e, f = self.tms()
        return [(0.02, 'sizzle', 0.45), (a, 'swipe', 0.3), (a + 0.05, 'wind', 0.35), (b, 'swipe', 0.25), (c, 'squeak', 0.4), (c + 0.22, 'bloop', 0.35), (e, 'swipe', 0.25), (e + 0.1, 'riser', 0.4),
                (f, 'squeak', 0.35), (f + 0.40, 'splat', 0.5)]

    def plate(self):
        return table_plate()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < a:
            put_box(img, CX, 1130, 1180, False, True, False)
            glow_at(img, CX, 1330, 560, (255, 120, 50), 0.32 + 0.08 * math.sin(t * 12))
            steam(img, CX, 1300, t * 1.6, 9, 820, 96, 900, 0.75)
            return
        # side cut-away on the counter
        k = 0.0
        ex, lk = 'happy', (0.3 * math.sin(t * 3), 0.6)
        if t >= b:
            k = 0.10 * u_(t, b, c - b)
            ex = 'sad'
        if t >= c:
            k = 0.10 + 0.16 * ease_in_out(u_(t, c, 0.4)) + 0.05 * math.sin((t - c) * 16) * math.exp(-(t - c) * 2)
            ex = 'sad'
        if t >= e:
            k = 0.26 + 0.44 * ease_in_out(u_(t, e, f - e))
            ex = 'sleep'
        if t >= f:
            k = 0.70 + 0.30 * ease_in_out(u_(t, f, 0.40))
            ex = 'sleep' if t < f + 0.36 else 'joy'
        base = 1370
        lid, pz = side_box(img, CX, base, 1060, k, t)
        # swirling steam inside the box
        for q in range(9):
            ph = (t * 0.8 + q / 9) % 1
            x = CX - 420 + q * 105 + 30 * math.sin(t * 4 + q)
            y = pz - 90 - (230 * (1 - 0.7 * k)) * ph
            glow_at(img, x, y, 60 + 34 * ph, (255, 255, 255), round(0.75 * math.sin(math.pi * ph), 1))
        lid_face(img, lid, t, ex, look=lk)
        if b <= t < e:
            lx, ly = lid[12]
            sweat(img, lx + 150, ly - 130, t)
            sweat(img, lx - 170, ly - 130, t + 0.3)
        if ex == 'sleep':
            for q in range(2):
                ph = (t * 1.1 + q * 0.5) % 1
                put(img, outlined('z', 120, (255, 255, 255), 9), lid[12][0] + 150 + 110 * ph, lid[12][1] - 120 - 190 * ph, 0.5 + 0.6 * ph, 12, 1 - ph)


# 3 ----------------------------------------------------------- and steals all your cheese.
class T3(_X):
    def tms(self):
        return W_(self, 'steals') - 0.06, W_(self, 'your') - 0.08

    def shots(self):
        a, b = self.tms()
        return [(0.0, 1.28, 1.32, CX, 1080), (a, 1.02, 1.08, CX, 1000), (b, 1.08, 1.16, CX, 1140)]

    def hits_(self):
        return (self.tms()[1] + 0.04,)

    def events(self):
        a, b = self.tms()
        return [(0.02, 'pop', 0.3), (a, 'riser', 0.35), (a + 0.05, 'squeak', 0.5), (a + 0.4, 'squeak', 0.35), (b, 'swipe', 0.35), (b + 0.05, 'crack', 0.4), (b + 0.45, 'trombone', 0.4)]

    def plate(self):
        return table_plate()

    def dyn(self, img, t):
        a, b = self.tms()
        if t < b:
            up = 560 * ease_out(u_(t, a, b - a + 0.1))
            lid, pz = side_box(img, CX, 1430, 1060, 1.0 - 0.45 * u_(t, a, 0.4), t, stick=1.0, lid_up=up)
            lid_face(img, lid, t, 'smug' if t >= a else 'joy', mask=True, look=(0.5 * math.sin(t * 5), 0.4))
            if t >= a:
                d = ImageDraw.Draw(img)
                for sx in (-1, 1):
                    for q in range(3):
                        x = CX + sx * (560 + 26 * q)
                        d.line([(x, 980 + q * 60), (x, 1120 + q * 60)], fill=(255, 255, 255), width=10)
            return
        an = P(img, TEEN, 330, 1590, t, expr='shocked', arm_l=160, arm_r=120, scale=1.12, look_dir=0.9)
        table_front(img)
        put_box(img, CX, 1175, 1130, False, False, False)
        # the lid sneaks off with the loot
        k = ease_in_out(u_(t, b + 0.25, 1.0))
        x = 850 + 230 * k
        im = thief().copy()
        d = ImageDraw.Draw(im)
        obj_face(d, 380, 190, 32, 'smug', (0.6, 0))
        for sx in (290, 470):
            a_ = math.sin(t * 24 + sx) * 34
            d.line([(sx, 350), (sx + a_, 408)], fill=INK, width=14)
        put(img, im, x, 850 - 30 * abs(math.sin(t * 12)), 0.92, -5 + 4 * math.sin(t * 12))


def thief():
    if 'thief' not in _B:
        im = Image.new('RGBA', (760, 420), (0, 0, 0, 0))
        lit(im, lambda d: d.polygon([(40, 60), (720, 30), (740, 330), (20, 360)], fill=CARD_L), 12, None)
        lit(im, lambda d: d.polygon(catmull([(110, 110), (250, 74), (420, 92), (600, 70), (664, 170), (640, 290), (560, 286), (548, 340), (520, 292), (470, 306), (300, 292), (284, 352), (252, 296), (130, 316), (84, 210)], 8), fill=CHEESE), 18, (3, 8, 7, 0.4), dark=0.32, light=0.5)
        lit(im, lambda d: [d.ellipse([px - 36, py - 30, px + 36, py + 30], fill=(204, 56, 44)) for (px, py) in ((180, 260), (300, 118), (560, 120), (590, 246), (420, 270), (150, 150))], 14, (3, 7, 5, 0.45), dark=0.45, light=0.5)
        lit(im, lambda d: d.rounded_rectangle([262, 144, 498, 236], 40, fill=(38, 34, 48)), 16, (2, 6, 5, 0.4), light=0.5)
        _B['thief'] = im
    return _B['thief']


# 4 ----------------------------------------------------------- Back in the day, pizza shops in Argentina fixed that with toothpicks. Ouch!
PICKS = [(-300, -40), (-190, -100), (-80, -20), (40, -112), (150, -40), (270, -86), (-240, 60), (-110, 84), (20, 60), (130, 92), (250, 50), (330, 0)]


def picks_pizza(img, cx, cy, w, t, t0, n=12, dt=0.075):
    p = pizza_34(w, cuts=True)
    floor_shadow(img, cx, cy + w * 0.30, w * 0.55, 0.4)
    paste_at(img, p, int(cx - w / 2), int(cy - w * 0.26))
    for k, (x, y) in enumerate(PICKS[:n]):
        q = u_(t, t0 + k * dt, 0.12)
        if q <= 0:
            continue
        s = w / 900
        yy = cy + y * s - 700 * (1 - q) ** 1.5
        lean = (k % 3 - 1) * 16
        toothpick(img, cx + x * s + lean, yy - 180 * s, cx + x * s, yy, int(15 * s))


class T4(_X):
    def tms(self):
        return W_(self, 'pizza') - 0.06, W_(self, 'Argentina') - 0.06, W_(self, 'fixed') - 0.06, W_(self, 'toothpicks') + 0.62, W_(self, 'Ouch') - 0.05

    def shots(self):
        a, b, c, e, f = self.tms()
        return [(0.0, 1.04, 1.12, 560, 1100), (a, 1.0, 1.06, CX, 1130), (b, 1.30, 1.38, 560, 960), (c, 1.0, 1.14, CX, 1130), (e, 1.05, 1.12, CX, 1080), (f, 1.30, 1.40, CX, 1010)]

    def hits_(self):
        return (self.tms()[4] + 0.02,)

    def events(self):
        a, b, c, e, f = self.tms()
        ev = [(0.02, 'swipe', 0.3), (0.2, 'chime', 0.25), (a, 'swipe', 0.25), (b, 'bigpop', 0.3), (c, 'swipe', 0.3), (e, 'swipe', 0.3), (f, 'crack', 0.5), (f + 0.02, 'thud', 0.5), (f + 0.35, 'bloop', 0.3)]
        for k in range(8):
            ev.append((c + 0.32 + k * 0.115, 'tick', 0.4))
        return ev

    def plate(self):
        return argentina_plate()

    def dyn(self, img, t):
        a, b, c, e, f = self.tms()
        if t < c:
            an = P(img, PIZZERO, 520, 2010, t, expr='happy', talk=talk_frame(t), arm_l=30 if t < a else 150, arm_r=92, scale=1.12, look_dir=0.2)
            hx, hy = an['hand_r']
            put(img, pizza_34(430), hx + 90, hy - 80 + 8 * math.sin(t * 5), 1.0, 0)
            steam(img, hx + 90, hy - 110, t, 4, 240, 44, 260, 0.5)
            if t >= b:
                pop_text(img, 'ARGENTINA', 560, 500, t, b, 130, (255, 255, 255), stroke_fill=(70, 140, 200), rot=-4)
            # old-photo tint for 'back in the day'
            if t < a:
                sep = Image.new('RGBA', (PW, PH), (150, 96, 40, 70))
                img.alpha_composite(sep)
            return
        if t < e:
            img.paste(table_plate(), (0, 0))
            night(img, 0.10)
            picks_pizza(img, CX, 1215, 1060, t, c + 0.24, 12, 0.095)
            return
        img.paste(rays((232, 84, 70), (244, 110, 92)) if t >= f else argentina_plate(), (0, 0))
        ouch = t >= f
        jit = 9 * math.sin(t * 70) * math.exp(-(t - f) * 3) if ouch else 0
        an = P(img, CUST_C, CX + jit, 2170, t, expr='shocked' if ouch else 'happy', arm_l=112, arm_r=112, scale=1.35, bob=0.3)
        # slice in front of the mouth, toothpicks sticking out
        sx, sy = CX + 40, 1290
        dy = 0 if ouch else 90 * (1 - u_(t, e, f - e))

        def cru(d):
            thick(d, [(sx - 212, sy + 196 + dy), (sx + 232, sy + 164 + dy)], 82, CRUST)

        def che(d):
            pts = [(sx - 200, sy + 168 + dy), (sx + 218, sy + 138 + dy)]
            for k in range(1, 8):
                v = k / 8
                pts.append((sx + 218 - 228 * v + 9 * math.sin(k * 2.2), sy + 138 + dy - 248 * v))
            pts.append((sx - 8, sy - 118 + dy))
            for k in range(1, 8):
                v = k / 8
                pts.append((sx - 8 - 192 * v + 9 * math.sin(k * 1.7), sy - 118 + dy + 286 * v))
            d.polygon(pts, fill=CHEESE)
        lit(img, che, 18, (6, 14, 10, 0.4), dark=0.34, light=0.5)
        lit(img, cru, 34, (0, -6, 8, 0.35))
        lit(img, lambda d: [d.ellipse([sx + px - 42, sy + py - 32 + dy, sx + px + 42, sy + py + 32 + dy], fill=(204, 56, 44)) for (px, py) in ((-70, 84), (74, 66), (0, -14))], 16, (3, 7, 5, 0.45), dark=0.45, light=0.5)
        toothpick(img, sx - 110, sy - 120 + dy, sx - 70, sy + 90 + dy, 16)
        toothpick(img, sx + 120, sy - 90 + dy, sx + 60, sy + 110 + dy, 16)
        toothpick(img, sx - 4, sy - 230 + dy, sx - 8, sy + 10 + dy, 16)
        if ouch:
            twinkles(img, CX, 860, 500, t, 9, 5, (255, 236, 90))
            pop_text(img, 'OUCH!', CX, 560, t, f, 230, (255, 240, 90), rot=-7)


# 5 ----------------------------------------------------------- So in 1974, a guy named Claudio invented this.
class T5(_X):
    def tms(self):
        return W_(self, '1974') + 0.55, W_(self, 'named') - 0.10, W_(self, 'invented') - 0.06, W_(self, 'this') - 0.04

    def shots(self):
        a, b, c, e = self.tms()
        return [(0.0, 1.0, 1.08, 780, 1080), (a, 1.05, 1.12, 640, 1120), (b, 1.32, 1.40, 640, 980), (c, 1.0, 1.1, CX, 1120), (e, 1.0, 1.16, CX, 1080)]

    def events(self):
        a, b, c, e = self.tms()
        return [(0.02, 'swipe', 0.3), (W_(self, '1974') - 0.02, 'ding', 0.35), (a, 'swipe', 0.25), (a + 0.1, 'rustle', 0.35), (b, 'pop', 0.35), (W_(self, 'Claudio') - 0.03, 'bigpop', 0.35),
                (c, 'riser', 0.45), (e, 'chime', 0.5), (e + 0.02, 'party', 0.35)]

    def plate(self):
        return workshop70_plate()

    def dyn(self, img, t):
        a, b, c, e = self.tms()
        if t < c:
            thinking = t < b
            an = P(img, CLAUDIO, 640, 2010, t, expr='think' if thinking else 'happy', talk=(not thinking) and talk_frame(t), arm_l=30, arm_r=150 if thinking else 60, scale=1.14, look_dir=0.3)
            img.alpha_composite(desk70())
            if t >= b:
                pop_text(img, 'CLAUDIO', 640, 560, t, W_(self, 'Claudio') - 0.04, 150, (255, 255, 255), stroke_fill=(150, 70, 30), rot=-4)
            elif t >= a:
                # idea bubble: a sagging box
                u = ease_back(u_(t, a + 0.05, 0.22), 2)
                bub = idea_bubble()
                put(img, bub, 960, 760 + 8 * math.sin(t * 4), max(0.05, u))
            return
        if t < e:
            img.paste(workshop70_plate(), (0, 0))
            night(img, 0.55)
            k = ease_out(u_(t, c, e - c))
            glow_at(img, CX, 1250, 200 + 500 * k, (255, 224, 130), 0.8)
            an = P(img, CLAUDIO, CX, 2420, t, expr='shocked', arm_l=150, arm_r=150, scale=1.2)
            put(img, tiny_table(420), CX, 1560 - 420 * k, 0.4 + 0.6 * k, 0)
            return
        img.paste(rays((250, 176, 60), (255, 206, 104), 1040), (0, 0))
        glow_at(img, CX, 1040, 640, (255, 255, 230), 0.8)
        u = ease_back(u_(t, e, 0.24), 2.2)
        spin = math.cos((t - e) * 3.0)
        sp = tiny_table(760, 'joy')
        put(img, sp, CX, 1060 + 18 * math.sin(t * 4), 0.6 + 0.4 * u, 5 * math.sin(t * 3))
        twinkles(img, CX, 1040, 560, t, 14, 3, (255, 255, 255))
        for sx in (-1, 1):
            an = P(img, (CLAUDIO if sx < 0 else CUST_A), CX + sx * 430, 2480, t, expr='happy', arm_l=165, arm_r=165, scale=0.9, phase=sx)
        confetti(img, t, e + 0.02, 60, 6, CX, 1000, 800)


def desk70():
    if 'desk' not in _B:
        im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        floor_shadow(im, CX, 2190, 560, 0.45)
        lit(im, lambda d: [d.rounded_rectangle([x, 1690, x + 50, 2204], 10, fill=(126, 78, 44)) for x in (180, 1070)], 18, None)
        lit(im, lambda d: d.rectangle([224, 1700, 1076, 1790], fill=(132, 82, 46)), 12, None)
        lit(im, lambda d: d.rounded_rectangle([560, 1722, 740, 1742], 8, fill=(226, 186, 96)), 6, (2, 6, 4, 0.5), light=0.7)
        lit(im, lambda d: d.rounded_rectangle([140, 1634, 1160, 1704], 14, fill=(172, 112, 66)), 14, (0, 14, 12, 0.5))
        lit(im, lambda d: d.polygon([(410, 1646), (730, 1646), (706, 1586), (442, 1586)], fill=(250, 248, 240)), 6, (4, 8, 6, 0.4), dark=0.2)
        d = ImageDraw.Draw(im)
        for (a, b_) in (((500, 1604), (640, 1604)), ((490, 1618), (650, 1618))):
            d.line([a, b_], fill=(120, 150, 200), width=5)
        for (x, y, r_) in ((240, 1610, 40), (330, 1624, 32), (980, 1606, 42), (880, 1624, 30), (300, 2140, 46), (1010, 2150, 50)):
            pts = [(x + math.cos(q) * r_ * (1 + 0.2 * ((k * 5) % 3 - 1)), y + math.sin(q) * r_ * 0.85) for k, q in enumerate(np.linspace(0, 6.0, 9))]
            lit(im, lambda d: d.polygon(pts, fill=(248, 246, 240)), 16, (4, 8, 6, 0.4), dark=0.5, light=0.3)
            ImageDraw.Draw(im).line([pts[1], (x, y), pts[5]], fill=(196, 192, 184), width=4)
        lit(im, lambda d: [d.line([(1080 + k * 16, 1560), (1072 + k * 22, 1500)], fill=c, width=12) for k, c in enumerate(((240, 190, 60), (220, 80, 70), (90, 150, 210)))], 6, None)
        lit(im, lambda d: d.rounded_rectangle([1064, 1548, 1140, 1642], 12, fill=(90, 160, 150)), 22, (4, 8, 6, 0.4))
        _B['desk'] = im
    return _B['desk']


def idea_bubble():
    if 'idea' not in _B:
        im = Image.new('RGBA', (560, 460), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for (x, y, r) in ((120, 190, 100), (230, 120, 110), (360, 120, 110), (450, 200, 96), (350, 260, 104), (200, 270, 100)):
            d.ellipse([x - r - 8, y - r - 8, x + r + 8, y + r + 8], fill=INK)
        for (x, y, r) in ((120, 190, 100), (230, 120, 110), (360, 120, 110), (450, 200, 96), (350, 260, 104), (200, 270, 100), (280, 190, 120)):
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
        for (x, y, r) in ((130, 390, 26), (90, 436, 15)):
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=INK, width=7)
        d.rectangle([150, 250, 410, 262], fill=CARD_D)
        d.rectangle([150, 170, 160, 256], fill=CARD)
        d.rectangle([400, 170, 410, 256], fill=CARD)
        d.rounded_rectangle([172, 222, 388, 248], 10, fill=CHEESE)
        d.line(bez((146, 168), (280, 262), (414, 168), 14), fill=CARD_D, width=15, joint='curve')
        d.line([(236, 90), (324, 144)], fill=(224, 50, 50), width=16)
        d.line([(324, 90), (236, 144)], fill=(224, 50, 50), width=16)
        _B['idea'] = im
    return _B['idea']


# 6 ----------------------------------------------------------- Everybody copied it, and he says he never made money from it.
COLS = [(250, 250, 252), (255, 120, 110), (120, 200, 255), (255, 214, 90), (150, 220, 140), (240, 150, 210)]


def sad_room():
    """His workshop on a blue rainy evening, one spotlight."""
    if 'sad' not in _B:
        a = np.asarray(dof(workshop70_plate(), 1500, 6, 0).convert('RGB')).astype(np.float32)
        g = a.mean(axis=2, keepdims=True)
        a = (a * 0.35 + g * 0.65) * np.array([0.50, 0.66, 1.0], np.float32) * 0.95
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
        im = light_shafts(im, [[(CX - 90, 0), (CX + 90, 0), (CX + 560, 2150), (CX - 560, 2150)]], (210, 226, 255), 0.42, 50)
        _B['sad'] = im
    return _B['sad']


def rain(img, t):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(8)
    for k in range(70):
        x, y0, v = rng.uniform(-50, PW), rng.uniform(0, PH), rng.uniform(2300, 3000)
        y = (y0 + t * v) % (PH + 200) - 100
        d.line([(x, y), (x - 14, y + 90)], fill=(190, 214, 255, 105), width=4)
    img.alpha_composite(lay)


def wallet(img, x, y, t, t0):
    k = ease_back(u_(t, t0, 0.25), 1.6)
    c = (134, 82, 48)
    floor_shadow(img, x, y + 230, 380, 0.5)
    op = 260 * k
    lit(img, lambda d: d.polygon([(x - 330, y), (x + 330, y), (x + 300, y - op), (x - 300, y - op)], fill=dk(c, 0.8)), 14, None)
    lit(img, lambda d: d.polygon([(x - 300, y - 8), (x + 300, y - 8), (x + 274, y - op * 0.86), (x - 274, y - op * 0.86)], fill=(58, 34, 24)), 26, None, dark=0.7, light=0.05)
    lit(img, lambda d: d.rounded_rectangle([x - 340, y - 20, x + 340, y + 220], 36, fill=c), 26, (0, -8, 10, 0.4))
    d = ImageDraw.Draw(img)
    for q in range(23):
        xx = x - 300 + q * 27
        for yy in (y + 6, y + 192):
            d.line([(xx, yy), (xx + 15, yy)], fill=lt(c, 0.45), width=5)
    lit(img, lambda d: d.rounded_rectangle([x + 180, y + 56, x + 366, y + 144], 26, fill=lt(c, 0.14)), 16, (4, 10, 7, 0.45))
    lit(img, lambda d: d.ellipse([x + 212, y + 74, x + 262, y + 124], fill=(240, 202, 100)), 16, (2, 5, 4, 0.5), light=0.8)
    d = ImageDraw.Draw(img)
    # moth
    if t > t0 + 0.12:
        q = t - t0 - 0.12
        mx, my = x - 40 + 150 * math.sin(q * 3.2), y - 150 - 330 * min(1, q / 1.0) + 26 * math.sin(q * 9)
        fl = 0.35 + 0.65 * abs(math.sin(t * 24))
        for sx in (-1, 1):
            d.polygon([(mx, my), (mx + sx * 110 * fl, my - 80), (mx + sx * 126 * fl, my - 6), (mx + sx * 60 * fl, my + 40)], fill=(214, 200, 176), outline=INK)
            d.ellipse([mx + sx * 72 * fl - 14, my - 48, mx + sx * 72 * fl + 14, my - 20], fill=(150, 116, 84))
        d.ellipse([mx - 17, my - 40, mx + 17, my + 46], fill=(150, 116, 84), outline=INK, width=4)
        d.ellipse([mx - 11, my - 30, mx - 1, my - 18], fill=(255, 255, 255))
        d.ellipse([mx + 1, my - 30, mx + 11, my - 18], fill=(255, 255, 255))


def stamper():
    if 'stamp' not in _B:
        im = Image.new('RGBA', (220, 520), (0, 0, 0, 0))
        lit(im, lambda d: d.rectangle([86, 0, 134, 430], fill=(176, 184, 198)), 18, None, light=0.7)
        lit(im, lambda d: d.rounded_rectangle([64, 380, 156, 430], 10, fill=(120, 128, 144)), 12)
        lit(im, lambda d: d.rounded_rectangle([8, 420, 212, 508], 16, fill=(232, 176, 60)), 18, light=0.5)
        d = ImageDraw.Draw(im)
        for x in range(20, 176, 40):
            d.polygon([(x, 508), (x + 18, 508), (x + 34, 484), (x + 16, 484)], fill=(48, 46, 54))
        _B['stamp'] = im
    return _B['stamp']


class T6(_X):
    def tms(self):
        return W_(self, 'copied') - 0.06, W_(self, 'and') - 0.06, W_(self, 'never') - 0.06, W_(self, 'money') - 0.10

    def shots(self):
        a, b, c, e = self.tms()
        return [(0.0, 1.1, 1.16, CX, 1120), (a, 1.0, 1.06, CX, 1130), (b, 1.15, 1.22, CX, 1080), (c, 1.05, 1.1, CX, 1080), (e, 1.12, 1.24, CX, 1080)]

    def events(self):
        a, b, c, e = self.tms()
        return [(0.02, 'swipe', 0.3), (0.08, 'rattle', 0.3), (a, 'pop', 0.35), (a + 0.12, 'pop', 0.35), (a + 0.24, 'pop', 0.35), (a + 0.36, 'pop', 0.35), (b, 'swipe', 0.3), (c, 'swipe', 0.25),
                (e, 'squeak', 0.35), (e + 0.14, 'wind', 0.3), (e + 0.4, 'trombone', 0.35)]

    def plate(self):
        return factory_plate()

    def dyn(self, img, t):
        a, b, c, e = self.tms()
        if t < b:
            rows = ((1010, 250, 520), (1340, 330, -640), (1800, 420, 700)) if t >= a else ((1340, 420, 520),)
            for r, (y, w, v) in enumerate(rows):
                gap = w * 1.35
                off = (t * v) % gap
                for k in range(-2, 8):
                    x = k * gap + off
                    if not -w < x < PW + w:
                        continue
                    idx = (k - int((t * v) // gap)) % len(COLS)
                    sp = tiny_table(w, None, col=COLS[idx] if t >= a else COLS[0])
                    bounce = 8 * abs(math.sin(t * 14 + k))
                    paste_at(img, sp, int(x - w / 2), int(y - sp.height + 6 - bounce))
                conveyor(img, y, t, v)
            for k in range(3):
                x = 200 + k * 440
                yy = int(560 + 130 * abs(math.sin(t * 9 + k)))
                drop(img, stamper(), x - 110, yy - 420)
            return
        if t < c:
            img.paste(sad_room(), (0, 0))
            # copies rain down behind him
            rng = np.random.default_rng(4)
            for k in range(22):
                x = rng.uniform(0, PW)
                sp_ = rng.uniform(700, 1200)
                y = (rng.uniform(0, 2600) + t * sp_) % 2600 - 200
                put(img, tiny_table(170, None, col=COLS[k % 6]), x, y, 1.0, 40 * math.sin(t * 3 + k))
            P(img, CLAUDIO, CX, 2120, t, expr='sad', talk=talk_frame(t), arm_l=70, arm_r=70, scale=1.22, look_dir=0.5 * math.sin(t * 6))
            return
        img.paste(sad_room(), (0, 0))
        rain(img, t)
        if t < e:
            P(img, CLAUDIO, CX, 2050, t, expr='sad', talk=talk_frame(t), arm_l=88, arm_r=88, scale=1.22)
            for sx in (-1, 1):
                s_ = outlined('$', 230, (120, 220, 120), 12)
                x = CX + sx * 440
                put(img, s_, x, 760 + 10 * math.sin(t * 6 + sx), 1.0, sx * 8)
            xmark(img, CX - 440, 760, t, c + 0.02, 130)
            xmark(img, CX + 440, 760, t, c + 0.10, 130)
            return
        wallet(img, CX, 1090, t, e)


# 7 ----------------------------------------------------------- Then in 2020, IKEA and Pizza Hut made a human-sized one!
def giant(img, cx, floor, w, col=(250, 250, 252)):
    sp = tiny_table(w, None, col=col)
    floor_shadow(img, cx, floor - 30, w * 0.6, 0.35)
    paste_at(img, sp, int(cx - sp.width / 2), int(floor - sp.height))
    return floor - sp.height + sp.height * 0.20


EXEC_A = dict(PRESETS['boss'], top=(250, 210, 70), bottom=(40, 80, 160), tie=(40, 80, 160), hair_color=(214, 176, 100))
EXEC_B = dict(PRESETS['boss'], skin='brown', top=(206, 44, 44), bottom=(50, 44, 50), tie=(255, 255, 255), hair_color=(30, 24, 24))


class T7(_X):
    def tms(self):
        return W_(self, 'IKEA') - 0.08, W_(self, 'Hut') + 0.02, W_(self, 'human-sized') - 0.05, W_(self, 'one') - 0.05

    def shots(self):
        a, b, c, e = self.tms()
        return [(0.0, 1.0, 1.12, CX, 1130), (a, 1.08, 1.14, CX, 1090), (b, 1.05, 1.16, CX, 1130), (c, 1.02, 1.08, CX, 1120), (e, 1.10, 1.0, CX, 1130)]

    def hits_(self):
        return (self.tms()[2] + 0.12,)

    def events(self):
        a, b, c, e = self.tms()
        return [(0.02, 'swipe', 0.3), (W_(self, '2020') - 0.02, 'bigpop', 0.35), (a, 'swipe', 0.3), (W_(self, 'Pizza') - 0.02, 'pop', 0.35), (b, 'riser', 0.45),
                (c, 'boom', 0.45), (c + 0.04, 'party', 0.5), (e, 'swipe', 0.25), (e + 0.1, 'chime', 0.35)]

    def plate(self):
        return showroom_plate()

    def dyn(self, img, t):
        a, b, c, e = self.tms()
        floor = 1980
        if t < c and not (a <= t < b):
            # something huge under a sheet
            floor_shadow(img, CX, floor - 10, 560, 0.55)
            w1, w2 = 450, 560
            wob = 10 * math.sin(t * (6 if t < a else 26))

            def cloth(d):
                n = 24
                pts = [(CX - w1 + wob, 1160), (CX + w1 + wob, 1160), (CX + w2, floor)]
                for k in range(n + 1):
                    pts.append((CX + w2 - 2 * w2 * k / n, floor - 22 + 24 * math.cos(k * math.pi / 2)))
                pts.append((CX - w2, floor))
                d.polygon(pts, fill=(204, 58, 72))

            def folds(d):
                for k in range(8):
                    x = CX - 430 + k * 123
                    xb = CX + (x - CX) * 1.22
                    d.polygon([(x - 6 + wob, 1220), (x + 6 + wob, 1220), (xb + 34, floor - 16), (xb - 34, floor - 16)], fill=(180, 44, 60))
            lit(img, cloth, 60, None, dark=0.5, light=0.3, fall=0.2)
            lit(img, folds, 22, None, dark=0.5, light=0.22)
            lit(img, lambda d: d.ellipse([CX - w1 + wob, 1090, CX + w1 + wob, 1240], fill=(222, 78, 92)), 26, (0, 14, 12, 0.4))
            lit(img, lambda d: d.arc([CX - w1 + 40 + wob, 1106, CX + w1 - 40 + wob, 1224], 0, 360, fill=(250, 214, 80), width=9), 4, None)
            q = outlined('?', 260, (255, 255, 255), 14)
            put(img, q, CX, 1790, 1.0, 6 * math.sin(t * 5))
            if t < a:
                pop_text(img, '2020', CX, 780, t, W_(self, '2020') - 0.04, 270, (255, 255, 255), stroke_fill=(40, 80, 160), rot=-4)
            else:
                an = P(img, TEEN, 200, 2030, t, expr='shocked', arm_l=60, arm_r=100, scale=0.86, look_dir=1)
                an = P(img, BRO, 1110, 2030, t, expr='think', arm_l=100, arm_r=150, scale=0.86, look_dir=-1)
            return
        if t < b:
            k = ease_out(u_(t, W_(self, 'Pizza') - 0.05, 0.25))
            l = P(img, EXEC_A, 330, 1985, t, expr='happy', arm_l=20, arm_r=44, scale=1.05, look_dir=1)
            r = P(img, EXEC_B, 966 + 500 * (1 - k), 1985, t, expr='happy', arm_l=44, arm_r=20, scale=1.05, look_dir=-1, phase=1)
            if k >= 1:
                mx, my = (l['hand_r'][0] + r['hand_l'][0]) / 2, (l['hand_r'][1] + r['hand_l'][1]) / 2
                sparks(img, mx, my, t, W_(self, 'Pizza') + 0.2, 14, 240)
                put(img, tiny_table(230), CX, 760 + 10 * math.sin(t * 6), max(0.05, ease_back(u_(t, W_(self, 'Pizza') + 0.22, 0.2), 2)))
                put(img, outlined('+', 170, (255, 255, 255), 10), CX, 1010, max(0.05, ease_back(u_(t, W_(self, 'Pizza') + 0.12, 0.2), 2)))
            return
        # the reveal
        k = ease_out(u_(t, c, 0.30))
        glow_at(img, CX, 1250, 800, (255, 246, 200), 0.6)
        an = P(img, TEEN, 180, 2000, t, expr='happy', talk=talk_frame(t), arm_l=165, arm_r=150, scale=0.96, look_dir=1)
        an2 = P(img, BRO, 1120, 2000, t, expr='shocked' if t < e else 'happy', arm_l=150, arm_r=165, scale=0.96, look_dir=-1, phase=1)
        ty = giant(img, CX, floor, 860)
        # pizza box on top, with the real tiny one inside
        put_box(img, CX, 1125, 600, True, True, True, 175)
        steam(img, CX, 1130, t, 4, 260, 44, 320, 0.5)
        if k < 1:
            d = ImageDraw.Draw(img)
            y0 = -900 * k
            d.polygon([(CX - 480, 1090 + y0), (CX + 480, 1090 + y0), (CX + 580, floor + y0 * 1.1), (CX - 580, floor + y0 * 1.1)], fill=(196, 60, 72))
        confetti(img, t, c + 0.04, 80, 7, CX, 1000, 1000)
        if t >= e:
            twinkles(img, CX, 1300, 560, t, 10, 8)


# 8 ----------------------------------------------------------- And Claudio? He ended up running a pizza place.
class T8(_X):
    def tms(self):
        return W_(self, 'He') - 0.08, W_(self, 'pizza') - 0.08

    def shots(self):
        a, b = self.tms()
        return [(0.0, 1.32, 1.42, CX, 960), (a, 1.0, 1.08, CX, 1120), (b, 1.16, 1.24, 720, 1330)]

    def events(self):
        a, b = self.tms()
        return [(0.02, 'swipe', 0.3), (W_(self, 'Claudio') - 0.02, 'pop', 0.3), (a, 'swipe', 0.3), (a + 0.15, 'ding', 0.4), (b, 'swipe', 0.25), (b + 0.12, 'sizzle', 0.35)]

    def plate(self):
        return pizzeria_now_plate()

    def dyn(self, img, t):
        a, b = self.tms()
        if t < a:
            P(img, CLAUDIO_OLD, CX, 1990, t, expr='think' if t < 0.3 else 'happy', arm_l=20, arm_r=146, scale=1.16, look_dir=0.3)
            shop_front(img)
            return
        an = P(img, CLAUDIO_OLD, 520, 2060, t, expr='happy', talk=talk_frame(t), arm_l=62, arm_r=62, scale=1.16, look_dir=0.7)
        shop_front(img, 1770)
        drop = ease_out(u_(t, a + 0.05, 0.25))
        put_box(img, 890, 1690 - 200 * (1 - drop), 600, True, True, True, 165, 'happy' if t >= b else None)
        steam(img, 890, 1680, t, 4, 300, 46, 300, 0.55)
        if t < b:
            P(img, CUST_A, 1140, 2700, t, expr='happy', arm_l=130, arm_r=20, scale=1.0, look_dir=-1)


# 9 ----------------------------------------------------------- And when he tells people he invented the tiny table, they look at him like he's crazy.
class T9(_X):
    def tms(self):
        return W_(self, 'invented') - 0.06, W_(self, 'they') - 0.08, W_(self, 'like') - 0.05, W_(self, 'crazy') - 0.04

    def shots(self):
        a, b, c, e = self.tms()
        return [(0.0, 1.02, 1.1, CX, 1120), (a, 1.3, 1.4, 620, 960), (b, 1.02, 1.12, CX, 1080), (c, 1.45, 1.62, CX, 930), (e, 1.08, 1.16, CX, 1080)]

    def events(self):
        a, b, c, e = self.tms()
        return [(0.02, 'swipe', 0.3), (a, 'swipe', 0.25), (W_(self, 'tiny') - 0.02, 'ding', 0.4), (b, 'scratch', 0.45), (c, 'tick', 0.4), (c + 0.18, 'tick', 0.4), (e, 'bloop', 0.4), (e + 0.12, 'trombone', 0.35)]

    def plate(self):
        return pizzeria_now_plate()

    def dyn(self, img, t):
        a, b, c, e = self.tms()
        if t < b:
            lift = ease_back(u_(t, a, 0.25), 1.6)
            an = P(img, CLAUDIO_OLD, 600, 1960, t, expr='proud', talk=talk_frame(t), arm_l=30 + 90 * (t >= a), arm_r=40 + 106 * lift, scale=1.12, look_dir=0.4)
            hx, hy = an['hand_r']
            tw = 250 if t < a else 300
            put(img, tiny_table(tw, 'happy' if t >= a else None), hx + 16, hy - 120, 1.0, 8 * math.sin(t * 7))
            if t >= a:
                twinkles(img, hx + 16, hy - 130, 230, t, 7, 4)
            shop_front(img)
            if t < a:
                for (x, look, ph) in ((170, CUST_A, 0), (1130, CUST_B, 1.2)):
                    P(img, look, x, 2540, t, expr='happy', arm_l=20, arm_r=20, scale=1.0, look_dir=0.6 if x < 600 else -0.6, phase=ph)
            return
        if t < e:
            # three customers staring in silence
            img.paste(rays((120, 150, 150), (130, 162, 162)) if False else pizzeria_now_plate(), (0, 0))
            bl = 0.12 > (t * 1.3 % 1)
            for (x, look, ex, lk) in ((250, CUST_A, 'think', 0.5), (CX, CUST_B, 'think', 0.0), (1046, CUST_C, 'think', -0.5)):
                spr_an = P(img, look, x, 1960, t, expr=ex, arm_l=16, arm_r=16, scale=1.14, bob=0.0, look_dir=lk)
            # tumbleweed + dots
            q = (t - b) / (e - b)
            d = ImageDraw.Draw(img)
            for k in range(3):
                if t > b + 0.14 + 0.16 * k:
                    x = CX - 120 + 120 * k
                    d.ellipse([x - 32, 590, x + 32, 654], fill=(255, 255, 255), outline=INK, width=8)
            tx, ty = -100 + (PW + 200) * q, 1890 - 60 * abs(math.sin(t * 7))
            for k in range(14):
                a0 = k * 0.45 + t * 8
                d.arc([tx - 86 + 6 * math.sin(k), ty - 86, tx + 86, ty + 86 - 5 * k], math.degrees(a0) % 360, math.degrees(a0) % 360 + 210, fill=(170, 128, 74), width=8)
            return
        an = P(img, CLAUDIO_OLD, CX, 1960, t, expr='wink', arm_l=84, arm_r=84, scale=1.18)
        shop_front(img)
        put(img, tiny_table(420, 'cool'), CX, 1530 + 8 * math.sin(t * 8), 1.0, 4 * math.sin(t * 8)) if False else None
        for sx in (-1, 1):
            hx, hy = an['hand_l'] if sx < 0 else an['hand_r']
            put(img, tiny_table(250, 'joy'), CX + sx * 415, hy - 122 + 10 * math.sin(t * 8 + sx), 1.0, sx * 8)
        # cuckoo swirl
        d = ImageDraw.Draw(img)
        pts = []
        for k in range(60):
            r = 10 + k * 1.5
            a0 = k * 0.27 + t * 9
            pts.append((CX + 280 + math.cos(a0) * r, 690 + math.sin(a0) * r))
        d.line(pts, fill=INK, width=18, joint='curve')
        d.line(pts, fill=(255, 230, 90), width=9, joint='curve')


# 10 ---------------------------------------------------------- So next time someone asks...
class T10(_X):
    def tms(self):
        return W_(self, 'someone') - 0.10,

    def shots(self):
        a, = self.tms()
        return [(0.0, 1.05, 1.12, CX, 1130), (a, 1.12, 1.0, CX, 1130)]

    def events(self):
        a, = self.tms()
        return [(0.02, 'swipe', 0.3), (0.1, 'ding', 0.35), (a, 'swipe', 0.3), (a + 0.1, 'pop', 0.35)]

    def plate(self):
        return table_plate()

    def dyn(self, img, t):
        a, = self.tms()
        if t < a:
            # doorbell: pizza is here
            an = P(img, TEEN, 330, 1560, t, expr='happy', arm_l=150, arm_r=100, scale=0.98, look_dir=0.6)
            an = P(img, BRO, 980, 1560, t, expr='happy', arm_l=100, arm_r=150, scale=0.98, look_dir=-0.6, phase=1)
            table_front(img)
            k = ease_out(u_(t, 0.0, 0.22))
            sp = closed_box()
            floor_shadow(img, CX, 1600, 640, 0.5)
            put(img, sp, CX, 1330 + 420 * (1 - k))
            return
        ask_scene(img, t, 'shocked', 'think')


def closed_box():
    if 'cb' not in _B:
        im = Image.new('RGBA', (1100, 560), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(110, 20), (990, 20), (1090, 400), (10, 400)], fill=CARD_L)
        d.polygon([(10, 400), (1090, 400), (1090, 520), (10, 520)], fill=CARD)
        d.line([(10, 400), (1090, 400)], fill=CARD_D, width=8)
        d.line([(110, 20), (990, 20), (1090, 400), (1090, 520), (10, 520), (10, 400), (110, 20)], fill=CARD_D, width=7, joint='curve')
        d.ellipse([330, 80, 770, 340], outline=(214, 70, 54), width=16)
        for (x, y) in ((470, 170), (620, 150), (560, 250), (680, 240), (430, 250)):
            d.ellipse([x - 34, y - 20, x + 34, y + 20], fill=(214, 70, 54))
        im = shade(im, 16, dark=0.36, light=0.3)
        d = ImageDraw.Draw(im)
        f = jfont(76)
        d.text((550 - f.getlength('HOT PIZZA') / 2, 398), 'HOT PIZZA', font=f, fill=(190, 54, 42))
        _B['cb'] = im
    return _B['cb']


SCENES = [T0, T1, T2, T3, T4, T5, T6, T7, T8, T9, T10]

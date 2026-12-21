"""Never Throw Away This Red-Tipped Christmas Bulb - 11 scenes."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX
from scenes import Sc, P, put, floor_shadow, xmark, sparks, ering, dk, lt, person, talk_frame
from kk_scenes import W_, star, twinkles, speech
from xb_assets import *


def shake(t, t0, a=22, k=7):
    if t < t0:
        return 0, 0
    e = math.exp(-(t - t0) * k)
    return a * e * math.sin((t - t0) * 55), a * e * math.cos((t - t0) * 47)


class _X(Sc):
    punch = 0.06
    hits = ()

    def cam(self, t):
        z, fx, fy, rot = super().cam(t)
        for h in self.hits_():
            dx, dy = shake(t, h)
            fx += dx
            fy += dy
        return z, fx, fy, rot

    def hits_(self):
        return ()


def blink(t, t0, period=0.9):
    """Lights on/off square wave starting ON at t0 (slow enough to be comfortable)."""
    return ((t - t0) % period) < period * 0.56


def flying_person(img, look, x, y, t, rot, scale=0.9, hat=True, **kw):
    spr, anc = person(**look, scale=scale, **kw)
    if hat:
        spr = spr.copy()
        w = int(290 * scale)
        h = santa_hat(w)
        hx, hy = anc['head']
        paste_at(spr, h, hx + h.width / 2 - w * 0.49 - h.width / 2, hy - 118 * scale - h.height / 2)
    put(img, spr, x, y, 1.0, rot)


# 0 ----------------------------------------------------------- Never throw away this red-tipped Christmas bulb.
class S0(_X):
    punch = 0.0

    def tms(self):
        return W_(self, 'this') - 0.04, W_(self, 'red-tipped') - 0.05, W_(self, 'Christmas') - 0.04

    def shots(self):
        g, c, x = self.tms()
        return [(0.0, 1.14, 1.24, 700, 1150), (g, 1.12, 1.16, 700, 1160), (c, 1.0, 1.05, CX, 1100), (x, 1.12, 1.18, CX, 1010)]

    def hits_(self):
        return (self.tms()[0] + 0.16,)

    def events(self):
        g, c, x = self.tms()
        return [(0.02, 'wind', 0.4), (0.3, 'squeak', 0.25), (g, 'swipe', 0.4), (g + 0.14, 'thud', 0.5), (c, 'pop', 0.4), (c + 0.12, 'ding', 0.4), (x, 'chime', 0.35), (x + 0.02, 'swipe', 0.25)]

    def plate(self):
        return room_plate()

    def dyn(self, img, t):
        g, c, x = self.tms()
        if t < c:
            put_tree(img, 250, 1900, True, 0.62)
            tc = trash_can(430)
            tx, ty = 960, 1560
            floor_shadow(img, tx, ty + tc.height - 10, 260, 0.4)
            paste_at(img, tc, int(tx - tc.width / 2), ty)
            th = clamp01(t / g)
            if t < g:
                an = P(img, TEEN, 300, 2150, t, expr='happy', arm_l=20, arm_r=112 - 26 * ease_out(th * 2), scale=0.92, look_dir=1)
                hat_on(img, an, 0.92)
                q = th ** 1.15
                bx = 640 + 300 * q
                by = 1010 - 90 * math.sin(math.pi * min(1, q * 1.1)) + 240 * q * q
                rot = 24 - 74 * q
                sp = mini_bulb(720, face='scared', look=(0.7, 0.8))
                # speed trails
                d = ImageDraw.Draw(img)
                for k in range(4):
                    yy = by - 200 + 110 * k
                    d.line([(bx - 330 - 30 * k, yy - 40), (bx - 190, yy)], fill=(230, 238, 255), width=9)
                put(img, sp, bx, by, 1.0, rot)
            else:
                k = ease_out((t - g) / 0.18)
                an = P(img, TEEN, 250, 2150, t, expr='shocked', arm_l=130, arm_r=60, scale=0.92, look_dir=1)
                hat_on(img, an, 0.92)
                sp = mini_bulb(620, face='scared', look=(0, 0))
                put(img, sp, 800, 1110, 1.0, -46)
                flying_person(img, GRAN, 1500 - 420 * k, 1180, t, 74, 0.95, True, expr='shocked', talk=True, arm_l=165, arm_r=172)
                if k >= 1:
                    sparks(img, 800, 1100, t, g + 0.18, 14, 300)
                pop_text(img, 'NOOO!', 760, 760, t, g + 0.05, 170, (255, 236, 90), rot=-6)
            return
        img.paste(bokeh_plate(), (0, 0))
        wob = 5 * math.sin(t * 6)
        u = ease_back(u_(t, c, 0.24), 2.2)
        glow_at(img, CX, 1100, 640, (255, 90, 90), 0.42)
        sp = mini_bulb(1240, face='happy' if t < x else 'joy', look=(0, 0))
        put(img, sp, CX, 1170, 0.55 + 0.45 * u, wob)
        ering(img, CX + 2, 700, 250, 185, t, c + 0.12, (255, 236, 90), 18)
        if t >= x:
            twinkles(img, CX, 1050, 520, t, 11, 6)


# 1 ----------------------------------------------------------- Everyone thinks it's just a spare.
def bulb_bag(w=760):
    key = ('bag', w)
    if key not in _B:
        h = int(w * 1.12)
        im = Image.new('RGBA', (w + 80, h + 120), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([40, 90, w + 40, h + 90], 34, fill=(214, 232, 246, 120), outline=(240, 248, 255, 255), width=8)
        rng = np.random.default_rng(6)
        for k in range(9):
            sp = mini_bulb(300, tip=False, glass=LCOL[k % 6] if k % 3 else None).rotate(float(rng.uniform(-70, 70)), expand=True, resample=Image.BICUBIC)
            im.alpha_composite(sp, (int(60 + (k % 3) * w * 0.29 + rng.uniform(-10, 20)), int(200 + (k // 3) * h * 0.22)))
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
        o = ImageDraw.Draw(ov)
        o.rounded_rectangle([40, 90, w + 40, h + 90], 34, fill=(214, 232, 246, 46))
        o.polygon([(90, 200), (170, 200), (90, h - 60)], fill=(255, 255, 255, 90))
        o.polygon([(w - 120, 260), (w - 60, 260), (w - 200, h + 40), (w - 260, h + 40)], fill=(255, 255, 255, 50))
        im.alpha_composite(ov)
        d = ImageDraw.Draw(im)
        d.rectangle([40, 90, w + 40, 150], fill=(80, 150, 230))
        d.line([(50, 120), (w + 30, 120)], fill=(190, 220, 255), width=8)
        d.rounded_rectangle([w * 0.5 + 40 - 230, 0, w * 0.5 + 40 + 230, 116], 18, fill=(255, 250, 236), outline=INK, width=7)
        f = jfont(70)
        d.text((w * 0.5 + 40 - f.getlength('SPARES') / 2, 6), 'SPARES', font=f, fill=INK)
        _B[key] = im
    return _B[key]


_B = {}


class S1(_X):
    def tms(self):
        return W_(self, "it's") - 0.05, W_(self, 'spare') - 0.04

    def shots(self):
        j, sp = self.tms()
        return [(0.0, 1.05, 1.12, CX, 1120), (j, 1.12, 1.18, CX, 1150), (sp, 1.26, 1.36, CX, 980)]

    def events(self):
        j, sp = self.tms()
        return [(0.02, 'swipe', 0.3), (0.12, 'rustle', 0.45), (j, 'swipe', 0.3), (j + 0.12, 'bloop', 0.4), (sp, 'trombone', 0.35), (sp + 0.02, 'pop', 0.3)]

    def plate(self):
        return room_plate()

    def dyn(self, img, t):
        j, sp_ = self.tms()
        if t < j:
            put_tree(img, 1060, 1990, True, 0.7)
            for (x, look, ex, ph) in ((330, TEEN, 'think', 0), (930, dict(PRESETS['boss'], tie=None, top=(70, 110, 180)), 'think', 1.4)):
                an = P(img, look, x, 1985, t, expr=ex, arm_l=52, arm_r=52, scale=0.95, look_dir=0.4 if x < 600 else -0.4, phase=ph)
                hat_on(img, an, 0.95)
            u = ease_back(u_(t, 0.05, 0.25), 2)
            put(img, bulb_bag(400), 630, 640, max(0.05, u), 4 * math.sin(t * 7))
            return
        img.paste(bokeh_plate('#2A1838', '#12264A', 12), (0, 0))
        k = ease_out((t - j) / 0.2)
        put(img, bulb_bag(860), CX, 1250 + 300 * (1 - k), 1.0, 2 * math.sin(t * 5))
        rise = ease_back(u_(t, j + 0.08, 0.25), 1.8)
        ang = t >= sp_
        jit = 6 * math.sin(t * 60) if ang else 0
        sp = mini_bulb(760, face='angry' if ang else 'sad', look=(0, 0))
        put(img, sp, CX + jit, 1560 - 540 * rise, 1.0, -5 if not ang else 3)
        # front of the bag hides his feet
        bag = bulb_bag(860)
        cr = bag.crop((0, int(bag.height * 0.50), bag.width, bag.height))
        paste_at(img, cr, int(CX - bag.width / 2), int(1250 + 300 * (1 - k) - bag.height / 2 + bag.height * 0.50))
        if ang:
            for sx in (-1, 1):
                for q in range(2):
                    ph = (t * 2.4 + q * 0.5) % 1
                    glow_at(img, CX + sx * (170 + 130 * ph), 800 - 70 * ph, 40 + 46 * ph, (255, 255, 255), 0.8 * (1 - ph))


# 2 ----------------------------------------------------------- But unplug your lights, swap it for a normal bulb, plug them back in, and...
def big_wire(img, pts, w=34, col=(30, 88, 54)):
    d = ImageDraw.Draw(img)
    thick(d, pts, w + 10, dk(col, 0.5))
    thick(d, pts, w, col)
    d.line([(x - 5, y - 7) for x, y in pts], fill=lt(col, 0.25), width=7, joint='curve')


class S2(_X):
    def tms(self):
        return W_(self, 'swap') - 0.12, W_(self, 'normal') - 0.05, W_(self, 'plug') - 0.12, W_(self, 'and') - 0.10

    def shots(self):
        a, b, c, e = self.tms()
        return [(0.0, 1.0, 1.10, 620, 1050), (a, 1.04, 1.08, CX, 1080), (b, 1.12, 1.18, CX, 1080), (c, 1.1, 1.0, 620, 1050), (e, 1.0, 1.12, 700, 1180)]

    def events(self):
        a, b, c, e = self.tms()
        un = W_(self, 'unplug')
        return [(un + 0.05, 'pop', 0.5), (un + 0.07, 'crack', 0.3), (a, 'swipe', 0.3), (a + 0.16, 'squeak', 0.35), (b, 'swipe', 0.2), (b + 0.26, 'tape', 0.45),
                (c, 'swipe', 0.3), (W_(self, 'back') + 0.16, 'thud', 0.5), (e - 0.05, 'riser', 0.5)]

    def plate(self):
        return wallclose_plate()

    def plug_scene(self, img, t, x):
        o = outlet_sp(520)
        floor_shadow(img, 330, 1420, 260, 0.2)
        paste_at(img, o, 90, 620)
        yb = 620 + o.height * 0.28
        ww = plug_sp(400)
        cut = int(max(0, 405 - x)) if x < 420 else 0
        big_wire(img, bez((x + 560, yb + 6), (x + 900, yb + 40), (PW + 80, 1500), 20))
        paste_at(img, ww.crop((cut, 0, ww.width, ww.height)), int(x) + cut, int(yb - ww.height * 0.47))

    def dyn(self, img, t):
        a, b, c, e = self.tms()
        un = W_(self, 'unplug')
        if t < a:
            x0 = 300
            k = ease_out(u_(t, un + 0.02, 0.18))
            self.plug_scene(img, t, x0 + 330 * k + 6 * math.sin(t * 30) * (1 - k))
            if t > un:
                sparks(img, 330, 860, t, un + 0.04, 12, 240)
            night(img, 0.34 * k)
            return
        if t < c:
            img.paste(bokeh_plate('#0F1430', '#1C1430', 15), (0, 0))
            # wire with sockets
            big_wire(img, [(-40, 1500), (PW + 40, 1500)], 30)
            for x in (190, 1106):
                put(img, socket_sp(170), x, 1440)
                put(img, mini_bulb(520, tip=False), x, 1185)
            put(img, socket_sp(230), CX, 1450)
            if t < b:
                # plain bulb pops out
                k = u_(t, a + 0.12, 0.34)
                put(img, mini_bulb(720, tip=False, face='happy', look=(0.4, -0.6)), CX + 340 * k * k, 1110 - 620 * ease_out(k) + 300 * k * k * k, 1.0, -70 * k)
                hop = abs(math.sin(t * 9)) * 26
                put(img, mini_bulb(560, face='happy', look=(0.8, 0)), 250, 860 - hop, 1.0, 8)
            else:
                k = u_(t, b, 0.28)
                y = 300 + (1100 - 300) * (k * k)
                sq = 1.0
                put(img, mini_bulb(740, face='joy' if k >= 1 else 'happy'), CX, y, sq, 0)
                front = socket_sp(230)
                cr = front.crop((0, int(front.height * 0.2), front.width, front.height))
                paste_at(img, cr, int(CX - front.width / 2), int(1450 - front.height / 2 + front.height * 0.2))
                if k >= 1:
                    sparks(img, CX, 1380, t, b + 0.28, 16, 320)
                    twinkles(img, CX, 1000, 420, t, 7, 9)
            return
        if t < e:
            bk = W_(self, 'back')
            k = ease_in_out(u_(t, bk - 0.06, 0.24))
            self.plug_scene(img, t, 630 - 330 * k)
            if k >= 1:
                sparks(img, 330, 860, t, bk + 0.18, 16, 300)
            night(img, 0.34)
            return
        # suspense in the dark room
        img.paste(room_plate(), (0, 0))
        put_tree(img, 880, 2010, False, 0.95)
        an = P(img, TEEN, 330, 1960, t, expr='nervous', arm_l=150, arm_r=150, scale=0.88, look_dir=1, bob=2)
        hat_on(img, an, 0.88)
        night(img, 0.52)


# 3 ----------------------------------------------------------- BOOM! The whole string starts blinking!
class S3(_X):
    punch = 0.12

    def tms(self):
        return W_(self, 'whole') - 0.08, W_(self, 'starts') - 0.08

    def shots(self):
        a, b = self.tms()
        return [(0.0, 1.16, 1.04, CX, 1130), (a, 1.0, 1.10, CX, 1130), (b, 1.05, 1.12, CX, 1150), (b + 0.95, 1.08, 1.14, CX, 1120)]

    def hits_(self):
        return (0.06,)

    def events(self):
        a, b = self.tms()
        return [(0.04, 'boom', 0.55), (0.06, 'bigpop', 0.5), (0.12, 'party', 0.4), (a, 'swipe', 0.3), (a + 0.1, 'chime', 0.4), (b, 'swipe', 0.3), (b + 0.06, 'ding', 0.35),
                (b + 0.95, 'swipe', 0.25), (b + 1.0, 'chime', 0.3)]

    def plate(self):
        return room_plate()

    def dyn(self, img, t):
        a, b = self.tms()
        if t < a:
            img.alpha_composite(warm_wash(880, 1200, 1400, 0.5))
            put_tree(img, 880, 2010, True, 0.95)
            j = abs(math.sin(t * 9)) * 70
            an = P(img, TEEN, 330, 1970 - j, t, expr='shocked' if t < 0.4 else 'happy', talk=True, arm_l=165, arm_r=165, scale=0.88, look_dir=0.6, bob=0)
            hat_on(img, an, 0.88)
            sparks(img, 880, 1100, t, 0.02, 26, 620)
            confetti(img, t, 0.04, 60, 5, 800, 1100, 700)
            return
        on = blink(t, a, 0.84)
        if t < b:
            img.paste(house_plate(), (0, 0))
            img.alpha_composite(house_lights(on))
            snow(img, t, 60, 7)
            an = P(img, TEEN, 210, 2120, t, expr='happy', arm_l=30, arm_r=150, scale=0.62, look_dir=1)
            hat_on(img, an, 0.62)
            an = P(img, GRAN, 470, 2160, t, expr='happy', arm_l=150, arm_r=40, scale=0.62, look_dir=1, phase=1)
            hat_on(img, an, 0.62)
            return
        if t < b + 0.95:
            img.paste(room_plate(), (0, 0))
            put_tree(img, CX, 2060, on, 1.12)
            if on:
                img.alpha_composite(warm_wash(CX, 1100, 1300, 0.30))
            else:
                night(img, 0.40)
            return
        # dance party
        img.paste(room_plate(), (0, 0))
        put_tree(img, 1090, 1880, on, 0.8)
        if on:
            img.alpha_composite(warm_wash(900, 1100, 1300, 0.30))
        beat = math.sin(t * 13)
        for (x, look, ph) in ((290, TEEN, 0), (850, GRAN, 1.6)):
            an = P(img, look, x + 18 * beat, 1965 - 30 * abs(math.sin(t * 13 + ph)), t, expr='happy', talk=False, arm_l=100 + 60 * math.sin(t * 13 + ph), arm_r=100 - 60 * math.sin(t * 13 + ph), scale=0.88, bob=0)
            hat_on(img, an, 0.88, rot=6 * beat)
        put(img, mini_bulb(430, face='cool', lit=1 if on else 0), 575, 760 + 26 * beat, 1.0, 10 * beat)
        if not on:
            night(img, 0.30)


# 4 ----------------------------------------------------------- Here's the secret: there's a tiny metal strip inside.
class S4(_X):
    def tms(self):
        return W_(self, "there's") - 0.08, W_(self, 'metal') - 0.08

    def shots(self):
        a, b = self.tms()
        return [(0.0, 1.1, 1.2, CX, 1120), (a, 1.0, 1.7, CX, 1120), (b, 1.02, 1.1, 660, 1080)]

    def events(self):
        a, b = self.tms()
        return [(0.02, 'swipe', 0.3), (0.42, 'chime', 0.3), (a, 'riser', 0.4), (a + 0.05, 'wind', 0.35), (b, 'bigpop', 0.35), (b + 0.18, 'pop', 0.35)]

    def plate(self):
        return room_plate()

    def dyn(self, img, t):
        a, b = self.tms()
        if t < a:
            put_tree(img, 1080, 1980, blink(t, 0, 0.9), 0.72)
            an = P(img, GRAN, 430, 2090, t, expr='wink', talk=talk_frame(t), arm_l=20, arm_r=146, scale=1.12, look_dir=0.6)
            hat_on(img, an, 1.12)
            u = ease_back(u_(t, 0.1, 0.25), 2)
            put(img, mini_bulb(620, face='smug', look=(-0.7, 0)), 960, 1000 + 12 * math.sin(t * 5), max(0.05, u), 8)
            return
        if t < b:
            img.paste(bokeh_plate(), (0, 0))
            k = u_(t, a, b - a)
            glow_at(img, CX, 1100, 620, (255, 220, 130), 0.4)
            put(img, mini_bulb(1300), CX, 1180, 1.0 + 0.12 * k, 3 * math.sin(t * 4))
            return
        img.paste(inside_plate(), (0, 0))
        sp = draw_inside(img, t, 0, 0, 0, True, 'happy', (-0.5, 0), talk=t > b + 0.3)
        # arrow pointing at the strip
        k = ease_back(u_(t, b + 0.16, 0.22), 2)
        if k > 0:
            ax, ay = 1010 + 14 * math.sin(t * 9), 990
            d = ImageDraw.Draw(img)
            L = 170 * k
            for c, w in ((INK, 54), ((255, 226, 70), 32)):
                d.line([(ax + L, ay - L * 0.5), (ax - 60, ay + 30)], fill=c, width=w)
                e = 12 if c == INK else 0
                d.polygon([(ax - 118 - e, ay + 62 + e * 0.6), (ax - 16 + e * 0.4, ay - 32 - e), (ax + 22 + e, ay + 62 + e)], fill=c)


# 5 ----------------------------------------------------------- It heats up, bends, and cuts the power.
def thermo(img, x, y, k, h=560):
    d = ImageDraw.Draw(img)
    c = mix((90, 170, 240), (238, 60, 40), k)
    d.rounded_rectangle([x - 40, y - h, x + 40, y + 20], 40, fill=(250, 250, 252), outline=INK, width=9)
    d.ellipse([x - 66, y - 40, x + 66, y + 92], fill=(250, 250, 252), outline=INK, width=9)
    d.ellipse([x - 46, y - 20, x + 46, y + 72], fill=c)
    d.rounded_rectangle([x - 18, y - (h - 70) * (0.08 + 0.9 * k), x + 18, y + 40], 18, fill=c)
    for q in range(5):
        yy = y - 60 - q * (h - 120) / 4.4
        d.line([(x + 22, yy), (x + 38, yy)], fill=INK, width=6)


class S5(_X):
    def tms(self):
        return W_(self, 'bends') - 0.05, W_(self, 'cuts') - 0.02, W_(self, 'power') - 0.30

    def shots(self):
        b, c, p = self.tms()
        return [(0.0, 1.05, 1.18, 700, 1040), (b, 1.22, 1.3, 700, 980), (p, 1.12, 1.2, 560, 1140)]

    def hits_(self):
        return (self.tms()[1] + 0.02, self.tms()[2])

    def events(self):
        b, c, p = self.tms()
        return [(0.25, 'sizzle', 0.45), (W_(self, 'heats'), 'riser', 0.35), (b, 'squeak', 0.45), (c, 'crack', 0.55), (p, 'thud', 0.55), (p + 0.05, 'bloop', 0.35)]

    def plate(self):
        return inside_plate()

    def dyn(self, img, t):
        b, c, p = self.tms()
        if t < p:
            h = ease_in_out(u_(t, 0.15, b - 0.15))
            bend = 0.0
            if t >= b:
                bend = 0.12 * u_(t, b, 0.1)
            if t >= b + 0.12:
                bend = 0.12 + 0.88 * ease_back(u_(t, b + 0.12, 0.42), 1.4)
            on = bend < 0.14
            ex = 'happy' if h < 0.35 else ('sad' if t < b else 'scared')
            sp = draw_inside(img, t, bend, h, 0, on, ex, (-0.6, 0.2))
            fx, fy = sp[-7]
            if h > 0.4:
                d = ImageDraw.Draw(img)
                for q in range(3):
                    ph = (t * 2.2 + q / 3) % 1
                    sx = -1 if q % 2 else 1
                    x, y = fx + sx * (70 + 60 * ph), fy - 70 + 120 * ph * ph
                    d.ellipse([x - 12, y - 16, x + 12, y + 16], fill=(120, 200, 255), outline=INK, width=4)
            thermo(img, 1120, 1210, h)
            if not on:
                sparks(img, IN_POST[0] + 50, IN_POST[1], t, b + 0.16, 18, 330)
                night(img, 0.28)
            return
        img.paste(room_plate(), (0, 0))
        put_tree(img, 860, 2010, False, 0.95)
        an = P(img, TEEN, 330, 1960, t, expr='shocked', arm_l=60, arm_r=60, scale=0.88, look_dir=1)
        hat_on(img, an, 0.88)
        an2 = P(img, GRAN, 700, 1980, t, expr='shocked', arm_l=60, arm_r=60, scale=0.88, look_dir=-1)
        hat_on(img, an2, 0.88)
        night(img, 0.80)
        # only their eyes glow in the dark
        d = ImageDraw.Draw(img)
        bl = (t - p) % 0.55 > 0.46
        for q, a_ in enumerate((an, an2)):
            hx, hy = a_['head']
            for sx in (-1, 1):
                ex, ey = hx + sx * 44, hy + 4
                if bl:
                    d.line([(ex - 26, ey), (ex + 26, ey)], fill=(240, 244, 255), width=8)
                else:
                    d.ellipse([ex - 30, ey - 36, ex + 30, ey + 36], fill=(250, 252, 255))
                    px = ex + (12 if q == 0 else -12) * (1 if int((t - p) * 4) % 2 == 0 else -1)
                    d.ellipse([px - 13, ey - 14, px + 13, ey + 14], fill=(20, 18, 28))


# 6 ----------------------------------------------------------- Then it cools down, snaps back, and everything lights up again.
class S6(_X):
    def tms(self):
        return W_(self, 'snaps') - 0.04, W_(self, 'everything') - 0.10, W_(self, 'lights') + 0.10

    def shots(self):
        s_, e, l = self.tms()
        return [(0.0, 1.08, 1.2, 760, 1040), (s_, 1.3, 1.22, 640, 960), (e, 1.0, 1.1, CX, 1130), (l, 1.04, 1.12, CX, 1130)]

    def hits_(self):
        return (self.tms()[0] + 0.12,)

    def events(self):
        s_, e, l = self.tms()
        return [(0.02, 'swipe', 0.3), (W_(self, 'cools') - 0.05, 'wind', 0.45), (W_(self, 'down') - 0.02, 'chime', 0.3), (s_ + 0.08, 'crack', 0.55), (s_ + 0.12, 'ding', 0.45),
                (e, 'swipe', 0.3), (e + 0.06, 'bigpop', 0.4), (l, 'swipe', 0.25), (l + 0.06, 'party', 0.35)]

    def plate(self):
        return inside_plate()

    def dyn(self, img, t):
        s_, e, l = self.tms()
        if t < e:
            cool = ease_in_out(u_(t, 0.25, W_(self, 'down') - 0.25))
            back = u_(t, s_, 0.14)
            bend = 1.0 - ease_out(back)
            if back <= 0:
                bend = 1.0 - 0.10 * cool
            on = back >= 1
            ex = 'joy' if on else ('scared' if cool > 0.4 else 'sad')
            draw_inside(img, t, max(0, bend), 1 - cool if not on else 0, cool if not on else 0, on, ex, (-0.6, 0))
            thermo(img, 1120, 1210, 1 - 0.95 * cool)
            if not on:
                snow(img, t, 34, 5, 100, 1200, 500, 1500, 260)
                night(img, 0.24)
            else:
                sparks(img, IN_POST[0] + 30, IN_POST[1], t, s_ + 0.14, 20, 380)
            return
        if t < l:
            img.paste(house_plate(), (0, 0))
            img.alpha_composite(house_lights(True))
            snow(img, t, 60, 7)
            img.alpha_composite(warm_wash(CX, 1000, 1200, 0.22))
            return
        img.paste(room_plate(), (0, 0))
        put_tree(img, 880, 2010, True, 0.95)
        img.alpha_composite(warm_wash(860, 1200, 1300, 0.36))
        j = abs(math.sin((t - l) * 9)) * 60
        for (x, look, ph) in ((250, TEEN, 0), (560, GRAN, 1)):
            an = P(img, look, x, 1965 - (j if ph == 0 else 60 - j), t, expr='happy', talk=ph == 0, arm_l=165, arm_r=165, scale=0.84, bob=0)
            hat_on(img, an, 0.84)
        sparks(img, 880, 1100, t, l + 0.02, 22, 560)


# 7 ----------------------------------------------------------- No app. No computer. Just metal.
def phone_sp():
    if 'phone' not in _B:
        im = Image.new('RGBA', (560, 1000), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 559, 999], 76, fill=(28, 28, 36))
        d.rounded_rectangle([22, 22, 537, 977], 58, fill=(96, 120, 220))
        d.polygon([(22, 600), (537, 380), (537, 920), (22, 920)], fill=(130, 96, 210))
        d.rounded_rectangle([210, 40, 350, 72], 16, fill=(28, 28, 36))
        cols = [(255, 110, 110), (255, 190, 70), (90, 210, 130), (90, 180, 255), (255, 130, 210), (250, 250, 250), (120, 230, 220), (255, 150, 80), (190, 150, 255)]
        for k, c in enumerate(cols):
            x, y = 66 + (k % 3) * 154, 150 + (k // 3) * 180
            d.rounded_rectangle([x, y, x + 120, y + 120], 30, fill=c)
            if k == 4:
                d.polygon([(x + 60, y + 26), (x + 72, y + 52), (x + 98, y + 60), (x + 72, y + 70), (x + 60, y + 96), (x + 48, y + 70), (x + 22, y + 60), (x + 48, y + 52)], fill=(255, 255, 255))
            else:
                d.ellipse([x + 36, y + 36, x + 84, y + 84], fill=(255, 255, 255, 220))
        d.rounded_rectangle([190, 940, 370, 952], 6, fill=(255, 255, 255))
        _B['phone'] = im
    return _B['phone']


def laptop_sp():
    if 'lap' not in _B:
        im = Image.new('RGBA', (980, 700), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([110, 0, 870, 520], 30, fill=(52, 54, 66))
        d.rectangle([140, 30, 840, 490], fill=(16, 24, 34))
        rng = np.random.default_rng(2)
        for k in range(11):
            y = 56 + k * 38
            x = 170 + int(rng.integers(0, 4)) * 40
            for q in range(int(rng.integers(2, 5))):
                w = int(rng.integers(50, 150))
                if x + w > 810:
                    break
                d.rounded_rectangle([x, y, x + w, y + 18], 8, fill=[(110, 230, 150), (120, 180, 255), (255, 200, 100), (240, 130, 180)][int(rng.integers(0, 4))])
                x += w + 18
        d.polygon([(110, 520), (870, 520), (980, 650), (0, 650)], fill=(176, 182, 196))
        d.polygon([(170, 540), (810, 540), (868, 606), (112, 606)], fill=(70, 74, 88))
        d.rounded_rectangle([0, 646, 980, 680], 16, fill=(120, 126, 142))
        _B['lap'] = im
    return _B['lap']


def guitar(img, x, y, rot):
    if 'gtr' not in _B:
        im = Image.new('RGBA', (760, 760), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([330, 356, 700, 404], fill=(90, 56, 36), outline=INK, width=6)
        d.polygon([(690, 336), (752, 350), (752, 410), (690, 424)], fill=(30, 26, 34))
        d.polygon([(20, 170), (200, 300), (400, 330), (400, 430), (200, 460), (20, 590), (130, 380)], fill=(226, 36, 46), outline=INK)
        d.line([(20, 170), (200, 300), (400, 330), (400, 430), (200, 460), (20, 590), (130, 380), (20, 170)], fill=INK, width=9, joint='curve')
        for x0 in (230, 310):
            d.rectangle([x0, 340, x0 + 26, 420], fill=(20, 18, 24))
        for k in range(4):
            d.line([(190, 362 + 12 * k), (700, 362 + 12 * k)], fill=(230, 230, 236), width=3)
        _B['gtr'] = im
    put(img, _B['gtr'], x, y, 1.0, rot)


class S7(_X):
    punch = 0.1

    def tms(self):
        return W_(self, 'No', 1) - 0.06, W_(self, 'Just') - 0.05

    def shots(self):
        a, b = self.tms()
        return [(0.0, 1.05, 1.12, CX, 1080), (a, 1.05, 1.12, CX, 1080), (b, 1.02, 1.14, CX, 1130)]

    def hits_(self):
        return (W_(self, 'metal'),)

    def events(self):
        a, b = self.tms()
        return [(0.02, 'swipe', 0.3), (W_(self, 'app') - 0.02, 'buzzer', 0.35), (a, 'swipe', 0.3), (W_(self, 'computer') - 0.02, 'buzzer', 0.35),
                (b, 'riser', 0.35), (W_(self, 'metal') - 0.03, 'boom', 0.6), (W_(self, 'metal') + 0.02, 'party', 0.4)]

    def plate(self):
        return rays_plate((60, 120, 210), (78, 142, 228), 22, CX, 1080)

    def dyn(self, img, t):
        a, b = self.tms()
        if t < a:
            u = ease_back(u_(t, 0, 0.2), 1.8)
            put(img, phone_sp(), CX, 1010, max(0.05, u), -6 + 3 * math.sin(t * 8))
            xmark(img, CX, 1010, t, W_(self, 'app') - 0.04, 330)
            return
        if t < b:
            img.paste(rays_plate_c((210, 130, 50), (226, 150, 66)), (0, 0))
            u = ease_back(u_(t, a, 0.2), 1.8)
            put(img, laptop_sp(), CX, 1010, max(0.05, u), 4 + 2 * math.sin(t * 8))
            xmark(img, CX, 1000, t, W_(self, 'computer') - 0.04, 330)
            return
        img.paste(stage_metal_plate(), (0, 0))
        me = W_(self, 'metal')
        rock = t >= me
        bang = math.sin((t - me) * 20) if rock else 0
        # flames
        for x in (110, 330, 980, 1190):
            fire(img, x, 1830, t + x, 1.5 if rock else 0.8)
        # the strip: a tall bendy rocker with long hair and a guitar
        base = (CX, 1800)
        tip = (CX + 60 + 70 * bang, 640 + 30 * abs(bang))
        pts = bez(base, (CX + 150 - 60 * bang, 1200), tip, 26)
        d = ImageDraw.Draw(img)
        thick(d, pts, 150, INK)
        thick(d, [(x - 33, y) for x, y in pts], 66, (214, 128, 72))
        thick(d, [(x + 33, y) for x, y in pts], 66, (190, 198, 212))
        hx, hy = pts[-4]
        # hair
        for k in range(9):
            a0 = -1.25 + k * 0.31
            sw = 50 * math.sin(t * 20 + k * 0.5) if rock else 8 * math.sin(t * 5 + k)
            x1 = hx + math.sin(a0) * 190 + sw
            y1 = hy + 190 + 60 * math.cos(a0) - 70 * abs(bang)
            thick(d, bez((hx + math.sin(a0) * 80, hy - 90), (hx + math.sin(a0) * 220, hy + 20), (x1, y1), 10), 40, (44, 30, 34))
        d.ellipse([hx - 118, hy - 110, hx + 118, hy + 118], fill=(224, 228, 236), outline=INK, width=9)
        d.chord([hx - 122, hy - 126, hx + 122, hy + 60], 180, 360, fill=(44, 30, 34))
        d.rectangle([hx - 122, hy - 46, hx + 122, hy - 14], fill=(214, 40, 50))
        obj_face(d, hx, hy + 26, 32, 'cool' if not rock else 'joy', (0, 0), rock, cheeks=False)
        guitar(img, CX + 30 + 20 * bang, 1180, 24 + 8 * bang)
        # crowd hands
        for k in range(9):
            x = 60 + k * 148
            y = 2070 - (60 * abs(math.sin(t * 10 + k)) if rock else 0)
            d.rounded_rectangle([x - 34, y, x + 34, PH + 20], 30, fill=(16, 8, 14))
            d.rounded_rectangle([x - 34, y - 80, x - 14, y + 30], 10, fill=(16, 8, 14))
            d.rounded_rectangle([x + 14, y - 80, x + 34, y + 30], 10, fill=(16, 8, 14))
        if rock:
            for k in range(4):
                bolt(d, (190, 1110, 230, 1070)[k], (640, 620, 1010, 1010)[k], 300 + 40 * math.sin(t * 30 + k), (255, 232, 80))


def rays_plate_c(a, b):
    k = ('rp', a, b)
    if k not in _B:
        _B[k] = rays_plate(a, b, 22, CX, 1080)
    return _B[k]


# 8 ----------------------------------------------------------- And old-school mini lights are wired in one long line, so one bulb rules them all.
class S8(_X):
    def tms(self):
        return W_(self, 'are') - 0.05, W_(self, 'long') - 0.05, W_(self, 'so') - 0.08, W_(self, 'rules') - 0.06

    def shots(self):
        a, l, s_, r = self.tms()
        return [(0.0, 1.06, 1.14, CX, 1130), (a, 1.0, 1.06, CX, 1152), (l, 1.28, 1.36, CX, 960), (s_, 1.02, 1.08, CX, 1120), (r, 1.10, 1.24, CX, 1020)]

    def events(self):
        a, l, s_, r = self.tms()
        return [(0.02, 'swipe', 0.3), (0.16, 'pop', 0.3), (a, 'swipe', 0.3), (a + 0.1, 'rattle', 0.35), (l, 'squeak', 0.25), (l + 0.55, 'thud', 0.4), (s_, 'swipe', 0.3),
                (W_(self, 'bulb') - 0.03, 'pop', 0.35), (r, 'party', 0.45), (r + 0.1, 'bigpop', 0.4), (W_(self, 'all') - 0.02, 'chime', 0.4)]

    def plate(self):
        return room_plate()

    def dyn(self, img, t):
        a, l, s_, r = self.tms()
        if t < a:
            # grandma tangled in a string of lights
            put_tree(img, 1080, 1980, True, 0.7)
            an = P(img, GRAN, 560, 2180, t, expr='happy', talk=talk_frame(t), arm_l=120, arm_r=120, scale=1.12)
            hat_on(img, an, 1.12)
            d = ImageDraw.Draw(img)
            for row in range(3):
                y0 = 1290 + row * 150
                pts = bez((330, y0 - 20), (560, y0 + 130), (800, y0 - 40), 16)
                d.line(pts, fill=(18, 60, 40), width=10, joint='curve')
                for q in range(1, 16, 3):
                    c = LCOL[(q + row) % 6]
                    glow_at(img, pts[q][0], pts[q][1] + 14, 60, c, 0.7)
                    ImageDraw.Draw(img).ellipse([pts[q][0] - 15, pts[q][1] - 4, pts[q][0] + 15, pts[q][1] + 34], fill=lt(c, 0.35))
            return
        if t < s_:
            img.paste(bokeh_plate('#0F1838', '#22163A', 19), (0, 0))
            # one long zig-zag line of bulbs with the spark running along it
            rows = [(680, 1), (1010, -1), (1340, 1), (1740, -1), (2070, 1)]
            path = [(-60, 680), (1130, 680), (1200, 845), (1130, 1010), (170, 1010), (96, 1175), (170, 1340), (1130, 1340), (1200, 1540), (1130, 1740), (170, 1740), (96, 1905), (170, 2070), (PW + 60, 2070)]
            big_wire(img, path, 20)
            stop = t >= l + 0.5
            for (y, dr) in rows:
                for k in range(5):
                    x = 220 + k * 215
                    red = (y == 1010 and k == 2)
                    c = LCOL[(k + (y // 300)) % 6]
                    if not stop:
                        glow_at(img, x, y - 120, 130, (255, 200, 110) if red else c, 0.6)
                    put(img, mini_bulb(270 if red else 236, tip=red, glass=None if red else c, lit=0 if stop else 1, face=('smug' if stop else 'happy') if red else None), x, y - (122 if red else 104))
            q = u_(t, a, (l + 0.5) - a)
            seg = [0]
            for p0, p1 in zip(path, path[1:]):
                seg.append(seg[-1] + math.hypot(p1[0] - p0[0], p1[1] - p0[1]))
            goal = seg[4] - (840 - 170)
            dist = 200 + (goal - 200) * q
            i = max(j for j in range(len(seg) - 1) if seg[j] <= dist)
            v = (dist - seg[i]) / (seg[i + 1] - seg[i])
            x, y = path[i][0] + (path[i + 1][0] - path[i][0]) * v, path[i][1] + (path[i + 1][1] - path[i][1]) * v
            spark_guy(img, x, y + 6, t, 0.74, 'happy' if not stop else 'scared', not stop)
            if stop:
                night(img, 0.30)
            return
        # throne room
        img.paste(throne_plate(), (0, 0))
        on = blink(t, s_, 0.8)
        bow = ease_out(u_(t, r, 0.3))
        for k, (x, y, s) in enumerate(((150, 1610, 0.78), (330, 1760, 0.95), (1146, 1610, 0.78), (966, 1760, 0.95))):
            sd = 1 if x < CX else -1
            c = LCOL[(k * 2 + 1) % 6]
            if on:
                glow_at(img, x, y - 330 * s, 230 * s, c, 0.6)
            put(img, mini_bulb(int(500 * s), tip=False, glass=c, lit=1 if on else 0, face='joy' if on else 'sleep'), x + sd * 40 * bow, y - 240 * s + 40 * bow, 1.0, -sd * 34 * bow)
        hop = 24 * abs(math.sin(t * 6))
        glow_at(img, CX, 960, 560, (255, 220, 110), 0.5 if on else 0.2)
        put(img, mini_bulb(860, face='cool' if t >= r else 'happy', lit=1 if on else 0), CX, 1080 - hop)
        cu = u_(t, r, 0.22)
        if cu > 0:
            put(img, crown_sp(250), CX, 660 - hop - 380 * (1 - cu) ** 2, 1.0, 5 * math.sin(t * 5))
            confetti(img, t, r + 0.1, 60, 8, CX, 700, 700)


from scenes import cached
from scenes import finish_plate


@cached
def throne_plate():
    arr = vgrad(PW, PH, [(0, '#2B1B4E'), (0.6, '#55306E'), (1, '#2A1636')])
    im = to_img(arr).convert('RGBA')
    d = ImageDraw.Draw(im)
    for x in (60, 1000):
        d.rectangle([x, 260, x + 236, 1500], fill=(168, 38, 56))
        for k in range(4):
            d.line([(x + 30 + k * 58, 270), (x + 30 + k * 58, 1490)], fill=(134, 26, 44), width=14)
        d.polygon([(x, 1500), (x + 118, 1590), (x + 236, 1500)], fill=(168, 38, 56))
        d.rectangle([x - 14, 236, x + 250, 276], fill=(230, 186, 80))
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            rr = 62 if k % 2 == 0 else 28
            pts.append((x + 118 + math.cos(a) * rr, 640 + math.sin(a) * rr))
        d.polygon(pts, fill=(240, 200, 90))
    # window glow
    d.pieslice([400, 200, 896, 696], 180, 360, fill=(120, 150, 220))
    d.rectangle([400, 448, 896, 1300], fill=(120, 150, 220))
    for x in (520, 648, 776):
        d.line([(x, 210), (x, 1300)], fill=(74, 50, 104), width=14)
    for y in (560, 800, 1040):
        d.line([(400, y), (896, y)], fill=(74, 50, 104), width=14)
    d.rectangle([0, 1500, PW, PH], fill=(96, 66, 110))
    for k in range(-8, 9):
        d.line([(CX + k * 90, 1500), (CX + k * 260, PH)], fill=(78, 52, 92), width=6)
    # steps + carpet
    for k, w in enumerate((520, 660, 800)):
        y = 1500 + k * 80
        d.rounded_rectangle([CX - w / 2, y, CX + w / 2, y + 90], 14, fill=lt((160, 140, 180), 0.1 * (2 - k)), outline=(90, 70, 110), width=5)
    d.polygon([(CX - 150, 1500), (CX + 150, 1500), (CX + 330, PH), (CX - 330, PH)], fill=(196, 40, 56))
    d.polygon([(CX - 130, 1500), (CX - 112, 1500), (CX - 284, PH), (CX - 312, PH)], fill=(240, 200, 90))
    d.polygon([(CX + 130, 1500), (CX + 112, 1500), (CX + 284, PH), (CX + 312, PH)], fill=(240, 200, 90))
    return finish_plate(im, 0.38, 37)


# 9 ----------------------------------------------------------- Just don't try it on LEDs.
def led_bulb(h, lit=True):
    key = ('led', h, lit)
    if key not in _B:
        im = Image.new('RGBA', (int(h * 0.6), h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        w = h * 0.6
        c = (150, 205, 255) if lit else (130, 150, 176)
        d.polygon([(w * 0.5, 0), (w * 0.94, h * 0.2), (w * 0.86, h * 0.58), (w * 0.14, h * 0.58), (w * 0.06, h * 0.2)], fill=c)
        d.polygon([(w * 0.5, 0), (w * 0.06, h * 0.2), (w * 0.34, h * 0.24)], fill=lt(c, 0.5))
        d.polygon([(w * 0.5, 0), (w * 0.34, h * 0.24), (w * 0.66, h * 0.24)], fill=lt(c, 0.75))
        d.polygon([(w * 0.34, h * 0.24), (w * 0.66, h * 0.24), (w * 0.60, h * 0.58), (w * 0.40, h * 0.58)], fill=lt(c, 0.6))
        d.polygon([(w * 0.94, h * 0.2), (w * 0.66, h * 0.24), (w * 0.60, h * 0.58), (w * 0.86, h * 0.58)], fill=dk(c, 0.82))
        d.polygon([(w * 0.10, h * 0.56), (w * 0.90, h * 0.56), (w * 0.72, h), (w * 0.28, h)], fill=(240, 242, 246), outline=(170, 176, 190))
        _B[key] = im
    return _B[key]


class S9(_X):
    def tms(self):
        return W_(self, 'try') - 0.04, W_(self, 'LEDs') - 0.05

    def shots(self):
        a, b = self.tms()
        return [(0.0, 1.05, 1.1, CX, 1100), (a, 1.12, 1.18, CX, 1060), (b, 1.05, 1.0, CX, 1130)]

    def events(self):
        a, b = self.tms()
        return [(0.02, 'swipe', 0.3), (0.2, 'pop', 0.3), (a, 'tick', 0.4), (a + 0.2, 'tick', 0.4), (b, 'buzzer', 0.4), (b + 0.35, 'trombone', 0.35)]

    def plate(self):
        return bokeh_plate('#0C2140', '#102C52', 27)

    def dyn(self, img, t):
        a, b = self.tms()
        big_wire(img, [(-40, 1420), (PW + 40, 1420)], 30, (210, 214, 224))
        for x in (130, 390, 906, 1166):
            glow_at(img, x, 1160, 230, (140, 200, 255), 0.75)
            put(img, led_bulb(400), x, 1200)
        # our hero tries to join in
        k = ease_out(u_(t, 0.05, 0.25))
        wig = 9 * math.sin(t * 34) if a <= t < b else 0
        ex = 'happy' if t < a else ('sad' if t < b else 'sad')
        put(img, mini_bulb(680, face=ex, look=(0.3 * math.sin(t * 3), -0.3)), CX + wig, 1080 - 500 * (1 - k), 1.0, wig * 0.6)
        if a <= t < b:
            d = ImageDraw.Draw(img)
            for q in range(3):
                sp = outlined('?', 150, (255, 236, 90), 9)
                put(img, sp, CX - 260 + q * 260, 640 + 30 * math.sin(t * 7 + q), 1.0, -14 + 14 * q)
        an = P(img, TEEN, CX, 2640, t, expr='think' if t < b else 'sad', arm_l=62 if t < b else 78, arm_r=62 if t < b else 78, scale=1.0)
        hat_on(img, an, 1.0)
        if t >= b:
            xmark(img, CX, 1010, t, b, 360)


# 10 ---------------------------------------------------------- So if you find one in the box...
@cached
def attic_plate():
    im = Image.new('RGBA', (PW, PH), (96, 70, 56))
    d = ImageDraw.Draw(im)
    for k in range(12):
        c = (108, 78, 60) if k % 2 else (98, 70, 54)
        d.rectangle([k * 110, 0, k * 110 + 108, 1660], fill=c)
        d.line([(k * 110, 0), (k * 110, 1660)], fill=(74, 52, 40), width=5)
    d.polygon([(0, 0), (260, 0), (0, 620)], fill=(70, 50, 40))
    d.polygon([(PW, 0), (PW - 260, 0), (PW, 620)], fill=(70, 50, 40))
    d.ellipse([470, 180, 830, 540], fill=(230, 224, 212))
    d.ellipse([496, 206, 804, 514], fill=(40, 58, 110))
    d.ellipse([690, 260, 750, 320], fill=(250, 244, 214))
    d.line([(650, 206), (650, 514)], fill=(230, 224, 212), width=14)
    d.line([(496, 360), (804, 360)], fill=(230, 224, 212), width=14)
    # shelf with ornaments boxes
    d.rectangle([0, 1040, 330, 1066], fill=(130, 90, 58))
    for k, (x, w, h, c) in enumerate(((20, 130, 120, (190, 60, 66)), (170, 140, 160, (70, 130, 96)))):
        d.rectangle([x, 1040 - h, x + w, 1040], fill=c)
        d.rectangle([x - 6, 1040 - h, x + w + 6, 1040 - h + 30], fill=lt(c, 0.15))
    d.rectangle([980, 940, PW, 966], fill=(130, 90, 58))
    for k in range(3):
        c = LCOL[k * 2 % 6]
        d.ellipse([1000 + k * 96, 852, 1086 + k * 96, 940], fill=c)
        d.ellipse([1020 + k * 96, 868, 1040 + k * 96, 890], fill=lt(c, 0.7))
    wood_floor(d, 1660, (132, 92, 62))
    return finish_plate(im, 0.45, 41)


def lights_box(w=780):
    if 'lbox' not in _B:
        h = int(w * 0.62)
        im = Image.new('RGBA', (w + 260, h + 200), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = (196, 148, 96)
        x0, y0 = 130, 170
        d.polygon([(x0, y0), (x0 - 120, y0 - 120), (x0 + 150, y0 - 90), (x0 + 200, y0)], fill=lt(c, 0.1), outline=dk(c, 0.6))
        d.polygon([(x0 + w, y0), (x0 + w + 120, y0 - 120), (x0 + w - 150, y0 - 90), (x0 + w - 200, y0)], fill=lt(c, 0.1), outline=dk(c, 0.6))
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=c)
        d.rectangle([x0, y0, x0 + w, y0 + 26], fill=dk(c, 0.72))
        d.rectangle([x0 + w * 0.8, y0, x0 + w, y0 + h], fill=dk(c, 0.88))
        f = jfont(130)
        for q, txt in enumerate(('XMAS', 'LIGHTS')):
            d.text((x0 + w / 2 - f.getlength(txt) / 2, y0 + 70 + q * 140), txt, font=f, fill=(74, 48, 32))
        _B['lbox'] = im
    return _B['lbox']


class S10(_X):
    def tms(self):
        return W_(self, 'find') - 0.02, W_(self, 'box') - 0.06

    def shots(self):
        a, b = self.tms()
        return [(0.0, 1.02, 1.12, CX, 1200), (a, 1.1, 1.16, CX, 1080), (b, 1.10, 1.14, 700, 1150)]

    def events(self):
        a, b = self.tms()
        return [(0.02, 'swipe', 0.3), (0.1, 'rustle', 0.45), (a, 'bigpop', 0.4), (a + 0.08, 'chime', 0.35), (b, 'swipe', 0.3)]

    def plate(self):
        return attic_plate()

    def dyn(self, img, t):
        a, b = self.tms()
        if t < b:
            bx = lights_box()
            floor_shadow(img, CX, 2075, 480, 0.4)
            jig = 7 * math.sin(t * 40) if t < a else 0
            if t >= a:
                k = ease_back(u_(t, a, 0.26), 1.9)
                glow_at(img, CX, 1000, 560, (255, 220, 120), 0.5)
                put(img, mini_bulb(800, face='joy', look=(0, 0)), CX, 1600 - 500 * k, 1.0, 7 * math.sin(t * 9))
                twinkles(img, CX, 960, 430, t, 9, 4)
            # tangled wires peeking out
            d = ImageDraw.Draw(img)
            for q in range(5):
                x0 = 330 + q * 130
                pts = bez((x0, 1620), (x0 + 60, 1490 - 30 * (q % 2)), (x0 + 130, 1620), 12)
                d.line(pts, fill=(24, 80, 52), width=12, joint='curve')
                c = LCOL[q % 6]
                d.ellipse([pts[6][0] - 18, pts[6][1] - 34, pts[6][0] + 18, pts[6][1] + 10], fill=c, outline=INK, width=4)
            paste_at(img, bx, int(CX - bx.width / 2 + jig), 1420)
            return
        # back to the living room: she is about to toss it again (loops into the first shot)
        img.paste(room_plate(), (0, 0))
        put_tree(img, 250, 1900, True, 0.62)
        tc = trash_can(430)
        floor_shadow(img, 960, 1560 + tc.height - 10, 260, 0.4)
        paste_at(img, tc, int(960 - tc.width / 2), 1560)
        k = ease_in_out(u_(t, b, self.dur - b))
        an = P(img, TEEN, 300, 2150, t, expr='think' if k < 0.45 else 'happy', arm_l=20, arm_r=150 - 38 * k, scale=0.92, look_dir=1)
        hat_on(img, an, 0.92)
        put(img, mini_bulb(720, face='happy' if k < 0.5 else 'scared', look=(-0.7, 0.2)), 590 + 50 * k, 960 + 50 * k, 1.0, 10 + 14 * k)


SCENES = [S0, S1, S2, S3, S4, S5, S6, S7, S8, S9, S10]

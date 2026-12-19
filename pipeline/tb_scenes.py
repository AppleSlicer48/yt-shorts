"""Were Tea Bags Invented by Accident? - scenes (10 sentences, fast pacing: 3-6 shots per sentence)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX
from scenes import Sc, put, floor_shadow, xmark, sparks, ering, arrow, sweat, wx
from dh_scenes import D, pop_u, outline_word
from dh_assets import P, u_, soft_light, shade_rect, thought_bubble, number_chip, burst_stars, check_d, GOLD, REDC
from kk_assets import rays_cached, confetti, pop_text, Ov
from tb_assets import *
from cartoon import talk_frame

BLUE = (70, 150, 230)


def rays(img, t, c1=(255, 214, 90), c2=(255, 170, 120), cy=1150):
    fr = rays_cached(c1, c2, 22, 648, cy)
    img.paste(fr[int(t * 12) % len(fr)])


class T_(D):
    """tea-bag scene base: shot index helper + per-shot set plates"""
    def k(self, t):
        sh = self.shots()
        k = 0
        for i, s in enumerate(sh):
            if t >= s[0]:
                k = i
        return k

    def plate(self):
        return self.sets[0][1]().copy()


def S_kitchen():
    return kitchen_tea_plate()


def S_shop():
    def mk():
        im = shop_plate().copy()
        shop_counter(im, 1620)
        return im
    return cache('S_shop', mk)


def S_shop_bare():
    def mk():
        im = shop_plate().copy()
        shop_counter(im, 1620, items=False)
        return im
    return cache('S_shop_bare', mk)


def S_parlor():
    def mk():
        im = parlor_plate().copy()
        lace_table(im, 1640)
        return im
    return cache('S_parlor', mk)


def S_parlor_floor():
    return parlor_plate()


def S_street():
    return street1908_plate()


def S_stage():
    return stage_plate()


def S_desk():
    return desk_tea_plate()


# ================================================================ 0
# Wait, were tea bags really invented by accident?
MUG0 = (540, 1780, 440)      # cx, cy, w
BAG0 = (520, 700, 380, 140)  # tag-top x, y, bag w, string


def kitchen_bag(sc, img, t, ring_t=-0.3, arrow_t=-0.1, drop_t=None, expr='shocked', talk=False, teen=True, arm=None):
    mx, my, mw = MUG0
    tea = 0.0
    bx, by, bw, bs = BAG0
    if drop_t is not None and t >= drop_t:
        u = u_(t, drop_t, 0.28)
        fall = 900 * u * u
        tea = 0.45 + 0.45 * ease_out(u_(t, drop_t + 0.25, 1.2))
    else:
        fall = 0
        tea = 0.45
    # mug (behind the bag bottom when the bag is inside)
    floor_shadow(img, mx, my + 175, 330, 0.3)
    put(img, mug_sp(mw, tea), mx + 60, my)
    steam_ov(img, mx, my - 230, t, 3, 260, 0.55)
    sw = 4 * math.sin(t * 2.6)
    if drop_t is None or t < drop_t + 0.28:
        if drop_t is not None and t >= drop_t:
            # string snapped: bag falls straight down into the mug
            c = put_teabag(img, bx, by + fall, bw, bs, 0, alpha=1.0)
        else:
            c = put_teabag(img, bx, by + 10 * math.sin(t * 3), bw, bs, sw)
        cx, cy = c
        if drop_t is None or t < drop_t:
            d = ImageDraw.Draw(img)
            ph = (t * 1.8) % 1
            dy = cy + bw * 0.56 + ph * 220
            d.ellipse([cx - 12, dy - 18, cx + 12, dy + 12], fill=(170, 110, 60))
        if ring_t is not None and (drop_t is None or t < drop_t):
            ering(img, cx, cy + 20, bw * 0.62, bw * 0.78, t, ring_t, col=REDC, width=18)
    else:
        # inside the mug: tag hanging over the rim
        d = ImageDraw.Draw(img)
        d.line([(mx - 40, my - 170), (mx - 130, my - 60)], fill=(250, 250, 245), width=6)
        d.rounded_rectangle([mx - 190, my - 70, mx - 90, my + 20], 8, fill=(214, 64, 70), outline=(160, 40, 48), width=4)
        splash_ov(img, mx, my - 180, t, drop_t + 0.26, 20, 300)
        cx, cy = mx, my - 170
    if teen:
        sc2 = 1.0
        an = P(img, TEEN, 1050, sc.fl(t, 760, sc2), t, expr, talk=talk, arm_l=arm if arm is not None else 105 + 6 * math.sin(t * 7),
               arm_r=25, scale=sc2, look_dir=-1)
        hx, hy = an['hand_l']
        if drop_t is None or t < drop_t:
            arrow(img, hx - 30, hy - 10, cx + bw * 0.45, cy, t, arrow_t, col=GOLD)
    return cx, cy


class Q0(T_):
    punch = 0.0
    sets = [(0.0, S_kitchen)]

    @property
    def punches(self):
        return ['tea', 'really', 'invented', 'accident']

    def shots(self):
        return [(0.0, 1.12, 1.2, 600, 1213),
                (self.T('tea', d=0.07), 1.55, 1.65, 540, 1130),
                (self.T('invented', d=0.08), 1.85, 1.92, 1040, 900),
                (self.T('accident', d=0.12), 1.2, 1.24, 620, 1500)]

    def events(self):
        return [(0.0, 'thud', 0.45), (0.03, 'bigpop', 0.35), (self.T('tea', d=0.08), 'whoosh', 0.3),
                (self.T('really'), 'pop', 0.3), (self.T('invented', d=0.09), 'swipe', 0.3),
                (self.T('accident', d=0.13), 'whoosh', 0.28), (self.T('accident') + 0.18, 'splat', 0.4)]

    def dyn(self, img, t):
        k = self.k(t)
        ac = self.T('accident', d=0.12)
        if k <= 1:
            kitchen_bag(self, img, t, expr='shocked' if t < 0.45 else 'think')
            if k == 1:
                # leaves sparkle through the paper
                sparks(img, 520, 1350, t, self.T('really'), 10, 220)
        elif k == 2:
            kitchen_bag(self, img, t, ring_t=None, arrow_t=99, expr='shocked', talk=talk_frame(t), arm=150 + 10 * math.sin(t * 9))
        else:
            kitchen_bag(self, img, t, drop_t=ac + 0.1, expr='shocked' if t < ac + 0.4 else 'nervous', arm=160)


# ================================================================ 1
# Most people guess somebody designed them on purpose.
INVENTOR = dict(PRESETS['scientist'])


def blueprint(img, cx, cy, w, h, prog, t):
    d = ImageDraw.Draw(img)
    d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(40, 90, 170), outline=(230, 240, 255), width=6)
    for x in range(int(cx - w / 2), int(cx + w / 2), 40):
        d.line([(x, cy - h / 2), (x, cy + h / 2)], fill=(60, 110, 190), width=2)
    for y in range(int(cy - h / 2), int(cy + h / 2), 40):
        d.line([(cx - w / 2, y), (cx + w / 2, y)], fill=(60, 110, 190), width=2)
    # tea bag outline being drafted
    bw, bh = w * 0.34, h * 0.5
    x0, y0 = cx - bw / 2 - w * 0.08, cy - bh / 2 + h * 0.08
    pts = [(x0, y0), (x0 + bw, y0), (x0 + bw, y0 + bh), (x0, y0 + bh), (x0, y0)]
    per = 4 * clamp01(prog * 1.4)
    seg = int(per)
    tip = pts[0]
    for i in range(min(seg, 4)):
        d.line([pts[i], pts[i + 1]], fill=(240, 248, 255), width=7)
        tip = pts[i + 1]
    if seg < 4:
        fr = per - seg
        a, b = pts[seg], pts[seg + 1]
        tip = (a[0] + (b[0] - a[0]) * fr, a[1] + (b[1] - a[1]) * fr)
        d.line([a, tip], fill=(240, 248, 255), width=7)
    if prog > 0.72:
        u = clamp01((prog - 0.72) / 0.28)
        d.line([(x0 + bw / 2, y0), (x0 + bw / 2, y0 - h * 0.25 * u)], fill=(240, 248, 255), width=5)
        if u > 0.9:
            d.rectangle([x0 + bw / 2 - 30, y0 - h * 0.25 - 50, x0 + bw / 2 + 30, y0 - h * 0.25], outline=(240, 248, 255), width=5)
        rng = np.random.default_rng(3)
        for j in range(int(40 * u)):
            lx = x0 + 20 + rng.random() * (bw - 40)
            ly = y0 + bh * 0.4 + rng.random() * bh * 0.5
            d.ellipse([lx - 7, ly - 5, lx + 7, ly + 5], outline=(240, 248, 255), width=3)
        # dimension arrows
        d.line([(x0, y0 + bh + 30), (x0 + bw, y0 + bh + 30)], fill=(250, 220, 120), width=4)
        d.line([(x0 + bw + 30, y0), (x0 + bw + 30, y0 + bh)], fill=(250, 220, 120), width=4)
    # gear doodle
    gx, gy, gr = cx + w * 0.3, cy - h * 0.22, w * 0.09
    for a in range(8):
        aa = a * math.pi / 4 + t
        d.line([(gx, gy), (gx + math.cos(aa) * gr * 1.3, gy + math.sin(aa) * gr * 1.3)], fill=(230, 240, 255), width=14)
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(40, 90, 170), outline=(230, 240, 255), width=6)
    return tip


class Q1(T_):
    sets = [(0.0, S_kitchen)]

    @property
    def punches(self):
        return ['guess', 'designed', 'purpose']

    def shots(self):
        return [(0.0, 1.0, 1.06, 648, 1150),
                (self.T('somebody', d=0.06), 1.2, 1.26, 648, 1150),
                (self.T('designed', d=0.05), 1.6, 1.7, 560, 1060),
                (self.T('purpose', d=0.1), 1.75, 1.8, 900, 940)]

    def events(self):
        return self.cut_events() + [(self.T('people'), 'pop', 0.3), (self.T('guess'), 'bloop', 0.35),
                                    (self.T('designed'), 'rustle', 0.35), (self.T('purpose'), 'ding', 0.35)]

    def dyn(self, img, t):
        k = self.k(t)
        gs = self.T('guess')
        ds = self.T('designed', d=0.05)
        # two teens in the kitchen, thought bubble above
        sh = 20 * abs(math.sin(t * 5))
        if k == 0:
            P(img, TEEN, 330, self.fl(t, 1520, 1.2), t, 'think', arm_l=100 + sh, arm_r=120, scale=1.2, look_dir=1, bob=1.5)
            P(img, FRIEND, 960, self.fl(t, 1530, 1.2), t, 'think', talk=talk_frame(t), arm_l=110, arm_r=100 + sh, scale=1.2, look_dir=-1, phase=1.2)
        if k in (1, 2):
            workshop(self, img, t, ds)
            return
        u = thought_bubble(img, 648, 820, 1000, 760, t, gs - 0.25 if k == 0 else -1, tail=(400, 1300))
        if u > 0.3 and k < 3:
            s = min(1.0, u)
            bp_c = (600, 850)
            tip = blueprint(img, bp_c[0], bp_c[1], 520 * s, 380 * s, u_(t, ds, 0.9) if t >= ds else 0.0, t)
            an = P(img, INVENTOR, 900, 1080 if k < 2 else 1100, t, 'think' if t < ds else 'happy', arm_l=120, arm_r=20,
                   scale=0.42 * s, look_dir=-1, shadow=False)
            if t >= ds:
                put(img, pencil_sp(150), tip[0] + 30, tip[1] - 50, 1.0, -30)
        if k == 3:
            rays(img, t, (140, 200, 250), (110, 175, 240))
            an = P(img, FRIEND, self.px(t, 560), self.fl(t, 640, 1.25), t, 'proud', talk=talk_frame(t), arm_l=20, arm_r=170, scale=1.25)
            hx, hy = an['hand_r']
            put(img, blueprint_mini(), hx - 60, hy + 60, 1.0, 8 * math.sin(t * 6))


def bubble_frame():
    def mk():
        im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        m = Image.new('L', (PW, PH), 255)
        md = ImageDraw.Draw(m)
        md.ellipse([-120, 260, PW + 120, PH - 260], fill=0)
        for k in range(26):
            a = k * 2 * math.pi / 26
            x, y = PW / 2 + math.cos(a) * (PW / 2 + 60), PH / 2 + math.sin(a) * (PH / 2 - 200)
            md.ellipse([x - 190, y - 190, x + 190, y + 190], fill=255)
        md.ellipse([-60, 330, PW + 60, PH - 330], fill=0)
        im.paste((255, 255, 255, 255), (0, 0), m)
        edge = m.filter(ImageFilter.FIND_EDGES)
        im.paste((60, 60, 70, 255), (0, 0), edge.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(7)))
        return im
    return cache('bubframe', mk)


def workshop(sc, img, t, ds):
    img.paste(S_desk())
    tip = blueprint(img, 600, 1000, 900, 700, 0.62 + 0.38 * u_(t, ds, 0.6) if t >= ds else 0.62 * u_(t, sc.T('somebody', d=0.06), 0.45), t)
    if t >= ds:
        put(img, pencil_sp(220), tip[0] + 50, tip[1] - 70, 1.0, -30)
    P(img, INVENTOR, 1080, 1950, t, 'think' if t < ds else 'happy', talk=False, arm_l=110 + 10 * math.sin(t * 8), arm_r=20,
      scale=0.95, look_dir=-1)
    put(img, teacup_sp(200, 0.9), 220, 1560)
    soft_edge(img)


def soft_edge(img):
    ov = cache('softedge', lambda: _soft_edge())
    paste_at(img, ov, 0, 0)


def _soft_edge():
    im = Image.new('RGBA', (PW, PH), (255, 255, 255, 0))
    m = Image.new('L', (PW, PH), 200)
    ImageDraw.Draw(m).ellipse([60, 200, PW - 60, PH - 200], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(90))
    im.putalpha(m)
    return im


def pencil_sp(L=150):
    def mk():
        im = Image.new('RGBA', (L, 30), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([20, 4, L - 22, 26], fill=(250, 200, 60), outline=(180, 130, 30), width=2)
        d.polygon([(20, 4), (0, 15), (20, 26)], fill=(235, 200, 160))
        d.polygon([(6, 12), (0, 15), (6, 18)], fill=(50, 50, 50))
        d.rectangle([L - 22, 4, L - 4, 26], fill=(240, 130, 150))
        return im
    return cache(('pencil', L), mk)


def blueprint_mini():
    def mk():
        im = Image.new('RGBA', (300, 230), (0, 0, 0, 0))
        tmp = Image.new('RGBA', (300, 230), (0, 0, 0, 0))
        blueprint(tmp, 150, 115, 290, 220, 1.0, 0.0)
        return tmp
    return cache('bpmini', mk)


# ================================================================ 2
# The famous story says in 1908, a New York tea importer mailed out samples in tiny silk bags.
def sully_counter(sc, img, t, x=700, head_oy=640, s=1.0, expr='happy', talk=False, arm_l=20, arm_r=20, look=0.0, look_d=SULLY):
    return P(img, look_d, x, sc.fl(t, head_oy, s), t, expr, talk=talk, arm_l=arm_l, arm_r=arm_r, scale=s, look_dir=look)


class Q2(T_):
    sets = [(0.0, S_street)]

    @property
    def punches(self):
        return ['famous', '1908', 'importer', 'samples', 'silk']

    def shots(self):
        return [(0.0, 1.05, 1.15, 648, 1250),
                (self.T('1908', d=0.06), 1.35, 1.42, 648, 760),
                (self.T('New', d=0.06), 1.05, 1.1, 648, 1100),
                (self.T('importer', d=0.08), 1.6, 1.66, 700, 980),
                (self.T('mailed', d=0.06), 1.45, 1.52, 640, 1420),
                (self.T('tiny', d=0.08), 2.3, 2.45, 640, 1320)]

    def events(self):
        return self.cut_events() + [(0.02, 'chime', 0.3), (self.T('1908'), 'bigpop', 0.35), (self.T('York'), 'ding', 0.3),
                                    (self.T('importer'), 'pop', 0.35), (self.T('mailed') + 0.15, 'rustle', 0.35),
                                    (self.T('samples') + 0.1, 'tape', 0.3), (self.T('silk'), 'chime', 0.35)]

    def dyn(self, img, t):
        k = self.k(t)
        if k <= 1:
            # 1908 street: people strolling, a horse-less street with cobbles
            sepia = 0
            for j, (look, x0, v, ph) in enumerate(((LADY, 200, 90, 0.0), (GENT, 1100, -110, 1.3), (GRAN, 640, 40, 2.1))):
                x = x0 + v * t
                P(img, look, x, 1900 if j != 2 else 1950, t, 'happy', talk=False, arm_l=15 + 15 * math.sin(t * 6 + ph),
                  arm_r=15 - 15 * math.sin(t * 6 + ph), scale=0.9, phase=ph, look_dir=1 if v > 0 else -1)
            if k == 1:
                put(img, number_chip('1908', 96), 648, self.py(t, 560), pop_u(t, self.T('1908', d=0.06)))
                sparks(img, 648, self.py(t, 560), t, self.T('1908'), 12, 300)
        elif k == 2:
            img.paste(S_shop())
            an = sully_counter(self, img, t, 700, 700, 0.95, 'happy', talk_frame(t), arm_l=20, arm_r=110 + 10 * math.sin(t * 8))
            put(img, tea_tin(150, (40, 90, 70), (240, 220, 160)), 300, 1520)
            put(img, tea_tin(130, (170, 40, 45), (240, 220, 160)), 450, 1540)
        elif k == 3:
            img.paste(S_shop())
            an = sully_counter(self, img, t, 700, 620, 1.0, 'proud', talk_frame(t), arm_l=20, arm_r=150)
            hx, hy = an['hand_r']
            put(img, silk_bag(150), hx, hy - 70, 1.0, 6 * math.sin(t * 5))
            put(img, number_chip('THOMAS SULLIVAN', 60), 648, self.py(t, 1470), pop_u(t, self.T('importer') + 0.1) * 0.95)
        elif k == 4:
            img.paste(S_shop())
            # counter close-up: bag goes into an envelope, envelopes fly into the mail sack
            put(img, mail_sack(380), 1010, 1450)
            mt = self.T('mailed', d=0.06)
            an = sully_counter(self, img, t, 420, 820, 1.0, 'happy', talk_frame(t), arm_l=40, arm_r=110)
            for j in range(4):
                st = mt + 0.18 + j * 0.28
                if t < st:
                    continue
                u = u_(t, st, 0.32)
                x = 600 + (980 - 600) * u
                y = 1520 - 360 * math.sin(math.pi * u) + (1380 - 1520) * u
                if u < 1:
                    put(img, letter_sp(170), x, y, 1.0, -30 * u + 10)
            put(img, letter_sp(190), 640, 1560, 1.0, -4)
            put(img, silk_bag(110), 640, 1490 + 40 * ((t * 3.6) % 1), 1.0)
            for j in range(3):
                put(img, silk_bag(90), 230 + j * 75, 1575)
        else:
            img.paste(S_shop_bare())
            # extreme close-up of a tiny silk bag in his palm
            an = sully_counter(self, img, t, 860, 520, 1.3, 'proud', False, arm_l=110, arm_r=20, look=-1)
            hx, hy = an['hand_l']
            put(img, silk_bag(300), 600, 1360 + 8 * math.sin(t * 4), 1.0, -4 + 3 * math.sin(t * 3))
            ering(img, 600, 1360, 210, 240, t, self.T('silk'), col=GOLD, width=14)
            sh = (t * 1.5) % 1
            soft_light(img, 520 + 160 * sh, 1330, 70, (255, 255, 255), 0.6)
            burst_stars(img, 600, 1300, t, self.T('silk'), 6, 230)


# ================================================================ 3
# He expected people to cut them open and pour out the leaves.
class Q3(T_):
    sets = [(0.0, S_shop)]

    @property
    def punches(self):
        return ['expected', 'cut', 'pour', 'leaves']

    def shots(self):
        return [(0.0, 1.1, 1.16, 650, 1050),
                (self.T('cut', d=0.06), 1.2, 1.28, 640, 1050),
                (self.T('pour', d=0.06), 1.3, 1.36, 560, 1080),
                (self.T('leaves', d=0.1), 1.7, 1.75, 900, 920)]

    def events(self):
        return self.cut_events() + [(self.T('expected'), 'bloop', 0.35), (self.T('cut') + 0.05, 'crack', 0.3),
                                    (self.T('open'), 'crack', 0.25), (self.T('pour') + 0.05, 'rattle', 0.35), (self.T('leaves'), 'ding', 0.3)]

    def dyn(self, img, t):
        k = self.k(t)
        ct = self.T('cut', d=0.06)
        pt = self.T('pour', d=0.06)
        lv = self.T('leaves', d=0.1)
        if k in (1, 2):
            imagine_table(self, img, t, ct, pt)
        elif k < 3:
            an = sully_counter(self, img, t, 950, 760 if k == 0 else 1300, 0.95, 'think' if t < ct else 'happy', talk_frame(t) and k == 0,
                               arm_l=120, arm_r=20, look=-1)
            u = thought_bubble(img, 560, 760, 820, 700, t, 0.05, tail=(860, 1150))
            if u > 0.3:
                s = min(1.0, u)
                # imagined customer table: teapot + bag + scissors
                put(img, teapot_sp(380 * s), 450, 930)
                if t < pt:
                    snip = t >= ct
                    oa = 0.45 * abs(math.sin((t - ct) * 14)) if snip else 0.5
                    put(img, silk_bag(250 * s, open_k=1.0 if (snip and t > ct + 0.35) else 0.0), 660, 680)
                    put(img, scissors_sp(300 * s, oa), 690 + (30 if snip else 120), 520, 1.0, -20)
                    if snip and t > ct + 0.35:
                        put(img, ribbon_bits(), 700, 610, 1.0, 0)
                else:
                    tilt = ease_out(u_(t, pt, 0.3))
                    put(img, silk_bag(250 * s, open_k=1.0), 600, 630, 1.0, -120 * tilt)
                    falling_leaves(img, 560, 690, 470, 820, t, pt + 0.15, 1.2, 50)
        else:
            rays(img, t, (255, 220, 140), (250, 190, 110))
            an = P(img, SULLY, self.px(t, 560), self.fl(t, 640, 1.3), t, 'proud', arm_l=20, arm_r=150, scale=1.3)
            put(img, teapot_sp(240), self.px(t, 820), self.py(t, 620), 1.0, 0)


def imagine_table(sc, img, t, ct, pt):
    img.paste(S_parlor())
    P(img, LADY, 1040, sc.fl(t, 640, 1.0), t, 'think' if t < pt else 'happy', arm_l=110, arm_r=20, scale=1.0, look_dir=-1)
    put(img, teapot_sp(440), 470, 1440)
    floor_shadow(img, 470, 1650, 300, 0.25)
    if t < pt:
        snip = t >= ct
        oa = 0.45 * abs(math.sin((t - ct) * 14)) if snip else 0.5
        opened = snip and t > ct + 0.35
        put(img, silk_bag(330, open_k=1.0 if opened else 0.0), 640, 900)
        put(img, scissors_sp(380, oa), 700 + (20 if snip else 140), 700, 1.0, -20)
        if opened:
            put(img, ribbon_bits(), 760, 760, 1.6, 0)
            sparks(img, 650, 720, t, ct + 0.35, 10, 220)
    else:
        tilt = ease_out(u_(t, pt, 0.3))
        put(img, silk_bag(330, open_k=1.0), 600, 860, 1.0, -120 * tilt)
        falling_leaves(img, 540, 930, 470, 1300, t, pt + 0.1, 1.2, 70, spread=110, size=2.0)
    soft_edge(img)


def ribbon_bits():
    def mk():
        im = Image.new('RGBA', (120, 80), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.line([(10, 20), (60, 50)], fill=(200, 60, 80), width=10)
        d.line([(70, 10), (110, 60)], fill=(200, 60, 80), width=10)
        return im
    return cache('ribbits', mk)


# ================================================================ 4
# Instead, they dunked the whole bag straight into hot water!
class Q4(T_):
    sets = [(0.0, S_parlor)]

    @property
    def punches(self):
        return ['Instead', 'dunked', 'whole', 'hot']

    def shots(self):
        return [(0.0, 1.3, 1.38, 700, 1250),
                (self.T('dunked', d=0.07), 1.7, 1.78, 560, 1380),
                (self.T('straight', d=0.06), 2.2, 2.3, 520, 1430),
                (self.T('water', d=0.02) + 0.12, 1.7, 1.75, 648, 900)]

    def events(self):
        return self.cut_events() + [(0.0, 'scratch', 0.35), (self.T('dunked') + 0.1, 'splat', 0.45),
                                    (self.T('hot'), 'sizzle', 0.25), (self.T('water') + 0.12, 'bigpop', 0.35)]

    def dyn(self, img, t):
        k = self.k(t)
        dk_ = self.T('dunked', d=0.07)
        cupx, cupy, cupw = 520, 1500, 360
        lx, ly = teacup_liquid_center(cupx, cupy, cupw)
        if k == 0:
            put(img, teacup_sp(cupw, 0.0), cupx, cupy)
            steam_ov(img, lx, ly - 30, t, 3, 220, 0.5)
            put(img, teapot_sp(260), 220, 1500)
            an = P(img, LADY, 930, self.fl(t, 720, 0.95), t, 'think' if t < 0.6 else 'wink', talk=talk_frame(t), arm_l=125 + 8 * math.sin(t * 6),
                   arm_r=20, scale=0.95, look_dir=-1)
            hx, hy = an['hand_l']
            put(img, silk_bag(210), hx - 30, hy + 100, 1.0, 8 * math.sin(t * 4))
            arrow(img, lx + 40, ly - 60, hx - 110, hy + 120, t, 0.3, col=GOLD)
        elif k in (1, 2):
            put(img, teapot_sp(260), 160, 1480)
            put(img, teacup_sp(cupw, 0.0 if k == 1 else 0.3), cupx, cupy)
            if k == 1:
                u = u_(t, dk_ + 0.02, 0.18)
                by = ly - 330 + 330 * ease_in_out(u)
                put(img, silk_bag(150), lx, by + 30, 1.0, 0)
                # cup front lip re-drawn over the sunk bag
                if u >= 1:
                    ov = ImageDraw.Draw(img)
                    ov.line([(lx - 18, ly - 20), (lx + 60, ly - 150)], fill=(200, 60, 80), width=10)
                splash_ov(img, lx, ly, t, dk_ + 0.2, 22, 320)
                d = ImageDraw.Draw(img)
                # hand dunking
                an = P(img, LADY, 900, self.fl(t, 400, 1.0), t, 'happy', arm_l=150, arm_r=20, scale=1.0, look_dir=-1, shadow=False)
            else:
                d = ImageDraw.Draw(img)
                d.line([(lx - 10, ly - 10), (lx + 70, ly - 180)], fill=(200, 60, 80), width=10)
                tea_swirl(img, lx, ly, 150, 26, t, self.T('straight', d=0.06), 1.2)
                steam_ov(img, lx, ly - 30, t, 3, 240, 0.65)
                for j in range(5):
                    ph = (t * 1.6 + j / 5) % 1
                    r = 8 + 6 * j % 3
                    d.ellipse([lx - 100 + j * 45 - r, ly - 5 - r - ph * 18, lx - 100 + j * 45 + r, ly - 5 + r - ph * 18], outline=(240, 230, 210), width=3)
        else:
            rays(img, t, (250, 120, 110), (250, 170, 120), cy=900)
            an = P(img, SULLY, self.px(t, 540), self.fl(t, 660, 1.35), t, 'shocked', arm_l=160, arm_r=160, scale=1.35)
            sweat(img, self.px(t, 680), self.py(t, 470), t, self.T('water') + 0.12, 3)


# ================================================================ 5
# And then they wanted all their tea that way.
class Q5(T_):
    sets = [(0.0, S_shop)]

    @property
    def punches(self):
        return ['wanted', 'all', 'way']

    def shots(self):
        return [(0.0, 1.15, 1.22, 700, 1050),
                (self.T('wanted', d=0.06), 1.1, 1.14, 648, 1250),
                (self.T('that', d=0.06), 1.8, 1.86, 700, 860)]

    def events(self):
        ev = self.cut_events()
        for j in range(6):
            ev.append((0.05 + j * 0.09, 'tick', 0.25))
        return ev + [(self.T('wanted'), 'pop', 0.35), (self.T('tea'), 'bloop', 0.3), (self.T('way'), 'cash', 0.35)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            an = sully_counter(self, img, t, 700, 700, 1.0, 'shocked', False, arm_l=150, arm_r=150)
            # letters raining down onto the counter
            rng = np.random.default_rng(7)
            for j in range(16):
                st = j * 0.04
                if t < st:
                    continue
                u = min(1.0, (t - st) / 0.35)
                x = 150 + rng.random() * 1000
                y = 300 + (1560 - 300) * ease_out(u) + rng.random() * 40
                put(img, letter_sp(150), x, y, 1.0, rng.random() * 60 - 30 + (1 - u) * 90)
        elif k == 1:
            img.paste(S_shop_bare())
            an = sully_counter(self, img, t, 1060, 760, 0.85, 'happy', talk_frame(t), arm_l=110, arm_r=20, look=-1)
            for j, (look, x, ph) in enumerate(((LADY, 230, 0.0), (GENT, 500, 0.9), (GRAN, 780, 1.7))):
                u = pop_u(t, self.T('wanted', d=0.06) + j * 0.08)
                an2 = P(img, look, x, self.fl(t, 860, 0.8) + 300 * (1 - u), t, 'happy', talk=talk_frame(t + ph), arm_l=15,
                        arm_r=160 + 10 * math.sin(t * 9 + ph), scale=0.8, phase=ph, look_dir=1)
                hx, hy = an2['hand_r']
                put(img, silk_bag(100), hx, hy - 50, 1.0, 10 * math.sin(t * 8 + ph))
        else:
            rays(img, t, (255, 214, 90), (255, 180, 120), cy=860)
            an = P(img, SULLY, self.px(t, 560), self.fl(t, 650, 1.3), t, 'happy', talk=talk_frame(t), arm_l=160, arm_r=160, scale=1.3)
            for j in range(5):
                put(img, silk_bag(110), self.px(t, 140 + j * 200), self.py(t, 1520 + 30 * math.sin(t * 6 + j)), pop_u(t, self.T('that', d=0.06) + j * 0.05))


# ================================================================ 6
# So he started selling tea in bags, and later switched to gauze.
def lens_img(gauze, R):
    def mk():
        return (weave_img(2 * R, gap=34, thread=12) if gauze else silk_weave_img(2 * R))
    return cache(('lens', gauze, R), mk)


class Q6(T_):
    sets = [(0.0, S_shop)]

    @property
    def punches(self):
        return ['started', 'bags', 'switched', 'gauze']

    def shots(self):
        return [(0.0, 1.1, 1.16, 648, 1150),
                (self.T('bags', d=0.06), 1.7, 1.78, 600, 1450),
                (self.T('later', d=0.06), 1.2, 1.26, 648, 1080),
                (self.T('gauze', d=0.08), 1.3, 1.36, 700, 1050)]

    def events(self):
        return self.cut_events() + [(self.T('selling'), 'cash', 0.35), (self.T('bags'), 'pop', 0.3), (self.T('bags') + 0.15, 'pop', 0.3),
                                    (self.T('switched'), 'swipe', 0.3), (self.T('gauze'), 'ding', 0.35)]

    def dyn(self, img, t):
        k = self.k(t)
        st = self.T('started')
        if k == 0:
            img.paste(S_street())
            an = P(img, SULLY, 760, self.fl(t, 760, 1.0), t, 'happy', talk=talk_frame(t), arm_l=20, arm_r=150, scale=1.0, look_dir=-1)
            hx, hy = an['hand_r']
            put(img, bag_box(190), hx, hy - 90, 1.0, 6 * math.sin(t * 6))
            for j, (look, x0, v, ph) in enumerate(((LADY, 120, 160, 0.0), (GENT, 420, 120, 1.0))):
                u = pop_u(t, st + 0.1 + j * 0.25)
                if u <= 0:
                    continue
                a2 = P(img, look, x0 + v * (t - st), self.fl(t, 820, 0.85), t, 'happy', arm_l=15, arm_r=110, scale=0.85, phase=ph, look_dir=1)
                put(img, bag_box(130), a2['hand_r'][0], a2['hand_r'][1] - 40, u)
            return
        if k <= 1:
            an = sully_counter(self, img, t, 860, 700, 0.95, 'happy', talk_frame(t), arm_l=110 + 10 * math.sin(t * 8), arm_r=20, look=-1)
            for j in range(5):
                u = pop_u(t, st + 0.15 + j * 0.12)
                if u > 0:
                    put(img, bag_box(150), 160 + j * 125, 1545 - (j % 2) * 10, u)
            if k == 1:
                for j in range(7):
                    u = pop_u(t, self.T('bags', d=0.06) + j * 0.05)
                    if u > 0:
                        put(img, silk_bag(90), 360 + j * 85, 1610 - 30 * ((j % 2)), u, 10 * math.sin(t * 6 + j))
                if t > self.T('selling') and k == 0:
                    pass
            # customer receives a box
            if k == 0:
                an2 = P(img, LADY, 240, self.fl(t, 860, 0.85), t, 'happy', arm_l=15, arm_r=120, scale=0.85, look_dir=1)
        else:
            img.paste(S_shop_bare())
            sw = self.T('switched', d=0.05)
            gz = self.T('gauze', d=0.08)
            # two pouches side by side, magnifier over the current one
            put(img, silk_bag(240), 400, 1380)
            put(img, silk_bag(240, gauze=True), 900, 1380)
            if k == 2:
                R = 220
                x = 450 if t < sw + 0.1 else 450 + 400 * ease_in_out(u_(t, sw + 0.1, 0.3))
                gz_ = t >= sw + 0.25
                put(img, magnifier_sp(R, lens_img(gz_, 2 * R // 2)), x + 60, 850)
                if t >= sw:
                    xmark(img, 400, 1380, t, sw, 120)
            else:
                R = 260
                put(img, magnifier_sp(R, lens_img(True, R)), 760, 800)
                xmark(img, 400, 1380, t, -1, 110)
                ering(img, 900, 1380, 190, 210, t, gz, col=(60, 190, 100), width=14)
                an = P(img, SULLY, 1150, self.fl(t, 1440, 0.7), t, 'proud', arm_l=150, arm_r=20, scale=0.7, look_dir=-1)


# ================================================================ 7
# But here's the twist: two women from Milwaukee filed a patent for a tea leaf holder in 1901.
class Q7(T_):
    sets = [(0.0, S_kitchen)]

    @property
    def punches(self):
        return ['twist', 'two', 'Milwaukee', 'patent', 'holder', '1901']

    def shots(self):
        return [(0.0, 1.8, 1.9, 1050, 900),
                (self.T('two', d=0.07), 1.05, 1.1, 648, 1150),
                (self.T('Milwaukee', d=0.06), 1.4, 1.46, 648, 1000),
                (self.T('filed', d=0.06), 1.15, 1.2, 648, 1100),
                (self.T('tea', d=0.06), 1.32, 1.38, 648, 1120),
                (self.T('1901', d=0.1), 1.2, 1.25, 648, 1100)]

    def events(self):
        return self.cut_events() + [(0.0, 'scratch', 0.4), (self.T('twist'), 'riser', 0.25), (self.T('two'), 'pop', 0.3), (self.T('women'), 'pop', 0.3),
                                    (self.T('Milwaukee') + 0.1, 'chime', 0.3), (self.T('patent'), 'thud', 0.45),
                                    (self.T('holder'), 'rustle', 0.3), (self.T('1901'), 'bigpop', 0.4)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            rays(img, t, (250, 120, 150), (255, 190, 120), cy=900)
            an = P(img, TEEN, 1050, self.fl(t, 690, 1.0), t, 'shocked', talk=talk_frame(t), arm_l=165, arm_r=165, scale=1.0)
            sweat(img, 1150, 560, t, 0.1, 3)
        elif k in (1, 2):
            img.paste(S_parlor_floor())
            for j, (look, x, ph) in enumerate(((ROBERTA, 430, 0.0), (MARY, 870, 1.1))):
                u = pop_u(t, self.T('two', d=0.07) + j * 0.12)
                an = P(img, look, x, self.fl(t, 760 if k == 1 else 700, 0.95 if k == 1 else 1.0) + 400 * (1 - u), t,
                       'happy' if k == 1 else 'proud', talk=talk_frame(t + ph) and j == 0, arm_l=120 if j == 1 else 20,
                       arm_r=120 if j == 0 else 20, scale=0.95 if k == 1 else 1.0, phase=ph, look_dir=1 if j == 0 else -1)
            if k == 2:
                put(img, number_chip('MILWAUKEE', 72), 648, self.py(t, 1480), pop_u(t, self.T('Milwaukee')) * 0.95)
                d = ImageDraw.Draw(img)
        else:
            img.paste(S_desk())
            ft = self.T('filed', d=0.06)
            slide = ease_out(u_(t, ft, 0.3))
            draw = u_(t, self.T('tea', d=0.06), 0.9) if t >= self.T('tea', d=0.06) else 0.0
            stamp = 1.0 if t >= self.T('patent') + 0.15 else 0.0
            sc_ = 1.0
            if stamp and t < self.T('patent') + 0.3:
                sc_ = 1.0 + 0.06 * (1 - u_(t, self.T('patent') + 0.15, 0.15))
            put(img, patent_doc(640, 1.0, stamp, draw if k >= 4 else 0.0), 648 - 900 * (1 - slide), 1150, sc_, -2)
            if k == 3 and t >= self.T('patent') + 0.15:
                sparks(img, 648, 900, t, self.T('patent') + 0.15, 12, 300)
            if k == 4:
                ering(img, 648, 840, 330, 70, t, self.T('holder'), col=REDC, width=12)
            if k == 5:
                pop_text(img, '1901', 648, self.py(t, 440), t, self.T('1901', d=0.1), 180, fill=(255, 220, 80))
                burst_stars(img, 648, self.py(t, 440), t, self.T('1901', d=0.05), 8, 300)
                confetti(img, t, self.T('1901', d=0.05), 50, 9, 648, self.py(t, 440), 600)
            pass


# ================================================================ 8
# Made of cotton mesh, it was basically a tea bag, seven years earlier.
class Q8(T_):
    sets = [(0.0, S_desk)]

    @property
    def punches(self):
        return ['cotton', 'mesh', 'basically', 'seven']

    def shots(self):
        return [(0.0, 1.2, 1.26, 648, 1100),
                (self.T('mesh', d=0.06), 1.9, 2.0, 648, 1000),
                (self.T('basically', d=0.06), 1.15, 1.2, 648, 1150),
                (self.T('seven', d=0.08), 1.08, 1.12, 648, 1000)]

    def events(self):
        return self.cut_events() + [(self.T('cotton'), 'pop', 0.35), (self.T('mesh'), 'whoosh', 0.25), (self.T('basically'), 'bloop', 0.3),
                                    (self.T('tea') + 0.1, 'ding', 0.35), (self.T('seven'), 'riser', 0.3), (self.T('earlier'), 'bigpop', 0.35)]

    def dyn(self, img, t):
        k = self.k(t)
        if k == 0:
            put(img, patent_doc(640, 1.0, 1.0, 1.0), 648, 1250, 1.0, -2)
            put(img, magnifier_sp(200, lens_img(True, 200)), 760 + 40 * math.sin(t * 2), 1150 + 20 * math.cos(t * 2))
            u = pop_u(t, self.T('cotton'))
            if u > 0:
                put(img, cotton_boll(260), 330, 820, u, 6 * math.sin(t * 4))
                sparks(img, 330, 760, t, self.T('cotton'), 10, 240)
        elif k == 1:
            # extreme close: the weave fills the frame, slowly drifting
            R = 520
            img.paste(Image.new('RGBA', (PW, PH), (60, 45, 35, 255)))
            wv = cache('wv_big', lambda: weave_img(1500, gap=90, thread=34, col=(245, 240, 228), bg=(120, 85, 55), wobble=4))
            put(img, wv, 648 + 30 * math.sin(t * 2), 1000 + 20 * t)
            put(img, magnifier_sp(R, None), 700, 1050)
        elif k == 2:
            bt = self.T('basically', d=0.06)
            put(img, patent_doc(480, 1.0, 1.0, 1.0), 340, 1150, 1.0, -3)
            u = pop_u(t, self.T('tea') - 0.05)
            if u > 0.2:
                put_teabag(img, 900, 640, int(300 * u), 220, 4 * math.sin(t * 3))
            pop_text(img, '=', 648, 1180, t, bt + 0.15, 200, fill=(255, 255, 255))
            if t > self.T('bag'):
                d = ImageDraw.Draw(img)
                check_d(d, 960, 1500, 70)
        else:
            img.paste(rays_cached((120, 200, 230), (90, 170, 220), 22, 648, 1000)[int(t * 12) % 24])
            et = self.T('seven', d=0.08)
            prog = ease_in_out(u_(t, et + 0.05, 0.9))
            cnt = int(round(prog * 7))
            put(img, timeline_sp(780, prog, cnt if cnt > 0 else None), 648, 1000)
            put(img, patent_doc(260, 1.0, 1.0, 1.0), 300, 700, 1.0, -6)
            put(img, silk_bag(200), 1090, 700, 1.0, 6)
            put(img, number_chip('ROBERTA LAWSON', 62), 648, 1440, pop_u(t, et + 0.3) * 0.95)
            put(img, number_chip('MARY MOLAREN', 62), 648, 1560, pop_u(t, et + 0.45) * 0.95)


# ================================================================ 9
# So were tea bags really an accident, or did that story just steal the spotlight?
class Q9(T_):
    sets = [(0.0, S_stage)]

    @property
    def punches(self):
        return ['tea', 'accident', 'story', 'spotlight']

    def shots(self):
        sp = self.T('spotlight', d=0.08)
        end = wt_end(self, 'spotlight?')
        return [(0.0, 1.05, 1.12, 648, 1200),
                (self.T('accident', d=0.08), 1.65, 1.72, 640, 900),
                (self.T('or', d=0.05), 1.05, 1.1, 648, 1200),
                (sp, 1.25, 1.3, 760, 1100),
                (end + 0.25, 1.12, 1.2, 600, 1213)]

    def events(self):
        end = wt_end(self, 'spotlight?')
        return self.cut_events() + [(0.02, 'party', 0.25), (self.T('accident'), 'pop', 0.3), (self.T('or'), 'whoosh', 0.3),
                                    (self.T('steal'), 'scratch', 0.3), (self.T('spotlight'), 'ding', 0.4), (end + 0.3, 'bigpop', 0.3)]

    def dyn(self, img, t):
        k = self.k(t)
        ort = self.T('or', d=0.05)
        sp = self.T('spotlight', d=0.08)
        if k <= 1:
            spotlight(img, 648, 640 + 0 * t, -50, 1680, 90, 300, 0.35)
            bow = 0 if k == 1 else 1
            an = P(img, SULLY_SUIT, 648, 1690 if k == 0 else self.fl(t, 640, 1.25), t, 'proud' if k == 0 else 'wink', talk=talk_frame(t) and k == 1,
                   arm_l=20, arm_r=160, scale=0.95 if k == 0 else 1.25)
            hx, hy = an['hand_r']
            put(img, silk_bag(130 if k == 0 else 170), hx, hy - 70, 1.0, 8 * math.sin(t * 5))
            if k == 0:
                confetti(img, t, 0.0, 50, 4, 648, 700, 700)
        elif k <= 3:
            # spotlight swings from Sullivan to the two women
            sw = ease_in_out(u_(t, ort + 0.3, 0.6))
            cx = 300 + (900 - 300) * sw
            spotlight(img, 648, cx, -50, 1690, 90, 300, 0.38)
            P(img, SULLY_SUIT, 300, 1690, t, 'nervous' if sw > 0.3 else 'proud', arm_l=20, arm_r=40, scale=0.85, look_dir=1)
            if sw > 0.3:
                sweat(img, 300, 820, t, ort + 0.5, 3)
            for j, (look, x, ph) in enumerate(((ROBERTA, 820, 0.0), (MARY, 1080, 1.1))):
                u = ease_out(u_(t, ort + 0.2 + j * 0.1, 0.4))
                P(img, look, x + 500 * (1 - u), 1700, t, 'happy' if k == 2 else 'proud', talk=talk_frame(t + ph) and k == 3,
                  arm_l=150 if (k == 3 and j == 0) else 20, arm_r=150 if (k == 3 and j == 1) else 20, scale=0.85, phase=ph, look_dir=-1)
            if k == 3:
                put(img, patent_doc(220, 1.0, 1.0, 1.0), 960, 1520 + 10 * math.sin(t * 4), 1.0, -6)
                confetti(img, t, sp, 60, 6, 950, 900, 700)
        else:
            img.paste(S_kitchen())
            kitchen_bag(self, img, t, ring_t=wt_end(self, 'spotlight?') + 0.35, arrow_t=wt_end(self, 'spotlight?') + 0.45, expr='think')


def wt_end(sc, word):
    for w in sc.words:
        if w['w'].lower() == word.lower():
            return w['t1']
    return sc.words[-1]['t1']


SCENES = [Q0, Q1, Q2, Q3, Q4, Q5, Q6, Q7, Q8, Q9]

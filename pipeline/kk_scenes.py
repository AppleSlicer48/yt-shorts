"""Why Japanese Students Eat KitKats Before Tests - scenes (11 sentences)."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX
from scenes import Sc, P, put, floor_shadow, xmark, sparks, ering, calendar as year_cal, tokyo_plate, tatami_plate, dk, lt, sweat, trophy
from cartoon import person, PRESETS, paste_person, talk_frame
from kk_assets import *
from kk_assets import _CACHE


def W_(sc, key, nth=0):
    """Start time (scene-relative) of the nth word matching key (case-insensitive, punctuation ignored)."""
    k = key.lower()
    hits = [w for w in sc.words if w['w'].lower().strip('.,!?;:\'"…') == k]
    if not hits:
        hits = [w for w in sc.words if w['w'].lower().startswith(k)]
    return hits[min(nth, len(hits) - 1)]['t0']


def ok(t, a, b=1e9):
    return a <= t < b


def u_(t, t0, dur):
    return clamp01((t - t0) / dur)


_DESK = {}
def desk_sprite(w=700, scale=1.0, paper=True, pencil=True):
    key = (w, round(scale, 3), paper, pencil)
    if key not in _DESK:
        im = Image.new('RGBA', (w + 200, 700), (0, 0, 0, 0))
        desk_front(im, (w + 200) / 2, 150, w, paper, pencil)
        if scale != 1.0:
            im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        _DESK[key] = im
    return _DESK[key]


def put_desk(img, cx, top, w=700, scale=1.0, paper=True, pencil=True):
    sp = desk_sprite(w, scale, paper, pencil)
    paste_at(img, sp, int(cx - sp.width / 2), int(top - 150 * scale))


def seated(img, look, x, desk_top, t, scale=1.0, **kw):
    """Paste a person so the desk (drawn afterwards) hides everything below the waist."""
    feet = desk_top + 340 * scale
    return P(img, look, x, feet, t, scale=scale, **kw)


def bar_at(img, cx, cy, w, open_k=0.0, flavor='original', rot=0.0, alpha=1.0, fingers=4):
    sp = bar_sprite(int(w), round(open_k, 2), flavor, fingers)
    put(img, sp, cx, cy, 1.0, rot, alpha)


def glow(img, cx, cy, r, col=(255, 240, 150), a=0.6):
    g = Image.new('RGBA', (int(r * 2), int(r * 2)), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([0, 0, r * 2 - 1, r * 2 - 1], fill=col + (int(255 * a),))
    g = g.filter(ImageFilter.GaussianBlur(r * 0.25))
    paste_at(img, g, int(cx - r), int(cy - r))


def star(d, cx, cy, r, col=(255, 230, 90)):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=col, outline=(255, 255, 255))


def twinkles(img, cx, cy, R, t, n=8, seed=1, col=(255, 230, 90)):
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi)
        rr = R * rng.uniform(0.6, 1.0)
        ph = rng.uniform(0, 6.28)
        s = 18 + 16 * (0.5 + 0.5 * math.sin(t * 7 + ph))
        star(d, cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.8, s, col)


def speech(img, cx, cy, txt, t, t0, size=96, tail='left', col=(255, 255, 255), fg=(30, 28, 36)):
    if t < t0:
        return
    u = ease_back(u_(t, t0, 0.25), 2.2)
    f = jfont(size)
    tw = f.getlength(txt)
    w, h = tw + 110, size * 1.9
    im = Image.new('RGBA', (int(w + 80), int(h + 130)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 40, 20
    tx = x0 + (w * 0.25 if tail == 'left' else w * 0.75)
    d.rounded_rectangle([x0 + 6, y0 + 12, x0 + w + 6, y0 + h + 12], radius=h * 0.45, fill=(0, 0, 0, 70))
    d.polygon([(tx - 34, y0 + h - 10), (tx + 34, y0 + h - 10), (tx + (-30 if tail == 'left' else 30), y0 + h + 90)], fill=(30, 28, 36))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=h * 0.45, fill=col, outline=(30, 28, 36), width=8)
    d.polygon([(tx - 26, y0 + h - 14), (tx + 26, y0 + h - 14), (tx + (-24 if tail == 'left' else 24), y0 + h + 72)], fill=col)
    d.text((x0 + 55, y0 + h / 2 - size * 0.66), txt, font=f, fill=fg)
    put(img, im, cx, cy, max(0.05, u))


def name_tag(w=520):
    key = ('tag', w)
    if key in _CACHE:
        return _CACHE[key]
    h = int(w * 0.62)
    im, d = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)), None
    d = ImageDraw.Draw(im)
    W2, H2 = w * 2, h * 2
    d.rounded_rectangle([0, 0, W2 - 1, H2 - 1], radius=40, fill=(40, 110, 210))
    d.rounded_rectangle([18, H2 * 0.36, W2 - 18, H2 - 40], radius=24, fill=(255, 255, 255))
    f1 = jfont(int(H2 * 0.17))
    d.text((W2 / 2 - f1.getlength('HELLO') / 2, H2 * 0.03), 'HELLO', font=f1, fill=(255, 255, 255))
    f2 = jfont(int(H2 * 0.08))
    d.text((W2 / 2 - f2.getlength('my name is') / 2, H2 * 0.235), 'my name is', font=f2, fill=(255, 255, 255))
    f3 = jfont(int(H2 * 0.2))
    txt = 'KIT KAT'
    d.text((W2 / 2 - f3.getlength(txt) / 2, H2 * 0.47), txt, font=f3, fill=(30, 30, 40))
    im = im.resize((w, h), Image.LANCZOS)
    _CACHE[key] = im
    return im


def paper_stack(img, cx, bottom, w=520, n=7, rot=0.0):
    d = ImageDraw.Draw(img)
    for k in range(n):
        y = bottom - k * 16
        off = ((k * 37) % 21) - 10
        d.polygon([(cx - w / 2 + off, y - 60), (cx + w / 2 + off, y - 60), (cx + w / 2 + 20 + off, y), (cx - w / 2 - 20 + off, y)],
                  fill=(252, 252, 250), outline=(190, 190, 198))
    top_y = bottom - (n - 1) * 16 - 60
    sp = outlined('試験', 90, (215, 40, 50), 0, shadow=False)  # "exam"
    put(img, sp, cx, top_y + 22, 0.8)


def test_paper(img, cx, cy, rot=0.0):
    key = ('paper',)
    if key not in _CACHE:
        im = Image.new('RGBA', (330, 420), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([6, 10, 326, 416], fill=(0, 0, 0, 60))
        d.rectangle([0, 0, 320, 410], fill=(255, 255, 252), outline=(200, 200, 205), width=4)
        f = jfont(44)
        d.text((24, 18), '試験', font=f, fill=(40, 40, 50))
        d.line([(130, 70), (300, 70)], fill=(150, 150, 160), width=4)
        for k in range(6):
            y = 120 + k * 46
            d.line([(24, y), (296, y)], fill=(180, 180, 190), width=4)
        _CACHE[key] = im
    put(img, _CACHE[key], cx, cy, 1.0, rot)


def hanamaru(img, cx, cy, t, t0, r=170):
    """Red 'flower circle' teachers in Japan draw on a perfect test."""
    if t < t0:
        return
    u = u_(t, t0, 0.45)
    d = ImageDraw.Draw(img)
    turns = 2.2 * u
    pts = []
    n = int(120 * u) + 2
    for k in range(n):
        a = k / 120 * 2 * math.pi * 2.2
        rr = r * (0.25 + 0.75 * k / 120)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.9))
    if len(pts) > 1:
        d.line(pts, fill=(225, 40, 50), width=14, joint='curve')
    if u >= 1:
        for k in range(10):
            a = k / 10 * 2 * math.pi
            px, py = cx + math.cos(a) * r * 1.12, cy + math.sin(a) * r * 1.0
            d.ellipse([px - 34, py - 34, px + 34, py + 34], outline=(225, 40, 50), width=12)


def steam_puffs(img, x, y, t, n=3, col=(255, 255, 255), h=200, w=40):
    o = Ov(img, x - w * 2 - 40, y - h - w * 2, x + w * 2 + 40, y + w * 2)
    for k in range(n):
        ph = (t * 1.6 + k / n) % 1
        py = y - h * ph
        px = x + 20 * math.sin(ph * 6 + k)
        r = w * (0.5 + ph)
        a = int(220 * (1 - ph))
        o.d.ellipse(o.b([px - r, py - r, px + r, py + r]), fill=col + (a,))
    o.commit()


def fire_puff(img, x, y, t, s=1.0):
    d = ImageDraw.Draw(img)
    for k, c in enumerate(((240, 80, 40), (250, 160, 40), (255, 230, 100))):
        f = 1 - k * 0.28
        hh = 120 * s * f * (1 + 0.15 * math.sin(t * 20 + k))
        ww = 50 * s * f
        d.polygon([(x - ww, y), (x, y - hh), (x + ww, y), (x, y + ww * 0.6)], fill=c)


class _KK(Sc):
    punch = 0.07

    def shots(self):
        return [(0.0, 1.0, 1.06, CX, 1152)]


# ================================================================ 0
# Why do students in Japan eat KitKats right before big tests?
class KK0(_KK):
    punch = 0.0

    def events(self):
        kk = W_(self, 'KitKats')
        r = W_(self, 'right')
        bg = W_(self, 'big')
        return [(0.0, 'tick', 0.35), (0.5, 'tick', 0.3), (1.0, 'tick', 0.35), (1.5, 'tick', 0.3),
                (kk - 0.08, 'swipe', 0.3), (kk + 0.02, 'rustle', 0.45), (r - 0.02, 'crack', 0.5),
                (bg - 0.14, 'swipe', 0.3), (bg + 0.08, 'thud', 0.6), (W_(self, 'tests') - 0.02, 'pop', 0.3)]

    def shots(self):
        kk = W_(self, 'KitKats') - 0.06
        bg = W_(self, 'big') - 0.12
        return [(0.0, 1.2, 1.28, CX, 1450), (kk, 1.5, 1.56, CX, 1480), (bg, 1.22, 1.28, CX, 1420)]

    def plate(self):
        return exam_room_plate()

    def dyn(self, img, t):
        kk = W_(self, 'KitKats') - 0.06
        r = W_(self, 'right')
        bg = W_(self, 'big') - 0.12
        land = bg + 0.2
        wall_clock(img, 890, 212, 72, t, 52)
        # classmates in the back row
        for (look, x, ph) in ((KEN, 240, 0.0), (YUI, 1060, 1.7)):
            seated(img, look, x, 1470, t, scale=0.66, expr='think', arm_l=40, arm_r=45 + 6 * math.sin(t * 9 + ph), bob=0.3, phase=ph)
            put_desk(img, x, 1470, 640, 0.66)
        stage = 0 if t < kk else (1 if t < bg else 2)
        shake = 0
        if t >= land:
            shake = 14 * math.exp(-(t - land) * 9) * math.sin((t - land) * 60)
        if stage == 0:
            an = seated(img, HANA, CX, 1690, t, scale=1.0, expr='nervous', arm_l=30, arm_r=62, look_dir=0.6 * math.sin(t * 2.5), bob=0.5)
            put_desk(img, CX, 1690, 760)
            hx = (an['hand_l'][0] + an['hand_r'][0]) / 2
            hy = (an['hand_l'][1] + an['hand_r'][1]) / 2 - 50
            glow(img, hx, hy, 190, (255, 240, 160), 0.30 + 0.15 * math.sin(t * 6))
            bar_at(img, hx, hy, 250, 0.0, rot=8 + 3 * math.sin(t * 3))
            sweat(img, an['head'][0] + 150, an['head'][1] - 120, t)
        elif stage == 1:
            lift = ease_out(u_(t, kk, 0.35))
            open_k = 0.65 * ease_in_out(u_(t, kk + 0.12, 0.35))
            an = seated(img, HANA, CX, 1690, t, scale=1.0, expr='happy' if t < r else 'shocked', arm_l=30, arm_r=62, bob=0.2)
            put_desk(img, CX, 1690, 760)
            hx = (an['hand_l'][0] + an['hand_r'][0]) / 2
            hy = (an['hand_l'][1] + an['hand_r'][1]) / 2
            by = hy - 50 - 30 * lift
            hx += 150 * lift
            if t < r:
                bar_at(img, hx, by, 250, open_k, rot=8 - 4 * (1 - lift))
            else:
                k = u_(t, r, 0.25)
                bar_at(img, hx - 40, by, 250, open_k, rot=8, fingers=3)
                fs = finger_sprite(58)
                put(img, fs, hx + 120 + 90 * ease_out(k), by - 40 - 70 * ease_out(k), 1.0, -25 * ease_out(k))
                sparks(img, hx + 100, by - 60, t, r, 14, 260)
            sweat(img, an['head'][0] + 150, an['head'][1] - 120, t)
        else:
            an = seated(img, HANA, CX, 1690, t, scale=1.0, expr='shocked', arm_l=60, arm_r=60, bob=0.0)
            put_desk(img, CX, 1690, 760, paper=False)
            k = u_(t, bg, 0.2)
            y = -400 + (1690 - 20 + 400) * (k * k)
            paper_stack(img, CX + shake, y, 560, 9)
            if land <= t < land + 0.5:
                o = Ov(img, CX - 700, 1400, CX + 700, 1800)
                for j in range(8):
                    a = math.pi + j / 7 * math.pi
                    rr = 300 + 260 * u_(t, land, 0.35)
                    al = int(220 * (1 - u_(t, land, 0.5)))
                    o.d.ellipse(o.b([CX + math.cos(a) * rr - 50, 1660 + math.sin(a) * rr * 0.3 - 28, CX + math.cos(a) * rr + 50,
                                     1660 + math.sin(a) * rr * 0.3 + 28]), fill=(255, 255, 255, al))
                o.commit(4)

    def cam(self, t):
        z, fx, fy, rot = super().cam(t)
        bg = W_(self, 'big') - 0.12
        land = bg + 0.2
        if t >= land:
            e = math.exp(-(t - land) * 8)
            fy += 22 * e * math.sin((t - land) * 55)
            rot += 1.2 * e * math.sin((t - land) * 40)
        return z, fx, fy, rot


# ================================================================ 1
# And no, it's not for the sugar rush.
class KK1(_KK):
    def events(self):
        su = W_(self, 'sugar')
        rs = W_(self, 'rush')
        return [(W_(self, 'no') - 0.02, 'pop', 0.35), (W_(self, "it's") - 0.18, 'swipe', 0.3), (W_(self, "it's") - 0.05, 'riser', 0.25),
                (su - 0.02, 'squeak', 0.3), (su + 0.25, 'bloop', 0.3), (rs - 0.03, 'buzzer', 0.45)]

    def shots(self):
        it = W_(self, "it's") - 0.22
        return [(0.0, 1.12, 1.16, CX, 1250), (it, 1.05, 1.12, CX, 1200)]

    def plate(self):
        return pastel_plate('#FFD9E6', '#FFF1D9')

    def dyn(self, img, t):
        it = W_(self, "it's") - 0.22
        rs = W_(self, 'rush') - 0.03
        if t < it:
            wag = math.sin(t * 22)
            P(img, HANA, CX, 2280, t, expr='smile', talk=talk_frame(t), arm_l=20, arm_r=150 + 14 * wag, scale=1.15, bob=0.6)
            pop_text(img, 'NO!', 400, 760, t, W_(self, 'no') - 0.04, 220, (255, 80, 90), rot=-10)
            return
        frames = rays_cached((255, 214, 90), (255, 170, 70), 20, CX, 1150, 16)
        frozen = t >= rs
        tt = rs if frozen else t
        img.paste(frames[int(tt * 30) % len(frames)], (0, 0))
        jit = 0 if frozen else 10 * math.sin(t * 61)
        d = ImageDraw.Draw(img)
        # flying sugar cubes + bolts
        for k in range(10):
            a = k / 10 * 2 * math.pi + tt * 1.8
            rr = 460 + 60 * math.sin(tt * 4 + k)
            cx_, cy_ = CX + math.cos(a) * rr, 1150 + math.sin(a) * rr * 1.1
            put(img, sugar_cube(110), cx_, cy_, 1.0, (tt * 200 + k * 40) % 360)
        for k in range(4):
            a = k / 4 * 2 * math.pi + 0.4
            if int(tt * 10 + k) % 3:
                bolt(d, CX + math.cos(a) * 330, 1000 + math.sin(a) * 300, 150)
        an = P(img, HANA, CX + jit, 2280, tt, expr='happy' if not frozen else 'shocked', talk=not frozen and talk_frame(tt),
               arm_l=165 + (0 if frozen else 15 * math.sin(t * 30)), arm_r=165 + (0 if frozen else 15 * math.sin(t * 30 + 1.5)),
               scale=1.15, bob=0 if frozen else 3.0)
        if not frozen:
            bar_at(img, an['hand_r'][0], an['hand_r'][1] - 110, 150, 0.9)
        else:
            bar_at(img, an['hand_r'][0], an['hand_r'][1] - 110, 150, 0.9)
            xmark(img, CX, 1180, t, rs, 330)


# ================================================================ 2
# It's because of the name.
class KK2(_KK):
    def events(self):
        nm = W_(self, 'name')
        return [(0.04, 'bigpop', 0.4), (W_(self, 'because') - 0.02, 'pop', 0.25), (nm - 0.04, 'tape', 0.45), (nm + 0.05, 'ding', 0.35)]

    def shots(self):
        nm = W_(self, 'name') - 0.06
        return [(0.0, 1.0, 1.06, CX, 1150), (nm, 1.28, 1.34, CX, 1150)]

    def plate(self):
        return rays_plate((70, 150, 230), (95, 175, 245), 24, CX, 1100)

    def dyn(self, img, t):
        nm = W_(self, 'name') - 0.06
        u = ease_back(u_(t, 0.0, 0.3), 2.0)
        wob = 4 * math.sin(t * 4)
        cy = 1150 + 12 * math.sin(t * 3)
        floor_shadow(img, CX, 1720, 300, 0.35)
        bar_at(img, CX, cy, 470 * max(0.05, u), 0.4, rot=wob)
        if t < nm:
            pop_text(img, '?', CX + 330, 620, t, W_(self, 'because') - 0.05, 230, (255, 230, 80), rot=10)
        if t >= nm:
            k = ease_back(u_(t, nm, 0.22), 2.6)
            put(img, name_tag(430), CX, cy + 150, max(0.05, 1.4 - 0.4 * k), wob - 6)
            twinkles(img, CX, cy, 330, t, 7, 3)


# ================================================================ 3
# In Japan, Kit Kat sounds almost exactly like kitto katsu.
def chalk_segments(img, segs, cx, cy, size, t, t_hl=99.0, reveal=1.0, base=(245, 245, 240), hl=(255, 222, 80)):
    f = jfont(size)
    full = ''.join(s for s, _ in segs)
    tw = f.getlength(full)
    x = cx - tw / 2
    shown = int(round(len(full) * reveal))
    count = 0
    for s, is_hl in segs:
        if count >= shown:
            break
        part = s[:max(0, shown - count)]
        col = hl if (is_hl and t >= t_hl) else base
        if part.strip():
            w = f.getlength(part)
            chalk_text(img, part, x + w / 2, cy, size, col)
        x += f.getlength(s)
        count += len(s)
    return cx - tw / 2, cx + tw / 2


_CDP = {}
def chalk_doodle_plate():
    if 'p' not in _CDP:
        im = chalk_plate()
        o = Ov(im, 0, 0, PW, PH)
        d = o.d
        c = (245, 245, 240, 200)
        # chalk drawing of a 4-finger bar (generic), bottom centre
        bx, by, bw, bh = CX - 170, 1560, 340, 420
        for k in range(4):
            x0 = bx + k * bw / 4 + 8
            d.rounded_rectangle([x0, by, x0 + bw / 4 - 16, by + bh * 0.55], radius=30, outline=c, width=9)
        d.rectangle([bx - 10, by + bh * 0.42, bx + bw + 10, by + bh], outline=c, width=9)
        for k in range(9):
            x = bx - 10 + k * (bw + 20) / 8
            d.line([(x, by + bh * 0.42), (x + 18, by + bh * 0.42 - 22)], fill=c, width=7)
        # little stars and a heart
        for (sx, sy, r) in ((260, 1520, 46), (1030, 1600, 56), (330, 1830, 34), (990, 1860, 40)):
            pts = []
            for k in range(10):
                a = -math.pi / 2 + k * math.pi / 5
                rr = r if k % 2 == 0 else r * 0.45
                pts.append((sx + math.cos(a) * rr, sy + math.sin(a) * rr))
            d.line(pts + [pts[0]], fill=(255, 222, 80, 210), width=7)
        o.commit()
        arr = to_arr(im)
        grain = 0.85 + 0.15 * np.random.default_rng(3).random((PH, PW, 1)).astype(np.float32)
        base = to_arr(chalk_plate())
        mixa = base + (arr - base) * grain
        _CDP['p'] = to_img(mixa).convert('RGBA')
    return _CDP['p']


class KK3(_KK):
    def events(self):
        sn = W_(self, 'sounds')
        kt = W_(self, 'kitto')
        return [(W_(self, 'Kit') - 0.02, 'pop', 0.35), (W_(self, 'Kat') - 0.02, 'pop', 0.35), (sn - 0.2, 'swipe', 0.3),
                (sn - 0.05, 'scratch', 0.35), (W_(self, 'exactly') - 0.03, 'ding', 0.25), (kt - 0.04, 'scratch', 0.4),
                (W_(self, 'katsu') - 0.02, 'chime', 0.4)]

    def shots(self):
        sn = W_(self, 'sounds') - 0.16
        kt = W_(self, 'kitto') - 0.12
        return [(0.0, 1.02, 1.08, CX, 1150), (sn, 1.22, 1.26, CX, 700), (kt, 1.1, 1.14, CX, 900)]

    def plate(self):
        return tokyo_plate()

    def dyn(self, img, t):
        sn = W_(self, 'sounds') - 0.16
        kt = W_(self, 'kitto') - 0.06
        ka = W_(self, 'katsu') - 0.04
        if t < sn:
            k1 = W_(self, 'Kit') - 0.05
            k2 = W_(self, 'Kat') - 0.05
            an = P(img, TOURIST, 330, 2020, t, expr='happy', talk=talk_frame(t) and t > k1, arm_l=150, arm_r=20, scale=0.95, look_dir=1)
            bar_at(img, an['hand_l'][0] - 10, an['hand_l'][1] - 120, 150, 0.4, rot=-10)
            P(img, HANA, 970, 2030, t, expr='think', arm_l=150, arm_r=20, scale=0.95, look_dir=-1, phase=1.2)
            speech(img, 450, 700, 'KIT...' if t < k2 else 'KIT KAT!', t, k1, 104, 'left')
            return
        img.paste(chalk_doodle_plate(), (0, 0))
        r1 = u_(t, sn + 0.12, 0.45)
        chalk_segments(img, [('KIT', True), (' ', False), ('KAT', True)], CX, 470, 200, t, kt, r1)
        ex = W_(self, 'exactly') - 0.05
        if t >= ex:
            u = ease_back(u_(t, ex, 0.25), 2)
            put(img, outlined('≈', 160, (255, 222, 80), 0, shadow=False), CX, 680, max(0.05, u))
        if t >= kt:
            r2 = u_(t, kt, 0.45)
            chalk_segments(img, [('KIT', True), ('TO ', False), ('KAT', True), ('SU', False)], CX, 880, 150, t, kt, r2)
        if t >= ka:
            r3 = u_(t, ka, 0.35)
            chalk_text(img, 'きっと勝つ', CX, 1090, 120, (255, 190, 200), reveal=r3)
        # little sound waves next to the top word
        if t >= sn + 0.4 and t < kt:
            o = Ov(img, 0, 250, PW, 700)
            for k in range(3):
                ph = (t * 2 + k / 3) % 1
                r = 60 + 90 * ph
                a = int(230 * (1 - ph))
                for sx in (-1, 1):
                    x0 = CX + sx * 440
                    o.d.arc(o.b([x0 - r, 470 - r, x0 + r, 470 + r]), -50 if sx > 0 else 130, 50 if sx > 0 else 230, fill=(255, 255, 255, a), width=10)
            o.commit()


# ================================================================ 4
# And kitto katsu means... you will surely win!
@lru_cache(maxsize=4)
def scroll_sprite(w=320, h=1010):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=(40, 52, 100))
    for y in range(0, h, 26):
        d.line([(0, y), (w, y + 13)], fill=(60, 74, 130), width=3)
    d.rectangle([30, 60, w - 30, h - 60], fill=(246, 238, 218))
    f = jfont(140, serif=True)
    chars = ['き', 'っ', 'と', '勝', 'つ']
    y = 90
    for ch in chars:
        small = ch == 'っ'
        ff = jfont(100, serif=True) if small else f
        tw = ff.getlength(ch)
        x = w / 2 - tw / 2 + (22 if small else 0)
        d.text((x, y - (20 if small else 0)), ch, font=ff, fill=(25, 20, 22))
        y += 105 if small else 172
    # red seal
    d.rectangle([w / 2 - 34, h - 150, w / 2 + 34, h - 82], fill=(200, 40, 40))
    d.rectangle([w / 2 - 22, h - 138, w / 2 + 22, h - 94], outline=(250, 220, 210), width=4)
    return im


def hang_scroll(img, cx, top, u):
    sp = scroll_sprite()
    d = ImageDraw.Draw(img)
    d.line([(cx - 100, top - 70), (cx, top - 140), (cx + 100, top - 70)], fill=(120, 90, 60), width=6)
    hh = max(2, int(sp.height * ease_out(u)))
    paste_at(img, sp.crop((0, 0, sp.width, hh)), int(cx - sp.width / 2), int(top))
    for y in (top - 20, top + hh):
        d.rounded_rectangle([cx - sp.width / 2 - 34, y - 12, cx + sp.width / 2 + 34, y + 26], 14, fill=(80, 50, 34))
        d.ellipse([cx - sp.width / 2 - 52, y - 16, cx - sp.width / 2 - 10, y + 30], fill=(60, 36, 24))
        d.ellipse([cx + sp.width / 2 + 10, y - 16, cx + sp.width / 2 + 52, y + 30], fill=(60, 36, 24))


class KK4(_KK):
    def events(self):
        y_ = W_(self, 'you')
        wn = W_(self, 'win')
        return [(W_(self, 'kitto') - 0.05, 'chime', 0.35), (W_(self, 'kitto') + 0.1, 'rustle', 0.4),
                (y_ - 0.16, 'swipe', 0.3), (y_ - 0.02, 'pop', 0.35), (W_(self, 'will') - 0.02, 'pop', 0.35),
                (W_(self, 'surely') - 0.02, 'pop', 0.35), (wn - 0.08, 'swipe', 0.25), (wn - 0.02, 'bigpop', 0.5), (wn + 0.1, 'party', 0.4)]

    def shots(self):
        y_ = W_(self, 'you') - 0.14
        wn = W_(self, 'win') - 0.1
        return [(0.0, 1.22, 1.3, CX, 1000), (y_, 1.05, 1.1, CX, 1150), (wn, 1.12, 1.18, CX, 1150)]

    def plate(self):
        return tatami_plate()

    def dyn(self, img, t):
        kt = W_(self, 'kitto') - 0.1
        y_ = W_(self, 'you') - 0.14
        wn = W_(self, 'win') - 0.1
        if t < y_:
            hang_scroll(img, CX, 300, u_(t, kt, 0.6))
            return
        if t < wn:
            hang_scroll(img, 380, 300, 1.0)
            an = P(img, HANA, 900, 2080, t, expr='happy', talk=talk_frame(t), arm_l=140, arm_r=25, scale=0.9, look_dir=-1)
            words = [('YOU', W_(self, 'you')), ('WILL', W_(self, 'will')), ('SURELY', W_(self, 'surely'))]
            for k, (w, t0) in enumerate(words):
                pop_text(img, w, 880, 560 + k * 170, t, t0 - 0.04, 140, (255, 255, 255))
            return
        frames = rays_cached((255, 205, 70), (255, 232, 140), 22, CX, 1050, 16)
        img.paste(frames[int(t * 30) % len(frames)], (0, 0))
        jump = abs(math.sin((t - wn) * 7)) * 80 * math.exp(-(t - wn) * 1.5)
        an = P(img, HANA, CX, 2100 - jump, t, expr='proud', arm_l=170, arm_r=170, scale=1.0, bob=0.0)
        bar_at(img, an['hand_r'][0], an['hand_r'][1] - 100, 160, 0.7, rot=8)
        put(img, trophy(300), an['hand_l'][0], an['hand_l'][1] - 140, max(0.05, ease_back(u_(t, wn, 0.3), 2)))
        pop_text(img, 'WIN!', CX, 640, t, wn, 240, (255, 80, 80), rot=-6)
        confetti(img, t, wn, 70, 4, CX, 800, 800)


# ================================================================ 5
# So KitKats became good luck charms, and every January, during exam season, sales would jump.
def offering_shelf(img, y, x0=120, x1=1176):
    d = ImageDraw.Draw(img)
    floor_shadow(img, (x0 + x1) / 2, y + 260, (x1 - x0) * 0.5, 0.3)
    d.rectangle([x0, y, x1, y + 50], fill=(150, 100, 60))
    d.rectangle([x0, y + 50, x1, y + 80], fill=(110, 72, 42))
    d.rectangle([x0 + 40, y + 80, x0 + 90, y + 400], fill=(110, 72, 42))
    d.rectangle([x1 - 90, y + 80, x1 - 40, y + 400], fill=(110, 72, 42))
    d.rectangle([x0 - 10, y - 18, x1 + 10, y + 4], fill=(240, 240, 240))
    # paper streamers (shide)
    for x in []:
        pts = [(x, y + 80), (x + 30, y + 80), (x + 10, y + 120), (x + 40, y + 120), (x + 20, y + 160), (x + 50, y + 160)]
        d.line(pts, fill=(255, 255, 255), width=12)


def bar_chart(img, t, t_up, x0=330, x1=1150, base=1700, vals=None, labels='JFMAMJJASOND'):
    d = ImageDraw.Draw(img)
    n = len(labels)
    cw = (x1 - x0) / n
    d.line([(x0 - 30, base), (x1 + 20, base)], fill=(60, 70, 90), width=10)
    d.line([(x0 - 30, base), (x0 - 30, 520)], fill=(60, 70, 90), width=10)
    f = jfont(54)
    for k, ch in enumerate(labels):
        cx = x0 + cw * (k + 0.5)
        h = 170 + 40 * math.sin(k * 1.7)
        col = (150, 170, 200)
        if k == 0:
            g = ease_back(u_(t, t_up, 0.5), 1.6)
            h = 170 + 760 * g
            col = RED
        d.rounded_rectangle([cx - cw * 0.36, base - h, cx + cw * 0.36, base - 6], 10, fill=col)
        d.text((cx - f.getlength(ch) / 2, base + 16), ch, font=f, fill=(60, 70, 90))
    return x0 + cw * 0.5, base


class KK5(_KK):
    def events(self):
        kk = W_(self, 'KitKats')
        gd = W_(self, 'good')
        ch = W_(self, 'charms')
        an = W_(self, 'and')
        jn = W_(self, 'January')
        du = W_(self, 'during')
        sa = W_(self, 'sales')
        jp = W_(self, 'jump')
        return [(kk - 0.02, 'pop', 0.35), (kk + 0.28, 'thud', 0.35), (gd - 0.03, 'chime', 0.4), (ch - 0.02, 'ding', 0.4),
                (an - 0.12, 'swipe', 0.3), (jn - 0.3, 'rustle', 0.4), (jn - 0.02, 'pop', 0.35),
                (du - 0.14, 'swipe', 0.3), (du + 0.05, 'tick', 0.35), (du + 0.4, 'tick', 0.35),
                (sa - 0.14, 'swipe', 0.3), (sa + 0.05, 'pop', 0.25), (jp - 0.03, 'bigpop', 0.5), (jp + 0.1, 'cash', 0.45)]

    def shots(self):
        an = W_(self, 'and') - 0.1
        du = W_(self, 'during') - 0.12
        sa = W_(self, 'sales') - 0.12
        jp = W_(self, 'jump') - 0.08
        return [(0.0, 1.08, 1.14, CX, 1300), (an, 1.12, 1.16, CX, 1150), (du, 1.0, 1.05, CX, 1250),
                (sa, 1.08, 1.1, CX, 1200), (jp, 1.0, 1.03, CX, 1150)]

    def plate(self):
        return shrine_plate()

    def dyn(self, img, t):
        kk = W_(self, 'KitKats') - 0.05
        gd = W_(self, 'good') - 0.05
        ch = W_(self, 'charms') - 0.05
        an = W_(self, 'and') - 0.1
        jn = W_(self, 'January') - 0.05
        du = W_(self, 'during') - 0.12
        sa = W_(self, 'sales') - 0.12
        jp = W_(self, 'jump') - 0.05
        if t < an:
            shelf_y = 1560
            offering_shelf(img, shelf_y)
            put(img, daruma(260), 300, shelf_y - 128 + 4 * math.sin(t * 3), 1.0, 3 * math.sin(t * 2.5))
            paw = int(18 * math.sin(t * 7))
            put(img, lucky_cat(230, paw), 990, shelf_y - 150)
            if t >= kk:
                k = u_(t, kk, 0.32)
                y = -300 + (shelf_y - 205 + 300) * (k * k)
                sq = 1 + 0.12 * math.exp(-(t - kk - 0.32) * 12) * (t > kk + 0.32)
                if t >= gd:
                    glow(img, CX, shelf_y - 205, 260, (255, 236, 140), 0.55 + 0.1 * math.sin(t * 6))
                    d = ImageDraw.Draw(img)
                    d.ellipse([CX - 120, shelf_y - 470, CX + 120, shelf_y - 420], outline=(255, 214, 60), width=14)
                bar_at(img, CX, y, 250, 0.35)
                if t >= gd:
                    twinkles(img, CX, shelf_y - 205, 250, t, 8, 5)
            if t >= ch:
                cols = [(60, 120, 210), (220, 70, 90), (60, 160, 100), (240, 170, 40)]
                for k in range(4):
                    a = k / 4 * 2 * math.pi + t * 1.2
                    u = ease_back(u_(t, ch + k * 0.06, 0.3), 2)
                    put(img, omamori(170, cols[k]), CX + math.cos(a) * 420, 880 + math.sin(a) * 170, max(0.05, u), 10 * math.sin(t * 3 + k))
            return
        if t < du:
            img.paste(pastel_plate('#CFE6FF', '#F2F8FF'), (0, 0))
            snow(img, t, 55, 3)
            flip = u_(t, jn - 0.3, 0.35)
            month_cal(img, CX, 1080, 720, 'JANUARY', '1月', (220, 50, 60))
            if flip < 1:
                dec = dec_page(720)
                a = ease_in_out(flip)
                pg = dec.rotate(-30 * a, expand=True, resample=Image.BICUBIC) if a > 0 else dec
                if a > 0:
                    pg = pg.copy(); pg.putalpha(pg.getchannel('A').point(lambda v: int(v * (1 - a))))
                paste_at(img, pg, int(CX - pg.width / 2 + 420 * a), int(1080 - pg.height / 2 - 380 * a))
            return
        if t < sa:
            img.paste(exam_room_plate(), (0, 0))
            wall_clock(img, 890, 212, 72, t * 20, 50)
            pop_text(img, 'EXAM SEASON', CX, 560, t, W_(self, 'exam') - 0.05, 120, (255, 255, 255), stroke_fill=(220, 50, 60))
            rows = [(1300, 0.55, [(200, KEN), (500, YUI), (800, RIKU), (1100, HANA)]), (1620, 0.74, [(300, YUI), (CX, KEN), (1000, RIKU)])]
            for (top, sc_, ppl) in rows:
                for k, (x, look) in enumerate(ppl):
                    seated(img, look, x, top, t, scale=sc_, expr='nervous' if k % 2 else 'think', arm_l=40, arm_r=40 + 8 * math.sin(t * 11 + k),
                           bob=0.2, phase=k)
                    put_desk(img, x, top, 600, sc_)
                    if k % 2 == 0:
                        sweat(img, x + 120 * sc_, top - 600 * sc_, t, 0, 2)
            return
        img.paste(chart_plate(), (0, 0))
        jx, base = bar_chart(img, t, jp)
        pop_text(img, 'SALES', 860, 520, t, sa + 0.05, 130, (255, 255, 255), stroke_fill=(60, 70, 90))
        if t >= jp:
            g = ease_back(u_(t, jp, 0.5), 1.6)
            top = base - 170 - 760 * g
            bar_at(img, jx, top - 150, 150, 0.6, rot=-8)
            d = ImageDraw.Draw(img)
            for k in range(3):
                d.line([(jx + 120 + k * 40, top + 220 - k * 30), (jx + 120 + k * 40, top - 40 - k * 30)], fill=(255, 255, 255), width=10)
            arrow_up(img, jx + 230, top + 420, top + 40, t, jp)
            for k in range(8):
                u = t - jp - k * 0.04
                if u > 0:
                    a = math.radians(-100 + k * 12)
                    cx_ = jx + math.cos(a) * 520 * u
                    cy_ = top - 40 + math.sin(a) * 520 * u + 1100 * u * u
                    d.ellipse([cx_ - 30, cy_ - 30, cx_ + 30, cy_ + 30], fill=(250, 205, 60), outline=(190, 140, 20), width=5)


def dec_page(w=720):
    key = ('dec', w)
    if key not in _CACHE:
        h = int(w * 1.05)
        im = Image.new('RGBA', (int(w) + 40, h + 40), (0, 0, 0, 0))
        month_cal(im, im.width / 2, im.height / 2, w, 'DECEMBER', '12月', (70, 120, 190))
        _CACHE[key] = im
    return _CACHE[key]


def arrow_up(img, x, y0, y1, t, t0, col=(60, 190, 90)):
    u = ease_out(u_(t, t0, 0.35))
    y = y0 + (y1 - y0) * u
    d = ImageDraw.Draw(img)
    for c, w in (((255, 255, 255), 52), (col, 34)):
        d.line([(x, y0), (x, y + 40)], fill=c, width=w)
        hw = 70 if c != (255, 255, 255) else 82
        d.polygon([(x - hw, y + 60), (x + hw, y + 60), (x, y - 50 - (10 if c == (255, 255, 255) else 0))], fill=c)


# ================================================================ 6
# Then it got even crazier.
class KK6(_KK):
    punch = 0.0

    def events(self):
        cr = W_(self, 'crazier')
        return [(0.02, 'riser', 0.35), (W_(self, 'got') - 0.02, 'pop', 0.25), (cr - 0.05, 'boom', 0.45), (cr - 0.02, 'bigpop', 0.45)]

    def shots(self):
        cr = W_(self, 'crazier') - 0.06
        return [(0.0, 1.32, 1.5, CX, 1150), (cr, 1.15, 1.2, CX, 1180)]

    def plate(self):
        return pastel_plate('#FFFFFF', '#F4F4F8')

    def dyn(self, img, t):
        cr = W_(self, 'crazier') - 0.06
        if t < cr:
            paste_at(img, manga_lines_layer(3, 160, 380, CX, 1080), 0, 0)
            P(img, HANA, CX, 2180, t, expr='shocked', arm_l=150, arm_r=150, scale=1.2, bob=0.3)
            pop_text(img, '!', CX + 380, 640, t, W_(self, 'got') - 0.05, 260, (255, 70, 70), rot=12)
            return
        frames = rays_cached((255, 90, 140), (120, 90, 255), 18, CX, 1080, 16)
        img.paste(frames[int(t * 60) % len(frames)], (0, 0))
        an = P(img, HANA, CX, 2180, t, expr='shocked', arm_l=175, arm_r=175, scale=1.2, bob=0.0)
        hx, hy = an['head']
        sparks(img, hx, hy - 160, t, cr, 22, 420)
        sparks(img, hx, hy - 160, t, cr + 0.25, 18, 380)
        pop_text(img, '!?', CX + 360, 640, t, cr, 300, (255, 240, 80), rot=10)

    def cam(self, t):
        z, fx, fy, rot = super().cam(t)
        cr = W_(self, 'crazier') - 0.06
        if t >= cr:
            e = math.exp(-(t - cr) * 4)
            z *= 1 + 0.18 * e
            fx += 18 * e * math.sin((t - cr) * 50)
            fy += 18 * e * math.cos((t - cr) * 43)
            rot += 3 * e * math.sin((t - cr) * 30)
        return z, fx, fy, rot


# ================================================================ 7
# In 2009, Nestle even teamed up with Japan Post, so you could mail a KitKat like a postcard.
class KK7(_KK):
    def events(self):
        y9 = W_(self, '2009')
        ne = W_(self, 'Nestlé')
        tm = W_(self, 'teamed')
        jp = W_(self, 'Japan')
        ml = W_(self, 'mail')
        pc = W_(self, 'postcard')
        return [(y9 - 0.1, 'rustle', 0.4), (y9 + 0.05, 'pop', 0.35), (ne - 0.18, 'swipe', 0.3), (ne - 0.02, 'pop', 0.3),
                (W_(self, 'up') - 0.05, 'ding', 0.45), (jp - 0.16, 'swipe', 0.3), (jp - 0.02, 'bigpop', 0.4),
                (W_(self, 'Post') - 0.02, 'ding', 0.3), (ml - 0.2, 'swipe', 0.3), (ml + 0.3, 'bloop', 0.45),
                (pc - 0.2, 'swipe', 0.3), (pc - 0.1, 'wind', 0.35), (pc + 0.45, 'pop', 0.35)]

    def shots(self):
        ne = W_(self, 'Nestlé') - 0.16
        jp = W_(self, 'Japan') - 0.14
        ml = W_(self, 'mail') - 0.18
        pc = W_(self, 'postcard') - 0.18
        return [(0.0, 1.5, 1.58, CX, 1120), (ne, 1.02, 1.06, CX, 1200), (jp, 1.12, 1.18, CX, 1150),
                (ml, 1.2, 1.25, 760, 1150), (pc, 1.0, 1.05, CX, 1150)]

    def plate(self):
        return pastel_plate('#D8ECFF', '#FFF6E0')

    def dyn(self, img, t):
        y9 = W_(self, '2009') - 0.1
        ne = W_(self, 'Nestlé') - 0.16
        tm = W_(self, 'up') - 0.1
        jp = W_(self, 'Japan') - 0.14
        ml = W_(self, 'mail') - 0.18
        pc = W_(self, 'postcard') - 0.18
        if t < ne:
            flip = u_(t, y9, 0.4)
            year_cal(img, CX, 1100, 2009 if flip > 0.5 else 2008, t, flip if flip < 1 else 0)
            if flip >= 1:
                twinkles(img, CX, 1100, 330, t, 6, 31)
            return
        img.paste(postoffice_plate(), (0, 0))
        if t < jp:
            shake = t >= tm
            reach = ease_out(u_(t, tm - 0.25, 0.25))
            a = 15 + 25 * reach
            l = P(img, CHOCOLATIER, 320, 2010, t, expr='happy', talk=talk_frame(t) and not shake, arm_l=150 if not shake else 20, arm_r=a,
                  scale=0.92, look_dir=1)
            r = P(img, POSTMAN, 976, 2010, t, expr='happy', arm_l=a, arm_r=20, scale=0.92, look_dir=-1, phase=1.0)
            if not shake:
                bar_at(img, l['hand_l'][0], l['hand_l'][1] - 110, 150, 0.0, rot=-8)
                d = ImageDraw.Draw(img)
                d.rounded_rectangle([r['hand_r'][0] - 80, r['hand_r'][1] - 40, r['hand_r'][0] + 80, r['hand_r'][1] + 90], 18, fill=(120, 80, 50))
            mx = (l['hand_r'][0] + r['hand_l'][0]) / 2
            my = (l['hand_r'][1] + r['hand_l'][1]) / 2
            if shake:
                d = ImageDraw.Draw(img)
                d.ellipse([mx - 60, my - 50, mx + 60, my + 50], fill=SKINS_LIGHT)
                twinkles(img, mx, my - 60, 200, t, 7, 9)
                pop_text(img, 'TEAM UP!', CX, 700, t, tm, 130, (255, 255, 255), stroke_fill=(40, 70, 140))
            return
        if t < ml:
            u = ease_back(u_(t, jp, 0.3), 2)
            floor_shadow(img, CX, 2010, 260, 0.35)
            put(img, mailbox(420), CX, 2010 - 504 * max(0.05, u), max(0.05, u))
            P(img, POSTMAN, 1060, 2060, t, expr='happy', talk=talk_frame(t), arm_l=150, arm_r=20, scale=0.8, look_dir=-1)
            ering(img, CX, 1230, 170, 150, t, W_(self, 'Post') - 0.05, (255, 214, 60), 14)
            return
        if t < pc:
            floor_shadow(img, 640, 2010, 260, 0.35)
            mb = mailbox(420)
            put(img, mb, 640, 1506)
            slot_y = 1506 - mb.height / 2 + mb.height * 0.12 * 1 + 30
            m0 = W_(self, 'mail') - 0.05
            k = u_(t, m0, 0.45)
            an = P(img, HANA, 1040, 2030, t, expr='happy', arm_l=70 + 40 * (1 - k), arm_r=20, scale=0.92, look_dir=-1)
            hx, hy = an['hand_l']
            if k < 1:
                bx = hx + (640 - hx) * ease_in_out(k)
                by = hy - 80 + (slot_y - hy + 80) * ease_in_out(k) - 120 * math.sin(math.pi * k)
                vis = 1.0 if k < 0.85 else (1 - k) / 0.15
                bar_at(img, bx, by, 170, 0.0, rot=-90 * ease_in_out(k), alpha=vis)
            else:
                pop_text(img, 'MAILED!', 640, 820, t, m0 + 0.5, 130, (255, 255, 255), stroke_fill=(206, 30, 36))
            return
        # flying postcard-bar across the sky
        u = u_(t, pc, 0.9)
        x = -250 + (CX + 1050 - -250) * 0.0
        x = -250 + (980 + 250) * ease_out(u)
        y = 900 - 300 * math.sin(math.pi * u) + 500 * u
        d = ImageDraw.Draw(img)
        for k in range(4):
            d.line([(x - 260 - k * 40, y - 60 + k * 45), (x - 120 - k * 40, y - 60 + k * 45)], fill=(255, 255, 255), width=12)
        put(img, postcard_bar(360), x, y, 1.0, 12 - 20 * u)
        yui = P(img, YUI, 980, 2030, t, expr='shocked' if u < 0.9 else 'happy', arm_l=150, arm_r=150, scale=0.85, look_dir=-1)
        if u >= 1:
            twinkles(img, 980, 1150, 260, t, 6, 13)


SKINS_LIGHT = (246, 208, 178)


# ================================================================ 8
# Japan has also made over 300 KitKat flavors, like wasabi, soy sauce, and sweet potato.
_WALL = {}
def flavor_wall(cols=15, rows=20, cw=82, ch=110, x0=33, y0=50):
    key = (cols, rows)
    if key not in _WALL:
        im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        rng = np.random.default_rng(8)
        cells = []
        for r in range(rows):
            for c in range(cols):
                fl = FLAVOR_ORDER[rng.integers(0, len(FLAVOR_ORDER))]
                x = x0 + c * cw + (cw - 70) / 2
                y = y0 + r * ch
                cells.append((x, y, fl, (c + r) / (cols + rows - 2)))
                sp = mini_bar(70, fl)
                im.alpha_composite(sp, (int(x), int(y)))
        _WALL[key] = (im, cells)
    return _WALL[key]


class KK8(_KK):
    def events(self):
        th = W_(self, '300')
        wa = W_(self, 'wasabi')
        so = W_(self, 'soy')
        sw = W_(self, 'sweet')
        ev = [(W_(self, 'made') - 0.02, 'pop', 0.3), (th - 0.05, 'riser', 0.35), (th + 1.25, 'bigpop', 0.5),
              (wa - 0.16, 'swipe', 0.3), (wa - 0.02, 'pop', 0.35), (wa + 0.2, 'sizzle', 0.4), (wa + 0.25, 'squeak', 0.3),
              (so - 0.16, 'swipe', 0.3), (so - 0.02, 'bloop', 0.4), (sw - 0.16, 'swipe', 0.3), (sw - 0.02, 'pop', 0.35),
              (W_(self, 'potato') + 0.05, 'chime', 0.4)]
        for k in range(10):
            ev.append((th + k * 0.11, 'tick', 0.25))
        return ev

    def shots(self):
        wa = W_(self, 'wasabi') - 0.14
        so = W_(self, 'soy') - 0.14
        sw = W_(self, 'sweet') - 0.14
        return [(0.0, 1.0, 1.0, CX, 1152), (wa, 1.12, 1.16, CX, 1180), (so, 1.12, 1.16, CX, 1180), (sw, 1.12, 1.16, CX, 1180)]

    def cam(self, t):
        wa = W_(self, 'wasabi') - 0.14
        if t < wa:
            th = W_(self, '300')
            k = ease_in_out(u_(t, th - 0.3, 1.6))
            z = 1.9 - 0.9 * k + 0.02 * math.sin(t * 2)
            return z, CX, 1152, 0.0
        return super().cam(t)

    def plate(self):
        return pastel_plate('#FFE6F0', '#FFF6DA')

    def dyn(self, img, t):
        th = W_(self, '300') - 0.05
        wa = W_(self, 'wasabi') - 0.14
        so = W_(self, 'soy') - 0.14
        sw = W_(self, 'sweet') - 0.14
        if t < wa:
            wall, cells = flavor_wall()
            g = u_(t, th, 1.2)
            if g >= 1:
                paste_at(img, wall, 0, 0)
            else:
                # before "300": just the centre few; then a diagonal sweep fills the wall
                for (x, y, fl, dd) in cells:
                    rr = math.hypot((x + 35 - CX) / 1.0, (y + 50 - 1152) / 1.55) / 760
                    near = abs(x + 35 - CX) < 200 and abs(y + 50 - 1152) < 260
                    if near or rr < ease_out(g) * 1.05:
                        img.alpha_composite(mini_bar(70, fl), (int(x), int(y)))
            n = int(300 * ease_out(g)) if t >= th else 0
            if t >= th:
                lbl = f'{n}' if g < 1 else '300+'
                d = ImageDraw.Draw(img)
                d.rounded_rectangle([CX - 380, 960, CX + 380, 1340], 60, fill=(255, 255, 255), outline=(30, 28, 36), width=10)
                sp = outlined(lbl, 230, RED, 0, shadow=False)
                s = 1.0 + (0.25 * math.exp(-(t - th - 1.2) * 8) if g >= 1 else 0)
                put(img, sp, CX, 1110, s)
                put(img, outlined('FLAVORS', 90, (30, 28, 36), 0, shadow=False), CX, 1260)
            return
        if t < so:
            frames = rays_cached((170, 225, 120), (140, 205, 95), 20, CX, 1100, 16)
            img.paste(frames[int(t * 30) % len(frames)], (0, 0))
            spicy = t >= wa + 0.3
            look = dict(HANA, skin=(150, 205, 120) if spicy else HANA['skin'])
            put(img, wasabi_root(300), 250, 1830, 1.0, -8)
            an = P(img, look, 800, 2060, t, expr='shocked' if spicy else 'happy', arm_l=60, arm_r=20, scale=1.0, bob=0.4 if not spicy else 2.0)
            bar_at(img, an['hand_l'][0] - 20, an['hand_l'][1] - 110, 190, 0.8, 'wasabi', rot=-12)
            if spicy:
                hx, hy = an['head']
                steam_puffs(img, hx - 170, hy - 20, t, 3, (255, 255, 255), 160, 34)
                steam_puffs(img, hx + 170, hy - 20, t + 0.3, 3, (255, 255, 255), 160, 34)
                fire_puff(img, hx, hy + 90, t, 0.9)
            pop_text(img, 'WASABI', CX, 640, t, wa + 0.05, 140, (255, 255, 255), stroke_fill=(50, 140, 70))
            return
        if t < sw:
            frames = rays_cached((250, 190, 120), (240, 165, 90), 20, CX, 1100, 16)
            img.paste(frames[int(t * 30) % len(frames)], (0, 0))
            put(img, soy_bottle(200), 240, 1800, 1.0, 6 * math.sin(t * 3))
            an = P(img, HANA, 820, 2060, t, expr='think' if t < so + 0.45 else 'happy', arm_l=60, arm_r=150 if t >= so + 0.45 else 20, scale=1.0)
            bar_at(img, an['hand_l'][0] - 20, an['hand_l'][1] - 110, 190, 0.8, 'soy', rot=-12)
            pop_text(img, 'SOY SAUCE', CX, 640, t, so + 0.05, 130, (255, 255, 255), stroke_fill=(120, 64, 30))
            return
        frames = rays_cached((215, 175, 240), (195, 150, 230), 20, CX, 1100, 16)
        img.paste(frames[int(t * 30) % len(frames)], (0, 0))
        put(img, sweet_potato(380), 290, 1840, 1.0, -6)
        steam_puffs(img, 380, 1720, t, 3, (255, 255, 255), 200, 30)
        an = P(img, HANA, 830, 2060, t, expr='happy', arm_l=60, arm_r=20, scale=1.0)
        bar_at(img, an['hand_l'][0] - 20, an['hand_l'][1] - 110, 190, 0.8, 'potato', rot=-12)
        pop_text(img, 'SWEET POTATO', CX, 640, t, sw + 0.05, 120, (255, 255, 255), stroke_fill=(104, 46, 150))
        if t >= W_(self, 'potato'):
            twinkles(img, 830, 1100, 300, t, 6, 21, (255, 140, 190))


# ================================================================ 9
# For a while, it was Japan's best-selling candy.
def podium(img, cx, top, w, h, num, col):
    d = ImageDraw.Draw(img)
    d.rectangle([cx - w / 2, top, cx + w / 2, top + h], fill=col)
    d.rectangle([cx - w / 2, top, cx + w / 2, top + 28], fill=lt(col, 0.3))
    d.rectangle([cx + w / 2 - 30, top, cx + w / 2, top + h], fill=dk(col, 0.8))
    sp = outlined(str(num), 150, (255, 255, 255), 0, shadow=False)
    put(img, sp, cx, top + 150)


class KK9(_KK):
    def events(self):
        bs = W_(self, 'best-selling')
        return [(0.04, 'riser', 0.3), (W_(self, 'while') - 0.02, 'pop', 0.3), (W_(self, 'it') - 0.02, 'squeak', 0.25),
                (bs - 0.05, 'bigpop', 0.5), (bs + 0.05, 'party', 0.45), (W_(self, 'candy') - 0.02, 'ding', 0.35)]

    def shots(self):
        bs = W_(self, 'best-selling') - 0.1
        return [(0.0, 1.0, 1.05, CX, 1250), (bs, 1.14, 1.2, CX, 1180)]

    def plate(self):
        return stage2_plate()

    def dyn(self, img, t):
        bs = W_(self, 'best-selling') - 0.1
        hop = W_(self, 'it') - 0.1
        floor = 2050
        podium(img, 300, floor - 330, 340, 600, 2, (150, 160, 180))
        podium(img, 996, floor - 230, 340, 600, 3, (205, 130, 80))
        podium(img, CX, floor - 500, 360, 800, 1, (240, 190, 50))
        put(img, gummy_bag(220, (70, 170, 230)), 300, floor - 330 - 150 + 5 * math.sin(t * 4))
        put(img, lollipop(150), 996, floor - 230 - 150 + 5 * math.sin(t * 4 + 1))
        # the bar hops up onto first place
        k = u_(t, hop, 0.55)
        x = 1180 + (CX - 1180) * ease_in_out(k)
        y_ground = floor + 60
        y_top = floor - 500 - 190
        y = y_ground + (y_top - y_ground) * k - 420 * math.sin(math.pi * k)
        if t < hop:
            y = y_ground + 10 * math.sin(t * 9)
        bar_at(img, x, y, 230, 0.35, rot=(1 - k) * 10 * math.sin(t * 8))
        if t >= bs:
            cu = u_(t, bs, 0.3)
            put(img, crown(220), CX, y_top - 210 - 260 * (1 - cu) * (1 - cu), 1.0, 6)
            pop_text(img, '#1', CX, 640, t, bs, 260, (255, 214, 60), rot=-6)
            confetti(img, t, bs, 80, 9, CX, 900, 900)
            twinkles(img, CX, y_top, 280, t, 8, 4)


# ================================================================ 10
# So if you see a student in Japan with a KitKat before a test... now you know why.
class KK10(_KK):
    def events(self):
        se = W_(self, 'see')
        kk = W_(self, 'KitKat')
        te = W_(self, 'test')
        nw = W_(self, 'now')
        wy = W_(self, 'why')
        return [(se - 0.02, 'ding', 0.3), (kk - 0.2, 'swipe', 0.3), (kk - 0.02, 'rustle', 0.4), (te - 0.02, 'scratch', 0.4),
                (te + 0.3, 'chime', 0.4), (nw - 0.16, 'swipe', 0.3), (wy - 0.02, 'pop', 0.4), (wy + 0.05, 'chime', 0.35)]

    def shots(self):
        kk = W_(self, 'KitKat') - 0.16
        nw = W_(self, 'now') - 0.14
        return [(0.0, 1.0, 1.08, CX, 1200), (kk, 1.32, 1.36, CX, 1250), (nw, 1.1, 1.2, CX, 1450)]

    def plate(self):
        return exam_room_plate()

    def dyn(self, img, t):
        se = W_(self, 'see') - 0.05
        kk = W_(self, 'KitKat') - 0.16
        te = W_(self, 'test') - 0.05
        nw = W_(self, 'now') - 0.14
        wy = W_(self, 'why') - 0.05
        wall_clock(img, 890, 212, 72, t + 30, 58)
        for (look, x, ph) in ((KEN, 240, 0.0), (YUI, 1060, 1.7)):
            seated(img, look, x, 1470, t, scale=0.66, expr='think', arm_l=40, arm_r=45 + 6 * math.sin(t * 9 + ph), bob=0.3, phase=ph)
            put_desk(img, x, 1470, 640, 0.66)
        if t < kk:
            if t >= se:
                g = Image.new('RGBA', (900, 1400), (0, 0, 0, 0))
                ImageDraw.Draw(g).polygon([(380, 0), (520, 0), (900, 1400), (0, 1400)], fill=(255, 250, 200, int(110 * u_(t, se, 0.3))))
                paste_at(img, g.filter(ImageFilter.GaussianBlur(12)), CX - 450, 300)
            seated(img, HANA, CX, 1690, t, scale=1.0, expr='happy', arm_l=30, arm_r=30, bob=0.4)
            put_desk(img, CX, 1690, 760)
            bar_at(img, CX + 230, 1655, 170, 0.3, rot=80)
            if t >= se:
                ering(img, CX, 1260, 300, 340, t, se, (255, 214, 60), 14)
            return
        if t < nw:
            an = seated(img, HANA, CX, 1690, t, scale=1.0, expr='happy' if t < te + 0.3 else 'proud', arm_l=60, arm_r=60, bob=0.2)
            put_desk(img, CX, 1690, 760, paper=False, pencil=False)
            bar_at(img, CX - 300, 1300 + 6 * math.sin(t * 4), 230, 0.35, rot=-8)
            test_paper(img, CX + 300, 1230 + 6 * math.sin(t * 4 + 1), 8)
            hanamaru(img, CX + 300, 1250, t, te, 100)
            return
        an = seated(img, HANA, CX, 1690, t, scale=1.0, expr='wink' if t >= wy else 'happy', talk=False, arm_l=20, arm_r=150, bob=0.4)
        put_desk(img, CX, 1690, 760)
        hx, hy = an['hand_r']
        bar_at(img, hx + 10, hy - 120, 200, 0.6, rot=10)
        if t >= wy:
            twinkles(img, an['head'][0], an['head'][1], 260, t, 6, 17)


SCENES = [KK0, KK1, KK2, KK3, KK4, KK5, KK6, KK7, KK8, KK9, KK10]

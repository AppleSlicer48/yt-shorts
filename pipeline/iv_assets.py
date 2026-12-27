"""Artwork for: 3 Things That Were Invented for Something Else (high heels, lava lamp, water blaster). Original art, no logos."""
import math
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX, plate_img
from scenes import finish_plate, dk, lt, put, floor_shadow, P, person, PRESETS, cached, paste_person, catmull
from kk_assets import Ov, outlined, rays_plate, confetti
from polish import shade, shade_np, lit, drop, dof, light_shafts, halftone, over
from xb_assets import INK, u_, mix, bez, obj_face, glow_at, crown_sp
from jn_assets import floorboards, frame, _planks, bump, memo
from mc_assets import GIRL, BOY, KIDC, SK, _cr, arm_to, fist, table, cup_shadow, steam, shelf_row, wallpaper, big_gent, bust, teapot

S_, C_ = math.sin, math.cos
RED = (226, 34, 62)
GOLD = (240, 190, 74)
RIDER = dict(skin='tan', hair='short', hair_color=(40, 28, 24), top=(40, 132, 128), bottom=(150, 60, 50), mustache=True)
KING = dict(skin='light', hair='short', hair_color=(74, 46, 34), top=(44, 66, 160), bottom=(250, 246, 238), buttons=GOLD)
DUKE1 = dict(skin='light', hair='short', hair_color=(196, 150, 90), top=(190, 74, 110), bottom=(250, 240, 226), buttons=GOLD)
DUKE2 = dict(skin='tan', hair='short', hair_color=(110, 66, 40), top=(64, 140, 104), bottom=(250, 240, 226), buttons=GOLD)
PUBG = dict(skin='light', hair='side', hair_color=(120, 74, 44), top=(150, 104, 66), bottom=(70, 66, 72), tie=(176, 48, 52))
KEEP = dict(skin='tan', hair='short', hair_color=(60, 44, 40), top=(246, 242, 232), bottom=(60, 56, 64), apron=(50, 92, 74), mustache=True)
LON = dict(skin='brown', hair='short', hair_color=(30, 24, 22), top=(120, 178, 222), bottom=(64, 68, 92), tie=(200, 64, 56), mustache=True)


def aa(w, h, fn, ss=2):
    """Supersampled sprite; fn(img, k) draws at scale k."""
    im = Image.new('RGBA', (int(w * ss), int(h * ss)), (0, 0, 0, 0))
    fn(im, ss)
    return im.convert('RGBa').resize((int(w), int(h)), Image.LANCZOS).convert('RGBA')


def cm(pts, n=10):
    return [tuple(p) for p in _cr([np.array(p, float) for p in pts], n)]


# ------------------------------------------------------------------ shoes (toe points LEFT, design box 1000 x 1000, sole line y=860)
def heel(w=900, col=RED, sole=None, sh=True):
    """Glossy stiletto pump, side view."""
    def mk():
        def fn(im, ss):
            k = w * ss / 1000
            Q = lambda p: [(x * k, y * k) for x, y in p]
            far = cm([(330, 640), (450, 555), (600, 420), (720, 250), (800, 130), (850, 112), (905, 150)])
            near = cm([(905, 150), (880, 210), (800, 300), (700, 420), (570, 560), (440, 660), (330, 690), (300, 670), (330, 640)])
            lit(im, lambda d: d.polygon(Q(far + near), fill=dk(col, .45)), 30 * k, None)
            lit(im, lambda d: d.polygon(Q(cm([(345, 668), (470, 580), (640, 420), (760, 262), (830, 160), (885, 168), (800, 300), (700, 420), (570, 560), (440, 652)])), fill=(250, 214, 190)), 22 * k, None)
            # stiletto
            lit(im, lambda d: d.polygon(Q(cm([(730, 420), (800, 470), (842, 600), (862, 740), (868, 850)]) + [(900, 850)] + cm([(906, 740), (926, 560), (950, 400), (946, 300)]) ), fill=dk(col, .86)), 34 * k, None, light=.6)
            lit(im, lambda d: d.rounded_rectangle([864 * k, 838 * k, 904 * k, 862 * k], 5 * k, fill=(40, 34, 40)), 6 * k, None)
            # sole
            lit(im, lambda d: d.polygon(Q(cm([(52, 822), (120, 852), (250, 862), (390, 846), (520, 740), (650, 590), (760, 480), (850, 440), (930, 420)]) + cm([(930, 380), (800, 400), (640, 520), (480, 700), (360, 800), (200, 830), (52, 800)])), fill=sole or (60, 30, 40)), 10 * k, None)
            # upper
            up = cm([(48, 806), (60, 780), (130, 716), (220, 670), (300, 664)]) + cm([(300, 664), (330, 694), (440, 664), (572, 562), (702, 420), (806, 300), (880, 210), (905, 150)]) + cm([(905, 150), (940, 180), (962, 260), (958, 340), (936, 404)]) + cm([(936, 404), (850, 420), (760, 462), (650, 570), (520, 718), (390, 822), (250, 842), (120, 836), (48, 806)])
            lit(im, lambda d: d.polygon(Q(up), fill=col), 70 * k, (0, 8 * k, 8 * k, .4), dark=.5, light=.45)
            # gloss
            gl = Image.new('RGBA', im.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(gl)
            d.line(Q(cm([(120, 748), (190, 708), (270, 694)])), fill=(255, 255, 255, 235), width=int(20 * k), joint='curve')
            d.line(Q(cm([(470, 690), (600, 575), (720, 440), (800, 344)])), fill=(255, 255, 255, 170), width=int(15 * k), joint='curve')
            d.line(Q(cm([(918, 210), (934, 270), (930, 330)])), fill=(255, 255, 255, 190), width=int(13 * k), joint='curve')
            d.line(Q(cm([(884, 520), (878, 640), (880, 760)])), fill=(255, 255, 255, 130), width=int(8 * k), joint='curve')
            im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(5 * k)))
            ImageDraw.Draw(im).line(Q(near[:58]), fill=lt(col, .42), width=max(2, int(6 * k)), joint='curve')
        return aa(w, w, fn)
    return memo(('heel', w, col, sole), mk)


def heel_at(img, x, y, w, col=RED, rot=0, s=1.0, flip=False, shadow=True, sole=None):
    """(x, y) = point on the ground under the middle of the shoe."""
    sp = heel(w, col, sole)
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    if shadow:
        o = Ov(img, x - w * .62, y - w * .12, x + w * .62, y + w * .14)
        o.d.ellipse([w * .06, w * .07, w * 1.16, w * .19], fill=(30, 6, 24, 130))
        o.commit(16)
    if s != 1:
        sp = sp.resize((max(2, int(w * s)), max(2, int(w * s))), Image.BILINEAR)
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    drop(img, sp, x - sp.width / 2, y - w * .36 * s - sp.height / 2, (8, 14, 12, .3))


def boot(w=800, trousers=(150, 60, 50)):
    """Persian heeled riding boot (toe left, curled); sole line y=900 of 1000 x 1300 box, leg to the top."""
    def mk():
        def fn(im, ss):
            k = w * ss / 1000
            Q = lambda p: [(x * k, y * k) for x, y in p]
            c = (52, 128, 96)
            lit(im, lambda d: d.polygon(Q([(500, -20), (900, -20), (880, 330), (520, 330)]), fill=trousers), 90 * k, None)
            lit(im, lambda d: d.polygon(Q(cm([(640, 1010), (690, 1100), (700, 1190)]) + [(850, 1190)] + cm([(860, 1100), (880, 1000), (884, 940)])), fill=(176, 104, 56)), 30 * k, None, light=.5)
            d = ImageDraw.Draw(im)
            for j in range(4):
                d.line(Q([(690 - 4 * j, 1150 - 36 * j), (858 + 4 * j, 1150 - 36 * j)]), fill=(120, 66, 34), width=max(2, int(7 * k)))
            lit(im, lambda d: d.polygon(Q(cm([(60, 960), (190, 1060), (330, 1090), (470, 1060), (620, 1010), (890, 990)]) + [(890, 940), (400, 960), (60, 930)]), fill=(120, 66, 40)), 12 * k, None)
            sh = cm([(520, 230), (530, 460), (510, 640), (440, 740), (320, 810), (190, 850), (96, 860), (40, 800), (56, 730), (30, 700), (-2, 760), (10, 880), (90, 990), (240, 1050), (400, 1040), (600, 990), (760, 970), (890, 976)]) + cm([(890, 976), (910, 860), (884, 720), (876, 480), (900, 230)])
            lit(im, lambda d: d.polygon(Q([(x + 20, y) for x, y in sh]), fill=c), 90 * k, (0, 8 * k, 8 * k, .4), dark=.48, light=.4)
            lit(im, lambda d: d.rounded_rectangle([510 * k, 200 * k, 940 * k, 300 * k], 40 * k, fill=GOLD), 34 * k, (0, 8 * k, 8 * k, .4), light=.5)
            d = ImageDraw.Draw(im)
            for j in range(5):
                x = 570 + j * 76
                d.polygon(Q([(x, 225), (x + 22, 250), (x, 275), (x - 22, 250)]), fill=(190, 50, 60))
            def orn(d):
                for y, r in ((430, 62), (600, 50)):
                    for q in range(8):
                        a = q * math.pi / 4
                        x_, y_ = 712 + C_(a) * r * .62, y + S_(a) * r * .62
                        d.ellipse([(x_ - r * .30) * k, (y_ - r * .30) * k, (x_ + r * .30) * k, (y_ + r * .30) * k], fill=GOLD)
                    d.ellipse([(712 - r * .3) * k, (y - r * .3) * k, (712 + r * .3) * k, (y + r * .3) * k], fill=(214, 70, 64))
                d.line(Q(cm([(130, 940), (300, 930), (470, 850), (600, 780), (740, 800), (880, 860)])), fill=GOLD, width=int(16 * k), joint='curve')
            lit(im, orn, 8 * k, (2 * k, 3 * k, 3 * k, .4), light=.5)
            gl = Image.new('RGBA', im.size, (0, 0, 0, 0))
            ImageDraw.Draw(gl).line(Q(cm([(570, 360), (572, 520), (556, 660), (480, 770), (380, 830)])), fill=(255, 255, 255, 130), width=int(20 * k), joint='curve')
            im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(8 * k)))
        return aa(w, w * 1.22, fn)
    return memo(('boot', w, trousers), mk)


def court_shoe(w=600, col=(250, 244, 232), hc=(214, 36, 44), leg=(252, 250, 246), ribbon=(214, 36, 44)):
    """Old royal-court shoe with a red block heel, buckle and stocking leg (toe left). Box 1000 x 1500, ground y=1440."""
    def mk():
        def fn(im, ss):
            k = w * ss / 1000
            Q = lambda p: [(x * k, y * k) for x, y in p]
            lit(im, lambda d: d.polygon(Q(cm([(540, -30), (500, 300), (560, 640), (600, 860), (560, 1010)]) + [(850, 1080)] + cm([(860, 860), (880, 640), (960, 320), (930, -30)])), fill=leg), 130 * k, None, dark=.34)
            lit(im, lambda d: d.polygon(Q(cm([(660, 1200), (720, 1300), (716, 1440)]) + [(890, 1440)] + cm([(872, 1330), (900, 1240), (930, 1130)])), fill=hc), 44 * k, None, light=.55)
            lit(im, lambda d: d.polygon(Q(cm([(90, 1410), (240, 1444), (420, 1430), (580, 1330), (700, 1240), (920, 1200)]) + [(920, 1160), (400, 1370), (90, 1380)]), fill=(120, 40, 40)), 10 * k, None)
            lit(im, lambda d: d.polygon(Q(cm([(80, 1390), (100, 1320), (220, 1250), (380, 1190), (480, 1080), (520, 950), (600, 930), (640, 1040), (760, 1070), (880, 1000), (936, 1010), (944, 1120), (924, 1200), (780, 1216), (650, 1290), (500, 1390), (320, 1424), (160, 1420), (80, 1390)])), fill=col), 80 * k, (0, 8 * k, 8 * k, .4), dark=.42)
            lit(im, lambda d: [d.ellipse([(470 + s * 95 - 95) * k, 985 * k, (470 + s * 95 + 95) * k, 1105 * k], fill=ribbon) for s in (-1, 1)], 44 * k, (4 * k, 8 * k, 8 * k, .45), light=.5)
            lit(im, lambda d: d.rounded_rectangle([415 * k, 1000 * k, 525 * k, 1092 * k], 22 * k, fill=GOLD), 24 * k, (3 * k, 6 * k, 6 * k, .4), light=.7)
            gl = Image.new('RGBA', im.size, (0, 0, 0, 0))
            ImageDraw.Draw(gl).line(Q(cm([(150, 1330), (260, 1278), (390, 1228)])), fill=(255, 255, 255, 200), width=int(20 * k), joint='curve')
            im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(6 * k)))
        return aa(w, w * 1.5, fn)
    return memo(('court', w, col, hc, leg, ribbon), mk)


def stirrup(w=500):
    """Metal stirrup, front-on ring with strap (box 1000 x 1500)."""
    def mk():
        def fn(im, ss):
            k = w * ss / 1000
            lit(im, lambda d: d.rectangle([440 * k, 0, 560 * k, 620 * k], fill=(128, 72, 42)), 40 * k, None)
            c = (206, 210, 222)
            lit(im, lambda d: [d.arc([140 * k, 560 * k, 860 * k, 1560 * k], 180, 360, fill=c, width=int(74 * k)), d.rounded_rectangle([140 * k, 1040 * k, 214 * k, 1330 * k], 20 * k, fill=c), d.rounded_rectangle([786 * k, 1040 * k, 860 * k, 1330 * k], 20 * k, fill=c), d.rounded_rectangle([100 * k, 1290 * k, 900 * k, 1380 * k], 36 * k, fill=c), d.rounded_rectangle([400 * k, 530 * k, 600 * k, 650 * k], 30 * k, fill=c)], 30 * k, (6 * k, 10 * k, 10 * k, .4), light=.8, dark=.5)
        return aa(w, w * 1.5, fn)
    return memo(('stir', w), mk)


# ------------------------------------------------------------------ horse (faces right). (0,0) = middle of the body; box 1300 x 1250, origin (590, 560)
def horse(s, ph=0, run=1.0, look='happy', blanket=True, col=(168, 98, 56)):
    ph = int(round(ph * 12 / (2 * math.pi))) % 12 if run else 0

    def mk():
        def fn(im, ss):
            k = s * ss
            X = lambda x, y: ((590 + x) * k, (560 + y) * k)
            Q = lambda p: [X(x, y) for x, y in p]
            mane = (66, 38, 30)

            def leg(x0, y0, off, c, amp):
                a = ph * math.pi / 6 + off
                th = .62 * S_(a) * run * amp
                kn = th - (.25 + .75 * max(0, C_(a))) * run * (1 if x0 < 0 else -.0 + 1) * .8
                kx, ky = x0 + S_(th) * 180, y0 + C_(th) * 180
                fx, fy = kx + S_(kn) * 170, ky + C_(kn) * 170
                lit(im, lambda d: [d.line([X(x0, y0), X(kx, ky)], fill=c, width=int(104 * k)), d.ellipse([*X(kx - 48, ky - 48), *X(kx + 48, ky + 48)], fill=c), d.line([X(kx, ky), X(fx, fy)], fill=c, width=int(70 * k))], 44 * k, None)
                hx, hy = fx + S_(kn) * 34, fy + C_(kn) * 34
                n = (C_(kn), -S_(kn))
                lit(im, lambda d: d.polygon([X(fx + n[0] * 38, fy + n[1] * 38), X(fx - n[0] * 38, fy - n[1] * 38), X(hx - n[0] * 48, hy - n[1] * 48), X(hx + n[0] * 48, hy + n[1] * 48)], fill=(52, 40, 40)), 20 * k, (2 * k, 4 * k, 4 * k, .4), light=.5)
            far = dk(col, .7)
            leg(-215, 60, 2.6, far, 1)
            leg(215, 60, .9, far, 1)
            w_ = 26 * S_(ph * math.pi / 6)
            lit(im, lambda d: d.polygon(Q(cm([(-300, -90), (-420, -120 - w_), (-510, -20 - w_), (-540, 130 - w_), (-490, 60), (-430, 60), (-340, 10), (-290, -20)])), fill=mane), 34 * k, None)
            # neck, body
            lit(im, lambda d: d.polygon(Q(cm([(80, -120), (190, -250), (270, -400), (330, -430), (430, -380), (420, -280), (370, -140), (350, 20), (240, 100), (80, 60)])), fill=col), 90 * k, None)
            lit(im, lambda d: [d.rounded_rectangle([*X(-345, -150), *X(330, 160)], 150 * k, fill=col), d.ellipse([*X(-350, -170), *X(-60, 160)], fill=col)], 120 * k, None, dark=.46)
            # mane
            lit(im, lambda d: [d.ellipse([*X(x - r, y - r), *X(x + r, y + r)], fill=mane) for x, y, r in ((110, -170, 48), (150, -225, 52), (190, -285, 54), (222, -345, 54), (262, -405, 54), (310, -452, 50), (362, -468, 40))], 30 * k, (3 * k, 7 * k, 7 * k, .4))
            # ears + head
            lit(im, lambda d: [d.polygon(Q([(300, -470), (322, -590), (368, -480)]), fill=col), d.polygon(Q([(368, -480), (410, -585), (430, -460)]), fill=col)], 20 * k, None)
            lit(im, lambda d: [d.polygon(Q(cm([(300, -470), (390, -500), (480, -440), (580, -330), (640, -250), (640, -180), (570, -150), (480, -190), (400, -240), (320, -300), (280, -390), (300, -470)])), fill=col)], 80 * k, (4 * k, 12 * k, 10 * k, .4))
            lit(im, lambda d: d.polygon(Q(cm([(560, -330), (640, -262), (654, -190), (590, -140), (510, -168), (520, -260), (560, -330)])), fill=lt(col, .42)), 44 * k, None)
            lit(im, lambda d: d.polygon(Q(cm([(424, -476), (470, -440), (520, -380), (500, -370), (440, -420), (424, -476)])), fill=(250, 240, 226)), 14 * k, None)
            d = ImageDraw.Draw(im)
            d.ellipse([*X(598, -250), *X(622, -222)], fill=(80, 44, 34))
            if look == 'shock':
                d.ellipse([*X(560, -190), *X(604, -150)], fill=(110, 40, 44))
            else:
                d.arc([*X(520, -240), *X(620, -166)], 20, 130, fill=(90, 48, 36), width=int(9 * k))
            r = 40 if look != 'shock' else 50
            d.ellipse([*X(420 - r, -396 - r), *X(420 + r, -396 + r)], fill=(255, 255, 255), outline=INK, width=int(6 * k))
            p = 23 if look != 'shock' else 15
            d.ellipse([*X(430 - p, -394 - p), *X(430 + p, -394 + p)], fill=INK)
            d.ellipse([*X(420, -412), *X(434, -398)], fill=(255, 255, 255))
            # bridle
            lit(im, lambda d: [d.line(Q([(520, -400), (505, -172)]), fill=(196, 56, 58), width=int(20 * k)), d.line(Q([(516, -300), (330, -330), (318, -460)]), fill=(196, 56, 58), width=int(18 * k)), d.line(Q(cm([(505, -200), (330, -140), (80, -170)])), fill=(196, 56, 58), width=int(14 * k))], 9 * k, (2 * k, 4 * k, 4 * k, .4))
            leg(-245, 60, 0.0, col, 1)
            leg(245, 60, 3.5, col, 1)
            if blanket:
                lit(im, lambda d: d.polygon(Q(cm([(-190, -180), (-20, -196), (150, -176)]) + [(170, 60), (-210, 60)]), fill=(190, 46, 60)), 30 * k, (3 * k, 8 * k, 8 * k, .4))
                lit(im, lambda d: [d.rectangle([*X(-208, 20), *X(168, 44)], fill=GOLD)] + [d.polygon(Q([(x, -60), (x + 34, -20), (x, 20 - 4), (x - 34, -20)]), fill=GOLD) for x in (-140, -60, 20, 100)] + [d.ellipse([*X(x - 13, 58), *X(x + 13, 92)], fill=GOLD) for x in range(-190, 170, 44)], 10 * k, (1 * k, 3 * k, 3 * k, .35), light=.5)
        return aa(1300 * s, 1250 * s, fn, 1.5)
    return memo(('horse', s, ph, run, look, blanket, col), mk)


def horse_at(img, x, y, s, ph=0, run=1.0, look='happy', rider=None, t=0, expr='happy', arm=30, **kw):
    """(x, y) = middle of the body."""
    if rider:
        spr, an = person(**rider, expr=expr, arm_l=arm, arm_r=30, scale=s * 1.0, talk=kw.pop('talk', False))
        hx, hy = an['head']
        cut = int(hy + 540 * s)
        sp = spr.crop((0, 0, spr.width, cut))
        ry = y - 120 * s
        img.alpha_composite(Image.new('RGBA', (1, 1)))
        drop(img, sp, x - 20 * s - hx, ry - cut, None)
        X, Y = x - 20 * s, ry - cut + hy
        turban(img, X, Y, s)
    sp = horse(s, ph, run, look, **kw)
    drop(img, sp, x - 590 * s, y - 560 * s, None)
    if rider:
        lit(img, lambda d: [d.line([(x - 20 * s, y - 130 * s), (x + 60 * s, y + 40 * s)], fill=rider['bottom'], width=int(118 * s)), d.ellipse([x - 80 * s, y - 190 * s, x + 40 * s, y - 70 * s], fill=rider['bottom'])], 50 * s, (6 * s, 12 * s, 9, .4))
        b = boot(int(300 * s), rider['bottom']).transpose(Image.FLIP_LEFT_RIGHT)
        st = stirrup(int(230 * s))
        drop(img, st, x + 66 * s, y + 21 * s, None)
        drop(img, b, x - 20 * s, y + 10 * s, (6, 10, 8, .4))
        return X, Y
    return x, y


def turban(img, hx, hy, s, col=(250, 240, 220), c2=(226, 92, 60)):
    def mk():
        im = Image.new('RGBA', (int(560 * s), int(560 * s)), (0, 0, 0, 0))
        X, Y = 280 * s, 400 * s
        E = lambda d, a, b, c, e, f: d.ellipse([X + a * s, Y + b * s, X + c * s, Y + e * s], fill=f)
        lit(im, lambda d: d.polygon([(X + 100 * s, Y - 60 * s), (X + 178 * s, Y - 70 * s), (X + 206 * s, Y + 130 * s), (X + 146 * s, Y + 150 * s)], fill=c2), 24 * s, None)
        lit(im, lambda d: d.pieslice([X - 104 * s, Y - 268 * s, X + 104 * s, Y - 40 * s], 180, 360, fill=c2), 60 * s, None)
        for k, (a, b, c, e, f) in enumerate(((-126, -214, 126, -116, col), (-150, -176, 150, -74, c2), (-164, -134, 164, -36, col))):
            sp = Image.new('RGBA', im.size, (0, 0, 0, 0))
            lit(sp, lambda d: E(d, a, b, c, e, f), 40 * s, None)
            sp = sp.rotate((9, -8, 5)[k], center=(X, Y - 120 * s), resample=Image.BICUBIC)
            drop(im, sp, 0, 0, (0, 7 * s, 6 * s, .4))
        lit(im, lambda d: d.polygon(bez((X - 12 * s, Y - 120 * s), (X - 90 * s, Y - 300 * s), (X + 50 * s, Y - 380 * s), 12) + bez((X + 50 * s, Y - 380 * s), (X + 40 * s, Y - 240 * s), (X + 14 * s, Y - 120 * s), 12), fill=(70, 180, 170)), 16 * s, (3 * s, 6 * s, 5 * s, .4))
        lit(im, lambda d: E(d, -30, -146, 30, -86, GOLD), 20 * s, (1, 4 * s, 4 * s, .4), light=.7)
        lit(im, lambda d: E(d, -17, -133, 17, -99, (208, 40, 70)), 14 * s, None, light=.8)
        return im
    sp = memo(('turb', round(s, 3), col, c2), mk)
    drop(img, sp, hx - 280 * s, hy - 400 * s + 14 * s, (3 * s, 9 * s, 8 * s, .4))


# ------------------------------------------------------------------ king's wig
def wig(img, hx, hy, s, col=(70, 42, 32), crown=False):
    def mk():
        im = Image.new('RGBA', (int(640 * s), int(860 * s)), (0, 0, 0, 0))
        cx, cy = 320 * s, 300 * s
        L = []
        for sd in (-1, 1):
            for j in range(9):
                L.append((sd * (150 + 26 * S_(j * 1.3) + 5 * j), -110 + j * 58, 66))
                L.append((sd * (118 + 12 * C_(j * 1.7) + 10 * (j > 3)), -90 + j * 56 + 20, 40 if j < 5 else 58))
        for a in range(-80, 81, 20):
            r = math.radians(a - 90)
            L.append((C_(r) * 122, S_(r) * 150 - 6, 58))
        L += [(-34, -196, 60), (34, -196, 60)]
        for x, y, r in L:
            lit(im, lambda d: d.ellipse([cx + (x - r) * s, cy + (y - r) * s, cx + (x + r) * s, cy + (y + r) * s], fill=col), r * s * .8, (2 * s, 5 * s, 5 * s, .45), light=.32)
            ImageDraw.Draw(im).arc([cx + (x - r * .55) * s, cy + (y - r * .55) * s, cx + (x + r * .55) * s, cy + (y + r * .55) * s], 150, 400, fill=dk(col, .62), width=max(2, int(5 * s)))
        return im
    sp = memo(('wig', round(s, 3), col), mk)
    drop(img, sp, hx - 320 * s, hy - 300 * s, (4 * s, 12 * s, 10, .4))
    if crown:
        c = crown_sp(int(250 * s))
        drop(img, shade(c, 14 * s, .3, .5), hx - c.width / 2, hy - 235 * s - c.height * .8, (0, 8, 8, .4))


def noble(img, look, x, floor, t, s, wcol, crown=False, shoes=True, **kw):
    an = P(img, look, x, floor, t, scale=s, **kw)
    hx, hy = an['head']
    # lace collar
    lit(img, lambda d: [d.ellipse([hx + (j * 36 - 34) * s, hy + (138 + 30 * (j == 0) + 14 * (abs(j) == 1)) * s, hx + (j * 36 + 34) * s, hy + (214 + 40 * (j == 0) + 14 * (abs(j) == 1)) * s], fill=(255, 253, 248)) for j in (-2, -1, 1, 2, 0)], 18 * s, (2, 6, 6, .35), dark=.25)
    wig(img, hx, hy, s, wcol, crown)
    if shoes:
        for sd in (-1, 1):
            sp = court_shoe(int(200 * s), leg=(0, 0, 0, 0) if False else (252, 250, 246))
            sp = sp.crop((0, int(sp.height * .55), sp.width, sp.height))
            if sd > 0:
                sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            drop(img, sp, x + sd * 92 * s - sp.width / 2, floor + 22 * s - sp.height, (4, 8, 8, .4))
    return an


# ------------------------------------------------------------------ glowing glass with floating wax
def vessel(H, prof, blobs, liq=((90, 30, 150), (230, 60, 150)), wax=((255, 120, 60), (255, 214, 90)), glow=1.0, light_bottom=True):
    """H px tall glass; prof(v) = half width / H at height v (0 top .. 1 bottom); blobs: (x, y, r) as fractions of H."""
    f = 2
    h = int(H / f)
    vs = np.linspace(0, 1, h, dtype=np.float32)
    hw = np.array([prof(v) for v in vs], np.float32) * h
    w = int(hw.max() * 2 + 12)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xx -= w / 2
    e = np.clip(xx / np.maximum(hw[:, None], 1), -1, 1)
    inside = np.clip(hw[:, None] - np.abs(xx), 0, 1)
    v = yy / h
    q = (v if light_bottom else 1 - v)[..., None]
    a0, a1 = np.array(liq[0], np.float32), np.array(liq[1], np.float32)
    L = a0 + (a1 - a0) * q ** 1.3
    fld = np.zeros((h, w), np.float32)
    gx = np.zeros_like(fld); gy = np.zeros_like(fld)
    for bx, by, br in blobs:
        dx, dy = xx - bx * h, yy - by * h
        r2 = (br * h) ** 2
        d2 = dx * dx + dy * dy + r2 * .06
        g = (r2 / d2) ** 1.5
        fld += g
        gx += g * dx / (br * h); gy += g * dy / (br * h)
    m = np.clip((fld - 1) * 5 + .5, 0, 1)[..., None]
    nx, ny = gx / np.maximum(fld, 1e-3), gy / np.maximum(fld, 1e-3)
    sh = np.clip(.62 + .30 * ny - .20 * nx * 0, 0, 1)[..., None] if light_bottom else np.clip(.6 - .3 * ny, 0, 1)[..., None]
    w0, w1 = np.array(wax[0], np.float32), np.array(wax[1], np.float32)
    Wx = w0 + (w1 - w0) * np.clip(sh * 1.1 - .1 + .25 * (q - .4), 0, 1)
    spec = np.exp(-((nx + .45) ** 2 + (ny + .5) ** 2) / .03)[..., None]
    Wx = Wx + (255 - Wx) * spec * .75
    edge = np.clip(1.6 - fld, 0, 1)[..., None] * np.clip(fld, 0, 1)[..., None]
    L = L + (w1 - L) * edge * .30 * glow
    c = L * (1 - m) + Wx * m
    c = c * (1 - .42 * np.abs(e[..., None]) ** 4)
    st = np.exp(-((e + .62) / .085) ** 2) * np.clip(np.minimum(v * 9, (1 - v) * 9), 0, 1)
    st2 = np.exp(-((e - .74) / .05) ** 2) * .5 * np.clip(np.minimum(v * 9, (1 - v) * 9), 0, 1)
    c = c + (255 - c) * ((st * .62 + st2) * .9)[..., None]
    out = np.dstack([np.clip(c, 0, 255), inside * 255]).astype(np.float32)
    out = cv2.resize(out, (w * f, h * f), interpolation=cv2.INTER_CUBIC)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')


def lamp_prof(v):
    return .125 + .105 * S_(math.pi * min(1, max(0, (v * .92 + .06))) ** 1.25) if v < .8 else .125 + .105 * S_(math.pi * ((v * .92 + .06) ** 1.25)) * 1.0


def lava_blobs(t, seed=0):
    B = [(.0, 1.02, .17), (.0, .0, .06)]
    for k in range(5):
        y = .5 + .42 * S_(t * (1.0 + .23 * k) + k * 1.9 + seed)
        B.append((.055 * S_(t * 1.3 + k * 2.4), y, (.085, .06, .10, .05, .07)[k]))
    return B


def lava_lamp(img, cx, base, H, t, s=1.0, rot=0, face=None, glow=True, colors=None):
    """Whole lamp: base at y=base, total height H."""
    H = int(H)
    kw = colors or {}
    if glow:
        glow_at(img, cx, base - H * .55, int(H * .75), (255, 110, 190), .85)
    im = Image.new('RGBA', (int(H * .62), H), (0, 0, 0, 0))
    c = im.width / 2
    gh = int(H * .62)
    g = vessel(gh, lamp_prof, lava_blobs(t), **kw)
    im.alpha_composite(g, (int(c - g.width / 2), int(H * .11)))

    def metal():
        mm = Image.new('RGBA', im.size, (0, 0, 0, 0))
        m = (206, 200, 224)
        lit(mm, lambda d: d.polygon([(c - H * .058, 0), (c + H * .058, 0), (c + H * .096, H * .135), (c - H * .096, H * .135)], fill=m), H * .06, None, light=.9, dark=.55)
        lit(mm, lambda d: d.polygon([(c - H * .098, H * .70), (c + H * .098, H * .70), (c + H * .062, H * .83), (c - H * .062, H * .83)], fill=m), H * .06, None, light=.9, dark=.55)
        lit(mm, lambda d: d.polygon([(c - H * .062, H * .83), (c + H * .062, H * .83), (c + H * .165, H - 3), (c - H * .165, H - 3)], fill=m), H * .08, None, light=.9, dark=.55)
        lit(mm, lambda d: d.rounded_rectangle([c - H * .068, H * .815, c + H * .068, H * .845], 6, fill=GOLD), 8, None, light=.6)
        return mm
    im.alpha_composite(memo(('lampm', H), metal))
    if face:
        obj_face(ImageDraw.Draw(im), c, H * .45, H * .036, face, (.5 * S_(t * 3), 0))
    if s != 1:
        im = im.resize((max(2, int(im.width * s)), max(2, int(H * s))), Image.BILINEAR)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    drop(img, im, cx - im.width / 2, base - im.height, (10, 14, 14, .35))


def shaker_prof(v):
    return .115 + .13 * min(1, max(0, (v - .02) / .30)) ** .7 if v < .92 else .245 - .05 * ((v - .92) / .08) ** 2


def egg_timer(img, cx, base, H, rise, t, face=None, look=(0, 0), s=1.0):
    """Old bar shaker made of glass: water with one blob of wax. rise 0 = wax sits at the bottom, 1 = floating at the top."""
    H = int(H)
    wob = .02 * S_(t * 5)
    y = .86 - .62 * rise
    r = .135 + .02 * S_(t * 6) * (0 < rise < 1)
    B = [(wob * .6, y, r), (wob, y - .07 * S_(math.pi * rise), r * .8), (-wob * .6, y + .11 * S_(math.pi * rise), r * .62)]
    if rise < .5:
        B.append((0, 1.02, .16 * (1 - rise * 2)))
    g = vessel(int(H * .78), shaker_prof, B, ((196, 226, 236), (226, 240, 240)), ((226, 74, 52), (255, 150, 84)))
    im = Image.new('RGBA', (int(H * .7), H), (0, 0, 0, 0))
    c = im.width / 2
    im.alpha_composite(g, (int(c - g.width / 2), int(H * .21)))

    def cap():
        mm = Image.new('RGBA', im.size, (0, 0, 0, 0))
        m = (214, 214, 222)
        lit(mm, lambda d: [d.pieslice([c - H * .115, H * .075, c + H * .115, H * .33], 180, 360, fill=m), d.rectangle([c - H * .115, H * .20, c + H * .115, H * .235], fill=m)], H * .05, None, light=.9, dark=.55)
        lit(mm, lambda d: d.rounded_rectangle([c - H * .045, 2, c + H * .045, H * .095], H * .02, fill=m), H * .03, None, light=.9, dark=.55)
        lit(mm, lambda d: d.rounded_rectangle([c - H * .13, H * .205, c + H * .13, H * .24], 8, fill=dk(m, .85)), 9, (0, 4, 4, .4), light=.8)
        return mm
    im.alpha_composite(memo(('tcap', H), cap))
    if face:
        obj_face(ImageDraw.Draw(im), c + wob * H * .5, H * .21 + H * .78 * y, H * .038, face, look)
    if s != 1:
        im = im.resize((max(2, int(im.width * s)), max(2, int(H * s))), Image.BILINEAR)
    drop(img, im, cx - im.width / 2, base - im.height, (10, 14, 14, .3))


def egg(w=300, face=None, look=(0, 0), talk=False, col=(246, 214, 178)):
    def mk():
        def fn(im, ss):
            k = w * ss
            p = [(k * (.5 + .44 * C_(a) * (1 + .13 * S_(a))), k * (.68 + .60 * S_(a))) for a in np.linspace(0, 2 * math.pi, 90)]
            lit(im, lambda d: d.polygon(p, fill=col), k * .42, None, dark=.40, light=.36)
            d = ImageDraw.Draw(im)
            rng = np.random.default_rng(3)
            for _ in range(26):
                a, r = rng.uniform(0, 6.28), rng.uniform(0, .36)
                x, y, z = k * (.5 + r * C_(a)), k * (.68 + r * 1.3 * S_(a)), rng.uniform(.004, .010) * k
                d.ellipse([x - z, y - z, x + z, y + z], fill=(214, 166, 124))
        return aa(w, w * 1.36, fn)
    im = memo(('egg', w, col), mk)
    if face:
        im = im.copy()
        obj_face(ImageDraw.Draw(im), w / 2, w * .66, w * .085, face, look, talk)
    return im


def stove(img, y, t, on=True, cx=CX, w=760):
    """Little old gas cooker top."""
    def mk():
        im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
        lit(im, lambda d: d.rounded_rectangle([cx - w * .80, y + 40, cx + w * .80, PH + 60], 40, fill=(238, 232, 214)), 60, (0, 0, 20, .4))
        lit(im, lambda d: d.rounded_rectangle([cx - w * .84, y + 26, cx + w * .84, y + 96], 24, fill=(70, 74, 84)), 24, (0, 16, 14, .5), light=.6)
        for j in (-2, -1, 1, 2):
            lit(im, lambda d: d.ellipse([cx + j * w * .27 - 52, y + 180, cx + j * w * .27 + 52, y + 284], fill=(190, 52, 48)), 34, (4, 12, 10, .45), light=.5)
            lit(im, lambda d: d.rounded_rectangle([cx + j * w * .27 - 11, y + 186, cx + j * w * .27 + 11, y + 278], 9, fill=(246, 236, 220)), 9, (2, 4, 4, .4))
        lit(im, lambda d: d.rounded_rectangle([cx - w * .62, y + 380, cx + w * .62, PH + 80], 30, fill=(214, 206, 188)), 24, (0, 0, 14, .4))
        return im
    img.alpha_composite(memo(('stove', y, cx, w), mk))
    if on:
        glow_at(img, cx, y, 330, (90, 150, 255), .7)
        def fl(d, k0, c, h):
            for j in range(13):
                x = cx - w * .38 + j * w * .76 / 12
                hh = h * (.75 + .25 * S_(t * 21 + j * 2.1))
                d.polygon(bez((x - 22 * k0, y + 26), (x - 20 * k0, y + 26 - hh * .5), (x + 6 * S_(t * 17 + j), y + 26 - hh), 8) + bez((x + 6 * S_(t * 17 + j), y + 26 - hh), (x + 20 * k0, y + 26 - hh * .5), (x + 22 * k0, y + 26), 8), fill=c)
        lit(img, lambda d: fl(d, 1.2, (60, 130, 250), 96), 8, None, dark=.1)
        lit(img, lambda d: fl(d, .7, (190, 226, 255), 60), 6, None, dark=.1)
    for j in (-1, 0, 1):
        lit(img, lambda d: d.rounded_rectangle([cx + j * w * .32 - 14, y - 34, cx + j * w * .32 + 14, y + 40], 6, fill=(44, 46, 54)), 9, (2, 4, 4, .4), light=.5)


def pan_back(img, cx, y, w):
    """y = rim centre line."""
    lit(img, lambda d: d.ellipse([cx - w / 2, y - w * .13, cx + w / 2, y + w * .13], fill=(214, 128, 84)), 12, None, light=.6)
    lit(img, lambda d: d.ellipse([cx - w * .475, y - w * .112, cx + w * .475, y + w * .118], fill=(120, 60, 44)), 20, None)
    lit(img, lambda d: d.ellipse([cx - w * .455, y - w * .075, cx + w * .455, y + w * .115], fill=(150, 206, 226)), 26, None, dark=.2, light=.3)


def pan_front(img, cx, y, w, h, t, boil=1.0):
    n = 60
    fr = [(cx - w * .5 * C_(a), y + w * .13 * S_(a)) for a in np.linspace(0, math.pi, n)]
    inn = [(cx - w * .455 * C_(a), y + .02 * w + w * .095 * S_(a)) for a in np.linspace(0, math.pi, n)]
    o = Ov(img, cx - w * .5, y - w * .1, cx + w * .5, y + w * .2)
    o.d.polygon([(a - o.x0, b - o.y0) for a, b in inn] + [(cx + w * .455 - o.x0, y - w * .02 - o.y0), (cx - w * .455 - o.x0, y - w * .02 - o.y0)], fill=(170, 220, 238, 120))
    o.commit(3)
    if boil:
        rng = np.random.default_rng(5)
        L = []
        for k in range(26):
            x, z, p = rng.uniform(-.42, .42), rng.uniform(-.04, .09), rng.uniform(0, 1)
            q = (t * 2.6 + p) % 1
            r = 6 + 22 * q * boil
            L.append((cx + x * w, y + z * w - 8 * q, r))
        lit(img, lambda d: [d.ellipse([a - r, b - r * .8, a + r, b + r * .8], fill=(222, 244, 252)) for a, b, r in L], 10, (1, 3, 3, .25), dark=.25, light=.6)

    def body():
        im = Image.new('RGBA', (int(w * 1.2), int(h + w * .5)), (0, 0, 0, 0))
        c, y0 = w * .6, w * .2
        top = [(c - w * .5 * C_(a), y0 + w * .13 * S_(a)) for a in np.linspace(0, math.pi, n)]
        bot = [(c + w * .47 * C_(a), y0 + h + w * .11 * S_(a)) for a in np.linspace(0, math.pi, n)]
        lit(im, lambda d: d.polygon(top + bot, fill=(210, 116, 72)), w * .13, None, light=.7, dark=.55)
        lit(im, lambda d: d.line(top, fill=(240, 164, 116), width=int(w * .022), joint='curve'), 7, (0, 6, 6, .4), light=.7)
        gl = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(gl).line([(c - w * .36, y0 + w * .14), (c - w * .34, y0 + h)], fill=(255, 240, 220, 150), width=int(w * .04))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(12)))
        return im
    sp = memo(('panf', w, h), body)
    drop(img, sp, cx - w * .6, y - w * .2, None)
    # handle
    lit(img, lambda d: d.rounded_rectangle([cx + w * .47, y + w * .06, cx + w * .92, y + w * .13], 24, fill=(70, 46, 40)), 22, (4, 10, 10, .4), light=.5)


# ------------------------------------------------------------------ water toy (own design: teal body, orange pump, round clear tank)
def blaster(w=900, fill=.7, face=None):
    fill = round(fill, 1)

    def mk():
        def fn(im, ss):
            k = w * ss / 1000
            R = lambda d, x0, y0, x1, y1, r, c: d.rounded_rectangle([x0 * k, y0 * k, x1 * k, y1 * k], r * k, fill=c)
            T, O, U = (34, 176, 190), (255, 128, 44), (118, 78, 200)
            lit(im, lambda d: d.polygon([(250 * k, 380 * k), (380 * k, 380 * k), (330 * k, 640 * k), (180 * k, 640 * k)], fill=U), 40 * k, None)
            for j in range(4):
                lit(im, lambda d: d.line([((232 - 14 * j) * k, (450 + 46 * j) * k), ((330 - 14 * j) * k, (450 + 46 * j) * k)], fill=dk(U, .75), width=int(12 * k)), 5 * k, None)
            lit(im, lambda d: d.arc([360 * k, 360 * k, 480 * k, 500 * k], 0, 200, fill=T, width=int(24 * k)), 10 * k, None)
            lit(im, lambda d: d.polygon([(400 * k, 390 * k), (432 * k, 390 * k), (412 * k, 466 * k), (392 * k, 460 * k)], fill=O), 12 * k, None)
            lit(im, lambda d: [R(d, 640, 235, 930, 300, 26, (240, 240, 246))], 26 * k, None, light=.6)
            lit(im, lambda d: [R(d, 905, 215, 975, 320, 22, O), R(d, 965, 240, 996, 296, 10, dk(O, .8))], 26 * k, (0, 5 * k, 5 * k, .4), light=.55)
            lit(im, lambda d: [R(d, 70, 230, 680, 405, 70, T), d.polygon([(70 * k, 260 * k), (20 * k, 210 * k), (120 * k, 205 * k), (200 * k, 235 * k)], fill=T)], 62 * k, (0, 8 * k, 8 * k, .4), light=.45, dark=.45)
            lit(im, lambda d: [R(d, 600, 330, 850, 430, 44, O)], 40 * k, (0, 8 * k, 8 * k, .4), light=.5)
            for j in range(5):
                lit(im, lambda d: R(d, 635 + 40 * j, 345, 651 + 40 * j, 418, 8, dk(O, .78)), 6 * k, None)
            # tank
            tk = Image.new('RGBA', im.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(tk)
            d.ellipse([200 * k, 20 * k, 520 * k, 250 * k], fill=(214, 240, 250))
            wt = Image.new('RGBA', im.size, (0, 0, 0, 0))
            ImageDraw.Draw(wt).ellipse([212 * k, 30 * k, 508 * k, 240 * k], fill=(70, 160, 246))
            a = np.array(wt); a[:int((240 - 210 * fill) * k)] = 0
            tk.alpha_composite(Image.fromarray(a))
            drop(im, shade(tk, 90 * k, .4, .5), 0, 0, (0, 6 * k, 6 * k, .4))
            ImageDraw.Draw(im).ellipse([250 * k, 60 * k, 320 * k, 100 * k], fill=(255, 255, 255))
            lit(im, lambda d: R(d, 300, 215, 420, 262, 16, O), 18 * k, (0, 4 * k, 4 * k, .4), light=.5)
            lit(im, lambda d: [d.polygon([((150 + 90 * j) * k, 300 * k), ((205 + 90 * j) * k, 300 * k), ((180 + 90 * j) * k, 345 * k), ((125 + 90 * j) * k, 345 * k)], fill=(255, 226, 90)) for j in range(4)], 8 * k, (1, 3 * k, 3 * k, .3))
            gl = Image.new('RGBA', im.size, (0, 0, 0, 0))
            ImageDraw.Draw(gl).line([(130 * k, 256 * k), (640 * k, 256 * k)], fill=(255, 255, 255, 170), width=int(12 * k))
            im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(4 * k)))
            if face:
                obj_face(ImageDraw.Draw(im), 360 * k, 150 * k, 30 * k, face)
        return aa(w, w * .66, fn)
    return memo(('blast', w, fill, face), mk)


def stream(img, p0, p1, w, t, prog=1.0, sag=0, spray=True, seed=1):
    """Thick lively jet of water from p0 to p1."""
    if prog <= 0:
        return
    n = 40
    pts = []
    for k in range(int(n * min(1, prog)) + 1):
        u = k / n
        pts.append((p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u + sag * 4 * u * (u - 1) * -1 * -1 + sag * u * u * 2, u))
    if len(pts) < 3:
        return
    P_ = np.array([(a, b) for a, b, _ in pts])
    g = np.gradient(P_, axis=0)
    nn = np.stack([-g[:, 1], g[:, 0]], 1) / np.maximum(np.hypot(g[:, 0], g[:, 1]), 1e-6)[:, None]
    def rib(k, o=0, c=None, wd=1.0):
        W_ = np.array([w * wd * (.55 + .6 * u) * (1 + .12 * S_(u * 24 - t * 40 + k)) for _, _, u in pts])
        a, b = P_ + nn * (W_ * .5 + o * W_)[:, None], P_ - nn * (W_ * .5 - o * W_)[:, None]
        return [tuple(q) for q in a] + [tuple(q) for q in b[::-1]]
    lit(img, lambda d: d.polygon(rib(0), fill=(70, 164, 240)), w * .4, (6, 14, 12, .35), dark=.3, light=.5)
    lit(img, lambda d: d.polygon(rib(2, -.05, wd=.55), fill=(150, 214, 252)), w * .2, None, dark=.1, light=.5)
    lit(img, lambda d: d.polygon(rib(4, -.12, wd=.16), fill=(255, 255, 255)), 4, None, dark=0, light=.2)
    rng = np.random.default_rng(seed)
    L = []
    for k in range(26):
        u0, sd, sp_, r = rng.uniform(0, 1), rng.choice([-1, 1]), rng.uniform(.6, 1.7), rng.uniform(.06, .17) * w
        u = (u0 + t * 1.6) % 1
        if u > prog:
            continue
        i = int(u * (len(pts) - 1) / max(prog, .01)) if prog < 1 else int(u * (len(pts) - 1))
        i = min(i, len(pts) - 1)
        x, y = P_[i] + nn[i] * sd * w * sp_ * (.45 + .35 * u)
        L.append((x, y, r))
    lit(img, lambda d: [d.ellipse([a - r, b - r, a + r, b + r], fill=(120, 200, 250)) for a, b, r in L], 7, (2, 5, 4, .3), light=.7, dark=.2)
    if spray:
        x, y = P_[-1]
        L = []
        for k in range(30):
            a, v0, p = rng.uniform(0, 6.28), rng.uniform(.4, 1), rng.uniform(0, 1)
            q = (t * 3 + p) % 1
            L.append((x + C_(a) * v0 * w * 3.4 * q, y + S_(a) * v0 * w * 3.4 * q + w * 1.4 * q * q, w * .20 * (1 - q) + 5))
        lit(img, lambda d: [d.ellipse([a - r, b - r, a + r, b + r], fill=(170, 224, 252)) for a, b, r in L], 9, (2, 5, 4, .3), light=.7, dark=.2)


def drops(img, x, y, t, t0, n=22, v=900, seed=2, col=(120, 200, 250)):
    q = t - t0
    if not 0 <= q < 1.1:
        return
    rng = np.random.default_rng(seed)
    L = []
    for _ in range(n):
        a, s, r = rng.uniform(-3.0, -.14), rng.uniform(.4, 1), rng.uniform(9, 26)
        L.append((x + C_(a) * v * s * q, y + S_(a) * v * s * q + 1300 * q * q, r))
    lit(img, lambda d: [d.ellipse([a - r, b - r * 1.2, a + r, b + r], fill=col) for a, b, r in L], 9, (2, 5, 4, .3), light=.7, dark=.2)


def duck(w=260):
    def mk():
        def fn(im, ss):
            k = w * ss / 300
            y = (255, 212, 50)
            lit(im, lambda d: [d.ellipse([20 * k, 130 * k, 250 * k, 270 * k], fill=y), d.polygon([(30 * k, 180 * k), (4 * k, 110 * k), (90 * k, 150 * k)], fill=y)], 50 * k, None)
            lit(im, lambda d: d.ellipse([140 * k, 30 * k, 270 * k, 160 * k], fill=y), 50 * k, (0, 6 * k, 6 * k, .35))
            lit(im, lambda d: d.ellipse([236 * k, 84 * k, 298 * k, 118 * k], fill=(250, 120, 40)), 14 * k, (0, 3 * k, 3 * k, .4))
            lit(im, lambda d: d.ellipse([70 * k, 160 * k, 170 * k, 230 * k], fill=(246, 190, 36)), 26 * k, (0, 4 * k, 4 * k, .35))
            d = ImageDraw.Draw(im)
            d.ellipse([205 * k, 66 * k, 235 * k, 98 * k], fill=(255, 255, 255), outline=INK, width=int(3 * k))
            d.ellipse([214 * k, 74 * k, 230 * k, 92 * k], fill=INK)
        return aa(w, w, fn)
    return memo(('duck', w), mk)


# ================================================================== settings
@cached
def shoe_plate():
    """Bright shoe boutique: arches of shelves full of shoes, pendant lamps, rug."""
    im = to_img(vgrad(PW, PH, [(0, '#5f3f8f'), (.4, '#8a5bb0'), (.75, '#a873bd')])).convert('RGBA')
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 108):
        d.rectangle([x, 0, x + 54, PH], fill=(118, 80, 164))
    cols = [(255, 196, 60), (60, 190, 190), (250, 120, 160), (90, 130, 230), (250, 250, 250), (110, 190, 110), (255, 140, 70), (60, 50, 70)]
    for a, (x0, x1) in enumerate(((24, 420), (452, 846), (878, 1272))):
        c = (x0 + x1) / 2
        r = (x1 - x0) / 2
        lit(im, lambda q: [q.pieslice([x0 - 18, 400, x1 + 18, 400 + 2 * r + 36], 180, 360, fill=(250, 232, 240)), q.rectangle([x0 - 18, 400 + r + 16, x1 + 18, 1640], fill=(250, 232, 240))], 20, (6, 14, 14, .4))
        lit(im, lambda q: [q.pieslice([x0, 418, x1, 418 + 2 * r], 180, 360, fill=(236, 150, 180)), q.rectangle([x0, 416 + r, x1, 1640], fill=(236, 150, 180))], 26, None, dark=.5)
        glow_at(im, int(c), 560, 260, (255, 236, 200), .75)
        for j, y in enumerate((760, 1000, 1240, 1480)):
            lit(im, lambda q: q.rounded_rectangle([x0 + 4, y, x1 - 4, y + 22], 6, fill=(255, 246, 240)), 9, (0, 16, 12, .5))
            for m in range(2):
                sp = heel(176, cols[(a * 3 + j * 2 + m) % 8])
                if m:
                    sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
                drop(im, sp, c - 190 + m * 196, y - 152, (4, 7, 7, .4))
    for x in (330, 966):
        d = ImageDraw.Draw(im)
        d.line([(x, 0), (x, 250)], fill=(70, 50, 70), width=7)
        lit(im, lambda q: q.pieslice([x - 100, 230, x + 100, 430], 180, 360, fill=(255, 206, 90)), 34, None, light=.5)
        glow_at(im, x, 350, 230, (255, 236, 170), .9)
    im = floorboards(im, 1640, (214, 160, 134), 5)
    lit(im, lambda q: q.ellipse([40, 1760, PW - 40, 2330], fill=(250, 238, 232)), 20, (0, 8, 10, .3), dark=.2)
    lit(im, lambda q: q.ellipse([100, 1796, PW - 100, 2296], fill=(236, 110, 150)), 12, None, dark=.15)
    im = dof(im, 1640, 6, 60)
    im = light_shafts(im, [[(260, 330), (400, 330), (640, 2250), (0, 2250)], [(896, 330), (1036, 330), (1296, 2250), (660, 2250)]], (255, 240, 210), .20, 50)
    return finish_plate(im.convert('RGB'), .34, 4)


@cached
def persia_plate():
    """Golden-hour desert town: mud-brick walls, domes, palms, far mountains."""
    im = to_img(vgrad(PW, PH, [(0, '#3f7fc4'), (.32, '#8fc4e2'), (.55, '#ffd9a0'), (1, '#f0b070')])).convert('RGBA')
    glow_at(im, 960, 900, 520, (255, 240, 190), .95)
    lit(im, lambda q: q.polygon([(0, 1240), (160, 1010), (300, 1110), (470, 930), (690, 1130), (860, 1000), (1090, 1150), (1296, 1040), (1296, 1500), (0, 1500)], fill=(206, 146, 128)), 40, None, dark=.2)
    w = (226, 172, 112)
    for x, y, r, c in ((230, 1130, 130, (72, 160, 170)), (1050, 1160, 110, (232, 190, 130)), (640, 1180, 90, (232, 190, 130))):
        lit(im, lambda q: q.rectangle([x - r * 1.15, y, x + r * 1.15, 1600], fill=w), 30, (8, 6, 12, .4))
        lit(im, lambda q: q.polygon(bez((x - r, y + 6), (x - r * 1.15, y - r * .9), (x, y - r * 1.35), 14) + bez((x, y - r * 1.35), (x + r * 1.15, y - r * .9), (x + r, y + 6), 14), fill=c), r * .6, None, light=.45)
        lit(im, lambda q: [q.rectangle([x - 5, y - r * 1.35 - 60, x + 5, y - r * 1.3], fill=GOLD), q.ellipse([x - 13, y - r * 1.35 - 74, x + 13, y - r * 1.35 - 48], fill=GOLD)], 5, None)
        lit(im, lambda q: [q.rounded_rectangle([x + j * r * .62 - r * .17, y + 70, x + j * r * .62 + r * .17, y + 210], r * .17, fill=(110, 66, 50)) for j in (-1, 0, 1)], 10, None)
    lit(im, lambda q: [q.rectangle([-20, 1390, PW + 20, 1650], fill=(214, 156, 98))] + [q.rectangle([x, 1350, x + 64, 1400], fill=(214, 156, 98)) for x in range(-10, PW, 108)], 26, (0, -8, 14, .3))
    lit(im, lambda q: [q.pieslice([540, 1410, 760, 1630], 180, 360, fill=(96, 56, 44)), q.rectangle([540, 1520, 760, 1660], fill=(96, 56, 44))], 14, None)
    for x, h in ((90, 640), (1210, 720)):
        lit(im, lambda q: q.polygon(bez((x - 26, 1700), (x + 20, 1700 - h * .5), (x + 4, 1700 - h), 14) + bez((x + 32, 1700 - h), (x + 56, 1700 - h * .5), (x + 30, 1700), 14), fill=(150, 98, 60)), 18, (6, 6, 8, .4))
        for a in (-2.9, -2.4, -1.9, -1.2, -.7, -.2, .2, 3.3):
            ex, ey = x + 16 + C_(a) * 200, 1700 - h + S_(a) * 120 + 60
            mx, my = x + 16 + C_(a) * 110, 1700 - h + S_(a) * 130 - 20
            lit(im, lambda q: q.polygon(bez((x + 16, 1700 - h - 8), (mx, my - 26), (ex, ey), 12) + bez((ex, ey), (mx, my + 26), (x + 16, 1700 - h + 14), 12), fill=(74, 142, 76)), 16, (3, 8, 7, .4))
    im = dof(im, 1650, 5, 60)
    arr = np.array(im.convert('RGB')).astype(np.float32)
    y0 = 1630
    h = PH - y0
    n = smooth_noise(h, PW, 90, 5, 4)
    g = cv2.resize(np.random.default_rng(3).normal(0, 1, (h // 4, PW // 4)).astype(np.float32), (PW, h))
    k = np.clip(np.arange(h) / 24, 0, 1)[:, None, None]
    arr[y0:] = arr[y0:] * (1 - k) + k * np.array([236, 184, 118], np.float32) * (.80 + .26 * n + .03 * g)[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    im = light_shafts(im, [[(900, 800), (1050, 800), (700, 2300), (100, 2300)]], (255, 230, 170), .22, 70)
    return finish_plate(im.convert('RGB'), .32, 3)


@cached
def palace_plate():
    """Golden hall of mirrors: arched windows, chandeliers, marble floor."""
    im = to_img(vgrad(PW, PH, [(0, '#8a5a34'), (.3, '#e8c890'), (1, '#f2dcb0')])).convert('RGBA')
    for x in (150, 648, 1146):
        lit(im, lambda q: [q.pieslice([x - 180, 520, x + 180, 880], 180, 360, fill=GOLD), q.rectangle([x - 180, 700, x + 180, 1620], fill=GOLD)], 26, (8, 12, 14, .45), light=.6)
        g = to_img(vgrad(308, 900, [(0, '#9fd2f2'), (.6, '#dff0ea'), (1, '#9fcf96')])).convert('RGBA')
        m = Image.new('L', (308, 1064), 0)
        q = ImageDraw.Draw(m); q.pieslice([0, 0, 308, 308], 180, 360, fill=255); q.rectangle([0, 154, 308, 1064], fill=255)
        im.paste(g.resize((308, 1064)), (int(x - 154), 546), m)
        lit(im, lambda q: [q.ellipse([x - 120 + 80 * j - 60, 1440 - 40 * (j % 2), x - 120 + 80 * j + 60, 1640], fill=(88, 156, 90)) for j in range(4)], 30, None)
        lit(im, lambda q: [q.rectangle([x - 7, 560, x + 7, 1610], fill=(255, 246, 226))] + [q.rectangle([x - 152, y - 6, x + 152, y + 6], fill=(255, 246, 226)) for y in (720, 1000, 1280)], 6, (2, 4, 4, .3))
    for x in (399, 897):
        lit(im, lambda q: q.rectangle([x - 52, 480, x + 52, 1640], fill=(236, 226, 214)), 44, (8, 6, 14, .4))
        lit(im, lambda q: [q.rounded_rectangle([x - 70, 460, x + 70, 540], 14, fill=GOLD), q.rounded_rectangle([x - 70, 1570, x + 70, 1640], 14, fill=GOLD)], 22, (0, 12, 10, .4), light=.6)
    for s, x in ((-1, 0), (1, PW)):
        lit(im, lambda q: [q.polygon([(x - s * (0 + 44 * j), 380), (x - s * (52 + 44 * j), 380), (x - s * (24 + 34 * j), 1660), (x - s * (-20 + 34 * j), 1660)], fill=(176, 34, 52)) for j in range(4)], 22, (6, 8, 10, .4))
    lit(im, lambda q: q.rectangle([0, 340, PW, 440], fill=GOLD), 30, (0, 16, 14, .4), light=.6)
    for x in (330, 966):
        ImageDraw.Draw(im).line([(x, 0), (x, 300)], fill=GOLD, width=9)
        lit(im, lambda q: [q.arc([x - 170, 160, x + 170, 380], 0, 180, fill=GOLD, width=18), q.arc([x - 95, 200, x + 95, 380], 0, 180, fill=GOLD, width=14), q.ellipse([x - 30, 340, x + 30, 400], fill=GOLD)], 9, (2, 5, 5, .4), light=.7)
        for j in (-1, -.55, 0, .55, 1):
            lit(im, lambda q: q.rounded_rectangle([x + j * 162 - 9, 218, x + j * 162 + 9, 272], 4, fill=(255, 252, 240)), 7, None)
            glow_at(im, int(x + j * 162), 200, 80, (255, 226, 140), .95)
    # marble
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1640, PW, PH], fill=(244, 236, 224))
    ys = [1640 + 664 * (r / 8) ** 1.7 for r in range(9)]
    for r in range(8):
        for c in range(-12, 13):
            if (r + c) % 2:
                f = lambda y: .42 + .95 * (y - 1640) / 664
                a, b = f(ys[r]), f(ys[r + 1])
                d.polygon([(CX + c * 190 * a, ys[r]), (CX + (c + 1) * 190 * a, ys[r]), (CX + (c + 1) * 190 * b, ys[r + 1]), (CX + c * 190 * b, ys[r + 1])], fill=(150, 112, 96))
    lit(im, lambda q: q.rectangle([0, 1618, PW, 1656], fill=(230, 200, 150)), 12, (0, 10, 8, .4))
    im = dof(im, 1640, 6, 60)
    im = light_shafts(im, [[(560, 600), (740, 600), (900, 2300), (300, 2300)], [(1060, 600), (1240, 600), (1500, 2300), (920, 2300)]], (255, 244, 210), .24, 50)
    return finish_plate(im.convert('RGB'), .32, 6)


@cached
def night_plate():
    """Cosy teen bedroom at night: string lights, moon window, bed, plants, posters."""
    im = to_img(vgrad(PW, PH, [(0, '#2b1c5c'), (.6, '#4a2c86'), (1, '#5a3690')])).convert('RGBA')
    d = ImageDraw.Draw(im)
    for x in range(0, PW, 130):
        d.line([(x, 0), (x, 1700)], fill=(56, 36, 104), width=4)
    lit(im, lambda q: q.rounded_rectangle([90, 520, 540, 1080], 18, fill=(230, 214, 246)), 14, (8, 14, 14, .45))
    im.paste(to_img(vgrad(396, 506, [(0, '#0f1a4a'), (1, '#36509c')])).convert('RGBA'), (117, 547))
    rng = np.random.default_rng(3)
    for _ in range(40):
        x, y, r = rng.uniform(125, 505), rng.uniform(555, 1000), rng.uniform(1.5, 4)
        ImageDraw.Draw(im).ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220))
    lit(im, lambda q: q.ellipse([350, 610, 470, 730], fill=(255, 244, 200)), 40, None)
    glow_at(im, 410, 670, 170, (255, 240, 190), .7)
    lit(im, lambda q: [q.rectangle([309, 540, 323, 1060], fill=(230, 214, 246)), q.rectangle([110, 790, 520, 804], fill=(230, 214, 246))], 6, (2, 4, 4, .3))
    for x, y, w, h, c in ((700, 560, 220, 290, (255, 120, 150)), (960, 520, 240, 300, (80, 200, 210)), (830, 880, 200, 200, (255, 200, 80))):
        lit(im, lambda q: q.rectangle([x, y, x + w, y + h], fill=(250, 246, 255)), 6, (6, 10, 9, .45), dark=.15)
        lit(im, lambda q: q.rectangle([x + 14, y + 14, x + w - 14, y + h - 14], fill=c), 8, None, dark=.15)
        lit(im, lambda q: q.ellipse([x + w * .28, y + h * .28, x + w * .72, y + h * .28 + w * .44], fill=(255, 250, 240)), 24, (3, 6, 6, .3))
    shelf_row(im, 660, 1290, 1240, (120, 80, 160))
    for j, (c, h) in enumerate((((240, 110, 130), 170), ((90, 190, 200), 200), ((250, 200, 90), 150), ((130, 110, 220), 190), ((240, 240, 250), 160))):
        lit(im, lambda q: q.rounded_rectangle([720 + 48 * j, 1240 - h, 762 + 48 * j, 1240], 5, fill=c), 12, (4, 5, 6, .4))
    lit(im, lambda q: q.polygon([(1080, 1150), (1200, 1150), (1180, 1240), (1100, 1240)], fill=(230, 130, 90)), 20, (4, 6, 6, .4))
    lit(im, lambda q: [q.ellipse([1140 + C_(a) * 60 - 38, 1090 + S_(a) * 56 - 38, 1140 + C_(a) * 60 + 38, 1090 + S_(a) * 56 + 38], fill=(80, 180, 120)) for a in np.linspace(2.8, 6.6, 6)], 22, (3, 5, 5, .4))
    pts = bez((-20, 380), (330, 560), (650, 400), 16) + bez((650, 400), (980, 540), (1316, 370), 16)
    ImageDraw.Draw(im).line(pts, fill=(30, 20, 50), width=6)
    for k, p in enumerate(pts[1::3]):
        c = [(255, 220, 120), (255, 140, 180), (140, 220, 255)][k % 3]
        lit(im, lambda q: q.ellipse([p[0] - 14, p[1], p[0] + 14, p[1] + 36], fill=c), 10, None)
        glow_at(im, int(p[0]), int(p[1] + 18), 80, c, .85)
    im = floorboards(im, 1690, (110, 74, 120), 5)
    im = dof(im, 1680, 6, 60)
    return finish_plate(im.convert('RGB'), .42, 8)


@cached
def pub_plate():
    """Old English pub: wood panels, bottle shelves, dartboard, lamps, 1948 calendar."""
    im = Image.new('RGBA', (PW, PH), (120, 72, 46))
    _planks(ImageDraw.Draw(im), 0, 0, PW, 1750, (128, 78, 50), 4, 108, True)
    lit(im, lambda q: q.rounded_rectangle([60, 470, 800, 1230], 16, fill=(84, 48, 32)), 18, (8, 14, 14, .45))
    lit(im, lambda q: q.rectangle([90, 500, 770, 1200], fill=(66, 92, 78)), 30, None, dark=.5)
    B = [(60, 130, 80), (180, 70, 50), (220, 160, 60), (80, 110, 160), (230, 220, 190), (130, 60, 90)]
    for r, y in enumerate((720, 950, 1180)):
        for k in range(8):
            x = 134 + k * 84
            h = 150 + 24 * ((k * 5 + r) % 3)
            c = B[(k * 2 + r) % 6]
            lit(im, lambda q: [q.rounded_rectangle([x - 27, y - h * .66, x + 27, y], 12, fill=c), q.polygon([(x - 27, y - h * .62), (x + 27, y - h * .62), (x + 11, y - h * .82), (x - 11, y - h * .82)], fill=c), q.rectangle([x - 11, y - h, x + 11, y - h * .8], fill=c)], 18, (4, 5, 6, .4), light=.55)
            lit(im, lambda q: q.rounded_rectangle([x - 25, y - h * .46, x + 25, y - h * .20], 4, fill=(250, 240, 214)), 8, None, dark=.15)
        lit(im, lambda q: q.rectangle([84, y, 776, y + 24], fill=(150, 94, 58)), 9, (0, 14, 12, .5))
    # dartboard
    c, y, R = 1040, 690, 170
    lit(im, lambda q: q.ellipse([c - R - 26, y - R - 26, c + R + 26, y + R + 26], fill=(40, 32, 34)), 24, (8, 14, 14, .45))
    d = ImageDraw.Draw(im)
    for k in range(20):
        d.pieslice([c - R, y - R, c + R, y + R], k * 18 - 9, k * 18 + 9, fill=(240, 226, 190) if k % 2 else (52, 44, 46))
    for r0, wd in ((R, 14), (R * .6, 14)):
        for k in range(20):
            d.arc([c - r0, y - r0, c + r0, y + r0], k * 18 - 9, k * 18 + 9, fill=(206, 50, 48) if k % 2 else (50, 140, 80), width=wd)
    d.ellipse([c - 22, y - 22, c + 22, y + 22], fill=(50, 140, 80)); d.ellipse([c - 10, y - 10, c + 10, y + 10], fill=(206, 50, 48))
    lit(im, lambda q: [q.line([(c + 14, y - 6), (c + 90, y - 60)], fill=(230, 190, 90), width=12), q.polygon([(c + 80, y - 68), (c + 130, y - 92), (c + 110, y - 50)], fill=(80, 150, 220))], 6, (6, 10, 6, .4))
    # calendar
    lit(im, lambda q: q.rounded_rectangle([920, 950, 1170, 1240], 10, fill=(252, 246, 232)), 10, (6, 12, 10, .45), dark=.2)
    lit(im, lambda q: q.rounded_rectangle([920, 950, 1170, 1030], 10, fill=(190, 48, 46)), 16, None)
    put(im, outlined('1948', 92, (70, 44, 40), 2, (70, 44, 40), shadow=False), 1045, 1130)
    for x in (250, 1000):
        ImageDraw.Draw(im).line([(x, 0), (x, 270)], fill=(50, 34, 30), width=8)
        lit(im, lambda q: q.polygon([(x - 50, 260), (x + 50, 260), (x + 130, 390), (x - 130, 390)], fill=(40, 120, 90)), 30, None, light=.5)
        glow_at(im, x, 420, 330, (255, 210, 120), .95)
    lit(im, lambda q: q.rectangle([-10, 1400, PW + 10, 1760], fill=(110, 62, 40)), 24, (0, -6, 14, .4))
    lit(im, lambda q: [q.rounded_rectangle([30 + 320 * j, 1470, 310 + 320 * j, 1740], 14, fill=(130, 76, 48)) for j in range(4)], 14, (4, 8, 8, .4))
    lit(im, lambda q: q.rounded_rectangle([-20, 1360, PW + 20, 1412], 12, fill=(176, 112, 66)), 18, (0, 16, 14, .5), light=.5)
    im = floorboards(im, 1750, (120, 80, 56), 9)
    im = dof(im, 1740, 5.5, 60)
    im = light_shafts(im, [[(150, 400), (350, 400), (560, 2300), (-60, 2300)], [(900, 400), (1100, 400), (1300, 2300), (720, 2300)]], (255, 216, 140), .28, 50)
    return finish_plate(im.convert('RGB'), .40, 6)


@cached
def lab_plate():
    """Home workshop: pegboard with tools, shelves, blueprints, window."""
    im = to_img(vgrad(PW, PH, [(0, '#3a5a78'), (1, '#5c86a4')])).convert('RGBA')
    lit(im, lambda q: q.rounded_rectangle([40, 470, 720, 1130], 14, fill=(214, 170, 116)), 14, (8, 14, 14, .45))
    d = ImageDraw.Draw(im)
    for x in range(70, 710, 34):
        for y in range(500, 1120, 34):
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(166, 124, 78))
    G = (196, 202, 214)
    lit(im, lambda q: [q.line([(140, 560), (140, 800)], fill=(200, 60, 50), width=34), q.rounded_rectangle([80, 540, 220, 600], 12, fill=G)], 14, (6, 12, 9, .45), light=.6)
    lit(im, lambda q: [q.line([(300, 640), (300, 860)], fill=G, width=30), q.ellipse([258, 550, 342, 650], fill=G), q.ellipse([262, 840, 338, 916], fill=G)], 12, (6, 12, 9, .45), light=.6)
    lit(im, lambda q: [q.ellipse([283, 560, 317, 604], fill=(214, 170, 116))], 5, None)
    lit(im, lambda q: [q.rounded_rectangle([404, 560, 446, 700], 16, fill=(250, 180, 50)), q.rectangle([418, 690, 432, 880], fill=G)], 10, (6, 12, 9, .45), light=.6)
    lit(im, lambda q: q.polygon([(520, 560), (690, 640), (680, 676), (510, 640)], fill=G), 10, (6, 12, 9, .45), light=.6)
    lit(im, lambda q: q.arc([90, 890, 260, 1060], 0, 360, fill=(90, 180, 110), width=30), 14, (6, 12, 9, .45))
    # blueprint
    lit(im, lambda q: q.rectangle([800, 500, 1240, 900], fill=(46, 96, 190)), 8, (8, 14, 12, .45), dark=.2)
    d = ImageDraw.Draw(im)
    for x in range(820, 1240, 42):
        d.line([(x, 510), (x, 890)], fill=(70, 120, 210), width=2)
    for y in range(520, 900, 42):
        d.line([(805, y), (1235, y)], fill=(70, 120, 210), width=2)
    d.rounded_rectangle([860, 640, 980, 820], 16, outline=(255, 255, 255), width=7)
    d.ellipse([1050, 650, 1180, 780], outline=(255, 255, 255), width=7)
    d.line([(980, 700), (1050, 700)], fill=(255, 255, 255), width=7); d.line([(1115, 780), (1115, 850), (920, 850), (920, 820)], fill=(255, 255, 255), width=7)
    shelf_row(im, 780, 1290, 1130, (150, 98, 60))
    for j, (c, h) in enumerate((((230, 90, 60), 120), ((250, 200, 70), 150), ((90, 170, 210), 100), ((120, 190, 120), 140))):
        lit(im, lambda q: [q.rounded_rectangle([810 + 116 * j, 1130 - h, 906 + 116 * j, 1130], 10, fill=c), q.rectangle([806 + 116 * j, 1130 - h, 910 + 116 * j, 1130 - h + 24], fill=dk(c, .8))], 22, (5, 6, 7, .4))
    ImageDraw.Draw(im).line([(560, 0), (560, 240)], fill=(40, 44, 54), width=8)
    lit(im, lambda q: q.pieslice([450, 220, 670, 440], 180, 360, fill=(240, 90, 60)), 34, None, light=.5)
    glow_at(im, 560, 360, 340, (255, 236, 170), .95)
    im = floorboards(im, 1690, (150, 120, 96), 9)
    im = dof(im, 1680, 5.5, 60)
    im = light_shafts(im, [[(470, 340), (650, 340), (1050, 2300), (120, 2300)]], (255, 240, 200), .30, 50)
    return finish_plate(im.convert('RGB'), .36, 9)


@cached
def bath_plate():
    """Bright tiled bathroom: mirror, shelf, tub, towel, plant, checker floor."""
    im = Image.new('RGBA', (PW, PH), (134, 208, 206))
    d = ImageDraw.Draw(im)
    for r, y in enumerate(range(0, 1700, 108)):
        for x in range(0, PW + 108, 108):
            v = 1.0 + .05 * S_(x * 7.1 + y * 3.3)
            d.rounded_rectangle([x + 3, y + 3, x + 105, y + 105], 8, fill=tuple(min(255, int(c * v)) for c in ((150, 222, 220) if y > 700 else (250, 226, 200))))
    lit(im, lambda q: q.rectangle([0, 745, PW, 775], fill=(255, 150, 120)), 10, (0, 6, 6, .3))
    # window
    lit(im, lambda q: q.rounded_rectangle([880, 430, 1240, 900], 16, fill=(255, 255, 255)), 14, (8, 14, 12, .4))
    im.paste(to_img(vgrad(312, 422, [(0, '#8fd0f6'), (1, '#e6f6e0')])).convert('RGBA'), (904, 454))
    lit(im, lambda q: [q.rectangle([1053, 450, 1067, 880], fill=(255, 255, 255)), q.rectangle([900, 660, 1220, 674], fill=(255, 255, 255))], 6, (2, 4, 4, .3))
    # tub
    lit(im, lambda q: q.rounded_rectangle([700, 1330, 1420, 1690], 110, fill=(252, 252, 255)), 70, (-8, 14, 16, .4))
    lit(im, lambda q: q.rounded_rectangle([670, 1290, 1440, 1360], 34, fill=(255, 255, 255)), 22, (0, 14, 12, .4))
    lit(im, lambda q: [q.ellipse([740 + 90 * j - 60, 1210 - 26 * (j % 2), 740 + 90 * j + 66, 1320], fill=(250, 252, 255)) for j in range(6)], 34, (2, 5, 6, .3), dark=.18)
    drop(im, duck(150), 960, 1110, (4, 8, 8, .4))
    # towel
    lit(im, lambda q: q.rounded_rectangle([700, 960, 980, 980], 10, fill=(200, 206, 218)), 9, (4, 8, 6, .4), light=.7)
    lit(im, lambda q: q.rounded_rectangle([735, 960, 935, 1200], 12, fill=(255, 176, 70)), 26, (6, 12, 10, .4))
    # mirror
    lit(im, lambda q: q.ellipse([90, 380, 590, 940], fill=(240, 196, 96)), 24, (8, 14, 14, .45), light=.6)
    lit(im, lambda q: q.ellipse([118, 408, 562, 912], fill=(206, 236, 246)), 20, None, dark=.25)
    o = Ov(im, 118, 408, 562, 912)
    o.d.polygon([(90, 420), (210, 60), (270, 60), (150, 440)], fill=(255, 255, 255, 110))
    o.commit(4)
    # checker floor
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1690, PW, PH], fill=(252, 250, 246))
    ys = [1690 + 614 * (r / 7) ** 1.6 for r in range(8)]
    for r in range(7):
        for c in range(-10, 11):
            if (r + c) % 2:
                f = lambda y: .5 + .9 * (y - 1690) / 614
                a, b = f(ys[r]), f(ys[r + 1])
                d.polygon([(CX + c * 180 * a, ys[r]), (CX + (c + 1) * 180 * a, ys[r]), (CX + (c + 1) * 180 * b, ys[r + 1]), (CX + c * 180 * b, ys[r + 1])], fill=(80, 150, 170))
    lit(im, lambda q: q.rectangle([0, 1660, PW, 1700], fill=(255, 255, 255)), 12, (0, 10, 8, .4))
    im = dof(im, 1690, 5.5, 60)
    im = light_shafts(im, [[(900, 460), (1230, 460), (760, 2300), (120, 2300)]], (255, 250, 220), .24, 50)
    return finish_plate(im.convert('RGB'), .28, 12)


def sink(img, x, y, s=1.0, nozzle=True):
    """Pedestal sink; (x, y) = middle of the bowl rim."""
    def mk():
        im = Image.new('RGBA', (int(900 * s), int(1250 * s)), (0, 0, 0, 0))
        k = s
        c, r = 450 * k, 330 * k
        w = (252, 252, 255)
        lit(im, lambda d: d.polygon([(c - 90 * k, r + 100 * k), (c + 90 * k, r + 100 * k), (c + 130 * k, r + 900 * k), (c - 130 * k, r + 900 * k)], fill=w), 70 * k, None, dark=.45)
        lit(im, lambda d: d.pieslice([c - 330 * k, r - 250 * k, c + 330 * k, r + 270 * k], 0, 180, fill=w), 130 * k, (0, 14 * k, 14, .4), dark=.45)
        lit(im, lambda d: d.ellipse([c - 360 * k, r - 84 * k, c + 360 * k, r + 84 * k], fill=w), 24 * k, (0, 14 * k, 12, .4))
        lit(im, lambda d: d.ellipse([c - 290 * k, r - 48 * k, c + 290 * k, r + 58 * k], fill=(190, 216, 226)), 40 * k, None, dark=.5)
        m = (206, 212, 226)
        lit(im, lambda d: [d.line([(c, r - 60 * k), (c, r - 210 * k)], fill=m, width=int(56 * k)), d.ellipse([c - 40 * k, r - 250 * k, c + 40 * k, r - 170 * k], fill=m), d.line([(c, r - 210 * k), (c + 150 * k, r - 210 * k)], fill=m, width=int(50 * k))], 24 * k, (4, 10, 9, .4), light=.9, dark=.5)
        for sd, cc in ((-1, (226, 60, 60)), (1, (60, 120, 226))):
            lit(im, lambda d: [d.rounded_rectangle([c + sd * 200 * k - 20 * k, r - 120 * k, c + sd * 200 * k + 20 * k, r - 46 * k], 8 * k, fill=m), d.rounded_rectangle([c + sd * 200 * k - 60 * k, r - 150 * k, c + sd * 200 * k + 60 * k, r - 112 * k], 18 * k, fill=m)], 14 * k, (3, 6, 6, .4), light=.9, dark=.5)
            lit(im, lambda d: d.ellipse([c + sd * 200 * k - 15 * k, r - 146 * k, c + sd * 200 * k + 15 * k, r - 116 * k], fill=cc), 10 * k, None)
        if nozzle:             # home-made brass nozzle
            lit(im, lambda d: [d.rounded_rectangle([c + 130 * k, r - 250 * k, c + 230 * k, r - 170 * k], 14 * k, fill=(226, 164, 70)), d.polygon([(c + 226 * k, r - 246 * k), (c + 320 * k, r - 226 * k), (c + 320 * k, r - 194 * k), (c + 226 * k, r - 174 * k)], fill=(240, 184, 84))], 22 * k, (3, 7, 7, .4), light=.8, dark=.5)
            lit(im, lambda d: [d.rectangle([(c + (150 + 24 * j) * k), r - 252 * k, c + (160 + 24 * j) * k, r - 168 * k], fill=(180, 116, 44)) for j in range(3)], 4 * k, None)
        return im
    sp = memo(('sink', s, nozzle), mk)
    drop(img, sp, x - 450 * s, y - 330 * s, (12, 16, 16, .35))
    return x + 320 * s, y - 210 * s


@cached
def yard_plate():
    """Sunny American back yard: house, fence, tree, pool, bunting."""
    im = to_img(vgrad(PW, PH, [(0, '#2f94ea'), (.5, '#b4e6fc'), (1, '#e8f8f0')])).convert('RGBA')
    lit(im, lambda q: [q.ellipse([x - w, y - w * .36, x + w, y + w * .36], fill=(255, 255, 255)) for x, y, w in ((180, 520, 150), (300, 560, 170), (1000, 430, 150), (1120, 470, 170))], 50, None, dark=.14)
    lit(im, lambda q: q.rectangle([690, 830, 1300, 1500], fill=(250, 232, 190)), 30, (-8, 10, 14, .4))
    d = ImageDraw.Draw(im)
    for y in range(850, 1500, 34):
        d.line([(690, y), (1296, y)], fill=(226, 204, 158), width=4)
    lit(im, lambda q: q.polygon([(630, 850), (1010, 590), (1400, 850)], fill=(200, 80, 66)), 30, (0, 16, 14, .4))
    for x in (780, 1040):
        lit(im, lambda q: q.rectangle([x, 960, x + 170, 1180], fill=(255, 255, 255)), 12, (5, 8, 8, .4))
        lit(im, lambda q: [q.rectangle([x + 14 + 74 * j, 974 + 100 * r, x + 78 + 74 * j, 1066 + 100 * r], fill=(130, 196, 236)) for j in range(2) for r in range(2)], 12, None, light=.5)
    lit(im, lambda q: q.polygon([(150, 1560), (170, 1000), (250, 1000), (280, 1560)], fill=(140, 90, 56)), 34, (6, 8, 10, .4))
    lit(im, lambda q: [q.ellipse([x - r, y - r, x + r, y + r], fill=c) for x, y, r, c in ((80, 960, 160, (84, 168, 82)), (350, 930, 170, (92, 178, 86)), (210, 780, 190, (104, 192, 92)), (220, 980, 150, (76, 156, 76)))], 70, (0, 14, 14, .4))
    lit(im, lambda q: [q.polygon([(x, 1360), (x + 34, 1320), (x + 68, 1360), (x + 68, 1690), (x, 1690)], fill=(255, 250, 240)) for x in range(-10, PW, 84)], 14, (5, 8, 8, .4))
    lit(im, lambda q: [q.rectangle([0, y, PW, y + 26], fill=(240, 232, 218)) for y in (1420, 1570)], 9, (0, 6, 6, .3))
    im = dof(im, 1650, 5, 60)
    arr = np.array(im.convert('RGB')).astype(np.float32)
    y0 = 1650
    h = PH - y0
    n = smooth_noise(h, PW, 60, 5, 4)
    g = cv2.resize(np.random.default_rng(3).normal(0, 1, (h // 12, PW // 3)).astype(np.float32), (PW, h))
    k = np.clip(np.arange(h) / 30, 0, 1)[:, None, None]
    arr[y0:] = arr[y0:] * (1 - k) + k * np.array([112, 190, 78], np.float32) * (.82 + .26 * n + .07 * g)[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    im = light_shafts(im, [[(200, -100), (640, -100), (1100, 2300), (300, 2300)]], (255, 250, 210), .18, 70)
    return finish_plate(im.convert('RGB'), .26, 3)


def machine(img, x, y, t, s=1.0, frost=0.0):
    """Lonnie's home-made cooling machine: tank, copper coil, gauge, fan. (x, y) = bottom centre."""
    def mk():
        im = Image.new('RGBA', (int(900 * s), int(900 * s)), (0, 0, 0, 0))
        k = s
        B = lambda x0, y0, x1, y1: [x0 * k, y0 * k, x1 * k, y1 * k]
        lit(im, lambda d: d.rounded_rectangle(B(60, 720, 840, 800), 20 * k, fill=(96, 100, 116)), 24 * k, (0, 10, 10, .4), light=.5)
        lit(im, lambda d: d.rounded_rectangle(B(110, 300, 380, 730), 70 * k, fill=(220, 74, 60)), 90 * k, (6, 10, 12, .45), light=.5)
        lit(im, lambda d: [d.rectangle(B(108, 400, 382, 424), fill=(170, 48, 40)), d.rectangle(B(108, 620, 382, 644), fill=(170, 48, 40))], 12 * k, (0, 4, 4, .3))
        c = (226, 138, 78)
        lit(im, lambda d: [d.line([(240 * k, 300 * k), (240 * k, 200 * k), (520 * k, 200 * k), (520 * k, 300 * k)], fill=c, width=int(40 * k), joint='curve')], 18 * k, (4, 8, 8, .4), light=.8)
        for j in range(6):
            lit(im, lambda d: d.arc(B(450, 290 + 62 * j, 790, 390 + 62 * j), 0, 360, fill=c, width=int(28 * k)), 13 * k, (2, 7, 7, .45), light=.8)
        lit(im, lambda d: d.line([(790 * k, 640 * k), (860 * k, 640 * k)], fill=c, width=int(36 * k)), 16 * k, None, light=.8)
        lit(im, lambda d: d.ellipse(B(175, 460, 315, 600), fill=(240, 240, 246)), 20 * k, (3, 7, 7, .4), light=.6)
        lit(im, lambda d: d.ellipse(B(190, 475, 300, 585), fill=(255, 252, 240)), 8 * k, None, dark=.2)
        lit(im, lambda d: [d.rounded_rectangle(B(196, 250, 284, 306), 12 * k, fill=(206, 210, 222))], 14 * k, (0, 4, 4, .4), light=.8)
        return im
    sp = memo(('mach', s), mk)
    x0, y0 = x - 450 * s, y - 800 * s + 4 * S_(t * 34)
    drop(img, sp, x0, y0, (12, 18, 18, .4))
    d = ImageDraw.Draw(img)
    gx, gy = x0 + 245 * s, y0 + 530 * s
    a = -2.4 + 1.3 * S_(t * 4)
    d.line([(gx, gy), (gx + C_(a) * 46 * s, gy + S_(a) * 46 * s)], fill=(220, 40, 40), width=int(10 * s))
    d.ellipse([gx - 9 * s, gy - 9 * s, gx + 9 * s, gy + 9 * s], fill=(50, 44, 50))
    # water running round the coil
    L = []
    for j in range(6):
        for q in range(3):
            b = t * 7 + q * 2.1 + j
            if S_(b) > -.1:
                L.append((x0 + (620 + 158 * C_(b)) * s, y0 + (340 + 62 * j + 38 * S_(b)) * s))
    lit(img, lambda d: [d.ellipse([a - 17 * s, b - 17 * s, a + 17 * s, b + 17 * s], fill=(90, 190, 255)) for a, b in L], 9 * s, (1, 3, 3, .3), light=.8, dark=.2)
    return x0, y0


def snowflake(img, x, y, r, rot, a=255):
    o = Ov(img, x - r - 8, y - r - 8, x + r + 8, y + r + 8)
    c = r + 8
    for k in range(6):
        q = rot + k * math.pi / 3
        ex, ey = c + C_(q) * r, c + S_(q) * r
        o.d.line([(c, c), (ex, ey)], fill=(255, 255, 255, a), width=max(3, int(r * .12)))
        for s in (-1, 1):
            mx, my = c + C_(q) * r * .6, c + S_(q) * r * .6
            o.d.line([(mx, my), (mx + C_(q + s * .8) * r * .34, my + S_(q + s * .8) * r * .34)], fill=(255, 255, 255, a), width=max(2, int(r * .09)))
    o.commit()

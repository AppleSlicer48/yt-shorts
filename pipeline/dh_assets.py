"""Props and settings for 'Was Duncan Hines a Real Person?' (2026-12-18)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from base_scenes import CX, plate_img
from scenes import (_ss, _down, dk, lt, put, floor_shadow, cached, finish_plate, wood_floor, window, table_front,
                    kitchen_plate, booth_plate, cabin_plate, desk_plate, print_plate, hallway_plate, street_plate,
                    dining_plate, oldshop_plate, tree)
from cartoon import person, PRESETS, paste_person, talk_frame
from kk_assets import Ov

SSF = 2
SERIF = FONT_SERIF
GOLD = (255, 196, 40)
REDC = (232, 52, 60)
CREAM = (250, 244, 228)
INKC = (40, 30, 35)

DUNCAN = dict(skin='light', hair='side', hair_color=(205, 205, 210), top=(70, 78, 105), bottom=(60, 66, 90),
              tie=(180, 40, 50), glasses=True, hat='fedora', hat_color=(95, 82, 70))
DUNCAN_NOHAT = dict(DUNCAN, hat=None)
DUNCAN_APRON = dict(DUNCAN, hat=None, apron=(250, 250, 248))
TEEN = dict(PRESETS['girl'])
FRIEND = dict(PRESETS['boy'], skin='brown', hat=None, hair='curly', hair_color=(30, 22, 18), top=(250, 170, 60), bottom=(60, 70, 120))
DINER1 = dict(PRESETS['woman'], skin='light', hair='bun', hair_color=(120, 70, 40), top=(90, 150, 200), dress=True)
DINER2 = dict(PRESETS['salesman'], skin='medium', hat='fedora', hat_color=(60, 60, 70), top=(120, 90, 60), tie=(200, 160, 40))
DINER3 = dict(PRESETS['grandma'], skin='tan', top=(200, 90, 110))
WAITRESS = dict(PRESETS['woman'], skin='tan', hair='ponytail', hair_color=(60, 35, 25), top=(240, 120, 140), apron=(250, 250, 250), dress=True)

_C = {}


def cache(key, fn):
    if key not in _C:
        _C[key] = fn()
    return _C[key]


def P(img, look, x, floor, t, expr='happy', talk=False, arm_l=15, arm_r=15, scale=0.9, bob=1.0, phase=0.0, look_dir=0.0, shadow=True):
    b = math.sin(t * 5 + phase) * 6 * bob
    spr, anc = person(**look, expr=expr, talk=talk, arm_l=arm_l, arm_r=arm_r, scale=scale, look=look_dir)
    ox, oy = paste_person(img, spr, anc, x, floor + b, shadow=shadow)
    return {k: (v[0] + ox, v[1] + oy) for k, v in anc.items() if k != 'height'}


def u_(t, t0, dur):
    return clamp01((t - t0) / dur)


def soft_light(img, cx, cy, r, col=(255, 240, 200), a=0.35):
    ov = Ov(img, cx - r, cy - r, cx + r, cy + r)
    ov.d.ellipse(ov.b([cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7]), fill=col + (int(255 * a),))
    ov.commit(blur=r * 0.25)


def shade_rect(img, x0, y0, x1, y1, col=(0, 0, 0), a0=0.0, a1=0.35, vertical=True):
    """translucent gradient rectangle composited onto img"""
    w, h = int(x1 - x0), int(y1 - y0)
    if w <= 0 or h <= 0:
        return
    if vertical:
        g = np.linspace(a0, a1, h)[:, None] * np.ones((1, w))
    else:
        g = np.ones((h, 1)) * np.linspace(a0, a1, w)[None, :]
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = col
    arr[..., 3] = (np.clip(g, 0, 1) * 255).astype(np.uint8)
    paste_at(img, Image.fromarray(arr, 'RGBA'), int(x0), int(y0))


def stext(d, xy, txt, size, fill, anchor='mm', path=None, stroke=0, stroke_fill=None):
    f = font(size, path or FONT_BLACK)
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)


# ================================================================ props
def cake_slice_d(d, cx, cy, w, s=1, choc=True):
    """front-ish view of a layered cake slice (wedge) on a plate."""
    h = w * 0.62
    d.ellipse([cx - w * 0.62, cy + h * 0.38, cx + w * 0.62, cy + h * 0.72], fill=(245, 245, 248), outline=(190, 190, 200), width=max(1, int(3 * s)))
    sponge = (120, 70, 40) if choc else (250, 225, 160)
    frost = (90, 50, 30) if choc else (250, 245, 240)
    # wedge: top face + front face
    top = [(cx - w * 0.5, cy - h * 0.25), (cx + w * 0.15, cy - h * 0.48), (cx + w * 0.5, cy - h * 0.2), (cx - w * 0.15, cy + h * 0.02)]
    front_l = [(cx - w * 0.5, cy - h * 0.25), (cx - w * 0.15, cy + h * 0.02), (cx - w * 0.15, cy + h * 0.55), (cx - w * 0.5, cy + h * 0.28)]
    front_r = [(cx - w * 0.15, cy + h * 0.02), (cx + w * 0.5, cy - h * 0.2), (cx + w * 0.5, cy + h * 0.33), (cx - w * 0.15, cy + h * 0.55)]
    d.polygon(front_r, fill=sponge, outline=dk(sponge, 0.7))
    for k in (0.33, 0.66):
        y_l = cy + h * 0.02 + (h * 0.53) * k
        y_r = cy - h * 0.2 + (h * 0.53) * k
        d.line([(cx - w * 0.15, y_l), (cx + w * 0.5, y_r)], fill=frost, width=max(2, int(w * 0.05)))
    d.polygon(front_l, fill=frost, outline=dk(frost, 0.7))
    d.polygon(top, fill=lt(frost, 0.12), outline=dk(frost, 0.7))
    # cherry + drips
    d.ellipse([cx + w * 0.02, cy - h * 0.48, cx + w * 0.2, cy - h * 0.3], fill=(220, 30, 50), outline=(140, 20, 30))
    d.line([(cx + w * 0.11, cy - h * 0.46), (cx + w * 0.16, cy - h * 0.6)], fill=(60, 120, 40), width=max(2, int(w * 0.02)))
    for k in range(4):
        x = cx - w * 0.45 + k * w * 0.09
        d.ellipse([x, cy - h * 0.25 + k * h * 0.07, x + w * 0.05, cy - h * 0.1 + k * h * 0.07], fill=frost)


def cake_mix_box(w=620, name=True, tilt=0.0):
    """Generic cake-mix box (no real packaging design): pink front, cake illustration, plain-text name."""
    key = ('box', w, name)
    def mk():
        h = int(w * 1.5)
        side = int(w * 0.16)
        im, d = _ss(w + side + 20, h + side + 20)
        s = SSF
        W_, H_ = w * s, h * s
        sd = side * s
        ox, oy = 0, sd
        # side face (right) + top face
        d.polygon([(ox + W_, oy), (ox + W_ + sd, oy - sd), (ox + W_ + sd, oy + H_ - sd), (ox + W_, oy + H_)], fill=(200, 70, 105))
        d.polygon([(ox, oy), (ox + sd, oy - sd), (ox + W_ + sd, oy - sd), (ox + W_, oy)], fill=(250, 170, 195))
        d.line([(ox + W_ * 0.15 + sd * 0.5, oy - sd * 0.5), (ox + W_ * 0.85 + sd * 0.5, oy - sd * 0.5)], fill=(225, 120, 150), width=3 * s)
        # front
        d.rectangle([ox, oy, ox + W_, oy + H_], fill=(246, 120, 155))
        # front gradient bands
        for k in range(30):
            y = oy + H_ * k / 30
            c = lt((246, 120, 155), 0.12 * (1 - k / 30))
            d.rectangle([ox, y, ox + W_, y + H_ / 30 + 1], fill=c)
        # white top band with name
        d.rectangle([ox, oy + H_ * 0.05, ox + W_, oy + H_ * 0.27], fill=(255, 252, 245))
        d.rectangle([ox, oy + H_ * 0.27, ox + W_, oy + H_ * 0.29], fill=(200, 60, 90))
        if name:
            fs = int(W_ * 0.105)
            stext(d, (ox + W_ / 2, oy + H_ * 0.115), 'DUNCAN', fs, (190, 30, 60), path=SERIF)
            stext(d, (ox + W_ / 2, oy + H_ * 0.205), 'HINES', int(fs * 1.25), (190, 30, 60), path=SERIF)
        # big "CAKE MIX"
        stext(d, (ox + W_ / 2, oy + H_ * 0.37), 'CAKE MIX', int(W_ * 0.15), (255, 255, 255), stroke=int(5 * s), stroke_fill=(170, 40, 75))
        # yellow burst
        bx, by, br = ox + W_ * 0.78, oy + H_ * 0.52, W_ * 0.13
        pts = []
        for k in range(24):
            a = k * math.pi / 12
            r = br if k % 2 == 0 else br * 0.78
            pts.append((bx + math.cos(a) * r, by + math.sin(a) * r))
        d.polygon(pts, fill=(255, 215, 60), outline=(220, 150, 30))
        stext(d, (bx, by - br * 0.18), 'MOIST', int(br * 0.32), (170, 40, 75))
        stext(d, (bx, by + br * 0.22), '& RICH', int(br * 0.28), (170, 40, 75))
        # cake illustration
        cake_slice_d(d, ox + W_ * 0.44, oy + H_ * 0.72, W_ * 0.62, s)
        # bottom strip
        d.rectangle([ox, oy + H_ * 0.92, ox + W_, oy + H_], fill=(200, 60, 90))
        stext(d, (ox + W_ / 2, oy + H_ * 0.96), 'CHOCOLATE', int(W_ * 0.065), (255, 240, 245))
        # edge highlight + outline
        d.line([(ox, oy), (ox, oy + H_)], fill=(255, 200, 215), width=4 * s)
        d.rectangle([ox, oy, ox + W_, oy + H_], outline=(150, 40, 70), width=3 * s)
        return _down(im)
    return cache(key, mk)


def box_name_rect(w):
    """(x0, y0, x1, y1) of the name band inside the box sprite (sprite coords)."""
    side = int(w * 0.16)
    h = int(w * 1.5)
    return (0, side + h * 0.05, w, side + h * 0.27)


def put_box(img, cx, cy, w, rot=0.0, scale=1.0, shadow=True):
    sp = cake_mix_box(int(w))
    if shadow:
        floor_shadow(img, cx, cy + sp.height * scale / 2 - 10, w * 0.75 * scale, 0.35)
    put(img, sp, cx, cy, scale, rot)
    return sp


def vintage_car(L=900, col=(40, 60, 90), wheel_rot=0):
    key = ('car', L, col, int(wheel_rot) % 90)
    def mk():
        H_ = int(L * 0.55)
        im, d = _ss(L, H_)
        s = SSF * L
        X = lambda u: u * s
        dc = dk(col, 0.65)
        hi = lt(col, 0.25)
        # running board
        d.rounded_rectangle([X(0.17), X(0.405), X(0.84), X(0.43)], int(X(0.01)), fill=(30, 30, 35))
        # rear fender + front fender (big round)
        d.chord([X(0.62), X(0.29), X(0.95), X(0.52)], 180, 360, fill=col, outline=dc, width=int(X(0.004)))
        d.polygon([(X(0.04), X(0.41)), (X(0.06), X(0.33)), (X(0.17), X(0.29)), (X(0.30), X(0.33)), (X(0.36), X(0.41))], fill=col, outline=dc)
        # body + hood
        d.rounded_rectangle([X(0.12), X(0.24), X(0.9), X(0.4)], int(X(0.03)), fill=col, outline=dc, width=int(X(0.004)))
        d.polygon([(X(0.05), X(0.33)), (X(0.07), X(0.24)), (X(0.40), X(0.23)), (X(0.40), X(0.36))], fill=col, outline=dc)
        # louvers on the hood
        for k in range(6):
            x = X(0.16 + k * 0.035)
            d.line([(x, X(0.27)), (x, X(0.33))], fill=dc, width=int(X(0.004)))
        # cabin
        d.polygon([(X(0.40), X(0.24)), (X(0.45), X(0.08)), (X(0.80), X(0.08)), (X(0.88), X(0.24))], fill=col, outline=dc, width=int(X(0.004)))
        d.rounded_rectangle([X(0.44), X(0.065), X(0.81), X(0.095)], int(X(0.01)), fill=hi)
        # windows
        gl = (175, 210, 230)
        d.polygon([(X(0.43), X(0.225)), (X(0.47), X(0.11)), (X(0.6), X(0.11)), (X(0.6), X(0.225))], fill=gl, outline=dc)
        d.polygon([(X(0.62), X(0.225)), (X(0.62), X(0.11)), (X(0.77), X(0.11)), (X(0.84), X(0.225))], fill=gl, outline=dc)
        d.line([(X(0.48), X(0.13)), (X(0.52), X(0.13))], fill=(255, 255, 255), width=int(X(0.006)))
        # door
        d.line([(X(0.61), X(0.11)), (X(0.61), X(0.39))], fill=dc, width=int(X(0.004)))
        d.rounded_rectangle([X(0.56), X(0.26), X(0.6), X(0.27)], int(X(0.004)), fill=(215, 215, 220))
        # chrome stripe + grille + bumper
        d.line([(X(0.07), X(0.255)), (X(0.9), X(0.255))], fill=(220, 220, 225), width=int(X(0.006)))
        d.rounded_rectangle([X(0.035), X(0.24), X(0.07), X(0.38)], int(X(0.01)), fill=(190, 190, 195), outline=(120, 120, 125))
        for k in range(5):
            y = X(0.255 + k * 0.025)
            d.line([(X(0.04), y), (X(0.065), y)], fill=(120, 120, 125), width=int(X(0.003)))
        d.rounded_rectangle([X(0.0), X(0.39), X(0.08), X(0.415)], int(X(0.01)), fill=(210, 210, 215), outline=(130, 130, 135))
        d.rounded_rectangle([X(0.92), X(0.39), X(1.0), X(0.415)], int(X(0.01)), fill=(210, 210, 215), outline=(130, 130, 135))
        # headlamp on the fender
        d.ellipse([X(0.07), X(0.22), X(0.13), X(0.28)], fill=(215, 215, 220), outline=(120, 120, 125), width=int(X(0.003)))
        d.ellipse([X(0.08), X(0.23), X(0.12), X(0.27)], fill=(255, 248, 200))
        # spare tire at the back
        d.ellipse([X(0.88), X(0.16), X(0.99), X(0.38)], fill=(30, 30, 35))
        d.ellipse([X(0.905), X(0.2), X(0.965), X(0.34)], fill=dc)
        # body highlight
        d.line([(X(0.14), X(0.245)), (X(0.4), X(0.24))], fill=hi, width=int(X(0.006)))
        # wheels (spoked)
        for wx in (0.2, 0.79):
            cx, cy, r = X(wx), X(0.45), X(0.075)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(28, 28, 32))
            d.ellipse([cx - r * 0.68, cy - r * 0.68, cx + r * 0.68, cy + r * 0.68], fill=(235, 225, 200))
            for k in range(10):
                a = math.radians(wheel_rot + k * 36)
                d.line([(cx, cy), (cx + math.cos(a) * r * 0.66, cy + math.sin(a) * r * 0.66)], fill=(150, 140, 120), width=int(X(0.004)))
            d.ellipse([cx - r * 0.2, cy - r * 0.2, cx + r * 0.2, cy + r * 0.2], fill=(200, 200, 205), outline=(110, 110, 115))
        # sweeping 1930s fenders over both wheels (drawn on top of the body)
        fc = dk(col, 0.82)
        for wx in (0.2, 0.79):
            d.chord([X(wx - 0.13), X(0.33), X(wx + 0.13), X(0.47)], 180, 360, fill=fc, outline=dk(col, 0.5), width=int(X(0.004)))
            d.arc([X(wx - 0.115), X(0.325), X(wx + 0.115), X(0.5)], 200, 340, fill=lt(col, 0.3), width=int(X(0.004)))
        return _down(im)
    return cache(key, mk)


def put_vcar(img, L, x, ground, col=(40, 60, 90), wheel_rot=0, shadow=True, bounce=0.0):
    sp = vintage_car(L, col, wheel_rot)
    if shadow:
        floor_shadow(img, x, ground + 4, L * 0.62, 0.45)
    top = ground - L * 0.515 + bounce
    paste_at(img, sp, int(x - L / 2), int(top))
    return x - L / 2, top


def road_map(w=900, route=1.0, pins=0):
    """unfolded paper road map with creases, roads, towns and a red route line drawn up to `route` (0..1)."""
    key = ('map', w, round(route, 2), pins)
    def mk():
        h = int(w * 1.25)
        im, d = _ss(w, h)
        s = SSF
        W_, H_ = w * s, h * s
        d.rectangle([0, 0, W_, H_], fill=(246, 240, 218))
        # land shapes / lakes / green areas
        rng = np.random.RandomState(4)
        for k in range(7):
            x, y, r = rng.uniform(0.1, 0.9) * W_, rng.uniform(0.1, 0.9) * H_, rng.uniform(0.06, 0.13) * W_
            d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(205, 228, 180))
        d.ellipse([W_ * 0.62, H_ * 0.12, W_ * 0.82, H_ * 0.22], fill=(170, 210, 235))
        d.ellipse([W_ * 0.08, H_ * 0.7, W_ * 0.22, H_ * 0.78], fill=(170, 210, 235))
        # river
        pts = [(W_ * (0.0 + k / 20), H_ * (0.55 + 0.08 * math.sin(k * 0.8))) for k in range(21)]
        d.line(pts, fill=(140, 190, 225), width=int(8 * s), joint='curve')
        # roads grid (wobbly)
        for k in range(6):
            y = H_ * (0.1 + k * 0.16)
            pts = [(W_ * j / 10, y + 18 * s * math.sin(j * 1.3 + k)) for j in range(11)]
            d.line(pts, fill=(235, 180, 90), width=int(5 * s), joint='curve')
        for k in range(5):
            x = W_ * (0.1 + k * 0.2)
            pts = [(x + 20 * s * math.sin(j * 1.1 + k), H_ * j / 10) for j in range(11)]
            d.line(pts, fill=(200, 200, 200), width=int(4 * s), joint='curve')
        # towns
        towns = [(0.18, 0.12), (0.38, 0.28), (0.3, 0.46), (0.58, 0.42), (0.74, 0.6), (0.52, 0.74), (0.8, 0.88), (0.2, 0.86)]
        for (tx, ty) in towns:
            d.ellipse([tx * W_ - 9 * s, ty * H_ - 9 * s, tx * W_ + 9 * s, ty * H_ + 9 * s], fill=(60, 60, 70))
        # creases
        for k in (1, 2):
            d.line([(W_ * k / 3, 0), (W_ * k / 3, H_)], fill=(215, 205, 180), width=int(3 * s))
        d.line([(0, H_ / 2), (W_, H_ / 2)], fill=(215, 205, 180), width=int(3 * s))
        for k in range(3):
            shade = Image.new('RGBA', (int(W_ / 3), int(H_)), (0, 0, 0, 0))
        # route
        route_pts = [towns[i] for i in (0, 1, 2, 3, 4, 5, 6)]
        segs = []
        for a, b in zip(route_pts[:-1], route_pts[1:]):
            for j in range(12):
                u = j / 12
                segs.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
        segs.append(route_pts[-1])
        n = max(2, int(len(segs) * route))
        pts = [(x * W_, y * H_) for x, y in segs[:n]]
        for k in range(0, len(pts) - 1, 2):
            d.line([pts[k], pts[k + 1]], fill=(220, 40, 50), width=int(9 * s))
        # pins
        for i in range(min(pins, len(route_pts))):
            x, y = route_pts[i][0] * W_, route_pts[i][1] * H_
            d.ellipse([x - 16 * s, y - 46 * s, x + 16 * s, y - 14 * s], fill=(230, 50, 60), outline=(140, 20, 30), width=int(2 * s))
            d.line([(x, y - 14 * s), (x, y)], fill=(90, 90, 95), width=int(4 * s))
            d.ellipse([x - 6 * s, y - 38 * s, x + 2 * s, y - 30 * s], fill=(255, 200, 200))
        # title box
        d.rectangle([W_ * 0.6, H_ * 0.9, W_ * 0.97, H_ * 0.97], fill=(255, 255, 250), outline=(120, 110, 90), width=int(3 * s))
        stext(d, (W_ * 0.785, H_ * 0.935), 'ROAD MAP', int(W_ * 0.04), (60, 60, 70))
        d.rectangle([0, 0, W_ - 1, H_ - 1], outline=(190, 180, 150), width=int(4 * s))
        return _down(im)
    return cache(key, mk)


def map_route_pt(w, u):
    """route position in map-sprite coords at fraction u."""
    towns = [(0.18, 0.12), (0.38, 0.28), (0.3, 0.46), (0.58, 0.42), (0.74, 0.6), (0.52, 0.74), (0.8, 0.88)]
    h = int(w * 1.25)
    f = u * (len(towns) - 1)
    i = min(len(towns) - 2, int(f))
    k = f - i
    a, b = towns[i], towns[i + 1]
    return ((a[0] + (b[0] - a[0]) * k) * w, (a[1] + (b[1] - a[1]) * k) * h)


def sample_case(w=520, open_k=0.0):
    """leather salesman's sample case seen from the front; open_k lifts the lid showing supplies."""
    key = ('case', w, round(open_k, 2))
    def mk():
        h = int(w * 0.9)
        im, d = _ss(w, h)
        s = SSF
        W_, H_ = w * s, h * s
        body = (130, 80, 45)
        top = H_ * 0.42
        # open lid (behind)
        if open_k > 0:
            lh = H_ * 0.38 * open_k
            d.rounded_rectangle([W_ * 0.04, top - lh, W_ * 0.96, top + 6 * s], int(16 * s), fill=dk(body, 0.8), outline=dk(body, 0.55), width=int(4 * s))
            d.rectangle([W_ * 0.08, top - lh + 14 * s, W_ * 0.92, top], fill=(150, 40, 50))
            # supplies inside: paper pads, pencils, clips
            if open_k > 0.6:
                for k in range(4):
                    x = W_ * (0.12 + k * 0.2)
                    d.rectangle([x, top - lh * 0.75, x + W_ * 0.15, top - 4 * s], fill=(255, 255, 250), outline=(170, 170, 160), width=int(2 * s))
                    for j in range(4):
                        yy = top - lh * 0.65 + j * lh * 0.14
                        d.line([(x + 8 * s, yy), (x + W_ * 0.13, yy)], fill=(150, 170, 210), width=int(2 * s))
        # body
        d.rounded_rectangle([0, top, W_, H_], int(30 * s), fill=body, outline=dk(body, 0.6), width=int(5 * s))
        d.rounded_rectangle([W_ * 0.03, top + H_ * 0.05, W_ * 0.97, H_ * 0.95], int(24 * s), outline=lt(body, 0.25), width=int(3 * s))
        # stitching
        for k in range(40):
            x = W_ * 0.06 + k * W_ * 0.88 / 40
            d.line([(x, top + H_ * 0.08), (x + 8 * s, top + H_ * 0.08)], fill=lt(body, 0.5), width=int(2 * s))
        # straps & latches
        for xs in (0.22, 0.78):
            d.rectangle([W_ * xs - 22 * s, top, W_ * xs + 22 * s, H_], fill=dk(body, 0.78))
            d.rounded_rectangle([W_ * xs - 30 * s, top + H_ * 0.07, W_ * xs + 30 * s, top + H_ * 0.17], int(6 * s), fill=(220, 190, 90), outline=(150, 120, 50), width=int(2 * s))
        # handle
        d.rounded_rectangle([W_ * 0.38, top - H_ * 0.1, W_ * 0.62, top + 8 * s], int(30 * s), outline=dk(body, 0.6), width=int(16 * s))
        # highlight
        d.line([(W_ * 0.08, top + H_ * 0.03), (W_ * 0.6, top + H_ * 0.03)], fill=lt(body, 0.35), width=int(5 * s))
        return _down(im)
    return cache(key, mk)


def paper_clip(L=160, col=(190, 195, 205)):
    key = ('clip', L, col)
    def mk():
        w = int(L * 0.38)
        im, d = _ss(w, L)
        s = SSF
        lw = int(L * 0.045 * s)
        W_, H_ = w * s, L * s
        d.rounded_rectangle([lw, lw, W_ - lw, H_ - lw], int(W_ / 2), outline=col, width=lw)
        d.rounded_rectangle([W_ * 0.22, H_ * 0.18, W_ * 0.78, H_ * 0.92], int(W_ * 0.3), outline=dk(col, 0.85), width=lw)
        d.rectangle([W_ * 0.5, 0, W_, H_ * 0.35], fill=(0, 0, 0, 0))
        d.line([(W_ * 0.78, H_ * 0.35), (W_ * 0.78, H_ * 0.25)], fill=dk(col, 0.85), width=lw)
        return _down(im)
    return cache(key, mk)


def letter_opener(L=320):
    key = ('opener', L)
    def mk():
        w = int(L * 0.2)
        im, d = _ss(w, L)
        s = SSF
        W_, H_ = w * s, L * s
        d.polygon([(W_ * 0.5, 0), (W_ * 0.75, H_ * 0.62), (W_ * 0.25, H_ * 0.62)], fill=(215, 220, 228), outline=(140, 145, 155))
        d.line([(W_ * 0.5, H_ * 0.05), (W_ * 0.5, H_ * 0.6)], fill=(250, 250, 255), width=int(3 * s))
        d.rounded_rectangle([W_ * 0.1, H_ * 0.6, W_ * 0.9, H_ * 0.66], int(6 * s), fill=(200, 160, 60))
        d.rounded_rectangle([W_ * 0.28, H_ * 0.66, W_ * 0.72, H_], int(14 * s), fill=(120, 60, 35), outline=(80, 40, 25), width=int(2 * s))
        return _down(im)
    return cache(key, mk)


def drumstick_d(d, cx, cy, w, rot=0):
    s = w / 200
    d.ellipse([cx - 90 * s, cy - 60 * s, cx + 50 * s, cy + 60 * s], fill=(200, 125, 50), outline=(140, 80, 30), width=max(1, int(4 * s)))
    for k in range(9):
        a = k * 0.7
        x, y = cx - 20 * s + math.cos(a) * 45 * s, cy + math.sin(a) * 35 * s
        d.ellipse([x - 14 * s, y - 10 * s, x + 14 * s, y + 10 * s], fill=(220, 150, 70))
    d.line([(cx + 40 * s, cy), (cx + 105 * s, cy - 6 * s)], fill=(250, 245, 230), width=max(2, int(24 * s)))
    d.ellipse([cx + 95 * s, cy - 26 * s, cx + 125 * s, cy + 4 * s], fill=(250, 245, 230))
    d.ellipse([cx + 98 * s, cy - 8 * s, cx + 128 * s, cy + 22 * s], fill=(250, 245, 230))


def waffle_d(d, cx, cy, w):
    h = w * 0.42
    d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(220, 160, 70), outline=(160, 100, 40), width=max(2, int(w * 0.02)))
    for k in range(-3, 4):
        d.line([(cx + k * w * 0.11 - w * 0.06, cy - h * 0.42), (cx + k * w * 0.11 + w * 0.06, cy + h * 0.42)], fill=(180, 120, 50), width=max(2, int(w * 0.02)))
        d.line([(cx - w * 0.44, cy + k * h * 0.11), (cx + w * 0.44, cy + k * h * 0.11)], fill=(180, 120, 50), width=max(2, int(w * 0.02)))
    d.rounded_rectangle([cx - w * 0.09, cy - h * 0.2, cx + w * 0.09, cy - h * 0.02], int(w * 0.02), fill=(255, 235, 130))
    d.line([(cx - w * 0.3, cy - h * 0.1), (cx + w * 0.25, cy + h * 0.2)], fill=(150, 80, 30), width=max(2, int(w * 0.03)))


def pie_d(d, cx, cy, w):
    h = w * 0.55
    d.polygon([(cx - w / 2, cy), (cx + w / 2, cy - h * 0.25), (cx + w / 2, cy + h * 0.25), (cx - w / 2, cy + h * 0.45)], fill=(240, 200, 120))
    d.polygon([(cx - w / 2, cy), (cx + w / 2, cy - h * 0.25), (cx + w * 0.5, cy - h * 0.05), (cx - w * 0.5, cy + h * 0.2)], fill=(200, 60, 80))
    d.polygon([(cx - w / 2, cy - h * 0.12), (cx + w / 2, cy - h * 0.42), (cx + w / 2, cy - h * 0.25), (cx - w / 2, cy)], fill=(230, 180, 100), outline=(170, 120, 60))
    for k in range(4):
        x = cx - w * 0.35 + k * w * 0.22
        d.line([(x, cy - h * 0.1 - k * h * 0.08), (x + w * 0.1, cy - h * 0.2 - k * h * 0.08)], fill=(200, 140, 70), width=max(2, int(w * 0.025)))


def coffee_d(d, cx, cy, w):
    d.ellipse([cx - w * 0.6, cy + w * 0.25, cx + w * 0.6, cy + w * 0.5], fill=(245, 245, 248), outline=(190, 190, 200), width=3)
    d.rounded_rectangle([cx - w * 0.38, cy - w * 0.3, cx + w * 0.38, cy + w * 0.38], int(w * 0.12), fill=(250, 250, 252), outline=(190, 190, 200), width=3)
    d.ellipse([cx - w * 0.38, cy - w * 0.4, cx + w * 0.38, cy - w * 0.2], fill=(110, 65, 35), outline=(190, 190, 200), width=3)
    d.arc([cx + w * 0.25, cy - w * 0.2, cx + w * 0.65, cy + w * 0.2], -90, 90, fill=(190, 190, 200), width=max(3, int(w * 0.08)))


def food_plate(img, kind, cx, cy, w, u=1.0):
    """plate + food popping in with scale u"""
    if u <= 0.02:
        return
    w = w * u
    d = ImageDraw.Draw(img)
    d.ellipse([cx - w / 2 + 8, cy - w * 0.2 + 16, cx + w / 2 + 8, cy + w * 0.2 + 16], fill=(60, 40, 30))
    d.ellipse([cx - w / 2, cy - w * 0.2, cx + w / 2, cy + w * 0.2], fill=(250, 250, 246), outline=(200, 200, 196), width=5)
    d.ellipse([cx - w * 0.38, cy - w * 0.14, cx + w * 0.38, cy + w * 0.14], outline=(110, 150, 200), width=4)
    if kind == 'chicken':
        drumstick_d(d, cx - w * 0.12, cy - w * 0.08, w * 0.55)
        drumstick_d(d, cx + w * 0.05, cy - w * 0.0, w * 0.5)
    elif kind == 'waffle':
        waffle_d(d, cx, cy - w * 0.04, w * 0.72)
    elif kind == 'pie':
        pie_d(d, cx, cy - w * 0.08, w * 0.6)
    elif kind == 'cake':
        cake_slice_d(d, cx, cy - w * 0.12, w * 0.55)
    elif kind == 'eggs':
        for k, dx in enumerate((-0.15, 0.15)):
            d.ellipse([cx + dx * w - w * 0.16, cy - w * 0.1, cx + dx * w + w * 0.16, cy + w * 0.08], fill=(255, 255, 255))
            d.ellipse([cx + dx * w - w * 0.06, cy - w * 0.06, cx + dx * w + w * 0.06, cy + w * 0.03], fill=(255, 200, 40))


def notebook(w=520, lines=0, stars=0, check=False):
    key = ('nb', w, lines, stars, check)
    def mk():
        h = int(w * 1.3)
        im, d = _ss(w, h)
        s = SSF
        W_, H_ = w * s, h * s
        d.rounded_rectangle([0, 0, W_, H_], int(16 * s), fill=(60, 80, 130))
        d.rectangle([W_ * 0.06, H_ * 0.03, W_ * 0.97, H_ * 0.97], fill=(255, 253, 240))
        for k in range(14):
            y = H_ * (0.12 + k * 0.06)
            d.line([(W_ * 0.12, y), (W_ * 0.95, y)], fill=(170, 200, 230), width=int(2 * s))
        d.line([(W_ * 0.2, H_ * 0.04), (W_ * 0.2, H_ * 0.96)], fill=(240, 140, 150), width=int(2 * s))
        for k in range(9):
            y = H_ * (0.06 + k * 0.11)
            d.ellipse([W_ * 0.0, y, W_ * 0.09, y + W_ * 0.06], fill=(210, 210, 215), outline=(120, 120, 130), width=int(2 * s))
        names = ['Blue Plate Cafe', 'Joe\'s Grill', 'Hilltop Inn', 'Elm St. Diner', 'Rosie\'s', 'The Wagon Wheel']
        marks = ['X', 'X', 'good!', 'X', 'GREAT', 'good!']
        f = font(int(W_ * 0.06), SERIF)
        for k in range(min(lines, len(names))):
            y = H_ * (0.12 + k * 0.12) - W_ * 0.07
            d.text((W_ * 0.24, y), names[k], font=f, fill=(40, 50, 90))
            m = marks[k]
            col = (210, 40, 50) if m == 'X' else (40, 140, 70)
            d.text((W_ * 0.74, y), m, font=font(int(W_ * 0.06), FONT_BLACK), fill=col)
        for k in range(stars):
            cx, cy = W_ * (0.3 + k * 0.2), H_ * 0.86
            r = W_ * 0.075
            pts = []
            for j in range(10):
                a = -math.pi / 2 + j * math.pi / 5
                rr = r if j % 2 == 0 else r * 0.45
                pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
            d.polygon(pts, fill=(255, 200, 40), outline=(200, 140, 20))
        return _down(im)
    return cache(key, mk)


def pencil_sprite(L=300, rot=0):
    key = ('pencil', L)
    def mk():
        w = int(L * 0.12)
        im, d = _ss(w, L)
        s = SSF
        W_, H_ = w * s, L * s
        d.rectangle([0, H_ * 0.12, W_, H_ * 0.8], fill=(250, 200, 40), outline=(190, 140, 20), width=int(2 * s))
        d.line([(W_ * 0.5, H_ * 0.12), (W_ * 0.5, H_ * 0.8)], fill=(230, 170, 30), width=int(2 * s))
        d.polygon([(0, H_ * 0.8), (W_, H_ * 0.8), (W_ * 0.5, H_)], fill=(240, 210, 160))
        d.polygon([(W_ * 0.38, H_ * 0.94), (W_ * 0.62, H_ * 0.94), (W_ * 0.5, H_)], fill=(50, 50, 55))
        d.rectangle([0, H_ * 0.06, W_, H_ * 0.12], fill=(190, 190, 195))
        d.rounded_rectangle([0, 0, W_, H_ * 0.07], int(6 * s), fill=(240, 130, 150))
        return _down(im)
    return cache(key, mk)


def xmas_card(w=560, open_k=1.0):
    """Christmas card standing open, seen from the front (left panel angled)."""
    key = ('card', w, round(open_k, 2))
    def mk():
        h = int(w * 0.78)
        im, d = _ss(w * 1.05, h)
        s = SSF
        W_, H_ = w * s, h * s
        half = W_ / 2
        # right panel (inside, message)
        d.rectangle([half, 0, W_, H_], fill=(252, 248, 236), outline=(190, 180, 160), width=int(3 * s))
        stext(d, (half + half / 2, H_ * 0.25), 'Merry', int(H_ * 0.11), (190, 40, 50), path=SERIF)
        stext(d, (half + half / 2, H_ * 0.4), 'Christmas!', int(H_ * 0.11), (190, 40, 50), path=SERIF)
        for k in range(3):
            y = H_ * (0.58 + k * 0.1)
            d.line([(half + half * 0.15, y), (half + half * 0.85, y)], fill=(120, 120, 140), width=int(3 * s))
        # left panel (inside, holly) foreshortened by open_k
        lw = half * (0.35 + 0.65 * open_k)
        d.polygon([(half - lw, H_ * 0.05), (half, 0), (half, H_), (half - lw, H_ * 0.95)], fill=(240, 236, 222), outline=(190, 180, 160))
        hx, hy = half - lw * 0.5, H_ * 0.5
        for a in (-0.6, 0.6, 2.2):
            d.ellipse([hx + math.cos(a) * 40 * s - 50 * s, hy + math.sin(a) * 30 * s - 22 * s, hx + math.cos(a) * 40 * s + 50 * s, hy + math.sin(a) * 30 * s + 22 * s], fill=(40, 130, 70))
        for k in range(3):
            d.ellipse([hx - 14 * s + k * 16 * s - 16 * s, hy - 14 * s, hx + 14 * s + k * 16 * s - 16 * s, hy + 14 * s], fill=(220, 30, 40))
        return _down(im)
    return cache(key, mk)


def blue_pamphlet(w=300, unfold=0.0, count=None):
    """little blue pamphlet; unfold 0..1 opens it into a long list."""
    key = ('pam', w, round(unfold, 2), count)
    def mk():
        h_closed = int(w * 1.35)
        h = int(h_closed * (1 + 1.6 * unfold))
        im, d = _ss(w, h)
        s = SSF
        W_, H_ = w * s, h * s
        if unfold < 0.05:
            d.rectangle([0, 0, W_, H_], fill=(60, 110, 190), outline=(30, 60, 120), width=int(4 * s))
            d.rectangle([W_ * 0.08, H_ * 0.08, W_ * 0.92, H_ * 0.92], outline=(200, 220, 255), width=int(3 * s))
            stext(d, (W_ / 2, H_ * 0.3), 'GOOD', int(W_ * 0.16), (255, 255, 255), path=SERIF)
            stext(d, (W_ / 2, H_ * 0.45), 'PLACES', int(W_ * 0.14), (255, 255, 255), path=SERIF)
            stext(d, (W_ / 2, H_ * 0.6), 'TO EAT', int(W_ * 0.14), (255, 255, 255), path=SERIF)
            d.ellipse([W_ * 0.38, H_ * 0.7, W_ * 0.62, H_ * 0.85], outline=(255, 255, 255), width=int(3 * s))
        else:
            d.rectangle([0, 0, W_, H_], fill=(225, 235, 252), outline=(60, 110, 190), width=int(4 * s))
            nfold = 4
            for k in range(1, nfold):
                y = H_ * k / nfold
                d.line([(0, y), (W_, y)], fill=(170, 190, 225), width=int(3 * s))
            d.rectangle([0, 0, W_, H_ * 0.07], fill=(60, 110, 190))
            stext(d, (W_ / 2, H_ * 0.035), 'GOOD PLACES TO EAT', int(W_ * 0.07), (255, 255, 255))
            n = int((h / (w * 0.07)) - 2)
            for k in range(n):
                y = H_ * 0.09 + k * W_ * 0.07
                if y > H_ - 10 * s:
                    break
                d.text((W_ * 0.06, y), f'{k + 1}.', font=font(int(W_ * 0.045)), fill=(60, 110, 190))
                L = W_ * (0.45 + 0.35 * ((k * 37) % 10) / 10)
                d.line([(W_ * 0.2, y + W_ * 0.028), (L, y + W_ * 0.028)], fill=(90, 100, 130), width=int(3 * s))
        return _down(im)
    return cache(key, mk)


def guidebook(w=420, open_k=0.0):
    key = ('gb', w)
    def mk():
        h = int(w * 1.4)
        im, d = _ss(w + 30, h + 20)
        s = SSF
        W_, H_ = w * s, h * s
        d.rectangle([W_ * 0.05, H_ * 0.02, W_ + 24 * s, H_ + 14 * s], fill=(245, 240, 225))
        for k in range(6):
            d.line([(W_ + 4 * s + k * 3 * s, H_ * 0.03), (W_ + 4 * s + k * 3 * s, H_ + 10 * s)], fill=(210, 200, 180), width=s)
        d.rounded_rectangle([0, 0, W_, H_], int(10 * s), fill=(30, 100, 80), outline=(20, 60, 50), width=int(4 * s))
        d.rectangle([W_ * 0.0, 0, W_ * 0.08, H_], fill=(20, 75, 60))
        d.rectangle([W_ * 0.14, H_ * 0.08, W_ * 0.92, H_ * 0.92], outline=(230, 200, 110), width=int(4 * s))
        stext(d, (W_ * 0.53, H_ * 0.22), 'ADVENTURES', int(W_ * 0.1), (245, 220, 140), path=SERIF)
        stext(d, (W_ * 0.53, H_ * 0.32), 'IN', int(W_ * 0.08), (245, 220, 140), path=SERIF)
        stext(d, (W_ * 0.53, H_ * 0.43), 'GOOD', int(W_ * 0.15), (255, 255, 255), path=SERIF)
        stext(d, (W_ * 0.53, H_ * 0.56), 'EATING', int(W_ * 0.15), (255, 255, 255), path=SERIF)
        # fork & knife emblem
        cx, cy = W_ * 0.53, H_ * 0.74
        d.ellipse([cx - W_ * 0.12, cy - W_ * 0.12, cx + W_ * 0.12, cy + W_ * 0.12], outline=(230, 200, 110), width=int(4 * s))
        d.line([(cx - W_ * 0.04, cy - W_ * 0.08), (cx - W_ * 0.04, cy + W_ * 0.08)], fill=(230, 200, 110), width=int(5 * s))
        d.line([(cx + W_ * 0.04, cy - W_ * 0.08), (cx + W_ * 0.04, cy + W_ * 0.08)], fill=(230, 200, 110), width=int(7 * s))
        stext(d, (W_ * 0.53, H_ * 0.87), 'DUNCAN HINES', int(W_ * 0.065), (245, 220, 140))
        return _down(im)
    return cache(key, mk)


def rec_sign(w=640, swing=0.0):
    key = ('rec', w)
    def mk():
        h = int(w * 0.55)
        im, d = _ss(w, h + 60)
        s = SSF
        W_, H_ = w * s, h * s
        oy = 60 * s
        # hanging chains
        for x in (W_ * 0.2, W_ * 0.8):
            for k in range(5):
                d.ellipse([x - 6 * s, k * 12 * s, x + 6 * s, k * 12 * s + 14 * s], outline=(150, 150, 155), width=int(3 * s))
        d.rounded_rectangle([0, oy, W_, oy + H_], int(26 * s), fill=(250, 246, 230), outline=(30, 70, 140), width=int(10 * s))
        d.rounded_rectangle([18 * s, oy + 18 * s, W_ - 18 * s, oy + H_ - 18 * s], int(18 * s), outline=(200, 40, 50), width=int(4 * s))
        stext(d, (W_ / 2, oy + H_ * 0.24), 'RECOMMENDED', int(W_ * 0.085), (30, 70, 140))
        stext(d, (W_ / 2, oy + H_ * 0.43), 'BY', int(W_ * 0.06), (200, 40, 50))
        stext(d, (W_ / 2, oy + H_ * 0.67), 'DUNCAN HINES', int(W_ * 0.1), (30, 70, 140), path=SERIF)
        # little stars
        for k, x in enumerate((0.1, 0.9)):
            cx, cy, r = W_ * x, oy + H_ * 0.43, W_ * 0.035
            pts = []
            for j in range(10):
                a = -math.pi / 2 + j * math.pi / 5
                rr = r if j % 2 == 0 else r * 0.45
                pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
            d.polygon(pts, fill=(255, 200, 40))
        return _down(im)
    return cache(key, mk)


def envelope_sp(w=200, seal=(200, 40, 50)):
    key = ('env', w)
    def mk():
        h = int(w * 0.62)
        im, d = _ss(w, h)
        s = SSF
        W_, H_ = w * s, h * s
        d.rectangle([0, 0, W_ - 1, H_ - 1], fill=(252, 248, 236), outline=(170, 160, 150), width=int(3 * s))
        d.polygon([(0, 0), (W_ / 2, H_ * 0.55), (W_, 0)], fill=(242, 236, 220), outline=(170, 160, 150))
        d.ellipse([W_ / 2 - 14 * s, H_ * 0.55 - 14 * s, W_ / 2 + 14 * s, H_ * 0.55 + 14 * s], fill=seal)
        d.rectangle([W_ * 0.78, H_ * 0.62, W_ * 0.92, H_ * 0.88], fill=(60, 140, 80))
        return _down(im)
    return cache(key, mk)


def xmas_tree(d, cx, base, h, t=0.0, lights=True):
    w = h * 0.62
    d.rectangle([cx - h * 0.05, base - h * 0.1, cx + h * 0.05, base], fill=(110, 70, 40))
    d.rectangle([cx - h * 0.12, base - h * 0.04, cx + h * 0.12, base + h * 0.04], fill=(190, 40, 50))
    tiers = 4
    for k in range(tiers):
        y0 = base - h * 0.08 - k * h * 0.22
        ww = w * (1 - k * 0.2)
        d.polygon([(cx - ww / 2, y0), (cx + ww / 2, y0), (cx, y0 - h * 0.36)], fill=(40 + k * 8, 120 + k * 10, 70 + k * 5), outline=(25, 80, 45))
    # star
    sy = base - h * 0.08 - (tiers - 1) * h * 0.22 - h * 0.36
    r = h * 0.06
    pts = []
    for j in range(10):
        a = -math.pi / 2 + j * math.pi / 5
        rr = r if j % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, sy + math.sin(a) * rr))
    d.polygon(pts, fill=(255, 215, 60), outline=(200, 150, 20))
    if lights:
        cols = [(255, 80, 80), (255, 220, 80), (100, 180, 255), (255, 140, 220), (140, 255, 140)]
        rng = np.random.RandomState(3)
        for k in range(34):
            yy = rng.uniform(0.15, 0.9)
            y = base - h * 0.1 - yy * h * 0.82
            half = (w / 2) * (1 - (yy - 0.05) * 0.95) * 0.8
            x = cx + rng.uniform(-half, half)
            on = (int(t * 3) + k) % 3 != 0
            c = cols[k % len(cols)] if on else dk(cols[k % len(cols)], 0.55)
            r = h * 0.014
            d.ellipse([x - r, y - r, x + r, y + r], fill=c)
        for k in range(12):
            yy = rng.uniform(0.15, 0.85)
            y = base - h * 0.1 - yy * h * 0.82
            half = (w / 2) * (1 - (yy - 0.05) * 0.95) * 0.75
            x = cx + rng.uniform(-half, half)
            r = h * 0.028
            c = [(220, 40, 50), (240, 200, 60), (60, 120, 210)][k % 3]
            d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=dk(c, 0.7))
            d.ellipse([x - r * 0.5, y - r * 0.6, x - r * 0.1, y - r * 0.2], fill=lt(c, 0.6))


def gift_d(d, x, base, w, h, col, rib=(255, 220, 80)):
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=col, outline=dk(col, 0.7), width=3)
    d.rectangle([x - w * 0.06, base - h, x + w * 0.06, base], fill=rib)
    d.rectangle([x - w / 2, base - h * 0.55, x + w / 2, base - h * 0.45], fill=rib)
    d.ellipse([x - w * 0.25, base - h - w * 0.16, x, base - h + 4], outline=rib, width=6)
    d.ellipse([x, base - h - w * 0.16, x + w * 0.25, base - h + 4], outline=rib, width=6)


def thought_bubble(img, cx, cy, w, h, t, t0, tail=(0, 0)):
    if t < t0:
        return 0
    u = ease_back(u_(t, t0, 0.3), 2.0)
    d = ImageDraw.Draw(img)
    ww, hh = w * u, h * u
    for k in range(9):
        a = k * 2 * math.pi / 9
        bx, by = cx + math.cos(a) * ww * 0.42, cy + math.sin(a) * hh * 0.38
        r = min(ww, hh) * 0.24
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=(255, 255, 255), outline=(60, 60, 70), width=6)
    d.ellipse([cx - ww * 0.45, cy - hh * 0.4, cx + ww * 0.45, cy + hh * 0.4], fill=(255, 255, 255))
    if tail != (0, 0):
        for k, r in enumerate((34, 24, 14)):
            x = cx + (tail[0] - cx) * (0.55 + k * 0.17)
            y = cy + (tail[1] - cy) * (0.55 + k * 0.17)
            d.ellipse([x - r * u, y - r * u, x + r * u, y + r * u], fill=(255, 255, 255), outline=(60, 60, 70), width=5)
    return u


def portrait(w=420, stamp=0.0):
    """gold picture frame with a generic painted lady silhouette + name plate (NOT a real logo)."""
    key = ('port', w, round(stamp, 2))
    def mk():
        h = int(w * 1.35)
        im, d = _ss(w, h)
        s = SSF
        W_, H_ = w * s, h * s
        d.rectangle([0, 0, W_, H_], fill=(200, 150, 50), outline=(130, 90, 30), width=int(6 * s))
        d.rectangle([W_ * 0.08, H_ * 0.06, W_ * 0.92, H_ * 0.8], fill=(200, 60, 70))
        # silhouette head & shoulders
        d.ellipse([W_ * 0.33, H_ * 0.18, W_ * 0.67, H_ * 0.48], fill=(60, 30, 40))
        d.chord([W_ * 0.18, H_ * 0.45, W_ * 0.82, H_ * 1.05], 180, 360, fill=(60, 30, 40))
        d.ellipse([W_ * 0.3, H_ * 0.15, W_ * 0.7, H_ * 0.34], fill=(60, 30, 40))
        # name plate
        d.rectangle([W_ * 0.15, H_ * 0.84, W_ * 0.85, H_ * 0.95], fill=(240, 215, 140), outline=(130, 90, 30), width=int(3 * s))
        stext(d, (W_ / 2, H_ * 0.895), 'BETTY CROCKER', int(W_ * 0.07), (80, 50, 20))
        return _down(im)
    return cache(key, mk)


def stamp_sp(txt='MADE UP', w=420, col=(220, 40, 50)):
    key = ('stamp', txt, w)
    def mk():
        h = int(w * 0.36)
        im, d = _ss(w, h)
        s = SSF
        W_, H_ = w * s, h * s
        d.rounded_rectangle([6 * s, 6 * s, W_ - 6 * s, H_ - 6 * s], int(16 * s), outline=col, width=int(10 * s))
        stext(d, (W_ / 2, H_ / 2), txt, int(H_ * 0.55), col)
        return _down(im)
    return cache(key, mk)


def flour_cloud(img, cx, cy, t, t0, R=380, col=(250, 250, 248)):
    if t < t0:
        return
    k = u_(t, t0, 0.5)
    a = 1.0 - 0.65 * u_(t, t0 + 0.35, 0.9)
    rr = R * (0.3 + 0.7 * ease_out(k))
    ov = Ov(img, cx - rr * 1.6, cy - rr * 1.6, cx + rr * 1.6, cy + rr * 1.6)
    rng = np.random.RandomState(7)
    for j in range(16):
        ang = rng.uniform(0, 6.28)
        dist = rng.uniform(0.1, 0.8) * rr
        r = rng.uniform(0.3, 0.55) * rr
        x, y = cx + math.cos(ang) * dist, cy + math.sin(ang) * dist * 0.8 - (t - t0) * 40
        ov.d.ellipse(ov.b([x - r, y - r, x + r, y + r]), fill=col + (int(200 * a),))
    ov.commit(blur=10)


def smoke(img, cx, cy, t, t0, n=5, col=(90, 90, 95)):
    if t < t0:
        return
    ov = Ov(img, cx - 400, cy - 700, cx + 400, cy + 100)
    for k in range(n):
        ph = ((t - t0) * 0.7 + k / n) % 1
        x = cx + 60 * math.sin(k * 2 + t * 2) + (k - n / 2) * 30
        y = cy - ph * 600
        r = 60 + 120 * ph
        ov.d.ellipse(ov.b([x - r, y - r, x + r, y + r]), fill=col + (int(170 * (1 - ph)),))
    ov.commit(blur=8)


def star_d(d, cx, cy, r, col=(255, 210, 50), outline=(255, 255, 255)):
    pts = []
    for j in range(10):
        a = -math.pi / 2 + j * math.pi / 5
        rr = r if j % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=col, outline=outline)


def burst_stars(img, cx, cy, t, t0, n=8, R=260):
    if t < t0 or t > t0 + 1.2:
        return
    u = u_(t, t0, 0.8)
    d = ImageDraw.Draw(img)
    for k in range(n):
        a = k * 2 * math.pi / n + 0.3
        r = R * ease_out(u)
        star_d(d, cx + math.cos(a) * r, cy + math.sin(a) * r, 34 * (1 - u * 0.6))


def check_d(d, cx, cy, r, col=(40, 170, 80)):
    d.line([(cx - r, cy), (cx - r * 0.3, cy + r * 0.7), (cx + r, cy - r * 0.8)], fill=(255, 255, 255), width=int(r * 0.5), joint='curve')
    d.line([(cx - r, cy), (cx - r * 0.3, cy + r * 0.7), (cx + r, cy - r * 0.8)], fill=col, width=int(r * 0.32), joint='curve')


def number_chip(txt, size=72, bg=(255, 255, 255), fg=(30, 28, 36), accent=(230, 50, 60)):
    key = ('nchip', txt, size)
    def mk():
        return chip(txt, size, bg=bg, fg=fg, dot=accent)
    return cache(key, mk)


# ================================================================ settings
def _sky(d, y1, top=(120, 190, 240), bot=(250, 226, 190)):
    for y in range(0, int(y1), 6):
        u = y / y1
        c = tuple(int(a + (b - a) * u) for a, b in zip(top, bot))
        d.rectangle([0, y, PW, y + 6], fill=c)


@cached
def road_plate():
    """1930s country highway, side view: sky, hills, fields, road along the bottom."""
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    _sky(d, 1300, (110, 180, 235), (255, 225, 180))
    # sun + clouds
    d.ellipse([880, 260, 1080, 460], fill=(255, 238, 170))
    for cx, cy, s in ((260, 360, 1.0), (700, 220, 0.8), (1100, 600, 0.7)):
        for dx, dy, r in ((0, 0, 70), (70, -20, 85), (150, 0, 65), (80, 25, 70)):
            d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s], fill=(255, 255, 255))
    # far hills
    pts = [(0, 1250)] + [(x, 1050 - 90 * math.sin(x / 210) - 40 * math.sin(x / 75)) for x in range(0, PW + 20, 20)] + [(PW, 1250)]
    d.polygon(pts, fill=(140, 175, 160))
    pts = [(0, 1350)] + [(x, 1160 - 70 * math.sin(x / 160 + 1) - 30 * math.sin(x / 50)) for x in range(0, PW + 20, 20)] + [(PW, 1350)]
    d.polygon(pts, fill=(110, 160, 100))
    # farm + barn far away
    d.rectangle([180, 1080, 300, 1170], fill=(180, 50, 45))
    d.polygon([(170, 1080), (240, 1030), (310, 1080)], fill=(120, 40, 35))
    d.rectangle([225, 1120, 255, 1170], fill=(240, 230, 210))
    d.rectangle([320, 1060, 350, 1170], fill=(200, 200, 205))
    d.ellipse([318, 1045, 352, 1075], fill=(170, 170, 175))
    # fields rows
    d.rectangle([0, 1300, PW, 1700], fill=(150, 185, 90))
    for k in range(12):
        y = 1310 + k * 34
        d.line([(0, y), (PW, y + 10)], fill=(130, 165, 75), width=6)
    for k in range(10):
        tree(d, 60 + k * 150 + (k % 3) * 20, 1290 + (k % 2) * 20, 50 + (k % 3) * 12, (70 + k * 3, 130, 70))
    # road
    d.rectangle([0, 1700, PW, 2050], fill=(110, 105, 100))
    d.rectangle([0, 1700, PW, 1720], fill=(150, 140, 120))
    d.rectangle([0, 2050, PW, PH], fill=(160, 140, 100))
    for k in range(40):
        x = (k * 97) % PW
        d.ellipse([x, 2080 + (k * 31) % 200, x + 30, 2095 + (k * 31) % 200], fill=(140, 120, 85))
    return finish_plate(im, 0.3, 41)


def road_dyn(img, t, speed=900):
    """scrolling details (posts, dashes) to sell motion on road_plate."""
    d = ImageDraw.Draw(img)
    off = (t * speed) % 260
    for k in range(-1, 7):
        x = k * 260 - off
        d.rectangle([x, 1990, x + 120, 2006], fill=(245, 225, 120))
    off2 = (t * speed * 0.6) % 330
    for k in range(-1, 6):
        x = k * 330 - off2
        d.rectangle([x - 8, 1230, x + 8, 1700], fill=(110, 80, 55))
        d.rectangle([x - 50, 1260, x + 50, 1272], fill=(110, 80, 55))
        d.line([(x - 40, 1258), (x + 290, 1290)], fill=(60, 60, 60), width=2)
    off3 = (t * speed * 0.8) % 110
    for k in range(-1, 14):
        x = k * 110 - off3
        d.rectangle([x, 1640, x + 12, 1700], fill=(230, 220, 200))
    d.rectangle([0, 1652, PW, 1660], fill=(230, 220, 200))


@cached
def mainstreet_plate():
    """small-town 1930s main street with brick storefronts."""
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    _sky(d, 900, (120, 190, 240), (230, 235, 245))
    fronts = [(0, 330, (170, 80, 60), 'HARDWARE'), (330, 640, (220, 200, 160), 'DRUGS'), (640, 960, (120, 140, 170), 'BARBER'), (960, PW, (180, 90, 70), 'CAFE')]
    for x0, x1, col, sign in fronts:
        top = 260 + (x0 // 330) % 2 * 80
        d.rectangle([x0, top, x1, 1650], fill=col)
        for yb in range(top, 1650, 34):
            for xb in range(x0 + ((yb // 34) % 2) * 30, x1, 60):
                d.rectangle([xb, yb, xb + 56, yb + 30], outline=dk(col, 0.85), width=2)
        d.rectangle([x0, top - 30, x1, top + 10], fill=dk(col, 0.7))
        for wx in range(x0 + 40, x1 - 80, 110):
            d.rectangle([wx, top + 80, wx + 70, top + 230], fill=(190, 215, 235), outline=(250, 245, 235), width=8)
            d.rectangle([wx, top + 300, wx + 70, top + 450], fill=(190, 215, 235), outline=(250, 245, 235), width=8)
        # shop window + awning
        d.rectangle([x0 + 20, 1180, x1 - 20, 1620], fill=(160, 195, 220), outline=(80, 60, 50), width=10)
        d.rectangle([x0 + 20, 1040, x1 - 20, 1120], fill=(250, 245, 230), outline=(80, 60, 50), width=5)
        stext(d, ((x0 + x1) / 2, 1080), sign, 44, (60, 40, 35), path=SERIF)
        for k in range(8):
            ax = x0 + 20 + k * (x1 - x0 - 40) / 8
            d.polygon([(ax, 1130), (ax + (x1 - x0 - 40) / 8, 1130), (ax + (x1 - x0 - 40) / 8 + 10, 1230), (ax + 10, 1230)],
                      fill=[(220, 60, 60), (250, 250, 245)][k % 2])
    # sidewalk + curb + street
    d.rectangle([0, 1650, PW, 1900], fill=(200, 195, 185))
    for x in range(0, PW, 140):
        d.line([(x, 1650), (x - 40, 1900)], fill=(175, 170, 160), width=4)
    d.rectangle([0, 1900, PW, 1930], fill=(150, 145, 140))
    d.rectangle([0, 1930, PW, PH], fill=(95, 92, 90))
    # lamp post
    d.rectangle([90, 900, 110, 1680], fill=(40, 45, 50))
    d.ellipse([60, 850, 140, 930], fill=(255, 245, 200), outline=(40, 45, 50), width=6)
    return finish_plate(im, 0.35, 42)


def welcome_sign(w=560):
    key = ('ky', w)
    def mk():
        h = int(w * 0.62)
        im, d = _ss(w, h + 260)
        s = SSF
        W_, H_ = w * s, h * s
        for x in (W_ * 0.2, W_ * 0.8):
            d.rectangle([x - 12 * s, H_ * 0.5, x + 12 * s, H_ + 260 * s], fill=(110, 80, 55))
        d.rounded_rectangle([0, 0, W_, H_], int(20 * s), fill=(40, 110, 70), outline=(250, 250, 245), width=int(8 * s))
        stext(d, (W_ / 2, H_ * 0.26), 'WELCOME TO', int(W_ * 0.07), (250, 250, 245))
        stext(d, (W_ / 2, H_ * 0.52), 'KENTUCKY', int(W_ * 0.14), (255, 255, 255), path=SERIF)
        # horseshoe + bluegrass flourish
        d.arc([W_ * 0.42, H_ * 0.66, W_ * 0.58, H_ * 0.9], 200, 340, fill=(240, 200, 80), width=int(8 * s))
        return _down(im)
    return cache(key, mk)


@cached
def office_counter_plate():
    """1930s office reception: wood panels, filing cabinets, framed pictures, counter."""
    im = oldshop_plate().copy()
    d = ImageDraw.Draw(im)
    # wall clock & framed certificate
    d.ellipse([980, 420, 1180, 620], fill=(250, 248, 240), outline=(110, 75, 45), width=12)
    for k in range(12):
        a = k * math.pi / 6
        d.line([(1080 + math.cos(a) * 80, 520 + math.sin(a) * 80), (1080 + math.cos(a) * 90, 520 + math.sin(a) * 90)], fill=(60, 60, 60), width=4)
    d.line([(1080, 520), (1080, 455)], fill=(40, 40, 40), width=6)
    d.line([(1080, 520), (1125, 540)], fill=(40, 40, 40), width=6)
    d.rectangle([90, 420, 330, 600], fill=(240, 230, 200), outline=(150, 110, 60), width=10)
    for k in range(4):
        d.line([(120, 460 + k * 32), (300, 460 + k * 32)], fill=(150, 140, 120), width=4)
    return im


def office_counter_front(img, y=1640):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 50], fill=(170, 120, 75), outline=(110, 75, 45), width=5)
    d.rectangle([-20, y + 50, PW + 20, PH], fill=(130, 88, 55))
    for x in range(40, PW, 260):
        d.rectangle([x, y + 100, x + 200, PH - 40], outline=(100, 66, 40), width=8)
        d.rectangle([x + 20, y + 120, x + 180, PH - 60], outline=(150, 105, 65), width=3)


@cached
def diner_plate():
    """1930s diner interior: counter with stools, pie case, menu board, pendant lights."""
    im = booth_plate().copy()
    d = ImageDraw.Draw(im)
    # menu board on the wall strip area
    d.rectangle([380, 70, 916, 160], fill=(40, 40, 45), outline=(150, 110, 60), width=8)
    stext(d, (648, 115), 'TODAY: FRIED CHICKEN', 44, (250, 240, 200))
    # pendant lamps
    for x in (300, 648, 996):
        d.line([(x, 0), (x, 120)], fill=(40, 40, 45), width=5)
        d.chord([x - 60, 100, x + 60, 220], 180, 360, fill=(30, 110, 90))
    return im


def diner_lamps(img):
    for x in (300, 648, 996):
        soft_light(img, x, 230, 260, (255, 235, 170), 0.35)


def diner_table(img, y=1720):
    """y = back edge of the table top; top surface is 230 px deep, then the front panel."""
    d = ImageDraw.Draw(img)
    d.polygon([(-40, y), (PW + 40, y), (PW + 40, y + 230), (-40, y + 230)], fill=(235, 90, 80))
    for x in range(-40, PW + 40, 70):
        d.line([(x, y), (x + 40, y + 230)], fill=(222, 78, 70), width=3)
    d.rectangle([-40, y + 230, PW + 40, y + 262], fill=(200, 200, 205))
    d.rectangle([-40, y + 262, PW + 40, PH], fill=(120, 40, 40))
    d.line([(-40, y), (PW + 40, y)], fill=(250, 170, 160), width=6)
    shade_rect(img, -40, y + 262, PW + 40, y + 420, (0, 0, 0), 0.35, 0.0)
    # salt & pepper + napkin holder
    for k, c in enumerate(((250, 250, 250), (60, 60, 60))):
        x = 1100 + k * 70
        d.rounded_rectangle([x, y - 30, x + 50, y + 90], 14, fill=(225, 235, 240), outline=(150, 160, 170), width=3)
        d.rectangle([x + 6, y + 20, x + 44, y + 84], fill=c)
        d.rectangle([x + 4, y - 48, x + 46, y - 26], fill=(200, 200, 205))


@cached
def xmas_room_plate():
    im = cabin_plate().copy()
    d = ImageDraw.Draw(im)
    # snow on the window
    for k in range(50):
        x = 400 + (k * 83) % 480
        y = 230 + (k * 47) % 540
        d.ellipse([x, y, x + 10, y + 10], fill=(255, 255, 255))
    # garland along the top
    for x in range(0, PW, 30):
        d.ellipse([x - 26, 90 + 22 * math.sin(x / 80), x + 26, 130 + 22 * math.sin(x / 80)], fill=(40, 120, 60))
    for x in range(40, PW, 160):
        d.ellipse([x - 16, 112 + 22 * math.sin(x / 80), x + 16, 144 + 22 * math.sin(x / 80)], fill=(220, 40, 50))
    # fireplace on the left
    d.rectangle([20, 1060, 420, 1500], fill=(170, 80, 60), outline=(110, 50, 40), width=8)
    for yb in range(1060, 1500, 40):
        for xb in range(20 + ((yb // 40) % 2) * 40, 420, 80):
            d.rectangle([xb, yb, xb + 76, yb + 36], outline=(140, 65, 50), width=2)
    d.rectangle([0, 1020, 450, 1070], fill=(120, 80, 50))
    d.rectangle([100, 1220, 340, 1500], fill=(40, 25, 20))
    for k, c in enumerate(((220, 50, 50), (60, 130, 200), (60, 160, 80))):
        x = 70 + k * 130
        d.rectangle([x, 1070, x + 60, 1150], fill=c)
        d.rounded_rectangle([x, 1120, x + 90, 1180], 25, fill=c)
        d.rectangle([x, 1070, x + 60, 1095], fill=(250, 250, 250))
    # tree on the right
    xmas_tree(d, 1080, 1540, 820, 0.0)
    for k, (x, c) in enumerate(((930, (220, 50, 60)), (1050, (60, 120, 210)), (1180, (240, 190, 60)))):
        gift_d(d, x, 1560, 120, 100 + (k % 2) * 30, c)
    return im


def fire_glow(img, t):
    d = ImageDraw.Draw(img)
    for k in range(6):
        x = 130 + k * 36
        h = 120 + 50 * math.sin(t * 9 + k * 1.7)
        d.polygon([(x - 26, 1490), (x + 26, 1490), (x + 6 * math.sin(t * 7 + k), 1490 - h)], fill=(255, 150 + (k % 2) * 60, 40))
    soft_light(img, 220, 1400, 320, (255, 170, 80), 0.3)


@cached
def storefront_plate():
    """exterior of a roadside restaurant: big front window, door, awning, sidewalk."""
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    _sky(d, 700, (110, 170, 230), (250, 215, 180))
    d.rectangle([0, 250, PW, 1820], fill=(230, 220, 195))
    for yb in range(250, 1820, 70):
        d.line([(0, yb), (PW, yb)], fill=(215, 205, 180), width=3)
    d.rectangle([0, 230, PW, 300], fill=(190, 60, 55))
    # roof sign board (generic)
    d.rounded_rectangle([210, 330, 1086, 560], 30, fill=(40, 110, 90), outline=(250, 240, 210), width=10)
    stext(d, (648, 445), 'HILLTOP INN', 96, (255, 245, 210), path=SERIF)
    # awning
    for k in range(10):
        x = 40 + k * 121.6
        d.polygon([(x, 640), (x + 121.6, 640), (x + 131.6, 800), (x + 10, 800)], fill=[(220, 60, 60), (250, 250, 245)][k % 2])
    d.rectangle([30, 620, PW - 30, 650], fill=(150, 40, 40))
    # big window (left) and door (right)
    d.rectangle([60, 860, 820, 1640], fill=(30, 40, 55), outline=(120, 80, 50), width=20)
    d.rectangle([80, 880, 800, 1620], fill=(250, 210, 140))
    # interior silhouettes: tables, lamps
    for k in range(3):
        x = 180 + k * 230
        d.line([(x, 880), (x, 980)], fill=(80, 60, 40), width=4)
        d.chord([x - 50, 960, x + 50, 1040], 180, 360, fill=(80, 60, 40))
        d.rectangle([x - 80, 1400, x + 80, 1420], fill=(120, 80, 50))
        d.rectangle([x - 8, 1420, x + 8, 1620], fill=(120, 80, 50))
    d.line([(440, 880), (440, 1620)], fill=(120, 80, 50), width=14)
    d.rectangle([900, 860, 1220, 1820], fill=(110, 70, 45), outline=(70, 45, 30), width=10)
    d.rectangle([950, 920, 1170, 1250], fill=(250, 215, 150), outline=(70, 45, 30), width=8)
    d.ellipse([1160, 1380, 1190, 1410], fill=(220, 190, 90))
    # planters + sidewalk + curb
    for x in (60, 760):
        d.rectangle([x, 1700, x + 120, 1820], fill=(150, 90, 60))
        d.ellipse([x - 20, 1610, x + 140, 1730], fill=(70, 140, 70))
    d.rectangle([0, 1820, PW, 2100], fill=(200, 195, 185))
    for x in range(0, PW, 160):
        d.line([(x, 1820), (x - 30, 2100)], fill=(175, 170, 160), width=4)
    d.rectangle([0, 2100, PW, PH], fill=(95, 92, 90))
    return finish_plate(im, 0.32, 44)


@cached
def grocery_plate():
    """1950s grocery baking aisle: shelves of generic boxes, hanging aisle sign, checker floor."""
    im = Image.new('RGBA', (PW, PH), (245, 240, 225))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 300], fill=(240, 236, 220))
    for x in range(100, PW, 400):
        d.rectangle([x, 30, x + 200, 60], fill=(255, 255, 240), outline=(200, 200, 190), width=3)
    # aisle sign
    d.line([(560, 0), (560, 120)], fill=(90, 90, 95), width=5)
    d.line([(740, 0), (740, 120)], fill=(90, 90, 95), width=5)
    d.rounded_rectangle([440, 110, 860, 230], 20, fill=(40, 100, 170), outline=(255, 255, 255), width=8)
    stext(d, (650, 170), 'BAKING', 70, (255, 255, 255))
    # shelving unit
    d.rectangle([20, 300, PW - 20, 1720], fill=(200, 205, 210), outline=(140, 145, 150), width=8)
    cols = [(110, 170, 220), (250, 200, 70), (130, 190, 120), (240, 150, 90), (200, 140, 200), (250, 245, 235)]
    for r, sy in enumerate((620, 940, 1260, 1580)):
        d.rectangle([30, sy, PW - 30, sy + 26], fill=(150, 155, 160))
        d.rectangle([30, sy + 26, PW - 30, sy + 56], fill=(250, 250, 245), outline=(150, 155, 160))
        for k in range(10):
            d.rectangle([60 + k * 122, sy + 32, 130 + k * 122, sy + 50], fill=(255, 240, 160))
        x = 50
        k = r * 3
        while x < PW - 140:
            c = cols[k % len(cols)]
            bw, bh = 105, 200 + (k % 3) * 30
            d.rectangle([x, sy - bh, x + bw, sy], fill=c, outline=dk(c, 0.7), width=3)
            d.rectangle([x, sy - bh, x + 10, sy], fill=lt(c, 0.25))
            d.rectangle([x + 10, sy - bh * 0.8, x + bw - 10, sy - bh * 0.55], fill=(255, 255, 250))
            d.ellipse([x + 25, sy - bh * 0.45, x + bw - 25, sy - bh * 0.15], fill=dk(c, 0.8))
            x += bw + 14
            k += 1
    # checker floor in perspective
    for r in range(14):
        y0 = 1720 + r * 45
        for c in range(-4, 28):
            d.rectangle([c * 55 + r * 0, y0, c * 55 + 55, y0 + 45], fill=(230, 60, 60) if (r + c) % 2 == 0 else (250, 245, 235))
    return finish_plate(im, 0.33, 45)


@cached
def teen_kitchen_plate():
    """modern teen-home kitchen with lots of props (frame 0 setting)."""
    im = kitchen_plate().copy()
    d = ImageDraw.Draw(im)
    # pendant lights
    for x in (420, 880):
        d.line([(x, 0), (x, 170)], fill=(50, 50, 55), width=5)
        d.chord([x - 70, 140, x + 70, 260], 180, 360, fill=(240, 180, 60), outline=(180, 120, 30), width=4)
    # fridge with magnets on the right edge
    d.rounded_rectangle([1080, 700, PW + 40, 1760], 30, fill=(235, 238, 242), outline=(170, 175, 185), width=6)
    d.line([(1080, 1100), (PW, 1100)], fill=(170, 175, 185), width=6)
    d.rectangle([1100, 900, 1116, 1060], fill=(170, 175, 185))
    for k, c in enumerate(((240, 90, 90), (90, 160, 240), (250, 210, 60), (120, 200, 120))):
        d.ellipse([1150 + (k % 2) * 70, 760 + k * 60, 1190 + (k % 2) * 70, 800 + k * 60], fill=c)
    d.rectangle([1140, 1160, 1260, 1300], fill=(255, 255, 240), outline=(200, 200, 190), width=3)
    # hanging plant + utensils rail
    d.line([(160, 0), (160, 200)], fill=(120, 90, 60), width=4)
    d.chord([100, 180, 220, 300], 0, 180, fill=(200, 110, 70))
    for k in range(7):
        a = -0.4 + k * 0.15
        d.line([(160, 220), (160 + math.sin(a) * 180, 220 + math.cos(a) * 200)], fill=(70, 150, 80), width=12)
    return im


def counter_front(img, y=1760):
    d = ImageDraw.Draw(img)
    d.rectangle([-20, y, PW + 20, y + 60], fill=(235, 230, 222), outline=(190, 185, 175), width=4)
    d.line([(-20, y + 8), (PW + 20, y + 8)], fill=(255, 255, 255), width=5)
    d.rectangle([-20, y + 60, PW + 20, PH], fill=(70, 120, 140))
    for x in range(0, PW, 324):
        d.rectangle([x + 20, y + 110, x + 304, PH - 30], outline=(55, 100, 120), width=8)
        d.rounded_rectangle([x + 130, y + 140, x + 194, y + 160], 8, fill=(210, 210, 215))
    shade_rect(img, -20, y + 60, PW + 20, y + 200, (0, 0, 0), 0.35, 0.0)


def fruit_bowl(img, cx, y):
    d = ImageDraw.Draw(img)
    d.chord([cx - 130, y - 110, cx + 130, y + 60], 0, 180, fill=(250, 250, 248), outline=(180, 180, 190), width=5)
    for k, (dx, dy, c) in enumerate(((-60, -30, (230, 50, 50)), (10, -50, (250, 170, 40)), (70, -25, (120, 190, 60)), (-15, -10, (240, 80, 70)))):
        d.ellipse([cx + dx - 45, y + dy - 45, cx + dx + 45, y + dy + 45], fill=c, outline=dk(c, 0.7), width=3)
        d.ellipse([cx + dx - 25, y + dy - 30, cx + dx - 5, y + dy - 12], fill=lt(c, 0.5))


def utensil_jar(img, cx, y):
    d = ImageDraw.Draw(img)
    for k, a in enumerate((-0.3, -0.1, 0.12, 0.3)):
        x2 = cx + math.sin(a) * 200
        d.line([(cx, y - 60), (x2, y - 230)], fill=[(150, 100, 60), (190, 190, 200), (230, 80, 80), (150, 100, 60)][k], width=14)
        d.ellipse([x2 - 26, y - 270, x2 + 26, y - 210], fill=[(150, 100, 60), (190, 190, 200), (230, 80, 80), (150, 100, 60)][k])
    d.rounded_rectangle([cx - 70, y - 130, cx + 70, y], 18, fill=(80, 140, 190), outline=(50, 100, 140), width=5)

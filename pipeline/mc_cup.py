"""Ray-marched porcelain mustache cup (numpy SDF renderer) for the mustache cup video. Sprites are cached in cache/."""
import math, os
import cv2
import numpy as np
from PIL import Image, ImageDraw
from engine import vgrad

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache')
os.makedirs(CACHE, exist_ok=True)
G = 400                       # grid cells per unit
EXT = 2.2


def _grid(polys, x0, x1, y0, y1):
    """Exact unsigned distance grid to polylines (k-d tree on densely sampled points)."""
    from scipy.spatial import cKDTree
    import hashlib
    key = hashlib.md5(repr([[tuple(map(float, q)) for q in p] for p in polys]).encode()).hexdigest()[:12]
    f = f'{CACHE}/g_{key}.npy'
    if os.path.exists(f):
        return np.load(f)
    P = []
    for p in polys:
        p = np.array(p, float)
        for a, b in zip(p[:-1], p[1:]):
            n = max(2, int(np.hypot(*(b - a)) / .0015))
            P.append(a + (b - a) * np.linspace(0, 1, n)[:, None])
    w, h = int((x1 - x0) * G), int((y1 - y0) * G)
    yy, xx = np.mgrid[0:h, 0:w]
    d = cKDTree(np.concatenate(P)).query(np.stack([xx.ravel() / G + x0, yy.ravel() / G + y0], 1), workers=2)[0].reshape(h, w).astype(np.float32)
    np.save(f, d)
    return d


def _rm(g, x, y):
    n = len(x)
    w = 4096
    h = -(-n // w)
    X, Y = np.zeros(h * w, np.float32), np.zeros(h * w, np.float32)
    X[:n], Y[:n] = x, y
    o = cv2.remap(g, X.reshape(h, w), Y.reshape(h, w), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return o.reshape((h * w,) + o.shape[2:])[:n]


def _look(g, x, y, x0, y0):
    return _rm(g, (x - x0) * G, (y - y0) * G)


def _spl(pts, n=16):
    p = [pts[0]] + list(pts) + [pts[-1]]
    o = []
    for i in range(1, len(p) - 2):
        a, b, c, e = (np.array(p[j], float) for j in (i - 1, i, i + 1, i + 2))
        for k in range(n):
            t = k / n
            o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return o + [np.array(pts[-1], float)]


WALL = _spl([(.36, .07), (.50, .13), (.64, .27), (.73, .47), (.785, .70), (.83, .88), (.875, 1.0)])
_g_cup = _grid([[(0, .07), (.36, .07)], WALL], -.05, EXT, -.6, 1.8)
_g_foot = _grid([[(.37, .05), (.385, -.02)]], -.05, EXT, -.6, 1.8)
_g_sauc = _grid([_spl([(0, -.10), (.45, -.10), (.60, -.085), (.95, -.02), (1.25, .10)])], -.05, EXT, -.6, 1.8)
_g_hand = _grid([_spl([(.79, .80), (.96, .93), (1.16, .90), (1.24, .72), (1.16, .52), (.98, .36), (.66, .28)])], 0, EXT, -.6, 1.8)
_g_curl = _grid([_spl([(1.10, .95), (1.20, 1.03), (1.29, 1.00)])], 0, EXT, -.6, 1.8)
WX, WY = np.array(WALL).T


def _shelf_grids():
    n = int(2 * G)
    zz, xx = np.mgrid[0:n, 0:n].astype(np.float32) / G - 1
    z0 = .30 - .20 * np.exp(-((np.abs(xx) - .36) / .20) ** 2) + .10 * np.exp(-(xx / .10) ** 2)
    m = (np.hypot(xx, zz) < .835) & (zz > z0)
    hole = ((xx / .33) ** 2 + ((zz - (.655 - .22 * xx ** 2)) / .085) ** 2) < 1
    m &= ~hole
    m = m.astype(np.uint8)
    return cv2.GaussianBlur((cv2.distanceTransform(1 - m, cv2.DIST_L2, 0) - cv2.distanceTransform(m, cv2.DIST_L2, 0)) / G, (0, 0), 3)


_g_shelf = _shelf_grids()
YS = .86


def rose(d, x, y, r, c=(226, 84, 112)):
    for k in range(5):
        a = k * 1.257 + .3
        d.ellipse([x + math.cos(a) * r * .55 - r * .62, y + math.sin(a) * r * .55 - r * .62, x + math.cos(a) * r * .55 + r * .62, y + math.sin(a) * r * .55 + r * .62],
                  fill=tuple(int(v * (1 - .06 * (k % 3))) for v in c))
    for q, k in ((.72, .84), (.50, 1.06), (.28, .74)):
        d.ellipse([x - r * q, y - r * q, x + r * q, y + r * q], fill=tuple(min(255, int(v * k)) for v in c))
        d.arc([x - r * q, y - r * q, x + r * q, y + r * q], 200, 330, fill=(255, 190, 200), width=max(2, int(r * .08)))


def _paint(body):
    """Outside decoration: u = azimuth (0..1 around), v = height (top at row 0)."""
    w, h = 4200, 760
    im = Image.new('RGB', (w, h), body)
    d = ImageDraw.Draw(im)
    for k in range(6):
        cx = (k + .5) * w / 6
        d.ellipse([cx - 250, 130, cx + 250, 560], fill=(214, 168, 80))
        d.ellipse([cx - 238, 142, cx + 238, 548], fill=(255, 252, 246))
        for a, b, r in ((-150, 60, 0), (-120, -80, 0), (140, 50, 0), (118, -86, 0), (0, 118, 0), (-70, 120, 0), (74, 116, 0)):
            x, y = cx + a, 345 + b
            t = math.atan2(b, a)
            p = [(x + math.cos(t) * 50, y + math.sin(t) * 50), (x - math.sin(t) * 24, y + math.cos(t) * 24), (x - math.cos(t) * 46, y - math.sin(t) * 46), (x + math.sin(t) * 24, y - math.cos(t) * 24)]
            d.polygon(p, fill=(92, 160, 104))
            d.line([p[0], p[2]], fill=(60, 120, 80), width=5)
        rose(d, cx, 340, 92)
        rose(d, cx - 118, 385, 56, (246, 170, 96))
        rose(d, cx + 116, 385, 56, (120, 140, 220))
        for a, b in ((-60, 214), (60, 214), (0, 196)):
            d.ellipse([cx + a - 13, b - 13, cx + a + 13, b + 13], fill=(240, 196, 80))
        x = k * w / 6
        d.ellipse([x - 26, 320, x + 26, 372], fill=(214, 168, 80))
        d.ellipse([x - 13, 333, x + 13, 359], fill=(255, 246, 220))
    d.rectangle([0, 0, w, 40], fill=(222, 172, 78))
    d.rectangle([0, 58, w, 68], fill=(222, 172, 78))
    d.rectangle([0, 610, w, 622], fill=(222, 172, 78))
    return np.array(im).astype(np.float32) / 255


def render(size=900, elev=42, az=0, shelf=True, saucer=True, tea=.62, cut=False, tilt=0, body=(126, 200, 200), parts='all', zoom=1.0, shelf_az=0, ss=1.6, cy=.42, handle=True, teacol=(176, 84, 24)):
    key = 'c_' + '_'.join(str(v).replace(' ', '') for v in (size, elev, az, shelf, saucer, tea, cut, tilt, body, parts, zoom, shelf_az, ss, cy, handle, teacol))
    f = f'{CACHE}/{key}.png'
    if os.path.exists(f):
        return Image.open(f).convert('RGBA')
    n = int(size * ss)
    v, u = np.mgrid[0:n, 0:n].astype(np.float32)
    half = 1.42 / zoom
    u = (u + .5 - n / 2) / (n / 2) * half
    v = -(v + .5 - n / 2) / (n / 2) * half
    e = math.radians(elev)
    D = 7.0
    fw = np.array([0, -math.sin(e), -math.cos(e)], np.float32)
    rt = np.array([1, 0, 0], np.float32)
    up = np.array([0, math.cos(e), -math.sin(e)], np.float32)
    C = np.array([0, cy, 0], np.float32) - fw * D
    rd = fw[None] * D + u.reshape(-1, 1) * rt + v.reshape(-1, 1) * up
    rd /= np.linalg.norm(rd, axis=1)[:, None]
    A, SA, T = math.radians(az), math.radians(shelf_az), math.radians(tilt)
    ca, sa, cs, ss_, ct, st = math.cos(A), math.sin(A), math.cos(SA), math.sin(SA), math.cos(T), math.sin(T)

    def loc(p):          # world -> cup space (tilt about z through the middle of the cup)
        x, y, z = p[:, 0], p[:, 1] - .5, p[:, 2]
        return np.stack([x * ct + y * st, -x * st + y * ct + .5, z], 1)

    def field(p, full=False):
        q = loc(p)
        x, y, z = q.T
        r = np.hypot(x, z)
        c = np.minimum(_look(_g_cup, r, y, -.05, -.6) - .030, _look(_g_foot, r, y, -.05, -.6) - .03)
        ds = []
        if parts != 'shelf':
            hx, hz = x * ca + z * sa, -x * sa + z * ca
            if handle:
                g = np.hypot(_look(_g_hand, np.maximum(hx, 0), y, 0, -.6), hz) - .052
                g2 = np.hypot(_look(_g_curl, np.maximum(hx, 0), y, 0, -.6), hz) - .036
                g = np.minimum(g, g2) + np.where(hx < 0, -hx, 0)
                k = .05
                hh = np.clip(.5 + .5 * (g - c) / k, 0, 1)
                c_ = g * (1 - hh) + c * hh - k * hh * (1 - hh)
                inside = (r < np.interp(y, WY, WX)) & (y < 1)
                c = np.where(inside, c, c_)
            ds.append(c)
        else:
            ds.append(np.full(len(x), 9.0, np.float32))
        if shelf:
            sx, sz = x * cs + z * ss_, -x * ss_ + z * cs
            d2 = _look(_g_shelf, np.clip(sx, -.99, .99), np.clip(sz, -.99, .99), -1, -1) + np.maximum(np.maximum(np.abs(sx), np.abs(sz)) - .99, 0)
            if cut:
                d2 = np.maximum(d2, .125 - np.abs(sz - .665))
            a = np.maximum(d2 + .012, 0)
            b = np.maximum(np.abs(y - YS - .03 * (sx * sx)) - (.026 if cut else .012), 0)
            s = np.hypot(a, b) - .016
            ds.append(s)
        else:
            ds.append(np.full(len(x), 9.0, np.float32))
        if tea and parts != 'shelf':
            rin = np.interp(y, WY, WX) - .02
            ds.append(np.maximum(np.maximum(p[:, 1] - tea, (r - rin) * .85), .08 - y))
        else:
            ds.append(np.full(len(x), 9.0, np.float32))
        if cut:
            ds = [np.maximum(k, z) for k in ds]
        if saucer and parts != 'shelf':
            rr = np.hypot(p[:, 0], p[:, 2])
            s = _look(_g_sauc, rr, p[:, 1], -.05, -.6) - .028
            ds.append(np.maximum(s, p[:, 2]) if cut else s)
        else:
            ds.append(np.full(len(x), 9.0, np.float32))
        D_ = np.stack(ds, 1)
        return (D_.min(1), D_.argmin(1)) if full else D_.min(1)

    N = n * n
    t = np.full(N, D - 2.0, np.float32)
    act = np.arange(N)
    hit = np.zeros(N, bool)
    for _ in range(110):
        d = field(C + rd[act] * t[act][:, None])
        t[act] += d * .85
        h = d < .0012
        hit[act[h]] = True
        act = act[(~h) & (t[act] < D + 2.2)]
        if len(act) == 0:
            break
    I = np.flatnonzero(hit)
    P = C + rd[I] * t[I][:, None]
    _, mid = field(P, True)
    ee = .004
    nn = np.stack([field(P + np.array(o, np.float32) * ee) - field(P - np.array(o, np.float32) * ee) for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1)
    nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-6)[:, None]
    L = np.array([-.52, .74, .46], np.float32)
    L /= np.linalg.norm(L)
    # soft shadow
    sh = np.ones(len(I), np.float32)
    s = np.full(len(I), .03, np.float32)
    P0 = P + nn * .012
    for _ in range(22):
        d = field(P0 + L * s[:, None])
        sh = np.minimum(sh, np.clip(.5 + 5 * d / s, 0, 1))
        s += np.clip(d, .02, .15)
    ao = np.zeros(len(I), np.float32)
    for k in range(1, 6):
        h = .05 * k
        ao += (h - np.minimum(field(P + nn * h), h)) / h * (.36 / k ** .6)
    ao = np.clip(1 - ao * .62, .12, 1)
    q = loc(P)
    x, y, z = q.T
    r = np.hypot(x, z)
    inner = r < np.interp(y, WY, WX)
    col = np.tile(np.array([.985, .975, .955], np.float32), (len(I), 1))
    gold = np.zeros(len(I), bool)
    tex = _paint(body)
    au = ((np.arctan2(x, z) - A * 0) / (2 * math.pi) + .5 + 1 / 12) % 1
    m = (mid == 0) & ~inner & (y > .10)
    hx = x * ca + z * sa
    hz = -x * sa + z * ca
    onh = (mid == 0) & (r > np.interp(y, WY, WX) + .055) & (y > .1)
    vv = np.clip((1.0 - y) / .95, 0, 1)
    smp = _rm(tex, au * tex.shape[1], vv * tex.shape[0])
    col[m] = smp[m]
    col[onh] = [.985, .975, .955]
    gold |= onh & (np.abs(hz) < .018)
    gold |= (mid == 0) & (y > .992)
    if shelf:
        sx, sz = x * cs + z * ss_, -x * ss_ + z * cs
        d2 = _look(_g_shelf, np.clip(sx, -.99, .99), np.clip(sz, -.99, .99), -1, -1)
        if not cut:
            gold |= (mid == 1) & (d2 > -.030) & (r < .80)
    sr = np.hypot(P[:, 0], P[:, 2])
    ms = mid == 3
    col[ms] = np.where((((sr[ms] > .80) & (sr[ms] < 1.12)))[:, None], np.array(body, np.float32) / 255, col[ms])
    gold |= ms & ((sr > 1.225) | (np.abs(sr - .80) < .012) | (np.abs(sr - 1.12) < .010))
    if ms.any():
        a = np.arctan2(P[:, 0], P[:, 2])
        k = np.round(a / (2 * math.pi) * 18)
        ac = k * 2 * math.pi / 18
        dd = np.hypot(P[:, 0] - np.sin(ac) * .96, P[:, 2] - np.cos(ac) * .96)
        rs = np.where((k % 2)[:, None] == 0, np.array([.90, .36, .46]), np.array([.98, .97, .92]))
        w = ms & (dd < .075)
        col[w] = rs[w]
        w = ms & (dd < .03)
        col[w] = [.98, .80, .36]
    col[gold] = [.90, .66, .24]
    mt = mid == 2
    tc = np.array(teacol, np.float32) / 255
    dep = np.clip((.80 - r) / .5, 0, 1)
    col[mt] = tc * (1.25 - .5 * dep[mt])[:, None]
    if cut:
        col[(mid == 0) & inner] *= np.array([.60, .66, .72], np.float32)
        face = (nn[:, 2] > .97) & (z > -.02)
        col[face & (mid != 2) & (mid != 3)] = [.86, .80, .72]
        col[mid == 1] = [1.12, 1.12, 1.10]
        f2 = face & (mid == 2)
        g = np.clip((tea - P[:, 1]) / .6, 0, 1)
        col[f2] = (tc * (1.55 - .75 * g)[:, None])[f2]
    dif = np.clip(nn @ L, 0, 1) * sh
    hemi = .5 + .5 * nn[:, 1]
    fill = np.clip(nn @ np.array([.7, .1, .7], np.float32), 0, 1)
    warm = np.array([1.0, .95, .86], np.float32)
    cool = np.array([.80, .88, 1.0], np.float32)
    lit = dif[:, None] * warm * .62 + (hemi * .24 + .20)[:, None] * cool * ao[:, None] + (fill * .16 * ao)[:, None] * np.array([1.0, .84, .72], np.float32)
    ins = (mid == 0) & inner | (mid == 1)
    if tea and ins.any():                 # warm bounce from the tea
        bz = np.clip(1 - (y - tea) / .4, 0, 1) * .10 * ins * (nn[:, 1] < .7)
        lit += bz[:, None] * np.array([1.0, .55, .25], np.float32)
    rgb = col * lit
    V = rd[I]
    R = V - 2 * (V * nn).sum(1)[:, None] * nn
    fr = .05 + .95 * (1 - np.clip(-(V * nn).sum(1), 0, 1)) ** 5
    # studio reflections: a window (with cross bar) at the light, a bright ceiling, a dim floor
    a1 = np.array([-.55, .62, .56], np.float32); a1 /= np.linalg.norm(a1)
    b1 = np.cross([0, 1, 0], a1); b1 /= np.linalg.norm(b1)
    c1 = np.cross(a1, b1)
    k1 = R @ a1
    uu, ww = (R @ b1) / np.maximum(k1, .05), (R @ c1) / np.maximum(k1, .05)
    ed = lambda q, w: np.clip((w - np.abs(q)) / .05, 0, 1)
    win = ed(uu, .34) * ed(ww, .42) * (k1 > 0) * (1 - .8 * (np.abs(uu) < .03)) * (1 - .8 * (np.abs(ww) < .03))
    env = .32 + .36 * np.clip(R[:, 1], 0, 1)
    spec = np.where(gold, .62, np.where(mt, .20, .11))
    refl = (fr + spec * .5)[:, None] * env[:, None] * np.array([.95, .97, 1.0]) * ao[:, None]
    refl += (win * (.30 + .5 * sh) * np.where(mt, .55, np.where(gold, .8, .72)))[:, None] * np.array([1, .98, .92])
    if gold.any():
        g = np.clip(.45 + .75 * R[:, 1] + .35 * np.sin(R[:, 0] * 5), 0, 1.4)
        rgb[gold] = rgb[gold] * .55 + (np.array([1.0, .78, .36]) * (g * (.35 + .4 * ao))[:, None])[gold]
    if cut:
        refl[face] *= .15
        refl[mid != 3] *= .35
    rgb = np.clip(rgb * 1.04 + refl * .9, 0, None)
    rgb = np.where(rgb > .82, .82 + .18 * np.tanh((rgb - .82) / .18), rgb)
    out = np.zeros((N, 4), np.float32)
    out[I, :3] = rgb * 255
    out[I, 3] = 255
    out = out.reshape(n, n, 4)
    out[..., :3] *= out[..., 3:] / 255
    o = cv2.resize(out, (size, size), interpolation=cv2.INTER_AREA)
    o[..., :3] = o[..., :3] / np.maximum(o[..., 3:] / 255, 1e-3)
    im = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8), 'RGBA')
    im.save(f)
    return im


if __name__ == '__main__':
    import time
    sh = Image.new('RGBA', (2100, 1400), (206, 170, 140, 255))
    t = time.time()
    for k, kw in enumerate((dict(), dict(elev=78), dict(cut=True, elev=8, shelf_az=-90, az=180, handle=False), dict(elev=14), dict(cut=True, elev=8, shelf_az=-90, tilt=-30, handle=False, saucer=False, tea=.60), dict(parts='shelf', elev=42, tea=0, saucer=False))):
        im = render(700, ss=1.0, **kw)
        sh.alpha_composite(im, ((k % 3) * 700, (k // 3) * 700))
        print(k, time.time() - t)
    sh.save('out/cup_test.png')

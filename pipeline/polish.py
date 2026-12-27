"""Lighting kit for Functional Fun! videos: makes flat art look rounded, lit and filmed.

  shade(sprite)            soft 3D shading for ANY flat RGBA sprite (light from the upper left)
  drop(base, sprite, x, y) paste with a soft contact shadow that only falls on what is already there
  grade(frame)             final film look: glow on bright areas, richer contrast and color
  dof(plate, y1, r)        blur the far background (depth of field) above y1
  halftone(plate)          comic dots + centre glow for sunburst backgrounds
  light_shafts(plate, ...) sun rays from a window
cartoon.person() already uses shade() on every body part, so characters need nothing extra.
"""
import math
import cv2
import numpy as np
from PIL import Image

cv2.setNumThreads(1)
LX, LY = -0.62, -0.78      # light direction (from the upper left)


def _relief(alpha, R):
    """-1..1 light map of a rounded shape; alpha uint8, R = rounding radius in px. Computed at 1/2 or 1/3 size."""
    f = 3 if R > 26 else 2
    h, w = alpha.shape
    sw, sh = max(8, w // f), max(8, h // f)
    a = cv2.copyMakeBorder(cv2.resize(alpha, (sw, sh), interpolation=cv2.INTER_AREA), 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=0)
    dist = cv2.distanceTransform((a > 110).astype(np.uint8), cv2.DIST_L2, 3)
    r = max(2.0, R / f)
    q = np.clip(dist / r, 0, 1)
    z = np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) * r
    z = cv2.GaussianBlur(z, (0, 0), max(0.8, r * 0.16))
    gx = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3, scale=0.125)
    gy = cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3, scale=0.125)
    n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    lit = (gx * -LX + gy * -LY) * n
    lit = cv2.GaussianBlur(lit, (0, 0), max(0.7, r * 0.10))[2:-2, 2:-2]
    return cv2.resize(lit, (w, h), interpolation=cv2.INTER_LINEAR)


def shade_np(arr, R=40, dark=0.42, light=0.34, fall=0.12):
    """arr: uint8 RGBA (straight alpha), returns the shaded copy."""
    a = arr[..., 3]
    if a.max() < 20:
        return arr
    lit = np.clip(_relief(a, R) * 1.25, -1, 1)
    h = arr.shape[0]
    grad = np.linspace(-fall * 0.35, fall, h, dtype=np.float32)[:, None]
    sh = np.clip(-lit, 0, 1) * dark + np.clip(grad, 0, 1)
    hi = np.clip(lit, 0, 1) ** 1.4 * light + np.clip(-grad, 0, 1)
    rgb = arr[..., :3].astype(np.float32)
    # cool shadows, warm lights
    m = np.dstack([1 - sh * 1.02, 1 - sh * 1.10, 1 - sh * 0.86])
    rgb = rgb * m
    rgb += (np.array([255, 250, 236], np.float32) - rgb) * hi[..., None]
    out = arr.copy()
    out[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return out


def shade(im, R=None, dark=0.42, light=0.34, fall=0.12):
    arr = np.array(im.convert('RGBA'))
    if R is None:
        R = min(im.size) * 0.16
    return Image.fromarray(shade_np(arr, R, dark, light, fall))


def contact(base, sp, x, y, dx=6, dy=12, blur=9, k=0.42):
    """Darken what is already drawn on base (RGBA uint8 array) next to sprite sp, inside base's own silhouette."""
    dx, dy, blur = int(dx), int(dy), max(blur, .8)
    pad = int(blur * 2.5 + max(abs(dx), abs(dy)))
    a = cv2.copyMakeBorder(sp[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    a = cv2.GaussianBlur(a, (0, 0), blur)
    X, Y = x - pad + dx, y - pad + dy
    x0, y0 = max(0, X), max(0, Y)
    x1, y1 = min(base.shape[1], X + a.shape[1]), min(base.shape[0], Y + a.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    m = a[y0 - Y:y1 - Y, x0 - X:x1 - X].astype(np.float32) * (k / 255)
    roi = base[y0:y1, x0:x1, :3].astype(np.float32)
    roi *= np.dstack([1 - m, 1 - m * 1.05, 1 - m * 0.85])
    base[y0:y1, x0:x1, :3] = roi.astype(np.uint8)


def over(base, sp, x, y):
    """Straight-alpha 'over' of sp onto base (both RGBA uint8 arrays)."""
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(base.shape[1], x + sp.shape[1]), min(base.shape[0], y + sp.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    s = sp[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    b = base[y0:y1, x0:x1].astype(np.float32)
    sa, ba = s[..., 3:] / 255, b[..., 3:] / 255
    oa = sa + ba * (1 - sa)
    rgb = (s[..., :3] * sa + b[..., :3] * ba * (1 - sa)) / np.maximum(oa, 1e-4)
    base[y0:y1, x0:x1, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    base[y0:y1, x0:x1, 3:] = np.clip(oa * 255 + 0.5, 0, 255).astype(np.uint8)


class Stack:
    """Collects body parts: flush() shades the current layer and drops it on the pile with a contact shadow."""

    def __init__(self, W, H, ss):
        self.ss = ss
        self.w, self.h = W // ss, H // ss
        self.out = np.zeros((self.h, self.w, 4), np.uint8)

    def flush(self, layer, R=40, shaded=True, shadow=None, dark=0.42, light=0.34, fall=0.10):
        bb = layer.getbbox()
        if bb is None:
            return
        ss = self.ss
        x0, y0 = bb[0] // ss, bb[1] // ss
        x1, y1 = min(self.w, -(-bb[2] // ss)), min(self.h, -(-bb[3] // ss))
        if x1 <= x0 or y1 <= y0:
            return
        cr = layer.crop((x0 * ss, y0 * ss, x1 * ss, y1 * ss)).convert('RGBa').resize((x1 - x0, y1 - y0), Image.BOX).convert('RGBA')
        arr = np.array(cr)
        if shaded:
            arr = shade_np(arr, R, dark, light, fall)
        if shadow:
            contact(self.out, arr, x0, y0, *shadow)
        over(self.out, arr, x0, y0)

    def image(self):
        return Image.fromarray(self.out)


# ------------------------------------------------------------------ whole-frame look
_x = np.arange(256, dtype=np.float32) / 255
_LUT = np.clip((_x * 0.72 + (3 * _x ** 2 - 2 * _x ** 3) * 0.28) * 255, 0, 255).astype(np.uint8)


def grade(fr, bloom=0.30, sat=1.10):
    """fr: PIL RGB frame -> graded PIL RGB frame (~25 ms)."""
    a = np.asarray(fr)
    h, w = a.shape[:2]
    s = cv2.resize(a, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    lum = s.max(axis=2)
    mask = cv2.LUT(lum, np.clip((np.arange(256) - 168) * 2.6, 0, 255).astype(np.uint8))
    b = cv2.bitwise_and(s, s, mask=(mask > 0).astype(np.uint8))
    b = cv2.multiply(b, cv2.merge([mask] * 3), scale=1 / 255)
    b = cv2.addWeighted(cv2.GaussianBlur(b, (0, 0), 5), 0.6, cv2.GaussianBlur(b, (0, 0), 18), 0.6, 0)
    b = cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)
    g = cv2.LUT(a, _LUT)
    # screen blend of the glow: g + b*k*(1-g)
    inv = cv2.bitwise_not(g)
    g = cv2.add(g, cv2.multiply(inv, b, scale=bloom / 255))
    if sat != 1.0:
        gray = cv2.cvtColor(cv2.cvtColor(g, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
        g = cv2.addWeighted(g, sat, gray, 1 - sat, 0)
    return Image.fromarray(g)


def dof(plate, y1, r=5, feather=60, y0=0):
    """Blur the background part of a plate (rows y0..y1)."""
    a = np.array(plate.convert('RGB'))
    b = cv2.GaussianBlur(a, (0, 0), r)
    m = np.zeros(a.shape[0], np.float32)
    m[y0:y1] = 1
    if feather:
        k = np.arange(a.shape[0], dtype=np.float32)
        m = np.clip((y1 - k) / feather, 0, 1) * (k >= y0)
    m = m[:, None, None]
    return Image.fromarray((a * (1 - m) + b * m).astype(np.uint8)).convert('RGBA')


def halftone(plate, cx, cy, step=46, rmax=15, col=(255, 255, 255), a=0.20, glow=0.55):
    im = np.array(plate.convert('RGB')).astype(np.float32)
    H, W = im.shape[:2]
    lay = np.zeros((H, W), np.uint8)
    for j, y in enumerate(range(0, H + step, step)):
        for x in range((j % 2) * step // 2, W + step, step):
            d = math.hypot(x - cx, y - cy) / 1300
            r = rmax * max(0.0, min(1.0, (d - 0.22) * 1.25))
            if r > 1.5:
                cv2.circle(lay, (int(x * 8), int(y * 8)), int(r * 8), 255, -1, cv2.LINE_AA, 3)
    m = (lay.astype(np.float32) / 255 * a)[..., None]
    im = im * (1 - m) + np.array(col, np.float32) * m
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    g = np.clip(1 - np.hypot(xx - cx, yy - cy) / 900, 0, 1) ** 1.8 * glow
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    im += (np.array([255, 250, 225], np.float32) - im) * g
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).convert('RGBA')


def light_shafts(plate, pts_list, col=(255, 240, 200), a=0.22, blur=26):
    """pts_list: polygons (x, y) of light beams, softly blurred and screened on."""
    im = np.array(plate.convert('RGB')).astype(np.float32)
    H, W = im.shape[:2]
    lay = np.zeros((H // 4, W // 4), np.uint8)
    for p in pts_list:
        cv2.fillPoly(lay, [np.array([(x / 4, y / 4) for x, y in p], np.int32)], 255)
    lay = cv2.GaussianBlur(lay, (0, 0), blur / 4)
    m = cv2.resize(lay, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255 * a
    im += (np.array(col, np.float32) - im * 0.35) * m[..., None]
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).convert('RGBA')


def lit(img, fn, R=20, shadow=(6, 12, 9, 0.4), dark=0.42, light=0.34, fall=0.06, shaded=True):
    """Draw with fn(ImageDraw) on a clear layer, light it, and drop it on img with a contact shadow."""
    from PIL import ImageDraw
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay))
    bb = lay.getbbox()
    if bb is None:
        return
    sp = np.array(lay.crop(bb))
    if shaded:
        sp = shade_np(sp, R, dark, light, fall)
    drop(img, sp, bb[0], bb[1], shadow)


def drop(img, sp, x, y, shadow=(6, 12, 9, 0.4)):
    """Paste sprite (PIL or array) on a PIL RGBA image with a soft contact shadow."""
    if not isinstance(sp, np.ndarray):
        sp = np.array(sp)
    x, y = int(round(x)), int(round(y))
    pad = 60 if shadow else 0
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(img.width, x + sp.shape[1] + pad), min(img.height, y + sp.shape[0] + pad)
    if x1 <= x0 or y1 <= y0:
        return
    roi = np.array(img.crop((x0, y0, x1, y1)))
    if shadow:
        contact(roi, sp, x - x0, y - y0, *shadow)
    over(roi, sp, x - x0, y - y0)
    img.paste(Image.fromarray(roi), (x0, y0))

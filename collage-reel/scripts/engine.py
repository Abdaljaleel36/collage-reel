"""Drawing and animation: paper, torn edges, cut-outs, cards, layer motion.

Cut from the single-file renderer that made the Amman reel. Colours come from the
selected palette (call setup() before drawing) instead of fixed values.
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps, features

import common

PAL = {}
THEME = {}
_cache = {}


def setup(pal, theme):
    if not features.check("raqm"):
        common.fail("Pillow was built without libraqm; Arabic would render wrongly")
    PAL.clear(); PAL.update(pal)
    THEME.clear(); THEME.update(theme)
    _cache.clear()


def font(role, size):
    key = ("font", role, int(size))
    if key not in _cache:
        spec = THEME["fonts"][role]
        f_path = os.path.join(common.font_dir(), spec["file"])
        if not os.path.exists(f_path):
            common.fail("font missing: %s (run fetch_fonts.py)" % f_path)
        f = ImageFont.truetype(f_path, max(6, int(size)))
        if spec.get("weight"):
            f.set_variation_by_name(spec["weight"])
        _cache[key] = f
    return _cache[key]


def ar(d, xy, text, f, fill, anchor="mm", **kw):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, direction="rtl", language="ar", **kw)


def rgba(name, a=255):
    return PAL[name] + (a,)


# ---------------------------------------------------------------- textures
def paper_texture(w, h, seed=1, base=None, grain=10, dots=True):
    base = base or PAL["paper"]
    key = ("paper", w, h, seed, base, grain, dots)
    if key in _cache:
        return _cache[key]
    rnd = np.random.default_rng(seed)
    arr = np.zeros((h, w, 3), np.float32) + np.array(base, np.float32)
    arr += rnd.normal(0, grain, (h, w, 1))
    if dots:
        yy, xx = np.mgrid[0:h, 0:w]
        arr[((xx % 6) < 2) & ((yy % 6) < 2)] -= 7
    small = rnd.normal(0, 6, (h // 24 + 2, w // 24 + 2))
    blot = Image.fromarray(((small - small.min()) / (np.ptp(small) + 1e-6) * 255).astype(np.uint8))
    arr += (np.array(blot.resize((w, h), Image.BICUBIC), np.float32)[..., None] - 128) * 0.16
    _cache[key] = img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return img


def deep_texture(w, h, seed=3):
    key = ("deep", w, h, seed)
    if key in _cache:
        return _cache[key]
    rnd = np.random.default_rng(seed)
    arr = np.zeros((h, w, 3), np.float32) + np.array(PAL["deep2"], np.float32)
    arr += rnd.normal(0, 7, (h, w, 1))
    yy, xx = np.mgrid[0:h, 0:w]
    arr[((xx % 5) < 2) & ((yy % 5) < 2)] += 6
    r = np.sqrt(((yy - h / 2) / (h / 2)) ** 2 + ((xx - w / 2) / (w / 2)) ** 2)
    arr -= np.clip(r - 0.55, 0, None)[..., None] * 60
    _cache[key] = img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return img


# ---------------------------------------------------------------- shapes
def torn_alpha(w, h, seed, amp=9, blur=1.1):
    rnd = random.Random(seed)
    m = Image.new("L", (w + 2 * amp, h + 2 * amp), 0)
    pts, steps = [], 16
    for i in range(steps + 1):
        pts.append((w * i / steps, rnd.uniform(0, amp)))
    for i in range(steps + 1):
        pts.append((w - rnd.uniform(0, amp), h * i / steps))
    for i in range(steps + 1):
        pts.append((w - w * i / steps, h - rnd.uniform(0, amp)))
    for i in range(steps + 1):
        pts.append((rnd.uniform(0, amp), h - h * i / steps))
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m.crop((amp, amp, amp + w, amp + h)).filter(ImageFilter.GaussianBlur(blur))


def torn_band(w, h, seed, amp=8, blur=1.0):
    """Torn only along the top edge; straight sides and bottom."""
    rnd = random.Random(seed)
    m = Image.new("L", (w, h + amp), 0)
    top = [(w * i / 26, rnd.uniform(0, amp)) for i in range(27)]
    ImageDraw.Draw(m).polygon(top + [(w, h + amp), (0, h + amp)], fill=255)
    return m.crop((0, amp, w, amp + h)).filter(ImageFilter.GaussianBlur(blur))


def duotone(im, contrast=1.12):
    g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=1)
    g = ImageEnhance.Contrast(g).enhance(contrast)
    return ImageOps.colorize(g, black=PAL["grade_dark"], white=PAL["grade_light"])


def photo_card(im, w, h, seed, amp=10, rim=6):
    """A graded photo fitted to w x h with torn edge, paper rim and shadow."""
    w, h = max(8, int(w)), max(8, int(h))
    im = ImageOps.fit(im.convert("RGB"), (w, h), Image.LANCZOS)
    a = torn_alpha(w, h, seed, amp)
    pad = rim + 8
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0)
    sh.paste(a, (pad, pad))
    shp = Image.new("RGBA", out.size, rgba("ink"))
    shp.putalpha(sh.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.55)))
    out.alpha_composite(shp, (5, 8))
    full = Image.new("L", out.size, 0)
    full.paste(a.filter(ImageFilter.MaxFilter(rim * 2 + 1)), (pad, pad))
    white = Image.new("RGBA", out.size, (247, 242, 231, 255))
    white.putalpha(full)
    out.alpha_composite(white)
    layer = Image.new("RGBA", out.size, (0, 0, 0, 0))
    layer.paste(im, (pad, pad))
    fulla = Image.new("L", out.size, 0)
    fulla.paste(a, (pad, pad))
    layer.putalpha(fulla)
    out.alpha_composite(layer)
    return out


def rimmed_cutout(im_rgba, rim=9):
    """White paper rim around a cut-out subject."""
    pad = rim + 6
    out = Image.new("RGBA", (im_rgba.width + 2 * pad, im_rgba.height + 2 * pad), (0, 0, 0, 0))
    a = Image.new("L", out.size, 0)
    a.paste(im_rgba.split()[3], (pad, pad))
    grown = a.filter(ImageFilter.MaxFilter(rim * 2 + 1)).filter(ImageFilter.GaussianBlur(0.8))
    white = Image.new("RGBA", out.size, (247, 242, 231, 255))
    white.putalpha(grown)
    out.alpha_composite(white)
    out.alpha_composite(im_rgba, (pad, pad))
    return out


def horizon_strip(im, w, h, seed):
    w, h = int(w), int(h)
    im = ImageOps.fit(im.convert("RGB"), (w, h), Image.LANCZOS)
    a = torn_band(w, h, seed, amp=9)
    out = Image.new("RGBA", (w, h + 14), (0, 0, 0, 0))
    white = Image.new("RGBA", (w, h), (247, 242, 231, 255))
    white.putalpha(a.filter(ImageFilter.MaxFilter(7)))
    out.alpha_composite(white, (0, 6))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(im, (0, 0))
    layer.putalpha(a)
    out.alpha_composite(layer, (0, 6))
    return out


def sun(size, rings=True):
    s = int(size)
    key = ("sun", s, rings)
    if key in _cache:
        return _cache[key]
    big = int(s * 1.2)
    o = (big - s) / 2
    disc = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(disc).ellipse((o, o, o + s, o + s), fill=rgba("sun"))
    glow = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((o + s * 0.18, o + s * 0.18, o + s * 0.82, o + s * 0.82), fill=rgba("sun_glow", 120))
    disc = Image.alpha_composite(disc, glow.filter(ImageFilter.GaussianBlur(s * 0.10)))
    arr = np.array(disc)
    noise = np.random.default_rng(7).normal(0, 5, arr.shape[:2])
    arr[..., :3] = np.clip(arr[..., :3].astype(np.float32) + noise[..., None], 0, 255)
    im = Image.fromarray(arr)
    if rings:
        d = ImageDraw.Draw(im)
        for f in (1.06, 1.16):
            r = s * f / 2
            d.ellipse((big / 2 - r, big / 2 - r, big / 2 + r, big / 2 + r), outline=rgba("sun_glow", 110), width=3)
    _cache[key] = im
    return im


def cloud(w, h, seed, color=(204, 198, 186)):
    w, h = int(w), int(h)
    rnd = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = []
    for _ in range(6):
        cx = w * (0.18 + 0.64 * rnd.random()); cy = h * (0.45 + 0.2 * rnd.random())
        rx = w * (0.10 + 0.14 * rnd.random()); ry = h * (0.22 + 0.18 * rnd.random())
        blobs.append((cx, cy, rx, ry))
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=color + (215,))
    shade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shade)
    for cx, cy, rx, ry in blobs:
        ds.ellipse((cx - rx * 0.9, cy - ry * 0.2, cx + rx * 0.9, cy + ry * 1.15), fill=(120, 130, 122, 110))
    im = Image.alpha_composite(im, shade.filter(ImageFilter.GaussianBlur(6)))
    return im.filter(ImageFilter.GaussianBlur(1.6))


def sadu_band(w, h, c1="accent", c2="card"):
    w, h = int(w), int(h)
    im = Image.new("RGBA", (w, h), rgba("deep"))
    d = ImageDraw.Draw(im)
    step = max(18, int(h * 0.85))
    for colour, size_f in ((c1, 0.48), (c2, 0.30)):
        y, x = h * 0.5, -step
        while x < w + step:
            d.polygon([(x, y), (x + step * size_f, y - h * 0.34), (x + step * size_f * 2, y),
                       (x + step * size_f, y + h * 0.34)], fill=rgba(colour))
            x += step
    d.rectangle((0, 0, w, max(2, h // 12)), fill=rgba(c2, 235))
    d.rectangle((0, h - max(2, h // 12), w, h), fill=rgba(c2, 235))
    return im


def torn_strip(w, h, colour="deep2", seed=2):
    im = paper_texture(int(w), int(h), seed, base=PAL[colour], grain=7, dots=False).convert("RGBA")
    im.putalpha(torn_alpha(int(w), int(h), seed, amp=max(4, int(h) // 8)))
    return im


def rosette(size, colour="accent", petals=8):
    s = int(size)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    for i in range(petals):
        a = 2 * math.pi * i / petals
        px, py = c + math.cos(a) * s * 0.29, c + math.sin(a) * s * 0.29
        d.ellipse((px - s * 0.14, py - s * 0.14, px + s * 0.14, py + s * 0.14), fill=rgba(colour))
    d.ellipse((c - s * 0.11, c - s * 0.11, c + s * 0.11, c + s * 0.11), fill=rgba("gold"))
    return im


# ---------------------------------------------------------------- text
def _bbox(text, f):
    return ImageDraw.Draw(Image.new("RGB", (8, 8))).textbbox((0, 0), text, font=f, direction="rtl", language="ar")


def punch_card(text, size, seed=5, max_w=None, role="display", fg="ink", bg="card", pad=(48, 24)):
    f = font(role, size)
    bb = _bbox(text, f)
    while max_w and bb[2] - bb[0] + 2 * pad[0] > max_w and size > 14:
        size = int(size * 0.92)
        f = font(role, size)
        bb = _bbox(text, f)
    w, h = bb[2] - bb[0] + pad[0] * 2, bb[3] - bb[1] + pad[1] * 2
    card = Image.new("RGBA", (w, h), rgba(bg))
    ar(ImageDraw.Draw(card), (pad[0] - bb[0], pad[1] - bb[1]), text, f, rgba(fg), anchor=None)
    a = torn_alpha(w, h, seed, amp=7)
    card.putalpha(a)
    out = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0)
    sh.paste(a, (8, 8))
    shp = Image.new("RGBA", out.size, rgba("ink"))
    shp.putalpha(sh.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.5)))
    out.alpha_composite(shp, (3, 6))
    out.alpha_composite(card, (8, 8))
    return out


def headline(text, size, max_w=None, fill="card", role="display"):
    f = font(role, size)
    bb = _bbox(text, f)
    while max_w and bb[2] - bb[0] > max_w and size > 14:
        size = int(size * 0.92)
        f = font(role, size)
        bb = _bbox(text, f)
    im = Image.new("RGBA", (bb[2] - bb[0] + 24, bb[3] - bb[1] + 24), (0, 0, 0, 0))
    ar(ImageDraw.Draw(im), (12 - bb[0], 12 - bb[1]), text, f, rgba(fill), anchor=None,
       stroke_width=2, stroke_fill=rgba("ink", 140))
    return shadowed(im)


# ---------------------------------------------------------------- composition
def blend(canvas, layer, x, y):
    """Alpha-composite layer at (x, y), clipping anything outside."""
    x, y = int(round(x)), int(round(y))
    cx0, cy0 = max(0, x), max(0, y)
    cx1, cy1 = min(canvas.width, x + layer.width), min(canvas.height, y + layer.height)
    if cx1 <= cx0 or cy1 <= cy0:
        return canvas
    piece = layer.crop((cx0 - x, cy0 - y, cx1 - x, cy1 - y))
    canvas.alpha_composite(piece.convert("RGBA"), (cx0, cy0))
    return canvas


def shadowed(layer, dx=5, dy=7, alpha=110, blur=8):
    out = Image.new("RGBA", (layer.width + 40, layer.height + 40), (0, 0, 0, 0))
    m = Image.new("L", out.size, 0)
    m.paste(layer.split()[3], (20, 20))
    sh = Image.new("RGBA", out.size, rgba("ink"))
    sh.putalpha(m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha / 255)))
    out.alpha_composite(sh, (dx, dy))
    out.alpha_composite(layer, (20, 20))
    return out


def scrap(w, h, seed, base=None, amp=5):
    im = paper_texture(w, h, seed, base=base or PAL["card"], grain=7, dots=False).convert("RGBA")
    im.putalpha(torn_alpha(w, h, seed, amp=amp, blur=1.0))
    return im


def tape(w, h, seed):
    im = Image.new("RGBA", (w, h), PAL["paper"] + (150,))
    im.putalpha(torn_alpha(w, h, seed, amp=3, blur=0.8).point(lambda v: int(v * 0.62)))
    return im


def _free(rnd, w, h, fx0=0.16, fx1=0.84, fy0=0.03, fy1=0.36):
    """A random spot outside the headline band."""
    for _ in range(24):
        x, y = w * rnd.uniform(0.04, 0.96), h * rnd.uniform(0.05, 0.95)
        if not (fx0 * w < x < fx1 * w and fy0 * h < y < fy1 * h):
            return x, y
    return w * rnd.uniform(0.04, 0.96), h * rnd.uniform(0.62, 0.95)


def confetti(w, h, idx):
    """Scattered scraps, tape, dots, a red accent and a hairline rule."""
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rnd = random.Random(idx * 13 + 5)

    def mid(layer, x, y):
        blend(c, layer, x - layer.width / 2, y - layer.height / 2)

    def turn(layer, a):
        return layer.rotate(rnd.uniform(-a, a), expand=True, resample=Image.BICUBIC)

    for i in range(3):
        sp = turn(scrap(int(w * rnd.uniform(0.10, 0.17)), int(h * rnd.uniform(0.05, 0.09)), 200 + idx * 10 + i,
                        base=PAL["card"] if i % 2 == 0 else PAL["paper"]), 14)
        x, y = _free(rnd, w, h)
        mid(shadowed(sp, dx=3, dy=4, alpha=80, blur=5), x, min(y, h * 0.83))
    for i in range(2):
        tp = turn(tape(int(w * rnd.uniform(0.09, 0.14)), int(h * 0.030), 300 + idx * 7 + i), 22)
        x, y = _free(rnd, w, h)
        mid(tp, x, min(y, h * 0.83))
    for _ in range(4):
        d = int(h * rnd.uniform(0.012, 0.026))
        dot = Image.new("RGBA", (d * 2, d * 2), (0, 0, 0, 0))
        ImageDraw.Draw(dot).ellipse((0, 0, d * 2 - 1, d * 2 - 1), fill=rgba("gold", 235))
        mid(dot, *_free(rnd, w, h))
    red = turn(scrap(int(w * 0.055), int(h * 0.035), 400 + idx, base=PAL["accent"]), 18)
    mid(red, *_free(rnd, w, h))
    rule = Image.new("RGBA", (int(w * 0.55), int(h * 0.05)), (0, 0, 0, 0))
    d = ImageDraw.Draw(rule)
    y0 = rule.height // 2
    d.line((0, y0, rule.width, y0), fill=rgba("card", 170), width=2)
    for i in range(9):
        x = int(rule.width * i / 8.0)
        d.line((x, y0 - 7, x, y0 + 7), fill=rgba("card", 150), width=2)
    mid(turn(rule, 3), *_free(rnd, w, h, 0.30, 0.70, 0.03, 0.40))
    return c


def sky_glow(w, h, cx=0.5, cy=0.19, r=0.55, alpha=150):
    n = 72
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.sqrt(((xx + .5) / n - cx) ** 2 + (((yy + .5) / n - cy) * 1.12) ** 2) / r
    a = (alpha * np.clip(1 - d, 0, None) ** 1.5).astype(np.uint8)
    lay = Image.new("RGBA", (w, h), PAL["sun_glow"] + (0,))
    lay.putalpha(Image.fromarray(a).resize((w, h), Image.BICUBIC))
    return lay


def dune(w, h, seed, y=0.74, amp=0.065, alpha=215):
    rnd = random.Random(seed)
    ph, ph2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
    pts = [(0, h)]
    for i in range(41):
        fx = i / 40.0
        fy = y + amp * 0.6 * math.sin(fx * 6.28 + ph) + amp * 0.4 * math.sin(fx * 12.56 + ph2)
        pts.append((w * fx, h * fy))
    pts.append((w, h))
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(lay).polygon(pts, fill=rgba("ink", alpha))
    return lay


def palm(size, seed=0):
    s = float(size)
    rnd = random.Random(seed)
    lay = Image.new("RGBA", (int(s * 0.95), int(s * 1.30)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    bx, by = lay.width * 0.52, lay.height - 2
    tx, ty = bx + s * 0.05, lay.height * 0.40
    d.line((bx, by, tx, ty), fill=rgba("ink"), width=max(3, int(s * 0.042)))
    for i in range(7):
        a = math.radians(196 + i * 24)
        ln = s * rnd.uniform(0.34, 0.46)
        d.line((tx, ty, tx + math.cos(a) * ln, ty + math.sin(a) * ln * 0.78), fill=rgba("ink"),
               width=max(2, int(s * 0.026)))
    return lay


def backdrop(w, h, idx, photo=None):
    """Paper-grain ground, faded photograph, glow, foot shade, dune and palms."""
    c = deep_texture(w, h, 10 + idx % 5).convert("RGBA")
    if photo is not None:
        im = ImageOps.fit(photo.convert("RGB"), (w, h), Image.LANCZOS)
        g = ImageEnhance.Contrast(ImageOps.grayscale(im)).enhance(0.95)
        im = ImageOps.colorize(g, black=PAL["deep"], white=PAL["paper2"]).convert("RGBA")
        im.putalpha(104)
        blend(c, im, 0, 0)
    blend(c, sky_glow(w, h), 0, 0)
    f = np.linspace(0, 1, 96)
    grad = (150 * np.clip((f - 0.5) / 0.5, 0, None) ** 1.2).astype(np.uint8).reshape(96, 1)
    foot = Image.new("RGBA", (w, h), PAL["deep"] + (0,))
    foot.putalpha(Image.fromarray(grad).resize((w, h), Image.BICUBIC))
    blend(c, foot, 0, 0)
    blend(c, dune(w, h, 500 + idx), 0, 0)
    spots = ((0.08, 0.90, 0.20), (0.93, 0.93, 0.15)) if idx % 2 == 0 else ((0.90, 0.88, 0.16),)
    for i, (x, y, s) in enumerate(spots):
        p = palm(h * s, 600 + idx + 20 * i)
        blend(c, p, w * x - p.width / 2, h * y - p.height)
    return c


# ---------------------------------------------------------------- layer motion
ENTER = 0.18


def animate(layer, age):
    """Entrance: fade in while settling from 106 % to 100 % with a small rise."""
    if age >= ENTER:
        return layer, 0
    k = max(0.0, age / ENTER)
    e = 1 - (1 - k) ** 3
    s = 1.06 - 0.06 * e
    im = layer.resize((max(1, int(layer.width * s)), max(1, int(layer.height * s))), Image.BILINEAR)
    im.putalpha(im.split()[3].point(lambda v: int(v * min(1.0, 0.25 + e))))
    return im, int((1 - e) * 18)

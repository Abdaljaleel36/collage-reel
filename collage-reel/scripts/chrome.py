"""The frame: scenes board, preview window, timeline, channel band."""
import math

import numpy as np
from PIL import Image, ImageDraw

import engine
from engine import ar, font, rgba

W, H = 1080, 1920
HEAD_Y = 152
BOARD = (110, 206, 970, 600)
AFTER_Y = 664
PREV = (20, 690, 1060, 1360)
TL = (120, 1396, 960, 1600)
BRAND_Y = 1698


def ribbon(w, h, colour, angle=28):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h), fill=rgba(colour))
    step = 26
    for y in range(0, h, step):
        for x in range(0, w, step):
            off = (step // 2) if (y // step) % 2 else 0
            d.polygon([(x + off, y + 4), (x + off + step // 2, y + step // 2), (x + off, y + step - 4),
                       (x + off - step // 2, y + step // 2)], outline=rgba("card", 210), width=2)
    a = np.array(im.split()[3])
    for i in range(h):
        cut = int(4 * math.sin(i * 0.7) + 4)
        a[i, :cut] = 0
        a[i, w - cut:] = 0
    im.putalpha(Image.fromarray(a))
    return im.rotate(angle, resample=Image.BICUBIC, expand=True)


def tile_boxes():
    bx0, by0, bx1, by1 = BOARD
    mx, my = 14, 12
    tw, th = (bx1 - bx0 - mx * 5) / 4, (by1 - by0 - my * 4) / 3
    return [(bx0 + mx + c * (tw + mx), by0 + my + r * (th + my), tw, th) for r in range(3) for c in range(4)]


def brand_band(im, brand, labels):
    """Channel name, tagline and the credit line under the timeline."""
    d = ImageDraw.Draw(im)
    if brand.get("name"):
        ar(d, (W / 2, BRAND_Y), brand["name"], font("display", 74), rgba("deep"))
    if brand.get("tagline"):
        ar(d, (W / 2, BRAND_Y + 84), brand["tagline"], font("accent", 46), rgba("deep"))
        for dx in (-330, 330):
            im.alpha_composite(engine.rosette(26, "accent"), (int(W / 2 + dx - 13), int(BRAND_Y + 72)))
    ar(d, (W / 2, BRAND_Y + 146), labels["credit_line"], font("ui", 20), rgba("ink", 230))


def build(tiles_art, board_labels, brand, labels):
    """The static plate: everything that never moves."""
    im = engine.paper_texture(W, H, 1).convert("RGBA")
    d = ImageDraw.Draw(im)
    for x, y, colour, ang in [(60, 40, "accent", -30), (W - 60, 40, "deep3", 30)]:
        rb = ribbon(560, 46, colour, ang)
        engine.blend(im, rb, x - rb.width / 2, y - rb.height / 2)
    ar(d, (W / 2, HEAD_Y), labels["board"], font("display", 54), rgba("deep"))
    for x0, x1 in [(190, 330), (W - 330, W - 190)]:
        d.line((x0, HEAD_Y, x1, HEAD_Y), fill=rgba("deep", 200), width=3)
    for x in (150, W - 150):
        im.alpha_composite(engine.rosette(26, "deep"), (x - 13, HEAD_Y - 13))
    d.rounded_rectangle(BOARD, radius=26, fill=rgba("ink"))
    for i, (x, y, tw, th) in enumerate(tile_boxes()):
        size = (int(tw), int(th))
        mask = Image.new("L", size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=8, fill=255)
        art = tiles_art[i] if i < len(tiles_art) else None
        if art is None:
            tile = Image.new("RGBA", size, rgba("ink"))
            de = ImageDraw.Draw(tile)
            de.rectangle((0, 0, size[0] - 1, size[1] - 1), outline=rgba("deep2"), width=2)
            for yy in range(4, size[1], 12):
                de.line((0, yy, size[0], yy), fill=rgba("deep", 255), width=1)
            ar(de, (tw / 2, th / 2), labels["empty_tile"], font("ui", 17), rgba("deep3"))
        else:
            tile = art.convert("RGBA").resize(size, Image.LANCZOS)
        im.paste(tile, (int(x), int(y)), mask)
        if i < len(board_labels) and board_labels[i]:
            chip = Image.new("RGBA", (int(tw * 0.66), 30), rgba("card", 235))
            ar(ImageDraw.Draw(chip), (chip.width / 2, 15), board_labels[i], font("ui", 17), rgba("ink"))
            engine.blend(im, chip, x + 4, y + th - 32)
    ar(d, (W / 2, AFTER_Y), labels["after"], font("display", 40), rgba("deep"))
    for dx in (-118, 118):
        cx = W / 2 + dx
        d.polygon([(cx, AFTER_Y - 9), (cx + 9, AFTER_Y), (cx, AFTER_Y + 9), (cx - 9, AFTER_Y)], fill=rgba("accent"))
    d.rounded_rectangle((PREV[0] - 8, PREV[1] - 8, PREV[2] + 8, PREV[3] + 8), radius=30, fill=rgba("ink"))
    d.rounded_rectangle(TL, radius=22, fill=(22, 22, 26, 255))
    brand_band(im, brand, labels)
    for x, y, colour, ang in [(70, H - 150, "deep3", 30), (W - 70, H - 150, "accent", -30)]:
        rb = ribbon(620, 52, colour, ang)
        engine.blend(im, rb, x - rb.width / 2, y - rb.height / 2)
    return im


def timeline(im, t, dur, spans, line_spans, env_voice, env_music, thumbs, labels):
    d = ImageDraw.Draw(im)
    x0, x1 = TL[0] + 16, TL[2] - 140
    tw = x1 - x0
    y = TL[1] + 14
    d.line((x0, y + 12, x1, y + 12), fill=(150, 150, 140, 180), width=1)
    step = 2 if dur <= 22 else (5 if dur <= 40 else 10)
    for s in range(0, int(dur) + 1, step):
        px = x0 + tw * s / dur
        d.line((px, y + 4, px, y + 20), fill=(170, 170, 158, 200), width=1)
        ar(d, (max(px, x0 + 14), y + 2), "%02d:%02d" % (s // 60, s % 60), font("ui", 12), (205, 198, 182, 235), anchor="ms")
    ry = y + 24
    names = labels["tracks"]
    for i, (colour, rh) in enumerate([("gold", 26), ("card2", 34), ("voice", 52), ("music", 35)]):
        d.rounded_rectangle((x0, ry, x1, ry + rh), radius=5, fill=(34, 34, 38, 255))
        if i == 0:
            for s, e in line_spans:
                if s <= t:
                    a, b = x0 + tw * s / dur, x0 + tw * min(e, dur) / dur
                    d.rounded_rectangle((a + 1, ry + 5, max(a + 3, b - 1), ry + rh - 5), radius=3, fill=rgba(colour, 235))
                    if b - a > 24:
                        ar(d, ((a + b) / 2, ry + rh / 2), labels["text_clip"], font("ui", 11), rgba("ink"))
        elif i == 1:
            for k, (s, e) in enumerate(spans):
                if s <= t:
                    a, b = x0 + tw * s / dur, x0 + tw * e / dur
                    th = thumbs[k].resize((max(3, int(b - a - 1)), rh - 8), Image.LANCZOS)
                    im.paste(th, (int(a + 1), int(ry + 4)))
        else:
            env = env_voice if i == 2 else env_music
            bw = tw / len(env)
            for j, v in enumerate(env):
                bx = x0 + j * bw
                hgt = max(2, v * (rh - 12))
                c = engine.PAL[colour]
                if j / len(env) > t / dur:
                    c = tuple(int(cc * 0.45 + 18) for cc in c)
                d.rectangle((bx, ry + rh / 2 - hgt / 2, bx + bw * 0.62, ry + rh / 2 + hgt / 2), fill=c + (255,))
        lx = TL[2] - 14
        f = font("ui", 18)
        ar(d, (lx, ry + rh / 2), names[i], f, rgba("card"), anchor="rm")
        lw = d.textlength(names[i], font=f, direction="rtl", language="ar")
        d.rectangle((lx - lw - 14, ry + 8, lx - lw - 9, ry + rh - 8), fill=rgba(colour))
        ry += rh + 5
    px = x0 + tw * min(1.0, t / dur)
    d.line((px, TL[1] + 20, px, ry - 5), fill=rgba("gold"), width=3)
    d.polygon([(px - 7, TL[1] + 12), (px + 7, TL[1] + 12), (px, TL[1] + 24)], fill=rgba("gold"))


def active_tile(im, idx):
    x, y, tw, th = tile_boxes()[idx % 12]
    ImageDraw.Draw(im).rounded_rectangle((x - 3, y - 3, x + tw + 3, y + th + 3), radius=10,
                                         outline=rgba("gold"), width=4)

"""Turns the JSON scene plan into engine layers."""
import os

from PIL import Image

import common
import engine

CANVAS = (1206, 777)  # preview window 1040 x 670, drawn 16 % larger for the drift


class Assets:
    """Prepared pictures from work/assets (written by prep.py)."""

    def __init__(self, p, reel, missing_ok=False):
        self.p, self.reel, self.missing_ok, self._c = p, reel, missing_ok, {}

    def spec(self, aid):
        if aid not in self.reel.get("assets", {}):
            common.fail("scene uses unknown asset " + repr(aid))
        return self.reel["assets"][aid]

    def image(self, aid):
        if aid not in self._c:
            self.spec(aid)
            f = os.path.join(self.p, "work", "assets", aid + ".png")
            if os.path.exists(f):
                self._c[aid] = Image.open(f).convert("RGBA")
            elif self.missing_ok:
                self._c[aid] = Image.new("RGBA", (800, 600), engine.rgba("paper2"))
            else:
                common.fail("asset %s is not prepared (run prep.py)" % aid)
        return self._c[aid]

    def clip_frame(self, aid, t):
        d = os.path.join(self.p, "work", "clips", aid)
        names = sorted(os.listdir(d)) if os.path.isdir(d) else []
        if not names:
            return self.image(aid)
        return Image.open(os.path.join(d, names[min(len(names) - 1, int(t * common.FPS))])).convert("RGBA")


def _placed(im, cx, cy, anchor="mm"):
    y = cy - (im.height if anchor == "mb" else im.height / 2)
    return im, int(round(cx - im.width / 2)), int(round(y))


def make(layer, assets, idx, size=CANVAS):
    """One plan layer -> (RGBA image, left, top). Positions are fractions of the canvas."""
    w, h = size
    t = layer["type"]
    x, y = layer.get("x", 0.5) * w, layer.get("y", 0.5) * h
    lw, lh = layer.get("w", 0.4) * w, layer.get("h", 0.3) * h
    seed = layer.get("seed", idx * 7 + 3)
    anchor = "mm"
    if t == "backdrop":
        photo = assets.image(layer["asset"]) if layer.get("asset") else None
        return engine.backdrop(w, h, idx, photo), 0, 0
    if t == "confetti":
        return engine.confetti(w, h, idx), 0, 0
    if t == "sun":
        im = engine.sun(h * layer.get("s", 0.3))
    elif t == "cloud":
        im = engine.cloud(lw, lh, seed)
    elif t == "photo":
        src = assets.image(layer["asset"])
        ground = Image.new("RGBA", src.size, engine.rgba("paper2"))
        ground.alpha_composite(src)
        im = engine.photo_card(ground, lw, lh, seed)
    elif t == "cut":
        src = assets.image(layer["asset"])
        s = min(lh / src.height, layer.get("w", 0.9) * w / src.width)
        im = engine.shadowed(src.resize((max(1, int(src.width * s)), max(1, int(src.height * s))), Image.LANCZOS),
                             dx=8, dy=12, alpha=140, blur=10)
    elif t == "strip":
        im, anchor = engine.horizon_strip(assets.image(layer["asset"]), lw, lh, seed), "mb"
    elif t == "headline":
        im = engine.headline(layer["text"], h * layer.get("size", 0.11), max_w=0.9 * w,
                             fill=layer.get("color", "card"), role=layer.get("font", "display"))
    elif t == "card":
        im = engine.punch_card(layer["text"], int(h * layer.get("size", 0.07)), seed=seed, max_w=0.86 * w,
                               role=layer.get("font", "display"))
    elif t == "band":
        im = engine.sadu_band(lw, lh, c1=layer.get("color", "accent"))
    elif t == "paper":
        im = engine.shadowed(engine.scrap(int(lw), int(lh), seed), dx=4, dy=5, blur=6)
    elif t == "rosette":
        im = engine.shadowed(engine.rosette(h * layer.get("s", 0.08), layer.get("color", "accent")), alpha=80)
    elif t == "palm":
        im, anchor = engine.palm(h * layer.get("s", 0.2), seed), "mb"
    else:
        common.fail("unknown layer type " + repr(t))
    if layer.get("rot"):
        im = im.rotate(layer["rot"], resample=Image.BICUBIC, expand=True)
    return _placed(im, x, y, anchor)


class Scene:
    def __init__(self, scene, idx, assets):
        self.scene, self.idx, self.assets = scene, idx, assets
        layers = scene.get("layers", [])
        at = scene.get("at") or [0.0 if i < 2 else 0.25 * (i - 1) for i in range(len(layers))]
        if len(at) != len(layers):
            common.fail("scene %s: %d entrance times for %d layers" % (scene.get("key", idx), len(at), len(layers)))
        self.at = at
        self.items = [make(l, assets, idx) for l in layers]
        # confetti lies under the subjects, as in the Amman renderer
        rank = {"backdrop": 0, "confetti": 1}
        self.order = sorted(range(len(layers)), key=lambda i: rank.get(layers[i]["type"], 2))

    def draw(self, age):
        """The canvas 'age' seconds after the scene starts."""
        base = self.scene.get("base")
        if base:
            f = self.assets.clip_frame(base, age)
            s = max(CANVAS[0] / f.width, CANVAS[1] / f.height)
            f = f.resize((int(f.width * s) + 1, int(f.height * s) + 1), Image.BILINEAR)
            left, top = (f.width - CANVAS[0]) // 2, (f.height - CANVAS[1]) // 2
            c = f.crop((left, top, left + CANVAS[0], top + CANVAS[1]))
        else:
            c = engine.deep_texture(CANVAS[0], CANVAS[1], 10 + self.idx % 5).convert("RGBA")
        for i in self.order:
            (im, x, y), at = self.items[i], self.at[i]
            if age + 1e-6 < at:
                continue
            # things that start with the scene are already in place
            a, rise = engine.animate(im, engine.ENTER if at == 0 else age - at)
            engine.blend(c, a, x - (a.width - im.width) / 2, y - (a.height - im.height) / 2 + rise)
        return c

    def settled(self):
        return self.draw(max(self.at or [0]) + 1.0)

"""Erases marked areas, cuts subjects out, applies the palette's grade and torn rim.

  prep.py PROJECT [asset ids...]      then open work/assets.jpg

Asset: {"image": id, "crop": [x0,y0,x1,y1], "method": "full|rect|poly|sky|dark|clip",
        "rect": [...], "points": [[x,y]...], "start": s, "seconds": s}   (all fractions)
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

import common
import engine


def signature(reel, aid, cands):
    spec = reel["assets"][aid]
    img = spec.get("image")
    data = [spec, reel.get("images", {}).get(img, {}).get("erase"), common.palette(reel),
            cands.get(img, {}).get("sha256")]
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def candidates(p):
    return {c["id"]: c for c in common.read_json(os.path.join(p, "research", "images.json"), default=[])}


def box(b, w, h):
    return int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)


def erase(im, boxes):
    a = np.array(im)
    mask = np.zeros(a.shape[:2], np.uint8)
    for b in boxes:
        x0, y0, x1, y1 = box(b, im.width, im.height)
        mask[y0:y1, x0:x1] = 255
    return Image.fromarray(cv2.inpaint(a, mask, 7, cv2.INPAINT_TELEA))


def largest(mask, keep=0.04):
    """Drop crumbs: keep parts at least 'keep' times the biggest one."""
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask)
    if n <= 1:
        return mask
    big = stats[1:, cv2.CC_STAT_AREA].max()
    good = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= keep * big]
    return (np.isin(lab, good) * 255).astype(np.uint8)


def matte(im, spec):
    a = np.array(im)
    h, w = a.shape[:2]
    method = spec.get("method", "full")
    if method == "poly":
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).polygon([(x * w, y * h) for x, y in spec["points"]], fill=255)
        return np.array(m)
    if method == "rect":
        x0, y0, x1, y1 = box(spec.get("rect", [0.05, 0.03, 0.95, 0.99]), w, h)
        mask = np.zeros((h, w), np.uint8)
        cv2.setRNGSeed(1)
        cv2.grabCut(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), mask, (x0, y0, x1 - x0, y1 - y0),
                    np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
        return largest((((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)) * 255).astype(np.uint8))
    if method == "sky":
        hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
        hue, sat, val = hsv[..., 0].astype(int), hsv[..., 1], hsv[..., 2]
        blue = (hue > 90) & (hue < 135) & (sat > 40) & (val > 90)
        cloudy = (sat < spec.get("cloud_sat", 45)) & (val > spec.get("cloud_val", 205))
        sky = ((blue | cloudy) * 255).astype(np.uint8)
        n, lab = cv2.connectedComponents(sky)
        top = set(lab[0][lab[0] > 0])
        sky = np.isin(lab, list(top)) | blue      # sky seen between columns too
        return largest(((~sky) * 255).astype(np.uint8))
    if method == "dark":
        g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
        m = ((g > spec.get("level", 45)) * 255).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        cont, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        out = np.zeros_like(m)
        if cont:
            cv2.drawContours(out, [max(cont, key=cv2.contourArea)], -1, 255, -1)
        return out
    common.fail("unknown cut method " + method)


def grade(im):
    return engine.duotone(im)


def prepare(p, reel, aid, cands):
    spec = reel["assets"][aid]
    img = spec.get("image")
    c = cands.get(img)
    if not c:
        common.fail("asset %s: picture %s has not been fetched (find_images.py)" % (aid, img))
    if c.get("verdict") != "keep":
        common.fail("asset %s: picture %s has no keep verdict; look at it, then review.py" % (aid, img))
    src = os.path.join(p, c["file"])
    out = common.path(p, "work", "assets", aid + ".png")
    if spec.get("method") == "clip":
        d = os.path.join(p, "work", "clips", aid)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(spec.get("start", 0)), "-i", src,
                            "-t", str(spec.get("seconds", 4)), "-vf", "fps=%d,scale=1206:-2" % common.FPS,
                            "-q:v", "3", os.path.join(d, "%04d.jpg")])
        frames = sorted(os.listdir(d))
        if r.returncode or not frames:
            common.fail("cannot read clip " + src)
        Image.open(os.path.join(d, frames[len(frames) // 2])).convert("RGBA").save(out)
        return
    Image.MAX_IMAGE_PIXELS = 250000000
    im = Image.open(src).convert("RGB")
    im.thumbnail((2000, 2000), Image.LANCZOS)
    holes = reel.get("images", {}).get(img, {}).get("erase")
    if holes:
        im = erase(im, holes)
    if spec.get("crop"):
        im = im.crop(box(spec["crop"], im.width, im.height))
    if spec.get("method", "full") == "full":
        grade(im).convert("RGBA").save(out)
        return
    im.thumbnail((900, 900), Image.LANCZOS)
    m = matte(im, spec)
    m = cv2.GaussianBlur(m, (0, 0), 0.8)
    cut = grade(im).convert("RGBA")
    cut.putalpha(Image.fromarray(m))
    bb = Image.fromarray((m > 20).astype(np.uint8) * 255).getbbox()
    if not bb:
        common.fail("asset %s: the cut came out empty" % aid)
    engine.rimmed_cutout(cut.crop(bb)).save(out)


def contact(p, ids):
    im = Image.new("RGB", (4 * 320, max(1, (len(ids) + 3) // 4) * 270), (90, 40, 110))
    d = ImageDraw.Draw(im)
    for i, aid in enumerate(ids):
        x, y = (i % 4) * 320, (i // 4) * 270
        f = os.path.join(p, "work", "assets", aid + ".png")
        if os.path.exists(f):
            t = Image.open(f).convert("RGBA")
            t.thumbnail((310, 240))
            im.paste(t, (x + 5, y + 5), t)
        d.text((x + 8, y + 252), aid, fill="white")
    im.save(common.path(p, "work", "assets.jpg"), quality=88)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    p = common.project(sys.argv[1])
    reel = common.load(p)
    engine.setup(common.palette(reel), common.theme(p))
    cands = candidates(p)
    ids = sys.argv[2:] or list(reel.get("assets", {}))
    state_f = common.path(p, "work", "assets", "state.json")
    state = common.read_json(state_f, default={})
    for aid in ids:
        if aid not in reel.get("assets", {}):
            common.fail("no asset " + aid)
        sig = signature(reel, aid, cands)
        if state.get(aid) != sig or not os.path.exists(os.path.join(p, "work", "assets", aid + ".png")):
            prepare(p, reel, aid, cands)
            state[aid] = sig
            common.write_json(state_f, state)
            print("prepared " + aid)
    contact(p, list(reel.get("assets", {})))
    print("open %s/work/assets.jpg and check every cut" % p)


if __name__ == "__main__":
    main()

"""Renders stills, a scene sheet, or the silent video.

  render.py PROJECT sheet
  render.py PROJECT stills 2.0 9.5
  render.py PROJECT video [--from S] [--to S] [--out FILE]
"""
import argparse
import os
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw

import chrome
import common
import engine
import layers
import verify


def envelope(f, dur, bars=190):
    if not os.path.exists(f):
        return [0.0] * bars
    with wave.open(f) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if ch > 1:
        a = a.reshape(-1, ch).mean(1)
    per = dur * sr / bars
    env = []
    for i in range(bars):
        seg = a[int(i * per):int((i + 1) * per)]
        env.append(float(np.sqrt((seg ** 2).mean())) if len(seg) else 0.0)
    m = max(env) or 1.0
    return [v / m for v in env]


def _thumb(a):
    side = min(a.width, a.height)
    return a.crop(((a.width - side * 4 // 3) // 2, 0, (a.width + side * 4 // 3) // 2, side)).convert("RGB")


class Reel:
    def __init__(self, p, missing_ok=False):
        self.p = common.project(p)
        self.reel = common.load(p)
        self.theme = common.theme(self.p)
        engine.setup(common.palette(self.reel), self.theme)
        self.labels = self.theme["labels"]
        self.assets = layers.Assets(self.p, self.reel, missing_ok)
        self.spans = common.scene_spans(self.p, self.reel)
        self.lines = common.timed_lines(self.p, self.reel)
        self.dur = common.duration(self.p, self.reel)
        self.scenes = [layers.Scene(s, i, self.assets) for i, s in enumerate(self.reel["scenes"])]
        self.thumbs = [_thumb(s.settled()) for s in self.scenes]
        self.slots = [s.get("slot", i % 12) % 12 for i, s in enumerate(self.reel["scenes"])]
        tiles = [None] * 12
        for k, slot in enumerate(self.slots):
            if tiles[slot] is None:
                tiles[slot] = self.thumbs[k]
        self.plate = chrome.build(tiles, self.reel.get("board", []), self.reel.get("brand", {}), self.labels)
        # the unverified tag is decided by verify.py, never by the scene plan
        flagged = [(ln["at"], ln["at"] + ln["duration"]) for i, ln in enumerate(self.lines)
                   if i in verify.check(self.p, self.reel)["unverified"]]
        self.tagged = {k for k, (s, e) in enumerate(self.spans) if any(a < e and b > s for a, b in flagged)}
        self.env_voice = envelope(os.path.join(self.p, "work", "voice.wav"), self.dur)
        self.env_music = envelope(os.path.join(self.p, "work", "music.wav"), self.dur)
        self.tag = engine.punch_card(self.labels["unverified"], 30, seed=9, role="ui", fg="card", bg="accent",
                                     pad=(22, 12))

    def scene_at(self, t):
        for k, (s, e) in enumerate(self.spans):
            if s <= t < e:
                return k
        return len(self.spans) - 1

    def frame(self, t):
        k = self.scene_at(t)
        s, e = self.spans[k]
        art = self.scenes[k].draw(t - s)
        prog = (t - s) / max(1e-6, e - s)
        zw, zh = chrome.PREV[2] - chrome.PREV[0], chrome.PREV[3] - chrome.PREV[1]
        cw, ch = art.width / 1.04, art.height / 1.04
        left = (art.width - cw) / 2 - (prog - 0.5) * 22
        top = (art.height - ch) / 2 + (prog - 0.5) * 10
        pv = art.resize((zw, zh), Image.BICUBIC, box=(left, top, left + cw, top + ch))
        if k in self.tagged:
            engine.blend(pv, self.tag, zw - self.tag.width - 14, 14)
        out = self.plate.copy()
        mask = Image.new("L", (zw, zh), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, zw - 1, zh - 1), radius=24, fill=255)
        out.paste(pv, (chrome.PREV[0], chrome.PREV[1]), mask)
        chrome.active_tile(out, self.slots[k])
        chrome.timeline(out, t, self.dur, self.spans, [(l["at"], l["at"] + l["duration"]) for l in self.lines],
                        self.env_voice, self.env_music, self.thumbs, self.labels)
        return out.convert("RGB")


def sheet(r):
    cols = 5
    cw, ch = 360, 232
    rows = (len(r.scenes) + cols - 1) // cols
    im = Image.new("RGB", (cols * cw, rows * (ch + 26)), (30, 30, 30))
    d = ImageDraw.Draw(im)
    for k, s in enumerate(r.scenes):
        x, y = (k % cols) * cw, (k // cols) * (ch + 26)
        im.paste(s.settled().convert("RGB").resize((cw - 4, ch), Image.LANCZOS), (x + 2, y + 24))
        d.text((x + 6, y + 6), "%d  %s  %.2f s" % (k, r.reel["scenes"][k].get("key", ""), r.spans[k][0]), fill="white")
    f = common.path(r.p, "work", "sheet.jpg")
    im.save(f, quality=88)
    print(f)


def video(r, t0, t1, out):
    f0, f1 = int(t0 * common.FPS), int(min(t1, r.dur) * common.FPS)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (common.W, common.H),
           "-r", str(common.FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
           "-pix_fmt", "yuv420p", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(f0, f1):
        p.stdin.write(r.frame(i / common.FPS).tobytes())
        if i % 300 == 0:
            print("frame %d of %d" % (i, f1), flush=True)
    p.stdin.close()
    if p.wait():
        common.fail("ffmpeg failed")
    print(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("what", choices=["sheet", "stills", "video"])
    ap.add_argument("times", nargs="*", type=float)
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float, default=1e9)
    ap.add_argument("--out")
    a = ap.parse_args()
    r = Reel(a.project)
    if a.what == "sheet":
        sheet(r)
    elif a.what == "stills":
        for t in a.times or [1.0]:
            f = common.path(r.p, "work", "stills", "t%06.2f.png" % t)
            r.frame(t).save(f)
            print(f)
    else:
        video(r, a.t0, a.t1, a.out or common.path(r.p, "work", "silent.mp4"))


if __name__ == "__main__":
    main()

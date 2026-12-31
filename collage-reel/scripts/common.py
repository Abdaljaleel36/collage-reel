"""Loads reel.json, fills timings, resolves fonts and paths."""
import json
import os
import re
import subprocess
import sys
import unicodedata

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES = os.path.join(SKILL, "templates")
FPS = 30
W, H = 1080, 1920


def fail(msg):
    sys.exit("ERROR: " + msg)


def read_json(path, default=None):
    if not os.path.exists(path):
        if default is not None:
            return default
        fail("missing file: " + path)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def project(p):
    p = os.path.abspath(p)
    if not os.path.exists(os.path.join(p, "reel.json")):
        fail("%s has no reel.json (run new_project.py first)" % p)
    return p


def load(p):
    return read_json(os.path.join(project(p), "reel.json"))


def save(p, reel):
    write_json(os.path.join(p, "reel.json"), reel)


def path(p, *parts):
    out = os.path.join(p, *parts)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    return out


def font_dir():
    return os.environ.get("COLLAGE_REEL_FONTS") or os.path.join(
        os.path.expanduser("~"), ".cache", "collage-reel", "fonts")


def theme(p=None):
    t = read_json(os.path.join(TEMPLATES, "theme.json"))
    if p and os.path.exists(os.path.join(p, "theme.json")):
        for k, v in read_json(os.path.join(p, "theme.json")).items():
            t.setdefault(k, {}).update(v)
    return t


def palette(reel):
    """A palette name, or {"from": a, "to": b, "mix": 0..1}."""
    all_p = read_json(os.path.join(TEMPLATES, "palettes.json"))
    spec = reel.get("palette") or "classic"
    if isinstance(spec, str):
        spec = {"from": spec, "to": spec, "mix": 0}
    for k in ("from", "to"):
        if spec.get(k) not in all_p:
            fail("unknown palette %r; choose from %s" % (spec.get(k), ", ".join(all_p)))
    a, b, m = all_p[spec["from"]], all_p[spec["to"]], min(1.0, max(0.0, float(spec.get("mix", 0))))
    return {k: tuple(int(round(a[k][i] * (1 - m) + b[k][i] * m)) for i in range(3)) for k in a}


_MARKS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def norm(s):
    """Compare text without vowel marks, tatweel, punctuation or digit style."""
    s = unicodedata.normalize("NFKC", s or "").translate(_DIGITS)
    s = _MARKS.sub("", s)
    s = re.sub(r"[^\w\s]", " ", s)
    return " ".join(s.split())


def media_seconds(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", f], capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        fail("cannot read the duration of " + f)


def timed_lines(p, reel):
    """Every line with 'at' and 'duration' filled in (reel.json is not changed)."""
    out, t = [], 0.6
    for ln in reel.get("lines", []):
        ln = dict(ln)
        if "duration" not in ln:
            if ln.get("voice"):
                ln["duration"] = media_seconds(os.path.join(p, ln["voice"]))
            else:
                ln["duration"] = float(ln.get("seconds") or max(2.4, len(ln.get("text", "")) * 0.075))
        ln.setdefault("at", round(t, 3))
        t = ln["at"] + ln["duration"] + 0.45
        out.append(ln)
    return out


def duration(p, reel):
    if reel.get("duration"):
        return float(reel["duration"])
    ends = [ln["at"] + ln["duration"] for ln in timed_lines(p, reel)]
    ends += [s["t0"] + 2.2 for s in reel.get("scenes", [])]
    return round(max(ends) + 0.8, 3) if ends else 0.0


def scene_spans(p, reel):
    sc = reel.get("scenes", [])
    if not sc:
        fail("reel.json has no scenes (run plan.py --write)")
    d = duration(p, reel)
    return [(s["t0"], sc[i + 1]["t0"] if i + 1 < len(sc) else d) for i, s in enumerate(sc)]


def shown_assets(reel):
    """Asset ids that actually appear on screen."""
    ids = []
    for s in reel.get("scenes", []):
        for a in [s.get("base")] + [l.get("asset") for l in s.get("layers", [])]:
            if a and a not in ids:
                ids.append(a)
    return ids

"""Writes the per-run CREDITS file for what is actually shown."""
import datetime
import os
import sys

import common


def used_images(reel):
    out = []
    for aid in common.shown_assets(reel):
        img = reel.get("assets", {}).get(aid, {}).get("image")
        if img and img not in out:
            out.append(img)
    return out


def write(p):
    reel = common.load(p)
    now = datetime.datetime.now()
    out = ["CREDITS - %s - %s" % (reel.get("topic") or "untitled", now.strftime("%Y-%m-%d %H:%M")), ""]
    short = []
    for iid in used_images(reel):
        s = reel.get("images", {}).get(iid, {})
        if not all(s.get(k) for k in ("author", "license", "source")):
            common.fail("picture %s has no author, licence or source" % iid)
        out += ["%s: %s - %s" % (iid, s["author"], s["license"]), "    " + s["source"]]
        item = "%s (%s)" % (s["author"], s["license"])
        if item not in short:
            short.append(item)
    music = reel.get("music", {})
    if music.get("file"):
        out += ["", "Music: %s - %s" % (music.get("author"), music.get("license"))]
    else:
        out += ["", "Music: synthesised by score.py"]
    voice = reel.get("voice") or {}
    if voice.get("name"):
        who = voice["name"] + (" (%s)" % voice["provider"] if voice.get("provider") else "")
        if voice.get("id"):
            who += " " + voice["id"]
        out += ["", "Voice: " + who]
    out += ["", "Pictures were cropped, cut out, recoloured and composed.", "", "Caption block:",
            "الصور: " + "؛ ".join(short)]
    if any("BY-SA" in s.upper() for s in short):
        out.append("ShareAlike: adapted pictures stay under their CC BY-SA licence.")
    text = "\n".join(out) + "\n"
    for f in (common.path(p, "out", "CREDITS.txt"),
              common.path(p, "out", "credits", now.strftime("%Y%m%d-%H%M%S") + ".txt")):
        with open(f, "w", encoding="utf-8") as h:
            h.write(text)
    return os.path.join(p, "out", "CREDITS.txt")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: credits.py PROJECT")
    print(write(common.project(sys.argv[1])))

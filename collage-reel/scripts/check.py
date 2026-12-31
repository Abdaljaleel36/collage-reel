"""Checks the plan, credits fields, accuracy errors, palette freshness, voice overlap.

  check.py PROJECT [--plan-only]     (--plan-only: before pictures are prepared)
"""
import argparse
import os

import common
import prep
import verify


def run(p, plan_only=False):
    reel = common.load(p)
    errors, warnings = [], []
    scenes = reel.get("scenes", [])
    spans = common.scene_spans(p, reel)
    if scenes[0]["t0"] != 0:
        errors.append("the first scene must start at 0")
    assets = reel.get("assets", {})
    for i, (sc, (s, e)) in enumerate(zip(scenes, spans)):
        key = sc.get("key", i)
        if e <= s:
            errors.append("scene %s: start times must increase" % key)
            continue
        if sc.get("at") and len(sc["at"]) != len(sc.get("layers", [])):
            errors.append("scene %s: %d entrance times for %d layers" % (key, len(sc["at"]), len(sc.get("layers", []))))
        if sc.get("at") and max(sc["at"]) >= e - s:
            warnings.append("scene %s: something enters after the scene has ended" % key)
        if not 1.3 <= e - s <= 4.3:
            warnings.append("scene %s lasts %.2f s" % (key, e - s))
        for a in [sc.get("base")] + [l.get("asset") for l in sc.get("layers", [])]:
            if a and a not in assets:
                errors.append("scene %s: unknown asset %s" % (key, a))
    for aid, spec in assets.items():
        img = reel.get("images", {}).get(spec.get("image"), {})
        if not all(img.get(k) for k in ("author", "license", "source")):
            errors.append("asset %s: picture %s lacks author, licence or source" % (aid, spec.get("image")))
    music = reel.get("music", {})
    if music.get("file") and not (music.get("author") and music.get("license")):
        errors.append("music.file needs music.author and music.license")
    result = verify.check(p, reel)
    errors += result["errors"]
    for i, why in result["unverified"].items():
        warnings.append("UNVERIFIED line %d: %s (its scenes are tagged)" % (i + 1, why))
    lines = common.timed_lines(p, reel)
    for i in range(1, len(lines)):
        if lines[i]["at"] < lines[i - 1]["at"] + lines[i - 1]["duration"] - 0.01:
            errors.append("voice lines %d and %d overlap" % (i, i + 1))
    if not plan_only:
        cands = prep.candidates(p)
        state = common.read_json(os.path.join(p, "work", "assets", "state.json"), default={})
        for aid in common.shown_assets(reel):
            if aid not in assets:
                continue
            c = cands.get(assets[aid].get("image"), {})
            if c.get("verdict") != "keep":
                errors.append("asset %s: its picture has no keep verdict" % aid)
            elif state.get(aid) != prep.signature(reel, aid, cands):
                errors.append("asset %s is stale (palette or settings changed): run prep.py" % aid)
    return errors, warnings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--plan-only", action="store_true")
    a = ap.parse_args()
    p = common.project(a.project)
    errors, warnings = run(p, a.plan_only)
    for w in warnings:
        print("warning: " + w)
    for e in errors:
        print("ERROR: " + e)
    reel = common.load(p)
    print("%d scenes, %d assets, %.2f s: %d errors, %d warnings"
          % (len(reel["scenes"]), len(reel.get("assets", {})), common.duration(p, reel), len(errors), len(warnings)))
    raise SystemExit(1 if errors else 0)


if __name__ == "__main__":
    main()

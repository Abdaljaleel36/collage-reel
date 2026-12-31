"""Drafts a scene plan from the lines, pauses and assets.

  plan.py PROJECT [--write]

A first draft only: it rotates the assets without knowing what they show.
"""
import argparse

import common


def draft(p, reel):
    lines = common.timed_lines(p, reel)
    assets = reel.get("assets", {})
    fulls = [a for a, s in assets.items() if s.get("method", "full") == "full"]
    cuts = [a for a, s in assets.items() if s.get("method", "full") not in ("full", "clip")]
    if not lines or not fulls:
        common.fail("need lines and at least one 'full' asset")
    total = common.duration(p, reel)
    starts = [0.0] + [round(l["at"] - 0.2, 2) for l in lines[1:]] + [total]
    scenes, n = [], 0
    for li, ln in enumerate(lines):
        a, b = starts[li], starts[li + 1]
        parts = max(1, int(round((b - a) / 2.2)))
        cards = ln.get("cards", [])
        for k in range(parts):
            f1, f2 = fulls[n % len(fulls)], fulls[(n + 1) % len(fulls)]
            layers = [{"type": "backdrop", "asset": f1}, {"type": "sun", "x": 0.82 if n % 2 else 0.18, "y": 0.26},
                      {"type": "photo", "asset": f1, "x": 0.47, "y": 0.5, "w": 0.56, "h": 0.52, "rot": 2 if n % 2 else -3}]
            if cuts:
                layers.append({"type": "cut", "asset": cuts[n % len(cuts)], "x": 0.78, "y": 0.6, "h": 0.55, "w": 0.34})
            else:
                layers.append({"type": "photo", "asset": f2, "x": 0.79, "y": 0.64, "w": 0.28, "h": 0.28, "rot": 6})
            if k < len(cards):
                layers.append({"type": "card", "text": cards[k], "x": 0.5, "y": 0.17})
            layers += [{"type": "confetti"},
                       {"type": "band", "x": 0.5, "y": 0.92, "w": 0.92, "h": 0.065}]
            at = [0.0, 0.0] + [round(0.3 * (i + 1), 2) for i in range(len(layers) - 2)]
            scenes.append({"t0": round(a + (b - a) * k / parts, 2), "key": "s%02d" % n, "slot": min(11, li),
                           "at": at, "layers": layers})
            n += 1
    return scenes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    p = common.project(a.project)
    reel = common.load(p)
    scenes = draft(p, reel)
    for s in scenes:
        print("%6.2f  %s  %d layers" % (s["t0"], s["key"], len(s["layers"])))
    if a.write:
        if reel.get("scenes"):
            common.write_json(common.path(p, "work", "scenes.previous.json"), reel["scenes"])
        reel["scenes"] = scenes
        common.save(p, reel)
        print("written to reel.json")


if __name__ == "__main__":
    main()

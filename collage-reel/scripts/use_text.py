"""Puts the text into reel.json (copied verse, or a sourced script) with its record.

  use_text.py PROJECT PAGEID LINES                 e.g. 94-95,100-101
  use_text.py PROJECT --script script.json
  use_text.py PROJECT --own file.txt --by "Name" --mode narration
"""
import argparse
import os

import common


def numbers(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("pageid", nargs="?")
    ap.add_argument("lines", nargs="?")
    ap.add_argument("--script")
    ap.add_argument("--own")
    ap.add_argument("--by")
    ap.add_argument("--mode", default="narration", choices=["narration", "info", "poem"])
    ap.add_argument("--rights", help="permission the user states, for a work not in the public domain")
    a = ap.parse_args()
    p = common.project(a.project)
    reel = common.load(p)
    if a.script:
        data = common.read_json(a.script)
        if not data.get("lines"):
            common.fail("the script has no lines")
        reel["mode"], reel["lines"] = data.get("mode", "narration"), data["lines"]
        reel.pop("text_record", None)
    elif a.own:
        if not a.by:
            common.fail("--own needs --by")
        with open(a.own, encoding="utf-8") as h:
            text = [l.strip() for l in h if l.strip()]
        reel["mode"] = a.mode
        reel["lines"] = [{"text": l, "unverified": "text supplied by %s; no source saved" % a.by} for l in text]
        reel["text_record"] = {"kind": "own", "by": a.by}
    elif a.pageid and a.lines:
        f = os.path.join(p, "research", "texts", "%s.json" % int(a.pageid))
        rec = common.read_json(f)
        if not rec["public_domain"] and not a.rights:
            common.fail("%s: %s. Use --rights only with permission the user states." % (rec["title"], rec["rights"]))
        chosen = numbers(a.lines)
        if not chosen or min(chosen) < 1 or max(chosen) > len(rec["lines"]):
            common.fail("lines must be between 1 and %d" % len(rec["lines"]))
        reel["mode"] = "poem"
        reel["lines"] = [{"text": rec["lines"][n - 1], "verse": {"pageid": rec["pageid"], "n": n}} for n in chosen]
        reel["text_record"] = {"kind": "poem", "title": rec["title"], "author": rec["author"], "url": rec["url"],
                               "rights": a.rights or rec["rights"], "lines": a.lines,
                               "skipped": chosen != list(range(chosen[0], chosen[-1] + 1))}
    else:
        common.fail("give PAGEID LINES, --script or --own")
    common.save(p, reel)
    print("%d lines written to reel.json" % len(reel["lines"]))


if __name__ == "__main__":
    main()

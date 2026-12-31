"""Writes the per-run SOURCES file."""
import datetime
import os
import sys

import common
import verify


def write(p):
    reel = common.load(p)
    result = verify.check(p, reel)
    idx = {s["id"]: s for s in common.read_json(os.path.join(p, "research", "sources", "index.json"), default=[])}
    now = datetime.datetime.now()
    out = ["SOURCES - %s - %s" % (reel.get("topic") or "untitled", now.strftime("%Y-%m-%d %H:%M")),
           "Kind of text: %s" % reel.get("mode", ""), ""]
    rec = reel.get("text_record")
    if rec and rec["kind"] == "poem":
        out += ["Poem: %s - %s" % (rec["title"], rec["author"]), "Address: " + rec["url"], "Rights: " + rec["rights"],
                "Lines used: %s%s" % (rec["lines"], " (lines are skipped)" if rec["skipped"] else ""), ""]
    elif rec and rec["kind"] == "own":
        out += ["Text supplied by: " + rec["by"], ""]
    for i, ln in enumerate(reel.get("lines", [])):
        out.append("%d. %s" % (i + 1, ln.get("text") or "(no narration text; on screen: %s)"
                               % "، ".join(ln.get("cards", []))))
        if i in result["unverified"]:
            out.append("   UNVERIFIED: " + result["unverified"][i])
        for s in ln.get("sources", []):
            src = idx.get(s["id"], {})
            out.append("   [%s] %s %s (read %s)" % (s["id"], src.get("name", "?"), src.get("url", ""), src.get("read", "?")))
            out.append("        «%s»" % s.get("quote", ""))
        if ln.get("no_claim"):
            out.append("   (marked: no factual claim)")
    if result["errors"]:
        out += ["", "ERRORS"] + result["errors"]
    text = "\n".join(out) + "\n"
    for f in (common.path(p, "out", "SOURCES.txt"),
              common.path(p, "out", "sources", now.strftime("%Y%m%d-%H%M%S") + ".txt")):
        with open(f, "w", encoding="utf-8") as h:
            h.write(text)
    return os.path.join(p, "out", "SOURCES.txt")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: sources.py PROJECT")
    print(write(common.project(sys.argv[1])))

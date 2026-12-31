"""Checks quotes, verse, digits and card words; decides what is unverified.

check(project, reel) -> {"errors": [...], "unverified": {line index: reason}}
"""
import os
import re
import sys

import common


def _sources(p):
    idx = common.read_json(os.path.join(p, "research", "sources", "index.json"), default=[])
    out = {}
    for s in idx:
        f = os.path.join(p, "research", "sources", s["id"] + ".txt")
        if os.path.exists(f):
            with open(f, encoding="utf-8") as h:
                out[s["id"]] = common.norm(h.read())
    return out


def card_texts(reel):
    return [(s.get("key", i), l["text"]) for i, s in enumerate(reel.get("scenes", []))
            for l in s.get("layers", []) if l.get("type") in ("card", "headline")]


def check(p, reel):
    errors, unverified = [], {}
    saved = _sources(p)
    topic = common.norm(reel.get("topic", ""))
    for i, ln in enumerate(reel.get("lines", [])):
        where = "line %d" % (i + 1)
        text = ln.get("text", "")
        quotes = []
        for s in ln.get("sources", []):
            q = common.norm(s.get("quote", ""))
            if s.get("id") not in saved:
                errors.append("%s: source %s is not saved" % (where, s.get("id")))
            elif not q or q not in saved[s["id"]]:
                errors.append("%s: the quote is not in source %s" % (where, s["id"]))
            else:
                quotes.append(q)
        if ln.get("verse"):
            v = ln["verse"]
            rec = common.read_json(os.path.join(p, "research", "texts", "%s.json" % int(v["pageid"])), default={})
            lines = rec.get("lines", [])
            if not 0 < v.get("n", 0) <= len(lines) or lines[v["n"] - 1] != text:
                errors.append("%s: the verse differs from the saved copy" % where)
        else:
            for quoted in re.findall("«([^»]*)»", text):
                if not any(common.norm(quoted) in q for q in quotes):
                    errors.append("%s: «%s» is not word for word in a recorded quote" % (where, quoted))
        if ln.get("unverified"):
            unverified[i] = str(ln["unverified"])
        elif not ln.get("verse") and not ln.get("no_claim"):
            if not quotes:
                unverified[i] = "no source recorded"
            else:
                have = set(re.findall(r"\d+", " ".join(quotes)))
                missing = [d for d in re.findall(r"\d+", common.norm(text)) if d not in have]
                if missing:
                    unverified[i] = "digits not found in the quote: " + ", ".join(missing)
    # words on cards must be words the text has. A line whose text is still missing may
    # list its card words; those stay unverified.
    have = " %s " % " ".join([common.norm(l.get("text", "")) for l in reel.get("lines", [])] + [topic])
    for i, ln in enumerate(reel.get("lines", [])):
        if not ln.get("text", "").strip():
            if not ln.get("unverified"):
                errors.append("line %d is empty and not marked unverified" % (i + 1))
            have += " ".join(common.norm(c) for c in ln.get("cards", [])) + " "
    for key, words in card_texts(reel):
        if " %s " % common.norm(words) not in have:
            errors.append("scene %s: card «%s» has words the text does not have" % (key, words))
    return {"errors": errors, "unverified": unverified}


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: verify.py PROJECT")
    p = common.project(sys.argv[1])
    r = check(p, common.load(p))
    for i, why in r["unverified"].items():
        print("UNVERIFIED line %d: %s" % (i + 1, why))
    for e in r["errors"]:
        print("ERROR " + e)
    sys.exit(1 if r["errors"] else 0)


if __name__ == "__main__":
    main()

"""Records keep / reject verdicts; only kept pictures enter the reel.

  review.py PROJECT --keep c010 c013 --reject c029="four visitors below the columns"
"""
import argparse
import os

import common


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--keep", nargs="*", default=[])
    ap.add_argument("--reject", nargs="*", default=[])
    a = ap.parse_args()
    p = common.project(a.project)
    f = os.path.join(p, "research", "images.json")
    cands = common.read_json(f)
    by_id = {c["id"]: c for c in cands}
    reel = common.load(p)
    reject = dict((r.split("=", 1) + ["rejected"])[:2] for r in a.reject)
    for i in a.keep + list(reject):
        if i not in by_id:
            common.fail("no picture " + i)
    for i in a.keep:
        c = by_id[i]
        c["verdict"] = "keep"
        reel.setdefault("images", {}).setdefault(i, {}).update(
            author=c["author"], license=c["license"], source=c["source"])
    for i, why in reject.items():
        by_id[i]["verdict"] = "reject: " + why
    common.write_json(f, cands)
    common.save(p, reel)
    print("kept: " + " ".join(c["id"] for c in cands if c.get("verdict") == "keep"))


if __name__ == "__main__":
    main()

"""Step 3: licensed pictures. Filters them, saves files, sources and a sheet.

  find_images.py PROJECT [--query "..."] [--category "..."] [--openverse]
  find_images.py PROJECT --from-plan      fetch the files reel.json already names
  find_images.py PROJECT --refetch        restore missing files
"""
import argparse
import hashlib
import html
import json
import os
import re

from PIL import Image, ImageDraw

import common
import net

HOST = "commons.wikimedia.org"
# free to reuse and adapt; NC and ND are refused
LICENCES = re.compile(r"^(cc0|cc[ -]by(-sa)?[ -]?[0-9.]*( [a-z]{2})?|public domain|pd[- ].*|attribution)$", re.I)
TITLE_SKIP = re.compile(r"\b(map|logo|flag of|coat of arms|diagram|collage|montage|icon|locator|chart)\b", re.I)


def plain(s):
    return " ".join(html.unescape(re.sub("<[^>]+>", " ", s or "")).split())


def licence_ok(name):
    return bool(LICENCES.match((name or "").strip()))


def from_commons(page):
    info = page["imageinfo"][0]
    meta = info.get("extmetadata", {})
    val = lambda k: plain(meta.get(k, {}).get("value", ""))
    video = info.get("mime", "").startswith("video") or info.get("mime") == "application/ogg"
    # Wikimedia serves fixed thumbnail widths; take 1920 unless the original is smaller
    url = info["url"] if video or info.get("width", 0) <= 1920 else info.get("thumburl", info["url"])
    return {"commons": page["title"], "title": page["title"][5:], "author": val("Artist") or val("Credit"),
            "license": val("LicenseShortName"), "license_url": val("LicenseUrl"),
            "source": info.get("descriptionurl", ""), "description": val("ImageDescription")[:300],
            "url": url, "width": info.get("width", 0), "height": info.get("height", 0), "video": video}


def commons(p, params, refresh):
    params.update({"action": "query", "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1920})
    r = net.api(p, HOST, params, refresh)
    return [from_commons(x) for x in r.get("query", {}).get("pages", []) if x.get("imageinfo")]


def openverse(p, q, refresh):
    r = json.loads(net.get(p, "https://api.openverse.org/v1/images/",
                           {"q": q, "license_type": "commercial,modification", "page_size": 20}, refresh))
    out = []
    for x in r.get("results", []):
        if "wikimedia.org" in x.get("url", ""):
            continue              # Commons is searched directly, at a sensible size
        lic = x.get("license", "")
        name = {"cc0": "CC0", "pdm": "Public domain"}.get(lic, ("CC %s %s" % (lic.upper(), x.get("license_version") or "")).strip())
        out.append({"title": x.get("title") or x["id"], "author": x.get("creator") or "", "license": name,
                    "license_url": x.get("license_url", ""), "source": x.get("foreign_landing_url", ""),
                    "description": x.get("title") or "", "url": x["url"], "width": x.get("width") or 0,
                    "height": x.get("height") or 0, "video": False})
    return out


def usable(c, min_side):
    if not (c["author"] and c["license"] and c["source"]):
        return "no author, licence or source"
    if not licence_ok(c["license"]):
        return "licence " + c["license"]
    if TITLE_SKIP.search(c["title"]):
        return "not a photograph of the subject"
    if not c["video"] and min(c["width"], c["height"]) < min_side:
        return "too small"
    return ""


def download(p, c, refresh=False):
    ext = os.path.splitext(c["url"].split("?")[0])[1].lower()
    if ext not in (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp", ".ogv", ".webm", ".mp4"):
        ext = ".jpg"
    f = common.path(p, "research", "images", c["id"] + ext)
    if not os.path.exists(f) or refresh:
        data = net.get(p, c["url"], refresh=True, binary=True, pause=2.0)
        with open(f, "wb") as h:
            h.write(data)
        digest = hashlib.sha256(data).hexdigest()
        if c.get("sha256") and c["sha256"] != digest:
            print("WARNING: %s changed at the source since it was first fetched" % c["title"])
        c["sha256"] = digest
    c["file"] = os.path.relpath(f, p)


def sheet(p, cands):
    pics = [c for c in cands if not c["video"]]
    im = Image.new("RGB", (5 * 320, max(1, (len(pics) + 4) // 5) * 250), (40, 40, 40))
    d = ImageDraw.Draw(im)
    for i, c in enumerate(pics):
        x, y = (i % 5) * 320, (i // 5) * 250
        t = Image.open(os.path.join(p, c["file"])).convert("RGB")
        t.thumbnail((312, 220))
        im.paste(t, (x + 4, y + 4))
        d.text((x + 6, y + 232), "%s  %s" % (c["id"], c["license"]), fill="white")
    im.save(common.path(p, "research", "candidates.jpg"), quality=85)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--query", action="append", default=[])
    ap.add_argument("--category", action="append", default=[])
    ap.add_argument("--openverse", action="store_true")
    ap.add_argument("--from-plan", action="store_true")
    ap.add_argument("--refetch", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--limit", type=int, default=12)
    ap.add_argument("--min-side", type=int, default=1000)
    a = ap.parse_args()
    p = common.project(a.project)
    idx_f = common.path(p, "research", "images.json")
    cands = common.read_json(idx_f, default=[])
    reel = common.load(p)
    if a.refetch:
        for c in cands:
            if not os.path.exists(os.path.join(p, c.get("file", "-"))):
                download(p, c)
    elif a.from_plan:
        for iid, spec in reel.get("images", {}).items():
            if not spec.get("commons"):
                continue
            got = commons(p, {"titles": spec["commons"]}, a.refresh)
            if not got:
                common.fail("not found on Commons: " + spec["commons"])
            c = got[0]
            why = usable(c, 0)
            if why:
                common.fail("%s: %s" % (spec["commons"], why))
            c["id"] = iid
            old = [x for x in cands if x["id"] == iid]
            if old:
                c["sha256"] = old[0].get("sha256")
                c["verdict"] = old[0].get("verdict")
                cands.remove(old[0])
            download(p, c, a.refresh)
            cands.append(c)
            spec.update(author=c["author"], license=c["license"], source=c["source"])
        common.save(p, reel)
    else:
        topic = common.read_json(os.path.join(p, "research", "topic.json"), default={})
        queries = a.query or [q for q in (topic.get("en"), topic.get("ar")) if q]
        if not queries and not a.category:
            common.fail("no topic yet (run topic.py) and no --query")
        found = []
        for q in queries:
            found += commons(p, {"generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6,
                                 "gsrlimit": a.limit}, a.refresh)
            if a.openverse:
                try:
                    found += openverse(p, q, a.refresh)
                except SystemExit as e:
                    print("Openverse skipped: %s" % e)
        for cat in a.category:
            found += commons(p, {"generator": "categorymembers", "gcmtitle": "Category:" + cat, "gcmtype": "file",
                                 "gcmlimit": a.limit}, a.refresh)
        seen = {c["source"] for c in cands}
        n = max([int(c["id"][1:]) for c in cands if re.fullmatch(r"c\d{3}", c["id"])] or [0])
        refused = 0
        for c in found:
            if c["source"] in seen:
                continue
            seen.add(c["source"])
            if usable(c, a.min_side) or c["video"]:
                refused += 1
                continue
            c["id"] = "c%03d" % (n + 1)
            try:
                download(p, c)
            except SystemExit as e:       # one refused download must not end the search
                print("skipped %s: %s" % (c["title"], e))
                continue
            n += 1
            cands.append(c)
        print("%d refused by the filters" % refused)
    common.write_json(idx_f, cands)
    sheet(p, cands)
    print("%d pictures; look at research/candidates.jpg and each file, then review.py" % len(cands))


if __name__ == "__main__":
    main()

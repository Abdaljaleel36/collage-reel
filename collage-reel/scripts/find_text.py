"""Step 2, poem: poetry on Arabic Wikisource with author and rights status.

  find_text.py PROJECT [--query "..."] [--page "exact title"]
"""
import argparse
import datetime
import html.parser
import re

import common
import net

HOST = "ar.wikisource.org"


class _Text(html.parser.HTMLParser):
    """Rendered page -> lines. Cells of one table row (two hemistichs) stay on one line."""
    SKIP = {"style", "script", "sup"}
    VOID = {"br", "img", "hr", "meta", "link", "input", "wbr"}
    DROP_CLASS = re.compile(r"noprint|mw-editsection|reference|navbox|catlinks|toc|ws-noexport|header|metadata")

    def __init__(self):
        super().__init__()
        self.lines, self.buf, self.skip, self.row = [], [], [], 0

    def _flush(self):
        s = " ".join("".join(self.buf).split(" "))
        s = re.sub(r"[ \t\n\xa0]*\x00[ \t\n\xa0]*", "\x00", s).strip("\x00 \n\t")
        if s:
            self.lines.append(re.sub(r"\x00+", "   ", " ".join(s.split())).strip() if "\x00" not in s
                              else "   ".join(" ".join(x.split()) for x in s.split("\x00") if x.strip()))
        self.buf = []

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            if tag == "br" and not self.row and not self.skip:
                self._flush()
            return
        cls = dict(attrs).get("class") or ""
        if self.skip or tag in self.SKIP or self.DROP_CLASS.search(cls):
            self.skip.append(tag)
            return
        if tag == "tr":
            self._flush()
            self.row += 1
        elif tag in ("p", "div", "li") and not self.row:
            self._flush()

    def handle_endtag(self, tag):
        if self.skip:
            if tag in self.skip:
                while self.skip.pop() != tag:
                    pass
            return
        if tag == "tr":
            self.row = max(0, self.row - 1)
            self._flush()
        elif tag in ("td", "th"):
            self.buf.append("\x00")
        elif tag in ("p", "div", "li") and not self.row:
            self._flush()

    def handle_data(self, data):
        if self.skip:
            return
        parts = data.split("\n")
        for i, part in enumerate(parts):
            if i and not self.row:
                self._flush()
            self.buf.append(part)


def text_lines(html_text):
    t = _Text()
    t.feed(html_text)
    t._flush()
    return [l for l in t.lines if re.search(r"[\u0621-\u064a]", l)]


def author_of(p, wikitext, cats, title, refresh):
    """The author named by the page, and the death year Wikidata gives them."""
    m = re.search(r"\|\s*(?:مؤلف|المؤلف|الشاعر|شاعر|author)\s*=\s*([^|}\n]+)", wikitext)
    name = m.group(1) if m else ""
    if not name.strip():
        for c in cats:
            m = re.match(r"(?:تصنيف:)?(?:قصائد|شعر|مؤلفات)\s+(.+)", c)
            if m:
                name = m.group(1)
                break
    name = re.sub(r"[\[\]{}']|مؤلف:", "", name).split("|")[0].strip()
    if not name:
        return "", None
    name = re.sub(r"\(.*?\)", "", name).strip()
    s = net.api(p, "www.wikidata.org", {"action": "wbsearchentities", "search": name, "language": "ar",
                                        "limit": 3}, refresh).get("search", [])
    for c in s:
        if not re.search("شاعر|أديب|كاتب|poet|writer|author", c.get("description", "")):
            continue
        claims = net.api(p, "www.wikidata.org", {"action": "wbgetclaims", "entity": c["id"],
                                                 "property": "P570"}, refresh).get("claims", {}).get("P570", [])
        for cl in claims:
            v = cl.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("time", "")
            if v:
                return name, int(v[:5])
    return name, None


def fetch(p, title, refresh=False):
    r = net.api(p, HOST, {"action": "parse", "page": title, "prop": "text|wikitext|categories|revid",
                          "redirects": 1}, refresh)
    if "parse" not in r:
        common.fail("no such Wikisource page: " + title)
    d = r["parse"]
    cats = [c["category"].replace("_", " ") for c in d.get("categories", [])]
    author, died = author_of(p, d.get("wikitext", ""), cats, d["title"], refresh)
    year = datetime.date.today().year
    if died and died < year - 70:
        rights = "public domain (author died %d)" % died
    elif died:
        rights = "not established as public domain (author died %d)" % died
    else:
        rights = "unknown (no death year found)"
    rec = {"pageid": d["pageid"], "title": d["title"], "revid": d.get("revid"), "author": author, "died": died,
           "rights": rights, "public_domain": bool(died and died < year - 70),
           "url": "https://ar.wikisource.org/?oldid=%s" % d.get("revid"),
           "fetched": datetime.date.today().isoformat(), "lines": text_lines(d["text"])}
    common.write_json(common.path(p, "research", "texts", "%d.json" % d["pageid"]), rec)
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--query", action="append")
    ap.add_argument("--page", action="append")
    ap.add_argument("--limit", type=int, default=6)
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    p = common.project(a.project)
    titles = list(a.page or [])
    if not titles:
        topic = common.load(p).get("topic", "")
        queries = a.query or ["قصيدة %s" % topic, "قصيدة في %s" % topic]
        if not topic and not a.query:
            common.fail("no topic yet (run topic.py) and no --query")
        for q in queries:
            r = net.api(p, HOST, {"action": "query", "list": "search", "srsearch": q, "srnamespace": 0,
                                  "srlimit": a.limit}, a.refresh)
            titles += [x["title"] for x in r["query"]["search"] if x["title"] not in titles]
    out = ["# Poetry candidates", "", "Read the whole poem before choosing lines.", ""]
    for t in titles[:12]:
        rec = fetch(p, t, a.refresh)
        out += ["## %s (pageid %d)" % (rec["title"], rec["pageid"]),
                "author: %s | rights: %s | %d lines | %s" % (rec["author"] or "unknown", rec["rights"],
                                                            len(rec["lines"]), rec["url"])]
        out += ["%3d  %s" % (i + 1, l) for i, l in enumerate(rec["lines"][:8])] + [""]
    f = common.path(p, "research", "texts.md")
    with open(f, "w", encoding="utf-8") as h:
        h.write("\n".join(out) + "\n")
    print("%d pages; read %s" % (min(12, len(titles)), f))


if __name__ == "__main__":
    main()

"""Saves a copy of a source that narration and information are checked against.

  add_source.py PROJECT --wikipedia "عمان (مدينة)"
  add_source.py PROJECT https://...
  add_source.py PROJECT --file page.txt --name "Author, Book, p. 12"
"""
import argparse
import datetime
import hashlib
import html.parser
import re

import common
import net


class _Plain(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.out, self.skip, self.title, self._t = [], 0, "", False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "nav", "footer", "noscript"):
            self.skip += 1
        self._t = tag == "title"
        if tag in ("p", "br", "div", "li", "h1", "h2", "h3", "tr"):
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "nav", "footer", "noscript"):
            self.skip = max(0, self.skip - 1)
        self._t = False

    def handle_data(self, data):
        if self._t:
            self.title += data
        elif not self.skip:
            self.out.append(data)


def store(p, name, url, text):
    idx_f = common.path(p, "research", "sources", "index.json")
    idx = common.read_json(idx_f, default=[])
    digest = hashlib.sha256(text.encode()).hexdigest()
    for s in idx:
        if s["sha256"] == digest:
            return s["id"]
    sid = "s%02d" % (len(idx) + 1)
    with open(common.path(p, "research", "sources", sid + ".txt"), "w", encoding="utf-8") as h:
        h.write(text)
    idx.append({"id": sid, "name": name, "url": url, "read": datetime.date.today().isoformat(), "sha256": digest})
    common.write_json(idx_f, idx)
    return sid


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("url", nargs="?")
    ap.add_argument("--wikipedia")
    ap.add_argument("--lang", default="ar")
    ap.add_argument("--file")
    ap.add_argument("--name")
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    p = common.project(a.project)
    if a.wikipedia:
        host = "%s.wikipedia.org" % a.lang
        r = net.api(p, host, {"action": "query", "prop": "extracts|revisions", "explaintext": 1, "rvprop": "ids",
                              "titles": a.wikipedia, "redirects": 1}, a.refresh)
        page = r["query"]["pages"][0]
        if not page.get("extract"):
            common.fail("no such article: " + a.wikipedia)
        name = "Wikipedia (%s): %s (CC BY-SA 4.0)" % (a.lang, page["title"])
        url = "https://%s/?oldid=%s" % (host, page["revisions"][0]["revid"])
        text = page["extract"]
    elif a.file:
        if not a.name:
            common.fail("--file needs --name saying what the source is")
        with open(a.file, encoding="utf-8") as h:
            name, url, text = a.name, "", h.read()
    elif a.url:
        if not re.match(r"https?://", a.url):
            common.fail("only http(s) addresses")
        raw = net.get(p, a.url, refresh=a.refresh)
        if raw.startswith("%PDF"):
            common.fail("PDF: extract the text yourself and use --file with --name")
        h = _Plain()
        h.feed(raw)
        name, url = a.name or h.title.strip() or a.url, a.url
        text = re.sub(r"\n\s*\n+", "\n", "".join(h.out)).strip()
    else:
        common.fail("give a URL, --wikipedia or --file")
    sid = store(p, name, url, text)
    print("%s  %s\nread it: %s/research/sources/%s.txt" % (sid, name, p, sid))


if __name__ == "__main__":
    main()

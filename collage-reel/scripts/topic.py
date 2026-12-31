"""Step 1: which subject does the typed name mean? (Wikidata)

  topic.py PROJECT "عمّان"        list candidates
  topic.py PROJECT --pick Q3805   record the chosen one and save background reading
"""
import argparse

import common
import net


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("name", nargs="?")
    ap.add_argument("--pick")
    ap.add_argument("--lang", default="ar")
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    p = common.project(a.project)
    if a.pick:
        r = net.api(p, "www.wikidata.org", {"action": "wbgetentities", "ids": a.pick, "languages": "ar|en",
                                            "props": "labels|descriptions|sitelinks"}, a.refresh)
        e = r.get("entities", {}).get(a.pick)
        if not e or "missing" in e:
            common.fail("no Wikidata item " + a.pick)
        label = lambda lang: e.get("labels", {}).get(lang, {}).get("value", "")
        page = e.get("sitelinks", {}).get("arwiki", {}).get("title", "")
        topic = {"id": a.pick, "ar": label("ar"), "en": label("en"), "arwiki": page,
                 "enwiki": e.get("sitelinks", {}).get("enwiki", {}).get("title", "")}
        common.write_json(common.path(p, "research", "topic.json"), topic)
        if page:
            r = net.api(p, "ar.wikipedia.org", {"action": "query", "prop": "extracts", "explaintext": 1,
                                                "exintro": 1, "titles": page}, a.refresh)
            text = r["query"]["pages"][0].get("extract", "")
            with open(common.path(p, "research", "background.txt"), "w", encoding="utf-8") as h:
                h.write("Background only - not a source until saved with add_source.py\n\n" + text + "\n")
        reel = common.load(p)
        reel["topic"] = topic["ar"] or topic["en"]
        common.save(p, reel)
        print("topic: %s (%s) %s" % (topic["ar"], topic["en"], a.pick))
        return
    if not a.name:
        common.fail('give a name, or --pick QID')
    r = net.api(p, "www.wikidata.org", {"action": "wbsearchentities", "search": common.norm(a.name), "language": a.lang,
                                        "uselang": a.lang, "limit": 10}, a.refresh)
    if not r.get("search"):
        common.fail("nothing found for " + a.name)
    for c in r["search"]:
        print("%-10s %s - %s" % (c["id"], c.get("label", ""), c.get("description", "")))


if __name__ == "__main__":
    main()

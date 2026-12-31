"""Downloads the three OFL fonts and their licences.

Saved to ~/.cache/collage-reel/fonts (or $COLLAGE_REEL_FONTS), never inside the skill.
"""
import os
import urllib.parse
import urllib.request

import common
import net

BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FILES = [("lalezar/Lalezar-Regular.ttf", "Lalezar-Regular.ttf"), ("lalezar/OFL.txt", "OFL-Lalezar.txt"),
         ("arefruqaa/ArefRuqaa-Bold.ttf", "ArefRuqaa-Bold.ttf"), ("arefruqaa/OFL.txt", "OFL-ArefRuqaa.txt"),
         ("alexandria/Alexandria[wght].ttf", "Alexandria.ttf"), ("alexandria/OFL.txt", "OFL-Alexandria.txt")]


def main():
    d = common.font_dir()
    os.makedirs(d, exist_ok=True)
    for remote, local in FILES:
        f = os.path.join(d, local)
        if not os.path.exists(f):
            req = urllib.request.Request(BASE + urllib.parse.quote(remote), headers={"User-Agent": net.UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            with open(f, "wb") as h:
                h.write(data)
        print(f)


if __name__ == "__main__":
    main()

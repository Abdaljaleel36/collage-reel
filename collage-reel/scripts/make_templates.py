"""Regenerates the PNG templates (drawn by code).

  make_templates.py [palette]     default: classic
"""
import os
import sys

from PIL import Image

import chrome
import common
import engine


def main():
    theme = common.theme()
    engine.setup(common.palette({"palette": sys.argv[1] if len(sys.argv) > 1 else "classic"}), theme)
    brand = {"name": "اسم الصفحة", "tagline": "سطر تعريفي قصير"}
    out = common.TEMPLATES
    chrome.build([None] * 12, [], brand, theme["labels"]).convert("RGB").save(
        os.path.join(out, "frame-blank.png"), optimize=True)
    band = engine.paper_texture(common.W, 240, 1).convert("RGBA")
    full = Image.new("RGBA", (common.W, common.H), (0, 0, 0, 0))
    full.paste(band, (0, chrome.BRAND_Y - 60))
    chrome.brand_band(full, brand, theme["labels"])
    full.crop((0, chrome.BRAND_Y - 60, common.W, chrome.BRAND_Y + 180)).convert("RGB").save(
        os.path.join(out, "brand-band.png"), optimize=True)
    engine.sadu_band(1040, 80, c1="accent").save(os.path.join(out, "strip-sadu_red.png"), optimize=True)
    engine.sadu_band(1040, 80, c1="deep3").save(os.path.join(out, "strip-sadu_teal.png"), optimize=True)
    teal = common.palette({"palette": "teal-studio"})
    for name, colour in (("teal", teal["deep3"]), ("red", teal["accent"]), ("dark", teal["deep"])):
        engine.PAL["strip"] = colour
        engine.torn_strip(1040, 120, "strip").save(os.path.join(out, "strip-%s.png" % name), optimize=True)
    print("templates written to " + out)


if __name__ == "__main__":
    main()

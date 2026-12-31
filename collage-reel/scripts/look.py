"""Draws a pixel grid on a photo for reading coordinates (labels are fractions).

  look.py PROJECT picture-id
"""
import os
import sys

from PIL import Image, ImageDraw

import common


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    p = common.project(sys.argv[1])
    cands = common.read_json(os.path.join(p, "research", "images.json"))
    c = next((c for c in cands if c["id"] == sys.argv[2]), None)
    if not c or c.get("video"):
        common.fail("no still picture " + sys.argv[2])
    Image.MAX_IMAGE_PIXELS = 250000000
    im = Image.open(os.path.join(p, c["file"])).convert("RGB")
    im.thumbnail((1600, 1600))
    d = ImageDraw.Draw(im)
    for i in range(1, 20):
        x, y = im.width * i / 20, im.height * i / 20
        colour = (255, 255, 0) if i % 2 == 0 else (0, 255, 255)
        d.line((x, 0, x, im.height), fill=colour)
        d.line((0, y, im.width, y), fill=colour)
        d.text((x + 2, 2), "%.2f" % (i / 20), fill=colour)
        d.text((2, y + 2), "%.2f" % (i / 20), fill=colour)
    f = common.path(p, "work", "look", c["id"] + ".jpg")
    im.save(f, quality=90)
    print(f)


if __name__ == "__main__":
    main()

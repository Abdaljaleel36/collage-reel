"""Creates an empty project folder.

  new_project.py FOLDER
"""
import os
import shutil
import sys

import common


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    p = os.path.abspath(sys.argv[1])
    if os.path.exists(os.path.join(p, "reel.json")):
        common.fail(p + " already has a reel.json")
    for d in ("research", "work", "out", "voice", "music"):
        os.makedirs(os.path.join(p, d), exist_ok=True)
    shutil.copy(os.path.join(common.TEMPLATES, "reel.json"), os.path.join(p, "reel.json"))
    print(p)


if __name__ == "__main__":
    main()

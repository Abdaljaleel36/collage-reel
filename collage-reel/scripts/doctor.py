"""Checks that dependencies and fonts are present."""
import importlib
import os
import shutil
import subprocess
import sys

import common


def main():
    bad = []

    def row(ok, what):
        print("%-8s %s" % ("ok" if ok else "MISSING", what))
        if not ok:
            bad.append(what)

    row(sys.version_info >= (3, 9), "Python 3.9+")
    for mod, name in (("PIL", "Pillow"), ("numpy", "NumPy"), ("cv2", "OpenCV"), ("scipy", "SciPy")):
        try:
            m = importlib.import_module(mod)
            row(True, "%s %s" % (name, m.__version__))
        except ImportError:
            row(False, name)
    try:
        from PIL import features
        row(features.check("raqm"), "libraqm (Arabic shaping)")
    except ImportError:
        row(False, "libraqm")
    row(bool(shutil.which("ffprobe")), "ffprobe")
    enc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout \
        if shutil.which("ffmpeg") else ""
    row("libx264" in enc, "ffmpeg with libx264")
    for spec in common.theme()["fonts"].values():
        row(os.path.exists(os.path.join(common.font_dir(), spec["file"])), "font " + spec["file"])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

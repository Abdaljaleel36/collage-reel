"""Runs cut, check, credits, sources, audio and render to out/reel.mp4.

  build.py PROJECT
"""
import os
import subprocess
import sys

import common


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    p = common.project(sys.argv[1])
    here = os.path.dirname(os.path.abspath(__file__))

    def step(name, *args):
        print("== %s %s" % (name, " ".join(args)), flush=True)
        if subprocess.run([sys.executable, os.path.join(here, name), p] + list(args)).returncode:
            common.fail("build stopped at " + name)

    step("prep.py")
    step("check.py")
    step("credits.py")
    step("sources.py")
    step("export_text.py")
    step("audio.py", "voice")
    step("score.py")
    step("render.py", "video")
    step("audio.py", "mix")
    out = common.path(p, "out", "reel.mp4")
    if subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(p, "work", "silent.mp4"),
                       "-i", os.path.join(p, "work", "mix.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                       "-shortest", "-movflags", "+faststart", out]).returncode:
        common.fail("ffmpeg could not join picture and sound")
    print(out)


if __name__ == "__main__":
    main()

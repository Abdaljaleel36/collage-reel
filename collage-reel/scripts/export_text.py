"""Writes the narration as plain text and as an SRT with per-line timings.

  export_text.py PROJECT      out/NARRATION.txt, out/NARRATION.srt

NARRATION.txt is the lines exactly as they are spoken, one per line, with no header, so it can be
copied and reused as it stands. NARRATION.srt times each line from the plan (or from the voice
files when there are any), so subtitles and captions follow the reel.
"""
import os
import sys

import common


def stamp(t):
    h, rest = divmod(max(0.0, t), 3600)
    m, s = divmod(rest, 60)
    return "%02d:%02d:%02d,%03d" % (int(h), int(m), int(s), int(round((s - int(s)) * 1000)))


def write(p):
    reel = common.load(p)
    lines = [l for l in common.timed_lines(p, reel) if (l.get("text") or "").strip()]
    text = "\n".join(l["text"].strip() for l in lines) + "\n"
    srt = []
    for i, l in enumerate(lines, 1):
        start = float(l["at"])
        end = start + float(l["duration"])
        srt += [str(i), "%s --> %s" % (stamp(start), stamp(end)), l["text"].strip(), ""]
    txt_path = common.path(p, "out", "NARRATION.txt")
    srt_path = common.path(p, "out", "NARRATION.srt")
    for path, body in ((txt_path, text), (srt_path, "\n".join(srt) + "\n")):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as h:
            h.write(body)
    print(txt_path)
    print(srt_path)
    return txt_path


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: export_text.py PROJECT")
    write(common.project(sys.argv[1]))

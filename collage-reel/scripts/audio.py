"""Places voice lines, takes your music, mixes and ducks to -16 LUFS.

  audio.py PROJECT voice     work/voice.wav (and work/music.wav from music.file)
  audio.py PROJECT mix       work/mix.wav
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

import common

SR = 48000


def read(f):
    with wave.open(f, "rb") as w:
        ch = w.getnchannels()
        d = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
    return d.reshape(-1, ch).mean(1) if ch > 1 else d


def write(f, x):
    with wave.open(f, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def ffmpeg(*args):
    if subprocess.run(["ffmpeg", "-y", "-v", "error"] + list(args)).returncode:
        common.fail("ffmpeg failed")


def voice(p, reel):
    total = common.duration(p, reel)
    lines = [l for l in common.timed_lines(p, reel) if l.get("voice")]
    out = common.path(p, "work", "voice.wav")
    if not lines:
        if os.path.exists(out):
            os.remove(out)
        print("no voice: music only")
    else:
        mix = np.zeros(int(total * SR), np.float32)
        tmp = common.path(p, "work", "line.wav")
        for l in lines:
            ffmpeg("-i", os.path.join(p, l["voice"]), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", tmp)
            x = read(tmp)
            i = int(l["at"] * SR)
            n = max(0, min(len(x), len(mix) - i))
            mix[i:i + n] += x[:n]
        os.remove(tmp)
        write(out, mix)
        print(out)
    music = reel.get("music", {})
    if music.get("file"):
        if not (music.get("author") and music.get("license")):
            common.fail("music.file needs music.author and music.license")
        f = common.path(p, "work", "music.wav")
        ffmpeg("-stream_loop", "-1", "-i", os.path.join(p, music["file"]), "-t", str(total), "-ac", "1",
               "-ar", str(SR), "-af", "afade=t=in:d=0.8,afade=t=out:st=%.2f:d=2.4" % max(0, total - 2.4),
               "-c:a", "pcm_s16le", f)
        print(f)


def mix(p, reel):
    n = int(common.duration(p, reel) * SR)
    fit = lambda x: np.pad(x, (0, max(0, n - len(x))))[:n]
    m = fit(read(os.path.join(p, "work", "music.wav")))
    vf = os.path.join(p, "work", "voice.wav")
    if os.path.exists(vf):
        v = fit(read(vf))
        hop = int(0.02 * SR)
        nf = max(1, n // hop)
        env = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2)) for i in range(nf)])
        env = np.convolve(env, np.ones(11) / 11, mode="same")
        env = np.interp(np.arange(n) / hop, np.arange(nf), env)
        out = v * 0.95 + m * 0.34 / (1.0 + 9.0 * np.clip(env / 0.06, 0, 1.4))
    else:
        out = m * 0.8
    out = np.tanh(out * 1.15)
    out *= 0.92 / max(1e-9, np.abs(out).max())
    raw = common.path(p, "work", "premix.wav")
    write(raw, out)
    f = common.path(p, "work", "mix.wav")
    norm = "loudnorm=I=-16:TP=-1.5:LRA=11"
    # measure first, then apply: a single pass misses the target on short reels
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", raw, "-af", norm + ":print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    norm += ":measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true" % (
        m["input_i"], m["input_tp"], m["input_lra"], m["input_thresh"], m["target_offset"])
    ffmpeg("-i", raw, "-af", norm, "-ar", str(SR), "-c:a", "pcm_s16le", f)
    os.remove(raw)
    print(f)


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in ("voice", "mix"):
        sys.exit(__doc__)
    p = common.project(sys.argv[1])
    {"voice": voice, "mix": mix}[sys.argv[2]](p, common.load(p))


if __name__ == "__main__":
    main()

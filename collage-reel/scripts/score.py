"""Synthesises a music bed timed to the reel: drones, plucked line, ney, frame drum.

  score.py PROJECT        writes work/music.wav (skipped when music.file is set)

The instruments are those of the Amman score; sections now follow the reel's lines.
"""
import sys

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

import audio
import common

SR = 48000
rng = np.random.default_rng(7)

NOTE = {'D2':73.42,'A2':110.0,'D3':146.83,'E3':164.81,'F3':174.61,'G3':196.0,'A3':220.0,
        'Bb3':233.08,'C4':261.63,'D4':293.66,'E4':329.63,'F4':349.23,'G4':392.0,'A4':440.0,'D5':587.33}

def env_ad(n, a, d, curve=2.0):
    x = np.arange(n)/SR
    e = np.minimum(1.0, x/max(a,1e-4)) * np.exp(-np.maximum(0, x-a)/max(d,1e-4)*curve)
    return e

def pluck(f, dur, amp=0.2, bright=0.5):
    n = int(dur*SR); x = np.arange(n)/SR
    out = np.zeros(n)
    for h in range(1, 7):
        a = (bright**h)/h
        out += a*np.sin(2*np.pi*f*h*x + rng.uniform(0,6.28))
    out *= env_ad(n, 0.004, dur*0.45, 2.6)
    # slight pitch drop (oud string)
    return amp*out*np.linspace(1.0, 0.85, n)

def ney(f, dur, amp=0.12, vib=4.5):
    n = int(dur*SR); x = np.arange(n)/SR
    v = 1 + 0.004*np.sin(2*np.pi*vib*x)
    ph = 2*np.pi*f*np.cumsum(v)/SR
    out = np.sin(ph) + 0.32*np.sin(2*ph) + 0.16*np.sin(3*ph) + 0.06*np.sin(4*ph)
    e = np.minimum(1.0, x/0.45)*np.minimum(1.0, np.maximum(0,(dur-x))/0.5)
    # breath
    br = sosfilt(butter(2, [1200/(SR/2), 4200/(SR/2)], btype='band', output='sos'), rng.normal(0,1,n))
    return amp*(out*e + 0.12*br*e)

def drum(kind='dum', amp=0.25):
    if kind == 'dum':
        n = int(0.45*SR); x = np.arange(n)/SR
        f = 95*np.exp(-x*14)+48
        ph = 2*np.pi*np.cumsum(f)/SR
        out = np.sin(ph)*np.exp(-x*7) + 0.25*sosfilt(butter(2, 300/(SR/2), 'low', output='sos'), rng.normal(0,1,n))*np.exp(-x*30)
    else:
        n = int(0.14*SR); x = np.arange(n)/SR
        out = sosfilt(butter(2, [900/(SR/2), 5000/(SR/2)], btype='band', output='sos'), rng.normal(0,1,n))*np.exp(-x*45)
    return amp*out

def whoosh(dur=1.5, amp=0.10):
    n = int(dur*SR); x = np.arange(n)/SR
    noise = rng.normal(0,1,n)
    out = np.zeros(n)
    for f0, f1, g in ((300, 2600, 1.0), (2600, 500, 0.7)):
        lo = sosfilt(butter(2, [max(60,f0*0.6)/(SR/2), min(20000,f0*1.6)/(SR/2)], btype='band', output='sos'), noise)
        out += g*lo
    e = np.minimum(1.0, x/0.55)**1.4 * np.exp(-np.maximum(0,x-0.55)/0.35)
    return amp*out*e

def compose(total, starts):
    """total seconds; starts: section boundaries (line starts)."""
    n = int(SR * total)
    mix = np.zeros(n)

    def add(sig, at):
        i = max(0, int(at * SR))
        j = min(n, i + len(sig))
        if j > i:
            mix[i:j] += sig[:j - i]

    def drone(f, t0, t1, amp):
        if t1 - t0 < 1.0:
            return
        s = ney(f, t1 - t0, amp=amp, vib=0.25)
        s += 0.5 * ney(f * 1.5, t1 - t0, amp=amp * 0.7, vib=0.18)
        s += 0.35 * ney(f * 2, t1 - t0, amp=amp * 0.5, vib=0.3)
        add(s, t0)

    b = sorted({0.0, total} | {round(x, 2) for x in starts if 2.0 < x < total - 2.0})
    harmony = [("D2", "D3"), ("D2", "D3"), ("F3", "C4"), ("D2", "A2"), ("D3", "A3")]
    phrases = [["D4", "F3", "E3", "D3"], ["D3", "E3", "F3", "G3"], ["F3", "A3", "C4", "A3"],
               ["F4", "E4", "D4", "A3"], ["D4", "F4", "G4", "A4"], ["D5", "A4", "F4", "D4"]]
    parts = len(b) - 1
    for i, (s, e) in enumerate(zip(b, b[1:])):
        root, upper = harmony[min(len(harmony) - 1, i * len(harmony) // parts)]
        drone(NOTE[root], s, e, 0.08)
        drone(NOTE[upper], s, e, 0.045)
        at, k = s + 0.4, i
        while at + 2.0 < e:
            tt = at
            for j, name in enumerate(phrases[k % len(phrases)]):
                add(pluck(NOTE[name], 2.2, amp=0.16 * 0.85 ** j, bright=0.55), tt)
                tt += 1.1 if j % 2 else 0.9
            at, k = tt + 0.8, k + 1
        gap = max(1.25, 1.85 - 0.12 * i)
        for x in np.arange(s + 0.4, e - 0.3, gap):
            add(drum("dum", 0.14 + 0.015 * min(i, 6)), x)
            if i >= 2:
                add(drum("tek", 0.09), x + gap / 2)
    for x in b[1:-1]:
        add(whoosh(1.4, 0.085), x - 0.75)
        add(drum("tek", 0.05), x)
    add(whoosh(2.2, 0.09), 0.0)
    add(drum("dum", 0.20), 0.15)

    ir_n = int(2.4 * SR)
    ir = rng.normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / SR * 2.6)
    ir = sosfilt(butter(2, 5200 / (SR / 2), "low", output="sos"), ir)
    ir[:int(0.012 * SR)] = 0
    ir /= np.abs(ir).sum() / 12
    mix = 0.72 * mix + 0.42 * fftconvolve(mix, ir)[:n]
    mix = sosfilt(butter(2, 45 / (SR / 2), "high", output="sos"), mix)
    t = np.arange(n) / SR
    mix *= np.minimum(1.0, t / 0.8) * np.minimum(1.0, np.maximum(0, total - t) / 2.6)
    mix = np.tanh(mix * 1.5)
    return mix / max(1e-9, np.abs(mix).max()) * 0.62


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    p = common.project(sys.argv[1])
    reel = common.load(p)
    if reel.get("music", {}).get("file"):
        print("music.file is set: nothing to synthesise (audio.py voice places it)")
        return
    f = common.path(p, "work", "music.wav")
    audio.write(f, compose(common.duration(p, reel), [l["at"] for l in common.timed_lines(p, reel)]))
    print(f)


if __name__ == "__main__":
    main()

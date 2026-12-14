#!/usr/bin/env python3
"""Soft ambient underwater bed, generated (no third-party samples). 44.1k stereo wav."""
import sys, numpy as np, wave
SR = 44100; DUR = float(sys.argv[2]); OUT = sys.argv[1]
n = int(SR * DUR); t = np.arange(n) / SR
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
L = np.zeros(n); R = np.zeros(n)
# chord progression, 4 s each: Cmaj9 - Am9 - Fmaj9 - G6/9
chords = [[48, 55, 59, 62, 64], [45, 52, 55, 59, 60], [41, 48, 52, 55, 57], [43, 50, 55, 57, 59]]
CH = 4.0
for i in range(int(np.ceil(DUR / CH)) + 1):
    t0 = i * CH; ch = chords[i % 4]
    s0 = int(t0 * SR); s1 = min(n, int((t0 + CH + 1.5) * SR))
    if s0 >= n: break
    tt = t[s0:s1] - t0
    env = np.clip(tt / 1.2, 0, 1) * np.clip((CH + 1.5 - tt) / 1.5, 0, 1)
    for k, m in enumerate(ch):
        fq = mtof(m)
        for det, pan in ((-0.12, 0.3), (0.12, 0.7)):
            ff = fq * 2 ** (det / 12 / 4)
            v = (np.sin(2 * np.pi * ff * tt) + 0.25 * np.sin(4 * np.pi * ff * tt)) * env * 0.05 / (1 + k * 0.3)
            L[s0:s1] += v * (1 - pan); R[s0:s1] += v * pan
    # gentle pluck arpeggio (8th notes at 90 bpm-ish)
    arp = [ch[2] + 12, ch[3] + 12, ch[4] + 12, ch[3] + 12, ch[1] + 24, ch[3] + 12]
    step = CH / 6
    for j, m in enumerate(arp):
        a0 = int((t0 + j * step) * SR); a1 = min(n, a0 + int(1.6 * SR))
        if a0 >= n: break
        ta = t[a0:a1] - t[a0]; fq = mtof(m)
        v = np.sin(2 * np.pi * fq * ta) * np.exp(-ta * 3.0) * 0.045 * np.clip(ta / 0.005, 0, 1)
        pan = 0.25 + 0.5 * ((j % 3) / 2)
        L[a0:a1] += v * (1 - pan); R[a0:a1] += v * pan
# soft low swell
sub = np.sin(2 * np.pi * 55 * t) * 0.02 * (0.6 + 0.4 * np.sin(2 * np.pi * t / 8))
L += sub; R += sub
# simple stereo feedback-delay "reverb"
def verb(x, d, fb):
    y = x.copy(); D = int(d * SR)
    for s in range(D, n): y[s] += fb * y[s - D]
    return y
L2 = verb(L, 0.31, 0.35) * 0.5 + L; R2 = verb(R, 0.37, 0.35) * 0.5 + R
fade = np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)
st = np.stack([L2, R2], 1) * fade[:, None]
st = st / np.max(np.abs(st)) * 0.5
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close(); print("ok", OUT)

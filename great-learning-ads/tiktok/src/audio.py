"""Synthesize the TikTok soundtrack: soft bell tones matching the on-screen notes (public-domain melodies).

Timings mirror video.html: intro arpeggio C-A, then 'Twinkle, Twinkle' from t=3.6s (quarter = 0.5s),
a quieter 'Mary Had a Little Lamb' phrase under the song list, and a closing C-major chord.
Usage: python3 audio.py out.wav
"""
import sys
import wave

import numpy as np

SR, DUR = 48000, 22.0
F = {"C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00, "A4": 440.00, "B4": 493.88,
     "C5": 523.25, "E5": 659.25, "G5": 783.99}


def bell(freq, length=1.8, amp=1.0):
    t = np.arange(int(SR * length)) / SR
    partials = [(1.0, 1.0, 2.2), (2.0, 0.45, 3.5), (3.01, 0.22, 5.0), (4.2, 0.10, 7.0)]  # ratio, gain, decay
    y = sum(g * np.exp(-d * t) * np.sin(2 * np.pi * freq * r * t) for r, g, d in partials)
    y *= np.minimum(1, t / 0.004)  # soft attack, no click
    return amp * y


mix = np.zeros(int(SR * DUR))


def add(note, at, amp=1.0, length=1.8):
    s = bell(F[note], length, amp)
    i = int(at * SR)
    mix[i:i + len(s)] += s[: max(0, len(mix) - i)]


for k, n in enumerate(["C4", "D4", "E4", "F4", "G4", "A4"]):  # intro sparkle
    add(n, 0.45 + 0.3 * k, 0.7)
T0 = 3.6
twinkle = [("C4", 0), ("C4", .5), ("G4", 1), ("G4", 1.5), ("A4", 2), ("A4", 2.5), ("G4", 3),
           ("F4", 4), ("F4", 4.5), ("E4", 5), ("E4", 5.5), ("D4", 6), ("D4", 6.5), ("C4", 7)]
for n, b in twinkle:
    add(n, T0 + b, 1.0, 2.2 if b in (3, 7) else 1.8)
for k, n in enumerate(["E4", "D4", "C4", "D4", "E4", "E4", "E4"]):  # Mary, under the song list
    add(n, 12.0 + 0.45 * k, 0.45)
for n in ("C4", "E4", "G4"):  # download complete
    add(n, 17.8, 0.5, 2.5)
for k, n in enumerate(["C5", "E5", "G5"]):  # CTA sparkle
    add(n, 19.0 + 0.12 * k, 0.4, 2.5)

# light room reverb: a few decaying echoes
wet = mix.copy()
for d, g in ((0.071, .28), (0.113, .22), (0.167, .16), (0.241, .10)):
    k = int(d * SR)
    wet[k:] += g * mix[:-k]
wet *= 0.85 / np.max(np.abs(wet))
fade = np.ones_like(wet)
fade[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR))
pcm = (wet * fade * 32767).astype(np.int16)
stereo = np.column_stack([pcm, pcm]).ravel()
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(stereo.tobytes())
print("wrote", sys.argv[1])

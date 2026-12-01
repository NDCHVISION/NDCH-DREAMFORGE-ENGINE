"""Binaural check on the exact upload file: the two carriers are still there, one per ear.

  python3 qc_binaural.py CUT.mp4 [left_hz right_hz]

Decodes the file's own audio, takes a long FFT of each channel over a few windows and finds the
strongest peak near each expected carrier. Passes when every window shows the left carrier in the
left ear, the right carrier in the right ear, and their gap within 0.1 Hz of the beat.
"""
import json
import subprocess
import sys

import numpy as np

path = sys.argv[1]
L0 = float(sys.argv[2]) if len(sys.argv) > 2 else 349.228
R0 = float(sys.argv[3]) if len(sys.argv) > 3 else 363.728
SR = 48000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                     capture_output=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2)
dur = len(x) / SR
win = int(min(20.0, dur * 0.8) * SR)
starts = np.linspace(0, len(x) - win, 3).astype(int) if len(x) > win else [0]


def peak(sig, f0):
    spec = np.abs(np.fft.rfft(sig * np.hanning(len(sig))))
    fr = np.fft.rfftfreq(len(sig), 1 / SR)
    band = (fr > f0 - 4) & (fr < f0 + 4)
    i = np.argmax(spec * band)
    # parabolic refine
    a, b, c = np.log(spec[i - 1:i + 2] + 1e-12)
    off = 0.5 * (a - c) / (a - 2 * b + c)
    f = fr[i] + off * (fr[1] - fr[0])
    floor = np.median(spec[(fr > f0 - 40) & (fr < f0 + 40)])
    return float(f), float(20 * np.log10(spec[i] / (floor + 1e-12)))


rows = []
for s in starts:
    seg = x[s:s + win]
    lf, lsnr = peak(seg[:, 0], L0)
    rf, rsnr = peak(seg[:, 1], R0)
    # the other carrier should be far weaker in each ear
    _, lx = peak(seg[:, 0], R0)
    _, rx = peak(seg[:, 1], L0)
    rows.append(dict(at=round(s / SR, 1), left_hz=round(lf, 3), right_hz=round(rf, 3), beat_hz=round(rf - lf, 3),
                     left_peak_db=round(lsnr, 1), right_peak_db=round(rsnr, 1), cross_left_db=round(lx, 1), cross_right_db=round(rx, 1)))
beat = R0 - L0
ok = all(abs(r['left_hz'] - L0) < 0.1 and abs(r['right_hz'] - R0) < 0.1 and abs(r['beat_hz'] - beat) < 0.1
         and r['left_peak_db'] > 15 and r['right_peak_db'] > 15 and r['cross_left_db'] < r['left_peak_db'] - 15
         and r['cross_right_db'] < r['right_peak_db'] - 15 for r in rows)
print(json.dumps(dict(file=path.split('/')[-1], duration=round(dur, 2), expected=dict(left=L0, right=R0, beat=round(beat, 3)),
                      pass_=ok, windows=rows)))

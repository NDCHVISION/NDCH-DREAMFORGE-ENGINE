#!/usr/bin/env python3
"""mkenv.py name T0 T1  ->  env_<name>.json (low/hi envelopes per 24 fps frame, beats/downbeats relative to T0, dur)
Envelopes come from the binaural master (master.wav), normalised against the whole song so every chunk shares one scale."""
import json, sys, subprocess, os
import numpy as np
SM = '/home/claude/ndch-dreamforge-engine/freq/tracks/003_I_TRUST_MY_JUDGMENT_AND_MY_INSTINCTS/prep/songmap.json'
CACHE = 'master_env.npz'
if not os.path.exists(CACHE):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'master.wav', '-ac', '1', '-ar', '24000', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    def band(lo, hi):
        X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / 24000)
        X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
    hop = 1000  # 24 fps
    def rms(y):
        n = len(y) // hop; return np.sqrt((y[:n * hop].reshape(n, hop) ** 2).mean(1))
    low, hi = rms(band(20, 120)), rms(band(5000, 11000))
    low /= np.percentile(low, 97); hi /= np.percentile(hi, 97)
    np.savez(CACHE, low=low, hi=hi)
d = np.load(CACHE); low, hi = d['low'], d['hi']
name, T0, T1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
m = json.load(open(SM))
a, b = int(round(T0 * 24)), int(round(T1 * 24))
r = lambda v: [round(float(min(1.4, max(0, q))), 3) for q in v]
env = {'low': r(low[a:b]), 'hi': r(hi[a:b]),
       'beats': [round(t - T0, 3) for t in m['beats'] if T0 - 0.01 <= t < T1],
       'down': [round(t - T0, 3) for t in m['downbeats'] if T0 - 0.01 <= t < T1],
       'dur': round(T1 - T0, 3), 'T0': T0}
json.dump(env, open(f'env_{name}.json', 'w'))
print(name, len(env['low']), 'frames', len(env['down']), 'downbeats', env['down'][:3])

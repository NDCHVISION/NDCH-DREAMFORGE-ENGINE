"""THE ASCENT soundtrack: Iron Center (library take, unused) from its 10.54 s hit, one bar of 8 beats per slide,
so a hit lands on every cut and on the end card. A sub impact reinforces each cut, soft footfalls under CARRY,
the house narrator one line per slide with the bed ducked under it, and a short crossfade so the loop closes."""
import numpy as np, subprocess, soundfile as sf, glob
from scipy.signal import fftconvolve
import importlib.util
spec = importlib.util.spec_from_file_location('r', 'render.py'); R = importlib.util.module_from_spec(spec)
import sys; sys.argv = ['render.py']; spec.loader.exec_module(R)
SR = 48000; T0 = 10.54; TOTAL = R.TOTAL; SL = R.SL; BEAT = R.BEAT
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(T0 - 0.02), '-t', str(TOTAL + 1), '-i', 'music.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
bed = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); n = int(TOTAL * SR); bed = bed[:n]
bed = bed / np.sqrt(np.mean(bed ** 2)) * 0.13
rng = np.random.default_rng(5)


def thump(f=48.0, dur=0.7, g=1.0):
    tt = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * f * tt * (1 + 0.6 * np.exp(-tt / 0.03))) * np.exp(-tt / 0.18)
    s += rng.normal(0, 1, len(tt)) * np.exp(-tt / 0.012) * 0.25
    return s * g


fx = np.zeros((n, 2))
def put(s, t, g=1.0):
    i = int(t * SR); e = min(n, i + len(s))
    if i < n: fx[i:e] += s[:e - i, None] * g
for k in range(6):                                # cuts and the end card
    put(thump(44 if k in (0, 5) else 50, 0.9), k * SL, 1.0 if k in (0, 5) else 0.8)
for b in range(1, 8):                              # footfalls under CARRY
    put(thump(70, 0.25, 0.35), b * BEAT)
for b in range(1, 8):                              # the press bears in under PRESSURE
    put(thump(38, 0.5, 0.3), SL + b * BEAT)
mix = bed + fx * 0.28

vo = np.zeros((n, 2)); duck = np.ones(n)
for k, f in enumerate(sorted(glob.glob('vo/0*.wav'))):
    v, vsr = sf.read(f)
    if v.ndim == 1: v = np.stack([v, v], 1)
    assert vsr == SR
    s = int((k * SL + R.VO_AT[k]) * SR); e = min(n, s + len(v))
    vo[s:e] += v[:e - s]
    env = np.zeros(n); env[s:e] = 1
    w = np.hanning(int(0.3 * SR)); duck = np.minimum(duck, 1 - 0.55 * np.convolve(env, w / w.sum(), 'same'))
vir = rng.normal(0, 1, (int(0.9 * SR), 2)) * np.exp(-np.arange(int(0.9 * SR)) / (0.2 * SR))[:, None]; vir /= np.abs(vir).sum(0) * 0.25
vo = vo + 0.12 * np.stack([fftconvolve(vo[:, c], vir[:, c])[:n] for c in range(2)], 1)
mix = mix * duck[:, None] * 0.6 + vo / np.abs(vo).max() * 0.9
fade = int(0.25 * SR); mix[-fade:] *= np.linspace(1, 0.35, fade)[:, None]   # tail eases into the opening hit
sf.write('audio_raw.wav', np.clip(mix, -1, 1).astype(np.float32), SR)

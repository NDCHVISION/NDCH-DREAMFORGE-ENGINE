"""MOTICLIPS 002 audio (v2): Gold Frame bed (from 71.54 s), sub hits on the cuts, foley, house narrator lines.
Writes audio_raw.wav (48 kHz stereo); loudness is set afterwards with ffmpeg (-14 LUFS, -1.5 dBTP)."""
import os, subprocess, numpy as np
from render import ART, B, HIT, C1, C2, C3, C4, C5, EMB, TOTAL, LINES

SR = 48000
N = int(TOTAL * SR)


def load(path, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', path]
    if dur: cmd += ['-t', str(dur)]
    cmd += ['-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return a.reshape(-1, 2).copy()


def place(buf, clip, t, gain=1.0):
    i = int(t * SR); j = min(N, i + len(clip))
    if j > i: buf[i:j] += clip[:j - i] * gain


def db(x): return 10 ** (x / 20)


mix = np.zeros((N, 2), np.float32)

# music bed
mus = np.zeros((N, 2), np.float32)                       # four beats (one bar) come out at the C4 bar line
xf = int(0.03 * SR); m1 = load('music/gold-frame.mp3', 71.54, C4 + 0.03); m2 = load('music/gold-frame.mp3', 71.54 + C4 + 4 * B, TOTAL - C4 + 0.1)
m1[-xf:] *= np.linspace(1, 0, xf)[:, None]; m2[:xf] *= np.linspace(0, 1, xf)[:, None]
place(mus, m1, 0); place(mus, m2, C4)
env = np.ones(N, np.float32)
fade_out = int(0.5 * SR); env[-fade_out:] = np.linspace(1, 0, fade_out)            # loop seam
# duck under each narrator line (-7 dB, 80 ms attack, 250 ms release)
vo_clips = []
for k, (t0, _, _) in enumerate(LINES):
    v = load(f'vo/0{k + 1}.wav'); vo_clips.append((t0, v))
    a, b = int(t0 * SR), int((t0 + len(v) / SR) * SR)
    d = np.ones(N, np.float32); d[a:b] = db(-7)
    env = np.minimum(env, d)
k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, 'same').astype(np.float32)
mix += mus * env[:, None] * db(-2)

# narrator
for t0, v in vo_clips: place(mix, v, t0, db(0))

# sub hits on the shatter, each cut and the emblem
t = np.arange(int(1.2 * SR)) / SR
sub = (np.sin(2 * np.pi * 46 * t * (1 - 0.15 * t)) * np.exp(-t / 0.35)).astype(np.float32)
sub = np.stack([sub, sub], 1)
for tt, g in [(HIT, -1), (C1, -8), (C2, -6), (C3, -5), (C4, -3), (EMB, -4)]: place(mix, sub, tt, db(g))

# foley (Stable Audio Open on the free lane when it delivered; synthesised fallbacks otherwise)
rng = np.random.default_rng(7)


def synth_shatter():
    n = int(1.6 * SR); x = rng.normal(0, 1, n).astype(np.float32)
    e = np.exp(-np.arange(n) / (0.05 * SR)) + 0.25 * np.exp(-np.arange(n) / (0.4 * SR))
    clicks = np.zeros(n, np.float32)
    for _ in range(40):
        p = int(rng.uniform(0.02, 1.4) * SR); clicks[p:p + 200] += rng.normal(0, 1, 200) * np.exp(-np.arange(200) / 30) * rng.uniform(0.2, 0.8)
    from numpy.fft import rfft, irfft
    X = rfft(x * e); f = np.fft.rfftfreq(n, 1 / SR); X *= np.clip((f - 1500) / 3000, 0, 1); y = irfft(X, n) + clicks
    y = y / np.max(np.abs(y)) * 0.8; return np.stack([y, y * 0.92], 1)


def foley(name, fallback):
    p = f'{ART}/build/foley/{name}.wav'
    if os.path.exists(p): return load(p)
    return fallback() if fallback else None


shatter = foley('sfx_shatter', synth_shatter)
place(mix, shatter, HIT - 0.02, db(-4))
for name, tt, g in [('sfx_shards', C1 - 0.05, -14), ('sfx_rain', C1, -24), ('sfx_gold', C2 + 0.2, -16),
                    ('sfx_steps', C4 + 0.1, -16), ('sfx_bell', EMB - 0.02, -10)]:
    c = foley(name, None)
    if c is not None:
        if name == 'sfx_rain': c = c[:int((C2 - C1) * SR)]
        if name == 'sfx_steps': c = c[:int((C5 + 0.8 - C4) * SR)]
        if len(c) > 2000: c[-2000:] *= np.linspace(1, 0, 2000)[:, None]
        place(mix, c, tt, db(g))

mix[-int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR))[:, None]
pk = np.max(np.abs(mix)); mix = mix / pk * 0.89
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', 'audio_raw.wav'],
               input=mix.astype(np.float32).tobytes(), check=True)
print('audio_raw.wav', N / SR, 's')

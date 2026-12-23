"""MOTICLIPS 002 audio (v4): Gold Frame bed (from 71.54 s), sub hits on the cuts, foley, house narrator lines.
Writes audio_raw.wav (48 kHz stereo); loudness is set afterwards with ffmpeg (-14 LUFS, -1.5 dBTP)."""
import os, subprocess, numpy as np
import pour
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


def _norm(x, pan=0.0):
    x = x / (np.max(np.abs(x)) + 1e-9); return np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1).astype(np.float32)


def _band(n, lo, hi):
    f = np.fft.rfftfreq(n, 1 / SR); X = np.fft.rfft(rng.normal(0, 1, n))
    return np.fft.irfft(X * (1 / (1 + (lo / np.maximum(f, 1)) ** 6)) * (1 / (1 + (f / hi) ** 6)), n)


def synth_shards():
    """pieces set down on wood: fired-clay ticks, each a few inharmonic partials over a soft knock"""
    n = int(2.6 * SR); o = np.zeros(n)
    for at, g in ((0.05, 1.0), (0.32, 0.5), (0.95, 0.8), (1.55, 0.6), (2.0, 0.45)):
        m = int(0.28 * SR); tt = np.arange(m) / SR; f0 = rng.uniform(1700, 2600)
        s = sum(a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt * d) for r, a, d in ((1, .8, 38), (1.53, .5, 55), (2.31, .35, 80)))
        s += 0.7 * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 60); s[:int(.004 * SR)] += _band(m, 2500, 9000)[:int(.004 * SR)] * 2
        i = int(at * SR); o[i:i + m] += (s * g)[:n - i]
    return _norm(o, 0.25)


def synth_gold():
    """dry powder falling on clay"""
    n = int((C3 - C2 - 0.05) * SR); tt = np.arange(n) / SR
    grains = np.convolve((rng.random(n) < 0.02) * rng.normal(0, 1, n), np.exp(-np.arange(60) / 9), 'same')
    x = _band(n, 3500, 11000) * 0.5 / 0.4 + grains * 0.8
    x = x / np.abs(x).max() * np.interp(tt, [0, .2, tt[-1] - .4, tt[-1]], [0, 1, .8, 0]) * np.array([pour.flow(v - .12) for v in tt[::480]]).repeat(480)[:n] / 1.33
    for at in pour.TAPS:                                       # a fingertip on bamboo, on the beat
        m = int(.09 * SR); u = np.arange(m) / SR; i = int(at * SR)
        k = (np.sin(2 * np.pi * 620 * u) * np.exp(-u * 95) + .6 * np.sin(2 * np.pi * 1480 * u) * np.exp(-u * 150)) * .9
        x[i:i + m] += k[:max(0, n - i)]
    return _norm(x)


def synth_steps():
    """low wind, with slow steps on grit"""
    n = int((C5 + 0.8 - C4) * SR); tt = np.arange(n) / SR
    o = _band(n, 90, 520); o = o / np.max(np.abs(o)) * (0.45 + 0.2 * np.sin(2 * np.pi * 0.4 * tt)) * np.interp(tt, [0, .3, tt[-1] - .5, tt[-1]], [0, 1, 1, 0])
    for at in (0.35, 1.45, 2.5):
        m = int(0.30 * SR); u = np.arange(m) / SR; i = int(at * SR)
        s = np.sin(2 * np.pi * 70 * u) * np.exp(-u * 28) * 0.9 + _band(m, 700, 5000) / 0.3 * np.interp(u, [0, .02, .12, .3], [0, 1, .4, 0]) * 0.35
        o[i:i + m] += s[:max(0, n - i)]
    return _norm(o)


SYNTH = {'sfx_shards': synth_shards, 'sfx_gold': synth_gold, 'sfx_steps': synth_steps}


def foley(name, fallback):
    p = f'{ART}/build/foley/{name}.wav'
    if os.path.exists(p): return load(p)
    return fallback() if fallback else None


shatter = foley('sfx_shatter', synth_shatter)
place(mix, shatter, HIT - 0.02, db(-4))
for name, tt, g in [('sfx_shards', C1 + 0.02, -5), ('sfx_rain', C1, -24), ('sfx_gold', C2, -9),
                    ('sfx_steps', C4 + 0.1, -6), ('sfx_bell', EMB - 0.02, -10)]:
    c = foley(name, SYNTH.get(name))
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

"""THE RECALL S4-S7 motion reel: the sound (generic, from S1 v10; per-season events from reel_cfg.json).

Bed: Anansesem (The Recall) (anansesem.wav, the creator's chosen Suno take), its opening joined on a beat to its own ending so the final
chord blooms on the end card. Narrator: the ten lines (release vo-recall-s1), the bed ducked under each.
Sound design, all synthesised here (nothing licensed):
  - a low sub thump on every cut, so each cut lands as a step in the climb
  - an upward air whoosh on the two climbing transitions (1>2, 2>3) and a falling one into the wrong turn (4>5)
  - a shatter as the stillness of THE PLUMB breaks into THE STORM (6>7), then wind and gusts that drop away
    once he holds the thread
  - in THE WEB a soft glass tick, in key (Bb major), as each new strand is laid
  - a breath of air as the end card lands
Writes audio_raw.wav (48 kHz stereo); the loudness pass is in the README run steps.
"""
import json, numpy as np, soundfile as sf, librosa

SR = 48000
tl = json.load(open('timeline.json'))
N0 = int(tl['total'] * SR)
N = N0 + int(0.8 * SR)                 # v2: a tail past the end, wrapped onto the start so the loop has no seam
rng = np.random.default_rng(7)


def place(buf, x, t, gain=1.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0          # a start before zero is clipped (the hook's narration can begin a hair early)
    if i >= len(buf) or len(x) == 0: return
    x = x[:len(buf) - i]
    buf[i:i + len(x)] += x * gain


# --- bed
m, _ = librosa.load('anansesem.wav', sr=SR, mono=False)
m = m.T if m.ndim == 2 else np.stack([m, m], 1)
on = librosa.onset.onset_detect(y=m.mean(1), sr=SR, units='time')
join_to = tl['join_to']                                          # a beat of the ending's steady grid
hs = int(tl['head_start'] * SR)
ja = int(tl['join_at'] * SR); jt = int(join_to * SR); xf = int(0.04 * SR)
head = m[hs:hs + ja + xf].copy(); tail = m[jt - xf: jt - xf + (N - ja) + xf].copy()
fade = np.linspace(0, 1, 2 * xf)[:, None]
bed = np.zeros((N, 2), np.float32)
bed[:ja + xf] = head[:ja + xf]
seg = tail[: N - (ja - xf)]
bed[ja - xf: ja - xf + len(seg)] = bed[ja - xf: ja - xf + len(seg)] * np.r_[1 - fade, np.zeros((len(seg) - 2 * xf, 1))] + \
    seg * np.r_[fade, np.ones((len(seg) - 2 * xf, 1))]
# the take ends on the chord's decay; the loop needs the last 0.5 s to sink to nothing
k = int(0.5 * SR); bed[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
bed *= 10 ** (-3 / 20)

# --- narrator, and the duck under it
vo = np.zeros((N, 2), np.float32); duck = np.zeros(N, np.float32)
for f, at, (a, b) in zip(tl['vo'], tl['vo_at'], tl['speech']):
    if at is None: continue
    y, _ = librosa.load(f, sr=SR, mono=True)
    place(vo, np.stack([y, y], 1), at)
    i0, i1 = int((at + a - 0.12) * SR), int((at + b + 0.25) * SR)
    duck[max(0, i0):i1] = 1
duck = np.convolve(duck, np.hanning(int(0.25 * SR)) / (0.125 * SR), 'same').clip(0, 1)
bed *= (1 - duck * (1 - 10 ** (-7 / 20)))[:, None]


# --- sound design
def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-4), 1) * np.exp(-np.maximum(t - a, 0) / d)


def thump(f0=48, dur=0.6):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (1 + 1.2 * np.exp(-t / 0.03))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.004, 0.16)
    return np.stack([x, x], 1)


def noise_band(dur, lo, hi, a, d, rise=None):
    n = int(dur * SR); x = rng.standard_normal(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0
    x = np.fft.irfft(X, n)
    e = env(n, a, d) if rise is None else rise
    x = x / (abs(x).max() + 1e-9) * e
    return np.stack([x, np.roll(x, 37)], 1)


def whoosh(dur=0.7, up=True):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    shape = np.sin(np.pi * t) ** 2
    out = np.zeros(n)
    for k in range(6):                      # a swept band: up for climbing, down for the fall
        lo = 300 * (2 ** (k * 0.5)) * (1 + (t if up else 1 - t))
        seg = rng.standard_normal(n)
        b = np.convolve(seg, np.ones(8) / 8, 'same') - np.convolve(seg, np.ones(64) / 64, 'same')
        out += b * shape * (0.6 ** k)
    out = out / (abs(out).max() + 1e-9) * shape
    return np.stack([out, np.roll(out, 53)], 1)


def tick(freq, dur=0.9):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * freq * h * t) * g for h, g in [(1, 1), (2.76, 0.35), (5.4, 0.12)]) * env(n, 0.002, 0.25)
    return np.stack([x * 0.9, x], 1)


fx = np.zeros((N, 2), np.float32)
S, D = tl['starts'], tl['durs']
cfg = json.load(open('reel_cfg.json'))
OFF = 1 if 'cold' in cfg else 0
JOINS = ([cfg['cold']['join']] if OFF else []) + cfg['joins']
cfg['hits'] = [[h[0] + OFF, h[1]] for h in cfg.get('hits', [])]
if 'valley' in cfg: cfg['valley'] += OFF
if OFF: cfg['drone'] = [cfg['drone'][cfg['cold']['slide']]] + cfg['drone']
for i in range(1, len(S)):
    place(fx, thump(), S[i], 0.45)
    kind = JOINS[i - 1][0]
    if kind in ('whip_up', 'whip_left', 'whip_right'): place(fx, whoosh(0.7, True), S[i] - 0.42, 0.10)
    if kind in ('whip_down', 'drop'): place(fx, whoosh(0.7, False), S[i] - 0.40, 0.10)
    if kind == 'flash': place(fx, noise_band(1.2, 400, 9000, 0.35, 0.25), S[i] - 0.45, 0.07)
    if kind == 'ripple': place(fx, noise_band(1.0, 150, 1500, 0.3, 0.3), S[i] - 0.4, 0.09)
    if kind == 'wing': place(fx, noise_band(0.5, 120, 1800, 0.12, 0.13), S[i] - 0.30, 0.2); place(fx, thump(45, 0.6), S[i], 0.4)
    if kind == 'dawn': place(fx, noise_band(1.2, 200, 2600, 0.5, 0.35), S[i] - 0.5, 0.05)
    if kind == 'jaws': J_ = S[i] - JOINS[i - 1][1] * 0.04; place(fx, noise_band(0.16, 900, 7000, 0.001, 0.03) + 0.9 * noise_band(0.16, 150, 900, 0.001, 0.06), J_, 0.62); place(fx, thump(42, 0.9), J_, 0.6)
    if kind == 'horizon': place(fx, noise_band(1.3, 200, 2400, 0.6, 0.35), S[i] - 0.35, 0.05)
    if kind == 'iris': place(fx, noise_band(0.25, 2000, 9000, 0.002, 0.05), S[i] - 0.05, 0.12)
place(fx, thump(40, 1.2), tl['end_card'], 0.55)
place(fx, noise_band(2.5, 200, 6000, 0.6, 0.9), tl['end_card'] - 0.3, 0.05)
# the suck-out before each impact, the impact's sub drop, and the valley (v2.3, v2.4)
for h in cfg.get('hits', []):
    h_ = S[h[0]] + h[1]
    a = int((h_ - 0.6) * SR); b = int(h_ * SR)
    bed[a:b] *= np.linspace(1, 10 ** (-14 / 20), b - a)[:, None]
    place(fx, thump(35, 1.4), h_, 0.62)
if 'valley' in cfg:
    v = cfg['valley']; a = int(S[v] * SR); b = int((S[v] + D[v]) * SR); vr = int(0.8 * SR); bed[a:a + vr] *= np.linspace(1, 10 ** (-13 / 20), vr)[:, None]; bed[a + vr:b] *= 10 ** (-13 / 20)
DRONE = cfg['drone']
lvl = np.zeros(N, np.float32)
for i in range(len(S)):
    a = int(S[i] * SR); b = min(N, int((S[i] + D[i]) * SR)); lvl[a:b] = DRONE[i]
lvl[int((S[-1] + D[-1]) * SR):] = DRONE[-1]
lvl = np.convolve(lvl, np.ones(int(0.6 * SR)) / int(0.6 * SR), mode='same')
tt = np.arange(N) / SR
dr = (np.sin(2 * np.pi * 58.27 * tt) * 0.7 + np.sin(2 * np.pi * 29.135 * tt) * 0.5 + np.sin(2 * np.pi * 87.31 * tt) * 0.18)
dr *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.31 * tt)
drone = (dr * lvl * 0.10).astype(np.float32)
fx += np.stack([drone, drone], 1)
CAMS_ = ([cfg['cold'].get('cam', {})] if OFF else []) + cfg['cams']      # a cut inside a scene gets its thump only where the camera really cuts
if any('moves' in c for c in CAMS_): tl['subcuts'] = [S[i] + mv[0] for i, c in enumerate(CAMS_) for mv in c.get('moves', []) if mv[0] > 0 and mv[2] != ([m for m in c['moves'] if m[0] < mv[0]] or [[0, 0, 0, 0]])[-1][3]]
for c in tl.get('subcuts', []):
    place(fx, thump(52, 0.45), c, 0.34)
for sl, a_, b_, db, *ed in cfg.get('swell', []):                               # [slide, from s, to s, dB]: the bed's own shape, eased 0.6 s at each edge
    x0, x1 = S[sl + OFF] + a_, S[sl + OFF] + b_; e0, e1 = ed or (0.6, 0.6); w_ = np.clip(np.minimum((tt - x0) / e0, (x1 - tt) / e1), 0, 1)
    bed *= (10 ** (db * w_ / 20))[:, None].astype(np.float32)
# v3: a darker bed (the flute's top end rolled off), and silence under the closing question
from scipy.signal import butter, sosfilt
bed = sosfilt(butter(2, 2600, 'low', fs=SR, output='sos'), bed, axis=0).astype(np.float32) * 10 ** (-1.5 / 20)
yq, _ = librosa.load(tl['vo'][-1], sr=SR, mono=True)
iv = librosa.effects.split(yq, top_db=38, frame_length=2048, hop_length=256)
gaps = [(iv[k + 1][0] - iv[k][1], iv[k + 1][0]) for k in range(len(iv) - 1)]
if gaps:
    q = tl['vo_at'][-1] + max(gaps)[1] / SR
    a_ = int((q - 0.5) * SR); b_ = int((q + 0.05) * SR)
    bed[a_:b_] *= np.linspace(1, 10 ** (-24 / 20), b_ - a_)[:, None]; bed[b_:] *= 10 ** (-24 / 20)
    # the loop: under the question the bed is swapped for the music that leads into frame one in the take itself,
    # and swells back after the last word, so the last sample and the first are neighbours (LOOPING.md)
    LEAD = min(tl['head_start'], tl['total'] - q - 0.1); n_ = int(LEAD * SR); e_ = tl['vo_at'][-1] + tl['speech'][-1][1]
    lead = sosfilt(butter(2, 2600, 'low', fs=SR, output='sos'), m[hs - n_:hs], axis=0) * 10 ** (-4.5 / 20)
    x_ = int(0.25 * SR); lead[:x_] *= np.linspace(0, 1, x_)[:, None]
    tl_ = np.arange(N0 - n_, N0) / SR; g_ = np.clip((tl_ - (e_ - 0.05)) / 0.7, 0, 1); lead *= (10 ** ((-24 + 24 * g_) / 20))[:, None]
    bed[N0 - n_ - x_:N0 - n_] *= np.linspace(1, 0, x_)[:, None]; bed[N0 - n_:] = 0; bed[N0 - n_:N0] = lead
    place(fx, thump(32, 1.6), q - 0.05, 0.5)
def crunch(dur=0.5):
    out = np.zeros(int(dur * SR))
    for k in range(14):
        g = noise_band(0.05, 200, 3500, 0.001, 0.015)[:, 0]; p = int(rng.uniform(0, dur - 0.06) * SR); out[p:p + len(g)] += g * rng.uniform(0.4, 1)
    return np.stack([out, out], 1)
def splash():
    return noise_band(1.4, 150, 5000, 0.01, 0.35)
def bubbles(dur=2.0):
    out = np.zeros(int(dur * SR)); tt_ = np.arange(int(0.07 * SR)) / SR
    for k in range(22):
        f0 = rng.uniform(500, 1400); b = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 3 * tt_ / 0.07)) / SR) * np.exp(-tt_ / 0.02)
        p = int(rng.uniform(0, dur - 0.08) * SR); out[p:p + len(b)] += b * rng.uniform(0.3, 1)
    return np.stack([out, np.roll(out, 61)], 1)
FOLEY = {'crunch': (crunch, 0.16), 'splash': (splash, 0.2), 'bubbles': (bubbles, 0.08), 'wind': (lambda: noise_band(2.5, 120, 1500, 0.5, 1.2), 0.1), 'leap': (lambda: whoosh(0.6, True), 0.16), 'land': (lambda: thump(60, 0.5), 0.5), 'hit': (lambda: thump(38, 1.2), 0.62), 'plunge': (splash, 0.62),
         'boom': (lambda: thump(33, 1.7), 0.95), 'snap': (lambda: noise_band(0.16, 900, 7000, 0.001, 0.03) + 0.8 * noise_band(0.16, 180, 900, 0.001, 0.05), 0.5),
         'rustle': (lambda: noise_band(0.95, 1800, 9000, 0.05, 0.4), 0.13), 'wing': (lambda: noise_band(0.5, 120, 1800, 0.12, 0.13), 0.22), 'gulp': (lambda: thump(95, 0.13), 0.22)}
for sl, off_, kind in cfg.get('foley', []):
    fn, g = FOLEY[kind]; place(fx, fn(), S[sl + OFF] + off_, g)
mix = bed + vo + fx
tail = mix[N0:].copy(); tail *= np.linspace(1, 0, len(tail))[:, None] ** 2
mix = mix[:N0]; mix[:len(tail)] += tail
mix /= max(1.0, abs(mix).max() / 0.95)
sf.write('audio_raw.wav', mix.astype(np.float32), SR, subtype='FLOAT')
print(f'audio_raw.wav {N / SR:.2f} s, join {tl["join_at"]:.2f} s -> take {join_to:.2f} s')

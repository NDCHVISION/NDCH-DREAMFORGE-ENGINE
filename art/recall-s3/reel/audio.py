"""THE RECALL S3 motion reel: the sound (bed, narrator, and the sound design for THE SIX).

Bed: Anansesem (The Recall) (anansesem.wav, the creator's chosen Suno take), its opening joined on a beat to its own ending so the final
chord blooms on the end card. Narrator: the ten lines (release vo-recall-s2), the bed ducked under each.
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
N = N0 + int(0.8 * SR)
rng = np.random.default_rng(7)


def place(buf, x, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    if i < 0: x = x[-i:]; i = 0                    # v2.4: a sound that starts before the story starts is clipped, not lost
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
    if False and f == tl['vo'][-1]:
        # (v2.4: off) v4: X's question ('Who caught you when you fell?') is held back and spoken over the end card
        k = int(4.2 * SR); q = y[k:].copy(); y = y[:k].copy()
        y[-int(0.08 * SR):] *= np.linspace(1, 0, int(0.08 * SR)); q[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
        qat = tl['end_card'] + 0.9 - (4.427 - 4.2)
        place(vo, np.stack([q, q], 1), qat)
        duck[int((qat + 0.1) * SR):int((qat + 2.1) * SR)] = 1
        b = 4.016
    if at < 0:                                    # v2.4: line I starts under the cold open (placed after the cold open is joined)
        early = (np.stack([y, y], 1), at); duck[:int((at + b + 0.25) * SR)] = 1; continue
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
for i in range(1, len(S)):
    place(fx, thump(), S[i], 0.42)
place(fx, thump(40, 1.2), tl['end_card'], 0.55)
# v2.5: the four action peaks land on a sunk bed: fish strike (III), blade cut (VI), falcon (VII), the fall (VIII)
for i_ in (2, 5, 6, 7):
    a_ = int((S[i_] - 0.6) * SR); b_ = int(S[i_] * SR)
    if a_ > 0: bed[a_:b_] *= np.linspace(1, 10 ** (-14 / 20), b_ - a_)[:, None]
    place(fx, thump(34, 1.3), S[i_], 0.7)
beat = tl['beat']
def lt(i, frac):
    a0, a1 = tl['speech'][i]; return tl['vo_at'][i] + a0 + (a1 - a0) * frac
# I: a glass tick in key (Bb) as each son's glint lands, the roll call
notes = [698.5, 932.3, 1174.7, 1396.9, 1174.7, 1864.7]
t0, t1 = lt(0, 0.05), lt(0, 0.36)
for k in range(6): place(fx, tick(notes[k]), t0 + (t1 - t0) * k / 5, 0.04)
# whooshes: down into the river (2), off the road (4), the fall (7); up into the sky (6) and to the moon (9)
for i in (2, 4, 7): place(fx, whoosh(0.7, False), S[i] - 0.40, 0.10)
for i in (6, 9): place(fx, whoosh(0.75, True), S[i] - 0.42, 0.10)
# III: the fish breaks the surface: water roar swelling under the line, then the jaws: a gulp and black
n = int(D[2] * SR); t = np.arange(n) / SR
place(fx, noise_band(D[2], 200, 7000, 0.3, 99, rise=np.clip((t - 0.15 * D[2]) / 1.2, 0, 1) * np.clip((D[2] - t) / 0.15, 0, 1)), S[2], 0.07)
place(fx, thump(32, 1.6), S[3] - 0.02, 0.85)
place(fx, noise_band(0.35, 60, 600, 0.004, 0.10), S[3] - 0.05, 0.25)
# V: the river pours: a deep rush, then the flare into VI
n = int(D[4] * SR); t = np.arange(n) / SR
place(fx, noise_band(D[4], 80, 1800, 0.4, 99, rise=np.minimum(t / 0.4, 1) * np.clip((D[4] - t) / 0.3, 0, 1)), S[4], 0.09)
n = int(1.0 * SR); t = np.arange(n) / SR
place(fx, noise_band(1.0, 3000, 14000, 0.5, 99, rise=np.sin(np.pi * t / 1.0) ** 2), S[5] - 0.5, 0.06)
# VII: wind in the falcon's climb, a wingbeat on every second beat
n = int(D[6] * SR); t = np.arange(n) / SR
place(fx, noise_band(D[6], 100, 1200, 0.5, 99, rise=np.minimum(t / 0.5, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t) ** 2)), S[6], 0.08)
for k in range(int(D[6] / (2 * beat))):
    place(fx, noise_band(0.3, 80, 700, 0.05, 0.12), S[6] + 0.19 + 2 * k * beat, 0.10)
# VIII: falling air, then the landing: a sub boom, a body thud and a cascade of dust
land = tl['vo_at'][7] + tl['speech'][7][0] + 0.95 * (tl['speech'][7][1] - tl['speech'][7][0])   # the word 'land' (render.py LAND)
n = int((land - S[7]) * SR); t = np.arange(n) / SR
place(fx, noise_band(land - S[7], 150, 2500, 0.3, 99, rise=np.minimum(t / 0.3, 1) * (t / t[-1]) ** 1.5), S[7], 0.10)
place(fx, thump(30, 2.0), land, 0.9)
place(fx, noise_band(0.5, 80, 900, 0.003, 0.12), land, 0.2)
for k in range(10):
    place(fx, noise_band(0.12, 2500, 12000, 0.001, 0.04), land + 0.06 + k * 0.06 + rng.uniform(0, 0.04), 0.04)
# IX: the light hums, a soft shimmer rising
n = int(D[8] * SR); t = np.arange(n) / SR
place(fx, noise_band(D[8], 4000, 14000, 0.6, 99, rise=np.minimum(t / 0.8, 1) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.77 * t) ** 2) * np.clip((D[8] - t) / 0.5, 0, 1)), S[8], 0.03)
for k, f in enumerate([1174.7, 1396.9, 1864.7]):
    place(fx, tick(f, 1.6), S[9] + 0.2 + k * 0.14, 0.03)
place(fx, noise_band(2.5, 200, 6000, 0.6, 0.9), tl['end_card'] - 0.3, 0.05)

VALLEY = [1, 9]
venv = np.ones(N, np.float32)
for i in VALLEY:
    a = int(S[i] * SR); b = min(N, int((S[i] + D[i]) * SR)); venv[a:b] = 10 ** (-5 / 20)
venv = np.convolve(venv, np.ones(int(0.4 * SR)) / int(0.4 * SR), mode='same')
bed *= venv[:, None]
DRONE = [0.5, 0.35, 1.0, 0.8, 0.9, 0.7, 1.0, 0.9, 0.5, 0.45]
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
for c in tl.get('subcuts', []):
    place(fx, thump(52, 0.45), c, 0.26)
mix = bed + vo + fx
tail = mix[N0:].copy(); tail *= np.linspace(1, 0, len(tail))[:, None] ** 2
mix = mix[:N0]; mix[:len(tail)] += tail
fo = int(0.5 * SR); mix[-fo:] *= np.linspace(1, 0.35, fo)[:, None]       # the last note leans out, the wrapped tail carries it into frame one
mix[:int(0.03 * SR)] *= np.linspace(0.6, 1, int(0.03 * SR))[:, None]
# the cold open (render.py COLD = 1.4 s): the fish breaks the water at full speed and the jaws shut on a deep gulp, then the story
COLD = 1.4
c = np.zeros((int(COLD * SR), 2), np.float32)
n = int(1.15 * SR); t = np.arange(n) / SR
place(c, noise_band(1.15, 150, 9000, 0.02, 99, rise=np.minimum(t / 0.05, 1) * np.exp(-t / 0.9)), 0.0, 0.16)
place(c, thump(36, 0.9), 0.0, 0.5)
place(c, thump(30, 1.4), 1.12, 0.95)
place(c, noise_band(0.3, 60, 500, 0.004, 0.09), 1.10, 0.3)
mix = np.concatenate([c, mix])
if 'early' in globals(): place(mix, early[0], COLD + early[1])     # the opening line rides the cold open (VO stem gain matches the story's)
mix /= max(1.0, abs(mix).max() / 0.95)
sf.write('audio_raw.wav', mix.astype(np.float32), SR, subtype='FLOAT')
print(f'audio_raw.wav {N / SR:.2f} s, join {tl["join_at"]:.2f} s -> take {join_to:.2f} s')

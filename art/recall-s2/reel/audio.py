"""THE RECALL S2 motion reel: the sound.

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
N = N0 + int(0.8 * SR)                 # v2: a tail past the end, wrapped onto the start so the loop has no seam
rng = np.random.default_rng(7)


def place(buf, x, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf): return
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
for i in range(1, len(S)):
    place(fx, thump(), S[i], 0.42)
place(fx, thump(40, 1.2), tl['end_card'], 0.55)
# I: the light pouring in: a soft high shimmer under the line
n = int(D[0] * SR); t = np.arange(n) / SR
place(fx, noise_band(D[0], 4000, 14000, 0.6, 99, rise=np.minimum(t / 0.6, 1) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.77 * t) ** 2) * np.clip((D[0] - t) / 0.5, 0, 1)), S[0], 0.03)
# whooshes: up the tree (3>4) and up the line of light (7>8); down with the slip (4>5) and the drop (8>9)
for i in (3, 7): place(fx, whoosh(0.75, True), S[i] - 0.42, 0.10)
for i in (4, 8): place(fx, whoosh(0.7, False), S[i] - 0.40, 0.10)
# IV: the pot knocking against his body on the swing, and feet scraping the bark on the beat
beat = tl['beat']
for k in range(int(D[3] / beat)):
    place(fx, noise_band(0.16, 900, 6000, 0.002, 0.05), S[3] + 0.19 + k * beat, 0.05)
# V: the fall: rushing air, then the landing thud into silence
n = int(D[4] * SR); t = np.arange(n) / SR
place(fx, noise_band(D[4], 150, 2500, 0.3, 99, rise=np.minimum(t / 0.3, 1) * np.clip((D[4] - t) / 0.2, 0, 1)), S[4], 0.10)
place(fx, thump(36, 1.4), S[5], 0.7)
place(fx, noise_band(0.5, 80, 900, 0.003, 0.12), S[5], 0.18)
# VII: a glass tick in key as each pulse of light reaches the father
notes = [698.5, 932.3, 1174.7, 932.3, 1396.9, 1174.7, 932.3, 1174.7, 1396.9, 1864.7]
for k in range(int(D[6] / beat)):
    place(fx, tick(notes[k % len(notes)]), S[6] + 0.19 + k * beat + beat * 0.85, 0.035)
# IX: the pot breaks: a shatter, a sub boom, a cascade of bright fragments
place(fx, noise_band(1.1, 1600, 13000, 0.001, 0.22), S[8] - 0.01, 0.95)
place(fx, noise_band(0.5, 400, 3500, 0.001, 0.12), S[8], 0.7)
place(fx, thump(30, 2.0), S[8], 1.25)
place(fx, thump(44, 0.9), S[8], 0.8)
for k in range(14):
    place(fx, noise_band(0.1, 3000, 15000, 0.001, 0.03), S[8] + 0.05 + k * 0.05 + rng.uniform(0, 0.04), 0.06)
for k, f in enumerate([1174.7, 1396.9, 1864.7, 2349.3]):
    place(fx, tick(f, 1.6), S[8] + 0.25 + k * 0.12, 0.03)
# VIII: wind at the top of the tree
n = int(D[7] * SR); t = np.arange(n) / SR
place(fx, noise_band(D[7], 100, 1200, 0.5, 99, rise=np.minimum(t / 0.5, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t) ** 2)), S[7], 0.08)
place(fx, noise_band(2.5, 200, 6000, 0.6, 0.9), tl['end_card'] - 0.3, 0.05)

# v2.1: the valleys breathe: the music sinks 5 dB under the lines that land the meaning
VALLEY = tl.get('valleys', [5, 9])
venv = np.ones(N, np.float32)
for i in VALLEY:
    a = int(S[i] * SR); b = min(N, int((S[i] + D[i]) * SR)); venv[a:b] = 10 ** (-8 / 20)
venv = np.convolve(venv, np.ones(int(0.4 * SR)) / int(0.4 * SR), mode='same')
bed *= venv[:, None]
# v2.3: the suck-out: the bed sinks 14 dB over the 0.6 s before each impact, so the hit lands on near-silence
for i_ in [8]:
    a = int((S[i_] - 0.6) * SR); b = int(S[i_] * SR)
    bed[a:b] *= np.linspace(1, 10 ** (-14 / 20), b - a)[:, None]
# v2 template: a dark sub drone under the bed (Bb, the song's key) that swells into the peaks and drops in the valleys,
# and a low hit on every re-frame, so the dynamics follow the story instead of sitting flat
DRONE = tl.get('drone', [0.55, 0.45, 0.6, 0.8, 1.0, 0.25, 0.4, 0.75, 1.0, 0.5])
lvl = np.zeros(N, np.float32)
for i in range(len(S)):
    a = int(S[i] * SR); b = min(N, int((S[i] + D[i]) * SR)); lvl[a:b] = DRONE[i]
lvl[int(S[-1] * SR + D[-1] * SR):] = DRONE[-1]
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
fo = int(0.5 * SR); mix[-fo:] *= np.linspace(1, 0.35, fo)[:, None]       # the last note leans out, the wrapped tail carries it into frame one                      # the chord's tail plays under the first beat of the next loop
mix[:int(0.03 * SR)] *= np.linspace(0.6, 1, int(0.03 * SR))[:, None]
mix /= max(1.0, abs(mix).max() / 0.95)
sf.write('audio_raw.wav', mix.astype(np.float32), SR, subtype='FLOAT')
print(f'audio_raw.wav {N / SR:.2f} s, join {tl["join_at"]:.2f} s -> take {join_to:.2f} s')

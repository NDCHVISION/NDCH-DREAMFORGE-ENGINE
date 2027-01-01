"""MOTICLIPS 004 HUNGER WAITS: sound (48 kHz stereo). Music: Basalt Tides (library take, unused before).
v5: its hit at 59.05 s opens the reel on the strike that misses; from 1.5 s the track runs so that its 14.35 s drop IS
the second strike (13.1 s), which has no words. Impact is black and near silent; first light brings the bed back, open. The bed falls to almost nothing on the empty snow and for the held breath.
Voice: house narrator, releases vo-hunger-waits-2 and -3 (both folders copied into one) (Astra 6.3 wording). Every on-screen line is voiced. Foley is synthesised.
python3 audio.py music/basalt-tides.mp3 <vo dir> audio_raw.wav"""
import sys, numpy as np, librosa, soundfile as sf
from scipy.signal import butter, sosfilt
MUS, VOD, OUT = sys.argv[1:4]
SR, T = 48000, 18.7; N = int(SR * T); rng = np.random.default_rng(4); t = np.arange(N) / SR
MI0, RE0, MO0, EA0, LO0, X20, END, DAWN, TITLE = 1.5, 3.5, 5.6, 7.2, 9.85, 12.3, 13.4, 13.8, 16.75
def load(p, off=0, dur=None):
    y, _ = librosa.load(p, sr=SR, mono=False, offset=off, duration=dur); return y if y.ndim > 1 else np.stack([y, y])
def place(b, s, at):
    i = int(at * SR); n = min(s.shape[-1], b.shape[-1] - i)
    if n > 0: b[..., i:i + n] += s[..., :n]
def fade(s, a, b):
    n = s.shape[-1]; e = np.ones(n); na, nb = int(a * SR), int(b * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nb: e[-nb:] = np.linspace(1, 0, nb)
    return s * e
bp = lambda x, lo, hi: sosfilt(butter(4, [lo, hi], 'band', fs=SR, output='sos'), x)
lp = lambda x, f, o=4: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
st = lambda x: np.stack([x, x])
norm = lambda x: x / (np.abs(x).max() + 1e-9)
music = np.zeros((2, N))
place(music, fade(load(MUS, 59.03, MI0 + 0.35), 0.0, 0.35), 0)
place(music, fade(load(MUS, MI0 + 14.35 - X20, T - MI0), 0.25, 0.10), MI0)
g = np.interp(t, [0, MI0 - .05, MI0 + .12, RE0 - .2, RE0 + .6, MO0, MO0 + .5, EA0, X20 - .72, X20 - .52, X20 - .03, X20, END - .02, END + .02, DAWN - .05, DAWN + .5, TITLE, T], [1, 1, .20, .26, .85, .85, .45, .8, 1.0, .04, .04, 1.3, 1.2, .04, .05, .75, .8, .9])
music *= g
vo = np.zeros((2, N))
for n, at in (('d1_this_one_misses', 0.0), ('f2_most_do', 1.90), ('d3_he_doesnt_leave', 3.85), ('d5_he_watches_he_listens', 7.40), ('d6_hunger_knows_how_to_wait', 10.10), ('f7_he_only_needs_one', 14.45)):
    v = load(f'{VOD}/{n}.wav'); v = v[:, int(0.09 * SR):] if n.startswith('d1') else v
    place(vo, fade(v, .003, .03) * .95, at)
env = lp(np.abs(vo).max(0), 6, 2); env = np.clip(env / env.max() * 3, 0, 1); music *= 1 - .55 * env
fx = np.zeros((2, N))
w = norm(lp(rng.standard_normal(N), 520)) * (.6 + .4 * np.sin(2 * np.pi * .19 * t + 1))
wind = w * np.interp(t, [0, MI0, MI0 + .15, RE0, MO0, MO0 + .6, EA0, LO0, X20 - .7, X20 - .52, X20, END, END + .02, DAWN, DAWN + .6, T], [.1, .1, 1.5, 1.1, 1.0, 1.8, 1.0, .6, .5, .05, .05, .3, .0, .1, .45, .4]) * .20
fx += np.stack([wind, np.roll(wind, 1100)])
def burst(gain):                                     # powder explodes: sub thump, soft crunch, long hiss of falling snow
    n = int(1.7 * SR); u = np.arange(n) / SR
    th = np.sin(2 * np.pi * (48 + 45 * np.exp(-u * 18)) * u) * np.exp(-u * 6)
    cr = norm(bp(rng.standard_normal(n), 250, 2200)) * np.exp(-u * 11)
    hs = norm(bp(rng.standard_normal(n), 2500, 9000)) * np.exp(-u * 3.2) * np.clip(u / .04, 0, 1)
    return st(th * 1.0 + cr * .8 + hs * .30) * gain
place(fx, burst(.75), 0); place(fx, burst(1.0), X20)
n = int(.09 * SR); u = np.arange(n) / SR              # the jaws close on nothing: teeth, dry and near
place(fx, st((norm(bp(rng.standard_normal(n), 1400, 7000)) * np.exp(-u * 130) + np.sin(2 * np.pi * 310 * u) * np.exp(-u * 90) * .7) * .85), .35)
for k, at in enumerate((.55, .80, 1.05, 1.32)):       # the hare, going
    n = int(.12 * SR); u = np.arange(n) / SR; q = norm(bp(rng.standard_normal(n), 400, 3000)) * np.exp(-u * 45) * .28 * .72 ** k; place(fx, np.stack([q, q * .25]), at)
def breath(at, gain, d=1.0, out=True):               # the plume: a slow animal exhale
    n = int(d * SR); u = np.arange(n) / n; e = np.sin(np.pi * u ** (.6 if out else 1.6)) ** 1.5
    place(fx, st((norm(bp(rng.standard_normal(n), 300, 1500)) * .7 + norm(bp(rng.standard_normal(n), 90, 260)) * .5) * e * gain), at)
breath(MO0 + .5, .13); breath(MO0 + 1.2, .15, .8); breath(X20 - 1.05, .16, .5, False)
for k in range(46):                                  # snow ticking on fur, close
    a = rng.uniform(EA0, LO0); n = int(.012 * SR); u = np.arange(n) / SR
    s = norm(bp(rng.standard_normal(n), 3000, 9500)) * np.exp(-u * 420) * rng.uniform(.02, .07); p = rng.uniform(.2, .8)
    place(fx, np.stack([s * (1 - p), s * p]) * 1.6, a)
n = int(.22 * SR); u = np.arange(n) / SR             # the twig, far off to the left
tw = (norm(bp(rng.standard_normal(n), 900, 5200)) * np.exp(-u * 95) + .5 * norm(bp(rng.standard_normal(n), 900, 5200)) * np.exp(-np.abs(u - .055) * 160))
place(fx, np.stack([tw * .55, tw * .18]), LO0 - .16)
n = int(1.8 * SR); u = np.arange(n) / SR             # packed snow creaks as the weight goes down
ck = norm(bp(rng.standard_normal(n), 350, 1700)) * (np.sin(2 * np.pi * (13 - 3 * u) * u) > .35) * np.interp(u, [0, .3, 1.5, 1.8], [0, 1, .8, 0])
place(fx, st(ck * .10), LO0 + .5)
n = int(1.3 * SR); u = np.arange(n) / SR
sd = norm(lp(rng.standard_normal(n), 900)) * np.sin(np.pi * u / 1.3) ** 2; place(fx, st(sd * .22), RE0 + .1)   # lying down in powder
n = int(1.1 * SR); u = np.arange(n) / SR              # the miss: a skid in powder, then grains settling on nothing
sk = norm(bp(rng.standard_normal(n), 500, 3800)) * np.exp(-u * 5.5) * np.clip(u / .02, 0, 1); place(fx, np.stack([sk * .34, sk * .16]), MI0 - .02)
n = int(1.2 * SR); u = np.arange(n) / SR              # contact, just out of frame: felt, not shown
place(fx, st((np.sin(2 * np.pi * (44 + 60 * np.exp(-u * 26)) * u) * np.exp(-u * 5) * 1.1 + norm(bp(rng.standard_normal(n), 120, 900)) * np.exp(-u * 20) * .7) * .95), END - .05)
n = int(.55 * SR); rv = burst(.5)[:, :n][:, ::-1]; place(fx, fade(rv, .2, .0), T - .55)                     # swell into the loop
for at, f0, gn in ((DAWN + .45, 620, .16), (DAWN + .78, 560, .12), (DAWN + 2.25, 640, .07)):   # ravens: two low croaks, one far off
    n = int(.26 * SR); u = np.arange(n) / SR; car = np.sign(np.sin(2 * np.pi * 72 * u + 3 * np.sin(2 * np.pi * 9 * u)))
    c = bp(car * (1 + .5 * rng.standard_normal(n)), f0, f0 * 3.2); c = norm(c) * np.sin(np.pi * np.clip(u / .26, 0, 1)) ** .8; place(fx, np.stack([c * .8, c * .45]) * gn, at)
breath(DAWN + .15, .10, 1.2); breath(DAWN + 2.45, .09, 1.2)
mix = music * .85 + vo + fx; k = int(.02 * SR); mix[:, -k:] *= np.linspace(1, .0, k)
sf.write(OUT, (mix / np.abs(mix).max() * .89).T, SR, subtype='PCM_24'); print('ok', np.abs(mix).max())

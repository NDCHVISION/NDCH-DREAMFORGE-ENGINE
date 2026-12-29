"""MOTICLIPS 005 NO OTHER SIDE: sound (48 kHz stereo). The hammer is the beat.
Music: Concrete Clockwork (library take, unused before), entered on its 30.53 s hit; its pulse is 0.4665 s, so every
cut, plank knock and hammer blow sits on beat n (reel time = 0.03 + 0.4665 n). The gust pulls the music under
wind; the far side opens it up again. Voice: house narrator, vo-no-other-side (Astra 6.3). Foley synthesised.
python3 audio.py music/concrete-clockwork.mp3 <vo dir> audio_raw.wav"""
import sys, numpy as np, librosa, soundfile as sf
from scipy.signal import butter, sosfilt
MUS, VOD, OUT = sys.argv[1:4]
B = lambda n: 0.03 + 0.4665 * n
S2, S3, S4, S5, END, T = B(4), B(10), B(16), B(23), B(29), B(35)
BLOWS = [B(13), B(14), B(15)]
SR = 48000; N = int(SR * T); rng = np.random.default_rng(5); t = np.arange(N) / SR
def load(p, off=0, dur=None):
    y, _ = librosa.load(p, sr=SR, mono=False, offset=off, duration=dur); return y if y.ndim > 1 else np.stack([y, y])
def place(b, s, at):
    i = int(at * SR); o = max(0, -i); i = max(0, i); n = min(s.shape[-1] - o, b.shape[-1] - i)
    if n > 0: b[..., i:i + n] += s[..., o:o + n]
def fade(s, a, b):
    n = s.shape[-1]; e = np.ones(n); na, nb = int(a * SR), int(b * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nb: e[-nb:] = np.linspace(1, 0, nb)
    return s * e
bp = lambda x, lo, hi: sosfilt(butter(4, [lo, hi], 'band', fs=SR, output='sos'), x)
lp = lambda x, f, o=4: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
st = lambda x: np.stack([x, x]); norm = lambda x: x / (np.abs(x).max() + 1e-9)
music = fade(load(MUS, 30.53, T + .05)[:, :N], 0.0, .08)
g = np.interp(t, [0, S3, S3 + .2, S4 - .05, S4 + .1, S5 - .35, S5 - .02, S5, END, T], [1, .95, .8, .8, .30, .22, .10, 1.1, 1.0, 1.0]); music = music * g
vo = np.zeros((2, N))
for n, at in (('01_no_way_across', 0.0), ('02_so_you_make_one', S2 + .30), ('03_nail_each_board_down', S3 + .02), ('04_the_wind_tests_every_board', S4 + .62), ('05_you_built_every_step_you_took', S5 + .45)):
    place(vo, fade(load(f'{VOD}/{n}.wav'), .003, .03) * .95, at)
env = lp(np.abs(vo).max(0), 6, 2); env = np.clip(env / env.max() * 3, 0, 1); music *= 1 - .55 * env
fx = np.zeros((2, N))
w = norm(lp(rng.standard_normal(N), 600)); hi = norm(bp(rng.standard_normal(N), 900, 3800))
gust = np.interp(t, [0, S4 - .25, S4 + .15, S4 + 1.1, S4 + 1.7, S5 - .5, S5, S5 + .5, T], [.28, .28, 1.5, 1.0, 1.4, 1.5, .5, .25, .28]) * (.8 + .2 * np.sin(2 * np.pi * .9 * t))
fx += np.stack([(w * .24 + hi * .055 * np.clip(gust - .4, 0, 2)) * gust, np.roll(w * .24 + hi * .055 * np.clip(gust - .4, 0, 2), 1300) * gust])
rain = norm(bp(rng.standard_normal(N), 3500, 11000)); fx += np.stack([rain, np.roll(rain, 777)]) * .018 * np.interp(t, [0, S4, S4 + .2, S5, S5 + .4, T], [1, 1, 3, 3, .5, 1])
def knock(gain, f=170, d=.22):                              # timber on tarred rope
    n = int(.5 * SR); u = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * (1 + .5 * np.exp(-u * 60)) * u) * np.exp(-u / d * 5) + .55 * np.sin(2 * np.pi * f * 2.7 * u) * np.exp(-u * 40) + .5 * norm(bp(rng.standard_normal(n), 300, 2600)) * np.exp(-u * 70)
    return st(s) * gain
def blow(gain, k):                                          # hammer on iron in wood: pitch rises as the nail goes home
    n = int(.9 * SR); u = np.arange(n) / SR; f = 2350 * (1.0 + .09 * k)
    ring = sum(a * np.sin(2 * np.pi * f * m * u + p) * np.exp(-u * q) for m, a, q, p in ((1, .5, 26, 0), (1.52, .32, 34, 1), (2.31, .2, 48, 2)))
    body = np.sin(2 * np.pi * (120 + 60 * np.exp(-u * 40)) * u) * np.exp(-u * 15) * 1.1
    click = norm(bp(rng.standard_normal(n), 1800, 10000)) * np.exp(-u * 150) * .8
    return st(ring + body + click) * gain
def creak(at, d, gain, f0=11):
    n = int(d * SR); u = np.arange(n) / SR; pulse = (np.sin(2 * np.pi * np.cumsum(f0 + 5 * np.sin(2 * np.pi * .7 * u)) / SR) > .55)
    s = norm(bp(rng.standard_normal(n) * pulse, 260, 1500)) * np.sin(np.pi * u / d) ** .7
    place(fx, np.stack([s, np.roll(s, 300)]) * gain, at)
creak(.05, 1.7, .22); creak(S2 + .3, 1.6, .16); creak(S4 + .1, 2.8, .30, 15); creak(S5 + .2, 2.4, .13, 8)
place(fx, knock(.8, 120, .3), 0.0)                           # frame one lands with weight
place(fx, knock(1.0), S2); place(fx, knock(.35, 190), S2 + .13)   # the plank meets the ropes, one small bounce
for k, b in enumerate(BLOWS): place(fx, blow(.80 + .1 * k, k), b)
place(fx, knock(.75, 140), S5 + .02)
n = int(.7 * SR); u = np.arange(n) / SR                      # the tether snaps taut in the gust
sn = np.sin(2 * np.pi * (85 + 70 * np.exp(-u * 25)) * u) * np.exp(-u * 9) + .5 * norm(bp(rng.standard_normal(n), 1200, 6000)) * np.exp(-u * 60)
place(fx, st(sn) * .7, B(17))
n = int(.6 * SR); u = np.arange(n) / SR                      # the boot on rock
bt = np.sin(2 * np.pi * (62 + 40 * np.exp(-u * 30)) * u) * np.exp(-u * 13) * 1.1 + norm(bp(rng.standard_normal(n), 500, 4200)) * np.exp(-u * 32) * .45
place(fx, st(bt) * .9, B(25))
mix = music * .82 + vo + fx; k = int(.015 * SR); mix[:, -k:] *= np.linspace(1, 0, k)
sf.write(OUT, (mix / np.abs(mix).max() * .89).T, SR, subtype='PCM_24'); print('T', round(T, 3), 'cuts', [round(x, 2) for x in (S2, S3, S4, S5, END)])

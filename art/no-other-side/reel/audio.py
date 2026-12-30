"""MOTICLIPS 005 NO WAY ACROSS: sound (48 kHz stereo). Order: reach, plank, wind (no voice), the board breaks, hammer, rock.
Music: Concrete Clockwork, entered on its 30.53 s hit; pulse 0.4665 s, so cuts, snap and hammer blows sit on beat n
(reel time = 0.03 + 0.4665 n). The snap kills the music. Wind and rope hold the drop, then three bare hammer blows
bring the beat back. Voice: house narrator, vo-no-other-side-2 and -4 (Astra 6.3). Foley synthesised.
python3 audio.py music/concrete-clockwork.mp3 <vo dir> audio_raw.wav"""
import sys, numpy as np, librosa, soundfile as sf
from scipy.signal import butter, sosfilt
MUS, VOD, OUT = sys.argv[1:4]
B = lambda n: 0.03 + 0.4665 * n
PL, WI, SN, DR, CL_, HA, RO, END, T = B(4), B(8), B(11.5), B(13), B(18), B(21), B(26), B(32), B(36)
BRK = B(12); TIGHT = DR + .40
BLOWS = [B(23), B(24), B(25)]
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
g = np.interp(t, [0, WI, BRK - .1, BRK - .01, BRK, CL_, HA - .05, HA, BLOWS[0] - .03, BLOWS[0], RO, RO + .3, END, T], [1, .9, .55, .5, 0, 0, .34, .03, .02, .16, .30, .8, .8, .85]); music = music * g      # nothing under the bare blows but a pulse
vo = np.zeros((2, N))
for n, at in (('e1_no_way_across', 0.0), ('g2_so_you_make_one', PL + .18), ('g4_one_board_breaks', BRK - .52), ('g5_the_bridge_doesnt', DR + 1.0), ('g7_you_didnt_have_to_start_over', RO + .45)):
    place(vo, fade(load(f'{VOD}/{n}.wav'), .003, .03) * .95, at)
env = lp(np.abs(vo).max(0), 6, 2); env = np.clip(env / env.max() * 3, 0, 1); music *= 1 - .55 * env
fx = np.zeros((2, N))
w = norm(lp(rng.standard_normal(N), 600)); hi = norm(bp(rng.standard_normal(N), 900, 3800))
gust = np.interp(t, [0, WI - .25, WI + .4, SN, BRK, TIGHT, TIGHT + .8, HA - .1, HA + .2, RO, T], [.28, .28, 1.7, 1.9, 1.0, .9, .6, .45, .32, .28, .22]) * (.8 + .2 * np.sin(2 * np.pi * .9 * t))
fx += np.stack([(w * .24 + hi * .055 * np.clip(gust - .4, 0, 2)) * gust, np.roll(w * .24 + hi * .055 * np.clip(gust - .4, 0, 2), 1300) * gust])
rain = norm(bp(rng.standard_normal(N), 3500, 11000)); fx += np.stack([rain, np.roll(rain, 777)]) * .018 * np.interp(t, [0, WI, WI + .3, SN, HA, RO, T], [1, 1, 3, 2.4, 1.6, .8, .5])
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
creak(.05, 1.7, .22); creak(PL + .3, 1.5, .16); creak(WI + .4, 1.45, .36, 15); creak(TIGHT + .3, 1.6, .30, 7); creak(CL_ + .1, 1.3, .34, 13); creak(RO + .4, 2.4, .12, 8)
place(fx, knock(.8, 120, .3), 0.0)                           # frame one lands with weight
place(fx, knock(1.0), PL); place(fx, knock(.35, 190), PL + .13)   # the plank meets the ropes, one small bounce
n = int(.9 * SR); u = np.arange(n) / SR                      # the snap: one dry crack, splinters, the wood letting go
cr = norm(bp(rng.standard_normal(n), 700, 9000)) * (np.exp(-u * 75) + .5 * np.exp(-np.abs(u - .045) * 160) + .35 * np.exp(-np.abs(u - .10) * 120)) + np.sin(2 * np.pi * (240 - 150 * u) * u) * np.exp(-u * 16) * .8
place(fx, st(cr) * 1.35, BRK)
n = int(.8 * SR); u = np.arange(n) / SR                      # the line goes tight: a low thud through rope and belt
sn = np.sin(2 * np.pi * (70 + 90 * np.exp(-u * 24)) * u) * np.exp(-u * 7) * 1.2 + .5 * norm(bp(rng.standard_normal(n), 900, 5000)) * np.exp(-u * 50)
place(fx, st(sn) * 1.15, TIGHT)
for k, at in enumerate((1.2, 1.4)): place(fx, knock(.10 / (k + 1), 260, .15), DR + at)   # the halves, far below
for k, b in enumerate(BLOWS): place(fx, blow(.95 + .1 * k, k), b)
place(fx, knock(.75, 135, .2), CL_ + .02); place(fx, knock(.5, 150, .18), CL_ + .20)          # one glove on the wood, then the other
n = int(1.1 * SR); u = np.arange(n) / SR                     # his breath through his teeth as he lifts
ef = norm(bp(rng.standard_normal(n), 700, 4200)) * np.sin(np.pi * np.clip(u / 1.1, 0, 1)) ** 1.6; place(fx, st(ef) * .16, CL_ + .25)
n = int(.6 * SR); u = np.arange(n) / SR                      # the boot on rock
bt = np.sin(2 * np.pi * (62 + 40 * np.exp(-u * 30)) * u) * np.exp(-u * 13) * 1.1 + norm(bp(rng.standard_normal(n), 500, 4200)) * np.exp(-u * 32) * .45
place(fx, st(bt) * 1.0, RO + .35)
mix = music * .82 + vo + fx; k = int(.015 * SR); mix[:, -k:] *= np.linspace(1, 0, k)
sf.write(OUT, (mix / np.abs(mix).max() * .89).T, SR, subtype='PCM_24'); print('T', round(T, 3), 'cuts', [round(x, 2) for x in (PL, WI, SN, DR, HA, RO, END)])

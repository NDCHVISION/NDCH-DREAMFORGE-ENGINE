"""MOTICLIPS 002 PULLED BACK: sound bed.

Music: Gravitas Field (library take, unused before). Edited so the reel opens on its hit at 50.34 s, the
HOLD cut lands on 55.19 s, the AIM sits in the track's valley (75-87 s), the release lands on the drop at
87.91 s, the strike on 90.35 s and the end card on 95.20 s. A near-silent breath before the release.
Voice: house narrator (release vo-pulled-back), the bed ducked under it.
Foley (synthesised): wind, bow creak, string crack, arrow hiss, stone impact; the CC0 tuning fork
(assets/sound) retuned to E4 for the end card, in the track's key.

python3 audio.py  -> audio_raw.wav (48 kHz stereo); then loudnorm to -14 LUFS / -1 dBTP.
"""
import numpy as np
import librosa
import soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000
T = 25.056
N = int(T * SR)
rng = np.random.default_rng(7)

# timeline (reel seconds)
S2, S3, S4, REL, FLIGHT, S5, END = 4.847, 8.709, 13.40, 15.35, 16.40, 17.788, 22.641
MAP_C = 87.911 - REL                      # music time = reel time + MAP_C from the AIM on


def load(path, offset=0.0, dur=None):
    y, _ = librosa.load(path, sr=SR, mono=False, offset=offset, duration=dur)
    if y.ndim == 1:
        y = np.stack([y, y])
    return y


def place(buf, sig, t):
    i = int(round(t * SR))
    n = min(sig.shape[-1], buf.shape[-1] - i)
    if n > 0:
        buf[..., i:i + n] += sig[..., :n]


def fade(sig, a=0.02, b=0.02):
    n = sig.shape[-1]
    env = np.ones(n)
    na, nb = int(a * SR), int(b * SR)
    if na: env[:na] = np.linspace(0, 1, na)
    if nb: env[-nb:] = np.linspace(1, 0, nb)
    return sig * env


def bp(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)


def lp(x, f, order=4):
    return sosfilt(butter(order, f, btype='low', fs=SR, output='sos'), x)


M = 'music/gravitas-field.mp3'
music = np.zeros((2, N))
A = load(M, 50.341, S2 + 0.03)
place(music, fade(A, 0.0, 0.03), 0.0)
B = load(M, 55.194, S3 - S2 + 0.12)
place(music, fade(B, 0.03, 0.12), S2)
C = load(M, S3 + MAP_C, T - S3)
place(music, fade(C, 0.03, 0.08), S3)

# gain automation: the breath before the release, then the drop at full
g = np.ones(N)
t = np.arange(N) / SR
breath = (t > 14.55) & (t < REL)
g[breath] = np.interp(t[breath], [14.55, 14.85, REL - 0.02, REL], [1, 0.05, 0.05, 1])
music *= g

# voice
vo = np.zeros((2, N))
VO = [('01_let_it_pull_you_back', 0.55), ('02_hold_it_where_it_hurts', 5.40),
      ('03_one_point_everything_else_is_weather', 9.05), ('04_let_go_of_everything_but_the_aim', 12.57),
      ('05_it_only_looked_like_retreat', 18.75)]
for name, at in VO:
    v = load(f'vo/{name}.wav')
    place(vo, v * 0.95, at)
# duck the bed under the voice (smoothed envelope of the voice)
env = np.abs(vo).max(0)
env = lp(env, 6, order=2)
env = np.clip(env / (env.max() + 1e-9) * 3, 0, 1)
music *= (1 - 0.55 * env)

# foley
fx = np.zeros((2, N))
# wind: pink-ish noise, slow swells; strong through PULL and HOLD, drops out for the AIM, back lighter after the release
w = lp(rng.standard_normal(N), 700)
w = w / np.abs(w).max()
swell = 0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * t) * np.sin(2 * np.pi * 0.07 * t + 1)
wenv = np.interp(t, [0, 0.3, 8.3, 9.3, REL, REL + 0.3, END, T], [0.0, 1, 1, 0.0, 0.0, 0.55, 0.45, 0.0])
wind = w * swell * wenv * 0.22
fx += np.stack([wind, np.roll(wind, 900)])
# bow creak at the open and as he settles into the hold
for at, gain in ((0.05, 0.5), (S2 + 0.15, 0.25)):
    n = int(0.9 * SR)
    tt = np.arange(n) / SR
    grain = bp(rng.standard_normal(n), 300, 1600) * (np.sin(2 * np.pi * 9 * tt) > 0.2) * np.exp(-tt * 2.5)
    tone = np.sin(2 * np.pi * (90 + 30 * tt) * tt) * np.exp(-tt * 3) * 0.6
    s = (grain / (np.abs(grain).max() + 1e-9) * 0.7 + tone) * gain
    place(fx, np.stack([s, s]), at)
# string crack at the release
n = int(0.35 * SR); tt = np.arange(n) / SR
crack = bp(rng.standard_normal(n), 1500, 9000) * np.exp(-tt * 60) * 1.2 + np.sin(2 * np.pi * 110 * tt) * np.exp(-tt * 18) * 0.9
place(fx, np.stack([crack, crack]), REL)
# arrow hiss across the chasm: a band sweep panning left to right
n = int((S5 - REL - 0.05) * SR); tt = np.arange(n) / SR
noise = rng.standard_normal(n)
hiss = np.concatenate([bp(noise[i:i + 4800], 2500 + 3000 * (i / n), 6000 + 3000 * (i / n)) for i in range(0, n, 4800)])[:n]
henv = np.interp(tt, [0, 0.15, tt[-1] - 0.25, tt[-1]], [0, 0.35, 0.6, 0])
pan = np.linspace(0, 1, n)
place(fx, np.stack([hiss * henv * (1 - pan), hiss * henv * pan]), REL + 0.05)
# stone impact at the strike: sub thump, rock crack, then the shaft's buzz
n = int(1.6 * SR); tt = np.arange(n) / SR
thump = np.sin(2 * np.pi * (55 + 40 * np.exp(-tt * 20)) * tt) * np.exp(-tt * 6) * 1.1
rock = bp(rng.standard_normal(n), 400, 5000) * np.exp(-tt * 25) * 0.9
buzz = np.sin(2 * np.pi * 82 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 21 * tt)) * np.exp(-tt * 4) * 0.25
imp = thump + rock + buzz
place(fx, np.stack([imp, imp]), S5)
# the tuning fork, retuned to E4 by playback speed, struck as the end card lands; an octave below, softer
fork, fsr = librosa.load('assets/tuning_fork_A440_cc0.ogg', sr=None, mono=True)
for f0, gain in ((329.63, 0.55), (164.81, 0.35)):
    k = 440.33 / f0                               # slower playback lowers the note
    src = librosa.resample(fork, orig_sr=fsr, target_sr=int(SR * k))
    src = src[:int((T - END + 0.2) * SR)]
    src = fade(src[None], 0.002, 0.4)[0] * gain / (np.abs(src).max() + 1e-9)
    place(fx, np.stack([src, src]), END)

mix = music * 0.9 + vo + fx
# the loop: the last 80 ms fade so the jump back to the opening hit is clean
mix[:, -int(0.08 * SR):] *= np.linspace(1, 0, int(0.08 * SR))
mix /= np.abs(mix).max() / 0.89
sf.write('audio_raw.wav', mix.T, SR, subtype='PCM_24')
print('wrote audio_raw.wav', mix.shape[1] / SR, 's')

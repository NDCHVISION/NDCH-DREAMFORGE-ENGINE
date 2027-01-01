"""v9 foley, synthesised here and laid over the approved mix: thread creaks, bark scrapes, two landings, a ceramic crack, night wind."""
import json, numpy as np, soundfile as sf
SR = 48000; rng = np.random.default_rng(21); S = json.load(open('timeline.json'))['starts']
x, _ = sf.read('audio_final.wav'); N = len(x); fx = np.zeros((N, 2))
def put(y, t, g, pan=0.0):
    i = int(t * SR); y = y[:max(0, N - i)]; fx[i:i + len(y), 0] += y * g * (1 - pan); fx[i:i + len(y), 1] += y * g * (1 + pan)
def band(d, lo, hi):
    n = int(d * SR); X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n); return y / np.abs(y).max()
def T(d): return np.arange(int(d * SR)) / SR
def scrape(d):                                   # claws on bark: gritty, stuttering
    t = T(d); g = np.repeat(rng.uniform(.15, 1, int(d * 70) + 2), SR // 70 + 1)[:len(t)]
    return band(d, 900, 5200)[:len(t)] * g * np.sin(np.pi * t / d) ** .7
def creak(d, f0):                                # a thread under load: slow stick-slip ticks through a woody resonance
    t = T(d); rate = np.linspace(26, 52, len(t)); ph = np.cumsum(rate) / SR; tick = np.diff(np.floor(ph), prepend=0) * rng.uniform(.5, 1, len(t))
    r = T(.05); k = sum(np.sin(2 * np.pi * f0 * m * r) * a for m, a in ((1, 1), (2.3, .5), (3.9, .25))) * np.exp(-r / .011)
    y = np.convolve(tick, k)[:len(t)] * np.sin(np.pi * t / d); return y / np.abs(y).max()
def thud():
    t = T(.9); f = 44 * (1 + 1.6 * np.exp(-t / .025)); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .17)
    y[:int(.25 * SR)] += .5 * band(.25, 120, 1400) * np.exp(-T(.25) / .05); return y
def crack():                                     # fired clay: a bright snap, then ringing shards
    y = np.zeros(int(1.3 * SR)); b = band(.12, 2500, 14000) * np.exp(-T(.12) / .014); y[:len(b)] += b
    for k in range(22):
        t0 = rng.exponential(.16) if k > 3 else k * .012
        if t0 > .9: continue
        r = T(.22); f = rng.uniform(1700, 6200); s = sum(np.sin(2 * np.pi * f * m * r) for m in (1, 1.51, 2.63)) * np.exp(-r / rng.uniform(.012, .05)) / 3
        i = int(t0 * SR); y[i:i + len(s)] += s * rng.uniform(.25, .7) * np.exp(-t0 / .5)
    return y / np.abs(y).max()
for t, f in ((1.1, 340), (3.3, 300), (4.9, 420)): put(creak(.9, f), S[1] + t, .24)           # II: he cinches the thread
for k, t in enumerate((.35, 1.35, 2.35, 3.35, 4.3)):                                          # IV: the pot drags, he claws
    put(creak(.75, 260 + 20 * k), S[3] + t, .26, .25); put(scrape(.34), S[3] + t + .4, .24, -.25)
import tree
for a, b, *_ in tree.FALLS:                                                                   # V: slip, air, caught
    a -= tree.V0; b -= tree.V0; d = b - a; t = T(d); put(scrape(.4), S[4] + a - .08, .28, -.1)
    put(band(d, 180, 1500) * (t / d) ** 1.6 * np.minimum((d - t) / .03, 1), S[4] + a, .30)      # the air, rising until he hits
    put(thud(), S[4] + b, .46); put(scrape(.3), S[4] + b, .26, -.2); put(creak(.6, 230), S[4] + b + .05, .15, .2)
for h in tree.HEAVE[5:]: put(scrape(.24), S[3] + h[0], .22, .15); put(creak(.5, 250), S[3] + h[0], .15, .2)   # V: and up again
t = T(.8); put(band(.8, 200, 1900) * (t / .8) ** 1.4 * np.minimum((.8 - t) / .02, 1), S[8] - .8, .34)          # VIII>IX: the pot falls
put(crack(), S[8], .75)                                                                        # IX: the clay breaks
t = T(4.2); put(band(4.2, 140, 900) * np.minimum(t / 1.2, 1) * np.clip((4.2 - t) / 1.0, 0, 1) * (.6 + .4 * np.sin(2 * np.pi * .37 * t)), S[9] - .7, .09)
sf.write('audio_v9_raw.wav', x + fx, SR, subtype='FLOAT'); print('peak', np.abs(x + fx).max())

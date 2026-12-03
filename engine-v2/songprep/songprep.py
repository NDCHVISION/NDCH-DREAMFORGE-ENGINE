"""songprep: one song map for the FREQ engine, measured from the master with numpy/scipy only.

    songprep.py MASTER.(flac|wav|mp3|mp4) OUTDIR [--lyrics lyrics.txt] [--bpm-hint 108]

Writes to OUTDIR:
  songmap.json   same core schema as dfe/scripts/songmap (bpm, beats, downbeats, beat_positions, sections, lines)
                 plus bar, silences, energy per bar and how each value was found
  env.json       per-frame (30 fps) envelopes for the whole song: kick, bass, vocal, air, rms
  timeline.png   a picture of the map: energy, sections, bars, lyric lines, for a quick check by eye

Why its own analyzer: the heavy songmap (allin1 + WhisperX) needs model downloads this build machine cannot
reach. Here every number is measured from the audio by signal processing, and anything that was placed rather
than heard is marked so (source "grid"), to be checked by ear before captions ship.

Lyric lines: pocketsphinx keyword spotting on a vocal-focused signal (harmonic part, 200-4000 Hz) finds where
each distinct lyric line is sung; a monotonic alignment then lays lyrics.txt onto those hits in order, with
lines it could not hear placed on the bar grid between their neighbours.
"""
import argparse, json, math, os, re, subprocess, sys
import numpy as np
from scipy.signal import stft, istft, find_peaks
from scipy.ndimage import median_filter, uniform_filter1d

FPS = 30
SR = 22050
HOP = 512
TOKEN = re.compile(r"[a-z0-9']+")


def load(path, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2)
    return x


# ---------------------------------------------------------------- spectral front end
def spectrum(mono):
    f, t, Z = stft(mono, SR, nperseg=2048, noverlap=2048 - HOP)     # centred: frame i is at i*HOP/SR
    return f, t, np.abs(Z)


def fine_onsets(mono):
    f, t, Z = stft(mono, SR, nperseg=1024, noverlap=1024 - 128)
    L = np.log1p(1000 * np.abs(Z[(f > 30) & (f < 10000)]))
    o = np.maximum(0, np.diff(L, axis=1, prepend=L[:, :1])).mean(0)
    o = np.maximum(o - uniform_filter1d(o, 41), 0)
    return uniform_filter1d(o, 3), t


def steady_tones(f, M):
    """Binaural carriers and other held sine tones: narrow peaks whose level barely moves over the song."""
    lo = (f > 60) & (f < 1200)
    med = np.median(M[lo], axis=1)
    var = np.std(np.log(M[lo] + 1e-7), axis=1)
    fl = f[lo]
    base = median_filter(med, size=31)
    cand = np.where((med > 6 * base) & (var < 0.6))[0]
    return sorted({round(float(fl[i]), 1) for i in cand})


def hpss(M, k=17):
    H = median_filter(M, size=(1, k)); P = median_filter(M, size=(k, 1))
    Hm = H ** 2 / (H ** 2 + P ** 2 + 1e-12)
    return M * Hm, M * (1 - Hm), Hm


def band(S, f, lo, hi):
    return np.sqrt((S[(f >= lo) & (f < hi)] ** 2).sum(0))


def onset_env(S, f):
    L = np.log1p(1000 * S[(f > 30) & (f < 8000)])
    d = np.maximum(0, np.diff(L, axis=1, prepend=L[:, :1]))
    o = d.mean(0)
    o = o - uniform_filter1d(o, 31)
    return np.maximum(o, 0) / (o.std() + 1e-9)


# ---------------------------------------------------------------- tempo and beats
def tempo(o, hint=None):
    fr = SR / HOP
    n = len(o)
    ac = np.correlate(o, o, 'full')[n - 1:]
    ac /= ac[0] + 1e-9
    best, bpm = -1, None
    cands = []
    for b10 in range(600, 1900):
        b = b10 / 10
        lag = 60 * fr / b
        i = int(lag); w = lag - i
        if i + 1 >= n:
            continue
        v = ac[i] * (1 - w) + ac[i + 1] * w
        # comb: the bar and the half-bar should also correlate
        for m in (2, 4):
            j = lag * m; ii = int(j)
            if ii + 1 < n:
                v += 0.5 * (ac[ii] * (1 - (j - ii)) + ac[ii + 1] * (j - ii))
        prior = math.exp(-0.5 * (math.log2(b / (hint or 110)) / (0.25 if hint else 0.9)) ** 2)
        cands.append((v * prior, b))
    cands.sort(reverse=True)
    return cands[0][1]


def beat_grid(o, bpm, fine, fine_t):
    """Suno masters hold a fixed tempo. A DP tracker (Ellis 2007) finds the beats; a robust line through them
    gives the period; the phase and period are then tuned on a fine (5.8 ms) onset envelope. Returns bpm,
    the grid, and the worst distance of a DP beat from the grid (a check that the tempo really is fixed)."""
    fr = SR / HOP
    n = len(o)
    period = 60 / bpm * fr
    score = o.copy(); back = -np.ones(n, int)
    lo, hi = int(period * 0.8), int(period * 1.25) + 1
    for i in range(hi, n):
        prev = np.arange(i - hi, i - lo)
        pen = -60 * np.log((i - prev) / period) ** 2
        c = score[prev] + pen
        j = int(np.argmax(c)); score[i] += c[j]; back[i] = prev[j]
    i = int(np.argmax(score[-hi:])) + n - hi
    dp = []
    while i >= 0:
        dp.append(i / fr); i = back[i]
    dp = np.array(dp[::-1])
    k = np.round((dp - dp[0]) / (60 / bpm))
    keep = np.ones(len(dp), bool)
    for _ in range(4):
        A = np.c_[k[keep], np.ones(keep.sum())]
        (P, t0), *_ = np.linalg.lstsq(A, dp[keep], rcond=None)
        r = dp - (k * P + t0)
        keep = np.abs(r) < max(0.03, 3 * np.std(r[keep]))
    # tune on the fine envelope
    best = (-1, P, t0)
    dur = fine_t[-1]
    for P2 in P * (1 + np.linspace(-0.0015, 0.0015, 31)):
        for ph in np.arange(-0.06, 0.06, 0.002):
            g = np.arange(((t0 + ph) % P2), dur, P2)
            idx = np.searchsorted(fine_t, g).clip(0, len(fine) - 1)
            v = fine[idx].mean()
            if v > best[0]:
                best = (v, P2, t0 + ph)
    _, P, t0 = best
    grid = np.arange(t0 % P, dur + 1e-6, P)
    drift = float(np.percentile([abs(d - grid[np.argmin(abs(grid - d))]) for d in dp], 95))
    return 60 / P, grid, drift


def bar_positions(beats, sal, jump_cost=12.0):
    """Viterbi over position-in-bar (0..3): normally +1 each beat; a bar may restart early (a 2- or 3-beat bar
    after a silence, a Suno edit) at a cost. sal[i] is how much beat i looks like beat 1."""
    n = len(beats)
    z = (sal - sal.mean()) / (sal.std() + 1e-9)
    em = np.zeros((n, 4)); em[:, 0] = z; em[:, 1:] = -z[:, None] / 3
    D = np.full((n, 4), -1e18); B = np.zeros((n, 4), int)
    D[0] = em[0]
    for i in range(1, n):
        for s in range(4):
            cands = [(D[i - 1, (s - 1) % 4], (s - 1) % 4)]
            if s == 0:
                cands += [(D[i - 1, q] - jump_cost, q) for q in (0, 1, 2)]
            v, q = max(cands)
            D[i, s] = v + em[i, s]; B[i, s] = q
    s = int(np.argmax(D[-1])); pos = [0] * n
    for i in range(n - 1, -1, -1):
        pos[i] = s; s = B[i, s]
    return [int(p) + 1 for p in pos]


# ---------------------------------------------------------------- structure
def chroma(S, f):
    C = np.zeros((12, S.shape[1]))
    ok = (f > 55) & (f < 4000)
    pc = np.round(12 * np.log2(f[ok] / 440.0)).astype(int) % 12
    for c in range(12):
        C[c] = (S[ok][pc == c] ** 2).sum(0)
    return np.sqrt(C)


def bar_features(S, f, M, downs, fr):
    mel_edges = np.geomspace(40, 10000, 25)
    feats, rms = [], []
    Ch = chroma(S, f)
    for a, b in zip(downs[:-1], downs[1:]):
        i, j = int(a * fr), max(int(b * fr), int(a * fr) + 1)
        bands = [np.log1p(100 * M[(f >= lo) & (f < hi), i:j].mean()) for lo, hi in zip(mel_edges[:-1], mel_edges[1:])]
        c = Ch[:, i:j].mean(1); c = c / (np.linalg.norm(c) + 1e-9)
        feats.append(np.concatenate([np.array(bands) / 3, c]))
        rms.append(float(np.sqrt((M[:, i:j] ** 2).sum(0).mean())))
    return np.array(feats), np.array(rms)


def novelty(F, k=4):
    Fn = F / (np.linalg.norm(F, axis=1, keepdims=True) + 1e-9)
    Sm = Fn @ Fn.T
    n = len(F)
    g = np.outer(np.r_[-np.ones(k), np.ones(k)], np.r_[-np.ones(k), np.ones(k)])
    g *= np.outer(np.hanning(2 * k + 2)[1:-1], np.hanning(2 * k + 2)[1:-1])
    nov = np.zeros(n)
    P = np.pad(Sm, k, mode='edge')
    for i in range(n):
        nov[i] = -(P[i:i + 2 * k, i:i + 2 * k] * g).sum()
    return np.maximum(nov, 0), Sm


def sections(F, rms, downs, silences):
    nov, Sm = novelty(F, 4)
    nov2 = np.zeros_like(nov)
    # energy steps (drops, breakdowns) count too
    lr = np.log(np.maximum(rms, 0.15 * np.median(rms)))
    de = np.abs(np.diff(lr, prepend=lr[0]))
    de[-1] = 0
    score = np.minimum(nov / (np.percentile(nov, 95) + 1e-9), 1.5) + 0.8 * np.minimum(de / 0.35, 1.5)
    pk, _ = find_peaks(score, height=0.7, distance=4)
    bounds = sorted(set([0] + [int(p) for p in pk] + [len(F)]))
    # merge tiny sections (< 2 bars) into a neighbour
    b2 = [bounds[0]]
    for b in bounds[1:]:
        if b - b2[-1] < 2 and b != len(F):
            continue
        b2.append(b)
    if b2[-1] != len(F):
        b2[-1] = len(F)
    segs = []
    med = np.median(rms)
    protos = []
    for a, b in zip(b2[:-1], b2[1:]):
        m = F[a:b].mean(0); m /= np.linalg.norm(m) + 1e-9
        e = float(rms[a:b].mean())
        letter = None
        for li, pm in enumerate(protos):
            if float(m @ pm) > 0.985:
                letter = chr(65 + li); break
        if letter is None:
            protos.append(m); letter = chr(65 + len(protos) - 1)
        lvl = 'low' if e < 0.55 * med else 'high' if e > 1.25 * med else 'mid'
        segs.append({'start': round(float(downs[a]), 3), 'end': round(float(downs[min(b, len(downs) - 1)]), 3),
                     'bars': [int(a) + 1, int(b)], 'label': letter, 'energy': lvl, 'rms': round(e / med, 2)})
    # name them the way a video editor would
    if segs:
        if segs[0]['energy'] != 'high':
            segs[0]['name'] = 'intro'
        if segs[-1]['energy'] != 'high' and len(segs) > 1:
            segs[-1]['name'] = 'outro'
    for i, s in enumerate(segs):
        prev = segs[i - 1] if i else None
        if 'name' in s:
            continue
        if prev and s['rms'] > 1.35 * prev['rms'] and s['energy'] == 'high':
            s['name'] = 'drop'
        elif s['energy'] == 'low':
            s['name'] = 'break'
        else:
            s['name'] = 'section'
    for s in segs:
        if any(s['start'] - 0.05 <= x['end'] <= s['start'] + 2.5 for x in silences) and s['energy'] != 'low':
            s['name'] = 'drop'
    return segs, nov


def find_silences(M, fr, beatP):
    e = np.sqrt((M ** 2).sum(0))
    e = uniform_filter1d(e, max(1, int(0.05 * fr)))
    ref = np.maximum(uniform_filter1d(e, int(8 * fr)), 0.3 * np.median(e))   # the level around it
    quiet = e < 0.12 * ref
    out, i, n = [], 0, len(e)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) / fr >= 0.6 * beatP:
                out.append({'start': round(i / fr, 3), 'end': round(j / fr, 3)})
            i = j
        else:
            i += 1
    return out


# ---------------------------------------------------------------- envelopes for the engine
def envelopes(f, M, tones, dur):
    M = M.copy()
    for c in tones:
        M[np.abs(f - c) < 6] = 0
    Mh, Mp, _ = hpss(M)
    fr = SR / HOP
    kick = band(Mp, f, 30, 130); bass = band(Mh, f, 40, 220); voc = band(Mh, f, 250, 3500)
    air = band(Mp, f, 5000, 11000); rms = np.sqrt((M ** 2).sum(0))

    def norm(e, ptile=97, att=0.0, rel=0.0):
        e = e / (np.percentile(e, ptile) + 1e-9); e = np.clip(e, 0, 1.5)
        o = np.zeros_like(e); v = 0.0
        for i, s in enumerate(e):
            k = att if s > v else rel; v = v + (s - v) * (1 - k); o[i] = v
        return o
    kf = np.maximum(0, np.diff(kick, prepend=kick[0]))
    E = {'kick': norm(kf, 98, 0.0, 0.88), 'bass': norm(bass, 97, 0.5, 0.95), 'vocal': norm(voc, 97, 0.45, 0.94),
         'air': norm(np.maximum(0, np.diff(air, prepend=air[0])), 98, 0.0, 0.8), 'rms': norm(rms, 97, 0.5, 0.95)}
    N = int(round(dur * FPS))
    out = {}
    for k, v in E.items():
        idx = np.clip((np.arange(N) / FPS * fr).astype(int), 0, len(v) - 1)
        # max over the frame's span so a kick between frames is not lost
        span = max(1, int(fr / FPS))
        out[k] = [round(float(v[i:i + span].max()), 4) for i in idx]
    out.update(fps=FPS, frames=N, duration=round(dur, 3))
    return out, (kick, bass, voc, Mh)


# ---------------------------------------------------------------- lyrics
def norm_words(s):
    return [w for w in (''.join(TOKEN.findall(t.lower().replace('’', "'"))) for t in s.split()) if w]


def parse_lyrics(path):
    lines, section = [], ''
    for raw in open(path, encoding='utf-8'):
        s = raw.strip()
        if not s:
            continue
        m = re.fullmatch(r'\[(.+)\]', s)
        if m:
            section = m.group(1).split(':')[0].strip(); continue
        lines.append({'section': section, 'text': s})
    return lines


def vocal_signal(x, sr):
    """Harmonic part, 200-4000 Hz, resampled to 16 kHz for pocketsphinx."""
    mono = x.mean(1)
    f, t, Z = stft(mono, sr, nperseg=2048, noverlap=2048 - 512)
    M = np.abs(Z)
    H = median_filter(M, size=(1, 17)); P = median_filter(M, size=(17, 1))
    mask = (H ** 2 / (H ** 2 + P ** 2 + 1e-12)) * ((f > 200) & (f < 4000))[:, None]
    _, y = istft(Z * mask, sr, nperseg=2048, noverlap=2048 - 512)
    from scipy.signal import resample_poly
    y = resample_poly(y, 16000 // math.gcd(16000, sr), sr // math.gcd(16000, sr))
    y = y / (np.abs(y).max() + 1e-9) * 0.9
    return (y * 32767).astype(np.int16)


def kws_hits(pcm16, phrases, thresh):
    from pocketsphinx import Decoder
    import tempfile
    with tempfile.NamedTemporaryFile('w', suffix='.kws', delete=False) as fh:
        for p in phrases:
            fh.write(f'{p} /{thresh(p):g}/\n')
        kf = fh.name
    d = Decoder(kws=kf, samprate=16000, loglevel='FATAL')
    hits = []
    d.start_utt()
    step = 1600
    for i in range(0, len(pcm16), step):
        d.process_raw(pcm16[i:i + step].tobytes(), False, False)
        if d.hyp() is not None:
            for s in d.seg():
                hits.append((s.start_frame / 100.0, s.end_frame / 100.0, s.word.strip(), d.hyp().score))
            d.end_utt(); d.start_utt()
    d.end_utt()
    os.unlink(kf)
    # de-duplicate overlapping hits of the same phrase
    hits.sort()
    out = []
    for h in hits:
        if out and h[2] == out[-1][2] and h[0] < out[-1][1]:
            continue
        out.append(h)
    return out


def place_lyrics(lines, hits, downs, beats, dur, vocal_env, fr):
    """Monotonic alignment of lyric lines onto keyword hits; the rest on the grid between neighbours."""
    keys = [' '.join(norm_words(l['text'])) for l in lines]
    n, m = len(lines), len(hits)
    # DP: match line i to hit j (same text), or skip either
    NEG = -1e9
    D = np.full((n + 1, m + 1), NEG); D[0, :] = 0; D[:, 0] = 0
    B = np.zeros((n + 1, m + 1), int)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best, how = D[i - 1, j] - 0.2, 1
            if D[i, j - 1] - 0.05 > best:
                best, how = D[i, j - 1] - 0.05, 2
            if hits[j - 1][2] == keys[i - 1] and D[i - 1, j - 1] + 1 > best:
                best, how = D[i - 1, j - 1] + 1, 3
            D[i, j], B[i, j] = best, how
    i, j = n, int(np.argmax(D[n]))
    got = {}
    while i > 0 and j > 0:
        h = B[i, j]
        if h == 3:
            got[i - 1] = hits[j - 1]; i -= 1; j -= 1
        elif h == 1:
            i -= 1
        else:
            j -= 1
    beats = np.asarray(beats)

    def snap(t):
        return float(beats[np.argmin(abs(beats - t))]) if len(beats) else t
    out = []
    for k, l in enumerate(lines):
        e = {'section': l['section'], 'text': l['text']}
        if k in got:
            a, b = got[k][0], got[k][1]
            e.update(start=round(a, 3), end=round(b, 3), source='heard', beat=round(snap(a), 3))
        out.append(e)
    # fill the unheard lines between heard neighbours, one per beat-grid slot, on the first vocal activity
    heard = [k for k, e in enumerate(out) if 'start' in e]
    for k, e in enumerate(out):
        if 'start' in e:
            continue
        lo = max([h for h in heard if h < k], default=None)
        hi = min([h for h in heard if h > k], default=None)
        a = out[lo]['end'] if lo is not None else 0.0
        b = out[hi]['start'] if hi is not None else dur
        gap = list(range((lo if lo is not None else -1) + 1, hi if hi is not None else n))
        pos = gap.index(k)
        span = (b - a) / len(gap)
        ga = a + pos * span
        st = snap(ga + 0.05 * span)
        e.update(start=round(st, 3), end=round(min(b, st + span * 0.9), 3), source='grid', beat=round(st, 3))
    for e in out:
        ws = norm_words(e['text'])
        step = (e['end'] - e['start']) / max(len(ws), 1)
        e['words'] = [{'text': w, 'start': round(e['start'] + i * step, 3)} for i, w in enumerate(e['text'].split())]
    return out


# ---------------------------------------------------------------- repo schema (lib/songmap.ts)
SOURCE = {'heard': ('aligned', 0.9), 'matched': ('partial', 0.7), 'chant': ('interpolated', 0.4)}


def timed_lines(lines, keys, st, src, nsyl, bpm, dur, vocal_env):
    eighth = 30 / bpm; out = []
    for i, l in enumerate(lines):
        nxt = st[i + 1] if i + 1 < len(lines) else dur
        ch = src[i] == 'chant'
        end = min(nxt - 0.02, st[i] + max(nsyl[keys[i]] * eighth * (1.0 if ch else 1.1), 0.6))
        ws = l['text'].split(); step = eighth if ch else (end - st[i]) / max(len(ws), 1)
        if ch: end = max(end, st[i] + len(ws) * step - 0.02)
        words = []
        for j, w in enumerate(ws):
            a = st[i] + j * step; b = min(end, a + step * 0.95)
            words.append({'text': w, 'start': round(float(a), 3), 'end': round(float(max(a, b)), 3)})
        k, conf = SOURCE[src[i]]
        out.append({'section': l['section'], 'text': l['text'], 'start': round(float(st[i]), 3), 'end': round(float(end), 3),
                    'source': k, 'how': src[i], 'confidence': conf, 'words': words})
    return out


def finish_map(smap, master, vocal=None):
    """Fields and names that lib/songmap.ts expects, so the repo's engines and tests read this map as is."""
    import hashlib
    h = hashlib.sha256()
    with open(master, 'rb') as fh:
        for blk in iter(lambda: fh.read(1 << 20), b''): h.update(blk)
    smap['master_sha256'] = h.hexdigest()
    lines = smap.get('lines', [])
    from collections import Counter
    top = Counter(l['text'] for l in lines).most_common(1)
    hook = top[0][0] if top and top[0][1] > 1 else None
    secs = []
    for i, s in enumerate(smap['sections']):
        inl = [l for l in lines if s['start'] <= l['start'] < s['end']]
        name = s.get('name', '')
        if name in ('intro', 'outro'): lab = name
        elif not inl: lab = 'break' if s['end'] - s['start'] < 8 or name == 'drop' else 'inst'
        elif hook and sum(l['text'] == hook for l in inl) >= len(inl) / 2: lab = 'chorus'
        else: lab = 'verse'
        secs.append({**s, 'part': s['label'], 'label': lab})
    smap['sections'] = secs
    on = []
    for l in lines:
        if l['source'] != 'aligned': continue
        for w in l['words']:
            if vocal is None: continue
            a0, b0 = int(w['start'] * FPS), int(w['start'] * FPS + 0.3 * FPS) + 1
            on.append(float(max(vocal[a0:b0], default=0.0)) > 0.2)
    smap['stats'] = {'aligned': sum(l['source'] == 'aligned' for l in lines), 'partial': sum(l['source'] == 'partial' for l in lines),
                     'interpolated': sum(l['source'] == 'interpolated' for l in lines), 'lines': len(lines),
                     'words_on_voice': round(float(np.mean(on)) if on else 0.0, 3)}


def validate(m):
    """Python copy of validateSongMap in lib/songmap.ts."""
    e = []; asc = lambda xs: all(b > a for a, b in zip(xs, xs[1:]))
    labels = ['intro', 'verse', 'chorus', 'bridge', 'inst', 'solo', 'break', 'outro']
    if len(m.get('master_sha256', '')) != 64: e.append('master_sha256 missing')
    if not 40 <= m['bpm'] <= 220: e.append('bpm out of range')
    if not asc(m['beats']) or min(m['beats']) < 0 or max(m['beats']) > m['duration']: e.append('beats must ascend inside the song')
    bs = {f'{b:.2f}' for b in m['beats']}
    if any(f'{d:.2f}' not in bs for d in m['downbeats']): e.append('every downbeat must also be a beat')
    if len(m['beat_positions']) != len(m['beats']): e.append('beat_positions must match beats')
    for i, s in enumerate(m['sections']):
        if s['label'] not in labels: e.append(f'section {i} label {s["label"]}')
        if not s['end'] > s['start']: e.append(f'section {i} ends before it starts')
        if i and s['start'] < m['sections'][i - 1]['end'] - 0.01: e.append(f'section {i} overlaps')
    prev = -1
    for i, l in enumerate(m.get('lines', [])):
        if not (l['end'] >= l['start'] >= 0) or l['end'] > m['duration'] + 0.01: e.append(f'line {i} bad times')
        if l['start'] < prev - 0.05: e.append(f'line {i} starts before the line before it')
        prev = l['start']
        for w in l['words']:
            if w['start'] < l['start'] - 0.01 or w['end'] > l['end'] + 0.01 or w['end'] < w['start']: e.append(f'line {i} word {w["text"]} outside')
        if len(l['words']) != len(l['text'].split()): e.append(f'line {i} word count')
    if m.get('lines') and m['stats']['words_on_voice'] < 0.9: e.append('words_on_voice under 0.9')
    return e


# ---------------------------------------------------------------- picture
def draw(path, dur, env, smap):
    from PIL import Image, ImageDraw
    W, H = 2400, 520
    im = Image.new('RGB', (W, H), (14, 14, 16)); d = ImageDraw.Draw(im)
    X = lambda t: int(t / dur * (W - 20)) + 10
    cols = [(196, 160, 90), (90, 140, 200), (170, 90, 150), (90, 170, 120), (200, 110, 80), (140, 140, 140)]
    for s in smap['sections']:
        c = cols[(ord(s.get('part', s['label'])[0]) - 65) % len(cols)]
        d.rectangle([X(s['start']), 20, X(s['end']), 60], fill=tuple(v // 2 for v in c), outline=c)
        d.text((X(s['start']) + 3, 24), f"{s.get('part', '')} {s['label']}", fill=(235, 235, 235))
    for i, t in enumerate(smap['downbeats']):
        d.line([X(t), 64, X(t), 74 if i % 4 else 84], fill=(120, 120, 120))
    for k, c in (('rms', (200, 200, 200)), ('kick', (230, 120, 80)), ('vocal', (120, 200, 230))):
        v = env[k]
        pts = [(X(i / FPS), 230 - int(min(v[i], 1.5) * 90)) for i in range(0, len(v), 3)]
        d.line(pts, fill=c)
    for s in smap['silences']:
        d.rectangle([X(s['start']), 240, X(s['end']), 250], fill=(230, 60, 60))
    for ln in smap.get('lines', []):
        y = 270 + (hash(ln['text']) % 8) * 28
        c = {'aligned': (120, 220, 140), 'partial': (110, 180, 230)}.get(ln['source'], (230, 190, 80))
        d.line([X(ln['start']), y, X(ln['end']), y], fill=c, width=6)
    for m in range(0, int(dur) + 1, 10):
        d.text((X(m), H - 16), f'{m // 60}:{m % 60:02d}', fill=(150, 150, 150))
    im.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('master'); ap.add_argument('out')
    ap.add_argument('--lyrics'); ap.add_argument('--bpm-hint', type=float)
    ap.add_argument('--kws-thresh', type=float, default=1e-12, help='keyword threshold per word (lower finds more)')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    x = load(a.master)
    dur = len(x) / SR
    mono = x.mean(1)
    f, t, M = spectrum(mono)
    fr = SR / HOP
    tones = steady_tones(f, M)
    env, (kick, bass, voc, Mh) = envelopes(f, M, tones, dur)
    Mc = M.copy()
    for c in tones:
        Mc[np.abs(f - c) < 6] = 0
    _, Mp, _ = hpss(Mc)
    o = onset_env(Mp, f)
    bpm0 = tempo(o, a.bpm_hint)
    fine, fine_t = fine_onsets(mono)
    bpm, beats, drift = beat_grid(o, bpm0, fine, fine_t)
    Ch = chroma(Mh, f)
    Cn = Ch / (np.linalg.norm(Ch, axis=0, keepdims=True) + 1e-9)
    hc = np.r_[0, 1 - (Cn[:, 1:] * Cn[:, :-1]).sum(0)]
    hc = uniform_filter1d(hc, 9)
    kf = np.maximum(0, np.diff(kick, prepend=kick[0])); kf /= kf.max() + 1e-9
    vf = np.maximum(0, np.diff(np.log1p(voc / (np.median(voc) + 1e-9)), prepend=0)); vf = uniform_filter1d(vf, 5)
    hc_n, vf_n = hc / (hc.max() + 1e-9), vf / (np.percentile(vf, 99.5) + 1e-9)
    bi = np.clip(np.round(beats * fr).astype(int), 0, len(kf) - 1)
    w = int(0.06 * fr)
    def at(e, before=w, after=w):
        return np.array([e[max(0, i - before):i + after + 1].max() for i in bi])
    # sung lines start on (or a pickup just before) beat 1, so a vocal entry after a gap is the strongest cue
    vg = np.array([e for e in voc]); vg = vg / (np.percentile(vg, 95) + 1e-9)
    gap = np.array([vg[max(0, i - int(0.45 * fr)):max(1, i - int(0.2 * fr))].mean() for i in bi])
    entry = at(vf_n, int(0.25 * fr), int(0.05 * fr)) * np.clip(1.2 - gap, 0, 1.2)
    # beat 1 is where the kick and the chord change land (checked on FREQ 002: kicks sit on one beat in four
    # for the whole song, while sung lines start on beat 1 or beat 3, so vocal entries are not used for this)
    sal = 2.0 * at(kf) + 0.4 * at(bass / (bass.max() + 1e-9)) + 1.0 * at(hc_n)
    if os.environ.get('SONGPREP_DEBUG'):
        np.save(os.path.join(a.out, 'sal.npy'), np.c_[beats, sal, at(kf), at(hc_n), entry])
    pos = bar_positions(beats, sal)
    downs = beats[np.array(pos) == 1]
    bar = 240 / bpm
    sil = find_silences(Mc, fr, 60 / bpm)
    F, rms = bar_features(Mc, f, Mc, np.r_[downs, downs[-1] + bar], fr)
    segs, nov = sections(F, rms, np.r_[downs, downs[-1] + bar], sil)
    smap = {'schema': 1, 'master': os.path.basename(a.master), 'duration': round(dur, 3),
            'made_with': {'structure': 'songprep (numpy/scipy): spectral-flux onsets, fixed-tempo grid fit with a DP '
                                       'drift check, bar phase from kicks and chord changes, Foote novelty + energy steps',
                          'words': 'lyralign: pocketsphinx forced alignment per eighth-note grid point on the harmonic '
                                   '200-4000 Hz signal, sheet-order DP, repeated-line templates for fine timing; '
                                   'source heard/matched/chant'},
            'bpm': round(bpm, 2), 'beat': round(60 / bpm, 4), 'bar': round(bar, 4), 'grid_drift_s': round(drift, 3),
            'beats': [round(float(b), 3) for b in beats], 'downbeats': [round(float(b), 3) for b in downs],
            'beat_positions': pos, 'steady_tones_hz': tones, 'silences': sil,
            'bar_rms': [round(float(r / np.median(rms)), 3) for r in rms], 'sections': segs}
    if a.lyrics:
        lines = parse_lyrics(a.lyrics)
        keys = [' '.join(norm_words(l['text'])) for l in lines]
        pcm = vocal_signal(x, SR)
        from lyralign import align_lyrics, LEAD
        st, src, nsyl = align_lyrics(pcm, beats, bar, keys)
        smap['lines'] = timed_lines(lines, keys, st, src, nsyl, bpm, dur, env['vocal'])
        smap['lyric_lead_s'] = LEAD
    finish_map(smap, a.master, env['vocal'])
    json.dump(smap, open(os.path.join(a.out, 'songmap.json'), 'w'), indent=1)
    json.dump(env, open(os.path.join(a.out, 'env.json'), 'w'))
    draw(os.path.join(a.out, 'timeline.png'), dur, env, smap)
    errs = validate(smap)
    print('songmap check:', 'ok' if not errs else errs[:6])
    print(json.dumps({k: smap[k] for k in ('bpm', 'bar', 'grid_drift_s', 'steady_tones_hz')}),
          'bars', len(downs), 'sections', [(s['start'], s['label'], s['name']) for s in segs],
          'silences', sil, smap.get('stats'))


if __name__ == '__main__':
    main()

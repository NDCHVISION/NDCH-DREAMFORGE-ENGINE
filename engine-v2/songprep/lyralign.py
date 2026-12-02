"""Time each lyric line of a song from the lyric sheet and the beat grid.

Method (checked on FREQ 002 against its hand-checked timing.json: 96% of sung lines within 0.10 s,
repeated one-word chant lines within about 0.4 s):
 1. Forced alignment (pocketsphinx, very wide beams) of each distinct line text at every eighth-note
    grid point, on the harmonic 200-4000 Hz vocal signal. A hit is a first word that lands near the grid.
 2. Dynamic programming puts the lines, in sheet order, onto grid points: evidence from hits, word
    coverage and vocal level; transitions prefer one bar per line, allow 7 or 9 eighths, and long rests.
 3. Repeated lines sound alike: each distinct line's median sound becomes a template, matched against
    every grid point (added to the evidence, one more pass), then slid +-0.3 s for fine timing.
 4. Absolute anchor: the median of heard word starts, minus LEAD (0.12 s): the harmonic signal smears
    consonant attacks, so heard starts sit late (measured on FREQ 002).
 5. Chant lines (one word repeated) have no unique shape, so their start is the earliest good match.
"""
import re, numpy as np
from scipy.signal import stft

LEAD = 0.12


def _syl(w):
    v = re.findall(r'[aeiouy]+', w)
    return max(1, len(v) - (1 if w.endswith('e') and len(v) > 1 and not w.endswith('le') else 0))


def chant(tx):
    w = tx.split(); return len(set(w)) <= max(1, len(w) // 3)


def align_lyrics(pcm16, beats, bar, keys, log=print):
    from pocketsphinx import Decoder
    beats = np.asarray(beats, float)
    G = np.sort(np.r_[beats, (beats[1:] + beats[:-1]) / 2]); K = len(G); n = len(keys)
    d = Decoder(samprate=16000, loglevel='FATAL', beam=1e-100, wbeam=1e-80, pbeam=1e-100)

    def fa(text, a, b):
        seg = pcm16[int(max(a, 0) * 16000):int(b * 16000)]
        d.set_align_text(text); d.start_utt(); d.process_raw(seg.tobytes(), full_utt=True); d.end_utt()
        if d.hyp() is None: return None
        return [(re.sub(r'\(\d+\)', '', s.word), a + s.start_frame / 100, a + s.end_frame / 100)
                for s in d.seg() if s.word not in ('<s>', '</s>', '<sil>', '[NOISE]')]
    texts = sorted(set(keys))
    A = {tx: [fa(tx, g - 0.35, g + bar + 0.2) for g in G] for tx in texts}
    # vocal level
    pcm = pcm16.astype(np.float32); hop = 320; fr = 16000 / hop
    le = np.log(np.sqrt(np.convolve(pcm ** 2, np.ones(hop) / hop, 'same')[::hop] + 1))
    win = lambda a, b: le[max(0, int(a * fr)):max(int(a * fr) + 1, int(b * fr))]
    med, ref = np.median(le), np.percentile(le, 90)
    von = np.array([max(0, win(g - 0.25, g + 0.1).max() - win(g - 0.6, g - 0.3).mean()) for g in G])
    von = np.clip(von / (np.percentile(von, 95) + 1e-9), 0, 1.2)
    vact = np.array([np.clip((win(g, g + bar * 0.7).mean() - med) / (ref - med + 1e-9), 0, 1) for g in G])
    E0 = {}; H = {}
    for tx in texts:
        tw = tx.split(); e = np.zeros(K); h = np.full(K, np.nan)
        for k, r in enumerate(A[tx]):
            s = 0.0
            if r:
                cov = sum(1 for w, *_ in r if w in tw) / len(tw)
                if r[0][0] == tw[0] and -0.30 < r[0][1] - G[k] <= 0.10: s += 1.0; h[k] = r[0][1]
                s += 0.5 * cov
            e[k] = s + 0.6 * von[k] + 0.4 * vact[k] - (0.25 if k % 2 else 0)
        E0[tx] = e; H[tx] = h
    nsyl = {tx: sum(_syl(w) for w in tx.split()) for tx in texts}
    dev = 0.6

    def tvec(tx):
        lo = max(4, int(0.7 * nsyl[tx])); t = np.full(129, -1e6)
        for g in range(lo, 129):
            if g <= 12: t[g] = -{8: 0, 7: dev, 9: dev, 6: 3 * dev, 10: 3 * dev}.get(g, 6 * dev)
            else: t[g] = -0.6 - 0.1 * ((g - 8) // 8) - dev * min(g % 8, 8 - g % 8)
        return t
    TV = {tx: tvec(tx) for tx in texts}

    def run(E):
        NEG = -1e9; D = np.full((n, K), NEG); B = np.zeros((n, K), int); D[0] = E[keys[0]]
        for i in range(1, n):
            tv = TV[keys[i - 1]]
            for k in range(1, K):
                ps = np.arange(max(0, k - 128), k); v = D[i - 1, ps] + tv[k - ps]
                j = int(np.argmax(v)); D[i, k] = v[j] + E[keys[i]][k]; B[i, k] = ps[j]
        k = int(np.argmax(D[-1])); path = [k]
        for i in range(n - 1, 0, -1): k = B[i, k]; path.append(k)
        return np.array(path[::-1])
    path = run(E0)
    # templates
    f_, _, Z = stft(pcm, 16000, nperseg=1024, noverlap=1024 - 160)
    M = np.abs(Z); ed = np.geomspace(250, 4000, 25)
    F = np.log(np.array([M[(f_ >= a) & (f_ < b)].mean(0) for a, b in zip(ed[:-1], ed[1:])]) + 1e-6)
    F = (F - F.mean(1, keepdims=True)) / (F.std(1, keepdims=True) + 1e-9)
    dur = min(bar * 0.85, 1.9); L = int(dur * 100)

    def patch(t):
        a = int(round((t - 0.08) * 100))
        if a < 0 or a + L > F.shape[1]: return None
        p = F[:, a:a + L]; return (p - p.mean()) / (p.std() + 1e-9)

    def tpl(ts):
        P = [p for p in (patch(t) for t in ts) if p is not None]
        if not P: return None
        T = np.median(np.stack(P), 0); return (T - T.mean()) / (T.std() + 1e-9)
    idx = {tx: [i for i in range(n) if keys[i] == tx] for tx in texts}
    pos = G[path]
    E1 = {}
    for tx in texts:
        T = tpl(pos[idx[tx]]); sim = np.zeros(K)
        if T is not None:
            for k in range(K):
                p = patch(G[k]); sim[k] = 0 if p is None else (p * T).mean()
        z = (sim - np.median(sim)) / (np.percentile(sim, 95) - np.median(sim) + 1e-9)
        E1[tx] = E0[tx] + 1.5 * np.clip(z, -1, 1.5)
    path = run(E1); pos = G[path].copy()
    hits = np.array([H[keys[i]][path[i]] for i in range(n)])
    lags = np.arange(-0.30, 0.301, 0.01)
    for r in range(3):
        new = pos.copy()
        for tx in texts:
            T = tpl(pos[idx[tx]])
            if T is None: continue
            for i in idx[tx]:
                best, bt = -9, pos[i]
                for lag in lags:
                    p = patch(G[path[i]] + lag)
                    if p is None: continue
                    c = (p * T).mean() - 0.15 * abs(lag)
                    if c > best: best, bt = c, G[path[i]] + lag
                new[i] = bt
        pos = new
    heard = ~np.isnan(hits)
    shift = float(np.median(hits[heard] - pos[heard])) if heard.sum() >= 3 else 0.0
    start = pos + shift - LEAD
    lagc = np.arange(-0.6, 0.301, 0.01)
    for tx in texts:
        if not chant(tx): continue
        for r in range(2):
            T = tpl(start[idx[tx]] + LEAD)
            if T is None: break
            for i in idx[tx]:
                cs = np.array([-9 if (p := patch(start[i] + LEAD + l)) is None else (p * T).mean() for l in lagc])
                start[i] += lagc[int(np.argmax(cs >= cs.max() - 0.05))]
    # chant lines: keep each inside its gap (after the line before has been sung, before the next line)
    eighth = (beats[1:] - beats[:-1]).mean() / 2
    for i in range(n):
        if not chant(keys[i]): continue
        lo = start[i - 1] + 0.85 * nsyl[keys[i - 1]] * eighth if i else 0.0
        hi = start[i + 1] - 0.95 * len(keys[i].split()) * eighth if i + 1 < n else start[i] + 9
        start[i] = min(max(start[i], lo), max(lo, hi))
    src = ['chant' if chant(keys[i]) else ('heard' if heard[i] else 'matched') for i in range(n)]
    log(f'lyrics: {n} lines, {int(heard.sum())} heard, lead {LEAD}s, anchor shift {shift:+.3f}s')
    return start, src, nsyl

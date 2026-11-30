#!/usr/bin/env python3
"""Song map: one JSON per master that every video engine reads instead of guessing timings.

    songmap.py <master.flac|wav> <lyrics.txt> <out songmap.json> [--work DIR] [--whisper medium.en]

What it measures
  - tempo, beats, downbeats and labelled sections (intro/verse/chorus/bridge/outro) with All-In-One (allin1),
    which first splits the song into stems with Demucs;
  - every sung word of lyrics.txt, timed by forcing the known lyric text onto the isolated vocal with
    WhisperX's wav2vec2 aligner. Whisper's own transcript is used only to find roughly where each lyric
    line is sung; the words written to the map are always the lyric sheet's words.

Every line carries a confidence and a `source`:
  "aligned"      the line was found in the transcript and every word was force-aligned;
  "partial"      found, but some words could not be force-aligned (their times are interpolated);
  "interpolated" not found in the transcript (ad lib, whisper, or Suno sang something else): times are
                 spread between its neighbours and MUST be checked by ear before captions ship.

Heavy, analysis-only dependencies (see requirements.txt). Separated stems stay in --work and are never
published. Run with an isolated venv: `python -I scripts/songmap/songmap.py ...`.
"""
import argparse, difflib, hashlib, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SCHEMA = 1
TOKEN = re.compile(r"[a-z0-9']+")


def norm(w: str) -> str:
    w = w.lower().replace('’', "'")
    return ''.join(TOKEN.findall(w)).strip("'")


def parse_lyrics(path: str):
    """lyrics.txt -> [{section, text}] in order; [Tags] set the section, other lines are sung lines."""
    lines, section = [], ''
    for raw in open(path, encoding='utf-8'):
        s = raw.strip()
        if not s:
            continue
        m = re.fullmatch(r'\[(.+)\]', s)
        if m:
            tag = m.group(1).split(':')[0].strip()
            if tag.lower() not in ('whispered', 'spoken', 'end'):
                section = tag
            continue
        lines.append({'section': section, 'text': s})
    return lines


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def _rms_db(audio, a, b):
    import numpy as np
    x = audio[int(a * 16000):int(b * 16000)]
    if len(x) < 160:
        return -120.0
    return float(20 * np.log10(np.sqrt(np.mean(x.astype('float64') ** 2)) + 1e-9))


def _voice_floor(audio):
    """A vocal-activity threshold for the isolated vocal: 30 dB under its loud passages (95th pct of 50 ms RMS)."""
    import numpy as np
    n = len(audio) // 800
    fr = audio[:n * 800].reshape(n, 800).astype('float64')
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    return float(np.percentile(db, 95) - 30)


_FLOOR = {}


def voiced(audio, a, b):
    f = _FLOOR.setdefault(id(audio), _voice_floor(audio))
    return _rms_db(audio, a, b) > f


def vocal_onset(audio, a, b):
    """First 100 ms window in [a, b) where the vocal stem is active, or None."""
    t = a
    while t < b - 0.1:
        if voiced(audio, t, t + 0.1):
            return round(t, 3)
        t += 0.05
    return None


def structure(master, work):
    import natten_legacy
    natten_legacy.install()          # allin1 was trained on NATTEN ops that NATTEN 0.20+ removed
    import allin1
    r = allin1.analyze(master, out_dir=f'{work}/struct', demix_dir=f'{work}/demix', spec_dir=f'{work}/spec',
                       device='cpu', keep_byproducts=True)
    stem = os.path.splitext(os.path.basename(master))[0]
    vocals = f'{work}/demix/htdemucs/{stem}/vocals.wav'
    sections = [{'start': round(s.start, 2), 'end': round(s.end, 2), 'label': s.label}
                for s in r.segments if s.label not in ('start', 'end') and s.end - s.start > 0.5]
    return {'bpm': r.bpm, 'beats': [round(b, 3) for b in r.beats], 'downbeats': [round(b, 3) for b in r.downbeats],
            'beat_positions': list(r.beat_positions), 'sections': sections}, vocals


class _OneSentence:
    """WhisperX only uses NLTK's Punkt to split a segment into sentences. Lyric lines are aligned one line
    at a time, so one sentence per segment is exact, and the Punkt data download is not needed."""
    def span_tokenize(self, text):
        return [(0, len(text))]


def asr_words(vocals, model_name):
    import whisperx
    import whisperx.alignment
    whisperx.alignment.nltk_load = lambda *_a, **_k: _OneSentence()
    audio = whisperx.load_audio(vocals)
    model = whisperx.load_model(model_name, 'cpu', compute_type='int8', language='en',
                                vad_options={'vad_onset': 0.3, 'vad_offset': 0.2})
    res = model.transcribe(audio, batch_size=4, language='en')
    am, meta = whisperx.load_align_model(language_code='en', device='cpu')
    al = whisperx.align(res['segments'], am, meta, audio, 'cpu', return_char_alignments=False)
    words = [w for s in al['segments'] for w in s.get('words', []) if 'start' in w and norm(w['word'])]
    return audio, am, meta, words


def match(lyric_tokens, asr_tokens):
    """Monotonic DP alignment of lyric words to transcript words; fuzzy word similarity >= 0.6 counts."""
    n, m = len(lyric_tokens), len(asr_tokens)
    sim = lambda a, b: 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()
    NEG = -1e9
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    P = [[0] * (m + 1) for _ in range(n + 1)]
    gap = -0.35
    for i in range(1, n + 1):
        D[i][0], P[i][0] = D[i - 1][0] + gap, 1
    for j in range(1, m + 1):
        D[0][j], P[0][j] = D[0][j - 1] + gap * 0.3, 2     # unmatched transcript words (ad libs) cost less
    for i in range(1, n + 1):
        a = lyric_tokens[i - 1]
        for j in range(1, m + 1):
            s = sim(a, asr_tokens[j - 1])
            diag = D[i - 1][j - 1] + (s if s >= 0.6 else NEG)
            up, left = D[i - 1][j] + gap, D[i][j - 1] + gap * 0.3
            best = max(diag, up, left)
            D[i][j], P[i][j] = best, (0 if best == diag else 1 if best == up else 2)
    pairs, i, j = {}, n, m
    while i > 0 or j > 0:
        p = P[i][j] if i > 0 and j > 0 else (1 if j == 0 else 2)
        if p == 0:
            pairs[i - 1] = j - 1; i -= 1; j -= 1
        elif p == 1:
            i -= 1
        else:
            j -= 1
    return pairs


def build(master, lyrics_path, out, work, whisper_model):
    t0 = time.time()
    os.makedirs(work, exist_ok=True)
    smap, vocals = structure(master, work)
    t1 = time.time()
    lines = parse_lyrics(lyrics_path)
    audio, am, meta, words = asr_words(vocals, whisper_model)
    import whisperx
    t2 = time.time()

    # 1) rough placement: lyric words <-> transcript words
    lt, owner = [], []
    for li, ln in enumerate(lines):
        for w in ln['text'].split():
            if norm(w):
                lt.append(norm(w)); owner.append(li)
    at = [norm(w['word']) for w in words]
    pairs = match(lt, at)
    found = {}
    for k, j in pairs.items():
        found.setdefault(owner[k], []).append(j)

    # 2) force-align each found line's exact lyric text inside a padded window around its transcript span
    dur = len(audio) / 16000
    result = []
    for li, ln in enumerate(lines):
        n_tok = sum(1 for w in ln['text'].split() if norm(w))
        js = found.get(li, [])
        entry = {'section': ln['section'], 'text': ln['text'], 'start': None, 'end': None, 'words': [],
                 'matched': len(js), 'tokens': n_tok}
        if js and len(js) / n_tok >= 0.4:
            s = max(0.0, words[min(js)]['start'] - 0.6)
            e = min(dur, words[max(js)]['end'] + 0.6)
            a = whisperx.align([{'text': ln['text'], 'start': s, 'end': e}], am, meta, audio, 'cpu',
                               return_char_alignments=False)
            ws = [w for seg in a['segments'] for w in seg.get('words', [])]
            entry['words'] = [{'text': w['word'], 'start': round(w['start'], 3) if 'start' in w else None,
                               'end': round(w['end'], 3) if 'end' in w else None} for w in ws]
        result.append(entry)

    # 3) fill gaps: words without times inside a line, then whole lines, interpolate between known neighbours
    for e in result:
        ws = e['words']
        if ws:
            known = [i for i, w in enumerate(ws) if w['start'] is not None]
            if known:
                e['start'], e['end'] = ws[known[0]]['start'], ws[known[-1]]['end']
                for i, w in enumerate(ws):
                    if w['start'] is None:
                        lo = max([k for k in known if k < i], default=None)
                        hi = min([k for k in known if k > i], default=None)
                        a = ws[lo]['end'] if lo is not None else e['start']
                        b = ws[hi]['start'] if hi is not None else e['end']
                        w['start'] = w['end'] = round((a + b) / 2, 3)
                        w['interpolated'] = True
                e['source'] = 'partial' if len(known) < len(ws) else 'aligned'
    timed = [i for i, e in enumerate(result) if e['start'] is not None]
    for i, e in enumerate(result):
        if e['start'] is not None:
            continue
        lo = max([k for k in timed if k < i], default=None)
        hi = min([k for k in timed if k > i], default=None)
        a = result[lo]['end'] if lo is not None else 0.0
        b = result[hi]['start'] if hi is not None else dur
        gap = [k for k in range((lo if lo is not None else -1) + 1, hi if hi is not None else len(result))]
        span = (b - a) / max(len(gap), 1)
        pos = gap.index(i)
        ga, gb = a + pos * span, a + (pos + 1) * span
        ln_words = toks = e['text'].split()
        sung = 0.55 * len(toks) + 1.0                       # a generous sung length for this many words
        on = vocal_onset(audio, ga, gb)                     # first vocal activity in its share of the gap
        st = on if on is not None else max(ga, gb - sung)
        e['start'], e['end'] = round(st, 3), round(min(gb, st + sung), 3)
        step = (e['end'] - e['start']) / max(len(toks), 1)
        e['words'] = [{'text': w, 'start': round(e['start'] + k * step, 3), 'end': round(e['start'] + (k + 1) * step, 3),
                       'interpolated': True} for k, w in enumerate(ln_words)]
        e['source'] = 'interpolated'
    for e in result:
        e['confidence'] = round(e.pop('matched') / max(e.pop('tokens'), 1), 2)
        mid = (e['start'] + e['end']) / 2
        for s in smap['sections']:
            if s['start'] <= mid < s['end']:
                e['structure'] = s['label']; break

    counts = {k: sum(1 for e in result if e['source'] == k) for k in ('aligned', 'partial', 'interpolated')}
    al = [w for e in result if e['source'] != 'interpolated' for w in e['words'] if not w.get('interpolated')]
    on_voice = sum(1 for w in al if voiced(audio, w['start'], max(w['end'], w['start'] + 0.05)))
    counts['words_on_voice'] = round(on_voice / max(len(al), 1), 3)
    out_doc = {
        'schema': SCHEMA,
        'master': os.path.basename(master),
        'master_sha256': sha256(master),
        'duration': round(dur, 3),
        'made_with': {'structure': 'allin1 harmonix-all (Demucs htdemucs stems)',
                      'words': f'WhisperX {whisper_model} transcript for placement, wav2vec2 forced alignment of lyrics.txt'},
        **smap,
        'lines': result,
        'stats': {**counts, 'lines': len(result),
                  'seconds': {'structure': round(t1 - t0), 'words': round(time.time() - t1)}},
    }
    with open(out, 'w') as f:
        json.dump(out_doc, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(json.dumps(out_doc['stats']))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('master'); ap.add_argument('lyrics'); ap.add_argument('out')
    ap.add_argument('--work', default='renders/songmap')
    ap.add_argument('--whisper', default='medium.en')
    a = ap.parse_args()
    build(a.master, a.lyrics, a.out, a.work, a.whisper)

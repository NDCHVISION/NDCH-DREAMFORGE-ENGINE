"""Rebuild FREQ 005 lyric captions from the take as sung (Dec 19, 2026).

The first captions placed the written sheet line by line, but take 1 does not follow the sheet: it repeats sections,
moves the tags and has three instrumental gaps (2:40-2:53, 3:46-4:00, 4:22-4:35). This timeline comes from the
separated vocal stem (demucs htdemucs) read word by word with faster-whisper small.en, checked against vocal energy.
Every line is either "I prioritize myself" or one of the four tags. Run from this folder:
    python3 prep/realign_captions.py [outdir_for_srt]
"""
import json, sys, os
L = json.load(open('prep/lyric_timeline_aligned.json'))
P = 'I prioritize myself'
CUTS = {  # ass name: (start in song, length, position, srt name); starts and lengths match finish.py CUTS
    'youtube': (0, None, '960,975', 'full_4m40'),
    'full': (0, None, '540,1440', None),
    'short': (104.66, 175.98, '540,1440', 'cut3m'),
    'short59': (190.80, 58.46, '540,1440', 'short'),
    'hook': (190.80, 15.589, '540,1440', 'hook'),
}
def ass_t(t):
    cs = round(t * 100); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"
def srt_t(t):
    ms = round(t * 1000); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
def secs(s):
    h, m, x = s.split(':'); return int(h) * 3600 + int(m) * 60 + float(x)
outdir = sys.argv[1] if len(sys.argv) > 1 else None
for name, (st, ln, pos, srtname) in CUTS.items():
    f = f'captions_{name}.ass'; src = open(f, encoding='utf-8').read().split('\n')
    keep = [l for l in src if l.strip() and not (l.startswith('Dialogue') and ',Aff,' in l)]
    end = [l for l in src if ',End,' in l]
    lim = ln if ln else 280.5
    if end: lim = min(lim, secs(end[0].split(',')[1]) - 0.05)
    new, S = [], []
    for a, b, t in L:
        a2, b2 = max(a - st, 0), min(b - st, lim)
        if b2 - a2 < 0.35: continue
        fad = '\\fad(0,200)' if a2 == 0 else '\\fad(160,200)'
        txt = 'I prioritize {\\1c&H6AC4E9&}myself{\\1c&HEEF2F6&}' if t == P else t
        new.append(f'Dialogue: 1,{ass_t(a2)},{ass_t(b2)},Aff,,0,0,0,,{{\\pos({pos})\\blur1.5{fad}}}{txt}')
        S.append((a2, b2, t))
    open(f, 'w', encoding='utf-8').write('\n'.join(keep + new) + '\n')
    if outdir and srtname:
        with open(os.path.join(outdir, f'FREQ_005_I_PRIORITIZE_MYSELF_{srtname}_lyrics.srt'), 'w', encoding='utf-8') as o:
            o.write('\n'.join(f'{i+1}\n{srt_t(a)} --> {srt_t(b)}\n{t}\n' for i, (a, b, t) in enumerate(S)))
    print(name, len(new), 'lines')

"""FREQ captions from a songmap (any song, any lyric sheet), in the FREQ 001/002 style of scripts/freq_captions.py.

    python linecaptions.py songmap.json OUTDIR --number 004 --title "I TAKE CARE OF MYSELF" --key myself \
        [--cut3m START:LEN] [--short START:LEN] [--hook-clip START:LEN]

Every line is shown exactly as the lyric sheet has it (word for word), key word in gold. Chant lines (one word
repeated, like "Up, up, up...") appear word by word on the beat, the last word in gold. Lines of more than four
words wrap to two lines on vertical, the longer part last. Header "NDCH FREQ <n>" throughout and an end card in the
last 3 s, except on the hook clip, which loops.
"""
import argparse, json, os, re

WHITE, GOLD = '&HEEF2F6&', '&H6AC4E9&'
LAYOUT = {
    'vertical': dict(w=1080, h=1920, aff=124, head=44, head_v=190, end=92, end_small=44, pos=(540, 1440), end_pos=(540, 1470), two_lines=True),
    'youtube': dict(w=1920, h=1080, aff=78, head=34, head_v=56, end=72, end_small=34, pos=(960, 975), end_pos=(960, 960), two_lines=False),
}


def ts(t):
    t = max(0.0, t); h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f'{int(h)}:{int(m):02d}:{s:05.2f}'


def header(L, font='NDCH Freq Serif', shadow=0):
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {L['w']}
PlayResY: {L['h']}
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Aff,{font},{L['aff']},&H00EEF2F6,&H000000FF,&H40000000,&H80000000,0,0,0,0,100,100,1,0,1,4,{shadow},5,60,60,0,1
Style: Head,{font},{L['head']},&H006AC4E9,&H000000FF,&H60000000,&H00000000,0,0,0,0,100,100,22,0,1,1.5,0,8,60,60,{L['head_v']},1
Style: End,{font},{L['end']},&H00EEF2F6,&H000000FF,&H40000000,&H00000000,0,0,0,0,100,100,24,0,1,3,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def bare(w):
    return re.sub(r"[^a-z0-9']", '', w.lower())


def gold(w, key):
    return f'{{\\1c{GOLD}}}{w}{{\\1c{WHITE}}}' if key and bare(w) == bare(key) else w


def seps(n, two_lines):
    s = [' '] * max(0, n - 1)
    if two_lines and n > 4:
        s[n // 2 - 1] = '\\N'          # longer part last
    return s


def line_text(ln, key, two_lines):
    ws = ln['text'].split(); sp = seps(len(ws), two_lines)
    if ws and ws[-1].endswith('.') and not ws[-1].endswith('..'): ws[-1] = ws[-1][:-1]   # house style: no closing full stop
    if ln.get('how') != 'chant':
        return ''.join(gold(w, key) + (sp[i] if i < len(sp) else '') for i, w in enumerate(ws))
    out = []
    for i, (w, wd) in enumerate(zip(ws, ln['words'])):
        on = int(round((wd['start'] - ln['start']) * 1000)) + 80
        tag = f'{{\\alpha&HFF&\\t({on},{on + 60},\\alpha&H00&)}}'
        last = i == len(ws) - 1
        out.append(tag + (f'{{\\1c{GOLD}}}{w}{{\\1c{WHITE}}}' if last else w) + (sp[i] if i < len(sp) else ''))
    return ''.join(out)


def build(lines, L, start, dur, a, opener=False, card=True):
    end_t = start + dur; card_at = end_t - 3.0 if card else end_t + 0.1
    tag = f'NDCH {a.series} {a.sep}{a.number}'
    out = [header(L, a.font, a.shadow), f"Dialogue: 0,{ts(0)},{ts(card_at - start)},Head,,0,0,0,,{{\\blur1}}{tag}\n"]
    if a.title_card and start < 0.5 and card:   # opening title card on the full cuts: series tag, title, subtitle
        ex, ey = L['end_pos']
        out.append(f"Dialogue: 1,{ts(0.3)},{ts(a.title_card)},End,,0,0,0,,{{\\pos({ex},{ey - L['end'] * 5.5})\\blur1.5\\fad(400,600)}}"
                   f"{{\\fs{L['end_small']}\\1c{GOLD}\\fsp18}}{tag}\\N{{\\fs{L['end']}\\1c{WHITE}\\fsp24}}{a.title}"
                   + (f"\\N{{\\fs{L['end_small']}\\fsp10}}{a.subtitle}" if a.subtitle else '') + '\n')
    x, y = L['pos']; first = True
    for i, ln in enumerate(lines):
        ch = ln.get('how') == 'chant'
        s = ln['start'] - (0.08 if ch else 0.06)
        nxt = lines[i + 1]['start'] if i + 1 < len(lines) else ln['end'] + 0.3
        e = min(nxt - 0.06, max(ln['end'], ln['start'] + 1.2) + 0.25)
        if e <= start + 0.05 or s >= card_at - 0.1: continue
        s2, e2 = max(s, start), min(e, card_at - 0.1)
        if e2 - s2 < 0.6 or (ch and s2 > s): continue
        fad = '\\fad(0,200)' if ch else '\\fad(160,200)'
        if opener and first:
            if s2 - start > 0.3:
                raise SystemExit(f'cut at {start:.2f} s does not open on a sung line (first line at {s2:.2f} s)')
            s2, fad = start, '\\fad(0,200)'
        first = False
        out.append(f"Dialogue: 1,{ts(s2 - start)},{ts(e2 - start)},Aff,,0,0,0,,{{\\pos({x},{y})\\blur1.5{fad}}}"
                   + line_text(ln, a.key, L['two_lines']) + '\n')
    if card:
        ex, ey = L['end_pos']
        title = a.title if not L['two_lines'] or len(a.title) <= 13 else (a.title_lines or a.title)
        out.append(f"Dialogue: 1,{ts(card_at - start + 0.2)},{ts(end_t - start - 0.1)},End,,0,0,0,,"
                   f"{{\\pos({ex},{ey})\\blur1.5\\fad(500,500)}}{title}\\N{{\\fs{L['end_small']}\\1c{GOLD}\\fsp18}}{tag}\n")
    return ''.join(out)


def check(lines, sheet):
    """Captions must match the sung lyrics word for word: compare against the lyric sheet's sung lines."""
    want = [l.strip() for l in open(sheet) if l.strip() and not l.strip().startswith('[')]
    got = [l['text'] for l in lines]
    bad = [(i, w, g) for i, (w, g) in enumerate(zip(want, got)) if w != g]
    if len(want) != len(got) or bad:
        raise SystemExit(f'captions differ from the lyric sheet: {len(want)} vs {len(got)} lines, first differences {bad[:3]}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('songmap'); ap.add_argument('out')
    ap.add_argument('--number', required=True); ap.add_argument('--title', required=True); ap.add_argument('--title-lines')
    ap.add_argument('--key'); ap.add_argument('--lyrics', help='lyric sheet to check against, word for word')
    ap.add_argument('--cut3m'); ap.add_argument('--short'); ap.add_argument('--hook-clip')
    ap.add_argument('--series', default='FREQ'); ap.add_argument('--sep', default='', help="between series and number, e.g. '· '")
    ap.add_argument('--font', default='NDCH Freq Serif'); ap.add_argument('--shadow', type=float, default=0)
    ap.add_argument('--title-card', type=float, default=0, help='opening title card on the full cuts until this many seconds')
    ap.add_argument('--subtitle'); ap.add_argument('--no-opener', action='store_true', help='cut3m need not open on a sung line')
    a = ap.parse_args()
    sm = json.load(open(a.songmap)); lines = sm['lines']; dur = sm['duration']
    if a.lyrics: check(lines, a.lyrics)
    os.makedirs(a.out, exist_ok=True)
    jobs = [('captions_full', 'vertical', 0.0, dur, {}), ('captions_youtube', 'youtube', 0.0, dur, {})]
    rng = lambda s: list(map(float, s.split(':')))
    if a.cut3m: s, d = rng(a.cut3m); jobs.append(('captions_short', 'vertical', s, d, {'opener': not a.no_opener}))
    if a.short: s, d = rng(a.short); jobs.append(('captions_short59', 'vertical', s, d, {}))
    if a.hook_clip:
        s, d = rng(a.hook_clip)
        if not 15 <= d <= 25: raise SystemExit(f'hook clip is {d} s: keep it 15 to 25 s')
        jobs.append(('captions_hook', 'vertical', s, d, {'opener': True, 'card': False}))
    for name, lay, s, d, kw in jobs:
        p = os.path.join(a.out, name + '.ass'); open(p, 'w').write(build(lines, LAYOUT[lay], s, d, a, **kw)); print(p)


if __name__ == '__main__':
    main()

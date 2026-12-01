"""Cut the FREQ 002 // Visual upload files from the rendered plates.

  python3 make_cuts.py PLATE_DIR AUDIO.wav OUT_DIR [names...]

Each cut: plate window + exact-lyric captions (retimed from the track's own .ass files)
+ corner tag + the verified binaural audio, with a static gain to land near -14 LUFS
(a static gain keeps the two tones exactly as built). Reels end by dissolving into their
own first frame so they loop.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
TRACK = os.path.join(ROOT, 'freq', 'tracks', '002_MASTER_MY_FOCUS')
FONTS = os.path.join(ROOT, 'assets', 'fonts')
sys.path.insert(0, HERE)
from text import corner_layer  # noqa: E402

PLATES, AUDIO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
WORK = os.path.join(OUT, '_work')
os.makedirs(WORK, exist_ok=True)
NAME = 'FREQ_002_MASTER_MY_FOCUS_VISUAL'
DUR = 216.86

# name: (format, start, end, loop dissolve, title card)
CUTS = {
    'youtube':  ('h', 0.0, DUR, False, True),
    'vertical': ('v', 0.0, DUR, False, False),
    'cut3m':    ('v', 36.6, 36.6 + 179.0, True, False),
    'short':    ('v', 108.0, 108.0 + 58.8, True, False),
    'hook':     ('v', 108.0, 125.6, True, False),
}


def ts(s):
    s = max(0.0, s)
    h = int(s // 3600)
    m = int(s % 3600 // 60)
    return f'{h}:{m:02d}:{s % 60:05.2f}'


def parse_ts(x):
    h, m, s = x.split(':')
    return int(h) * 3600 + int(m) * 60 + float(s)


def halo(parts):
    """A soft dark halo under a sung line, so cream and gold still read where the picture turns gold.

    Same position and fades as the line, the words' shapes only (no karaoke), fill clear, a wide
    blurred near-black border. On the dark scenes it disappears into the night.
    """
    p = list(parts)
    text = p[9]
    pos = re.search(r'\\pos\([^)]*\)', text)
    fad = re.search(r'\\fad\([^)]*\)', text)
    plain = re.sub(r'\{[^}]*\}', '', text)
    tags = (pos[0] if pos else '') + (fad[0] if fad else '')
    p[0], p[8] = 'Dialogue: 0', 'halo'
    p[9] = '{' + tags + '\\1a&HFF&\\3c&H0B0D0E&\\3a&H20&\\bord22\\blur16}' + plain
    return ','.join(p)


def build_ass(fmt, start, end, title):
    src = open(os.path.join(TRACK, 'captions_youtube.ass' if fmt == 'h' else 'captions_full.ass')).read()
    head, _, body = src.partition('[Events]')
    lines = body.strip().splitlines()
    fmt_line, events = lines[0], [l for l in lines[1:] if l.startswith('Dialogue:')]
    out = []
    for ev in events:
        parts = ev.split(',', 9)
        style = parts[3]
        if style == 'Head':
            continue  # the series tag rides in the corner instead
        a, b = parse_ts(parts[1]), parse_ts(parts[2])
        if b <= start or a >= end:
            continue
        na, nb = a - start, min(b, end) - start
        text = parts[9]
        if a < start + 0.35 and style == 'Aff':
            # a reel opens on the sung line already on screen: drop its fade-in
            na = 0.0
            text = re.sub(r'\\fad\((\d+),(\d+)\)', r'\\fad(0,\2)', text)
            if a < start:
                # karaoke reveals are relative to the line start: shift them
                shift = int(round((start - a) * 1000))
                text = re.sub(r'\\t\((\d+),(\d+),', lambda m: f'\\t({max(0, int(m[1]) - shift)},{max(1, int(m[2]) - shift)},', text)
        parts[1], parts[2], parts[9] = ts(na), ts(nb), text
        out.append(','.join(parts))
        if style == 'Aff':
            out.append(halo(parts))
    if title:
        out.insert(0, 'Dialogue: 2,0:00:00.00,0:00:02.20,End,,0,0,0,,{\\pos(960,250)\\blur1.5\\fad(250,450)}MASTER MY FOCUS'
                      '\\N{\\fs34\\1c&H6AC4E9&\\fsp20}NDCH FREQ 002 // VISUAL')
    p = os.path.join(WORK, f'{fmt}_{start:.2f}_{end:.2f}.ass')
    open(p, 'w').write(head + '[Events]\n' + fmt_line + '\n' + '\n'.join(out) + '\n')
    return p


def corner_png(fmt):
    p = os.path.join(WORK, f'corner_{fmt}.png')
    W, H = (1920, 1080) if fmt == 'h' else (1080, 1920)
    corner_layer(W, H, vertical=fmt == 'v').save(p)
    return p


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-3000:])
    return r


def loudness(path, start=0.0, dur=None):
    cmd = ['ffmpeg', '-hide_banner', '-nostats', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + \
          ['-i', path, '-filter_complex', 'ebur128=peak=true', '-f', 'null', '-']
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    summ = err[err.rfind('Summary:'):]
    I = float(re.search(r'I:\s+(-?[\d.]+) LUFS', summ)[1])
    tp = float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', summ)[1])
    return I, tp


def esc(p):
    return p.replace('\\', '\\\\').replace(':', '\\:').replace("'", "\\'")


def make(name):
    fmt, s, e, loop, title = CUTS[name]
    dur = e - s
    plate = os.path.join(PLATES, f'plate_{fmt}.mp4')
    ass = build_ass(fmt, s, e, title)
    corner = corner_png(fmt)
    # audio gain: aim -14 LUFS integrated, keep true peak at or under -1.2 dBTP
    I, tp = loudness(AUDIO, s, dur)
    gain = min(-14.0 - I, -1.2 - tp)
    fade = 0.8 if loop else 0.0
    afilt = f'volume={gain:.2f}dB,afade=t=in:d=0.03' + (f',afade=t=out:st={dur - fade:.3f}:d={fade}' if loop else '')
    vf = f"[0:v]trim=start={s}:duration={dur},setpts=PTS-STARTPTS,ass='{esc(ass)}':fontsdir='{esc(FONTS)}'[c];" \
         f"[c][1:v]overlay=0:0:format=auto[o]"
    stage = os.path.join(WORK, f'{name}_stage.mp4') if loop else os.path.join(OUT, f'{NAME}_{name}.mp4')
    enc = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '17' if not loop else '14', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
           '-r', '24', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
    aenc = ['-c:a', 'aac', '-b:a', '320k', '-ar', '48000']
    run(['ffmpeg', '-v', 'error', '-y', '-i', plate, '-i', corner, '-ss', str(s), '-t', str(dur), '-i', AUDIO,
         '-filter_complex', vf + f';[2:a]{afilt}[a]', '-map', '[o]', '-map', '[a]', *enc, *aenc,
         '-movflags', '+faststart', '-t', str(dur), stage])
    if loop:
        # dissolve the last 0.8 s into the cut's own first frame, so the platform's loop is seamless
        first = os.path.join(WORK, f'{name}_first.png')
        run(['ffmpeg', '-v', 'error', '-y', '-i', stage, '-frames:v', '1', first])
        final = os.path.join(OUT, f'{NAME}_{name}.mp4')
        xf = f'[0:v]settb=1/24,setpts=PTS-STARTPTS,setsar=1[a];[1:v]format=yuv420p,setsar=1,fps=24,settb=1/24[b];[a][b]xfade=transition=fade:duration={fade}:offset={dur - fade:.3f}[v]'
        run(['ffmpeg', '-v', 'error', '-y', '-i', stage, '-loop', '1', '-t', str(fade), '-i', first,
             '-filter_complex', xf, '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
             '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', '24', '-colorspace', 'bt709', '-color_primaries', 'bt709',
             '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', '-t', f'{dur:.3f}', final])
        stage = final
    fI, ftp = loudness(stage)
    info = dict(file=os.path.basename(stage), start=s, end=e, duration=round(dur, 2), gain_db=round(gain, 2),
                lufs=round(fI, 1), true_peak_dbtp=round(ftp, 1))
    print(json.dumps(info), flush=True)
    return info


if __name__ == '__main__':
    names = sys.argv[4:] or list(CUTS)
    res = [make(n) for n in names]
    json.dump(res, open(os.path.join(WORK, 'cuts.json'), 'w'), indent=2)

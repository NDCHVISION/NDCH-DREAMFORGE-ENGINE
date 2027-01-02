"""Hook Reels for NDCH LEDGER carousels: hook push-in, three hard-cut text beats, end card, back to frame one (loop).

Usage: python3 hook_reels.py ANTON.ttf OUT_DIR SLIDES_DIR [SLIDES_DIR ...]   (makes every entry in reel_beats.json it finds a hook slide for)
Beats live in reel_beats.json; *stars* mark the gold words, | breaks a line, LABEL# adds a small label on top. Run new beats through ChatGPT Astra before rendering.
The slide's "SWIPE" cue is removed (nobody can swipe a Reel) and text stays clear of Instagram's right-hand buttons.
Video only, silent AAC track: add the sound in the Instagram app before posting.
Beats replaced one long card on Dec 31, 2026 after Gemini scored that version 5.5 to 8.
Every beat holds 2.4 s or more (hold()), and the end card 3 s: Gemini called 1.5 s beats, then 2 s beats, too fast. Each beat has to pay off the title.
"""
import glob, json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BG, GOLD, WHITE = (10, 10, 10), (232, 182, 72), (242, 242, 242)
W, H, FPS, CX, SAFE = 1080, 1920, 30, 540, 800      # SAFE: widest text line, clears the button rail

def hook_frame(path):
    s = np.asarray(Image.open(path).convert('RGB')).astype(float).copy()
    # bright paper behind the series tag and logo washes them out: darken the pale pixels there, then redraw the logo
    is_gold = lambda p: (p[..., 0] > 120) & (p[..., 2] / np.maximum(p[..., 0], 1) < .5)
    d = s[..., 0] - s[..., 2]                                                  # the thin gold rule the logo sits on: a 2 px row yellower than the rows around it
    score = {y: np.median(d[y:y + 2, 160:440].mean(0) - np.maximum(d[y - 5, 160:440], d[y + 6, 160:440])) for y in range(440, 740)}
    ly = max(score, key=score.get) + 1
    assert score[ly - 1] > 25, f'gold rule not found in {path}'
    z = s[ly - 240:ly + 80]; n = len(z)
    pale = (z.min(2) / np.maximum(z.max(2), 1) > .45) & (z.max(2) > 80)
    m = Image.fromarray((pale * 255).astype('uint8')).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.MinFilter(19)).filter(ImageFilter.GaussianBlur(7))
    m = np.asarray(m).astype(float) / 255
    keep = is_gold(z); yy = np.arange(n) + ly - 240                         # only the tag, the rule and the title are protected
    xx = np.arange(W); tag = (abs(yy - (ly - 92)) < 20)[:, None] & (abs(xx - CX) < 228)[None] & (z[..., 2] / np.maximum(z[..., 0], 1) < .43)
    keep &= tag | ((abs(yy - ly) < 4) | (yy > ly + 55))[:, None]
    g = np.asarray(Image.fromarray((keep * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8))).astype(float) / 255
    edge = np.clip(np.arange(n) / 90, 0, 1) * np.clip(np.arange(n)[::-1] / 30, 0, 1)
    z *= (1 - .85 * m * (1 - g) * edge[:, None])[..., None]
    logo = Image.open(os.path.join(HERE, 'reel_logo.png')).convert('RGB'); lw = 112
    lg = np.asarray(logo.resize((lw, round(lw * logo.height / logo.width)), Image.LANCZOS)).astype(float)
    al = np.clip((lg.max(2) - 14) / 40, 0, 1)[..., None]; y0, x0 = ly - lg.shape[0] // 2, CX - lw // 2
    box = s[y0:y0 + lg.shape[0], x0:x0 + lw]; box[:] = box * (1 - al) + lg * al
    k = np.ones(161) / 161                          # rebuild the SWIPE rows from their neighbours, smoothed sideways
    sm = lambda r: np.stack([np.convolve(np.pad(r[:, c], 80, 'edge'), k, 'valid') for c in range(3)], 1)
    a, b = sm(s[1196:1205].mean(0)), sm(s[1272:1281].mean(0))
    for y in range(1205, 1272):
        t = (y - 1204) / 68; s[y] = a * (1 - t) + b * t
    for i in range(150):
        t = i / 149; s[1200 + i] = s[1200 + i] * (1 - t) + np.array(BG) * t
    im = Image.new('RGB', (W, H), BG); im.paste(Image.fromarray(s.clip(0, 255).astype('uint8')), (0, 0))
    return im

def beat_frame(text, ttf):
    """| breaks a line, *stars* make words gold, LABEL# in front puts a small gold label on top."""
    label, text = text.split('#') if '#' in text else ('', text)
    L = [[(seg, i % 2 == 1) for i, seg in enumerate(l.split('*')) if seg] for l in text.split('|')]
    plain = [''.join(s for s, _ in l) for l in L]; size = min(190, 2 * int(380 / len(L)))    # five lines stay clear of the top bar
    while max(ImageFont.truetype(ttf, size).getlength(p) for p in plain) > SAFE: size -= 2
    f = ImageFont.truetype(ttf, size); lh = size * 1.18; y = 800 - lh * len(L) / 2
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle((CX - 40, y - 46, CX + 40, y - 41), fill=GOLD)
    if label:
        ls = min(64, int(64 * SAFE / ImageFont.truetype(ttf, 64).getlength(label)))
        d.text((CX, y - 80), label, font=ImageFont.truetype(ttf, ls), fill=GOLD, anchor='mb')
    for l, p in zip(L, plain):
        x = CX - f.getlength(p) / 2
        for seg, g in l:
            d.text((x, y), seg, font=f, fill=GOLD if g else WHITE); x += f.getlength(seg)
        y += lh
    return im

def hold(b):
    """Seconds a beat stays up: 3.5 words a second plus 1 s, a dollar figure counting as two words."""
    t = b.split('#')[-1]
    return max(2.4, (len(re.split(r'[ |]', t)) + t.count('$')) / 3.5 + 1)

def end_frame(ttf):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    logo = Image.open(os.path.join(HERE, 'reel_logo.png')); im.paste(logo, (CX - logo.width // 2, 560))
    f = ImageFont.truetype(ttf, 128); s = ImageFont.truetype(ttf, 56)
    for t, y in (('FULL BREAKDOWN', 850), ('ON THE GRID.', 1000)): d.text((CX, y), t, font=f, fill=GOLD, anchor='mt')
    d.text((CX, 1180), 'NDCH.LEDGER', font=s, fill=WHITE, anchor='mt')
    return im

def build(name, hook, beats, ttf, out):
    shots = [(hook_frame(hook), 3.0, .07)]
    shots += [(beat_frame(b, ttf), hold(b), .035) for b in beats]
    shots += [(end_frame(ttf), 3.0, .02), (shots[0][0], .4, 0)]
    with tempfile.TemporaryDirectory() as d:
        ins, fc = [], []
        for i, (im, t, grow) in enumerate(shots):
            im.save(f'{d}/{i}.png'); ins += ['-i', f'{d}/{i}.png']; n = round(t * FPS)
            fc.append(f"[{i}:v]scale=4320:-1:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv444p,"
                      f"zoompan=z='1+{grow}*on/{n}':x='iw/2-(iw/zoom/2)':y='ih*0.42-(ih/zoom*0.42)':d={n}:s={W}x{H}:fps={FPS},setsar=1[s{i}]")
        n = len(shots); fc.append(''.join(f'[s{i}]' for i in range(n)) + f'concat=n={n}:v=1,format=yuv420p[v]')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
            '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', f'{n}:a', '-shortest', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart',
            os.path.join(out, name + '.mp4')], check=True)
    return sum(s[1] for s in shots)

if __name__ == '__main__':
    ttf, out, *dirs = sys.argv[1:]
    for n, beats in json.load(open(os.path.join(HERE, 'reel_beats.json'))).items():
        found = [p for d in dirs for p in glob.glob(os.path.join(d, f'*_entry_{n}_*_01.jpg'))]
        if not found: print(n, 'no hook slide, skipped'); continue
        slug = re.search(rf'entry_{n}_(.+)_01\.jpg$', found[0])[1].upper()
        print(n, round(build(f'{n}_NDCH_LEDGER_{slug}_hook_reel', found[0], beats, ttf, out), 1), 's', flush=True)

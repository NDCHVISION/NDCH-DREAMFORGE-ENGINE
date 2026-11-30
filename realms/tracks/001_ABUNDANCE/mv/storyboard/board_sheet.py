#!/usr/bin/env python3
"""REALMS 001 Abundance storyboard sheet: 15 captioned cut-paper panels, 4 across, each labelled with its time
(from the word-aligned master), section, what happens and what the music does.

usage: board_sheet.py <captioned panel dir> <out.png>
"""
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = __file__.rsplit('/realms/', 1)[0]
SERIF = f'{ROOT}/assets/fonts/CormorantGaramond-Bold.ttf'
SANS, SANSB = '/usr/share/fonts/opentype/inter/Inter-Regular.otf', '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
PANELS = [  # t (s, a moment inside the setup), section, action, sound
    (5, 'Intro', 'Home shot: rain on iron-framed glass, a spade by the bench; warm light breaks in at top right.', 'harp, rain, birdsong'),
    (37, 'Verse 1', 'Close-up: two working hands on the seed envelopes, one labelling the sunflower packet.', 'harp, upright bass'),
    (48, 'Verse 1', 'Close-up: the garden plan, sunflower row first; the seed ledger beside it, pen moving.', 'harp, bass'),
    (62, 'Pre-chorus', 'The bearded grower in forest flannel at the glass door, hand on the latch; spade by the bench.', 'strings rise, brushed drums'),
    (90, 'Chorus 1', 'Wide of the room: the glass turns gold, he waters; rope coil on the bench; the bell rings.', 'choir doubles the hook'),
    (118, 'Verse 2', 'A neighbour in an ochre shirt brings a drooping plant; he repots it. Sunflowers in bud.', 'highlife guitar, walking bass'),
    (132, 'Verse 2', 'Close-up: the sowing hand drops seed; one row runs seed, sprout, bud, open sunflower.', 'guitar, bass, horn echo'),
    (140, 'Pre-chorus 2', 'Back at the glass door, taller sunflowers behind.', 'horn echoes, harmony deepens'),
    (160, 'Chorus 2', 'Wider and fuller: four sunflowers open, the neighbour stays; the bell rings.', 'strings soaring, choir'),
    (184, 'Instrumental', 'Guitar and harp rest by the glass; birds cross. No caption.', 'guitar and harp trade'),
    (208, 'Bridge', 'The leather chair by the window, plank wall, tea, one sunflower; slow push-in.', 'one voice, harp only'),
    (219, 'Build', 'A hand pushes the glass door outward; a sunflower field beyond.', 'strings and choir swell'),
    (240, 'Final chorus', 'Everything in bloom, sunflowers both sides, the field through the open door; he leans on the spade.', 'key change, full ensemble'),
    (270, 'Outro', 'Close-up: two open brown hands full of sunflower seed, bright glass behind.', 'harp and guitar fade'),
    (292, 'End', 'One sunflower on the bench in full light; the last second fades back to the dawn glass for the loop.', 'single voice'),
]
INK, SUB, BG = (38, 32, 28), (105, 95, 88), (245, 242, 235)


def wrap(d, text, font, width):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if cur and d.textlength(t, font=font) > width: out.append(cur); cur = w
        else: cur = t
    return out + [cur]


def main(src, out):
    PW, PH, G, COLS = 720, 405, 36, 4
    rows = -(-len(PANELS) // COLS)
    TXT, HEAD = 150, 150
    W, H = COLS * PW + (COLS + 1) * G, HEAD + rows * (PH + TXT + G) + G
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    ft, fs = ImageFont.truetype(SERIF, 64), ImageFont.truetype(SANS, 24)
    d.text((G, 34), 'REALMS 001 · ABUNDANCE · storyboard v2', font=ft, fill=INK)
    d.text((G, 108), 'Cut paper (animate) with sunflowers. 15 setups from the lyrics, none held over ~20 s. Times from the word-aligned master; the song is 4:58.', font=fs, fill=SUB)
    fh, fb, fm = ImageFont.truetype(SANSB, 24), ImageFont.truetype(SANS, 21), ImageFont.truetype(SANS, 19)
    for i, (t, sec, act, snd) in enumerate(PANELS):
        r, c = divmod(i, COLS)
        x, y = G + c * (PW + G), HEAD + r * (PH + TXT + G)
        im.paste(Image.open(f'{src}/p_{t}.png').convert('RGB').resize((PW, PH), Image.LANCZOS), (x, y))
        d.text((x, y + PH + 10), f'{i + 1}  ·  {t // 60}:{t % 60:02d}  ·  {sec}', font=fh, fill=INK)
        yy = y + PH + 44
        for line in wrap(d, act, fb, PW)[:3]:
            d.text((x, yy), line, font=fb, fill=INK); yy += 27
        d.text((x, yy + 2), 'Sound: ' + snd, font=fm, fill=SUB)
    im.save(out, optimize=True)
    print(out, im.size)


if __name__ == '__main__':
    main(*sys.argv[1:3])

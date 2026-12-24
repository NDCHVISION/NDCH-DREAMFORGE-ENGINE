"""THE RECALL S2 motion reel: the timeline, worked out from the narrator's lines and the music's beat grid.

Each slide lasts from its cut to its line's end plus a breath, rounded up to whole beats, so every cut lands on
a beat of the reel's own music, Anansesem (The Recall) (Suno, Dec 7 2026, the creator's chosen take: an Akan
storyteller's instrumental, Bb major, 12/8 at 92.3 dotted-quarter beats a minute). The bed is the take's opening
joined, on a beat, to its own ending, so that the outro's resolving notes arrive as the end card lands.

Writes timeline.json. usage: python3 timeline.py
"""
import json, glob, math
import numpy as np, librosa

BEAT = 0.65016               # measured: one dotted-quarter beat of the 12/8 timeline
HEAD_START = 1.30             # the take is entered here, so its first beat (1.49 s) lands 0.19 s into the reel
GRID0 = 0.19                  # first beat, in reel time
LEAD, TAIL = 0.30, 0.35       # the line starts this long after the cut; this much breath after it
LEAD1 = 0.12 - 1.28  # v2.4: the opening line starts 0.12 s into the reel, under the cold open (COLD 1.4 s)                  # the opening line starts almost at once (the first frame is already in motion)
CHORD = 189.17                # the outro's resolving note (the ritardando settles on Bb), in the take
STEADY_END = 184.5            # the 12/8 grid holds steady until here, then the outro slows
SILENT = set()                 # v5: every line voiced (the creator wants all ten read)
SILENT_BEATS = 4               # 2.6 s: long enough to read the line
END_CARD = 0.6  # v2 template (was 4.4)                # the chord's bloom and decay, over the end card and the dissolve back to the opening

vo = sorted(glob.glob('vo/*.wav'))
speech = []
for f in vo:
    y, sr = librosa.load(f, sr=None)
    iv = librosa.effects.split(y, top_db=40)
    speech.append((iv[0][0] / sr, iv[-1][1] / sr))

starts, durs, vo_at = [], [], []
t = 0.0
for i, (a, b) in enumerate(speech):
    if i in SILENT:
        d = SILENT_BEATS * BEAT
        starts.append(round(t, 4)); durs.append(round(d, 4)); vo_at.append(None); t += d; continue
    lead = LEAD1 if i == 0 else LEAD
    need = lead + (b - a) + TAIL
    if i == len(speech) - 1:
        need = lead + (b - a) + 0.25          # the last line flows straight into the end card's chord
    n = math.ceil((need - 1e-6) / BEAT)
    if i == 0:                                # the first cut must land on the take's grid (it starts at GRID0)
        d = GRID0 + n * BEAT
    else:
        d = n * BEAT
    starts.append(round(t, 4)); durs.append(round(d, 4)); vo_at.append(round(t + lead - a, 4))
    t += d
end_card = t                                  # the chord lands here
# the head plays until join_at (on its own grid), then the take's ending from join_to (a beat of the ending's
# steady grid). The outro after STEADY_END slows, so the join is made inside the steady part and the end card is
# moved to wherever the resolving note then falls (the last slide grows or shrinks by under half a beat).
y, sr = librosa.load('anansesem.wav', sr=22050)
_, bt = librosa.beat.beat_track(y=y, sr=sr, units='time')
steady = bt[(bt > 150) & (bt < STEADY_END)]
want_to = CHORD - 10.5                         # about 10 s of the ending: the last build and the outro
join_to = float(steady[np.argmin(abs(steady - want_to))])
k = round((end_card - (CHORD - join_to) - GRID0) / BEAT); join_at_grid = GRID0 + k * BEAT
end_card = join_at_grid + (CHORD - join_to)
durs[-1] = round(end_card - starts[-1], 4)
total = end_card + END_CARD
subcuts = []
STEP = {0: 2, 1: 2, 2: 2, 5: 2, 6: 2}
for i in range(len(starts)):
    if i == 7: continue                           # CATCH keeps its own fall camera
    st = STEP.get(i, 3); k = st
    while starts[i] + k * BEAT < starts[i] + durs[i] - 1.2 * BEAT:
        subcuts.append(round(starts[i] + k * BEAT, 4)); k += st
tl = dict(beat=BEAT, starts=starts, durs=durs, vo_at=vo_at, vo=[f for f in vo],
          speech=[[round(a, 3), round(b, 3)] for a, b in speech], end_card=round(end_card, 4),
          join_at=round(join_at_grid, 4), join_to=round(join_to, 4), head_start=HEAD_START, chord=CHORD, total=round(total, 4), subcuts=subcuts)
json.dump(tl, open('timeline.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in tl.items() if k not in ('vo', 'speech')}, indent=None))

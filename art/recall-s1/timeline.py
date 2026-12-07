"""THE RECALL S1 motion reel: the timeline, worked out from the narrator's lines and the music's beat grid.

Each slide lasts from its cut to its line's end plus a breath, rounded up to whole beats, so every cut lands on
a beat of Four Notes, Four Phases. The bed is the take's opening joined, on a beat, to its own ending, so that the
final sunlit chord (178.9 s into the take) blooms exactly as the end card lands.

Writes timeline.json. usage: python3 timeline.py
"""
import json, glob, math
import numpy as np, librosa

BEAT = 60 / 143.55            # measured; the counting figure runs on this grid
GRID0 = 0.19                  # first beat in the take
LEAD, TAIL = 0.30, 0.35       # the line starts this long after the cut; this much breath after it
LEAD1 = 0.12                  # the opening line starts almost at once (the first frame is already in motion)
CHORD = 178.89                # the final chord's onset in the take
JOIN_TO = 168.34              # where the head joins the ending (an onset on the beat, same G-major colour)
SILENT = {2, 3, 4, 5}           # v3: PRICE, CALABASH, WRONG TURN and PLUMB play under music alone (lines in the art); PLUMB's silence makes the stillness before the storm
SILENT_BEATS = 6               # 2.5 s: long enough to read the line
END_CARD = 3.2                # the chord's bloom and decay, over the end card and the dissolve back to the opening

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
join_at = end_card - (CHORD - JOIN_TO)        # head plays 0..join_at, then the ending from JOIN_TO
# keep the join on the head's beat grid (it already is: every cut is on the grid; the join is chord-relative)
k = round((join_at - GRID0) / BEAT); join_at_grid = GRID0 + k * BEAT
join_to = CHORD - (end_card - join_at_grid)  # whole beats before the chord, so the ending's own grid lines up
total = end_card + END_CARD
tl = dict(beat=BEAT, starts=starts, durs=durs, vo_at=vo_at, vo=[f for f in vo],
          speech=[[round(a, 3), round(b, 3)] for a, b in speech], end_card=round(end_card, 4),
          join_at=round(join_at_grid, 4), join_to=round(join_to, 4), chord=CHORD, total=round(total, 4))
json.dump(tl, open('timeline.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in tl.items() if k not in ('vo', 'speech')}, indent=None))

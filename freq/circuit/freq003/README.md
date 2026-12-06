# FREQ 003 — THE TRACKER

Code-only three.js anime for *I Trust My Judgment and My Instincts* (130.95 BPM, 3:21).
Its worlds are built for this song alone and share nothing with FREQ 004's gym, lake and city.

| Song time | Page / mode | Beat |
| --- | --- | --- |
| 0:00–0:17 | forest intro | night trail; he kneels, reads the tracks, stands and looks |
| 0:17–0:32 | forest move | walk into a run between the trunks; stops and listens |
| 0:32–0:45 | forest sprint | first drop; breaks out of the trees |
| 0:45–0:60 | mesa climb | runs to the canyon wall and climbs three ledges |
| 1:00–1:16 | mesa desert | breakdown; kneels and reads the ground under a meteor shower |
| 1:16–1:29 | mesa storm | drop; shadowboxing in rain with lightning on the downbeats |
| 1:29–1:45 | temple stairs | climbs the great stair between braziers |
| 1:45–1:59 | temple hall | glyph hall |
| 1:59–2:24 | temple sanctum | drops; rings, oculus beam, rising into the light |
| 2:24–2:30 | temple exit | dawn; walks out of the door |
| 2:30–3:01 | mesa dunewalk / dunerun | sunrise dunes; walk into a full run |
| 3:01–3:16 | montage | 16 half-bar shots from these worlds only |
| 3:16–3:21 | forest intro (end) | loops into frame one |

Build a page: `head.js + <world>_world.js + post.js + <world>_time.js` (see the one-line python in the session notes).
Render: `./render_all.sh` and `./render_b.sh` (two workers), then `plates.sh`, `finish.py`, `fastcuts.py`, then `npm run freq:qc`.
Hero GLBs come from the private yt-freq files (`freq/mixamo/`), never this repo.

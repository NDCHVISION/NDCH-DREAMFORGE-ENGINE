"""Episode timeline: which act the engine plays at each moment of a song, and on what local clock.

The locked look's choreography ("ascent": walk into the light, hood, look up, climb one stair per hit, arms wide)
is authored on the FREQ 002 hook's clock: six sung lines, then fourteen eighth-note hits, 17.77 s.
A scene plays that act over any window of a song by warping the song's own moments onto it: each line start
lands on a reference line, each hit on a reference stair, so the walk, the cuts and the climb fall on the new song.

episode.json:
  {"songmap": "songmap.json", "fps": 30, "dur": 225.0,
   "scenes": [{"from": 0.0, "to": 17.8, "act": "ascent"}, ...]}       # scenes may leave gaps (held black / title)
  a scene may give "markers": song times for its start, each reference line, each reference hit and its end
usage: python episode.py episode.json             # print each scene's markers and the warp's worst stretch
"""
import json, sys, numpy as np
import rig

REF = {'ascent': dict(lines=list(rig.HOOKS_L), hits=list(rig.UPS_L), dur=17.77)}


def scene_markers(sm, sc):
    """Song-time markers for one scene: the first n line starts in it, then the hits (chant words if sung,
    else eighth notes from the next downbeat), matched to the act's reference markers."""
    ref = REF[sc['act']]; a, b = sc['from'], sc['to']
    lines = [l for l in sm['lines'] if a - 0.3 <= l['start'] < b]
    allhits = [w['start'] for l in lines if l.get('how') == 'chant' for w in l['words']]
    sung = [l['start'] for l in lines if l.get('how') != 'chant']
    if allhits:                      # the act's lines come before its hits: use the sung lines that lead into them
        sung = [t for t in sung if t < allhits[0]][-len(ref['lines']):]
    else:
        sung = sung[:len(ref['lines'])]
    after = sung[-1] if sung else a
    hits = [h for h in allhits if after < h < b][:len(ref['hits'])]
    if len(hits) < len(ref['hits']):  # no chant here: climb on eighth notes from the next downbeat, or spread to fit
        eighth = 30 / sm['bpm']; d0 = next((d for d in sm['downbeats'] if d > after + 1.0), after + 1.0)
        hits = [d0 + i * eighth for i in range(len(ref['hits']))]
        if hits[-1] > b - 0.5:
            hits = list(np.linspace(after + 0.6, b - 0.5, len(ref['hits'])))
    song = [a] + sung + hits + [b]
    for i in range(1, len(song) - 1):        # back-to-back chant lines can touch: keep the clock moving forward
        song[i] = max(song[i], song[i - 1] + 0.03)
    refm = [0.0] + ref['lines'][:len(sung)] + ref['hits'] + [ref['dur']]
    return np.array(song), np.array(refm)


class Episode:
    def __init__(self, path):
        self.cfg = json.load(open(path)); base = path.rsplit('/', 1)[0] if '/' in path else '.'
        sp = self.cfg['songmap']; self.sm = json.load(open(sp if sp.startswith('/') else f'{base}/{sp}'))
        self.fps = self.cfg.get('fps', 30); self.dur = self.cfg.get('dur', self.sm['duration'])
        self.scenes = []
        for sc in self.cfg['scenes']:
            if 'markers' in sc:      # explicit song times for [from] + lines + hits + [to] (e.g. a bar grid, see realms/)
                ref = REF[sc['act']]; r = np.array([0.0] + ref['lines'] + ref['hits'] + [ref['dur']]); s = np.array(sc['markers'])
                if len(s) != len(r): raise SystemExit(f"scene {sc['from']}: {len(s)} markers, the act needs {len(r)}")
            else:
                s, r = scene_markers(self.sm, sc)
            if np.any(np.diff(s) <= 0): raise SystemExit(f'scene {sc} markers are not in order: {np.round(s, 2)}')
            self.scenes.append((sc, s, r))

    def local(self, t):
        """(act, local time) for song time t, or (None, None) between scenes."""
        for sc, s, r in self.scenes:
            if sc['from'] <= t < sc['to']:
                return sc['act'], float(np.interp(t, s, r))
        return None, None

    def report(self):
        for sc, s, r in self.scenes:
            long = np.diff(r) > 1.0; st = (np.diff(r) / np.diff(s))[long] if long.any() else np.diff(r) / np.diff(s)
            warn = "" if 0.7 <= st.min() and st.max() <= 1.4 else "  <- stretched: this window does not fit the act, re-cut the scene or use another act"
            print(f"{sc['act']} {sc['from']:.2f}-{sc['to']:.2f}: {len(s) - 2} markers, clock runs x{st.min():.2f} to x{st.max():.2f}{warn}")


if __name__ == '__main__':
    Episode(sys.argv[1]).report()

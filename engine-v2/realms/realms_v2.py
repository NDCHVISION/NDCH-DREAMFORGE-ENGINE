"""REALMS music videos on Engine V2: one command per step, one per cut.

    python engine-v2/realms/realms_v2.py prep   001_ABUNDANCE        # songmap, episode (8-bar scenes), captions, watermarks
    python engine-v2/realms/realms_v2.py finish 001_ABUNDANCE <role>  # role: youtube | vertical | cut3m | short | hook
    python engine-v2/realms/realms_v2.py qc     001_ABUNDANCE        # spec check + sizes + SHA-256 of every finished file

Picture masters come from engine-v2/chunkrender.py (see engine-v2/README.md): renders/realms_v2/<NNN>/pic_vertical.mp4
(9:16) and pic_youtube.mp4 (16:9, DFE_ASPECT=16:9). cut3m, short and hook are cut from the vertical master.

Inputs (track folder realms/tracks/<NNN_NAME>/): songs/*.flac (master), lyrics.txt, mv/song.json (the checked
word timing that V1 used for its captions), mv/realm.json (release.gainDb, hook window, palette), DUET_ORDERS.md windows
(cut3m and short below). Audio is the binaural release WAV from `npm run freq:binaural` (its name in WAV below).

Spec (issue #279 and the house rules): H.264 High yuv420p TV range BT.709, CRF 17 (<= 18) capped at 24 Mbps (the
engine's grain would otherwise run past 100 Mbps); qc checks the measured video average is >= 10 Mbps. AAC 320k 48 kHz,
-14 +-1 LUFS, true peak <= -1 dBTP, cream flat NDCH mark 80 px at 80 % opacity, captions with a shadow.
"""
import glob, hashlib, json, math, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
V2 = os.path.join(ROOT, 'engine-v2')
sys.path.insert(0, V2)

TRACKS = {
    '001_ABUNDANCE': dict(
        number='001', title='ABUNDANCE', subtitle='THIS IS ABUNDANCE', key='abundance',
        stem='REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural',
        cut3m=(114.0, 292.0, 2.0),          # DUET_ORDERS.md: 1:54 to 4:52, 2 s fade
        short=(211.0, 270.0, 1.5),          # DUET_ORDERS.md: 3:31 to 4:30, 1.5 s fade
        hook_bars=(83, 89),                 # final chorus "This is abundance ... ring the bell", 6 bars, loops
    ),
    '002_SOVEREIGN': dict(
        number='002', title='SOVEREIGN', subtitle='I AM SOVEREIGN', key='sovereign',
        stem='REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural',
        cut3m=(165.8, 323.2, 0.0),          # DUET_ORDERS.md: 2:45.8 to the end, the song ends on its own hush
        short=(236.0, 292.0, 1.5),          # DUET_ORDERS.md: 3:56 to 4:52, 1.5 s fade just before "I choose"
        # final chorus "I am sovereign, I am steady ... Hold the lamp and let it burn": 5 bars that start one beat
        # early so the pickup "I am" is in; both ends sit on beat 4, so it still loops on the same point of the bar
        hook_at=(263.36, 281.20), hook_pickup_beats=1,
        mark='gold',                        # DUET_ORDERS.md: dark night-sea song, gold holds throughout
        bpm_hint=68,                        # the beat tracker reads 134 (double time) without it
        grid='song',                        # its bar 1 sits one beat early on this song; use the checked grid in mv/song.json
        scene_bars=4,                       # 4 bars at 67 BPM = 14.3 s, the act's own pace (8 bars would run it at x0.62)
    ),
}
ROLES = ('youtube', 'vertical', 'cut3m', 'short', 'hook')


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode: sys.exit(f"{' '.join(cmd[:3])}...: {r.stderr[-1500:]}")
    return r


def paths(track):
    nnn = track.split('_')[0]
    tdir = os.path.join(ROOT, 'realms', 'tracks', track)
    work = os.path.join(ROOT, 'renders', 'realms_v2', nnn)
    os.makedirs(work, exist_ok=True)
    master = glob.glob(os.path.join(tdir, 'songs', '*.flac'))[0]
    return nnn, tdir, work, master


def scene_markers(a, b):
    """Uniform warp of the ascent act (episode.REF) onto song time [a, b): lines, hits and end in proportion."""
    import rig
    ref = [0.0] + list(rig.HOOKS_L) + list(rig.UPS_L) + [17.77]
    return [a + r * (b - a) / 17.77 for r in ref]


def prep(track):
    T = TRACKS[track]; nnn, tdir, work, master = paths(track)
    prepd = os.path.join(work, 'prep')
    if not os.path.exists(os.path.join(prepd, 'env.json')):
        sh([sys.executable, os.path.join(V2, 'songprep', 'songprep.py'), master, prepd]
           + (['--bpm-hint', str(T['bpm_hint'])] if 'bpm_hint' in T else []))
    sm = json.load(open(os.path.join(prepd, 'songmap.json')))
    song = json.load(open(os.path.join(tdir, 'mv', 'song.json')))
    # captions: the checked word timing V1 used (mv/song.json), in songmap form
    sm['lines'] = [dict(text=l['text'], start=l['start'], end=l['end'], how='sung',
                        words=[dict(w=w['w'], start=w['start'], end=w['end']) for w in l['words']]) for l in song['lines']]
    if T.get('grid') == 'song':   # the checked beat grid V1 used (mv/song.json) in place of the tracker's
        sm.update(bpm=song['bpm'], beats=song['beats'], downbeats=song['downbeats'])
    json.dump(sm, open(os.path.join(work, 'songmap.json'), 'w'))
    # scenes: one ascent per 8 bars (scene_bars), cut on the downbeat; the first runs from frame 0 so the hook starts on frame one
    d = sm['downbeats']; dur = sm['duration']; lead = 0.07
    nb = T.get('scene_bars', 8)
    starts = [0.0] + [d[i] - lead for i in range(nb, len(d) - nb // 2, nb)]
    ends = starts[1:] + [dur]
    scenes = [dict({'from': round(a, 3), 'to': round(b, 3), 'act': 'ascent'}, markers=[round(x, 4) for x in scene_markers(a, b)])
              for a, b in zip(starts, ends)]
    ep = dict(songmap='songmap.json', fps=30, dur=dur, scenes=scenes)
    json.dump(ep, open(os.path.join(work, 'episode.json'), 'w'), indent=1)
    import episode
    episode.Episode(os.path.join(work, 'episode.json')).report()
    # hook window: whole bars, so it loops on the bar line
    if 'hook_at' in T:   # bar lines nearest the given times, less the pickup beats
        near = lambda t: min(d, key=lambda x: abs(x - t)); pick = T.get('hook_pickup_beats', 0) * 60.0 / sm['bpm']
        hook = (near(T['hook_at'][0]) - pick - lead, near(T['hook_at'][1]) - pick - lead)
    else:
        hb = T['hook_bars']; hook = (d[hb[0]] - lead, d[hb[1]] - lead)
    json.dump(dict(hook=hook, cut3m=T['cut3m'], short=T['short']), open(os.path.join(work, 'windows.json'), 'w'))
    # captions (linecaptions.py, REALMS style)
    cap = os.path.join(work, 'captions')
    sh([sys.executable, os.path.join(V2, 'songprep', 'linecaptions.py'), os.path.join(work, 'songmap.json'), cap,
        '--number', T['number'], '--series', 'REALMS', '--sep', '· ', '--font', 'Cormorant Garamond', '--shadow', '2',
        '--title', T['title'], '--subtitle', T['subtitle'], '--key', T['key'], '--title-card', '4.2', '--no-opener',
        '--cut3m', f"{T['cut3m'][0]}:{T['cut3m'][1] - T['cut3m'][0]}", '--short', f"{T['short'][0]}:{T['short'][1] - T['short'][0]}",
        '--hook-clip', f'{hook[0]:.3f}:{hook[1] - hook[0]:.3f}'])
    # watermarks: flat mark (cream unless the track says gold), 80 px, 80 % opacity, top right inside the safe area
    from PIL import Image
    mark = Image.open(os.path.join(ROOT, 'assets', 'brand', 'flat', f"ndch_mark_flat_{T.get('mark', 'cream')}_512.png")).convert('RGBA')
    mark = mark.resize((80, round(80 * mark.height / mark.width)), Image.LANCZOS)
    a = mark.split()[3].point(lambda v: round(v * 0.8)); mark.putalpha(a)
    for name, (w, h), (x, y) in (('vertical', (1080, 1920), (1080 - 80 - 64, 150)), ('youtube', (1920, 1080), (1920 - 80 - 72, 60))):
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); im.paste(mark, (x, y), mark); im.save(os.path.join(work, f'mark_{name}.png'))
    print('prep done:', work, f'{len(scenes)} scenes, hook {hook[0]:.2f}-{hook[1]:.2f}')


def release_wav(track):
    nnn, tdir, work, master = paths(track)
    wav = os.path.join(work, TRACKS[track]['stem'] + '.wav')
    if not os.path.exists(wav):
        sys.exit(f'missing {wav}: npm run freq:binaural -- --protocol DreamForge {master} --out {work}, then rename it to that name')
    return wav


def finish(track, role):
    T = TRACKS[track]; nnn, tdir, work, master = paths(track)
    realm = json.load(open(os.path.join(tdir, 'mv', 'realm.json')))
    gain = realm.get('release', {}).get('gainDb', 0.0)
    if role == 'hook':   # realm.json release.hook.gainDb: extra trim on the hook (the loud final chorus), added to the release gain
        gain += realm.get('release', {}).get('hook', {}).get('gainDb', 0.0)
    win = json.load(open(os.path.join(work, 'windows.json')))
    night = realm.get('palette', {}).get('night', '#1A1A1A').replace('#', '0x')
    wav = release_wav(track)
    pic = os.path.join(work, 'pic_youtube.mp4' if role == 'youtube' else 'pic_vertical.mp4')
    cap = {'youtube': 'captions_youtube', 'vertical': 'captions_full', 'cut3m': 'captions_short',
           'short': 'captions_short59', 'hook': 'captions_hook'}[role]
    cap = os.path.join(work, 'captions', cap + '.ass')
    mark = os.path.join(work, 'mark_youtube.png' if role == 'youtube' else 'mark_vertical.png')
    dur_full = float(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', pic]).stdout)
    a, b, fade = {'cut3m': tuple(win['cut3m']), 'short': tuple(win['short']), 'hook': (*win['hook'], 0.0)}.get(role, (0.0, dur_full, 0.0))
    b = min(b, dur_full); dur = b - a
    fonts = os.path.join(ROOT, 'assets', 'fonts')
    vf = f"[0:v]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS[p];[p][1:v]overlay=0:0,ass={cap}:fontsdir={fonts}"
    af = f"[2:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,volume={gain:.2f}dB"
    if role == 'hook':     # seamless loop: the last 0.5 s of picture and sound cross into the first 0.5 s
        x = 0.5
        vf = (f"[0:v]trim={a:.4f}:{b + x:.4f},setpts=PTS-STARTPTS,split[h0][h1];[h0]trim=0:{dur:.4f},setpts=PTS-STARTPTS[body];"
              f"[h1]trim={dur:.4f}:{dur + x:.4f},setpts=PTS-STARTPTS[tail];[body][tail]xfade=transition=fade:duration={x}:offset={dur - x:.4f}[l];"
              f"[l][1:v]overlay=0:0,ass={cap}:fontsdir={fonts}")
        # sound: the bar line after the window crossfades into its own start
        af = (f"[2:a]atrim={a:.4f}:{b + x:.4f},asetpts=PTS-STARTPTS,volume={gain:.2f}dB,asplit[s0][s1];"
              f"[s0]atrim=0:{dur - x:.4f},asetpts=PTS-STARTPTS[sa];[s1]atrim={dur - x:.4f}:{dur + x:.4f},asetpts=PTS-STARTPTS[sb];"
              f"[sa][sb]acrossfade=d={x}:c1=tri:c2=tri")
        af = af.replace('[sa][sb]acrossfade', '[sa][sb]acrossfade')
    if role == 'short' and fade:   # picture and sound fade out to the realm's night colour, never to full black
        vf += f",fade=t=out:st={dur - fade:.3f}:d={fade}:c={night}"
    if fade:
        af += f",afade=t=out:st={dur - fade:.3f}:d={fade}"
    vf += ",format=yuv420p[v]"; af += ",aresample=48000[a]"
    out = os.path.join(work, f"{T['stem']}_{role}.mp4")
    sh(['ffmpeg', '-v', 'error', '-y', '-i', pic, '-i', mark, '-i', wav, '-filter_complex', vf + ';' + af,
        '-map', '[v]', '-map', '[a]', '-t', f'{dur:.4f}',
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-maxrate', '24M', '-bufsize', '48M', '-profile:v', 'high',
        '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', out])
    print(check(out))


def check(path):
    j = json.loads(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,bit_rate:stream=codec_name,width,height,pix_fmt,'
                       'color_range,color_space,bit_rate,avg_frame_rate', '-of', 'json', path]).stdout)
    v = next(s for s in j['streams'] if s['codec_name'] == 'h264'); dur = float(j['format']['duration'])
    vbr = int(v.get('bit_rate') or 0) / 1e6
    err = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', err)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', err)[-1])
    ok = dict(bitrate=vbr >= 10.0, loudness=abs(I + 14) <= 1.0, true_peak=tp <= -1.0, format=v['pix_fmt'] == 'yuv420p'
              and v.get('color_range') == 'tv' and v.get('color_space') == 'bt709')
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''): h.update(blk)
    return dict(file=os.path.basename(path), bytes=os.path.getsize(path), sha256=h.hexdigest(), seconds=round(dur, 2),
                size=f"{v['width']}x{v['height']}", video_mbps=round(vbr, 2), lufs=I, true_peak_dbtp=tp,
                verdict='PASS' if all(ok.values()) else 'FAIL ' + ','.join(k for k, x in ok.items() if not x))


def qc(track):
    T = TRACKS[track]; nnn, tdir, work, master = paths(track)
    rows = [check(p) for r in ROLES if os.path.exists(p := os.path.join(work, f"{T['stem']}_{r}.mp4"))]
    wav = os.path.join(work, T['stem'] + '.wav')
    if os.path.exists(wav):
        h = hashlib.sha256(open(wav, 'rb').read()).hexdigest()
        rows.append(dict(file=os.path.basename(wav), bytes=os.path.getsize(wav), sha256=h, verdict='release WAV'))
    json.dump(rows, open(os.path.join(work, 'qc_v2.json'), 'w'), indent=1)
    for r in rows: print(json.dumps(r))


if __name__ == '__main__':
    cmd, track = sys.argv[1], sys.argv[2]
    if cmd == 'prep': prep(track)
    elif cmd == 'finish': finish(track, sys.argv[3])
    elif cmd == 'qc': qc(track)
    else: sys.exit(__doc__)

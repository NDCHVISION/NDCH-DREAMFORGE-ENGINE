"""Resumable chunked render for full-length FREQ episodes.

Each chunk of frames is rendered and encoded straight to an intermediate H.264 file (CRF 10, closed GOP),
written under a temporary name and renamed only when complete, so a stopped run picks up where it left off.
Several workers can share one output folder:  --worker 0 --workers 2  /  --worker 1 --workers 2.

With --episode, frames run on the song's clock: each scene's act is played on its warped local clock
(episode.py), the audio envelopes are read at song time from the episode's env.json, and frames between
scenes are black.

usage: python chunkrender.py OUTDIR [--episode ep.json --env env.json] [--first F] [--last F] [--chunk 300] [--scale 1] [--sub-cap 12]
                             [--loop 12] [--worker 0 --workers 1]
       python chunkrender.py OUTDIR --concat OUT.mp4      # join finished chunks (stream copy)
"""
import argparse, glob, os, subprocess, sys, time
import numpy as np


def frames_in(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries',
                        'stream=nb_read_packets', '-of', 'csv=p=0', path], capture_output=True, text=True)
    try: return int(r.stdout.strip())
    except ValueError: return -1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--first', type=int, default=0); ap.add_argument('--last', type=int)
    ap.add_argument('--chunk', type=int, default=300); ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--sub-cap', type=int, default=12); ap.add_argument('--loop', type=int, default=0)
    ap.add_argument('--worker', type=int, default=0); ap.add_argument('--workers', type=int, default=1)
    ap.add_argument('--concat'); ap.add_argument('--episode'); ap.add_argument('--env')
    ap.add_argument('--engine', default='engine2'); ap.add_argument('--step', type=int, default=1)
    ap.add_argument('--size', help='encode at WxH (previews)'); ap.add_argument('--crf', type=int, default=10)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.concat:
        parts = sorted(q for q in glob.glob(os.path.join(a.out, 'chunk_*.mp4')) if not q.endswith('.part.mp4'))
        lst = os.path.join(a.out, 'concat.txt')
        open(lst, 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', a.concat], check=True)
        print('joined', len(parts), 'chunks,', frames_in(a.concat), 'frames ->', a.concat); return
    import importlib
    E2 = importlib.import_module(a.engine)
    W, H, FPS = E2.W, E2.H, E2.FPS
    N = int(round(E2.DUR * FPS))
    ep = None
    if a.episode:
        import json, episode as EPI
        ep = EPI.Episode(a.episode); N = int(round(ep.dur * FPS))
        senv = json.load(open(a.env)); base_env = E2.env
        cur = {'s': None, 'r': None}

        def song_env(name, t_local):   # envelopes at song time: invert the current scene's warp
            if cur['s'] is None: return base_env(name, t_local)
            ts = float(np.interp(t_local, cur['r'], cur['s'])); x = ts * senv['fps']; arr = senv[name]
            i = int(min(max(x, 0), len(arr) - 2)); f = min(max(x - i, 0.0), 1.0)
            return arr[i] * (1 - f) + arr[i + 1] * f
        E2.env = song_env

        def frame_at(f):
            t = f / FPS
            for sc, s_, r_ in ep.scenes:
                if sc['from'] <= t < sc['to']:
                    cur['s'], cur['r'] = s_, r_
                    lt = float(np.interp(t, s_, r_))
                    return e.render(lt, sub=min(a.sub_cap, E2.subframes_for(lt)))
            return np.zeros((H, W, 3), np.uint8)
    else:
        def frame_at(f):
            t = f / FPS
            return e.render(t, sub=min(a.sub_cap, E2.subframes_for(t)))
    last = min(a.last or N, N)
    e = None; frame0 = None
    for c0 in range(a.first - a.first % a.chunk, last, a.chunk):
        if (c0 // a.chunk) % a.workers != a.worker: continue
        c1 = min(c0 + a.chunk, last); fa = max(c0, a.first)
        path = os.path.join(a.out, f'chunk_{fa:06d}_{c1:06d}.mp4')
        nexp = len(range(fa, c1, a.step))
        if os.path.exists(path) and frames_in(path) == nexp:
            print('have', os.path.basename(path), flush=True); continue
        if e is None:
            e = E2.Engine2(a.scale, 3)
            if a.loop: frame0 = e.render(0.0, sub=min(a.sub_cap, E2.subframes_for(0.0))).astype(np.float32)
        tmp = path + '.part.mp4'
        vf = ['-vf', 'scale=' + a.size.replace('x', ':') + ':flags=lanczos'] if a.size else []
        enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                                '-r', str(FPS / a.step), '-i', '-'] + vf + ['-c:v', 'libx264', '-preset', 'medium', '-crf', str(a.crf),
                                '-g', str(FPS // a.step), '-keyint_min', str(FPS // a.step), '-sc_threshold', '0', '-pix_fmt', 'yuv420p',
                                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', tmp],
                               stdin=subprocess.PIPE)
        t0 = time.time()
        for f in range(fa, c1, a.step):
            img = frame_at(f)
            if a.loop and f >= N - a.loop:
                w = (f - (N - a.loop) + 1) / (a.loop + 1); w = w * w * (3 - 2 * w)
                img = (img.astype(np.float32) * (1 - w) + frame0 * w).round().astype(np.uint8)
            enc.stdin.write(img.tobytes())
        enc.stdin.close()
        if enc.wait() != 0 or frames_in(tmp) != nexp:
            print('chunk failed', path, file=sys.stderr); sys.exit(1)
        os.replace(tmp, path)
        dt = time.time() - t0
        print(f'chunk {fa}-{c1} done in {dt:.0f}s ({dt / nexp:.1f}s/frame)', flush=True)


if __name__ == '__main__':
    main()

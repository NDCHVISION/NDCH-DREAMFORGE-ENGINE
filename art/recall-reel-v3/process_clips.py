"""Chosen take + clean span -> slowed to its slide's length, 1280x1920, the master's detail put back wherever nothing
moves (motion mask against the take's first frame). Writes clips_out/s{S}_{NN}.mp4 (CRF 14) for Blender's plate."""
import json, subprocess, os, numpy as np, cv2
IN = '/home/claude/work/recall-rev/clips_in'; OUT = '/home/claude/work/recall-rev/clips_out'; os.makedirs(OUT, exist_ok=True)
# A pick may add a 4th item, 'mci': invent in-between frames for a bigger slow-down. Use it only for slow, smooth
# motion (a swim, a pour). Wings, legs and fast turns smear into ghosts under it (S7 IV and I, Dec 27, 2026), so the
# default repeats real frames and caps the slow-down at 1.3x, then holds the last frame.
PICK = {  # (season, slide): (take, span start, span end) as fractions of the take
    (4, 1): (1, 0.0, 1.0), (4, 4): (1, 0.0, 1.0), (4, 5): (1, 0.0, 0.6), (4, 8): (1, 0.0, 0.6), (4, 10): (1, 0.0, 0.9),
    (5, 3): (1, 0.0, 0.7), (5, 5): (2, 0.0, 0.8), (5, 7): (2, 0.0, 1.0), (5, 8): (1, 0.0, 0.5), (5, 10): (2, 0.0, 1.0),
    (6, 1): (1, 0.0, 1.0), (6, 5): (2, 0.0, 0.6), (6, 6): (1, 0.0, 0.6), (6, 7): (1, 0.0, 1.0)}
jobs = json.load(open('/mnt/user-data/outputs/recall_blender/jobs_all.json'))
need = {}
for j in jobs:
    if j['clip']:
        need[(j['season'], j['slide'])] = max(need.get((j['season'], j['slide']), 0), j['frames'])
for (s, n), (take, a, b) in PICK.items():
    src = f'{IN}/recall_s{s}_{n:02d}_take{take}.mp4'
    cap = cv2.VideoCapture(src); fps = cap.get(5); tot = int(cap.get(7))
    frames = []
    while True:
        ok, im = cap.read()
        if not ok: break
        frames.append(im)
    frames = frames[int(a * tot): max(int(b * tot), int(a * tot) + 8)]
    plate = cv2.imread(f'/home/claude/work/recall{s}/plates/plate{n:02d}.png')
    f0 = cv2.resize(frames[0], (1280, 1920), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    tmp = f'{OUT}/tmp_{s}_{n}.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1280x1920', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for im in frames:
        u = cv2.resize(im, (1280, 1920), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        d = cv2.GaussianBlur(np.abs(u - f0).mean(2), (0, 0), 9)
        m = np.clip((d - 6) / 14, 0, 1)[..., None]
        p.stdin.write(np.clip(plate * (1 - m) + u * m, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    span = len(frames) / fps; want = need[(s, n)] / 30.0
    mci = len(PICK[(s, n)]) > 3 and PICK[(s, n)][3] == 'mci'
    slow = min(want / span, 2.6 if mci else 1.3)
    interp = 'minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1' if mci else 'fps=30'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-vf',
                    f"setpts={slow:.4f}*PTS,{interp},tpad=stop_mode=clone:stop_duration={max(0, want - span * slow) + 0.5:.2f}",
                    '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-an', f'{OUT}/s{s}_{n:02d}.mp4'], check=True)
    os.remove(tmp)
    print(s, n, f'span {span:.2f}s slow {slow:.2f} want {want:.2f}s', flush=True)

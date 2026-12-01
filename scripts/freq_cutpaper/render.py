"""Render a FREQ 002 // Visual plate (no captions, no audio) for a song-time window.

  python3 render.py v out.mp4 [start end]
"""
import subprocess
import sys
import time
from multiprocessing import Pool

import timeline as T

fmt, out = sys.argv[1], sys.argv[2]
start = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
end = float(sys.argv[4]) if len(sys.argv) > 4 else T.DUR
W, H = T.FMT[fmt]
n = int(round((end - start) * T.FPS))
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(T.FPS),
                       '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-pix_fmt', 'yuv420p',
                       '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
t0 = time.time()
with Pool(4) as pool:
    for i, buf in enumerate(pool.imap(T.frame_bytes, [(start + k / T.FPS, fmt) for k in range(n)], chunksize=2)):
        ff.stdin.write(buf)
        if i % 240 == 0:
            print(f'{fmt} {i}/{n} {time.time() - t0:.0f}s', flush=True)
ff.stdin.close()
ff.wait()
print(f'done {out} {n} frames {time.time() - t0:.0f}s', flush=True)

"""
MOTICLIPS 003 PULLED BACK, v8: result-first opening (Dec 28, 2026).

Hook teardown of MOTICLIPS 002 (6.0x on Instagram) and 001 THE ASCENT (8.9x):
both open on the event already happening (the mask mid-break, the climber mid-step
under the stone). v7 opens on a held draw: the frames at 0, 0.5, 1 and 2 s are almost
the same and the strike waits until 14.5 s (hook-lab checks 2 and 4).

v8 is a recut of v7's own frames and sound, nothing new generated, no new wording:
  A  05 MARK first: the arrow strikes the disc, gold burst, "It only looked like retreat."
     on screen from frame one (the approved line, Astra-cleared in v7's kit)
  B  PULL, HOLD, AIM, RELEASE and the flight, exactly as v7
  C  the strike again for 0.45 s, no line, then the end card, which dissolves into A

Run from a build folder holding v7's audio as audio_v7.wav:
    python3 render_v8.py out.mp4
"""
import subprocess
import sys

import cv2
import numpy as np

import render as R

A = (R.S5, R.END)                       # MARK with the line: 3.64 s
B = (0.0, R.S5)                         # PULL .. flight: 14.54 s
C = (R.S5, R.S5 + 0.45)                 # the strike, no line
D = (R.END, R.T)                        # end card
SEGS = [A, B, C, D]
LEN = sum(b - a for a, b in SEGS)

ORIG_LAYERS = list(R.LAYERS)
LINE6 = ORIG_LAYERS[5]
# In A the last line is already up on frame one (a=0.0 marks it 'still' in set_line).
LAYERS_A = [(LINE6[0], 0.0, LINE6[2])]
LAYERS_NO6 = ORIG_LAYERS[:5]


def mapped(nt):
    """New time -> (segment index, v7 time)."""
    acc = 0.0
    for i, (a, b) in enumerate(SEGS):
        if nt < acc + (b - a) or i == len(SEGS) - 1:
            return i, a + (nt - acc)
        acc += b - a


def frame(nt):
    i, ot = mapped(nt)
    if i == 0:
        R.LAYERS[:] = LAYERS_A
        img = R.frame(ot)
        R.LAYERS[:] = ORIG_LAYERS
        return img
    if i == 2:
        R.LAYERS[:] = LAYERS_NO6
        img = R.frame(ot)
        R.LAYERS[:] = ORIG_LAYERS
        return img
    if i == 3 and R.OPEN is None:
        R.endcard(R.END)                # sets LAST and OPEN
    if i == 3:
        R.OPEN = OPEN_V8                # loop dissolves into v8's frame one
    return R.frame(ot)


def build_audio(src, out):
    """Same cut on v7's sound: 8 ms fades at each join (no clicks), then -14 LUFS."""
    parts = []
    for k, (a, b) in enumerate(SEGS):
        d = b - a
        parts.append(f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,'
                     f'afade=t=in:d=0.008,afade=t=out:st={d - 0.008:.4f}:d=0.008[s{k}]')
    chain = ';'.join(parts) + ';[s0][s1][s2][s3]concat=n=4:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', chain, '-map', '[a]', out], check=True)


if __name__ == '__main__':
    out = sys.argv[1]
    build_audio('audio_v7.wav', 'audio_v8.wav')
    R.LAYERS[:] = LAYERS_A
    OPEN_V8 = R.frame(A[0])
    R.LAYERS[:] = ORIG_LAYERS
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{R.W}x{R.H}',
                          '-r', str(R.FPS), '-i', '-', '-i', 'audio_v8.wav', '-map', '0:v', '-map', '1:a',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    n = int(round(LEN * R.FPS))
    for k in range(n):
        p.stdin.write(frame(k / R.FPS).tobytes())
        if k % 90 == 0:
            print(f'{k / R.FPS:5.1f}s / {LEN:.1f}s', flush=True)
    p.stdin.close()
    p.wait()
    print('done', out, f'{LEN:.2f}s')

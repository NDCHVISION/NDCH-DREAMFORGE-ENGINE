#!/usr/bin/env python3
"""ANECHOIC toll: frames from blender/toll.py -> the finished 7 s vertical video, picture and sound. Free, all code.

    python3 art/anechoic-flip/make_toll.py FRAMES_DIR OUT.mp4

0.0, 1.1, 2.2 s  the bell tolls. 3.3 s, where the fourth toll should land, the sound is cut dead and the bell is still.
4.1 s            the second line. It holds to 7.0 s and loops straight into the first toll.
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FRAMES, OUT = Path(sys.argv[1]), Path(sys.argv[2])
FONT = ImageFont.truetype(str(HERE.parents[1] / "assets/fonts/CormorantGaramond-Bold.ttf"), 92)
W, H, FPS, HALF, N = 1080, 1920, 30, 33, 210
CUT, LINE2 = 3 * HALF, 123
TY, LEAD = 1300, 98
SR = 48000


# ---------- sound: a bronze bell built from its partials (hum, prime, minor third, fifth, octave and up)
def toll(f0, sec, seed):
    r = np.random.default_rng(seed); t = np.arange(int(SR * sec)) / SR; out = np.zeros((len(t), 2))
    for ratio, amp, dec in ((.5, .50, 3.2), (1, .55, 2.0), (1.19, .60, 1.7), (1.5, .36, 1.3), (2.0, 1.0, 1.15), (2.51, .44, .8), (2.66, .40, .7),
                            (3.01, .62, .6), (4.17, .48, .42), (5.43, .36, .30), (6.79, .26, .21), (8.21, .18, .15), (9.8, .12, .11)):
        for ch in (0, 1):                                              # each partial is a slightly split pair, so it beats like cast metal
            for d in (-.0011, .0013):
                out[:, ch] += .5 * amp * np.exp(-t / dec) * np.sin(2 * np.pi * f0 * ratio * (1 + d * r.uniform(.6, 1.4)) * t + r.uniform(0, 2 * np.pi))
    knock = r.normal(0, 1, len(t)); knock = np.convolve(knock, np.hanning(13) / np.hanning(13).sum(), "same")
    knock = (knock - np.convolve(knock, np.ones(48) / 48, "same")) * np.exp(-t / .011)   # iron on bronze, 1 to 5 kHz
    thump = np.sin(2 * np.pi * (52 * t + 1.6 * (1 - np.exp(-t / .03)))) * np.exp(-t / .16)
    out += (5.5 * knock + 1.3 * thump)[:, None]
    return out * np.minimum(1, t / .0006)[:, None]


def sound(path):
    n = int(SR * N / FPS); mix = np.zeros((n, 2)); cut = int(SR * CUT / FPS)
    for i, g in enumerate((1.0, .95, 1.05)):                           # each one lands on the ring of the last
        b = toll(172, 5, 7 + i) * g; s = int(SR * i * HALF / FPS); e = min(n, s + len(b)); mix[s:e] += b[:e - s]
    ir_t = np.arange(int(SR * 1.6)) / SR; r = np.random.default_rng(3); L = n + len(ir_t) - 1; nf = 1 << (L - 1).bit_length()
    for ch in (0, 1):                                                  # a stone room around the bell, until the door shuts
        ir = r.normal(0, 1, len(ir_t)) * np.exp(-ir_t / .42); ir = np.convolve(ir, np.hanning(15) / 7, "same"); ir -= np.convolve(ir, np.ones(160) / 160, "same")
        ir[:int(SR * .012)] = 0; ir /= np.sqrt((ir ** 2).sum())
        mix[:, ch] += .16 * np.fft.irfft(np.fft.rfft(mix[:, ch], nf) * np.fft.rfft(ir, nf), nf)[:n]
    grow = np.interp(np.arange(n) / SR, [0, 1.1, 2.2, 3.3], [.86, .92, 1.0, 1.12]); mix = np.tanh(1.7 * mix * grow[:, None] / np.abs(mix).max()) * .9
    f = int(SR * .004); mix[cut - f:cut] *= np.linspace(1, 0, f)[:, None]; mix[cut:] = 0
    t = np.arange(n - cut) / SR                                        # the shut door: one felt thud, then a whisper of room
    mix[cut:] += (.16 * np.sin(2 * np.pi * 44 * t) * np.exp(-t / .07))[:, None]
    air = np.random.default_rng(5).normal(0, 1, (n, 2)); air = np.apply_along_axis(lambda c: np.convolve(c, np.hanning(400) / 200, "same"), 0, air)
    mix[cut:] += .0011 * air[cut:] / air.std() * np.clip(t / .3, 0, 1)[:, None]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
        v = (np.clip(mix * .7, -1, 1) * 8388607).astype("<i4"); w.writeframes(v.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes())


# ---------- picture
def text(lines):
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        w = d.textlength(l, FONT); assert (W - w) / 2 > 150, l          # clear of TikTok's right-hand buttons
        d.text(((W - w) / 2, TY + i * LEAD), l, font=FONT, fill=255)
    return np.asarray(im, np.float32)[..., None] / 255


ONE, TWO = text(["You kept", "explaining yourself."]), text(["Then you let them", "be wrong about you."])
IVORY = np.array([242, 232, 212], np.float32)
y = np.clip((np.arange(H) - 40) / 460, 0, 1); FADE = (y * y * (3 - 2 * y))[:, None, None].astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def plate(name):
    im = Image.open(FRAMES / f"{name}.png").convert("RGB"); a = np.asarray(im, np.float32)
    small = im.point(lambda v: max(0, v - 200) * 4).resize((W // 2, H // 2), Image.BILINEAR)
    glow = np.asarray(small.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR), np.float32)
    return (255 - (255 - a) * (255 - .42 * glow) / 255) * FADE         # soft glow on sparks and the hottest metal only


def frames():
    grain = np.random.default_rng(9); still = plate("still")
    for f in range(N):
        if f < CUT:
            k = f if f < 87 else f - 2 * HALF; img = plate(f"{k:03d}"); line, op = ONE, 1.0
        else:
            q = (f - CUT) / (N - CUT); q = q * q * (3 - 2 * q)          # light only: it leaves the edges and settles on the bell
            r = np.hypot((xx - 540) / 620, (yy - 930) / 620); img = still * (1.04 - .16 * q - .22 * q * np.clip(r - .25, 0, 1)[..., None])
            line, op = TWO, np.clip((f - LINE2 + 1) / 5, 0, 1)
        img = img * (1 - line * op) + IVORY * line * op
        img = img + grain.normal(0, .9, (H, W, 1)).astype(np.float32) * (img.max(2, keepdims=True) > 1.5)   # stops banding, black stays black
        yield np.clip(img + .5, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    wav = OUT.with_suffix(".wav"); sound(wav)
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(m.split('"input_i" : "')[1].split('"')[0]); gain = -14 - lufs
    print(f"raw {lufs} LUFS, gain {gain:.2f} dB")
    if len(sys.argv) > 3:
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
                          "-af", f"volume={gain}dB,alimiter=limit=0.80:level=false:attack=1:release=60", "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-maxrate", "40M", "-bufsize", "40M",
                          "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                          "-c:a", "aac", "-b:a", "320k", "-ar", str(SR), "-movflags", "+faststart", "-t", str(N / FPS), str(OUT)], stdin=subprocess.PIPE)
    for a in frames():
        p.stdin.write(a.tobytes())
    p.stdin.close(); sys.exit(p.wait())

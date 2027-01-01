#!/usr/bin/env python3
"""ANECHOIC toll: frames from blender/toll.py -> the finished 6.2 s vertical video, picture and sound. Free, all code.

    python3 art/anechoic-flip/make_toll.py FRAMES_DIR OUT.mp4

0.0, 1.1, 2.2 s  the bell tolls. 3.3 s, where the fourth toll should land, the sound is cut dead and the bell is still.
4.0 s            the second line, on a hard cut. It holds to 6.2 s and loops straight into the first toll.
"""
import subprocess
import sys
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FRAMES, OUT = Path(sys.argv[1]), Path(sys.argv[2])
FONT = ImageFont.truetype(str(HERE.parents[1] / "assets/fonts/CormorantGaramond-Bold.ttf"), 92)
W, H, FPS, HALF, N = 1080, 1920, 30, 33, 186
CUT, LINE2 = 3 * HALF, 120
TY, LEAD = 1254, 98
SR = 48000


# ---------- sound: real strikes (CC0, Versilian Community Sample Library), pitched down for weight. audio/README.md
def tape(name, rate):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(HERE / "audio" / f"{name}.flac"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float); x = x[int(np.argmax(np.abs(x).max(1) > .12 * np.abs(x).max())):]
    at = np.arange(0, len(x) - 1, rate); y = np.stack([np.interp(at, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    return y / np.abs(y).max()


def toll(i, sec=3.4):
    """One blow: its own bell take, tuned to the same note, with a cast hand bell and an anvil for the iron. Only the sub is made."""
    n = int(SR * sec); t = np.arange(n) / SR; out = np.zeros((n, 2))
    take, rate, hand, iron = (("bell_1", .600, .250, .36), ("bell_2", .527, .231, .29), ("bell_3", .482, .268, .44))[i]
    for name, rt, g, dec in ((take, rate, 1.0, 9), ("handbell", hand, (.42, .66, .30)[i], 1.1), ("anvil", iron, (.62, .34, .74)[i], .16), ("anvil", iron * 2.3, (.34, .22, .28)[i], .05)):
        y = tape(name, rt)[:n]; out[:len(y)] += g * y * np.exp(-t[:len(y)] / dec)[:, None]
    sub = .24 * np.sin(2 * np.pi * 96 * t + .4) * np.exp(-t / .7) + .85 * np.sin(2 * np.pi * (50 * t + 1.6 * (1 - np.exp(-t / .03)))) * np.exp(-t / .17)
    return (out + sub[:, None]) * np.minimum(1, t / .0004)[:, None]


def sound(path):
    n = int(SR * N / FPS); mix = np.zeros((n, 2)); cut = int(SR * CUT / FPS)
    for i, g in enumerate((1.0, .90, 1.04)):                           # each one lands on the ring of the last
        b = toll(i) * g; s = int(SR * i * HALF / FPS); e = min(n, s + len(b)); mix[s:e] += b[:e - s]
    ir_t = np.arange(int(SR * 1.6)) / SR; r = np.random.default_rng(3); L = n + len(ir_t) - 1; nf = 1 << (L - 1).bit_length()
    for ch in (0, 1):                                                  # a stone room around the bell, until the door shuts
        ir = r.normal(0, 1, len(ir_t)) * np.exp(-ir_t / .42); ir = np.convolve(ir, np.hanning(15) / 7, "same"); ir -= np.convolve(ir, np.ones(160) / 160, "same")
        ir[:int(SR * .012)] = 0; ir /= np.sqrt((ir ** 2).sum())
        mix[:, ch] += .16 * np.fft.irfft(np.fft.rfft(mix[:, ch], nf) * np.fft.rfft(ir, nf), nf)[:n]
    grow = np.interp(np.arange(n) / SR, [0, 1.1, 2.2, 3.3], [.86, .92, 1.0, 1.12]); mix = np.tanh(1.9 * mix * grow[:, None] / np.abs(mix).max()) * .9
    f = int(SR * .018); mix[cut - f:cut] *= np.linspace(1, 0, f)[:, None] ** 2; mix[cut:] = 0
    air = np.random.default_rng(5).normal(0, 1, (n, 2)); k = np.hanning(260); k /= k.sum()       # a dark, empty room: about -47 dBFS, so a phone doesn't read as muted
    air = np.stack([np.convolve(air[:, c], k, "same") for c in (0, 1)], 1); air -= np.stack([np.convolve(air[:, c], np.ones(2400) / 2400, "same") for c in (0, 1)], 1)
    mix[cut:] += .0060 * (air / air.std())[cut:] * np.clip(np.arange(n - cut) / (.03 * SR), 0, 1)[:, None]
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
v = np.clip((1276 - np.arange(H)) / 84, 0, 1); CLEAR = (v * v * (3 - 2 * v))[:, None, None].astype(np.float32)   # sparks die before they reach the words
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def plate(name):
    im = Image.open(FRAMES / f"{name}.png").convert("RGB"); a = np.asarray(im, np.float32)
    small = im.point(lambda v: max(0, v - 200) * 4).resize((W // 2, H // 2), Image.BILINEAR)
    glow = np.asarray(small.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR), np.float32)
    return (255 - (255 - a) * (255 - .42 * glow) / 255) * FADE         # soft glow on sparks and the hottest metal only


def frames():
    grain = np.random.default_rng(9); big = np.asarray(Image.open(FRAMES / "still.png").convert("RGB"), np.float32); base = W / big.shape[1]
    for f in range(N):
        if f < CUT:
            img = plate(f"{f:03d}") * CLEAR; line, op = ONE, 1.0
        else:
            q = (f - CUT) / (N - CUT); z = base * (1 + .075 * q)        # a slow push on the larger plate: still, but never frozen
            m = np.float32([[z, 0, W / 2 - z * big.shape[1] / 2], [0, z, 1190 - z * 1190 / base]])
            still = cv2.warpAffine(big, m, (W, H), flags=cv2.INTER_AREA if z < .9 else cv2.INTER_CUBIC) * FADE
            r = np.hypot((xx - 540) / 620, (yy - 900) / 620); e = q * q * (3 - 2 * q)
            img = still * (1.05 - .10 * e - .30 * e * np.clip(r - .25, 0, 1)[..., None])   # the light closes in on the bell
            line, op = TWO, float(f >= LINE2)
        img = img * (1 - line * op) + IVORY * line * op
        img = img + grain.normal(0, 1.7, (H, W, 1)).astype(np.float32) * (img.max(2, keepdims=True) > 1.5)   # stops banding, black stays black
        yield np.clip(img + .5, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    wav = OUT.with_suffix(".wav"); sound(wav)
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(m.split('"input_i" : "')[1].split('"')[0]); gain = -14 - lufs
    print(f"raw {lufs} LUFS, gain {gain:.2f} dB")
    if len(sys.argv) > 3:
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
                          "-af", f"volume={gain}dB,alimiter=limit=0.80:level=false:attack=1:release=60", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-maxrate", "40M", "-bufsize", "40M",
                          "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                          "-c:a", "aac", "-b:a", "320k", "-ar", str(SR), "-movflags", "+faststart", "-t", str(N / FPS), str(OUT)], stdin=subprocess.PIPE)
    for a in frames():
        p.stdin.write(a.tobytes())
    p.stdin.close(); sys.exit(p.wait())

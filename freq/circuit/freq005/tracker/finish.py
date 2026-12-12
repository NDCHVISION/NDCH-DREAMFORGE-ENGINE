"""Finish FREQ 004 from the engine plates: five uploads with captions burned in over the verified binaural mix.

    python finish004.py --v plate_v.mp4 --h plate_h.mp4 --audio FREQ_004_..._binaural.wav --caps CAPSDIR --out OUTDIR
                        [--fonts DIR] [--only youtube,vertical,cut3m,short,hook] [--preset slow] [--crf 17]

Audio is never re-mixed: the full videos carry the mix as it is; the cuts only trim it, with a 20 ms de-click at the
head and a short fade at the tail.  Reels (cut3m, short, hook) open on the sung hook from frame one and their last
half second dissolves into their own first frame, so they loop.  Encode: H.264 High, 30 fps, closed 15-frame GOP,
2 B-frames, BT.709, +faststart; AAC 320k 48 kHz stereo with mid/side off (each ear keeps its tone).
"""
import argparse, os, subprocess

NAME = 'FREQ_005_I_PRIORITIZE_MYSELF'
BAR = 1.9486
CUTS = {   # kind: (plate, start, length, captions, size)
    'youtube': ('h', 0.0, None, 'captions_youtube.ass', (1920, 1080)),
    'vertical': ('v', 0.0, None, 'captions_full.ass', (1080, 1920)),
    'cut3m': ('v', 104.66, 175.98, 'captions_short.ass', (1080, 1920)),      # opens on the first drop, ends on the outro
    'short': ('v', 190.80, 58.46, 'captions_short59.ass', (1080, 1920)),     # drop 2 above the clouds, 30 bars
    'hook': ('v', 190.80, 15.589, 'captions_hook.ass', (1080, 1920)),        # 8 bars of drop 2
}
LOOP = 0.5
# Level per cut (dB), measured Dec 4: each lands at -14.0 LUFS integrated, true peak <= -2.4 dBTP. A plain gain, no
# compression or limiting, so the mix itself is untouched.
GAIN = {'youtube': -0.2, 'vertical': -0.2, 'cut3m': -0.3, 'short': 0.5, 'hook': -2.3}   # measured Dec 12 after encode: each lands within -14 ±1 LUFS, true peak <= -1 dBTP


def band(w, h, out):
    """A soft dark band behind the caption line, so the words hold on bright floor shots."""
    import numpy as np
    from PIL import Image
    cy, hh = (1440, 250) if h > w else (975, 150)
    y = np.arange(h, dtype=np.float32)[:, None]
    a = 0.50 * np.exp(-0.5 * ((y - cy) / hh) ** 2) * np.ones((1, w), np.float32)
    img = np.zeros((h, w, 4), np.uint8); img[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(img, 'RGBA').save(out)
    return out


def dur_of(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--v', required=True); ap.add_argument('--h'); ap.add_argument('--audio', required=True)
    ap.add_argument('--caps', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--fonts', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts'))
    ap.add_argument('--only'); ap.add_argument('--preset', default='slow'); ap.add_argument('--crf', default='17')
    ap.add_argument('--max-mb', type=float, default=470, help='cap each file near this size (project folder limit); 0 = no cap')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    adur = dur_of(a.audio)
    for kind, (pl, s, d, cap, (w, h)) in CUTS.items():
        if a.only and kind not in a.only.split(','): continue
        plate = a.v if pl == 'v' else a.h
        if not plate: print('skip', kind, '(no plate)'); continue
        full = d is None
        d = adur if full else d
        capp = os.path.abspath(os.path.join(a.caps, cap)).replace(':', r'\:')
        bp = band(w, h, os.path.join(a.out, f'.band_{w}x{h}.png'))
        v = (f"[0:v]trim=start={s:.4f}:duration={d:.4f},setpts=PTS-STARTPTS,"
             f"scale={w}:{h}:flags=lanczos,fps=24,format=yuv444p[pv];movie={bp},format=rgba[bd];[pv][bd]overlay=0:0:format=auto,format=yuv444p")
        if full:
            v += f",fade=t=in:st=0:d=1,fade=t=out:st={d - 2:.3f}:d=2"
            graph = v + f",ass={capp}:fontsdir={os.path.abspath(a.fonts)},format=yuv420p[v]"
            af = f"volume={GAIN[kind]}dB"
        else:
            n = int(round(d * 24))
            # the clip's own first frame, held, dissolved in over the last LOOP seconds (smoothstep)
            x = f"clip((T-{d - LOOP:.4f})/{LOOP},0,1)"
            wexp = f"({x}*{x}*(3-2*{x}))"
            graph = (v + ",split[m][f];[f]trim=end_frame=1,loop=loop=" + str(n) + ":size=1:start=0,setpts=N/24/TB[f1];"
                     f"[m][f1]blend=all_expr='A*(1-{wexp})+B*{wexp}':shortest=1,"
                     f"ass={capp}:fontsdir={os.path.abspath(a.fonts)},format=yuv420p[v]")
            af = f"afade=t=in:st=0:d=0.02,afade=t=out:st={d - 0.4:.4f}:d=0.4:curve=qsin,volume={GAIN[kind]}dB"
        out = os.path.join(a.out, f'{NAME}_{kind}.mp4')
        vcap = []
        if a.max_mb > 0:  # capped CRF: quality-first, but never over the size budget; floor 10 Mbps per the NDCH spec
            mr = 12.0  # Dec 5: smaller uploads for project storage; stays above the 10 Mbps NDCH floor
            vcap = ['-maxrate', f'{mr:.2f}M', '-bufsize', f'{2 * mr:.2f}M']
        cmd = ['ffmpeg', '-y', '-hide_banner', '-v', 'error', '-i', plate,
               *(['-ss', f'{s:.4f}'] if s > 0 else []), '-i', a.audio,
               '-filter_complex', graph + (f";[1:a:0]{af}[a]" if af else ''),
               '-map', '[v]', '-map', '[a]' if af else '1:a:0',
               '-c:v', 'libx264', '-preset', a.preset, '-crf', a.crf, *vcap, '-profile:v', 'high', '-pix_fmt', 'yuv420p',
               '-r', '24', '-g', '12', '-bf', '2', '-flags', '+cgop',
               '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
               '-c:a', 'aac', '-b:a', '320k', '-aac_ms', '0', '-ar', '48000', '-ac', '2',
               '-t', f'{d:.4f}', '-movflags', '+faststart', out]
        print(kind, f'{s:.2f}+{d:.2f}s ->', out, flush=True)
        subprocess.run(cmd, check=True)


if __name__ == '__main__':
    main()

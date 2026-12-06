"""Reel cuts (cut3m, short, hook) from plate_v: same framing, captions, gains and loop dissolve as finish.py, but with
fast input seeking and an alpha-faded held first frame instead of a whole-clip blend."""
import os, subprocess, sys
sys.path.insert(0, '.')
from finish import CUTS, GAIN, LOOP, NAME, band
CAPS = '/home/claude/ndch-dreamforge-engine/freq/tracks/003_I_TRUST_MY_JUDGMENT_AND_MY_INSTINCTS'; FONTS = '/home/claude/ndch-dreamforge-engine/assets/fonts'
for kind in sys.argv[1:]:
    pl, s, d, cap, (w, h) = CUTS[kind]
    capp = os.path.join(CAPS, cap); bp = band(w, h, f'cuts/.band_{w}x{h}.png'); first = f'cuts/.first_{kind}.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{s:.4f}', '-i', 'plate_v.mp4', '-frames:v', '1', first], check=True)
    g = (f"[0:v]scale={w}:{h},format=yuv444p[pv];[1:v]format=rgba[bd];[pv][bd]overlay=0:0[b];"
         f"[2:v]format=rgba,fade=t=in:st={d - LOOP:.4f}:d={LOOP}:alpha=1[f];[b][f]overlay=0:0:shortest=1,"
         f"ass={capp}:fontsdir={FONTS},format=yuv420p[v];"
         f"[3:a:0]afade=t=in:st=0:d=0.02,afade=t=out:st={d - 0.4:.4f}:d=0.4:curve=qsin,volume={GAIN[kind]}dB[a]")
    out = f'cuts/{NAME}_{kind}.mp4'
    cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', f'{s:.4f}', '-t', f'{d:.4f}', '-i', 'plate_v.mp4', '-i', bp, '-loop', '1', '-framerate', '24', '-t', f'{d:.4f}', '-i', first,
           '-ss', f'{s:.4f}', '-t', f'{d:.4f}', '-i', 'master.wav', '-filter_complex', g, '-map', '[v]', '-map', '[a]',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '12M', '-bufsize', '24M', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
           '-r', '24', '-g', '12', '-bf', '2', '-flags', '+cgop', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
           '-c:a', 'aac', '-b:a', '320k', '-aac_ms', '0', '-ar', '48000', '-ac', '2', '-t', f'{d:.4f}', '-movflags', '+faststart', out]
    print(kind, s, d, out, flush=True); subprocess.run(cmd, check=True)

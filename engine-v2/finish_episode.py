"""Finish a rendered episode: burn captions, mux the master, loudness to NDCH spec, encode, verify.

    python finish_episode.py PICTURE.mp4 MASTER.flac CAPTIONS.ass OUT.mp4 [--audio-from S] [--fonts DIR] [--overlay PNG]

Spec (NDCH): H.264 High 1080x1920, CRF 16 (<= 18), yuv420p bt709, faststart; AAC 320k 48 kHz;
integrated loudness -14 LUFS (+-1), true peak <= -1 dBTP (two-pass loudnorm, then measured again).
"""
import argparse, json, re, subprocess, sys


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-2000:])
    return r.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('picture'); ap.add_argument('master'); ap.add_argument('captions'); ap.add_argument('out')
    ap.add_argument('--audio-from', type=float, default=0.0); ap.add_argument('--fonts', default='/home/user/dfe/assets/fonts')
    ap.add_argument('--overlay')
    a = ap.parse_args()
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.picture],
                               capture_output=True, text=True).stdout)
    src = ['-ss', f'{a.audio_from:.3f}', '-t', f'{dur:.3f}', '-i', a.master]
    err = run(['ffmpeg', '-hide_banner', *src, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'])
    m = json.loads(err[err.rindex('{'):err.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    v = f"ass={a.captions}:fontsdir={a.fonts},format=yuv420p"
    inputs = ['-i', a.picture] + (['-i', a.overlay] if a.overlay else []) + src
    fc = (f"[0][1]overlay=0:0,{v}[v]" if a.overlay else f"[0]{v}[v]") + f";[{2 if a.overlay else 1}:a]{ln}[a]"
    run(['ffmpeg', '-hide_banner', '-y', *inputs, '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
         '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
         '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', '-shortest', a.out])
    err = run(['ffmpeg', '-hide_banner', '-i', a.out, '-af', 'ebur128=peak=true', '-f', 'null', '-'])
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', err)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', err)[-1])
    ok = abs(I + 14) <= 1 and tp <= -1.0
    print(f'{a.out}: {I:.1f} LUFS, true peak {tp:.1f} dBTP', 'ok' if ok else 'OUT OF SPEC')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()

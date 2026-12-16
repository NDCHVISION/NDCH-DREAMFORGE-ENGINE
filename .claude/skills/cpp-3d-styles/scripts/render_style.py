#!/usr/bin/env python3
"""Render one cpp-3d-styles study natively at reel size, encoded to the NDCH standard.

    python3 .claude/skills/cpp-3d-styles/scripts/render_style.py 7 renders/cpp-3d/ndch_forge_two_blows_vertical.mp4
    python3 .claude/skills/cpp-3d-styles/scripts/render_style.py 569 out.mp4 --size 1920x1080
    python3 .claude/skills/cpp-3d-styles/scripts/render_style.py 7 out.mp4 --snap 39,90   # stills only
    python3 .claude/skills/cpp-3d-styles/scripts/render_style.py 7 out.mp4 --study reels/031/inserts/study-7

The C++ renderer takes any width and height, so vertical 1080x1920 is drawn natively, not cropped. The
vertical field of view is kept, so a portrait frame is tighter than the 16:9 original: check the snaps and
pull the camera back in the study's C++ if the subject is cut (see NDCH_RULES.md).

Output: a silent H.264 MP4 (24 fps, CRF 16, yuv420p, bt709, faststart) and <name>.sheet.jpg, six frames
with the Reels/TikTok safe area drawn. Uses every core: frames are split across workers.
"""
import argparse, os, shutil, subprocess as sp, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
UP = SKILL / 'upstream' / 'skills' / 'code-to-video-cpp'
SAFE = dict(top=160, bottom=1600, left=60, right=960)  # lib/freq-qc.ts, at 1080x1920


def run(cmd, **kw):
    return sp.run(cmd, check=True, **kw)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('style', help='Style number, e.g. 7 or 569')
    p.add_argument('output', help='Output .mp4 (descriptive name, never an id)')
    p.add_argument('--size', default='1080x1920', help='WxH, default 1080x1920 (vertical)')
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--frames', type=int, default=144, help='Studies run 144 frames (6 s at 24 fps)')
    p.add_argument('--study', help='Existing study folder (edited C++). Default: a fresh extract in renders/cpp-3d/')
    p.add_argument('--snap', help='Comma-separated frame numbers: write PNG stills only')
    p.add_argument('--crf', type=int, default=16)
    p.add_argument('--workers', type=int, default=os.cpu_count() or 2)
    a = p.parse_args()

    if not UP.is_dir():
        sys.exit('Upstream missing. Ask the user, then run: node .claude/skills/cpp-3d-styles/scripts/fetch_upstream.mjs')
    W, H = map(int, a.size.lower().split('x'))
    if W % 2 or H % 2:
        sys.exit('Use even width and height.')
    out = Path(a.output).resolve()
    if out.suffix.lower() != '.mp4':
        sys.exit('Output must be an .mp4')
    out.parent.mkdir(parents=True, exist_ok=True)

    study = Path(a.study).resolve() if a.study else Path('renders/cpp-3d').resolve() / f'study-{a.style}'
    if not study.exists():
        run([sys.executable, str(UP / 'scripts' / 'styles.py'), 'extract', a.style, str(study)], cwd=UP)
    builds = sorted(study.glob('src/*/build.sh'))
    if not builds:
        sys.exit(f'No src/*/build.sh in {study}')
    folder = builds[0].parent
    takes = sorted(x.stem for x in folder.glob('?.json'))
    take = takes[0] if takes else 'a'
    run(['bash', 'build.sh'], cwd=folder)
    exe = folder / 'render'

    def frames(start, count):
        return [str(exe), take, str(W), str(H), str(start), str(count)]

    raw = ['ffmpeg', '-hide_banner', '-nostdin', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
           '-s', f'{W}x{H}', '-framerate', '24', '-i', 'pipe:0', '-an']

    if a.snap:
        for f in map(int, a.snap.split(',')):
            b = sp.check_output(frames(f, 1), cwd=folder)
            dest = out.with_name(f'{out.stem}.f{f:03}.png')
            run(raw + ['-frames:v', '1', str(dest)], input=b)
            print(dest)
        return

    n, k = a.frames, max(1, min(a.workers, a.frames))
    cuts = [a.start + n * i // k for i in range(k + 1)]
    with tempfile.TemporaryDirectory(dir=out.parent, prefix='.cpp3d-') as tmp:
        tmp = Path(tmp)

        def part(i):
            seg = tmp / f'part{i}.mkv'
            with sp.Popen(frames(cuts[i], cuts[i + 1] - cuts[i]), stdout=sp.PIPE, cwd=folder) as r:
                run(raw + ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv444p', str(seg)],
                    stdin=r.stdout)
            if r.returncode:
                raise RuntimeError(f'renderer exited {r.returncode} on frames {cuts[i]}-{cuts[i + 1] - 1}')
            return seg

        with ThreadPoolExecutor(k) as ex:
            segs = list(ex.map(part, range(k)))
        lst = tmp / 'list.txt'
        lst.write_text(''.join(f"file '{s}'\n" for s in segs))
        run(['ffmpeg', '-hide_banner', '-nostdin', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst),
             '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast',
             '-crf', str(a.crf), '-r', '24', '-colorspace', 'bt709', '-color_trc', 'bt709', '-color_primaries', 'bt709',
             '-movflags', '+faststart', '-an', '-metadata', f'title={out.stem}', str(out)])

    got = sp.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                           'stream=nb_read_frames', '-of', 'csv=p=0', str(out)], text=True).strip()
    if got != str(n):
        out.unlink(missing_ok=True)
        sys.exit(f'Frame count {got} != {n}: render incomplete, output removed.')

    # Contact sheet: six frames, safe area in gold.
    sx, sy = W / 1080, H / 1920
    box = (f"drawbox=x={SAFE['left'] * sx:.0f}:y={SAFE['top'] * sy:.0f}:w={(SAFE['right'] - SAFE['left']) * sx:.0f}:"
           f"h={(SAFE['bottom'] - SAFE['top']) * sy:.0f}:color=0xC9A24A@0.9:t=6") if H > W else 'null'
    step = max(1, n // 6)
    run(['ffmpeg', '-hide_banner', '-nostdin', '-loglevel', 'error', '-y', '-i', str(out), '-vf',
         f"select='not(mod(n\\,{step}))',{box},scale=-2:640,tile=6x1:padding=8", '-frames:v', '1', '-q:v', '3',
         str(out.with_suffix('.sheet.jpg'))])
    print(out)
    print(out.with_suffix('.sheet.jpg'))


if __name__ == '__main__':
    main()

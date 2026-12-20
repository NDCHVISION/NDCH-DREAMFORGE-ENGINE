#!/usr/bin/env python3
"""NDCH delivery and pace check on a finished file, built on cinetic Studio's review.py and tempo.py.

    python3 .claude/skills/cinetic/scripts/ndch_check.py FINAL.mp4 --kind reel --srt captions.srt --out renders/cinetic/<id>

It checks the exact file that will be posted, the way a phone will decode it:

  FAIL  loudness outside -14 +/- 1 LUFS, decoded true peak above -1 dBTP, wrong frame size,
        mono audio on FREQ or REALMS (binaural needs two channels), a still opening (the first
        3 seconds barely move, against the opening rule: first frame already in motion)
  WARN  mono audio on a reel, missing BT.709 colour tags, audio and picture of different
        lengths, a long still passage before the end card, fewer than two motion peaks
        (rule 35: peak, mellow, peak)
  NOTE  single-frame changes (straight cuts or flashes): confirm each one is planned in the
        reel's transition plan (TRANSITIONS.md), video under 10 Mbps (fine when encoded at CRF <= 18)

It writes report.md, rhythm.png (motion energy over time with captions and still passages marked)
and cinetic's own contact sheets to --out. Exit code 1 on any FAIL, unless --report-only.
Differences in motion say where to look, not whether a shot is good: read the flagged sheets.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPSTREAM = HERE.parent / "upstream" / "skills" / "cinetic-studio" / "scripts"

LUFS_TARGET, LUFS_TOL, TP_MAX = -14.0, 1.0, -1.0
OPEN_FROM, OPEN_TO, OPEN_MIN_AREA = 0.5, 3.0, 0.02  # skip the loop's fade-in, then the hook must move
QUIET_WARN_SECS = 1.5
PEAK_FACTOR = 1.5
BINAURAL_KINDS = {"freq", "realms"}


def run(cmd, expect):
    # review.py exits non-zero when it finds errors; that is a finding, not a crash, as long as it wrote its report.
    r = subprocess.run(cmd, capture_output=True, text=True)
    if not Path(expect).exists():
        sys.exit(f"cinetic: {Path(cmd[3]).name} failed:\n{r.stderr[-2000:]}")
    return r


def parse_srt(path):
    if not path:
        return []
    text = Path(path).read_text(encoding="utf-8-sig").replace("\r", "")
    cues = []
    for block in re.split(r"\n\s*\n", text):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", block)
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        lines = block.strip().split("\n")
        at = next(i for i, l in enumerate(lines) if "-->" in l)
        cues.append((start, end, " ".join(lines[at + 1:]).strip()))
    return cues


def smooth(values, n):
    out = []
    for i in range(len(values)):
        w = values[max(0, i - n): i + n + 1]
        out.append(sum(w) / len(w))
    return out


def peaks(times, energy, floor):
    """Count peaks above floor, each separated from the next by a dip below the median-ish floor."""
    found, best = [], None
    for t, e in zip(times, energy):
        if e >= floor:
            if best is None or e > best[1]:
                best = (t, e)
        elif best is not None and e < floor / PEAK_FACTOR:
            found.append(best)
            best = None
    if best is not None:
        found.append(best)
    return found


def rhythm_png(path, times, energy, duration, cues, quiet, cuts, peak_list, floor):
    import cv2
    import numpy as np
    W, H, L, R, T, B = 1600, 420, 60, 20, 30, 90
    img = np.full((H, W, 3), (14, 14, 16), np.uint8)
    x = lambda t: int(L + (W - L - R) * t / max(duration, 1e-6))
    top = max(max(energy, default=0), floor) * 1.1 or 1
    y = lambda e: int(T + (H - T - B) * (1 - e / top))
    for q in quiet:
        cv2.rectangle(img, (x(q["start"]), T), (x(q["end"]), H - B), (70, 40, 30), -1)
    for s, e, _ in cues:
        cv2.rectangle(img, (x(s), H - B + 8), (x(e), H - B + 22), (235, 242, 245), -1)
    cv2.line(img, (L, y(floor)), (W - R, y(floor)), (60, 90, 120), 1, cv2.LINE_AA)
    pts = np.array([[x(t), y(e)] for t, e in zip(times, energy)], np.int32)
    if len(pts) > 1:
        cv2.polylines(img, [pts], False, (74, 162, 201), 2, cv2.LINE_AA)  # NDCH gold (BGR)
    for t in cuts:
        cv2.line(img, (x(t), T), (x(t), H - B), (80, 80, 200), 1, cv2.LINE_AA)
    for t, e in peak_list:
        cv2.circle(img, (x(t), y(e)), 6, (235, 242, 245), 2, cv2.LINE_AA)
    for s in range(0, int(duration) + 1, 5):
        cv2.putText(img, f"{s}s", (x(s) - 10, H - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (160, 160, 160), 1, cv2.LINE_AA)
    cv2.putText(img, "motion (gold)  peaks (rings)  still passages (blue)  single-frame changes (red)  captions (bar)",
                (L, H - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1, cv2.LINE_AA)
    cv2.imwrite(str(path), img)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("movie", type=Path)
    p.add_argument("--kind", choices=["reel", "short", "freq", "realms", "moticlips", "recall"], default="reel")
    p.add_argument("--size", default="1080x1920", help="Expected WxH (1920x1080 for REALMS long-form).")
    p.add_argument("--srt", type=Path, help="The burned-in captions, to mark lines on the rhythm map.")
    p.add_argument("--end-card", type=float, default=3.0, help="Seconds at the end that hold the title card.")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()

    if not (UPSTREAM / "review.py").exists():
        sys.exit("cinetic: upstream missing. Ask the owner, then run: node .claude/skills/cinetic/scripts/fetch_upstream.mjs")
    movie = a.movie.resolve(strict=True)
    a.out.mkdir(parents=True, exist_ok=True)
    py = [sys.executable, "-E", "-s"]
    review_dir, pace_file = a.out / "review", a.out / "pace.json"
    for stale in (review_dir / "report.json", pace_file):
        stale.unlink(missing_ok=True)
    run(py + [str(UPSTREAM / "review.py"), str(movie), "--out", str(review_dir), "--size", a.size,
              "--web", "--max-peak", str(TP_MAX), "--auto"], review_dir / "report.json")
    run(py + [str(UPSTREAM / "tempo.py"), str(movie), "--out", str(pace_file), "--tail", "1"], pace_file)
    rep = json.loads((review_dir / "report.json").read_text())
    pace = json.loads(pace_file.read_text())[0]

    fails, warns, notes = [], [], []
    audio, errs, fps = rep.get("audio") or {}, rep.get("errors", []), rep.get("fps") or 24
    dur = float(rep.get("seconds") or pace["seconds"])

    lufs, tp, ch = audio.get("integrated_lufs"), audio.get("true_peak_dbtp"), audio.get("channels")
    if lufs is None or abs(lufs - LUFS_TARGET) > LUFS_TOL:
        fails.append(f"Loudness {lufs} LUFS, want {LUFS_TARGET:g} +/- {LUFS_TOL:g}.")
    if tp is None or tp > TP_MAX:
        fails.append(f"Decoded true peak {tp} dBTP, want {TP_MAX:g} or lower. Master to -1.5 and re-measure the encoded file.")
    if list(rep.get("dimensions") or []) != [int(v) for v in a.size.split("x")]:
        fails.append(f"Frame {rep.get('dimensions')}, want {a.size}.")
    if ch != 2:
        msg = f"Audio has {ch} channel(s)."
        if a.kind in BINAURAL_KINDS:
            fails.append(msg + " Binaural beats need separate left and right channels.")
        else:
            warns.append(msg + " Platforms expect stereo; the music bed loses its width in mono.")
    if any("color" in e for e in errs):
        warns.append("BT.709 colour tags missing. Add -colorspace bt709 -color_primaries bt709 -color_trc bt709 "
                     "-color_range tv to the final encode so phones do not guess the colours.")
    if any("differ in duration" in e for e in errs):
        warns.append("Audio and picture end at different times. Trim both to the same length so the loop is clean.")

    samples = pace.get("samples", [])
    times = [s["t"] for s in samples]
    area = [s["area"] for s in samples]
    opening = [s["area"] for s in samples if OPEN_FROM <= s["t"] <= OPEN_TO]
    if opening and sum(opening) / len(opening) < OPEN_MIN_AREA:
        fails.append(f"Still opening: {OPEN_FROM:g} to {OPEN_TO:g} s changes only {100 * sum(opening) / len(opening):.1f}% "
                     f"of the frame on average. The hook must be in motion from the first frame.")
    body_end = dur - a.end_card
    quiet = sorted(pace.get("quiet_runs", []), key=lambda q: q["start"])
    for q in quiet:
        length = q["end"] - q["start"]
        if length >= QUIET_WARN_SECS and q["start"] < body_end:
            warns.append(f"Still passage {q['start']:.1f} to {q['end']:.1f} s ({length:.1f} s, frames {q['first']}-{q['last']}, "
                         f"{100 * q['mean_area']:.1f}% change). Keep it only if it is a planned valley.")
    energy = smooth(area, 5)
    floor = (sorted(energy)[len(energy) // 2] if energy else 0) * PEAK_FACTOR
    # The loop fades in and out at the very edges; those are not the reel's own peaks.
    inner = [(t, e) for t, e in zip(times, energy) if 1.0 <= t <= dur - 1.5]
    found = peaks([t for t, _ in inner], [e for _, e in inner], floor) if inner else []
    if len(found) < 2:
        warns.append(f"Only {len(found)} motion peak(s). Rule 35 wants a rhythm: peak, mellow, peak.")
    cuts = [round(f / fps, 2) for f in (rep.get("inspect") or {}).get("isolated_spikes", [])]
    for t in cuts:
        notes.append(f"Single-frame change at {t:.2f} s (frame {round(t * fps)}). If it is a straight cut, confirm it is planned "
                     f"(TRANSITIONS.md: transitions fit the moment, no default hard cuts).")
    vb = None
    try:
        vb = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                          "stream=bit_rate", "-of", "csv=p=0", str(movie)], text=True).strip())
    except (subprocess.CalledProcessError, ValueError):
        pass
    if vb and vb < 10_000_000:
        notes.append(f"Video {vb / 1e6:.1f} Mbps. Fine if the master was encoded at CRF 18 or lower (master-final.sh uses CRF 16).")

    cues = parse_srt(a.srt)
    rhythm_png(a.out / "rhythm.png", times, energy, dur, cues, quiet, cuts, found, floor)

    verdict = "FAIL" if fails else "PASS"
    lines = [f"# cinetic check: {movie.name}", "",
             f"**{verdict}** ({a.kind}, {dur:.2f} s, {rep.get('dimensions')}, {fps:g} fps, {lufs} LUFS, {tp} dBTP, {ch} ch)", "",
             f"Motion peaks: {', '.join(f'{t:.1f} s' for t, _ in found) or 'none'}", "",
             "![rhythm](rhythm.png)", ""]
    for title, items in (("Fail", fails), ("Warn", warns), ("Note", notes)):
        if items:
            lines += [f"## {title}", ""] + [f"- {i}" for i in items] + [""]
    lines += ["Contact sheets: `review/` (overview.png and a strip per flagged frame). "
              "Read them muted before deciding; a flag is a place to look, not a verdict.", ""]
    (a.out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    sys.exit(1 if fails and not a.report_only else 0)


if __name__ == "__main__":
    main()

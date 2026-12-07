"""Write a REALMS track's mv/timing.json from its measured mv/songmap.json, instead of re-aligning with PocketSphinx.

    python3 remotion/scripts/realms_timing_from_songmap.py realms/tracks/002B_SOVEREIGN [--caption-until SECONDS]

songmap.py (scripts/songmap/) force-aligns every lyric word with WhisperX + wav2vec2, which is far closer than
realms_align.py's PocketSphinx pass. This writes the same timing.json shape realms_align.py does (sections, lines,
words as {"w", "start", "end"}), so realms-prep, the RealmsMV template and realms:qc read it unchanged.

- Sections and their order come from lyrics.txt, parsed with the same rules as realms_align.parse_sheet.
- Every songmap line is matched to its sheet line by order; the texts must agree, or nothing is written.
- Lines never overlap: a line's last word ends no later than the next line's first word starts, so a cut that opens
  on a line (realms:qc "opens on the hook") never sees the line before it.
- Lines the song map had to interpolate (not found in the vocal) are kept and marked "interpolated": true, so they
  can be checked by ear before captions ship (scripts/songmap/README.md).
- --caption-until SECONDS drops every line that starts at or after SECONDS. Use it when a take is cut off and the
  sheet's last lines were never sung (002B: captions end on "I am free to choose my way").

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

# The same rules as realms_align.py (kept in step by hand; that file imports PocketSphinx at load time).
INSTRUMENTAL = re.compile(r"intro|instrumental|break|interlude|solo|outro|end", re.I)
SECTION = re.compile(r"^(intro|verse|pre|post|chorus|final|bridge|build|hook|refrain|outro|break|instrumental|interlude|solo|drop|end)\b", re.I)


def parse_sheet(text: str):
    sections = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        tag = re.match(r"^\[(.+?)\]$", line)
        if tag and sections and not SECTION.match(tag.group(1).strip()):
            sec = sections[-1]
            sec["note"] = f"{sec['note']}; {tag.group(1).strip()}" if sec["note"] else tag.group(1).strip()
            continue
        if tag:
            name = tag.group(1)
            label = name.split(":")[0].strip()
            if label.lower() == "end":
                continue
            sections.append({"name": label, "note": name.split(":", 1)[1].strip() if ":" in name else "", "lines": []})
            continue
        if not sections:
            sections.append({"name": "Verse", "note": "", "lines": []})
        sections[-1]["lines"].append(line)
    return sections


def squash(s: str) -> str:
    return re.sub(r"[^a-z]", "", s.lower())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("track_dir")
    ap.add_argument("--caption-until", type=float, default=None, help="drop lines starting at or after this many seconds")
    a = ap.parse_args()

    track = Path(a.track_dir)
    sheet = parse_sheet((track / "lyrics.txt").read_text())
    smap = json.loads((track / "mv" / "songmap.json").read_text())
    duration = float(smap["duration"])

    flat = [(si, text) for si, sec in enumerate(sheet) for text in sec["lines"]]
    if len(flat) != len(smap["lines"]):
        raise SystemExit(f"lyrics.txt has {len(flat)} sung lines, songmap.json has {len(smap['lines'])}: re-run songmap.py")
    for (si, text), m in zip(flat, smap["lines"]):
        if squash(text) != squash(m["text"]):
            raise SystemExit(f"line mismatch: sheet {text!r} vs songmap {m['text']!r}")

    lines = []
    for (si, text), m in zip(flat, smap["lines"]):
        if a.caption_until is not None and m["start"] >= a.caption_until:
            continue
        words = [{"w": w["text"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in m["words"]]
        line = {"section": si, "text": text, "words": words}
        if m.get("source") == "interpolated":
            line["interpolated"] = True
        lines.append(line)

    # Monotonic words; no line runs into the next.
    for i, line in enumerate(lines):
        nxt = lines[i + 1]["words"][0]["start"] if i + 1 < len(lines) else duration
        prev = 0.0
        for w in line["words"]:
            w["start"] = max(w["start"], prev)
            w["end"] = max(w["end"], w["start"] + 0.08)
            prev = w["start"]
        last = line["words"][-1]
        last["end"] = round(max(last["start"] + 0.08, min(last["end"], nxt)), 3)
        line["start"] = line["words"][0]["start"]
        line["end"] = last["end"]

    sec_out = []
    for si, sec in enumerate(sheet):
        own = [l for l in lines if l["section"] == si]
        sec_out.append({
            "name": sec["name"],
            "note": sec["note"],
            "instrumental": not own and bool(INSTRUMENTAL.search(sec["name"])),
            "start": own[0]["start"] if own else None,
            "end": own[-1]["end"] if own else None,
        })
    for si, sec in enumerate(sec_out):
        if sec["start"] is None:
            prev_end = next((s["end"] for s in reversed(sec_out[:si]) if s["end"] is not None), 0.0)
            # Sections the take never reached (cut off) collapse onto the song's end instead of running past it.
            sec["start"] = 0.0 if si == 0 else round(min(prev_end + 0.4, duration), 2)
            nxt = next((s["start"] for s in sec_out[si + 1:] if s["start"] is not None), duration)
            sec["end"] = round(min(max(nxt, sec["start"]), duration), 2)

    song = Path(smap["master"]).name
    out = {"song": song, "duration": round(duration, 3), "aligner": "songmap (WhisperX + wav2vec2, scripts/songmap)",
           "overrides": {}, "sections": sec_out, "lines": lines}
    if a.caption_until is not None:
        out["captionUntil"] = a.caption_until
    (track / "mv" / "timing.json").write_text(json.dumps(out, indent=1))
    n_interp = sum(1 for l in lines if l.get("interpolated"))
    print(f"{track / 'mv' / 'timing.json'}: {len(lines)} lines, {n_interp} interpolated (check those by ear)")
    for s in sec_out:
        print(f"  {s['start']:7.2f}–{s['end']:7.2f}  {s['name']}{'  (instrumental)' if s['instrumental'] else ''}")


if __name__ == "__main__":
    main()

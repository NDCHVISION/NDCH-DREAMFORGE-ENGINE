"""Time a REALMS song's lyrics to its audio, offline and free.

    python remotion/scripts/realms_align.py realms/tracks/004_GENESIS

Reads `lyrics.txt` (Suno sheet with [Section] tags) and the song in `songs/`, and writes `mv/timing.json`:
sections, lines and per-word times. Uses PocketSphinx forced alignment (the pip wheel ships its own English
model, so nothing else is downloaded). Sung vocals over a band are hard for any aligner, so:

1. The whole song is aligned once.
2. Any section listed in `mv/sections.json` ({"Verse 2": 90.7, ...}, seconds) is re-aligned inside its own window,
   from that start to the next section's start. Use this to fix a section the preview shows drifting.
3. Words the dictionary lacks get times interpolated from their neighbours.

Needs: pip install pocketsphinx, and ffmpeg on PATH.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

from pocketsphinx import Decoder

SR = 16000
SKIP = {"<sil>", "<s>", "</s>", "(NULL)", "[NOISE]"}
INSTRUMENTAL = re.compile(r"intro|instrumental|break|interlude|solo|outro|end", re.I)


def norm(word: str) -> str:
    return re.sub(r"[^a-z]", "", word.lower().replace("'", ""))


def parse_sheet(text: str):
    """Sections with their sung lines. Parenthesised echoes stay as their own line."""
    sections = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        tag = re.match(r"^\[(.+?)\]$", line)
        if tag:
            name = tag.group(1)
            label = name.split(":")[0].strip()
            if label.lower() == "end":
                continue
            # "Verse 1 continued" belongs with Verse 1 for scenes but keeps its own entry for timing.
            sections.append({"name": label, "note": name.split(":", 1)[1].strip() if ":" in name else "", "lines": []})
            continue
        if not sections:
            sections.append({"name": "Verse", "note": "", "lines": []})
        sections[-1]["lines"].append(line)
    return sections


def decode_wav(song: Path) -> bytes:
    tmp = Path(tempfile.mkdtemp()) / "a.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(song), "-ac", "1", "-ar", str(SR), str(tmp)], check=True)
    with wave.open(str(tmp), "rb") as w:
        return w.readframes(w.getnframes())


def align(pcm: bytes, t0: float, t1: float, tokens: list[str], dec_words: set[str]):
    """Align tokens within [t0, t1). Returns a time pair per token (None when unaligned)."""
    known = [t for t in tokens if t in dec_words]
    d = Decoder(samprate=SR, bestpath=False)
    d.set_align_text(" ".join(known))
    a, b = int(t0 * SR) * 2, int(t1 * SR) * 2
    d.start_utt()
    d.process_raw(pcm[a:b], full_utt=True)
    d.end_utt()
    segs = [(re.sub(r"\(\d+\)$", "", s.word), t0 + s.start_frame / 100, t0 + (s.end_frame + 1) / 100) for s in d.seg()]
    segs = [s for s in segs if s[0] not in SKIP]
    out: list = [None] * len(tokens)
    j = 0
    for i, tok in enumerate(tokens):
        if tok not in dec_words:
            continue
        while j < len(segs) and segs[j][0] != tok:
            j += 1
        if j < len(segs):
            out[i] = (round(segs[j][1], 2), round(segs[j][2], 2))
            j += 1
    return out


def fill_gaps(times: list, t_lo: float, t_hi: float):
    """Interpolate missing word times between known neighbours."""
    n = len(times)
    i = 0
    while i < n:
        if times[i] is not None:
            i += 1
            continue
        k = i
        while k < n and times[k] is None:
            k += 1
        left = times[i - 1][1] if i > 0 else t_lo
        right = times[k][0] if k < n else t_hi
        step = max(0.12, (right - left) / (k - i + 1))
        for m in range(i, k):
            s = left + step * (m - i + 0.5)
            times[m] = (round(s, 2), round(min(s + step * 0.9, right), 2))
        i = k
    return times


def main(track_dir: str) -> None:
    track = Path(track_dir)
    song = sorted((track / "songs").glob("*"))[0]
    sections = parse_sheet((track / "lyrics.txt").read_text())
    overrides_path = track / "mv" / "sections.json"
    overrides = json.loads(overrides_path.read_text()) if overrides_path.exists() else {}
    pcm = decode_wav(song)
    duration = len(pcm) / 2 / SR
    dec_words = set()
    probe = Decoder(samprate=SR)

    # Flat token list with back-references to (section, line, word).
    flat = []
    for si, sec in enumerate(sections):
        sec["words"] = []
        for li, line in enumerate(sec["lines"]):
            for wi, raw in enumerate(line.split()):
                tok = norm(raw)
                if not tok:
                    continue
                if probe.lookup_word(tok) is not None:
                    dec_words.add(tok)
                flat.append((si, li, wi, raw, tok))

    times = align(pcm, 0, duration, [f[4] for f in flat], dec_words)

    # Re-align sections given a start in sections.json, each inside its own window.
    names = [f"{s['name']}" for s in sections]
    for key, start in overrides.items():
        if key not in names:
            print(f"sections.json: no section named {key!r}", file=sys.stderr)
            continue
        si = names.index(key)
        idx = [i for i, f in enumerate(flat) if f[0] == si]
        if not idx:
            continue
        nxt = next((overrides[n] for n in names[si + 1 :] if n in overrides), None)
        if nxt is None:
            later = [times[i] for i, f in enumerate(flat) if f[0] > si and times[i] is not None]
            nxt = later[0][0] - 0.1 if later else duration
        sub = align(pcm, float(start), float(nxt), [flat[i][4] for i in idx], dec_words)
        for i, t in zip(idx, sub):
            times[i] = t

    times = fill_gaps(times, 0.0, duration)

    lines_out = []
    for (si, li, wi, raw, tok), t in zip(flat, times):
        if wi == 0 or not lines_out or lines_out[-1]["_key"] != (si, li):
            lines_out.append({"_key": (si, li), "section": si, "text": sections[si]["lines"][li], "words": []})
        lines_out[-1]["words"].append({"w": raw, "start": t[0], "end": t[1]})
    for line in lines_out:
        # Keep words monotonic so captions never jump back.
        prev = 0.0
        for w in line["words"]:
            w["start"] = max(w["start"], prev)
            w["end"] = max(w["end"], w["start"] + 0.08)
            prev = w["start"]
        line["start"] = line["words"][0]["start"]
        line["end"] = line["words"][-1]["end"]
        del line["_key"]

    sec_out = []
    for si, sec in enumerate(sections):
        own = [l for l in lines_out if l["section"] == si]
        sec_out.append(
            {
                "name": sec["name"],
                "note": sec["note"],
                "instrumental": not own and bool(INSTRUMENTAL.search(sec["name"])),
                "start": own[0]["start"] if own else None,
                "end": own[-1]["end"] if own else None,
            }
        )
    # Instrumental sections start after the previous section's last word.
    for si, sec in enumerate(sec_out):
        if sec["start"] is None:
            prev_end = next((s["end"] for s in reversed(sec_out[:si]) if s["end"] is not None), 0.0)
            sec["start"] = 0.0 if si == 0 else round(prev_end + 0.4, 2)
            nxt = next((s["start"] for s in sec_out[si + 1 :] if s["start"] is not None), duration)
            sec["end"] = round(nxt, 2)

    out = {"song": song.name, "duration": round(duration, 3), "aligner": "pocketsphinx", "overrides": overrides,
           "sections": sec_out, "lines": lines_out}
    (track / "mv").mkdir(exist_ok=True)
    (track / "mv" / "timing.json").write_text(json.dumps(out, indent=1))
    for s in sec_out:
        print(f"{s['start']:7.2f}  {s['name']}")
    print(f"{len(lines_out)} lines -> {track / 'mv' / 'timing.json'}")


if __name__ == "__main__":
    main(sys.argv[1])

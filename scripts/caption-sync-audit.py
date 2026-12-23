#!/usr/bin/env python3
# Usage: python3 scripts/caption-sync-audit.py NAME [NAME...] with NDCH_<NAME>_FINAL.mp4 and <NAME>.srt in the
# working folder. Needs ffmpeg and `pip install faster-whisper` (downloads the base.en model once).
"""Caption-to-voice timing audit for finished reels.

Transcribes the final file's audio with word timestamps (faster-whisper),
aligns the caption words to the spoken words, and reports, per caption cue,
how far the cue start sits from the moment its first word is spoken.
lag > 0 means the caption comes late, lag < 0 means early.
"""
import difflib, json, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

LIMIT = 0.3


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def parse_srt(path):
    cues = []
    for block in re.split(r"\n\s*\n", open(path, encoding="utf-8-sig").read().strip()):
        lines = block.strip().splitlines()
        tl = next((i for i, l in enumerate(lines) if "-->" in l), None)
        if tl is None:
            continue
        a, b = [x.strip() for x in lines[tl].split("-->")]
        t = lambda s: int(s[0:2]) * 3600 + int(s[3:5]) * 60 + float(s[6:].replace(",", "."))
        cues.append({"start": t(a), "end": t(b), "text": " ".join(lines[tl + 1:])})
    return cues


def main(video, srt, model):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.float32)
    segs, _ = model.transcribe(audio, word_timestamps=True, beam_size=5, language="en", vad_filter=False)
    spoken = [(norm(w.word), w.start, w.end) for s in segs for w in s.words if norm(w.word)]
    cues = parse_srt(srt)
    cap = []  # (token, cue index, position in cue)
    for ci, c in enumerate(cues):
        for pi, w in enumerate(c["text"].split()):
            if norm(w):
                cap.append((norm(w), ci, pi))
    sm = difflib.SequenceMatcher(a=[x[0] for x in cap], b=[x[0] for x in spoken], autojunk=False)
    match = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            match[blk.a + k] = blk.b + k
    rows = []
    for ci, c in enumerate(cues):
        idx = [i for i, x in enumerate(cap) if x[1] == ci]
        hit = next((i for i in idx[:2] if i in match), None)  # first or second word must be matched
        if hit is None:
            rows.append({"cue": ci + 1, "start": c["start"], "text": c["text"], "lag": None})
            continue
        sp = spoken[match[hit]]
        lag = c["start"] - sp[1] if cap[hit][2] == 0 else None
        if lag is None:  # second word matched: compare against that word
            lag = c["start"] - sp[1]
            # the cue should already be up before its second word; only late is meaningful here
            if lag < 0:
                lag = 0.0
        rows.append({"cue": ci + 1, "start": round(c["start"], 2), "spoken": round(sp[1], 2), "lag": round(lag, 2), "text": c["text"]})
    return rows


if __name__ == "__main__":
    m = WhisperModel("base.en", device="cpu", compute_type="int8", download_root=".whisper-models")
    out = {}
    for name in sys.argv[1:]:
        rows = main(f"NDCH_{name}_FINAL.mp4", f"{name}.srt", m)
        out[name] = rows
        checked = [r for r in rows if r["lag"] is not None]
        late = [r for r in checked if r["lag"] > LIMIT]
        early = [r for r in checked if r["lag"] < -LIMIT]
        worst = max((abs(r["lag"]) for r in checked), default=0)
        print(f"{name}: {len(checked)}/{len(rows)} cues matched, late>{LIMIT}s: {len(late)}, early: {len(early)}, worst {worst:.2f}s")
        for r in late + early:
            print(f"   cue {r['cue']:>2} on {r['start']:6.2f}  spoken {r['spoken']:6.2f}  lag {r['lag']:+.2f}  {r['text'][:50]}")
    json.dump(out, open("audit.json", "w"), indent=1)

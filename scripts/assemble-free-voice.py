"""Assemble a free-lane narration (free-gen `tts-chatterbox`, one file per sentence) into one voiceover
plus word timings the engine reads in place of ElevenLabs (seed `voice.file` / `voice.timings`).

  python3 scripts/assemble-free-voice.py <seed.json> <takes_dir> <out_dir> [--take N] [--pick name=take ...]

Sentence files are named v_<segment>_<NN>_take<T>.wav (the free-gen job names). Each take is trimmed to
its spoken words (faster-whisper word timestamps), joined with a short pause inside a section and a longer
one between sections, and the script's own words (punctuation kept, as ElevenLabs gives them) are laid on
the recognised words, so captions and anchoring work unchanged. Needs: pip install faster-whisper.
Origin: 037 MAYBE (Dec 2026), when the ElevenLabs quota ran out.
"""
import json, os, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

SR = 44100
GAP_IN, GAP_SECTION = 0.1, 0.45  # each clip already carries ~0.45 s of its own lead-in and tail
TARGET_RMS_DB = -20.0


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def load16(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def main():
    seed_path, takes_dir, out_dir = sys.argv[1:4]
    take, picks = 1, {}
    args = sys.argv[4:]
    for i, a in enumerate(args):
        if a == '--take': take = int(args[i + 1])
        if a == '--pick': n, t = args[i + 1].split('='); picks[n] = int(t)
    seed = json.load(open(seed_path))
    model = WhisperModel('base.en', device='cpu', compute_type='int8')
    pieces, words, t = [], [], 0.0
    segs = list(seed['segments'].items())
    for si, (key, seg) in enumerate(segs):
        sents = re.split(r'(?<=[.!?])\s+(?=[A-Z])', seg['text'].strip())
        for ni, sent in enumerate(sents):
            name = f'v_{key}_{ni:02d}'
            path = os.path.join(takes_dir, f'{name}_take{picks.get(name, take)}.wav')
            a = load(path)
            # The recogniser needs 16 kHz: resample properly. (Decimating 44.1 kHz by 2 and cutting to 16/44.1 of
            # the length made it hear only the first ~73% of each line, so the trim cut sentence ends:
            # 037 MAYBE lost the word 'maybe'.)
            a16 = load16(path)
            ws = [w for s in model.transcribe(a16, word_timestamps=True)[0] for w in s.words]
            if not ws: raise SystemExit(f'{path}: no speech recognised')
            start, end = max(0.0, ws[0].start - 0.1), min(len(a) / SR, ws[-1].end + 0.35)
            clip = a[int(start * SR): int(end * SR)]
            # Each take comes back at its own level (up to 8 dB apart on 037): match every sentence's
            # speech RMS to TARGET_RMS_DB so no line drops away; peaks stay under -1 dBFS.
            act = clip[np.abs(clip) > 0.01]
            rms = float(np.sqrt(np.mean(act ** 2))) if act.size else 0.0
            if rms > 0:
                g = 10 ** (TARGET_RMS_DB / 20) / rms
                g = min(g, 0.89 / max(1e-6, float(np.max(np.abs(clip)))))
                clip = clip * g
            tokens = sent.split()
            if len(ws) == len(tokens):
                spans = [(w.start - start, w.end - start) for w in ws]
            else:  # spread the script's words over the spoken span by length
                total = sum(len(x) for x in tokens); pos = ws[0].start - start; dur = ws[-1].end - ws[0].start; spans = []
                for x in tokens:
                    d = dur * len(x) / total; spans.append((pos, pos + d)); pos += d
            for tok, (s0, s1) in zip(tokens, spans):
                words.append({'word': tok, 'startSeconds': round(t + s0, 3), 'endSeconds': round(t + s1, 3)})
            # The recogniser ends a word at its vowel; a trailing sibilant ('loss') runs on. The engine trims the
            # narration at the last word's end, so each sentence's last word runs to the end of its clip.
            words[-1]['endSeconds'] = round(t + len(clip) / SR - 0.05, 3)
            pieces.append(clip); t += len(clip) / SR
            last_sentence = ni == len(sents) - 1
            if not (last_sentence and si == len(segs) - 1):
                gap = GAP_SECTION if last_sentence else GAP_IN
                pieces.append(np.zeros(int(gap * SR), np.float32)); t += gap
            print(f'{name}: {len(clip) / SR:.2f}s  "{sent}"')
    os.makedirs(out_dir, exist_ok=True)
    pcm = (np.clip(np.concatenate(pieces), -1, 1) * 32767).astype(np.int16).tobytes()
    wav = os.path.join(out_dir, 'narration.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', wav], input=pcm, check=True)
    json.dump(words, open(os.path.join(out_dir, 'words.json'), 'w'), indent=1)
    print(f'narration {t:.2f}s, {len(words)} words -> {out_dir}')


if __name__ == '__main__':
    main()

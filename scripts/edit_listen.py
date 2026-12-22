"""Ears for the free edit lane (docs/FREE_EDIT.md). Runs on the CPU, offline after the first model download.

  python3 -I scripts/edit_listen.py words <audio-or-video> [--model base.en]   spoken words with timings
  python3 -I scripts/edit_listen.py beats <audio>                              strong onsets, in seconds

Prints JSON. `words` needs: pip install faster-whisper. `beats` needs only numpy.
"""
import json, subprocess, sys
import numpy as np


def load(path, sr=16000):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True)
    if p.returncode or not p.stdout:
        sys.exit(f'no sound could be read from {path}: {p.stderr.decode()[:200]}')
    return np.frombuffer(p.stdout, np.int16).astype(np.float32) / 32768


def words(path, model):
    from faster_whisper import WhisperModel
    # The prompt asks for hesitations: Whisper leaves them out otherwise, and then they can't be cut by name.
    segs, _ = WhisperModel(model, device='cpu', compute_type='int8').transcribe(
        load(path), word_timestamps=True, condition_on_previous_text=False, initial_prompt='Um, uh, so, um, I was, uh, saying.')
    return [{'word': w.word.strip(), 'startSeconds': round(float(w.start), 3), 'endSeconds': round(float(w.end), 3)} for s in segs for w in s.words]


def beats(path):
    a, hop, n = load(path), 160, 1024
    if len(a) < n * 4: return []
    win = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(a, n)[::hop]
    prev, flux = None, []
    for i in range(0, len(frames), 2000):
        m = np.log1p(50 * np.abs(np.fft.rfft(frames[i:i + 2000] * win, axis=1)))
        if prev is not None: m = np.vstack([prev, m])
        flux.append(np.maximum(0, np.diff(m, axis=0)).sum(1)); prev = m[-1:]
    f = np.concatenate(flux)
    k = 50  # half a second either side
    local = np.convolve(f, np.ones(2 * k + 1) / (2 * k + 1), 'same')
    out = []
    for i in np.argsort(-(f - local)):
        if f[i] < local[i] * 1.5: continue
        t = i * hop / 16000 + n / 32000
        if all(abs(t - u) > 0.25 for u in out): out.append(t)
    return [round(float(t), 3) for t in sorted(out)]


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in ('words', 'beats'): sys.exit(__doc__)
    m = sys.argv[sys.argv.index('--model') + 1] if '--model' in sys.argv else 'base.en'
    print(json.dumps(words(sys.argv[2], m) if sys.argv[1] == 'words' else beats(sys.argv[2])))

"""STT-check each take against its script line; write trimmed per-line files (spoken words + 0.12 s lead, 0.35 s tail)."""
import json, os, re, sys, subprocess
import numpy as np
from faster_whisper import WhisperModel
HUB = '/home/claude/ndch-dreamforge-engine/art'
TK = '/home/claude/work/recall-rev/vo/takes'
OUT = '/home/claude/work/recall-rev/vo/final'
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
key = lambda w: re.sub(r"[^a-z0-9]", '', w.lower())
rep = {}
for s in sys.argv[1:]:
    req = json.load(open(f'{HUB}/{s}/reel/vo_request.json'))
    hk = f'/home/claude/work/recall-rev/vo/hook_s{s[-1]}.json'
    if os.path.exists(hk): req['lines'] = json.load(open(hk))['lines'] + req['lines']
    os.makedirs(f'{OUT}/{s}', exist_ok=True)
    for ln in req['lines']:
        p = f"{TK}/{s}/{ln['name']}.wav"
        if not os.path.exists(p):
            continue
        a16 = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True,check=True).stdout,np.int16).astype(np.float32)/32768
        segs, _ = m.transcribe(a16, word_timestamps=True, language='en', beam_size=5)
        words = [w for sg in segs for w in sg.words]
        heard = [key(w.word) for w in words]
        want = [key(w) for w in ln['text'].replace('-', ' ').split()]
        want = [w for w in want if w]
        hit = sum(1 for w in want if w in heard)
        ratio = hit / len(want)
        extra = len(heard) - len(want)
        import difflib
        nums = {'10':'ten','3':'three','4':'four','5':'five','2':'two','1':'one','6':'six','7':'seven','8':'eight','9':'nine','100':'onehundred'}
        jh = ''.join(nums.get(h, h) for h in heard); jw = ''.join(want)
        ratio = round(difflib.SequenceMatcher(None, jh, jw).ratio(), 3)
        ok = ratio >= 0.95
        t0 = max(0, words[0].start - 0.12) if words else 0
        t1 = (words[-1].end + 0.35) if words else 0
        dur = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
        t1 = min(t1, dur)
        subprocess.run(['ffmpeg','-y','-v','error','-i',p,'-ss',f'{t0:.3f}','-to',f'{t1:.3f}','-af','afade=t=out:st=%.3f:d=0.12,atempo=1.06,aresample=44100'%(t1-t0-0.12),'-ac','1',f"{OUT}/{s}/{ln['name']}.wav"],check=True)
        rep[f"{s}/{ln['name']}"] = dict(ok=ok, ratio=round(ratio,2), extra=extra, heard=' '.join(w.word.strip() for w in words), dur=round(t1-t0,2))
        print('OK ' if ok else 'BAD', s, ln['name'], round(ratio,2), extra, '|', rep[f"{s}/{ln['name']}"]['heard'], flush=True)
json.dump(rep, open(f'{OUT}/check_{"_".join(sys.argv[1:])}.json','w'), indent=1)

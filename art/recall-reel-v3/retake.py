"""retake.py season name [name ...]: new takes with other seeds until the recogniser hears the line right."""
import json, sys, re, difflib, subprocess, numpy as np, torch, torchaudio as ta, shutil
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
torch.set_num_threads(2)
s = sys.argv[1]; names = sys.argv[2:]
req = json.load(open(f'/home/claude/ndch-dreamforge-engine/art/{s}/reel/vo_request.json'))['lines']
try: req = json.load(open(f'hook_s{s[-1]}.json'))['lines'] + req
except Exception: pass
txt = {l['name']: l['text'] for l in req}
m = ChatterboxTTS.from_pretrained(device="cpu"); wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
key = lambda x: re.sub(r'[^a-z]', '', x.lower())
for n in names:
    best = (0, None)
    for seed in (11, 23, 41, 57):
        torch.manual_seed(seed)
        w = m.generate(txt[n], audio_prompt_path='ref_recall_narrator.wav', exaggeration=0.4, cfg_weight=0.35)
        p = f'takes/{s}/{n}_s{seed}.wav'; ta.save(p, w, m.sr)
        a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
        heard = ' '.join(x.text for x in wm.transcribe(a, language='en', beam_size=5)[0])
        r = difflib.SequenceMatcher(None, key(heard), key(txt[n])).ratio()
        print(n, seed, round(r, 3), heard, flush=True)
        if r > best[0]: best = (r, p)
        if r >= 0.99: break
    shutil.copy(best[1], f'takes/{s}/{n}.wav'); print('PICK', n, best, flush=True)

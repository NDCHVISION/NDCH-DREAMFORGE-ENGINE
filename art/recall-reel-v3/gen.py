import json, os, sys, torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS
torch.set_num_threads(2)
HUB = '/home/claude/ndch-dreamforge-engine/art'
OUT = '/home/claude/work/recall-rev/vo/takes'
REF = '/home/claude/work/recall-rev/vo/ref_recall_narrator.wav'
m = ChatterboxTTS.from_pretrained(device="cpu")
seasons = sys.argv[1:] or ['recall-s4', 'recall-s5', 'recall-s6', 'recall-s7']
for s in seasons:
    req = json.load(open(f'{HUB}/{s}/reel/vo_request.json'))
    os.makedirs(f'{OUT}/{s}', exist_ok=True)
    for ln in req['lines']:
        p = f"{OUT}/{s}/{ln['name']}.wav"
        if os.path.exists(p):
            continue
        torch.manual_seed(7)
        w = m.generate(ln['text'], audio_prompt_path=REF, exaggeration=0.35, cfg_weight=0.35)
        ta.save(p, w, m.sr)
        print(s, ln['name'], round(w.shape[-1] / m.sr, 2), flush=True)
print('DONE', flush=True)

import json, os, torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS
torch.set_num_threads(2)
m = ChatterboxTTS.from_pretrained(device="cpu")
for s in (4, 5, 6, 7):
    t = json.load(open(f'/home/claude/work/recall-rev/vo/hook_s{s}.json'))['lines'][0]['text']
    p = f'/home/claude/work/recall-rev/vo/takes/recall-s{s}/00_hook.wav'
    if os.path.exists(p): continue
    torch.manual_seed(7)
    w = m.generate(t, audio_prompt_path='/home/claude/work/recall-rev/vo/ref_recall_narrator.wav', exaggeration=0.5, cfg_weight=0.3)
    ta.save(p, w, m.sr); print(s, 'hook', round(w.shape[-1] / m.sr, 2), flush=True)
print('HOOKS DONE', flush=True)

import json,sys,torch,torchaudio as ta
from chatterbox.tts import ChatterboxTTS
k,n=int(sys.argv[1]),int(sys.argv[2]); m=ChatterboxTTS.from_pretrained(device="cpu"); m.prepare_conditionals('free-gen/ref/maybe_narrator_9s.wav',exaggeration=.42)
for l in json.load(open('vo/free.json'))['lines'][k::n]:
    for t in (1,2,3):
        torch.manual_seed(100*t+7); w=m.generate(l['text'],exaggeration=(.42,.52,.34)[t-1],cfg_weight=(.38,.32,.45)[t-1],temperature=.7); ta.save(f"out/{l['name']}_t{t}.wav",w,m.sr); print(l['name'],t,w.shape[-1]/m.sr,flush=True)

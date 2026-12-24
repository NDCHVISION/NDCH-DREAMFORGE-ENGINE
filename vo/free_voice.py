import json,sys,torch,torchaudio as ta
from chatterbox.tts import ChatterboxTTS
k,n=int(sys.argv[1]),int(sys.argv[2]); m=ChatterboxTTS.from_pretrained(device="cpu"); m.prepare_conditionals('free-gen/ref/maybe_narrator_9s.wav',exaggeration=.34)
for l in json.load(open('vo/free.json'))['lines'][k::n]:
    for t in (8,9,10,11,12):
        torch.manual_seed(100*t+7); w=m.generate(l['text'],exaggeration=(.34,.34,.38,.30,.36)[t-8],cfg_weight=(.45,.45,.45,.50,.42)[t-8],temperature=.7); ta.save(f"out/{l['name']}_t{t}.wav",w,m.sr); print(l['name'],t,w.shape[-1]/m.sr,flush=True)

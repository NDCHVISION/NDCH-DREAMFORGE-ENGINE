import json,sys,torch,torchaudio as ta
from chatterbox.tts import ChatterboxTTS
k,n=int(sys.argv[1]),int(sys.argv[2]); m=ChatterboxTTS.from_pretrained(device="cpu"); m.prepare_conditionals('free-gen/ref/maybe_narrator_9s.wav',exaggeration=.7)
for l in json.load(open('vo/free.json'))['lines'][k::n]:
    for t in (4,5,6,7):
        torch.manual_seed(100*t+7); w=m.generate(l['text'],exaggeration=(.65,.8,.95,.7)[t-4],cfg_weight=(.30,.28,.30,.22)[t-4],temperature=(.8,.85,.8,.95)[t-4]); ta.save(f"out/{l['name']}_t{t}.wav",w,m.sr); print(l['name'],t,w.shape[-1]/m.sr,flush=True)

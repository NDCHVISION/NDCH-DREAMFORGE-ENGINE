import json,sys,os,torch,torchaudio as ta,time
torch.set_num_threads(2)
from chatterbox.tts import ChatterboxTTS
m=ChatterboxTTS.from_pretrained('cpu'); m.prepare_conditionals('/home/claude/ndch-dreamforge-engine/free-gen/ref/maybe_narrator_9s.wav',exaggeration=.4)
L=json.load(open('lines.json')); only=sys.argv[2].split(',') if len(sys.argv)>2 else None
for k in range(int(sys.argv[1].split('-')[0]),int(sys.argv[1].split('-')[1])+1):
    for n,t in L:
        p=f'{n}_t{k}.wav'
        if os.path.exists(p) or (only and n not in only): continue
        torch.manual_seed(1000*k+7); t0=time.time(); w=m.generate(t,exaggeration=.4+.12*(k%2),temperature=.7,cfg_weight=.4-.08*(k%2)); ta.save(p,w,m.sr); print(p,round(w.shape[1]/m.sr,2),round(time.time()-t0,1),flush=True)

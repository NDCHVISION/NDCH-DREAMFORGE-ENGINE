import torch, torchaudio as ta, numpy as np, subprocess, librosa
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
torch.set_num_threads(2)
m=ChatterboxTTS.from_pretrained(device='cpu');wm=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=1)
T=["He jumped off and ran. Two promises. Broken.","He jumped off, and ran. Two promises... both of them broken.","Two promises. Broken."]
T=['Two promises. Broken.','Two promises, broken.']
for ti,t in enumerate(T):
  for seed in (3,11,23,41,57):
    for ex in (.45,):
        torch.manual_seed(seed);w=m.generate(t,audio_prompt_path='ref_recall_narrator.wav',exaggeration=ex,cfg_weight=.4);p=f'brk/t{ti}_s{seed}_{int(ex*100)}.wav';ta.save(p,w,m.sr)
        a=librosa.load(p,sr=16000)[0];ws=[x for s in wm.transcribe(a,language='en',word_timestamps=True)[0] for x in s.words]
        b=[x for x in ws if 'broken' in x.word.lower()]
        if not b: print(p,'NO',' '.join(x.word for x in ws),flush=True);continue
        b=b[-1];seg=a[int(b.start*16000):int((b.end+.15)*16000)];r=20*np.log10(librosa.feature.rms(y=seg,frame_length=800,hop_length=400)[0]+1e-6)
        h=len(r)//2;print(p,'p=%.2f start=%.2f len=%.2f peak1=%.1f peak2=%.1f'%(b.probability,b.start,b.end-b.start,r[:h].max(),r[h:].max()),''.join(x.word for x in ws),flush=True)
print('DONE',flush=True)

set -e
mkdir -p work
python3 snd.py; cp out/raw.wav work/full.wav
SNDVO='{"x1":1.05}' SNDOUT=work/h1.wav python3 snd.py; SNDVO='{"x2":1.05}' SNDOUT=work/h2.wav python3 snd.py; SNDVO='{"a1":1.05,"a2":2.75}' SNDOUT=work/h6.wav python3 snd.py
SNDSIP=1 SNDVO='{}' SNDOUT=work/hs.wav python3 snd.py
python3 - <<'P'
import soundfile as sf,numpy as np
SR=48000; x=int(.015*SR); R={k:sf.read(f'work/{v}.wav')[0] for k,v in dict(F='full',a1='h1',a2='h2',s='hs',h6='h6').items()}
def cat(out,segs):
    n=sum(b-a for _,a,b in segs); y=np.zeros((n*SR//12+x,2)); p=0; w=np.linspace(0,1,x)[:,None]
    for i,(k,a,b) in enumerate(segs):
        z=R[k][a*SR//12:b*SR//12+x].copy(); z=np.pad(z,((0,(b-a)*SR//12+x-len(z)),(0,0)))
        if i: z[:x]*=w
        z[-x:]*=1-w; y[p:p+len(z)]+=z; p+=(b-a)*SR//12
    y=y[:n*SR//12]; fd=int(.25*SR); y[-fd:]*=np.linspace(1,.25,fd)[:,None]; sf.write(f'work/{out}.wav',y,SR,subtype='FLOAT'); print(out,n/12)
T=[('F',77,129),('s',0,15),('F',129,270)]
cat('alt1',[('a1',0,33)]+T); cat('alt2',[('a2',0,44)]+T); cat('six',[('h6',0,44),('F',232,260)]); cat('fullx',[('F',0,129)]+T[1:])
P
mv work/full.wav work/base.wav; mv work/fullx.wav work/full.wav
for n in full alt1 alt2 six; do echo $n; bash master.sh work/$n.wav work/${n}_m.wav; done

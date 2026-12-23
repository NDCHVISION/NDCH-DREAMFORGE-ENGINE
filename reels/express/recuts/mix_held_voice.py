import numpy as np,subprocess,re,sys
from scipy.signal import correlate,butter,sosfiltfilt
from scipy.io import wavfile
SR=48000;H='/home/claude/ndch-dreamforge-engine/reels/express/'
def ld(p,af=None):
    c=['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-'];return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
def tm(s):h,m,x=s.replace(',','.').split(':');return int(h)*3600+int(m)*60+float(x)
C={'34':dict(id='NDCH_040_ANECHOIC',src='../seq/034_ANECHOIC_ndch_reel.mp4',srt='../seq/040_ANECHOIC.srt',splice=12.75,back=44.15,
  # line starts in the unpaused narration (whisper), slowed lines
  L=[('They',13.04,14.75,.94),('You kept',15.6,18.4,1),('Every',19.25,22.5,1),("What's",23.05,25.5,1),('Isolation',26.5,29.2,1),("It's the",29.55,31.45,1),('Unedited',31.95,33.05,.92),('Unapplauded',33.2,34.45,1),('Finally',34.7,36.1,1),('Stay',36.8,38.95,1),('Then',39.2,43,.94)]),
 '35':dict(id='NDCH_041_BACKWASH',src='../seq/035_BACKWASH_ndch_reel.mp4',srt='../seq/041_BACKWASH.srt',splice=13.4,back=45.2,
  L=[('Watch',14.3,15.5,.94),('A wave',15.75,19.3,1),('It turns',20.0,23.2,1),('A crowd',24.9,27.7,1),('Truth',27.95,29.75,1),('Push',29.9,32.05,1),('and the',32.05,34.3,.92),('So hold',36.7,37.95,.94),("Don't",38.5,39.7,1),('Let',39.95,43.5,1)])}
k=sys.argv[1];c=C[k];O=ld(c['src']);V=ld(c['id']+'_narr.mp3');M=ld(H+f"music/{c['id']}/chosen.mp3");N=len(O)
pad=lambda a:np.vstack([a,np.zeros((max(0,N-len(a)),2))])[:N];M=pad(M);Vp=pad(V)
def lag(a,b,m=4800):
    a=a.mean(1);b=b.mean(1);x=correlate(a,b,'same','fft');n=len(x)//2;w=x[n-m:n+m];i=int(np.abs(w).argmax());return i-m,w[i]/(np.linalg.norm(a)*np.linalg.norm(b))
S=int(12*SR);print('voice lag',lag(O[:S],Vp[:S]));t=slice(int((N/SR-6)*SR),int((N/SR-2.5)*SR));print('music lag tail',lag(O[t],M[t]))

roll=lambda a,n:np.vstack([np.zeros((n,2)),a])[:N]
vl=lag(O[:S],Vp[:S])[0];Vo=roll(Vp,vl);Mo=roll(M,48)
hp=butter(2,300,'hp',fs=SR,output='sos')
def fit(a,b,x):
    s=slice(int(a*SR),int(b*SR));m=x[s].ravel();o=O[s].ravel();return float((m@o)/(m@m)),float((m@o)/np.linalg.norm(m)/np.linalg.norm(o))
gaps={'34':[(3.7,5.2),(12.3,12.9),(25.4,26.4),(42.6,44)],'35':[(3.3,4.8),(12.3,14.2),(23.2,24.8),(34.5,36.4),(43.5,45)]}[k]
under={'34':[(.1,1.4),(8,10),(10.4,12.1),(20,22),(35,35.7)],'35':[(.1,1.2),(5,7),(16,18.8),(20.2,22.8),(30.2,33.8)]}[k]
print('music gain in gaps',[tuple(round(v,2) for v in fit(a,b,Mo)) for a,b in gaps]);print('under voice',[tuple(round(v,2) for v in fit(a,b,Mo)) for a,b in under]);print('voice gain',[tuple(round(v,2) for v in fit(a,b,Vo)) for a,b in under[:3]])
db=lambda x:20*np.log10(np.std(x)+1e-9)
print('rms O/V/M under',[tuple(round(db(q[int(a*SR):int(b*SR)]),1) for q in(O,Vo,Mo)) for a,b in under]);print('gaps',[tuple(round(db(q[int(a*SR):int(b*SR)]),1) for q in(O,Vo,Mo)) for a,b in gaps])
# ---- rebuild: every line placed on its own caption ----
cues=[(tm(a),tm(b),t.strip()) for a,b,t in re.findall(r'(\S+) --> (\S+)\n(.*?)(?:\n\n|\Z)',open(c['srt']).read(),re.S)]
raw=ld(c['id']+'_narr.mp3');env=np.sqrt(np.convolve((raw.mean(1))**2,np.ones(480)/480,'same'));out=np.zeros((N,2))
for i,(w,a,b,tp) in enumerate(c['L']):
    a0,b0=int(a*SR),min(len(raw),int(b*SR));pk=env[a0:b0].max();on=a0+int(np.argmax(env[a0:b0]>pk*.06));last=a0+int(len(env[a0:b0])-np.argmax(env[a0:b0][::-1]>pk*.012))
    s0=max(a0,on-int(.05*SR));s1=min(b0,last+int(.10*SR));x=raw[s0:s1].copy();f=int(.012*SR);x[:f]*=np.linspace(0,1,f)[:,None];x[-f*4:]*=np.linspace(1,0,f*4)[:,None]
    if tp!=1:
        wavfile.write('t.wav',SR,x.astype(np.float32));x=ld('t.wav',f'atempo={tp}')
    tgt=next(q[0] for q in cues if q[2].startswith(w));p=int((tgt-.02)*SR)-int((on-s0)/tp);e=min(N,p+len(x));out[p:e]+=x[:e-p];nx=c['L'][i+1] if i+1<len(c['L']) else None
    print(f"{w:12s} onset {on/SR:6.2f} -> {tgt:6.2f} ends {e/SR:6.2f}")
wavfile.write('v.wav',SR,out.astype(np.float32));vb=ld('v.wav','acompressor=threshold=0.09:ratio=2.2:attack=8:release=120:makeup=1.35')
vb=np.vstack([vb,np.zeros((max(0,N-len(vb)),2))])[:N]
a,b=(8,12) if k=='34' else (5,12);s=slice(int(a*SR),int(b*SR));act=np.abs(Vo[s]).mean(1)>.02
ref=np.sqrt((O[s][act]**2).mean());vs=slice(int((c['splice']+.5)*SR),int((c['back']-1)*SR));av=np.abs(vb[vs]).mean(1)>.02;g=ref*.95/np.sqrt((vb[vs][av]**2).mean());vb*=g;print('voice gain',g)
e=np.abs(vb).max(1);sos=butter(1,2.2,'lp',fs=SR,output='sos');act=np.clip(sosfiltfilt(sos,(np.convolve(e,np.ones(4800)/4800,'same')>.012).astype(float)),0,1)
mg=.52*(1-act*(1-.40));bed=Mo*mg[:,None]
def sfx(x,at,g):i=int(at*SR);n=min(len(x),N-i);bed[i:i+n]+=x[:n]*g
if k=='34':
    h=ld(H+'sfx/anechoic_heartbeat_single.wav');sfx(h,14.95,.45);sfx(ld(H+'sfx/anechoic_heartbeat_bloom.wav'),19.2,.5)
else:sfx(ld('../s35/surf.wav')[int(15*SR):int(27*SR)],15,1.9)
mix=bed+vb;T=np.arange(N)/SR;x1=np.clip((T-c['splice'])/.3,0,1);x2=np.clip((T-c['back'])/.45,0,1);w=np.sin(np.pi/2*x1)*np.cos(np.pi/2*x2);w0=np.sqrt(np.clip(1-w*w,0,1))
F=O*w0[:,None]+mix*w[:,None];
if k=='35':q=ld('../s35/surf.wav');q=np.vstack([q,np.zeros((N,2))])[:N];q[int(13.4*SR):]=0;F+=q
wavfile.write(f'mix{k}.wav',SR,F.astype(np.float32))

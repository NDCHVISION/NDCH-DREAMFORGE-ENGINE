"""python3 voice/mix.py <film> out.wav   run it where <film>.wav (the score from master.sh) is.
Narrator lines on the captions, score ducked under them, last sound ringing over the loop, -14 LUFS.
To re-voice: replace takes/<line>.flac and its entry in lines.json (words = first word start, last word end)."""
import json,re,sys,subprocess,os,importlib,numpy as np,soundfile as sf
from scipy.signal import fftconvolve
V=os.path.dirname(os.path.abspath(__file__))+'/'; A=V+'../../'; sys.path[:0]=[A+'mechanica',A+'mechanica/films']; n=sys.argv[1]; SR=48000; LL=n in('keel','eight_pedals','haul_the_sun'); T=28 if LL else 30
if LL: s=open(A+f'living-line/{n}.js').read(); m=re.search(r"CAPS=(\[\[\[.*?\]\]);",s).group(1); at=lambda x:x/28; C=[(c[0],c[1]*28,c[2]*28) for c in eval(m)]
else: C=[(c[0],max(c[1],0)/30,c[2]/30) for c in importlib.import_module(n).CAPS]
k=lambda s:re.sub(r"[^a-z ]",'',s.lower().replace("'",'')).split(); LN=json.load(open(V+'lines.json')); TX={q:v['text'] for q,v in LN.items() if q.startswith(n+'_')}
x,_=sf.read(f'{n}.wav'); x=x[:T*SR].copy(); CUE={'out_of_step':[(15.6,'hit'),(25.733,'hit')],'first_one':[(29.72,'tap')],'keel':[(10.18,'hit'),(10.14,'wash'),(15.55,'hit')]}.get(n,[]);
for c_,k_ in CUE:
    c_=json.loads(os.environ.get('CUES','{}')).get(str(c_),c_); r_=np.random.default_rng(5); tt=np.arange(int(1.6*SR))/SR; y=(np.sin(2*np.pi*(46*tt+22*.05*(1-np.exp(-tt/.05))))*np.exp(-tt/.34)*.20+np.convolve(r_.normal(size=len(tt)),np.hanning(60)/30,'same')*np.exp(-tt/.02)*.05) if k_=='hit' else (np.sin(2*np.pi*1450*tt)*np.exp(-tt/.012)*.10+np.sin(2*np.pi*620*tt)*np.exp(-tt/.03)*.12)
    if k_=='wash': tt=np.arange(int(2.2*SR))/SR; n_=np.random.default_rng(9).normal(size=len(tt)); y=(np.convolve(n_,np.hanning(26)/13,'same')-np.convolve(n_,np.hanning(240)/120,'same'))*np.minimum(1,tt/.05)*np.exp(-tt/.62)*(1+.35*np.sin(2*np.pi*5.3*tt+np.sin(9*tt)))*.075
    p_=int(c_*SR); e_=min(len(x),p_+len(y)); x[p_:e_]+=(y*np.minimum(1,tt/.002))[:e_-p_,None]
N_=int(2.4*SR); i2=np.random.default_rng(2).normal(size=(N_,2))*np.exp(-np.arange(N_)/SR/.38)[:,None]*np.minimum(1,np.arange(N_)/(.02*SR))[:,None]; i2/=np.sqrt((i2**2).sum(0)); q_=x[-int(1.6*SR):-int(.12*SR)]; wet=np.stack([fftconvolve(q_[:,c],i2[:,c]) for c in(0,1)],1); w0=int(1.6*SR); tl=wet[:w0]*(np.linspace(0,1,w0)**3)[:,None]; hd=wet[w0:w0+int(1.5*SR)]*(np.linspace(1,0,int(1.5*SR))**1.5)[:,None]; x[-w0:]+=.75*tl; x[:len(hd)]+=.75*hd   # the last sound rings on into the first frame, so the loop has no hole
vo=np.zeros((T*SR+SR*3,2)); act=np.zeros(T*SR+SR*3); rng=np.random.default_rng(1); ir=np.stack([rng.normal(size=int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR/.09) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); rows=[]
for i,(l,a,b) in enumerate(C):
    tx=' '.join(l).replace('*',''); name=next(q for q,v in TX.items() if k(v)==k(tx)); nxt=C[i+1][1] if i+1<len(C) else T-.25; win=min(b+.25,nxt-.12)-a-.12; W=len(k(tx)); tgt=min(.36*W+.45,win)
    o=LN[name]; t=o['take']; u0,u1=o['use']
    q,_s=sf.read(f'{V}takes/{name}.flac'); w_=int(.02*_s); e_=np.array([20*np.log10(np.sqrt((q[j:j+w_]**2).mean())+1e-6) for j in range(0,len(q)-w_,w_)]); on=np.flatnonzero(e_>max(e_.max()-24,-46)); sg=np.split(on,np.flatnonzero(np.diff(on)>13)+1); sg=[(g[0]*.02,g[-1]*.02+.02) for g in sg]
    while len(sg)>1 and sg[0][1]-sg[0][0]<.12 and sg[1][0]-sg[0][1]>.5: sg=sg[1:]                         # a click before the words
    while len(sg)>1 and sg[-1][0]-sg[-2][1]>.7 and '.' not in tx[:-1]: sg=sg[:-1]                           # a murmur after them
    u0=max(u0,sg[0][0]-.03); u1=min(u1,sg[-1][1]+.12)
    wt=(t,*o['words'])
    if wt and wt[0]==t:   # keep only the words themselves: these takes can murmur before and after
        if wt[1]>.3: u0=wt[1]-.05
        j=int(wt[2]/.02); j2=j
        while j2<min(len(e_),j+18) and (e_[j2:j2+3]>e_.max()-30).any(): j2+=1
        u1=min(u1,j2*.02+.03)
    d=u1-u0; tempo=float(np.clip(d/tgt,.91,1.10)); af=f"atrim={max(0,u0-.03)}:{u1+.10},asetpts=PTS-STARTPTS,rubberband=tempo={tempo:.3f}:pitch=.985:formant=preserved,highpass=f=65,equalizer=f=95:width_type=o:width=1.4:g=1.5,equalizer=f=320:width_type=o:width=1.2:g=-2,equalizer=f=3200:width_type=o:width=1.6:g=2.5,acompressor=threshold=-24dB:ratio=2:attack=12:release=160:makeup=1.5"
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{V}takes/{name}.flac','-af',af,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float); f=int(.012*SR); y[:f]*=np.linspace(0,1,f); g=int(.06*SR); y[-g:]*=np.linspace(1,0,g)
    e=np.sqrt(np.convolve(y**2,np.ones(2400)/2400,'same')); y*=.13/np.sqrt(np.mean(y[e>.25*e.max()]**2)); p=int((a+(.06 if i==0 else .12))*SR); vo[p:p+len(y)]+=y[:,None]; act[p:p+len(y)]=1; rows.append((round(p/SR,2),round((p+len(y))/SR,2),round(tempo,2),t,tx))
vo=vo+.055*np.stack([fftconvolve(vo[:,c],ir[:,c])[:len(vo)] for c in(0,1)],1); vo[:SR*3]+=vo[T*SR:]; vo=vo[:T*SR]; act=act[:T*SR]
w=np.hanning(int(.36*SR)); du=np.convolve(np.tile(np.convolve(act,np.ones(int(.12*SR)),'same')>0,3)[::48].astype(float),np.hanning(360)/np.hanning(360).sum(),'same')[T*1000:2*T*1000]; du=np.interp(np.arange(T*SR),np.arange(T*1000)*48,du); m=x*10**(-du*7.5/20)[:,None]*.86+vo*1.25
sf.write(f'{n}_m.wav',np.tile(m,(3,1)).astype('f4')*.8,SR,subtype='FLOAT'); G=0.
for _ in range(4):
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'{n}_m.wav','-af',f'volume={G}dB,aresample=192000,alimiter=limit=.76:attack=3:release=80:level=false,aresample=48000,atrim={T}:{2*T},asetpts=PTS-STARTPTS','-c:a','pcm_s24le',sys.argv[2]],check=True)
    L=float(re.findall(r'I:\s+(-[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-i',sys.argv[2],'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr)[-1]); G+=-14-L
print(n,'LUFS',L); [print('  ',*r) for r in rows]; json.dump(rows,open(f'{n}.vo.json','w'))

import numpy as np,soundfile as sf,subprocess,scipy.signal as ss,glob
SR=48000; reel=[]; gap=lambda s:np.zeros(int(s*SR))
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).copy()
def deep(x,st): r=2**(-st/12); return ss.resample_poly(x,1000,int(1000*r))
def f0(x):
    y=ss.resample_poly(x,1,6); sr=8000; P=[]
    for i in range(0,len(y)-640,320):
        w=y[i:i+640]*np.hanning(640)
        if np.sqrt((w**2).mean())<.02: continue
        a=np.correlate(w,w,'full')[639:]; l=40+np.argmax(a[40:160]); 
        if a[l]>.35*a[0]: P.append(sr/l)
    return np.median(P) if P else 0
for n,(v,st) in enumerate((('brian',2),('bill',2.5),('callum',2.5),('adam',3),('legacy',2)),1):
    L=[]
    for k in('a1','a2','a3','c1'):
        x=load(f'el2/{v}_{k}.mp3'); i=np.where(np.abs(x)>.01)[0]; x=deep(x[i[0]:i[-1]+2000],st); x/=np.abs(x).max()/.8; sf.write(f'el2/{v}_{k}.wav',x,SR); L+=[x,gap(.5)]; print(n,v,k,round(len(x)/SR,2),round(f0(x)))
    t=np.arange(int(.12*SR))/SR; b=np.concatenate([np.concatenate([np.sin(2*np.pi*880*t)*.15*np.hanning(len(t)),gap(.12)]) for _ in range(n)]); reel+=[b,gap(.4)]+L+[gap(.6)]
r=np.concatenate(reel); sf.write('review/voices.wav',r,SR); subprocess.run('ffmpeg -v error -y -i review/voices.wav -b:a 192k review/BOONE_voice_lineup.mp3',shell=True); print(len(r)/SR)

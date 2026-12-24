import soundfile as sf,numpy as np,json,subprocess,scipy.signal as ss
P=dict(mara=dict(m1=2,m2=2,m3=1,m4=1,m5=3,m6=3,m7=1,m8=2),pip=dict(p1=2,p2=3,p3=3,p4=2)); SR=48000
for ad,L in P.items():
    lips={}
    for k,t in L.items():
        x,sr=sf.read(f'/home/claude/work/takes/{k}_{t}.wav'); e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same')); on=np.where(e>.016)[0]; a=max(0,on[0]-int(.03*sr)); b=min(len(x),on[-1]+int(.10*sr)); x=x[a:b]; n=int(.02*sr); x[:n]*=np.linspace(0,1,n); x[-int(.06*sr):]*=np.linspace(1,0,int(.06*sr))
        x=ss.resample_poly(x,SR//100,sr//100); sf.write('/tmp/a.wav',x,SR)
        # voice chain: warmth, presence, gentle compression; PIP is shifted up a little so the body sounds small
        f='highpass=f=80,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3600:t=q:w=1.2:g=2.5,acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=4' if ad=='mara' else 'asetrate=48000*1.14,aresample=48000,atempo=0.93,highpass=f=110,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-22dB:ratio=3:attack=5:release=80:makeup=4'
        o=f'/home/claude/work/clay/vo/{k}.wav'; subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/a.wav','-af',f,'-ar','48000',o],check=True); y,_=sf.read(o); y=y/np.sqrt((y**2)[np.abs(y)>.01].mean())*.13; sf.write(o,y,SR)
        h=SR//12; env=np.array([np.sqrt((y[i*h:(i+1)*h]**2).mean()) for i in range(len(y)//h+1) if len(y[i*h:(i+1)*h])]); 
        hi=[]; 
        for i in range(len(env)):
            w=y[i*h:(i+1)*h]; F=np.abs(np.fft.rfft(w*np.hanning(len(w)),h)); fr=np.fft.rfftfreq(h,1/SR); m=(fr>300)&(fr<3500); hi.append(float((F[m]*fr[m]).sum()/max(F[m].sum(),1e-9)/2200))
        lips[k]=dict(dur=len(y)/SR,env=[round(float(q),3) for q in env/env.max()],hi=[round(q,3) for q in hi]); print(k,round(len(y)/SR,2))
    json.dump(lips,open(f'/home/claude/work/clay/vo/lips_{ad}.json','w'))

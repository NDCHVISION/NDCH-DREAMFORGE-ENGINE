import json; exec(open('aud1.py').read().split("for n,(v,st)")[0])
def cutg(x,a,b,keep): return np.concatenate([x[:int(a*SR)],x[int((b-keep)*SR):]])
def fade(x,a=.012,b=.05): n=int(a*SR);m=int(b*SR); x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
def tempo(x,r): sf.write('/tmp/a.wav',x,SR); subprocess.run(f'ffmpeg -v error -y -i /tmp/a.wav -af atempo={r} /tmp/b.wav',shell=True); return sf.read('/tmp/b.wav')[0]
S={}
x=load('el3/a1_1.mp3'); S['a1']=tempo(cutg(x[int(.06*SR):int(2.02*SR)],.60,1.12,.08),1.14)
x=load('el2/legacy_a2.mp3'); S['a2']=x[int(1.30*SR):int(2.08*SR)]
x=load('el2/legacy_a3.mp3'); S['a3']=tempo(x[int(.52*SR):],1.12)
x=load('el3/c1_2.mp3'); S['c1']=x[:int(.68*SR)]
A=dict(at=dict(a1=.64,a2=2.18,a3=4.12,c1=18.02),lips={}); h=SR//12
for k,x in S.items():
    y=deep(x,2); y=fade(y/np.abs(y).max()*.89); sf.write(f'vo/V2_{k}.wav',y,SR); E=[];W=[]
    for j in range(0,len(y),h):
        w=y[j:j+h]; e=np.sqrt((w**2).mean()); f=np.abs(np.fft.rfft(w*np.hanning(len(w)),4096)); q=np.fft.rfftfreq(4096,1/SR); lo=f[(q>250)&(q<900)].sum()+1e-6; hi=f[(q>1600)&(q<4000)].sum(); E.append(float(e)); W.append(float(hi/(lo+hi)))
    A['lips'][k]=dict(dur=len(y)/SR,env=[round(v/max(E),3) for v in E],hi=[round(v,3) for v in W]); print(k,round(len(y)/SR,2),'ends',round(A['at'][k]+len(y)/SR,2),[round(v/max(E),1) for v in E])
json.dump(A,open('vo/v2.json','w'))

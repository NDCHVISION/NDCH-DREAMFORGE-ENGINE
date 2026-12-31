import json; exec(open('voice2.py').read().split("S={}")[0])
S={}; x=load('el4/b1_3.mp3'); S['b1']=tempo(np.concatenate([fade(x[int(.14*SR):int(1.26*SR)],.01,.03),np.zeros(int(.14*SR)),x[int(1.93*SR):]]),1.12)
x=load('el4/z1_1.mp3'); S['z1']=x[:int(1.52*SR)]
A=dict(at=dict(b1=.22,z1=15.60),lips={}); h=SR//12
for k,x in S.items():
    y=deep(x,2); y=fade(y/np.abs(y).max()*.89); sf.write(f'vo/V3_{k}.wav',y,SR); E=[];W=[]
    for j in range(0,len(y),h):
        w=y[j:j+h]; e=np.sqrt((w**2).mean()); f=np.abs(np.fft.rfft(w*np.hanning(len(w)),4096)); q=np.fft.rfftfreq(4096,1/SR); lo=f[(q>250)&(q<900)].sum()+1e-6; hi=f[(q>1600)&(q<4000)].sum(); E.append(float(e)); W.append(float(hi/(lo+hi)))
    A['lips'][k]=dict(dur=len(y)/SR,env=[round(v/max(E),3) for v in E],hi=[round(v,3) for v in W]); print(k,round(len(y)/SR,2),'ends',round(A['at'][k]+len(y)/SR,2),[round(v/max(E),1) for v in E])
json.dump(A,open('vo/v3.json','w'))

"""Voice takes -> the cut: when every line, word and shot starts. Writes cut.json, timing.json, farm.json"""
import json,os,glob,subprocess,sys,re,numpy as np
from faster_whisper import WhisperModel
SR=48000; L=json.load(open('vo/lines.json')); W=WhisperModel('small.en',device='cpu',compute_type='int8'); K=lambda w:re.sub(r"[^a-z0-9']",'',w.lower())
def load(p,sr=SR): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
C=json.load(open('takes.json')) if os.path.exists('takes.json') else {}
from difflib import SequenceMatcher as SM
num={'16':'sixteen','15':'fifteen','$800':'eight hundred dollars','800':'eight hundred','100':'one hundred','$16':'sixteen dollars','$15':'fifteen','13th':'thirteenth','1862':'eighteen sixty two','3':'three','5':'five','sixtytwo':'sixty two'}
def norm(s): return ' '.join(num.get(K(w) if '$' not in w else w.strip('.,').lower(),K(w)) for w in re.sub(r'-',' ',s).split())
for n,t in L:
    for p in sorted(glob.glob(f'vo/{n}_t*.wav')):
        k=os.path.basename(p)[:-4]
        if k in C: continue
        a=load(p,16000); sg,_=W.transcribe(a,word_timestamps=True,language='en',beam_size=5,initial_prompt='Robert Smalls, Fort Sumter, Confederate ship.'); w=[(x.word.strip(),x.start,x.end,x.probability) for s in sg for x in s.words]; h=' '.join(x[0] for x in w)
        e=np.sqrt(np.convolve(a**2,np.ones(320)/320,'same')); on=np.where(e>.012*max(1,e.max()/.3))[0]
        C[k]=dict(line=n,heard=h,sim=round(SM(None,norm(h),norm(t)).ratio(),3),prob=round(float(np.mean([x[3] for x in w])) if w else 0,3),words=[(x[0],round(float(x[1]),3),round(float(x[2]),3)) for x in w],a=round(max(0,min(on[0]/16000,w[0][1] if w else 9)-.02),3) if len(on) else 0,b=round(min(len(a)/16000,max((w[-1][2] if w else 0)+.12,(on[-1]/16000+.07) if len(on) else 0)),3),dur=round(len(a)/16000,2))
json.dump(C,open('takes.json','w'),indent=0)
pick=json.load(open('pick.json')) if os.path.exists('pick.json') else {}
T={}
for n,t in L:
    c=[(k,v) for k,v in C.items() if v['line']==n]; 
    if n in pick: k=f'{n}_t{pick[n]}'; v=C[k]
    else:
        md=np.median([v['b']-v['a'] for _,v in c]); k,v=max(c,key=lambda q:q[1]['sim']*2+q[1]['prob']-.25*abs((q[1]['b']-q[1]['a'])-md*1.03)/md)
    T[n]=(k,v,t); print(n,k,v['sim'],v['prob'],round(v['b']-v['a'],2),'|',v['heard'])
# gaps after each line
G={'01a':.22,'01b':.62,'02a':.20,'02b':.75,'03a':.26,'03b':.38,'03c':.80,'04a':.24,'04b':.22,'04c':.24,'04d':1.05,'05a':.18,'05b':.34,'05c':.30,'05d':.62,'06a':.26,'06b':.40,'06c':.62,'07a':.42,'07b':.72,'08a':.22,'08b':.42,'08c':2.50,'09a':.55,'09b':1.35,'10a':.45,'10b':1.0,'11a':.42,'11b':.95,'12a':.55,'12b':4.1}
t=.10; S={}
for n,_ in L: k,v,tx=T[n]; d=v['b']-v['a']; S[n]=dict(t0=round(t,3),t1=round(t+d,3),take=k,a=v['a'],b=v['b'],text=tx,words=[(w,round(t+x-v['a'],3),round(t+y-v['a'],3)) for w,x,y in v['words']]); t+=d+G[n]
END=t; q=lambda x:round(x*24)
def word(n,s,i=0): 
    h=[w for w in S[n]['words'] if K(w[0]).startswith(s)]; return h[i][1] if h else S[n]['t0']
P=lambda n,d=.10:S[n]['t0']-d
wh=S['08c']['t1']+.10          # the real whistle
cuts=[('h1',0),('h2',P('01b')),('coins',P('02a',.30)),('tray',P('03a',.32)),('shadow',P('04a',.30)),('hat',P('04c')),('whistle',P('04d')),('wharf',P('05a',.30)),('hat@2',P('05c',.18)),('don',P('05d',.12)),('kin',P('06a',.30)),('below',P('06b',.14)),('bow',P('06c',.12)),('fort',P('07a',.25)),('gun',P('07b',.18)),('low',P('08a',.28)),('whistle@2',wh-.18),('hold',wh+1.22),('dawn',P('10a',.55)),('wide',P('10b',.16)),('house',P('11a',.45)),('dome',P('11b',.16)),('gold',P('12a',.40)),('free',P('12b',.22)),('END',END)]
cut=[]; 
for (n,a),(m,b) in zip(cuts,cuts[1:]): cut.append(dict(id=n,shot=n.split('@')[0],f0=q(a),f1=q(b)))
B={c['id']:c for c in cut}; st=lambda i:B[i]['f0']/24
# one render per shot; a second use continues later in the same take
off={'hat@2':B['hat']['f1']-B['hat']['f0']+20,'whistle@2':0}
R={}
for c in cut: o=off.get(c['id'],0); c['off']=o; r=R.setdefault(c['shot'],[0,0]); r[1]=max(r[1],o+c['f1']-c['f0'])
R['h1'][0]=-14
tm={k:{'len':v[1]/24} for k,v in R.items()}
tm['coins'].update(t0=round(word('02b','took')-st('coins')-.05,3)); tm['tray'].update(t0=round(word('03c','one')-st('tray')-.22,3)); tm['low'].update(tn=round(word('08b','hat')-st('low')+.02,3)); tm['don'].update(tl=round(word('05d','hat')-st('don')+.10,3)); tm['hold'].update(up=round(S['09b']['t0']-st('hold')-.30,3)); tm['dawn'].update(td=round(word('10a','they')-st('dawn')-.15,3)); tm['house'].update(t0=max(.5,round((B['house']['f1']-B['house']['f0'])/24-2.0,3)))
json.dump(dict(lines=S,cut=cut,end=q(END),whistle=wh,R=R,tm=tm),open('cut.json','w'),indent=1); json.dump(tm,open('timing.json','w'),indent=1)
json.dump(dict(w=900,spp=18,chunk=14,full='h1 h2 hold dawn wide house dome gold free'.split(),shots={k:[v[0],v[1]+10] for k,v in R.items()}),open('farm.json','w')); print('frames',sum(b-a for a,b in R.values()),'film',END); print([(c['id'],round((c['f1']-c['f0'])/24,2)) for c in cut]); print(tm)
sl=word('01b','himself')+.06; J=json.load(open('cut.json')); J['slam']=round(sl,3); json.dump(J,open('cut.json','w'),indent=1); print('slam',sl)

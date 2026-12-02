import json,subprocess,sys
import numpy as np
song=json.load(open('remotion/public/realms/002_SOVEREIGN/song.json'))
lines=[(l['words'][0]['start'],l['words'][-1]['end']) for l in song['lines']]
gaps=[]
for (a,b),(c,d) in zip(lines,lines[1:]):
    if c-b>3.0: gaps.append((b+0.7+c-0.7)/2)
gaps=[0.5*(x) for x in []]+gaps
def lin(c):
    c=c/255.0; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def L(rgb): r,g,b=[lin(rgb[...,i]) for i in range(3)]; return 0.2126*r+0.7152*g+0.0722*b
cream=np.array([[0xF5,0xF2,0xEB]],float)
Lc=float(L(cream)[0])
S='renders/realms/002_v2/REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta'
for role,w,h,y0,y1 in [('youtube',1920,1080,800,940),('vertical',1080,1920,1150,1350)]:
    res=[]
    for t in gaps:
        if t<12 and role=='youtube': continue
        raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f'{S}_{role}.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        if len(raw)<w*h*3: continue
        img=np.frombuffer(raw,np.uint8).reshape(h,w,3)[y0:y1,int(w*.1):int(w*.9)].astype(float)
        lb=float(np.percentile(L(img),95))
        res.append(((Lc+0.05)/(lb+0.05), t, lb))
        # dimmed word: cream at 45% over bg
        bgc=np.percentile(img.reshape(-1,3),95,axis=0)
        dim=0.45*cream[0]+0.55*bgc
        res[-1]+= ((float(L(dim[None])[0])+0.05)/(lb+0.05),)
    r=np.array([x[0] for x in res]); d=np.array([x[3] for x in res])
    worst=min(res)
    print(role,'gaps',len(res),'full words min %.1f:1 mean %.1f:1 (at %.1fs)'%(r.min(),r.mean(),worst[1]),'dimmed min %.1f:1 mean %.1f:1'%(d.min(),d.mean()))

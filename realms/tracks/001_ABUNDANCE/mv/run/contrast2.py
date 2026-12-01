# Caption contrast on the caption-free plates, at sampled times inside every sung line.
# Background = 95th-percentile luminance of the plate in the caption band (brightest likely pixel behind a letter).
# Reports plate alone (ignores the dark pool and shadow, so conservative) and with the pool (night #3E281C at 0.376 alpha).
import subprocess, sys, json, numpy as np
R='/home/claude/ndch-dreamforge-engine/'
def lin(c):
    c=c/255.0; return np.where(c<=0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def Lum(rgb): return 0.2126*lin(rgb[...,0])+0.7152*lin(rgb[...,1])+0.0722*lin(rgb[...,2])
cream=np.array([245,242,235.]); night=np.array([0x3E,0x28,0x1C+0.]); Lc=float(Lum(cream)); A=0.2+0.22*0.8; U=0.3+0.32*0.8
lines=json.load(open(R+'realms/tracks/001_ABUNDANCE/mv/timing.json'))['lines']
ts=[]
for l in lines:
    s,e=l['start'],l['end']
    ts+= [s+0.1, (s+e)/2, max(s+0.1,e-0.1)]
def grab(path,t,box):
    y0,y1,x0,x1=box
    raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',path,'-frames:v','1','-vf',f'crop={x1-x0}:{y1-y0}:{x0}:{y0}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(y1-y0,x1-x0,3).astype(float)
out={}
for name,path,box in [('16x9',R+'renders/animate/001_ABUNDANCE/plates/plate_16x9.mp4',(780,1000,250,1670)),('9x16',R+'renders/animate/001_ABUNDANCE/plates/plate_9x16.mp4',(1270,1520,70,1010))]:
    res=[]
    for t in ts:
        f=grab(path,t,box); lum=Lum(f); bg=np.percentile(lum,95)
        px=f.reshape(-1,3)[np.argmin(abs(lum.reshape(-1)-bg))]
        pooled=(1-A)*px+A*night; Lp=float(Lum(pooled))
        sung=(Lc+0.05)/(bg+0.05); sungP=(Lc+0.05)/(Lp+0.05)
        uP=U*cream+(1-U)*pooled; unsP=(float(Lum(uP))+0.05)/(Lp+0.05)
        res.append((t,sung,sungP,unsP))
    a=np.array(res)
    json.dump([[round(x,2) for x in r] for r in res],open(f'contrast_{name}.json','w'))
    out[name]={'samples':len(res),'sung_plate_min':[round(a[:,1].min(),2),round(a[a[:,1].argmin(),0],1)],
      'sung_with_pool_min':[round(a[:,2].min(),2),round(a[a[:,2].argmin(),0],1)],
      'sung_with_pool_below_4.5':int((a[:,2]<4.5).sum()),
      'unsung_with_pool_min':[round(a[:,3].min(),2),round(a[a[:,3].argmin(),0],1)],
      'sung_plate_below_4.5':int((a[:,1]<4.5).sum())}
print(json.dumps(out,indent=1))
import pickle

# Letter-edge contrast on the finished upload files: caption pixels are the ones within 18 of cream #F5F2EB;
# the background is the 90th-percentile luminance of a 3-10 px ring around them (where the shadow and the picture sit).
import subprocess, json, numpy as np
from PIL import Image, ImageFilter
R='/home/claude/ndch-dreamforge-engine/'; V=R+'renders/realms/001_v1/REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_'
def lin(c):
    c=c/255.0; return np.where(c<=0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def Lum(rgb): return 0.2126*lin(rgb[...,0])+0.7152*lin(rgb[...,1])+0.0722*lin(rgb[...,2])
cream=np.array([245,242,235.]); Lc=float(Lum(cream))
lines=json.load(open(R+'realms/tracks/001_ABUNDANCE/mv/timing.json'))['lines']
ts=[]
for l in lines:
    for w in l['words']: ts.append(w['end']-0.05)   # the word has just been sung: full cream
def grab(path,t,box):
    y0,y1,x0,x1=box
    raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',path,'-frames:v','1','-vf',f'crop={x1-x0}:{y1-y0}:{x0}:{y0}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(y1-y0,x1-x0,3).astype(float)
def dil(m,r): return np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2*r+1)))>0
out={}
for name,path,box in [('16x9',V+'youtube.mp4',(760,1040,150,1770)),('9x16',V+'vertical.mp4',(1230,1560,30,1050))]:
    res=[]
    for t in ts[::2]:
        f=grab(path,t,box); m=(np.abs(f-cream).max(-1)<18)
        if m.sum()<300: continue
        gold=np.abs(f-np.array([232,208,138.])).max(-1)<40
        ring=dil(m,6)&~dil(m|gold,2)&~gold
        bg=np.percentile(Lum(f[ring]),90)
        res.append((round(t,2),round((Lc+0.05)/(bg+0.05),2)))
    a=np.array(res); json.dump(res,open(f'edge_{name}.json','w'))
    out[name]={'samples':len(res),'min':res[int(a[:,1].argmin())],'median':float(np.median(a[:,1])),'below_4.5':[r for r in res if r[1]<4.5][:12],'n_below':int((a[:,1]<4.5).sum())}
print(json.dumps(out,indent=1))

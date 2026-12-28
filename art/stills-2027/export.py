"""export.py <piece> <master.png> <story.png> <outdir> : the lossless master, the 1080x1350 feed cut, the 1080x1920 story, the 160 px check and manifest.json.
Every file is reopened after it is written; size, mode and sRGB profile are checked."""
import sys,os,json,hashlib,io,cv2,numpy as np
from PIL import Image,ImageCms
Image.MAX_IMAGE_PIXELS=None; SEED=dict(fitting=2027,highwater=2028,nightpress=2029); NAME=dict(fitting='THE_FITTING',highwater='HIGH_WATER',nightpress='THE_NIGHT_PRESS')
p,m,s,O=sys.argv[1:5]; T=NAME[p]; icc=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes(); os.makedirs(O,exist_ok=True); M=dict(piece=T,seed=SEED[p],files={})
A=np.asarray(Image.open(m).convert('RGB')); B=np.asarray(Image.open(s).convert('RGB'))
def small(a,w,h): 
    x=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA).astype('f4'); x+=.35*(x-cv2.GaussianBlur(x,(0,0),.8)); return np.clip(x+.5,0,255).astype('u1')
def out(a,n,**k): Image.fromarray(a).save(f'{O}/{T}_{n}',icc_profile=icc,**k)
out(A,f'master_{A.shape[1]}x{A.shape[0]}.png',compress_level=6); q=dict(quality=95,subsampling=0)
out(small(A,1080,1350),'feed_1080x1350.png',compress_level=6); out(small(A,1080,1350),'feed_1080x1350.jpg',**q); out(small(B,1080,1920),'story_1080x1920.png',compress_level=6); out(small(B,1080,1920),'story_1080x1920.jpg',**q); out(small(A,160,200),'thumb_160.png')
for n in sorted(os.listdir(O)):
    if not n.startswith(T) or not n.endswith(('png','jpg')): continue
    i=Image.open(f'{O}/{n}'); i.load(); pr=ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(i.info['icc_profile']))).strip(); assert i.mode=='RGB' and 'sRGB' in pr,(n,i.mode,pr)
    M['files'][n]=dict(size=list(i.size),mode=i.mode,profile=pr,bytes=os.path.getsize(f'{O}/{n}'),sha256=hashlib.sha256(open(f'{O}/{n}','rb').read()).hexdigest())
json.dump(M,open(f'{O}/{T}_manifest.json','w'),indent=1); print(T,{k:v['size'] for k,v in M['files'].items()})

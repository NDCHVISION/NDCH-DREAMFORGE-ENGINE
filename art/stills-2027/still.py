"""Three code-built stills. python3 still.py <piece> <view> W H spp out.png [x0 x1 y0 y1 crop, 0..1]
Every piece is a module with build(K,view), VIEWS (name -> camera) and look(view). Seeded, no image inputs except the baked procedural texture."""
import sys,os,time,importlib,numpy as np,cv2
D=os.path.dirname(os.path.abspath(__file__)); M=os.path.join(D,'..','mechanica'); sys.path[:0]=[D,M,os.path.join(M,'..','resonance-blender')]
import kit as K,bpy
from prev import load
def grade(img,Z,lk,seed=7,full=5000):
    """glow, filmic curve, colour, grain, ordered dither: linear float -> 8-bit sRGB. Radii follow the full picture height, so crops match."""
    H,W=img.shape[:2]; u=full/1920; img=np.clip(np.nan_to_num(img,posinf=30,neginf=0),0,60).astype('f4')
    s=8 if full>3000 else 4 if full>1500 else 2; q=cv2.resize(img,(max(2,W//s),max(2,H//s)),interpolation=cv2.INTER_AREA); hi=np.maximum(q-lk.get('thr',1.),0)/(1+.15*q)
    b=sum(a*cv2.GaussianBlur(hi,(0,0),max(.5,r*u/s)) for a,r in ((.5,5),(.35,22),(.3,70))); img+=cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC)*np.array(lk.get('tint',(1.,.8,.6)),'f4')*lk.get('bloom',.35)
    x=img*lk.get('ex',1.)*np.array(lk.get('grade',(1,1,1)),'f4'); x=np.maximum(x,0); x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1)
    lift=np.array(lk.get('lift',(.004,.004,.006)),'f4'); x=x*(1-lift)+lift
    x=np.where(x<=.0031308,12.92*x,1.055*np.power(np.maximum(x,1e-7),1/2.4)-.055)
    r=np.random.default_rng(seed); g=r.normal(size=(H,W)).astype('f4'); g=.6*g+.8*cv2.GaussianBlur(g,(0,0),.9)*1.6
    l=x.mean(2,keepdims=True); x=x+g[...,None]*lk.get('grain',.010)*(.35+1.3*l*(1-l)*2)
    if lk.get('sharp',.25): x=x+lk.get('sharp',.25)*(x-cv2.GaussianBlur(x,(0,0),1.1))
    return np.clip(x*255+r.uniform(-.5,.5,x.shape)+.5,0,255).astype('u1')
def run(piece,view,W,H,spp,out,crop=None,build=[0]):
    P=importlib.import_module(piece); S=K.S
    K.cycles(**getattr(P,'CYC',dict(bounces=6,diffuse=2,trans=4,clamp=8.))); S.render.use_motion_blur=False; c=S.cycles; c.caustics_refractive=c.caustics_reflective=getattr(P,'CAUST',False); c.samples=spp; c.seed=getattr(P,'SEED',2027)
    if not build[0]: P.build(K,view); build[0]=1
    v=P.VIEWS[view]; cam=v['cam']; K.CAM.location=cam['p']; K.CAM.rotation_quaternion=K.camq(cam); K.CD.lens=cam['lens']; K.CD.sensor_fit='VERTICAL'
    K.CD.shift_x,K.CD.shift_y=v.get('shift',(0,0)); K.CD.dof.use_dof=bool(cam['foc'])
    if cam['foc']: K.CD.dof.focus_distance=cam['foc']; K.CD.dof.aperture_fstop=cam['fs']
    r=S.render; r.resolution_x,r.resolution_y,r.resolution_percentage=W,H,100
    if crop: r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=crop
    else: r.use_border=False
    if hasattr(P,'pre'): P.pre(K,view)
    t=time.time(); r.filepath=os.path.abspath(out)+'.exr'; bpy.ops.render.render(write_still=True); img,Z=load(out+'.exr'); print(piece,view,W,H,spp,'%.0fs'%(time.time()-t),flush=True)
    lk=dict(P.look(view)); o=grade(img,Z,lk,full=H); cv2.imwrite(out,o[...,::-1]); 
    if not os.environ.get('KEEP'): os.remove(out+'.exr')
    return o
def strip(piece,view,W,H,spp,i,n,out,ov=48):
    """strip i of n, with an overlap so the denoiser has context; joined by join()"""
    a,b=round(H*i/n),round(H*(i+1)/n); a0,b0=max(0,a-ov),min(H,b+ov); os.environ['KEEP']='1'; run(piece,view,W,H,spp,out,(0,1,1-b0/H,1-a0/H)); os.remove(out)
def join(piece,view,W,H,n,folder,out,ov=48):
    P=importlib.import_module(piece); F=np.zeros((H,W,3),'f4')
    for i in range(n):
        a,b=round(H*i/n),round(H*(i+1)/n); a0,b0=max(0,a-ov),min(H,b+ov); s,_=load(f'{folder}/{piece}_{view}_{i:02d}.png.exr'); s=s[:b0-a0]; w=np.ones(b0-a0,'f4')
        if a>0: w[:2*ov]=np.linspace(0,1,2*ov)
        if b<H: w[-2*ov:]=np.linspace(1,0,2*ov)
        F[a0:b0][:len(s)]+=s[:,:W]*w[:len(s),None,None]
    np.save(out+'.npy',F.astype('f2')); o=grade(F,None,dict(P.look(view)),full=H); save(out,o); return o
def save(out,o):
    from PIL import Image,ImageCms
    Image.fromarray(o).save(out,icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes(),compress_level=6)
if __name__=='__main__' and sys.argv[1]=='strip': strip(sys.argv[2],sys.argv[3],*map(int,sys.argv[4:9]),sys.argv[9]); sys.exit()
if __name__=='__main__' and sys.argv[1]=='join': join(sys.argv[2],sys.argv[3],*map(int,sys.argv[4:7]),sys.argv[7],sys.argv[8]); sys.exit()
if __name__=='__main__':
    a=sys.argv; views=a[2].split(',')
    for v in views: run(a[1],v,int(a[3]),int(a[4]),int(a[5]),a[6].replace('%',v),tuple(map(float,a[7:11])) if len(a)>10 else None)

import numpy as np,cv2,OpenEXR,sys,glob,PyOpenColorIO as OCIO,bpy,os
sys.argv=sys.argv
cf=OCIO.Config.CreateFromFile(os.path.join(os.path.dirname(bpy.__file__),'5.3/datafiles/colormanagement/config.ocio') if os.path.exists(os.path.join(os.path.dirname(bpy.__file__),'5.3/datafiles/colormanagement/config.ocio')) else bpy.utils.system_resource('DATAFILES',path='colormanagement')+'/config.ocio')
P=cf.getProcessor(OCIO.DisplayViewTransform(src='Linear Rec.709',display='sRGB',view='AgX')).getDefaultCPUProcessor()
def exr(p):
    c={}
    for part in OpenEXR.File(p,separate_channels=True).parts:
        for k,v in part.channels.items(): c[k]=np.asarray(v.pixels,np.float32)
    f=lambda s:next(v for k,v in c.items() if k.endswith(s)); z=next((v for k,v in c.items() if k.endswith('Depth.Z') or k.endswith('Depth.V')),None)
    return np.stack([f('Combined.R'),f('Combined.G'),f('Combined.B')],-1),z
def bloom(x,s=1.):
    H,W=x.shape[:2]; q=cv2.resize(np.minimum(x,40),(W//2,H//2),interpolation=cv2.INTER_AREA); o=np.zeros_like(q)
    for sg,w in((.0025,.06),(.010,.030),(.032,.018),(.09,.012)): o+=w*cv2.GaussianBlur(q,(0,0),max(.6,sg*H/2))
    return x*(1-.07*s)+cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR)*s
def grade(x,z,ex,fog=None,grain=0,n=0,bl=1.):
    x=np.nan_to_num(np.maximum(x,0))
    if fog and z is not None:
        k=1-np.exp(-np.clip(z,0,3000)*fog[0]); k=np.where(z>15000,0,k*.92).astype(np.float32); k=np.minimum(k,cv2.GaussianBlur(cv2.erode(k,np.ones((3,3),np.uint8)),(0,0),.8)+.02)[...,None]; x=x*(1-k)+np.array(fog[1],np.float32)*k
    x=bloom(x,bl)*2.**ex; H,W=x.shape[:2]; yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j].astype(np.float32); x=x*(1-.26*np.clip(xx**2*.5+yy**2*.7,0,1.3)**1.3)[...,None]
    o=x.astype(np.float32).copy(order='C'); P.applyRGB(o); o=np.clip(o,0,1); g=o**1.12; o=g+(g*g*(3-2*g)-g)*.45; l=o@np.array([.2126,.7152,.0722],np.float32); o=l[...,None]+(o-l[...,None])*1.12
    return np.clip(o,0,1)
if __name__=='__main__':
    import shots as S
    I=[]
    for p in sys.argv[2:]:
        n=os.path.basename(p).rsplit('_',1)[0]; x,z=exr(p); o=(grade(x,z,S.R[n].ex,S.R[n].fog)*255).astype(np.uint8)[...,::-1].copy(); cv2.putText(o,os.path.basename(p)[:-4],(6,18),0,.5,(0,255,255),1); I.append(cv2.resize(o,(300,533),interpolation=cv2.INTER_AREA))
    c=6
    while len(I)%c: I.append(np.zeros_like(I[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))

import cv2, numpy as np
f=cv2.imread('f_122k.png').astype(np.float32)/255; sky=cv2.imread('f_119.5.jpg').astype(np.float32)/255
def comp(W,H,s,cx,top,name,skyimg):
    # base: the film's own storm sky, dark
    b=cv2.resize(skyimg,(W,H),interpolation=cv2.INTER_CUBIC); b=cv2.GaussianBlur(b,(0,0),3)*.62
    h,w=int(1920*s),int(1080*s); im=cv2.resize(f,(w,h),interpolation=cv2.INTER_LANCZOS4 if s>1 else cv2.INTER_AREA)
    x0=int(cx-w/2); y0=int(top-.055*h)
    can=np.zeros((H,W,3),np.float32); m=np.zeros((H,W),np.float32)
    xs,ys=max(0,x0),max(0,y0); xe,ye=min(W,x0+w),min(H,y0+h)
    can[ys:ye,xs:xe]=im[ys-y0:ye-y0,xs-x0:xe-x0]
    X=(np.arange(w)/w)[None]; Y=(np.arange(h)/h)[:,None]
    sm=lambda a,b,v:(lambda q:q*q*(3-2*q))(np.clip((v-a)/(b-a),0,1))
    # feather only where the side of the source frame shows inside the canvas
    P=[(.525,-.01),(.548,-.01),(.552,.095),(.60,.108),(.625,.135),(.625,.162),(.665,.176),(.80,.215),(.915,.275),(.925,.305),(.89,.315),(.885,.56),(.97,.625),(1.05,.64),(1.05,1.05),(-.05,1.05),(-.05,.64),(.10,.625),(.185,.56),(.18,.315),(.145,.305),(.155,.275),(.27,.215),(.405,.176),(.445,.162),(.445,.135),(.47,.108),(.52,.095)]
    mm=np.zeros((h,w),np.float32); cv2.fillPoly(mm,[np.int32([(x*w,y*h) for x,y in P])],1.); mm=cv2.GaussianBlur(cv2.dilate(mm,np.ones((int(.012*w)|1,)*2)),(0,0),.014*w)
    if x0>-.05*w: mm=mm*sm(0,.20,X)
    if x0+w<W+.05*w: mm=mm*(1-sm(.80,1,X))
    m[ys:ye,xs:xe]=mm[ys-y0:ye-y0,xs-x0:xe-x0]; m=m[...,None]
    o=b*(1-m)+can*m
    # grade: lift the lit part, gold it, keep blacks
    lum=o.mean(2,keepdims=True); lit=np.clip((lum-.12)/.5,0,1)
    o=o*(1+.28*lit); o[...,0:1]*=(1-.10*lit); o[...,2:3]*=(1+.05*lit)
    # glow from the lamp, screened
    lx=x0+.532*w; ly=y0+.415*h; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt((xx-lx)**2+(yy-ly)**2)/w
    g=.34*np.exp(-(r/.20)**2)+.20*np.exp(-(r/.55)**2)
    glow=g[...,None]*np.array([.36,.70,1.0],np.float32)
    # the keeper and ironwork stay dark in front of the glow
    keep=np.clip(lum/.16,.18,1); keep=cv2.GaussianBlur(keep[...,0],(0,0),1.5)[...,None]
    o=1-(1-np.clip(o,0,1))*(1-np.clip(glow*(keep+(.75-keep)*sm(.30,.62,r)[...,None]),0,1))
    v=1-.35*sm(.55,1.1,np.sqrt(((xx-W/2)/W)**2+((yy-H/2)/H)**2)*1.4)[...,None]
    cv2.imwrite(name,(np.clip(o*v,0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,96])
sk=sky[0:300]
comp(1080,1920,.755,512,772,'bg_v.jpg',cv2.resize(np.concatenate([sk,sk[::-1]]),(1080,1300)))
comp(1920,1080,.70,1462,18,'bg_h.jpg',sk)

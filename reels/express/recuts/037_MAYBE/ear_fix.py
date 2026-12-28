import cv2,numpy as np,glob
F=sorted(glob.glob('fr/*.png'))
# frame: tip, hair-top, base
K={51:[(702,112),(698,92),(697,160)],53:[(709,103),(701,92),(700,165)],56:[(737,108),(720,84),(726,170)],60:[(766,112),(748,100),(754,176)],65:[(828,87),(784,98),(798,190)],
70:[(862,83),(806,99),(834,186)],76:[(904,79),(842,105),(876,185)],82:[(946,79),(883,121),(918,196)],88:[(985,92),(916,139),(953,212)],
94:[(1017,109),(952,162),(985,228)],100:[(1042,135),(977,189),(1012,262)],106:[(1067,166),(1000,218),(1036,290)],110:[(1082,193),(1013,245),(1050,308)],
113:[(1094,214),(1025,265),(1063,322)],115:[(1102,226),(1030,270),(1073,330)]}
ks=sorted(K);A=np.array([K[k] for k in ks],float)
def at(i): return np.stack([[np.interp(i,ks,A[:,p,c]) for c in (0,1)] for p in range(3)])
out=[]
for i,f in enumerate(F):
    im=cv2.imread(f)
    if 51<=i<=115:
        tip,top,base=at(i);h,w=im.shape[:2]
        x0=int(top[0]-90);x1=min(w,int(tip[0]+110));y0=max(0,int(min(tip[1],top[1])-70));y1=int(base[1]+40)
        R=im[y0:y1,x0:x1].astype(np.float32);H,W=R.shape[:2]
        yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
        d=base-top;n=np.array([d[1],-d[0]])/np.hypot(*d)      # points to the right (ear side)
        sd=(xx-top[0])*n[0]+(yy-top[1])*n[1]
        g=16*(1-0) # grow
        out_tip=tip+np.array([24,-20]);poly=np.array([top-n*16+[0,-12],top+[2,-20],out_tip+[-26,0],out_tip,out_tip+[4,16],base+n*(9 if i<72 else 16)+[0,-6 if i<72 else 4],base-n*12+[0,-4 if i<72 else 6]])
        m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[np.round((poly-[x0,y0])*8).astype(np.int32)],1.0,cv2.LINE_AA,3)
        # sky model
        b,gc,r=[R[...,c] for c in range(3)]
        sky=(b-r>4)&(r>140)&(m<.01)
        sky=cv2.erode(sky.astype(np.uint8),np.ones((7,7)))>0
        X=np.stack([np.ones_like(xx),(xx-top[0])/100,(yy-top[1])/100],-1)
        S=np.zeros_like(R)
        for c in range(3):
            co=np.linalg.lstsq(X[sky],R[...,c][sky],rcond=None)[0];S[...,c]=X@co
        a=np.clip((128-r)/(128-62),0,1)                       # hair in front
        lim=np.clip((13-sd)/6,0,1);a=a*lim                      # hair only near the forelock edge
        # pixels already sky stay untouched
        isky=np.clip(1-np.abs(R-S).max(-1)/4,0,1)[...,None]
        Lh=np.minimum(R.min(-1,keepdims=True)*1.0+6,52)*np.array([1.0,.97,1.0],np.float32)
        new=a[...,None]*Lh+(1-a[...,None])*S
        new=isky*R+(1-isky)*new
        M=cv2.GaussianBlur(m,(0,0),1.6)[...,None]
        im[y0:y1,x0:x1]=np.clip(R*(1-M)+new*M,0,255).astype(np.uint8)
    cv2.imwrite('fx/%03d.png'%(i+1),im);out.append(im)
T=[]
for i in [52,54,56,60,65,70,76,82,88,94,100,106,110,113,115]: T.append(out[i][0:420,560:1080])
cv2.imwrite('t.jpg',np.vstack([np.hstack(T[k:k+5]) for k in range(0,15,5)]))

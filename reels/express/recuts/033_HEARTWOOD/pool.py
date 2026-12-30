import cv2,numpy as np
W,H=1080,1920
S=cv2.resize(cv2.imread('NDCH_039_clip02.jpg'),(W,H))
P=np.array([(190,212),(260,210),(345,218),(420,256),(458,310),(482,370),(507,430),(517,505),(474,592),(444,662),(388,738),(352,774),(310,780),(250,754),(198,704),(148,642),(108,594),(56,544),(36,480),(56,400),(88,330),(128,280),(168,230)],np.int32)*2
m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[P],255)
def grade(f):   # house palette: kill the blue and green, keep warm bark
    f=f.astype(np.float32)/255;g=f@np.array([.114,.587,.299],np.float32);g=g[...,None]
    warm=np.clip((f[...,2:]-f[...,:1])*3,0,1);green=np.clip((f[...,1:2]-f[...,2:])*8,0,1)
    f=g+(f-g)*(.20+.70*warm)*(1-.85*green);f*=np.array([.90,.97,1.05],np.float32);return np.clip(f*255,0,255)
# clean water: rings taken out, the sky and branches kept soft
q=cv2.resize(S,(270,480),interpolation=3);qm=cv2.resize(m,(270,480));fill=cv2.inpaint(q,255-cv2.erode(qm,np.ones((7,7),np.uint8)),3,cv2.INPAINT_TELEA)
k=fill
for z in(19,15,11):k=cv2.medianBlur(k,z)
SKY=cv2.resize(cv2.GaussianBlur(k,(0,0),1.6),(W,H),interpolation=cv2.INTER_CUBIC)
SKY=grade(SKY)/255;SKY=np.clip(SKY**1.45*1.12,0,1)*255
LAND=grade(S)
soft=cv2.GaussianBlur(cv2.erode(m,np.ones((21,21),np.uint8)),(0,0),9).astype(np.float32)/255
inner=cv2.distanceTransform(m,cv2.DIST_L2,5);SHORE=np.clip(inner/70,0,1).astype(np.float32)
yy,xx=np.mgrid[0:H//2,0:W//2].astype(np.float32);yy*=2;xx*=2
def water(rings,strength=1.):
    """rings: (cx,cy,age,amp[,frozen]) ; returns the pool with ripples"""
    gx=np.zeros((H//2,W//2),np.float32);gy=gx.copy();foam=gx.copy()
    for r in rings:
        cx,cy,a,A=r[:4]
        if a<0:continue
        dx,dy=xx-cx,(yy-cy)*1.06;d=np.sqrt(dx*dx+dy*dy)+1e-3;R=330*a/(1+.18*a);w=16+30*a
        z=d-R;env=np.exp(-(z/w)**2)*np.exp(-a*.85)*np.clip(a*9,0,1)*A
        tail=np.exp(-np.clip(-z,0,9e9)/(60+90*a))*(z<0)*np.exp(-a*1.3)*A*.45*np.clip(a*9,0,1)
        lam=26+16*a;s=np.sin(2*np.pi*z/lam);dh=env*np.cos(2*np.pi*z/(lam*1.9))+tail*s
        gx+=dh*dx/d;gy+=dh*dy/d
        if a<.16:foam+=np.exp(-(d/(10+90*a))**2)*(1-a/.16)*A
    gx=cv2.resize(gx,(W,H),interpolation=cv2.INTER_LINEAR);gy=cv2.resize(gy,(W,H),interpolation=cv2.INTER_LINEAR)
    X=np.tile(np.arange(W,dtype=np.float32),(H,1));Y=np.repeat(np.arange(H,dtype=np.float32)[:,None],W,1)
    f=cv2.remap(SKY.astype(np.float32),X+gx*95,Y+gy*95-0,1,borderMode=1)
    l=(-.35*gx-.94*gy)*SHORE                                # light comes low from the top
    f*=(1-np.clip(-l*.9,0,.7))[...,None]
    sp=np.clip(l-.10,0,2)**1.25;f+=sp[...,None]*np.array([95,165,225],np.float32)*1.5*strength
    if foam.any():f+=cv2.resize(foam,(W,H))[...,None]*np.array([120,190,235],np.float32)
    f*=(.35+.65*SHORE)[...,None]
    a=soft[...,None];return np.clip(LAND*(1-a)+f*a,0,255).astype(np.uint8)
if __name__=='__main__':
    T=[[],[(560,860,.05,1)],[(560,860,.35,1)],[(560,860,.9,1)],[(560,860,1.0,1),(420,1100,.4,1),(700,700,.6,1),(640,1200,.15,1),(480,620,.8,1)]]
    cv2.imwrite('poolt.jpg',np.hstack([cv2.resize(water(r),(432,768),interpolation=3) for r in T]))

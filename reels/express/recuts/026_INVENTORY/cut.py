import sys;sys.path.insert(0,'..')
from lib import *
from tl import *
P='NDCH_032_INVENTORY_';C={i:rd(P+f'stem_clip0{i}.mp4') for i in range(1,6)}
ST=lambda n:cv2.imread(P+f'still_{n}.png')
A3=ST('clip03_v1');B3=ST('clip03_v2')
OFF=K(4)
def pool(cx,cy,rx,ry,soft=1.):                   # screen space, 270x480
    return np.exp(-(((gx-cx)/rx)**2+((gy-cy)/ry)**2)**soft)
def glare(f,k):
    if k<=0:return f
    g=f.astype(np.float32);bl=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(270,480),interpolation=3),(0,0),16),(W,H));return np.clip(g*(1+.55*k)+bl*.85*k,0,255).astype(np.uint8)
def sun(t):
    q=e(t/OFF);z=1.95-.62*q;cy=430+560*q;f=cam(clip(C,1,1+t),z,540,cy)
    if t>=OFF:return f
    return glare(f,.34-.16*q)
def out_(t):                                     # the light dies; the slit in the door is what is left
    u=t-OFF;z=1.33+.42*u;a=cam(clip(C,1,1+t),z,540,990);d=cam(clip(C,2,1+t),z,540,990);k=float(np.exp(-u*9));f=cv2.addWeighted(a,k,d,1-k,0);return light(f,np.clip(k+.15+.95*pool(135,188,34,95),0,1.1))
def seek(t):
    u=t-K(7);q=e(u/2.3);f=cam(A3,1.85-.72*out(u/2.3),575,1010);return light(f,np.clip(.02+1.08*e(u/1.1)*pool(135,235,34+120*e((u-.3)/1.7),150,1.3),0,1.1))
CX,RR=583,262
def open_door(q):                                # both leaves swing in, light comes through
    h,w=A3.shape[:2];x=np.arange(w,dtype=np.float32);d=x-CX;w0,w1=24.,24.+104*q;a=np.abs(d);s=np.where(a<w1,a*w0/w1,np.where(a<RR,w0+(a-w1)*(RR-w0)/(RR-w1),a));mx=CX+np.sign(d)*s
    return cv2.remap(A3,np.tile(mx,(h,1)).astype(np.float32),np.tile(np.arange(h,dtype=np.float32)[:,None],(1,w)),1)
def door(t):
    u=t-K(26);q=e((u-.85)/1.25);f=cam(open_door(q),1.62+.12*u,CX*W/A3.shape[1],830);f=light(f,np.clip(.10+1.0*pool(135,240,52+70*q,230,1.2),0,1.12));return glare(f,.20*q)
def cup(t):
    u=t-K(19.7);s=.15+.58*u;x=408-54*s;y=1470+66*s;f=cam(clip(C,3,s),2.75+.10*u,x+35,y-110);return light(f,np.clip(.05+1.25*e(u/.4)*pool(128,265,72,120,1.2),0,1.3))
def coat(t):
    u=t-K(13.5);f=cam(B3,2.55+.10*u,232,1262);x=40+110*e(u/1.5);return light(f,np.clip(.06+1.22*pool(x,230,70,170,1.1),0,1.28))
def day(t):
    u=t-K(36);f=cam(clip(C,1,3+u),1.02+.04*u,540,960);return glare(cv2.addWeighted(sat(f,.7),1,np.full_like(f,(0,3,8)),1,0),.12+1.0*e(u/1.3))
def after(t):
    u=t-K(32);f=cam(clip(C,4,.2+.55*u),1.50+.05*u,470,840);return light(f,np.clip(1.0*(.25+.9*pool(150,215,80,190)),0,1.1))
def count(t):
    u=t-K(39.6);f=cam(A3,1.03+.03*u,545,965);m=np.full((480,270),.025,np.float32)
    for a,(x,y,rx,ry) in CNT:
        if t>=a:m=np.maximum(m,1.2*out((t-a)/.12)*pool(x,y,rx,ry,1.5))
    return light(f,m)
def go(t):
    u=(t-K(44.4))/(END-K(44.4));q=e(u)**1.3;f=cam(clip(C,4,1.9+2.3*u),1.55*np.exp(q*1.35),540+64*q,860-60*q);return glare(light(f,np.clip(.45+.75*pool(138,225,90,240)+.4*q,0,1.3)),1.5*e((u-.62)/.38))
SH=[(0,sun),(OFF,out_),(K(7),seek),(K(13.5),coat),(K(19.7),cup),(K(26),door),(K(32),after),(K(36),day),(K(39.6),count),(K(44.4),go)]
_s=np.clip((gy-285)/110,0,1);SC=np.clip(cv2.resize(np.dstack([1-.38*_s*_s*(3-2*_s)]*3).astype(np.float32),(W,H))*255,0,255).astype(np.uint8)
def frame(t,n):
    i=max(k for k,s in enumerate(SH) if t>=s[0]-1e-6);f=SH[i][1](t);return finish(f,n,SC if t<K(45.4) else np.maximum(SC,int(255*e((t-K(45.4))/.5))))
if __name__=='__main__':run(frame,END,sys.argv[1:],'plate')

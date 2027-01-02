import sys;sys.path.insert(0,'..')
from lib import *
from tl import *
P='NDCH_032_INVENTORY_';C={i:rd(P+f'stem_clip0{i}.mp4') for i in range(1,6)}
ST=lambda n:cv2.imread(P+f'still_{n}.png')
import os
G='/home/claude/work/re/gen/'
def newclip(k,take):
    v=G+f'ndch_vid_{k}.mp4';w=G+f'wan_{k}_take{take}.mp4';return (rd(v),24.,1) if os.path.exists(v) else (rd(w),16.,0)
C[9],FPS,VEO=newclip('inv',1)
A3=ST('clip03_v1');B3=ST('clip03_v2')
OFF=K(4)
def pool(cx,cy,rx,ry,soft=1.):                   # screen space, 270x480
    return np.exp(-(((gx-cx)/rx)**2+((gy-cy)/ry)**2)**soft)
def glare(f,k):
    if k<=0:return f
    g=f.astype(np.float32);bl=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(270,480),interpolation=3),(0,0),16),(W,H));return np.clip(g*(1+.55*k)+bl*.85*k,0,255).astype(np.uint8)
def sun(t):
    q=e(t/OFF);z=1.95-.62*q;cy=430+560*q;f=cam(clip(C,1,1+t)[:,::-1],z,540,cy)
    if t>=OFF:return f
    return glare(f,.34-.16*q)
def out_(t):                                     # the light dies; the slit in the door is what is left
    u=t-OFF;z=1.33+.42*u;a=cam(clip(C,1,1+t)[:,::-1],z,540,990);d=cam(clip(C,2,1+t)[:,::-1],z,540,990);k=float(np.exp(-u*9));f=cv2.addWeighted(a,k,d,1-k,0);return light(f,np.clip(k+.15+.95*pool(135,188,34,95),0,1.1))
def seek(t):
    u=t-K(7);q=e(u/2.3);f=cam(A3,1.85-.72*out(u/2.3),575,1010);return light(f,np.clip(.06+1.04*e((u+.35)/1.0)*pool(135,235,34+120*e((u-.3)/1.7),150,1.3),0,1.1))
CX,RR=583,262
def open_door(q):                                # both leaves swing in, light comes through
    h,w=A3.shape[:2];x=np.arange(w,dtype=np.float32);d=x-CX;w0,w1=24.,24.+104*q;a=np.abs(d);s=np.where(a<w1,a*w0/w1,np.where(a<RR,w0+(a-w1)*(RR-w0)/(RR-w1),a));mx=CX+np.sign(d)*s
    return cv2.remap(A3,np.tile(mx,(h,1)).astype(np.float32),np.tile(np.arange(h,dtype=np.float32)[:,None],(1,w)),1)
DOOR=cv2.imread(G+'ndch_gen_door.png');_dl=np.clip((DOOR.astype(np.float32).max(2)-95)/110,0,1)[...,None]
def held(k):                                     # the light in the gap breathes up, nothing else changes
    f=DOOR.astype(np.float32);return np.clip(f*(1+.55*k*_dl)+cv2.GaussianBlur(f*_dl,(0,0),34)*.9*k,0,255).astype(np.uint8)
def door(t):                                     # it was closing; a hand would not let it
    u=t-K(26);q=e((u-.35)/1.9);return cam(held(.25+.75*q),1.62-.30*q+.02*u,455+20*q,700+90*q)
def cup(t):                                      # a hand leaves it there and is gone before you can thank it
    u=t-K(19.7);f=cam(clip(C,9,(.2+1.5*u) if VEO else .35+1.05*u,FPS),1.16+.06*u,560,1130);return light(f,np.clip(.08+1.1*e(u/.35)*pool(140,290,140,230,1.3),0,1.1))
HELD=cv2.imread(G+'ndch_gen_inv2.png')
def coat(t):                                     # the chair, then the hand that was under his arm
    u=t-K(13.5);q=e((u-.55)/1.35);f=cam(HELD,1.95-.10*q+.035*u,455-35*q,1075-420*q+5*np.sin(u*1.7));k=e((u+.1)/.25)
    return light(f,np.clip(.05+k*(.30+1.0*pool(135,235,125,200,1.2)),0,1.15))
def wide(t):                                     # all of it: the doors go all the way
    u=t-K(36);q=.34+.46*e(u/1.35);f=cam(open_door(q),1.34-.10*e(u/1.5),CX*W/A3.shape[1],900);f=light(f,np.clip(.20+1.0*pool(135,235,80+110*q,260,1.1),0,1.12));return glare(f,.10+.95*e(u/1.35))
def after(t):
    u=t-K(32);f=cam(clip(C,4,.2+.55*u),1.50+.05*u,470,840);return light(f,np.clip(1.0*(.25+.9*pool(150,215,80,190)),0,1.1))
def count(t):                                    # one, two, three: the hands again, then what they left
    u=t-K(39.6)
    if t<CNT[0][0]:return light(cam(HELD,1.9,420,655),np.full((480,270),.10*e(u/.3),np.float32))
    if t<CNT[1][0]:v=t-CNT[0][0];return cam(HELD,1.98+.10*v,420,655)
    if t<CNT[2][0]:v=t-CNT[1][0];return light(cam(clip(C,9,(.5+1.0*v) if VEO else .55+.9*v,FPS),1.75+.10*v,500,1130),np.full((480,270),1.12,np.float32))
    if t<18.42:v=t-CNT[2][0];return cam(held(.9),1.85+.10*v,455,690)
    v=t-18.42;f=cam(A3,1.03+.03*v,545,965);m=np.full((480,270),.12,np.float32)
    for _,(x,y,rx,ry) in CNT:m=np.maximum(m,1.2*pool(x,y,rx,ry,1.5))
    return light(f,m)
def back(t):                                     # the opening, walked backwards: the dark gives way to the light everyone wanted
    u=t-BACK;r=END-t;q=e(u/(END-BACK-.25));f=cam(clip(C,1,1+.8*r)[:,::-1],1.95-.50*e(r/2.2),540,430+470*e(r/2.2));m=.05+.95*pool(135,188,34+300*q**2,95+420*q**2)*(.25+.75*e(u/.5))
    return glare(light(f,np.clip(m+.0,0,1.0)),.34*q**3)
SH=[(0,sun),(OFF,out_),(K(7),seek),(K(13.5),coat),(K(19.7),cup),(K(26),door),(K(32),after),(K(36),wide),(K(39.6),count),(BACK,back)]
_s=np.clip((gy-285)/110,0,1);SC=np.clip(cv2.resize(np.dstack([1-.38*_s*_s*(3-2*_s)]*3).astype(np.float32),(W,H))*255,0,255).astype(np.uint8)
def frame(t,n):
    i=max(k for k,s in enumerate(SH) if t>=s[0]-1e-6);f=SH[i][1](t);return finish(f,n,SC)
if __name__=='__main__':run(frame,END,sys.argv[1:],'plate')

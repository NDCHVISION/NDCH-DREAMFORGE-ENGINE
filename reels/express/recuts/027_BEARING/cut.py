import sys;sys.path.insert(0,'..')
from lib import *
from tl import *
P='NDCH_033_BEARING_';C={i:rd(P+f'stem_clip0{i}.mp4') for i in range(1,6)}
ST=lambda n:cv2.imread(P+f'still_{n}.png')
import os
G='/home/claude/work/re/gen/'
def newclip(k,take):
    v=G+f'ndch_vid_{k}.mp4';w=G+f'wan_{k}_take{take}.mp4';return (rd(v),24.,1) if os.path.exists(v) else (rd(w),16.,0)
C[9],FPS,VEO=newclip('bear',1)
TAG=ST('clip01_v1');LAMP=ST('clip03_v1');HAND=ST('clip04_v2')
JX,JY=540,1060                                   # where the chain is joined
def glow(f,cx,cy,r,a,col=(60,150,255)):
    m=np.exp(-(((gx*4-cx)/r)**2+((gy*4-cy)/(r*1.15))**2))*a;m=cv2.resize(m.astype(np.float32),(W,H))[...,None];return np.clip(f+m*np.float32(col),0,255).astype(np.uint8)
def rew(t0,s0,s1,d,z0,z1,cx=JX,cy=JY,rot=0):     # the broken chain puts itself back together
    def g(t):
        u=np.clip((t-t0)/d,0,1);v=1-(1-u)**1.7;s=s0+(s1-s0)*v;o=max(0,t-t0-d)
        f=cam(clip(C,3,s),z0+(z1-z0)*e(u)+.03*o,cx,cy,rot*(1-e(u)))
        return glow(f,540+(JX-cx)*z1,960+(JY-cy)*z1,120,.55*np.exp(-o*3.2)*(u>=1))
    return g
def tag(t):u=t-K(2);return cam(TAG,1.75+.22*u,500-10*u,1080+20*u,-4+2.2*u)
def scratch(t):u=t-K(3.85);return cam(TAG,3.55+.16*u,575,1122,5-2*u)
def drag(t):u=t-K(1.55);return cam(clip(C,1,3.1-1.35*u),1.30+.06*u,470,1000,-2)
def links(t):u=t-K(5.85);return cam(TAG,3.0+.10*u,690-95*u,690+190*u,-8+3*u)
def drop(t):u=t-K(7);return cam(clip(C,1,.05+3.2*out(u/1.25)),1.55+.10*u,520,1010+50*u,2)
def empty(t):                                    # nothing comes: the light sinks while it waits for an answer
    u=t-K(8.6);f=cam(clip(C,2,1+.8*u),1.10+.05*u,540,1120);q=e(u/2.6);return light(f,np.clip((1-.62*q)+.5*q*np.exp(-((gx-135)/52)**2-((gy-285)/62)**2),0,1.05))
def lamp(t):u=t-K(11.6);return light(cam(LAMP,2.35+.10*u,540,420,.8*np.sin(u*2.1)),.80+.10*np.sin(t*9)*np.exp(-u))
def taut(t):
    u=t-K(13);return glow(cam(clip(C,3,.02+.34*u),2.15+.42*e(u/1.8),JX,JY-8,1.5*np.sin(t*31)*e((u-.9)/.9)*.35),540,1000,90+40*u,.16+.14*np.sin(t*23)*e((u-.6)/1))
def snap(t):
    u=t-SNAP;s=.69+(.72*u if u<.34 else .245+(u-.34)*1.15);k=np.exp(-u*7);z=2.30-.98*out(u/.85)
    f=cam(clip(C,3,s),z,JX+16*k*np.sin(u*70),JY-40*e(u/.9)+12*k*np.cos(u*63),1.4*k*np.sin(u*52));return glow(f,540,1000,260,.9*np.exp(-u*11))
def swing(t):                                    # the lantern swings, and its light goes with it
    u=t-K(17.3);f=cam(clip(C,3,1.62+1.0*u),2.05+.06*u,540,470);x=135+46*np.sin(u*3.3+.6);return light(f,.42+.78*np.exp(-((gx-x)/62)**2-((gy-205)/150)**2))
def hand0(t):u=t-K(19);return cam(HAND,2.05+.07*u,700-12*u,1250-14*u,2-1.1*u)
def hand1(t):u=t-K(20.3);return cam(clip(C,4,.25+1.05*u),1.62+.06*u,560,760)
def grip(t):u=t-K(21.95);return cam(clip(C,4,1.35+.62*u),2.10+.09*u,500,700,-2)
def turn(t):u=t-K(24);return cam(clip(C,4,2.55+1.10*u),1.42-.02*u,560,780)
def take(t):                                     # he pulls it out of the break and it lies where he puts it
    u=t-K(24.6);return cam(clip(C,9,(.35+1.30*u) if VEO else .50+.10*min(u,.60)+1.42*max(0,u-.60),FPS),1.10+.05*u,560,960)
def road(t):                                     # what he chose: the break is still there, the chain goes another way
    u=t-K(28.6);return cam(clip(C,5,.3+1.2*u),1.26+.26*e(u/4.2),540,1150-110*e(u/4.2))
LN=clip(C,9,.56+1.42*(K(28.6)-K(24.6)-.60),FPS);LN=cv2.resize(LN,(W,H),interpolation=cv2.INTER_LANCZOS4);LN=cv2.addWeighted(LN,1.5,cv2.GaussianBlur(LN,(0,0),2.2),-.5,0)
def line(t):                                     # two lines leave one point: the break, and where he took it
    u=t-K(28.6);f=cam(LN,1.42-.30*out(u/(K(33.2)-K(28.6))),430+110*out(u/3.8),860+100*out(u/3.8),-3+3*out(u/3.8));x=60+120*e(u/3.4);return light(f,np.clip(.50+.75*pool2(x,150+40*u,110,190),0,1.2))
def back(t):                                     # what broke lies there, barely stirring; it picks up speed only as the reel begins again
    r=END-t;f=cam(clip(C,3,1.02+.34*np.tanh(.75*r/.34)),1.95-.07*r,JX,JY);k=e((t-BACK)/.4)
    return f if k>=1 else cv2.addWeighted(line(t),1-k,f,k,0)
pool2=lambda x,y,a,c:np.exp(-((gx-x)/a)**2-((gy-y)/c)**2)
SH=[(0,rew(0,1.02,.60,.95,1.95,2.30)),(K(1.55),drag),(K(3.85),scratch),(K(5.85),links),(K(7),drop),(K(8.6),empty),(K(11.6),lamp),(K(13),taut),(SNAP,snap),(K(17.3),swing),(K(19),hand0),(K(20.3),hand1),(K(21.95),grip),(K(24.6),take),(K(28.6),line),(BACK,back)]
SC=scrim(342,.26)
lut=np.zeros((256,1,3),np.uint8);_x=np.arange(256)/255;_c=np.clip(_x+.075*np.sin(2*np.pi*(_x-.5)),0,1)
for ch,g in enumerate((1.0,1.0,.98)):lut[:,0,ch]=np.clip(_c**g*255,0,255)
def frame(t,n):
    i=max(k for k,s in enumerate(SH) if t>=s[0]-1e-6);f=SH[i][1](t);return finish(cv2.LUT(sat(f,.95),lut),n,SC)
if __name__=='__main__':run(frame,END,sys.argv[1:],'plate')

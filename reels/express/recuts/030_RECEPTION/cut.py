import sys
from lib import *
from tl import *
P='/home/claude/rec2/w/';C={i:rd(P+f'c{i}.mp4') for i in range(1,6)}
ST={i:cv2.resize(cv2.imread(P+f's{i}.jpg'),(W,H),interpolation=cv2.INTER_AREA) for i in range(1,6)}
up=lambda f:cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC)
ez=lambda a,c,q:float(np.exp(np.log(a)+(np.log(c)-np.log(a))*q))
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def under(f,y,x0,x1,lv,foot=None,fk=1.):
    """warm light through the gap under the closed door, and whoever is standing in it"""
    if lv<=.003:return f
    a,z=int(y-16),min(H,int(y+150));g=XX[a:z];v=YY[a:z]
    d=np.clip((g-x0)/22,0,1)*np.clip((x1-g)/16,0,1);line=np.exp(-((v-y)/5.0)**2)*d
    dy=np.clip(v-y,0,999);sp=dy*.35;ds=np.clip((g-x0+sp)/40,0,1)*np.clip((x1+6-g)/18,0,1);spill=np.exp(-dy/62)*(v>y-1)*ds*.80
    if foot is not None:
        s=0
        for o in(-34,34):s=s+np.exp(-((g-foot-o-dy*.10*np.sign(o))/(20+dy*.10))**4)
        s=1-np.clip(s,0,1)*.97*fk;line=line*s;spill=spill*s
    e_=(line*1.6+spill)[...,None]*np.float32([84,168,255])*lv;f=f.copy();f[a:z]=np.clip(f[a:z]+e_,0,255).astype(np.uint8);return f
def pool(cx,cy,rx,ry,lo,hi=1.):
    rx*=1.16;ry*=1.16;lo+=.13;return lo+(hi-lo)*np.exp(-(((gx*4-cx)/rx)**2+((gy*4-cy)/ry)**2))
def cool(f,k=.62):                               # the house before it opens: cold, colour held back
    f=sat(f,k);return cv2.LUT(f,CL)
CL=np.zeros((256,1,3),np.uint8);_x=np.arange(256)/255
for ch,(g,m) in enumerate(((.84,1.10),(.91,1.05),(.96,1.00))):CL[:,0,ch]=np.clip(_x**(1.16*g)*255*m,0,255)
WL=np.zeros((256,1,3),np.uint8)
for ch,(g,m) in enumerate(((1.20,.90),(1.06,.98),(.97,1.04))):WL[:,0,ch]=np.clip(_x**(1.05*g)*255*m,0,255)
def hit(t,T):return sum(np.exp(-(t-k)/.055) for k in T if 0<=t-k<.5)
GY=1740
CA=(1.42,540,1010)                                # the opening camera; the last frame lands on it
def knock0(t):
    h=hit(t,KN[:3]);f=up(clip(C,1,.10+.62*t));q=out((t-.02)/.30);z=ez(CA[0],2.15,q)+.09*t+.06*h;f=cam(f,z,CA[1]+22*q,CA[2]+20*q+5*h)
    return light(cool(f),pool(540,960,520,720,.20,1.02))
def wide1(t):                                    # they answer: light under the door, somebody comes to it
    u=t-K(4);f=up(clip(C,1,1.0+.55*u));f=under(f,GY,283,606,1.0*out(u/.25),300+150*out(u/.9),out(u/.35))
    f=cam(f,1.30+.035*u,500,1240);return light(cool(f),pool(600,930,430,800,.20,.92)+.55*np.exp(-((gy*4-1560)/260)**2)*np.exp(-((gx*4-420)/420)**2))
def leaves(t):                                   # low: the feet turn away, the light goes out with them
    u=t-K(7.5);d=e((u-.75)/1.0);f=under(ST[1],GY,283,606,1.12*(1-.93*e((u-1.15)/.55)),450-210*d,1-.3*d)
    f=cam(f,3.9+.14*u,448,1700);return light(cool(f,.85),.50+.12*vig)
def hall(t):                                     # three different doors, each one shut
    u=t-K(13);k=min(2,int(u/(2*b)));v=u-k*2*b;q=out(v/.7)
    f=[lambda:cam(ST[3],2.5+.28*q,955,1010),lambda:cam(clip(C,2,4.0+.5*v),1.75+.2*q,560,900),lambda:cam(ST[3],2.7+.3*q,135,830)][k]()
    return light(cool(f,.55),pool(540,900,500,760,.16,.98))
def chair(t):u=t-K(19);return light(cool(cam(ST[2],2.15+.16*u,760,1400,-1+u)),pool(540,960,520,760,.18,.98))
def cup(t):u=t-K(21.5);return light(cool(cam(ST[2],3.5+.20*u,965,1165,1.5*u)),pool(600,900,520,700,.22,.98))
def prof(t):u=t-K(25);return light(cool(cam(clip(C,2,8.9+.6*u),1.62+.07*u,500,760)),pool(560,860,470,760,.15,1.18))
def fardoor(t):
    u=t-K(29);return light(cool(cam(ST[3],ez(6.4,2.3,e(u/2.3)),535+40*e(u/2.3),930-20*e(u/2.3)),.5),pool(540,900,430,640,.14,1.0))
def walk(t):u=t-K(34.5);return light(cool(cam(clip(C,3,.15+1.15*u),1.75-.10*u,690,900),.5),pool(560,900,400,700,.14,.98))
def press(t):                                    # the same knock, closer each time, and nothing gives
    u=t-K(38.5);k=min(2,int(u/(1.5*b)));v=u-k*1.5*b;h=hit(t,KN[3:]);f=cam(up(clip(C,1,.1+.5*u)),[1.75,2.5,3.35][k]+.08*h*(k+1),[600,560,520][k],[1120,1030,985][k]+7*h,[0,-1.5,2][k],[.3,.2,0][k])
    return light(cool(f,.5),pool(540,960,[560,520,500][k],740,.14,1.06))
def still(t):u=t-K(43);return light(cool(cam(ST[1],1.05+.02*u,540,960)),pool(700,1120,300,420,.10,.5))*0
def man(t):                                      # same door, same place, twenty years on
    u=t-K(44);f=clip(C,4,1.22+.42*u);z=1.0+.0*u;f=cam(f,ez(1.02,2.05,e(u/2.6)),600+60*e(u/2.6),900-300*e(u/2.6));return light(cool(f,.75),pool(560,880,430,800,.17,1.02))
def down(t):u=t-K(52);return light(cool(cam(clip(C,4,2.48+.27*u),1.72+.05*u,690,640),.75),pool(560,820,470,760,.17,1.04))
def near(t):                                     # low again: he stands there, and this time the feet stay
    u=t-K(58);f=under(ST[4],1772,287,455,1.15*e((u-.35)/1.7),225+150*out((u-.55)/1.1),e((u-.9)/.9));q=e((u-.15)/1.1);f=cam(f,ez(2.1,4.3,q),470-85*q,1560+150*q);return light(cool(f,.85),.50+.12*vig)
def eyes(t):u=t-K(64);return light(cool(cam(clip(C,4,4.72+.36*u),1.95+.06*u,690,700),.8),pool(560,800,470,760,.17,1.08))
HX,HY=318,1040
def handle(t):
    u=t-K(68);f=under(ST[4],1772,287,455,1,375);f=cam(f,3.0+.16*u,372,HY);return light(cool(f,.7),pool(430,900,430,640,.14,1.15))
M5=np.float32([[.97,0,-7],[0,.97,-5]])
def five(s):return cv2.warpAffine(up(clip(C,5,s)),M5,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def warmlight(f,cx,cy,z):                        # cold walls, warm room
    x0,x1,y0,y1=[540+(x-cx)*z for x in(296,800)]+[960+(y-cy)*z for y in(275,1712)];s=9
    m=1/(1+np.exp(-(gx*4-x0)/s))/(1+np.exp(-(x1-gx*4)/s))/(1+np.exp(-(gy*4-y0)/s))/(1+np.exp(-(y1-gy*4)/s))
    hal=np.exp(-(np.clip(x0-gx*4,0,9e9)+np.clip(gx*4-x1,0,9e9))/150)*np.exp(-np.clip(gy*4-y1,0,999)/260)
    return m,hal
def warm(f,z,cx,cy):
    c=light(cool(f,.6),np.full((480,270),.34,np.float32));m,h=warmlight(f,cx,cy,z);wm=cv2.LUT(f,WL);a=np.clip(m+.42*h,0,1);a=cv2.resize(a.astype(np.float32),(W,H))[...,None];return (c*(1-a)+wm*a).astype(np.uint8)
def opened(t):                                   # the same frame as the handle a beat ago, and the door is gone
    u=t-K(71);q=out(u/1.4);z=ez(3.0,1.12,q)+.05*max(0,u-.6);cx,cy=372+168*q,1040-70*q;return warm(cam(five(.05+.52*u),z,cx,cy),z,cx,cy)
def inside(t):u=t-K(79);f=cam(clip(C,5,7.3+.50*u),2.25+.07*u,735,720);return cv2.LUT(light(f,(.82+.20*vig)*(1-.72*e((t-K(82.3))/.9)*np.clip(1.25-gy/130,0,1)**.8)),WL)
def last(t):                                     # the window goes, the door is shut again, and he is a boy
    k=e((t-(END-.62))/.58);o=inside(t)
    if k>0:g=light(cool(cam(up(clip(C,1,.10)),*CA)),pool(540,960,520,720,.20,1.02));o=cv2.addWeighted(g,k,light(o,np.full((480,270),1-.5*k,np.float32)),1-k,0)
    return o
SH=[(0,knock0),(K(4),wide1),(K(7.5),leaves),(K(13),hall),(K(19),chair),(K(21.5),cup),(K(25),prof),(K(29),fardoor),(K(34.5),walk),(K(38.5),press),(K(44),man),(K(52),down),(K(58),near),(K(64),eyes),(K(68),handle),(K(71),opened),(K(79),inside),(K(83),last)]
_s=np.exp(-((gy-345)/62)**2)*np.exp(-((gx-135)/130)**6);SC=np.clip(cv2.resize(np.dstack([(1-.34*_s)*(.97+.03*vig)]*3).astype(np.float32),(W,H))*255,0,255).astype(np.uint8)
def frame(t,n):
    i=max(k for k,s in enumerate(SH) if t>=s[0]-1e-6);return finish(SH[i][1](t),n,SC)
if __name__=='__main__':run(frame,END,sys.argv[1:],'plate',8)

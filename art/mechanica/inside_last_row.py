"""how deep do the two children go into their chairs? python3 chk_lr.py"""
import sys,numpy as np
D='/home/claude/ndch-dreamforge-engine/art/mechanica'; sys.path[:0]=[D,D+'/films']
import types,bpy,kit as K,last_row as F
from figure import Body,BN
from math import *
b=Body('girl',1.14)
dom=np.array([BN[i] for i in b.bi[np.arange(len(b.bi)),b.bw.argmax(1)]])
def rep(name,pose):
    b.reset((0,0,0)); pose(b); V=np.asarray(b.verts()); out=[]
    # seat plank, back rest (tilted a little), with 12 mm for cloth
    m=M_
    for nm,c,h,rx in(('seat',(0,-.0375,.45),(.205,.1625,.011),0),('back',(0,-.240,.650),(.20,.010,.0625),-.12)):
        q=V-np.array(c); y=q[:,1]*cos(rx)+q[:,2]*sin(rx); z=-q[:,1]*sin(rx)+q[:,2]*cos(rx); i=(abs(q[:,0])<h[0]+m)&(abs(y)<h[1]+m)&(abs(z)<h[2]+m*.5)
        if i.any(): n,c_=np.unique(dom[i],return_counts=True); out.append((nm,int(i.sum()),dict(sorted(zip(n,c_.tolist()),key=lambda x:-x[1])[:5])))
    for x in(-.215,.215):   # the two front-to-back tubes
        P=np.array([(x,-.250,.755),(x,-.222,.62),(x,-.02,.44),(x,.235,.012)])
        for a,c in zip(P[:-1],P[1:]):
            t=np.clip(((V-a)@(c-a))/((c-a)@(c-a)),0,1); d=np.linalg.norm(V-(a+t[:,None]*(c-a)),axis=1); i=d<.0105+m
            if i.any(): n,c_=np.unique(dom[i],return_counts=True); out.append(('tube%+.2f'%x,int(i.sum()),dict(sorted(zip(n,c_.tolist()),key=lambda x:-x[1])[:3])))
    print(name,out or 'clear','| shoulders y,z',np.round([b.j('upperarm01.L')[1],b.j('upperarm01.L')[2]],3),'hip',np.round(b.j('upperleg01.L')[1:],3),'knee',np.round(b.j('lowerleg01.L')[1:],3))
for M_ in(0.,.010):
  print('--- margin',M_)
  rep('hang',lambda b:F.g_hang(b)); rep('hang inner',lambda b:F.g_hang(b,inn='L')); rep('arrive .5',lambda b:F.g_hang(b,arr=.5)); rep('arrive 1',lambda b:F.g_hang(b,arr=1.))
  for f in(545,556,580,615): rep('tap %d'%f,lambda b,f=f:F.tapping(b,f))
  rep('sit',lambda b:F.g_sit(b,.10)); rep('slump',lambda b:F.g_sit(b,.5))
  for t in(.3,.5,.7,.9): rep('down %.1f'%t,lambda b,t=t:F.g_down(b,t))

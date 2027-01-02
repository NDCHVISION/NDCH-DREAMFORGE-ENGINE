import sys,os; H='/home/claude/ndch-dreamforge-engine/art/mechanica'; sys.path[:0]=[H,H+'/films',H+'/../resonance-blender']
import numpy as np,bpy,cv2,kit as K; from math import *; from cast import *; from facekit import *; import dress as D, facekit as FK; from kit import C; from prev import load
from scipy.spatial import cKDTree
K.cycles(bounces=5,diffuse=3); K.S.render.use_motion_blur=False
hm=K.mat('coil',col=(.016,.011,.009),ro=.40); gm=K.mat('coilg',col=(.20,.18,.16),ro=.45); wl=clothmat(K,'wl',(.16,.055,.040),(.26,.095,.065),.95,.25); hd=clothmat(K,'hd',(.10,.13,.17),(.17,.21,.26),.95,.25)
def still(b): stand(b,0,0,0,0,w=.1)
M=Actor(K,'mother',1.66,'brown',still,iris=(.07,.034,.015),brow=(.016,.011,.009)); M.skin=faceskin(K,'mskin',((.105,.046,.026),(.190,.090,.052)),age=.85,sheen=.17); M.garment('coat',wl,ease=.018,smooth=30,skirt=.1,flare=.1,sleeve=.80,stiff=3.); M.collar(wl,h=.024,flare=.0,thick=.0025); M.b.browlen=.50; M.b.browfine=1; M.body(hide=('pelvis','upperleg','lowerleg','foot','toe'),sub=2,more=noeyes); prep(M,.59,amt=.62,temple=.0075); eyeballs(M,(.022,.010,.005))
import hair; hmt=hair.hairmat(K,'hmt'); hair.cornrows(K,M,hmt,line=.59,temple=.0075,grey=K.mat('silver',col=(.30,.28,.26),ro=.45)); FK.facehair(M,hmt,thick=1.0,brow=.85,arch=.0046,drop=.0016,lr=.00020); hair.studs(K,M,K.mat('gold',col=(.80,.50,.18),ro=.22,met=1.))
B=Actor(K,'boy',1.28,'brown',still,iris=(.055,.026,.011),brow=(.012,.009,.007)); B.skin=faceskin(K,'bskin',((.085,.036,.021),(.155,.071,.041)),age=.02,sheen=.14); B.garment('shirt',hd,ease=.026,smooth=30,hem=.03,sleeve=.98,stiff=3.); B.collar(hd,h=.024,flare=.0,thick=.003); B.b.browlen=.6; B.b.browfine=1; B.body(hide=('pelvis','upperleg','lowerleg','foot','toe'),sub=2,more=noeyes); prep(B,.60,amt=.97); eyeballs(B,(.017,.008,.004)); hair.velvet(B,hmt,line=.60); FK.facehair(B,hmt,thick=1.35,brow=.72,lash=1.1,arch=.0020,drop=.001)
def rotR(b,n,e): b.R[BI[n]]=eul(*e)
X={'m_sew':(M,dict(browDown=.28,eyeSquint=.30,mouthPress=.15,browInnerUp=.12,eyeLookDown=.55),(14,0,0),(0,-18)),
 'm_see':(M,dict(browInnerUp=.62,eyeWide=.12,jawOpen=.09,mouthStretch=.05),(4,14,0),(8,-6)),
 'm_light':(M,dict(browInnerUp=.22,mouthSmile=.68,cheekSquint=.50,eyeSquint=.22,eyeBlink=.04,jawOpen=.045),(5,-8,0),(-4,-4)),
 'b_fear':(B,dict(browInnerUp=1.,eyeWide=.75,jawOpen=.16,mouthStretch=.35,mouthFrown=.15),(-9,6,0),(0,16)),
 'b_know':(B,dict(browInnerUp=.90,mouthFrown=.30,mouthPress=.15,eyeSquint=.12,mouthShrugLower=.25),(3,-6,0),(0,-4)),
 'b_give':(B,dict(browInnerUp=.40,mouthSmile=.46,cheekSquint=.30,eyeSquint=.10,jawOpen=.02),(-4,8,0),(4,6))}
L=K.area('bulb',(.30,-.42,1.78),(0,0,1.5),.12,9,(1.,.62,.30)); K.area('fill',(-1.1,-.9,1.4),(0,0,1.45),1.2,1.1,(.40,.55,.85)); K.area('rim',(-.55,.9,1.9),(0,0,1.5),.5,7,(.45,.62,1.)); K.world(lambda t,x,y,z:((.004,.005,.008,1),(.006,.007,.01,1)))
r=K.S.render; r.resolution_x,r.resolution_y=640,800; K.S.cycles.samples=int(sys.argv[2]) if len(sys.argv)>2 else 40
for n in (sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else X):
    A,fw,hd_,ey=X[n]; (B if A is M else M).show(False); A.show(True); q=A.b; still(q); q.fw=fw; rotR(q,'neck02',(hd_[0]*.35,0,hd_[1]*.35)); rotR(q,'head',(hd_[0]*.65,0,hd_[1]*.65))
    for k in 'LR': q.R[BI['eye.'+k]]=eul(-ey[1],0,ey[0])
    A.pose(); drive(A); setballs(M,A is M); setballs(B,A is B); e=(q.j('eye.L')+q.j('eye.R'))/2; s=1. if A is M else .93
    L.location=(e[0]+.30,e[1]-.40,e[2]+.24 if n!='b_fear' else e[2]+.5); c=C((e[0]-.10,e[1]-.80*s,e[2]-.0),(e[0],e[1]+.02,e[2]-.030),85,0,.78*s,2.8); K.CAM.location=c['p']; K.CAM.rotation_quaternion=K.camq(c); K.CD.lens=c['lens']
    r.filepath=f'/home/claude/w/ft_{n}.exr'; bpy.ops.render.render(write_still=True); x=np.nan_to_num(load(r.filepath)[0]); x=np.clip(x[...,:3]*1.5,0,None); x=x/(1+x*.55); cv2.imwrite(f'/home/claude/w/ft_{n}.png',(np.clip(x,0,1)**(1/2.2)*255)[...,::-1]); print('FT',n,flush=True)

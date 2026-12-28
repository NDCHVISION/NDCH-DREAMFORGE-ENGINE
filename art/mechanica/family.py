"""The family in THE NEGATIVE: posed, lit and photographed in code. Writes films/family_photo.png (the print) and films/family_mural.png (the same picture as a sign painter would block it in)."""
import sys,os,numpy as np,cv2; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../resonance-blender']
import kit as K,bpy; from cast import *; from kit import C; from prev import load
K.cycles(bounces=4,diffuse=2); K.S.render.use_motion_blur=False
dk=K.mat('hr',lambda t:dict(col=(.010,.008,.007),ro=.6,nor=t.bump(t.noise(t.pos(),240.,3),.8,.003))); sui=clothmat(K,'suit',(.045,.045,.050),(.085,.085,.095)); shw=clothmat(K,'shw',(.62,.60,.56),(.74,.72,.68),.95,.1); drs=clothmat(K,'drs',(.30,.09,.07),(.42,.14,.10),.95,.2); gd=clothmat(K,'gd',(.56,.52,.42),(.70,.66,.55),.95,.15); tr=clothmat(K,'tr',(.05,.05,.05),(.09,.09,.09))
def girl(b): stand(b,0,-.36,0,2,w=.08,toe=10,look=(-2,0)); b.arm('L',b.loc*0+np.array([.055,-.52,.60]),pole=(.8,.4,-.4),hand=((-.5,.6,-.4),(-.75,-.2,-.6))); b.arm('R',np.array([-.055,-.53,.60]),pole=(-.8,.4,-.4),hand=((.5,.6,-.4),(.75,-.2,-.6))); b.curl('L',(30,34,38,42),thumb=(10,0,12)); b.curl('R',(30,34,38,42),thumb=(10,0,12)); b.fw=dict(mouthSmile=.22,eyeSquint=.05,browInnerUp=.15,eyeWide=.12); return b
G=Actor(K,'girl',1.20,'brown',girl,look=(0,2),iris=(.040,.020,.009)); G.garment('coat',gd,ease=.022,skirt=.34,flare=.42,sleeve=.45,smooth=26,stiff=3.,cuffs=False); G.collar(gd,h=.030,flare=.35,fall=.5); G.garment('pants',gd,ease=.012,leg=.5,top=-.02); h=G.hair(dk,vol=.030,noise=.006,scale=46,line=-.052); G.body()
b=G.b; u=b.H/1.7; hc=b.h[BI['head']]; top=b.v0[:,2].max()
for sg in(-1,1):
    n=36; V=[]; c=np.array([sg*.098,hc[1]+.055*1,top-.050])*[u,1,1]; c[2]=top-.050*u
    for i in range(n//2+1):
        for j in range(n): p,a=pi*i/(n//2),2*pi*j/n; r=.052*u*(1+.05*sin(5*a+4*p)); V.append(c+r*np.array([sin(p)*cos(a),sin(p)*sin(a),cos(p)]))
    o=K.mesh('puff',D.s_carry(b,BI['head'],np.array(V)),[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(n//2) for j in range(n)],dk,180); t=bpy.data.textures.new('pf','CLOUDS'); t.noise_scale=.014; sd=o.modifiers.new('d','SUBSURF'); sd.levels=sd.render_levels=2; q=o.modifiers.new('n','DISPLACE'); q.texture=t; q.strength=.016; q.texture_coords='GLOBAL'
def mum(b): stand(b,.27,-.02,0,-9,w=.09,look=(4,3)); b.arm('R',np.array([.10,-.24,.985]),pole=(-.3,.9,-.6),hand=((-.25,-.35,-.9),(-.75,-.62,-.10))); b.curl('R',(14,16,20,24),spread=5,thumb=(4,-10,8)); b.fw=dict(mouthSmile=.18,eyeSquint=.08); return b
M=Actor(K,'woman',1.66,'brown',mum,look=(0,2)); M.garment('coat',drs,ease=.022,skirt=.50,flare=.24,sleeve=.95,smooth=30,stiff=3.); M.collar(drs,h=.030,flare=.35,fall=.5); M.garment('pants',drs,ease=.012,leg=.9,top=-.02); M.hair(dk,vol=.026,noise=.005,scale=50); M.body()
def dad(b): stand(b,-.27,.05,0,10,w=.10,look=(-3,4)); b.arm('L',np.array([-.10,-.22,1.00]),pole=(.3,.9,-.6),hand=((.25,-.35,-.9),(.75,-.62,-.10))); b.curl('L',(14,16,20,24),spread=5,thumb=(4,-10,8)); b.fw=dict(mouthSmile=.10,mouthPress=.10,eyeSquint=.12); return b
F_=Actor(K,'keeper',1.79,'deep',dad,look=(0,2)); F_.garment('coat',sui,ease=.030,skirt=.16,flare=.12,smooth=34,stiff=10.); F_.collar(shw,h=.036,flare=.10,fall=.3); F_.garment('pants',tr,ease=.022,leg=.95,top=-.02); F_.hair(dk,vol=.006,noise=.0012); F_.body()
bk=K.mat('bk',lambda t:dict(col=t.mix(t.noise(t.pos(True),1.1,5),(.13,.125,.115),(.34,.33,.30)),ro=.95)); K.box('bk',(8,.1,6),bk,0).location=(0,1.6,2); K.box('fl',(8,6,.1),bk,0,org=(0,0,-.05))
K.area('key',(-1.7,-2.6,2.7),(0,-.1,1.25),.9,210,(1,.97,.93)); K.area('fill',(2.2,-2.8,1.7),(0,-.1,1.2),1.8,50,(1,1,1)); K.area('hair',(.9,1.3,2.9),(0,0,1.4),.8,70,(1,1,1)); K.area('bg',(0,.4,3.2),(0,1.6,1.4),1.2,45,(1,1,1)); K.world(lambda t,x,y,z:((.05,.05,.05,1),(.1,.1,.1,1)))
c=C((0,-4.3,1.30),(0,0,1.245),112); K.CAM.location=c['p']; K.CAM.rotation_quaternion=K.camq(c); K.CD.lens=c['lens']; r=K.S.render; mode=sys.argv[1] if len(sys.argv)>1 else 'full'; r.resolution_x,r.resolution_y=dict(full=(1600,2000),face=(3200,4000),fast=(480,600),peek=(1600,2000))[mode]; K.S.cycles.samples=dict(full=64,face=80,fast=16,peek=24)[mode]
if mode in('face','peek'): r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.375,.625,.29,.51   # the child again at twice the size: the film ends on her eyes
n_='fam_'+mode; r.filepath=os.path.abspath(n_+'.exr'); bpy.ops.render.render(write_still=True); x=np.clip(np.nan_to_num(load(n_+'.exr')[0]),0,20); np.save(n_+'.npy',x.astype('f2'))
import bpy_extras; P=K.CAM
for k in 'LR': q=bpy_extras.object_utils.world_to_camera_view(K.S,P,__import__('mathutils').Vector(G.b.j('eye.'+k))); print('girl eye',k,round(q.x,4),round(q.y,4))

"""II  HIGH WATER. Metres. Stairs climb toward +y; what is left of the water lies at z=0. We are waist deep, looking up.
The woman is posed and dressed in code on an open parametric body (Anny, Apache-2.0); everything else is built here."""
import numpy as np,bpy,os
from math import *
import kit as K
from kit import C
import figure as F, dress as D
from figure import Body,FACES,eul,nrm
from skimage.measure import marching_cubes
SEED=2028; CYC=dict(bounces=14,diffuse=3,trans=14,clamp=10.)
RISE,RUN=.18,.29; ST=lambda i:(i*RUN,i*RISE-.36)
WL=.695; G=np.array([-.095,1.09,1.285]); GH,GR0,GR1=.142,.0295,.0365   # the glass: base centre, height, radii
VIEWS={'face':dict(cam=C((-.35,.80,1.75),(.22,1.35,1.86),70)),
 'final':dict(cam=C((-.085,.715,1.15),(.040,1.36,1.318),20.5)),
 'a':dict(cam=C((-.50,-1.7,.62),(.06,1.4,1.35),36)),'b':dict(cam=C((-.21,.30,1.0),(-.17,.9,1.2),30)),'c':dict(cam=C((-.78,.62,1.02),(.35,1.05,1.42),24)),'d':dict(cam=C((.42,-.35,.55),(-.05,1.3,1.35),27)),
 'glass':dict(cam=C((-.105,.60,1.135),(-.075,1.09,1.42),58)),'story':dict(cam=C((-.085,.69,1.15),(.035,1.36,1.345),16.6))}
def look(v): return dict(ex=1.0,thr=1.35,bloom=.26,tint=(.96,.98,1.),grain=.012,lift=(.006,.009,.012),grade=(.97,1.,1.03),sharp=.2)
def wave_mesh(q=.00062):
    """a plunging breaker standing in a tumbler: the still part fills the glass, the swell climbs its back wall and throws its lip over the rim"""
    top=GH-.013
    # profile of the breaker, forward = +a, metres; z from the rest surface
    from matplotlib.path import Path
    P=np.array([(-.06,-.03),(-.036,-.002),(-.0345,.012),(-.031,.030),(-.025,.052),(-.015,.075),(-.001,.094),(.015,.1055),(.032,.110),(.049,.1065),(.063,.0955),(.0725,.080),(.0770,.063),(.0772,.050),(.0735,.057),(.067,.0695),(.057,.0790),(.044,.0845),(.030,.0835),(.017,.0765),(.007,.0640),(.0005,.0480),(-.0005,.0330),(.0045,.0205),(.0150,.0115),(.0270,.0070),(.037,.0055),(.06,.004),(.06,-.03)])
    PP=np.array([K.cr(P,t) for t in np.linspace(0,1,700)]); X=np.arange(-.044,.088,q); Z=np.arange(-.012,.119,q)
    from scipy.ndimage import distance_transform_edt as ed,gaussian_filter as gf,map_coordinates as mc
    aa,zz=np.meshgrid(X,Z,indexing='ij'); ins=Path(PP).contains_points(np.c_[aa.ravel(),zz.ravel()]).reshape(aa.shape); sd2=(ed(~ins)-ed(ins))*q
    Y=np.arange(-.052,.0525,q); A,B,Zz=np.meshgrid(X,Y,Z,indexing='ij'); r=np.random.default_rng(5)
    # the crest falls away to both shoulders; the thrown lip breaks into fingers
    n1=gf(r.normal(size=len(Y)),.0016/q); n1/=n1.std(); n2=gf(r.normal(size=len(Y)),.0045/q); n2/=n2.std(); nb=np.interp(B,Y,n1*.0021+n2*.0022); s_=np.clip(np.abs(B-.002)/.047,0,1); h=1-.50*s_**2.2
    tipw=np.clip((A-.050)/.02,0,1); zz_=np.where(Zz>0,Zz/h,Zz)+tipw*nb*1.7; a_=A/(1-.16*s_**2)+tipw*nb*.9+.05*B*np.clip(Zz/.06,0,1)
    f=mc(sd2,[(a_-X[0])/q,(zz_-Z[0])/q],order=1,mode='nearest')*.8
    R=np.sqrt(A**2+B**2); dz=Zz-(GH-top); Rin=np.interp(Zz+top,[0,GH],[GR0,GR1])-.0026; f=np.where(dz<.0015,np.maximum(f,(R-Rin)*.9),f); f=np.where(dz<.028,np.maximum(f,(R-(Rin+np.maximum(dz,0)*1.5+.0004))*.75),f); f=np.maximum(f,(np.abs(B)-(.034+np.maximum(dz,0)*.22))*.8)
    # wind ripple on the back, long streaks drawn up the hollow face
    f+=.00030*np.sin(A*420+B*160+3*np.sin(B*120))*np.clip((Zz+.004)/.01,0,1)+.00030*np.sin(B*760+3*np.sin(Zz*70)+2*np.sin(B*210))*np.clip(Zz/.02,0,1)
    f=gf(f,.8); V,Fc,_,_=marching_cubes(f,0,spacing=(q,q,q)); V+=[X[0],Y[0],Z[0]]; keep=V[:,2]>-.0095
    ff=Fc[keep[Fc].all(1)]; return V,ff,top
def rotz(a): return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
WA=radians(-9)   # which way the wave runs: across the picture, left to right
def build(K,view):
    rng=np.random.default_rng(SEED); fast=os.environ.get('FAST')
    # ---- materials
    TIDE=1.98
    def paper(t):
        p=t.pos(True); x=t.xyz(p); u=t.add(x[1],0.); v=x[2]; n=t.noise(p,1.3,5); fine=t.noise(p,9.,5); tl=t.add(TIDE,t.add(t.mul(t.m('SUBTRACT',n,.5),.10),t.mul(t.m('SINE',t.mul(u,3.1)),.012))); d=t.m('SUBTRACT',v,tl); wet=t.ramp(d,.05,-.05); line=t.mul(t.ramp(d,-.06,-.012),t.ramp(d,.014,-.004)); l2=t.mul(t.ramp(d,-.40,-.33),t.ramp(d,-.30,-.325))
        U=t.mul(u,1/.135); V_=t.mul(v,1/.215); s=t.m('SINE',t.mul(U,2*pi)); 
        # printed ogee and leaf, from sines
        og=t.m('ABSOLUTE',t.add(t.m('SINE',t.mul(U,2*pi)),t.m('SINE',t.mul(V_,2*pi)))); leaf=t.m('ABSOLUTE',t.m('SUBTRACT',t.mul(t.m('SINE',t.mul(U,4*pi)),t.m('COSINE',t.mul(V_,4*pi))),t.mul(t.m('SINE',t.mul(V_,2*pi)),.45))); pat=t.m('MAXIMUM',t.ramp(og,.17,.10),t.mul(t.ramp(leaf,.62,.72),.55)); pat=t.mul(pat,t.ramp(fine,.28,.45))
        dry=t.mix(pat,(.47,.46,.385),(.300,.335,.290)); dry=t.mix(t.mul(t.ramp(n,.45,.75),.5),dry,(.40,.35,.26)); wt=t.mix(pat,(.070,.088,.080),(.020,.034,.033)); wt=t.mix(t.mul(t.ramp(t.noise(t.a('Mapping',{'Vector':p,'Scale':(5.,5.,.55)}).outputs[0],2.4,4),.50,.70),.65),wt,(.026,.034,.020)); c=t.mix(wet,dry,wt); c=t.mix(t.mul(line,t.add(.35,t.mul(fine,.8))),c,(.60,.60,.52)); c=t.mix(t.mul(l2,.35),c,(.34,.35,.29))
        run=t.ramp(t.noise(t.a('Mapping',{'Vector':p,'Scale':(16.,16.,.5)}).outputs[0],2.2,3),.52,.64); bl=t.noise(p,3.2,4); h=t.add(t.mul(bl,t.mul(wet,1.2)),t.add(t.mul(run,t.mul(wet,.18)),t.mul(fine,.12)))
        return dict(col=c,ro=t.m('SUBTRACT',.86,t.mul(wet,t.add(.16,t.mul(run,.30)))),nor=t.bump(h,.55,.02),coat=t.mul(wet,t.mul(run,.28)),cr=.2)
    wall=K.mat('paper',paper)
    def stepm(t):
        p=t.pos(True); n=t.noise(p,2.6,6); g=t.noise(t.a('Mapping',{'Vector':p,'Scale':(1.1,16.,16.)}).outputs[0],2.4,7,.6,.8); q=t.tex(p,.9); pud=t.ramp(n,.46,.56); c=t.mix(g,(.028,.020,.015),(.105,.074,.050)); c=t.mix(t.mul(t.ramp(q[2],.55,.8),.4),c,(.16,.15,.12))
        return dict(col=c,ro=t.m('SUBTRACT',.40,t.mul(pud,.36)),coat=t.mul(pud,.9),cr=.02,nor=t.bump(t.mul(t.add(t.mul(g,.6),t.mul(q[2],.5)),t.inv(t.mul(pud,.85))),.5,.012))
    step=K.mat('step',stepm); riser=K.mat('riser',lambda t:(lambda p,n:dict(col=t.mix(n,(.060,.070,.064),(.15,.165,.145)),ro=t.add(.16,t.mul(n,.4)),coat=.6,cr=.06,nor=t.bump(n,.4,.01)))(t.pos(True),t.noise(t.a('Mapping',{'Vector':t.pos(True),'Scale':(6.,1.,1.)}).outputs[0],3.1,6)))
    brass=K.gold('brass',tone=(.86,.62,.30),dark=(.42,.29,.13),ro=.20,scale=3,brush=.05,age=.35); iron=K.mat('iron',lambda t:dict(col=t.mix(t.ramp(t.noise(t.pos(True),14.,5),.5,.66),(.028,.030,.032),(.16,.062,.026)),met=.6,ro=t.add(.24,t.mul(t.noise(t.pos(True),22.,3),.35)),coat=.4,cr=.05,nor=t.bump(t.noise(t.pos(True),30.,4),.3,.004)))
    skin=K.mat('skin',lambda t:(lambda p,a,b_:dict(col=t.mix(t.ramp(a,.35,.7),(.155,.070,.040),(.255,.128,.076)),ro=t.add(.34,t.mul(b_,.18)),ss=.07,spec=.5,coat=.10,cr=.25,nor=t.bump(t.add(t.noise(p,420.,2),t.mul(t.a('TexVoronoi',{'Vector':p,'Scale':620.}).outputs[0],.7)),.20,.0009)))(t.pos(True),t.noise(t.pos(True),14.,4),t.noise(t.pos(True),60.,3)))
    nail=K.mat('nail',col=(.42,.24,.17),ro=.22,coat=.5)
    def wool(t):
        r=t.a('Attribute',attribute_name='rest').outputs['Vector']; w=t.add(t.m('SINE',t.mul(t.add(t.xyz(r)[0],t.xyz(r)[2]),2600.)),t.m('SINE',t.mul(t.m('SUBTRACT',t.xyz(r)[2],t.xyz(r)[1]),2600.))); n=t.noise(r,46.,5); fz=t.noise(r,420.,2); z=t.xyz(t.pos(True))[2]; soak=t.ramp(t.add(z,t.mul(t.noise(r,7.,3),.25)),1.02,.72)
        return dict(col=t.mix(soak,t.mix(n,(.011,.013,.019),(.030,.034,.044)),(.004,.005,.008)),ro=t.m('SUBTRACT',.86,t.mul(soak,.42)),sh=t.m('SUBTRACT',.55,t.mul(soak,.5)),sr=.45,st=(.62,.72,.9),coat=t.mul(soak,.35),cr=.25,nor=t.bump(t.add(t.mul(w,.10),t.add(t.mul(fz,.5),t.mul(n,.9))),.35,.0016))
    wool_=K.mat('wool',wool); trou=K.mat('trou',col=(.010,.010,.012),ro=.5,sh=.2); lea=K.mat('lea',lambda t:dict(col=(.018,.011,.008),ro=t.add(.10,t.mul(t.noise(t.pos(True),40.,3),.25)),coat=.7,cr=.05,nor=t.bump(t.noise(t.pos(True),130.,3),.25,.001)))
    hairm=K.mat('hair',lambda t:dict(col=(.0065,.005,.0045),ro=.55,sh=.10,sr=.4,st=(.8,.85,1.),nor=t.bump(t.noise(t.pos(True),230.,3,.7,1.5),.8,.004)))
    # ---- stairwell
    n0,n1=-3,16
    for i in range(n0,n1):
        y,z=ST(i); K.box(f'tread{i}',(1.94,RUN+.035,.042),step,.012,4,org=(0,RUN/2-.0175,-.021)).location=(0,y,z); K.box(f'riser{i}',(1.94,.02,RISE),riser,0,org=(0,.012,-RISE/2)).location=(0,y,z-.03)
    for k in(-1,1):
        K.box('wall',(.1,9,6.4),wall,0,org=(k*.05,0,0)).location=(k*.97,2.2,2.4)
        V=[];sl=RISE/RUN; 
        o=K.box('string',(.022,7.4,.20),riser,.006,3); o.location=(k*.958,1.85,1.85*sl-.36+.17); o.rotation_euler=(atan(sl),0,0)
    ye=ST(n1)[0]; ze=ST(n1)[1]
    cl=K.mat('ceil',lambda t:dict(col=t.mix(t.noise(t.pos(True),2.,5),(.20,.21,.20),(.38,.38,.35)),ro=.9,nor=t.bump(t.noise(t.pos(True),8.,5),.3,.01))); o=K.box('ceil',(2.2,9,.1),cl,0); sl=RISE/RUN; o.location=(0,1.9,1.9*sl-.36+2.95); o.rotation_euler=(atan(sl),0,0)
    # the door at the top, open on the morning
    dz=ze-.18; fr=K.mat('frame',lambda t:dict(col=t.mix(t.noise(t.pos(True),5.,5),(.16,.17,.16),(.30,.31,.28)),ro=.5,coat=.2)); 
    K.box('dl',(.45,.12,6),cl,0).location=(-.76,ye,dz+1.7); K.box('dr',(.45,.12,6),cl,0).location=(.76,ye,dz+1.7); K.box('dt',(1.07,.12,3.4),cl,0).location=(0,ye,dz+3.9)
    for k in(-1,1): K.box('jamb',(.07,.18,2.2),fr,.01).location=(k*.53,ye-.02,dz+1.08)
    K.box('lint',(1.17,.19,.09),fr,.01).location=(0,ye-.02,dz+2.16)
    sky=K.emit('sky',(.90,.94,1.),2.1); K.box('out',(3.2,.02,4),sky,0).location=(0,ye+.9,dz+1.4)
    K.area('door',(0,ye-.10,dz+1.15),(0,.9,1.1),1.0,170,(.80,.90,1.),2.05); s=K.spot('sunin',(-.55,ye+1.2,dz+2.6),(.02,1.05,1.55),620,(1.,.88,.70),16,.10,.35)
    K.area('hand',(-.62,.42,1.50),tuple(G+np.array([.02,0,.08])),.34,3.4,(.78,.88,1.)); K.area('fill',(-.25,-2.4,2.3),(0,1.2,1.0),1.5,16,(.55,.72,.9)); K.world(lambda t,x,y,z:((.010,.014,.018,1),(.004,.006,.008,1)))
    # ---- water left at the bottom
    def pool(t):
        p=t.pos(True); n=t.add(t.noise(p,5.2,3,.5,.4),t.mul(t.noise(p,17.,3),.25)); return dict(col=(.52,.66,.64),tr=1.,ior=1.33,ro=.012,nor=t.bump(n,.55,.018))
    pm=K.mat('pool',pool); K.box('pool',(1.94,5.2,1.2),pm,0,org=(0,0,-.6)).location=(0,-.2,WL)
    for i in range(3,9):   # runoff over each nose
        y,z=ST(i)
        for _ in range(5): x=rng.uniform(-.9,.9); K.tube('drip',[(x,y-.019,z-.01),(x+rng.normal()*.004,y-.022,z-.05),(x+rng.normal()*.006,y-.006,z-RISE*rng.uniform(.5,1))],.0032*rng.uniform(.6,1.4),pm,rad=[.6,1.2,.9])
    for _ in range(420):   # beads standing on the treads
        i=int(rng.integers(2,11)); y,z=ST(i); r=.0016+.0045*rng.random()**3; o=K.lathe('bead',[(0,r*.62),(r*.6,r*.5),(r*.95,r*.18),(r,0)],pm,12,0); o.location=(rng.uniform(-.93,.93),y+rng.uniform(.0,RUN-.03),z)
    # ---- the handrail, turning round the mark at its joint
    ex,ey,ez=-.515,2.02,1.665; EH=.285; e=K.emblem('mark',EH,brass,.034); e.location=(ex,ey,ez); e.rotation_euler=(0,0,radians(-14))
    ca,sa=cos(radians(-14)),sin(radians(-14)); W=lambda x,z,y=0.:np.array([ex+x*ca-y*sa,ey+x*sa+y*ca,ez+z]); s8=EH/8
    K.tube('post',[W(0,-4.0*s8+.004),W(0,-1.2)],.021,iron); K.lathe('collar',[(.0,.02),(.030,.02),(.036,.010),(.036,-.012),(.028,-.024),(.0,-.024)],brass,48).location=tuple(W(0,-4.0*s8))
    # rail: comes down the wall side, meets the right foot of the arch, runs concentric over it and ends at the left foot
    zc=3.67-4.0; Ro=4.33; arc=[W((Ro+.62)*s8*cos(a),(zc+(Ro+.62)*sin(a))*s8) for a in np.linspace(-.02,pi+.02,40)]; up=[np.array([-.845,y,(y-.2)*RISE/RUN+.52]) for y in np.linspace(2.55,5.5,40)]; st=arc[-1]; mid=[st+np.array([-.020,.03,-.030]),st+np.array([-.045,.13,-.030]),np.array([-.838,2.25,up[0][2]-.13])]
    rail=spl(arc[::4]+[arc[-1]]+mid+up[::6]+[up[-1]],420); K.tube('rail',rail,.0185,brass); K.ell=None
    for a in (.12,pi/2,pi-.12): p=W(Ro*s8*cos(a),(zc+Ro*sin(a))*s8); q=W((Ro+.62)*s8*cos(a),(zc+(Ro+.62)*sin(a))*s8); K.tube('stud',[p,q],.006,brass)
    for y in (2.7,3.6,4.5): z=(y-.2)*RISE/RUN+.52; K.tube('brk',[(-.97,y,z-.07),(-.90,y,z-.075),(-.848,y,z-.018)],.008,iron)
    # weed left hanging on the rail
    wd=K.mat('weed',col=(.020,.034,.012),ro=.12,coat=.8,sh=.1)
    for j in range(5):
        p=rail[int(200+j*9)]; L=rng.uniform(.10,.26); x0=rng.uniform(-.012,.012); V=[];n=26
        for i in range(n):
            t=i/(n-1); w=.008*(1-t)**.4*(1+.5*sin(t*30+j)); V+=[(p[0]-.021+x0+.012*sin(t*5+j)-w,p[1]+.01*j*t+.006*sin(t*17),p[2]+.016-t*L),(p[0]-.021+x0+.012*sin(t*5+j)+w,p[1]+.01*j*t+.006*sin(t*17+1.),p[2]+.016-t*L)]
        K.mesh('weed',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],wd,180)
    # ---- the stranded boat
    pap=K.mat('pap',lambda t:(lambda p,z:dict(col=t.mix(t.ramp(z,.030,.004),(.80,.80,.74),(.46,.47,.43)),ro=.75,nor=t.bump(t.noise(p,60.,4),.35,.002),ss=.0))(t.pos(),t.xyz(t.pos())[2]))
    boat(K,pap,(-.36,ST(6)[0]+.125,ST(6)[1]+.004),radians(20),.21,tilt=radians(13))
    # ---- her
    b=Body('woman',1.69); s_=D.SOLE; y3,z3=ST(4); y5,z5=ST(6); b.reset((.30,1.36,0),rotz(pi)); b.set(root=(0,0,0),spine05=(4,0,6),spine03=(5,0,9),spine02=(4,-3,9),spine01=(3,0,7),neck01=(0,0,15),neck02=(0,0,15),head=(10,0,30))
    hip=.765; b.loc[2]=z3+s_+hip-b.h[F.BI['upperleg01.L']][2]+.055; b.loc[1]=1.36
    an=b.h[F.BI['foot.L']][2]; b.leg('L',[.20,y3+.10,z3+s_+an+.035],pole=(0,1,.15),foot=rotz(pi)@eul(14,0,4)); b.leg('R',[.42,y5+.17,z5+s_+an],pole=(.06,1,.2),foot=rotz(pi)@eul(0,0,-7))
    # left hand: palm to the glass, thumb up, fingers round the front of it
    ax_=np.array([0,0,1.]); R=lambda z:np.interp(z,[0,GH],[GR0,GR1])
    def sdf(p): d=p-G; r=hypot(d[0],d[1])-R(d[2]); return max(r,-d[2],d[2]-GH) if not(0<d[2]<GH) else r
    nrmP=nrm((-.96,.20,.0)); fd=nrm((-.20,-.96,-.06)); hz=.050; ph=.0215*b.H/1.7
    wr=G+np.array([0,0,hz])-nrmP*(R(hz)+ph)-fd*.094*b.H/1.7+np.array([0,0,.012])
    b.set(**{'clavicle_L':(0,0,0)}); b.arm('L',wr,pole=(-.25,.35,-.9),hand=(nrmP,fd)); b.curl('L',0); b.grasp('L',sdf)
    b.arm('R',[.60,1.62,1.20],pole=(.8,-.5,-.5),hand=((-1,.1,0),(.0,.75,-.55))); b.curl('R',26,thumb=(5,0,15)); b.fw=dict(eyeBlink=.18,browInnerUp=.25,mouthPress=.2); b.fk()
    print('grip gap mm',[round(1000*(sdf(b.pt(f'finger{i}-3.L',b.h[F.BI[f'finger{i}-3.L']]*1.9-b.h[F.BI[f'finger{i}-2.L']]*.9))-b._fr()),1) for i in range(2,6)],b.thumb if hasattr(b,'thumb') else '')
    o=K.mesh('body',b.verts(),FACES,skin,180); sd=o.modifiers.new('d','SUBSURF'); sd.levels=sd.render_levels=2
    # body under the clothes is never seen: drop it so nothing can poke through
    hid=(D.wsum(['spine','pelvis','upperleg','lowerleg','foot','toe','clavicle','shoulder01','upperarm','root','breast'])>.7); me=o.data; vis=~hid
    g=D.cut(b,'coat',ease=.026,smooth=24,skirt=.60,flare=.30,slit=.10,sleeve=1.0); stc=[(np.array([(-.97,y-.018,z),(.97,y-.018,z),(.97,y+RUN,z),(-.97,y+RUN,z),(-.97,y,z-.18),(.97,y,z-.18)]),[(0,1,2,3),(4,5,1,0)]) for y,z in (ST(i) for i in range(2,9))]
    w=D.drape(b,g,55,stiff=5.,mass=.5,col=stc); D.cloth_obj(K,'coat',w,g,wool_,.0045,1 if fast else 2)
    p=D.cut(b,'pants',ease=.016,leg=.95,top=-.03); p['kind']='pants'; D.cloth_obj(K,'trousers',D.drape(b,p,30),p,trou,.003,1); D.boots(K,b,lea,laces=trou)
    D.collar(K,b,g,w,wool_,h=.052,flare=.12); D.hair(K,b,hairm,vol=.019,noise=.0035,scale=60); bun(K,b,hairm); D.eyes(K,b,o,look=(14,-6))
    drop_hidden(o,b,hid)
    # ---- glass and the sea in it
    gl=bpy.data.materials.new('glass'); gl.use_nodes=True; t=K.NT(gl); t.n.clear(); out=t.a('OutputMaterial'); g1=t.a('BsdfGlass',{'Color':(.985,.995,.992,1),'Roughness':.0,'IOR':1.50}); tr=t.a('BsdfTransparent',{'Color':(.90,.93,.93,1)}); mx=t.a('MixShader'); t.l.new(t.a('LightPath').outputs['Is Shadow Ray'],mx.inputs[0]); t.l.new(g1.outputs[0],mx.inputs[1]); t.l.new(tr.outputs[0],mx.inputs[2]); t.l.new(mx.outputs[0],out.inputs[0])
    prof=[(0,.0),(GR0-.004,.0),(GR0-.0008,.0012),(GR0,.004)]+[(GR0+(GR1-GR0)*z/GH,z) for z in np.linspace(.01,GH-.002,10)]+[(GR1-.0004,GH-.0004),(GR1-.0011,GH),(GR1-.0018,GH-.0006)]+[(GR0+(GR1-GR0)*z/GH-.0022,z) for z in np.linspace(GH-.003,.013,10)]+[(GR0-.0045,.0098),(0,.0092)]
    K.lathe('tumbler',prof,gl,160,0).location=tuple(G)
    def seam(t):
        p=t.pos(); z=t.xyz(p)[2]; return dict(col=t.mix(t.ramp(z,.03,.16),(.62,.80,.78),(.80,.93,.90)),tr=1.,ior=1.333,ro=.0)
    sea=bpy.data.materials.new('sea'); sea.use_nodes=True; t=K.NT(sea); t.n.clear(); out=t.a('OutputMaterial'); foamv=t.a('Attribute',attribute_name='foam').outputs['Fac']; up_=t.a('Attribute',attribute_name='up').outputs['Fac']; p_=t.pos(); st=t.a('Attribute',attribute_name='flow').outputs['Vector']; nn=t.noise(p_,900.,4,.65); n2=t.noise(st,1.,5,.62,.5); fm=t.ramp(t.add(foamv,t.mul(t.m('SUBTRACT',n2,.5),1.7)),.40,.52)
    nb=t.bump(t.add(t.noise(st,.7,4),t.mul(nn,.12)),.28,.0016); g1=t.a('BsdfGlass',{'Color':t.mix(up_,(.80,.92,.91),(.62,.86,.83)),'Roughness':.0,'IOR':1.333,'Normal':nb})
    bo=t.a('BsdfPrincipled',{'Base Color':t.mix(t.ramp(up_,.25,1.),(.003,.014,.020),(.014,.052,.056)),'Roughness':.06,'IOR':1.333,'Normal':nb,'Subsurface Weight':.0}); tl=t.a('BsdfTranslucent',{'Color':t.mix(t.ramp(up_,.2,1.),(.010,.050,.062),(.20,.36,.34))}); mb=t.a('MixShader'); mb.inputs[0].default_value=.62; t.l.new(bo.outputs[0],mb.inputs[1]); t.l.new(tl.outputs[0],mb.inputs[2])
    m1=t.a('MixShader'); t.l.new(t.mul(t.ramp(up_,.02,.30),.80),m1.inputs[0]); t.l.new(g1.outputs[0],m1.inputs[1]); t.l.new(mb.outputs[0],m1.inputs[2])
    fo=t.a('BsdfPrincipled',{'Base Color':(.90,.94,.95,1),'Roughness':.6,'Normal':t.bump(nn,.9,.0010)}); fo.inputs['Emission Color'].default_value=(.85,.93,1.,1); fo.inputs['Emission Strength'].default_value=.30; ft=t.a('BsdfTranslucent',{'Color':(.92,.97,.98,1)}); f2=t.a('MixShader'); f2.inputs[0].default_value=.4; t.l.new(fo.outputs[0],f2.inputs[1]); t.l.new(ft.outputs[0],f2.inputs[2])
    mx=t.a('MixShader'); t.l.new(fm,mx.inputs[0]); t.l.new(m1.outputs[0],mx.inputs[1]); t.l.new(f2.outputs[0],mx.inputs[2]); tr=t.a('BsdfTransparent',{'Color':(.74,.86,.86,1)}); m2=t.a('MixShader'); t.l.new(t.a('LightPath').outputs['Is Shadow Ray'],m2.inputs[0]); t.l.new(mx.outputs[0],m2.inputs[1]); t.l.new(tr.outputs[0],m2.inputs[2]); t.l.new(m2.outputs[0],out.inputs[0])
    va=t.a('VolumeAbsorption',{'Color':(.50,.66,.67,1),'Density':5.}); t.l.new(va.outputs[0],out.inputs['Volume'])
    V,Fc,top=wave_mesh(.0011 if fast else .00062); Rz=rotz(WA); 
    # close the water: wall down the inside of the glass and a floor
    import trimesh
    tm=trimesh.Trimesh(V,Fc,process=True); ed=tm.edges_sorted; from collections import Counter
    th=np.degrees(np.arctan2(V[:,2]-.058,V[:,0]-.030)); foam=np.clip((86-th)/74,0,1)*np.clip((V[:,0]-.036)/.01,0,1)*np.clip((V[:,2]-.040)/.012,0,1)*1.12+.55*np.exp(-((V[:,2]-.104)/.012)**2)*np.clip((V[:,0]+.004)/.03,0,1)+.55*np.exp(-((V[:,2]-.006)/.0045)**2)*np.clip((V[:,0]-.006)/.012,0,1)+.18*np.clip(1-abs(V[:,2]-.0)/.003,0,1)
    o=K.mesh('sea',(V+[0,0,top])@Rz.T+G,Fc,sea,180); a=o.data.attributes.new('foam','FLOAT','POINT'); a.data.foreach_set('value',foam.astype('f4')); a=o.data.attributes.new('up','FLOAT','POINT'); a.data.foreach_set('value',np.clip((V[:,2]-.004)/.095,0,1).astype('f4'))
    fl=np.c_[(V[:,0]*.35+V[:,2]*.6)*60,V[:,1]*430,V[:,0]*60]; a=o.data.attributes.new('flow','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',fl.astype('f4').ravel())
    zs=np.linspace(top-.0092,.0100,8); K.lathe('seabody',[(0,zs[0])]+[(GR0+(GR1-GR0)*z/GH-.0024,z) for z in zs]+[(GR0-.0052,.0096),(0,.0096)],sea,128,0).location=tuple(G)
    crest=np.array([.010,-.0225,.0885+top+.0012])@Rz.T+G
    skiff(K,tuple(crest),WA+radians(4),.031)
    for _ in range(130):   # spray off the lip
        a=rng.normal([.070,0,.092],[.010,.017,.016]); r=.00022+.00085*rng.random()**3; 
        o=K.lathe('spray',[(0,-r),(r*.7,-r*.7),(r,0),(r*.7,r*.7),(0,r)],sea,10,0); o.location=tuple(np.array([a[0],a[1],a[2]+top])@Rz.T+G)
    # light thrown by the water: the pool's net on the walls, the glass's own streak on her sleeve
    cs=K.spot('caus',(.15,.1,.25),(-.95,1.35,1.45),26,(.80,.95,1.),70,.004,.6); caus(cs,7.)
    c2=K.spot('caus2',tuple(G+np.array([-.06,-.05,.16])),(.02,1.22,1.36),.55,(.9,1.,1.),46,.001,.7); caus(c2,10.)
def caus(l,sc):
    d=l.data; d.use_nodes=True; nt=d.node_tree; e=[n for n in nt.nodes if n.type=='EMISSION'][0]; tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc*.45; mx=nt.nodes.new('ShaderNodeMixRGB'); mx.inputs[0].default_value=.22; v=nt.nodes.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=sc; r=nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=0; r.inputs['From Max'].default_value=.16; r.inputs['To Min'].default_value=1.; r.inputs['To Max'].default_value=0; p=nt.nodes.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=3.2; q=nt.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=5.; q.inputs[2].default_value=.05
    L=nt.links; L.new(tc.outputs['Normal'],n.inputs['Vector']); L.new(tc.outputs['Normal'],mx.inputs[1]); L.new(n.outputs[1],mx.inputs[2]); L.new(mx.outputs[0],v.inputs['Vector']); L.new(v.outputs[0],r.inputs[0]); L.new(r.outputs[0],p.inputs[0]); L.new(p.outputs[0],q.inputs[0]); L.new(q.outputs[0],e.inputs['Strength'])
def spl(P,n): return np.array([K.cr(P,t) for t in np.linspace(0,1,n)])
def drop_hidden(o,b,hid):
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if hid[v.index]],context='VERTS'); bm.to_mesh(o.data); bm.free()
def boat(K,m,loc,yaw,L,tilt=0.,simple=False):
    """the folded paper boat everyone knows: two long sides, a peaked sail of the same sheet"""
    a=L/2; h=L*.27; w=L*.17; V=[(-a*1.12,0,h*1.12),(a*1.12,0,h*1.12),(-a*.62,0,0),(a*.62,0,0),(-a*.0,-w,h*.62),(-a*.0,w,h*.62),(-a*.62,-w*.35,h*.05),(a*.62,-w*.35,h*.05),(-a*.62,w*.35,h*.05),(a*.62,w*.35,h*.05),(0,-w*.30,0),(0,w*.30,0),(0,0,h*2.25),(-a*.52,0,h*.42),(a*.52,0,h*.42),(0,-w*.42,h*.3),(0,w*.42,h*.3)]
    f=[(0,6,10,4),(1,4,10,7),(0,5,11,8),(1,9,11,5),(6,8,11,10),(7,10,11,9),(0,8,6),(1,7,9),(12,13,15),(12,15,14),(12,16,13),(12,14,16)]
    o=K.mesh('boat',V,f,m,1); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=L*.006; o.location=loc; o.rotation_euler=(tilt,radians(-3),yaw); return o
def bun(K,b,m):
    u=b.H/1.7; h=b.h[F.BI['head']]; top=b.v0[:,2].max(); c=np.array([0,h[1]+.112*u,top-.105*u]); q=[]; n=40
    from mathutils import Vector
    V=[];Fc=[]
    for i in range(n//2+1):
        for j in range(n): p,a=pi*i/(n//2),2*pi*j/n; r=.040*u*(1+.07*sin(5*a+6*p)); V.append(c+np.array([r*sin(p)*cos(a)*1.05,r*sin(p)*sin(a)*.82,r*cos(p)]))
    Fc=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(n//2) for j in range(n)]; o=K.mesh('bun',D.s_carry(b,F.BI['head'],np.array(V)),Fc,m,180); t=bpy.data.textures.new('b','CLOUDS'); t.noise_scale=.012; sd=o.modifiers.new('d','SUBSURF'); sd.levels=sd.render_levels=2; q=o.modifiers.new('n','DISPLACE'); q.texture=t; q.strength=.012*u; q.texture_coords='GLOBAL'

def skiff(K,loc,yaw,L):
    """a boat you could lose under a fingernail: clinker hull, mast, one tan sail"""
    import mathutils
    hull=K.mat('hull',col=(.11,.030,.016),ro=.45); sail=K.mat('sail',col=(.62,.25,.075),ro=.8); e=bpy.data.objects.new('skiff',None); K.COL.objects.link(e); n=17; m=9; V=[]
    for i in range(n):
        x=-1+2*i/(n-1); w=.27*(1-abs(x)**2.6)**.8+.004; sh=.10*x*x+.02
        for j in range(m): a=pi*j/(m-1); V.append((x*L/2*(1+.06*sin(a)),-cos(a)*w*L/2,(-sin(a)**.7*.20*(1-.55*abs(x)**3)+sh+.12)*L*.75))
    o=K.mesh('h',V,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)],hull,60); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=L*.03; o.parent=e
    o=K.tube('mast',[(L*.06,0,.0),(L*.06,0,L*.98)],L*.016,hull); o.parent=e
    S=[];q=9
    for i in range(q):
        for j in range(q): t=i/(q-1); s=j/(q-1); S.append((L*.05-L*.50*s*(1-t*.82),L*.11*sin(pi*s)*(1-t*.6),L*(.20+.74*t)+L*.05*s))
    o=K.mesh('s',S,[(i*q+j,i*q+j+1,(i+1)*q+j+1,(i+1)*q+j) for i in range(q-1) for j in range(q-1)],sail,180); o.parent=e; e.location=loc; e.rotation_euler=(radians(7),radians(9),yaw)

# FREQ 006 interiors and streets: bedroom 4:45 AM, Athens street before dawn, stairwell. Metres.
import math, numpy as np, bpy
from mathutils import Vector, Quaternion, Matrix
import world as w
def lamp(kind,loc,tgt,e,col,**k):
    l=bpy.data.lights.new(kind,kind); l.energy=e; l.color=col
    for a,b in k.items(): setattr(l,a,b)
    o=bpy.data.objects.new(kind,l); o.location=loc
    if tgt is not None: o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    w.sc.collection.objects.link(o); return o
def sky(light,s):
    wd=bpy.data.worlds.new('w'); w.sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{w.HERE}/tex/sky_{light}.hdr'); nt.links.new(e.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=s
def soft(o,seg=3,wd=.03):
    m=o.modifiers.new('b','BEVEL'); m.width=wd; m.segments=seg; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); return o
def room():
    w.HZ=((.02,.02,.03),900); sky('night',.10)
    FL=w.mat('floor',(.2,.12,.07),.38,'wood',.5,haze=False,bump=.35); WL=w.mat('wall',(.135,.125,.13),.92,haze=False); WD=w.mat('oak',(.10,.055,.03),.5,haze=False); SH=w.mat('sheet',(.16,.155,.17),.95,haze=False); BL=w.mat('blind',(.05,.045,.045),.7,haze=False); DK=w.mat('dk',(.02,.02,.022),.6,haze=False); GD=w.mat('goldp',(.6,.36,.10),.35,haze=False)
    X0,X1,Y0,Y1,H=-2.4,2.2,-2.6,2.6,2.7
    w.mesh('floor',[(X0,Y0,0),(X1,Y0,0),(X1,Y1,0),(X0,Y1,0)],[(0,1,2,3)],[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)],FL)
    B=w.Boxes(); t=.12; B.add((0,Y1+t/2),(1,0),2.6,t/2,0,H); B.add((0,Y0-t/2),(1,0),2.6,t/2,0,H); B.add((0,0),(1,0),2.6,2.8,H,H+.1,bottom=True); B.add((X1+t/2,0),(1,0),t/2,2.7,0,H)
    wx=X0-t/2; B.add((wx,-1.95),(1,0),t/2,.75,0,H); B.add((wx,1.75),(1,0),t/2,.95,0,H); B.add((wx,-.2),(1,0),t/2,1.0,0,.85,bottom=True); B.add((wx,-.2),(1,0),t/2,1.0,2.25,H,bottom=True); B.done('walls',WL)
    B=w.Boxes()
    for i in range(22): 
        z=.88+i*.063; k=len(B.v); a=.55; dx,dz=.021*math.cos(a),.021*math.sin(a); B.v+=[(wx+.07-dx,-1.2,z-dz),(wx+.07+dx,-1.2,z+dz),(wx+.07+dx,.8,z+dz),(wx+.07-dx,.8,z-dz)]; B.f.append((k,k+1,k+2,k+3)); B.uv+=[(0,0)]*4
    B.done('blind',BL)
    B=w.Boxes(); B.add((1.15,.9),(1,0),1.02,.80,.10,.34); B.add((2.13,.9),(1,0),.05,.86,0,1.05); soft(B.done('bed',WD),2,.012)
    B=w.Boxes(); B.add((1.13,.9),(1,0),1.0,.77,.34,.53); soft(B.done('mattress',SH),4,.06)
    # rumpled cover, pushed aside
    n=44; g=[]; f=[]; rg=np.random.default_rng(4); ph=rg.uniform(0,6,8)
    for i in range(n):
        for j in range(n):
            u,v=i/(n-1),j/(n-1); x=.62+u*1.05; y=.62+v*1.02; e=min(u,1-u,v,1-v)*7
            z=.545+.05*min(1,e)+.030*math.sin(u*15+3*math.sin(v*5+ph[0]))*min(1,e)+.022*math.sin(v*21+u*9+ph[1])*min(1,e)-(.16*max(0,(v-.90)/.10)**1.2)
            g.append((x+.02*math.sin(v*11),y+.02*math.sin(u*13),z))
    f=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)]; w.mesh('cover',g,f,None,SH,True)
    # shoes by the bed, door, frame with a gold edge
    B=w.Boxes(); B.add((-.60,Y0+.02),(1,0),.45,.03,0,2.08); B.done('door',WD); B=w.Boxes(); B.add((-.26,Y0+.07),(1,0),.02,.02,1.0,1.04); B.done('knob',GD)
    lamp('SPOT',(-6.2,-1.0,4.0),(-.1,.15,.0),5200,(1,.56,.20),spot_size=.95,spot_blend=.2,shadow_soft_size=.05)
    lamp('AREA',(1.2,-2.2,2.5),(.2,.6,.3),16,(.35,.45,1.0),size=1.6)
def street(y1=170):
    w.HZ=((.050,.048,.085),190); sky('night',1.1); rg=np.random.default_rng(8)
    PV=w.mat('cob',(.2,.18,.16),.42,'pave',.42,bump=.8); 
    ms=[w.mat(f'fac{i}',c,.9,'plaster',.18,bump=.3) for i,c in enumerate([0,1,2])] if False else [w.mat(f'fac{i}',c,.9) for i,c in enumerate([(.36,.27,.18),(.30,.22,.16),(.40,.33,.25),(.26,.20,.17)])]
    TR=w.mat('trim',(.42,.36,.28),.8); SHU=[w.mat(f'shu{i}',c,.7) for i,c in enumerate([(.03,.055,.06),(.06,.035,.025),(.035,.045,.03)])]; WN=w.mat('lit',(1,.58,.22),1,emit=1.6); DKW=w.mat('dkw',(.012,.014,.02),.15); MT=w.mat('iron',(.02,.02,.022),.5); LG=w.mat('lamp',(1,.62,.25),1,emit=22,haze=False)
    slope=lambda y: max(0,y)*.045
    n=60; ys=np.linspace(-30,y1,n); w.mesh('road',[(x,y,slope(y)+(.0 if abs(x)<3 else .0)) for y in ys for x in(-3.2,3.2)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],[(x,y) for i in range(n-1) for x,y in((-3.2,ys[i]),(3.2,ys[i]),(3.2,ys[i+1]),(-3.2,ys[i+1]))],PV)
    F=[w.Boxes() for _ in ms]; T=w.Boxes(); S=[w.Boxes() for _ in SHU]; L=w.Boxes(); D=w.Boxes(); I=w.Boxes()
    for s in(-1,1):
        y=-30.
        while y<y1:
            b=rg.uniform(6.5,10.5); h=rg.choice([2,2,3])*3.3+.6; z=slope(y); c=(s*(3.2+4),y+b/2); F[rg.integers(4)].add(c,(1,0),4,b/2-.03,z-2,z+h); T.add((s*3.15,y+b/2),(1,0),.16,b/2,z+h-.02,z+h+.22,bottom=True); T.add((s*3.17,y+b/2),(1,0),.05,b/2,z,z+.7)
            k=max(2,int(b/2.6)); sh=rg.integers(3)
            for fl in range(int(h/3.3)):
                for q in range(k):
                    yy=y+(q+.5)*b/k; zz=slope(yy)+fl*3.3+(.95 if fl else .1); H=1.75 if fl else 2.35; lit=rg.random()<.09 and fl
                    (L if lit else D).add((s*3.17,yy),(1,0),.03,.5,zz,zz+H); T.add((s*3.14,yy),(1,0),.07,.62,zz+H,zz+H+.14,bottom=True)
                    if fl:
                        T.add((s*3.12,yy),(1,0),.10,.62,zz-.10,zz)
                        for e in(-1,1): S[sh].add((s*3.12,yy+e*(.76 if lit else .27)),(1,0),.03,.26,zz+.02,zz+H-.02)
                    if fl==1 and q==k//2 and rg.random()<.6:
                        T.add((s*2.72,yy),(1,0),.48,1.15,zz-.95-.12,zz-.95,bottom=True)
                        for u in np.arange(-1.1,1.12,.11): I.add((s*2.26,yy+u),(1,0),.008,.008,zz-.95,zz+.05)
                        I.add((s*2.26,yy),(1,0),.02,1.14,zz+.03,zz+.07,bottom=True)
            y+=b
    for b,m in zip(F,ms): b.done('fac',m)
    for b,m in zip(S,SHU): b.done('shut',m)
    T.done('trim',TR); L.done('lit',WN); D.done('dkw',DKW); I.done('iron',MT)
    I=w.Boxes(); G=w.Boxes()
    for i,yy in enumerate(np.arange(-20,y1,14.)):
        s=1 if i%2 else -1; z=slope(yy)+4.1; I.add((s*2.75,yy),(1,0),.42,.02,z+.42,z+.46,bottom=True); G.add((s*2.35,yy),(1,0),.10,.10,z,z+.30,bottom=True); I.add((s*2.35,yy),(1,0),.14,.14,z+.30,z+.36,bottom=True)
        lamp('POINT',(s*2.28,yy,z-.08),None,150,(1,.60,.24),shadow_soft_size=.09)
    I.done('arms',MT); G.done('lamps',LG)
    # the floodlit Acropolis closing the street
    a,b=w.Vector((0,430,0)),0; RK=w.mat('rock2',(.36,.27,.18),1,haze=False,emit=0); MB=w.mat('acro2',(1.0,.66,.32),.8,haze=False,emit=.85); RE=w.mat('rocklit',(.50,.27,.10),1,haze=False,emit=.16)
    rg=np.random.default_rng(2); v=[];f=[]; na=90
    zt=slope(y1)+92
    for i,(q,h) in enumerate([(1.0,0),(.90,.35),(.84,.62),(.80,.86),(.76,1.0),(.0,1.0)]):
        for j in range(na):
            t=2*math.pi*j/na; r=1+.05*math.sin(3*t)+.03*math.sin(11*t+i)+.02*rg.normal(); v.append((150*q*r*math.cos(t),430+80*q*r*math.sin(t),h*zt+(0 if h in(0,1.) else 5*math.sin(19*t+i*2))))
    f=[(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(5) for j in range(na)]; w.mesh('rock',v,f,None,RE)
    B=w.Boxes(); P=lambda x,y:(x+8,372+y)
    B.add(P(0,0),(1,0),35.5,16,zt,zt+1.8)
    for i in range(17): B.add(P(-34+i*4.25,-14.6),(1,0),.95,.95,zt+1.8,zt+12.2); B.add(P(-34+i*4.25,14.6),(1,0),.95,.95,zt+1.8,zt+12.2)
    B.add(P(0,-14.6),(1,0),35.2,1.2,zt+12.2,zt+15.4,bottom=True); B.add(P(0,0),(1,0),27,8,zt+1.8,zt+9.5)
    for s in(-1,1): B.add(P(s*34,0),(1,0),1.2,15.6,zt+12.2,zt+15.4,bottom=True)
    B.add((0,430-61),(1,0),112,1,zt-12,zt+1.5); B.done('parth2',MB)
    return slope
def bend(arm,turns):
    # world-space bone turns: {bone suffix:(axis,degrees)}
    if arm.animation_data: arm.animation_data.action=None
    for n,(ax,deg) in turns:
        b=next(p for p in arm.pose.bones if p.name.endswith(n) or p.name.endswith('10'+n)); M=arm.matrix_world@b.matrix; q=Quaternion(Vector(ax),math.radians(deg)).to_matrix().to_4x4(); T=Matrix.Translation(M.translation); b.matrix=arm.matrix_world.inverted()@(T@q@T.inverted()@M); bpy.context.view_layer.update()

def tunnel():
    w.HZ=((.10,.055,.02),60); sky('night',.02); ST=w.mat('vault',(.42,.36,.29),.85,'marble',1.,bump=.5); PV=w.mat('tfloor',(.3,.27,.23),.5,'pave',.3,bump=.6); EN=w.mat('end',(1,.60,.24),1,haze=False,emit=9)
    n=20; L=46.; R=1.9; v=[];f=[];uv=[]; ys=np.linspace(-4,L,40); pr=[(-R,0),(-R,1.5)]+[(-R*math.cos(a),1.5+R*.95*math.sin(a)) for a in np.linspace(0,math.pi,n)[1:-1]]+[(R,1.5),(R,0)]
    k=len(pr)
    for y in ys: v+=[(x,y,z) for x,z in pr]
    for i in range(len(ys)-1):
        for j in range(k-1): f.append((i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j)); u0,u1=ys[i]/16,ys[i+1]/16; r=(j*3)%8/8; uv+=[(u0,r),(u0,r+.12),(u1,r+.12),(u1,r)]
    w.mesh('vault',v,f,uv,ST); w.mesh('tf',[(-R,-4,0),(R,-4,0),(R,L,0),(-R,L,0)],[(0,1,2,3)],[(-R,-4),(R,-4),(R,L),(-R,L)],PV)
    w.mesh('glow',[(-R,L,0),(R,L,0),(R,L,3.4),(-R,L,3.4)],[(0,1,2,3)],None,EN); lamp('AREA',(0,L-.5,1.6),(0,0,1.0),2600,(1,.60,.26),size=3.2); lamp('POINT',(0,-3.5,2.6),None,14,(.35,.45,1),shadow_soft_size=.4)

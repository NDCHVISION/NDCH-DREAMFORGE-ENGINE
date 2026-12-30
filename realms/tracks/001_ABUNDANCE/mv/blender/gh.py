"""ABUNDANCE world: glasshouse (after the Palm House, Kew), beds, gallery, stair, terraces, track, valley.
X = hall axis, west -X (arrival), east +X (sunrise). Z up, metres. Floor z=0. python3 gh.py -> gh.blend"""
import bpy,bmesh,math,os,random,sys
import numpy as np
from mathutils import Vector,Matrix,noise
import ext as E
from ext import N,tex,flat,paint,me,lathe,box,tube,ring,link,load
R_=E.ROOT; rng=np.random.default_rng(11); random.seed(11)
HL=18.; HW=6.; ZS=3.0; ZR=4.4; DR=7.2; DZ=6.0; DH=6.0; GZ=5.6; GI=5.3; GO=6.95; ST=(0.,-4.0); NT=27; RISE=GZ/NT; PL=.7; ANG=18.
prof=lambda y:ZS+ZR*math.sqrt(max(0,1-(y/HW)**2))
class Bars:
    """many flat iron bars in one mesh"""
    def __init__(s): s.v=[];s.f=[]
    def bar(s,pts,w,d,n):
        """sweep a w x d rectangle along pts; n = outward normal(s)"""
        P=[Vector(p) for p in pts]; k=len(P); b=len(s.v)
        for i,p in enumerate(P):
            t=(P[min(i+1,k-1)]-P[max(i-1,0)]).normalized(); no=Vector(n[i] if isinstance(n,list) else n); no=(no-t*no.dot(t)).normalized(); sd=t.cross(no)
            for a,c in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)): s.v.append(p+sd*w*a+no*d*c)
        for i in range(k-1):
            for q in range(4): a=b+i*4; s.f.append((a+q,a+(q+1)%4,a+4+(q+1)%4,a+4+q))
        s.f+=[(b+3,b+2,b+1,b),(b+4*k-4,b+4*k-3,b+4*k-2,b+4*k-1)]
    def out(s,name,mat,c): return me(name,s.v,s.f,mat,False,c)
def hallpt(x,u):
    """u 0..1 from south springing up over the ridge to north springing"""
    th=math.pi*(1-u); y=HW*math.cos(th); z=ZS+ZR*math.sin(th); return Vector((x,-y if False else y*-1*-1,z)),Vector((0,math.cos(th)/HW,math.sin(th)/ZR)).normalized()
inside_drum=lambda x,y:x*x+y*y<DR*DR-.02
def glassmat(name='M_glass',wet=0.,dirt=.10,tint=(.93,.975,.955)):
    k=N(name); k.n.remove(k.b); t=k.a('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*tint,1); g=k.a('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; g.inputs[0].default_value=(1,1,1,1)
    ge=k.a('ShaderNodeNewGeometry'); nz=k.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.6; nz.inputs['Detail'].default_value=2; k.c(ge.outputs['Position'],nz.inputs[0]); bp=k.a('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.05; h=nz.outputs[0]
    if wet:
        vo=k.a('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=70; k.c(ge.outputs['Position'],vo.inputs[0]); dr=k.rng(vo.outputs['Distance'],.42,.10); h=k.math('ADD',h,k.math('MULTIPLY',dr,.05*wet))
    k.c(h,bp.inputs['Height']); k.c(bp.outputs[0],g.inputs['Normal']); fr=k.a('ShaderNodeFresnel'); fr.inputs[0].default_value=1.52; k.c(bp.outputs[0],fr.inputs['Normal'])
    m=k.a('ShaderNodeMixShader'); k.c(k.math('MULTIPLY',fr.outputs[0],1.7,True),m.inputs[0]); k.c(t.outputs[0],m.inputs[1]); k.c(g.outputs[0],m.inputs[2])
    d=k.a('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value=(.75,.78,.72,1); n2=k.a('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=.9; n2.inputs['Detail'].default_value=9; n2.inputs['Roughness'].default_value=.7; k.c(ge.outputs['Position'],n2.inputs[0])
    m2=k.a('ShaderNodeMixShader'); k.c(k.math('MULTIPLY',k.rng(n2.outputs[0],.42,.72,.12,1.),dirt),m2.inputs[0]); k.c(m.outputs[0],m2.inputs[1]); k.c(d.outputs[0],m2.inputs[2])
    lp=k.a('ShaderNodeLightPath'); m3=k.a('ShaderNodeMixShader'); t2=k.a('ShaderNodeBsdfTransparent'); t2.inputs[0].default_value=(.86,.90,.87,1); k.c(lp.outputs['Is Shadow Ray'],m3.inputs[0]); k.c(m2.outputs[0],m3.inputs[1]); k.c(t2.outputs[0],m3.inputs[2]); k.c(m3.outputs[0],k.o.inputs[0]); return k
def floormat():
    """old stone: water sits in the joints first, then in the low slabs; a thin sharp waterline, damp stone round it"""
    k=tex('M_floor','rectangular_paving',2.6,tint=(.80,.86,.88,1),val=.55,sat=.35,nstr=2.2); b=k.b; ro=b.inputs['Roughness']; src=ro.links[0].from_socket; base=b.inputs['Base Color'].links[0].from_socket; nrm=b.inputs['Normal'].links[0].from_socket
    tc=k.a('ShaderNodeTexCoord'); n=k.a('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.42; n.inputs['Detail'].default_value=3; k.c(tc.outputs['Object'],n.inputs[0]); bw=k.a('ShaderNodeRGBToBW'); k.c(base,bw.inputs[0])
    low=k.math('ADD',n.outputs[0],k.math('MULTIPLY',k.math('SUBTRACT',.115,bw.outputs[0]),1.9)); wet=k.rng(low,.635,.650); damp=k.rng(low,.47,.62)
    n2=k.a('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=3.; n2.inputs['Detail'].default_value=9; k.c(tc.outputs['Object'],n2.inputs[0]); c=k.mix(k.rng(n2.outputs[0],.45,.7),base,(.045,.034,.022,1)); c=k.mix(damp,c,k.mix(1.,c,(.42,.42,.44,1),'MULTIPLY')); k.c(c,b.inputs['Base Color'])
    r=k.mix(damp,src,(.34,.34,.34,1)); k.c(k.mix(wet,r,(.03,.03,.03,1)),ro)
    ge=k.a('ShaderNodeNewGeometry'); mx=k.a('ShaderNodeMix'); mx.data_type='VECTOR'; k.c(wet,mx.inputs[0]); k.c(nrm,mx.inputs[4]); k.c(ge.outputs['Normal'],mx.inputs[5]); k.c(mx.outputs[1],b.inputs['Normal']); return k
def build_stair(c,iron,gm):
    s=Bars(); tv=[];tf=[]; TA=lambda i:-math.pi/2-2*math.pi*(NT-1-i)*ANG/360.
    for i in range(NT):
        a=TA(i); z=RISE*(i+1); w=math.radians(ANG+.5)
        P=[]
        for q in(-.5,.5):
            for r in(.10,1.12): P.append((ST[0]+r*math.cos(a+q*w*1.12),ST[1]+r*math.sin(a+q*w*1.12)))
        b=len(tv); 
        for zz in(z,z-.035): tv+= [(*P[0],zz),(*P[1],zz),(*P[3],zz),(*P[2],zz)]
        tf+=[(b,b+1,b+2,b+3),(b+7,b+6,b+5,b+4)]+[(b+q,b+4+q,b+4+(q+1)%4,b+(q+1)%4) for q in range(4)]
        for r in(1.08,): s.bar([(ST[0]+r*math.cos(a),ST[1]+r*math.sin(a),z),(ST[0]+r*math.cos(a),ST[1]+r*math.sin(a),z+.95)],.014,.014,(math.cos(a),math.sin(a),0))
    me('treads',tv,tf,gm,False,c)
    T=[(ST[0]+1.08*math.cos(TA(i)),ST[1]+1.08*math.sin(TA(i)),RISE*(i+1)+.95) for i in np.linspace(0,NT-1,120)]; s.bar(T,.04,.03,(0,0,1)); s.out('stairrail',iron,c)
def build_house(c):
    iron=paint('M_iron',(.20,.225,.185),.68,1.,9.); dark=paint('M_dark',(.035,.040,.036),.45,.8,8.); gl=glassmat(); gr=tex('M_granite','rocks_ground_02' if 0 else 'castle_brick_02_white',1.5,tint=(.80,.78,.72,1),val=.55,sat=.6,nstr=1.5,big=1.2); fl=floormat(); wood=tex('M_wood','oak_wood_planks',1.2,val=.6)
    big=Bars(); sm=Bars(); gv=[];gf=[]
    U=np.linspace(0,1,41)
    def seg(P,n,w,d,B,ok):
        run=[];rn=[]
        for p,q in zip(P,n):
            if ok(p): run.append(p); rn.append(q)
            else:
                if len(run)>1: B.bar(run,w,d,rn)
                run=[];rn=[]
        if len(run)>1: B.bar(run,w,d,rn)
    ok=lambda p:not inside_drum(p.x,p.y)
    xs=np.arange(-HL,HL+.01,.6)
    for i,x in enumerate(xs):
        main=i%4==0; P=[];Q=[]
        for s in(-1,): 
            P+=[Vector((x,HW,z)) for z in np.linspace(PL,ZS,8)[:-1]]; Q+=[Vector((0,1,0))]*7
        for u in U: p,n=hallpt(x,1-u) ; P.append(p); Q.append(n)
        P+=[Vector((x,-HW,z)) for z in np.linspace(ZS,PL,8)[1:]]; Q+=[Vector((0,-1,0))]*7
        if P[8].y<0: P=[Vector((p.x,-p.y,p.z)) if 7<=j<48 else p for j,p in enumerate(P)]; Q=[Vector((q.x,-q.y,q.z)) if 7<=j<48 else q for j,q in enumerate(Q)]
        if main: 
            inn=[p-q*.09 for p,q in zip(P,Q)]; seg(inn,Q,.07,.20,big,ok)
        else: seg(P,Q,.022,.045,sm,ok)
    # purlins
    for u in np.linspace(0,1,13):
        p0,n=hallpt(0,u)
        for sx in(-1,1):
            x0=math.sqrt(max(0,DR*DR-p0.y**2)); big.bar([(sx*x0,p0.y,p0.z),(sx*HL,p0.y,p0.z)],.045,.06,n)
    for sy in(-1,1):
        x0=math.sqrt(DR*DR-HW*HW)
        for sx in(-1,1):
            for z,w in((1.85,.045),(PL+.04,.12)): big.bar([(sx*x0,sy*HW,z),(sx*HL,sy*HW,z)],w,.07,(0,sy,0))
    # hall glass
    def quad(a,b,c_,d): i=len(gv); gv.extend([a,b,c_,d]); gf.append((i,i+1,i+2,i+3))
    for i in range(len(xs)-1):
        x0,x1=xs[i],xs[i+1]; L=[(HW,PL),(HW,1.85),(HW,ZS)]; pr=[]
        for u in np.linspace(0,1,25): p,_=hallpt(0,u); pr.append((p.y,p.z))
        if pr[0][0]<0: pr=pr[::-1]
        A=[(HW,PL),(HW,1.85)]+pr+[(-HW,1.85),(-HW,PL)]
        for (y0,z0),(y1,z1) in zip(A,A[1:]):
            if any(inside_drum(x,y) for x in(x0,x1) for y in(y0,y1)): continue
            quad((x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1))
    # drum and dome
    op=lambda p:not(abs(p.y)<HW-.02 and p.z<prof(p.y)-.02 and abs(p.x)>3.9)
    def dpt(a,k):
        if k<=0: z=PL+(DZ-PL)*(1+k); return Vector((DR*math.cos(a),DR*math.sin(a),z)),Vector((math.cos(a),math.sin(a),0))
        th=k*math.acos(1.25/DR); r=DR*math.cos(th); return Vector((r*math.cos(a),r*math.sin(a),DZ+DH*math.sin(th))),Vector((math.cos(a)*math.cos(th)/DR,math.sin(a)*math.cos(th)/DR,math.sin(th)/DH)).normalized()
    K_=np.r_[np.linspace(-1,0,25)[:-1],np.linspace(0,1,29)]; ND=72
    for i in range(ND):
        a=2*math.pi*(i+.0)/ND; main=i%3==0; pn=[dpt(a,k) for k in K_]; 
        if not main and i%3 and False: pass
        P=[p for p,_ in pn]; Q=[n for _,n in pn]
        if main: seg([p-n*.09 for p,n in pn],Q,.075,.21,big,lambda p:op(p*1.0))
        else: seg(P if True else P,Q,.022,.045,sm,op)
        a1=2*math.pi*(i+1)/ND
        for k0,k1 in zip(K_,K_[1:]):
            q=[dpt(a,k0)[0],dpt(a1,k0)[0],dpt(a1,k1)[0],dpt(a,k1)[0]]
            if all(op(p) for p in q): quad(*q)
    for k,w in((0,.16),(.14,.05),(.28,.05),(.42,.05),(.56,.05),(.70,.05),(.85,.05),(1.,.14),(-.33,.05),(-.66,.05)):
        A=[dpt(a,k) for a in np.linspace(0,2*math.pi,145)]; seg([p for p,_ in A],[n for _,n in A],w,.08,big,op)
    for sx in(-1,1):   # crossing arches
        Y=[HW*math.sin(t) for t in np.linspace(-math.pi/2,math.pi/2,49)]; A=[Vector((sx*math.sqrt(DR*DR-y*y),y,prof(y))) for y in Y]; big.bar(A,.16,.24,[Vector((0,p.y/HW**2,(p.z-ZS)/ZR**2+1e-4)).normalized() for p in A])
        for sy in(-1,1): big.bar([(sx*3.98,sy*HW,PL),(sx*3.98,sy*HW,ZS)],.18,.24,(0,sy,0))
    zt=DZ+DH*math.sin(math.acos(1.25/DR))
    for i in range(16): a=2*math.pi*i/16; big.bar([(1.25*math.cos(a),1.25*math.sin(a),zt),(1.25*math.cos(a),1.25*math.sin(a),zt+1.3)],.04,.05,(math.cos(a),math.sin(a),0)); a1=2*math.pi*(i+1)/16; quad(*[(1.25*math.cos(q),1.25*math.sin(q),z) for q,z in((a,zt),(a1,zt),(a1,zt+1.3),(a,zt+1.3))])
    lathe('cupcap',[(1.42,zt+1.28),(1.45,zt+1.36),(1.2,zt+1.62),(.6,zt+1.95),(.16,zt+2.12),(.10,zt+2.4),(.17,zt+2.52),(.10,zt+2.64),(.03,zt+2.9),(.0001,zt+3.25)],48,iron,c)
    # gables
    for sx,dw,dh in((-1,1.15,2.6),(1,1.6,3.3)):
        x=sx*HL
        for y in np.arange(-HW+.6,HW-.1,.6):
            y=float(y); z0=dh if abs(y)<dw-.05 else PL; sm.bar([(x,y,z0),(x,y,prof(y))],.024,.05,(sx,0,0))
        for z in(dh,4.4,5.6,6.6):
            ym=HW if z<=ZS else HW*math.sqrt(max(0,1-((z-ZS)/ZR)**2)); big.bar([(x,-ym,z),(x,ym,z)],.07 if z==dh else .045,.10,(sx,0,0))
        for sy in(-1,1): big.bar([(x,sy*dw,0),(x,sy*dw,dh+.02)],.11,.16,(sx,0,0)); big.bar([(x,sy*dw,1.85),(x,sy*HW,1.85)],.04,.07,(sx,0,0))
        Y=np.linspace(-HW,HW,41)
        for y0,y1 in zip(Y,Y[1:]):
            ym=(y0+y1)/2; z0=dh if abs(ym)<dw else PL; zz=[z0]+[z for z in(dh,4.4,5.6,6.6) if z0<z<min(prof(y0),prof(y1))]
            for i,z in enumerate(zz):
                t=i==len(zz)-1; quad((x,y0,z),(x,y1,z),(x,y1,prof(y1) if t else zz[i+1]),(x,y0,prof(y0) if t else zz[i+1]))
    big.out('ribs',iron,c); sm.out('glazing',iron,c); o=me('glass',gv,gf,gl,False,c)
    # plinth
    x0=math.sqrt(DR*DR-HW*HW)
    for sy in(-1,1):
        for sx in(-1,1): box('pl',(HL-x0+.1,.36,PL),(sx*(HL+x0)/2,sy*HW,PL/2),gr,c)
    for sx,dw in((-1,1.15),(1,1.6)):
        for sy in(-1,1): box('pl',(.36,HW-dw,PL),(sx*HL,sy*(HW+dw)/2,PL/2),gr,c)
    v=[];f=[]
    for sy in(-1,1):
        A=np.linspace(math.radians(56.4),math.radians(123.6),28)
        for a in A:
            for r,z in((DR-.18,0),(DR-.18,PL),(DR+.18,PL),(DR+.18,0)): v.append((r*math.cos(a),sy*r*math.sin(a),z))
        b=len(v)-len(A)*4
        for i in range(len(A)-1):
            for q in range(3): a=b+i*4+q; f.append((a,a+1,a+5,a+4))
    me('plr',v,f,gr,False,c)
    # floor, kerbs, beds
    box('floor',(2*HL+.2,4.4,.10),(0,0,-.05),fl,c); lathe('floor_d',[(.0001,0),(4.4,0),(4.4,-.1)],64,fl,c).location=(0,0,.004); lathe('floor_o',[(4.2,-.02),(DR,-.02)],64,gr,c)
    soil=tex('M_soil','brown_mud_03',1.3,val=.40,sat=.9,nstr=.8); [soil.m.node_tree.links.remove(q) for q in list(soil.b.inputs['Roughness'].links)]; soil.b.inputs['Roughness'].default_value=.95; soil.b.inputs['Specular IOR Level'].default_value=.10
    BED=[]
    for sx in(-1,1):
        for sy in(-1,1):
            xa,xb=(5.4,HL-1.0) if sx>0 else (5.4,HL-3.4); ya,yb=1.75,5.45; cx=sx*(xa+xb)/2; cy=sy*(ya+yb)/2; L_=xb-xa; W_=yb-ya; BED.append((cx,cy,L_,W_))
            for dy in(-1,1): box('kerb',(L_+.24,.12,.46),(cx,cy+dy*(W_/2+.06),.23),gr,c,bev=.02)
            for dx in(-1,1): box('kerb',(.12,W_,.46),(cx+dx*(L_/2+.06),cy,.23),gr,c,bev=.02)
            nx,ny=int(L_/.07),int(W_/.07); X,Y=np.meshgrid(np.linspace(-L_/2,L_/2,nx),np.linspace(-W_/2,W_/2,ny),indexing='ij'); Z=np.array([[.40+.05*noise.noise(Vector((x*1.7+cx,y*1.7+cy,0)))+.035*noise.noise(Vector((x*6+cx,y*6,3)))+.018*noise.noise(Vector((x*17,y*17+cx,5))) for y in Y[0]] for x in X[:,0]]); V=np.stack([X+cx,Y+cy,Z],-1).reshape(-1,3); F=[(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(nx-1) for j in range(ny-1)]; me('bed',V,F,soil,True,c)
    # gallery
    g=Bars(); A=np.linspace(0,2*math.pi,145)
    gm=tex('M_grate','metal_plate_02',.8,val=.45); v=[];f=[]
    for a in A[:-1]:
        for r,z in((GI,GZ),(GO,GZ),(GO,GZ-.05),(GI,GZ-.05)): v.append((r*math.cos(a),r*math.sin(a),z))
    n=len(A)-1
    hole=lambda a:False
    for i in range(n):
        for q in range(4): f.append((i*4+q,i*4+(q+1)%4,((i+1)%n)*4+(q+1)%4,((i+1)%n)*4+q))
    me('gal',v,f,gm,False,c)
    gate=lambda a:abs((a-(-math.pi/2)+math.pi)%(2*math.pi)-math.pi)<.13     # the stair lands here
    for z,w,d in((GZ+1.05,.055,.035),(GZ+.55,.02,.02),(GZ+.10,.02,.02),(GZ-.10,.05,.22)):
        P=[Vector((GI*math.cos(a),GI*math.sin(a),z)) for a in A]; seg(P,[Vector((0,0,1)) if z>GZ+.9 else Vector((p.x,p.y,0)).normalized() for p in P],w,d,g,(lambda p:not gate(math.atan2(p.y,p.x))) if z>GZ else (lambda p:True))
    for i in range(216):
        a=2*math.pi*i/216
        if gate(a): continue
        m=i%9==0; g.bar([(GI*math.cos(a),GI*math.sin(a),GZ),(GI*math.cos(a),GI*math.sin(a),GZ+1.05)],.035 if m else .012,.035 if m else .012,(math.cos(a),math.sin(a),0))
    for i in range(24):
        a=2*math.pi*i/24; e=Vector((math.cos(a),math.sin(a),0)); 
        P=[e*(DR-.12)+Vector((0,0,GZ-1.3)),e*(DR-.35)+Vector((0,0,GZ-.75)),e*(DR-.85)+Vector((0,0,GZ-.34)),e*(GI+.1)+Vector((0,0,GZ-.12))]
        if op(e*DR+Vector((0,0,GZ-1.3))): g.bar(P,.03,.06,Vector((0,0,1))+e*-1)
        g.bar([e*GI+Vector((0,0,GZ-.09)),e*GO+Vector((0,0,GZ-.09))],.05,.08,(0,0,1))
    g.out('galrail',iron,c)
    # spiral stair, 27 treads x 0.207 m
    build_stair(c,iron,gm)
    lathe('newel',[(.085,0),(.085,GZ+1.1),(.12,GZ+1.14),(.07,GZ+1.24),(.0001,GZ+1.28)],24,iron,c).location=(ST[0],ST[1],0)
    # doors: leaves hinged so they can be posed
    for nm,x,dw,dh in(('DW',-HL,1.15,2.6),('DE',HL,1.6,3.3)):
        for sy in(-1,1):
            e=bpy.data.objects.new(f'{nm}{"S" if sy<0 else "N"}',None); link(e,c); e.location=(x,sy*(dw-.06),0); b=Bars(); w=dw-.07; s_=-sy
            for y in(0.05,w-.04): b.bar([(0,s_*y,.02),(0,s_*y,dh-.05)],.09,.055,(1,0,0))
            for z,h in((.16,.28),(1.05,.09),(dh-.10,.10)): b.bar([(0,s_*.05,z),(0,s_*(w-.04),z)],h,.055,(1,0,0))
            for y in np.linspace(.05,w-.04,4)[1:-1]: b.bar([(0,s_*y,.3),(0,s_*y,dh-.12)],.022,.04,(1,0,0))
            for z in np.linspace(1.05,dh-.10,4)[1:-1]: b.bar([(0,s_*.05,z),(0,s_*(w-.04),z)],.022,.04,(1,0,0))
            o=b.out(nm,dark,c); o.parent=e; q=me(nm+'g',[(0,s_*.05,.16),(0,s_*(w-.04),.16),(0,s_*(w-.04),dh-.1),(0,s_*.05,dh-.1)],[(0,1,2,3)],gl,False,c); q.parent=e
            br=bpy.data.materials.get('M_brass') or flat('M_brass',(.42,.27,.09),.30,1.).m; h=tube(nm+'h',[(.03,s_*(w-.10),1.0),(.09,s_*(w-.10),1.0),(.09,s_*(w-.10),1.32),(.03,s_*(w-.10),1.32)],.013,type('q',(),{'m':br}),c); h.parent=e; h2=tube(nm+'h2',[(-.03,s_*(w-.10),1.0),(-.09,s_*(w-.10),1.0),(-.09,s_*(w-.10),1.32),(-.03,s_*(w-.10),1.32)],.013,type('q',(),{'m':br}),c); h2.parent=e
    # door sill steps, west and east
    for x in(-HL-.55,HL+.75): box('sill',(1.3,4.2,.16),(x,0,-.09),gr,c,bev=.02)
    box('fore',(2.80,7.0,.30),(HL+1.30,0,-.12),fl,c,bev=.03)
    for i in range(8): box('estep',(.42,2.6,.40),(20.25+.34*i,0,-.20-.1875*i-.01),gr,c,bev=.02)
    # bell: hung under the cupola, wheel and rope to the gallery
    bz=11.35; brz=flat('M_bronze',(.32,.20,.085),.34,1.); BE=bpy.data.objects.new('BELL',None); link(BE,c); BE.location=(0,0,bz)
    b=lathe('bell',[(.0001,-.10),(.10,-.10),(.17,-.16),(.20,-.30),(.235,-.48),(.30,-.62),(.36,-.70),(.35,-.72),(.29,-.66),(.20,-.45),(.16,-.24),(.0001,-.18)],64,brz,c); b.parent=BE
    b=tube('clap',[(0,0,-.18),(0,0,-.66)],.018,dark,c); b.parent=BE; b=lathe('clapb',[(.0001,-.74),(.05,-.70),(.055,-.66),(.0001,-.60)],16,dark,c); b.parent=BE
    b=tube('yoke',[(0,-.55,0),(0,.55,0)],.05,dark,c); b.parent=BE; w=ring('wheel',.5,0,.018,dark,c,48); w.rotation_euler=(math.pi/2,0,0); w.location=(0,.45,0); w.parent=BE
    box('bbeam',(.14,2.4,.14),(0,0,bz+.12),dark,c)
    # lamps: storm lanterns on chains over the aisle
    LT=load('Lantern_01'); LX=[-15.6,-12.,-8.4,8.4,12.,15.6]; k=0; fp,fk=E.flame('hl',.036,.0075,42.)
    for x in LX:
        for sy in(-1,1):
            y=sy*1.45; z=2.55; e=bpy.data.objects.new(f'HL{k}',None); link(e,c); e.location=(x,y,z)
            for q in LT.values(): o=q.copy(); link(o,c); o.parent=e; o.visible_shadow=False
            f=lathe('hflame',fp,20,fk,c); f.location=(0,0,.096); f.parent=e; f.visible_shadow=False; f.name=f'HF{k}'
            l=bpy.data.lights.new(f'HP{k}','POINT'); l.energy=0; l.color=(1,.56,.22); l.shadow_soft_size=.05; lo=bpy.data.objects.new(f'HP{k}',l); lo.location=(0,0,.12); lo.parent=e; link(lo,c)
            tube('hc',[(x,y,z+.29),(x,y,prof(y)-.1)],.006,dark,c); k+=1
    return BED
def SA(i): return -math.pi/2-2*math.pi*(NT-1-i)*ANG/360.
# ------------------------------------------------------------------ land
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
TX0=22.6; TD=4.6; TH=.85; TN=10; T1=1.5
_ph=np.random.default_rng(5).uniform(0,6.28,(6,2))
def fbm(x,y,s):
    o=0
    for i in range(6): f=2.**i/s; o=o+np.sin(x*f*1.3+_ph[i,0]+1.7*np.sin(y*f*.7+_ph[i,1]))*np.cos(y*f*1.1+_ph[i,1]+1.3*np.sin(x*f*.6))/2.**i
    return o*.5
def track_y(x): return 3.2*np.sin((x+20)/23.)*sm((-x-21)/18.)
POND=(-30.6,-7.6,5.6,3.7)                                       # owner, Dec 30: a small pond by the track, on his lantern side
def pond_rho(x,y): cx,cy,rx,ry=POND; a=np.arctan2((y-cy)/ry,(x-cx)/rx); return np.hypot((x-cx)/rx,(y-cy)/ry)*(1+.07*np.sin(a*2+.7)+.05*np.sin(a*3+2.1)+.03*np.sin(a*5+.4))
def pond_level(): return float(_ground(POND[0]-1.6,POND[1]))
def ground(x,y):
    """the land, with the pond scooped into the slope: a mud lip on the uphill side, a low earth bank below it"""
    x=np.asarray(x,float); y=np.asarray(y,float); z=_ground(x,y); p=pond_rho(x,y); L=pond_level(); bk=L+.13+.05*np.sin(x*1.9+y*1.3); bed=L-.62*(1-np.clip(p,0,1)**2.2)-.02; k=sm((p-.93)/.17); inn=bed*(1-k)+bk*k; w=1-sm((p-1.10)/.55); return z*(1-w)+inn*w
def _ground(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); r=np.hypot(x,y)
    w=-9.5*sm((-x-21)/62.)                                   # west: the rise he climbs
    t=np.clip((x-TX0)/TD,0,TN); st=np.floor(t)+sm((t-np.floor(t)-.93)/.07); e=-TH*st*sm((62-np.abs(y))/8.)-(TH*TN*sm((x-TX0)/(TD*TN)))*(1-sm((62-np.abs(y))/8.))      # east: terraces
    e=e-T1*sm((x-20.6)/1.6)*sm((62-np.abs(y))/8.)
    s=-7.0*sm((np.abs(y)-13)/55.)*(1-sm((x-TX0+6)/6.))
    base=w+e+s-6*sm((r-90)/200.)
    hills=62*sm((r-240)/620.)*(.62+.38*np.sin(np.arctan2(y,x)*3+1.1)*np.cos(np.arctan2(y,x)*2))+26*sm((r-240)/500.)*fbm(x,y,260.)
    hills=hills*(1-.72*np.exp(-(np.arctan2(y,x)/.30)**2)*(x>0))      # a notch in the ridge where the sun comes up
    rough=.16*fbm(x,y,9.)*sm((r-24)/14.)*(1-sm((x-TX0+3)/3.)*sm((62-np.abs(y))/8.)*(x<TX0+TD*TN))+1.6*fbm(x,y,70.)*sm((r-60)/80.)
    d=np.abs(y-track_y(x)); tr=np.where(x<-18,1.,0.)*np.exp(-(d/2.1)**2); rut=np.where(x<-18,1.,0.)*(-.085*np.exp(-((d-.72)/.20)**2)+.02*np.exp(-(d/.3)**2)); crown=-.16*tr
    return base+hills+rough*(1-tr)+crown+rut
def walk(x,y):
    """what his boots stand on: the land plus every built surface (paving, door steps, terrace steps). Use this for feet, never ground()"""
    z=float(ground(x,y))
    if abs(x)<HL+.05 and abs(y)<6.: z=max(z,0.)
    if HL-.10<x<HL+2.70 and abs(y)<3.5: z=max(z,.03)
    if abs(y)<1.3:
        for i in range(8):
            if abs(x-20.25-.34*i)<.21: z=max(z,-.01-.1875*i)
    if abs(y)<1.0:
        for i in range(TN):
            u=x-(TX0+TD*(i+1)-.16)
            if .2<u<1.4:
                zt=float(ground(TX0+TD*(i+1)-1.36,0))
                for q in range(3):
                    if abs(u-.44-.33*q)<.18: z=max(z,zt-TH/4.*(q+1)+.03)
    return z
def land_mat():
    k=N('M_land'); ge=k.a('ShaderNodeTexCoord'); D=E.A+'t/'
    def im(t,key,sc,nc=False):
        d=D+t+'/'; e=[x for x in os.listdir(d) if x.startswith(key)][0]; mp=k.a('ShaderNodeMapping'); mp.inputs[3].default_value=(1/sc,)*3; k.c(ge.outputs['Object'],mp.inputs[0]); i=k.a('ShaderNodeTexImage'); i.image=E.img(d+e,nc); k.c(mp.outputs[0],i.inputs[0]); return i.outputs[0]
    at=k.a('ShaderNodeAttribute'); at.attribute_name='m'; sp=k.a('ShaderNodeSeparateColor'); k.c(at.outputs['Color'],sp.inputs[0]); tr,te,far=sp.outputs[:3]
    nz=k.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.12; nz.inputs['Detail'].default_value=7; k.c(ge.outputs['Object'],nz.inputs[0]); nn=nz.outputs[0]
    gv=k.a('ShaderNodeValue'); gv.name='GREEN'; gv.outputs[0].default_value=0.
    g1=im('withered_grass','diffuse',3.1); g2=im('leafy_grass','diffuse',2.7); gg=k.mix(k.math('MULTIPLY',k.rng(nn,.35,.6,.25,1.),1.),g1,g2); gg=k.mix(1.,gg,k.mix(gv.outputs[0],(.62,.60,.50,1),(.62,.86,.40,1)),'MULTIPLY')
    so=im('farm_soil','diffuse',2.4); mu=im('brown_mud_03','diffuse',2.2); c=k.mix(te,gg,k.mix(1.,so,(.62,.56,.52,1),'MULTIPLY')); c=k.mix(tr,c,k.mix(1.,mu,(.60,.55,.50,1),'MULTIPLY')); 
    # distance: field pattern
    vo=k.a('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=.0085; k.c(ge.outputs['Object'],vo.inputs[0]); hs=k.a('ShaderNodeSeparateColor'); k.c(vo.outputs['Color'],hs.inputs[0]); fa=k.mix(hs.outputs[0],k.mix(gv.outputs[0],(.055,.050,.026,1),(.060,.085,.022,1)),k.mix(gv.outputs[0],(.040,.032,.020,1),(.085,.095,.030,1))); c=k.mix(k.math('MULTIPLY',far,.8),c,fa)
    k.c(c,k.b.inputs['Base Color']); wv=k.a('ShaderNodeValue'); wv.name='WET'; wv.outputs[0].default_value=0.
    lw=k.a('ShaderNodeRGBToBW'); k.c(im('brown_mud_03','displacement',2.2,True),lw.inputs[0]); pn=k.a('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value=.8; pn.inputs['Detail'].default_value=3; k.c(ge.outputs['Object'],pn.inputs[0]); pool=k.rng(k.math('SUBTRACT',k.math('MULTIPLY',pn.outputs[0],1.),k.math('MULTIPLY',lw.outputs[0],.45)),.22,.36); ro=k.math('SUBTRACT',.92,k.math('MULTIPLY',wv.outputs[0],k.math('ADD',.26,k.math('MULTIPLY',tr,k.math('ADD',.14,k.math('MULTIPLY',pool,.42)))))); k.c(ro,k.b.inputs['Roughness'])
    hh=k.mix(tr,k.mix(te,im('leafy_grass','displacement',2.7,True),im('farm_soil','displacement',2.4,True)),im('brown_mud_03','displacement',2.2,True)); bp=k.a('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.05; k.c(hh,bp.inputs['Height']); k.c(bp.outputs[0],k.b.inputs['Normal']); return k
def build_land(c):
    mt=land_mat()
    def grid(X,Y,name,far):
        nx,ny=len(X),len(Y); XX,YY=np.meshgrid(X,Y,indexing='ij'); Z=ground(XX,YY); hole=(np.abs(XX)<HL-.02)&(np.abs(YY)<HW-.02)|(np.hypot(XX,YY)<DR-.02); Z=np.where(hole,-.4,Z); V=np.stack([XX,YY,Z],-1).reshape(-1,3); i=np.arange(nx-1)[:,None]*ny+np.arange(ny-1)[None]; F=np.stack([i,i+ny,i+ny+1,i+1],-1).reshape(-1,4)
        m=bpy.data.meshes.new(name); m.vertices.add(len(V)); m.vertices.foreach_set('co',V.ravel()); m.loops.add(len(F)*4); m.loops.foreach_set('vertex_index',F.ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(len(F))*4); m.update(); m.shade_smooth(); m.materials.append(mt.m)
        a=m.color_attributes.new('m','FLOAT_COLOR','POINT'); x,y=V[:,0],V[:,1]; d=np.abs(y-track_y(x)); tr=(x<-17)*np.exp(-(d/1.55)**4)*(x>-260); fr=((x-TX0)/TD)%1; te=((x>TX0)&(x<TX0+TD*TN)&(np.abs(y)<58)).astype(float)*sm((fr-.02)/.05)*(1-sm((fr-.86)/.05)); r=np.hypot(x,y); col=np.stack([tr,te,sm((r-90)/160.),np.ones_like(x)],1).astype(np.float32); a.data.foreach_set('color',col.ravel()); o=bpy.data.objects.new(name,m); return link(o,c)
    def warp(a,b,near,n): 
        t=np.linspace(-1,1,n); return a+(b-a)*(np.sinh(t*near)/np.sinh(near)+1)/2
    X=np.unique(np.r_[np.arange(-75,-17,.11),np.arange(-17,24,.3),np.arange(24,68,.12)]); Y=np.unique(np.r_[np.arange(-64,-12,.45),np.arange(-12,12,.13),np.arange(12,64.1,.45)]); near=grid(X,Y,'near',0)
    s=np.sinh(np.linspace(-1,1,420)*3.2)/np.sinh(3.2)*1700; far=grid(s,s,'far',1); co=np.empty(len(far.data.vertices)*3,np.float32); far.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); q=(co[:,0]>-73)&(co[:,0]<66)&(np.abs(co[:,1])<62); co[q,2]-=6; far.data.vertices.foreach_set('co',co.ravel()); far.data.update()
    # dry stone terrace walls
    gr=tex('M_dry','castle_brick_02_white',2.4,tint=(.62,.58,.50,1),val=.55,sat=.8,nstr=2.2,big=.5)
    for i in range(TN):
        x=TX0+TD*(i+1)-.16; z=float(ground(x-1.2,0)); n=200; v=[];f=[]
        for j in range(n):
            y=-56+112*j/(n-1); w=.10*noise.noise(Vector((y*.8,i*3,0))); h=.05*noise.noise(Vector((y*1.7,i*5,2)))
            for dx,dz in((.36+w,-TH-.35),(.30+w,.06+h),(-.16+w*.5,.10+h),(-.22,-.3)): v.append((x+dx,y,z+dz))
        for j in range(n-1):
            for q in range(3): a=j*4+q; f.append((a,a+4,a+5,a+1))
        me('wall',v,f,gr,True,c)
        for q in range(3): box('tstep',(.36,2.0,TH),(x+.44+.33*q,0,z-TH*.5-TH/4.*(q+1)+.03),gr,c,bev=.03)     # 4 risers of 21 cm on his path
def scatter(c,src,pts,name,scale=(.8,1.2),tilt=.08,z=None):
    """linked copies; src list of objects"""
    out=[]
    for i,(x,y) in enumerate(pts):
        s=src[rng.integers(len(src))]; o=bpy.data.objects.new(name,s.data); link(o,c); k=rng.uniform(*scale); g=float(ground(x,y)) if z is None else z; o.matrix_world=Matrix.Translation((x,y,g))@Matrix.Rotation(rng.uniform(0,6.28),4,'Z')@Matrix.Rotation(rng.normal(0,tilt),4,'X')@Matrix.Scale(k,4)@s.matrix_basis.to_3x3().to_4x4(); out.append(o)
    return out
def build_veg(c):
    def src(n,mx=None):
        d=[o for o in load(n).values() if o.type=='MESH']; d=[o for o in d if 'LOD' not in o.name or 'LOD0' in o.name or 'LOD1' in o.name] or d
        for o in d: o.location=(0,0,0)
        return d
    g1=src('grass_medium_01'); g2=src('grass_medium_02'); 0
    big=[o for o in g1+g2 if 'LOD1' in o.name and any(k in o.name for k in('tall','small','medium','large','mid'))]; tall=[o for o in big if o.dimensions.z>.16] or big; low=[o for o in big if o.dimensions.z<=.16] or big
    def patch(name,R,n,mixt):
        bm=bmesh.new(); mats=[]; 
        for i in range(n):
            o=(tall if rng.random()<mixt else low); o=o[rng.integers(len(o))]; r=R*math.sqrt(rng.random()); a=rng.uniform(0,6.28); k=rng.uniform(.8,1.5)*(1-.45*(r/R)**2); mt=o.data.materials[0]
            if mt not in mats: mats.append(mt)
            t=o.data.copy(); t.transform(Matrix.Translation((r*math.cos(a),r*math.sin(a),-.01))@Matrix.Rotation(rng.uniform(0,6.28),4,'Z')@Matrix.Scale(k,4)); t.polygons.foreach_set('material_index',[mats.index(mt)]*len(t.polygons)); bm.from_mesh(t); bpy.data.meshes.remove(t)
        m=bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); [m.materials.append(q) for q in mats]; return bpy.data.objects.new(name,m)
    gs=[patch(f'gp{i}',.75,75,.65) for i in range(7)]; print('patch',[len(o.data.polygons) for o in gs])
    P=[]; 
    while len(P)<5200:
        x=rng.uniform(-70,-18.8); y=rng.uniform(-14,14)*rng.uniform(.25,1.); d=abs(y-track_y(x))
        if d<1.15+.5*rng.random() or rng.random()>math.exp(-(d-1.2)/7.): continue
        P.append((x,y))
    for _ in range(1500):
        x=rng.uniform(-18,24); y=rng.choice([-1,1])*rng.uniform(HW+.5,HW+9); 
        if math.hypot(x,y)>DR+.5: P.append((x,y))
    P=[(x,y) for x,y in P if not(x>HL and abs(y)<1.0)]
    for i in range(1,TN+1):
        for _ in range(150): P.append((TX0+TD*i-.35+rng.normal(0,.12),rng.uniform(-40,40)))
    P=[(x,y) for x,y in P if not(x>HL and abs(y)<1.0)]
    scatter(c,gs,P,'gr',(.7,1.5),.1)
    it=[o for o in src('island_tree_02') if o.name=='island_tree_02_LOD1']; sh=[o for o in src('shrub_02') if 'LOD1' in o.name]
    T=[]
    for _ in range(420):
        r=rng.uniform(75,420); a=rng.uniform(0,6.28); x,y=r*math.cos(a),r*math.sin(a)
        if abs(y)<26 and x>0 and rng.random()<.92: continue
        if abs(y-track_y(max(x,-260)))<9 and x<0: continue
        T.append((x,y))
    for s in(-1,1):   # the hedgerow lines
        for x in np.arange(-70,-24,7.): T.append((x+rng.normal(0,1.2),s*(24+rng.normal(0,2)-(x+24)*.12)))
    scatter(c,it,T,'tr',(1.9,3.3),.03)
    HH=[]
    for x0,y0,x1,y1 in((78,-150,86,-14),(80,16,92,150),(84,-14,150,-30),(92,18,168,34),(150,-30,150,-190),(168,34,176,210),(150,-30,250,-52),(168,34,270,40),(250,-52,262,-240),(270,40,262,-52),(270,40,300,230),(262,-52,380,-70),(300,90,430,80),(-90,-60,-160,-150),(-95,50,-170,140),(-120,-30,-240,-60)):
        L=math.hypot(x1-x0,y1-y0); n=int(L/1.5)
        for i in range(n): HH.append((x0+(x1-x0)*i/n+rng.normal(0,.5),y0+(y1-y0)*i/n+rng.normal(0,.5)))
    scatter(c,sh,HH,'hg',(1.9,3.4),.08); HT=[HH[i] for i in range(0,len(HH),9)]; scatter(c,it,[(x+rng.normal(0,1.5),y+rng.normal(0,1.5)) for x,y in HT],'tr',(1.7,3.2),.03)
    S=[(x+rng.normal(0,.8),s*(13+rng.normal(0,1.2)-(x+20)*.10)) for s in(-1,1) for x in np.arange(-66,-19,1.7)]; scatter(c,sh,S,'sh',(.8,1.7),.05)
# ------------------------------------------------------------------ sunflowers
def leafmesh(L,W,droop,cup=.25,n=9,m=5):
    v=[];f=[]
    for i in range(n):
        u=i/(n-1); w=W*(math.sin(math.pi*min(1,u**.62*.98+.02))**.8)*(1-.25*u)
        for j in range(m): q=(j/(m-1)-.5)*2; v.append((u*L,q*w/2,-droop*L*u*u+cup*w*.5*abs(q)**1.5+.02*L*math.sin(u*9+q*4)))
    for i in range(n-1):
        for j in range(m-1): a=i*m+j; f.append((a,a+m,a+m+1,a+1))
    return np.array(v),f
def sunflower(name,h,stage,seed,mats,hd=.17):
    """stage 0 green with bud, 1 open"""
    r=np.random.default_rng(seed); st,lf,pe,ds=mats; V=[];F=[];M=[]
    def add(v,f,mi,mat4=None):
        b=len(V); 
        for p in v: V.append(tuple(mat4@Vector(p)) if mat4 is not None else tuple(p))
        for q in f: F.append(tuple(b+i for i in q)); M.append(mi)
    bend=r.uniform(.03,.13)*h; n=12; nod=r.uniform(.0,.16)*(stage>=1); C=[Vector((bend*math.sin(u*2.2+seed)*u+nod*u**5,bend*math.cos(u*1.7+seed)*u,h*u-nod*.55*u**8)) for u in np.linspace(0,1,n)]; v=[];f=[]
    for i,p in enumerate(C):
        ra=(.017-.006*i/n)*(h/1.7)**.7
        for k in range(7): a=2*math.pi*k/7; v.append(p+Vector((ra*math.cos(a),ra*math.sin(a),0)))
    for i in range(n-1):
        for k in range(7): f.append((i*7+k,i*7+(k+1)%7,(i+1)*7+(k+1)%7,(i+1)*7+k))
    add(v,f,0); nl=int(9+4*r.random()); 
    for i in range(nl):
        u=.10+.82*i/nl; k=u*(n-1); p=C[int(k)].lerp(C[min(n-1,int(k)+1)],k%1); L=(.34-.14*abs(u-.45)*1.6)*(h/1.7)**.75*r.uniform(.8,1.15); lv,lf_=leafmesh(L,L*.80,r.uniform(.25,.6)); az=i*2.4+r.normal(0,.3); pt=.10*L/.3; mt=Matrix.Translation(p)@Matrix.Rotation(az,4,'Z')@Matrix.Rotation(-r.uniform(.15,.55),4,'Y'); add([(x+pt,y,z) for x,y,z in lv],lf_,1,mt); add([(0,-.004,0),(pt,-.004,0),(pt,.004,0),(0,.004,0)],[(0,1,2,3)],0,mt)
    face=Matrix.Translation(C[-1])@Matrix.Rotation(r.normal(0,.35),4,'Z')@Matrix.Rotation(float(np.clip(r.normal(1.18,.30),.65,1.95)),4,'Y')      # looks toward +X
    if stage>=1:
        R0=hd*.52; nd=10
        v=[(0,0,.030)];f=[]
        for i in range(1,nd):
            q=i/(nd-1); 
            for k in range(28): a=2*math.pi*k/28; v.append((R0*q*math.cos(a),R0*q*math.sin(a),.030+.016*math.sin(q*math.pi*.9)-.02*q**6))
        for k in range(28): f.append((0,1+k,1+(k+1)%28))
        for i in range(nd-2):
            for k in range(28): a=1+i*28; f.append((a+k,a+28+k,a+28+(k+1)%28,a+(k+1)%28))
        add(v,f,3,face)
        for ring_,cnt,LL,up in((0,24,.66,.20),(1,24,.76,-.04)):
            for k in range(cnt):
                a=2*math.pi*(k+.5*ring_)/cnt+r.normal(0,.05); L=hd*LL*r.uniform(.85,1.12); lv,lf_=leafmesh(L,L*.46,r.uniform(-.15,.35),.45,7,3); add(lv,lf_,2,face@Matrix.Rotation(a,4,'Z')@Matrix.Translation((R0*.93,0,.014))@Matrix.Rotation(-up+r.normal(0,.10),4,'Y')@Matrix.Rotation(r.normal(0,.15),4,'X'))
        for k in range(16): a=2*math.pi*k/16; lv,lf_=leafmesh(hd*.42,hd*.17,.3,.3,5,3); add(lv,lf_,1,face@Matrix.Rotation(a,4,'Z')@Matrix.Translation((R0*.8,0,-.010))@Matrix.Rotation(.12,4,'Y'))
        v=[];f=[]
        for i,(q,z) in enumerate(((.12,-.05),(.6,-.034),(.98,.0),(1.0,.012))):
            for k in range(16): a=2*math.pi*k/16; v.append((R0*q*math.cos(a),R0*q*math.sin(a),z))
        for i in range(3):
            for k in range(16): f.append((i*16+k,i*16+(k+1)%16,i*16+16+(k+1)%16,i*16+16+k))
        add(v,f,0,face)
    else:
        for k in range(22): a=k*2.4; q=k/22; lv,lf_=leafmesh(hd*(.55-.15*q),hd*.24,-.55,.4,6,3); add(lv,lf_,1,face@Matrix.Rotation(a,4,'Z')@Matrix.Translation((hd*.10*(1-q),0,-.01))@Matrix.Rotation(-.9-.4*q,4,'Y'))
    m=bpy.data.meshes.new(name); m.from_pydata(V,[],F); m.polygons.foreach_set('material_index',M)
    for q in mats: m.materials.append(q.m)
    m.update(); m.shade_smooth(); return bpy.data.objects.new(name,m)
def plantmats():
    def leafm(n,c1,c2,tr,vein=0.):
        k=N(n); oi=k.a('ShaderNodeObjectInfo'); tc=k.a('ShaderNodeTexCoord'); nz=k.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=30; k.c(tc.outputs['Object'],nz.inputs[0]); c=k.mix(k.math('ADD',k.math('MULTIPLY',oi.outputs['Random'],.55),k.math('MULTIPLY',nz.outputs[0],.45)),(*c1,1),(*c2,1)); k.c(c,k.b.inputs['Base Color']); k.b.inputs['Roughness'].default_value=.55; k.b.inputs['Specular IOR Level'].default_value=.35
        t=k.a('ShaderNodeBsdfTranslucent'); k.c(k.mix(1.,c,(1.40,1.34,.34,1),'MULTIPLY'),t.inputs[0]); m=k.a('ShaderNodeMixShader'); m.inputs[0].default_value=tr; k.c(k.b.outputs[0],m.inputs[1]); k.c(t.outputs[0],m.inputs[2]); k.c(m.outputs[0],k.o.inputs[0]); return k
    st=leafm('P_stem',(.055,.095,.022),(.085,.125,.035),.10); lf=leafm('P_leaf',(.026,.066,.012),(.095,.115,.022),.38); pe=leafm('P_petal',(.88,.50,.012),(.95,.64,.030),.62); ds=N('P_disc'); tc=ds.a('ShaderNodeTexCoord'); vo=ds.a('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=170; ds.c(tc.outputs['Object'],vo.inputs[0]); ds.c(ds.mix(ds.rng(vo.outputs['Distance'],.1,.6),(.11,.050,.012,1),(.016,.007,.003,1)),ds.b.inputs['Base Color']); bp=ds.a('ShaderNodeBump'); bp.inputs['Strength'].default_value=1.; bp.inputs['Distance'].default_value=.006; bp.invert=True; ds.c(vo.outputs['Distance'],bp.inputs['Height']); ds.c(bp.outputs[0],ds.b.inputs['Normal']); return st,lf,pe,ds
def build_flowers(c_ter,c_bed,BED,cg_ter,cg_bed,cs):
    mt=plantmats(); fl=[sunflower(f'SF{i}',rng.uniform(1.05,2.05),1,i,mt,rng.uniform(.085,.150)) for i in range(18)]; gn=[sunflower(f'SG{i}',rng.uniform(.95,1.25),0,20+i,mt,.12) for i in range(5)]; sp=[sunflower(f'SP{i}',.16,0,40+i,mt,.02) for i in range(3)]; print('sunflower polys',len(fl[0].data.polygons),len(gn[0].data.polygons))
    def put(src,x,y,z,c,sc=(.72,1.18),yaw=.55): o=bpy.data.objects.new('sf',src[rng.integers(len(src))].data); c.objects.link(o); o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(rng.normal(0,yaw),4,'Z')@Matrix.Rotation(rng.normal(0,.11),4,'X')@Matrix.Rotation(rng.normal(0,.09),4,'Y')@Matrix.Scale(rng.uniform(*sc),4)
    path=lambda y:abs(y)<1.05
    for i in range(TN):
        x0=TX0+TD*i
        for row in range(6):
            x=x0+.45+row*.62
            for y in np.arange(-44,44,.46 if i<4 else .60):
                yy=y+rng.normal(0,.17); xx=x+rng.normal(0,.19)
                if path(yy) or rng.random()<.07: continue
                z=float(ground(xx,yy)); put(fl,xx,yy,z,c_ter); 
                if i<5 and rng.random()<.6: put(gn,xx,yy,z,cg_ter,(.45,.7))
    for cx,cy,L,W in BED:
        for x in np.arange(-L/2+.3,L/2-.2,.50):
            for y in np.arange(-W/2+.28,W/2-.2,.52): xx,yy=cx+x+rng.normal(0,.06),cy+y+rng.normal(0,.06); put(fl,xx,yy,.38,c_bed,yaw=1.2); put(gn,xx,yy,.38,cg_bed,yaw=1.5); put(sp,xx,yy,.40,cs,(.8,1.4),3.)
def build_far(c):
    """the valley floor he has sown over the years: light flower patches in fields between the hedges"""
    r=np.random.default_rng(77); mt=[bpy.data.materials[n] for n in('P_stem','P_leaf','P_petal','P_disc')]; src=[]
    for q in range(6):
        V=[];F=[];M=[]
        for _ in range(230):
            x,y=r.uniform(-3,3),r.uniform(-3,3); h=r.uniform(1.1,1.9); R=r.uniform(.13,.21); yaw=r.normal(0,.45); t=r.normal(1.2,.25); A=np.array(Matrix.Translation((x,y,h))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(t,4,'Y')); b=len(V)
            def add(P,f,m,T=None):
                b=len(V); P=np.array(P,float)
                if T is not None: P=P@T[:3,:3].T+T[:3,3]
                V.extend(map(tuple,P)); F.extend([tuple(b+i for i in z) for z in f]); M.extend([m]*len(f))
            add([(x-.012,y,0),(x+.012,y,0),(x+.012,y,h),(x-.012,y,h)],[(0,1,2,3)],0)
            for k in range(6): a=k*2.4+yaw; u=.25+.1*k; L=.30; d=np.array([math.cos(a),math.sin(a)]); e=np.array([-d[1],d[0]])*.12; p=np.array([x,y]); add([(*p,h*u),(*(p+d*L*.5+e),h*u+.05),(*(p+d*L),h*u-.08),(*(p+d*L*.5-e),h*u+.05)],[(0,1,2,3)],1)
            n=11; add([(0,0,.02)]+[(R*.42*math.cos(6.283*k/n),R*.42*math.sin(6.283*k/n),.02) for k in range(n)],[(0,1+k,1+(k+1)%n) for k in range(n)],3,A)
            P=[];f=[]
            for k in range(n): a=6.283*k/n; o=len(P); P+=[(R*.36*math.cos(a-.2),R*.36*math.sin(a-.2),0),(R*.8*math.cos(a-.24),R*.8*math.sin(a-.24),.02),(R*1.05*math.cos(a),R*1.05*math.sin(a),.0),(R*.8*math.cos(a+.24),R*.8*math.sin(a+.24),.02),(R*.36*math.cos(a+.2),R*.36*math.sin(a+.2),0)]; f.append((o,o+1,o+2,o+3,o+4))
            add(P,f,2,A)
        m=bpy.data.meshes.new(f'far{q}'); m.from_pydata(V,[],F); m.polygons.foreach_set('material_index',M); [m.materials.append(z) for z in mt]; m.update(); src.append(m)
    n=0; yh=lambda x:16+.0*x
    for x in np.arange(TX0+TD*TN+3,330,5.6):
        for y in np.arange(-150,150.1,5.6):
            if abs(y+4*math.sin(x/38.))<3.6+x*.006 or abs((x-86)%74)<4.5 or abs(abs(y)-(26+.16*(x-80)))<4.2 or r.random()<.02: continue      # his path, the lanes, the hedges
            if abs(y)>26+.16*(x-80)+42 and math.sin(x*.05+y*.031)<.1: continue                                                             # fallow strips further out
            z=float(ground(x,y)); gx=float(ground(x+2,y))-float(ground(x-2,y)); gy=float(ground(x,y+2))-float(ground(x,y-2)); o=bpy.data.objects.new('ff',src[r.integers(6)]); c.objects.link(o); nrm=Vector((-gx/4,-gy/4,1)).normalized(); o.matrix_world=Matrix.Translation((x+r.normal(0,.3),y+r.normal(0,.3),z-.12))@nrm.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Rotation(-math.pi/2 if False else 0,4,'Z'); n+=1
    print('far patches',n)
def build_props(c):
    d=load('painted_wooden_bench'); t=load('wooden_table_02'); 
    def place(objs,loc,rot=0,s=1.):
        e=bpy.data.objects.new('P',None); link(e,c); e.location=loc; e.rotation_euler=(0,0,rot); e.scale=(s,)*3
        for o in objs.values():
            if o.name not in c.objects: link(o,c)
            if o.parent is None: o.parent=e
        return e
    print('table',[(o.name,[round(v,2) for v in o.dimensions]) for o in t.values()]); place(t,(-16.2,3.9,0),math.pi/2); place(load('seeding_tray_01'),(-16.2,3.2,.8),.2); place(load('watering_can_metal_01'),(-14.0,1.2,0),1.1); place(load('wooden_crate_01'),(-16.6,-3.6,0),.3); place(load('wooden_bucket_01'),(-15.6,-2.6,0),0); place(load('wooden_ladder_02'),(-6.0,5.0,0),.4); place(load('rusted_spade_01'),(-14.7,1.52,.3),.4)
    # dead stalks from last year
    mt=flat('M_dead',(.10,.070,.038),.9); return mt
def dead(c,BED,mt):
    for cx,cy,L,W in BED:
        for _ in range(int(L*7)):
            x=cx+rng.uniform(-L/2+.2,L/2-.2); y=cy+rng.uniform(-W/2+.2,W/2-.2); h=rng.uniform(.25,1.15); lx,ly=rng.normal(0,.22,2)*h; P=[(x+lx*u*u,y+ly*u*u,.36+h*u-.12*h*u**4) for u in np.linspace(0,1,7)]
            if rng.random()<.45: a=rng.uniform(0,6.28); q=P[-1]; P+=[(q[0]+.09*math.cos(a),q[1]+.09*math.sin(a),q[2]-.03),(q[0]+.15*math.cos(a),q[1]+.15*math.sin(a),q[2]-.16)]
            tube('ds',P,rng.uniform(.004,.009),mt,c,res=2)
def world(name,rot=0.,k=1.,cam=1.,tint=(1,1,1)):
    """photographed sky; rot radians about z; k light strength, cam what the camera sees"""
    s=bpy.context.scene; w=bpy.data.worlds.get('W') or bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); n=nt.nodes.new; L=nt.links; tc=n('ShaderNodeTexCoord'); mp=n('ShaderNodeMapping'); mp.inputs[2].default_value=(0,0,rot); L.new(tc.outputs['Generated'],mp.inputs[0]); e=n('ShaderNodeTexEnvironment'); e.image=E.img(f'{R_}/sky/{name}.hdr'); L.new(mp.outputs[0],e.inputs[0]); mu=n('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1.; L.new(e.outputs[0],mu.inputs[6]); mu.inputs[7].default_value=(*tint,1)
    a=n('ShaderNodeBackground'); b=n('ShaderNodeBackground'); a.inputs[1].default_value=k; b.inputs[1].default_value=cam; L.new(mu.outputs[2],a.inputs[0]); L.new(mu.outputs[2],b.inputs[0]); lp=n('ShaderNodeLightPath'); mx=n('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); L.new(a.outputs[0],mx.inputs[1]); L.new(b.outputs[0],mx.inputs[2]); o=n('ShaderNodeOutputWorld'); L.new(mx.outputs[0],o.inputs[0]); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=512
def sun(az,el,en,col=(1,.72,.42),ang=.6):
    l=bpy.data.lights.get('SUN') or bpy.data.lights.new('SUN','SUN'); o=bpy.data.objects.get('SUN')
    if not o: o=bpy.data.objects.new('SUN',l); bpy.context.scene.collection.objects.link(o)
    l.energy=en; l.color=col; l.angle=math.radians(ang); d=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
def face(deg):
    """turn every open flower; 0 = toward sunrise"""
    q=Matrix.Rotation(math.radians(deg),4,'Z')
    for n in('T_BLOOM','B_BLOOM','FAR'):
        for o in bpy.data.collections[n].objects: t=Matrix.Translation(o.matrix_world.translation); o.matrix_world=t@q@t.inverted()@o.matrix_world
def lamps(f):
    """f(k)->0..1 per hanging lamp"""
    for k in range(12): v=f(k); bpy.data.lights[f'HP{k}'].energy=11*v; bpy.data.objects[f'HF{k}'].hide_render=v<.02
def build():
    E.reset(); C={n:E.coll(n) for n in('HOUSE','LAND','VEG','T_BLOOM','B_BLOOM','T_GREEN','B_GREEN','SPROUT','DEAD','PROPS','FAR')}
    B=build_house(C['HOUSE']); print('house'); build_land(C['LAND']); print('land',flush=True); build_veg(C['VEG']); print('veg',flush=True); build_flowers(C['T_BLOOM'],C['B_BLOOM'],B,C['T_GREEN'],C['B_GREEN'],C['SPROUT']); build_far(C['FAR']); mt=build_props(C['PROPS']); dead(C['DEAD'],B,mt); bpy.ops.wm.save_as_mainfile(filepath=R_+'/gh.blend'); print('OBJ',len(bpy.data.objects),'POLYS',sum(len(m.polygons) for m in bpy.data.meshes))
if __name__=='__main__': build()

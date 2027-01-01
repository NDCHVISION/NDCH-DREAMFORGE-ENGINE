"""Interior and close-up sets. python3 sets.py stair|desk|gear"""
import bpy,math,sys,os
import numpy as np, cv2
from mathutils import Vector,Matrix
import ext as E
from ext import N,A,tex,me,link,box,tube,lathe,paint,flat,pol,ring
RI=2.45; RISE=.195; NT=27; NS=96      # inner radius, rise, treads per turn, steps
def base(world=(.010,.016,.030),k=1.):
    E.reset(); s=bpy.context.scene; s.render.fps=24; w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*world,1); w.node_tree.nodes['Background'].inputs[1].default_value=k; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
def step_pos(i,r=1.86): a=.4+2*math.pi*i/NT; return (r*math.cos(a),r*math.sin(a),RISE*(i+1)),a
def stair():
    base(); c=E.coll('STAIR'); iron=paint('S_iron',(.020,.022,.025),.38,.45,6.); wall=tex('S_wall','whitewashed_brick',1.7,sat=.10,val=1.1,nstr=1.1,rough=.88,big=.5)
    tc=wall.a('ShaderNodeTexCoord'); nz=wall.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.1; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.65; wall.c(tc.outputs['Object'],nz.inputs[0]); wall.c(wall.mix(wall.rng(nz.outputs[0],.62,.42),wall.col,(.60,.585,.53,1)),wall.b.inputs['Base Color'])
    H=NS*RISE+2.6
    o=lathe('wall',[(RI,H),(RI,-.2)],144,wall,c); 
    fl=tex('S_floor','slab_tiles',2.2,val=1.3); lathe('floor',[(.0001,0),(RI,0)],96,fl,c); lathe('ceil',[(RI,H),(.9,H)],96,iron,c)
    # one tread with a pierced pattern, bent into a wedge
    da=2*math.pi/NT; r0,r1=1.18,RI-.015; th=.022
    V=[];F=[]; nr=9; na=7
    def add(ra,rb,a0,a1,z0,z1):
        b=len(V)
        for z in(z0,z1):
            for r,a in((ra,a0),(rb,a0),(rb,a1),(ra,a1)): V.append((r*math.cos(a),r*math.sin(a),z))
        F.extend([(b,b+3,b+2,b+1),(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7)])
    ov=.18*da; add(r0,r1,-ov,.02*da,-th,0); add(r0,r1,da*.86,da,-th,0); add(r0,r0+.05,.02*da,.86*da,-th,0); add(r1-.07,r1,.02*da,.86*da,-th,0)
    rs=np.linspace(r0+.05,r1-.07,15)
    for i in range(1,14): add(rs[i]-.014,rs[i]+.014,.02*da,.86*da,-th,0)
    for q in(.30,.58): add(r0+.05,r1-.07,q*da-.006,q*da+.006,-th*.9,-.002)
    add(r0,r1,-ov-.004,-ov+.008,-RISE*.33,0)     # nosing
    m0=me('tread',V,F,iron,False,c); bv=m0.modifiers.new('b','BEVEL'); bv.width=.003; bv.segments=1; nm=bpy.data.meshes.new_from_object(m0.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(m0)
    for i in range(NS):
        o=bpy.data.objects.new('tr',nm); link(o,c); _,a=step_pos(i); o.rotation_euler=(0,0,a-da*.43); o.location=(0,0,RISE*(i+1))
        p=lambda r,z,q=0.: (r*math.cos(a+q),r*math.sin(a+q),RISE*(i+1)+z)
        tube('bal',[p(r0+.025,-.05),p(r0+.025,.93)],.0095,iron,c,res=2)
    f=lambda i,r,z:(r*math.cos(.4+2*math.pi*i/NT),r*math.sin(.4+2*math.pi*i/NT),RISE*(i+1)+z)
    u=np.arange(-1,NS+.01,.25); tube('hand',[f(i,r0+.025,.95) for i in u],.021,iron,c,res=5); tube('str1',[f(i,r0+.004,-.075) for i in u],.026,iron,c,res=3); tube('str2',[f(i,r1+.0,-.075) for i in u],.024,iron,c,res=3)
    lathe('weight',[(.17,H),(.17,1.2),(.15,1.16),(.0001,1.16)],40,iron,c)
    for z in np.arange(2.2,H,2.4): lathe('wc',[(.17,z-.06),(.195,z-.05),(.195,z+.05),(.17,z+.06)],40,iron,c)
    # deep windows letting moonlight in
    for i,az in((14,2.2),(41,2.2+.9),(66,2.2-.2),(90,2.6)):
        z=RISE*i+1.9; 
        l=bpy.data.lights.new('WIN','AREA'); l.shape='RECTANGLE'; l.size=.5; l.size_y=.85; l.energy=16; l.color=(.55,.72,1.); lo=bpy.data.objects.new('WIN',l); lo.location=pol(az,RI-.10,z); lo.rotation_euler=(Vector((0,0,z-1.6))-Vector(lo.location)).to_track_quat('-Z','Y').to_euler(); link(lo,c)
        g=flat('S_pane',(0,0,0),.2) if 'S_pane' not in bpy.data.materials else type('g',(),{'m':bpy.data.materials['S_pane']})
        if hasattr(g,'b'): g.b.inputs['Emission Color'].default_value=(.40,.55,.85,1); g.b.inputs['Emission Strength'].default_value=.10
        M=Matrix.Translation((0,0,z))@Matrix.Rotation(az,4,'Z')
        for nmn,s,l_,mt in(('p',(.02,.52,.88),(RI-.03,0,0),g),('fr',(.12,.05,1.0),(RI-.05,.28,0),iron),('fr',(.12,.05,1.0),(RI-.05,-.28,0),iron),('fr',(.12,.6,.05),(RI-.05,0,.47),iron),('fr',(.16,.6,.06),(RI-.07,0,-.47),iron),('fr',(.05,.025,.9),(RI-.05,0,0),iron),('fr',(.05,.54,.025),(RI-.05,0,.05),iron)):
            o=box(nmn,s,(0,0,0),mt,c,bev=.006); o.matrix_world=M@Matrix.Translation(l_)
    bpy.ops.wm.save_as_mainfile(filepath=E.ROOT+'/stair.blend')
def gear_mesh(name,r,nt,th,mat,c,spokes=5,hub=.16,phase=0.):
    """brass gear: involute-like teeth, rim, spokes, hub"""
    m=2*r/nt; out=[]; 
    for i in range(nt):
        for q,rr in((-.25-.03,r-1.15*m),(-.25+.02,r-.95*m),(-.14,r+.25*m),(-.085,r+.85*m),(-.06,r+1.0*m),(.06,r+1.0*m),(.085,r+.85*m),(.14,r+.25*m),(.25-.02,r-.95*m),(.25+.03,r-1.15*m)): a=2*math.pi*(i+q)/nt; out.append((rr*math.cos(a),rr*math.sin(a)))
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=th/2; cu.bevel_depth=min(.0012,th*.12); cu.bevel_resolution=2
    def sp(P):
        s=cu.splines.new('POLY'); s.points.add(len(P)-1); [setattr(p,'co',(x,y,0,1)) for p,(x,y) in zip(s.points,P)]; s.use_cyclic_u=True
    sp(out); ri=r-1.15*m-max(.10*r,.006); rh=hub*r+.10*r
    if spokes:
        w=.055*r
        for k in range(spokes):
            a0=2*math.pi*k/spokes; a1=2*math.pi*(k+1)/spokes; P=[]
            d0=math.asin(min(.9,w/ri)); d1=math.asin(min(.9,w*1.25/rh)); P+=[(ri*math.cos(a),ri*math.sin(a)) for a in np.linspace(a0+d0,a1-d0,26)]; P+=[(rh*math.cos(a),rh*math.sin(a)) for a in np.linspace(a1-d1,a0+d1,12)]; sp(P)
    cu.materials.append(mat.m); o=bpy.data.objects.new(name,cu); link(o,c); return o
def brassmat(name,dark=.5,sc=40.):
    k=N(name); k.b.inputs['Metallic'].default_value=1; tc=k.a('ShaderNodeTexCoord'); n1=k.a('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=sc; n1.inputs['Detail'].default_value=10; n1.inputs['Roughness'].default_value=.7; k.c(tc.outputs['Object'],n1.inputs[0]); w=k.a('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=900; w.inputs['Detail'].default_value=2; mp=k.a('ShaderNodeMapping'); mp.inputs[3].default_value=(1,.04,1); k.c(tc.outputs['Object'],mp.inputs[0]); k.c(mp.outputs[0],w.inputs[0])
    k.c(k.mix(k.math('MULTIPLY',k.rng(n1.outputs[0],.45,.72),dark),(.78,.52,.20,1),(.20,.11,.05,1)),k.b.inputs['Base Color']); k.c(k.math('ADD',k.rng(n1.outputs[0],.3,.75,.14,.40),k.math('MULTIPLY',w.outputs[0],.10)),k.b.inputs['Roughness']); b=k.a('ShaderNodeBump'); b.inputs['Strength'].default_value=.12; b.inputs['Distance'].default_value=.0006; k.c(w.outputs[0],b.inputs['Height']); k.c(b.outputs[0],k.b.inputs['Normal']); return k
GEARS=[('g0',.110,66,0,0,0,1.),('g1',.050,30,.160,0,0,None),('g2',.082,60,.160,0,.022,None),('g3',.030,22,None,None,.022,None),('g4',.070,54,None,None,.044,None)]
def gear():
    base((.012,.016,.026),1.); c=E.coll('GEAR'); br=brassmat('B1'); st=brassmat('B2',.3,60.); st.n['Mix'] if 0 else None
    steel=flat('STEEL',(.36,.37,.39),.24,1.); iron=paint('G_iron',(.018,.020,.024),.4,.3,14.)
    # train: ratio kept true so teeth mesh. each: (name,r,nt,x,y,z,parentRot,ratio)
    m=2*.110/66; R=lambda nt:m*nt/2
    T=[('A',66,0,0,0.,1.,5),]
    P=[]; 
    def put(nm,nt,x,y,z,w,ph,sp=5,th=.010,mt=br): o=gear_mesh(nm,R(nt),nt,th,mt,c,sp); o.location=(x,y,z); o['w']=w; o['ph']=ph; P.append((nm,x,y,z,nt,w,ph)); return o
    def mate(a,nt,ang,z,nm,sp=5,**k):
        _,x,y,_,n0,w,ph=a; d=R(n0)+R(nt); X=x+d*math.cos(ang); Y=y+d*math.sin(ang); w2=-w*n0/nt
        # tooth of one into the gap of the other at the line of centres
        p2=(ang+math.pi)-math.pi/nt-(-(ph-ang)*n0/nt)*1.0; put(nm,nt,X,Y,z,w2,p2,sp,**k); return P[-1]
    put('A',72,0,0,0,.22,0.,6); a=P[-1]; b=mate(a,24,.55,0,'B',0,mt=st); put('B2',64,b[1],b[2],.017,b[5],b[6],5); b2=P[-1]; d=mate(b2,20,1.75,.017,'D',0,mt=st); put('D2',56,d[1],d[2],.034,d[5],d[6],5); d2=P[-1]; e=mate(d2,18,.15,.034,'F',0,mt=st); put('F2',48,e[1],e[2],.050,e[5],e[6],4)
    f=mate(a,30,-2.3,0,'G',0,mt=st); put('G2',52,f[1],f[2],.020,f[5],f[6],5)
    for nm,x,y,z,nt,w,ph in P:
        if nm in('A','B2','D2','F2','G2'):
            lathe('arb',[(.0001,.074),(.0045,.073),(.0055,.068),(.0055,-.05)],24,steel,c).location=(x,y,0); lathe('hub',[(.0055,z+.012),(.013,z+.012),(.016,z+.009),(.016,z+.004)],32,br,c).location=(x,y,0)
            for q in(1,): lathe('jewel',[(.0056,.066),(.0095,.0665),(.0105,.064),(.0105,.058),(.0056,.058)],32,br,c).location=(x,y,0)
    # frame: back plate, pillars, bridges, screws
    pl=brassmat('B3',.9,18.); box('plate',(.62,.62,.008),(.08,.08,-.045),pl,c,bev=.001)
    for x,y in((-.13,-.12),(.30,-.10),(-.13,.30),(.31,.31)): lathe('pil',[(.009,-.04),(.012,-.036),(.007,-.026),(.007,.040),(.012,.050),(.012,.058),(.0001,.058)],32,br,c).location=(x,y,0)
    for (x0,y0),(x1,y1) in(((-.13,-.12),(-.13,.30)),((.30,-.10),(.31,.31))): 
        L=math.hypot(x1-x0,y1-y0); box('br',(L+.03,.022,.005),((x0+x1)/2,(y0+y1)/2,.0605),pl,c,(0,0,math.atan2(y1-y0,x1-x0)),.0012)
        for x,y in((x0,y0),(x1,y1)): 
            lathe('scr',[(.0001,.0665),(.006,.0662),(.0068,.0655),(.0068,.063)],28,steel,c).location=(x,y,0); box('slot',(.013,.0012,.0008),(x,y,.0666),iron,c,(0,0,x*9),0)
    # winding drum with rope
    rp=tex('ROPE','brown_leather',.05,tint=(.75,.62,.42,1),val=1.2,rough=.95); 
    lathe('drum',[(.045,-.04),(.045,-.032),(.036,-.030),(.036,-.008),(.045,-.006),(.045,-.002)],48,br,c).location=(0,0,0)
    for i in range(4): ring('rope',.0385,-.0275+i*.0052,.0026,rp,c,60)
    for nmn,loc,e,col,sz in(('K1',(.45,-.35,.42),7.,(1.,.58,.26),.10),('K2',(-.4,.5,.35),1.6,(.50,.68,1.),.30),('K3',(.1,.1,.6),.5,(1.,.70,.42),.3)):
        l=bpy.data.lights.new(nmn,'AREA'); l.energy=e; l.color=col; l.size=sz; o=bpy.data.objects.new(nmn,l); o.location=loc; o.rotation_euler=(Vector((.1,.08,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); link(o,c)
    bpy.ops.wm.save_as_mainfile(filepath=E.ROOT+'/gear.blend')
def gear_time(t):
    for o in bpy.data.objects:
        if 'w' in o.keys(): o.rotation_euler[2]=o['ph']+o['w']*t*.15
def chart(p):
    """an old sea chart of this headland, engraved style"""
    W,H=3000,2100; rng=np.random.default_rng(3); im=np.full((H,W),255,np.uint8)
    q=E.OQ[::4].copy(); q=(q-np.array([-120,0]))*7.2; pts=np.stack([W*.62+q[:,0]*.9,H*.5-q[:,1]*1.6+60*np.sin(q[:,0]*.004)],1).astype(np.int32)
    land=np.zeros_like(im); cv2.fillPoly(land,[np.r_[pts,[[-50,pts[-1][1]],[-50,pts[0][1]]]].astype(np.int32)],255); D=cv2.distanceTransform(255-land,cv2.DIST_L2,5); D+=cv2.GaussianBlur(rng.normal(0,1,(H//30,W//30)),(0,0),2).repeat(30,0)[:H].repeat(30,1)[:,:W]*130 if False else 0
    nz=cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(70,100)).astype(np.float32),(0,0),4),(W,H),interpolation=cv2.INTER_CUBIC)*420
    cv2.polylines(im,[pts],False,20,5,cv2.LINE_AA)
    for k in range(1,9): im[(np.abs(D-k*7)<.9)&(land==0)]=90
    for k,(d,g) in enumerate(((150,120),(290,135),(470,150),(700,160))):
        f=(D+nz*min(1,k*.3+.3)); e=np.abs(f-d)/np.maximum(1e-3,np.hypot(*np.gradient(f))); im[(e<1.3)&(land==0)&((np.arange(W)//(9+3*k))%2==0)[None]]=g
    for x in range(120,W-100,118):
        for y in range(130,H-100,104):
            xx=x+int(rng.normal(0,18)); yy=y+int(rng.normal(0,14))
            if 0<yy<H and 0<xx<W and land[yy,xx]==0 and D[yy,xx]>70: cv2.putText(im,str(int(2+D[yy,xx]/34+rng.integers(0,3))),(xx,yy),cv2.FONT_HERSHEY_COMPLEX,.72,70,1,cv2.LINE_AA)
    hx,hy=int(W*.27),int(H*.74); 
    for r in(250,238,190,60): cv2.circle(im,(hx,hy),r,60,2,cv2.LINE_AA)
    for i in range(32): a=i*math.pi/16; L=1500 if i%2==0 else 0; cv2.line(im,(int(hx+60*math.cos(a)),int(hy+60*math.sin(a))),(int(hx+190*math.cos(a)),int(hy+190*math.sin(a))),80,1,cv2.LINE_AA); L and cv2.line(im,(int(hx+250*math.cos(a)),int(hy+250*math.sin(a))),(int(hx+L*math.cos(a)),int(hy+L*math.sin(a))),195,1,cv2.LINE_AA)
    for i in range(16):
        a=i*math.pi/8-math.pi/2; r=230 if i%4==0 else(180 if i%2==0 else 120); w=.16
        for s,g in((1,30),(-1,225)): P=np.array([(hx,hy),(hx+r*math.cos(a),hy+r*math.sin(a)),(hx+r*.22*math.cos(a+s*.39),hy+r*.22*math.sin(a+s*.39))],np.int32); cv2.fillPoly(im,[P],g,cv2.LINE_AA); cv2.polylines(im,[P],True,40,1,cv2.LINE_AA)
    for i in range(360): a=math.radians(i); r=250 if i%10 else 268; cv2.line(im,(int(hx+238*math.cos(a)),int(hy+238*math.sin(a))),(int(hx+r*math.cos(a)),int(hy+r*math.sin(a))),60,1,cv2.LINE_AA)
    lx,ly=int(W*.62+120*7.2*.9),int(H*.5); cv2.circle(im,(lx,ly),9,10,-1,cv2.LINE_AA); 
    for i in range(24): a=i*math.pi/12; cv2.line(im,(int(lx+16*math.cos(a)),int(ly+16*math.sin(a))),(int(lx+46*math.cos(a)),int(ly+46*math.sin(a))),30,2,cv2.LINE_AA)
    for k,g in((40,4),(58,1),(86,2)): cv2.rectangle(im,(k,k),(W-k,H-k),40,g)
    for x in range(86,W-86,58): 
        if (x//58)%2: cv2.rectangle(im,(x,58),(x+58,86),50,-1); cv2.rectangle(im,(x,H-86),(x+58,H-58),50,-1)
    ink=im.astype(np.float32)/255; ink=cv2.GaussianBlur(ink,(0,0),.7)
    st=cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(140,200)).astype(np.float32),(0,0),5),(W,H),interpolation=cv2.INTER_CUBIC); st/=np.abs(st).max(); fine=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.2); yy,xx=np.mgrid[0:H,0:W]; ed=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy)); age=np.clip(1-ed/420,0,1)**2
    pap=np.stack([np.full((H,W),v,np.float32) for v in(.80,.70,.52)],-1)*(1+.10*st[...,None]-.30*age[...,None]+.05*fine[...,None])
    for fx in(W//3,2*W//3): pap*=(1-.16*np.exp(-((xx-fx)/5.)**2))[...,None]
    pap*=(1-.16*np.exp(-((yy-H//2)/5.)**2))[...,None]
    tint=np.where((land>0)[...,None],np.array([.96,.90,.74]),np.array([.95,.98,.97])); o=pap*tint*(ink[...,None]*.88+.12*np.array([1,.8,.6])*ink[...,None]+(1-ink[...,None])*np.array([.16,.10,.06])*.6); cv2.imwrite(p,(np.clip(o,0,1)**(1/1.0)*255)[...,::-1])
def desk():
    os.makedirs(A+'t/chart',exist_ok=True); chart(A+'t/chart/chart.png'); base((.012,.018,.032),1.); c=E.coll('DESK')
    wood=tex('D_wood','oak_wood_planks',1.1,tint=(.42,.28,.19,1),val=.8,nstr=.8); box('top',(1.7,1.1,.05),(0,0,-.027),wood,c,bev=.006)
    k=N('D_chart'); tc=k.a('ShaderNodeTexCoord'); i=k.a('ShaderNodeTexImage'); i.image=E.img(A+'t/chart/chart.png'); k.c(tc.outputs['UV'],i.inputs[0]); k.c(i.outputs[0],k.b.inputs['Base Color']); k.b.inputs['Roughness'].default_value=.82; nz=k.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=260; k.c(tc.outputs['Object'],nz.inputs[0]); b=k.a('ShaderNodeBump'); b.inputs['Strength'].default_value=.25; b.inputs['Distance'].default_value=.0004; k.c(nz.outputs[0],b.inputs['Height']); k.c(b.outputs[0],k.b.inputs['Normal'])
    nx,ny=120,84; X=np.linspace(-.5,.5,nx); Y=np.linspace(-.35,.35,ny); V=[];UV=[]
    for y in Y:
        for x in X:
            z=.0016+.0035*math.exp(-((x-.167)/.02)**2)+.003*math.exp(-((x+.167)/.02)**2)+.0025*math.exp(-(y/.02)**2)+.0012*math.sin(x*17+y*9)+.0010; q=max(0,(x-.36)/.14)*max(0,(y-.2)/.15); z+=.055*q*q+.03*max(0,(-x-.40)/.10)**2*max(0,(-y-.1)/.25); V.append((x,y,z)); UV.append((x+.5,(y+.35)/.7))
    F=[(j*nx+i_,j*nx+i_+1,(j+1)*nx+i_+1,(j+1)*nx+i_) for j in range(ny-1) for i_ in range(nx-1)]; o=me('chart',V,F,k,True,c); ul=o.data.uv_layers.new(); [setattr(ul.data[l.index],'uv',UV[l.vertex_index]) for l in o.data.loops]; o.rotation_euler=(0,0,.10)
    def pr(n,loc,rot,sc=1.):
        d=E.load(n); e=bpy.data.objects.new(n,None); link(e,c); [ (link(q,c),setattr(q,'parent',e)) for q in d.values()]; e.location=loc; e.rotation_euler=rot; e.scale=(sc,)*3; return d,e
    d,e=pr('seadogs_compass',(-.10,-.06,.006),(0,0,1.95),1.15); print('COMP',[ (k,v.location[:]) for k,v in d.items()])
    d,e=pr('vintage_pocket_watch',(.20,-.13,.020),(-math.pi/2+.03,0,.35),1.15); print('W',[(k,v.location[:],v.rotation_euler[:]) for k,v in d.items()])
    ch=[(.20+.02+.10*u+.03*math.sin(u*7),-.13+.055+.15*u*u+.02*math.sin(u*11),.0062) for u in np.linspace(0,1,70)]
    gold=flat('GOLD',(.75,.50,.19),.25,1.)
    for j in range(0,69):
        p=Vector(ch[j]); q=Vector(ch[j+1]); dr=(q-p).normalized(); M=Matrix.Translation(p)@dr.to_track_quat('X','Z').to_matrix().to_4x4()@Matrix.Rotation((j%2)*math.pi/2+.3,4,'X'); o=tube('ln',[(.0021*math.cos(a)*1.3,.0021*math.sin(a),0) for a in np.linspace(0,2*math.pi,14,endpoint=False)],.0005,gold,c,True,2); o.matrix_world=M
    d,e=pr('Lantern_01',(.34,.20,.002),(0,0,.4),1.05)
    for q in d.values():
        if 'glass' in q.name: q.visible_shadow=False
    fp,fk=E.flame('d',.034,.0068,30.); o=lathe('DFLAME',fp,48,fk,c); o.parent=e; o.location=(0,0,.083); o.visible_shadow=False; bd=o.modifiers.new('b','SIMPLE_DEFORM'); bd.deform_method='BEND'; bd.deform_axis='X'; bd.angle=.15
    l=bpy.data.lights.new('DL','POINT'); l.energy=3.2; l.color=(1,.56,.22); l.shadow_soft_size=.012; q=bpy.data.objects.new('DL',l); q.parent=e; q.location=(0,0,.125); link(q,c)
    # logbook, pencil, brass dividers
    lea=tex('D_lea','brown_leather',.25,val=.6); pg=flat('D_page',(.62,.54,.40),.9); box('bk1',(.20,.27,.007),(-.40,.14,.004),lea,c,(0,0,-.25),.002); box('bkp',(.192,.262,.026),(-.40,.14,.0205),pg,c,(0,0,-.25),.002); box('bk2',(.20,.27,.006),(-.40,.14,.0365),lea,c,(0,0,-.25),.002)
    pw=flat('D_pen',(.16,.05,.03),.35); o=lathe('pencil',[(.0001,-.085),(.0036,-.085),(.0036,.070),(.0008,.086),(.0001,.0875)],6,pw,c,False); o.rotation_euler=(math.pi/2,0,-.8); o.location=(-.02,-.20,.0072)
    st=flat('D_steel',(.5,.5,.5),.22,1.); 
    for s in(1,-1): tube('div',[(.02,.07,.010),(.02+.028*s,.02,.008),(.02+.040*s,-.045,.0045)],.0022,gold,c)
    lathe('dh',[(.0001,.014),(.006,.013),(.007,.010),(.007,.005)],24,gold,c).location=(.02,.072,0)
    for nm,loc,en,col,sz in(('DK',(-.9,.9,.7),2.2,(.45,.62,1.),.5),('DT',(-.15,.25,1.0),2.0,(.62,.74,1.),.8)):
        l=bpy.data.lights.new(nm,'AREA'); l.energy=en; l.color=col; l.size=sz; o=bpy.data.objects.new(nm,l); o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler(); link(o,c)
    bpy.ops.wm.save_as_mainfile(filepath=E.ROOT+'/desk.blend')
if __name__=='__main__': {'stair':stair,'desk':desk,'gear':gear}[sys.argv[1]]()

"""Shared pieces for THE MAN WHO STOLE HIMSELF: sea, sky, the steamer, the fort. All shapes built in code. Metres, z=0 at the waterline."""
import bpy,bmesh,math,random,os
import numpy as np
from mathutils import Vector,Matrix
import ext as E
from ext import N,tex,me,box,tube,lathe,flat,paint,link,coll
E.SEA=0.
pi=math.pi
def aimq(o,t,up='Y',ax='-Z'): o.rotation_euler=(Vector(t)-o.location).to_track_quat(ax,up).to_euler()
def lamp(kind,loc,tgt,e,col=(1,1,1),size=.5,name='L',spot=45,blend=.5,shadow=True):
    l=bpy.data.lights.new(name,kind); l.energy=e; l.color=col
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=math.radians(spot); l.spot_blend=blend
    o=bpy.data.objects.new(name,l); o.location=loc
    if tgt is not None: aimq(o,tgt)
    bpy.context.scene.collection.objects.link(o); return o
def empty(n,c,loc=(0,0,0),par=None): e=bpy.data.objects.new(n,None); e.location=loc; link(e,c); e.parent=par; return e
# ------------------------------------------------------------------ sky
def sky(kind,az,el):
    """procedural sky. az,el: where the moon (or sun) stands, degrees"""
    a,e=math.radians(az),math.radians(el); D=(math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))
    w=bpy.data.worlds.new('SKY'); bpy.context.scene.world=w; w.use_nodes=True; k=N.__new__(N); k.t=w.node_tree; k.n=k.t.nodes; k.l=k.t.links; k.n.clear()
    tc=k.a('ShaderNodeTexCoord'); sp=k.a('ShaderNodeSeparateXYZ'); k.c(tc.outputs['Generated'],sp.inputs[0]); z=k.math('MAXIMUM',sp.outputs[2],0.)
    dt=k.a('ShaderNodeVectorMath',operation='DOT_PRODUCT'); dt.inputs[1].default_value=D; k.c(tc.outputs['Generated'],dt.inputs[0]); an=k.math('DEGREES',k.math('ARCCOSINE',k.math('MINIMUM',dt.outputs[1],.999999)))
    dv=k.a('ShaderNodeCombineXYZ'); q=k.math('ADD',z,.10); k.c(k.math('DIVIDE',sp.outputs[0],q),dv.inputs[0]); k.c(k.math('DIVIDE',sp.outputs[1],q),dv.inputs[1])
    n1=k.a('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=.55; n1.inputs['Detail'].default_value=9; n1.inputs['Roughness'].default_value=.58; n1.inputs['Distortion'].default_value=.5
    mp=k.a('ShaderNodeMapping'); mp.name='DRIFT'; mp.inputs[3].default_value=(1,.55,1); mp.inputs[2].default_value=(0,0,a+.6); k.c(dv.outputs[0],mp.inputs[0]); k.c(mp.outputs[0],n1.inputs[0])
    ex=lambda s:k.math('EXPONENT',k.math('MULTIPLY',an,-1./s))
    if kind=='night':
        g=k.mix(k.math('POWER',k.math('SUBTRACT',1.,z),5.),(.0016,.0034,.0085,1),(.013,.022,.040,1)); cl=k.math('MULTIPLY',k.rng(n1.outputs[0],.46,.74),k.rng(z,.015,.16)); lit=k.math('ADD',k.math('ADD',k.math('MULTIPLY',ex(11.),.30),k.math('MULTIPLY',ex(38.),.045)),.006)
        cc=k.a('ShaderNodeCombineColor'); [k.c(k.math('MULTIPLY',lit,q_),cc.inputs[i]) for i,q_ in enumerate((.70,.86,1.))]
        c=k.mix(cl,g,cc.outputs[0]); glow=k.math('ADD',k.math('MULTIPLY',ex(1.2),.30),k.math('MULTIPLY',ex(9.),.030))
        nz=k.a('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=170; nz.inputs['Detail'].default_value=3; k.c(tc.outputs['Generated'],nz.inputs[0]); disc=k.math('MULTIPLY',k.rng(an,.62,.56),k.math('ADD',k.math('MULTIPLY',k.rng(nz.outputs[0],.35,.65),2.6),2.4)); disc=k.math('MULTIPLY',disc,k.math('SUBTRACT',1.,k.math('MULTIPLY',cl,.55)))
        tot=k.math('ADD',glow,disc); g2=k.a('ShaderNodeCombineColor'); [k.c(k.math('MULTIPLY',tot,q_),g2.inputs[i]) for i,q_ in enumerate((.93,.98,1.))]
        c=k.mix(1.,c,g2.outputs[0],'ADD')
    else:
        h=k.math('POWER',k.math('SUBTRACT',1.,z),6.); c0=k.mix(h,(.045,.095,.22,1),(.50,.30,.17,1)); warm=k.math('ADD',k.math('MULTIPLY',ex(26.),.34),k.math('MULTIPLY',ex(7.),1.5)); g2=k.a('ShaderNodeCombineColor'); [k.c(k.math('MULTIPLY',warm,q_),g2.inputs[i]) for i,q_ in enumerate((1.25,.66,.25))]
        c1=k.mix(1.,c0,g2.outputs[0],'ADD'); cl=k.math('MULTIPLY',k.rng(n1.outputs[0],.45,.72),k.rng(z,.02,.14)); li=k.math('ADD',k.math('MULTIPLY',ex(30.),1.9),.10); cc=k.a('ShaderNodeCombineColor'); [k.c(k.math('MULTIPLY',li,q_),cc.inputs[i]) for i,q_ in enumerate((1.15,.62,.36))]
        c=k.mix(k.math('MULTIPLY',cl,.85),c1,cc.outputs[0]); d=k.math('MULTIPLY',k.rng(an,.75,.55),60.); g3=k.a('ShaderNodeCombineColor'); [k.c(k.math('MULTIPLY',d,q_),g3.inputs[i]) for i,q_ in enumerate((1.,.80,.52))]; c=k.mix(1.,c,g3.outputs[0],'ADD')
    b=k.a('ShaderNodeBackground'); b.name='BG'; k.c(c,b.inputs[0]); o=k.a('ShaderNodeOutputWorld'); k.c(b.outputs[0],o.inputs[0]); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=1024
    P=Vector(D)*100
    lamp('SUN',P,(0,0,0),.55 if kind=='night' else 3.2,(.74,.86,1.) if kind=='night' else (1.,.70,.42),math.radians(.6),'KEY'); return Vector(D)
# ------------------------------------------------------------------ sea with the steamer's own wake
def build_sea(c): o=E.build_sea(c); return o
def sea(o,cam,t,Hs=.42,lp=15.,ship=None,fov=1.2,rings=520,seg=560,calm=1.):
    """hub wave spectrum on a camera-centred polar grid + bow wave, paddle wash and wake. ship=(x,y,heading,speed)"""
    cx,cy,cz=cam.location; f=(cam.matrix_world.to_3x3()@Vector((0,0,-1))); az=math.atan2(f.y,f.x); hgt=max(.8,cz); down=-f.z
    r0=max(.5,hgt*.25) if down<.55 else .8; wide=pi if down>.75 else min(pi,fov*.5*1.5+.25); r=np.geomspace(r0,9000,rings); a=np.linspace(-wide,wide,seg)+az; A,R=np.meshgrid(a,r); X=(cx+R*np.cos(A)).astype(np.float32); Y=(cy+R*np.sin(A)).astype(np.float32)
    dl=np.maximum(np.gradient(r)[:,None],r[:,None]*(2*wide/seg)).astype(np.float32); amp=E.spec(Hs,lp); Z=np.zeros(X.shape,np.float32); DX=Z.copy(); DY=Z.copy(); J=Z.copy(); ch=.95
    for i in range(E.NW):
        fd=np.clip((E.LAM[i]/dl-2.5)/3.5,0,1); n=int((fd[:,0]>0).sum())
        if n==0: continue
        c_,s_=math.cos(E.TH[i]),math.sin(E.TH[i]); p=np.float32(E.KW[i])*(X[:n]*np.float32(c_)+Y[:n]*np.float32(s_))-np.float32(E.OM[i]*t-E.PH[i]); q=np.float32(amp[i])*fd[:n]; S=np.sin(p)*q; C=np.cos(p)*q; Z[:n]+=C; DX[:n]-=np.float32(ch*c_)*S; DY[:n]-=np.float32(ch*s_)*S; J[:n]+=np.float32(E.KW[i]*ch)*C
    foam=np.clip((J-.46)/.30,0,1)*.8
    if ship:
        x0,y0,h,v=ship; dx,dy=X-x0,Y-y0; u=dx*math.cos(h)+dy*math.sin(h); w=-dx*math.sin(h)+dy*math.cos(h); aw=np.abs(w); k=9.81/max(v,1.)**2; near=np.exp(-np.maximum(dl-1.2,0)/1.5)
        bk=np.maximum(22-u,0); arm=aw-(1.2+bk*.36); bow=np.clip((20.5-u)/7.,0,1)**1.3*np.exp(-bk/38)
        Z+=near*bow*.34*np.exp(-(arm/1.5)**2)*np.clip(v/4,0,1.3); foam=np.maximum(foam,bow*np.exp(-((arm+.2)/(.55+bk*.02))**2)*1.05*np.clip(v/4,0,1))
        Z+=near*np.exp(-(aw/(4+bk*.18))**2)*np.where(u<-20,1,0)*.16*np.cos(k*(u+20))*np.exp(-np.maximum(-20-u,0)/70)
        for sg in(-1,1):          # wash thrown back by each paddle wheel
            b=np.maximum(-3.5-u,0); wd=1.25+b*.055; g=np.exp(-((w-sg*(5.6+b*.03))/wd)**2)*np.where(u<-1.5,1,0)*np.clip((-1.5-u)/3,0,1); foam=np.maximum(foam,g*(1.25*np.exp(-b/34)+.20)); Z+=near*g*.20*np.exp(-b/16)*(np.sin(b*1.9-t*9)+.6*np.sin(b*3.3-t*13+sg))
        hull=(np.abs(u)<21)&(aw<3.6); Z=np.where(hull,Z*.3-.35,Z)
    P=np.stack([X+DX,Y+DY,Z],-1).reshape(-1,3); m=o.data
    if len(m.vertices)!=len(P):
        m.clear_geometry(); i=np.arange(rings*seg).reshape(rings,seg); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); m.vertices.add(len(P)); m.loops.add(F.size); m.polygons.add(len(F)); m.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); m.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); m.attributes.new('foam','FLOAT','POINT'); m.update(calc_edges=True); m.shade_smooth()
    m.vertices.foreach_set('co',P.ravel().astype(np.float32)); m.attributes['foam'].data.foreach_set('value',foam.astype(np.float32).ravel()); m.update(); m.materials[0].node_tree.nodes['TIME'].outputs[0].default_value=t
def heave(x,y,h,t,Hs,lp):
    """heave, pitch, roll from the same waves the sea draws"""
    amp=E.spec(Hs,lp); L=np.array([[-15,0],[0,0],[15,0],[0,-4],[0,4]]); z=[]
    for u,w in L:
        X=x+u*math.cos(h)-w*math.sin(h); Y=y+u*math.sin(h)+w*math.cos(h); q=E.LAM>9; z.append(float((amp[q]*np.cos(E.KW[q]*(X*np.cos(E.TH[q])+Y*np.sin(E.TH[q]))-E.OM[q]*t+E.PH[q])).sum()))
    return .45*sum(z[:3])/3,.5*math.atan2(z[0]-z[2],30),.35*math.atan2(z[4]-z[3],8)+.006*math.sin(t*1.1)
# ------------------------------------------------------------------ the Planter
def hull(L=44.,B=8.6,D0=1.35,D1=-1.4,n=60,m=14,sheer=.8):
    V=[];F=[]
    for i in range(n+1):
        s=i/n; x=(s-.5)*L; f=max(0,(s-.60)/.40); a=max(0,(.16-s)/.16); hb=B/2*(1-f**2.1)*(1-.42*a**2)+.04; zt=D0+sheer*(f**2+.45*a**2)
        for j in range(m+1):
            q=j/m; z=D1+(zt-D1)*q; w=hb*(1-(1-min(1,q*1.75))**2.6)**.55 if q<.571 else hb*(1+.03*(q-.57)); w*=1-(1-q)*.55*f; V.append((x+(.9*q*f-.2*(1-q)*f),w,z)); 
    N0=len(V); V+=[(x,-y,z) for x,y,z in V]; W=m+1
    for i in range(n):
        for j in range(m):
            a=i*W+j; F.append((a,a+W,a+W+1,a+1)); F.append((N0+a,N0+a+1,N0+a+W+1,N0+a+W))
    for j in range(m): F.append((j,j+1,N0+j+1,N0+j)); 
    return V,F,lambda x:(lambda s:(B/2*(1-max(0,(s-.60)/.40)**2.1)*(1-.42*max(0,(.16-s)/.16)**2)+.04, D0+sheer*(max(0,(s-.60)/.40)**2+.45*max(0,(.16-s)/.16)**2)))(x/L+.5)
def steamer(c,detail=True):
    S=empty('SHIP',c); kids=[]
    def ad(o): o.parent=S; kids.append(o); return o
    wht=tex('sh_white','weathered_plank_siding',1.6,tint=(.88,.88,.84,1),sat=.25,val=1.15); dk=tex('sh_deck','weathered_planks',2.2,tint=(.62,.55,.48,1)); blk=paint('sh_black',(.016,.016,.018),.42,.25,2.); red=paint('sh_red',(.13,.022,.012),.5,.3,2.); trim=paint('sh_trim',(.42,.40,.34),.5,.35,3.); iron=paint('sh_iron',(.02,.02,.022),.38,.4,4.); hl=tex('sh_hull','weathered_plank_siding',1.4,tint=(.13,.13,.135,1),sat=.2,val=.8); win=N('sh_win'); win.b.inputs['Base Color'].default_value=(.01,.012,.016,1); win.b.inputs['Roughness'].default_value=.06
    glow=N('sh_glow'); glow.b.inputs['Base Color'].default_value=(.02,.01,.005,1); glow.b.inputs['Emission Color'].default_value=(1,.50,.17,1); glow.b.inputs['Emission Strength'].default_value=2.2
    V,F,hb=hull(); h=ad(me('hull',V,F,hl,True,c)); h.data.set_sharp_from_angle(angle=.7)
    # guards and main deck
    xs=np.linspace(-21.6,21.4,60); out=[]
    for x in xs: b,zt=hb(x); g=1.05*max(0,1-((x+3)/19.5)**2)**.6 if abs(x+3)<19.5 else 0; out.append((x,b+g+.10,zt))
    V=[];F=[]
    for x,b,z in out: V+=[(x,b,z),(x,-b,z),(x,b,z-.24),(x,-b,z-.24)]
    for i in range(len(out)-1): a=i*4; F+=[(a,a+1,a+5,a+4),(a+2,a+6,a+7,a+3),(a,a+4,a+6,a+2),(a+1,a+3,a+7,a+5)]
    ad(me('deck',V,F,dk,False,c)); dz=lambda x:hb(x)[1]
    for sg in(1,-1): ad(tube('wale',[(x,sg*(b+.02),z-.10) for x,b,z in out],.10,trim,c)); ad(tube('rail',[(x,sg*(b-.06),z+.95) for x,b,z in out if x>9.5],.045,trim,c)); [ad(box('st',(.06,.06,.95),(x,sg*(b-.06),z+.47),trim,c,bev=0)) for x,b,z in out[::2] if x>9.5]
    # deckhouse, upper deck, posts
    ad(box('house',(23.,6.6,2.5),(-6.2,0,2.62),wht,c,bev=.03)); up=4.02
    ad(box('updeck',(31.,9.4,.16),(-5.2,0,up),dk,c,bev=.02)); ad(box('fascia',(31.1,9.5,.26),(-5.2,0,up-.10),trim,c,bev=.02))
    for x in np.linspace(-20,9.6,13):
        for sg in(1,-1):
            if abs(x+3)<4.4: continue
            ad(box('post',(.13,.13,2.6),(x,sg*4.45,2.68),trim,c,bev=.02))
    for sg in(1,-1):
        for z in(.45,.90): ad(tube('ur',[(-20.4,sg*4.55,up+z),(9.9,sg*4.55,up+z)],.028,trim,c))
        for x in np.linspace(-20.4,9.9,24): ad(box('ub',(.05,.05,.95),(x,sg*4.55,up+.48),trim,c,bev=0))
        for i,x in enumerate(np.linspace(-16.3,4.,11)):
            if abs(x+3)<3.2: continue
            ad(box('w',(.80,.06,1.05),(x,sg*3.31,2.85),glow if i in(2,9) else win,c,bev=0)); ad(box('wf',(.98,.05,1.23),(x,sg*3.295,2.85),trim,c,bev=.01))
    for y in(-.0,): [ad(tube('ur2',[(x,-4.55,up+z),(x,4.55,up+z)],.028,trim,c)) for x in(9.9,-20.4) for z in(.45,.9)]
    # cabin on the upper deck, clerestory, pilothouse
    ad(box('texas',(9.5,3.6,1.9),(-10.5,0,up+1.),wht,c,bev=.03)); ad(box('troof',(10.1,4.2,.12),(-10.5,0,up+2.02),trim,c,bev=.02))
    for x in np.linspace(-14.4,-6.6,6):
        for sg in(1,-1): ad(box('w2',(.6,.05,.8),(x,sg*1.81,up+1.15),win,c,bev=0))
    px,pz=6.2,up+.08; ad(box('phb',(2.7,2.7,1.15),(px,0,pz+.575),wht,c,bev=.02)); ad(box('phr',(3.3,3.3,.12),(px,0,pz+2.62),trim,c,bev=.03)); ad(lathe('phc',[(0.001,.42),(.5,.36),(1.2,.14),(1.62,.0)],8,trim,c,False)); kids[-1].location=(px,0,pz+2.68); kids[-1].rotation_euler=(0,0,pi/8)
    for a in(-1,1):
        for b in(-1,1): ad(box('php',(.13,.13,1.5),(px+a*1.27,b*1.27,pz+1.85),trim,c,bev=.01))
        for q in(-.43,.43): ad(box('phm',(.06,.06,1.5),(px+a*1.27,q,pz+1.85),trim,c,bev=0)); ad(box('phm',(.06,.06,1.5),(px+q,a*1.27,pz+1.85),trim,c,bev=0))
    # stack
    st=ad(lathe('stack',[(.72,0),(.72,.5),(.60,.6),(.60,7.4),(.66,7.45),(.66,7.75),(.60,7.8),(.60,8.4),(.78,9.0),(.80,9.1),(.70,9.1),(.52,8.4),(.52,6.5)],48,iron,c)); st.location=(1.9,0,up)
    for a in(40,140,220,320): t=math.radians(a); ad(tube('stay',[(1.9+.6*math.cos(t),.6*math.sin(t),up+7.5),(1.9+5.2*math.cos(t),4.4*math.sin(t),up+.1)],.014,iron,c,res=2))
    ad(lathe('esc',[(.13,0),(.13,6.4),(.20,6.5),(.20,6.8),(.11,6.8),(.11,6.)],24,iron,c)).location=(.6,.9,up)
    # paddle boxes and wheels
    wheels=[]
    for sg in(1,-1):
        yy=sg*5.65; R=3.75; zc=1.25; W=1.95; V=[];F=[]; n=40
        for i in range(n+1):
            a=pi*i/n
            for y in(-W/2,W/2):
                for r in(R,R-.10): V.append((-3+r*math.cos(a),yy+y,zc+r*math.sin(a)))
        for i in range(n): a=i*4; F+=[(a,a+2,a+6,a+4),(a+1,a+5,a+7,a+3),(a,a+4,a+5,a+1),(a+2,a+3,a+7,a+6)]
        ad(me('pbox',V,F,wht,False,c))
        yo=yy+sg*W/2; V=[(-3,yo,zc)]+[(-3+(R-.02)*math.cos(pi*i/n),yo,zc+(R-.02)*math.sin(pi*i/n)) for i in range(n+1)]; ad(me('pface',V,[(0,i,i+1) if sg<0 else (0,i+1,i) for i in range(1,n+1)],wht,False,c))
        for i in range(13): a=pi*(i+.0)/12; ad(tube('fan',[(-3+.95*math.cos(a),yo+sg*.04,zc+.95*math.sin(a)),(-3+3.6*math.cos(a),yo+sg*.04,zc+3.6*math.sin(a))],.055,trim,c,res=2))
        for rr,q in((.95,.09),(2.3,.05),(3.68,.11)): ad(tube('arc',[(-3+rr*math.cos(pi*i/40),yo+sg*.05,zc+rr*math.sin(pi*i/40)) for i in range(41)],q,trim if rr>1 else red,c,res=3))
        w=empty('WHEEL'+str(sg),c,(-3,yy,zc),S); wheels.append(w)
        for i in range(16):
            a=2*pi*i/16
            for y in(-.8,.8): b=tube('sp',[(0,y,0),(3.35*math.cos(a),y,3.35*math.sin(a))],.045,red,c,res=2); b.parent=w
            b=box('bk',(.62,1.75,.05),(3.1*math.cos(a),0,3.1*math.sin(a)),dk,c,(0,-a,0),bev=0); b.parent=w
        for y in(-.8,.8):
            for rr in(3.3,2.2): b=tube('rm',[(rr*math.cos(2*pi*i/48),y,rr*math.sin(2*pi*i/48)) for i in range(48)],.05,red,c,True,2); b.parent=w
    # staffs
    ad(tube('jack',[(20.4,0,2.2),(20.4,0,10.4)],.055,trim,c)); ad(lathe('truck',[(.001,.16),(.10,.10),(.11,0),(.001,-.04)],16,red,c)).location=(20.4,0,10.4); ad(tube('stern',[(-20.6,0,1.9),(-22.,0,9.)],.05,trim,c))
    if detail:
        g=E.load('cannon_01'); par={}
        G=[('cannon_01_barrel',),('cannon_01_frame',),('cannon_01_wheel_01',),('cannon_01_wheel_02',),('cannon_01_wheel_03',),('cannon_01_wheel_04',),('cannon_01_pusherblock',)]
        for i,(x,y,r) in enumerate(((15.8,0,90),(12.6,2.1,62),(12.3,-2.2,118),(-19.,1.5,-60),(-19.,-1.5,-120))):
            e=empty(f'GUN{i}',c,(x,y,dz(x)+.02),S); e.rotation_euler=(0,0,math.radians(r)); e.scale=(1.55,)*3
            for (n_,) in G: o=g[n_].copy(); link(o,c); o.modifiers.clear(); o.animation_data_clear(); o.constraints.clear(); mb=g[n_].matrix_world.copy(); o.parent=e; o.parent_type="OBJECT"; o.matrix_parent_inverse=Matrix(); o.matrix_basis=mb
        for i,(x,y,r) in enumerate(((10.8,3.3,20),(10.6,-3.1,-14))):
            for n_,o0 in E.load('old_military_crate').items(): o=o0; link(o,c); mw=o.matrix_local.copy(); e=empty('cr',c,(x,y,dz(x)+.02),S); e.rotation_euler=(0,0,math.radians(r)); o.parent=e
    # light inside the pilothouse and on the foredeck
    for n_,p,e_,s_ in(('PHL',(px-.5,.35,pz+2.2),26,.06),('FDL',(9.4,0,3.5),30,.08)): l=lamp('POINT',p,None,e_,(1,.55,.22),s_,n_); l.parent=S
    S['wheels']=[w.name for w in wheels]; return S
def setship(S,x,y,h,t,v,Hs=.42,lp=15.):
    dz,p,r=heave(x,y,h,t,Hs,lp); S.location=(x,y,dz); S.rotation_euler=(r,p,h)
    for n in S['wheels']: bpy.data.objects[n].rotation_euler=(0,v*t/3.0*1.12,0)
# ------------------------------------------------------------------ Fort Sumter (brick, two tiers of casemates, guns on the parapet)
def fort(c,bays=(18,15,18,15,12),bw=5.2,H=15.2,lit=True):
    br=tex('f_brick','castle_brick_02_red',3.2,tint=(.62,.50,.46,1),sat=.7,nstr=1.6,big=.11); st=tex('f_stone','painted_plaster_wall',3.,tint=(.42,.40,.37,1),sat=.2); dark=flat('f_dark',(.004,.004,.005),1.); gw=N('f_glow'); gw.b.inputs['Emission Color'].default_value=(1,.42,.12,1); gw.b.inputs['Emission Strength'].default_value=.9; gw.b.inputs['Base Color'].default_value=(0,0,0,1); iron=paint('f_iron',(.02,.02,.022),.4,.3,3.)
    # five sided plan, first wall faces -Y, running along +X from the origin corner
    ang=0; p=Vector((0,0,0)); root=empty('FORT',c); turn=[60,75,75,75,75]
    for k,nb in enumerate(bays):
        L=nb*bw; w=empty(f'WALL{k}',c,p,root); w.rotation_euler=(0,0,ang); V=[];F=[]
        def quad(a,b,c_,d): i=len(V); V.extend([a,b,c_,d]); F.append((i,i+1,i+2,i+3))
        t=1.5; na=10
        for i in range(nb):
            x0=i*bw; xm=x0+bw/2
            quad((x0,0,-1),(x0+bw,0,-1),(x0+bw,0,2.),(x0,0,2.))
            for zb,zt in((2.,8.),(8.,H)):
                hw,h0,h1=.62,zb+1.6,zb+2.9; quad((x0,0,zb),(x0+bw,0,zb),(x0+bw,0,h0),(x0,0,h0)); arc=[(xm-hw*math.cos(pi*q/na),h1+hw*math.sin(pi*q/na)*.9) for q in range(na+1)]
                quad((x0,0,h0),(xm-hw,0,h0),(xm-hw,0,h1),(x0,0,h1)); quad((xm+hw,0,h0),(x0+bw,0,h0),(x0+bw,0,h1),(xm+hw,0,h1))
                for q in range(na):
                    (xa,za),(xb,zb_)=arc[q],arc[q+1]; Xa=x0+(xa-(xm-hw))/(2*hw)*bw; Xb=x0+(xb-(xm-hw))/(2*hw)*bw; quad((xa,0,za),(xb,0,zb_),(Xb,0,zt),(Xa,0,zt)); quad((xa,0,za),(xa,t,za),(xb,t,zb_),(xb,0,zb_))
                quad((x0,0,h1),(xm-hw,0,h1),(x0,0,zt),(x0,0,zt)); quad((xm+hw,0,h1),(x0+bw,0,h1),(x0+bw,0,zt),(x0+bw,0,zt))
                quad((xm-hw,0,h0),(xm-hw,t,h0),(xm-hw,t,h1),(xm-hw,0,h1)); quad((xm+hw,0,h1),(xm+hw,t,h1),(xm+hw,t,h0),(xm+hw,0,h0)); quad((xm-hw,0,h0),(xm+hw,0,h0),(xm+hw,t,h0),(xm-hw,t,h0))
        o=me(f'wall{k}',V,F,br,False,c); o.parent=w
        o=me(f'back{k}',[(0,t,0),(L,t,0),(L,t,H),(0,t,H)],[(0,1,2,3)],dark,False,c); o.parent=w
        for z,s_ in((8.,.22),(H,.42)): o=box('course',(L+.5,.5,s_),(L/2,-.02,z),st,c,bev=.04); o.parent=w
        o=box('par',(L,2.6,1.2),(L/2,1.4,H+.75),br,c,bev=.05); o.parent=w
        for i in range(0,nb):
            x=(i+.5)*bw
            if i%2==0: o=lathe('bg',[(.001,2.9),(.17,2.9),(.19,2.6),(.24,.5),(.33,-.4),(.30,-.9),(.10,-1.05),(.001,-1.1)],24,iron,c); o.rotation_euler=(pi/2-.03,0,0); o.location=(x,1.2,H+1.75); o.parent=w
            if lit and k==0 and (i*5)%7<3: o=box('fg',(1.5,.04,2.4),(x,t-.03,(8. if i%2 else 2.)+2.4),gw,c,bev=0); o.parent=w
            for z in(2.,8.):
                if (i*7+int(z))%3: o=lathe('mz',[(.001,.7),(.16,.72),(.20,.70),(.17,.5),(.20,-1.6)],20,iron,c); o.rotation_euler=(pi/2,0,0); o.location=(x,.25,z+2.55); o.parent=w
        p=p+Vector((math.cos(ang)*L,math.sin(ang)*L,0)); ang+=math.radians(turn[(k+1)%5] if k<4 else 0)
    rk=E.load; return root

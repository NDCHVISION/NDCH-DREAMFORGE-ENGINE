import bpy, numpy as np, math, os
from mathutils import Vector, Matrix, Euler, Quaternion
from sdf import *
S=.0125
# ---------- sculpt ----------
def f_skull(p):
    d=ell(p,(0,.06,.10),(.50,.46,.44)); d=smin(d,ell(p,(0,-.40,-.14),(.30,.36,.235)),.16)
    d=smin(d,ell(p,(0,-.58,-.13),(.265,.22,.19)),.08)            # broad muzzle
    d=smin(d,ell(p,(.25,-.30,.02),(.13,.12,.12)),.06); d=smin(d,ell(p,(-.25,-.30,.02),(.13,.12,.12)),.06) # cheeks
    for s in(1,-1): d=smax(d,-sph(p,(s*.205,-.455,.135),.112),.035)  # sockets
    d=smax(d,-(ell(p,(0,-.66,-.335),(.21,.24,.075))),.03)          # roof of mouth
    return clay(p,d,3,1.0,34)
def f_nose(p):
    d=ell(p,(0,-.765,-.075),(.205,.085,.115)); d=smin(d,ell(p,(0,-.74,-.17),(.07,.07,.09)),.05)
    for s in(1,-1):
        d=smax(d,-ell(p,(s*.115,-.845,-.085),(.052,.07,.040)),.022); d=smin(d,smax(sph(p,(s*.118,-.80,-.08),.088),-ell(p,(s*.118,-.86,-.085),(.050,.09,.040)),.02),.02)
    return clay(p,d,11,.45,7,.7)
def f_jaw(p): # pivot at hinge
    d=ell(p,(0,-.40,-.045),(.225,.27,.088)); d=smin(d,ell(p,(0,-.12,-.03),(.21,.2,.10)),.08)
    d=smax(d,-ell(p,(0,-.41,.055),(.165,.215,.060)),.02)
    return clay(p,d,21,.7,9,.8)
def f_mouth(p): return ell(p,(0,-.33,.015),(.175,.26,.075))
def f_teeth(p):
    d=np.full(p.shape[:-1],9.); 
    for i,x in enumerate((-.078,.070)): d=np.minimum(d,smin(box(p,(x,-.568+abs(x)*.5,.030),(.030,.018,.040),.016),ell(p,(x,-.568+abs(x)*.5,.062),(.022,.015,.022)),.02))
    return clay(p,d,5,.12,0)
def f_brow(p): # right-hand brow, mirrored in placement
    d=cap(p,(-.125,0,0),(.0,-.035,.018),.046,.062); d=smin(d,cap(p,(.0,-.035,.018),(.125,.01,-.004),.060,.042),.04)
    for i in range(7): x=-.13+i*.043; d=smax(d,-cap(p,(x,-.12,.09),(x+.03,-.10,-.06),.010),.018)
    return clay(p,d,31,.5,5,.6)
def f_lid(p): # hollow half-shell round the eye origin
    r=np.linalg.norm(p,axis=-1); d=np.maximum(r-.107,.090-r); d=smax(d,-p[...,2]-.0,.012); return clay(p,d,41,.22,3,.5)
def f_horn(p):
    a=[(0,0,0),(.13,.0,.015),(.235,-.01,.085),(.275,-.02,.19),(.262,-.03,.275)]; r=[.098,.088,.070,.050,.036]; d=cap(p,a[0],a[1],r[0],r[1])
    for i in range(1,4): d=smin(d,cap(p,a[i],a[i+1],r[i],r[i+1]),.02)
    for i in range(6): d=d+.006*np.exp(-((np.linalg.norm(p,axis=-1)-.05-i*.042)/.010)**2)
    return clay(p,d,51,.45,8,.7)
def f_hornchip(p):
    d=f_horn(p); return smax(d,-(sph(p,(.30,-.05,.29),.075)+.008*noise(p,24,2)),.008)
def f_ear(p):
    d=ell(p,(.13,0,-.02),(.15,.045,.075)); d=smax(d,-ell(p,(.14,-.05,-.015),(.11,.035,.045)),.015); return clay(p,d,61,.5,5,.7)
def torso_core(p):
    d=ell(p,(0,.05,.34),(.60,.47,.52)); d=smin(d,ell(p,(0,.17,.72),(.50,.42,.40)),.2); d=smin(d,ell(p,(0,-.02,-.02),(.50,.44,.36)),.18)
    for s in(1,-1): d=smin(d,sph(p,(s*.50,.0,.55),.24),.14)
    return d
def f_torso(p): return clay(p,torso_core(p),71,1.1,50)
def f_vest(p):
    c=torso_core(p); d=np.maximum(c-.052,.012-c)
    z=p[...,2]; d=smax(d,-(z+.17+.012*np.sin(p[...,0]*9)),.015); d=smax(d,z-.83,.015)
    w=.085+.36*np.clip((z-.10)/.7,0,1)**1.5; front=np.where(p[...,1]<.1,w-np.abs(p[...,0]),-9.); d=smax(d,front,.012)   # open V front
    for s in(1,-1): d=smax(d,-cap(p,(s*.50,-.02,.55),(s*.9,-.02,.50),.225),.015)
    return clay(p,d,81,.55,40,.9)
def f_belt(p):
    c=torso_core(p); d=smax(np.maximum(c-.085,.02-c),np.abs(p[...,2]+.205)-.050,.014)
    return clay(p,d,91,.35,14,.8)
def f_buckle(p):
    d=box(p,(0,0,0),(.082,.02,.062),.018); d=np.maximum(d,-box(p,(0,0,0),(.050,.05,.034),.01)); d=np.minimum(d,box(p,(.0,-.008,0),(.055,.011,.010),.006)); return clay(p,d,92,.15,0)
def f_pouch(p):
    d=box(p,(0,0,0),(.115,.07,.125),.03); d=smin(d,box(p,(0,-.012,.07),(.125,.078,.062),.03),.008); d=smin(d,sph(p,(0,-.092,.03),.022),.004); return clay(p,d,93,.55,9,.8)
def f_uarm(p): return clay(p,cap(p,(0,0,0),(0,0,-.47),.185,.140),101,1.0,18)
def f_farm(p): return clay(p,smin(cap(p,(0,0,0),(0,0,-.40),.142,.125),ell(p,(0,.0,-.12),(.158,.158,.17)),.08),111,1.0,18)
def f_cuff(p): return clay(p,np.maximum(cap(p,(0,0,-.055),(0,0,.055),.158)-.0,np.maximum(np.abs(p[...,2])-.06,.11-np.hypot(p[...,0],p[...,1]))),115,.5,8,.7)
def f_fist(p): # grips a vertical (z) cylinder r~.10 centred at (0,-.17,0)
    d=ell(p,(0,.0,0),(.145,.115,.165))
    for i,z in enumerate((.100,-.002,-.104)):
        a=(.125,-.05,z); b=(.150,-.20,z-.004); c=(.045,-.315,z-.006); e=(-.055,-.300,z-.004)
        d=smin(d,np.minimum(np.minimum(cap(p,a,b,.060,.058),cap(p,b,c,.058,.055)),cap(p,c,e,.055,.047)),.016)
    d=smin(d,np.minimum(cap(p,(-.10,-.02,.03),(-.165,-.15,.055),.064,.060),cap(p,(-.165,-.15,.055),(-.085,-.275,.075),.060,.050)),.022)
    d=np.maximum(d,-(np.hypot(p[...,0],p[...,1]+.17)-.098))
    return clay(p,d,121,.6,16,.7)
def f_thigh(p): return clay(p,cap(p,(0,0,0),(0,0,-.30),.225,.180),131,.9,14)
def f_shin(p): return clay(p,smin(cap(p,(0,0,0),(0,0,-.26),.175,.185),ell(p,(0,0,-.26),(.20,.20,.06)),.03),141,.9,12)
def f_boot(p):
    d=smin(ell(p,(0,-.10,-.02),(.17,.27,.125)),cap(p,(0,.02,0),(0,.02,.12),.15,.16),.08); d=np.maximum(d,-(p[...,2]+.10)); d=np.minimum(d,smax(ell(p,(0,-.10,-.10),(.195,.30,.12)),np.abs(p[...,2]+.115)-.035,.012)); return clay(p,d,151,.6,12,.8)
def lock(seed): # a pressed clay curl: flattened tapering roll with wire-tool grooves
    rg=np.random.default_rng(seed); n=9; L=.24*rg.uniform(.85,1.15); bend=rg.uniform(.02,.07); sw=rg.uniform(-.05,.05)
    t=np.linspace(0,1,n); C=np.stack([sw*np.sin(t*3.1),-bend*np.sin(t*np.pi*.9)-.012,-L*t],1); W=.052*np.sin(np.pi*np.clip(t*.80+.22,0,1))**.7+.006; W[-1]=.008
    m=14; v=[];f=[]
    for i in range(n):
        for j in range(m):
            a=2*np.pi*j/m; g=1+.13*np.cos(a*5+rg.uniform(-.1,.1)+i*.3); v.append(C[i]+V([W[i]*math.cos(a)*g*1.05,W[i]*math.sin(a)*g*.62,0]))
    for i in range(n-1):
        for j in range(m): f.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    f.append(tuple(range(m))[::-1]); f.append(tuple((n-1)*m+j for j in range(m))); return V(v),f
# ---------- materials ----------
def tex_fingerprint(path,N=1024):
    rg=np.random.default_rng(1); H=np.zeros((N,N)); yy,xx=np.mgrid[0:N,0:N]
    for _ in range(46):
        cx,cy=rg.uniform(0,N,2); r=rg.uniform(60,105); th=rg.uniform(0,np.pi); dx=(xx-cx+N/2)%N-N/2; dy=(yy-cy+N/2)%N-N/2
        u=dx*np.cos(th)+dy*np.sin(th); v=-dx*np.sin(th)+dy*np.cos(th); q=np.hypot(u/r,v/(r*1.35)); m=np.clip(1.15-q,0,1)**.6*(q<1.15)*rg.uniform(.35,1)
        wob=6*np.sin(u/19+rg.uniform(0,6))+5*np.sin(v/23+rg.uniform(0,6)); ph=np.hypot(u,v*.72+18*np.sign(v)*0+12)+wob
        H=H*(1-m)+m*(.5+.5*np.sin(ph*2*np.pi/7.2))-.0*m
    st=np.zeros((N,N))
    for _ in range(60): # tool scratches
        x0,y0=rg.uniform(0,N,2); a=rg.uniform(0,np.pi); L=rg.uniform(40,170); d=np.abs(-(xx-x0)*np.sin(a)+(yy-y0)*np.cos(a)); l=np.abs((xx-x0)*np.cos(a)+(yy-y0)*np.sin(a)); st+=np.exp(-(d/2.2)**2)*np.clip(1-l/L,0,1)*rg.uniform(.3,.9)
    out=np.clip(.5+.32*(H-.5)*(H>0)-.4*st,0,1); import cv2; cv2.imwrite(path,(out*65535).astype(np.uint16))
def clay_mat(name,rgb,rough=.55,sss=.06,bump=1.0,var=.10,fp=2.2,spec=.35):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord'); off=N.new('ShaderNodeMapping'); off.name='BOIL'; L.new(tc.outputs['Object'],off.inputs['Vector'])
    n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=3.1; n1.inputs['Detail'].default_value=5; L.new(off.outputs[0],n1.inputs['Vector'])
    mix=N.new('ShaderNodeMix'); mix.data_type='RGBA'; c=V(rgb); mix.inputs[6].default_value=(*np.clip(c*(1-var*2.2),0,1),1); mix.inputs[7].default_value=(*np.clip(c*(1+var*2.4)+.004,0,1),1); L.new(n1.outputs[0],mix.inputs[0]); 
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=4; ao.inputs['Distance'].default_value=.10; mu=N.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=.55; L.new(mix.outputs[2],mu.inputs[6]); L.new(ao.outputs['Color'],mu.inputs[7]); L.new(mu.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.06,.03,.02); b.inputs['Specular IOR Level'].default_value=spec
    img=bpy.data.images.get('fp') or bpy.data.images.load(os.path.abspath('tex/fp.png')); img.name='fp'; img.colorspace_settings.name='Non-Color'
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(fp,)*3; L.new(off.outputs[0],mp.inputs['Vector']); im=N.new('ShaderNodeTexImage'); im.image=img; im.projection='BOX'; im.projection_blend=.25; L.new(mp.outputs[0],im.inputs[0])
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=24; n2.inputs['Detail'].default_value=6; L.new(off.outputs[0],n2.inputs['Vector'])
    b1=N.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=.24*bump; b1.inputs['Distance'].default_value=.010; L.new(im.outputs[0],b1.inputs['Height'])
    b2=N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.38*bump; b2.inputs['Distance'].default_value=.014; L.new(n2.outputs[0],b2.inputs['Height']); L.new(b1.outputs[0],b2.inputs['Normal']); L.new(b2.outputs[0],b.inputs['Normal'])
    return m
def eye_mat():
    m=bpy.data.materials.new('eye_glass'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sx.inputs[0])
    cb=N.new('ShaderNodeCombineXYZ'); L.new(sx.outputs[0],cb.inputs[0]); L.new(sx.outputs[2],cb.inputs[1]); ln=N.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L.new(cb.outputs[0],ln.inputs[0])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.004,.003,.002,1); e[1].position=1; e[1].color=(.02,.012,.008,1)
    for po,co in((.33,(.004,.003,.002,1)),(.36,(.30,.10,.012,1)),(.55,(.62,.27,.035,1)),(.66,(.20,.065,.01,1)),(.71,(.025,.014,.008,1))): x=e.new(po); x.color=co
    mt=N.new('ShaderNodeMath'); mt.operation='MULTIPLY'; mt.inputs[1].default_value=1/.0883; L.new(ln.outputs['Value'],mt.inputs[0]); L.new(mt.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.05; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02; L.new(r.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.12
    return m
def simple(name,rgb,rough=.5,metal=0,emit=0,ec=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*(ec or rgb),1); b.inputs['Emission Strength'].default_value=emit
    return m
# ---------- object helpers ----------
COL=None
def obj(name,v,f,mat,parent=None,loc=(0,0,0),smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,x)) for x in v] if not isinstance(f,np.ndarray) else np.asarray(v,dtype=float).tolist(),[],f.tolist() if isinstance(f,np.ndarray) else f); me.update()
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); COL.objects.link(o); o.location=loc
    if mat: me.materials.append(mat)
    if parent: o.parent=parent
    return o
def empty(name,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); o.empty_display_size=.1; COL.objects.link(o); o.location=loc
    if parent: o.parent=parent
    return o
def part(name,fn,lo,hi,mat,parent=None,loc=(0,0,0),step=S,mirror=False):
    v,f=mesh(name,fn,lo,hi,step)
    if mirror: v=v*V([-1,1,1]); f=f[:,::-1]
    return obj(name,v,f,mat,parent,loc)
def scatter(name,P,Nrm,Down,parent,mat,rg,size=1.0,locks=[]):
    """join many curls into one mesh so the piece stays rigid with its parent"""
    VV=[];FF=[];n=0
    for p,nr,dn in zip(P,Nrm,Down):
        v,f=locks[rg.integers(len(locks))]; nr=nr/np.linalg.norm(nr); dn=dn-nr*(dn@nr)+nr*rg.uniform(-.02,.16); dn/=np.linalg.norm(dn); z=-dn; x=np.cross(nr*-1,z)*-1; x/=np.linalg.norm(x); y=np.cross(z,x)
        a=rg.normal(0,.22); x2=x*math.cos(a)+z*math.sin(a); z2=-x*math.sin(a)+z*math.cos(a); s=size*rg.uniform(.75,1.2) if np.isscalar(size) else size
        w=(v*s)@np.stack([x2,y,z2]); 
        if (w.mean(0))@nr< -.0 and False: w=w
        VV.append(w+p); FF+= [tuple(i+n for i in q) for q in f]; n+=len(v)
    return obj(name,np.concatenate(VV),FF,mat,parent)
def surf_points(fn_v,fn_f,sel,rg,n,mind):
    v=fn_v; f=fn_f; a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; nr=np.cross(b-a,c-a); ar=np.linalg.norm(nr,axis=1); ce=(a+b+c)/3; nr=nr/np.maximum(ar[:,None],1e-9); ok=sel(ce); w=ar*ok; w/=w.sum()
    idx=rg.choice(len(f),n*8,p=w); P=[];N=[]
    for i in idx:
        if len(P)>=n: break
        if P and np.min(np.linalg.norm(V(P)-ce[i],axis=1))<mind: continue
        P.append(ce[i]); N.append(nr[i])
    return V(P),V(N)
# ---------- build ----------
def build(col):
    global COL; COL=col; import os
    os.makedirs('tex',exist_ok=True); os.makedirs('cache',exist_ok=True)
    if not os.path.exists('tex/fp.png'): tex_fingerprint('tex/fp.png')
    M=dict(skin=clay_mat('clay_hide',(.115,.052,.026)),wool=clay_mat('clay_wool',(.043,.0205,.0115),.62,.03,.8,.16,3.4),wool2=clay_mat('clay_wool_warm',(.085,.038,.017),.60,.04,.8,.16,3.4),nose=clay_mat('clay_nose',(.020,.013,.012),.36,.02,.7,.08,3,.55),horn=clay_mat('clay_horn',(.33,.25,.155),.42,.12,.8,.12,3),vest=clay_mat('clay_vest',(.30,.030,.026),.60,.05,1.0,.10,2.4),canvas=clay_mat('clay_canvas',(.36,.235,.105),.68,.05,1.0,.10,2.6),brass=clay_mat('clay_brass',(.55,.33,.08),.35,.0,.5,.1,3,.6),pants=clay_mat('clay_trousers',(.030,.038,.055),.66,.03,1.0,.12,2.4),boot=clay_mat('clay_boot',(.045,.024,.014),.48,.03,1.0,.12,2.6),mouth=simple('mouth_dark',(.028,.006,.006),.5),teeth=clay_mat('clay_teeth',(.62,.53,.36),.38,.1,.5,.06,3),ear=clay_mat('clay_ear',(.12,.055,.035)),eye=eye_mat())
    rg=np.random.default_rng(5); locks=[lock(i) for i in range(9)]; R={}
    R['root']=empty('BOONE_root'); R['hips']=empty('BOONE_hips',R['root'],(0,0,.80))
    R['chest']=empty('BOONE_chest',R['hips'],(0,0,.20))
    tv,tf=mesh('torso',f_torso,(-.8,-.6,-.5),(.8,.75,1.25),.0145); obj('torso',tv,tf,M['skin'],R['chest'])
    part('vest',f_vest,(-.85,-.65,-.4),(.85,.8,1.05),M['vest'],R['chest'],step=.0125); part('belt',f_belt,(-.75,-.65,-.36),(.75,.7,-.06),M['canvas'],R['chest'])
    part('buckle',f_buckle,(-.12,-.06,-.1),(.12,.06,.1),M['brass'],R['chest'],(0,-.50,-.205),.006)
    for s in(1,-1):
        o=part('pouch%+d'%s,f_pouch,(-.18,-.15,-.18),(.18,.12,.18),M['canvas'],R['chest'],(s*.36,-.43,-.30),.009); o.rotation_euler=(.05,s*-.06,s*.55)
        pass
    vv,_=mesh('vest',f_vest,(-.85,-.65,-.4),(.85,.8,1.05),.0125)
    for i in range(3):
        z=.0+.155*i; x=.175+.045*i; c=vv[(np.abs(vv[:,2]-z)<.03)&(np.abs(vv[:,0]-x)<.03)]; y=c[:,1].min(); b=part('vbtn%d'%i,lambda p:clay(p,np.minimum(cylz(p,(0,0,0),.036,.012,.008),9),97,.25,0),(-.06,-.06,-.04),(.06,.06,.04),M['brass'],R['chest'],(x,y-.004,z),.005); b.rotation_euler=(math.pi/2-.05,0,.3)
    # mane on the chest and hump
    P,N=surf_points(tv,tf,lambda c:((c[:,2]>.50)&(c[:,1]>-.1))&(c[:,2]>.80)|((c[:,2]>.62)&(c[:,1]<.0)&(np.abs(c[:,0])<.40)),rg,300,.045); scatter('mane',P-N*.012,N,np.tile(V([0,-.12,-1.]),(len(P),1)),R['chest'],M['wool'],rg,1.15,locks)
    P,N=surf_points(tv,tf,lambda c:(c[:,2]>.05)&(c[:,2]<.75)&(c[:,1]<-.2)&(np.abs(c[:,0])<.07+.36*np.clip((c[:,2]-.1)/.7,0,1)**1.5),rg,110,.042); scatter('chestwool',P-N*.02,N,np.tile(V([0,-.1,-1.]),(len(P),1)),R['chest'],M['wool2'],rg,.85,locks)
    # head
    R['neck']=empty('BOONE_neck',R['chest'],(0,-.18,.86)); R['head']=empty('BOONE_head',R['neck'],(0,-.30,.10))
    hv,hf=mesh('skull',f_skull,(-.62,-.9,-.46),(.62,.62,.62),S); obj('skull',hv,hf,M['skin'],R['head']); part('nose',f_nose,(-.27,-.92,-.32),(.27,-.6,.09),M['nose'],R['head'],step=.008)
    R['jaw']=empty('BOONE_jaw',R['head'],(0,-.24,-.232)); jv,jf=mesh('jaw',f_jaw,(-.32,-.75,-.22),(.32,.2,.14),.010); obj('jaw',jv,jf,M['skin'],R['jaw']); part('mouthcav',f_mouth,(-.22,-.64,-.1),(.22,.0,.12),M['mouth'],R['jaw'],step=.014); part('teeth',f_teeth,(-.14,-.62,-.02),(.14,-.48,.10),M['teeth'],R['jaw'],step=.006)
    P,N=surf_points(jv,jf,lambda c:(c[:,2]<-.045)&(c[:,1]<.02),rg,75,.036); dn=np.tile(V([0,-.05,-1.]),(len(P),1)); scatter('beard',P-N*.02,N*.6+V([0,-.75,0]),dn,R['jaw'],M['wool'],rg,1.42,locks)
    face=lambda c:~((c[:,1]<-.30)&(c[:,2]<.27))&~((c[:,1]<-.12)&(c[:,2]<-.02)&(np.abs(c[:,0])<.2))&(c[:,2]>-.33)
    P,N=surf_points(hv,hf,lambda c:face(c),rg,560,.038); dn=np.stack([P[:,0]*.9,np.where(P[:,2]>.30,-.55,.12),np.where(P[:,2]>.30,-.35,-1.)],1); scatter('headwool',P-N*.014,N,dn,R['head'],M['wool'],rg,1.0,locks)
    k=46; X=rg.uniform(-.27,.27,k); Pf=np.stack([X,-.33-.06*np.cos(X*5)+rg.uniform(-.05,.09,k),.44+.05*np.cos(X*5)+rg.uniform(-.05,.05,k)],1); scatter('forelock',Pf,np.tile(V([0,-.8,.45]),(k,1)),np.stack([X*1.0,np.full(k,-.45),np.full(k,-.75)],1),R['head'],M['wool2'],rg,1.02,locks)
    for s,n in((1,'L'),(-1,'R')):
        o=part('horn'+n,f_horn if s==1 else f_hornchip,(-.12,-.14,-.14),(.42,.12,.38),M['horn'],R['head'],(s*.40,-.08,.31),.0085,mirror=s<0); o.scale=(1.38,1.3,1.42)
        R['ear'+n]=part('ear'+n,f_ear,(-.05,-.08,-.12),(.32,.07,.08),M['ear'],R['head'],(s*.44,-.05,.10),.0085,mirror=s<0); R['ear'+n].rotation_euler=(0,s*.45,s*.25)
        e=empty('BOONE_eye'+n,R['head'],(s*.205,-.447,.135)); R['eyec'+n]=e
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=.0883); b=bpy.context.object; b.name='eyeball'+n; [c.objects.unlink(b) for c in b.users_collection]; COL.objects.link(b); b.data.shade_smooth(); b.data.materials.append(M['eye']); b.parent=e; R['eye'+n]=b
        R['lidU'+n]=part('lidU',f_lid,(-.13,-.13,-.03),(.13,.13,.13),M['skin'],e,step=.0065); R['lidD'+n]=part('lidD',f_lid,(-.13,-.13,-.03),(.13,.13,.13),M['skin'],e,step=.0065)
        R['brow'+n]=part('brow'+n,f_brow,(-.22,-.14,-.10),(.22,.10,.12),M['wool'],R['head'],(s*.205,-.545,.262),.008,mirror=s<0)
        # arm
        R['sh'+n]=empty('BOONE_shoulder'+n,R['chest'],(s*.62,-.02,.60)); R['ua'+n]=part('uarm'+n,f_uarm,(-.24,-.24,-.68),(.24,.24,.24),M['skin'],None,mirror=s<0); R['fa'+n]=part('farm'+n,f_farm,(-.21,-.21,-.58),(.21,.21,.2),M['skin'],None,mirror=s<0)
        part('cuff'+n,f_cuff,(-.21,-.21,-.1),(.21,.21,.1),M['canvas'],R['fa'+n],(0,0,-.36),.0095)
        R['fi'+n]=part('fist'+n,f_fist,(-.27,-.42,-.22),(.27,.16,.22),M['skin'],None,step=.0095,mirror=s<0)
        uv,uf=mesh('uarm',f_uarm,(-.24,-.24,-.68),(.24,.24,.24),S); P,N=surf_points(uv,uf,lambda c:c[:,2]>-.30,rg,70,.05); scatter('armwool'+n,P-N*.014,N,np.tile(V([0,0,-1.]),(len(P),1)),R['ua'+n],M['wool'],rg,.95,locks)
        # leg
        R['th'+n]=part('thigh'+n,f_thigh,(-.28,-.28,-.52),(.28,.28,.28),M['pants'],None,mirror=s<0); R['sn'+n]=part('shin'+n,f_shin,(-.25,-.25,-.40),(.25,.25,.22),M['pants'],None,mirror=s<0); R['bo'+n]=part('boot'+n,f_boot,(-.25,-.45,-.17),(.25,.25,.32),M['boot'],None,mirror=s<0)
    part('seat',lambda p: f_thigh(p),(-.28,-.28,-.52),(.28,.28,.28),M['pants'],R['hips'],(0,0,.02)).scale=(1.95,1.65,.75)
    cot=clay_mat('cotton',(.80,.82,.86),.95,.5,.5,.03,3,.1); fc=lambda p:smin(smin(sph(p,(0,0,0),.070),sph(p,(.055,.01,.03),.050),.03),sph(p,(-.05,-.01,.035),.045),.03)+.010*noise(p,20,1)+.007*noise(p,46,2)
    R['puff']=[]
    for i in range(8): o=part('puff',fc,(-.19,)*3,(.19,)*3,cot,None,step=.009); o.scale=(0,0,0); R['puff'].append(o)
    R['M']=M; return R
# ---------- posing ----------
def aim(o,a,b,pole=(0,1,0)):
    """point the part's -Z from a to b, keeping its +Y toward pole"""
    a,b=Vector(a),Vector(b); z=(a-b).normalized(); y=Vector(pole); y=(y-z*y.dot(z)).normalized(); x=y.cross(z); m=Matrix((x,y,z)).transposed().to_4x4(); m.translation=a; o.matrix_world=m
def ik(a,c,l1,l2,pole):
    a,c=Vector(a),Vector(c); d=c-a; L=min(d.length,(l1+l2)*.998); u=d.normalized(); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-x*x,0)); p=Vector(pole); p=(p-u*p.dot(u)).normalized(); return a+u*x+p*h, a+u*L
def pose(R,st,frame=None):
    g=st.get; r=R
    r['root'].location=g('root',(0,0,0)); r['root'].rotation_euler=(0,0,g('yaw',0)); hp=g('hips',(0,0,0)); r['hips'].location=(hp[0],hp[1],.80+hp[2]); r['hips'].rotation_euler=g('hiprot',(0,0,0)); r['chest'].rotation_euler=g('chest',(0,0,0)); b=g('breath',0); r['chest'].scale=(1+b*.012,1+b*.022,1+b*.008)
    r['neck'].rotation_euler=g('neck',(0,0,0)); r['head'].rotation_euler=g('head',(0,0,0)); j=g('jaw',0); w=g('wide',0); r['jaw'].rotation_euler=(j*.42,0,g('jawz',0)); r['jaw'].location=(g('jawx',0),-.24-.02*w*-1,-.232-.085*j); r['jaw'].scale=(1+.10*w,1-.05*w,1)
    lk=g('look',(0,0)); 
    for s,n in((1,'L'),(-1,'R')):
        r['eye'+n].rotation_euler=(lk[1],0,lk[0]); bl=g('lid'+n,g('lid',.30)); r['lidU'+n].rotation_euler=(-1.18+1.95*bl+.35*lk[1],s*g('lidtilt',.12),0); r['lidD'+n].rotation_euler=(math.pi+.62-.55*g('squint',.25),0,0)
        bw=g('brow'+n,g('brow',0)); r['brow'+n].location=(s*.205,-.545,.262+.05*bw); r['brow'+n].rotation_euler=(0,-s*(g('anger',.18)),0); r['ear'+n].rotation_euler=(0,s*(.45+g('ear'+n,0)),s*.25)
    bpy.context.view_layer.update(); objs=[]
    for s,n in((1,'L'),(-1,'R')):
        sh=r['sh'+n].matrix_world.translation; pos,eu=g('hand'+n); W=r['root'].matrix_world; Wr=W.to_3x3()  # fist (pos, euler) in BOONE_root space
        fm=W@Matrix.LocRotScale(Vector(pos),Euler(eu),None); wrist=fm@Vector((0,.10,0)); el,wr=ik(sh,wrist,.47,.44,Wr@Vector(g('elbow'+n,(s*1.0,.35,-.75)))); r['fi'+n].matrix_world=fm; aim(r['ua'+n],sh,el,Wr@Vector((0,1,0))); aim(r['fa'+n],el,wr,Wr@Vector((0,1,0)))
        hj=r['hips'].matrix_world@Vector((s*.27,0,-.05)); ft=g('foot'+n,((s*.30,0,.15),(0,0,s*-.12))); fr=W@Matrix.LocRotScale(Vector(ft[0]),Euler(ft[1]),None); an=fr@Vector((0,.02,.12)); kn,a2=ik(hj,an,.32,.30,Wr@Vector(g('knee',(s*.15,-1,0)))); r['bo'+n].matrix_world=fr; aim(r['th'+n],hj,kn,Wr@Vector((0,1,0))); aim(r['sn'+n],kn,a2,Wr@Vector((0,1,0)))
    if frame is not None:
        for k,o in r.items():
            if k in('M','puff') or k[:2]=='sh' or k[:4]=='eyec': continue
            o.rotation_mode='XYZ'; 
            for ch in('location','rotation_euler','scale'): o.keyframe_insert(ch,frame=frame)

"""MARA: a waxed canvas pack whose main zipper is her mouth."""
from kit2 import *
HW,HD,HH=.64,.36,.86   # half sizes; body centre z=.88
MZ,MW,MH=1.04,.47,.150 # mouth centre height, half width, largest half opening
def core(p):
    q=p-V([0,0,.88]); t=np.clip((p[...,2]-.05)/1.7,0,1); wx=1-.10*t**2+.05*np.sin(np.pi*t); wy=1+.16*np.sin(np.pi*np.clip(t*1.05,0,1))-.15*t
    return box(np.stack([q[...,0]/wx,q[...,1]/wy,q[...,2]],-1),(0,0,0),(HW,HD,HH),.24)
def sag(p,d,seed,a=1.0): return d+a*(.016*noise(p,3.2,seed)+.006*noise(p,8,seed+1))
def f_plain(p): return sag(p,core(p),1)
def zc(x): return MZ+.045*(np.asarray(x)/MW)**2
def lens(x,e=.62): return np.clip(1-(np.asarray(x)/MW)**2,0,1)**e
def f_body(p):
    d=f_plain(p); h=MH*lens(p[...,0],.5)+.02; cav=np.maximum(np.maximum(np.abs(p[...,2]-zc(p[...,0]))-h,np.abs(p[...,0])-MW-.01),p[...,1]+.02); return smax(d,-cav,.012)
def f_throat(p): return box(p,(0,-.02,MZ+.01),(.50,.05,.20),.02)
def f_pocket(p):
    d=box(p,(0,-.40,.42),(.47,.155,.315),.10); d=d+.010*noise(p,4,2)+.004*noise(p,10,1); return d
def f_flap(p):
    c=box(p,(0,-.40,.43),(.485,.172,.335),.11)+.010*noise(p,4,2); d=np.maximum(c-.010,-c-.022); z0=.50-.10*(1-(p[...,0]/.5)**2); d=smax(d,z0-p[...,2],.012); return smax(d,p[...,1]+.36,.01)
def f_lidc(p):
    r=np.linalg.norm(p,axis=-1); d=np.maximum(r-.128,.112-r); return smax(d,-p[...,2],.010)+.003*noise(p,9,1)
def f_browc(p): d=box(p,(0,0,0),(.125,.014,.040),.014); return d+.004*noise(p,9,2)
def eye_mat2(R,ir=((.10,.20,.10),(.21,.36,.15),(.03,.06,.03))):
    m=bpy.data.materials.new('eye_enamel'); m.use_nodes=True; nt=m.node_tree;N=nt.nodes;L=nt.links;b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sx.inputs[0]); cb=N.new('ShaderNodeCombineXYZ'); L.new(sx.outputs[0],cb.inputs[0]); L.new(sx.outputs[2],cb.inputs[1]); ln=N.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L.new(cb.outputs[0],ln.inputs[0]); mt=N.new('ShaderNodeMath'); mt.operation='MULTIPLY'; mt.inputs[1].default_value=1/R; L.new(ln.outputs['Value'],mt.inputs[0])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(.004,.003,.003,1); e[1].color=(.80,.74,.60,1)
    for po,co in((.27,(.004,.003,.003,1)),(.30,(*ir[0],1)),(.47,(*ir[1],1)),(.54,(*ir[2],1)),(.57,(.80,.74,.60,1))): x=e.new(po); x.color=co
    L.new(mt.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.08; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.03; return m
def buckle(name,M,parent):
    def f(p):
        d=box(p,(0,0,0),(.085,.018,.062),.016); d=np.maximum(d,-box(p,(0,0,.018),(.056,.05,.012),.006)); return np.maximum(d,-box(p,(0,0,-.022),(.056,.05,.012),.006))
    return part(name,f,(-.11,-.04,-.09),(.11,.04,.09),M['brass'],parent,step=.005)
def build():
    M=dict(canvas=canvas_mat('cloth_olive',(.095,.092,.038),wax=.20),flap=canvas_mat('cloth_flap',(.078,.075,.031),wax=.20),lin=canvas_mat('cloth_lining',(.62,.17,.028),.7,4.5,.1,.8,0),web=canvas_mat('cloth_web',(.27,.185,.085),.7,6,.1,1.2,0),leather=clay_mat('clay_leather',(.165,.062,.022),.42,.02,.55,.16,1.6,.5),tape=canvas_mat('cloth_tape',(.030,.027,.020),.7,7,.08,1,0),thread=simple('thread',(.82,.66,.36),.6),dark=simple('throat',(.030,.008,.004),.8))
    brass=clay_mat('clay_brass2',(.72,.46,.15),.26,0,.15,.08,3,.6); brass.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1; M['brass']=brass
    R=dict(M=M); r=R['root']=empty('MARA'); b=R['body']=empty('BODY',r)
    part('body',f_body,(-.85,-.62,-.05),(.85,.55,1.85),M['canvas'],b,step=.0125); part('throat',f_throat,(-.54,-.12,.8),(.54,.06,1.3),M['lin'],b,step=.02)
    R['surf']=S=Surf(lambda p:f_plain(p),(-.72,.02),(.72,1.74))
    part('pocket',f_pocket,(-.55,-.62,.05),(.55,-.18,.80),M['canvas'],b,step=.0105); part('flap',f_flap,(-.56,-.66,.34),(.56,-.30,.84),M['flap'],b,step=.0085)
    PS=Surf(lambda p:np.minimum(f_pocket(p),f_flap(p)),(-.5,.09),(.5,.76),.01)
    # flap stitching, two rows, and pocket edge
    x=np.linspace(-.43,.43,60)
    for k,o in enumerate((.022,.040)): stitches('fs%d'%k,PS.on(x,.50-.10*(1-(x/.5)**2)+o,.002),M['thread'],b)
    a=np.linspace(0,1,50); stitches('ps',PS.on(np.r_[np.full(14,-.40),np.linspace(-.40,.40,40),np.full(14,.40)],np.r_[np.linspace(.36,.165,14),np.full(40,.165),np.linspace(.165,.36,14)],.002),M['thread'],b)
    # leather straps with brass buckles over the flap
    for s in(1,-1):
        z=np.linspace(.735,.20,40); C=PS.on(np.full(40,s*.24),z,.018); v,f=ribbon(C,(1,0,0),.088,.020); obj('strap%d'%s,v,f,M['leather'],b); 
        for q in(-1,1): stitches('ss%d%d'%(s,q),C[:,:]+V([q*.034,-.010,0]),M['thread'],b,.018,.013,.004,.003)
        bk=buckle('bk%d'%s,M,b); bk.location=PS.on(s*.24,.395,.046); bk.rotation_euler=(-.05,0,0)
        for j,zz in enumerate((.32,.28,.24)): e=lathe('hole%d%d'%(s,j),[(0,0),(.010,0),(.011,.004),(0,.004)],M['dark'],b,PS.on(s*.24,zz,.028),seg=14); e.rotation_euler=(math.pi/2,0,0)
    # leather name patch
    pt=part('patch',lambda p:box(p,(0,0,0),(.125,.012,.052),.012)+.002*noise(p,9,1),(-.15,-.03,-.07),(.15,.03,.07),M['leather'],b,PS.on(0,.655,.008),.006); pt.rotation_euler=(-.10,0,0); text('pt','HARROW',.066,M['thread'],b,tuple(PS.on(0,.655,.022)),(math.pi/2-.10,0,0),.002,track=1.12)
    # side seams / piping
    for s in(1,-1):
        z=np.linspace(.12,1.60,70); xs=s*(.565-.06*((z-.88)/.8)**2); C=S.on(xs,z,.004); v,f=tube(C,.013); obj('pipe%d'%s,v,f,M['leather'],b); stitches('sm%d'%s,S.on(xs-s*.034,z,.001),M['thread'],b)
    x=np.linspace(-.50,.50,60); C=S.on(x,1.60+.05*(1-(x/.5)**2),.004); v,f=tube(C,.013); obj('pipet',v,f,M['leather'],b)
    # handle
    C=bez([(-.20,0,1.70),(-.20,-.02,2.02),(.20,-.02,2.02),(.20,0,1.70)],40); v,f=ribbon(C,(0,1,0),.085,.034); obj('handle',v,f,M['leather'],b)
    # mouth hem stitch (outside the moving lips)
    for q in(1,-1): x=np.linspace(-MW,MW,60); z=zc(x)+q*(MH*lens(x,.5)+.055); stitches('hem%d'%q,S.on(x,z,.012),M['thread'],b)
    x=np.linspace(-1,1,80); 
    for nm,m in(('lipU','canvas'),('lipD','canvas'),('tapeU','tape'),('tapeD','tape')): R[nm]=obj(nm,V([[0,0,0],[.1,0,0],[0,0,.1]]),[(0,1,2)],M[m],b)
    R['teeth']=obj('teeth',V([[0,0,0],[.1,0,0],[0,0,.1]]),[(0,1,2)],M['brass'],b)
    sl=R['slider']=empty('SLIDER',b); part('slb',lambda p:np.minimum(smin(box(p,(0,0,.0),(.050,.020,.040),.014),box(p,(.03,0,0),(.03,.024,.028),.012),.01),box(p,(0,-.030,0),(.030,.010,.010),.006)),(-.07,-.06,-.06),(.08,.04,.06),M['brass'],sl,step=.0045)
    pl=R['pull']=empty('PULL',sl,(0,-.036,0)); part('plr',lambda p:np.maximum(box(p,(0,0,-.040),(.022,.006,.040),.008),-box(p,(0,0,-.035),(.011,.02,.022),.006)),(-.04,-.02,-.10),(.04,.02,.02),M['brass'],pl,step=.004); part('pll',lambda p:box(p,(0,-.002,-.155),(.030,.009,.085),.014)+.002*noise(p,12,1),(-.05,-.03,-.26),(.05,.03,-.04),M['leather'],pl,step=.005)
    # eyes in brass grommets
    em=eye_mat2(.108)
    for s,n in((1,'L'),(-1,'R')):
        c=S.on(s*.225,1.375,-.018); e=empty('eye'+n,b,c); R['eyec'+n]=e; e.rotation_euler=(-.05,0,s*.10)
        g=lathe('grom'+n,[(.122,-.03),(.150,-.02),(.160,.004),(.150,.026),(.128,.030),(.118,.012)],M['brass'],e,(0,-.005,0),64); g.rotation_euler=(math.pi/2,0,0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=.108); o=bpy.context.object; [c2.objects.unlink(o) for c2 in o.users_collection]; char.COL.objects.link(o); o.data.shade_smooth(); o.data.materials.append(em); o.parent=e; R['eye'+n]=o
        for q in 'UD': R['lid'+q+n]=part('lidc',f_lidc,(-.15,-.15,-.03),(.15,.15,.15),M['flap'],e,step=.0065)
        w=R['brow'+n]=empty('brow'+n,b,S.on(s*.225,1.585,.028)); part('browc',f_browc,(-.15,-.03,-.06),(.15,.03,.06),M['leather'],w,step=.006)
        for q in(-1,1): stitches('bs%s%d'%(n,q),V([[-.105,-.014,q*.026],[.105,-.014,q*.026]]),M['thread'],w,.018,.013,.004,.003)
        R['arm'+n]=obj('arm'+n,V([[0,0,0],[.1,0,0],[0,0,.1]]),[(0,1,2)],M['web'],r); R['hand'+n]=buckle('hand'+n,M,r); part('tab%s'%n,lambda p:box(p,(0,0,0),(.05,.05,.075),.02)+.002*noise(p,9,1),(-.08,-.08,-.10),(.08,.08,.10),M['leather'],b,(s*.625,-.10,1.20),.008)
    # shoulder straps seen behind
    for s in(1,-1): C=bez([(s*.30,.30,1.66),(s*.95,.55,1.5),(s*.95,.55,.4),(s*.45,.30,.12)],40); v,f=ribbon(C,(1,.3,0),.13,.05); obj('back%d'%s,v,f,M['web'],b)
    return R
U0,U1=-1.0,.97
def pose(R,st):
    """st: open 0..1 (how far lips part), slide 0..1 (slider left to right), wide, look, lid, brow, tilt, squash, handL/R"""
    g=st.get; S=R['surf']; o=g('open',0); sld=g('slide',1); sx=-MW*.985+sld*MW*1.97; w=g('wide',0)
    R['root'].rotation_euler=g('rot',(0,0,0)); R['root'].location=g('loc',(0,0,0)); sq=g('squash',0); R['body'].scale=(1-sq*.5,1-sq*.5,1+sq); R['body'].rotation_euler=(g('lean',0),g('roll',0),0)
    x=np.linspace(-MW,MW,90); beh=np.clip((sx-x)/.07,0,1); beh=beh*beh*(3-2*beh); base=.010+o*(MH-.012); hw=lens(x,.62+.35*max(0,-w))*beh; gapU=base*hw*(.86+.0*w); gapD=base*hw*1.05; s=g('smile',0)
    cz=zc(x)+s*(.05*(x/MW)**2-.02); hh=MH*lens(x,.5)
    oU=S.on(x,zc(x)+hh+.046,.004); oD=S.on(x,zc(x)-hh-.046,.004); tU=S.on(x,cz+gapU+.030,.016); tD=S.on(x,cz-gapD-.030,.016); eU=S.on(x,cz+gapU+.007,.014); eD=S.on(x,cz-gapD-.007,.014)
    # lips droop outward a touch when they part
    for A,h in((tU,gapU),(tD,gapD),(eU,gapU),(eD,gapD)): A[:,1]-=.10*h
    remesh(R['lipU'],*sheet(tU,oU,.016,7,.010)); remesh(R['lipD'],*sheet(oD,tD,.016,7,.010)); remesh(R['tapeU'],*sheet(eU,tU+V([0,.004,.006]),.006,3)); remesh(R['tapeD'],*sheet(tD+V([0,.004,-.006]),eD,.006,3))
    n=46; tx=np.linspace(-MW*.97,MW*.97,n); c=V([(a,b,d) for a in(-1,1) for b in(-1,1) for d in(-1,1)],float)*V([.0058,.010,.0135]); F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; vv=[];ff=[];k=0
    for E,q in((eU,1),(eD,-1)):
        for i in range(n):
            u=tx[i]+(0 if q>0 else .0105); p=V([np.interp(u,x,E[:,j]) for j in range(3)]); cl=1-min(1,(np.interp(u,x,gapU))/.02); p=p+V([0,-.009,-q*.006*cl]); vv.append(c+p); ff+=[tuple(a+k for a in f) for f in F]; k+=8
    me=R['teeth'].data; m=[*me.materials]; me.clear_geometry(); me.from_pydata(np.concatenate(vv).tolist(),[],ff); me.update()
    p=V([np.interp(sx,x,(eU[:,j]+eD[:,j])/2) for j in range(3)]); R['slider'].location=p+V([0,-.024,0]); R['slider'].rotation_euler=(0,-float(np.interp(sx,x,np.gradient(cz,x)))*1.0,0); R['pull'].rotation_euler=(g('pullx',.10),g('pull',0),0)
    lk=g('look',(0,0))
    for q,n in((1,'L'),(-1,'R')):
        R['eye'+n].rotation_euler=(lk[1],0,lk[0]); bl=g('lid'+n,g('lid',.3)); R['lidU'+n].rotation_euler=(-1.25+1.95*bl+.35*lk[1],q*g('lidtilt',.06),0); R['lidD'+n].rotation_euler=(math.pi+.70-.75*g('squint',.1),0,0)
        bw=g('brow'+n,g('brow',0)); l=S.on(q*.225,1.585,.030); R['brow'+n].location=(l[0],l[1],l[2]+.05*bw); R['brow'+n].rotation_euler=(-.10,-q*g('anger',0)+g('btilt'+n,0),0)
        sh=V([q*.635,-.13,1.20]); h,eu=g('hand'+n,((q*.80,-.22,.62),(0,q*.12,0))); h=V(h,float); em=Euler(eu).to_matrix(); att=h+V(em@Vector((0,0,.05))); d=np.linalg.norm(att-sh); slack=max(0,1.0-d)
        up=V(em@Vector((0,0,1.0))); C=bez([sh,sh+V([q*(.16+.35*slack),-.10,.10+.0*slack]),att+up*(.22+.25*slack)+V([q*.10*slack,-.05,0]),att],44); v,f=ribbon(C,V(em@Vector((1,0,0))),.108,.016); remesh(R['arm'+n],v,f); R['hand'+n].location=h; R['hand'+n].rotation_euler=eu

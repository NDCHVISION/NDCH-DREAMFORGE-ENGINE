"""PIP: a very small clay habanero. SMALL MENACE hot sauce. One unit is about 2.2 cm."""
import sys; from kit2 import *; from char import aim, ik
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator
PR=PchipInterpolator([0,.05,.16,.34,.55,.74,.88,1],[.018,.060,.150,.275,.375,.420,.385,.22])
def core(p):
    q=p-V([0,0,.62]); th=np.arctan2(q[...,0],-q[...,1]); z=q[...,2]; t=np.clip((z+.62)/1.1,0,1)
    prof=PR(t); lob=1+(.085*np.cos(4*th+.8+z*1.1)+.040*np.cos(7*th+2-z*2.3))*np.clip(t*2.4-.2,0,1)*(1-.60*np.clip(np.cos(th),0,1)**2)
    k=np.clip((.30-t)/.30,0,1)**2; q=np.stack([q[...,0]-.10*k,q[...,1],q[...,2]],-1); r=np.hypot(q[...,0],q[...,1]*1.08); d=(r-prof*lob)*.80; return np.maximum(smax(d,z-.47,.16),-z-.62)
def f_body(p):
    d=core(p); d=d+.020*noise(p,2.6,2)+.010*noise(p,6,1); return clay(p,d,17,.45,20,1.0)
def f_cap(p):
    q=p; r=np.hypot(q[...,0],q[...,1]); th=np.arctan2(q[...,1],q[...,0]); R=.27+.085*np.cos(5*th+.4); d=ell(q,(0,0,-.02),(.40,.40,.10)); d=smax(d,r-R,.03); d=smin(d,cap(q,(0,0,.02),(.05,-.02,.20),.065,.055),.05); d=smin(d,cap(q,(.05,-.02,.20),(.17,-.05,.33),.055,.072),.03); return clay(p,d,23,.5,8,.7)
def f_hand(p): # mitten
    d=ell(p,(0,0,-.05),(.085,.06,.09)); d=smin(d,cap(p,(.05,-.02,-.02),(.095,-.055,-.075),.034,.030),.02); return clay(p,d,33,.45,5,.6)
def f_shoe(p):
    d=smin(ell(p,(0,-.05,.055),(.105,.165,.075)),sph(p,(0,.02,.10),.07),.04); d=smax(d,-p[...,2],.01); return clay(p,d,43,.45,6,.7)
def f_lid(p): r=np.linalg.norm(p,axis=-1); d=np.maximum(r-.150,.129-r); return clay(p,smax(d,-p[...,2],.012),47,.2,3,.5)
def f_brow(p): d=smin(cap(p,(-.10,0,0),(0,-.012,.022),.030,.042),cap(p,(0,-.012,.022),(.10,0,0),.042,.028),.02); return clay(p,d,53,.4,4,.6)
def f_splat(p): # sauce lying on the yolk: a skin that follows its dome, with runs down the sides
    th=np.arctan2(p[...,1],p[...,0]); y=ell(p,(0,0,0),(.42,.41,.30)); r=np.hypot(p[...,0],p[...,1]); R=.215+.055*np.sin(3*th+.6)+.035*np.sin(5*th+2)+.10*np.clip(np.cos(3*(th+1.75)),0,1)**6
    return smax(smax(y-.030,-(y+.03),.01),(r-R)*.8,.035)
def f_puff(p):
    rg=np.random.default_rng(4); d=sph(p,(0,0,0),.24)
    for k in range(11): a=rg.uniform(0,6.3); z=rg.uniform(-.8,.9); r=math.sqrt(1-z*z)*.25; d=smin(d,sph(p,(r*math.cos(a),r*math.sin(a),z*.21),rg.uniform(.10,.17)),.035)
    return d+.010*noise(p,16,2)
def thin(name,blend=.14,k=.6,tint=(.95,.985,.98)):
    gl=bpy.data.materials.new(name); gl.use_nodes=True; N=gl.node_tree.nodes; L=gl.node_tree.links; N.remove(N['Principled BSDF']); tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*tint,1); go=N.new('ShaderNodeBsdfGlossy'); go.inputs['Roughness'].default_value=.03; lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=blend; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=k; mx=N.new('ShaderNodeMixShader'); L.new(lw.outputs['Fresnel'],mu.inputs[0]); L.new(mu.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(go.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],N['Material Output'].inputs[0]); return gl
def eye(R):
    import bag; return bag.eye_mat2(R,((.16,.065,.006),(.78,.36,.025),(.12,.045,.008)))
def liquid(name,rgb,rough=.12,sss=.4,rad=(.12,.04,.02)):
    m=simple(name,rgb,rough); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=rad; b.inputs['Coat Weight'].default_value=.8; b.inputs['Coat Roughness'].default_value=.05; return m
class Pip(Base):
    N=186
    def build(s):
        col=s.col; R=s.R={}; D=s.D={}
        M=s.M=dict(skin=clay_mat('clay_pepper',(.74,.105,.004),.34,.16,.7,.10,2.0,.55),stem=clay_mat('clay_stem',(.075,.19,.030),.5,.06,1.0,.14,2.6),shoe=clay_mat('clay_shoe',(.035,.03,.035),.35,.02,.7,.08,2.6,.5),limb=clay_mat('clay_limb',(.62,.075,.004),.42,.1,.8,.10,2.6),lip=clay_mat('clay_lip',(.30,.014,.005),.32,.12,.5,.08,3),teeth=clay_mat('clay_teeth2',(.86,.80,.66),.3,.12,.35,.04,3),mouth=simple('mouth2',(.045,.004,.006),.5),tongue=clay_mat('clay_tongue',(.72,.17,.17),.3,.2,.4,.06,3),brow=clay_mat('clay_browg',(.055,.14,.022),.55,.04,.9,.12,3),
            table=paint('paint_table',(.66,.55,.40),rough=.22,bump=.25,var=.05),wall=paint('paint_teal',(.010,.17,.20),rough=.45,bump=.4,var=.10),pink=paint('paint_pink',(.62,.070,.10),rough=.35,bump=.5,var=.1),plate=paint('paint_plate',(.030,.085,.30),rough=.16,bump=.25,var=.06),plateglass=liquid('rimglass',(.62,.80,.80),.05,0),white=liquid('eggwhite',(.88,.86,.80),.22,.35),yolk=liquid('yolk',(.95,.40,.015),.10,.35),sauce=liquid('sauce',(.55,.075,.004),.08,.25),milk=liquid('milk',(.90,.89,.85),.18,.4),steel=simple('steel',(.70,.69,.67),.22,1),ink=paint('paint_ink',(.012,.010,.012),rough=.5,bump=.2),cream=paint('paint_label',(.90,.80,.58),rough=.55,bump=.35,var=.04),red=paint('paint_labelred',(.70,.045,.015),rough=.5,bump=.35,var=.06),blk=paint('paint_cap',(.018,.016,.018),rough=.32,bump=.4),cot=clay_mat('cotton2',(.86,.86,.88),.95,.5,.5,.03,3,.1),bacon=clay_mat('clay_bacon',(.42,.060,.030),.35,.1,1,.2,3))
        r=R['root']=empty('PIP'); b=R['body']=empty('PBODY',r,(0,0,.0))
        v,f=mesh('pbody',f_body,(-.68,-.68,-.05),(.68,.68,1.22),.0115); obj('pbody',v,f,M['skin'],b); s.bvh=BVHTree.FromPolygons([Vector(map(float,x)) for x in v],[tuple(map(int,x)) for x in f])
        c=R['cap']=empty('PCAP',b,(0,0,1.075)); part('cap',f_cap,(-.42,-.42,-.14),(.42,.42,.46),M['stem'],c,step=.0095)
        em=eye(.125)
        for q,n in((1,'L'),(-1,'R')):
            c=s.on(q*.165,.800); e=empty('peye'+n,b,(c[0],c[1]+.055,c[2])); R['eyec'+n]=e; e.rotation_euler=(0,0,q*.16); bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=.125); o=bpy.context.object; [k.objects.unlink(o) for k in o.users_collection]; char.COL.objects.link(o); o.data.shade_smooth(); o.data.materials.append(em); o.parent=e; R['eye'+n]=o
            for k in 'UD': R['lid'+k+n]=part('plid',f_lid,(-.17,-.17,-.03),(.17,.17,.17),M['skin'],e,step=.0075)
            R['brow'+n]=part('pbrow',f_brow,(-.15,-.08,-.06),(.15,.06,.09),M['brow'],b,step=.0065)
            for k in('ua','fa','th','sn'): R[k+n]=obj(k+n,V([[0,0,0],[.1,0,0],[0,0,.1]]),[(0,1,2)],M['limb'],r)
            R['ha'+n]=part('phand'+n,f_hand,(-.14,-.13,-.18),(.16,.10,.08),M['skin'],r,step=.0065,mirror=q>0); R['sh'+n]=part('pshoe',f_shoe,(-.14,-.26,-.02),(.14,.14,.20),M['shoe'],r,step=.0075)
        T=V([[0,0,0],[.1,0,0],[0,0,.1]])
        for nm,m in(('mlip','lip'),('min','mouth'),('mteeth','teeth'),('mton','tongue')): R[nm]=obj(nm,T,[(0,1,2)],M[m],b)
        # ---- table and wall
        bpy.ops.mesh.primitive_plane_add(size=1); t=bpy.context.object; [k.objects.unlink(t) for k in t.users_collection]; col.objects.link(t); t.scale=(40,27,1); t.location=(0,-4.0,0); bpy.ops.object.transform_apply(location=True,rotation=False,scale=True); t.data.materials.append(M['table'])
        bx('pwall',(0,9.6,8),(20,.1,9),M['wall'],None,2,0,.01,.2)
        for i in range(-12,13): bx('groove',(i*1.5,9.48,3.0),(.05,.05,3.2),M['wall'],None,3,0,.02,.05)
        bx('rail',(0,9.40,6.2),(20,.14,.16),M['pink'],None,3,0,.05,.05)
        sun=lathe('sun',[(0,0),(2.5,0),(2.6,.05),(2.5,.1),(0,.1)],M['pink'],None,(2.6,9.4,9.4),wob=.004); sun.rotation_euler=(math.pi/2,0,0)
        # ---- plate, egg, bacon, fork
        pl=D['plate']=empty('PLATE',None,(-2.0,1.9,0)); lathe('plate',[(0,.06),(.9,.06),(1.0,0),(1.15,0),(1.2,.06),(2.0,.30),(2.08,.36),(2.0,.38),(1.15,.14),(0,.13)],M['plate'],pl,seg=96); a=np.linspace(0,2*np.pi,97)[:-1]; v,f=tube(np.stack([1.84*np.cos(a),1.84*np.sin(a),0*a+.332],1),.030,10,True); obj('platerim',v,f,M['cream'],pl)
        e=D['egg']=empty('EGG',pl,(.10,-.35,.13)); 
        def fe(p):
            th=np.arctan2(p[...,1],p[...,0]); rr=np.hypot(p[...,0],p[...,1]); Rr=1.02+.13*np.sin(3*th+1)+.08*np.sin(5*th); h=.085*np.clip(1-(rr/Rr)**6,0,1); d=np.maximum(np.abs(p[...,2]-.05)-.05,rr-Rr); d=smax(d,rr-Rr,.10); return smin(d,ell(p,(.1,.0,.05),(.62,.60,.13)),.1)+.008*noise(p,5,2)
        part('eggw',fe,(-1.4,-1.4,-.05),(1.4,1.4,.32),M['white'],e,step=.02); y=D['yolk']=part('eggy',lambda p:smax(ell(p,(0,0,0),(.42,.41,.30)),-p[...,2]-.05,.03)+.004*noise(p,6,1),(-.5,-.5,-.1),(.5,.5,.36),M['yolk'],e,(.10,0,.12),.014)
        for k in range(2):
            u=np.linspace(-1,1,60); C=np.stack([-1.05+.42*k+.06*np.sin(u*3),u*1.05+.5,.32+.07*np.sin(u*13+k)],1); v,f=ribbon(C,(1,0,.1),.34,.05); obj('bacon%d'%k,v,f,M['bacon'],pl); v,f=ribbon(C+V([.03,0,.012]),(1,0,.1),.09,.055); obj('fat%d'%k,v,f,M['cream'],pl)
        fk=D['fork']=empty('FORK',None,(-4.35,1.7,.0)); z=np.linspace(0,1,40); C=np.stack([0*z,-3+4.0*z,.10+.10*np.sin(z*math.pi*1.4)],1); v,f=ribbon(C,(1,0,0),.26,.07); obj('forkh',v,f,M['steel'],fk); bx('forkp',(0,1.25,.06),(.42,.30,.04),M['steel'],fk,2,0,.03)
        for k in range(4): z=np.linspace(0,1,20); C=np.stack([0*z-.36+.24*k,1.45+1.25*z,.08+.16*z*z],1); v,f=ribbon(C,(1,0,0),.12,.05); obj('tine%d'%k,v,f,M['steel'],fk)
        # ---- bottle
        bt=D['bottle']=empty('BOTTLE',None,(1.55,.75,0)); lathe('bglass',[(0,0),(.78,0),(.86,.06),(.88,.16),(.88,2.9),(.84,3.15),(.62,3.5),(.36,3.8),(.30,4.1),(.30,4.35),(0,4.35)],M['sauce'],bt,seg=96,wob=.002); lathe('bneck',[(.30,4.28),(.38,4.30),(.38,4.40),(.33,4.42),(.33,4.95),(.27,5.02),(.12,5.05),(.09,5.30),(0,5.30)],M['blk'],bt,seg=48)
        lathe('blabel',[(.885,.42),(.897,.43),(.897,2.62),(.885,2.63)],M['cream'],bt,seg=96); lathe('bband',[(.899,.42),(.902,.43),(.902,.86),(.899,.87)],M['red'],bt,seg=96); lathe('bband2',[(.899,2.40),(.902,2.41),(.902,2.62),(.899,2.63)],M['red'],bt,seg=96)
        s.wrap('SMALL',.62,1.93,M['ink'],bt,1.0); s.wrap('MENACE',.62,1.36,M['red'],bt,.96); s.wrap('HABANERO HOT SAUCE',.17,.645,M['cream'],bt,1.12,'BarlowCondensed-Bold.ttf',.904); s.wrap('SMALL PEPPER. LONG MEMORY.',.115,2.515,M['cream'],bt,1.12,'BarlowCondensed-Bold.ttf',.904)
        # ---- milk
        gl=thin('glass')
        mk=D['milk']=empty('MILK',None,(9,0,0)); gs=lathe('mglass',[(0,.0),(.64,.0),(.68,.05),(.78,2.70)],gl,mk,seg=80); import bmesh; bm=bmesh.new(); bm.from_mesh(gs.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[-1]],context='FACES_ONLY'); bm.to_mesh(gs.data); bm.free(); a=np.linspace(0,2*np.pi,81)[:-1]; v,f=tube(np.stack([.78*np.cos(a),.78*np.sin(a),0*a+2.70],1),.022,10,True); obj('mrim',v,f,M['plateglass'],mk); lathe('mmilk',[(0,.05),(.60,.05),(.665,.12),(.738,2.20),(.725,2.235),(0,2.225)],M['milk'],mk,seg=80)
        D['drop']=lathe('drop',[(0,-.16),(.10,-.12),(.145,-.02),(.125,.08),(.06,.20),(0,.32)],M['sauce'],None,(9,0,0),seg=32); D['splat']=part('splat',f_splat,(-.55,-.55,-.12),(.55,.55,.42),M['sauce'],D['yolk'],step=.0105)
        D['sweat']=lathe('sweat',[(0,-.045),(.030,-.036),(.042,-.008),(.034,.022),(.014,.062),(0,.085)],liquid('sweatm',(.42,.72,.90),.06,.15),R['body'],(9,0,0),seg=24)
        fc=f_puff
        R['puff']=[part('puffp',fc,(-.62,)*3,(.62,)*3,M['cot'],None,step=.022) for _ in range(9)]
        s.key=area('key',(-6.5,-6.5,9.5),(0,.6,1.2),1750,1.0,(1,.90,.74),col); s.fill=area('fill',(7,-7,4),(0,.5,1.2),260,5,(.70,.86,1),col); s.rim=area('rim',(5,6.0,7),(0,.5,1.2),900,1.6,(1,.62,.40),col); s.face=area('face',(.6,-6.5,2.2),(0,0,.8),75,1.4,(1,.93,.85),col); area('wallw',(-3,5.0,9),(0,9.6,5),900,3,(1,.85,.68),col)
        w=bpy.data.worlds.new('w'); s.sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.30,.42,.46,1); w.node_tree.nodes['Background'].inputs[1].default_value=.32
    def wrap(s,t,size,z,mat,par,tr,f='Anton-Regular.ttf',r=.8995):
        o=text('w_'+t,t,size,mat,par,(0,0,z),ext=.004,f=f,track=tr); me=o.data; import bmesh; bm=bmesh.new(); bm.from_mesh(me)
        for _ in range(2): bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if abs(e.verts[0].co.x-e.verts[1].co.x)>.05],cuts=1)
        for v in bm.verts: a=v.co.x/r; R=r+v.co.z; v.co=Vector((R*math.sin(a),-R*math.cos(a),v.co.y))
        bm.to_mesh(me); bm.free(); o.rotation_euler=(0,0,0); return o
    def on(s,x,z,lift=0):
        h=s.bvh.ray_cast(Vector((float(x),-2,float(z))),Vector((0,1,0))); return V([x,(h[0].y if h[0] else 0)-lift,z])
    def limb(s,o,a,b,c,r0,r1): # one bent noodle
        C=bez([a,(V(b)*2-(V(a)+V(c))/2),c],18); r=np.linspace(r0,r1,18)*(1+.05*np.sin(np.arange(18)*1.7)); remesh(o,*tube(C,r,14))
    def pose(s,st):
        g=st.get; R=s.R; q=g('squash',0); R['root'].location=g('loc',(0,0,0)); R['root'].rotation_euler=(0,0,g('yaw',0)); sc=g('scale',1); R['root'].scale=(sc,)*3
        hz=.30+g('hip',0); B=R['body']; B.location=(g('sway',0),0,hz); B.rotation_euler=(g('lean',0),g('roll',0),g('turn',0)); B.scale=(1-q*.55,1-q*.55,1+q); R['cap'].rotation_euler=(g('capx',0),g('capy',0),0)
        lk=g('look',(0,0))
        for k,n in((1,'L'),(-1,'R')):
            R['eye'+n].rotation_euler=(lk[1],0,lk[0]-k*.10); bl=g('lid'+n,g('lid',.3)); R['lidU'+n].rotation_euler=(-1.25+1.95*bl+.35*lk[1],k*g('lidtilt',.10),0); R['lidD'+n].rotation_euler=(math.pi+.72-.8*g('squint',.1),0,0)
            bw=g('brow'+n,g('brow',0)); p=s.on(k*.17,.985,.035); R['brow'+n].location=(p[0],p[1]-.03,p[2]+.05*bw); R['brow'+n].rotation_euler=(0,-k*g('anger',0),k*.20)
            bpy.context.view_layer.update(); W=B.matrix_basis; ar=V(W@Vector((k*.40,-.05,.62))); h,eu=g('hand'+n,((k*.66,-.10,.62),(0,k*-.3,0))); h=V(h,float); wr=h+V(Euler(eu).to_matrix()@Vector((0,0,.02))); el,w2=ik(ar,wr,.27,.25,g('elbow'+n,(k*1.0,.45,-.35))); s.limb(R['ua'+n],ar,V(el),wr,.068,.052); R['fa'+n].scale=(0,0,0); R['ha'+n].location=h; R['ha'+n].rotation_euler=eu
            ft,fe=g('foot'+n,((k*.17,-.02,0),(0,0,k*.25))); hj=V(W@Vector((k*.13,0,.13))); an=V(ft)+V(Euler(fe).to_matrix()@Vector((0,.02,.12))); kn,_=ik(hj,an,.16,.16,(k*.3,-1,0)); s.limb(R['th'+n],hj,V(kn),an,.085,.062); R['sn'+n].scale=(0,0,0); R['sh'+n].location=ft; R['sh'+n].rotation_euler=fe
        s.mouth(g('open',0),g('wide',0),g('smile',.3),g('mx',0))
    def mouth(s,o,w,sm,mx):
        """replacement mouth: a rolled clay lip laid on the body, with teeth and tongue inside"""
        W=.215*(1+.22*w); zc=.555; n=56; a=np.linspace(0,2*np.pi,n,endpoint=False); x=W*np.sign(np.cos(a))*np.abs(np.cos(a))**.85; up=.018+.050*o; dn=.018+.165*o*(1-.25*max(0,w)); z=np.where(np.sin(a)>0,up,dn)*np.sign(np.sin(a))*np.abs(np.sin(a))**.80; bow=lambda x:sm*.085*((x/W)**2)-.02*sm
        R=s.R; C=V([s.on(i+mx,zc+j+bow(i),.004) for i,j in zip(x,z)]); remesh(R['mlip'],*tube(C,.021+.006*np.abs(np.sin(a)),10,True))
        rr=[.98,.7,.4,.1]; P=[];F=[]
        for k,q in enumerate(rr):
            for i,j in zip(x,z): P.append(s.on(i*q+mx,zc+j*q+bow(i*q),(.010,.013,.013,.013)[k]))
        for k in range(3):
            for i in range(n): F.append((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i))
        F.append(tuple(3*n+i for i in range(n))); remesh(R['min'],P,F)
        U,G=blob_unit(12,8); vv=[];ff=[];k=0
        if o>.10:
            for u in(-.62,-.22,.20,.60):
                p=s.on(u*W*.82+mx,zc+up*.72+bow(u*W*.82)-.012,.018); h=min(.034,.010+.05*o); vv.append(np.stack([U[:,1]*W*.185,U[:,2]*.014,U[:,0]*h],1)+p); ff+=[tuple(i+k for i in q) for q in G]; k+=len(U)
            remesh(R['mteeth'],np.concatenate(vv),ff); p=s.on(mx,zc-dn*.62+bow(0),.014); remesh(R['mton'],np.stack([U[:,1]*W*.55,U[:,2]*.016,U[:,0]*dn*.36],1)+p,[tuple(q) for q in G]); R['mteeth'].hide_render=R['mton'].hide_render=False
        else: R['mteeth'].hide_render=R['mton'].hide_render=True
    def set(s,i): import pip_act; pip_act.act(s,i)
if __name__=='__main__': Pip().main(sys.argv)

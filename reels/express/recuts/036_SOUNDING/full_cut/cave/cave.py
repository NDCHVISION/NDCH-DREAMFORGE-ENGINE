# 036 SOUNDING: a real 3D cavern (Blender/Cycles, CPU). Lit only from where she is; the ring mask is applied
# afterwards from the position pass, so the wavefront runs along floor, columns and vault in true 3D.
import bpy,sys,numpy as np,math,time
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
F0,F1,STEP,W,H,SPP=int(a[0]),int(a[1]),int(a[2]),int(a[3]),int(a[4]),int(a[5]);CAM=a[6] if len(a)>6 else ''
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
rng=np.random.default_rng(7)
def vnoise(p,seed):   # smooth value noise on (n,3)
    i=np.floor(p).astype(np.int64);f=p-i;f=f*f*(3-2*f);o=0
    for c in range(8):
        d=np.array([c&1,c>>1&1,c>>2&1]);q=i+d;h=(q[:,0]*374761393+q[:,1]*668265263+q[:,2]*2147483647+seed*974711)&0xffffffff
        h=((h^(h>>13))*1274126177)&0xffffffff;h=((h^(h>>16))&0xffff)/65535.
        o=o+h*np.prod(np.where(d==1,f,1-f),axis=1)
    return o*2-1
def fbm(p,oct,seed):
    s=0;A=1
    for k in range(oct):s=s+A*vnoise(p*2.03**k+k*17.3,seed+k);A*=.5
    return s
def ridge(p,oct,seed):
    s=0;A=1
    for k in range(oct):s=s+A*(1-2*np.abs(vnoise(p*2.1**k+k*9.1,seed+k)));A*=.52
    return s
def mesh(name,V,nu,nv,wrap,mat,smooth=True):
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv if wrap else nv-1),indexing='ij');j2=(j+1)%nv
    Q=np.stack([i*nv+j,(i+1)*nv+j,(i+1)*nv+j2,i*nv+j2],-1).reshape(-1,4)
    m=bpy.data.meshes.new(name);m.vertices.add(len(V));m.vertices.foreach_set('co',V.astype(np.float32).ravel())
    m.loops.add(Q.size);m.loops.foreach_set('vertex_index',Q.ravel().astype(np.int32));m.polygons.add(len(Q));m.polygons.foreach_set('loop_start',np.arange(0,Q.size,4,dtype=np.int32))
    m.update(calc_edges=True);m.polygons.foreach_set('use_smooth',np.ones(len(Q),bool));o=bpy.data.objects.new(name,m);S.collection.objects.link(o);m.materials.append(mat);return o
def rock(name,rough,bump,base):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;b=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED')
    g=n.nodes.new('ShaderNodeNewGeometry');t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.6;t.inputs['Detail'].default_value=11;t.inputs['Roughness'].default_value=.66
    r=n.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.32;r.color_ramp.elements[1].position=.72;r.color_ramp.elements[0].color=(*[c*.35 for c in base],1);r.color_ramp.elements[1].color=(*base,1)
    bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.12
    l=n.links.new;l(g.outputs['Position'],t.inputs['Vector']);l(t.outputs[0],r.inputs[0]);l(r.outputs[0],b.inputs['Base Color']);l(t.outputs[0],bp.inputs['Height']);l(bp.outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=rough;return m
wall=rock('wall',.42,.75,(.50,.47,.43));flr=rock('floor',.33,.4,(.17,.165,.16))
# vault: cross-section radius by angle, over depth
nu,nv=1500,1100;y=np.linspace(-3,86,nu);t=np.linspace(0,2*np.pi,nv,endpoint=False);Y,T=np.meshgrid(y,t,indexing='ij')
sw=8.2+2.6*np.sin(Y*.13+.8)+1.6*np.sin(Y*.31);sh=13+3.5*np.sin(Y*.10+2.);cx=1.6*np.sin(Y*.09)
c,s=np.cos(T),np.sin(T);end=np.sqrt(np.clip(1-np.clip((Y-66)/20,0,1)**2,0.0004,1))
P=np.stack([c*4,Y*.45,s*4],-1).reshape(-1,3);n1=fbm(P*.55,4,3).reshape(T.shape);n2=ridge(np.stack([c*sw*.42,Y*.42,s*sh*.30],-1).reshape(-1,3),7,40).reshape(T.shape)
rr=1+.16*n1+.085*n2;V=np.stack([cx+c*sw*rr*end,Y,1.5+s*sh*rr*end],-1).reshape(-1,3)
mesh('vault',V,nu,nv,True,wall)
# floor: wet, nearly flat along her line, rising into rubble at the sides
nx,ny=900,1500;x=np.linspace(-14,14,nx);yy=np.linspace(-3,86,ny);YY,XX=np.meshgrid(yy,x,indexing='ij');Pf=np.stack([XX,YY,XX*0],-1).reshape(-1,3)
side=np.clip((np.abs(XX-1.6*np.sin(YY*.09))-2.2)/6,0,1)**1.4;z=.05*fbm(Pf*.5,3,80).reshape(XX.shape)+side*(1.1+1.1*fbm(Pf*.42,6,90).reshape(XX.shape))+side*.35*ridge(Pf*.8,5,70).reshape(XX.shape)
st=np.clip(fbm(Pf*.33,3,55).reshape(XX.shape)*2.2+.35,0,1);z=z+st*(.055*ridge(Pf*1.9,5,60).reshape(XX.shape)+.05*np.maximum(0,fbm(Pf*3.1,3,65).reshape(XX.shape)));z=np.where(z<.0,.1*z,z);mesh('floor',np.stack([XX,YY,z],-1).reshape(-1,3),ny,nx,False,flr)
# columns, stalagmites, stalactites
def spike(x0,y0,z0,z1,r0,r1,seed,both=False):
    n,m=220,120;u=np.linspace(0,1,n);a=np.linspace(0,2*np.pi,m,endpoint=False);U,A=np.meshgrid(u,a,indexing='ij')
    R=(r1+(r0-r1)*(np.abs(2*U-1)**2.2 if both else np.sqrt(np.clip(1-U**2.6,0,1))*(1-.72*U)));q=np.stack([np.cos(A)*1.4,U*abs(z1-z0)*.55,np.sin(A)*1.4],-1).reshape(-1,3)
    R=R*(1+.34*fbm(q*1.3,4,seed).reshape(A.shape)+.20*ridge(np.stack([np.cos(A)*3,U*abs(z1-z0)*.8,np.sin(A)*3],-1).reshape(-1,3),5,seed+9).reshape(A.shape)+.07*np.cos(A*9+seed))
    mesh('sp',np.stack([x0+R*np.cos(A)+.25*np.sin(U*3+seed),y0+R*np.sin(A),z0+(z1-z0)*U],-1).reshape(-1,3),n,m,True,wall)
for k,(X,Yc,r0,r1) in enumerate([(-4.6,15,1.5,.55),(5.4,21,1.9,.7),(-6.2,31,2.2,.9),(4.2,40,1.6,.6),(-2.8,52,1.7,.65)]):spike(X,Yc,-.4,15.5,r0,r1,100+k*7,True)
for k in range(30):
    X=rng.choice([-1,1])*rng.uniform(3.6,7.4);spike(X,rng.uniform(9,60),-.3,rng.uniform(.5,2.6),rng.uniform(.4,.95),.10,300+k*5)
for k in range(46):
    X=rng.uniform(-6.5,6.5);L=rng.uniform(2,6.5);spike(X,rng.uniform(8,62),15.5,15.5-L-2,rng.uniform(.35,.9),.03,700+k*5)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;cam.sensor_fit='VERTICAL';cam.angle=math.radians(66);co.rotation_euler=(math.radians(93.5),0,0)
L=bpy.data.lights.new('s','POINT');L.energy=5200;L.shadow_soft_size=.18;L.color=(1,.78,.42);lo=bpy.data.objects.new('s',L);S.collection.objects.link(lo)
L.use_nodes=True;nt=L.node_tree;e=next(x for x in nt.nodes if x.type=='EMISSION');fo=nt.nodes.new('ShaderNodeLightFalloff');fo.inputs['Strength'].default_value=1.0;nt.links.new(fo.outputs['Linear'],e.inputs['Strength'])  # reach the far wall
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(0,0,0,1)
S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.samples=SPP;C.use_adaptive_sampling=False;C.max_bounces=2;C.diffuse_bounces=1;C.glossy_bounces=1;C.use_denoising=False
S.render.resolution_x,S.render.resolution_y=W,H;S.render.use_persistent_data=True;S.view_settings.view_transform='Raw'
vl=S.view_layers[0];vl.use_pass_position=True
S.render.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(S.render.image_settings,'media_type') else S.render.image_settings.media_type
S.render.image_settings.file_format='OPEN_EXR_MULTILAYER';S.render.image_settings.color_depth='16';S.render.image_settings.exr_codec='ZIP'
for f in range(F0,F1,STEP):
    q=f/30;cy=.95*q;co.location=(.10*math.sin(q*.7),cy,1.35+.10*q)
    if CAM=='low':co.location=(1.25-.28*q,cy+3.35,.42);co.rotation_euler=(math.radians(100),0,math.radians(9-2*q))
    if CAM=='crane':k=min(1,q/2.0);k=k*k*(3-2*k);co.location=(-.9*k,cy-.6-1.4*k,1.7+4.3*k);co.rotation_euler=(math.radians(92-13*k),0,math.radians(-3.5*k))
    pass;lo.location=(.35,cy+7.3,1.75);t0=time.time()
    S.render.filepath=f'/home/claude/work/s36/cave/{CAM+chr(47) if CAM else str()}f{f:04d}.exr';bpy.ops.render.render(write_still=True);print('FR',f,round(time.time()-t0,1),flush=True)

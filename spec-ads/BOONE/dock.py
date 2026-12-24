import bpy, numpy as np, math, os
from mathutils import Vector, Matrix, Euler
import char
from sdf import *
from char import clay_mat, simple, part, obj, empty
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
FONT=None
def font(f='Anton-Regular.ttf'): return bpy.data.fonts.get(f) or bpy.data.fonts.load(HERE+'fonts/'+f)
def text(name,s,size,mat,parent=None,loc=(0,0,0),rot=(math.pi/2,0,0),ext=.004,f='Anton-Regular.ttf',wrap=None,align='CENTER',track=1.0,rough=0):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=s; cu.size=size; cu.font=font(f); cu.align_x=align; cu.align_y='CENTER'; cu.extrude=ext; cu.bevel_depth=min(ext*.5,.0018); cu.space_character=track
    t=bpy.data.objects.new(name,cu); char.COL.objects.link(t); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); char.COL.objects.unlink(t); bpy.data.objects.remove(t)
    if wrap or rough:
        import bmesh; bm=bmesh.new(); bm.from_mesh(me); 
        if wrap:
            for _ in range(2): bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.02],cuts=1)
        for v in bm.verts:
            if rough: n=noise(np.array([[*v.co]]),14,1)[0]; v.co.x+=rough*n; v.co.y+=rough*noise(np.array([[*v.co]]),14,2)[0]
            if wrap: r=wrap+v.co.z; a=-v.co.y/wrap; v.co=Vector((r*math.sin(a),-r*math.cos(a),v.co.x)) # letters run up the can
        bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); char.COL.objects.link(o); me.materials.clear(); me.materials.append(mat); o.location=loc; o.rotation_euler=(0,0,0) if wrap else rot
    if parent: o.parent=parent
    return o
def stencil(name,s,size,mat,parent,xz,target,track,f='Anton-Regular.ttf'):
    """paint that follows the wood: flat letters dropped onto the crate front"""
    import bmesh; from mathutils.bvhtree import BVHTree
    o=text(name,s,size,mat,parent,ext=0,f=f,track=track,rot=(0,0,0)); me=o.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces[:])
    for _ in range(4):
        E=[e for e in bm.edges if e.calc_length()>.022]
        if E: bmesh.ops.subdivide_edges(bm,edges=E,cuts=1); bmesh.ops.triangulate(bm,faces=[q for q in bm.faces if len(q.verts)>3])
    tb=bmesh.new(); tb.from_mesh(target.data); bv=BVHTree.FromBMesh(tb)
    for v in bm.verts:
        x,z=v.co.x+xz[0],v.co.y+xz[1]; h=bv.ray_cast(Vector((x,-2,z)),Vector((0,1,0)))[0]; v.co=Vector((x,(h.y if h else -.45)-.0035,z))
    bm.to_mesh(me); bm.free(); tb.free(); return o
def lathe(name,prof,mat,parent=None,loc=(0,0,0),seg=72,wob=.0,smooth=True):
    v=[];f=[]; n=len(prof)
    for r,z in prof:
        for j in range(seg): a=2*math.pi*j/seg; q=r*(1+wob*math.sin(a*3+z*9)+wob*.6*math.sin(a*7-z*5)); v.append((q*math.cos(a),q*math.sin(a),z))
    for i in range(n-1):
        for j in range(seg): f.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    f.append(tuple(range(seg))[::-1]); f.append(tuple((n-1)*seg+j for j in range(seg))); return obj(name,V(v),f,mat,parent,loc,smooth)
def bx(name,c,s,mat,parent=None,seed=1,amt=.5,r=.02,step=.02,loc=None):
    s=V(s,float); L=loc if loc is not None else c
    if amt==0: # machined parts: a plain bevelled block
        import bmesh; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); 
        for v in bm.verts: v.co=Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(r,s.min()*.45),segments=2,affect='EDGES'); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); char.COL.objects.link(o); me.materials.append(mat); o.location=L
        if parent: o.parent=parent
        return o
    step=min(step,s.min()*.8); return part(name+'%d'%seed,lambda p:clay(p,box(p,(0,0,0),s,r),seed,amt,int(10*amt)),tuple(-s-.05),tuple(s+.05),mat,parent,L,step)
def paint(name,rgb,**k): return clay_mat(name,rgb,**{**dict(rough=.6,sss=0,bump=.6,var=.14,fp=1.1),**k})
def hazard_mat():
    m=paint('paint_hazard',(.62,.36,.02)); nt=m.node_tree;N=nt.nodes;L=nt.links;b=N['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket
    tc=N.new('ShaderNodeTexCoord'); w=N.new('ShaderNodeTexWave'); w.bands_direction='DIAGONAL'; w.inputs['Scale'].default_value=1.05; w.inputs['Distortion'].default_value=.35; w.inputs['Detail'].default_value=1; L.new(tc.outputs['Object'],w.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.47; r.color_ramp.elements[1].position=.52; L.new(w.outputs[0],r.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(.012,.011,.010,1); L.new(r.outputs[0],mx.inputs[0]); L.new(src,mx.inputs[7]); L.new(mx.outputs[2],b.inputs['Base Color']); return m
def brick_mat():
    m=paint('paint_brick',(.060,.115,.115),rough=.62); nt=m.node_tree;N=nt.nodes;L=nt.links;b=N['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket; nsrc=b.inputs['Normal'].links[0].from_socket
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); L.new(tc.outputs['Object'],mp.inputs['Vector']); br=N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=2.6; br.inputs['Mortar Size'].default_value=.018; br.inputs['Mortar Smooth'].default_value=.6; br.inputs['Color1'].default_value=(1,1,1,1); br.inputs['Color2'].default_value=(.78,.78,.78,1); br.inputs['Mortar'].default_value=(.22,.22,.22,1); L.new(mp.outputs[0],br.inputs['Vector'])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L.new(src,mx.inputs[6]); L.new(br.outputs['Color'],mx.inputs[7]); L.new(mx.outputs[2],b.inputs['Base Color']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.05; bp.invert=True; L.new(br.outputs['Fac'],bp.inputs['Height']); L.new(nsrc,bp.inputs['Normal']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def mark(parent,mat,loc,s): # the gantry: two legs, a beam, a hook
    e=empty('mark',parent,loc)
    for c,d in(((-.42,0,-.05),(.07,.004,.42)),((.42,0,-.05),(.07,.004,.42)),((0,0,.40),(.62,.004,.085)),((.0,0,.17),(.022,.004,.16)),((.0,0,-.02),(.10,.004,.07))): bx('mk',(V(c)*s).tolist(),V(d)*V([s,1,s]),mat,e,2,.0,.003,.008)
    return e
def can(name,M,drops=False):
    e=empty(name); h=.70; r=.112
    lathe(name+'_body',[(.0,0),(.080,0),(.092,.012),(r-.004,.035),(r,.05),(r,.3),(r,.45),(r,h-.075),(r-.004,h-.055),(.088,h-.012),(.090,h-.004),(.086,h),(.080,h-.012),(.0,h-.014)],M['canblk'],e,wob=.006)
    lathe(name+'_ring',[(r+.0015,.055),(r+.004,.062),(r+.004,.085),(r+.0015,.092)],M['cream'],e,wob=.006); lathe(name+'_lid',[(.079,h-.016),(.079,h-.010),(.0,h-.009)],M['metal'],e)
    t=bx(name+'_tab',(0,-.02,h-.004),(.020,.034,.004),M['metal'],e,3,0,.004,.004)
    text(name+'_logo','GANTRY',.150,M['cream'],e,(0,0,.465),ext=.0022,wrap=r+.0005,track=1.04)
    if drops:
        rg=np.random.default_rng(4); vv=[];ff=[];n=0
        import itertools
        ico=bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o=bpy.context.object; bv=V([v.co[:] for v in o.data.vertices]); bf=[tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o)
        for i in range(210): a=rg.uniform(-2.2,2.2)-0; z=rg.uniform(.06,h-.08); s=rg.uniform(.0022,.0062)*(1.5 if rg.random()<.12 else 1); c=V([math.sin(a)*r,-math.cos(a)*r,z]); vv.append(bv*V([s,s,s*rg.uniform(1,1.5)])+c); ff+=[tuple(k+n for k in q) for q in bf]; n+=len(bv)
        g=bpy.data.materials.new('dew'); g.use_nodes=True; b=g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.10,.115,.13,1); b.inputs['Roughness'].default_value=.06; b.inputs['Specular IOR Level'].default_value=1.; b.inputs['Coat Weight'].default_value=1; obj(name+'_dew',np.concatenate(vv),ff,g,e)
    return e
def crate(name,M,parent,loc,s=(.62,.45,.27),seed=1,logo=True):
    e=empty(name,parent,loc); s=V(s)
    def fc(p):
        d=box(p,(0,0,0),s,.02)
        for z in(-.34,.34): d=smax(d,-(np.maximum(np.abs(p[...,2]-z*s[2])-.007,s[1]-.03-np.abs(p[...,1]))),.008)
        for q in(-1,1):
            d=np.minimum(d,box(p,(q*(s[0]-.06),-s[1]-.008,0),(.055,.022,s[2]+.004),.012)); d=np.minimum(d,box(p,(q*(s[0]-.06),s[1]+.008,0),(.055,.022,s[2]+.004),.012))
        return clay(p,d,seed,.55,22)
    box_=part('crate%s_%d'%(''.join('%d'%int(x*100) for x in s),seed),fc,tuple(-s-.08),tuple(s+.08),M['wood'],e,step=.016)
    if logo:  # brand on one flat sanded board, so no groove ever cuts a letter
        y=-s[1]-.036; bx(name+'_board',(0,-s[1]-.012,s[2]*.13),(s[0]*.80,.020,s[2]*.50),M['wood2'],e,seed,0,.010,.01)
        text(name+'_t','GANTRY',s[2]*1.22,M['stencil'],e,(0,y+.0025,s[2]*.13),ext=.0012,track=1.06); stencil(name+'_t2','COLD BREW  /  24 CANS',s[2]*.28,M['stencil'],e,(.0,-s[2]*.68),box_,1.15,'BarlowCondensed-Bold.ttf')
    return e
def build(col):
    char.COL=col; sc=bpy.context.scene; D={}
    M=dict(floor=paint('paint_floor',(.105,.098,.088),rough=.5,bump=1.0,var=.2,fp=.8),wall=brick_mat(),steel=paint('paint_steel',(.045,.050,.055),rough=.42),door=paint('paint_door',(.16,.17,.165),rough=.45),haz=hazard_mat(),yellow=paint('paint_yellow',(.58,.33,.02)),wood=clay_mat('clay_wood',(.47,.285,.135),.7,.02,1.0,.16,1.8),wood2=clay_mat('clay_wood2',(.56,.36,.18),.66,.02,.8,.10,1.8),stencil=paint('paint_stencil',(.012,.009,.008),rough=.85,bump=.2),canblk=clay_mat('can_black',(.010,.010,.011),.36,0,.10,.05,2.5,.5),cream=paint('paint_cream',(.78,.66,.46),rough=.5,bump=.4,var=.05),metal=simple('metal_lid',(.62,.60,.56),.28,1),drum=paint('paint_drum',(.05,.17,.17),rough=.45,var=.2),truck=paint('paint_truck',(.42,.40,.36),rough=.45),truckred=paint('paint_truckred',(.24,.028,.022),rough=.4),cabc=paint('paint_cab',(.10,.17,.23),rough=.4),glass=simple('glass_dark',(.012,.016,.022),.08),rubber=paint('rubber',(.012,.012,.013),rough=.7),asph=paint('asphalt',(.030,.032,.037),rough=.5,fp=.7),face=paint('clockface',(.74,.68,.54),rough=.5,bump=.4,var=.05))
    D['M']=M; W=1.62; H=2.95; Y=3.2
    bpy.ops.mesh.primitive_plane_add(size=1); fl=bpy.context.object; [c.objects.unlink(fl) for c in fl.users_collection]; col.objects.link(fl); fl.scale=(16,18,1); fl.location=(0,Y-9,0); bpy.context.view_layer.objects.active=fl; fl.select_set(True); bpy.ops.object.transform_apply(location=True,rotation=False,scale=True); fl.data.materials.append(M['floor'])
    bx('hazstrip',(0,Y-.42,.004),(W+.2,.20,.012),M['haz'],None,4,0,.006,.03)
    for s in(1,-1):
        bx('wall',(s*(W+2.0),Y+.12,3.5),(2.0,.12,3.5),M['wall'],None,5,.0,.01,.12); bx('jamb%d'%s,(s*(W+.07),Y-.02,H/2),(.085,.09,H/2),M['yellow'],None,6+s,.6,.02,.022); bx('bump%d'%s,(s*(W-.05),Y+.26,.75),(.13,.14,.5),M['rubber'],None,8+s,.7,.03,.022); bx('line',(s*2.0,-1.5,.002),(.045,4.6,.004),M['yellow'],None,3,.0,.003,.05)
    bx('header',(0,Y+.12,H+2.0),(W+.0,.12,2.0),M['wall'],None,5,0,.01,.12); bx('lintel',(0,Y-.03,H+.09),(W+.16,.10,.10),M['yellow'],None,12,.6,.02,.022)
    # roll-up door: slats that travel as one piece behind the header
    D['door']=empty('DOOR',None,(0,Y+.33,0)); n=15; sh=H/n
    for i in range(n): bx('slat',(0,0,sh*(i+.5)),(W+.1,.028,sh*.47),M['door'],D['door'],13,.35,.022,.02)
    bx('doorfoot',(0,-.01,.05),(W+.1,.045,.055),M['rubber'],D['door'],14,.4,.02,.022); bx('handle',(0,-.06,.45),(.16,.03,.035),M['yellow'],D['door'],15,.4,.015,.014)
    # bay sign and clock over the door
    bx('sign',(-.80,Y-.05,H+.70),(.47,.035,.27),M['yellow'],None,16,.6,.02,.018); text('signt','BAY 12',.34,M['stencil'],None,(-.80,Y-.095,H+.70),ext=.006)
    ck=empty('CLOCK',None,(.80,Y-.03,H+.72)); lathe('crim',[(0,-.03),(.36,-.03),(.375,0),(.36,.075),(.325,.085),(.315,.05),(0,.05)],M['steel'],ck,wob=.008).rotation_euler=(math.pi/2,0,0); lathe('cface',[(0,.052),(.312,.052),(.312,.056),(0,.057)],M['face'],ck).rotation_euler=(math.pi/2,0,0)
    for i in range(12): a=i*math.pi/6; o=bx('tick',(math.sin(a)*.265,-.062,math.cos(a)*.265),(.012 if i%3 else .02,.006,.030 if i%3 else .042),M['stencil'],ck,2,0,.004,.008); o.rotation_euler=(0,a,0)
    D['hh']=empty('hour',ck,(0,-.070,0)); D['mh']=empty('min',ck,(0,-.082,0)); bx('hhm',(0,0,.075),(.020,.006,.095),M['stencil'],D['hh'],3,.1,.006,.008); bx('mhm',(0,0,.115),(.013,.006,.140),M['stencil'],D['mh'],3,.1,.005,.007); lathe('hub',[(0,0),(.028,0),(.028,.02),(0,.022)],M['truckred'],ck,(0,-.085,0)).rotation_euler=(math.pi/2,0,0)
    # lamp on a chain
    D['lamp']=empty('LAMP',None,(.06,.9,4.62)); lathe('chain',[(.012,0),(.012,-1.0)],M['steel'],D['lamp'],seg=8); lathe('shade',[(.05,-.95),(.07,-1.0),(.10,-1.06),(.30,-1.20),(.335,-1.26),(.325,-1.265),(.28,-1.20),(.0,-1.07)],M['drum'],D['lamp'],wob=.01); b=lathe('bulb',[(0,-1.36),(.06,-1.345),(.095,-1.28),(.085,-1.21),(.05,-1.12)],simple('bulb',(1,.55,.2),.4,0,26,(1,.50,.16)),D['lamp']); D['bulbm']=b.data.materials[0].node_tree.nodes['Principled BSDF']
    l=bpy.data.lights.new('sodium','SPOT'); l.energy=520; l.color=(1,.56,.22); l.spot_size=2.3; l.spot_blend=.9; l.shadow_soft_size=.12; o=bpy.data.objects.new('sodium',l); col.objects.link(o); o.parent=D['lamp']; o.location=(0,0,-1.42); D['sodium']=l
    # drum + cans + stacked crates
    D['drum']=empty('DRUM',None,(.72,-.95,0)); p=[(0,0),(.40,0),(.415,.03),(.40,.05)]; 
    for z in(.36,.70): p+=[(.40,z-.05),(.425,z),(.40,z+.05)]
    p+=[(.40,1.02),(.418,1.04),(.418,1.075),(.395,1.08),(.390,1.055),(0,1.055)]; lathe('drum',p,M['drum'],D['drum'],wob=.012)
    D['stack']=empty('STACK',None,(-1.55,1.75,0)); crate('st0',M,D['stack'],(0,0,.40),seed=21); crate('st1',M,D['stack'],(.06,.02,.97),seed=22); crate('st2',M,D['stack'],(-.05,.0,1.54),seed=23); bx('pallet',(0,0,.065),(.70,.5,.06),M['wood'],D['stack'],24,.6,.02,.022)
    D['stackR']=empty('STACKR',None,(1.75,1.95,0)); crate('st3',M,D['stackR'],(0,0,.40),seed=22); crate('st4',M,D['stackR'],(-.05,.02,.97),seed=21); bx('pallet2',(0,0,.065),(.70,.5,.06),M['wood'],D['stackR'],24,.6,.02,.022)
    # hand cart with product
    D['cart']=empty('CART'); bx('deck',(0,0,.20),(.66,.48,.045),M['steel'],D['cart'],25,.6,.02,.022); crate('cc0',M,D['cart'],(0,0,.475),(.62,.45,.225),21); crate('cc1',M,D['cart'],(.02,.01,.945),(.62,.45,.225),22)
    for s in(1,-1):
        for y in(-.34,.34): w=lathe('wheel',[(0,-.04),(.10,-.04),(.125,-.025),(.125,.025),(.10,.04),(0,.04)],M['rubber'],D['cart'],(s*.50,y,.125),seg=32,wob=.01); w.rotation_euler=(0,math.pi/2,0); D.setdefault('wheels',[]).append(w)
        lathe('post',[(.032,.2),(.032,1.36)],M['yellow'],D['cart'],(s*.52,.60,0),seg=16,wob=.02)
    h=lathe('bar',[(.040,-.60),(.042,0),(.040,.60)],M['yellow'],D['cart'],(0,.60,1.36),seg=20,wob=.02); h.rotation_euler=(0,math.pi/2,0)
    # outside
    bx('apron',(0,Y+6.2,-.55),(9,6,.05),M['asph'],None,3,0,.01,.3)
    sky=bpy.data.materials.new('sky'); sky.use_nodes=True; nt=sky.node_tree;N=nt.nodes;L=nt.links; N.remove(N['Principled BSDF']); em=N.new('ShaderNodeEmission'); L.new(em.outputs[0],N['Material Output'].inputs[0]); tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sx.inputs[0]); 
    r1=N.new('ShaderNodeValToRGB'); e=r1.color_ramp.elements; e[0].color=(.035,.085,.16,1); e[1].color=(.003,.007,.022,1); e[1].position=.75; x=e.new(.28); x.color=(.012,.034,.080,1); r2=N.new('ShaderNodeValToRGB'); e=r2.color_ramp.elements; e[0].color=(1.0,.30,.035,1); e[1].color=(.05,.13,.27,1); e[1].position=.75; x=e.new(.27); x.color=(.95,.33,.06,1); x=e.new(.46); x.color=(.52,.24,.14,1)
    mx=N.new('ShaderNodeMix'); mx.name='DAWN'; mx.data_type='RGBA'; L.new(sx.outputs[1],r1.inputs[0]); L.new(sx.outputs[1],r2.inputs[0]); L.new(r1.outputs[0],mx.inputs[6]); L.new(r2.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],em.inputs[0]); em.inputs[1].default_value=1.6; D['skye']=em; D['sky']=mx
    bpy.ops.mesh.primitive_plane_add(size=1,rotation=(math.pi/2,0,0)); s=bpy.context.object; [c.objects.unlink(s) for c in s.users_collection]; col.objects.link(s); s.scale=(26,12,1); s.location=(0,Y+12,4.6); s.data.materials.append(sky)
    rg=np.random.default_rng(2); x=-9
    while x<9: w=rg.uniform(.7,1.6); hh=rg.uniform(.6,1.9); bx('sil%d'%int(x*10),(x+w/2,Y+10.5,hh/2-.4),(w/2,.2,hh/2+.4),M['rubber'],None,3,0,.02,.08); x+=w+rg.uniform(-.05,.35)
    # truck: cab face and box rear
    D['cab']=empty('CAB',None,(0,Y+2.2,-.5)); bx('cabbody',(0,.8,1.45),(1.42,.8,1.20),M['cabc'],D['cab'],26,.8,.12,.04); bx('screen',(0,-.02,1.95),(1.16,.05,.42),M['glass'],D['cab'],27,.2,.04,.03); bx('grille',(0,-.04,1.02),(.62,.06,.27),M['steel'],D['cab'],28,.5,.03,.022); bx('fender',(0,-.10,.42),(1.50,.16,.17),M['truck'],D['cab'],29,.7,.05,.03)
    for i in range(4): bx('gr',(0,-.11,.86+.11*i),(.56,.02,.022),M['metal'],D['cab'],3,.2,.01,.014)
    D['hl']=[]; hm=simple('headlight',(1,.9,.7),.3,0,24,(1,.86,.62)); D['hlm']=hm
    for q in(1,-1):
        lathe('hlrim',[(0,-.02),(.22,-.02),(.235,.02),(.20,.06),(0,.03)],M['metal'],D['cab'],(q*1.02,-.06,1.02),wob=.01).rotation_euler=(math.pi/2,0,0); lathe('hlglass',[(0,.035),(.185,.035),(.15,.075),(0,.10)],hm,D['cab'],(q*1.02,-.06,1.02)).rotation_euler=(math.pi/2,0,0)
        l=bpy.data.lights.new('head%d'%q,'SPOT'); l.energy=380; l.color=(1,.86,.64); l.spot_size=1.15; l.spot_blend=.8; l.shadow_soft_size=.16; o=bpy.data.objects.new('head%d'%q,l); col.objects.link(o); o.parent=D['cab']; o.location=(q*1.02,-.25,1.02); o.rotation_euler=(math.radians(-93),0,0); D['hl'].append(l)
    D['rear']=empty('REAR',None,(0,Y+2.2,-.5)); bx('boxr',(0,1.6,1.85),(1.38,1.6,1.45),M['truck'],D['rear'],30,.7,.06,.05); text('rt','GANTRY',.62,M['stencil'],D['rear'],(0,-.03,2.35),ext=.008,rough=.003); bx('rb',(0,-.05,.42),(1.42,.10,.10),M['steel'],D['rear'],31,.6,.03,.03); bx('seam',(0,-.012,1.6),(.012,.02,1.0),M['stencil'],D['rear'],3,0,.005,.02)
    tl=simple('tail',(.9,.03,.02),.3,0,14,(1,.04,.02)); 
    for q in(1,-1): bx('tl',(q*1.18,-.06,.68),(.12,.04,.08),tl,D['rear'],3,.2,.02,.016)
    # lights that are not in the picture
    def area(n,loc,tgt,e,sz,c): l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.size=sz; l.color=c; o=bpy.data.objects.new(n,l); col.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
    D['key']=area('key',(-2.3,-4.0,3.5),(0,-.2,1.8),430,1.2,(1,.66,.38)); D['fill']=area('fill',(3.4,-4.4,1.8),(0,0,1.6),95,2.6,(.48,.66,1)); D['eye']=area('eye',(.25,-5.4,2.7),(0,-.5,2.0),26,.45,(1,.84,.66)); D['strip']=area('strip',(-.55,-1.75,1.75),(.62,-.85,1.4),0,.5,(1,.74,.48)); D['moon']=area('moon',(0,Y+1.4,3.6),(0,0,1.6),260,2.4,(.36,.58,1)); D['dawn']=area('dawn',(1.6,Y+4.5,2.6),(0,0,1.4),0,1.4,(1,.55,.22)); D['kick']=area('kick',(2.9,1.6,3.3),(0,-.1,2.1),260,.7,(.45,.66,1))
    l=bpy.data.lights.new('clk','SPOT'); l.energy=0; l.color=(1,.74,.42); l.spot_size=.36; l.spot_blend=.5; o=bpy.data.objects.new('clk',l); col.objects.link(o); o.location=(.80,Y-2.6,H+.95); o.rotation_euler=(Vector((.80,Y,H+.72))-Vector(o.location)).to_track_quat('-Z','Y').to_euler(); D['clk']=l
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.020,.030,.048,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    D['can']=can('CAN',M,True); D['tabo']=[o for o in D['can'].children if o.name.startswith('CAN_tab')][0]; return D
def clock(D,h,m): D['mh'].rotation_euler=(0,m*2*math.pi/60,0); D['hh'].rotation_euler=(0,(h%12+m/60)*2*math.pi/12,0)
def light(D,dawn=0,hl=1,dark=0): # dawn 0..1, headlights 0..1, dark 0..1 (door shut)
    D['sky'].inputs[0].default_value=dawn; D['skye'].inputs[1].default_value=1.6-.75*dawn; D['moon'].data.energy=260*(1-dawn)*(1-dark); D['dawn'].data.energy=1500*dawn*(1-dark); D['kick'].data.energy=260*(1-.6*dark)
    for l in D['hl']: l.energy=280*hl
    D['hlm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.3+24*hl

"""Close sets and the bigger places. Each function builds into the open scene and returns what the shots animate."""
import bpy,bmesh,math,random,json,os
import numpy as np
from mathutils import Vector,Matrix,noise
import ext as E,kit as K,captain as CP,hat as HT
from ext import N,tex,me,box,tube,lathe,flat,paint,link,coll
from kit import lamp,empty,aimq,pi
def brass(n='brass',r=.24): 
    k=paint(n,(.60,.36,.12),r,.0); k.b.inputs['Metallic'].default_value=1.; return k
def text(s,size,loc,rot,mat,c,font,ext=.0,al='CENTER'):
    cu=bpy.data.curves.new('T','FONT'); cu.body=s; cu.size=size; cu.align_x=al; cu.align_y='CENTER'; cu.extrude=ext; cu.font=bpy.data.fonts.load(font,check_existing=True); o=bpy.data.objects.new('T',cu); o.location=loc; o.rotation_euler=rot; cu.materials.append(mat.m); return link(o,c)
def hang_lantern(c,p,e=30,name='HL',scale=1.6,chain=1.2):
    """hurricane lantern on a hook; returned empty swings from its top"""
    top=empty(name,c,p); g=E.load('Lantern_01')
    for n,o in g.items():
        if o.type!='MESH': continue
        link(o,c); o.modifiers.clear(); o.parent=top; o.matrix_basis=Matrix.Translation((0,0,-.31*scale))@Matrix.Scale(scale,4); o.visible_shadow=False
    fp,fk=E.flame(name+'f',.034,.0075,30.); f=lathe(name+'fl',fp,24,fk,c); f.parent=top; f.location=(0,0,(-.31+.105)*scale); f.scale=(scale,)*3; f.visible_shadow=False
    l=lamp('POINT',(0,0,(-.31+.125)*scale),None,e,(1.,.54,.21),.035,name+'L'); l.parent=top; t=tube(name+'ch',[(0,0,-.02),(0,0,chain)],.006,paint('ch',(.02,.02,.02)),c,res=2); t.parent=top; return top,l
def flicker(l,e,t): l.data.energy=e*(1+.07*math.sin(t*9.1)+.05*math.sin(t*15.7+1)+.04*math.sin(t*23.3+2))
# ---------------------------------------------------------------- pilothouse, seen from outside through its front window
def pilothouse(c):
    w=tex('ph_w','weathered_plank_siding',.9,tint=(.80,.80,.76,1),sat=.3,nstr=1.2); tr=paint('ph_t',(.34,.32,.27),.55,.5,6.); inn=tex('ph_i','dark_wooden_planks',1.1,tint=(.9,.75,.6,1)); 
    box('front',(3.,.09,1.0),(0,-.02,.50),w,c); box('sill',(2.9,.30,.055),(0,.0,1.005),tr,c); box('head',(3.,.12,.55),(0,-.02,2.32),w,c); box('lint',(2.7,.17,.07),(0,-.03,2.05),tr,c); box('eave',(3.6,.8,.09),(0,-.25,2.62),tr,c)
    for x in(-1.22,1.22): box('jamb',(.13,.17,1.1),(x,-.02,1.53),tr,c); box('cor',(.16,.14,2.7),(x*1.2,-.05,1.3),tr,c)
    for x in(-1.4,1.4): box('side',(.08,2.6,1.0),(x,1.3,.5),inn,c); box('sideh',(.08,2.6,.6),(x,1.3,2.35),inn,c); [box('sp',(.10,.10,1.2),(x,y,1.5),tr,c) for y in(.75,1.55,2.5)]
    box('back',(2.9,.08,1.05),(0,2.6,.52),inn,c); box('backh',(2.9,.08,.55),(0,2.6,2.35),inn,c); [box('bm',(.07,.10,1.2),(x,2.6,1.5),tr,c) for x in(-.72,.72)]; box('ceil',(3.,2.8,.06),(0,1.25,2.6),inn,c); box('floor',(3.,2.8,.06),(0,1.25,-.03),inn,c)
    # the wheel behind him
    wd=tex('ph_wh','wood_table_worn',.5,tint=(.8,.55,.36,1)); br=brass(); W=empty('WH',c,(-.52,1.55,1.18)); W.rotation_euler=(0,0,0)
    for R,q,m in((.56,.030,wd),(.16,.034,wd),(.56,.012,br)): t=tube('wr',[(R*math.cos(a),-.035 if m is br else 0,R*math.sin(a)) for a in np.linspace(0,2*pi,64,endpoint=False)],q,m,c,True); t.parent=W
    for i in range(8):
        a=pi*i/4; t=tube('ws',[(.05*math.cos(a),0,.05*math.sin(a)),(.60*math.cos(a),0,.60*math.sin(a))],.016,wd,c); t.parent=W; h=lathe('wh',[(.001,0),(.014,.0),(.020,.05),(.022,.09),(.013,.14),(.001,.15)],16,wd,c); h.parent=W; h.location=(.60*math.cos(a),0,.60*math.sin(a)); h.rotation_euler=(0,pi/2-a,0)
    cap=CP.build(coll('CAP')); cap['rig'].location=(.08,.36,-.075); top,l=hang_lantern(c,(.92,1.25,2.30),34,'HL',1.5,.3)
    cord=tube('cord',[(-.98,.55,2.6),(-.98,.55,1.55)],.007,flat('cd',(.30,.22,.13),.9),c); 
    return dict(cap=cap,wheel=W,lan=top,ll=l,cord=cord)
# ---------------------------------------------------------------- the table: sixteen coins, one brass rule, a tray with eight wells
CR=.0191
def coin_mesh(c):
    k=N('silver'); b=k.b; b.inputs['Metallic'].default_value=1.; tc=k.a('ShaderNodeTexCoord'); n=k.a('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=420; n.inputs['Detail'].default_value=10; k.c(tc.outputs['Object'],n.inputs[0]); oi=k.a('ShaderNodeObjectInfo'); 
    k.c(k.mix(k.rng(n.outputs[0],.50,.95),(.70,.67,.61,1),(.30,.26,.21,1)),b.inputs['Base Color']); k.c(k.rng(n.outputs[0],.35,.7,.20,.48),b.inputs['Roughness']); bp=k.a('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.0002; k.c(n.outputs[0],bp.inputs['Height']); k.c(bp.outputs[0],b.inputs['Normal'])
    h=.0024; o=lathe('coin',[(.0001,.0),(CR*.97,.0),(CR,.0003),(CR,h-.0003),(CR*.975,h),(CR*.93,h),(CR*.915,h-.00045),(.0001,h-.00045)],96,k,c,ang=28)
    bm=bmesh.new(); bm.from_mesh(o.data)
    def star(x,y,r,z,a0): 
        v=[bm.verts.new((x+(r if i%2==0 else r*.45)*math.cos(a0+pi*i/5),y+(r if i%2==0 else r*.45)*math.sin(a0+pi*i/5),z)) for i in range(10)]; t=bm.verts.new((x,y,z+.00045)); [bm.faces.new((v[i],v[(i+1)%10],t)) for i in range(10)]
    z=h-.00045
    for i in range(13): a=2*pi*i/13+.2; star(CR*.80*math.cos(a),CR*.80*math.sin(a),.0016,z,a)
    star(0,0,.0088,z,pi/2)
    bm.to_mesh(o.data); bm.free(); return o
def table(c):
    t=tex('tb','wood_table_worn',.55,tint=(.62,.46,.34,1),nstr=.8,sat=.9); box('tbl',(2.2,1.6,.05),(0,0,-.025),t,c)
    top,l=hang_lantern(c,(-.44,.40,.44),7,'TL',.9,.3); top.location=(-.44,.40,.31*.9+.0); bpy.data.objects.remove(bpy.data.objects['TLch']); return l
def coins(c):
    l=table(c); m=coin_mesh(c); r=random.Random(3); C=[]
    for i in range(16):
        o=m if i==0 else m.copy(); 
        if i: link(o,c)
        row,colm=((i-1)%3,(i-1)//3) if i else (9,0); o['x0']=(-.066+colm*.0455+r.uniform(-.002,.002)) if i else -.150; o['y0']=((row-1)*.0485+r.uniform(-.002,.002)) if i else 0.; o['r0']=r.uniform(0,6.28); o['row']=row; o.location=(o['x0'],o['y0'],0); o.rotation_euler=(0,0,o['r0']); C.append(o)
    br=brass('rule',.30); R=box('rule',(.030,.62,.0055),(0,.20,.0032),br,c,bev=.0008); [setattr(box('tick',(.012 if j%5==0 else .007,.0005,.0002),(0,0,0),flat('tk',(.01,.008,.005),.6),c,bev=0),'parent',R) or None for j in ()]
    ink=flat('tk',(.012,.009,.006),.7)
    for j in range(60): q=box('tick',(.013 if j%5==0 else .007,.0006,.0002),(-.0085+(.003 if j%5==0 else 0),-.30+j*.01,.00285),ink,c,bev=0); q.parent=R
    return dict(l=l,C=C,R=R)
def coins_at(S,xe,lift=0.):
    """rule's leading edge at xe: it pushes the fifteen on, coin against coin"""
    S['R'].location=(xe-.015,.0,.0032+lift)
    for row in(0,1,2):
        lead=xe
        for o in [q for q in S['C'] if q['row']==row]:
            x=o['x0']
            if lift<.001 and x-CR<lead: x=lead+CR; lead=x+CR+.0002
            else: lead=-9
            o.location=(x,o['y0'],0); o.rotation_euler=(0,0,o['r0']+(x-o['x0'])*2.2)
def tray(c):
    l=table(c); w=tex('tr','dark_wooden_planks',.35,tint=(.95,.70,.48,1),nstr=.7); b=box('tray',(.262,.118,.030),(0,0,.015),w,c,bev=.003); cut=bmesh.new()
    for i in range(8): bmesh.ops.create_cone(cut,cap_ends=True,segments=64,radius1=.0225,radius2=.0225,depth=.05,matrix=Matrix.Translation((-.0915+(i%4)*.061,.028-(i//4)*.056,.034)))
    m=bpy.data.meshes.new('cut'); cut.to_mesh(m); cut.free(); k=bpy.data.objects.new('cut',m); link(k,c); k.hide_render=True; k.hide_viewport=True; md=b.modifiers.new('b','BOOLEAN'); md.object=k; md.solver='EXACT'
    felt=flat('felt',(.055,.010,.010),.95); 
    for i in range(8): d=lathe('fl',[(.0001,.0),(.0222,.0)],48,felt,c); d.location=(-.0915+(i%4)*.061,.028-(i//4)*.056,.0094)
    m=coin_mesh(c); C=[]; r=random.Random(5)
    for i in range(10): o=m if i==0 else m.copy(); (link(o,c) if i else 0); o['z0']=.0096+i*.00245; o['dx']=r.uniform(-.0011,.0011); o['dy']=r.uniform(-.0011,.0011); o['r0']=r.uniform(0,6.28); C.append(o)
    pap=N('paper'); pap.b.inputs['Roughness'].default_value=.85; tc=pap.a('ShaderNodeTexCoord'); n=pap.a('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=30; n.inputs['Detail'].default_value=8; pap.c(tc.outputs['Object'],n.inputs[0]); pap.c(pap.mix(pap.rng(n.outputs[0],.35,.7),(.62,.50,.33,1),(.36,.26,.15,1)),pap.b.inputs['Base Color'])
    tg=box('tag',(.105,.052,.0009),(.018,-.108,.001),pap,c,(0,0,math.radians(7)),bev=.0002); ink=flat('ink',(.010,.007,.006),.8); text('$800',.040,(.022,-.1085,.0017),(0,0,math.radians(7)),ink,c,FONT_HAND)
    ey=lathe('eye',[(.003,.0),(.003,.0012),(.0055,.0012),(.0055,0)],24,brass('eb'),c); ey.location=(-.0275,-.1135,.0008); tube('str',[(-.0275,-.1135,.002),(-.036,-.112,.004),(-.045,-.098,.002),(-.060,-.082,.012),(-.066,-.062,.032),(-.066,-.05,.031)],.0009,flat('sg',(.35,.26,.15),.9),c,res=3)
    return dict(l=l,C=C)
FONT_HAND=os.path.join(E.ROOT,'fonts','IMFell.ttf')
# ---------------------------------------------------------------- the plank wall: peg, hat, swinging lantern, a shadow with folded arms
def wall(c,hat=True,man=False,sun=False):
    w=tex('wl','weathered_planks' if not sun else 'white_planks_clean',1.7,tint=(.62,.50,.40,1) if not sun else (.92,.88,.80,1),nstr=1.3); p=me('wall',[(-3,0,-1),(3,0,-1),(3,0,4),(-3,0,4)],[(0,1,2,3)],w,False,c); wd=tex('pg','wood_table_worn',.3,tint=(.55,.38,.26,1)); 
    box('rail',(1.7,.035,.12),(0,-.017,1.72),wd,c,bev=.008); 
    for x in(-.52,0,.52): g=lathe('peg',[(.020,0),(.013,.012),(.0115,.07),(.017,.088),(.021,.105),(.017,.118),(.001,.123)],24,wd,c); g.rotation_euler=(pi/2-.16,0,0); g.location=(x,-.030,1.72)
    H=None
    if hat: H=HT.make(c); H.rotation_euler=(pi/2+.10,0,.0); H.location=(0,-.056,1.668)
    r=dict(H=H)
    if not sun: r['lan'],r['ll']=hang_lantern(c,(-.95,-.95,2.62),26,'WL',1.6,1.)
    if man: r['cap']=CP.build(coll('CAP'))
    return r
# ---------------------------------------------------------------- the whistle
def whistle(c):
    b=brass('wb',.20); ir=paint('wi',(.02,.02,.022),.4,.5,8.); 
    lathe('base',[(.030,-.9),(.030,0),(.055,.0),(.055,.03),(.034,.045),(.034,.10),(.070,.13),(.074,.15),(.074,.165),(.066,.168),(.066,.158),(.02,.158)],64,b,c); lathe('stem',[(.010,.15),(.010,.56),(.018,.565),(.018,.59),(.008,.61),(.001,.615)],32,b,c)
    lathe('bell',[(.060,.200),(.068,.206),(.070,.215),(.070,.50),(.066,.525),(.045,.545),(.014,.552),(.014,.545),(.05,.53),(.060,.51),(.060,.200)],64,b,c); box('lev',(.20,.022,.012),(-.13,0,.035),b,c,(0,.10,0)); tube('chn',[(-.225,0,.03),(-.232,0,-.9)],.005,ir,c,res=3); lathe('valve',[(.022,-.03),(.022,.03)],24,ir,c).location=(-.06,0,.03)
    # steam: noise-filled cone, lit from behind
    k=N('steam',False); k.n.remove(k.b); v=k.a('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(.9,.93,1,1); v.inputs['Anisotropy'].default_value=.55; tc=k.a('ShaderNodeTexCoord'); sx=k.a('ShaderNodeSeparateXYZ'); k.c(tc.outputs['Object'],sx.inputs[0]); T=k.a('ShaderNodeValue'); T.name='T'; G=k.a('ShaderNodeValue'); G.name='GAIN'; FR=k.a('ShaderNodeValue'); FR.name='FRONT'
    x,y,z=sx.outputs; x=k.math('SUBTRACT',x,k.math('MULTIPLY',k.math('POWER',k.math('MAXIMUM',z,0.),1.7),.17)); rr=k.math('SQRT',k.math('ADD',k.math('MULTIPLY',x,x),k.math('MULTIPLY',y,y))); mp=k.a('ShaderNodeCombineXYZ'); s=k.math('ADD',1.,k.math('MULTIPLY',z,.0)); k.c(x,mp.inputs[0]); k.c(y,mp.inputs[1]); k.c(k.math('SUBTRACT',z,k.math('MULTIPLY',T.outputs[0],2.6)),mp.inputs[2])
    nz=k.a('ShaderNodeTexNoise',noise_dimensions='4D'); nz.inputs['Scale'].default_value=5.; nz.inputs['Detail'].default_value=7; nz.inputs['Roughness'].default_value=.62; nz.inputs['Distortion'].default_value=.6; k.c(mp.outputs[0],nz.inputs['Vector']); k.c(k.math('MULTIPLY',T.outputs[0],.7),nz.inputs['W'])
    rad=k.math('ADD',.075,k.math('MULTIPLY',k.math('POWER',k.math('MAXIMUM',z,.0),.85),.36)); edge=k.math('SUBTRACT',1.,k.math('DIVIDE',rr,rad)); d=k.math('MULTIPLY',k.rng(k.math('ADD',edge,k.math('MULTIPLY',k.math('SUBTRACT',nz.outputs[0],.5),2.4)),.10,.75),k.rng(z,-.03,.02)); d=k.math('MULTIPLY',d,k.rng(z,k.math('ADD',FR.outputs[0],.0),k.math('SUBTRACT',FR.outputs[0],.35))); d=k.math('MULTIPLY',d,k.math('DIVIDE',G.outputs[0],k.math('ADD',.35,k.math('MULTIPLY',z,1.7)))); k.c(d,v.inputs['Density']); k.c(v.outputs[0],k.o.inputs['Volume'])
    dm=box('dom',(2.6,2.6,3.0),(0,0,1.66),k,c,bev=0); dm.data.transform(Matrix.Translation((0,0,1.46))); dm.location=(0,0,.20); return dict(k=k)
def steam(S,t,gain): n=S['k'].n; n['T'].outputs[0].default_value=t; n['GAIN'].outputs[0].default_value=gain; n['FRONT'].outputs[0].default_value=max(.02,t*3.4)
# ---------------------------------------------------------------- people under blankets, settled by a cloth solve
def huddle(c,seed,size=1.,kids=0):
    """one seated person (and a child) under a blanket: proxies, then a cloth drop; returns the frozen blanket"""
    s=bpy.context.scene; r=random.Random(seed); prox=[]
    def ell(p,q,rot=(0,0,0)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=p,rotation=rot); o=bpy.context.object; o.scale=q; prox.append(o); o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=.012; o.collision.cloth_friction=30; return o
    z=size; ell((0,.02,.80*z),(.105,.125,.135)); ell((0,.03,.46*z),(.235,.17,.34),(.12,0,0)); ell((-.13,-.24,.27*z),(.10,.24,.13),(.7,0,.12)); ell((.13,-.24,.27*z),(.10,.24,.13),(.7,0,-.12)); ell((0,-.2,.03),(.34,.42,.05))
    if kids: ell((.36,-.10,.50*z),(.088,.10,.112)); ell((.36,-.06,.26*z),(.16,.14,.24)); ell((.36,-.26,.12),(.15,.2,.10))
    bpy.ops.mesh.primitive_plane_add(size=6); f=bpy.context.object; prox.append(f); f.modifiers.new('c','COLLISION')
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=95,y_subdivisions=95,size=1.75+.25*kids,location=(.10*kids,-.08,1.02*z),rotation=(0,0,r.uniform(-.5,.5))); b=bpy.context.object; m=b.modifiers.new('cl','CLOTH'); q=m.settings; q.quality=7; q.mass=.35; q.bending_stiffness=.7; q.tension_stiffness=12; q.compression_stiffness=12; q.shear_stiffness=4; q.air_damping=2; m.collision_settings.collision_quality=3; m.collision_settings.distance_min=.008; m.point_cache.frame_start=1; m.point_cache.frame_end=70
    for i in range(1,71): s.frame_set(i)
    dg=bpy.context.evaluated_depsgraph_get(); me_=bpy.data.meshes.new_from_object(b.evaluated_get(dg)); o=bpy.data.objects.new(f'BL{seed}',me_); o.matrix_world=b.matrix_world.copy(); link(o,c)
    for p in prox+[b]: bpy.data.objects.remove(p)
    me_.transform(o.matrix_world); o.matrix_world=Matrix(); me_.shade_smooth(); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.006; ss=o.modifiers.new('ss','SUBSURF'); ss.levels=0; ss.render_levels=1; s.frame_set(1); return o
BLK=[(.20,.17,.14),(.12,.135,.17),(.23,.15,.11),(.15,.15,.12),(.10,.10,.11)]
def blanket_mats(): 
    out=[]
    for i,q in enumerate(BLK): out.append(tex(f'bl{i}','rough_linen',.35,tint=(*[min(1,v*3.2) for v in q],1),val=.5,nstr=1.5,coord='Object'))
    return out
# ---------------------------------------------------------------- inside the fort: over the barrel
def casemate(c):
    br=tex('cm_b','castle_brick_02_red',2.2,tint=(.75,.60,.54,1),sat=.7,nstr=1.7,big=.5); ir=paint('cm_i',(.028,.028,.030),.34,.35,3.)
    V=[];F=[];na=20;hw=.62;h0=.72;h1=1.72; ring=[(-hw,h0),(-hw,h1)]+[(-hw*math.cos(pi*q/na),h1+hw*.8*math.sin(pi*q/na)) for q in range(1,na)]+[(hw,h1),(hw,h0)]
    out=[]; n=len(ring)
    for y,k in((0,1.0),(-1.5,1.0),(-1.5001,1.0)): out.append([(x*(1.5 if y==0 else 1.),y,(z-h0)*(1.12 if y==0 else 1.)+h0) for x,z in ring])
    # splayed tunnel through the wall, then the inner face around it
    for j in range(2): V+=out[j]
    for i in range(n): a,b=i,(i+1)%n; F.append((a,b,n+b,n+a))
    o0=len(V); far=[(-4,-1),(-4,1.6)]+[(-4+8*q/na,4.2) for q in range(1,na)]+[(4,1.6),(4,-1)]; V+=[(x,0,z) for x,z in far]
    for i in range(n): a,b=i,(i+1)%n; F.append((a,o0+a,o0+b,b))
    me('arch',V,F,br,False,c); box('flr',(8,5,.1),(0,2.4,-.05),tex('cm_f','worn_brick_wall',2.,tint=(.5,.45,.42,1)),c)
    pr=[(.001,-1.22),(.05,-1.20),(.085,-1.12),(.075,-1.04),(.12,-.98),(.30,-.90),(.345,-.80),(.35,-.55),(.335,-.30),(.315,-.28),(.30,-.02),(.262,.0),(.225,1.0),(.205,1.75),(.200,1.92),(.225,1.96),(.232,2.02),(.205,2.05),(.125,2.05),(.122,1.6),(.001,1.6)]
    B=empty('BARREL',c,(0,1.05,1.16)); g=lathe('brl',pr,72,ir,c); g.parent=B; g.rotation_euler=(pi/2,0,0)
    wd=tex('cm_w','dark_wooden_planks',.8,tint=(.7,.55,.45,1)); [box('chk',(.16,1.9,.55),(x,1.5,.72),wd,c,(.05,0,0)) for x in(-.44,.44)]; [setattr(lathe('trn',[(.001,-.55),(.09,-.55),(.09,.55),(.001,.55)],24,ir,c),'rotation_euler',(0,pi/2,0)) for _ in(0,)]; bpy.data.objects['trn'].location=(0,1.12,1.22); box('bed',(1.2,2.4,.18),(0,1.5,.32),wd,c)
    return dict(B=B)
# ---------------------------------------------------------------- the blockade ship: a three masted clipper, sails furled
def clipper(c):
    S=empty('ONWARD',c); hk=paint('cl_h',(.013,.013,.015),.4,.15,1.); wt=paint('cl_w',(.55,.54,.5),.5,.15,1.); sp=paint('cl_s',(.30,.20,.11),.5,.3,1.); sl=tex('cl_c','rough_linen',1.2,tint=(1,.96,.86,1)); 
    V,F,hb=K.hull(48.,10.4,3.4,-1.8,60,14,1.5); h=me('clh',V,F,hk,True,c); h.parent=S; h.data.set_sharp_from_angle(angle=.7); 
    V=[];F=[]
    xs=np.linspace(-23.,23.,50)
    for x in xs: 
        s=x/48+.5; b=10.4/2*(1-max(0,(s-.6)/.4)**2.1)*(1-.42*max(0,(.16-s)/.16)**2); z=3.4+1.5*(max(0,(s-.6)/.4)**2+.45*max(0,(.16-s)/.16)**2); V+=[(x,b+.05,z-.05),(x,-b-.05,z-.05),(x,b*1.0+.09,z-1.),(x,b+.09,z-1.55),(x,-b-.09,z-1.),(x,-b-.09,z-1.55)]
    for i in range(49): a=i*6; F+=[(a,a+1,a+7,a+6)]
    o=me('cld',V,F,sp,False,c); o.parent=S; o=me('band',V,[f for i in range(3,46) for f in((i*6+2,i*6+3,i*6+9,i*6+8),(i*6+4,i*6+10,i*6+11,i*6+5))],wt,False,c); o.parent=S
    ir=paint('cl_i',(.015,.015,.017),.35,.2,2.); pk=flat('pk',(.003,.003,.003),1.)
    for x in np.linspace(-15,13,8):
        s=x/48+.5; b=10.4/2*(1-max(0,(s-.6)/.4)**2.1)*(1-.42*max(0,(.16-s)/.16)**2); z=3.4+1.5*(max(0,(s-.6)/.4)**2+.45*max(0,(.16-s)/.16)**2)-1.27
        for sg in(1,-1): q=box('port',(.85,.10,.75),(x,sg*(b+.08),z),pk,c,bev=0); q.parent=S; g=lathe('cg',[(.001,1.5),(.11,1.5),(.13,1.4),(.16,-.5)],16,ir,c); g.rotation_euler=(-sg*pi/2,0,0); g.location=(x,sg*(b-.2),z); g.parent=S
    ad=lambda o:(setattr(o,'parent',S),o)[1]
    for mx,H in((13,33),(0,37),(-13.5,31)):
        ad(tube('m1',[(mx,0,2),(mx-.4,0,H*.55)],.34,sp,c)); ad(tube('m2',[(mx-.4,0,H*.5),(mx-.8,0,H)],.18,sp,c))
        for j,(z,L) in enumerate(((H*.34,11.5),(H*.53,9.4),(H*.70,7.),(H*.85,5.))):
            ad(tube('yd',[(mx+.1,-L,z),(mx+.35,0,z+.05),(mx+.1,L,z)],.13,sp,c)); r=random.Random(j+int(mx)); ad(tube('fs',[(mx+.2,y,z+.20+.07*math.sin(y*2.1+j)+.05*r.random()) for y in np.linspace(-L*.93,L*.93,26)],.21,sl,c))
        for sg in(1,-1):
            for q in(0,1.1,2.2): ad(tube('sh',[(mx-1.4+q*.9,sg*5.1,3.4),(mx-.45,sg*.2,H*.53)],.03,ir,c,res=1)); 
            ad(tube('sh',[(mx-2.6,sg*5.,3.4),(mx-.75,0,H*.88)],.025,ir,c,res=1))
    ad(tube('bow',[(21,0,4.4),(32.5,0,8.2)],.24,sp,c)); [ad(tube('st',[(32.3,0,8.1),(12.4,0,z)],.03,ir,c,res=1)) for z in(17,24,32)]; ad(tube('st',[(12.4,0,17),(0,0,5)],.03,ir,c,res=1)); ad(tube('st',[(-.6,0,33),(12.3,0,6)],.03,ir,c,res=1)); return S
# ---------------------------------------------------------------- the house in Beaufort: white columns, a door
def house(c):
    w=tex('hs_w','white_planks_clean',2.0,tint=(.92,.89,.82,1),sat=.5,val=1.05,nstr=1.8,big=.6); t=tex('hs_t','painted_plaster_wall',1.6,tint=(.98,.95,.87,1),sat=.3,val=1.1,nstr=1.2,big=.8); br=tex('hs_b','red_brick_03',2.2,tint=(.85,.72,.62,1)); fl=tex('hs_f','wood_planks_grey',1.8,tint=(.8,.74,.66,1)); grime(w,(.7,3.2),.62); grime(t,(.8,3.6),.70); sh=paint('hs_s',(.012,.035,.028),.5,.15,2.); gl=N('hs_g'); gl.b.inputs['Base Color'].default_value=(.02,.025,.03,1); gl.b.inputs['Roughness'].default_value=.05
    zf=1.7; box('base',(15,1,zf),(0,3.2,zf/2),br,c); box('body',(15,8,8.),(0,7.,zf+4.),w,c); box('por',(15.4,3.2,.18),(0,1.8,zf-.05),fl,c); box('por2',(15.4,3.2,.20),(0,1.8,zf+3.95),t,c); box('porr',(15.8,3.8,.5),(0,1.7,zf+8.05),t,c); box('corn',(16.1,4.1,.14),(0,1.7,zf+8.36),t,c); 
    V=[(-8,-.2,zf+8.4),(8,-.2,zf+8.4),(8,11.5,zf+8.4),(-8,11.5,zf+8.4),(-4,5.6,zf+11),(4,5.6,zf+11)]; me('rf',V,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],flat('rs',(.05,.05,.055),.7),False,c)
    for x in(-6.9,-4.3,-1.72,1.72,4.3,6.9):
        box('pier',(.7,.7,zf),(x,.55,zf/2),br,c)
        for z in(zf,zf+4.05): k=lathe('col',[(.30,0),(.30,.10),(.245,.16),(.235,.3),(.232,1.3),(.195,3.45),(.215,3.5),(.25,3.58),(.29,3.64),(.29,3.8),(.0,3.8)],40,t,c); k.location=(x,.55,z)
    for z in(zf,zf+4.05):
        for a,b in((-6.9,-4.3),(-4.3,-1.72),(1.72,4.3),(4.3,6.9))+(((-1.72,1.72),) if z>zf else ()):
            for h in(.14,.92): tube('rl',[(a,.55,z+h),(b,.55,z+h)],.04,t,c)
            for x in np.linspace(a,b,17)[1:-1]: box('bl',(.045,.045,.78),(x,.55,z+.53),t,c,bev=0)
    for i in range(8): box('stp',(3.2,.36,.22),(0,.15-.32*i-.1,zf-.11-.21*i),fl,c)
    for x in(-1.75,1.75): box('chkw',(.35,2.9,zf*.62),(x,-1.0,zf*.31),br,c)
    for z in(zf,zf+4.05):
        for x in(-5.5,-3.,3.,5.5):
            box('wn',(1.05,.08,2.2),(x,2.99,z+1.6),gl,c,bev=0); [box('mn',(.035,.10,2.2),(x+q,2.97,z+1.6),t,c,bev=0) for q in(-.17,.17)]; [box('mh',(1.05,.10,.035),(x,2.97,z+.6+q*.55),t,c,bev=0) for q in range(5)]; box('wt',(1.35,.12,.14),(x,2.96,z+2.78),t,c)
            for sg in(-1,1): box('sht',(.55,.06,2.25),(x+sg*.84,2.95,z+1.6),sh,c); 
    # doorway: opening, bright hall behind
    box('df',(1.9,.16,.2),(0,2.95,zf+2.95),t,c); [box('dj',(.22,.16,2.9),(x,2.95,zf+1.42),t,c) for x in(-.86,.86)]; em=N('hall'); tc=em.a('ShaderNodeTexCoord'); sx=em.a('ShaderNodeSeparateXYZ'); em.c(tc.outputs['Object'],sx.inputs[0]); em.c(em.mix(em.rng(em.math('SQRT',em.math('ADD',em.math('POWER',em.math('MULTIPLY',sx.outputs[0],1.25),2.),em.math('POWER',em.math('MULTIPLY',em.math('SUBTRACT',sx.outputs[2],.45),.62),2.))),.0,1.35),(1.,.66,.30,1),(.16,.055,.016,1)),em.b.inputs['Emission Color']); em.b.inputs['Emission Strength'].default_value=1.9; em.b.inputs['Base Color'].default_value=(0,0,0,1); box('hl',(1.5,.02,2.8),(0,2.985,zf+1.4),em,c,bev=0)
    D=empty('DOOR',c,(-.74,2.93,zf)); pn=paint('dr',(.055,.012,.010),.35,.12,3.); d=box('dl',(1.48,.07,2.78),(.74,0,1.40),pn,c,bev=.01); d.parent=D; 
    for a,b,h,k in((.40,.62,1.0,.55),(1.08,.62,1.0,.55),(.40,1.9,1.25,.55),(1.08,1.9,1.25,.55)): q=box('dp',(k,.03,h-.1),(a,-.035,b+.15),pn,c,bev=.012); q.parent=D
    kb=lathe('kn',[(.001,.07),(.028,.06),(.034,.04),(.012,.018),(.03,0)],24,brass('kb'),c); kb.parent=D; kb.rotation_euler=(pi/2,0,0); kb.location=(1.38,-.04,1.15)
    l=lamp('AREA',(0,2.6,zf+1.6),(0,-4,.6),0,(1,.66,.34),1.2,'DL'); gr=N('grass'); 
    g=tex('gd','weathered_planks',3.,tint=(.14,.17,.07,1)); n=gr; tc=n.a('ShaderNodeTexCoord'); z=n.a('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=3.; z.inputs['Detail'].default_value=9; n.c(tc.outputs['Object'],z.inputs[0]); n.c(n.mix(n.rng(z.outputs[0],.35,.65),(.035,.045,.015,1),(.12,.11,.045,1)),n.b.inputs['Base Color']); n.b.inputs['Roughness'].default_value=1.
    me('grd',[(-80,-60,0),(80,-60,0),(80,80,0),(-80,80,0)],[(0,1,2,3)],gr,False,c); pth=tex('pt','red_brick_03',1.5,tint=(.6,.52,.45,1)); box('pth',(2.4,24,.05),(0,-13.9,.01),pth,c,bev=0)
    return dict(D=D,l=l,em=em)
# ---------------------------------------------------------------- the hold from above: lantern light through the planks, people moving under it
def hold_deck(c,opened=False):
    w=tex('dkp','weathered_planks',1.9,tint=(.52,.45,.39,1),nstr=1.4); r=random.Random(6); y=-3.
    while y<5.: 
        wd=.20+r.uniform(-.02,.025); o=box('plk',(9.,wd-.016,.06),(r.uniform(-.2,.2),y+wd/2,-.03),w,c,bev=.006); o.rotation_euler=(r.uniform(-.004,.004),0,r.uniform(-.0012,.0012)); 
        if y+wd>.55 and y<1.95: bpy.data.objects.remove(o); [box('plk',(3.6,wd-.016,.06),(sx*2.65,y+wd/2,-.03),w,c,bev=.006) for sx in(-1,1)]
        y+=wd
    # hatch with an iron-strapped grating
    fr=tex('hf','dark_wooden_planks',.8,tint=(.85,.7,.58,1)); ir=paint('hi',(.03,.028,.027),.45,.8,9.)
    for a in((1.84,.12,.16,0,.52),(1.84,.12,.16,0,1.98)): box('cm',a[:3],(a[3],a[4],.05),fr,c,bev=.012)
    for x in(-.86,.86): box('cm',(.12,1.5,.16),(x,1.25,.05),fr,c,bev=.012)
    if not opened:
        for i in range(11): box('g1',(.045,1.36,.05),(-.75+i*.15,1.25,.095),fr,c,bev=.005)
        for i in range(9): box('g2',(1.62,.045,.05),(0,.65+i*.15,.075),fr,c,bev=.005)
        for x in(-.45,.45): box('ist',(.05,1.5,.008),(x,1.25,.125),ir,c,bev=.001)
        ring_=E.ring('rg',.05,0,.008,ir,c,32); ring_.location=(0,.95,.128);
    box('below',(12,12,.1),(0,1,-2.5),fr,c)
    L=[lamp('POINT',p,None,e,(1,.52,.19),.05,'BL') for p,e in(((-.35,1.5,-1.35),240),((1.7,-.4,-1.4),200),((-2.0,.1,-1.4),180))]
    d=flat('bod',(.02,.015,.012),.9); P=[]
    for i in range(9):      # people below, only ever seen as shadow
        e=empty(f'P{i}',c); 
        for q,s_,z in((.115,(1,1.1,1.3),0),(.24,(1.05,.75,1.3),-.46)): bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=q); o=bpy.context.object; o.scale=s_; o.location=(0,0,z); o.data.materials.append(d.m); o.parent=e
        P.append((e,r.uniform(-2.4,2.4),r.uniform(-1.6,2.6),-.55-.35*r.random(),r.uniform(0,6),r.uniform(.5,1.)))
    # gun wheel and tackle at the edge of the light
    g=E.load('cannon_01'); e=empty('gn',c,(1.75,2.6,0)); e.rotation_euler=(0,0,math.radians(205)); e.scale=(1.5,)*3
    for n in('cannon_01_barrel','cannon_01_frame','cannon_01_wheel_01','cannon_01_wheel_02','cannon_01_wheel_03','cannon_01_wheel_04','cannon_01_pusherblock'): o=g[n]; mb=o.matrix_world.copy(); link(o,c); o.modifiers.clear(); o.animation_data_clear(); o.constraints.clear(); o.parent=e; o.matrix_parent_inverse=Matrix(); o.matrix_basis=mb
    if opened:
        for e_ in P: [bpy.data.objects.remove(o) for o in list(e_[0].children)]
        P=[]; [setattr(l.data,'energy',0) for l in L]; L=[]
        lid=empty('lid',c,(-.10,2.35,.62)); lid.rotation_euler=(math.radians(62),0,.10)
        for i in range(11): o=box('g1',(.045,1.36,.05),(-.75+i*.15,0,0),fr,c,bev=.005); o.parent=lid
        for i in range(9): o=box('g2',(1.62,.045,.05),(0,-.6+i*.15,-.02),fr,c,bev=.005); o.parent=lid
        for i in range(6): box('ld',(.05,.05,2.4) if i<2 else (.46,.04,.05),((-.25,.25,0,0,0,0)[i],1.75,(-1.2,-1.2,-.25,-.55,-.85,-1.15)[i]),fr,c,bev=.006)
    # thin haze so the light stands up out of the hatch
    k=N('haze'); k.n.remove(k.b); v=k.a('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=.085; v.inputs['Anisotropy'].default_value=.3; k.c(v.outputs[0],k.o.inputs['Volume']); box('hz',(9,8,4.2),(0,1,-.2),k,c,bev=0)
    return dict(L=L,P=P)
def hold_at(S,t):
    for e,x,y,z,ph,sp in S['P']: e.location=(x+.20*math.sin(t*sp+ph)+.10*math.sin(t*sp*2.3+ph),y+.16*math.cos(t*sp*.8+ph),z+.03*math.sin(t*1.5+ph))
    for i,l in enumerate(S['L']): l.data.energy=(240,200,180)[i]*(1+.08*math.sin(t*8.7+i*2)+.05*math.sin(t*17+i)); 
# ---------------------------------------------------------------- the sentry: a man in a long coat and a cap, lantern in his fist
def sentry(c,loc,face,light=60):
    import keeper as KP
    r=KP.make(c); rig=r['rig']; P=KP.P
    for n in('cap','cuff','scarf'):
        o=bpy.data.objects.get(n); 
        if o: bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        for m in list(o.modifiers):
            if m.type in('CLOTH','COLLISION'): o.modifiers.remove(m)
    vl=bpy.context.view_layer; vl.update(); body=r['body']; g=[v.co for v in body.data.vertices]; top=max(v.z for v in g); hv=[v for v in g if v.z>top-.12]; cy=(min(v.y for v in hv)+max(v.y for v in hv))/2
    kc=E.cloth_kepi=flat('kep',(.060,.062,.070),.85); kp=empty('KEPI',c); q=lathe('kp1',[(.104,-.012),(.106,.03),(.100,.075),(.093,.100),(.088,.104),(.0001,.098)],48,kc,c); q.scale=(.86,1.06,1); q.parent=kp; q.data.transform(Matrix.Shear('XY',4,(0,-.28)))
    V=[];F=[]
    for i in range(17):
        a=-pi+pi*i/16; V+=[(.090*math.cos(a),.112*math.sin(a),-.006),(.086*math.cos(a),(.112+.050*math.sin(-a))*math.sin(a),-.024)]
    F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(16)]; vz=me('kp2',V,F,flat('kpv',(.008,.008,.008),.3),True,c); vz.parent=kp; vz.modifiers.new('s','SOLIDIFY').thickness=.003
    H=rig.pose.bones[P+'Head']; off=H.bone.matrix_local.inverted()@Matrix.Translation((0,cy-.004,top-.040))@Matrix.Rotation(.10,4,'X')@Matrix.Scale(.92,4); lt=r['lantern']; l=[o for o in lt.children if o.type=='LIGHT'][0]; rig.location=loc; rig.rotation_euler=(0,0,face); z=rig.pose.bones[P+'LeftArm'].head.z; y=rig.pose.bones[P+'LeftArm'].head.y
    CP.ik(rig,'Left',(.27,y-.03,z-.55),(.45,y+.2,z-.3)); KP.fingers(rig,'Left',.45)
    def f(t,up):
        k=up; k=k+.05*math.sin(min(1,max(0,(up-.6)/.4))*pi); b0=rig.pose.bones[P+'Spine1']; b0.rotation_mode='QUATERNION'; from mathutils import Quaternion as Q_; b0.rotation_quaternion=Q_((0,0,1),-.075*up+.012*math.sin(t*1.1))@Q_((0,1,0),.10*up); vl.update(); w=(-.30-.27*k,y-.13-.13*k,z-.53+.57*k); CP.ik(rig,'Right',w,(-.55-.1*k,y+.10,z-.28-.25*k)); CP.aim(rig,P+'RightHand',(-.12-.62*k,-.45,-.85+.55*k)); KP.fingers(rig,'Right',1.25)
        b=rig.pose.bones; b[P+'Head'].rotation_mode='QUATERNION'; from mathutils import Quaternion; b[P+'Head'].rotation_quaternion=Quaternion((0,1,0),.10*math.sin(t*.7)); vl.update(); kp.matrix_world=rig.matrix_world@H.matrix@off
        hd=b[P+'RightHandMiddle1']; p=rig.matrix_world@((hd.head+hd.tail)/2); lt.scale=(1.25,)*3; sw=.32*math.sin(up*pi*1.0)+.10*math.sin(t*4.2)*(.4+up); R=Matrix.Rotation(.10*math.sin(t*2.6)+sw*.5,4,'X')@Matrix.Rotation(sw,4,'Y')@Matrix.Rotation(.05*math.sin(t*2.1),4,'Y'); lt.matrix_world=Matrix.Translation(p+Vector((0,0,-.012)))@R@Matrix.Translation((0,0,-.287*1.25))@Matrix.Scale(1.25,4); l.data.energy=light*(1+.07*math.sin(t*9.1)+.05*math.sin(t*15.7))
    return f
# ---------------------------------------------------------------- more people, always as shapes against the light
def person(c,tag,scale=.95,head=1.,wrap=True,dress=True,cap=False):
    """a standing figure from the same base body: long skirt and headwrap, or a coat and bare head. Returns (rig, pose fn helpers)"""
    import keeper as KP
    before=set(bpy.data.objects); r=KP.make(c); rig=r['rig']; P=KP.P; new=[o for o in bpy.data.objects if o not in before]
    for o in list(new):
        n=o.name.split('.')[0]
        if n in('cap','cuff','scarf','btn','belt','KLIGHT','LANTERN','kflame') or n.startswith('Lantern') or (dress and n in('collar','trousers')): new.remove(o); bpy.data.objects.remove(o)
    for o in new:
        for m in list(o.modifiers):
            if m.type in('CLOTH','COLLISION'): o.modifiers.remove(m)
        o.name=tag+'_'+o.name
    vl=bpy.context.view_layer; vl.update(); body=r['body']; g=[v.co for v in body.data.vertices]; top=max(v.z for v in g); hv=[v for v in g if v.z>top-.12]; cy=(min(v.y for v in hv)+max(v.y for v in hv))/2
    H=rig.pose.bones[P+'Head']; ex=[]
    if dress:
        z0=.98; sk=tex(tag+'sk','rough_linen',.5,tint=(.34,.30,.30,1) if scale>.8 else (.45,.40,.34,1),val=.6,nstr=1.4); V=[];F=[]; n=72; m=16
        for j in range(m+1):
            q=j/m; z=z0-(z0-.03)*q; 
            for i in range(n): a=2*pi*i/n; rr=.150+.21*q**.8+.022*q*math.sin(a*9+1.3*math.sin(a*2))+.010*q*math.sin(a*17); V.append((rr*1.06*math.cos(a),cy*.4+rr*.92*math.sin(a),z))
        for j in range(m):
            for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        o=me(tag+'_skirt',V,F,sk,True,c); o.parent=rig; o.modifiers.new('ss','SUBSURF').render_levels=1
        ap=E.lathe(tag+'_sh',[(.0,.02),(.10,.02),(.205,-.10),(.235,-.24),(.20,-.36),(.16,-.42)],64,sk,c); ap.scale=(1.05,.80,1); ap.location=(0,cy*.5,top-.27); ap.parent=rig
    if wrap:
        w=tex(tag+'wr','rough_linen',.25,tint=(.75,.66,.52,1),val=.8,nstr=1.6); e=empty(tag+'WR',c); 
        a=E.lathe(tag+'w1',[(.092,-.062),(.108,-.03),(.116,.015),(.110,.060),(.080,.098),(.035,.112),(.0,.114)],48,w,c); a.scale=(.86,1.08,1); a.parent=e
        for k_,(x,y,z,s) in enumerate(((0,.112,.0,.036),(.030,.120,-.028,.026),(-.030,.122,-.034,.026))): bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=s,location=(x,y,z)); q=bpy.context.object; q.data.materials.append(w.m); q.parent=e; q.scale=(1,.8,1.25)
        ex.append((e,H.bone.matrix_local.inverted()@Matrix.Translation((0,cy,top-.092))))
    if cap:      # a sailor's soft wool cap
        w=tex(tag+'cp','rough_linen',.18,tint=(.10,.11,.14,1),val=.5,nstr=1.8); e=empty(tag+'CP',c); a=E.lathe(tag+'c1',[(.094,-.020),(.104,-.012),(.107,.012),(.103,.022),(.112,.050),(.104,.088),(.068,.116),(.0,.124)],48,w,c); a.scale=(.90,1.10,1); a.parent=e; ex.append((e,H.bone.matrix_local.inverted()@Matrix.Translation((0,cy,top-.088))@Matrix.Rotation(-.16,4,'X')))
    rig.scale=(scale,)*3; b=rig.pose.bones[P+'Head']; b.scale=(head,)*3
    def settle():
        vl.update()
        for e,off in ex: e.matrix_world=rig.matrix_world@H.matrix@off
    z=rig.pose.bones[P+'LeftArm'].head.z; y=rig.pose.bones[P+'LeftArm'].head.y
    return dict(rig=rig,settle=settle,z=z,y=y,P=P,KP=KP,top=top,cy=cy)
def arm(p,s,w,e,hand=(0,-.1,-1),curl=.35): CP.ik(p['rig'],s,w,e); CP.aim(p['rig'],p['P']+s+'Hand',hand); p['KP'].fingers(p['rig'],s,curl)
def down(p,s): k=1 if s=='Left' else -1; arm(p,s,(k*.25,p['y']-.03,p['z']-.55),(k*.42,p['y']+.2,p['z']-.3),(k*.05,-.1,-1))
# ---------------------------------------------------------------- the dome in Washington, simplified, all turned and arrayed
def grime(k,sc,amt):
    """rain streaks and soot: noise stretched down the wall, multiplied into the paint"""
    tc=k.a('ShaderNodeTexCoord'); mp=k.a('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sc[1],sc[1],sc[0]*.25); g=k.a('ShaderNodeNewGeometry'); k.c(g.outputs['Position'],mp.inputs[0]); z=k.a('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=1.; z.inputs['Detail'].default_value=9; z.inputs['Roughness'].default_value=.68; k.c(mp.outputs[0],z.inputs[0])
    z2=k.a('ShaderNodeTexNoise'); z2.inputs['Scale'].default_value=sc[0]*1.3; z2.inputs['Detail'].default_value=6; k.c(g.outputs['Position'],z2.inputs[0]); f=k.math('MULTIPLY',k.rng(z.outputs[0],.47,.66),k.rng(z2.outputs[0],.38,.60)); l=k.b.inputs['Base Color'].links[0].from_socket; k.c(k.mix(k.math('MULTIPLY',f,amt),l,(.13,.095,.065,1)),k.b.inputs['Base Color'])
def stonework(k):
    """cut blocks: joints around the drum (angle) and up the wall, each block its own shade"""
    g=k.a('ShaderNodeNewGeometry'); sx=k.a('ShaderNodeSeparateXYZ'); k.c(g.outputs['Position'],sx.inputs[0]); an=k.math('MULTIPLY',k.math('ARCTAN2',sx.outputs[1],sx.outputs[0]),17.5); cb=k.a('ShaderNodeCombineXYZ'); k.c(an,cb.inputs[0]); k.c(sx.outputs[2],cb.inputs[1])
    br=k.a('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1.; br.inputs['Brick Width'].default_value=1.7; br.inputs['Row Height'].default_value=.82; br.inputs['Mortar Size'].default_value=.035; br.inputs['Mortar Smooth'].default_value=.3; br.inputs['Color1'].default_value=(1,1,1,1); br.inputs['Color2'].default_value=(.82,.80,.77,1); br.inputs['Mortar'].default_value=(.34,.30,.26,1); k.c(cb.outputs[0],br.inputs['Vector'])
    l=k.b.inputs['Base Color'].links[0].from_socket; k.c(k.mix(.85,l,br.outputs['Color'],'MULTIPLY'),k.b.inputs['Base Color']); n0=k.b.inputs['Normal'].links; bm=k.a('ShaderNodeBump'); bm.inputs['Strength'].default_value=.8; bm.inputs['Distance'].default_value=.06; bm.invert=True; k.c(br.outputs['Fac'],bm.inputs['Height'])
    if n0: k.c(n0[0].from_socket,bm.inputs['Normal'])
    k.c(bm.outputs[0],k.b.inputs['Normal'])
def capitol_detail(c,w,d):
    """what the eye looks for on the dome: hooded windows with glazing bars, dentils under every cornice, balustrades, capitals and bases, stepped panels between the ribs"""
    from math import cos,sin
    def ring(n,r,z,sz,off=0.,m=w,bev=.02,nm='rg'):
        for i in range(n): a=2*pi*(i+off)/n; box(nm,sz,(r*cos(a),r*sin(a),z),m,c,(0,0,a),bev=bev)
    ring(120,20.95,17.15,(.55,.42,.42)); ring(108,17.55,25.75,(.45,.40,.38)); ring(120,24.05,6.75,(.5,.55,.45))          # dentils
    for r,z,n in((20.6,19.6,144),(17.35,27.2,120)):                                                                        # balustrades
        ring(n,r,z+.55,(.20,.20,1.0),bev=.05); lathe('brl',[(r-.22,z+1.05),(r+.22,z+1.05),(r+.22,z+1.28),(r-.22,z+1.28)],144,w,c); ring(18,r,z+.7,(.55,.55,1.5),bev=.04)
    ring(36,19.8,9.35,(1.5,1.5,.30),.5); ring(36,19.8,17.35,(1.45,1.45,.34),.5); ring(36,19.8,16.85,(1.15,1.15,.50),.5,bev=.12)  # bases and capitals
    for i in range(36):
        a=2*pi*(i+.5)/36; e=(cos(a),sin(a)); T_=lambda dr,dt,z:((17.25+dr)*e[0]-dt*e[1],(17.25+dr)*e[1]+dt*e[0],z)
        for dt in(-.82,.82): box('jm',(.45,.22,4.9),T_(.08,dt,13.2),w,c,(0,0,a),bev=.03)
        box('sl',(.7,2.1,.24),T_(.15,0,10.75),w,c,(0,0,a),bev=.03); box('hd',(.75,2.2,.28),T_(.15,0,15.75),w,c,(0,0,a),bev=.03)
        for s_ in(-1,1): box('pd',(.5,1.25,.20),T_(.18,s_*.55,16.12),w,c,(-s_*.42 if 0 else 0,0,a),bev=.03)
        for z in(11.9,13.2,14.5): box('mz',(.14,1.4,.10),T_(.20,0,z),w,c,(0,0,a),bev=0)
        box('mv',(.14,.10,4.6),T_(.20,0,13.2),w,c,(0,0,a),bev=0)
        a=2*pi*i/36; e=(cos(a),sin(a)); T2=lambda dr,dt,z:((16.95+dr)*e[0]-dt*e[1],(16.95+dr)*e[1]+dt*e[0],z)
        for dt in(-.76,.76): box('j2',(.4,.18,3.7),T2(.08,dt,22.6),w,c,(0,0,a),bev=.02)
        box('h2',(.6,1.9,.24),T2(.12,0,24.55),w,c,(0,0,a),bev=.02); box('s2',(.6,1.9,.20),T2(.12,0,20.75),w,c,(0,0,a),bev=.02)
        for z in(21.7,22.6,23.5): box('m2',(.14,1.3,.09),T2(.20,0,z),w,c,(0,0,a),bev=0)
    R=lambda q:(16.2*cos(q*pi/2*.86)**.92, 27.2+16.8*sin(q*pi/2*.86))
    for q in np.linspace(.07,.88,9):                                                                                       # stepped courses on the shell
        r_,z=R(q); lathe('crs',[(r_-.05,z-.11),(r_+.17,z-.11),(r_+.17,z+.08),(r_-.05,z+.13)],144,w,c)
    for q0,q1 in((.10,.27),(.32,.50),(.55,.71)):                                                                           # sunk panels between the ribs, read as frames
        for i in range(36):
            a0=2*pi*(i+.5)/36
            for f in(.24,.76):
                a=a0+2*pi/36*f; tube('pn',[((R(q)[0]+.06)*cos(a),(R(q)[0]+.06)*sin(a),R(q)[1]) for q in np.linspace(q0,q1,5)],.09,w,c,res=1)
def capitol(c):
    w=tex('cw','painted_plaster_wall',4.,tint=(1,.97,.92,1),sat=.15,val=1.45,big=.05,nstr=1.8); stonework(w); grime(w,(.20,.9),.58); d=flat('cd',(.010,.012,.016),.35); G=[]
    def L(pr,seg=144): o=lathe('cap',pr,seg,w,c,ang=25); return o
    L([(24,0),(24,2),(23,2.2),(23,7.),(24,7.4),(24,8.4),(20.6,8.4),(20.6,9.2)]); L([(17.2,9.2),(17.2,17.6),(20.9,17.6),(21.3,18.2),(21.3,19.2),(20.9,19.6),(18.0,19.6)])
    for i in range(36):
        a=2*pi*(i+.5)/36; k=lathe('ccol',[(.62,0),(.62,.35),(.50,.5),(.48,1.6),(.42,7.2),(.52,7.4),(.60,7.9),(.60,8.4),(0,8.4)],20,w,c); k.location=(19.8*math.cos(a),19.8*math.sin(a),9.2)
        q=box('cwin',(.3,1.35,4.6),(17.25*math.cos(a),17.25*math.sin(a),13.2),d,c,(0,0,a),bev=0); 
    L([(16.9,19.6),(16.9,25.8),(17.7,26.2),(17.7,27.),(16.7,27.2)])
    for i in range(36):
        a=2*pi*(i+.5)/36; box('cp2',(.5,.75,6.),(17.0*math.cos(a),17.0*math.sin(a),22.7),w,c,(0,0,a),bev=.04)
        a=2*pi*i/36; box('cw2',(.3,1.25,3.4),(16.95*math.cos(a),16.95*math.sin(a),22.6),d,c,(0,0,a),bev=0)
    R=lambda q:(16.2*math.cos(q*pi/2*.86)**.92+.0, 27.2+16.8*math.sin(q*pi/2*.86)); pr=[R(q) for q in np.linspace(0,1,40)]; L(pr)
    for i in range(36):
        a=2*pi*(i+.5)/36; tube('rib',[((r_+.10)*math.cos(a),(r_+.10)*math.sin(a),z) for r_,z in pr[::3]],.30,w,c,res=2)
    for i in range(18):
        a=2*pi*(i+.0)/18
        for z,s in((.16,1.5),(.40,1.2),(.62,.85)): r_,zz=R(z); o=lathe('ocl',[(.0,.02),(s*.55,.02),(s*.55,.22),(s*.80,.22),(s*.80,-.1)],20,w,c); o.location=(r_*math.cos(a),r_*math.sin(a),zz); o.rotation_euler=(0,pi/2-z*pi/2*.86*1.0,a); 
    r1,z1=pr[-1]; L([(r1+.6,z1-.2),(r1+.6,z1+.5),(3.1,z1+.6),(3.1,z1+1.2)]); 
    for i in range(12): a=2*pi*i/12; k=lathe('tcol',[(.24,0),(.20,.2),(.18,4.2),(.26,4.5),(0,4.5)],14,w,c); k.location=(2.6*math.cos(a),2.6*math.sin(a),z1+1.2)
    L([(1.7,z1+1.2),(1.7,z1+5.7),(3.0,z1+5.7),(3.1,z1+6.3),(2.3,z1+6.7),(1.6,z1+8.2),(.9,z1+9.2),(.75,z1+10.),(1.0,z1+10.2),(1.0,z1+10.5),(.0,z1+10.5)],96)
    st=flat('stt',(.05,.055,.05),.5); lathe('fig',[(.62,0),(.55,.4),(.62,1.6),(.70,2.6),(.62,3.3),(.30,3.7),(.26,3.9),(.34,4.15),(.30,4.5),(.12,4.8),(.0,5.0)],28,st,c).location=(0,0,z1+10.5)
    capitol_detail(c,w,d)
    # the wings
    for s in(1,-1):
        box('wg',(60,26,15),(s*50,2,-2),w,c,bev=.1); box('wc',(61,27,1.2),(s*50,2,5.8),w,c,bev=.1); box('wb',(60,26,1.2),(s*50,2,7.),w,c,bev=.1)
        for i in range(17): k=lathe('wcol',[(.75,0),(.62,.5),(.56,9),(.75,9.6),(0,9.6)],18,w,c); k.location=(s*(23+i*3.4),-12.6,-4.6); box('ww',(1.5,.3,4.6),(s*(24.7+i*3.4),-11.,-.6),d,c,bev=0)
    box('ctr',(52,34,15),(0,2,-7),w,c,bev=.1); return True

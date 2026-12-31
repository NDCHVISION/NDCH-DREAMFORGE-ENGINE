"""Every shot: build(c)->state, anim(state,cam,t,u) with t seconds into the shot, u 0..1. python shots.py still NAME u [w spp] | render NAME f0 f1 out w spp"""
import bpy,sys,math,os,json,time,random
import numpy as np
from mathutils import Vector,Matrix
import ext as E,kit as K,sets as T,captain as CP
from kit import lamp,aimq,empty,pi
FPS=24
sm=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def eo(x,p=2.2): x=min(1,max(0,x)); return 1-(1-x)**p
def lp(a,b,k): return tuple(p+(q-p)*k for p,q in zip(a,b))
def put(cam,p,tg,lens=None,roll=0.):
    cam.location=p; aimq(cam,tg); 
    if roll: cam.rotation_euler=(cam.rotation_euler.to_matrix()@Matrix.Rotation(math.radians(roll),3,'Z')).to_euler()
    if lens: cam.data.lens=lens
    bpy.context.view_layer.update()
def dof(cam,d,f): cam.data.dof.use_dof=True; cam.data.dof.focus_distance=d; cam.data.dof.aperture_fstop=f
W=lambda:E.coll('W')
R={}
def shot(name,ex=0.,fog=None,spp=1.,amb=None):
    def d(cls): cls.ex=ex; cls.fog=fog; cls.k=spp; R[name]=cls; return cls
    return d
# ---- sea shots share this
class Sea:
    az,el=35,17; Hs=.42; lpk=15.; v=4.; h=0.; kind='night'; detail=True
    def build(s):
        s.c=W(); s.D=K.sky(s.kind,s.az,s.el); s.S=K.steamer(s.c,s.detail); s.o=K.build_sea(s.c); s.extra()
    def extra(s): pass
    def ship(s,t): return (s.v*t*math.cos(s.h),s.v*t*math.sin(s.h))
    def fr(s,cam,t,u):
        x,y=s.ship(t); K.setship(s.S,x,y,s.h,t+3,s.v,s.Hs,s.lpk); s.cam(cam,t,u,x,y); K.sea(s.o,cam,t+3,s.Hs,s.lpk,(x,y,s.h,s.v),fov=2*math.atan(18*9/16/cam.data.lens)*1.0+.25)
@shot('h1',ex=1.55)
class H1:
    """the hook: silhouette, arms folded, brim comes up a little as we pull in"""
    def build(s):
        s.c=W(); K.sky('night',98,9); s.o=K.build_sea(s.c); s.P=T.pilothouse(s.c); s.o.location=(0,0,-6.4); lamp('AREA',(-2.6,-1.4,3.4),(0,.2,1.5),26,(.55,.72,1.),1.2); lamp('AREA',(.55,1.9,2.2),(.1,.3,1.6),34,(1.,.52,.2),.35,'RIM'); lamp('AREA',(0,-2.6,.4),(0,.3,1.5),2.2,(.6,.75,1.),1.5); lamp('AREA',(-1.15,-.55,1.22),(.0,.10,1.06),1.5,(1.,.62,.30),.22); lamp('AREA',(1.3,.9,2.0),(.25,.3,1.35),20,(1.,.56,.24),.18); lamp('AREA',(-1.25,.75,1.75),(-.15,.2,1.2),9,(.50,.68,1.),.18); lamp('AREA',(-1.5,.10,2.1),(0,.1,1.2),1.6,(.60,.76,1.),.14)
    d0=(.30,-1.72,1.33); d1=(.06,-1.12,1.47)
    def fr(s,cam,t,u):
        k=eo(u,1.8); p=lp(s.d0,s.d1,k); put(cam,(p[0],p[1],p[2]+.006*math.sin(t*1.7)),(.07,.3,1.53),36,.5*math.sin(t*1.1)); dof(cam,(Vector(p)-Vector((.08,.2,1.6))).length,2.8)
        CP.nod(s.P['cap'],s.nod(t,u),2,.004*math.sin(t*1.6)); s.P['wheel'].rotation_euler=(0,.10*math.sin(t*.8),0); s.P['lan'].rotation_euler=(.03*math.sin(t*1.9),.09*math.sin(t*1.35+.6),0); T.flicker(s.P['ll'],34,t); K.sea(s.o,cam,t,.4,15.,fov=1.) if False else None
    def nod(s,t,u): return 13-11*sm((t-.35)/1.3)
@shot('h2',ex=2.5,fog=(.0011,(.010,.017,.031)))
class H2(Sea):
    """wide: she comes past us, guns on deck, moon path"""
    az,el=113,21; v=5.4
    def ship(s,t): return (-30+s.v*t,0)
    def cam(s,cam,t,u,x,y): put(cam,(11.5-1.2*u,-19.5,2.0+.10*math.sin(t*1.3)),(x+13-2.*u,0,7.2),23,.7*math.sin(t*.9))
@shot('coins',ex=.5,spp=1.2)
class Coins:
    def build(s): s.c=W(); s.S=T.coins(s.c); lamp('AREA',(-.1,.9,.9),(0,0,0),2.2,(.5,.68,1.),.7); lamp('AREA',(.7,-.2,.5),(0,0,0),1.2,(1.,.6,.3),.4)
    t0=2.6
    def fr(s,cam,t,u):
        k=t-s.t0; x0=-.108
        if k<-.55: T.coins_at(s.S,x0,.40)
        elif k<0: T.coins_at(s.S,x0,.10*(1-sm((k+.55)/.5))**1.5+.0011*(k<-.05))
        else: T.coins_at(s.S,x0+.80*(sm(k/1.35)**1.15),0.)
        w=sm((k-.75)/1.7); a=lp((-.400,.05,.300),(-.375,.02,.270),sm(t/s.t0)); p=lp(a,(-.300,.035,.105),w); g=lp((-.015,0,0),(-.140,0,.0),w); put(cam,p,g,38); dof(cam,(Vector(p)-Vector(lp((-.06,0,0),(-.15,0,0),w))).length,5.-2.2*w); T.flicker(s.S['l'],7,t)
@shot('tray',ex=1.6,spp=1.2)
class Tray:
    def build(s): s.c=W(); s.S=T.tray(s.c); lamp('AREA',(-.1,.9,.9),(0,0,0),2.2,(.5,.68,1.),.7); lamp('AREA',(.7,-.2,.5),(0,0,0),1.2,(1.,.6,.3),.4)
    t0=3.4; 
    def fr(s,cam,t,u):
        for i,o in enumerate(s.S['C']):
            q=t-(s.t0+i*.05); z=o['z0']+max(0,.30-4.9*max(q,0)**2) if q>-.0 else 9; b=max(0,q-.247); z+=.004*abs(math.sin(b*38))*math.exp(-b*16) if q>.247 else 0
            o.location=(-.0915+o['dx'],.028+o['dy'],z); o.rotation_euler=(0,0,o['r0'])
        a=sm(t/2.2); b=sm((t-s.t0-.35)/2.2); p=lp(lp((.03,-.37,.13),(.02,-.47,.30),a),(.05,-.40,.25),b); g=lp(lp((.018,-.095,.0),(.0,-.025,.01),a),(.0,-.012,.015),b); put(cam,p,g,38); dof(cam,(Vector(p)-Vector(g)).length,4.); T.flicker(s.S['l'],7,t)
class Wall:
    hat=True; man=False; sun=False
    def build(s): s.c=W(); s.S=T.wall(s.c,s.hat,s.man,s.sun); s.more()
    def more(s): lamp('AREA',(1.6,-1.6,2.8),(0,0,1.6),5,(.45,.62,1.),1.)
    def swing(s,t,a=.30,w=2.3,ph=0.): s.S['lan'].rotation_euler=(.05*math.sin(t*w*.93),a*math.sin(t*w+ph),0); T.flicker(s.S['ll'],s.e,t)
    e=26
@shot('shadow',ex=1.45)
class Shadow(Wall):
    """the captain's stance, thrown on the planks"""
    hat=False; man=True; e=5
    def more(s):
        s.S['cap']['rig'].location=(-.25,-2.6,.12); s.S['cap']['rig'].rotation_euler=(0,0,math.radians(58)); s.S['lan'].location=(1.9,-2.2,2.7); s.l=lamp('SPOT',(-.42,-6.2,1.35),(-.1,0,1.72),900,(1.,.60,.27),.035,'SP',30,.35); lamp('AREA',(1.6,-1.2,2.8),(0,0,1.6),3,(.45,.62,1.),1.)
        for n in('peg','rail'): 
            for o in [o for o in bpy.data.objects if o.name.startswith(n)]: bpy.data.objects.remove(o)
    def fr(s,cam,t,u): CP.nod(s.S['cap'],7+5*sm((t-.5)/.7),-8+16*u,.003*math.sin(t*1.6)); s.l.location.x=-.42+.10*math.sin(t*1.4); s.l.data.energy=900*(1+.06*math.sin(t*11)+.04*math.sin(t*17)); put(cam,(.55-.14*u,-2.25+.2*u,1.62),(.10,0,1.70),32,-1.2)
@shot('whistle',ex=.4,spp=1.)
class Whistle:
    tb=.35; dur=1.2
    def build(s): s.c=W(); K.sky('night',95,16); s.S=T.whistle(s.c); lamp('SPOT',(-.9,2.6,.9),(0,0,.9),620,(.62,.80,1.),.12,'BK',50,.6); lamp('AREA',(1.1,-.9,.4),(0,0,.4),12,(1.,.55,.22),.4); lamp('AREA',(-1.2,-.6,1.2),(0,0,.4),4,(.5,.7,1.),.6)
    def fr(s,cam,t,u):
        q=t-s.tb; g=26*sm(q/.05)*(1-.96*sm((q-s.dur)/.7)); T.steam(s.S,max(q,0.),g if q>0 else 0.); o=bpy.data.objects['lev']; o.rotation_euler=(0,.10-.30*sm((q+.10)/.10)*(1-sm((q-s.dur)/.15)),0); shk=.004*math.sin(t*71)*(1 if 0<q<s.dur else 0); put(cam,(.62-.10*u+shk,-1.55+.25*u,.10),(.0,0,.62+.12*u),30,1.)
@shot('hat',ex=1.6)
class Hat(Wall):
    def fr(s,cam,t,u): s.swing(t,.34,2.2,-.9); put(cam,lp((.42,-1.35,1.40),(.20,-.86,1.50),eo(u)),(0,0,1.60),38,1.5*(1-u)); dof(cam,(cam.location-Vector((0,-.1,1.6))).length,3.2)
@shot('peg',ex=1.9)
class Peg(Wall):
    hat=False
    def fr(s,cam,t,u): s.swing(t,.40,2.2,.4); put(cam,lp((.20,-.86,1.50),(.06,-.62,1.60),sm(u)),(0,0,1.66),38); dof(cam,(cam.location-Vector((0,-.1,1.72))).length,3.2)
@shot('wharf',ex=2.8,fog=(.0014,(.013,.021,.038)))
class Wharf(Sea):
    """she slides out between the piles, city behind"""
    az,el=150,14; v=2.1; Hs=.22; lpk=9.
    def ship(s,t): return (-16+s.v*t,0)
    def extra(s):
        r=random.Random(2); p=E.tex('pile','dark_wooden_planks',1.2,tint=(.55,.5,.46,1)); d=E.flat('city',(.010,.012,.016),.9); g=E.N('cw'); g.b.inputs['Emission Color'].default_value=(1,.55,.2,1); g.b.inputs['Emission Strength'].default_value=1.6
        for x,y in((11.6,-10.6),(4.9,-9.6),(1.2,-11.)): 
            for q in range(3): o=E.lathe('pl',[(.0,4.2+r.random()*.5),(.17,4.1),(.19,3.9),(.21,-3)],20,p,s.c); o.location=(x+(-.2,.25,0)[q],y+(0,.08,.38)[q],0); o.rotation_euler=(r.uniform(-.05,.05),r.uniform(-.05,.05),0)
            E.tube('rp',[(x+.44*math.cos(a),y+.12+.44*math.sin(a),3.1+.0065*i) for i,a in enumerate(np.linspace(0,18,90))],.035,E.flat('rpe',(.16,.12,.07),.9),s.c,res=3)
        x=-160
        while x<150:
            w=r.uniform(9,20); h=r.uniform(8,15); E.box('b',(w,14,h),(x+w/2,95+r.uniform(-6,10),h/2),d,s.c,bev=0)
            if r.random()<.6: E.me('rf',[(x,85,h),(x+w,85,h),(x+w,105,h),(x,105,h),(x,95,h+4),(x+w,95,h+4)],[(0,1,5,4),(3,4,5,2),(0,4,3),(1,2,5)],d,False,s.c)
            for _ in range(int(r.random()*2.4)): E.box('lw',(.8,.1,1.2),(x+r.uniform(1,w-1),86.5,r.uniform(3,h-2)),g,s.c,bev=0)
            x+=w+r.uniform(-1,3)
        for sx,H in((34,52),(-58,40)): E.lathe('sp',[(3.2,0),(3.2,H*.45),(2.5,H*.46),(2.5,H*.62),(1.9,H*.63),(1.9,H*.74),(.05,H),(.0,H)],8,d,s.c,False).location=(sx,100,0)
    def cam(s,cam,t,u,x,y): put(cam,(9.-1.*u,-20.5,2.3+.03*math.sin(t)),(3.5+x*.35+3,0,5.0),25)
@shot('below',ex=1.7,spp=1.4)
class Below:
    """under the deck: the families, dark against one lantern, close together"""
    def build(s):
        s.c=c=W(); w=E.tex('hw','dark_wooden_planks',1.5,tint=(.80,.62,.48,1),nstr=1.4); f=E.tex('hf','weathered_planks',1.9,tint=(.52,.42,.35,1),nstr=1.3); b=E.tex('hb','dark_wooden_planks',.8,tint=(.50,.38,.30,1)); r=random.Random(3)
        T.box('fl',(9,9,.1),(0,1,-.05),f,c)
        for i in range(12): T.box('bk',(9,.08,.235),(0,3.9+r.uniform(-.012,.012),.12+.245*i),w,c,bev=.008)
        for x in(-3.0,-1.55,0.,1.55,3.0): T.box('rb',(.17,.20,2.6),(x,3.78,1.2),b,c,bev=.02)
        for y in(-1.,.35,1.7,3.05): T.box('dbm',(9,.19,.24),(0,y,2.36),b,c,bev=.02)
        for sx in(-1,1): T.box('dk',(4.,9,.08),(sx*2.55,1,2.52),f,c); T.box('sd',(.1,9,3),(sx*2.9,1,1.2),w,c)
        T.box('dk',(1.2,4.6,.08),(0,-1.2,2.52),f,c); T.box('dk',(1.2,2.6,.08),(0,4.0,2.52),f,c)
        for x in(-2.35,2.4): 
            for k,(dy,z) in enumerate(((0,0),(.1,.62))): o=E.lathe('kg',[(0,0),(.21,0),(.255,.18),(.27,.31),(.255,.44),(.21,.62),(0,.62)],40,b,c); o.location=(x+.05*k,3.1+dy,z)
        s.top,s.l=T.hang_lantern(c,(.16,2.75,2.24),95,'HL',1.5,.34)
        lamp('AREA',(-2.6,3.2,1.6),(0,1.6,1.2),3,(1.,.50,.20),.5); lamp('AREA',(0,-2.4,1.9),(0,1.2,1.2),.12,(.45,.62,1.),1.6)
        s.P=[]; L=[('A',.95,1.,True,True,(-.46,1.62),16),('B',.60,1.24,False,True,(-.10,1.46),-6),('C',1.0,1.,False,False,(-1.02,2.02),28),('D',.93,1.,True,True,(.74,1.66),-20),('E',.70,1.18,True,True,(.38,1.48),-8),('F',1.01,1.,False,False,(1.26,2.05),-34),('G',.52,1.30,False,True,(-.80,1.36),12)]
        for n,sc,hd,wr,dr,(x,y),a in L:
            p=T.person(E.coll('Q'+n),n,sc,hd,wr,dr,not dr); g=p['rig']; g.location=(x,y,0); g.rotation_euler=(0,0,math.pi+math.radians(a)); p['n']=n; s.P.append(p)
        by={p['n']:p for p in s.P}
        for p in s.P: T.down(p,'Left'); T.down(p,'Right')
        y,z=by['A']['y'],by['A']['z']; T.arm(by['A'],'Right',(-.34,y-.10,z-.36),(-.40,y+.14,z-.34),(-.75,-.25,-.45),.35)
        y,z=by['D']['y'],by['D']['z']; T.arm(by['D'],'Left',(.34,y-.10,z-.30),(.40,y+.14,z-.30),(.75,-.25,-.45),.35)
        k=E.N('haze'); k.n.remove(k.b); v=k.a('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=.036; v.inputs['Anisotropy'].default_value=.45; k.c(v.outputs[0],k.o.inputs['Volume']); T.box('hz',(5.6,8,2.4),(0,.9,1.25),k,c,bev=0)
    def fr(s,cam,t,u):
        from mathutils import Quaternion as Q
        s.top.rotation_euler=(.03*math.sin(t*2.),.12*math.sin(t*1.8+.4),0); T.flicker(s.l,95,t)
        for i,p in enumerate(s.P):
            B=p['rig'].pose.bones; q=1+.018*math.sin(t*1.9+i); B[p['P']+'Spine2'].scale=(q,1,q); w_=t*(1.05+.13*i)+1.7*i
            for n_,k_ in(('Spine1',.026),('Spine2',.020)): e_=B[p['P']+n_]; e_.rotation_mode='QUATERNION'; e_.rotation_quaternion=Q((0,0,1),k_*math.sin(w_))@Q((1,0,0),.016*math.sin(w_*.8+1))
            h=B[p['P']+'Head']; h.rotation_mode='QUATERNION'; k=sm((t-.25-.09*i)/.9); h.rotation_quaternion=Q((0,1,0),(-.15,.1,-.3,.25,.2,.35,-.1)[i]*k)@Q((1,0,0),(-.16,-.34,-.10,-.14,-.26,-.10,-.36)[i]*k+.02*math.sin(w_)); p['settle']()
        put(cam,lp((.14,-1.55,1.16),(.08,-1.05,1.24),sm(u)),lp((.10,2.,1.30),(.12,2.,1.40),sm(u)),27,.5*math.sin(t*.9)); dof(cam,3.2,4.)
@shot('fort',ex=2.3,fog=(.0030,(.013,.021,.036)))
class Fort(Sea):
    """the wall goes by overhead, the ship small under it"""
    az,el=-128,24; v=4.6
    def ship(s,t): return (-30+s.v*t,-19)
    def extra(s): s.F=K.fort(s.c); s.F.location=(-46,0,0); s.w=T.sentry(E.coll('SN'),(4.,1.1,16.48),math.radians(20),120)
    def cam(s,cam,t,u,x,y): s.w(t,0); put(cam,(-33+3.4*t,-41,1.7+.1*math.sin(t)),(x+17,-6,10.6),20)
@shot('gun',ex=1.75,fog=(.0016,(.012,.020,.036)))
class Gun(Sea):
    """from inside the fort, over the barrel: she crosses the aim"""
    az,el=-90,12; v=4.8; detail=False
    def ship(s,t): return (-16+s.v*t,-50)
    def extra(s): g=E.coll('G'); s.G=T.casemate(g); r=empty('GR',g,(0,0,6.6)); [setattr(o,'parent',r) for o in g.objects if o.parent is None and o is not r]; lamp('AREA',(1.6,2.6,8.7),(0,.4,7.6),16,(1.,.52,.2),.5); lamp('POINT',(-1.9,1.4,8.2),None,9,(1.,.5,.2),.06); lamp('AREA',(.9,-2.6,9.6),(.0,-1.0,7.8),30,(.62,.78,1.),.5)
    def cam(s,cam,t,u,x,y): a=math.atan2(x+1.5,50)*.55; s.G['B'].rotation_euler=(-.075,0,a); put(cam,(-.62+.05*u,2.35-.25*u,8.62),(-.55,-10,7.72),24); dof(cam,9.,5.6)
@shot('low',ex=1.5)
class Low(H1):
    """brim goes down, he is the captain"""
    d0=(.16,-1.62,1.44); d1=(.05,-1.22,1.50)
    def fr(s,cam,t,u): H1.fr(s,cam,t,u); cam.data.lens=40; put(cam,cam.location,(.07,.3,1.44),38)
    def nod(s,t,u): return 2+15*sm((t-s.tn)/.7)
    tn=1.7
@shot('hold',ex=2.1,fog=(.0016,(.011,.018,.032)))
class Hold(Sea):
    """after the whistle: the ship small below, nobody moves"""
    az,el=-112,19; v=3.6
    def ship(s,t): return (-13+s.v*t,-34)
    def extra(s): s.F=K.fort(s.c); s.F.location=(-46,0,0); s.w=T.sentry(E.coll('SN'),(1.75,1.15,16.48),math.radians(-14),26)
    up=9.
    def cam(s,cam,t,u,x,y): s.w(t,sm((t-s.up)/.45)*(1-.0*u)); put(cam,(3.35-.25*u,4.6,18.55),(-.6,-14,12.6),25)
@shot('dawn',ex=-.25,fog=(.0006,(.40,.25,.15)))
class Dawn(Sea):
    """the bedsheet climbs the staff, the blockade ahead"""
    az,el=76,5.5; v=4.4; kind='dawn'; Hs=.36; td=0.
    def ship(s,t): return (s.v*t,0)
    def extra(s):
        s.U=T.clipper(s.c); s.U.location=(66,120,0); s.U.rotation_euler=(0,0,math.radians(196)); s.sh=np.load(E.ROOT+'/sheet.npz')['co']; n=s.sh.shape[1]; q=int(round(n**.5)); F=[(i*q+j,i*q+j+1,(i+1)*q+j+1,(i+1)*q+j) for i in range(q-1) for j in range(q-1)]
        k=E.tex('sheet','rough_linen',.7,tint=(1,.98,.95,1),sat=.2,val=1.5); k.b.inputs['Subsurface Weight'].default_value=.0; tr=k.a('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.95,.90,.80,1); mx=k.a('ShaderNodeMixShader'); mx.inputs[0].default_value=.55; k.b.inputs['Emission Color'].default_value=(.95,.72,.50,1); k.b.inputs['Emission Strength'].default_value=.22; k.c(k.b.outputs[0],mx.inputs[1]); k.c(tr.outputs[0],mx.inputs[2]); k.c(mx.outputs[0],k.o.inputs[0]); uv=k.a('ShaderNodeAttribute',attribute_name='cr'); b0=k.b.inputs['Normal'].links[0].from_node; b9=k.a('ShaderNodeBump'); b9.inputs['Strength'].default_value=.9; b9.inputs['Distance'].default_value=.035; k.c(uv.outputs['Fac'],b9.inputs['Height']); k.c(b9.outputs[0],b0.inputs['Normal']); dk=k.mix(k.math('MULTIPLY',k.math('SUBTRACT',1.,uv.outputs['Fac']),.22),k.col,(.45,.42,.38,1)); k.c(dk,k.b.inputs['Base Color']); k.c(dk,tr.inputs[0])
        s.Q=E.me('sheet',s.sh[0],F,k,True,s.c); ca=s.Q.data.attributes.new('cr','FLOAT','POINT'); g=lambda a,n:min(1,abs(((a*n)%1)-.0 if (a*n)%1<.5 else 1-(a*n)%1)*14); ca.data.foreach_set('value',[min(g(i/(q-1),4) if 0<i<q-1 else 0,g(j/(q-1),4) if 0<j<q-1 else 0) for i in range(q) for j in range(q)]); rp=E.flat('tie',(.34,.27,.17),.9); s.T=[]
        for w_ in(0,1):
            e=empty('TIE%d'%w_,s.c,(0,0,0),s.S); s.T.append(e)
            for a_ in range(3): o=E.tube('tk',[(.05*math.cos(x),.05*math.sin(x),.012*(a_-1)+.006*math.sin(x*2)) for x in np.linspace(0,6.28,20)],.014,rp,s.c,res=2); o.parent=e; o.location=(.03,-.02,0)
            for sx in(-1,1): o=E.tube('te',[(0,-.05,0),(-.07,-.07+.03*sx,-.06),(-.10+.03*sx,-.06+.05*sx,-.22)],.011,rp,s.c,res=2); o.parent=e; s.Q.parent=s.S; ss=s.Q.modifiers.new('s','SUBSURF'); ss.render_levels=1; ss.levels=0; s.hal=E.tube('hal',[(20.33,.05,2.4),(20.33,.05,10.3)],.012,E.flat('hl',(.3,.25,.18),.9),s.c,res=2); s.hal.parent=s.S
        for n in('PHL','FDL'): bpy.data.objects[n].data.energy*=.25
    def cam(s,cam,t,u,x,y):
        tt=(t-s.td+.25)*24*1.35; tt=5+4*math.sin(t*1.7) if tt<5 else tt; i=min(len(s.sh)-2,int(tt)); sq=s.sh[i]+(s.sh[i+1]-s.sh[i])*(tt-int(tt) if tt<len(s.sh)-2 else 0); s.Q.data.vertices.foreach_set('co',sq.astype(np.float32).ravel()); s.Q.data.update(); n_=int(round(s.sh.shape[1]**.5)); s.T[0].location=sq[0]; s.T[1].location=sq[(n_-1)*n_]; put(cam,lp((x+17.6,-7.6,3.6),(x+16.2,-9.2,6.0),sm(u)),lp((x+19.3,0,5.0),(x+20.6,0,8.5),sm(u*1.1)),23)
@shot('house',ex=-.30,fog=(.0060,(.34,.21,.12)))
class House:
    def build(s): s.c=W(); K.sky('dawn',-128,13); s.S=T.house(s.c); trees(s.c)
    t0=1.2
    def fr(s,cam,t,u): k=sm((t-s.t0)/1.6); s.S['D'].rotation_euler=(0,0,math.radians(96)*k); s.S['l'].data.energy=420*k; e=eo(u,1.7); put(cam,lp((1.5,-15.,1.7),(.35,-6.6,2.25),e),lp((0,3,5.0),(0,3,3.3),e),24)
def trees(c):
    """live oaks as dark masses either side"""
    m=E.N('leaf'); n=m; tc=n.a('ShaderNodeTexCoord'); z=n.a('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=2.2; z.inputs['Detail'].default_value=8; n.c(tc.outputs['Object'],z.inputs[0]); n.c(n.mix(n.rng(z.outputs[0],.4,.6),(.010,.016,.007,1),(.045,.055,.020,1)),n.b.inputs['Base Color']); n.b.inputs['Roughness'].default_value=.9; r=np.random.default_rng(4); bk=E.tex('bark','dark_wooden_planks',1.,tint=(.5,.45,.4,1))
    lf=E.me('lf',[(-.5,0,0),(0,-.16,.02),(.5,0,0),(0,.16,.02)],[(0,1,2,3)],m,False,c); lf.location=(0,0,-50); 
    for k,(x,y,h) in enumerate(((-13.5,-1.5,9.5),(13.8,-3.,10.5),(-16,9,12),(17,8,12))):
        V=[];F=[]
        for b in range(46):
            ce=np.array([x,y,h])+r.normal(0,1,3)*np.array([3.1,2.8,1.7]); nl=620; d=r.normal(0,1,(nl,3)); d/=np.linalg.norm(d,axis=1)[:,None]; p=ce+d*(1.35*r.random((nl,1))**.4)
            a=r.normal(0,1,(nl,3)); a/=np.linalg.norm(a,axis=1)[:,None]; q=np.cross(a,r.normal(0,1,(nl,3))); q/=np.linalg.norm(q,axis=1)[:,None]; s=r.uniform(.09,.17,(nl,1)); i0=len(V)*1
            V+=list(np.stack([p-a*s,p-q*s*.4,p+a*s,p+q*s*.4],1).reshape(-1,3)); F+=[(i0+4*i,i0+4*i+1,i0+4*i+2,i0+4*i+3) for i in range(nl)]
        E.me('oak',V,F,m,False,c); E.tube('tr',[(x,y,0),(x+.2,y,h*.35),(x-.3,y+.2,h*.7),(x,y,h)],.38,bk,c)
        for j in range(7): e=np.array([x,y,h])+r.normal(0,1,3)*np.array([2.8,2.4,1.]); E.tube('br',[(x+.1,y,h*(.35+.05*j)),tuple((np.array([x,y,h*.55])+e)/2+np.array([0,0,.5])),tuple(e)],.12,bk,c,res=3)
@shot('gold',ex=-.25,fog=(.0007,(.45,.28,.16)))
class Gold(Sea):
    """the steamer, small on a gold sea"""
    az,el=80,5.; v=4.; kind='dawn'; Hs=.34; detail=False
    def ship(s,t): return (-9+s.v*t,30)
    def cam(s,cam,t,u,x,y): put(cam,(0,-46,3.4+.05*math.sin(t)),(x*.5+2,30,7.5),40)
@shot('free',ex=.1)
class Free(Wall):
    """his own hall, his own peg, morning"""
    sun=True
    def more(s):
        lamp('SUN',(-3.2,-3.4,3.1),(0,0,1.6),6.5,(1.,.72,.42),.012,'S'); lamp('AREA',(2.5,-2.5,2.5),(0,0,1.6),14,(.70,.82,1.),2.); w=E.flat('mu',(.02,.02,.02),1.)
        # window bars and leaves between the sun and the wall
        s.G=[]; D=Vector((-3.2,-3.4,1.5)); b=empty('GOBO',s.c,tuple(D*.55+Vector((0,0,1.6)))); b.rotation_euler=(D).to_track_quat('Z','Y').to_euler()
        for x in(-.62,-.02,.58): o=E.box('mb',(.05,2.6,.02),(x,0,0),w,s.c,bev=0); o.parent=b
        for y in(-1.,-.45,.10,.65): o=E.box('mb',(1.5,.05,.02),(0,y,0),w,s.c,bev=0); o.parent=b
        for sx in(-1,1): o=E.box('mb',(2.,3.4,.02),(sx*1.66,0,0),w,s.c,bev=0); o.parent=b
        r=random.Random(3)
        for i in range(70):
            a=r.uniform(.05,.12); o=E.me('lv',[(-a,0,0),(0,-a*.32,0),(a,0,0),(0,a*.32,0)],[(0,1,2,3)],w,False,s.c); o.parent=b; o.location=(r.uniform(.05,.75),r.uniform(.2,1.2),-.35+r.uniform(-.1,.1)); o['p']=r.uniform(0,6); o['a']=r.uniform(0,6.28); s.G.append(o)
    def fr(s,cam,t,u):
        for o in s.G: o.rotation_euler=(.3*math.sin(t*1.3+o['p']),.3*math.cos(t*1.1+o['p']),o['a']+.18*math.sin(t*1.6+o['p']))
        put(cam,lp((.62,-1.55,1.46),(.06,-.98,1.52),sm(u)),(0,0,1.60),38); dof(cam,(cam.location-Vector((0,-.1,1.6))).length,3.2)
@shot('wharf2',ex=3.0,fog=(.0050,(.017,.026,.042)))
class Wharf2(Wharf):
    """alongside, close: paddle box and lit windows slide by the piles"""
    v=1.5
    def ship(s,t): return (7+s.v*t,0)
    def cam(s,cam,t,u,x,y): put(cam,(-4.5+.5*u,-17.5,1.7),(3.6+.5*u,0,5.2),24)
@shot('bow',ex=2.3,fog=(.0010,(.010,.017,.031)))
class Bow(Sea):
    """from the roof, over the guns, toward black water and the fort"""
    az,el=9,18; v=5.
    def extra(s): s.F=K.fort(s.c); s.F.location=(330,60,0)
    def cam(s,cam,t,u,x,y): M=Matrix.Translation(s.S.location)@s.S.rotation_euler.to_matrix().to_4x4(); put(cam,M@Vector(lp((8.6,-2.4,7.1),(10.2,-1.9,6.2),u)),M@Vector((26,.8,4.4)),24)
@shot('wide',ex=.75,fog=(.0006,(.36,.26,.20)))
class Wide(Dawn):
    """the hook's wide again, now in sunlight, the sheet flying"""
    az,el=-118,9.; v=4.4
    def ship(s,t): return (-25+s.v*t,0)
    def cam(s,cam,t,u,x,y):
        i=110+int(abs((t*24)%118-59)); s.Q.data.vertices.foreach_set('co',s.sh[i].astype(np.float32).ravel()); s.Q.data.update(); n_=int(round(s.sh.shape[1]**.5)); s.T[0].location=s.sh[i][0]; s.T[1].location=s.sh[i][(n_-1)*n_]; put(cam,(15.5-1.*u,-20.,2.1+.08*math.sin(t*1.3)),(x+15.5-1.*u,0,6.4),23)
@shot('house2',ex=.05,fog=(.0016,(.42,.30,.20)))
class House2(House):
    """under the columns, looking up"""
    def fr(s,cam,t,u): s.S['D'].rotation_euler=(0,0,math.radians(96)); s.S['l'].data.energy=420; put(cam,lp((-3.4,-2.6,.75),(-2.5,-3.0,.95),u),lp((.2,2.2,6.6),(.5,2.2,7.2),u),20,-2.)
@shot('don',ex=1.5)
class Don(Wall):
    """the peg is empty; on the planks, a man's shadow lifts the hat and puts it on"""
    hat=False; man=False; e=4; tl=1.15
    def more(s):
        s.p=T.person(E.coll('DON'),'D',1.,1.,False,False); r=s.p['rig']; r.location=(-.30,-2.6,.12); r.rotation_euler=(0,0,math.radians(66)); s.H=T.HT.make(s.c); s.S['lan'].location=(1.9,-2.2,2.7); s.l=lamp('SPOT',(-.42,-6.2,1.35),(-.1,0,1.72),900,(1.,.60,.27),.035,'SP',30,.35); lamp('AREA',(1.6,-1.2,2.8),(0,0,1.6),3,(.45,.62,1.),1.)
        for n in('peg','rail'):
            for o in [o for o in bpy.data.objects if o.name.startswith(n)]: o.location.x+=.44; o.location.z+=.42
        for o in [o for o in bpy.data.objects if o.name.startswith('peg') and abs(o.location.x-.44)>.05]: bpy.data.objects.remove(o)
        T.down(s.p,'Left')
    def fr(s,cam,t,u):
        p=s.p; k=sm((t-.05)/(s.tl-.05)); y,z=p['y'],p['z']; hz=p['top']-.092; a=Vector((-.10,y-.42,z-.10)); b=Vector((-.0,p['cy']-.004,hz)); m=a.lerp(b,k); m.z+=.13*math.sin(math.pi*min(1,k*1.0))*(1-k*.4); tilt=(1-k)*.55
        rel=sm((t-s.tl-.10)/.55); h=Matrix.Translation(m)@Matrix.Rotation(math.radians(9)+tilt*-.8,4,'X'); s.H.matrix_world=p['rig'].matrix_world@h
        g=h@Vector((-.205,-.03,-.006)); w=Vector((g.x-.045,g.y+.03,g.z-.085)); w=w.lerp(Vector((-.25,y-.05,z-.55)),rel); T.arm(p,'Right',w,(-.62,y+.02,z-.30-.1*(1-k)),lp((.30,-.15,.95),(-.05,-.1,-1),rel),1.0*(1-rel)+.35*rel); p['settle']()
        s.l.data.energy=900*(1+.06*math.sin(t*11)+.04*math.sin(t*17)); put(cam,(.55-.10*u,-2.25+.15*u,1.66),(.10,0,1.76),32,-1.2)
lerp_=lambda a,b,k:a+(b-a)*k
@shot('kin',ex=2.6,fog=(.0014,(.013,.021,.038)))
class Kin(Sea):
    """the families at the rail: a woman, a child under her hand, others beside them, the city going away"""
    az,el=100,13; v=3.2; Hs=.26; lpk=10.
    def extra(s):
        dz=1.36; s.P=[]; L=[('A',.94,1.,True,True,(13.2,1.05),-8),('B',.60,1.24,False,True,(13.62,1.18),6),('C',1.0,1.,False,False,(12.45,1.30),14),('E',.52,1.30,True,True,(14.22,1.42),-14),('F',.92,1.,True,True,(14.62,1.36),-6)]
        for n,sc,hd,wr,dr,(x,y),r in L:
            p=T.person(E.coll('K'+n),n,sc,hd,wr,dr,not dr); g=p['rig']; g.parent=s.S; g.location=(x,y,dz+.02); g.rotation_euler=(0,0,math.pi+math.radians(r)); p['n']=n; s.P.append(p)
        by={p['n']:p for p in s.P}
        for p in s.P: T.down(p,'Left'); T.down(p,'Right')
        y,z=by['A']['y'],by['A']['z']; T.arm(by['A'],'Left',(-.36,y-.16,z-.40),(-.50,y+.10,z-.42),(-.8,-.2,-.5),.4) if False else None
        # facing away: her right is camera right. the hand rests on the child's far shoulder
        T.arm(by['A'],'Right',(-.36,y-.10,z-.36),(-.40,y+.14,z-.34),(-.75,-.25,-.45),.35); y,z=by['F']['y'],by['F']['z']; T.arm(by['F'],'Left',(.34,y-.10,z-.40),(.40,y+.14,z-.36),(.75,-.25,-.45),.35)
        l=lamp('AREA',(11.2,.2,3.9),(13.6,1.2,2.6),8,(1.,.56,.24),.35,'WK'); l.parent=s.S; l=lamp('AREA',(16.2,4.6,5.2),(13.6,1.2,2.6),190,(.58,.76,1.),1.2,'RK'); l.parent=s.S; Wharf.extra(s)
        for o in [o for o in bpy.data.objects if o.name.split('.')[0] in('b','rf','lw','sp')]: o.scale.z*=.42; o.location.z*=.42
        for o in [o for o in bpy.data.objects if o.name.startswith('cannon_01_') and o.parent and o.parent.name.startswith('GUN') and o.parent.name in('GUN0','GUN1','GUN2')]: bpy.data.objects.remove(o)   # they stood where the families stand
        for o in [o for o in bpy.data.objects if o.name.startswith(('pl','rp'))]: bpy.data.objects.remove(o)
    def ship(s,t): return (-8+s.v*t,0)
    def cam(s,cam,t,u,x,y):
        for i,p in enumerate(s.P):
            from mathutils import Quaternion as Q; B=p['rig'].pose.bones; b=B[p['P']+'Spine2']; q=1+.018*math.sin(t*1.9+i); b.scale=(q,1,q); w_=t*(1.05+.13*i)+1.7*i
            for n_,k_ in(('Spine1',.030),('Spine2',.022)): e_=B[p['P']+n_]; e_.rotation_mode='QUATERNION'; e_.rotation_quaternion=Q((0,0,1),k_*math.sin(w_)+(.10*sm((t-.7)/1.1) if p['n']=='B' else 0)*.5)@Q((1,0,0),.018*math.sin(w_*.8+1))@Q((0,1,0),.035*math.sin(w_*.6))
            h=B[p['P']+'Head']; h.rotation_mode='QUATERNION'; h.rotation_quaternion=Q((0,1,0),(lerp_(.10,-.42,sm((t-.9)/1.0)),.55-.75*sm((t-.35)/1.1),lerp_(-.12,.38,sm((t-.2)/1.2)),.2+.4*sm((t-1.2)/1.),lerp_(-.25,.20,sm((t-.6)/1.3)))[i])@Q((1,0,0),(.14*sm((t-1.0)/.9),0,0,0,.10*sm((t-.5)/1.))[i]+.02*math.sin(w_)); p['settle']()
            if 'sk' not in p:
                o=next((o for o in bpy.data.objects if o.name.startswith(p['n']+'_skirt')),None); p['sk']=(o,np.array([v.co for v in o.data.vertices])) if o else None
            if p['sk']:
                o,v0=p['sk']; q_=np.clip((.98-v0[:,2])/.95,0,1)[:,None]**1.5; an=np.arctan2(v0[:,1],v0[:,0]); d_=np.stack([.050*np.sin(t*2.3+i+an*1.)+.018*np.sin(t*4.7+an*3),.030*np.sin(t*2.0+an*2+i),0*an],1); o.data.vertices.foreach_set('co',(v0+q_*(d_+np.array([-.045,0,0]))).astype(np.float32).ravel()); o.data.update()
        M=Matrix.Translation(s.S.location)@s.S.rotation_euler.to_matrix().to_4x4(); put(cam,M@Vector((13.15+.35*u,-2.9,2.05)),M@Vector((13.40+.12*u,1.4,2.62)),31)
@shot('dome',ex=-.18,fog=(.0022,(.36,.22,.13)))
class Dome:
    """Washington: the dome, low sun, he goes there five times"""
    def build(s): s.c=W(); K.sky('dawn',-152,10); T.capitol(s.c)
    def fr(s,cam,t,u): put(cam,lp((-30,-84,4.),(-24,-78,7.),u),lp((1.5,0,30.5),(.5,0,32.5),sm(u)),31)
def setup(w,h,spp):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y,r.resolution_percentage=w,h,100; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=7; c.diffuse_bounces=3; c.glossy_bounces=4; c.transparent_max_bounces=12; c.volume_bounces=1; c.sample_clamp_indirect=3; c.caustics_reflective=False; c.caustics_refractive=False; r.use_persistent_data=True; r.fps=FPS; r.use_motion_blur=False
    s.view_layers[0].use_pass_z=True; s.view_settings.view_transform='Raw'; r.image_settings.file_format='OPEN_EXR_MULTILAYER' if False else 'OPEN_EXR'
    d=bpy.data.cameras.new('C'); d.sensor_fit='VERTICAL'; d.sensor_height=36; d.clip_end=20000; d.clip_start=.01; o=bpy.data.objects.new('C',d); s.collection.objects.link(o); s.camera=o; return s,o
def out(s,p):
    """beauty + depth in one multilayer exr"""
    i=s.render.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='DWAB'; s.render.filepath=p; bpy.ops.render.render(write_still=True)
def go(name,frames,outdir,w,spp,dur):
    E.reset(); s,cam=setup(w,w*16//9,max(4,round(spp*R[name].k))); X=R[name](); X.build(); [setattr(X,k,v) for k,v in TM.get(name,{}).items()]; os.makedirs(outdir,exist_ok=True)
    for f in frames:
        p=f'{outdir}/{name}_{f:04d}.exr'
        if os.path.exists(p): continue
        t0=time.time(); t=f/FPS; s.cycles.seed=f; X.fr(cam,t,min(1,t/dur)); t1=time.time(); out(s,p[:-4]+'_t.exr'); os.replace(p[:-4]+'_t.exr',p); print('FRAME',name,f,round(t1-t0,1),round(time.time()-t1,1),flush=True)
TM=json.load(open(E.ROOT+'/timing.json')) if os.path.exists(E.ROOT+'/timing.json') else {}
DUR={n:3. for n in R}; DUR.update({n:v['len'] for n,v in TM.items() if 'len' in v})
if __name__=='__main__':
    a=sys.argv
    if a[1]=='still': 
        for n in a[2].split(','): go(n,[round(float(u)*DUR[n]*FPS) for u in a[3].split(',')],'st',int(a[4]) if len(a)>4 else 360,int(a[5]) if len(a)>5 else 24,DUR[n])
    else: go(a[2],range(int(a[3]),int(a[4])),a[5],int(a[6]),int(a[7]),DUR[a[2]])

"""I AM SOVEREIGN: every shot, cut to the sung lines. python3 film.py stills [names] | render name[,name]"""
import bpy,math,sys,os,json,time,pickle
import numpy as np
from mathutils import Vector,Matrix,Quaternion,noise
import ext as E, sets as ST, keeper as K
R=E.ROOT; FPS=24; END=323.0; W0=.33     # lens turns at W0 rad/s
sm=lambda x:(lambda c:c*c*(3-2*c))(min(1.,max(0.,x))); L=lambda a,b,k:a+(b-a)*k
def V(a,b,k): return tuple(L(x,y,k) for x,y in zip(a,b))
def mv(p0,p1,l0,l1,f0,f1=None,ease=.0):
    def f(u): k=L(u,sm(u),ease); return V(p0,p1,k),V(l0,l1,k),L(f0,f1 or f0,k)
    return f
def orb(c,r0,r1,a0,a1,z0,z1,l0,l1,f0,f1=None):
    def f(u): a=math.radians(L(a0,a1,u)); r=L(r0,r1,u); return (c[0]+r*math.cos(a),c[1]+r*math.sin(a),L(z0,z1,u)),V(l0,l1,u),L(f0,f1 or f0,u)
    return f
S=[]
def sh(name,t,st,cam,**k): S.append(dict(name=name,t=t,set=st,cam=cam,**k))
ON=lambda t:1.
SHIP=lambda x,y,h,dz=-1.75:dict(x=x,y=y,h=h,dz=dz)
walk=lambda s0,**k:dict(clip='walk',s0=s0,mode='path',**k)
# ---- INTRO: the dark tower
sh('open_sea',0,'ext',mv((-215,-96,-10.6),(-160,-86,-9.6),(0,-28,7),(0,-24,8),27,29),ex=1.7,Hs=.9,step=1)
sh('cliff_rise',5.2,'ext',mv((47,-43,-11.6),(41,-38,7.5),(4,-3,-1),(0,0,13),29,29,.7),ex=1.6,px=0.35)
sh('surf',9.55,'ext',mv((-3,-31,-11.6),(1,-30,-11.3),(40,-21,-9.5),(40,-19,-9),30),ex=1.35,Hs=1.0,step=1)
sh('dark_lantern',15.85,'ext',orb((0,0),8.6,7.6,196,172,24.6,24.0,(0,0,23.7),(0,0,23.5),52,56),ex=1.35)
# ---- VERSE 1: he walks up
sh('match',21.6,'desk',mv((.30,-.27,.165),(.315,-.18,.150),(.34,.20,.155),(.34,.20,.135),62,70),dof=2.8,foc=(.34,.20,.135),lamp=lambda t:sm((t-21.9)/1.6),ex=.6)
sh('path_back',26.4,'extk',None,keeper=walk(62),follow=(-4.6,.9,1.75,9,.1,2.6,34),ex=1.75)
sh('boots',33.5,'extk',None,keeper=walk(76),follow=(-2.3,-.75,.38,.2,-.02,.40,44),ex=1.75,dof=4,step=1)
sh('high_walk',37.9,'extk',None,keeper=walk(84),follow=(-19,5.5,11,9,0,2.4,48),ex=1.7,px=0.25)
sh('profile',43.6,'extk',None,keeper=walk(92),follow=(.4,6.4,1.15,.35,0,1.45,42),ex=1.8)
sh('front_walk',49.8,'extk',None,keeper=walk(104),follow=(-3.3,-.42,.30,3.2,-.25,1.95,23),ex=1.6)
sh('door',54.5,'extk',mv((-9.9,-5.0,1.7),(-9.0,-4.5,1.85),(-7.3,.1,1.45),(-5.9,.2,1.95),25,29),keeper=dict(clip='walk',mode='door',xe=-5.7,drop=.045),door=True,ex=1.95)
sh('stair_up',59.9,'stairk',mv((.62,-.55,.8),(.75,-.35,1.1),(-.35,.45,9),(-.5,.2,9),15,15.5),keeper=dict(clip='climb',mode='stair',i0=15,rate=2.0),ex=3.1,roll=(0,.35))
sh('stair_follow',65.6,'stairk',None,keeper=dict(clip='climb',mode='stair',i0=40,rate=1.75),follow='stair',ex=2.6,step=1)
sh('lens_wake',71.0,'ext',mv((-1.62,-.55,22.7),(-1.50,-.75,22.95),(0,0,22.9),(0,0,23.0),30,32),torch=((-1.35,-1.25,21.7),(-1.5,-.95,22.6)),ex=1.7,intr=True,step=1)
# ---- CHORUS 1: the lamp catches
sh('ignite',75.1,'ext',mv((-1.35,-.90,22.92),(-1.15,-.72,22.98),(0,0,23.0),(0,0,22.98),36,44),light=lambda t:.05+.95*sm((t-75.5)/1.5),ex=lambda t:L(1.0,-.1,sm((t-75.4)/1.6)),spin0=2.1,intr=True,step=1)
sh('first_beam',79.6,'ext',mv((-20,-13.5,2.1),(-17,-15.5,2.6),(0,0,14.5),(0,0,16.5),24,25),light=lambda t:sm((t-79.3)/.8),ex=1.45)
sh('aerial_1',85.6,'ext',orb((0,0),78,70,206,238,34,30,(0,0,9),(0,0,11),34,36),light=ON,ex=1.6)
sh('gallery_1',92.6,'extk',mv((-5.6,-3.7,23.05),(-4.9,-4.1,22.95),(1.0,-3.05,22.95),(1.0,-3.05,22.95),42,46),keeper=dict(clip='idle',mode='rail',az=-72,face=-25,hands=('Right',),seed=0),light=ON,beam=0.,ex=.9)
sh('under_beam',99.6,'ext',mv((-7.2,8.6,1.9),(-8.4,6.8,1.9),(0,0,20.5),(0,0,21),18,19),light=ON,ex=1.45,roll=(-.10,.06),px=0.3)
sh('pull_1',104.0,'ext',mv((-20,-26,64),(-11,-15,104),(0,-1,8),(0,-1,8),33,33),light=ON,ex=1.75,roll=(-.15,.40),px=0.5)
# ---- VERSE 2: the squall
sh('gears_1',109.8,'gear',mv((.46,-.34,.26),(.36,-.36,.20),(.12,.07,.015),(.10,.05,.015),48,52),dof=8,foc=(.09,.02,.01),ex=.35,step=1)
sh('squall_1',115.0,'ext',mv((26,-104,-7.0),(20,-102,-6.0),(0,-4,6),(0,-4,7),33,34),light=ON,sky='squall',Hs=4.2,rain=1.,ex=3.5)
sh('window_rain',120.2,'extk',mv((8.9,-9.4,26.2),(7.3,-7.9,25.6),(.55,-.85,23.0),(.6,-.95,23.0),42,43),keeper=dict(clip='idle',mode='rail',az=-42,face=-42,hands=('Left','Right'),seed=1),light=ON,beam=0.,sky='squall',Hs=4.2,rain=1.,ex=1.25,px=1.35)
sh('ship_squall',125.4,'ship',mv((128,-60,-3.6),(131,-62,-3.2),(212,-152,-4),(212,-152,-3),44,46),light=ON,sky='squall',Hs=5.0,rain=1.,ship=SHIP(212,-152,1.05,-1.2),ex=3.3,sweep=lambda t:(t-128.2)*.17)
sh('compass',130.5,'desk',mv((-.13,-.27,.25),(-.115,-.22,.23),(-.10,-.055,.02),(-.10,-.05,.02),62,68),dof=4,foc=(-.10,-.075,.03),ex=-.5,needle=True,card=((-.30,-.02,.22),(-.10,-.06,.02),.55),extra=(((-.07,-.02,.15),(-.10,-.075,.025),.8,.03,(1.,.86,.68)),))
sh('ship_beam',136.5,'ship',mv((60,-104,-1.6),(64,-106,-1.0),(214,-146,2),(214,-146,2),62,66),light=ON,sky='squall',Hs=3.4,rain=.8,ship=SHIP(214,-146,2.1,-.9),ex=3.3,beam=1.3,sweep=lambda t:-(t-139.0)*.15)
sh('watch',141.4,'desk',mv((.30,-.33,.15),(.27,-.30,.17),(.20,-.125,.022),(.20,-.13,.022),70,74),dof=4,foc=(.20,-.16,.03),ex=.95)
sh('chart',145.6,'desk',mv((-.30,-.52,.34),(-.05,-.50,.36),(.0,.02,0),(.10,.02,0),42,46),dof=5.6,foc=(.05,0,0),ex=.85)
sh('gears_2',151.3,'gear',mv((.40,.30,.15),(.30,.34,.13),(.13,.085,.03),(.12,.075,.03),46,50),dof=6.3,foc=(.18,.13,.03),ex=.95,step=1)
sh('clearing',157.0,'ext',mv((-30,-80,24),(-24,-76,28),(120,-40,16),(120,-34,16),26,27),light=ON,Hs=1.6,ex=1.55,beam=0.)
# ---- CHORUS 2
sh('ship_calm',165.8,'ship',mv((36,-88,-6.5),(44,-90,-5.0),(150,-46,3),(148,-48,4),38,42),light=ON,Hs=.9,ship=SHIP(142,-52,2.75),ex=1.45,beam=0.)
sh('gallery_2',172.8,'extk',mv((-1.2,-6.6,23.5),(.2,-6.9,23.3),(2.2,-1.6,22.9),(2.3,-1.5,22.9),44,47),keeper=dict(clip='look',mode='rail',az=-32,face=10,hands=('Right',),seed=2),light=ON,beam=0.,ex=1.5)
sh('tower_spin',179.8,'ext',orb((0,0),15,15.5,226,262,1.4,3.2,(0,0,13.5),(0,0,14.5),22,23),light=ON,ex=1.45)
sh('lens_in',186.8,'ext',mv((-1.25,.95,22.75),(-1.42,.62,23.15),(0,0,22.98),(0,0,23.05),30,34),light=ON,ex=-.1,intr=True,step=1)
# ---- BRIDGE: still, close
sh('flame',194.0,'desk',mv((.53,-.13,.175),(.46,-.19,.15),(.33,.20,.115),(.335,.20,.12),56,64),dof=2.4,foc=(.34,.20,.125),ex=.3)
sh('sil_lens',201.6,'extk',mv((3.05,.62,22.55),(2.78,.44,22.6),(0,.02,23.16),(0,.02,23.2),19.5,20.5),keeper=dict(clip='idle',mode='inside',az=0,r=1.40,face=180),light=lambda t:.75,ex=.6)
sh('cottage',207.6,'ext',mv((-8.6,-.6,1.75),(-9.6,.8,1.7),(-15.2,11.5,2.7),(-15.4,11.5,2.6),34,38),light=ON,ex=1.8)
sh('surf_2',212.2,'ext',mv((29.5,-26,-11.3),(28,-24,-10.9),(9,-13,-10.5),(8,-10,-7),32,32),light=ON,ex=1.75,Hs=1.0)
sh('watch_2',217.6,'desk',mv((.27,-.235,.12),(.262,-.225,.11),(.20,-.133,.022),(.20,-.133,.022),70,76),dof=8,foc=(.20,-.14,.03),ex=.9)
sh('face',221.3,'extk',mv((-31,-27,2.6),(-30,-28,2.6),(.9,-2.2,23.0),(.9,-2.2,23.1),150,160),keeper=dict(clip='idle',mode='rail',az=-72,face=-25,hands=('Right',),seed=0),light=ON,beam=.8,ex=1.35,hh=.12)
sh('stars',227.2,'ext',mv((-38,17,1.4),(-37,16,1.5),(0,-2,24),(0,-2,25),24,24),light=ON,sky='clear',ex=1.75)
# ---- BUILD
sh('gears_3',235.75,'gear',mv((.20,-.32,.40),(.13,-.24,.36),(.09,.05,.0),(.09,.06,.0),38,42),dof=11,foc=(.09,.05,.01),ex=.3,roll=(0,.25),step=1)
sh('lens_spin',240.9,'ext',mv((-1.7,-.2,22.45),(-1.55,-.35,22.35),(0,0,23.1),(0,0,23.15),24,25),light=ON,ex=.0,intr=True,step=1)
# ---- FINAL CHORUS
sh('crane',246.4,'ext',mv((-15,-13,-.2+1.2),(-26,-24,31),(0,0,15),(0,0,20),26,30,.8),light=ON,ex=1.5)
sh('ship_tower',254.2,'ship',mv((36,-158,-9.0),(42,-157,-8.2),(25,-40,5),(26,-40,6),31,33),light=ON,Hs=1.3,ship=SHIP(42,-78,2.6),ex=2.05)
sh('gallery_3',261.0,'extk',orb((0,0),7.6,7.0,-66,-44,22.4,22.8,(2.5,-.9,23.0),(2.5,-.9,23.05),36,38),keeper=dict(clip='look',mode='rail',az=-20,face=-10,hands=('Left','Right'),seed=3),light=ON,beam=0.,ex=1.7)
sh('aerial_3',266.6,'ext',orb((0,0),58,64,286,330,22,34,(0,0,13),(0,0,12),30,30),light=ON,ex=1.6,px=.35)
sh('beam_sea',274.2,'ext',mv((-86,-78,-9.8),(-74,-78,-9.0),(20,-20,6),(20,-18,7),30,31),light=ON,ex=1.45,Hs=.9)
sh('moon_tower',279.0,'ext',mv((-52,-3.9,2.7),(-44,-4.2,2.5),(10,-.5,11),(10,-.5,12.5),27,28),light=ON,ex=1.35)
# ---- OUTRO
sh('stand',284.2,'extk',mv((-4.6,-4.0,22.9),(-9.5,-5.2,24.2),(1.2,-2.95,22.95),(1.2,-2.6,23.1),46,42),keeper=dict(clip='idle',mode='rail',az=-66,face=-15,hands=('Right',),seed=4),light=ON,beam=0.,ex=.95)
sh('desk_last',291.6,'desk',mv((.115,-.49,.18),(.155,-.41,.145),(.27,.04,.07),(.272,.04,.07),37,41),dof=4,foc=(.20,-.14,.025),ex=.6)
sh('cottage_2',297.6,'ext',mv((-44,-26,8.5),(-50,-30,11),(-6,5,8),(-6,5,9),30,29),light=ON,ex=1.7)
sh('last_wide',305.2,'ext',mv((-165,-88,-9.2),(-235,-104,3),(0,-26,8),(0,-26,9),29,28),light=ON,ex=1.6,Hs=.8,step=1)
for a,b in zip(S,S[1:]+[None]): a['end']=b['t'] if b else END
BY={s['name']:s for s in S}
# ------------------------------------------------------------------ keeper motion
import gait as G, alive as AL, beamfix as BF
_ck={}
def clips(n):
    p=f'{R}/clip_{n}.pkl'
    if n not in _ck:
        if os.path.exists(p):
            T,o,r,c=pickle.load(open(p,'rb')); mm=lambda d:{k:Matrix(v) for k,v in d.items()}; K._C[n]=(T,[mm(x) for x in o],mm(r),{k:(Vector(v) if v else None) for k,v in c.items()})
        else:
            T,o,r,c=K.clip(n); tl=lambda d:{k:[list(q) for q in v] for k,v in d.items()}; pickle.dump((T,[tl(x) for x in o],tl(r),{k:(list(v) if v else None) for k,v in c.items()}),open(p,'wb'))
        _ck[n]=1
def soles(rig):
    out=[]
    for s in('Left','Right'):
        b=rig.pose.bones[K.P+s+'Foot']; tb=rig.pose.bones[K.P+s+'ToeBase']; M=b.matrix@b.bone.matrix_local.inverted(); T=tb.matrix@tb.bone.matrix_local.inverted(); h=b.bone.head_local
        heel=M@Vector((h.x,h.y+.07,0)); ball=M@Vector((h.x,h.y-.15,0)); toe=T@Vector((h.x,h.y-.25,0)); out.append((heel,ball,toe))
    return out
def anim_walk(rig,kp,f0,f1,t_of):
    """path, door and stair: planted boots (gait.py)"""
    n=kp['clip']; clips(n); vl=bpy.context.view_layer; Tc=K._C[n][0][-1]; pb=rig.pose.bones; PB=K.P; rig.rotation_mode='XYZ'; mode=kp['mode']; top=bpy.data.objects.get('top'); T=G.Track(n,Tc); tempo=kp.get('tempo',1.)
    rig.location=(0,0,0); rig.rotation_euler=(0,0,0); vl.update()
    ti=top.matrix_world.inverted() if top else None
    def ground(x,y):
        h=top.ray_cast(ti@Vector((x,y,30)),Vector((0,0,-1))); return h[1].z if h[0] else 0.
    LIFT=kp.get('lift',.0)
    if mode=='stair':
        da=2*math.pi/ST.NT; r0=1.86; T.unit=da*r0; c_of=lambda lt:lt*kp['rate']*(Tc/2.)+.2
        T.body=lambda c:kp['i0']+1-.28+2*(c-.63)/Tc
        T.world=lambda s,w:(lambda a,r:(r*math.cos(a),r*math.sin(a)))(.4+da*s,r0-w); T.head=lambda s:.4+da*s+math.pi/2
        T.surf=lambda s,w:ST.RISE*(math.floor(s+.43)+1)
        def place(side,k,p):
            tr=kp['i0']+2*k+(1 if side=='Left' else 2); return np.array([tr+.07+.05/T.unit,p[1]]),ST.RISE*(tr+1)
        hs=[]; 
        for q in np.linspace(0,Tc,33)[:-1]: K.pose_at(rig,n,q); vl.update(); hs.append(pb[PB+'Hips'].head.z)
        cc=np.linspace(0,Tc,33)[:-1]; rise=.53/Tc; base=np.mean(np.array(hs)-rise*cc)
        def bodyz(c,hip): q=c%Tc; bob=(hip-rise*q-base)*.6; return ST.RISE*(T.body(c)+.28+1)+base-.265*.63/(Tc/2)*0-.03+bob-hip
    else:
        T.unit=1.; v=G.V[n]; c_of=lambda lt:lt*tempo+kp.get('ph',1.)
        if mode=='path':
            T.body=lambda c:kp['s0']+v*(c-kp.get('ph',1.))
            def world(s,w):
                p=E.path_xy(np.array([s,s+.3,s-.3]))[0]; d=p[1]-p[2]; d=d/np.hypot(*d); return (p[0][0]-d[1]*w,p[0][1]+d[0]*w)
            def head(s): p=E.path_xy(np.array([s,s+.4,s-.4]))[0]; d=p[1]-p[2]; return math.atan2(d[1],d[0])
            T.world,T.head=world,head; T.surf=lambda s,w:ground(*world(s,w))
        else:
            xe=kp.get('xe',-6.42); T.body=lambda c:xe-v*(c_of(kp['dur'])-c); T.world=lambda s,w:(s,.02+w); T.head=lambda s:0.
            ST_=((-6.0,.22),(-5.45,.44),(-5.0,.66)); T.surf=lambda s,w:max([ground(s,w)]+[h for x0,h in ST_ if s>x0])
        def place(side,k,p):
            if mode=='door':
                for (x0,h),x1 in zip(ST_,(-5.45,-5.0,-3.)):
                    if x0-.10<p[0]<x1+.02: p=np.array([min(max(p[0],x0+.20),x1-.06),p[1]])
            return np.array(p),T.surf(p[0],p[1])
        _bz={}
        def smooth(s): return float(np.mean([T.surf(s+d,0.) for d in(-.45,-.3,-.15,0,.15,.3,.45)]))
        def bodyz(c,hip): return smooth(T.body(c))-kp.get('drop',.036)
    T.place=place; roots={}; dat=[]; worst=[0,0]; slip=[]; prev={}
    for f in range(f0,f1+1):
        lt=t_of(f)-kp['t0']; c=c_of(lt); tg={}
        for s in('Left','Right'):
            k,a,b=T.stances(s,c); 
            if c<=b: tg[s]=('st',T.target(rig,s,k),k)
            else:
                nxt=a+Tc; u=(c-b)/(nxt-b); pb0,y0=T.nat(rig,s,b); pn,y1=T.nat(rig,s,nxt); A=T.target(rig,s,k); B=T.target(rig,s,k+1); w=G.S01(u); tg[s]=('sw',(A[0]-pb0)*(1-w)+(B[0]-pn)*w,(A[1],B[1],u),k)
        K.pose_at(rig,n,c%Tc); K.fingers(rig,'Right',1.25 if kp.get('lantern',True) else .55); K.fingers(rig,'Left',.45)
        k=min(1.,max(0.,(f-f0)/10.))
        for b in pb:
            if b.name.replace(PB,'') in K.MAIN and k<1: b.rotation_quaternion=SL(Quaternion(),b.rotation_quaternion,sm(k)); b.location=b.location*sm(k)
        for b in('RightArm','RightForeArm'):
            if kp.get('lantern',True): kp.setdefault('_arm',{}).setdefault(b,[]).append(pb[PB+b].rotation_quaternion.copy())
        vl.update(); sb=T.body(c); hd=T.head(sb); xy=T.world(sb,0.); pos=Vector((*xy,bodyz(c,pb[PB+'Hips'].head.z))); MW=Matrix.Translation(pos)@Matrix.Rotation(hd+math.pi/2,4,'Z'); MI=MW.inverted(); sh=0.
        if k>=1:
            for s in('Left','Right'):
                ball,so,yaw=G.foot(rig,s); g=tg[s]; na=np.array([sb-ball.y/T.unit,ball.x]); lowl=min(p.z for p in so)
                if g[0]=='st': p=g[1][0]; zt=g[1][1]+LIFT; dz=None
                else: p=na+g[1]; 
                hf=T.head(float(p[0])); Rz=Matrix.Rotation(hf-hd,3,'Z'); wx=T.world(float(p[0]),float(p[1]))
                if g[0]=='st': zb=zt+(ball.z-lowl)
                else:
                    zA,zB,u=g[2]; w=G.S01(min(1.,u*1.25)); base_=zA*(1-w)+zB*w
                    natlow=lowl-(NLOW(n,c,Tc) if mode=='stair' else .015); zlow=base_+max(0.,natlow)*(.62 if mode=='stair' else 1.)*math.sin(math.pi*min(1,max(0,u)))**.35
                    zb=max(zlow,T.surf(float(p[0]),float(p[1]))+(.035*math.sin(math.pi*u) if mode!='path' else .02*math.sin(math.pi*u)) if mode!='stair' else zlow)+(ball.z-lowl)
                W=Vector((wx[0],wx[1],zb)); Bl=MI@W; ank=pb[PB+s+'Foot'].head; A_=Bl-Rz@(ball-ank); sh=max(sh,G.reach(rig,s,A_,Rz))
                b2,so2,_=G.foot(rig,s); w2=MW@b2; key=(s,g[2] if g[0]=='st' else None)
                if g[0]=='st' and prev.get(s,(None,))[0]==key: slip.append((w2-prev[s][1]).to_2d().length)
                prev[s]=(key,w2.copy()); worst[1]=max(worst[1],abs(min((MW@q).z for q in so2)-g[1][1]-LIFT) if g[0]=='st' else 0)
            worst[0]=max(worst[0],sh)
            if kp.get('dbg') and (sh>.004): print('SHORT f',f,'c',round(c%Tc,3),'mm',round(sh*1000),'body',round(pos.z,3),{s:(tg[s][0],round(tg[s][1][1],3) if tg[s][0]=='st' else '') for s in tg},flush=True)
        rig.rotation_euler=(0,0,hd+math.pi/2); rig.location=pos
        for b in pb:
            if b.rotation_mode=='QUATERNION':
                if f>f0 and b.name in _lastq and _lastq[b.name].dot(b.rotation_quaternion)<0: b.rotation_quaternion=-b.rotation_quaternion
                _lastq[b.name]=b.rotation_quaternion.copy(); b.keyframe_insert('rotation_quaternion',frame=f)
            else: b.keyframe_insert('rotation_euler',frame=f)
        for q in('Hips','LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot'): pb[PB+q].keyframe_insert('location',frame=f)
        rig.keyframe_insert('location',frame=f); rig.keyframe_insert('rotation_euler',frame=f); roots[f]=(rig.location.copy(),hd,0.)
        rig.location=(0,0,0); rig.rotation_euler=(0,0,0)
    print('GAIT',mode,'planted slide mm/frame max',round(max(slip+[0])*1000,2),'| leg short mm',round(worst[0]*1000,1),'| sole off surface mm',round(worst[1]*1000,1),flush=True)
    if kp.get('_arm'): quiet(rig,kp,f0,f1)
    return roots
_NL={}
def NLOW(n,c,Tc):
    """height of the planted sole in the climb clip, as a straight ramp under the swinging foot"""
    return 0.
def anim(rig,kp,f0,f1,t_of):
    if kp['mode'] in('path','door','stair'): return anim_walk(rig,kp,f0,f1,t_of)
    """key every frame f0..f1. returns list of root matrices"""
    n=kp['clip']; clips(n); vl=bpy.context.view_layer; Tc=K._C[n][0][-1]; pb=rig.pose.bones; PB=K.P; rig.rotation_mode='XYZ'
    top=bpy.data.objects.get('top'); roots={}
    # natural ground speed of the clip, from the planted foot
    if n=='walk':
        ys=[]; 
        for q in np.linspace(0,Tc,31)[:-1]:
            K.pose_at(rig,n,q); vl.update(); s=soles(rig); i=min((0,1),key=lambda j:min(v.z for v in s[j])); ys.append((i,s[i][1].y))
        d=[b[1]-a[1] for a,b in zip(ys,ys[1:]) if a[0]==b[0]]; speed=float(np.median(d))/(Tc/30)
    else: speed=0
    sm0=None
    for f in range(f0,f1+1):
        t=t_of(f); lt=t-kp['t0']; mode=kp['mode']; phase=lt*(kp.get('tempo',1.)) + kp.get('ph',3.1)
        if mode=='path':
            u=kp['s0']+speed*lt; p=E.path_xy(np.array([u,u+.4,u-.4]))[0]; d=p[1]-p[2]; hd=math.atan2(d[1],d[0]); pos=Vector((*p[0],0)); 
        elif mode=='door':
            u=min(E.PL-4.6+speed*lt,1e9); x=-4.95-speed*max(0,kp['dur']-lt); hd=0.; pos=Vector((x,.02,0)); 
        elif mode=='stair':
            i=kp['i0']+kp['rate']*lt; q,a=ST.step_pos(i); hd=a+math.pi/2; pos=Vector(q); phase=lt*kp['rate']*(Tc/2.)+.2
        elif mode=='rail':
            a=math.radians(kp['az']); r=kp.get('r',3.17); pos=Vector((r*math.cos(a),r*math.sin(a),E.H_T+.02)); hd=math.radians(kp.get('face',kp['az']))
        elif mode=='inside':
            a=math.radians(kp['az']); r=kp['r']; pos=Vector((r*math.cos(a),r*math.sin(a),E.ZF)); hd=math.radians(kp['face'])
        K.pose_at(rig,n,max(0,phase)%Tc)
        # the lantern arm hangs quieter than the free arm
        if kp.get('lantern',True):
            K.fingers(rig,'Right',1.25)
            for b in('RightArm','RightForeArm'):
                q=pb[PB+b]; 
                if kp.get('_arm') is None: kp['_arm']={}
                a0=kp['_arm'].setdefault(b,[]); a0.append(q.rotation_quaternion.copy())
        else: K.fingers(rig,'Right',.55)
        K.fingers(rig,'Left',.45)
        k=min(1.,max(0.,(f-f0)/10.))
        for b in pb:
            if b.name.replace(PB,'') in K.MAIN and k<1: b.rotation_quaternion=SL(Quaternion(),b.rotation_quaternion,sm(k)); b.location=b.location*sm(k)
        rig.rotation_euler=(0,0,hd+math.pi/2); rig.location=pos; vl.update()
        # stand on the ground: the lower sole touches
        MW=rig.matrix_world; s=soles(rig); 
        def gz(v):
            w=MW@v
            if mode in('path','door') and top:
                if mode=='door':
                    X=w.x; zz=.44+.22 if X>-(3.35+.65) and False else 0
                h=top.ray_cast(top.matrix_world.inverted()@Vector((w.x,w.y,30)),Vector((0,0,-1))); g=h[1].z if h[0] else 0.
                if mode=='door' and abs(w.y)<1.3:
                    for x0,hh in((-6.0,.22),(-5.45,.44),(-5.0,.66)): 
                        if w.x>x0: g=max(g,hh)
                return w.z-g
            if mode=='stair':
                i=kp['i0']+kp['rate']*lt; return w.z-(ST.RISE*(i+.35))
            return w.z-pos.z
        if mode=='path':
            dg=bpy.context.evaluated_depsgraph_get(); pts=[]
            for bn in('bootLeft','bootRight'):
                eo=bpy.data.objects[bn].evaluated_get(dg); me=eo.to_mesh(); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); L_=np.array(MW.inverted()@eo.matrix_world); co=co@L_[:3,:3].T+L_[:3,3]; ii=np.argsort(co[:,2])[:40:8]; pts+=[Vector(co[i].tolist()) for i in ii]; eo.to_mesh_clear()
            s=[pts]
        low=min(gz(v) for ft in s for v in ft); dz=-low+.004; sm0=dz if sm0 is None else sm0+(dz-sm0)*(1. if mode=='path' else .75 if mode!='door' else .5); rig.location=pos+Vector((0,0,sm0)); 
        if mode in('rail','inside'):
            AL.body(rig,kp,t,sm(k))
            for hs in kp.get('hands',()):
                e_=AL.grip(rig,kp,hs,E.R1+1.25,E.H_T+1.1,sm(min(1,(f-f0)/16.)))
                if f>=f0+20: kp['_ge']=max(kp.get('_ge',0),e_[0]+e_[1])
        for b in pb:
            if b.rotation_mode=='QUATERNION':
                if f>f0 and b.name in _lastq and _lastq[b.name].dot(b.rotation_quaternion)<0: b.rotation_quaternion=-b.rotation_quaternion
                _lastq[b.name]=b.rotation_quaternion.copy(); b.keyframe_insert('rotation_quaternion',frame=f)
            else: b.keyframe_insert('rotation_euler',frame=f)
        pb[PB+'Hips'].keyframe_insert('location',frame=f); rig.keyframe_insert('location',frame=f); rig.keyframe_insert('rotation_euler',frame=f); roots[f]=(rig.location.copy(),hd,speed)
    if kp['mode']=='path':
        zz=np.array([roots[f][0].z for f in range(f0,f1+1)]); print('GROUND max step mm',round(float(np.abs(np.diff(zz)).max()*1000),1),flush=True); zs=np.convolve(np.pad(zz,2,'edge'),[.1,.22,.36,.22,.1],'valid'); zs=zs-np.maximum(zs-zz-.004,0)*.5; print('  after: step',round(float(np.abs(np.diff(zs)).max()*1000),1),'hover',round(float((zs-zz).max()*1000),1),'sink',round(float((zz-zs).max()*1000),1),[round(float(v*1000)) for v in (zz-zz[0])[30:62]],flush=True)
        for f,z_ in zip(range(f0,f1+1),zs): l_,h_,v_=roots[f]; l_.z=float(z_); rig.location=l_; rig.keyframe_insert('location',frame=f)
    if kp.get('hands'): print('GRIP worst gap mm',round(kp['_ge']*1000,1),flush=True)
    if kp.get('_arm'): quiet(rig,kp,f0,f1)
    return roots
def quiet(rig,kp,f0,f1):
    pb=rig.pose.bones; PB=K.P
    if kp.get('_arm'):
        act=rig.animation_data.action
        for b,qs in kp['_arm'].items():
            m=Vector((0,0,0,0)); 
            for q in qs[10:]: m+=Vector(q)*(1 if q.dot(qs[10])>0 else -1)
            m=np.array(m); m=Quaternion(m/np.linalg.norm(m))
            for i,f in enumerate(range(f0,f1+1)):
                q=SL(qs[i],m,.68); kk=sm((f-f0)/10.); q=SL(Quaternion(),q,kk); q=-q if q.dot(m)<0 and kk>.9 else q; pb[PB+b].rotation_quaternion=q; pb[PB+b].keyframe_insert('rotation_quaternion',frame=f)
_lastq={}
def SL(a,b,k): return a.slerp(b if a.dot(b)>=0 else -b,k)
# ------------------------------------------------------------------ set-up and per-frame state
def add_keeper(src,dst):
    bpy.ops.wm.open_mainfile(filepath=f'{R}/{src}.blend'); c=E.coll('KEEPER'); K.make(c); bpy.ops.wm.save_as_mainfile(filepath=f'{R}/{dst}.blend')
def make_ship():
    bpy.ops.wm.open_mainfile(filepath=f'{R}/ext.blend'); c=E.coll('SHIP'); d=E.load('dutch_ship_medium'); e=bpy.data.objects.new('SHIP',None); link=c.objects.link; link(e)
    for o in d.values(): link(o); o.parent=e
    for x,y,z,en in((0,-7.2,4.6,60),(0,9.0,3.4,25)):
        l=bpy.data.lights.new('SL','POINT'); l.energy=en; l.color=(1,.55,.2); l.shadow_soft_size=.08; o=bpy.data.objects.new('SL',l); o.location=(x,y,z); o.parent=e; link(o)
        m=E.flat('SGLOW',(0,0,0)) if 'SGLOW' not in bpy.data.materials else type('q',(),{'m':bpy.data.materials['SGLOW']})
        if hasattr(m,'b'): m.b.inputs['Emission Color'].default_value=(1,.55,.2,1); m.b.inputs['Emission Strength'].default_value=30
        b=E.lathe('sg',[(.0001,-.12),(.09,-.08),(.10,.08),(.0001,.14)],16,m,c); b.location=(x,y,z); b.parent=e; b.visible_shadow=False
    bpy.ops.wm.save_as_mainfile(filepath=f'{R}/ship.blend')
def ride(x,y,h,t,Hs):
    """heave, pitch and roll of the ship from the same waves the sea mesh draws (average over the hull, eased over 1.2 s)"""
    lp=34. if Hs<1.9 else 58.; amp=E.spec(Hs,lp); ch,sh_=math.cos(h),math.sin(h); Z=0; w=0
    ly,lx=np.meshgrid(np.linspace(-9,9,9),np.linspace(-2.6,2.6,3)); X=x+lx*ch-ly*sh_; Y=y+lx*sh_+ly*ch; hs=0; ps=0; rs=0
    for dt in(-.6,-.3,0,.3,.6):
        k=1-abs(dt)/.9; z=(amp[:,None,None]*np.cos(E.KW[:,None,None]*(X*np.cos(E.TH)[:,None,None]+Y*np.sin(E.TH)[:,None,None])-E.OM[:,None,None]*(t+dt)+E.PH[:,None,None])).sum(0)
        w+=k; hs+=k*z.mean(); ps+=k*(z*ly).sum()/(ly*ly).sum(); rs+=k*(z*lx).sum()/(lx*lx).sum()
    return hs/w,math.atan(ps/w),-math.atan(rs/w)*.6
class Shot:
    def __init__(s,sp,W=720,spp=4,step=2,final=False):
        s.sp=sp; s.step=step; bpy.ops.wm.open_mainfile(filepath=f"{R}/{sp['set']}.blend"); sc=s.sc=bpy.context.scene; s.ext=sp['set'] in('ext','extk','ship'); s.bg=BF.fix() or 1.
        r=sc.render; r.engine='CYCLES'; r.resolution_x=W; r.resolution_y=W*16//9; r.resolution_percentage=100; r.use_persistent_data=True; r.film_transparent=False; c=sc.cycles; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=8 if sp.get('intr') else 5; c.transparent_max_bounces=16; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3.; c.sample_clamp_direct=0; c.use_adaptive_sampling=False; c.seed=7; c.use_animated_seed=True; c.use_light_tree=True
        sc.view_layers[0].use_pass_z=True; r.fps=FPS; r.use_motion_blur=False
        f=r.image_settings; f.media_type='MULTI_LAYER_IMAGE' if hasattr(f,'media_type') else None; f.file_format='OPEN_EXR_MULTILAYER'; f.color_depth='16'; f.exr_codec='DWAA'
        if s.ext: E.world(sp.get('sky','calm'))
        if s.ext and 'cliff_coastal_cliff_04' in bpy.data.objects:      # a scan's torn edge stood up like a fin behind the tower
            me_=bpy.data.objects['cliff_coastal_cliff_04'].data; co=np.empty(len(me_.vertices)*3,np.float32); me_.vertices.foreach_get('co',co); co=co.reshape(-1,3); k=(co[:,0]<-45)&(co[:,1]>12)&(co[:,2]>-.2); co[k,2]=-.2+(co[k,2]+.2)*.06; me_.vertices.foreach_set('co',co.ravel()); me_.update()
        if s.ext and sp.get('plug',True):      # a boulder in the gap between two cliff scans (the turf edge showed through)
            for (cx,cy,cz),(sx,sy,sz_),rz,src in(((-4.6,-10.6,-3.3),(6.6,4.6,6.6),.6,'coast_rocks_05_LOD3'),):
                so=bpy.data.objects.get(src)
                if so is None: continue
                co=np.empty(len(so.data.vertices)*3,np.float32); so.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); lo,hi=co.min(0),co.max(0); o=bpy.data.objects.new('plug',so.data); sc.collection.objects.link(o); S_=Matrix.Diagonal((sx/(hi-lo)[0],sy/(hi-lo)[1],sz_/(hi-lo)[2],1)); o.matrix_world=Matrix.Translation((cx,cy,cz))@Matrix.Rotation(rz,4,'Z')@S_@Matrix.Translation(-Vector(((lo+hi)/2).tolist()))
        for loc,aim,en,sz,col in sp.get('extra',()):
            l=bpy.data.lights.new('XL','AREA'); l.energy=en; l.size=sz; l.color=col; o=bpy.data.objects.new('XL',l); o.location=loc; o.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
        if sp.get('sky')=='squall' and 'MOON' in bpy.data.lights: bpy.data.lights['MOON'].energy=.0; wn=bpy.context.scene.world.node_tree.nodes; wn['BG2'].inputs[1].default_value=4.6; wn['BG'].inputs[1].default_value=1.5
        s.n0=int(round(sp['t']*FPS)); s.n1=int(round(sp['end']*FPS)); s.PRE=30; s.kp=None
        if sp.get('keeper'):
            kp=s.kp=dict(sp['keeper']); kp['t0']=sp['t']; kp['dur']=sp['end']-sp['t']; s.rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; sc.frame_start=1; sc.frame_end=s.PRE+(s.n1-s.n0)+4
            coat=bpy.data.objects['coat']; coat.modifiers['Cloth'].point_cache.frame_start=1; coat.modifiers['Cloth'].point_cache.frame_end=sc.frame_end
            if kp['mode'] in('rail','inside'): kp.setdefault('lantern',False)
            if kp['mode']=='path': kp['ph']=1.
            s.roots=anim(s.rig,kp,1,sc.frame_end,lambda f:sp['t']+(f-s.PRE)/FPS); s.cur=0
            if not kp.get('lantern',True): 
                for o in [bpy.data.objects['LANTERN']]+list(bpy.data.objects['LANTERN'].children): o.hide_render=True
            bpy.ops.object.effector_add(type='WIND'); w=bpy.context.object; w.field.strength=34 if kp['mode']=='rail' else 18; w.field.noise=7. if kp['mode']=='rail' else 3.; w.field.flow=.5; w.rotation_euler=(math.radians(80),0,math.radians(40))
        if s.ext and sp['set']=='extk' or sp.get('door'): 
            pass
        if s.ext:   # lens and pane caustics off; hide what is never seen
            if not sp.get('intr') and sp['set']!='extk' and sp['name'] not in('dark_lantern',):
                pass
    def at(s,n):
        """scene state at film frame n"""
        sp=s.sp; sc=s.sc; t=n/FPS; u=(n-s.n0)/max(1,s.n1-s.n0-1); 
        if s.kp:
            f=n-s.n0+s.PRE
            for q in range(s.cur+1 if f>s.cur else f,f+1): sc.frame_set(q)
            s.cur=f; pos,hd,_=s.roots[f]
            if s.kp.get('lantern',True):
                h=s.rig.matrix_world@s.rig.pose.bones[K.P+'RightHand'].matrix; g=h@Vector((0,.085,.0)); e=bpy.data.objects['LANTERN']; sw=.10*math.sin(2*math.pi*(t*.93)); e.rotation_euler=(sw*.35,sw*math.cos(hd)*.9,hd); M=e.rotation_euler.to_matrix(); e.location=g-M@Vector((0,0,.302)); bpy.data.lights['KLIGHT'].energy=(8.5+.9*noise.noise(Vector((t*3.1,0,0)))+.8*noise.noise(Vector((t*9.7,3,0))))*sp.get('kl',1.)
        else: sc.frame_set(1)
        fo=sp.get('follow')
        if fo=='stair':
            i=s.kp['i0']+s.kp['rate']*(t-sp['t'])-5.2; q,_=ST.step_pos(i,1.72); p=(q[0],q[1],q[2]+1.02); q2,_=ST.step_pos(i+5.4,1.80); l=(q2[0],q2[1],q2[2]+1.02); ln=22
        elif fo:
            b,sd,up,lb,ls,lu,ln=fo; f=Vector((math.cos(s._hd(hd)),math.sin(s._hd(hd)),0)); r_=Vector((f.y,-f.x,0)); bz=s._bz(pos.z); P0=Vector((pos.x,pos.y,bz)); p=P0+f*(b+(.5-u)*.5)+r_*sd+Vector((0,0,up)); l=P0+f*lb+r_*ls+Vector((0,0,lu))
            if s.ext:
                g=float(E.ground(p.x,p.y)); p.z=max(p.z,g+.25)
        else:
            p,l,ln=sp['cam'](u); dz=sp.get('lz',.55 if sp.get('intr') else 0.); p=(p[0],p[1],p[2]+dz); l=(l[0],l[1],l[2]+dz)
        hh=sp.get('hh',.35 if s.ext else .12); sc_=(Vector(l)-Vector(p)).length
        nz=[noise.noise(Vector((t*.55,q*7.3+sp['t'],0)))*.0035*hh*sc_ for q in range(3)]; l=Vector(l)+Vector(nz)
        ro=sp.get('roll',(0,0)); cam=E.camera(tuple(p),tuple(l),ln,L(ro[0],ro[1],u)); d=cam.data
        if sp.get('dof'): d.dof.use_dof=True; d.dof.aperture_fstop=sp['dof']; fc=sp.get('foc'); d.dof.focus_distance=((Vector(fc) if fc else Vector(l))-Vector(p)).length
        on=sp['light'](t) if sp.get('light') else 0.
        if s.ext:
            E.set_light(on,t,beam=.62*s.bg*sp.get('beam',1.),glow=sp.get('glow',.035 if sp.get('intr') else (.07 if sp['set']=='extk' else .24))); E.spin(sp.get('spin0',0.)+W0*t); 
            if not sp.get('intr') or True: E.sea_mesh(bpy.data.objects['SEA'],cam,t,sp.get('Hs',.75),34. if sp.get('Hs',.75)<1.9 else 58.,fov=2*math.atan(18/ln*9/16))
            if sp.get('torch'):
                if 'TORCH' not in bpy.data.lights: a=bpy.data.lights.new('TORCH','POINT'); a.color=(1,.55,.21); a.shadow_soft_size=.03; o=bpy.data.objects.new('TORCH',a); sc.collection.objects.link(o)
                bpy.data.lights['TORCH'].energy=16*(1+.10*noise.noise(Vector((t*4,1,0)))); bpy.data.objects['TORCH'].location=V(*sp['torch'],sm(u))
            if sp.get('sweep'):
                if 'SWEEP' not in bpy.data.lights: a=bpy.data.lights.new('SWEEP','SPOT'); a.color=(1,.90,.74); a.spot_size=math.radians(9); a.spot_blend=1.; a.shadow_soft_size=.3; o=bpy.data.objects.new('SWEEP',a); sc.collection.objects.link(o); o.location=(0,0,E.ZL)
                sh_=sp['ship']; az=math.atan2(sh_['y'],sh_['x'])+sp['sweep'](t); r_=math.hypot(sh_['x'],sh_['y']); bpy.data.lights['SWEEP'].energy=2.6e6*on; o=bpy.data.objects['SWEEP']; o.rotation_euler=(Vector((r_*math.cos(az),r_*math.sin(az),-4))-o.location).to_track_quat('-Z','Y').to_euler()
            if sp.get('ship'):
                a=sp['ship']; e=bpy.data.objects['SHIP']; Hs=sp.get('Hs',.75); g=min(1.2,Hs/3.6); d0=(t-sp['t']); hdg=a['h']; v=1.5; e.rotation_mode='XYZ'
                x_=a['x']-v*d0*math.sin(hdg); y_=a['y']-v*d0*math.cos(hdg)
                z_,p_,r_=ride(x_,y_,hdg,t,Hs); e.location=(x_,y_,E.SEA+a.get('dz',-1.75)+z_); e.rotation_euler=(p_,r_,hdg)
        if sp['set']=='gear': ST.gear_time(t)
        if sp.get('card') and 'CARD' not in bpy.data.lights:
            p_,l_,e_=sp['card']; a=bpy.data.lights.new('CARD','AREA'); a.energy=e_; a.size=.12; a.color=(1,.80,.56); o=bpy.data.objects.new('CARD',a); o.location=p_; o.rotation_euler=(Vector(l_)-Vector(p_)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
        if sp['set']=='desk':
            la=sp['lamp'](t) if sp.get('lamp') else 1.; fl=1+.10*noise.noise(Vector((t*2.7,0,0)))+.05*noise.noise(Vector((t*8.1,0,0))); bpy.data.lights['DL'].energy=3.2*la*fl; o=bpy.data.objects['DFLAME']; h=(.93+.18*noise.noise(Vector((t*3.3,5,0)))+.08*noise.noise(Vector((t*9,2,0))))*max(.02,la); o.scale=(.9*la**.5+.05,.9*la**.5+.05,h); o.rotation_euler=(.10*noise.noise(Vector((t*2.1,9,0))),.10*noise.noise(Vector((t*2.3,4,0))),0); o.location=(0,0,.083); o.modifiers['b'].angle=.55*noise.noise(Vector((t*1.9,11,0)))+.2*noise.noise(Vector((t*6.,3,0)))
            bpy.data.materials['F_d'].node_tree.nodes['POW'].outputs[0].default_value=30*la
            nd=bpy.data.objects['seadogs_compass_needle']; k=t-130.5; nd.rotation_euler=(0,0,.35+(.95*math.exp(-k*.55)*math.cos(k*2.6) if sp.get('needle') else .03*math.sin(t*.8)))
            sec=t*1.0; tk=math.floor(sec)+sm(min(1,(sec%1)/.12)); bpy.data.objects['vintage_pocket_watch_second_hand'].rotation_euler=(0,2*math.pi*tk/60,0)
        if sp.get('door'):
            pass
        s.ex=sp['ex'](t) if callable(sp['ex']) else sp['ex']
        M=cam.matrix_world; return dict(n=n,M=[list(r) for r in M],lens=ln,ex=s.ex)
    def _hd(s,h): 
        if not hasattr(s,'h_'): s.h_=h
        s.h_+=((h-s.h_+math.pi)%(2*math.pi)-math.pi)*.12; return s.h_
    def _bz(s,z):
        if not hasattr(s,'z_'): s.z_=z
        s.z_+=(z-s.z_)*.10; return s.z_
    def render(s,n,path): s.sc.render.filepath=path; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    cmd=sys.argv[1]; names=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2]!='all' else [x['name'] for x in S]
    if cmd=='prep': add_keeper('ext','extk'); add_keeper('stair','stairk'); make_ship()
    if cmd=='list': [print(f"{x['name']:14s}{x['t']:7.2f}{x['end']-x['t']:6.1f}  {x['set']}") for x in S]; print(len(S))
    if cmd=='stills':
        W=int(sys.argv[3]) if len(sys.argv)>3 else 270; us=[float(q) for q in sys.argv[4].split(',')] if len(sys.argv)>4 else [.5]; os.makedirs(R+'/st',exist_ok=True)
        for nm in names:
            try:
                t0=time.time(); q=Shot(BY[nm],W=W,spp=int(sys.argv[5]) if len(sys.argv)>5 else 6)
                for u in us:
                    n=int(q.n0+u*(q.n1-q.n0-1)); m=q.at(n); q.render(n,f'{R}/st/{nm}_{int(u*100):02d}.exr'); json.dump(m,open(f'{R}/st/{nm}_{int(u*100):02d}.json','w'))
                print('DONE',nm,round(time.time()-t0,1),flush=True)
            except Exception as e:
                import traceback; traceback.print_exc(); print('FAIL',nm,e,flush=True)
    if cmd=='render':
        W=int(sys.argv[3]); spp0=int(sys.argv[4])
        for nm in names:
            spp=spp0 or {'ext':4,'extk':5,'ship':4,'stairk':4,'desk':6,'gear':6}[BY[nm]['set']]-(1 if BY[nm].get('intr') else 0)
            d=f'{R}/fr/{nm}'; os.makedirs(d,exist_ok=True); sp=BY[nm]; step=sp.get('step',2); q=None; n0=int(round(sp['t']*FPS)); n1=int(round(sp['end']*FPS)); todo=[n for n in list(range(n0,n1+step,step)) if not os.path.exists(f'{d}/{n:05d}.exr')]
            if not todo: continue
            q=Shot(sp,W=W,spp=spp); cams={}
            for n in range(n0,n1+step+1):
                m=q.at(n) if (n in todo or (q.kp and (n-n0)%step==0)) else None
                if m and n in todo:
                    for _try in range(3):
                        q.render(n,f'{d}/_{n:05d}.exr')
                        if os.path.exists(f'{d}/_{n:05d}.exr'): os.replace(f'{d}/_{n:05d}.exr',f'{d}/{n:05d}.exr'); break
                    json.dump(m,open(f'{d}/{n:05d}.json','w'))
            print('DONE',nm,flush=True)

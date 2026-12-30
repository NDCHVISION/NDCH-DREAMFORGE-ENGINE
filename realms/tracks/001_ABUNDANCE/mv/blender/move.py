"""move.py: the keeper movement test (PLAN.md, Dec 29). Three beats: walk (shot 3), stair (10), rope (12).
python3 move.py man BEAT | stage BEAT | render BEAT a:b:n W spp"""
import bpy,math,sys,os,time,json
import numpy as np
from mathutils import Vector,Matrix,Quaternion,noise
import ext as E,gh as G,keeper as K,look as L,gait as GT,alive as AL,door as d
D=math.radians; P=K.P; FPS=24; PRE=36; S01=GT.S01; ss=d.ss; slerp=d.slerp; R=E.ROOT; TOE=1.; HZ_=.2915
LEN=dict(walk=5.5,stair=5.,rope=6.5)
def rotm(a,ax): return Matrix.Rotation(a,3,ax)
def soles(rig,s): b,so,y=GT.foot(rig,s); return b,so
def setfoot(rig,MW,s,W,yaw,pitch,surf,planted):
    """ball of the boot to world point W (x,y); turned yaw about the vertical and pitched to the ground; height from the surface under the whole sole. returns (slide base, gap mm, short mm)"""
    pb=rig.pose.bones; vl=bpy.context.view_layer; MI=MW.inverted(); Rz=rotm(yaw,'Z')@rotm(pitch,'X'); sh=0
    ank=pb[P+s+'Foot'].head.copy(); ball,so=soles(rig,s); v=Rz@(ball-ank); pts=[Rz@(q-ball) for q in so]; Wl=MW.to_3x3()
    if planted: z=max(surf(W[0]+(Wl@q).x,W[1]+(Wl@q).y)-(Wl@q).z for q in pts[:2])
    else: z=W[2]+max(0.,max(-(Wl@q).z for q in pts))
    A0=MI@Vector((W[0],W[1],z)); A=A0-v; hip=pb[P+s+'UpLeg'].head; kn=pb[P+s+'Leg'].head; mx=.994*((kn-hip).length+(ank-kn).length); aa=0; Rr=Rz
    while planted and (A-hip).length>mx and aa<48 and A0.y>hip.y-.16: aa+=1; Rr=rotm(D(aa),'X')@Rz; A=A0-Rr@(ball-ank)      # push off over the ball
    sh=GT.reach(rig,s,A,Rr); b2,so2=soles(rig,s)
    if planted:                                                        # the toes stay on the ground while the heel peels off
        for _ in range(3):
            q=MW@so2[2]; g=q.z-surf(q.x,q.y)
            if abs(g)<.0015: break
            arm=max(.05,(so2[2]-so2[1]).to_2d().length); AL.rot(rig,s+'ToeBase','X',(-1)*math.atan2(g,arm)*-1*TOE); b2,so2=soles(rig,s)
    w=MW@b2; gap=min((MW@q).z-surf((MW@q).x,(MW@q).y) for q in so2); return w,gap*1000,sh*1000
def armik(rig,s,W,Rw,kp,pole=None):
    """wrist to world point W, hand turned to world rotation Rw. returns the gap (mm) and overreach (mm)"""
    pb=rig.pose.bones; vl=bpy.context.view_layer; MW=rig.matrix_world; I=MW.inverted(); A,F,H=[pb[P+s+n] for n in('Arm','ForeArm','Hand')]; a0=H.head.copy(); T=a0.lerp(I@W,kp); h=A.head.copy(); e=F.head.copy(); l1=(e-h).length; l2=(a0-e).length; q_=T-h; Ln=q_.length; over=max(0,Ln-.995*(l1+l2))
    if over: q_=q_*(.995*(l1+l2)/Ln); Ln=q_.length
    n=q_.normalized(); pl=pole or Vector((1. if s=='Left' else -1.,.55,-.9)); pl=(pl-n*pl.dot(n)).normalized(); p0=(e-h)-n*(e-h).dot(n); pl=p0.normalized().lerp(pl,kp) if p0.length>.01 else pl; pl=(pl-n*pl.dot(n)).normalized(); x=(l1*l1-l2*l2+Ln*Ln)/(2*Ln); e2=h+n*x+pl*math.sqrt(max(0,l1*l1-x*x))
    q=(e-h).rotation_difference(e2-h).to_matrix().to_4x4(); A.matrix=Matrix.Translation(h)@q@Matrix.Translation(-h)@A.matrix; vl.update(); e1=F.head.copy(); a1=H.head.copy(); q=(a1-e1).rotation_difference(h+q_-e1).to_matrix().to_4x4(); F.matrix=Matrix.Translation(e1)@q@Matrix.Translation(-e1)@F.matrix; vl.update()
    M=slerp(H.matrix.to_quaternion(),(I.to_3x3()@Rw).to_quaternion(),kp).to_matrix().to_4x4(); M.translation=H.head.copy(); H.matrix=M; vl.update(); return ((MW@H.head)-W).length*1000,over*1000
def handrot(rig,s,y,n):
    """world rotation that puts the hand's length along y and its palm along n"""
    y_,n_=AL.palm(rig,s); y=y.normalized(); n=(n-y*n.dot(y)).normalized(); src=Matrix((y_,n_,y_.cross(n_))).transposed(); dst=Matrix((y,n,y.cross(n))).transposed(); return dst@src.inverted()
CURL=1.32; _F={}
def fist(rig,s):
    """centre of the hollow of the closed fist and the line through it (little finger to index), in the hand bone's own axes"""
    if s not in _F:
        K.fingers(rig,s,CURL); bpy.context.view_layer.update(); pb=rig.pose.bones; I=pb[P+s+'Hand'].matrix.inverted(); h=lambda n:I@pb[P+s+'Hand'+n].head; q=[h('Middle1'),h('Middle2'),h('Middle3'),I@pb[P+s+'HandMiddle3'].tail,h('Ring1'),h('Ring2'),h('Ring3'),I@pb[P+s+'HandRing3'].tail]; _F[s]=(sum(q,Vector())/8,(h('Index1')-h('Pinky1')).normalized())
    return _F[s]
TH=json.load(open(R+'/thumb.json')) if os.path.exists(R+'/thumb.json') else None
def close(rig,s):
    """fist closed on what it holds, thumb across the fingers"""
    K.fingers(rig,s,CURL)
    if TH:
        for i in(1,2,3): b=rig.pose.bones[f'{P}{s}HandThumb{i}']; b.rotation_mode='XYZ'; b.rotation_euler=tuple(TH[s][i*3-3:i*3])
def fistrot(rig,s,ax,y):
    """world rotation that lays the fist's line along ax with the hand pointing towards y"""
    c,a=fist(rig,s); ax=ax.normalized(); y=(y-ax*y.dot(ax)).normalized(); yl=Vector((0,1,0)); yl=(yl-a*yl.dot(a)).normalized(); src=Matrix((a,yl,a.cross(yl))).transposed(); dst=Matrix((ax,y,ax.cross(y))).transposed(); return dst@src.inverted(),c
def bump(x,c,w): return math.exp(-((x-c)/w)**2)
def cyc(x,T): return (x+T/2)%T-T/2
# ------------------------------------------------------------------ walk, uphill in the mud
class Walk:
    clip='walk'; X0=-35.2; TEMPO=.90
    def __init__(s,rig):
        L.clipc('walk'); s.Tc=K._C['walk'][0][-1]; s.rig=rig; s.c0=.10; s.tg={}; xs=np.arange(-52,-30,.05); z=np.array([float(G.ground(x,G.track_y(x))) for x in xs]); k=np.hanning(25); k/=k.sum(); s.xs=xs; s.zs=np.convolve(np.pad(z,12,'edge'),k,'valid')
        vl=bpy.context.view_layer; pb=rig.pose.bones; q=[]
        for c in np.linspace(0,s.Tc,49)[:-1]:
            K.pose_at(rig,'walk',c); vl.update(); h=lambda n:np.array(pb[P+n].head); y=lambda a,b:math.atan2((h(a)-h(b))[1],(h(a)-h(b))[0]); q.append((h('Hips')[0],y('LeftArm','RightArm'),y('LeftUpLeg','RightUpLeg')))
        s.q=np.array(q); s.m=s.q.mean(0); s.qt=np.linspace(0,s.Tc,49)[:-1]
        s.steps={}
    def nat(s,k,c): return np.interp(c%s.Tc,np.r_[s.qt,s.Tc],np.r_[s.q[:,k],s.q[0,k]])-s.m[k]
    def surf(s,x,y): return float(G.ground(x,y))
    def cl(s,t): return s.c0+(t+PRE/FPS)*s.TEMPO+.018*math.sin(t*1.9)      # no metronome
    def frame(s,t):
        x=s.X0+GT.V['walk']*s.cl(t); y=float(G.track_y(x)); hd=math.atan2(float(G.track_y(x+.6)-G.track_y(x-.6)),1.2); return x,y,hd
    def at_c(s,c): x=s.X0+GT.V['walk']*c; y=float(G.track_y(x)); hd=math.atan2(float(G.track_y(x+.6)-G.track_y(x-.6)),1.2); return x,y,hd
    def target(s,sd,n):
        if (sd,n) not in s.tg:
            c=GT.MID['walk'][sd]+n*s.Tc; K.pose_at(s.rig,'walk',c%s.Tc); bpy.context.view_layer.update(); b,_,yw=GT.foot(s.rig,sd); x,y,hd=s.at_c(c); r=np.random.default_rng(n*2+(sd=='Left')+40).normal(0,1,2)*[.012,.010]; f=-b.y+r[0]; w=b.x*1.12+r[1]; p=(x+math.cos(hd)*f-math.sin(hd)*w,y+math.sin(hd)*f+math.cos(hd)*w); g=(s.surf(p[0]+.12*math.cos(hd),p[1]+.12*math.sin(hd))-s.surf(p[0]-.12*math.cos(hd),p[1]-.12*math.sin(hd)))/.24; s.tg[sd,n]=(p[0],p[1],s.surf(*p),hd,math.atan(g))
        return s.tg[sd,n]
    def pose(s,t,log):
        rig=s.rig; pb=rig.pose.bones; vl=bpy.context.view_layer; c=s.cl(t); Tc=s.Tc
        T0={}                                                       # targets first: they borrow the rig
        for sd in('Left','Right'):
            a,b=GT.STANCE['walk'][sd]; n=math.floor((c-a)/Tc); T0[sd]=(n,a+n*Tc,b+n*Tc,s.target(sd,n),s.target(sd,n+1))
        K.pose_at(rig,'walk',c%Tc); RA={q:K_[q] for q in('Arm','ForeArm','Hand')} if (K_:=s.steps.get('RA')) else None
        if RA:
            for q in RA: b=pb[P+'Right'+q]; b.rotation_quaternion=slerp(b.rotation_quaternion,RA[q],.55)
        vl.update(); lc=[GT.STANCE['walk'][q][0] for q in('Left','Right')]
        load=sum(bump(cyc(c-a-.17,Tc),0,.13) for a in lc)                  # the body comes down into the new leg, then rises over it
        lat=s.nat(0,c-.02)*.75; yawS=s.nat(1,c-.04); yawH=s.nat(2,c)
        Lw=math.sin(2*math.pi*(c-.24-.17+Tc*.25)/Tc)                          # + when he is over the left leg
        AL.rot(rig,'Spine','X',.125); AL.rot(rig,'Spine1','X',.110+.034*load); AL.rot(rig,'Spine1','Z',.45*yawS-.20*yawH); AL.rot(rig,'Spine2','Z',.75*yawS-.10*yawH); AL.rot(rig,'Spine2','Y',.050*Lw)
        for q in('Left','Right'): AL.rot(rig,q+'Shoulder','Y',(.045 if q=='Right' else -.045)*bump(cyc(c-lc[q=='Right']-.23,Tc),0,.14)*-1)
        AL.rot(rig,'Neck','X',-.02); AL.rot(rig,'Head','X',-.02-.030*load); AL.rot(rig,'Head','Z',-1.0*yawS+.05*math.sin(t*.9)); AL.rot(rig,'Head','Y',-.040*Lw)
        L.swing(rig,L.ARM[0]+D(9))
        x,y,hd=s.frame(t); z=float(np.interp(x,s.xs,s.zs)); fw=.018*math.sin(4*math.pi*(c-.30)/Tc)
        MW=Matrix.Translation(Vector((x+math.cos(hd)*(fw+.03)-math.sin(hd)*lat,y+math.sin(hd)*(fw+.03)+math.cos(hd)*lat,z-.040-.026*load)))@Matrix.Rotation(hd+math.pi/2,4,'Z')
        rig.matrix_world=MW; vl.update()
        for sd,(n,a,b,A,B) in T0.items():
            if c<=b: w,g,sh=setfoot(rig,MW,sd,A,A[3]-hd,-A[4],s.surf,True); log.append((t,sd,n,'st',w.copy(),g,sh))
            else:
                u=(c-b)/(a+Tc-b); ba,_=soles(rig,sd); nw=MW@ba; q0=s.off(sd,b,n,A); q1=s.off(sd,a+Tc,n+1,B); k=S01(u); W=Vector((nw.x,nw.y,0))+q0*(1-k)+q1*k; low=min((MW@q).z for q in soles(rig,sd)[1]); zg=max(s.surf(W.x,W.y),s.surf(W.x+.14*math.cos(hd),W.y+.14*math.sin(hd))); lift=max(.028*math.sin(math.pi*u),(low-z+.04)*math.sin(math.pi*min(1,u))**.5)
                w,g,sh=setfoot(rig,MW,sd,(W.x,W.y,zg+lift),(A[3]*(1-k)+B[3]*k)-hd,-(A[4]*(1-k)+B[4]*k),s.surf,False); log.append((t,sd,n,'sw',w.copy(),g,sh))
        return MW
    def off(s,sd,c,n,T):
        """difference between the pinned spot and where the clip has the foot at clip time c"""
        k=(sd,round(c,4)); 
        if k not in s.steps: 
            sv={b.name:(b.rotation_quaternion.copy(),b.location.copy()) for b in s.rig.pose.bones if b.rotation_mode=='QUATERNION'}; K.pose_at(s.rig,'walk',c%s.Tc); m=s.rig.matrix_world.copy(); bpy.context.view_layer.update(); b,_,_=GT.foot(s.rig,sd); x,y,hd=s.at_c(c); W=Matrix.Translation((x,y,0))@Matrix.Rotation(hd+math.pi/2,4,'Z')@b; s.steps[k]=Vector((T[0]-W.x,T[1]-W.y,0))
            for q,(r,l) in sv.items(): s.rig.pose.bones[q].rotation_quaternion=r; s.rig.pose.bones[q].location=l
            s.rig.matrix_world=m; bpy.context.view_layer.update()
        return s.steps[k]
# ------------------------------------------------------------------ the spiral stair: one boot to a tread, lantern held up clear of the rail
class Stair:
    clip='climb'; I0=8; RB=.68; TEMPO=1.02
    def __init__(s,rig):
        L.clipc('climb'); s.Tc=K._C['climb'][0][-1]; s.rig=rig; vl=bpy.context.view_layer; pb=rig.pose.bones; z=[]
        for c in(0,s.Tc-1e-4): K.pose_at(rig,'climb',c); vl.update(); z.append(pb[P+'Hips'].head.z)
        s.rise=z[1]-z[0]; print('clip rise per cycle',round(s.rise,3),'stair',round(2*G.RISE,3)); s.steps={}
    def surf(s,x,y): return 0.
    def cl(s,t): return .05+(t+PRE/FPS)*s.TEMPO+.015*math.sin(t*2.1)
    def tread(s,i): return G.RISE*(i+1)
    def pt(s,i,r): a=G.SA(i); return G.ST[0]+r*math.cos(a),G.ST[1]+r*math.sin(a),a
    def target(s,sd,n): i=s.I0+2*n+(sd=='Right'); r=s.RB+(.105 if sd=='Right' else -.095); x,y,a=s.pt(i-.16,r); return Vector((x,y,s.tread(i))),a,i
    def pose(s,t,log):
        rig=s.rig; pb=rig.pose.bones; vl=bpy.context.view_layer; Tc=s.Tc; c=s.cl(t); fr=(c%Tc)/Tc; i=s.I0+2*(c-GT.MID['climb']['Left'])/Tc
        K.pose_at(rig,'climb',c%Tc); q=pb[P+'Hips']; q.location=q.location-q.bone.matrix_local.to_quaternion().inverted()@Vector((0,0,s.rise*(fr-.48))); vl.update(); lc=[GT.STANCE['climb'][q][0] for q in('Left','Right')]; load=sum(bump(cyc(c-a-.16,Tc),0,.14) for a in lc); Lw=math.sin(2*math.pi*(c-.24-.20+Tc*.25)/Tc)
        AL.rot(rig,'Spine','X',.06); AL.rot(rig,'Spine1','X',.07+.035*load); AL.rot(rig,'Spine2','Y',.045*Lw); AL.rot(rig,'Head','X',-.16-.02*load); AL.rot(rig,'Head','Z',.10+.05*math.sin(t*1.3)); AL.rot(rig,'Neck','Z',.10)
        x,y,a=s.pt(i-.16,s.RB); hd=a+math.pi/2; lat=.026*Lw; z=G.RISE*(i+1)-.012-.215-.020*load; ra=lat*-1
        MW=Matrix.Translation(Vector((x+math.cos(a)*ra,y+math.sin(a)*ra,z)))@Matrix.Rotation(hd+math.pi/2,4,'Z'); rig.matrix_world=MW; vl.update()
        hz=pb[P+'Hips'].head.z; s.dbg=(round(i,2),round((MW@pb[P+'Hips'].head).z-G.RISE*(i+1),3))
        for sd in('Left','Right'):
            a0,b0=GT.STANCE['climb'][sd]; n=math.floor((c-a0)/Tc); a1=a0+n*Tc; b1=b0+n*Tc; A,aa,ia=s.target(sd,n); B,ab,ib=s.target(sd,n+1)
            if c<=b1: fl=lambda q,r,Z=A.z:Z; w,g,sh=setfoot(rig,MW,sd,A,(aa-a)*.8,0.,fl,True); log.append((t,sd,n,'st',w.copy(),g,sh))
            else:
                u=(c-b1)/(a1+Tc-b1); kz=S01(min(1,u*1.75)); kx=S01(max(0,(u-.26)/.74))-.17*math.sin(math.pi*min(1,u/.42))**2; r0=(A.xy-Vector(G.ST)).length; aq=aa+(ab-aa)*kx; W=(G.ST[0]+r0*math.cos(aq),G.ST[1]+r0*math.sin(aq),A.z+(B.z-A.z)*kz+.055*math.sin(math.pi*u)**1.2); pt=D(24)*math.sin(math.pi*min(1,u*1.3))**2*(1-u)
                w,g,sh=setfoot(rig,MW,sd,W,(aq-a)*.8,pt,lambda q,r:-99,False); log.append((t,sd,n,'sw',w.copy(),0,sh))
        # the lantern arm: fist at chest height, ahead and a little inside the rail
        f=Vector((math.cos(hd),math.sin(hd),0)); out=Vector((math.cos(a),math.sin(a),0)); Sg=MW@pb[P+'RightArm'].head; tg=Sg+f*(.30+.015*math.sin(4*math.pi*c/Tc))-out*.05+Vector((0,0,-.17-.012*load)); Rw,_=fistrot(rig,'Right',out*-1+f*.1,f*.9-out*.2+Vector((0,0,-.12)))
        g,o=armik(rig,'Right',tg,Rw,1.,pole=Vector((-.55,.5,-1.))); log.append((t,'ARM',0,'arm',Vector(),g,o))
        pu=math.cos(2*math.pi*(c-.30)/Tc); Sl=MW@pb[P+'LeftArm'].head; tg=Sl+f*(.13+.10*pu)-out*(.06-.03*pu)+Vector((0,0,-.40+.07*pu)); Rw,_=fistrot(rig,'Left',Vector((0,0,1))-f*.35,f*.85+out*.25+Vector((0,0,.35*pu+.1)))
        g,o=armik(rig,'Left',tg,Rw,1.,pole=Vector((.45,.8,-1.))); log.append((t,'ARM',0,'arm',Vector(),g,o)); return MW
# ------------------------------------------------------------------ the bell rope: he hangs his weight on it
class Rope:
    clip='idle'; HZ=G.GZ; FW=.335; r=6.02; az=D(20.)
    def __init__(s,rig):
        L.clipc('idle'); s.rig=rig; s.p=Vector((s.r*math.cos(s.az),s.r*math.sin(s.az),G.GZ)); s.hd=s.az+math.pi*.5; s.f=Vector((math.cos(s.hd),math.sin(s.hd),0)); s.l=Vector((-s.f.y,s.f.x,0)); s.feet=None; s.x=s.p+s.f*Rope.FW; s.steps={}
    def surf(s,x,y): return G.GZ
    def u(s,t):
        """0 = arms high, 1 = full pull. Two hauls; the bell carries the rope back up"""
        o=0.
        for t0 in(.55,3.35): o=max(o,ss(t0,t0+.95,t)*(1-ss(t0+1.15,t0+2.35,t)))
        return o
    def pose(s,t,log):
        rig=s.rig; pb=rig.pose.bones; vl=bpy.context.view_layer; u=s.u(t); w=s.u(t+.16); lag=s.u(t-.12); r=2*math.pi; br=math.sin(r*t/2.6)
        K.pose_at(rig,'idle',(1.+t*.6)%K._C['idle'][0][-1]); pb[P+'Hips'].location*=.35; vl.update()
        drop=.025+.125*w; back=.02-.115*w; tw=.07*math.sin(r*t/5.6)
        MW=Matrix.Translation(s.p+s.f*(back+.05*(1-w))+s.l*(.012*math.sin(r*t/3.4))+Vector((0,0,-drop)))@Matrix.Rotation(s.hd+math.pi/2+D(-9),4,'Z'); rig.matrix_world=MW; vl.update()
        AL.rot(rig,'Hips','X',.07*w); AL.rot(rig,'Spine','X',-.02+.09*lag); AL.rot(rig,'Spine1','X',-.05+.11*lag-.018*br); AL.rot(rig,'Spine2','X',-.05+.10*lag-.016*br); AL.rot(rig,'Spine2','Z',tw); AL.rot(rig,'Neck','X',-.16+.12*lag); AL.rot(rig,'Head','X',-.24+.12*lag); 
        for q,k in(('Left',.16),('Right',.12)): AL.rot(rig,q+'Shoulder','Y',(-k if q=='Left' else k)*(1-lag))
        if s.feet is None: s.feet={'Left':(s.p+s.f*.21+s.l*.17,D(14)),'Right':(s.p-s.f*.17-s.l*.17,D(-24))}
        yw=MW.to_euler().z-(s.hd+math.pi/2)
        for q,(W,yaw) in s.feet.items(): w_,g,sh=setfoot(rig,MW,q,W,yaw-yw-(GT.foot(rig,q)[2]),0.,s.surf,True); log.append((t,q,0,'st',w_.copy(),g,sh))
        zt=G.GZ+1.612-.60*u; up=Vector((0,0,1)); rope=s.x+s.l*.0; s.hands=[]
        for q,dz,sg in(('Left',.085,1),('Right',-.085,-1)):
            G0=Vector((rope.x,rope.y,zt+dz)); S=MW@pb[P+q+'Arm'].head; f=(G0-S); f.z*=.35; y=(f.normalized()+Vector((0,0,.10+.25*(1-u)))-s.l*sg*.25); Rw,c=fistrot(rig,q,up,y); g,o=armik(rig,q,G0-Rw@c,Rw,1.,pole=Vector((.9*sg,.25,-.9+.5*(1-u)))); log.append((t,'ARM',0,'arm',Vector(),g,o))
        s.zt=zt; return MW
BE=dict(walk=Walk,stair=Stair,rope=Rope)
def animate(beat):
    def go(rig):
        vl=bpy.context.view_layer; pb=rig.pose.bones; rig.rotation_mode='XYZ'; rig.animation_data_clear(); rig.location=(0,0,0); rig.rotation_euler=(0,0,0); b=BE[beat](rig)
        if beat=='walk': K.pose_at(rig,'walk',.915); vl.update(); b.steps['RA']={q:pb[P+'Right'+q].rotation_quaternion.copy() for q in('Arm','ForeArm','Hand')}
        log=[]; last={}; e=bpy.data.objects['LANTERN']; e.rotation_mode='XYZ'; pend=np.zeros(2); pv=np.zeros(2); pw=pvw=None; H=[]; hide=beat=='rope'; lyw=None
        for f in range(1,PRE+d.NF+4):
            t=(f-1-PRE)/FPS; lg=[]; MW=b.pose(t,lg); ez=min(1.,(f-1)/20.)
            if ez<1:
                for q in pb:
                    if q.name.replace(P,'') in K.MAIN: q.rotation_quaternion=slerp(Quaternion(),q.rotation_quaternion,S01(ez)); q.location=q.location*S01(ez)
            if beat=='rope': close(rig,'Right'); close(rig,'Left')
            else: close(rig,'Right'); K.fingers(rig,'Left',1.0 if beat=='stair' else .42+.06*math.sin(t*2))
            for q in pb:
                if q.rotation_mode=='QUATERNION':
                    if q.name in last and last[q.name].dot(q.rotation_quaternion)<0: q.rotation_quaternion=-q.rotation_quaternion
                    last[q.name]=q.rotation_quaternion.copy(); q.keyframe_insert('rotation_quaternion',frame=f)
                else: q.keyframe_insert('rotation_euler',frame=f)
                if q.name.replace(P,'') in K.MAIN: q.keyframe_insert('location',frame=f)
            rig.matrix_world=MW; eu=rig.rotation_euler.copy()
            if f>1: 
                z=eu.z
                while z-pz>math.pi: z-=2*math.pi
                while z-pz<-math.pi: z+=2*math.pi
                eu.z=z; rig.rotation_euler=eu
            pz=rig.rotation_euler.z; rig.keyframe_insert('location',frame=f); rig.keyframe_insert('rotation_euler',frame=f); vl.update()
            if f>PRE: log+=lg
            H.append([*(rig.matrix_world@pb[P+'Hips'].head),*(rig.matrix_world@pb[P+'Head'].head),*(rig.matrix_world@pb[P+'LeftFoot'].head),*(rig.matrix_world@pb[P+'RightFoot'].head)])
            if not hide:
                fc,fa=fist(rig,'Right'); hm=rig.matrix_world@pb[P+'RightHand'].matrix; g=hm@fc; av=hm.to_3x3()@fa; yw=math.atan2(av.y,av.x); yw=yw if lyw is None else lyw+cyc(yw-lyw,math.pi); lyw=yw
                if pw is not None:
                    vw=(g-pw)*FPS
                    if pvw is not None:
                        for _ in range(8): ac=np.array([(vw-pvw).x,(vw-pvw).y])*FPS; pv+=(-30.*pend-1.9*pv-np.clip(ac,-9,9)/.30)*(1/FPS/8)*(f>22); pend+=pv/FPS/8
                        pend=np.clip(pend,-.35,.35)
                    pvw=vw
                pw=g.copy(); e.rotation_euler=(Matrix.Rotation(pend[0],3,'Y')@Matrix.Rotation(-pend[1],3,'X')@Matrix.Rotation(yw,3,'Z')).to_euler('XYZ',e.rotation_euler); e.location=g-e.rotation_euler.to_matrix()@Vector((0,0,HZ_)); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
            rig.matrix_world=Matrix.Identity(4)
        json.dump(H,open(f'{R}/mv_{beat}.json','w')); st=[l for l in log if l[3]=='st']; sl=0; pr={}
        for l in st: k=(l[1],l[2]); sl=max(sl,(l[4]-pr[k]).to_2d().length*1000 if k in pr else 0); pr[k]=l[4]
        ar=[l for l in log if l[3]=='arm']; h=np.array(H)[PRE:]; print('PHYS',beat,dict(slide_mm=round(sl,2),gap_mm=(round(min(l[5] for l in st),1),round(max(l[5] for l in st),1)),swing_min_mm=round(min([l[5] for l in log if l[3]=='sw'] or [0]),1),leg_short_mm=round(max(l[6] for l in log if l[3]!='arm'),1),hand_gap_mm=round(max([l[5] for l in ar] or [0]),1),arm_over_mm=round(max([l[6] for l in ar] or [0]),1)),flush=True)
        a=np.diff(h,2,axis=0)*FPS*FPS; print('  peak accel m/s2: hips',np.abs(a[:,:3]).max(0).round(1),'head',np.abs(a[:,3:6]).max(0).round(1),'feet',np.abs(a[:,6:]).max(0).round(0))
        if beat=='stair': print('  hip above tread',b.dbg)
    return go
def heft(RAW,skirt,rig):
    """heavy wool: the skirt hangs from the belt like a damped pendulum, so the hem answers the hips late and settles after they stop"""
    sc=bpy.context.scene; F=len(RAW); W=[]; pb=rig.pose.bones
    for f in range(1,F+1): sc.frame_set(f); M=rig.matrix_world.copy(); a=M@pb[P+'LeftUpLeg'].head; c=M@pb[P+'RightUpLeg'].head; W.append((*(M@pb[P+'Hips'].head),math.atan2((a-c).y,(a-c).x),M.to_euler().z))
    W=np.array(W); W[:,3]=np.unwrap(W[:,3]); W[:,4]=np.unwrap(W[:,4]); v=np.gradient(W[:,:2],axis=0)*FPS; ac=np.gradient(v,axis=0)*FPS; ac=np.clip(ac,-6,6); om=4.4; ze=.30; o=np.zeros(2); ov=np.zeros(2); y=W[0,3]; yv=0.; O=[]
    for f in range(F):
        for _ in range(8): h=1/FPS/8; ov+=(-om*om*o-2*ze*om*ov-ac[f]*.62*(f>20))*h; o+=ov*h; yv+=((W[f,3]-y)*46-yv*5.6)*h; y+=yv*h
        O.append((*np.clip(o,-.13,.13),np.clip(y-W[f,3],-.22,.22)))
    O=np.array(O); print('hem lag cm',np.abs(O[PRE:,:2]).max(0).round(3)*100,'twist deg',round(math.degrees(np.abs(O[PRE:,2]).max()),1)); out=[]
    for f in range(F):
        X=RAW[f].copy(); S=X[skirt]; z1=S[:,2].max(); z0=np.percentile(S[:,2],3); s=np.clip((z1-S[:,2])/(z1-z0),0,1.05)**1.35; th=-W[f,4]; dx,dy=O[f,:2]; l=np.array([math.cos(th)*dx-math.sin(th)*dy,math.sin(th)*dx+math.cos(th)*dy]); cy=S[:,1].mean(); an=O[f,2]*s; x=S[:,0]; y_=S[:,1]-cy; S[:,0]=np.cos(an)*x-np.sin(an)*y_+l[0]*s; S[:,1]=cy+np.sin(an)*x+np.cos(an)*y_+l[1]*s; X[skirt]=S; out.append(X)
    return out
def steps(FR,skirt,rig):
    """the stair is solid to the coat: no cloth beyond the line of the step edges ahead, or outside the rail"""
    sc=bpy.context.scene; mx=[0,0]; h=math.radians((G.ANG+.5)*.56+1.2)
    for f in range(len(FR)):
        sc.frame_set(f+1); Mw=np.array(rig.matrix_world); X=FR[f][skirt]@Mw[:3,:3].T+Mw[:3,3]; u=X[:,:2]-np.array(G.ST); r=np.hypot(u[:,0],u[:,1]); p=rig.matrix_world.translation; ab=math.atan2(p.y-G.ST[1],p.x-G.ST[0]); th=ab+((np.arctan2(u[:,1],u[:,0])-ab+math.pi)%(2*math.pi)-math.pi)
        i=(X[:,2]-.022)/G.RISE-1; lim=G.SA(0)+(i*math.radians(G.ANG))-h; k=2*math.pi*round((ab-G.SA((p.z)/G.RISE-1))/(2*math.pi)); lim=lim+k; w=.02/np.maximum(r,.25); e=th-(lim-.022/np.maximum(r,.25)); cut=w*np.log1p(np.exp(np.clip(e/w,-30,30))); cut*=(X[:,2]>p.z+.10); th=th-cut; mx[0]=max(mx[0],float((cut*r).max())); er=r-1.005; cr=.015*np.log1p(np.exp(np.clip(er/.015,-30,30))); r=r-cr; mx[1]=max(mx[1],float(cr.max()))
        X[:,0]=G.ST[0]+r*np.cos(th); X[:,1]=G.ST[1]+r*np.sin(th); FR[f][skirt]=((X-Mw[:3,3])@Mw[:3,:3]).astype(np.float32)
    print('steps held the coat back up to cm',round(mx[0]*100,1),'rail',round(mx[1]*100,1)); return FR
def rod(FR,skirt,rig):
    """the rope presses the coat in, it never enters it"""
    sc=bpy.context.scene; r=Rope; hd=r.az+math.pi/2; q=np.array([r.r*math.cos(r.az)+r.FW*math.cos(hd),r.r*math.sin(r.az)+r.FW*math.sin(hd)]); mx=0; n=len(skirt); body=np.ones(n,bool)
    for f in range(len(FR)):
        sc.frame_set(f+1); Mw=np.array(rig.matrix_world); X=FR[f]@Mw[:3,:3].T+Mw[:3,3]; b=np.array(rig.matrix_world@rig.pose.bones[P+'Hips'].head)[:2]; d_=(b-q)/np.linalg.norm(b-q); v=X[:,:2]-q; al=v@d_; sd=np.abs(v@np.array([-d_[1],d_[0]])); need=.030+.04*(1-np.exp(-(sd/.05)**2))*0-al; w=np.exp(-(sd/.055)**2); push=.008*np.log1p(np.exp(np.clip(need/.008,-30,30)))*w; push[(al<-.25)|(X[:,2]>rig.matrix_world.translation.z+1.32)]=0; push[~skirt&(X[:,2]<rig.matrix_world.translation.z)]=0
        arm=(X[:,2]>rig.matrix_world.translation.z+.95)&(al<.02); push[arm]=0; X[:,:2]+=d_*push[:,None]; mx=max(mx,float(push.max())); FR[f]=((X-Mw[:3,3])@Mw[:3,:3]).astype(np.float32)
    print('rope pressed the coat by up to cm',round(mx*100,1)); return FR
def man(beat):
    d.NF=int(LEN[beat]*FPS); d.animate=animate(beat); d.COATF=f'mv_{beat}.pc2'; d.MANF=f'mv_{beat}_man.blend'; d.HEFT=heft; d.CAPK=1.13; d.OPENK=1.35 if beat=='stair' else 1.; d.LANTK=beat!='rope'; d.POST=dict(stair=steps,rope=rod).get(beat); d.WINDK=((1,8.),(PRE,14. if beat=='walk' else 2.),(PRE+60,18. if beat=='walk' else 2.)); d.man()
def prev(beat,frames,cams,src='g',W=200):
    """fast look: him alone on a plain floor, several cameras"""
    import cv2; bpy.ops.wm.open_mainfile(filepath=f'{R}/mv_{beat}_{src}.blend'); sc=bpy.context.scene; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; r=sc.render; r.engine='CYCLES'; sc.cycles.samples=3; sc.cycles.use_denoising=True; r.resolution_x=W; r.resolution_y=int(W*1.6); r.resolution_percentage=100; sc.cycles.max_bounces=1; r.use_motion_blur=False
    f_=r.image_settings; f_.media_type='IMAGE'; f_.file_format='PNG'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.1
    l=bpy.data.lights.new('k','SUN'); l.energy=3; o=bpy.data.objects.new('k',l); o.rotation_euler=(.8,.3,1.); sc.collection.objects.link(o)
    if src=='g':
        for m in bpy.data.objects['coat'].modifiers:
            if m.type=='CLOTH': m.show_render=m.show_viewport=False
    m=E.flat('gnd',(.25,.22,.18),.9).m
    def quad(v): me=bpy.data.meshes.new('q'); me.from_pydata(v,[],[(0,1,2,3)]); me.materials.append(m); o=bpy.data.objects.new('q',me); sc.collection.objects.link(o)
    if beat=='walk':
        X=np.arange(-49,-36,.12); Y=np.arange(-6,1.5,.10); v=[(x,y,float(G.ground(x,y))) for x in X for y in Y]; ny=len(Y); me=bpy.data.meshes.new('g'); me.from_pydata(v,[],[(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(len(X)-1) for j in range(ny-1)]); me.materials.append(m); o=bpy.data.objects.new('g',me); sc.collection.objects.link(o)
    if beat=='stair':
        for i in range(G.NT):
            a=G.SA(i); z=G.RISE*(i+1); quad([(G.ST[0]+q*math.cos(a+k),G.ST[1]+q*math.sin(a+k),z) for q,k in((.1,-.15),(1.12,-.15),(1.12,.15),(.1,.15))])
    if beat=='rope':
        c=BE['rope'].r*math.cos(BE['rope'].az),BE['rope'].r*math.sin(BE['rope'].az); quad([(c[0]+a,c[1]+b,G.GZ) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]); s_=type('q',(),{})(); az=Rope.az; hd=az+math.pi/2; bpy.ops.mesh.primitive_cylinder_add(radius=.013,depth=4,location=(c[0]+.27*math.cos(hd),c[1]+.27*math.sin(hd),G.GZ+2.3))
    rows=[]
    for az,el,dist,tz in cams:
        row=[]
        for k in frames:
            sc.frame_set(PRE+1+k); p=rig.matrix_world.translation.copy(); b=rig.matrix_world@rig.pose.bones[P+'Hips'].head; hd=rig.rotation_euler.z-math.pi/2+D(az); q=Vector((b.x+dist*math.cos(hd),b.y+dist*math.sin(hd),b.z+dist*math.tan(D(el)))); E.camera(tuple(q),(b.x,b.y,b.z+tz),60); r.filepath='/tmp/pv.png'; bpy.ops.render.render(write_still=True); row.append(cv2.imread('/tmp/pv.png'))
        rows.append(np.hstack(row))
    cv2.imwrite(f'{R}/out/pv_{beat}.jpg',np.vstack(rows))
if __name__=='__main__':
    if sys.argv[1]=='prev': prev(sys.argv[2],[int(q) for q in sys.argv[4].split(',')],[tuple(float(x) for x in q.split('/')) for q in sys.argv[5].split(',')],sys.argv[3])
    c=sys.argv[1]
    if c=='man': man(sys.argv[2])
    if c=='gait': d.NF=int(LEN[sys.argv[2]]*FPS); d.animate=animate(sys.argv[2]); d.man(False); bpy.ops.wm.save_as_mainfile(filepath=f'{R}/mv_{sys.argv[2]}_g.blend')

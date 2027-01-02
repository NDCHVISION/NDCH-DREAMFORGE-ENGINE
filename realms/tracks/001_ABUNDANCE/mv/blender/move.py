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
CURL=1.32; _F={}; BAR={}; GRIP=json.load(open(R+'/grip.json')) if os.path.exists(R+'/grip.json') else {}      # BAR: which hand is closed on what (rope, rail), solved in gripsolve.py
def fist(rig,s):
    """centre of the hollow of the closed fist and the line through it (little finger to index), in the hand bone's own axes"""
    if s in BAR: g=GRIP[f'{s}_{BAR[s]}']; return Vector(g['c']),Vector(g['a'])
    if s not in _F:
        K.fingers(rig,s,CURL); bpy.context.view_layer.update(); pb=rig.pose.bones; I=pb[P+s+'Hand'].matrix.inverted(); h=lambda n:I@pb[P+s+'Hand'+n].head; q=[h('Middle1'),h('Middle2'),h('Middle3'),I@pb[P+s+'HandMiddle3'].tail,h('Ring1'),h('Ring2'),h('Ring3'),I@pb[P+s+'HandRing3'].tail]; _F[s]=(sum(q,Vector())/8,(h('Index1')-h('Pinky1')).normalized())
    return _F[s]
TH=json.load(open(R+'/thumb.json')) if os.path.exists(R+'/thumb.json') else None
def close(rig,s,cu=None):
    """fist closed on what it holds, thumb across the fingers"""
    if s in BAR:
        g=GRIP[f'{s}_{BAR[s]}']; k=1. if cu is None else cu/CURL
        for f,q in g['f'].items():
            for i in(1,2,3): K.bend(rig,s,f,i,q[i-1]*k)
        for i in(1,2,3): b=rig.pose.bones[f'{P}{s}HandThumb{i}']; b.rotation_mode='XYZ'; b.rotation_euler=tuple(x*k for x in g['t'][i*3-3:i*3])
        return
    K.fingers(rig,s,cu or CURL)
    if TH:
        for i in(1,2,3): b=rig.pose.bones[f'{P}{s}HandThumb{i}']; b.rotation_mode='XYZ'; b.rotation_euler=tuple(TH[s][i*3-3:i*3])
def fistrot(rig,s,ax,y):
    """world rotation that lays the fist's line along ax with the hand pointing towards y"""
    c,a=fist(rig,s); ax=ax.normalized(); y=(y-ax*y.dot(ax)).normalized(); yl=Vector((0,1,0)); yl=(yl-a*yl.dot(a)).normalized(); src=Matrix((a,yl,a.cross(yl))).transposed(); dst=Matrix((ax,y,ax.cross(y))).transposed(); return dst@src.inverted(),c
def bump(x,c,w): return math.exp(-((x-c)/w)**2)
def cyc(x,T): return (x+T/2)%T-T/2
# ------------------------------------------------------------------ walk, uphill in the mud
SW=[float(x) for x in os.environ.get('SW','.045,.25').split(',')]      # walk swing foot: most it may lift, and how much of the capture's lift stays
WK=[float(x) for x in os.environ.get('WK','.68,4.5,.45,.020').split(',')]      # walk: stride against the capture, forward lean in degrees, how much of its swing stays, hip height
class Walk:
    clip='heavy'; X0=-35.2; TEMPO=float(os.environ.get('WT','.78')); LEAN=-.03; HEAD=-.12
    def __init__(s,rig):
        L.clipc('heavy'); s.Tc=K._C['heavy'][0][-1]; s.rig=rig; s.c0=.10; s.tg={}; xs=np.arange(-52,-16,.05); z=np.array([float(G.ground(x,G.track_y(x))) for x in xs]); k=np.hanning(25); k/=k.sum(); s.xs=xs; s.zs=np.convolve(np.pad(z,12,'edge'),k,'valid')
        vl=bpy.context.view_layer; pb=rig.pose.bones; q=[]
        for c in np.linspace(0,s.Tc,49)[:-1]:
            K.pose_at(rig,'heavy',c); vl.update(); h=lambda n:np.array(pb[P+n].head); y=lambda a,b:math.atan2((h(a)-h(b))[1],(h(a)-h(b))[0]); q.append((h('Hips')[0],y('LeftArm','RightArm'),y('LeftUpLeg','RightUpLeg')))
        s.q=np.array(q); s.m=s.q.mean(0); s.qt=np.linspace(0,s.Tc,49)[:-1]
        s.steps={}
    def steady(s,rig,c):
        """an uphill grind, not a bounce: the captured hip drop is kept at 55% and the chest holds its lean"""
        pb=rig.pose.bones; vl=bpy.context.view_layer; Tc=s.Tc
        if not hasattr(s,'B0'):
            q=[]
            for x in np.linspace(0,Tc,33)[:-1]: K.pose_at(rig,'heavy',x); vl.update(); v=pb[P+'Neck'].head-pb[P+'Hips'].head; q.append((pb[P+'Hips'].head.z,math.atan2(-v.y,v.z)))
            s.LQ={}
            for n_ in('Arm','ForeArm'):
                m_=np.zeros(4); r_=None
                for x in np.linspace(0,Tc,17)[:-1]: K.pose_at(rig,'heavy',x); v=np.array(pb[P+'Left'+n_].rotation_quaternion); r_=v if r_ is None else r_; m_+=v*(1 if v@r_>=0 else -1)
                s.LQ[n_]=Quaternion(m_/np.linalg.norm(m_))
            s.B=np.array(q); s.B0=s.B.mean(0); K.pose_at(rig,'heavy',c%Tc)
        vl.update(); f=lambda k:float(np.interp(c%Tc,np.linspace(0,Tc,33),np.r_[s.B[:,k],s.B[0,k]]))-s.B0[k]
        q=pb[P+'Hips']; q.location=q.location+q.bone.matrix_local.to_quaternion().inverted()@Vector((0,0,-.45*f(0)-.012)); vl.update(); g=-.62*f(1); AL.rot(rig,'Spine','X',g*.5); AL.rot(rig,'Spine1','X',g*.5)
    def nat(s,k,c): return np.interp(c%s.Tc,np.r_[s.qt,s.Tc],np.r_[s.q[:,k],s.q[0,k]])-s.m[k]
    def surf(s,x,y): return float(G.ground(x,y))
    def even(s,u):
        """the capture favours one leg: both steps get the same time"""
        a=GT.STANCE['heavy']['Left'][0]; d_=(a+s.Tc/2)-GT.STANCE['heavy']['Right'][0]; return u-d_*(1-math.cos(2*math.pi*(u-a)/s.Tc))/2
    def cl(s,t): return s.even(s.c0+(t+PRE/FPS)*s.TEMPO+.012*math.sin(t*1.6))      # no metronome
    def frame(s,t):
        x=s.X0+WK[0]*GT.V['heavy']*s.cl(t); y=float(G.track_y(x)); hd=math.atan2(float(G.track_y(x+.6)-G.track_y(x-.6)),1.2); return x,y,hd
    def at_c(s,c): x=s.X0+WK[0]*GT.V['heavy']*c; y=float(G.track_y(x)); hd=math.atan2(float(G.track_y(x+.6)-G.track_y(x-.6)),1.2); return x,y,hd
    def target(s,sd,n):
        if (sd,n) not in s.tg:
            c=GT.MID['heavy'][sd]+n*s.Tc; K.pose_at(s.rig,'heavy',c%s.Tc); bpy.context.view_layer.update(); b,_,yw=GT.foot(s.rig,sd); x,y,hd=s.at_c(c); r=np.random.default_rng(n*2+(sd=='Left')+40).normal(0,1,2)*[.012,.010]; f=-b.y+r[0]; w=b.x*1.12+r[1]; p=(x+math.cos(hd)*f-math.sin(hd)*w,y+math.sin(hd)*f+math.cos(hd)*w); g=(s.surf(p[0]+.12*math.cos(hd),p[1]+.12*math.sin(hd))-s.surf(p[0]-.12*math.cos(hd),p[1]-.12*math.sin(hd)))/.24; s.tg[sd,n]=(p[0],p[1],s.surf(*p),hd,math.atan(g))
        return s.tg[sd,n]
    def pose(s,t,log):
        rig=s.rig; pb=rig.pose.bones; vl=bpy.context.view_layer; c=s.cl(t); Tc=s.Tc
        T0={}                                                       # targets first: they borrow the rig
        for sd in('Left','Right'):
            a,b=GT.STANCE['heavy'][sd]; n=math.floor((c-a)/Tc); T0[sd]=(n,a+n*Tc,b+n*Tc,s.target(sd,n),s.target(sd,n+1))
        K.pose_at(rig,'heavy',c%Tc); s.steady(rig,c); RA={q:K_[q] for q in('Arm','ForeArm','Hand')} if (K_:=s.steps.get('RA')) else None
        if RA:
            for q in RA: b=pb[P+'Right'+q]; b.rotation_quaternion=slerp(b.rotation_quaternion,RA[q],.45)
        vl.update(); lc=[GT.STANCE['heavy'][q][0] for q in('Left','Right')]
        load=sum(bump(cyc(c-a-.17,Tc),0,.13) for a in lc)                  # the body comes down into the new leg, then rises over it
        lat=s.nat(0,c-.02)*.75; yawS=s.nat(1,c-.04); yawH=s.nat(2,c)
        Lw=math.sin(2*math.pi*(c-.24-.17+Tc*.25)/Tc)                          # + when he is over the left leg
        AL.rot(rig,'Spine','X',s.LEAN); AL.rot(rig,'Spine1','X',s.LEAN+.03*load); AL.rot(rig,'Spine1','Z',-.22*yawS); AL.rot(rig,'Spine2','Z',-.30*yawS); AL.rot(rig,'Spine2','Y',.050*Lw)
        for q in('Left','Right'): AL.rot(rig,q+'Shoulder','Y',(.045 if q=='Right' else -.045)*bump(cyc(c-lc[q=='Right']-.23,Tc),0,.14)*-1)
        AL.rot(rig,'Neck','X',-.02); AL.rot(rig,'Head','X',s.HEAD-.030*load); AL.rot(rig,'Head','Z',-.25*yawS+.05*math.sin(t*.9)); AL.rot(rig,'Head','Y',-.040*Lw)
        
        vl.update(); v_=pb[P+'Neck'].head-pb[P+'Hips'].head; now=math.atan2(-v_.y,v_.z); dl=D(WK[1])+WK[2]*(now-D(20.8))-now; AL.rot(rig,'Hips','X',dl*.40); vl.update(); AL.rot(rig,'Spine','X',dl*.30); AL.rot(rig,'Spine1','X',dl*.30); AL.rot(rig,'Head','X',-dl*.55); vl.update()      # he leans into the hill, he does not fall into it
        for n_ in('Arm','ForeArm'): b_=pb[P+'Left'+n_]; b_.rotation_quaternion=slerp(s.LQ[n_],b_.rotation_quaternion,.80)      # the free arm swings easy from a soft elbow
        vl.update(); AL.rot(rig,'LeftForeArm','X',-D(16)); AL.rot(rig,'LeftArm','X',D(7))
        AL.rot(rig,'RightShoulder','Y',.07); L.swing(rig,D(9)); AL.rot(rig,'LeftArm','Y',D(-2))
        x,y,hd=s.frame(t); z=float(np.interp(x,s.xs,s.zs)); fw=.018*math.sin(4*math.pi*(c-.30)/Tc)
        MW=Matrix.Translation(Vector((x+math.cos(hd)*(fw+.03)-math.sin(hd)*lat,y+math.sin(hd)*(fw+.03)+math.cos(hd)*lat,z+WK[3]-.018*load)))@Matrix.Rotation(hd+math.pi/2,4,'Z')
        rig.matrix_world=MW; vl.update()
        for sd,(n,a,b,A,B) in T0.items():
            ft=pb[P+sd+'Foot']; to=pb[P+sd+'ToeBase']
            if c<=b:
                w,g,sh=setfoot(rig,MW,sd,A,A[3]-hd,-A[4],s.surf,True); log.append((t,sd,n,'st',w.copy(),g,sh)); s.lastfoot=getattr(s,'lastfoot',{}); s.lastfoot[sd]=(n,MW@ft.head,(MW@ft.matrix).to_quaternion(),to.rotation_quaternion.copy())
            elif getattr(s,'lastfoot',{}).get(sd,(None,))[0]==n:
                P0,Q0,T0_=s.lastfoot[sd][1:]; u=min(1.,(c-b)/(a+Tc-b)); P1,Q1=s.land(sd,a+Tc,B); cb_=lambda x:x*x*(3-2*x); e=cb_(u); e2=cb_(min(1,u/.88)); A_=P0.lerp(P1,e*.55+e2*.45); A_.z+=SW[0]*math.sin(math.pi*u)**1.5; Q=slerp(Q0,Q1,S01(min(1,u/.75))); cur=(MW@ft.matrix).to_quaternion(); Rr=(MW.to_quaternion().inverted()@(Q@cur.inverted())@MW.to_quaternion()).to_matrix(); MI=MW.inverted(); to_=to.rotation_quaternion.copy(); to.rotation_quaternion=slerp(T0_,to_,S01(min(1,u/.35))); vl.update()
                for _ in range(4):
                    GT.reach(rig,sd,MI@A_,Rr if _==0 else Matrix.Identity(3)); vl.update(); b2,so2=soles(rig,sd); gp=min((MW@q).z-s.surf((MW@q).x,(MW@q).y) for q in so2); need=.012*math.sin(math.pi*u)-gp
                    if need<=.0005: break
                    A_.z+=need      # the toe clears the slope
                log.append((t,sd,n,'sw',MW@b2,gp*1000,0.))
            else:
                u=(c-b)/(a+Tc-b); ba,_=soles(rig,sd); nw=MW@ba; q0=s.off(sd,b,n,A); q1=s.off(sd,a+Tc,n+1,B); k=S01(u); W=Vector((nw.x,nw.y,0))+q0*(1-k)+q1*k; low=min((MW@q).z for q in soles(rig,sd)[1]); zg=max(s.surf(W.x,W.y),s.surf(W.x+.14*math.cos(hd),W.y+.14*math.sin(hd))); lift=max(.022*math.sin(math.pi*u),min(SW[0],(low-z+.04)*SW[1])*math.sin(math.pi*min(1,u))**.8)
                w,g,sh=setfoot(rig,MW,sd,(W.x,W.y,zg+lift),(A[3]*(1-k)+B[3]*k)-hd,-(A[4]*(1-k)+B[4]*k),s.surf,False); log.append((t,sd,n,'sw',w.copy(),g,sh))
        return MW
    def land(s,sd,c,T):
        """where the ankle is, and how the boot is turned, the moment it lands"""
        k=('land',sd,round(c,4))
        if k not in s.steps:
            pb=s.rig.pose.bones; sv={b.name:(b.rotation_quaternion.copy(),b.location.copy()) for b in pb if b.rotation_mode=='QUATERNION'}; m=s.rig.matrix_world.copy(); K.pose_at(s.rig,'heavy',c%s.Tc); bpy.context.view_layer.update(); x,y,hd=s.at_c(c); MW=Matrix.Translation((x,y,0))@Matrix.Rotation(hd+math.pi/2,4,'Z'); Rz=rotm(T[3]-hd,'Z')@rotm(-T[4],'X'); an=pb[P+sd+'Foot'].head.copy(); ball,so=soles(s.rig,sd); Wl=MW.to_3x3(); pts=[Rz@(q-ball) for q in so]; z=max(s.surf(T[0]+(Wl@q).x,T[1]+(Wl@q).y)-(Wl@q).z for q in pts[:2]); s.steps[k]=(Vector((T[0],T[1],z))-Wl@(Rz@(ball-an)),(Wl@Rz@pb[P+sd+'Foot'].matrix.to_3x3()).to_quaternion())
            for q,(r,l) in sv.items(): pb[q].rotation_quaternion=r; pb[q].location=l
            s.rig.matrix_world=m; bpy.context.view_layer.update()
        return s.steps[k]
    def off(s,sd,c,n,T):
        """difference between the pinned spot and where the clip has the foot at clip time c"""
        k=(sd,round(c,4)); 
        if k not in s.steps: 
            sv={b.name:(b.rotation_quaternion.copy(),b.location.copy()) for b in s.rig.pose.bones if b.rotation_mode=='QUATERNION'}; K.pose_at(s.rig,'heavy',c%s.Tc); m=s.rig.matrix_world.copy(); bpy.context.view_layer.update(); b,_,_=GT.foot(s.rig,sd); x,y,hd=s.at_c(c); W=Matrix.Translation((x,y,0))@Matrix.Rotation(hd+math.pi/2,4,'Z')@b; s.steps[k]=Vector((T[0]-W.x,T[1]-W.y,0))
            for q,(r,l) in sv.items(): s.rig.pose.bones[q].rotation_quaternion=r; s.rig.pose.bones[q].location=l
            s.rig.matrix_world=m; bpy.context.view_layer.update()
        return s.steps[k]
SP=[float(x) for x in os.environ.get('SP','1.2,.12,.10,.055,6').split(',')]      # stair swing: rise speed, when it goes forward, draw-back, arc, toe
# ------------------------------------------------------------------ the spiral stair: one boot to a tread, lantern held up clear of the rail
class Stair:
    clip='upstairs'; I0=8; RB=.72; TEMPO=1.12; LS='Left'; BIAS=.02; DRIVE=1.35; BALL=.24; BALLI=.03
    def __init__(s,rig):
        L.clipc('upstairs'); s.Tc=K._C['upstairs'][0][-1]; s.rig=rig; vl=bpy.context.view_layer; pb=rig.pose.bones; z=[]
        for c in(0,s.Tc-1e-4): K.pose_at(rig,'upstairs',c); vl.update(); z.append(pb[P+'Hips'].head.z)
        s.rise=z[1]-z[0]; print('clip rise per cycle',round(s.rise,3),'stair',round(2*G.RISE,3)); s.steps={}
    def surf(s,x,y): return 0.
    def cl(s,t): return .05+(t+PRE/FPS)*s.TEMPO+.015*math.sin(t*2.1)
    def tread(s,i): return G.RISE*(i+1)
    def pt(s,i,r): a=G.SA(i); return G.ST[0]+r*math.cos(a),G.ST[1]+r*math.sin(a),a
    def target(s,sd,n): i=s.I0+2*n+(sd=='Right'); r=s.RB+(.105 if sd=='Right' else -.060); x,y,a=s.pt(i+(s.BALL if sd=='Right' else s.BALLI),r); return Vector((x,y,s.tread(i))),a,i
    def pose(s,t,log):
        rig=s.rig; pb=rig.pose.bones; vl=bpy.context.view_layer; Tc=s.Tc; c=s.cl(t); fr=(c%Tc)/Tc; i=s.I0+2*(c-GT.MID['upstairs']['Left'])/Tc
        K.pose_at(rig,'upstairs',c%Tc); q=pb[P+'Hips']; q.location=q.location-q.bone.matrix_local.to_quaternion().inverted()@Vector((0,0,s.rise*(fr-.48))); vl.update(); lc=[GT.STANCE['upstairs'][q][0] for q in('Left','Right')]; load=sum(bump(cyc(c-a-.16,Tc),0,.14) for a in lc); Lw=math.sin(2*math.pi*(c-.24-.20+Tc*.25)/Tc)
        AL.rot(rig,'Spine','X',.05+.05*load); AL.rot(rig,'Spine1','X',.04+.05*load); AL.rot(rig,'Spine2','Y',.045*Lw); AL.rot(rig,'Head','X',-.16-.02*load); AL.rot(rig,'Head','Z',.10+.05*math.sin(t*1.3)); AL.rot(rig,'Neck','Z',.10)
        x,y,a=s.pt(i+s.BIAS,s.RB); hd=a+math.pi/2; lat=.026*Lw; z=G.RISE*(i+1)-.012-.215-.020*load; ra=lat*-1
        MW=Matrix.Translation(Vector((x+math.cos(a)*ra,y+math.sin(a)*ra,z)))@Matrix.Rotation(hd+math.pi/2,4,'Z'); rig.matrix_world=MW; vl.update()
        hz=pb[P+'Hips'].head.z; s.dbg=(round(i,2),round((MW@pb[P+'Hips'].head).z-G.RISE*(i+1),3))
        for sd in('Left','Right'):
            a0,b0=GT.STANCE['upstairs'][sd]; n=math.floor((c-a0)/Tc); a1=a0+n*Tc; b1=b0+n*Tc; A,aa,ia=s.target(sd,n); B,ab,ib=s.target(sd,n+1)
            if c<=b1: fl=lambda q,r,Z=A.z+(.009*S01((c-b1+.19)/.13) if sd=='Right' else .0095*(1-S01((c-a1-.14)/.16))):Z; w,g,sh=setfoot(rig,MW,sd,A,(aa-a)*.8,0.,fl,True); log.append((t,sd,n,'st',w.copy(),g,sh))
            else:
                u=(c-b1)/(a1+Tc-b1); kz=S01(min(1,u*SP[0])); kx=S01(max(0,(u-SP[1])/(1-SP[1])))-SP[2]*math.sin(math.pi*min(1,u/.50))**2; r0=(A.xy-Vector(G.ST)).length; aq=aa+(ab-aa)*kx; W=(G.ST[0]+r0*math.cos(aq),G.ST[1]+r0*math.sin(aq),A.z+(B.z-A.z)*kz+SP[3]*math.sin(math.pi*u)**1.1); pt=D(SP[4])*math.sin(math.pi*min(1,u*1.3))**2*(1-u)
                w,g,sh=setfoot(rig,MW,sd,W,(aq-a)*.8,pt,lambda q,r:-99,False); log.append((t,sd,n,'sw',w.copy(),0,sh))
        f=Vector((math.cos(hd),math.sin(hd),0)); out=Vector((math.cos(a),math.sin(a),0))
        # inside hand: the lantern, held up ahead of him over the well of the stair, swinging with each step
        S_=MW@pb[P+'LeftArm'].head; sw=math.sin(4*math.pi*(c-.1)/Tc); tg=S_+f*(.235+.018*sw)-out*(.13+.012*Lw)+Vector((0,0,-.015-.022*load+.012*sw)); Rw,_=fistrot(rig,'Left',out*.9+f*.3,f*.9-out*.25+Vector((0,0,-.10)))
        g,o=armik(rig,'Left',tg,Rw,1.,pole=Vector((.9,.25,-1.))); log.append((t,'ARM',0,'arm',Vector(),g,o))
        # outside hand: closed over the rail, holding while he hauls himself up, then running on ahead
        da=(RA[0]+.060*math.sin(4*math.pi*(c-.02)/Tc))/1.08; ah=a+da; j=(ah-G.SA(0))/math.radians(G.ANG); ta=Vector((-math.sin(ah),math.cos(ah),0)); sl=G.RISE/(math.radians(G.ANG)*1.08); ax=(ta+Vector((0,0,sl))).normalized(); o_=Vector((math.cos(ah),math.sin(ah),0)); C=Vector((G.ST[0]+1.08*math.cos(ah),G.ST[1]+1.08*math.sin(ah),G.RISE*(j+1)+.95)); s.rail=C
        Rw,fc=fistrot(rig,'Right',ax,o_*1.+Vector((0,0,-.30))); g,o=armik(rig,'Right',C-Rw@fc,Rw,1.,pole=Vector(RA[1:4])); log.append((t,'ARM',0,'arm',Vector(),g,o)); return MW
HUP=float(os.environ.get('HUP','.03')); RA=[float(x) for x in os.environ.get('RA','.54,-1.,.3,-.2').split(',')]      # rail hand: how far ahead, and where the elbow points
STW=float(os.environ.get('STW','.50'))      # how wide he stands on the rope
# ------------------------------------------------------------------ the bell rope: he hangs his weight on it
PO=float(os.environ.get('PO','.45')); HT=float(os.environ.get('HT','.95')); YK=float(os.environ.get('YK','.60')); SINK=float(os.environ.get('SINK','.06')); RB=[float(x) for x in os.environ.get('RB','.36,-9.,.35,.35,.62').split(',')]      # rope: how much body travel stays, sideways lean in degrees, how much of its swing stays, how far the weight shift goes
GAP=float(os.environ.get('GAP','.5'))      # how much quicker the change of hands goes
class Rope:
    """the bell rope comes down to him over a block on the ring; he hauls it hand over hand (captured move). A hand on the rope moves exactly as the rope moves"""
    clip='haul'; HZ=G.GZ; r=6.02; az=D(20.); LS=None; TH=D(31); RR=.0150; G=[]; C0=float(os.environ.get('C0','84'))/24.; TILT=D(0); LIFT=float(os.environ.get('LIFT','.21')); Y0=float(os.environ.get('Y0','-.398'))
    def __init__(s,rig):
        L.clipc('haul'); s.rig=rig; s.p=Vector((s.r*math.cos(s.az),s.r*math.sin(s.az),G.GZ)); s.hd=s.az+math.pi*.5; s.f=Vector((math.cos(s.hd),math.sin(s.hd),0)); s.l=Vector((-s.f.y,s.f.x,0)); s.feet=None; s.steps={}
        s.yaw=s.hd+math.pi/2+s.YAW; s.M0=Matrix.Translation(s.p)@Matrix.Rotation(s.yaw,4,'Z'); vl=bpy.context.view_layer; pb=rig.pose.bones; Tc=K._C['haul'][0][-1]; ts=np.arange(0,Tc-1e-3,1/24.); q=[]
        for t in ts: K.pose_at(rig,'haul',t); vl.update(); q.append([-pb[P+k+'Hand'].head.x/math.cos(s.TH) for k in('Left','Right')])
        s.ts=ts; q=np.array(q); q=.22+(q-.22)*np.array([.95,.46])*HT+np.array([0,.03]); k=np.hanning(5); k/=k.sum(); q=np.stack([np.convolve(np.pad(q[:,i],2,'edge'),k,'valid') for i in(0,1)],1)
        v=np.gradient(q,axis=0)*24
        s.q=q; s.v=v; s.build()
    YAW=math.pi; CYC=[]
    def build(s):
        q=s.q; n=len(q); on=np.ones((n,2)); ivL=[];ivR=[]
        for h,iv in((0,ivL),(1,ivR)):
            up=s.v[:,h]>.25; i=0
            while i<n:
                if up[i]:
                    j=i
                    while j+1<n and (up[j+1] or up[min(n-1,j+3)]): j+=1
                    if q[j,h]-q[i,h]>.15 and i>70: iv.append([i-1,j+1])
                    i=j+1
                else: i+=1
        ivL=[x for x in ivL if x[1]<395]; ivR=[x for x in ivR if x[1]<395]
        for x in ivR:
            for y in ivL:
                if y[0]<x[0]<y[1]+2: x[0]=y[1]+2                       # the right hand waits until the left has the rope
                if x[1]-x[0]<9: x[1]=x[0]+9
        s.iv=(ivL,ivR); print('regrips left',ivL,'right',ivR)
        S=np.zeros(n); st=0.
        for i in range(1,n):
            on_=[h for h in(0,1) if not any(a<i<=b for a,b in s.iv[h])]; dv=np.mean([s.v[i,h] for h in on_]) if on_ else 0.; st+=max(-dv,0. if len(on_)==2 else -.0)/24.; S[i]=st
        k=np.hanning(9); k/=k.sum(); S=np.convolve(np.pad(S,4,'edge'),k,'valid'); s.S=S; A=np.zeros((n,2)); s.off=np.zeros((n,2))
        for h in(0,1):
            iv=s.iv[h]; ch=[0]+[x for y in iv for x in y]+[n-1]
            for m in range(0,len(ch)-1,2):
                a,b=ch[m],ch[m+1]; a2=max(a,70); mid=slice(a2,max(a2+1,b)); c=np.mean(q[mid,h]+S[mid]); A[a:b+1,h]=c-S[a:b+1]
            for a,b in iv:
                u=np.linspace(0,1,b-a+1); e=u*u*(3-2*u); A[a:b+1,h]=A[a,h]*(1-e)+A[b,h]*e; s.off[a:b+1,h]=np.sin(math.pi*u)**.8
        s.A=A; open(R+'/mv_ropeline.json','w').write(json.dumps(dict(S=S.tolist(),A=A.tolist(),off=s.off.tolist()))); Rope.WARP=None; Rope.ct(0.)
    @staticmethod
    def ct(t):
        """clip time at shot time t: the pulls keep their pace, the gaps between them (hands changing over, rope still) go quicker"""
        if Rope.WARP is None:
            S=np.array(json.load(open(R+'/mv_ropeline.json'))['S']); v=np.gradient(S)*24; l=np.clip(v/.25,0,1); k=np.hanning(13); k/=k.sum(); l=np.convolve(np.pad(l,6,'edge'),k,'valid'); h=1/240.; c=Rope.C0-2.; T=[-2./Rope.TEMPO]; C=[c]
            while T[-1]<9.: c+=h*Rope.TEMPO*(1. if c<Rope.C0 else 1+GAP*(1-float(np.interp(c*24,np.arange(len(l)),l)))); T.append(T[-1]+h); C.append(c)
            Rope.WARP=(np.array(T),np.array(C))
        return float(np.interp(t,*Rope.WARP))
    WARP=None
    def at(s,arr,t): x=np.clip(Rope.ct(t)*24,0,len(arr)-1.001); i=int(x); w=x-i; return arr[i]*(1-w)+arr[i+1]*w
    TEMPO=1.05
    def surf(s,x,y): return G.GZ
    def line(s): return Vector((0.,s.Y0,s.HP+s.LIFT)),Vector((-math.cos(s.TH),0,math.sin(s.TH)))
    HP=.90
    def mean(s,rig,ct):
        """where his hips sit on average over the shot"""
        if not hasattr(s,'hm'):
            q=[]
            for x in np.linspace(s.C0,Rope.ct(6.5),40): K.pose_at(rig,'haul',x,inplace=False); bpy.context.view_layer.update(); B_=rig.pose.bones; u_=B_[P+'LeftArm'].head-B_[P+'RightArm'].head; q.append((*B_[P+'Hips'].head[:2],math.atan2(u_.y,u_.x)))
            q=np.array(q); q[:,2]=np.unwrap(q[:,2]); s.hm=q.mean(0); print('shoulder turn deg',np.degrees(q[:,2].min()-s.hm[2]).round(),np.degrees(q[:,2].max()-s.hm[2]).round()); K.pose_at(rig,'haul',ct,inplace=False); bpy.context.view_layer.update()
    def pose(s,t,log):
        rig=s.rig; pb=rig.pose.bones; vl=bpy.context.view_layer; ct=Rope.ct(t); K.pose_at(rig,'haul',ct,inplace=False); ld=s.load(t); q_=pb[P+'Hips']; vl.update(); h_=q_.head.copy(); s.mean(rig,ct); u_=pb[P+'LeftArm'].head-pb[P+'RightArm'].head; yd=cyc(math.atan2(u_.y,u_.x)-s.hm[2],2*math.pi); q_.location=q_.location+q_.bone.matrix_local.to_quaternion().inverted()@Vector(((s.hm[0]-h_.x)*(1-RB[0]),(s.hm[1]-h_.y)*(1-RB[0]),0)); q_.location=q_.location+q_.bone.matrix_local.to_quaternion().inverted()@Vector(((.105*ld-.045*(1-ld))*RB[3]-.030-.045*s.steps_(t)[2]*RB[3],.02*ld+.112*s.passing(t)*RB[4],-SINK*ld-.006+HUP)); vl.update(); MW=s.M0.copy(); rig.matrix_world=MW; vl.update()
        br=math.sin(2*math.pi*t/2.4); AL.rot(rig,'Spine2','X',-.012*br); AL.rot(rig,'Spine1','Z',-.12); AL.rot(rig,'Spine2','Z',-.16); AL.rot(rig,'Neck','Z',-.18); AL.rot(rig,'Head','Z',-.34); AL.rot(rig,'Head','X',-.06)
        if s.feet is None:
            sv={b.name:(b.rotation_quaternion.copy(),b.location.copy()) for b in pb if b.rotation_mode=='QUATERNION'}; K.pose_at(rig,'haul',90/24.,inplace=False); vl.update(); s.feet={}
            for q in('Left','Right'): b_,_,y_=GT.foot(rig,q); s.feet[q]=(MW@b_,y_)
            for q,(r_,l_) in sv.items(): pb[q].rotation_quaternion=r_; pb[q].location=l_
            vl.update()
        AL.rot(rig,'Spine','Y',-.15*ld); AL.rot(rig,'Spine1','Y',-.09*ld); vl.update(); v_=pb[P+'Neck'].head-pb[P+'Hips'].head; now=math.atan2(v_.x,v_.z); dl=D(RB[1])+RB[2]*(now-D(-14.3))-now; AL.rot(rig,'Hips','Y',dl*.2); vl.update(); AL.rot(rig,'Spine','Y',dl*.4); AL.rot(rig,'Spine1','Y',dl*.4); AL.rot(rig,'Head','Y',-dl*.5); vl.update(); AL.rot(rig,'Spine1','Z',-yd*(1-YK)*.5); AL.rot(rig,'Spine2','Z',-yd*(1-YK)*.5); AL.rot(rig,'Head','Z',yd*(1-YK)*.6); vl.update()      # the arms and legs do the hauling, the trunk holds
        kR,kL,_=s.steps_(t); cx=(s.feet['Left'][0]+s.feet['Right'][0])/2; ux=(s.feet['Right'][0]-s.feet['Left'][0]).normalized()
        for q,(W,yaw) in s.feet.items():                                       # a shorter stance; on the reach he re-plants, front boot first, then the back one
            k=kR if q=='Right' else kL; W2=cx+(W-cx)*STW+ux*(.12*S01(k)); up=math.sin(math.pi*k) if 0<k<1 else 0.; yw=yaw-GT.foot(rig,q)[2]
            if up: w_,g,sh=setfoot(rig,MW,q,(W2.x,W2.y,G.GZ+.055*up),yw,D(10)*up,s.surf,False); log.append((t,q,round(k,2),'sw',w_.copy(),0,sh))
            else: w_,g,sh=setfoot(rig,MW,q,W2,yw,(D(19)*(1-ld) if q=='Left' else D(13)*ld),s.surf,True); log.append((t,q,int(k),'st',w_.copy(),g,sh))
        P0,d_=s.line(); R3=MW.to_3x3(); a_=s.at(s.A,t); of=s.at(s.off,t); s.hands=[]; s.open={}
        for h,(q,sg) in enumerate((('Left',1),('Right',-1))):
            c=P0+d_*float(a_[h])+Vector((0,-.004,.042 if sg>0 else -.042))*float(of[h]); sh=pb[P+q+'Shoulder']
            for _ in range(6):                                               # he reaches from the shoulder, not just the arm
                S=pb[P+q+'Arm'].head; ln=(pb[P+q+'ForeArm'].head-S).length+(pb[P+q+'Hand'].head-pb[P+q+'ForeArm'].head).length; need=(c-S).length-(ln+.036)
                if need<=0: break
                h_=sh.head.copy(); u1=(S-h_).normalized(); u2=(S+(c-S).normalized()*min(.03,need+.004)-h_).normalized(); qr=u1.rotation_difference(u2).to_matrix().to_4x4(); sh.matrix=Matrix.Translation(h_)@qr@Matrix.Translation(-h_)@sh.matrix; vl.update()
            S=pb[P+q+'Arm'].head; ac=Vector((0,-1.,0)); y=(ac*math.cos(s.TILT)*.9+d_*0+(c-S).normalized()*.5+Vector((0,0,.15))); ax=(d_*math.cos(s.TILT)-ac*math.sin(s.TILT)).normalized(); Rw,fc=fistrot(rig,q,R3@ax,R3@y); g,o=armik(rig,q,MW@c-Rw@fc,Rw,1.,pole=Vector((1.15,.32,-.45) if sg>0 else (-1.15-PO*s.passing(t),-.05-.55*s.passing(t),-.75+.40*s.passing(t)))); log.append((t,'ARM',0,'arm',Vector(),g*(1-min(1,of[h]*3)),o)); s.G.append((round(t,2),q,round(g),round(float(of[h]),2))); s.hands.append((MW@c,float(of[h]))); s.open[q]=float(of[h])
        s.pull=float(s.at(s.S,t)); return MW
    LOOK=0.
    def steps_(s,t):
        """front and back boot each step once towards the bell while the rope is slack: (front, back, body)"""
        if not hasattr(s,'SW'):
            ts=np.arange(0,6.5,1/24.); l=np.array([s.load(x) for x in ts]); w=[]; i=0
            while i<len(ts):
                if l[i]<.30:
                    j=i
                    while j+1<len(ts) and l[j+1]<.30: j+=1
                    if ts[j]-ts[i]>.45: w.append((ts[i],ts[j]))
                    i=j+1
                else: i+=1
            s.SW=[x for x in w if x[0]>.3] or w; print('reach windows',[(round(a,2),round(b,2)) for a,b in s.SW])
        a,b=s.SW[0]; c=a+(b-a)*.5; r=lambda a,b:min(1.,max(0.,(t-a)/(b-a))); kR=r(a,a+min(.42,(b-a)*.5)); kL=r(b-min(.42,(b-a)*.5),b); return kR,kL,S01(r(a,b))
    def passing(s,t):
        """he rocks back while the front hand holds the rope at his chest"""
        return max([bump(t,float(np.interp(((a+b)/2+13)/24.,Rope.WARP[1],Rope.WARP[0])),.60) for a,b in s.iv[0]]+[0.])
    def load(s,t):
        """0 while he reaches, 1 while his weight is on the rope; the hips lead the hands by a tenth of a second"""
        if not hasattr(s,'LD'): v=np.gradient(s.S)*24; l=np.clip(v/.30,0,1); k=np.hanning(15); k/=k.sum(); s.LD=np.convolve(np.pad(l,7,'edge'),k,'valid')
        return float(s.at(s.LD,t+.10))
BE=dict(walk=Walk,stair=Stair,rope=Rope)
def animate(beat):
    def go(rig):
        vl=bpy.context.view_layer; pb=rig.pose.bones; rig.rotation_mode='XYZ'; rig.animation_data_clear(); rig.location=(0,0,0); rig.rotation_euler=(0,0,0); b=BE[beat](rig); BAR.clear(); BAR.update(dict(rope=dict(Left='rope',Right='rope'),stair=dict(Right='rail',Left='wire'),walk=dict(Right='wire')).get(beat,{}))
        if beat=='walk': L.clipc('walk'); K.pose_at(rig,'walk',.915); vl.update(); b.steps['RA']={q:pb[P+'Right'+q].rotation_quaternion.copy() for q in('Arm','ForeArm','Hand')}
        log=[]; last={}; e=bpy.data.objects['LANTERN']; e.rotation_mode='XYZ'; pend=np.zeros(2); pv=np.zeros(2); pw=pvw=None; H=[]; hide=beat=='rope'; lyw=None
        for f in range(1,PRE+d.NF+4):
            t=(f-1-PRE)/FPS; lg=[]; MW=b.pose(t,lg); ez=min(1.,(f-1)/20.)
            if ez<1:
                for q in pb:
                    if q.name.replace(P,'') in K.MAIN: q.rotation_quaternion=slerp(Quaternion(),q.rotation_quaternion,S01(ez)); q.location=q.location*S01(ez)
            LS=getattr(b,'LS','Right') or 'Right'
            if beat=='rope':
                for q_ in('Left','Right'): close(rig,q_,CURL*(1-.34*b.open[q_]))
            elif beat=='stair': close(rig,'Left'); close(rig,'Right')
            else: close(rig,'Right'); K.fingers(rig,'Left',1.25+.05*math.sin(t*2))
            for q in pb: q.scale=(1,1,1)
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
                fc,fa=fist(rig,LS); hm=rig.matrix_world@pb[P+LS+'Hand'].matrix; g=hm@fc; av=hm.to_3x3()@fa; yw=math.atan2(av.y,av.x); yw=yw if lyw is None else lyw+cyc(yw-lyw,math.pi); lyw=yw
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
        if beat=='rope': print('  hand off the rope mm (gripping)',[x for x in Rope.G if x[0]>=0 and x[2]>3 and x[3]<.1][::6])
    return go
HF=[float(x) for x in os.environ.get('HF','.40,.60').split(',')]      # coat: how far the hem answers his movement, how soon it settles
def heft(RAW,skirt,rig):
    """heavy wool: the skirt hangs from the belt like a damped pendulum, so the hem answers the hips late and settles after they stop"""
    sc=bpy.context.scene; F=len(RAW); W=[]; pb=rig.pose.bones
    for f in range(1,F+1): sc.frame_set(f); M=rig.matrix_world.copy(); a=M@pb[P+'LeftUpLeg'].head; c=M@pb[P+'RightUpLeg'].head; W.append((*(M@pb[P+'Hips'].head),math.atan2((a-c).y,(a-c).x),M.to_euler().z))
    W=np.array(W); W[:,3]=np.unwrap(W[:,3]); W[:,4]=np.unwrap(W[:,4]); v=np.gradient(W[:,:2],axis=0)*FPS; ac=np.gradient(v,axis=0)*FPS; ac=np.clip(ac,-6,6); om=4.4; ze=HF[1]; o=np.zeros(2); ov=np.zeros(2); y=W[0,3]; yv=0.; O=[]
    for f in range(F):
        for _ in range(8): h=1/FPS/8; ov+=(-om*om*o-2*ze*om*ov-ac[f]*HF[0]*(f>20))*h; o+=ov*h; yv+=((W[f,3]-y)*46-yv*5.6)*h; y+=yv*h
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
    global ARMW; import sleeves; w_=sleeves.wts(bpy.data.objects['coat']); ARMW=sum(w_(s+k) for s in('Left','Right') for k in('Arm','ForeArm','Hand'))
    r=Rope; n=len(skirt); mx=0; P0=np.array([0.,r.Y0,r.HP+r.LIFT]); d_=np.array([-math.cos(r.TH),0,math.sin(r.TH)])
    for f in range(len(FR)):
        X=FR[f]; v=X-P0; al=v@d_; q=v-al[:,None]*d_; dz=np.abs(q@np.array([math.sin(r.TH),0,math.cos(r.TH)])); need=.034-(q[:,1]); w=np.exp(-(dz/.05)**2)*(al>-.75)*(al<.55)*(q[:,1]>-.05); push=.008*np.log1p(np.exp(np.clip(need/.008,-30,30)))*w; push[(ARMW>.4)]=0; X[:,1]+=push; mx=max(mx,float(push.max())); FR[f]=X.astype(np.float32)
    print('rope pressed the coat by up to cm',round(mx*100,1)); return FR
ARMW=None
def man(beat):
    GT.KNEE=float(os.environ.get('KN','.9')) if beat=='rope' else 0.
    d.NF=int(LEN[beat]*FPS); d.animate=animate(beat); d.COATF=f'mv_{beat}.pc2'; d.MANF=f'mv_{beat}_man.blend'; d.HEFT=heft; d.SLEEVE=True; d.VENT=beat!='rope'; d.VTOP,d.VCAP,d.VLIM=[float(x) for x in os.environ.get('VT','.46,.25,.95').split(',')] if beat=='walk' else (.16,1.,.22); d.CUT=beat!='rope'; d.SQ=beat=='rope'; d.OPCAP=.0 if beat=='rope' else 1.05; d.CAPK=1.13; d.OPENK=1.35 if beat=='stair' else 1.; d.LANTK=beat!='rope'; d.SHN=float(os.environ.get('SHN','.025')) if beat=='rope' else (.02 if beat=='stair' else 0.); d.THK=float(os.environ.get('THK','.096')) if beat=='rope' else (float(os.environ.get('THW','.102')) if beat=='walk' else .118); d.POST=dict(stair=steps,rope=rod).get(beat); d.WINDK=((1,8.),(PRE,14. if beat=='walk' else 2.),(PRE+60,18. if beat=='walk' else 2.)); d.man()
def prev(beat,frames,cams,src='g',W=int(os.environ.get('PW','200'))):
    """fast look: him alone on a plain floor, several cameras"""
    import cv2; d.NF=int(LEN[beat]*FPS); bpy.ops.wm.open_mainfile(filepath=f'{R}/mv_{beat}_{src}.blend'); sc=bpy.context.scene; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; r=sc.render; r.engine='CYCLES'; sc.cycles.samples=3; sc.cycles.use_denoising=True; r.resolution_x=W; r.resolution_y=int(W*1.6); r.resolution_percentage=100; sc.cycles.max_bounces=1; r.use_motion_blur=False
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
            a=G.SA(i); z=G.RISE*(i+1); bpy.ops.mesh.primitive_uv_sphere_add(radius=.03,location=(G.ST[0]+1.08*math.cos(a),G.ST[1]+1.08*math.sin(a),z+.95),segments=8,ring_count=6); quad([(G.ST[0]+q*math.cos(a+k),G.ST[1]+q*math.sin(a+k),z) for q,k in((.1,-.15),(1.12,-.15),(1.12,.15),(.1,.15))])
    if beat=='rope':
        c=BE['rope'].r*math.cos(BE['rope'].az),BE['rope'].r*math.sin(BE['rope'].az); quad([(c[0]+a,c[1]+b,G.GZ) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]); import ropemesh; ropemesh.build(d.NF if d.NF else int(LEN['rope']*FPS),PRE,FPS,E.flat('rp',(.6,.45,.28),.9).m,sc.collection)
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

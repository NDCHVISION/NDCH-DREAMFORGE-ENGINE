"""door.py: REALMS 001 shots 25 and 26 in one take, "Open the door" (3:35.6 to 3:44.0). 8.4 s, every frame rendered, 1080x1920.
python3 door.py prep | check | render [frames a-b step n] W spp"""
import bpy,math,sys,os,time,json,struct
import numpy as np
from mathutils import Vector,Matrix,Quaternion,noise
import ext as E,gh as G,keeper as K,look as L,gait as GT,alive as AL,up
D=math.radians; R=E.ROOT; FPS=24; T0=215.6; DUR=8.4; NF=int(round(DUR*FPS)); PRE=36; HL=G.HL; P=K.P
S01=GT.S01; COATF='coat.pc2'; MANF='door_man.blend'; WINDK=None; CAPK=1.; OPENK=0.; LANTK=False; POST=None; HEFT=None; SLEEVE=False; VENT=False; CUT=True; SQ=False; OPCAP=1.05; THK=.112; SHN=0.; VTOP=.16; VCAP=1.; VLIM=.22; ZT=None      # other beats set these (move.py)
def ss(a,b,x): return S01((x-a)/(b-a))
TB=1.25                                                             # the doors give, on the sung word (3:36.85)
# ---- the leaves: strain, give, swing, overshoot, settle
def swing(t):
    if t<TB: return D(1.1)*ss(.25,1.1,t)+D(.25)*math.sin(t*17)*ss(.35,.9,t)*(1-ss(TB-.15,TB,t))
    u=t-TB; A=D(98); w=3.1; z=.78; wd=w*math.sqrt(1-z*z); q=1-math.exp(-z*w*u)*(math.cos(wd*u)+z*w/wd*math.sin(wd*u)); return D(1.1)+(A-D(1.1))*q
def swingS(t): return min(swing(t),swing(max(0,t-.035))+D(.4)) if t>=TB else swing(t)*.96
# ---- his walk: clip time against shot time
Tc=None; C0=.915; X0=17.53; V=GT.V['walk']
def plan():
    global Tc,Q; L.clipc('walk'); L.clipc('idle'); Tc=K._C['walk'][0][-1]; dt=1/240.; t=0.; c=C0; Q=[]; C1=C0+1.5*Tc
    while t<=DUR+.01:
        v=1.02*ss(TB+.10,TB+.62,t)*(1-.38*ss(C1-.42,C1,c)); v=max(v,.0); Q.append(c); c=min(C1,c+v*dt); t+=dt
    q=np.array(Q); return C1,float(np.argmax(q>=C1-1e-6))*dt
def cof(t): return float(np.interp(t,np.arange(len(Q))/240.,Q))
def slerp(a,b,k): return a.slerp(b if a.dot(b)>=0 else -b,k)
def animate(rig):
    vl=bpy.context.view_layer; pb=rig.pose.bones; rig.rotation_mode='XYZ'; C1,t1=plan(); print('Tc',round(Tc,3),'last contact at',round(t1,2),flush=True)
    rig.location=(0,0,0); rig.rotation_euler=(0,0,0); T=GT.Track('walk',Tc); T.unit=1.; Y0=-.27
    T.body=lambda c:X0+V*(c-C0); surf=up.walk
    def place(side,n,p):
        x=float(p[0]); 
        return np.array([x,p[1]]),surf(x,Y0+p[1])
    T.place=place; T2=.72; B1=T.body(C1); hipz=[]
    for q in np.linspace(0,Tc,25)[:-1]: K.pose_at(rig,'walk',q); vl.update(); hipz.append(pb[P+'Hips'].head.z)
    stT={}; K.pose_at(rig,'walk',C0); vl.update(); RA={q:pb[P+'Right'+q].rotation_quaternion.copy() for q in('Arm','ForeArm','Hand')}
    for s in('Left','Right'): n,a,b=T.stances(s,C1); stT[s]=(T.target(rig,s,n),n,a)
    front=max(stT,key=lambda s:stT[s][0][0][0]); back='Left' if front=='Right' else 'Right'; Ff=stT[front][0][0]; sg=1 if back=='Left' else -1; Bend=np.array([Ff[0]-.05,sg*.115]); B2=float(Ff[0])-.12; print('front',front,'x',round(Ff[0],3),'end body',round(B2,3),'edge',HL+2.7,flush=True)
    v1=V*1.02*.62; last={}; log=[]; prev={}; pend=np.zeros(2); pv=np.zeros(2); pw=None; pvw=None
    e=bpy.data.objects['LANTERN']; e.rotation_mode='XYZ'
    for f in range(1,PRE+NF+3):
        t=max(-.0001,(f-1-PRE)/FPS); tt=(f-1-PRE)/FPS; c=cof(max(0,t)); ease=min(1.,(f-1)/22.); hold=ss(t1-.05,t1+T2+.25,t)
        # body
        if t<t1: bx=T.body(c)
        else:
            u=min(1.,(t-t1)/T2); h00=2*u**3-3*u*u+1; h10=u**3-2*u*u+u; h01=-2*u**3+3*u*u; bx=h00*B1+h10*T2*v1+h01*B2
        push=ss(.0,.45,max(0,t))*(1-ss(TB+.05,TB+.55,t)); bx+=.045*push*(1-ss(TB,TB+.2,t))+.012*math.sin(t*15)*push*(1-ss(TB-.1,TB,t))*.25
        tg={}
        if t<t1:
            for s in('Left','Right'):
                n,a,b=T.stances(s,c)
                if c<=b: q=T.target(rig,s,n); tg[s]=('st',q[0],q[1],n,0)
                else:
                    nx=a+Tc; u=(c-b)/(nx-b); p0,_=T.nat(rig,s,b); p1,_=T.nat(rig,s,nx); A=T.target(rig,s,n); B=T.target(rig,s,n+1); w=S01(u); tg[s]=('sw',(A[0]-p0)*(1-w)+(B[0]-p1)*w,max(A[1],B[1]),n,u)
        else:
            tg[front]=('st',Ff,stT[front][0][1],stT[front][1],0); u=min(1.,(t-t1-.02)/(T2-.04)); u=max(0.,u); A=stT[back][0][0]
            tg[back]=('st',A,stT[back][0][1],stT[back][1],0) if u<=0 else (('fin',A*(1-S01(u))+Bend*S01(u),0.,99,u) if u<1 else ('st',Bend,surf(Bend[0],Y0+Bend[1]),100,0))
        # pose
        K.pose_at(rig,'idle',(1.3+max(0,t)*.8)%K._C['idle'][0][-1]); vl.update(); I={b.name:(b.rotation_quaternion.copy(),b.location.copy()) for b in pb if b.name.replace(P,'') in K.MAIN}
        K.pose_at(rig,'walk',c%Tc)
        up_k=max(hold,(1-ss(TB,TB+.35,t))*.55)                        # braced at the door: legs stay in the stride, trunk quieter
        for b in pb:
            nm=b.name.replace(P,'')
            if nm in K.MAIN:
                k=hold if any(q in nm for q in('Leg','Foot','Toe','Hips')) else up_k; b.rotation_quaternion=slerp(b.rotation_quaternion,I[b.name][0],k); b.location=b.location.lerp(I[b.name][1],k)
        ka=.72+.28*hold                                                # the lantern arm hangs long and quiet, fist below the cuff
        for q in('Arm','ForeArm','Hand'): b=pb[P+'Right'+q]; b.rotation_quaternion=slerp(b.rotation_quaternion,RA[q],ka)
        vl.update(); lean=.11*push; AL.rot(rig,'Spine','X',lean*.45); AL.rot(rig,'Spine1','X',lean*.55); AL.rot(rig,'Spine2','Z',-.10*push)
        w=2*math.pi; br=math.sin(w*t/3.9); live=ss(t1,t1+1.2,t); AL.rot(rig,'Spine1','X',-.014*br); AL.rot(rig,'Spine2','X',-.016*math.sin(w*t/3.9-.5)); look=ss(t1+.9,t1+2.6,t)
        AL.rot(rig,'Neck','Z',(.16*math.sin((t-t1)*1.05)*live)*.4); AL.rot(rig,'Head','Z',(.16*math.sin((t-t1)*1.05)*live)*.6+.0); AL.rot(rig,'Head','X',.20*push-.10*look); AL.rot(rig,'Neck','X',.08*push-.05*look)
        L.swing(rig,L.ARM[0]-D(8)*live)
        if ease<1:
            for b in pb:
                if b.name.replace(P,'') in K.MAIN: b.rotation_quaternion=slerp(Quaternion(),b.rotation_quaternion,S01(ease)); b.location=b.location*S01(ease)
        vl.update(); hz=pb[P+'Hips'].head.z; dip=.030+.034*ss(TB,TB+.5,t)*(1-ss(t1,t1+T2,t))+.022*push+.012*live*(1+.5*math.sin(w*t/7.3)); sway=.020*math.sin(w*(t-t1)/6.7)*live
        hy_=Y0+sway+pb[P+'Hips'].head.x; sway-=.7*(hy_+.245)*ss(150/FPS,166/FPS,t)      # standing: the idle clip must not carry his hips out past his boots
        pos=Vector((bx,Y0+sway,-dip)); MW=Matrix.Translation(pos)@Matrix.Rotation(math.pi/2,4,'Z'); MI=MW.inverted(); short=0.
        if ease>=1:
            for s in('Left','Right'):
                ball,so,yaw=GT.foot(rig,s); g=tg[s]; na=np.array([bx-ball.y,ball.x]); low=min(q.z for q in so)
                p=g[1] if g[0]!='sw' else na+g[1]
                if g[0]=='st': zb=g[2]+(ball.z-low)
                elif g[0]=='fin': zb=.055*math.sin(math.pi*g[4])**.8+max(0,surf(p[0],Y0+p[1]))+(ball.z-low)
                else: zb=max(g[2]+max(0,low-.0)*1.*math.sin(math.pi*min(1,max(0,g[4])))**.35,surf(p[0],Y0+p[1])+.022*math.sin(math.pi*g[4]))+(ball.z-low)
                # the trailing heel may lift, the ball stays put
                W=Vector((p[0],Y0+p[1],zb)); Bl=MI@W; ank=pb[P+s+'Foot'].head.copy(); v_=ball-ank; Rx=Matrix.Identity(3); A_=Bl-v_
                hip=pb[P+s+'UpLeg'].head; kn=pb[P+s+'Leg'].head; mx=.994*((kn-hip).length+(ank-kn).length); aa=0
                while g[0]=='st' and Bl.y>hip.y-.10 and (A_-hip).length>mx and aa<40: aa+=1; Rx=Matrix.Rotation(D(aa),3,'X'); A_=Bl-Rx@v_      # push off: the heel lifts, the ball stays
                short=max(short,GT.reach(rig,s,A_,Rx))
                b2,so2,_=GT.foot(rig,s); w2=MW@b2; key=(s,g[3]) if g[0]=='st' else None; lowz=min((MW@q).z for q in so2)-surf(w2.x,w2.y)
                if f>PRE: log.append((f,s,g[0],((w2-prev[s][1]).to_2d().length*1000 if key and prev.get(s,(0,))[0]==key else 0.),lowz*1000,short*1000))
                prev[s]=(key,w2.copy())
        rig.location=pos; rig.rotation_euler=(0,0,math.pi/2); vl.update()
        # left palm on the push plate; it leaves the door as the leaf runs away from him
        th=swing(max(0,t)); hy=1.54; pl=.045+ .0; r_=1.44; cn=math.cos(th); sn=math.sin(th); C=Vector((HL+sn*r_-cn*.036,hy-cn*r_-sn*.036*-1*0-sn*.036*0,1.235)); nr=Vector((cn,sn,0)); 
        kp=ss(-1.2,-.5,tt)*(1-ss(TB+.09,TB+.52,t))
        if kp>0:
            yv=(Vector((0,0,1))*.94+Vector((sn,-cn,0))*.20+nr*.10).normalized(); y_,n_=AL.palm(rig,'Left'); up_=(nr-yv*nr.dot(yv)).normalized(); src=Matrix((y_,n_,y_.cross(n_))).transposed(); dst=Matrix((yv,up_,yv.cross(up_))).transposed(); Rw=dst@src.inverted(); W=C-yv*.085-up_*.026
            I_=rig.matrix_world.inverted(); A,Fo,H=[pb[P+'Left'+n] for n in('Arm','ForeArm','Hand')]; a0=H.head.copy(); Tt=a0.lerp(I_@W,kp); h=A.head.copy(); el=Fo.head.copy(); l1=(el-h).length; l2=(a0-el).length; d=Tt-h; Ln=d.length; sh2=max(0,Ln-.995*(l1+l2))
            if sh2: d=d*(.995*(l1+l2)/Ln); Ln=d.length
            n=d.normalized(); pole=Vector((.75,.35,-1.)); pole=(pole-n*pole.dot(n)).normalized(); p0=(el-h)-n*(el-h).dot(n); pole=(p0.normalized().lerp(pole,kp)) if p0.length>.01 else pole; pole=(pole-n*pole.dot(n)).normalized(); x=(l1*l1-l2*l2+Ln*Ln)/(2*Ln); e2=h+n*x+pole*math.sqrt(max(0,l1*l1-x*x)); q=(el-h).rotation_difference(e2-h).to_matrix().to_4x4(); A.matrix=Matrix.Translation(h)@q@Matrix.Translation(-h)@A.matrix; vl.update(); e1=Fo.head.copy(); a1=H.head.copy(); q=(a1-e1).rotation_difference(h+d-e1).to_matrix().to_4x4(); Fo.matrix=Matrix.Translation(e1)@q@Matrix.Translation(-e1)@Fo.matrix; vl.update()
            Qh=H.matrix.to_quaternion(); Rq=(I_.to_3x3()@Rw).to_quaternion(); M=slerp(Qh,Rq,kp).to_matrix().to_4x4(); M.translation=H.head.copy(); H.matrix=M; vl.update(); gap=((rig.matrix_world@H.head)-W).length*1000
            if f>PRE and kp>.999: log.append((f,'PALM','',gap,sh2*1000,0))
        g0=rig.matrix_world@(pb[P+'RightHand'].matrix@Vector((0,.085,0))); kf=f-1-PRE; bump=S01((kf-66)/13.)*(1-S01((kf-83)/13.))      # M14: the arm eases out while the skirt swings toward the lantern
        if bump>0: L.swing(rig,D(8.5)*bump); vl.update()
        K.fingers(rig,'Right',1.25); K.fingers(rig,'Left',.42*(1-kp)+.10*kp)
        for b in pb:
            if b.rotation_mode=='QUATERNION':
                if b.name in last and last[b.name].dot(b.rotation_quaternion)<0: b.rotation_quaternion=-b.rotation_quaternion
                last[b.name]=b.rotation_quaternion.copy(); b.keyframe_insert('rotation_quaternion',frame=f)
            else: b.keyframe_insert('rotation_euler',frame=f)
            if b.name.replace(P,'') in('Hips','LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot','LeftArm','LeftForeArm','LeftHand'): b.keyframe_insert('location',frame=f)
        rig.keyframe_insert('location',frame=f); rig.keyframe_insert('rotation_euler',frame=f)
        # lantern: hangs from the closed fist as a damped pendulum
        g=rig.matrix_world@(pb[P+'RightHand'].matrix@Vector((0,.085,0))); 
        if pw is not None:
            vw=(g0-pw)*FPS; 
            if pvw is not None:
                for _ in range(8): ac=np.array([(vw-pvw).x,(vw-pvw).y])*FPS; pv+=(-30.*pend-1.9*pv-ac/.30)*(1/FPS/8)*(1. if f>12 else 0); pend+=pv/FPS/8
                pend=np.clip(pend,-.5,.5)
            pvw=vw
        pw=g0.copy(); e.rotation_euler=(-pend[1],pend[0],0.); e.rotation_euler.x+=.03; e.location=g-e.rotation_euler.to_matrix()@Vector((0,0,.302)); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
        rig.location=(0,0,0); rig.rotation_euler=(0,0,0)
    clr=[]
    for k in range(NF):                                              # the leaves must clear his body (radius .27 m with the coat)
        t=k/FPS; u=min(1.,max(0.,(t-t1)/T2)); bx=T.body(cof(t)) if t<t1 else B1+(B2-B1)*u
        for s,fn in((1,swing),(-1,swingS)): th=fn(t); a=np.array([HL,s*1.54]); b=1.53*np.array([math.sin(th),-s*math.cos(th)]); p=np.array([bx,Y0]); u_=np.clip(((p-a)@b)/(b@b),0,1); clr.append((round(float(np.linalg.norm(a+u_*b-p)),3),k,'N' if s>0 else 'S',round(math.degrees(th))))
    print('DOOR CLEARANCE closest',sorted(clr)[:4],flush=True)
    st=[l for l in log if l[2]=='st']; pm=[l for l in log if l[1]=='PALM']; sw=[l for l in log if l[2] in('sw','fin')]
    rep=dict(slide_mm=max(l[3] for l in st),sole_gap_mm=max(abs(l[4]) for l in st),swing_sink_mm=min(l[4] for l in sw),leg_short_mm=max(l[5] for l in log if l[1]!='PALM'),palm_gap_mm=max(l[3] for l in pm),palm_frames=len(pm)); print('palm',[(l[0]-1-PRE,round(l[3])) for l in pm][::3]); 1; print('PHYSICS',json.dumps({k:round(v,2) for k,v in rep.items()}),flush=True)
    for l in st:
        if l[3]>1 or abs(l[4])>4 or l[5]>3: print('  bad',[round(x,1) if isinstance(x,float) else x for x in l],round((l[0]-1-PRE)/FPS,2))
    return rep
# ---- camera: tight on the hands and the light in the cracks, then through the opening and up over his shoulder
KEY=[(0.,(15.50,.98,1.42),(18.2,-.24,1.38),28.5),(1.25,(15.62,.93,1.46),(18.4,-.32,1.40),28.5),(2.6,(15.75,.78,1.84),(22.,-.62,1.40),26),(4.4,(16.45,.66,2.44),(26.,-.75,.75),25),(6.4,(17.10,.60,2.86),(30.,-1.02,-.95),24),(8.4,(17.50,.58,3.00),(32.,-1.20,-1.75),24)]
def cam_at(t):
    T=np.array([k[0] for k in KEY]); A=np.array([[*k[1],*k[2],k[3]] for k in KEY],float); t=min(max(t,0),DUR); i=min(len(T)-2,int(np.searchsorted(T,t,'right')-1)); m=np.zeros_like(A)
    for j in range(1,len(T)-1): m[j]=(A[j+1]-A[j-1])/(T[j+1]-T[j-1])
    h=T[i+1]-T[i]; u=(t-T[i])/h; v=(2*u**3-3*u*u+1)*A[i]+(u**3-2*u*u+u)*h*m[i]+(-2*u**3+3*u*u)*A[i+1]+(u**3-u*u)*h*m[i+1]
    j=np.array([noise.noise(Vector((t*1.1,q*7.3,1.))) for q in range(6)])*np.array([.010,.012,.010,.02,.02,.02]); kick=math.exp(-max(0,t-TB)*5)*(t>TB)*.010*math.sin((t-TB)*40); v[:6]+=j; v[2]+=kick; return v
def cast():
    a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; e=bpy.data.objects['LANTERN']; S={a,e}
    for _ in range(3): S|={o for o in bpy.data.objects if o.parent in S or any(m.type=='ARMATURE' and m.object==a for m in o.modifiers)}
    return S
NT_,NZ_=96,30
def envelope(caps,cy,z0,z1,oh=(0.,0.)):
    """how far the legs reach from the body axis, by direction and height"""
    th=np.linspace(-math.pi,math.pi,NT_,endpoint=False); dr=np.stack([np.cos(th),np.sin(th)],1); zz=np.linspace(z0,z1,NZ_); R=np.zeros((NZ_,NT_))
    for a,b,ra,rb in caps:
        for u in np.linspace(0,1,16):
            c=a+(b-a)*u; r=ra+(rb-ra)*u; dz=zz-c[2]; h2=r*r-dz*dz; m=h2>0
            if not m.any(): continue
            sh=((z1-zz)/(z1-z0))[:,None]*np.array(oh)[None]; q=np.array([c[0],c[1]-cy])[None]-sh; al=q@dr.T; pe2=(q*q).sum(1)[:,None]-al**2; e=h2[:,None]-pe2; R=np.maximum(R,np.where((e>0)&m[:,None],al+np.sqrt(np.maximum(e,0)),0))
    k=np.exp(-(np.arange(-7,8)/3.2)**2); k/=k.sum()                      # cloth bridges between the knees: widen by direction, ease up the skirt
    B=sum(np.roll(R,o,1)*w for o,w in zip(range(-7,8),k)); R=np.maximum(R,B*(.93 if SQ else 1.))
    for i in range(NZ_-2,-1,-1): R[i]=np.maximum(R[i],R[i+1]-(.0015 if SQ else .0035 if OPENK else .020))      # going down it may fall in only slowly
    if OPENK:                                                        # cloth lies over a lifted heel like a tent, not like a ball
        for i in range(1,NZ_): R[i]=np.maximum(R[i],R[i-1]-.0085)
        k=np.exp(-(np.arange(-9,10)/4.5)**2); k/=k.sum(); R=np.maximum(R*.97,sum(np.roll(R,o,1)*w for o,w in zip(range(-9,10),k)))
    kz=np.array([.25,.5,.25]); Q=np.vstack([R[:1],R,R[-1:]]); return np.maximum(R,sum(Q[o:o+NZ_]*w for o,w in zip(range(3),kz)))
ss_=lambda x:x*x*(3-2*x)
def FOLD(a,u):
    """heavy wool falls in vertical folds, fixed to the cloth, deeper toward the hem"""
    s=np.clip(u,0,1)**.8; f=.55*np.sin(a*11+.8*np.sin(a*3+1.))+.35*np.sin(a*19+1.7+np.sin(a*5))+.25*np.sin(a*7+4.); return .009*s+.017*s*(f+.35*np.maximum(f,0)**2)
def tblur(A,n):
    k=np.exp(-(np.arange(-2*n,2*n+1)/n)**2); k/=k.sum(); P_=np.concatenate([A[:1]]*(2*n)+[A]+[A[-1:]]*(2*n)); return sum(P_[o:o+len(A)]*w for o,w in enumerate(k))
TRUE=[]
def drape(RAW,CAPS,skirt,A0,cy):
    """the skirt over moving legs. Each strip keeps its own bearing from the body axis (it can never cross over); the legs' outline is
    widened in time as well as space, so the cloth starts to move just before the knee arrives and settles after it"""
    F=len(RAW); S=np.array([x[skirt] for x in RAW]); z0=tblur(S[:,:,2].min(1),2)-.02; z1=tblur(S[:,:,2].max(1),2)+.01; hm=np.array([S[f][S[f,:,2]<z0[f]+.12][:,:2].mean(0)-[0,cy] for f in range(F)]); oh=tblur(hm,3)
    R=np.array([envelope(CAPS[f],cy,z0[f],z1[f],oh[f]) for f in range(F)]); P_=np.concatenate([R[:1]]*3+[R]+[R[-1:]]*3); R=tblur(np.max([P_[o:o+F] for o in range(7)],0),2); dx,dy=np.cos(A0),np.sin(A0); a=(A0+math.pi)/(2*math.pi)*NT_; i=np.floor(a).astype(int); f_=a-i; i0=i%NT_; i1=(i+1)%NT_; out=[]
    if OPENK:                                                        # the coat is open below the belt: each front panel slides to the outside of the leg that comes through
        op=np.zeros((F,2)); fa=((A0+math.pi/2+math.pi)%(2*math.pi))-math.pi     # bearing from the front, + to his left
        for f in range(F):
            for q,(kn,an) in enumerate(((CAPS[f][0][1],CAPS[f][1][1]),(CAPS[f][4][1],CAPS[f][5][1]))):
                sg=1 if q==0 else -1; m=0.
                for w_ in np.linspace(0,1,5):
                    p=np.array(kn)*(1-w_)+np.array(an)*w_; fw=-(p[1]-cy); lt=sg*p[0]
                    if fw>.06: m=max(m,(math.atan2(lt+.125,fw))*S01((fw-.10)/.16))
                op[f,q]=min(m,OPCAP)
        P2=np.concatenate([op[:1]]*3+[op]+[op[-1:]]*3); op=tblur(np.max([P2[o:o+F] for o in range(1,6)],0),3)
        ob=np.zeros((F,2)); ba=((A0-math.pi/2+math.pi)%(2*math.pi))-math.pi     # the back vent: bearing from behind, + to his right
        if VENT:
            for f in range(F):
                for q,(kn,an) in enumerate(((CAPS[f][0][1],TRUE[f][0]),(CAPS[f][4][1],TRUE[f][1]))):
                    sg=1 if q==0 else -1; m=0.
                    for w_ in np.linspace(0,1,7):
                        p=np.array(kn)*(1-w_)+np.array(an)*w_; bw=p[1]-cy; lt=sg*p[0]
                        if bw>.04: m=max(m,math.atan2(lt+.135,bw)*S01((bw-.05)/.14))
                    ob[f,q]=min(m,VCAP)
            P2=np.concatenate([ob[:1]]*3+[ob]+[ob[-1:]]*3); ob=tblur(np.max([P2[o:o+F] for o in range(1,6)],0),3)
    for f in range(F):
        if OPENK:
            u_=np.clip((z1[f]-S[f][:,2])/(z1[f]-z0[f]),0,1); hs=1-(1-np.clip(u_*1.5,0,1))**2; sd=np.where(fa>=0,op[f,0],op[f,1])*np.sign(fa+1e-9); hb=hs if VTOP<=.16 else ss_(np.clip((ZT-VTOP-S[f][:,2])/.30,0,1)); ab=np.abs(fa); fo=np.clip(1-ab/2.3,0,1); an_=A0+(sd*fo*OPENK+np.where((fa>=0)&(op[f].max()<9),-.10*np.clip(1-ab/.6,0,1)*(1-np.clip(op[f].max()/.25,0,1)),0))*hs; an_=an_+(np.where(ba>=0,ob[f,1],ob[f,0])*np.sign(ba+1e-9)*np.clip(1-np.abs(ba)/1.9,0,1)*1.25-(.09*np.sign(ba+1e-9)*np.clip(1-np.abs(ba)/.6,0,1)*(1-np.clip(ob[f].max()/.25,0,1)) if VENT else 0))*hb; dx,dy=np.cos(an_),np.sin(an_); a=((an_+math.pi)%(2*math.pi))/(2*math.pi)*NT_; i=np.floor(a).astype(int); f_=a-i; i0=i%NT_; i1=(i+1)%NT_; ox,oy=np.cos(A0),np.sin(A0)
        else: ox,oy=dx,dy
        T_=S[f].copy(); sh=np.clip((z1[f]-T_[:,2])/(z1[f]-z0[f]),0,1.1)[:,None]*oh[f][None]; T_[:,:2]-=sh; y=T_[:,1]-cy; r=T_[:,0]*ox+y*oy; tg=.07*np.tanh((-T_[:,0]*oy+y*ox)/.07); r=.10+.03*np.log1p(np.exp(np.clip((r-.10)/.03,-30,30)))
        k=np.clip((T_[:,2]-z0[f])/(z1[f]-z0[f])*(NZ_-1),0,NZ_-1.001); j=k.astype(int); g=k-j; Q=(R[f][j,i0]*(1-f_)+R[f][j,i1]*f_)*(1-g)+(R[f][j+1,i0]*(1-f_)+R[f][j+1,i1]*f_)*g+.014+(FOLD(A0,u_)*(1.7 if SQ else 1.) if OPENK else 0.); w=.012; n=r+w*np.log1p(np.exp(np.clip((Q-r)/w,-30,30))); top=ss_(np.clip((z1[f]-T_[:,2])/.24,0,1)); n=r+(n-r)*top; o=T_.copy(); o[:,0]=n*dx-tg*dy; o[:,1]=cy+n*dy+tg*dx; o=T_+(o-T_)*np.clip(top*2,0,1)[:,None]; o[:,0]+=0; o[:,:2]+=sh; X=RAW[f].copy(); X[skirt]=o; out.append(X)
    return np.array(out,np.float32)
def fitcap():
    """the turned-up cuff sits on the skull: every point is cast onto cap and head, so no gap shows at any angle"""
    from mathutils.bvhtree import BVHTree
    cap=bpy.data.objects['cap']; cu=bpy.data.objects['cuff']; body=max((o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('K_skin')),key=lambda o:len(o.data.vertices)); T=[BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]) for o in(cap,body)]
    cq=np.array([v.co for v in cap.data.vertices]); zl0=np.percentile(cq[:,2],4); my=(cq[:,1].min()+cq[:,1].max())/2; LIFT=lambda y:.046*S01(((my-y)+.045)/.11)      # the front edge sits on the forehead, clear of his eyes
    for v in cap.data.vertices:
        q=zl0+LIFT(v.co.y); 
        if v.co.z<q: v.co.z=q+(v.co.z-q)*.12
    cap.data.update(); T[0]=BVHTree.FromPolygons([v.co[:] for v in cap.data.vertices],[tuple(p.vertices) for p in cap.data.polygons]); cq=np.array([v.co for v in cap.data.vertices]); zl=zl0; c0=np.array([0,(cq[:,1].min()+cq[:,1].max())/2]); sg=len(cu.data.vertices)//5; H=[-.030,-.018,.016,.040,.043]; Q=[.001,.0075,.0085,.0070,.001]; P_=np.zeros((sg,5)); Z=np.zeros((sg,5))
    for j in range(sg):
        a=-math.pi+2*math.pi*j/sg; d=Vector((math.cos(a),math.sin(a),0)); zb=zl+.020+LIFT(c0[1]+.092*math.sin(a))
        for i in range(5):
            z=zb+H[i]; rr=[]
            for t in T:
                h=t.ray_cast(Vector((d.x*.5,c0[1]+d.y*.5,z)),-d)
                if h[0]: rr.append((h[0]-Vector((0,c0[1],z))).length)
            P_[j,i]=max(rr) if rr else np.nan; Z[j,i]=z
    for i in range(5):
        v=P_[:,i]; v[np.isnan(v)]=np.nanmedian(v); k=np.exp(-(np.arange(-6,7)/2.6)**2); k/=k.sum(); P_[:,i]=np.maximum(sum(np.roll(v,o)*w for o,w in zip(range(-6,7),k)),v*.0+sum(np.roll(v,o)*w for o,w in zip(range(-6,7),k)))
    P_[:,1:4]=np.maximum(P_[:,1:4],P_.max(1)[:,None]-.003)
    for j in range(sg):
        a=-math.pi+2*math.pi*j/sg
        for i in range(5): r=P_[j,i]+Q[i]; cu.data.vertices[j*5+i].co=(r*math.cos(a),c0[1]+r*math.sin(a),Z[j,i])
    cu.data.update()
    if 'ss' not in cu.modifiers: m=cu.modifiers.new('ss','SUBSURF'); m.levels=1; m.render_levels=2
def man(sim=True):
    if os.path.exists(R+'/man0.blend'): bpy.ops.wm.open_mainfile(filepath=R+'/man0.blend')
    else:
        bpy.ops.wm.open_mainfile(filepath=R+'/ghk.blend'); S=cast()
        for o in list(bpy.data.objects):
            if o not in S: bpy.data.objects.remove(o)
        bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=R+'/man0.blend')
    sc=bpy.context.scene; sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=PRE+NF+3; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; t=time.time(); OFF=[(m,m.show_viewport) for o in bpy.data.objects for m in o.modifiers]
    for m,_ in OFF: m.show_viewport=False
    animate(rig)
    for m,v in OFF: m.show_viewport=v
    print('anim',round(time.time()-t),flush=True)
    if not sim: return
    fitcap()
    if SLEEVE: import sleeves; sleeves.slim(rig)
    # cut the skirt fuller: a greatcoat falls from the belt, it does not follow the leg
    coat=bpy.data.objects['coat']; PI=coat.vertex_groups['PIN'].index; pw_={v.index:next((g.weight for g in v.groups if g.group==PI),1.) for v in coat.data.vertices}; zt=max(v.co.z for v in coat.data.vertices if pw_[v.index]<.99); cy=np.mean([v.co.y for v in coat.data.vertices if pw_[v.index]<.99])
    for v in coat.data.vertices:
        s_=zt+.03-v.co.z
        if pw_[v.index]<.999 and s_>0: a=math.atan2(v.co.y-cy,v.co.x); k=.040*ss(0,.14,s_)+.062*s_+.012*math.sin(a*9.)*ss(.05,.35,s_); bk=.035*ss(0,.12,s_)*max(0,math.sin(a)); v.co.x+=math.cos(a)*k; v.co.y+=math.sin(a)*(k+bk); v.co.z=zt+.03-s_*.80
    if OPENK:                                                        # cut the front open below the belt (faces only, so every index stays)
        import bmesh; bm=bmesh.new(); bm.from_mesh(coat.data); kill=[]
        for q in bm.faces:
            c_=q.calc_center_median(); a=[((math.atan2(v.co.y-cy,v.co.x)+math.pi/2+math.pi)%(2*math.pi))-math.pi for v in q.verts]
            if c_.z<zt-.03 and min(a)<0<=max(a) and max(a)-min(a)<1.5 and all(pw_[v.index]<.999 for v in q.verts) and CUT: kill.append(q)
            b=[((x+2*math.pi)%(2*math.pi))-math.pi for x in a]
            if VENT and c_.z<zt-VTOP and min(b)<0<=max(b) and max(b)-min(b)<1.5: kill.append(q)
        print('front opened, faces',len(kill)); bmesh.ops.delete(bm,geom=kill,context='FACES_ONLY'); bm.to_mesh(coat.data); bm.free()
    co_=bpy.data.objects.get('collar')
    if co_:
        for i,v in enumerate(co_.data.vertices):
            n_=np.array([v.co.x,v.co.y-cy]); n_=n_/max(1e-6,np.linalg.norm(n_)); q=i%10
            if SLEEVE:                                               # the collar's fall lies on the shoulders, only its stand turns with the neck
                kk=min(1.,max(0.,(q-3)/3.)); [co_.vertex_groups[g_.group].remove([i]) for g_ in list(v.groups)]; [(co_.vertex_groups.get(P+n_n) or co_.vertex_groups.new(name=P+n_n)).add([i],w_n,'REPLACE') for n_n,w_n in(('Neck',.55*(1-kk)),('Spine2',.45+.55*kk))]
            if q>=8: v.co.z-=(.030,.075)[q-8]; cl_=(-.014,-.020) if SLEEVE else (.006,.016); v.co.x+=n_[0]*cl_[q-8]; v.co.y+=n_[1]*cl_[q-8]
    for o_ in list(bpy.data.objects):
        for m_ in list(o_.modifiers):
            if m_.type=='COLLISION': o_.modifiers.remove(m_)
    coat.modifiers['Cloth'].settings.air_damping=3.
    coat.modifiers['Cloth'].settings.quality=12; coat.modifiers['Cloth'].collision_settings.collision_quality=5
    st_=coat.modifiers['Cloth'].settings; st_.bending_stiffness=4.; st_.mass=.55; coat.data.update()
    # coat: simulate once, then replay from a point cache file so any frame renders the same alone
    coat=bpy.data.objects['coat']; cl=coat.modifiers['Cloth']; cl.point_cache.frame_start=1; cl.point_cache.frame_end=PRE+NF+3; bpy.ops.object.effector_add(type='WIND'); w=bpy.context.object; w.name='WIND'; w.rotation_euler=(0,D(-90),0); w.field.noise=2.5
    for f,s in WINDK or ((1,8.),(PRE+int(TB*FPS),8.),(PRE+int(TB*FPS)+9,52.),(PRE+int(TB*FPS)+34,30.),(PRE+NF,18.)): w.field.strength=s; w.field.keyframe_insert('strength',frame=f)
    vis={m.name:m.show_viewport for m in coat.modifiers}
    for m in coat.modifiers:
        if m.type in('SOLIDIFY','SUBSURF'): m.show_viewport=False
    nv=len(coat.data.vertices); n=PRE+NF+3; out=open(R+'/'+COATF,'wb'); out.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,nv,1.,1.,n))
    Ed=np.array([e.vertices[:] for e in coat.data.edges]); skirt=np.array([pw_[i]<.9 for i in range(nv)]); A0_=np.array([math.atan2(v.co.y-cy,v.co.x) for v in coat.data.vertices])[skirt]; B_=rig.pose.bones; CAPS=[]; RAW=[]; TRUE.clear()
    for f in range(1,n+1):
        sc.frame_set(f); ev=coat.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=ev.to_mesh(); a=np.empty(nv*3,np.float32); m.vertices.foreach_get('co',a); ev.to_mesh_clear(); caps=[]
        for q in('Left','Right'): h_,k_,a_,t_=[np.array(B_[P+q+z].head) for z in('UpLeg','Leg','Foot','ToeBase')]; hl=a_+(a_-t_)*.45; hl[2]=a_[2]-.02; caps+=[(h_,k_,THK-.024,THK if OPENK else .112*CAPK),(k_,a_,.125*(1.02 if OPENK else CAPK),.122*CAPK+SHN),(a_,t_,.112*CAPK,.095*CAPK),(a_,hl,.112*CAPK,.085*CAPK)]
        TRUE.append((np.array(B_[P+'LeftFoot'].head),np.array(B_[P+'RightFoot'].head)))
        if VENT:
            lim=lambda p:(lambda q:(q.__setitem__(1,cy+.09+VLIM*(q[1]-cy-.09)) if q[1]>cy+.09 else None,q)[1])(np.array(p,float)); caps=[(lim(a_),lim(b_),ra,rb) if i%4 else (a_,lim(b_),ra,rb) for i,(a_,b_,ra,rb) in enumerate(caps)]
        RAW.append(a.reshape(-1,3).copy()); CAPS.append(caps)
    for f_ in range(len(RAW)):
        if not np.isfinite(RAW[f_]).all() or np.abs(RAW[f_]).max()>4: print('SOLVER BROKE at frame',f_+1-PRE,'worst',np.nanmax(np.abs(RAW[f_])),flush=True); break
    if HEFT: RAW=HEFT(RAW,skirt,rig)
    if SLEEVE: RAW=sleeves.crease(RAW,rig,coat)
    globals()['ZT']=zt; FR=drape(RAW,CAPS,skirt,A0_,cy); G_=FR
    if LANTK:                                                        # M14: the lantern holds the cloth off, it never enters it
        e_=bpy.data.objects['LANTERN']; LP=[]
        for f in range(1,n+1): sc.frame_set(f); m_=rig.matrix_world.inverted()@e_.matrix_world; LP.append((*(m_@Vector((0,0,-.03))),*(m_@Vector((0,0,.36)))))
        LP=np.array(LP); mx=0
        for f in range(n):
            a_,b_=LP[f][:3],LP[f][3:]; X=FR[f][skirt]; u=np.clip((X-a_)@(b_-a_)/((b_-a_)@(b_-a_)),0,1); c_=a_+(b_-a_)*u[:,None]; v=X-c_; h=np.hypot(v[:,0],v[:,1]); far=np.abs(v[:,2]); inn=np.array([0,cy])-c_[:,:2]; inn/=np.linalg.norm(inn,axis=1)[:,None]; w_=.055; need=np.log1p(np.exp(np.clip((.150-h)/.030,-30,30)))*.030; need*=np.clip(1-(far-.02)/.10,0,1); side=((X[:,:2]-c_[:,:2])*inn).sum(1); push=np.where(side>0,need,need+np.minimum(-side,.15)*2*(h<.15)); X[:,:2]+=inn*push[:,None]; mx=max(mx,push.max()); FR[f][skirt]=X
        print('lantern held the cloth off by up to cm',round(float(mx*100),1))
    if POST: FR=POST(FR,skirt,rig); G_=FR
    G_.tofile(out)
    out.close()
    from mathutils.bvhtree import BVHTree
    bad=[]; pf=[tuple(p.vertices) for p in coat.data.polygons]
    for f in range(PRE+1,PRE+NF+1,2):
        sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); ct=BVHTree.FromPolygons([tuple(v) for v in G_[f-1].tolist()],pf); q=0
        for b_ in('bootLeft','bootRight','trousers'): q+=len(ct.overlap(BVHTree.FromObject(bpy.data.objects[b_],dg))) if b_!='trousers' else 0
        if q: bad.append((f-1-PRE,q))
    JR=np.abs(np.diff(np.array(RAW)[PRE:],axis=0)).max(2); print('raw sim fastest mm',round(float(JR.max()*1000)),'frame',int(JR.max(1).argmax())); J=np.abs(np.diff(FR[PRE:],axis=0)).max(2); w_=np.unravel_index(J.argmax(),J.shape); print('fastest vertex frame',w_[0],'v',w_[1],'pin',round(pw_[int(w_[1])],2),'at',FR[PRE+w_[0],w_[1]].round(2),'->',FR[PRE+w_[0]+1,w_[1]].round(2),'per-frame p99.9 mm',[round(float(np.percentile(J[q],99.9)*1000)) for q in range(0,NF-1,8)])
    print('COAT/BOOT contacts',bad[:12],len(bad),'of',NF//2,'| skirt speed max mm/frame',round(float(np.abs(np.diff(G_[PRE:],axis=0)).max()*1000),1),flush=True)
    coat.modifiers.remove(cl); [coat.modifiers.remove(m) for m in list(coat.modifiers) if m.type=='ARMATURE']; mc=coat.modifiers.new('PC','MESH_CACHE'); mc.cache_format='PC2'; mc.filepath=R+'/'+COATF; mc.frame_start=1.; mc.interpolation='LINEAR'
    while coat.modifiers.find('PC')>0: bpy.context.view_layer.objects.active=coat; bpy.ops.object.modifier_move_to_index(modifier='PC',index=0)
    for m in coat.modifiers:
        if m.type in('SOLIDIFY','SUBSURF'): m.show_viewport=True
    for o in list(bpy.data.objects):
        for m in list(o.modifiers):
            if m.type=='COLLISION': o.modifiers.remove(m)
    bpy.data.objects.remove(w); bpy.ops.wm.save_as_mainfile(filepath=R+'/'+MANF); print('man saved',round(time.time()-t),flush=True)
def stage():
    t=time.time(); bpy.ops.wm.open_mainfile(filepath=R+'/ghk.blend')
    for o in cast(): bpy.data.objects.remove(o)
    up.slim(); up.upgrade(); L.show('T_BLOOM','B_BLOOM','T_GREEN'); G.face(180); L.green(1.,.25); up.sky_split(.85,1.,L.SUNR); G.sun(0.,D(6.5),10.,(1,.60,.30)); G.lamps(lambda k:.5); sc=bpy.context.scene; sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=PRE+NF+3
    with bpy.data.libraries.load(R+'/door_man.blend') as (a,b): b.objects=list(a.objects)
    for o in b.objects: sc.collection.objects.link(o)
    for f in range(PRE,PRE+NF+3):
        for nm,s,fn in(('DEN',1,swing),('DES',-1,swingS)): o=bpy.data.objects[nm]; o.rotation_euler[2]=s*fn(max(0,(f-1-PRE)/FPS)); o.keyframe_insert('rotation_euler',frame=f)
    up.coat(); sc.frame_set(PRE+1); L.lantern(14,.25); up.fill_back((13.6,.6,2.6),60.); B=up.birds(); petals(); c=bpy.data.cameras.new('CAM'); o=bpy.data.objects.new('CAM',c); sc.collection.objects.link(o); sc.camera=o; c.sensor_width=36; c.sensor_fit='AUTO'
    for f in range(1,PRE+NF+3): v=cam_at((f-1-PRE)/FPS); o.location=v[:3]; o.rotation_mode='QUATERNION'; q=(Vector(v[3:6])-Vector(v[:3])).to_track_quat('-Z','Y'); o.rotation_quaternion=q; c.lens=v[6]; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f); c.keyframe_insert('lens',frame=f)
    bpy.ops.wm.save_as_mainfile(filepath=R+'/door.blend',compress=False); print('set saved',round(time.time()-t),flush=True)
def petals():
    """loose petals lifted by the gust; none crosses the man"""
    c=up.C('UP'); r=np.random.default_rng(21); src=[o.data for o in bpy.data.objects if o.name.startswith('lit') and o.name[3:4] in '012' and len(o.name)==4]
    for i in range(46):
        o=bpy.data.objects.new('pet',src[i%len(src)]); c.objects.link(o); y=r.choice([-1,1])*r.uniform(.62,2.6); x0=r.uniform(18.4,24.); z0=r.uniform(.3,2.6); vx=-r.uniform(.5,1.7); ph=r.uniform(0,6.28,4); td=TB+r.uniform(-.1,2.2); s=r.uniform(.7,1.2)
        for f in range(PRE-2,PRE+NF+3,2):
            t=(f-1-PRE)/FPS; u=max(0,t-td); z=max(.006,z0-.24*u+.12*math.sin(u*2.3+ph[0])); gr=z<=.0061; uu=u if not gr else (z0/.24 if False else u); x=x0+vx*u*(math.exp(-u*.28)); o.location=(x,y+.16*math.sin(u*1.9+ph[1]),z) ; o.rotation_euler=(ph[1]+u*3.1,ph[2]+u*2.2,ph[3]+u*1.3) if z>.05 else (.1,.1,ph[3]); o.scale=(s,)*3 if u>0 else (0,0,0); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f); o.keyframe_insert('scale',frame=f)
class Live:
    def __init__(s):
        s.sf=[]; bpy.context.view_layer.update(); r=np.random.default_rng(4)
        for n in('T_BLOOM','T_GREEN','B_BLOOM'):
            for o in bpy.data.collections[n].objects:
                if o.type=='MESH' and o.matrix_world.translation.x<44 and o.matrix_world.translation.x>8: s.sf.append((o,o.matrix_world.copy(),r.uniform(0,6.28),r.uniform(.8,1.25)))
        s.B=[]; r=np.random.default_rng(8)
        for i in range(17):
            e=bpy.data.objects[f'BIRD{i}']; W=[q for q in e.children if q.name.startswith('bw')]; W.sort(key=lambda q:q.data.vertices[2].co.y); s.B.append((e,W,r.uniform(-9,9),r.uniform(-7,7),r.uniform(-3,3),r.uniform(0,6.28),r.uniform(2.6,3.4)))
        print('swaying',len(s.sf))
    def set(s,t):
        gust=math.exp(-max(0,t-TB)*.55)*(1 if t>TB else 0)*(1-math.exp(-max(0,t-TB)*5))
        for o,M,ph,k in s.sf:
            p=M.translation; a=(t*1.7-p.x*.33+p.y*.21); g=.5+.5*math.sin(a*.55); sw=.020+.030*g+.05*gust; ax=-(sw*(.55+.6*math.sin(a+ph*.35)))*k; ay=sw*.6*math.sin(a*1.37+ph)*k
            o.matrix_world=Matrix.Translation(p)@Matrix.Rotation(ax,4,'Y')@Matrix.Rotation(ay,4,'X')@Matrix.Translation(-p)@M
        up.fly(s.B,t+.6)
def setup(W,spp):
    sc=bpy.context.scene; r=sc.render; r.engine='CYCLES'; r.resolution_x=W; r.resolution_y=W*16//9; r.resolution_percentage=100; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.adaptive_min_samples=max(6,spp//3); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=2; c.transmission_bounces=4; c.transparent_max_bounces=20; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4.; c.use_light_tree=True; c.seed=7; sc.view_layers[0].use_pass_z=True; r.use_persistent_data=True
    r.use_motion_blur=True; r.motion_blur_shutter=.42
    f=r.image_settings; f.media_type='MULTI_LAYER_IMAGE'; f.file_format='OPEN_EXR_MULTILAYER'; f.color_depth='16'; f.exr_codec='DWAA'
def look_at(t):
    """exposure is held down on the closed door, opens with it, then settles as the eye adapts"""
    b=ss(TB,TB+.35,t); ad=ss(TB+.5,TB+2.4,t); return .62+.42*b*(1-ad)-.10*ad
def meta(t):
    o=bpy.context.scene.camera; return dict(n=int(round(t*FPS)),M=[list(q) for q in o.matrix_world],lens=o.data.lens,ex=look_at(t),haze=900,fog=(-10.,2.0,.0085),sky='reveal_s',rot=L.SUNR,rays=.30+.25*ss(TB,TB+.4,t)*(1-ss(TB+.6,TB+2.5,t)),raytint=(.42,.70,1.),inside=1,sun=(1,0,math.tan(D(2.6))),motes=1,open=swing(t))
def render(fr,W,spp,out,budget=1e9):
    t0=time.time(); os.makedirs(out,exist_ok=True); todo=[k for k in fr if not os.path.exists(f'{out}/{k:04d}.json')]
    if not todo: print('ALL DONE'); return
    bpy.ops.wm.open_mainfile(filepath=R+'/door.blend'); setup(W,spp); LV=Live(); sc=bpy.context.scene; sp=0
    for k in todo[:int(os.environ.get('NMAX','9999'))]:                 # memory creeps up; a fresh process every few frames is cheaper than being killed
        t1=time.time()
        if t1-t0+sp*1.15>budget: print('BUDGET',flush=True); break
        t=k/FPS; sc.frame_set(PRE+1+k); LV.set(t); sc.render.filepath=f'{out}/tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(f'{out}/tmp.exr',f'{out}/{k:04d}.exr'); json.dump(meta(t),open(f'{out}/{k:04d}.json','w')); sp=time.time()-t1; print('F',k,round(sp),flush=True)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='man': man()
    if c=='gait': man(False)
    if c=='stage': stage()
    if c=='render':
        a=sys.argv[2]; fr=[int(q) for q in a.split(',')] if ',' in a or a.isdigit() else list(range(*[int(q) for q in a.split(':')])); render(fr,int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],float(sys.argv[6]) if len(sys.argv)>6 else 1e9)

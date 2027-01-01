"""gait.py: plants the keeper's boots. A walking figure may never slide: the body travels at the speed of the clip's planted
foot, each stance is pinned to one spot (one tread on stairs), and the knees are solved to reach it."""
import bpy,math,numpy as np
from mathutils import Vector,Matrix,Quaternion
import keeper as K
# stance windows in clip seconds (touch-down, lift-off); lift-off may run into the next cycle
STANCE={'walk':{'Left':(.24,.985),'Right':(.844,1.589)},'climb':{'Left':(.24,1.10),'Right':(.90,1.3333+.36)},'heavy':{'Left':(.40,1.17),'Right':(1.04,1.85)},'upstairs':{'Left':(-.45,.38),'Right':(.30,1.24)}}
MID={'walk':{'Left':.62,'Right':1.224},'climb':{'Left':.64,'Right':1.307},'heavy':{'Left':.80,'Right':1.45},'upstairs':{'Left':.02,'Right':.79}}
V={'walk':1.205,'heavy':1.18}                                   # m/s of the planted foot in the clip at its own tempo
S01=lambda x:(lambda c:c*c*c*(c*(6*c-15)+10))(min(1.,max(0.,x)))
def foot(rig,s):
    """(ball point, sole points, foot yaw) in armature space, from the pose"""
    pb=rig.pose.bones; b=pb[K.P+s+'Foot']; tb=pb[K.P+s+'ToeBase']; M=b.matrix@b.bone.matrix_local.inverted(); T=tb.matrix@tb.bone.matrix_local.inverted(); h=b.bone.head_local
    heel=M@Vector((h.x,h.y+.07,0)); ball=M@Vector((h.x,h.y-.15,0)); toe=T@Vector((h.x,h.y-.25,0)); d=ball-heel
    return ball,(heel,ball,toe),math.atan2(d.x,-d.y)
KNEE=0.
def reach(rig,s,A,Rz):
    """two-bone solve: ankle to A (armature space), foot turned by Rz about the vertical"""
    pb=rig.pose.bones; vl=bpy.context.view_layer; U,L,Fo=[pb[K.P+s+n] for n in('UpLeg','Leg','Foot')]; H=U.head.copy(); k=L.head.copy(); a=Fo.head.copy(); FM=Fo.matrix.copy()
    l1=(k-H).length; l2=(a-k).length; d=A-H; D=d.length; short=0.
    if D>.998*(l1+l2): short=D-.998*(l1+l2); d=d*(.998*(l1+l2)/D); D=d.length; A=H+d
    n=d.normalized(); pole=(k-H)-n*(k-H).dot(n);
    if pole.length<.02: pole=pole+Vector((0,-.05,0)); pole=pole-n*pole.dot(n)
    if KNEE: f_=Vector((0,-1.,0)); f_=f_-n*f_.dot(n); pole=pole.normalized()*(1-KNEE)+f_.normalized()*KNEE      # knees track over the toes, not out to the sides
    pole.normalize(); x=(l1*l1-l2*l2+D*D)/(2*D); y=math.sqrt(max(0.,l1*l1-x*x)); k2=H+n*x+pole*y
    q=(k-H).rotation_difference(k2-H).to_matrix().to_4x4(); U.matrix=Matrix.Translation(H)@q@Matrix.Translation(-H)@U.matrix; vl.update()
    a1=Fo.head.copy(); k1=L.head.copy(); q=(a1-k1).rotation_difference(A-k1).to_matrix().to_4x4(); L.matrix=Matrix.Translation(k1)@q@Matrix.Translation(-k1)@L.matrix; vl.update()
    R=(Rz@FM.to_3x3()).to_4x4(); R.translation=Fo.head.copy(); Fo.matrix=R; vl.update(); return short
class Track:
    """where the body and feet go. c = clip time (unwrapped); coordinates: s along the way, w to his left, z up"""
    def __init__(t,clip,Tc): t.clip=clip; t.Tc=Tc; t.tg={}
    def stances(t,side,c):
        a,b=STANCE[t.clip][side]; n=math.floor((c-a)/t.Tc); a+=n*t.Tc; b+=n*t.Tc; return n,a,b
    def nat(t,rig,side,c):
        """natural ball coordinates at clip time c; leaves the rig posed at c"""
        K.pose_at(rig,t.clip,c%t.Tc); bpy.context.view_layer.update(); ball,_,yaw=foot(rig,side); return np.array([t.body(c)-ball.y/t.unit,ball.x]),yaw
    def target(t,rig,side,n):
        if (side,n) not in t.tg: p,yaw=t.nat(rig,side,MID[t.clip][side]+n*t.Tc); t.tg[side,n]=t.place(side,n,p)
        return t.tg[side,n]

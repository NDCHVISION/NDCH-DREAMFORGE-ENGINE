"""A man standing still is never still: breath, slow weight shift, head turns; boots pinned, hands closed on the rail.
Everything is a sum of slow sines so it is the same on every render."""
import math,bpy,keeper as K,gait as G,ext as E
from mathutils import Vector,Matrix,Quaternion
def rot(rig,b,axis,a):
    """turn bone b about an armature-space axis through its head"""
    p=rig.pose.bones[K.P+b]; h=p.head.copy(); p.matrix=Matrix.Translation(h)@Matrix.Rotation(a,4,axis)@Matrix.Translation(-h)@p.matrix; bpy.context.view_layer.update()
def body(rig,kp,t,k=1.):
    """k eases in. armature space: x to his left, -y forward, z up"""
    w=2*math.pi; ph=kp.get('seed',0.)*1.7; br=math.sin(w*t/4.3+ph); br2=math.sin(w*t/4.3+ph-.5); sw=.75*math.sin(w*t/7.9+ph)+.35*math.sin(w*t/3.7+1+ph); fb=math.sin(w*t/6.1+2+ph)
    pb=rig.pose.bones; vl=bpy.context.view_layer; vl.update(); an={}
    for s in('Left','Right'): f=pb[K.P+s+'Foot']; an[s]=f.head.copy()
    st=kp.setdefault('_an',an); H=pb[K.P+'Hips']; M=H.matrix.copy(); M.translation+=Vector((.022*sw,-.010*fb,-.004))*k; H.matrix=M; vl.update()
    for s in('Left','Right'): G.reach(rig,s,st[s],Matrix.Identity(3))
    rot(rig,'Spine','Y',-.022*sw*k); rot(rig,'Spine1','X',(-.016*br+.012*fb)*k); rot(rig,'Spine2','X',-.014*br2*k); rot(rig,'Spine2','Z',.022*math.sin(w*t/9.3+ph)*k)
    yaw=.17*math.sin(w*t/8.7+.6+ph)+.07*math.sin(w*t/3.9+ph); nod=.035*math.sin(w*t/5.3+ph)+.010*br
    rot(rig,'Neck','Z',yaw*.4*k); rot(rig,'Head','Z',yaw*.6*k); rot(rig,'Head','X',nod*k)
    for s in('Left','Right'): rot(rig,s+'Shoulder','Y',(.016 if s=='Right' else -.016)*br2*k)
def palm(rig,s):
    """palm normal in the hand bone's own axes, from the rest pose"""
    B=rig.data.bones; h=B[K.P+s+'Hand']; i=B[K.P+s+'HandIndex1'].head_local; p=B[K.P+s+'HandPinky1'].head_local; y=(h.tail_local-h.head_local).normalized(); mid=((i+p)/2-h.head_local).normalized(); n=mid.cross(p-i).normalized()
    inn=Vector((-1 if s=='Left' else 1,0,-1)); n=n if n.dot(inn)>0 else -n; R=h.matrix_local.to_3x3().inverted(); return (R@mid).normalized(),(R@n).normalized()
def grip(rig,kp,s,rr,zr,k):
    """close hand s on the round rail (radius rr, height zr). returns gap wrist to target, m"""
    MW=rig.matrix_world; I=MW.inverted(); pb=rig.pose.bones; vl=bpy.context.view_layer; A,F_,H=[pb[K.P+s+n] for n in('Arm','ForeArm','Hand')]
    if '_g'+s not in kp:
        S=MW@A.head; f=MW.to_3x3()@Vector((0,-1,0)); q=S+f*kp.get('fwd',.22); a=math.atan2(q.y,q.x); kp['_g'+s]=Vector((rr*math.cos(a),rr*math.sin(a),zr))
    g=kp['_g'+s]; out=Vector((g.x,g.y,0)).normalized(); S=MW@A.head; to=Vector((g.x-S.x,g.y-S.y,0)).normalized(); out=(out*.6+to*.4).normalized(); d=(out-Vector((0,0,.38))).normalized(); up=(Vector((0,0,-1))-d*d.dot(Vector((0,0,-1)))).normalized()
    y_,n_=palm(rig,s); src=Matrix((y_,n_,y_.cross(n_))).transposed(); dst=Matrix((d,up,d.cross(up))).transposed(); Rw=dst@src.inverted()
    W=g-d*.082-up*.043; T=(I@W); a0=H.head.copy(); T=a0.lerp(T,k)
    # two-bone solve with the elbow kept low and out
    h=A.head.copy(); e=F_.head.copy(); l1=(e-h).length; l2=(a0-e).length; D=T-h; L=D.length; short=max(0,L-.995*(l1+l2)); 
    if short: D=D*(.995*(l1+l2)/L); L=D.length
    n=D.normalized(); pole=Vector((1. if s=='Left' else -1.,.55,-.9)); pole=(pole-n*pole.dot(n)).normalized(); p0=(e-h)-n*(e-h).dot(n); pole=(p0.normalized().lerp(pole,k) if p0.length>.01 else pole); pole=(pole-n*pole.dot(n)).normalized(); x=(l1*l1-l2*l2+L*L)/(2*L); e2=h+n*x+pole*math.sqrt(max(0,l1*l1-x*x))
    q=(e-h).rotation_difference(e2-h).to_matrix().to_4x4(); A.matrix=Matrix.Translation(h)@q@Matrix.Translation(-h)@A.matrix; vl.update()
    e1=F_.head.copy(); a1=H.head.copy(); q=(a1-e1).rotation_difference(h+D-e1).to_matrix().to_4x4(); F_.matrix=Matrix.Translation(e1)@q@Matrix.Translation(-e1)@F_.matrix; vl.update()
    Q=H.matrix.to_quaternion(); Rq=(I.to_3x3()@Rw).to_quaternion(); Q=Q.slerp(Rq if Q.dot(Rq)>=0 else -Rq,k); M=Q.to_matrix().to_4x4(); M.translation=H.head.copy(); H.matrix=M; vl.update(); K.fingers(rig,s,.45+.45*k); return ((MW@H.head)-W).length,short

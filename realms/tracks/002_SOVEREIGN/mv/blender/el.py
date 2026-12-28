import sys,bpy,film as F,numpy as np
for nm in sys.argv[1:]:
    sp=F.BY[nm]; bpy.ops.wm.open_mainfile(filepath=f"{F.R}/{sp['set']}.blend")
    for o in list(bpy.data.objects):
        if o.type!='ARMATURE' and o.name!='top': bpy.data.objects.remove(o)
    rig=next(o for o in bpy.data.objects if o.type=='ARMATURE'); kp=dict(sp['keeper'],lantern=False); kp['t0']=sp['t']; kp['dur']=sp['end']-sp['t']; N=30+int(round(kp['dur']*24)); F.anim(rig,kp,1,N,lambda f:sp['t']+(f-30)/24.)
    for b in('RightForeArm','LeftForeArm','RightHand','Head','LeftFoot'):
        P=[]
        for f in range(24,N+1): bpy.context.scene.frame_set(f); P.append((rig.matrix_world@rig.pose.bones[F.K.P+b].head)[:])
        P=np.array(P)*1000; v=np.diff(P,axis=0); a=np.diff(v,axis=0); s=np.linalg.norm(v,axis=1); print(nm,b,'range mm',np.ptp(P,axis=0).round(0),'max mm/frame',s.max().round(1),'med',np.median(s).round(1),'max accel',np.linalg.norm(a,axis=1).max().round(1),'at',int(s.argmax()))

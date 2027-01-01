import sys,bpy,film as F,numpy as np,time,os
for nm in sys.argv[1:]:
    sp=F.BY[nm]; bpy.ops.wm.open_mainfile(filepath=f"{F.R}/{sp['set']}.blend")
    keep={'top'}; 
    for o in list(bpy.data.objects):
        if o.type!='ARMATURE' and o.name not in keep: bpy.data.objects.remove(o)
    rig=next(o for o in bpy.data.objects if o.type=='ARMATURE'); kp=dict(sp['keeper'],dbg=1); kp['t0']=sp['t']; kp['dur']=sp['end']-sp['t']
    if kp['mode']=='path': kp['ph']=1.
    N=30+int(round(kp['dur']*24)); t=time.time(); print('==',nm,flush=True); R=F.anim(rig,kp,1,N,lambda f:sp['t']+(f-30)/24.); print('time',round(time.time()-t,1),'z',[round(R[f][0].z,3) for f in range(30,N,6)],flush=True)

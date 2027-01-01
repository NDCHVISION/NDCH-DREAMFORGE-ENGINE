"""motion.py BEAT: how much he moves, from the saved pose. Lean and its swing, body travel, stride, hem travel. Too much reads as acting, not weight"""
import bpy,sys,math,numpy as np,ext as E,move as M
b=sys.argv[1]; src=sys.argv[2] if len(sys.argv)>2 else 'man'; bpy.ops.wm.open_mainfile(filepath=f'{E.ROOT}/mv_{b}_{src}.blend'); sc=bpy.context.scene; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; N=int(M.LEN[b]*24); P=M.P; pb=rig.pose.bones; T=[];F=[];H=[];S=[];W=[]
for k in range(N):
    sc.frame_set(37+k); h=pb[P+'Hips'].head.copy(); n=pb[P+'Neck'].head.copy(); v=n-h; T.append(math.degrees(math.atan2(-v.y,v.z))); S.append(math.degrees(math.atan2(v.x,v.z))); H.append((rig.matrix_world@h)[:]); F.append(pb[P+'LeftFoot'].head.y-pb[P+'RightFoot'].head.y); W.append(rig.matrix_world.to_3x3()@v)
T,S,H,F=map(np.array,(T,S,H,F)); r=lambda a:f'{a.mean():.1f} mean, {a.min():.1f} to {a.max():.1f}'
print('LEAN forward deg',r(T)); print('LEAN sideways deg',r(S)); print('FEET apart front to back cm',round(float(np.ptp(F)*50)),'| speed m/s',round(float(np.linalg.norm(H[-1]-H[0])/N*24),2))
if b=='rope': print('BODY travel cm',np.ptp(H-H[0],axis=0).round(3)*100,'peak speed cm/s',round(float(np.linalg.norm(np.diff(H,axis=0),axis=1).max()*2400)))
p=np.frombuffer(open(f'mv_{b}.pc2','rb').read()[32:],np.float32).reshape(N+39,-1,3)[36:36+N]; z=p[0,:,2]; i=np.where(z<np.percentile(z,8))[0]; hp=np.array([pb[P+'Hips'].bone.head_local]) ; q=p[:,i].mean(1); print('HEM centre travel in his frame cm',(np.ptp(q,axis=0)*100).round(1),'peak mm/frame',round(float(np.linalg.norm(np.diff(q,axis=0),axis=1).max()*1000)))
w=np.ptp(p[:,i],axis=1); print('HEM width cm side/front',(w.min(0)*100).round(),(w.max(0)*100).round())

bad=[]
if b=='walk' and T.mean()>12: bad.append('leans too far forward')
if b=='walk' and np.ptp(F)*50>70: bad.append('steps too long')
if b=='rope' and max(np.ptp(H[:,0]),np.ptp(H[:,1]))>.17: bad.append('body slides too far')
if b=='rope' and np.ptp(q[:,0])>.13: bad.append('coat swings too far')
print('MOTION',b,'FAIL: '+', '.join(bad) if bad else 'OK')

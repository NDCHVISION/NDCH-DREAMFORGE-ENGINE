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
if b=='walk':      # the leg must swing, not snap: a boot that jumps off the ground or hangs high and stomps reads as a march
    TH=[]
    for k in range(N):
        sc.frame_set(37+k); TH.append([math.degrees(math.atan2(-(pb[P+s_+'Leg'].head-pb[P+s_+'UpLeg'].head).y,-(pb[P+s_+'Leg'].head-pb[P+s_+'UpLeg'].head).z)) for s_ in('Left','Right')])
    TH=np.array(TH); sn=np.abs(np.diff(TH,axis=0)).max(); print('THIGH highest deg',round(TH.max()),'| fastest deg a frame',round(sn,1))
    if TH.max()>52: bad.append('knee too high')
    if sn>15: bad.append('leg snaps')
if b=='walk':      # the real step on the ground and how often it comes: a short step at a quick rate reads as a shuffle
    A={}
    for sd in('Left','Right'):
        Z=[]
        for k in range(N): sc.frame_set(37+k); Z.append((rig.matrix_world@pb[P+sd+'Foot'].head)[:2])
        Z=np.array(Z); v=np.r_[9,np.linalg.norm(np.diff(Z,axis=0),axis=1)*24]; on=v<.05; i=0
        while i<N:
            if on[i]:
                j=i
                while j+1<N and on[j+1]: j+=1
                if j-i>4: A[i]=Z[(i+j)//2]
                i=j+1
            else: i+=1
    ks=sorted(A); st=[float(np.linalg.norm(A[q]-A[p])) for p,q in zip(ks,ks[1:])]; iv=np.diff([q for q in ks if q>2])/24; L_=np.mean(st); C_=60/np.mean(iv); print('STEP on the ground cm',round(L_*100),'| steps a minute',round(C_),'| seconds a step',np.round(iv,2))
    if len(iv)>2 and max(iv)/min(iv)>1.3: bad.append('uneven rhythm')
    if L_<.50: bad.append('steps too short')
    if C_>76: bad.append('steps too quick')
if b=='walk' and T.mean()>12: bad.append('leans too far forward')
if b=='walk' and L_>.70: bad.append('steps too long')
if b=='rope' and max(np.ptp(H[:,0]),np.ptp(H[:,1]))>.17: bad.append('body slides too far')
if b=='rope' and np.ptp(q[:,0])>.13: bad.append('coat swings too far')
print('MOTION',b,'FAIL: '+', '.join(bad) if bad else 'OK')

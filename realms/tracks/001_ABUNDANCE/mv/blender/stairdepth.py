import bpy,sys,door as d,numpy as np,gh as G,math
b=sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=d.R+f'/mv_{b}_man.blend'); sc=bpy.context.scene; NF=sc.frame_end-d.PRE-3; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
def V(n):
    o=bpy.data.objects[n]; dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); m=e.to_mesh(); a=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',a); M=np.array(e.matrix_world); e.to_mesh_clear(); return a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
if b=='rope':
    r=[]; 
    for k in range(0,NF,6): sc.frame_set(d.PRE+1+k); r.append([round((V(n)[:,2].min()-G.GZ)*1000,1) for n in('bootLeft','bootRight')])
    print('lowest boot point mm',r)
if b=='stair':
    for k in range(0,NF,9):
        sc.frame_set(d.PRE+1+k); X=V('coat'); th=np.arctan2(X[:,1]-G.ST[1],X[:,0]-G.ST[0]); rr=np.hypot(X[:,0]-G.ST[0],X[:,1]-G.ST[1]); out=[]
        p=rig.matrix_world.translation; ia=None
        for i in range(G.NT):
            z=G.RISE*(i+1); dl=(th-G.SA(i)+math.pi)%(2*math.pi)-math.pi; q=(np.abs(dl)<math.radians(G.ANG*.56))&(rr<1.12)&(X[:,2]<z+.012)&(X[:,2]>z-.047)
            if q.any(): out.append((i,int(q.sum()),'hem-ish z above rig %.2f'%(X[q][:,2].mean()-p.z),'r %.2f-%.2f'%(rr[q].min(),rr[q].max()),'ang from body %.0f'%math.degrees(np.median((th[q]-math.atan2(p.y-G.ST[1],p.x-G.ST[0])+math.pi)%(2*math.pi)-math.pi))))
        print(k,out, 'max r',rr.max().round(2))

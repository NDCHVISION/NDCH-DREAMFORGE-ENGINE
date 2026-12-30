import sys,bpy; sys.path.insert(0,'/home/claude/pl')
import ext as E,captain as C,keeper as K,numpy as np
E.reset(); c=E.coll('CAP'); r=K.make(c); o=r['coat']; V=np.array([v.co for v in o.data.vertices]); G={g.index:g.name for g in o.vertex_groups}
arm=np.array([sum(g.weight for g in v.groups if 'Arm' in G[g.group] or 'Hand' in G[g.group]) for v in o.data.vertices]); print(len(V),V.min(0),V.max(0),[m.type for m in o.modifiers],sorted(set(G.values())))
for z in np.arange(.9,1.5,.05):
    m=(abs(V[:,2]-z)<.02)&(arm<.35); q=V[m]; print('%.2f n%d x%.3f front%.3f back%.3f'%(z,m.sum(),abs(q[:,0]).max(),q[:,1].min(),q[:,1].max()), ' '.join('%.3f'%(q[abs(abs(q[:,0])-x)<.02][:,1].min() if (abs(abs(q[:,0])-x)<.02).any() else 9) for x in(0,.05,.1,.15,.19)))

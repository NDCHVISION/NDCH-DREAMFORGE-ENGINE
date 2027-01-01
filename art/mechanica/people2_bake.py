"""People with the whole face: every action the model has, not 18 of them. Writes people/<name>.npz with its own 'fn' list (figure.Body reads it)."""
import torch,anny,numpy as np,os,sys
D=os.path.dirname(os.path.abspath(__file__))+'/people'
CAST=dict(mother=(1.,.74,.30,.36,.50,.70,.80,.20,0), boy=(0.,.235,.42,.42,.50,.55,.85,.15,0))
m=anny.Anny(topology="anny-quads",facial_actions="all",phenotypes="all").to(dtype=torch.float32); LB=m.phenotype_labels
FA=list(getattr(m,'facial_action_labels',None) or getattr(m,'facial_actions_labels',None) or []); print(len(FA),FA); print([a for a in dir(m) if 'facial' in a]); print(LB)
I=torch.eye(4)[None,None].repeat(1,m.bone_count,1,1); key=['gender','age','muscle','weight','height','proportions','african','asian','caucasian']
for n in sys.argv[1:] or CAST:
    ph={k:v for k,v in zip(key,CAST[n]) if k in LB}; o=m(pose_parameters=I,phenotype_kwargs=ph); v=o['rest_vertices'][0].numpy(); h=o['rest_bone_heads'][0].numpy(); z=v[:,2].min()
    fc=[(m(pose_parameters=I,phenotype_kwargs=ph,facial_actions={a:1.})['rest_vertices'][0].numpy()-v).astype('f2') for a in FA]; v=v-[0,0,z]; h=h-[0,0,z]; print(n,v.max(0)); np.savez_compressed(f'{D}/{n}.npz',v=v.astype('f4'),h=h.astype('f4'),face=np.array(fc),fn=np.array(FA))

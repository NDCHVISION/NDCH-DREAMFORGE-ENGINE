"""Bakes the cast to people/<name>.npz from Anny (Apache-2.0; its MakeHuman data is CC0). Only needed to add or change a person; the films read the npz.
  pip install torch roma trimesh pyyaml safetensors warp-lang requests; pip install --no-deps anny==0.6.2; python3 people_bake.py"""
import torch,anny,numpy as np,os,sys
D=os.path.dirname(os.path.abspath(__file__))+'/people'; os.makedirs(D,exist_ok=True)
FACE=['eyeBlinkLeft','eyeBlinkRight','jawOpen','mouthSmileLeft','mouthSmileRight','browInnerUp','browDownLeft','browDownRight','eyeLookDownLeft','eyeLookDownRight','eyeSquintLeft','eyeSquintRight','mouthPressLeft','mouthPressRight','mouthFrownLeft','mouthFrownRight','eyeWideLeft','eyeWideRight']
#          gender age muscle weight height proportions african asian caucasian
CAST=dict(keeper=(0.,.86,.62,.50,.62,.55,1.,0,0), novice=(0.,.66,.50,.42,.55,.6,0,.7,.3), mason=(0.,.74,.80,.58,.58,.5,.5,0,.5), woman=(1.,.70,.45,.42,.55,.65,.8,.2,0), elder=(1.,.95,.42,.50,.45,.45,.2,.8,0), girl=(1.,.245,.42,.46,.50,.55,.9,.1,0),
 worker=(0.,.72,.70,.55,.60,.55,0,.2,.8), player=(1.,.74,.45,.45,.55,.6,0,0,1.), player2=(0.,.80,.50,.52,.60,.55,1.,0,0), printer=(0.,.78,.60,.55,.60,.55,.6,.4,0))
m=anny.Anny(topology="anny-quads",facial_actions="all",phenotypes="all").to(dtype=torch.float32); LB=m.phenotype_labels; print(LB)
I=torch.eye(4)[None,None].repeat(1,m.bone_count,1,1); key=['gender','age','muscle','weight','height','proportions','african','asian','caucasian']
par=m.bone_parents; par=np.array(par.tolist() if hasattr(par,'tolist') else par)
only=sys.argv[1:] or CAST
for n in only:
    ph={k:v for k,v in zip(key,CAST[n]) if k in LB}; o=m(pose_parameters=I,phenotype_kwargs=ph); v=o['rest_vertices'][0].numpy(); h=o['rest_bone_heads'][0].numpy(); z=v[:,2].min(); 
    fc=[(m(pose_parameters=I,phenotype_kwargs=ph,facial_actions={a:1.})['rest_vertices'][0].numpy()-v).astype('f2') for a in FACE]
    v=v-[0,0,z]; h=h-[0,0,z]; print(n,v.max(0),h[m.bone_labels.index('head')])
    np.savez_compressed(f'{D}/{n}.npz',v=v.astype('f4'),h=h.astype('f4'),face=np.array(fc))
np.savez_compressed(f'{D}/rig.npz',par=par,names=np.array(m.bone_labels),bi=m.vertex_bone_indices.numpy().astype('i2'),bw=m.vertex_bone_weights.numpy().astype('f4'),faces=m.faces.numpy().astype('i4'),uv=m.texture_coordinates.numpy().astype('f4'),fuv=m.face_texture_coordinate_indices.numpy().astype('i4'),fn=np.array(FACE))

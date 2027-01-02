"""Faces shaped from real reference, not the model's average: noses, lips, cheekbones and brows set one by one. Writes people/<name>.npz."""
import torch,anny,numpy as np,os,sys
D=os.path.dirname(os.path.abspath(__file__))+'/people'
both=lambda d:{**{k:v for k,v in d.items() if not k.startswith('*')},**{s+k[1:]:v for k,v in d.items() if k.startswith('*') for s in('l','r')}}
FACE=dict(
 mother=both({'nose-width2-incr':.16,'nose-width3-incr':.18,'nose-nostrils-width-incr':.15,'nose-flaring-incr':.10,'nose-point-width-incr':.12,'nose-hump-incr':-.10,'mouth-upperlip-volume-incr':.35,'mouth-lowerlip-volume-incr':.35,'mouth-upperlip-height-incr':.20,'mouth-lowerlip-height-incr':.15,'mouth-scale-horiz-incr':.05,'nose-scale-vert-incr':-.25,'nose-scale-horiz-incr':-.28,'eyebrows-trans-forward':-.45,'mouth-scale-horiz-incr':-.12,'*-cheek-bones-incr':.55,'*-cheek-volume-incr':.38,'*-eye-bag-incr':.15,'*-eye-height2-incr':.15,'*-eye-scale-incr':.50,'chin-width-incr':-.75,'chin-bones-incr':-.65,'chin-jaw-drop-incr':-.35,'chin-height-incr':-.30,'forehead-scale-vert-incr':-.25,'head-scale-vert-incr':-.20,'head-fat-incr':-.10}),
 boy=both({'nose-width2-incr':.05,'nose-point-width-incr':.05,'nose-hump-incr':-.25,'nose-scale-horiz-incr':-.20,'nose-scale-vert-incr':-.15,'mouth-scale-horiz-incr':-.38,'mouth-upperlip-volume-incr':.50,'mouth-lowerlip-volume-incr':.45,'mouth-upperlip-height-incr':.35,'mouth-lowerlip-height-incr':.25,'mouth-cupidsbow-incr':.25,'*-cheek-volume-incr':.35,'*-cheek-bones-incr':.10,'*-eye-scale-incr':.55,'*-eye-height2-incr':.25,'chin-width-incr':-.50,'chin-bones-incr':-.40,'chin-jaw-drop-incr':-.25,'chin-height-incr':-.15,'forehead-scale-vert-incr':-.25,'head-scale-vert-incr':-.20,'head-scale-horiz-incr':-.28,'head-back-scale-depth-incr':.25,'head-fat-incr':-.15}))
CAST=dict(mother=(1.,.67,.28,.44,.50,.70,1.,0,0), boy=(0.,.225,.42,.42,.50,.55,1.,0,0))
m=anny.Anny(topology="anny-quads",facial_actions="all",phenotypes="all",local_changes="all").to(dtype=torch.float32); LB=m.phenotype_labels
FA=list(m.facial_action_labels); I=torch.eye(4)[None,None].repeat(1,m.bone_count,1,1); key=['gender','age','muscle','weight','height','proportions','african','asian','caucasian']
for n in sys.argv[1:] or CAST:
    ph={k:v for k,v in zip(key,CAST[n]) if k in LB}; lc=FACE[n]; miss=[k for k in lc if k not in m.local_change_labels]; assert not miss,miss
    kw=dict(pose_parameters=I,phenotype_kwargs=ph,local_changes_kwargs=lc); o=m(**kw); v=o['rest_vertices'][0].numpy(); h=o['rest_bone_heads'][0].numpy(); z=v[:,2].min()
    fc=[(m(**kw,facial_actions={a:1.})['rest_vertices'][0].numpy()-v).astype('f2') for a in FA]; v=v-[0,0,z]; h=h-[0,0,z]; print(n,v.max(0)); np.savez_compressed(f'{D}/{n}.npz',v=v.astype('f4'),h=h.astype('f4'),face=np.array(fc),fn=np.array(FA))

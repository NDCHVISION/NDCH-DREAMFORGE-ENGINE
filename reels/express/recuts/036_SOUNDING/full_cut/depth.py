import torch,cv2,numpy as np
from transformers import DepthAnythingForDepthEstimation as DA
from PIL import Image
DM=DA.from_pretrained("depth-anything/Depth-Anything-V2-Small-hf").eval()
MU,SD=np.float32([.485,.456,.406]),np.float32([.229,.224,.225])
def tn(b,w,h):
    r=(cv2.resize(cv2.cvtColor(b,4),(w,h),interpolation=2).astype(np.float32)/255-MU)/SD;return torch.from_numpy(r.transpose(2,0,1)[None])
W='/home/claude/work/s36/'
import os;os.makedirs(W+'geo',exist_ok=True)
from transformers import SegformerForSemanticSegmentation
n='nvidia/segformer-b0-finetuned-ade-512-512';sm=SegformerForSemanticSegmentation.from_pretrained(n).eval()
for k,f in dict(above='new2/ab_sounding_above_clip_take2',nar='new2/sounding_narrows_clip_take2',way='new2/sounding_way_out_clip_take2',f1='raw/sounding_clip01_r2_take1',f2='raw/sounding_clip01_r2_take2').items():
    c=cv2.VideoCapture(W+f+'.mp4');F=[]
    while 1:
        o,x=c.read()
        if not o:break
        F.append(x)
    M=[];D=[]
    for i,x in enumerate(F):
        b=cv2.convertScaleAbs(x,alpha=1.8,beta=12) 
        with torch.no_grad():l=sm(tn(b,480,832)).logits
        l=torch.nn.functional.interpolate(l,(832,480),mode='bilinear')[0].softmax(0)[12].numpy();M.append((l*255).astype(np.uint8))
        if i%8==0:
            with torch.no_grad():d=DM(tn(b,518,896)).predicted_depth[0].numpy()
            D.append(cv2.resize(d,(480,832)))
    np.savez_compressed(W+f'geo/{k}.npz',m=np.array(M),d=np.array(D))
    v=lambda d:cv2.cvtColor((255*(d-d.min())/(np.ptp(d))).astype(np.uint8),8)
    cv2.imwrite(f'/tmp/g_{k}.png',np.hstack([F[40],v(D[5]),cv2.cvtColor(M[40],8)]));print(k,len(F))

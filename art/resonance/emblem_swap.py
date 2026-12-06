import cv2, numpy as np
from PIL import Image, ImageFilter
src='/mnt/user-data/uploads/960b31c4-image.png'
im=cv2.imread(src)
# mask the AI emblem (bright gold pixels in its box) and inpaint it away
x0,y0,x1,y1=365,1405,565,1575
roi=im[y0:y1,x0:x1]; hsv=cv2.cvtColor(roi,cv2.COLOR_BGR2HSV)
m=((hsv[...,2]>60)).astype(np.uint8)*255
m=cv2.dilate(m,np.ones((9,9),np.uint8))
mask=np.zeros(im.shape[:2],np.uint8); mask[y0:y1,x0:x1]=m
clean=cv2.inpaint(im,mask,9,cv2.INPAINT_TELEA)
clean=cv2.resize(clean,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
base=Image.fromarray(cv2.cvtColor(clean,cv2.COLOR_BGR2RGB)).convert('RGBA')
em=Image.open('/home/claude/ndch-dreamforge-engine/assets/brand/ndch_emblem_gold_rgba.png').convert('RGBA')
ew=205; em=em.resize((ew,int(em.height*ew/em.width)),Image.LANCZOS)
cx,cy=536,int(1920*0.889)
ex,ey=cx-ew//2,cy-em.height//2
glow=Image.new('RGBA',base.size,(0,0,0,0)); a=em.split()[3]
g=Image.new('RGBA',em.size,(255,170,70,0)); g.putalpha(a.point(lambda v:int(v*0.55)))
glow.paste(g,(ex,ey),g); glow=glow.filter(ImageFilter.GaussianBlur(18))
base=Image.alpha_composite(base,glow)
base.paste(em,(ex,ey),em)
base.convert('RGB').save('RESONANCE_MOTION_cover_vertical_v3.jpg',quality=95)
base.convert('RGB').resize((540,960)).save('/tmp/v2.jpg')

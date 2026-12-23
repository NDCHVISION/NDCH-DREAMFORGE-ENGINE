"""Carousel slides with their lines set in: 4:5 (1080x1350) for Instagram/Facebook, 9:16 (1080x1920) for TikTok."""
import os,cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
HUB=os.environ['HUB'];OUT=sys.argv[1];sys.path.insert(0,'/root/build/p')
os.chdir('/root/build/p');import render as R
F=HUB+'/assets/fonts/CormorantGaramond-Bold.ttf'
em=Image.open(HUB+'/assets/brand/ndch_emblem_gold_rgba.png').convert('RGBA')
G=HUB+'/art/gold-in-the-cracks/slides/';P=HUB+'/art/pulled-back/pose/'
rd=cv2.imread
def noise(p):return rd(p)
S=[('002_GOLD_IN_THE_CRACKS',i+1,n,rd(G+f),t,*a) for i,(n,f,t,a) in enumerate([
 ('the_break','01_the_break_v5.png','Everything breaks.',(.5,.5,.10,.13)),
 ('the_pieces','02_the_pieces_v4.png','Keep every piece.\nEven the sharp ones.',(.5,.62,.86,.80)),
 ('the_seam','03_the_seam_v4.png',"Don't hide the crack.\nFill it.",(.5,.5,.86,.80)),
 ('the_mend','04_the_mend_v3.png','Stronger at the seams now.',(.5,.40,.885,.735)),
 ('the_return','05_the_return_v4.png','Where you broke\nis where the gold goes.',(.5,.35,.86,.80))])]
S+=[('003_PULLED_BACK',i+1,n,im,t,*a) for i,(n,im,t,a) in enumerate([
 ('pull',rd(P+'pick_01_pull_v6.png'),'Let it pull you back.',(.5,.4,.09,.14)),
 ('hold',R.P2,'Hold it where it hurts.',(.45,.5,.09,.14)),
 ('aim',rd(P+'pick_03_aim_v5.png'),'One point.\nEverything else is weather.',(.5,.4,.10,.14)),
 ('release',R.arrow_fix.let_go(R.CF[37].copy(), 9.0, R.OX, 37.0),'Let go of everything\nbut the aim.',(.5,.4,.10,.14)),
 ('mark',rd(P+'pick_05_mark_v3.png'),'It only looked like retreat.',(.62,.4,.09,.14))])]
def make(im,W,H,cx,cy,ly,txt):
    h,w=im.shape[:2];s=max(W/w,H/h);im=cv2.resize(im,(round(w*s),round(h*s)),interpolation=cv2.INTER_LANCZOS4)
    h,w=im.shape[:2];x=int(np.clip(cx*w-W/2,0,w-W));y=int(np.clip(cy*h-H/2,0,h-H));f=im[y:y+H,x:x+W].astype(np.float32)
    c=Image.new('L',(W,H),0);d=ImageDraw.Draw(c);ft=ImageFont.truetype(F,88);rows=txt.split('\n');lh=100;y0=ly*H-lh*len(rows)/2
    for i,r in enumerate(rows):d.text(((W-d.textlength(r,font=ft))/2,y0+i*lh),r,font=ft,fill=255)
    a=np.asarray(c).astype(np.float32)/255;big=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((25,25))),(0,0),38)*.75,0,.6)
    sh=np.clip(cv2.GaussianBlur(cv2.dilate(a,np.ones((5,5))),(0,0),6),0,1)*.75
    f=f*(1-np.maximum(big,sh))[...,None];f=f*(1-a[...,None])+np.array([235,242,245],np.float32)*a[...,None]
    return np.clip(f,0,255).astype(np.uint8)
for ser,i,n,im,t,cx,cy,l45,l916 in S:
    for tag,W,H,ly in(('4x5',1080,1350,l45),('tiktok_916',1080,1920,l916)):
        img=make(im,W,H,cx,cy,ly,t)
        if i==1:                                                     # the opening slide is the thumbnail: it carries the mark
            e=np.asarray(em.resize((120,round(em.height*120/em.width)),Image.LANCZOS)).astype(np.float32);eh,ew=e.shape[:2]
            fx,fy=((.5,.90) if tag=='4x5' else (.5,.80)) if ser[:3]=='002' else ((.90,.93) if tag=='4x5' else (.5,.93));y=int(H*fy)-eh//2;x=int(W*fx)-ew//2;al=e[...,3:]/255
            img[y:y+eh,x:x+ew]=(img[y:y+eh,x:x+ew]*(1-al)+e[...,[2,1,0]]*al).astype(np.uint8)
        cv2.imwrite(f'{OUT}/{ser}_slide_{i:02d}_{n}_{tag}.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,95])
import glob
for tag,hh in(('4x5',480),('tiktok_916',600)):
    rows=[np.hstack([cv2.resize(cv2.imread(f),(384,480) if tag=='4x5' else (337,600)) for f in sorted(glob.glob(f'{OUT}/{s}_*{tag}.jpg'))]) for s in('002','003')]
    cv2.imwrite(f'/root/persist-work/s_{tag}.jpg',np.vstack(rows))

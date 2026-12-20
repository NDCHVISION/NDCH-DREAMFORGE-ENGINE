import cv2,numpy as np,subprocess,json,re
R='/home/claude/ndch-dreamforge-engine/remotion'
P='/home/claude/ndch-dreamforge-engine/docs/apparel/print'
S='/mnt/user-data/uploads/Downloads/SONNARA_promo/source'
out={}
for n,photo,svg in [('legacy','etsy_9053629072.jpg','medallion_base_legacy_print.svg'),('seeds','etsy_9053600332.jpg','seeds_print.svg')]:
    im=cv2.imread(f'{S}/{photo}'); h,w=im.shape[:2]
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    bg=(g>215).astype(np.uint8); m=bg.copy(); ff=np.zeros((h+2,w+2),np.uint8)
    for seed in [(0,0),(w-1,0),(0,h-1),(w-1,h-1)]: cv2.floodFill(m,ff,seed,2)
    fg=(m!=2).astype(np.uint8)*255
    fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    n2,lab,st,_=cv2.connectedComponentsWithStats(fg); k=1+np.argmax(st[1:,4]); fg=((lab==k)*255).astype(np.uint8)
    fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    alpha=cv2.GaussianBlur(cv2.erode(fg,np.ones((3,3),np.uint8)),(5,5),0)
    cv2.imwrite(f'{R}/public/sonnara/{n}_shirt.png',np.dstack([im,alpha]))
    x,y,bw,bh=cv2.boundingRect(fg)
    # align print canvas (3600x4800) to photo: match rendered alpha at scales
    subprocess.run(['rsvg-convert','-w','900',f'{P}/{svg}','-o','/tmp/p.png'],check=True)
    A=cv2.imread('/tmp/p.png',cv2.IMREAD_UNCHANGED)[:,:,3]
    ys,xs=np.where(A>20); cx0,cy0,cx1,cy1=xs.min(),ys.min(),xs.max(),ys.max()
    T=A[cy0:cy1+1,cx0:cx1+1].astype(np.float32)
    best=None
    gf=g.astype(np.float32)
    for sc in np.linspace(0.5,1.6,111):
        t=cv2.resize(T,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
        if t.shape[0]>=h or t.shape[1]>=w: break
        r=cv2.matchTemplate(gf,t,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(r)
        if best is None or mv>best[0]: best=(mv,sc,ml)
    mv,sc,ml=best
    kpx=sc*900/3600  # photo px per print unit
    ox=ml[0]-cx0*sc; oy=ml[1]-cy0*sc
    print(n,'match',round(mv,3),'kpx',kpx,'origin',ox,oy,'shirt',x,y,bw,bh)
    out[n]={'align':[ox,oy,kpx],'shirt':[x,y,bw,bh],'size':[w,h]}
json.dump(out,open(f'{R}/src/sonnara/heritage_shirts.json','w'))
# NDCH wordmark dark
s=open('/home/claude/apparel/out/brand_ndch_color.svg').read(); print(set(re.findall(r'fill="([^"]+)"',s)), s[:200])

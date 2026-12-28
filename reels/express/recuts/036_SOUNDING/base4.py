import cv2,numpy as np,subprocess,re
src=open('base.py').read();exec(src[:src.index("P=rd(")]);exec(src[src.index("def slow"):src.index("o=subprocess")])
im=lambda n:up(cv2.imread(f'raw/{n}.webp'))
P=rd(D+'clip05.mp4');q=[np.percentile(cv2.resize(f,(90,160))[125:,:,2],99) for f in P];d=np.diff(q);print('clip5 steps',[round(i/24,2) for i in range(1,len(d)-1) if d[i]>25 and d[i]>=d[i-1] and d[i]>=d[i+1]])
def crop(f,z,x,y):
    w,h=1080/z,1920/z;a=np.clip(x*1080-w/2,0,1080-w);b=np.clip(y*1920-h/2,0,1920-h);g=cv2.warpAffine(f,np.float32([[z,0,-a*z],[0,z,-b*z]]),(1080,1920),flags=4);return cv2.addWeighted(g,1.3,cv2.GaussianBlur(g,(0,0),1.6),-.3,0)
F1=slow(rd('raw/sounding_clip01_r2_take1.mp4'),150);F1b=slow(rd('raw/sounding_clip01_r2_take2.mp4'),150);B=slow(rd('raw/sounding_clip03_take1.mp4'),300);N2=slow(rd('new2/sounding_narrows_clip_take2.mp4'),156);A2=slow(rd('new2/ab_sounding_above_clip_take2.mp4'),156);X2=slow(rd('new2/sounding_way_out_clip_take2.mp4'),156)
o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p base4.mp4'.split(),stdin=subprocess.PIPE)
n=0
def put(f):
    global n;o.stdin.write(f.tobytes());n+=1
S=lambda a,b:range(round((b-a)*30))
W=im('sounding_s2_wide_take1');yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32)
def sky(f,cx,cy,rx,ry,k=.30):   # no daylight until she earns it
    m=np.exp(-(((xx-cx*1080)/(rx*1080))**2+((yy-cy*1920)/(ry*1920))**2))[...,None];d=f.astype(np.float32);l=d.max(2,keepdims=True);t=d*np.minimum(1,(38+.22*np.maximum(0,l-38))/np.maximum(l,1));return np.clip(d*(1-m)+t*m,0,255).astype(np.uint8)
def cool(f,s=.72):
    g=f.astype(np.float32);l=g.mean(2,keepdims=True);return np.clip((l+(g-l)*s)*np.float32([.92,.94,1.0]),0,255).astype(np.uint8)
W=sky(W,.55,.10,.42,.24)
nar=lambda i:cool(sky(up(N2[i]),.47,.13,.16,.17))
for i in S(0,2.6):put(up(F1[i]))
for i in S(2.6,5.2):put(W)
for i in S(5.2,8.2):put(up(B[i]))
for i in S(8.2,12):put(nar(i))
for i in S(12,14):put(crop(up(F1b[30+i]),1.7,.47,.62))
for i in S(14,16.6):put(crop(nar(76+i),1.55,.5,.40))
for i in S(16.6,18.8):put(crop(up(B[129+i]),1.6,.5,.72))
for i in S(18.8,20.8):put(cool(crop(up(A2[i]),1.75,.5,.5)))
for i in S(20.8,23.8):put(cool(up(A2[60+i])))
for i in S(23.8,25.8):put(up(X2[i]))
for i in S(25.8,27.8):put(crop(up(X2[60+i]),1.45+.004*i,.52,.36))
K=78
for i in range(K):
    f=up(F1[K-1-i]).astype(np.float32);t=i/30;q=np.clip((t-1.45)/1.1,0,1);q=q*q*(3-2*q);w=np.float32([.62,1.0,1.42])*1.45*(.55+.45*np.exp(-((xx-300)/700)**2)[...,None]);f=f*(w*(1-q)+.07*q);f=np.where(f>205,205+(f-205)*.3,f);put(np.clip(f,0,255).astype(np.uint8))
o.stdin.close();print(o.wait(),n/30)

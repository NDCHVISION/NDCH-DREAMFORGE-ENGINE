import cv2,numpy as np,subprocess,re
src=open('base.py').read();exec(src[:src.index("P=rd(")]);exec(src[src.index("def slow"):src.index("o=subprocess")])
im=lambda n:up(cv2.imread(f'raw/{n}.webp'))
P=rd(D+'clip05.mp4');q=[np.percentile(cv2.resize(f,(90,160))[125:,:,2],99) for f in P];d=np.diff(q);print('clip5 steps',[round(i/24,2) for i in range(1,len(d)-1) if d[i]>25 and d[i]>=d[i-1] and d[i]>=d[i+1]])
def crop(f,z,x,y):
    w,h=1080/z,1920/z;a=np.clip(x*1080-w/2,0,1080-w);b=np.clip(y*1920-h/2,0,1920-h);g=cv2.warpAffine(f,np.float32([[z,0,-a*z],[0,z,-b*z]]),(1080,1920),flags=4);return cv2.addWeighted(g,1.3,cv2.GaussianBlur(g,(0,0),1.6),-.3,0)
F1=slow(rd('raw/sounding_clip01_r2_take1.mp4'),150);F1b=slow(rd('raw/sounding_clip01_r2_take2.mp4'),150);B=slow(rd('raw/sounding_clip03_take1.mp4'),300);E5=slow(rd('raw/sounding_clip05_take1.mp4'),240)
o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p base2.mp4'.split(),stdin=subprocess.PIPE)
n=0
def put(f):
    global n;o.stdin.write(f.tobytes());n+=1
S=lambda a,b:range(round((b-a)*30))
W=im('sounding_s2_wide_take1');M1=im('sounding_cave_master_take1');M2=im('sounding_cave_master_take2');T=im('sounding_s4_topdown_take1')
T=cv2.convertScaleAbs(T,alpha=1.35)
for i in S(0,2.7):put(up(F1[i]))
for i in S(2.7,5):put(crop(up(F1[81+i]),1.75,.47,.33))
for i in S(5,8.8):put(W)
for i in S(8.8,12):put(crop(up(F1b[30+i]),1.25,.5,.4))
for i in S(12,15):put(W)
for i in S(15,18.6):put(up(B[i]))
for i in S(18.6,22):put(M2)
for i in S(22,25):put(up(B[216+i-6]))
for i in S(25,28.2):put(crop(up(B[129+i]),1.6,.5,.72))
for i in S(28.2,32):put(M1)
for i in S(32,37):put(T)
for i in S(37,41):put(up(E5[i]))
for i in S(41,45):put(crop(up(E5[120+i]),1.35,.5,.5))
o.stdin.close();print(o.wait(),n/30)

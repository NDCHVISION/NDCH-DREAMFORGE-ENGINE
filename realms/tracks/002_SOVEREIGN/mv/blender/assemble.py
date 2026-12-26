"""assemble.py [out.mp4] : clips -> film with tailored transitions + audio master"""
import math,subprocess,sys,numpy as np,cv2,film as F,os
W,H=1080,1920; AU='/home/claude/ndch-dreamforge-engine/renders/realms/REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural.wav'
SWEEP={'pull_1','clearing','stars','crane','beam_sea'}   # cut INTO these on a beam sweep (chorus turns)
DIP={'match':7,'stair_up':5,'gears_1':5,'flame':8,'face':6,'gears_3':5,'desk_last':8,'last_wide':9}   # half-length, frames
out=sys.argv[1] if len(sys.argv)>1 else 'out/film.mp4'; names=[s['name'] for s in F.S]
n0={s['name']:int(round(s['t']*24)) for s in F.S}; n1={s['name']:int(round(s['end']*24)) for s in F.S}; N=n1[names[-1]]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i',AU,'-t',str(N/24),'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-maxrate','40M','-bufsize','80M','-profile:v','high','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H//8,0:W//8].astype(np.float32); G={}
def band(u):   # soft warm beam, slightly raked, crossing left to right
    k=round(u*100)
    if k not in G:
        c=(u*1.5-.25)*W/8; d=(xx-c+(yy-H/16)*.28)/(W/8); g=(np.exp(-(d/.34)**2)*.42+np.exp(-(d/.15)**2)*.30)*math.sin(math.pi*min(1,max(0,u*.92+.04)))**.6; G[k]=cv2.resize(np.dstack([g*255,g*238,g*200]),(W,H),interpolation=cv2.INTER_LINEAR).clip(0,255).astype(np.uint8)
    return G[k]
tot=0
for i,nm in enumerate(names):
    L=n1[nm]-n0[nm]; nx=names[i+1] if i+1<len(names) else None
    r=subprocess.Popen(['ffmpeg','-v','error','-i',f'clips/{nm}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=W*H*3)
    f=None; got=0
    for k in range(L):
        b=r.stdout.read(W*H*3)
        if len(b)==W*H*3: f=np.frombuffer(b,np.uint8).reshape(H,W,3); got+=1
        o=f; a=1.
        if nm in DIP and k<DIP[nm]: a=min(a,(k+.5)/DIP[nm])
        if nx in DIP and L-1-k<DIP[nx]: a=min(a,(L-1-k+.5)/DIP[nx])
        if i==0: a=min(a,(k+1)/20)
        if nx is None: a=min(a,max(0.,(L-8-k)/84))
        if a<1: o=cv2.convertScaleAbs(o,alpha=a**1.35)
        s=None                                      # sweep: 6 frames before the cut to 6 after
        if nm in SWEEP and k<6: s=.5+(k+.5)/12
        if nx in SWEEP and L-k<=6: s=.5-(L-k-.5)/12
        if s is not None: o=255-cv2.multiply(255-o,255-band(s),scale=1/255.)
        p.stdin.write(np.ascontiguousarray(o).tobytes()); tot+=1
    if r.stdout.read(W*H*3): print('EXTRA',nm)
    r.stdout.close(); r.wait()
    if got!=L: print('SHORT',nm,got,L)
p.stdin.close(); p.wait(); print('frames',tot,'expected',N)

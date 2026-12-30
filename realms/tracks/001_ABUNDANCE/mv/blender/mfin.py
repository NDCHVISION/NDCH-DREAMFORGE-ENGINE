"""mfin.py: finished frames and clip for a movement test. python3 mfin.py st/mv2 stair,rope OUT.mp4"""
import comp2 as C,json,cv2,os,sys,subprocess,numpy as np
o,bs,out=sys.argv[1:4]; N=dict(stair=120,rope=156,walk=132); L=[]
for b in bs.split(','):
    os.makedirs(f'{o}/f_{b}',exist_ok=True)
    for k in range(N[b]):
        p=f'{o}/f_{b}/{k:04d}.png'
        if not os.path.exists(p): x,z=C.exr(f'{o}/{b}/{k:04d}.exr'); m=json.load(open(f'{o}/{b}/{k:04d}.json')); m['ex']+=dict(walk=.75,rope=.15).get(b,0.); cv2.imwrite(p,C.finish(x,z,m,1080,1920,grain=.7))
        L.append(p)
q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out],stdin=subprocess.PIPE)
S=[]; pr=None
for p in L:
    i=cv2.imread(p); q.stdin.write(i.tobytes()); g=cv2.resize(cv2.cvtColor(i,6),(270,480),interpolation=3).astype(float)
    if pr is not None: S.append(np.abs(g-pr).mean())
    pr=g
q.stdin.close(); q.wait(); S=np.array(S); print(len(L),'frames; frozen',int((S<.05).sum()),'steps median',S.mean().round(2),'spikes',[(i+1,round(float(S[i]),1)) for i in range(1,len(S)-1) if S[i]>2.2*max(S[i-1],S[i+1])],os.path.getsize(out)//10**6,'MB')

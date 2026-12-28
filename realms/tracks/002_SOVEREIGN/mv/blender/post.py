"""post.py shot -> clips/shot.mp4 : in-betweens (RIFE), finish at 1080x1920, encode"""
import sys,os,glob,json,time,subprocess,numpy as np,cv2
import comp as C, film as F
import openvino as ov
_c=ov.Core(); _m=_c.read_model(F.R+'/a/rife49.onnx'); NET=None
enc=lambda x:np.log1p(np.maximum(x,0)*24)/np.log1p(24*16.); dec=lambda y:np.expm1(np.maximum(y,0)*np.log1p(24*16.))/24
def net(a,b,t=.5):
    H,W=a.shape[:2]; ph=(32-H%32)%32; pw=(32-W%32)%32; f=lambda i:np.pad(i,((0,ph),(0,pw),(0,0)),'edge').transpose(2,0,1)[None].astype(np.float32)
    global NET
    if NET is None: _m.reshape({'img0':[1,3,H+ph,W+pw],'img1':[1,3,H+ph,W+pw],'timestep':[1]}); NET=_c.compile_model(_m,'CPU',{'PERFORMANCE_HINT':'LATENCY','INFERENCE_PRECISION_HINT':'f32'})
    o=NET([f(a),f(b),np.array([t],np.float32)])[0][0].transpose(1,2,0); return o[:H,:W]
def mid(A,B,m,ext):
    y=np.clip(net(enc(A[0]),enc(B[0])),0,1.05); return dec(y),A[1],(np.minimum(A[2],B[2]) if A[2] is not None else None)
def lerpM(a,b): 
    A=np.array(a['M']);B=np.array(b['M']); M=(A+B)/2; q,_=np.linalg.qr(M[:3,:3]); q=q*np.sign((q*M[:3,:3]).sum(0)); M[:3,:3]=q; return dict(n=a['n']+(b['n']-a['n'])//2,M=M.tolist(),lens=(a['lens']+b['lens'])/2,ex=(a['ex']+b['ex'])/2)
def load(p):
    c,z=C.exr(p); return c[...,:3],np.clip(c[...,3],0,1),z
BAD={'stair_follow':(47,100,102)}      # single frames where the coat swung across the lantern: rebuilt from their neighbours
def run(nm,n0=None,n1=None,out=None,still=None):
    sp=F.BY[nm]; d=f'{F.R}/fr/{nm}'; ext=sp['set'] in('ext','extk','ship'); step=sp.get('step',2); a0=int(round(sp['t']*24)); a1=int(round(sp['end']*24)); n0=n0 or a0; n1=n1 or a1; os.makedirs(F.R+'/clips',exist_ok=True); out=out or f'{F.R}/clips/{nm}.mp4'
    w=None if still else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-preset','medium','-crf','13','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    ca={}
    def g(n):
        if n not in ca: ca[n]=(load(f'{d}/{n:05d}.exr'),json.load(open(f'{d}/{n:05d}.json')))
        return ca[n]
    for n in range(n0,n1):
        k=(n-a0)%step
        if n-a0 in BAD.get(nm,()): (A,ma),(B,mb)=g(n-1),g(n+1); rgb,al,z=mid(A,B,None,ext); m=g(n)[1]; k=1
        elif k==0: (rgb,al,z),m=g(n)
        else: A,ma=g(n-k); B,mb=g(n-k+step); rgb,al,z=mid(A,B,None,ext); m=lerpM(ma,mb)
        for q in [q for q in ca if q<n-step-1]: ca.pop(q)
        o=C.finish(rgb,al,z,m,sp,sharp=0. if k==0 else .34)
        if still: cv2.imwrite(f'{still}_{n:05d}.png',o)
        else: w.stdin.write(o.tobytes())
    if w: w.stdin.close(); w.wait()
if __name__=='__main__':
    for nm in sys.argv[1].split(','): t=time.time(); run(nm); print('CLIP',nm,round(time.time()-t,1),flush=True)

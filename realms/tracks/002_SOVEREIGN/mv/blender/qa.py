import subprocess,numpy as np,cv2,film as F,sys
f=sys.argv[1]; w,h=216,384; r=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
A=[]
while True:
    b=r.stdout.read(w*h*3)
    if len(b)<w*h*3: break
    A.append(np.frombuffer(b,np.uint8).reshape(h,w,3))
A=np.stack(A); np.save('/tmp/A.npy',A); D=np.array([np.abs(A[i].astype(np.int16)-A[i-1]).mean() for i in range(1,len(A))]); L=A.reshape(len(A),-1).mean(1); cuts={int(round(s['t']*24)):s['name'] for s in F.S}
for s in F.S:
    a,b=int(round(s['t']*24)),int(round(s['end']*24)); d=D[a+12:b-13]; m=np.median(d); sp=[(a+12+i+1-a,round(float(x),1)) for i,x in enumerate(d) if x>3*m+.6]
    # alternation: even/odd frame difference pattern (interpolated vs rendered)
    ev,od=np.median(d[::2]),np.median(d[1::2]); fl=np.abs(np.diff(L[a+12:b-12],2)).max()
    print(f"{s['name']:14s} L {L[a:b].mean():5.1f} min {L[a+12:b-12].min():5.1f} d {m:5.2f} e/o {ev/max(od,1e-6):4.2f} still {(d<.05).sum():3d} flick {fl:4.1f} {'SPIKE '+str(sp[:5]) if sp else ''}")
print('black',[i for i in range(len(L)) if L[i]<2.5][:40],'n',len(A))
ix=np.arange(24,len(A),72)[:108]; T=[cv2.putText(A[i].copy(),f'{i/24:.0f}s',(4,14),0,.45,(0,255,255),1) for i in ix]; T+= [np.zeros_like(T[0])]*((18-len(T)%18)%18)
R=[np.hstack(T[k:k+18]) for k in range(0,len(T),18)]; cv2.imwrite('out/q1.jpg',np.vstack(R[:3]),[1,88]); cv2.imwrite('out/q2.jpg',np.vstack(R[3:]),[1,88])

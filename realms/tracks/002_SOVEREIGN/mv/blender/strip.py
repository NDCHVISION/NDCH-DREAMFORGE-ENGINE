import sys,glob,json,cv2,numpy as np,comp as C,film as F
R=[]
for a in sys.argv[2:]:
    nm,k0,n,st=a.split(':'); fs=sorted(glob.glob(f'fr/{nm}/0*.exr')); I=[]; prev=None; D=[]
    fr=[]
    for p in fs: c,z=C.exr(p); m=json.load(open(p[:-4]+'.json')); fr.append(C.finish(c[...,:3],c[...,3],z,m,F.BY[nm],c.shape[1],c.shape[0],grain=0))
    D=[float(np.abs(fr[i].astype(float)-fr[i-1]).mean()) for i in range(1,len(fr))]; md=np.median(D); print(nm,len(fr),'med diff',round(md,2),'spikes',[(i+1,round(d,1)) for i,d in enumerate(D) if d>2.2*md+.3]); L=[float(f.mean()) for f in fr]; print('  luma',[round(x,1) for x in L[::max(1,len(L)//10)]])
    R.append(np.hstack([cv2.resize(fr[min(len(fr)-1,int(k0)+i*int(st))],(int(1900/int(n)),int(1900/int(n)*16/9))) for i in range(int(n))]))
w=min(r.shape[1] for r in R); cv2.imwrite('out/'+sys.argv[1],np.vstack([r[:,:w] for r in R]),[1,92])

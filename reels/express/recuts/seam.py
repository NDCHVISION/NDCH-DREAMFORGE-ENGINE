import sys,numpy as np;from snd import *
# is the song itself continuous over the loop point? correlate (last 1 s + first 1 s) with the source track
for f,m,src in (('026_II_INVENTORY','NDCH_032_INVENTORY',30.28),('027_II_BEARING','NDCH_033_BEARING',4.27),('028_II_RUN','NDCH_034_RUN',None),('029_II_PRESENCE','NDCH_035_PRESENCE',None)):
    x=ld(f'loop/{f}_ndch_reel.mp4').mean(1);M=ld(f'/home/claude/hub-frames/reels/express/music/{m}/chosen.mp3').mean(1)
    import subprocess
    d=len(x);n=int(1.2*SR);a=lp(x[d-n:],400);h=lp(x[:n],400);m4=lp(M,400)
    def best(s):
        D=16;s=s[::D];q=m4[::D];c=np.correlate(q,s,'valid');e=np.sqrt(np.convolve(q*q,np.ones(len(s)),'valid')*(s*s).sum())+1e-9;r=c/e;k=int(np.argmax(r));return k*D/SR,float(r[k])
    ta,ra=best(a);th,rh=best(h);r=lambda s:20*np.log10(np.sqrt((s**2).mean()));w=int(.1*SR)
    print(f,'tail song time',round(ta,3),round(ra,2),'head',round(th,3),round(rh,2),'gap s',round(th-ta-1.2,3),'rms tail',[round(r(x[d-w*k:d-w*(k-1)]),1) for k in(4,3,2,1)],'head',[round(r(x[w*k:w*(k+1)]),1) for k in range(4)])

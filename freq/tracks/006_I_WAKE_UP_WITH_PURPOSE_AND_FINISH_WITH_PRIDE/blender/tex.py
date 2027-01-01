# tileable textures + skies, numpy only
import numpy as np, cv2
rng=np.random.default_rng(6)
def noise(h,w,beta,ax=1.0,seed=0):
    r=np.random.default_rng(seed); fy=np.fft.fftfreq(h)[:,None]*h; fx=np.fft.rfftfreq(w)[None]*w*ax
    k=np.sqrt(fy**2+fx**2); k[0,0]=1; a=k**(-beta/2); a[0,0]=0
    n=np.fft.irfft2(a*np.exp(2j*np.pi*r.random(a.shape)),s=(h,w)); return (n-n.mean())/n.std()
def save(n,a): cv2.imwrite(f'tex/{n}.png',(np.clip(a,0,1)[...,::-1]*255).astype(np.uint8))
# marble slabs: 16 m wide x 8 rows
H,W=1024,2048
cloud,fine,vein,grime=noise(H,W,2.2,1,1),noise(H,W,1.0,1,2),noise(H,W,2.4,3,3),noise(H,W,1.9,.35,4)
t=np.ones((H,W)); joint=np.zeros((H,W)); warm=np.zeros((H,W)); rh=H//8
for r in range(8):
    x=0; cuts=[]
    while x<W-90:
        L=int(rng.uniform(1.0,2.3)/16*W); L=W-x if W-x-L<90 else L
        t[r*rh:(r+1)*rh,x:x+L]*=1+rng.normal(0,.026); warm[r*rh:(r+1)*rh,x:x+L]=rng.normal(0,1); cuts.append(x); x+=L
    for c in cuts: joint[r*rh:(r+1)*rh,[c%W,(c+1)%W]]=1
v=np.exp(-(vein/.10)**2)*.05
l=t*(.86+.022*cloud+.018*fine-v)-.045*np.clip(grime-.7,0,2)
l*=1-.42*joint
c=np.stack([l*(1+.012*warm),l*(.945+.004*warm),l*(.855-.016*warm)],-1); save('marble',c)
# track
n=noise(1024,1024,.2,1,7); b=noise(1024,1024,2.4,1,8); g=.038+.010*n+.006*b; save('track',np.clip(np.stack([g*1.0,g*.98,g*1.02],-1),.004,1)**(1/2.2))
n=noise(1024,1024,.6,1,9); b=noise(1024,1024,2.2,1,10); g=1+.05*n+.02*b; save('sand',np.stack([.70*g,.57*g,.41*g],-1))
# paving 8x8 slabs
g=np.ones((1024,1024)); 
for i in range(8):
    for j in range(8): g[i*128:(i+1)*128,j*128:(j+1)*128]*=1+rng.normal(0,.06)
g[::128]*=.55; g[:,::128]*=.55; g[1::128]*=.7; g[:,1::128]*=.7
g*=.70+.03*noise(1024,1024,2,1,11)+.02*noise(1024,1024,.8,1,12); save('pave',np.stack([g,g*.95,g*.87],-1))
# skies: equirect, Blender mapping (centre = +X.. handled by shader using direction uv)
SW,SH=3072,1536
az=(np.arange(SW)+.5)/SW*2*np.pi-np.pi; el=np.pi/2-(np.arange(SH)+.5)/SH*np.pi
AZ,EL=np.meshgrid(az,el); D=np.stack([np.cos(EL)*np.cos(AZ),np.cos(EL)*np.sin(AZ),np.sin(EL)],-1)
S={'dawn':((-.62,.70,.30),[(-.1,(.78,.44,.30)),(0,(1.15,.60,.30)),(.12,(1.0,.58,.40)),(.32,(.62,.50,.60)),(.55,(.20,.30,.55)),(1.5,(.07,.14,.36))],(1.0,.62,.30),(.30,.27,.42),1.0),
 'noon':((-.25,-.45,.86),[(-.1,(.62,.72,.82)),(0,(.72,.82,.90)),(.15,(.45,.65,.86)),(.5,(.16,.38,.72)),(1.5,(.07,.22,.55))],(1,.98,.92),(.62,.70,.80),1.0),
 'gold':((.93,-.30,.16),[(-.1,(.80,.42,.20)),(0,(1.0,.58,.26)),(.12,(.95,.60,.38)),(.3,(.56,.48,.55)),(.6,(.22,.30,.50)),(1.5,(.08,.14,.34))],(1,.60,.24),(.36,.28,.36),1.0),
 'night':((.9,-.3,-.2),[(-.1,(.10,.085,.11)),(0,(.16,.11,.13)),(.10,(.075,.075,.14)),(.35,(.022,.034,.09)),(1.5,(.008,.013,.045))],(.20,.14,.14),(.045,.05,.09),0.0)}
# cloud field projected on a plane so streaks converge to the horizon
P=noise(2048,2048,2.6,1,21); Q=noise(2048,2048,1.7,1,22)
z=np.maximum(np.sin(EL),.03); px=(D[...,0]/z*95).astype(int)%2048; py=(D[...,1]/z*230).astype(int)%2048
f=P[py,px]+.35*Q[(py*2)%2048,(px*2)%2048]; f=cv2.GaussianBlur(f.astype(np.float32),(0,0),1.5)
for n,(s,st,lit,sh,disc) in S.items():
    s=np.array(s)/np.linalg.norm(s); c=np.stack([np.interp(EL,[a for a,_ in st],[q[i] for _,q in st]) for i in range(3)],-1)
    d=np.clip(D@s,-1,1); gl=np.clip(d,0,1); low=np.exp(-np.abs(EL)*3.2)[...,None]
    c+= (.55*gl[...,None]**5*low+.9*gl[...,None]**60+1.2*gl[...,None]**700)*np.array(lit)*(.35 if n=='night' else 1)
    m=np.clip((f-.25)*.9,0,1)*np.clip((EL-.035)*9,0,1)*np.clip((1.35-EL)*2,0,1)
    e=np.clip((f-1.0)*.8,0,1); L=np.array(lit)*(1.05+.9*gl[...,None]**4)*(1-e[...,None])+np.array(sh)*e[...,None]
    if n=='night': L=np.array((.055,.05,.075))*np.ones_like(c)
    c=c*(1-.72*m[...,None])+L*.72*m[...,None]
    if n=='night':
        r=np.random.default_rng(5); k=1500; yy=(r.random(k)**1.3*SH*.42).astype(int); xx=r.integers(0,SW,k); c[yy,xx]+= (r.random(k)**4*.9)[:,None]*(1-m[yy,xx])[:,None]
    cv2.imwrite(f'tex/sky_{n}.hdr',c[:,::-1,::-1].astype(np.float32))
    print(n,c.min(),c.max())
# wood boards 4 m x 4 m
g=np.ones((1024,1024,3))*np.array([.27,.175,.115]); gr=noise(1024,1024,1.5,14,31)
for i in range(26):
    a,b=int(i*1024/26),int((i+1)*1024/26); g[a:b]*=1+rng.normal(0,.13); g[a:b]*=(1+.16*np.roll(gr,rng.integers(0,1024),1)[a:b])[...,None]; g[a:a+2]*=.25
    j=rng.integers(0,1024); g[a:b,j:j+2]*=.3
save('wood',g**(.8))

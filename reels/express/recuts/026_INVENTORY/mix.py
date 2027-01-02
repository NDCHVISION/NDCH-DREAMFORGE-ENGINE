import sys;sys.path.insert(0,'..')
from snd import *
from tl import *
N=int(END*SR);T=np.arange(N)/SR;rng=np.random.default_rng(5)
vo=voice(ld('voice.wav',VAF),L,N);tk=talk(vo)
M=ld('/home/claude/hub-frames/reels/express/music/NDCH_032_INVENTORY/chosen.mp3');mu=np.zeros((N,2))
def lay(a,z,src,g,fi=.006,fo=.03,low=None):
    i,j=int(a*SR),min(N,int(z*SR));s=int(src*SR);x=M[s:s+j-i].copy()
    if low:x=lp(x,low)
    n=len(x);t=np.arange(n)/SR;mu[i:i+n]+=x*(g*np.clip(t/fi,0,1)*np.clip((n/SR-t)/fo,0,1))[:,None]
lay(0,K(4),30.28,.80,fi=.002,fo=.02)
lay(K(13.5),K(36),.19,.95,fi=.3,fo=.1,low=900)
lay(K(36),K(39.6),42.0,.80,fi=.25,fo=.02,low=1500)
lay(18.42,END,42.0,.95,fi=.006,fo=.05,low=900)             # the song comes back on the third thing counted
lead_in(mu,M,30.28,END,BACK,.80,xf=1.0)
mu*=(1-.5*tk)[:,None];st=lambda x:np.stack([x,x],1)
def noise(d,f0,f1):x=bp(rng.normal(0,1,(int(d*SR),2)),f0,f1);return x/x.std()
fx=np.zeros((N,2))
i=int(K(4)*SR);x=noise(K(4),2500,9000);fx[:i]+=(x[:i]*.006)                                       # bright air
i0,j0=int(K(36)*SR),int(K(39.6)*SR);x=noise((j0-i0)/SR+.01,2500,9000)[:j0-i0];fx[i0:j0]+=x*np.linspace(.001,.013,j0-i0)[:,None]
def shut(g):                                       # a breaker thrown in a stone hall
    n=int(.5*SR);t=np.arange(n)/SR;y=np.sin(2*np.pi*(74*t-50*t*t))*np.exp(-t/.07)+.5*np.sin(2*np.pi*412*t)*np.exp(-t/.02);x=noise(.5,600,4200)*np.exp(-t/.006)[:,None];return (st(y)+x*.5)*g
add(fx,shut(.34),K(4)-.005,1);add(fx,shut(.30),K(39.6)-.005,1)
def latch():
    o=np.zeros((int(.3*SR),2))
    for a,f,g in((0,1750,.8),(.055,980,1)):n=int(.2*SR);t=np.arange(n)/SR;add(o,st(np.sin(2*np.pi*f*t)*np.exp(-t/.012)+.5*np.sin(2*np.pi*f*2.3*t)*np.exp(-t/.007))+noise(.2,900,5000)*.5*np.exp(-t/.003)[:,None],a,g)
    return o
def hinge(d):
    n=int(d*SR);t=np.arange(n)/SR;f=np.cumsum(210+90*np.sin(np.pi*t/d)+14*np.sin(2*np.pi*5.3*t))/SR;r=np.cumsum(23+20*np.sin(np.pi*t/d))/SR;s=(1-np.mod(r,1))**5;y=sum(a*np.sin(2*np.pi*f*k) for k,a in((1,.5),(2.02,1),(3.05,.6),(5.1,.35)))*s;return st(y*np.sin(np.pi*t/d)**.7)
def ceramic(f):n=int(.35*SR);t=np.arange(n)/SR;return st(sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/d) for r,a,d in((1,1,.05),(2.32,.6,.03),(3.9,.35,.018)))*np.clip(t/.0006,0,1))
def steam(d):n=int(d*SR);t=np.linspace(0,1,n);return noise(d,3200,9500)*(np.sin(np.pi*t)**.6*(.7+.3*np.sin(2*np.pi*2.1*t*d)))[:,None]
def wool(d):
    n=int(d*SR);g=np.interp(np.arange(n),np.linspace(0,n,26),rng.uniform(0,1,26))**2;return noise(d,350,2400)*(g*np.sin(np.pi*np.linspace(0,1,n)))[:,None]
def creak():n=int(.5*SR);t=np.arange(n)/SR;r=np.cumsum(38-30*t)/SR;s=(1-np.mod(r,1))**9;return st(s*(np.sin(2*np.pi*430*t)+.6*np.sin(2*np.pi*910*t))*np.sin(np.pi*t/.5))
def foot(g,l=.5):
    n=int(.25*SR);t=np.arange(n)/SR;y=st(np.sin(2*np.pi*(118*t-95*t*t))*np.exp(-t/.034))+noise(.25,700,2800)*.22*np.exp(-t/.012)[:,None];return y*np.array([1-l,l])*2*g
add(fx,wool(1.1),K(13.5)+.1,.034);add(fx,creak(),K(13.5)+.35,.05)
for i in range(3):add(fx,foot(.060-.016*i,.45-.1*i),6.95+.58*i,1)          # whoever it was, walking away
add(fx,ceramic(1180),K(19.7)+.06,.10);add(fx,steam(2.2),K(19.7)+.15,.011)
for i in range(3):add(fx,foot(.050-.014*i,.55+.1*i),9.45+.58*i,1)
add(fx,hinge(.8),K(26)-.35,.05);add(fx,latch()*.0+0,0,0) if False else None;add(fx,foot(.16),K(26)+.30,1);add(fx,creak(),K(26)+.34,.09)
add(fx,creak(),17.0,.13);add(fx,wool(.5),17.0,.05);add(fx,ceramic(1180),17.42,.16);add(fx,latch(),17.84,.18)
add(fx,hinge(1.1),K(36)+.05,.060)
ir=rng.normal(0,1,(int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR/.50)[:,None];ir=lp(ir,3600);ir/=np.sqrt((ir**2).sum(0));fx+=np.stack([fftconvolve(fx[:,c],ir[:,c])[:N] for c in(0,1)],1)*.75
r=noise(END+.01,55,240)[:N];fx+=r*.0018
mu*=np.interp(T,[5.6,5.8,13.35,13.5,15.02,15.06],[1,.76,.76,.10,.10,1])[:,None]
fx*=np.interp(T,[K(4)+.5,K(4)+.9,K(39.6)-.3,K(39.6)-.1,K(39.6)+.5,16.95,18.3,18.5],[1,2.1,2.1,1,1,1.35,1.35,1])[:,None]    # the chair, the cup and the door have to be heard on a phone
mix=vo+mu+fx;q=lambda x,a,c:round(20*np.log10(x[int(a*SR):int(c*SR)].std()+1e-9),1)
for a,c in((0,1.6),(1.9,2.9),(3,5.2),(5.7,7.8),(8,9.8),(10,12.3),(12.6,14.4),(14.6,16.4),(16.9,18),(18.4,20.4)):print(a,c,'vo',q(vo,a,c),'mu',q(mu,a,c),'fx',q(fx,a,c))
A=lambda l,a,c:(L[l][0]+a-L[l][1],L[l][0]+c-L[l][1])
R=[("Everyone wants",*A(0,0.0,.72)),("the *light* back.",*A(0,.72,1.48)),("Fair.",*A(1,2.06,2.5)),("But the dark",*A(2,3.37,3.9)),("shows you what",*A(2,3.9,4.68)),("was *given.*",*A(2,4.68,5.25)),("The chair.",*A(3,6.33,6.9)),(r"*Someone*\Nheld you up.",*A(4,7.75,8.8)),("The cup.",*A(5,9.42,9.9)),(r"*Someone*\Nkept it warm.",*A(6,10.53,11.6)),("The door.",*A(7,12.34,12.85)),(r"*Someone*\Nleft it open.",*A(8,13.59,14.6)),("None of it was owed.",*A(9,15.44,16.42)),("All of it was *given.*",*A(10,17.0,18.0)),("*Count them now.*",17.0,18.25)]
ts=lambda t:f"0:00:{t:05.2f}"
ass(R,'c.ass',title('INVENTORY',18.72,20.72)+''.join(f"Dialogue: 1,{ts(x)},{ts(y)},Reel,,0,0,0,,{{\\an5\\pos(363,975)\\fs74\\fsp10\\blur.5\\bord1.5\\1c&H6AC4E9&}}{n}\n" for x,y,n in((17.0,17.42,'01'),(17.42,17.84,'02'),(17.84,18.42,'03'))))
if len(sys.argv)>1:master(mix,vo,'plate.mp4','c.ass',sys.argv[1],END)

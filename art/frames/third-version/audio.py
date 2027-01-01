import numpy as np,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000;T=13.0834;N=int(T*SR);t=np.arange(N)/SR
def rd(f,ch=2):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(float)
vo=rd('src/NDCH_030_FRAMES_voiceover.mp3',1)[:,0];V=np.zeros(N)
for a,b,at in[(.06,1.63,.17),(2.43,3.30,1.80),(3.88,4.56,2.98),(5.36,6.50,3.95),(7.47,8.95,5.30),(9.47,11.47,7.20)]:
    s=vo[int(a*SR):int(b*SR)].copy();f=int(.012*SR);g=int(.04*SR);s[:f]*=np.linspace(0,1,f);s[-g:]*=np.linspace(1,0,g);i=int(at*SR);V[i:i+len(s)]+=s
n8=rd('vo11/b_take_them_off_hands.wav',1)[:,0];n8*=np.sqrt((V[np.abs(V)>1e-3]**2).mean()/(n8[np.abs(n8)>1e-3]**2).mean())
for a,b,at in((.02,1.20,9.50),(1.30,3.03,10.76)):
    s=n8[int(a*SR):int(b*SR)].copy();f=int(.02*SR);s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f);i=int(at*SR);V[i:i+len(s)]+=s
V=sosfilt(butter(2,75,'high',fs=SR,output='sos'),V)
m=rd('src/NDCH_030_FRAMES__unresolved-note.mp3');M=np.zeros((N,2));e=int(9.33*SR);M[:e]=m[int(.5*SR):int(.5*SR)+e]*(np.clip((9.22-t[:e])/.03,0,1)*(1+.35*np.clip((t[:e]-7.1)/2,0,1)))[:,None]

env=sosfiltfilt(butter(1,5,'low',fs=SR,output='sos'),np.abs(V));env=np.clip(env/(env.max()*.35),0,1);M*=(1-.4*env)[:,None]
rng=np.random.default_rng(2);X=np.zeros((N,2));nz=rng.normal(0,1,N)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
hi=bp(nz,1800,6500);mid=bp(nz,350,1100)
def shutter(at,g=1,pan=0,low=True):
    u=np.clip(t-at,0,None);on=t>=at
    c=(hi*np.exp(-u*190)*1.1+hi*np.where(u>.055,np.exp(-(u-.055)*150),0)*.8+mid*np.exp(-u*70)*.8)*on
    if low:c=c+on*np.sin(2*np.pi*(52*u+7*(1-np.exp(-u*30))/30*7))*np.exp(-u*9)*2.1
    X[:,0]+=c*g*(1-max(0,pan));X[:,1]+=c*g*(1+min(0,pan))
def ring(at,f,g,d=2.2,pan=0):
    u=np.clip(t-at,0,None);w=(t>=at)*np.clip(u/.003,0,1)*(np.sin(2*np.pi*f*u)+.5*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*4)+.25*np.sin(2*np.pi*f*5.4*u)*np.exp(-u*9))*np.exp(-u*d);X[:,0]+=w*g*(1-max(0,pan));X[:,1]+=w*g*(1+min(0,pan))
def boom(at,g=1.):
    u=np.clip(t-at,0,None);X[:]+=((t>=at)*(np.sin(2*np.pi*(44*u+9*(1-np.exp(-u*24))/24*9))*np.exp(-u*5.5)*2.3+mid*np.exp(-u*55)*.9)*g)[:,None]
ring(.62,1760,.35,5);ring(1.12,1320,.4,4);boom(1.80,1.1);ring(1.81,660,.5,2,-.5);ring(1.86,990,.4,2,.5)
k=2.24
while k<2.9:ring(k,rng.choice([880,990,1320,1760,1980]),.13,7,rng.uniform(-.8,.8));k+=.045*rng.uniform(.6,1.4)
X+=(((t>2.98)*np.exp(-np.clip(t-3.02,0,None)*60)*np.clip((t-3.0)/.002,0,1))*(hi*1.6+mid*1.4))[:,None]*1.0
boom(3.02,1.5);shutter(3.95,.5);boom(4.62,1.0)
k=4.64
while k<5.2:shutter(k,.22,rng.uniform(-.8,.8),False);k+=.05*rng.uniform(.6,1.4)
u=np.clip(t-5.6,0,None);X+=((bp(nz,120,420)*np.clip(u/1.2,0,1)*np.clip((7.1-t)/.05,0,1))*(t>5.6)*.35)[:,None]   # focus pulls away from him
k=7.2
while k<9.15:ring(k,rng.choice([880,990,1320,1760,1980])*(1-.25*(k-7.2)/2),.07+.05*(k-7.2),6,rng.uniform(-.9,.9));k+=max(.03,.2-.1*(k-7.2))*rng.uniform(.7,1.3)
X+=((bp(nz,60,260)*.75+np.sin(2*np.pi*(38*t+3*np.clip(t-7.2,0,None)**2))*.8)*np.clip((t-7.2)/2.1,0,1)**2*(t<9.24))[:,None]
for w0,w1,g_ in((1.05,1.78,.9),(7.2,8.35,1.0)):
    q=np.clip((t-w0)/(w1-w0),0,1);X+=((t>w0)*(t<w1+.12)*(bp(nz,140,900)*q**2*np.clip((w1+.12-t)/.12,0,1)*1.1+np.sin(2*np.pi*(36*t+9*(t-w0)**2))*q**2*np.clip((w1+.12-t)/.12,0,1)*1.3))[:,None]*g_
def clink(at,g):
    for dt,f1,gg in((0,2350,1.),(.052,3120,.6),(.085,2710,.35)):
        q=np.clip(t-at-dt,0,None);X[:]+=((t>=at+dt)*gg*g*((np.sin(2*np.pi*f1*q)+.6*np.sin(2*np.pi*f1*1.47*q))*np.exp(-q*60)+hi*np.exp(-q*300)*1.6+mid*np.exp(-q*130)*1.2))[:,None]
clink(3.02,1.0)
q=np.clip(t-9.90,0,None);X+=((t>9.90)*(t<10.5)*bp(nz,900,5200)*np.sin(np.clip(q/.6,0,1)*np.pi)*.10)[:,None]       # acetate leaving skin and cloth
_S=12.4167
u=np.clip((t-11.0)/(_S-11.0),0,1);X+=((t>11.0)*(t<_S-.03)*(np.sin(2*np.pi*(41*t+5*np.clip(t-11,0,None)**2))*.75+bp(nz,90,420)*.35)*u**2)[:,None]   # the arm goes up
clink(_S,1.7);boom(_S,2.0);ring(_S,1174,.5,2.2)                          # steel on steel, and the stone answers on frame one
s2=rd('src/shot2.mp4');h=s2[int(2.29*SR):int(3.35*SR)].copy();h/=np.abs(h).max();i=int((_S-.015)*SR);n=min(len(h),N-i);X[i:i+n]+=h[:n]*4.6;h0=h[:int(.95*SR)]*np.linspace(1,0,int(.95*SR))[:,None];X[:len(h0)]+=h0*4.2
q=np.clip(t,0,None);X+=((np.sin(2*np.pi*(46*q+.35*(1-np.exp(-q*24))))*np.exp(-q*7)*2.0+mid*np.exp(-q*30)*.9))[:,None];ring(.0,1174,.32,2.6)
z=int(.02*SR);X[-z:]*=np.linspace(1,0,z)[:,None]
lv=lambda q:np.sqrt((q[np.abs(q)>1e-3]**2).mean());db=lambda v:10**(v/20)
V*=db(-19)/lv(V);M*=db(-25)/np.sqrt((M**2).mean());mix=V[:,None]*np.ones((1,2))+M+X*.150
sf.write('mix11.wav',mix/np.abs(mix).max()*.7,SR,subtype='FLOAT')

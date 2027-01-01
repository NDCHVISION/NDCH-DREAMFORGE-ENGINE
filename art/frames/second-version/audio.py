import numpy as np,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000;T=14.5;N=int(T*SR);t=np.arange(N)/SR
def rd(f,ch=2):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(float)
vo=rd('src/NDCH_030_FRAMES_voiceover.mp3',1)[:,0];V=np.zeros(N)
for a,b,at in[(.06,1.63,.04),(2.43,3.30,1.80),(3.88,4.56,2.90),(5.36,6.50,3.82),(7.47,8.95,5.20),(9.47,11.47,6.90),(12.47,13.33,9.25),(13.84,15.68,10.85)]:
    s=vo[int(a*SR):int(b*SR)].copy();f=int(.012*SR);g=int(.04*SR);s[:f]*=np.linspace(0,1,f);s[-g:]*=np.linspace(1,0,g);i=int(at*SR);V[i:i+len(s)]+=s
V=sosfilt(butter(2,75,'high',fs=SR,output='sos'),V)
m=rd('src/NDCH_030_FRAMES__unresolved-note.mp3');M=np.zeros((N,2));e=int(9.02*SR);M[:e]=m[int(.5*SR):int(.5*SR)+e]*np.clip((9.02-t[:e])/.03,0,1)[:,None]
r=10.6;n=N-int(r*SR);s=m[int(32*SR):int(32*SR)+n].copy();u=np.arange(n)/SR;s*=np.clip(u/.05,0,1)[:,None];x=int(.35*SR);fd=np.linspace(0,1,x)[:,None];s[-x:]=s[-x:]*(1-fd)+m[int(.5*SR)-x:int(.5*SR)]*fd;M[int(r*SR):]+=s
env=sosfiltfilt(butter(1,5,'low',fs=SR,output='sos'),np.abs(V));env=np.clip(env/(env.max()*.35),0,1);M*=(1-.4*env)[:,None]
rng=np.random.default_rng(2);X=np.zeros((N,2));nz=rng.normal(0,1,N)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
hi=bp(nz,1800,6500);mid=bp(nz,350,1100)
def shutter(at,g=1,pan=0,low=True):
    u=np.clip(t-at,0,None);on=t>=at
    c=(hi*np.exp(-u*190)*1.1+hi*np.where(u>.055,np.exp(-(u-.055)*150),0)*.8+mid*np.exp(-u*70)*.8)*on
    if low:c=c+on*np.sin(2*np.pi*(52*u+7*(1-np.exp(-u*30))/30*7))*np.exp(-u*9)*2.1
    X[:,0]+=c*g*(1-max(0,pan));X[:,1]+=c*g*(1+min(0,pan))
shutter(.0,.35);shutter(.62,.75);shutter(1.16,.85);shutter(1.80,.9);shutter(2.93,1.5);shutter(4.02,1.1)
k=5.2;g=.10
while k<8.9:                                                   # the copies become a swarm, then stop dead
    shutter(k,g,rng.uniform(-.8,.8),False);d=.26*np.exp(-(k-5.2)*.95);k+=max(d,.012)*rng.uniform(.7,1.3);g=.10+.05*(k-5.2)/3.7
X+=(bp(nz,60,240)*np.clip((t-6.9)/2.1,0,1)**2*(t<9.02)*.55)[:,None]
u=np.clip(t-13.55,0,None);X+=(bp(nz,200,900)*np.clip(u/.7,0,1)**2*np.clip((14.42-t)/.06,0,1)*(t>13.55)*.35)[:,None]
u=np.clip(t-10.62,0,None);X+=((t>=10.62)*np.clip(u/.004,0,1)*(np.sin(2*np.pi*220*u)+.5*np.sin(2*np.pi*440.6*u)+.2*np.sin(2*np.pi*1109*u))*np.exp(-u*1.5)*.22)[:,None]
z=int(.02*SR);X[-z:]*=np.linspace(1,0,z)[:,None]
lv=lambda q:np.sqrt((q[np.abs(q)>1e-3]**2).mean());db=lambda v:10**(v/20)
V*=db(-19)/lv(V);M*=db(-25)/np.sqrt((M**2).mean());mix=V[:,None]*np.ones((1,2))+M+X*.105
sf.write('mix.wav',mix/np.abs(mix).max()*.7,SR,subtype='FLOAT')

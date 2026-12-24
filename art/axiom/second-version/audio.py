import numpy as np,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000;T=15.0;N=int(T*SR);t=np.arange(N)/SR
def rd(f,ch=2):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); return x.reshape(-1,ch).astype(np.float64)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x,axis=0)
db=lambda v:10**(v/20)
vo=rd('src/vo.wav',1)[:,0]; V=np.zeros(N)
for a,b,at in [(7.735,11.12,.06),(12.08,14.80,4.12),(15.14,17.42,7.30),(22.08,24.22,10.62)]:
    s=vo[int(a*SR):int(b*SR)].copy(); f=int(.015*SR); s[:f]*=np.linspace(0,1,f); g=int(.06*SR); s[-g:]*=np.linspace(1,0,g); i=int(at*SR); V[i:i+len(s)]+=s[:N-i]
V=sosfilt(butter(2,75,'high',fs=SR,output='sos'),V)
m=rd('src/NDCH_029_AXIOM__unresolved-a-minor-1.mp3'); W0=79.0
M=np.zeros((N,2)); e=int(10.55*SR); seg=m[int(W0*SR):int(W0*SR)+e].copy()
fo=np.clip((10.5-t[:e])/.75,0,1)[:,None]; M[:e]+=seg*fo
r0=11.75; n=N-int(r0*SR); s=m[int(107.0*SR):int(107.0*SR)+n].copy(); tt=np.arange(n)/SR; s*=np.clip(tt/.55,0,1)[:,None]**1.5*.8
x=int(.45*SR); fade=np.linspace(0,1,x)[:,None]; s[-x:]=s[-x:]*np.sqrt(1-fade)+m[int(W0*SR)-x:int(W0*SR)]*np.sqrt(fade); M[int(r0*SR):]+=s
# duck under the voice
env=sosfiltfilt(butter(1,5,'low',fs=SR,output='sos'),np.abs(V)); env=np.clip(env/ (env.max()*.35),0,1); M*=(1-.42*env)[:,None]
rng=np.random.default_rng(3); nz=rng.normal(0,1,(N,2)); X=np.zeros((N,2))
def bump(c,w,p=2): return np.exp(-np.abs((t-c)/w)**p)
groan=bp(nz,38,120)*3+bp(nz,160,420)*.5*(1+.8*np.sin(2*np.pi*(7+3*np.sin(t*2))*t))[:,None]
X+=groan*((np.exp(-t*1.8)*np.clip(t/.03,0,1)+1.15*np.exp(-np.clip(t-2,0,9)*1.7)*np.clip((t-2)/.03,0,1))*(t<3.95)+.75*bump(11.35,.75)+.55*bump(14.35,.42)*(1-np.clip((t-14.9)/.1,0,1))+.4*bump(6.2,.8))[:,None]*.20
def hit(at,g,f=(55,82.5)):
    u=np.clip(t-at,0,None); on=t>=at; return g*on*sum(np.sin(2*np.pi*(q*u+ 9*np.exp(-u*28)/28*q/55))*np.exp(-u*(3.4+i*2)) for i,q in enumerate(f))
def ring(at,g,d=1.5):
    u=np.clip(t-at,0,None); on=(t>=at)*np.clip(u/.004,0,1); return g*on*sum(a*np.sin(2*np.pi*q*u+q)*np.exp(-u*d*(1+i*.7)) for i,(q,a) in enumerate([(220,1),(440.6,.55),(661,.3),(1109,.16),(1762,.09)]))
low=hit(2.0,.46)+hit(0,.42)+hit(3.92,.22)+hit(7.10,.20)+hit(12.42,.30); wire=ring(2.0,.09,2.6)+ring(0,.10,2.2)+ring(12.45,.17,1.3)
X+=(low+wire)[:,None]
fade=int(.25*SR); X[-fade:]*=np.linspace(1,0,fade)[:,None]**.5
lv=lambda z:np.sqrt((z[np.abs(z)>1e-3]**2).mean())
V*=db(-19)/lv(V); M*=db(-25.5)/np.sqrt((M**2).mean())
mix=V[:,None]*np.array([[1,1]])+M+X*.62
sf.write('mix.wav',mix/np.abs(mix).max()*.7,SR,subtype='FLOAT')

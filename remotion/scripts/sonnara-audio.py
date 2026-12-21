import numpy as np, wave, json, sys
SR=48000; DUR=12.0; N=int(SR*DUR)
rng=np.random.default_rng(7)
def t_(n): return np.arange(n)/SR
def env(n,a,d):
    e=np.exp(-t_(n)/d); A=int(a*SR); 
    if A>0: e[:A]*=np.linspace(0,1,A)
    return e
def add(buf,sig,at,gain=1.0,pan=0.0):
    i=int(at*SR); j=min(N,i+len(sig)); s=sig[:j-i]*gain
    buf[0,i:j]+=s*np.sqrt(0.5*(1-pan)); buf[1,i:j]+=s*np.sqrt(0.5*(1+pan))
def lp(x,a): # one-pole lowpass
    y=np.empty_like(x); acc=0.0
    for i,v in enumerate(x): acc+=a*(v-acc); y[i]=acc
    return y
def note(f,dur,amp=1.0,bright=0.35):
    n=int(dur*SR); tt=t_(n)
    s=np.sin(2*np.pi*f*tt)+bright*np.sin(2*np.pi*2*f*tt)*np.exp(-tt/0.4)+0.12*np.sin(2*np.pi*3*f*tt)*np.exp(-tt/0.25)
    s*=env(n,0.012,dur*0.55)*(1+0.15*np.sin(2*np.pi*4.5*tt))
    return s*amp
def chord(freqs,dur,amp): return sum(note(f*(1+rng.uniform(-.002,.002)),dur,amp) for f in freqs)
def kick(): n=int(.35*SR); tt=t_(n); f=50+90*np.exp(-tt/0.04); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt/0.12)
def hat(): n=int(.06*SR); return rng.standard_normal(n)*np.exp(-t_(n)/0.012)
def tick(): n=int(.05*SR); tt=t_(n); return (np.sin(2*np.pi*1800*tt)*0.6+rng.standard_normal(n)*0.4)*np.exp(-tt/0.006)
def noise_sweep(d,up=True,hp=0.2):
    n=int(d*SR); x=rng.standard_normal(n); e=np.sin(np.linspace(0,np.pi,n))**2
    a=np.linspace(0.02,0.35,n) if up else np.linspace(0.35,0.02,n)
    y=np.empty(n); acc=0
    for i in range(n): acc+=a[i]*(x[i]-acc); y[i]=acc
    return y*e*3
def thump(): n=int(.5*SR); tt=t_(n); return np.sin(2*np.pi*(70*np.exp(-tt/0.3)+40)*tt)*np.exp(-tt/0.15)
def click_door():
    n=int(.25*SR); tt=t_(n)
    c=rng.standard_normal(n)*np.exp(-tt/0.004)*0.8
    creak=np.sin(2*np.pi*(320+120*np.sin(2*np.pi*7*tt))*tt)*np.exp(-tt/0.09)*0.25
    return c+creak+0.5*np.sin(2*np.pi*140*tt)*np.exp(-tt/0.05)
def shutter():
    n=int(.18*SR); tt=t_(n); x=rng.standard_normal(n)
    return x*(np.exp(-tt/0.005)+0.6*np.exp(-np.maximum(tt-0.07,0)/0.008)*(tt>0.07))
def crack():
    n=int(.2*SR); tt=t_(n); x=rng.standard_normal(n)
    return (x*np.exp(-tt/0.01)+0.4*np.sin(2*np.pi*2400*tt)*np.exp(-tt/0.02))
def shatter():
    n=int(1.0*SR); out=np.zeros(n)
    for k in range(60):
        i=int(rng.uniform(0,0.6)*SR); m=int(0.06*SR); tt=t_(m)
        f=rng.uniform(2500,7000); s=np.sin(2*np.pi*f*tt)*np.exp(-tt/rng.uniform(0.01,0.04))*rng.uniform(.2,.6)
        out[i:i+m]+=s[:n-i]
    tt=t_(n); out+=rng.standard_normal(n)*np.exp(-tt/0.08)*0.9
    return out
def rewind(d):
    n=int(d*SR); tt=t_(n); f=200+1800*(tt/d)**2
    return (np.sin(2*np.pi*np.cumsum(f)/SR)*0.25+lp(rng.standard_normal(n),0.3)*0.6)*np.sin(np.linspace(0,np.pi,n))
def crackle(d,dens=30):
    n=int(d*SR); out=lp(rng.standard_normal(n),0.05)*0.02
    for k in range(int(dens*d)):
        i=rng.integers(0,n-200); out[i:i+60]+=rng.standard_normal(60)*rng.uniform(.05,.3)*np.exp(-np.arange(60)/8)
    return out
def whir(d):
    n=int(d*SR); tt=t_(n); return (np.sin(2*np.pi*24*tt)**8*lp(rng.standard_normal(n),0.4)*0.8+lp(rng.standard_normal(n),0.02)*0.3)

def bed(buf,chords,bpm=88,drums=True):
    beat=60/bpm; bar=4*beat; t=0; i=0
    while t<DUR:
        add(buf,chord(chords[i%len(chords)],bar*1.05,0.11),t)
        if drums:
            for b in range(4):
                tb=t+b*beat
                if tb<DUR:
                    if b in (0,2): add(buf,kick(),tb,0.55)
                    add(buf,hat(),tb+beat/2,0.05,pan=0.3)
                    if b in (1,3): add(buf,noise_sweep(0.12,False)*0.4,tb,0.35)
        t+=bar; i+=1

def make(design,variant,out):
    buf=np.zeros((2,N))
    F=lambda f:f/30
    if design=='leaving':
        A=220.0
        chords=[[A*0.5,A*1.2,A*1.5,A*1.78],[174.6*0.5,174.6*1.25,174.6*1.5,174.6*1.89],[130.8,164.8,196,246.9],[98,123.5,146.8,174.6*1.0]]
        bed(buf,chords)
        route=json.load(open('route.json'))
        for k in range(0,112,8): add(buf,tick(),F(k),0.18,pan=-0.2+0.4*(k%16==0))
        add(buf,click_door(),F(76),0.9)
        if variant=='B':
            for f in (10,40,70): add(buf,tick(),F(f),0.5); add(buf,note(880,0.4,0.25),F(f))
    else:
        chords=[[146.8,174.6,220,261.6],[116.5,146.8,174.6,220],[130.8,164.8,196,233.1],[110,138.6,164.8,196]]
        bed(buf,chords,bpm=80,drums=True)
        c=crackle(DUR); buf+=c*0.8
        w=whir(5.5); add(buf,w,0,0.12)
        for f in (2,35,75): add(buf,shutter(),F(f),0.6)
        if variant=='B':
            for f in (8,18,28,36): add(buf,crack(),F(f),0.5)
            add(buf,shatter(),F(39),0.8)
    add(buf,noise_sweep(0.9,True),F(150),0.5)
    add(buf,thump(),F(190),0.7)
    add(buf,rewind(1.3),F(305),0.35)
    # gentle fades for loop
    fi=int(0.03*SR); buf[:,:fi]*=np.linspace(0,1,fi); buf[:,-fi:]*=np.linspace(1,0,fi)
    buf/=np.max(np.abs(buf))*1.05
    pcm=(buf.T*32767).astype('<i2')
    w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
for d in ('leaving','memories'):
    for v in ('A','B'): make(d,v,f'aud_{d}_{v}.wav'); print(d,v)

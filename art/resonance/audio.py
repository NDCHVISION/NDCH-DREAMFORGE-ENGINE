"""RESONANCE v2 soundtrack: the BEARING take's drone plus synthesized D tuning-fork strikes.
A struck fork is nearly a pure tone: the fundamental rings on while a clang mode near 6.25x flares and dies.
Tuned to D5 (4 x the drone's 146.45 Hz) so every strike sits in key."""
import numpy as np, subprocess, soundfile as sf
from scipy.signal import fftconvolve
SR=48000; BEAT=0.7059; SLIDE=5*BEAT; TOTAL=5*SLIDE+2*BEAT
raw=subprocess.run(['ffmpeg','-v','error','-ss','30.98','-t',str(TOTAL+0.5),'-i','music.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
drone=np.frombuffer(raw,np.float32).reshape(-1,2)[:int(TOTAL*SR)].copy(); n=len(drone)
rng=np.random.default_rng(3); f0=4*146.45
REC, _rsr = sf.read('fork440.wav')  # from assets/sound/tuning_fork_A440_cc0.ogg: ffmpeg -i ... -ac 1 -ar 48000 fork440.wav          # CC0 recording: Tuning-fork-440Hz.ogg (jmuehlhans, Wikimedia Commons)
REC = REC / np.abs(REC).max()
REC_F = 440.33
from scipy.signal import resample


def fork(dur=4.0, bright=1.0, f0=f0):
    """the real fork, re-tuned by playback speed: higher forks ring shorter, lower ones longer, as real forks do"""
    r = f0 / REC_F
    src = REC[:int(min(len(REC), dur * r * SR + SR))]
    s = resample(src, int(len(src) / r))[:int(dur * SR)]
    tt = np.arange(len(s)) / SR
    s = s * np.exp(-tt / (3.2 * (587.3 / f0) ** 0.4))      # tighten the tail so overlapping strikes stay clean
    return s * (0.85 + 0.15 * bright)
ir=rng.normal(0,1,(int(1.8*SR),2))*np.exp(-np.arange(int(1.8*SR))/(0.45*SR))[:,None]; ir/=np.abs(ir).sum(0)*0.08
ev=[(0.14,1.6,0.0,1.4,587.3),(SLIDE,1.0,0.0,1.0,440.0),(2*SLIDE,1.0,-0.15,1.0,698.5),(3*SLIDE,1.0,0.0,1.0,392.0),(4*SLIDE,1.0,0.0,1.0,587.3)]
ev+=[(2*SLIDE+2.5*BEAT,0.75,0.55,0.8,1397.0),(5*SLIDE,1.25,0.0,0.6,293.66),(5*SLIDE+0.02,0.35,0.0,0.4,587.3)]
ev+=[(4*SLIDE+b*BEAT,g,p,0.7,f) for b,g,p,f in [(1.0,.55,.35,784.0),(1.3,.5,-.55,1568.0),(1.6,.5,-.5,1174.7),(1.9,.5,.6,1760.0),(2.2,.5,.6,1396.9),(2.5,.5,.45,1046.5),(2.8,.5,.45,880.0)]]
dry=np.zeros((n,2))
for tm,g,p,br,fq in ev:
    s=fork(bright=br,f0=fq)*g; i=int(tm*SR); e=min(n,i+len(s))
    dry[i:e,0]+=s[:e-i]*np.sqrt((1-p)/2); dry[i:e,1]+=s[:e-i]*np.sqrt((1+p)/2)
wet=np.stack([fftconvolve(dry[:,c],ir[:,c])[:n] for c in range(2)],1)
forks=dry+0.18*wet
# a low D impact under the opening strike, so the first hit is felt as well as heard
tt=np.arange(int(0.5*SR))/SR; thump=np.sin(2*np.pi*73.2*tt)*np.exp(-tt/0.12)*1.2
i0=int(0.14*SR); forks[i0:i0+len(thump)]+=thump[:,None]
mix=drone/np.sqrt(np.mean(drone**2))*0.12+forks/np.abs(forks).max()*0.30
sf.write('audio_raw.wav',np.clip(mix,-1,1).astype(np.float32),SR)

# --- voiceover: house narrator, one line per slide, just after each strike; bed ducks under the voice
import glob
vo=np.zeros((n,2)); duck=np.ones(n)
for k,f in enumerate(sorted(glob.glob('vo/0*.wav'))):
    v,vsr=sf.read(f)
    if v.ndim==1: v=np.stack([v,v],1)
    assert vsr==SR
    start=int((k*SLIDE+(0.62 if k==0 else 0.35))*SR); e=min(n,start+len(v))
    vo[start:e]+=v[:e-start]
    env=np.zeros(n); env[start:e]=1
    duck=np.minimum(duck,1-0.6*np.convolve(env,np.hanning(int(0.25*SR))/ (np.hanning(int(0.25*SR)).sum()),'same'))
vir=rng.normal(0,1,(int(0.9*SR),2))*np.exp(-np.arange(int(0.9*SR))/(0.18*SR))[:,None]; vir/=np.abs(vir).sum(0)*0.25
vow=np.stack([fftconvolve(vo[:,c],vir[:,c])[:n] for c in range(2)],1)
vo=vo+0.12*vow
bed=sf.read('audio_raw.wav')[0]
mix=bed*duck[:,None]*0.55+vo/np.abs(vo).max()*0.9
sf.write('audio_raw.wav',np.clip(mix,-1,1).astype(np.float32),SR)

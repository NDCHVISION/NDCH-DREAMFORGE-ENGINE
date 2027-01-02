import numpy as np,subprocess,json,re
from scipy.signal import butter,sosfiltfilt,fftconvolve
from scipy.io import wavfile
SR=48000
def ld(p,af=None):
    r=subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64)
bp=lambda x,a,b,o=2:sosfiltfilt(butter(o,[a,b],'bp',fs=SR,output='sos'),x,axis=0)
lp=lambda x,a,o=2:sosfiltfilt(butter(o,a,'lp',fs=SR,output='sos'),x,axis=0)
VAF='highpass=f=70,acompressor=threshold=0.09:ratio=2.4:attack=8:release=120:makeup=1.4'
def voice(V,L,N,rms=.115):
    vo=np.zeros((N,2))
    for a,b,c in L:
        x=V[int(b*SR):int(c*SR)].copy();f=int(.015*SR) if b>0 else 48;x[:f]*=np.linspace(0,1,f)[:,None];g=int(.07*SR);x[-g:]*=np.linspace(1,0,g)[:,None]
        y=x[np.abs(x).mean(1)>.02];x*=rms/np.sqrt((y**2).mean());i=int(a*SR);n=min(len(x),N-i);vo[i:i+n]+=x[:n]
    return vo
def talk(vo):return np.clip(sosfiltfilt(butter(1,3,'lp',fs=SR,output='sos'),(np.convolve(np.abs(vo).max(1),np.ones(4800)/4800,'same')>.012).astype(float)),0,1)
def add(b,x,at,g):
    i=int(at*SR);
    if i<0:x=x[-i:];i=0
    n=min(len(x),len(b)-i);
    if n>0:b[i:i+n]+=x[:n]*g
def master(mix,vo,plate,ass,out,T,lim=.80):
    wavfile.write('mix.wav',SR,mix.astype(np.float32))
    def ln(f,af=''):
        s=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af',af+'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;return json.loads(re.search(r'\{[^{}]*\}\s*$',s).group())
    g=-14-float(ln('mix.wav')['input_i']);L=f'aresample=192000,alimiter=limit={lim}:attack=3:release=60:level=0,aresample=48000'
    for _ in range(3):
        j=ln('mix.wav',f'volume={g:.2f}dB,{L},');d=-14-float(j['input_i']);g+=d
        if abs(d)<.1:break
    subprocess.run(['ffmpeg','-v','error','-y','-i','mix.wav','-af',f'volume={g:.2f}dB,{L}','fin.wav'],check=True)
    subprocess.run(f'ffmpeg -v error -y -i {plate} -i fin.wav -vf ass={ass}:fontsdir=/root/.fonts -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 13M -maxrate 17M -bufsize 26M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart -t {T:.3f} {out}'.split(),check=True)
    s=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',out,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    print(out,round(g,1),re.findall(r'I:\s+\S+ LUFS|Peak:\s+\S+ dBFS',s)[-2:])
HEAD=open('/home/claude/hub-frames/reels/express/recuts/032_FREE_FALL/c32.ass').read().split('Dialogue:')[0].replace('Garamond,86,','Garamond,98,')
def ass(R,fn,extra=''):
    ts=lambda t:f"0:{int(t//60):02d}:{t%60:05.2f}";o=HEAD
    for k,(s,a,b) in enumerate(R):
        a=max(0,a-.04);e=b+.22
        if k+1<len(R):e=min(e,R[k+1][1]-.05)
        c=s;q=True
        while '*' in c:c=c.replace('*',r'{\1c&H6AC4E9&}' if q else r'{\1c&HEBF2F5&}',1);q=not q
        p=s.replace('*','');f='';y=r'{\pos(360,912)}'
        o+=f"Dialogue: 0,{ts(a)},{ts(e)},Reel,,0,0,0,,{y}{{{f}\\blur14\\bord10\\1a&HFF&\\3c&H000000&\\3a&H40&\\shad0}}{p}\nDialogue: 1,{ts(a)},{ts(e)},Reel,,0,0,0,,{y}{{{f}\\blur1.5}}{c}\n"
    open(fn,'w').write(o+extra)

def title(name,a,END):                              # docs/EXPRESS.md end title rule: the reel's name, 12% down, after the last word, clear before the replay
    ts=lambda t:f"0:{int(t//60):02d}:{t%60:05.2f}";fa=min(1200,int((END-a)*400));h=f"{ts(a)},{ts(END)},Reel,,0,0,0,,{{\\an5\\pos(371,154)\\fs76\\fsp22\\fad({fa},500)"
    return f"Dialogue: 0,{h}\\blur16\\bord12\\1a&HFF&\\3c&H000000&\\3a&H58&\\shad0}}{name}\nDialogue: 1,{h}\\bord1\\blur.6}}{name}\n"
def lead_in(mu,M,src,END,a,g,xf=.5,low=None,keep=0.):  # the bar before the bar the reel opens on, so last sample meets first
    N=len(mu);i=int(a*SR);n=N-i;s=int(src*SR)-n;x=M[s:s+n].copy()
    if low:x=lp(x,low)
    q=np.clip(np.arange(n)/SR/xf,0,1)[:,None];mu[i:]=mu[i:]*(np.cos(q*np.pi/2)+keep*q)+x*g*np.sin(q*np.pi/2)

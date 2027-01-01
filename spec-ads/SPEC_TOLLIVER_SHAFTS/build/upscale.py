import torch,torch.nn as nn,torch.nn.functional as F,numpy as np,subprocess,sys,time
class Net(nn.Module):
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__(); b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b.append(nn.Conv2d(nf,3*up*up,3,1,1)); s.body=nn.ModuleList(b); s.up=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for m in s.body:o=m(o)
        return s.up(o)+F.interpolate(x,scale_factor=4,mode='nearest')
a=torch.load('x4v3.pth',map_location='cpu')['params'];b=torch.load('x4v3wdn.pth',map_location='cpu')['params']
w=0.85
n=Net();n.load_state_dict({k:a[k]*w+b[k]*(1-w) for k in a});n.eval();torch.set_num_threads(2)
src,s0,s1,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,832,480,3)[s0:s1]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1872','-r','16','-i','-','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
t=time.time()
with torch.no_grad():
    for f in v:
        x=torch.from_numpy(f.copy()).permute(2,0,1)[None].float()/255
        y=(0.55*F.interpolate(n(x),size=(1872,1080),mode='area')+0.45*F.interpolate(x,size=(1872,1080),mode='bicubic')).clamp(0,1)
        p.stdin.write((y[0].permute(1,2,0).numpy()*255).round().astype(np.uint8).tobytes())
p.stdin.close();p.wait();print(out,len(v),round(time.time()-t))

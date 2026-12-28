import subprocess as sp,numpy as np,cv2
W,H=1080,1920
r=sp.Popen("ffmpeg -v error -i 037_FINAL.mp4 -fps_mode passthrough -f rawvideo -pix_fmt rgb24 -".split(),stdout=sp.PIPE)
w=sp.Popen("ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -i 037_FINAL.mp4 -map 0:v -map 1:a -c:a copy -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -profile:v high -preset slow -crf 15 -maxrate 22M -bufsize 30M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -movflags +faststart 037_MAYBE_ndch_reel_v24.mp4".split(),stdin=sp.PIPE)
fr0=cv2.cvtColor(cv2.imread('fr/001.png'),cv2.COLOR_BGR2RGB).astype(int);off=None;n=0
while True:
    b=r.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    if off is None and 416<=n<=424:
        d=np.abs(np.frombuffer(b,np.uint8).reshape(H,W,3).astype(int)-fr0).mean()
        if d<.3:off=n;print('offset',n,d)
    if off is not None and 51<=n-off<=115: b=cv2.cvtColor(cv2.imread('fx/%03d.png'%(n-off+1)),cv2.COLOR_BGR2RGB).tobytes()
    w.stdin.write(b);n+=1
w.stdin.close();w.wait();print(n,off)

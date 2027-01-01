"""carbon_dim.py <folder of parts>: CARBON's last second had 3.5 flashes (limit 3): a hand crossing white paper while the camera moves in. Takes 13% off frames 850 to 894 and gives it back before the loop. Run once on fresh parts."""
import sys,subprocess as sp,numpy as np
d=sys.argv[1]; W,H=1080,1920
for a in(810,855):
    p=f'{d}/clean_carbon_{a:04d}.mp4'; o=p[:-4]+'_dim.mp4'; R=sp.Popen(['ffmpeg','-loglevel','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE); E=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','fast','-crf','10','-pix_fmt','yuv420p','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=sp.PIPE)
    for i in range(45):
        f=a+i; k=1-.13*min(1,max(0,(f-838)/12.))*min(1,max(0,(899-f)/5.)); b=np.frombuffer(R.stdout.read(W*H*3),'u1'); E.stdin.write(np.clip(b*k+.5,0,255).astype('u1').tobytes())
    E.stdin.close(); assert E.wait()==0; sp.run(['mv',o,p])

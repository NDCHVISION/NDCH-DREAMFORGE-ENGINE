"""6 second cut from a finished ad: python3 six.py in.mp4 out.mp4 a b c d   (keeps a..b and c..d, frame exact, 40 ms audio join)"""
import sys,subprocess
i,o=sys.argv[1:3]; a,b,c,d=map(float,sys.argv[3:7])
f=f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v0];[0:v]trim={c}:{d},setpts=PTS-STARTPTS[v1];[v0][v1]concat=n=2:v=1[v];[0:a]atrim={a}:{b+.02},asetpts=PTS-STARTPTS[a0];[0:a]atrim={c-.02}:{d},asetpts=PTS-STARTPTS[a1];[a0][a1]acrossfade=d=0.04[a]"
import re
m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',i,'-filter_complex',f.split('[0:a]',1)[0].rsplit(';',1)[0]*0+'[0:a]'+f.split('[0:a]',1)[1].replace('[a1];[a0]','[a1];[a0]').rsplit('[a]',1)[0]+',ebur128=framelog=quiet[a]','-map','[a]','-f','null','-'],capture_output=True,text=True).stderr
g=-14-float(re.findall(r'I:\s+(-?[\d.]+) LUFS',m)[-1]); f=f.rsplit('[a]',1)[0]+f',volume={g}dB,alimiter=limit=0.84:level=0:attack=2:release=60[a]'; print('gain',g)
subprocess.run(['ffmpeg','-v','error','-y','-i',i,'-filter_complex',f,'-map','[v]','-map','[a]','-c:v','libx264','-b:v','16M','-minrate','12M','-maxrate','22M','-bufsize','30M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',o],check=True)

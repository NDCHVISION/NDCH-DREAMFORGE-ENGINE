import sys,subprocess,numpy as np
f=sys.argv[1];a=np.frombuffer(subprocess.run(f'ffmpeg -v error -i {f} -vf scale=54:96,format=gray -f rawvideo -'.split(),capture_output=True).stdout,np.uint8).reshape(-1,96,54)/255.
m=a.mean((1,2));d=np.diff(m);big=[(round(i/30,2),round(x,2)) for i,x in enumerate(d) if abs(x)>.1];print('luma jumps>.1',big)
print('worst in any 1s:',max(sum(1 for t,_ in big if s<=t<s+1) for s in np.arange(0,len(m)/30,.1)))

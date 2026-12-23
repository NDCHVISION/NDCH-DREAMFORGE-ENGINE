# lines, takes, tempo and placement (seconds) of 036's narration
import subprocess,numpy as np,json
SR=48000
L=[('hook_00',2,.95,.05),('hook_01',2,.92,2.55),('build_00',2,.95,4.35),('build_01',2,.94,8.15),('pivot_00',2,.94,10.15),('pivot_01',1,.92,13.15),
('resolution_00',1,.92,17.02),('resolution_01',2,.93,19.45),('mobius_close_00',2,.94,23.0),('mobius_close_01',2,.94,24.5),('mobius_close_02',2,.93,26.45)]
def ld(f,extra=''):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',f'{extra}aresample={SR}','-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
def lines():
    o=[]
    for n,t,k,at in L:
        a=ld(f'/home/claude/work/s36/vo/v_{n}_take{t}.wav',f'rubberband=tempo={k},');e=np.convolve(np.abs(a),np.ones(480)/480,'same');on=np.where(e>.012)[0];a=a[max(0,on[0]-960):on[-1]+4800]
        act=a[np.abs(a)>.02];a=a*(.1/np.sqrt((act**2).mean()));f=min(960,len(a));a[:200]*=np.linspace(0,1,200);a[-f:]*=np.linspace(1,0,f);o.append((n,at,a))
    return o
if __name__=='__main__':
    for n,at,a in lines():print(n,at,'->',round(at+len(a)/SR,2))

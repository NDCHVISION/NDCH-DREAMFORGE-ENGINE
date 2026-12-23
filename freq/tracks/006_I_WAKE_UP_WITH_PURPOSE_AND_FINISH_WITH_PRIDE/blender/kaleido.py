import cv2,numpy as np
def kaleido(src,W,H,t=0.,n=10,cx=.5,cy=.5,zoom=1.):
    # fold the overhead stadium into a turning mandala; gold rings roll out on the beat (120 BPM)
    h,w=src.shape[:2]; m=min(W,H); Y,X=np.mgrid[0:H,0:W].astype(np.float32); x=(X-W/2)/m; y=(Y-H/2)/m; r=np.hypot(x,y)+1e-6; a=np.arctan2(y,x)+t*.18
    s=2*np.pi/n; k=np.abs(((a+.12*np.sin(r*7-t*1.2))%s)-s/2)+np.pi/2-s/2*0+.10*np.sin(t*.5)
    q=r*zoom*(1+.05*np.sin(t*np.pi)); q=.46*(1-np.abs(((q/.92+.02*t)%2)-1)); o=cv2.remap(src,((cx+q*np.cos(k+np.pi)*h/w)*w).astype(np.float32),((cy+q*np.sin(k+np.pi))*h).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255
    ph=(r*3.0-t*1.0)%1; ring=np.exp(-((ph-.5)/.035)**2)*np.exp(-r*1.0)*.95; vor=np.exp(-((ph-.5)/.16)**2)*np.exp(-r*1.1)*.30
    l=o.mean(2,keepdims=True); gold=np.array([.10,.52,1.0],np.float32); ink=np.array([.16,.05,.03],np.float32); d=o*.55+l*gold*.75; d=d*(.55+.6*np.exp(-r*1.1))[...,None]+ink*(1-l)*.5
    return (np.clip(d+(ring+vor)[...,None]*gold+(ring**3)[...,None]*.5,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    from grade import grade
    s=cv2.imread('out/over_1080.png'); cv2.imwrite('out/F_drop.png',grade(kaleido(s,1080,1920,2.2),'night'))

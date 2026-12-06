import sys, numpy as np, cv2, importlib.util
times=[float(x) for x in sys.argv[2:]]
sys.argv=['render.py']
spec=importlib.util.spec_from_file_location('r','render.py'); R=importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
R.STILLS=times; R.render('x',0,0)
ims=[cv2.resize(im,(270,480)) for t,im in R.OUT]
for (t,im),s in zip(R.OUT,ims): cv2.putText(s,f'{t:.2f}',(8,470),0,0.6,(0,255,255),2)
rows=[np.hstack(ims[k:k+6]+[np.zeros((480,270,3),np.uint8)]*(6-len(ims[k:k+6]))) for k in range(0,len(ims),6)]
cv2.imwrite(sys.argv[1] if False else 'sheet.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])

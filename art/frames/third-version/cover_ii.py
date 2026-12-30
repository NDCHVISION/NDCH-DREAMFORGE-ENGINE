import cv2,numpy as np,sys,os
sys.path.insert(0,'/home/claude/hub-frames/assets/covers/re-release')
O=cv2.imread('/home/claude/hub-frames/assets/covers/024_FRAMES_vertical.png').astype(np.float32)/255;S=O.copy();rng=np.random.default_rng(1)
src=open('/home/claude/work/cover24/c.py').read();a=src.index('from PIL import');b=src.index("setg('FRAMES'");exec(src[a:b])
P=np.s_[1546:1588,362:720];bg=S[1546:1588,300:350].mean((0,1));O[P]=bg+rng.normal(0,.004,(42,358,1)).astype(np.float32)
O[1558:1574,336:448]=S[1558:1574,366:478];O[1558:1574,634:746]=S[1558:1574,604:716]
setg('024 II',40,9,540,1579)
D='/home/claude/hub-frames/assets/covers/';cv2.imwrite(D+'024_II_FRAMES_vertical.png',np.clip(O*255+.5,0,255).astype(np.uint8))
from stamp import stamp
R=D+'re-release/'
for f in('024_FRAMES_vertical_R.png','024_FRAMES_vertical_R_grid.png'):os.path.exists(R+f) and os.remove(R+f)
stamp(D+'024_II_FRAMES_vertical.png',R+'024_II_FRAMES_vertical_R.png',992,96,120);stamp(D+'024_II_FRAMES_vertical.png',R+'024_II_FRAMES_vertical_R_grid.png',992,318,112)
v=cv2.imread(R+'024_II_FRAMES_vertical_R.png');cv2.imwrite('/home/claude/work/frames/cv.jpg',np.hstack([cv2.resize(v,(720,1280)),cv2.resize(v[1420:1640,150:930],(1280,361))[:, :720] if 0 else cv2.copyMakeBorder(cv2.resize(v[1420:1640,150:930],(1100,310)),485,485,0,0,0)]))

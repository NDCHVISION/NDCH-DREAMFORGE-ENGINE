import sys,glob,re,cv2
def gf(n,i):
    b=max((p for p in glob.glob(f'parts/part_{n}_*.mp4') if int(re.search(r'_(-?\d+)\.mp4',p)[1])<=i),key=lambda p:int(re.search(r'_(-?\d+)\.mp4',p)[1]))
    c=cv2.VideoCapture(b); k=i-int(re.search(r'_(-?\d+)\.mp4',b)[1])
    for _ in range(k+1): o,f=c.read()
    return cv2.resize(f,(900,1600),interpolation=cv2.INTER_CUBIC)

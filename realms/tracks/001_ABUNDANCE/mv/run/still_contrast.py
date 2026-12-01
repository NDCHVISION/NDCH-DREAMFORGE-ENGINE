import sys, numpy as np
from PIL import Image, ImageFilter
def lin(c):
    c=c/255.0; return np.where(c<=0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def Lum(rgb): return 0.2126*lin(rgb[...,0])+0.7152*lin(rgb[...,1])+0.0722*lin(rgb[...,2])
cream=np.array([245,242,235.]); Lc=float(Lum(cream))
def dil(m,r): return np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2*r+1)))>0
for p in sys.argv[1:]:
    f=np.array(Image.open(p).convert('RGB')).astype(float)[1230:1560,30:1050]
    m=(np.abs(f-cream).max(-1)<18); gold=np.abs(f-np.array([232,208,138.])).max(-1)<40
    ring=dil(m,6)&~dil(m|gold,2)&~gold
    bg=np.percentile(Lum(f[ring]),90); print(p.split('/')[-1], m.sum(), round((Lc+0.05)/(bg+0.05),2))

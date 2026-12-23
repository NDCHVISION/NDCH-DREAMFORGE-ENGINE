"""The cover: the emblem frame with the title set under it. Run in the build folder: python3 cover.py out.jpg"""
import sys,cv2,numpy as np,cairocffi as cairo,comp
from comp import W,H,Sand,render,CREAM
comp.CAPS=[]
S=Sand()
while S.f<846: S.step()
img=render(846,S)[...,::-1].astype('f4')
yy=np.mgrid[0:H,0:W][0]; img*=(1-.62*np.clip((yy-1330)/260,0,1))[...,None]      # quiet floor for the title
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
c.select_font_face('NDCHCG',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(196)
T='STRUCK'; gap=16; w=[c.text_extents(k)[4] for k in T]; x=(W-sum(w)-gap*(len(T)-1))/2
g=cairo.LinearGradient(0,1410,0,1560); g.add_color_stop_rgb(0,.99,.90,.66); g.add_color_stop_rgb(.55,.86,.67,.31); g.add_color_stop_rgb(1,.66,.46,.17)
for k,a in zip(T,w): c.move_to(x,1552); c.text_path(k); x+=a+gap
c.set_source(g); c.fill()
c.set_font_size(58); t='You were never silent.'; c.move_to((W-c.text_extents(t)[4])/2,1642); c.set_source_rgb(*CREAM); c.show_text(t)
a=np.frombuffer(bytes(s.get_data()),'u1').reshape(H,W,4).astype('f4'); al=a[...,3:]/255
sh=cv2.GaussianBlur(al,(0,0),14)[...,None]; img=img*(1-.7*np.clip(sh*1.4,0,1)); img=img*(1-al)+a[...,:3]
cv2.imwrite(sys.argv[1],np.clip(img,0,255).astype('u1'),[1,94])

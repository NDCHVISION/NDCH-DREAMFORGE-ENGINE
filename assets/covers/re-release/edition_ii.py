"""Edition II covers: the approved card on the locked black velvet, '<number> II' under the title, then the velvet R.
Run from anywhere: python3 edition_ii.py"""
import os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__));os.chdir(H)
from stamp import stamp
rng=np.random.default_rng(1);rd=lambda p:cv2.imread('../'+p).astype(np.float32)/255
PL=rd('024_II_FRAMES_vertical.png');CARD=(165,915,306,1614)
# cover -> its card on the old cover (x0,x1,y0,y1), number row (centre y, half height, half width) on the new one
# 026 II has its own new art: art/inventory-ii/cover.py
J={'027_II_BEARING':('027_BEARING_vertical.png','027'),'028_II_RUN':('028_RUN_vertical_v2spec.png','028'),'029_II_PRESENCE':('029_PRESENCE_vertical.png','029'),'030_II_RECEPTION':('030_RECEPTION_vertical.png','030')}
def gold(O,txt,size,track,cx,base):
    k=4;f=ImageFont.truetype('/root/.fonts/CormorantGaramond-Bold.ttf',size*k);w=sum(f.getlength(c) for c in txt)+track*k*(len(txt)-1)
    m=Image.new('L',(1080*k,160*k),0);d=ImageDraw.Draw(m);x=cx*k-w/2
    for c in txt:d.text((x,120*k),c,font=f,fill=255,anchor='ls',**({'features':['lnum']} if c.isdigit() else {}));x+=f.getlength(c)+track*k
    M=np.asarray(m,np.float32)/255;top=(120-size*.64)*k;yy=np.clip((np.arange(160*k)-top)/(size*.64*k),0,1)
    st=[(0,(.62,.88,1.)),(.30,(.38,.74,.98)),(.52,(.16,.47,.80)),(.60,(.30,.64,.93)),(1,(.12,.36,.66))];G=np.stack([np.interp(yy,[a for a,_ in st],[c[n] for _,c in st]) for n in range(3)],-1)[:,None]
    c=cv2.resize((G*M[...,None]).astype(np.float32),(1080,160),interpolation=cv2.INTER_AREA);a=cv2.resize(M,(1080,160),interpolation=cv2.INTER_AREA)[...,None];y=base-120;O[y:y+160]=O[y:y+160]*(1-a)+c
def card(im):                                        # the outer gold line of the card
    g=np.clip((im[...,2]-im[...,0])*3,0,1);h,w=g.shape;cs=g[int(h*.3):int(h*.6)].mean(0);rs=g[:,int(w*.35):int(w*.65)].mean(1)
    f=lambda v:np.where(v>.55)[0];x=f(cs);y=f(rs);return x
if __name__=='__main__':
    B=eval(open('edition_ii_cards.txt').read())
    for n,(src,num) in J.items():
        im=rd(src);x0,x1,y0,y1=B[n]['card'];X0,X1,Y0,Y1=CARD;O=PL.copy();c=cv2.resize(im[y0:y1,x0:x1],(X1-X0,Y1-Y0),interpolation=cv2.INTER_AREA if x1-x0>X1-X0 else cv2.INTER_CUBIC)
        O[Y0:Y1,X0:X1]=np.clip(c,0,1);cy,hh,hw=B[n]['num'];P=np.s_[cy-hh:cy+hh,540-hw:540+hw];L=O[cy-hh:cy+hh,540-hw-26:540-hw-4];bg=cv2.GaussianBlur(np.tile(L.mean(1,keepdims=True),(1,2*hw,1)),(0,0),3);O[P]=bg+rng.normal(0,.006,(2*hh,2*hw,1)).astype(np.float32)
        gold(O,num+' II',40,9,540,cy+14);O[cy-1:cy+1,352:448]=np.float32([.30,.62,.90]);O[cy-1:cy+1,632:728]=np.float32([.30,.62,.90])
        d=f'../{n}_vertical.png';cv2.imwrite(d,np.clip(O*255+.5,0,255).astype(np.uint8));stamp(d,f'{n}_vertical_R.png',992,96,120);stamp(d,f'{n}_vertical_R_grid.png',992,500,112)

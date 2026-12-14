import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
def make(bg, logo, tagline, out, accent=(232,182,72), LS=370, FS=112, glow=75, dim_right=0.85, anchor=430, shape='circle', rule=None, crop=None):
    W,H=2560,1440
    src=Image.open(bg).convert('RGB')
    s=W/src.width; im=src.resize((W,round(src.height*s)),Image.LANCZOS)
    canvas=Image.new('RGB',(W,H),(8,8,8))
    # blurred fill
    fill=src.resize((W,H)).filter(ImageFilter.GaussianBlur(40)).point(lambda v:int(v*0.35))
    canvas.paste(fill,(0,0))
    oy=720-round(anchor*s)
    # feather image edges vertically
    m=Image.new('L',im.size,255); d=ImageDraw.Draw(m)
    for i in range(80):
        a=int(255*i/80); d.line([(0,i),(W,i)],fill=a); d.line([(0,im.height-1-i),(W,im.height-1-i)],fill=a)
    canvas.paste(im,(0,oy),m)
    if dim_right<1:
        R=canvas.crop((1920,0,W,H)).point(lambda v:int(v*dim_right)); gm=Image.linear_gradient('L').rotate(90).resize((W-1920,H)); canvas.paste(R,(1920,0),Image.eval(gm,lambda v:255-v))
    print('lockup width', 'see below')
    # logo circle
    L0=Image.open(logo).convert('RGB')
    if crop: L0=L0.crop(crop)
    if crop: L0=L0.point(lambda v: max(0,int((v-38)*255/217)))
    L=L0.resize((LS,LS),Image.LANCZOS)
    lm=Image.new('L',(LS,LS),0)
    if shape=='circle': ImageDraw.Draw(lm).ellipse((6,6,LS-6,LS-6),fill=255); lm=lm.filter(ImageFilter.GaussianBlur(2))
    else: ImageDraw.Draw(lm).ellipse((-LS*0.08,-LS*0.02,LS*1.08,LS*1.12),fill=255); lm=lm.filter(ImageFilter.GaussianBlur(LS*0.05))
    f=ImageFont.truetype('anton.ttf',FS)
    lines=tagline.split('|')
    tw=max(f.getlength(l) for l in lines); gap=60
    total=LS+gap+tw; x0=round((W-total)/2)
    # glow ring
    ring=Image.new('L',(W,H),0); ImageDraw.Draw(ring).ellipse((x0-10,720-LS//2-10,x0+LS+10,720+LS//2+10),fill=glow)
    ring=ring.filter(ImageFilter.GaussianBlur(30))
    canvas=Image.composite(Image.new('RGB',(W,H),accent),canvas,ring)
    canvas.paste(L,(x0,720-LS//2),lm)
    d=ImageDraw.Draw(canvas)
    lh=int(FS*1.17); ty=720-(lh*len(lines))//2-8
    for i,l in enumerate(lines):
        d.text((x0+LS+gap,ty+i*lh),l,font=f,fill=accent)
    d.line([(x0+LS+gap,ty-26),(x0+LS+gap+120,ty-26)],fill=rule or accent,width=5)
    print('total',total)
    canvas.save(out,quality=95)
    # preview with safe area box
    p=canvas.resize((1280,720)); dd=ImageDraw.Draw(p); dd.rectangle((253,254,1026,465),outline=(255,0,0),width=2); dd.rectangle((0,254,1279,465),outline=(0,160,255),width=2)
    p.save(out.replace('.jpg','_prev.jpg'))
if __name__=='__main__':
    make(*sys.argv[1:5])

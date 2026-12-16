from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1640,624
GOLD=(232,182,72); BG=(10,10,10)
im=Image.new('RGB',(W,H),BG)
# subtle vignette glow behind wordmark (quarter-res blur)
g=Image.new('L',(W//4,H//4),0); d=ImageDraw.Draw(g)
d.ellipse((W//8-150,10,W//8+150,110),fill=60)
g=g.filter(ImageFilter.GaussianBlur(25)).resize((W,H))
im=Image.composite(Image.new('RGB',(W,H),(40,30,10)),im,g)
d=ImageDraw.Draw(im)
# ledger rows: faint gold rules
for y in range(52,H,52):
    d.line((0,y,W,y),fill=(30,26,16),width=2)
# ledger columns: double rules
for x in (150,162,W-162,W-150):
    d.line((x,0,x,H),fill=(48,38,18),width=2)
A=lambda s:ImageFont.truetype('fonts/Anton.ttf',s)
O=lambda s:ImageFont.truetype('fonts/Oswald-Bold.ttf',s)
def ctext(txt,font,y,fill,track=0):
    w=sum(d.textlength(c,font=font) for c in txt)+track*(len(txt)-1)
    x=(W-w)/2
    for c in txt:
        d.text((x,y),c,font=font,fill=fill); x+=d.textlength(c,font=font)+track
    return w
# wordmark
w=ctext('NDCH LEDGER',A(150),70,GOLD,track=10)
# rules flanking tagline like the logo's ledger lines
ty=272
f=O(44); tag='EVERY DOLLAR IS A DECISION.'
tw=ctext(tag,f,ty,(236,236,236),track=4)
cx=W/2
for dy,(a,b) in ((ty+22,(cx-tw/2-230,cx-tw/2-30)),(ty+40,(cx-tw/2-190,cx-tw/2-30))):
    d.line((a,dy,b,dy),fill=GOLD,width=5)
for dy,(a,b) in ((ty+22,(cx+tw/2+30,cx+tw/2+230)),(ty+40,(cx+tw/2+30,cx+tw/2+190))):
    d.line((a,dy,b,dy),fill=GOLD,width=5)
ctext('READ YOURS.',O(30),352,GOLD,track=8)
im.save('out/ndch_ledger_facebook_cover.png')
# preview with profile overlap + mobile crop guides
p=im.copy(); pd=ImageDraw.Draw(p)
r=170; pd.ellipse((W/2-r,H-120,W/2+r,H-120+2*r),fill=(240,128,120),outline=(255,255,255),width=8)
mw=int(H*640/360); pd.rectangle(((W-mw)//2,0,(W+mw)//2,H-1),outline=(0,200,255),width=3)
p.save('out/cover_preview.png')

import numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,24
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,1872,1080,3)
C={k:load(f'i{k}.mp4') for k in (1,2,3,4)}
club=Image.open('Tolliver_3_club.png').convert('RGB')
I='/usr/share/fonts/opentype/inter/'
cap=ImageFont.truetype(I+'Inter-SemiBold.otf',60); lab=ImageFont.truetype(I+'Inter-Medium.otf',25)
M='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def mont(s,w):
    f=ImageFont.truetype(M,s); f.set_variation_by_axes([w]); return f
ease=lambda t:t*t*(3-2*t)
def zoom(im,z,cx,cy):
    w0,h0=im.size; h=h0/z; w=h*W/H
    if w>w0/z: w=w0/z; h=w*H/W
    x=min(max(cx*w0-w*cx,0),w0-w); y=min(max(cy*h0-h*cy,0),h0-h)
    return im.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h))
def text(im,s,y=1400):
    L=s.split('|'); lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    for k,l in enumerate(L): d.text((W/2,y+k*76),l,font=cap,fill=(255,255,255,255),anchor='mm')
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(v*1.5))))
    im.paste(sh,(0,0),sh); im.paste(lay,(0,0),lay)
def label(im):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(lay).text((W/2,1575),'AI-generated people and voices',font=lab,fill=(255,255,255,205),anchor='mm')
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda v:min(255,int(v*1.4))))
    im.paste(sh,(0,0),sh); im.paste(lay,(0,0),lay)
def spaced(d,y,s,f,tr,fill):
    w=sum(d.textlength(c,font=f)+tr for c in s)-tr; x=(W-w)/2
    for c in s: d.text((x,y),c,font=f,fill=fill,anchor='ls'); x+=d.textlength(c,font=f)+tr
def card(t):
    im=Image.new('RGB',(W,H),(18,38,30)); d=ImageDraw.Draw(im)
    p=ease(min(1,t/0.45)); x1=int(W*p); d.rectangle((0,868,x1,879),fill=(196,201,203)); d.rectangle((0,868,x1,870),fill=(240,242,243))
    spaced(d,820,'TOLLIVER',mont(132,800),8,(245,244,238)); spaced(d,962,'SHAFTS',mont(50,600),26,(196,201,203))
    d.text((W/2,1120),'Run out of excuses.',font=mont(62,500),fill=(245,244,238),anchor='mm'); return im
CAPS=[(0.35,2.6,'That duck was there|on purpose.'),(3.15,4.35,'Bad greens. Wind.'),(4.45,5.9,'Then he looks right at me.'),(9.1,10.7,"Maybe it's the shaft."),(13.75,15.6,'He knew what he was doing.')]
rng=np.random.default_rng(5); grain=[rng.normal(0,2.6,(H,W,1)) for _ in range(6)]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','v.mp4'],stdin=subprocess.PIPE)
def fr(k,n): return Image.fromarray(C[k][min(n,len(C[k])-1)])
for n in range(16*FPS):
    t=n/FPS
    if t<3: im=zoom(fr(1,n),1+0.12*t/3,.5,.36)
    elif t<6:
        m=n-72; s=t-3; top=0.205*ease(min(1,s/1.85)); z=1/(1-top); src=fr(2,m); w0,h0=src.size
        hh=h0*(1-top); ww=hh*W/H
        if ww>w0: ww=w0; hh=ww*H/W
        x=(w0-ww)/2; im=src.resize((W,H),Image.BICUBIC,box=(x,h0-hh,x+ww,h0))
    elif t<7.5: im=zoom(fr(3,n-144),1.04,.5,.36)
    elif t<11: im=zoom(club,1+0.14*ease((t-7.5)/3.5),.49,.30)
    elif t<13: im=zoom(fr(4,n-264),1.02+0.06*(t-11)/2,.55,.38)
    else: im=card(t-13)
    if t<13: im=Image.fromarray((np.asarray(im).astype(np.float32)+grain[n%6]).clip(0,255).astype(np.uint8))
    for a,b,s in CAPS:
        if a<=t<b: text(im,s)
    label(im); p.stdin.write(im.tobytes())
p.stdin.close();p.wait()
# temporary evening ambience: soft air plus crickets
sr=48000;N=16*sr;tt=np.arange(N)/sr;r=np.random.default_rng(3)
air=np.convolve(r.normal(0,1,N),np.ones(160)/160,'same'); x=air/abs(air).max()*.10
for f,rate,g,ph in((4300,2.1,.035,0),(4750,1.7,.022,.3),(3900,1.3,.018,.7)):
    g1=((tt*rate+ph)%1<.42)*(0.5-0.5*np.cos(2*np.pi*tt*28)); x+=g*g1*np.sin(2*np.pi*f*tt)
x*=np.minimum(1,np.minimum(tt/.3,(16-tt)/.4)); import wave
w=wave.open('a.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
subprocess.run('ffmpeg -v error -y -i v.mp4 -i a.wav -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart Tolliver_Shafts_timing_cut.mp4',shell=True)

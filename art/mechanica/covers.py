"""Purpose-shot MECHANICA covers. "The decisive moment": one physical act, caught as it happens; one colour that belongs to the film; one enormous title.
    python3 covers.py shoot <film> H spp out.png [variant]     the picture alone, from the film's own scene, relit and restaged
    python3 covers.py title in.png "TITLE" out.jpg             the title and the mark
Direction: ChatGPT Astra 6.3, Dec 30, 2026, after the owner turned down the first set (4.2 of 10). Run in the setup.sh work folder; BC9.ttf is Barlow Condensed Black (npm @fontsource/barlow-condensed)."""
import sys,os
from math import *
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920
def title(src,text,out,size=None,right=False):
    """right: the mark goes to the other top corner when the subject fills the usual one"""
    mx=W-76-96 if right else 76
    import cv2; from PIL import Image,ImageDraw,ImageFont
    S=2; im=cv2.imread(src).astype('f4'); im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA if im.shape[0]>H else cv2.INTER_CUBIC); lines=text.split('|')
    def run(t,f): return sum(f.getlength(c) for c in t)-.01*f.size*(len(t)-1)
    sz=size or 214   # one cap height for the series
    while any(run(l,ImageFont.truetype('BC9.ttf',sz*S))>936*S for l in lines): sz-=1
    f=ImageFont.truetype('BC9.ttf',sz*S); L=Image.new('L',(W*S,H*S)); d=ImageDraw.Draw(L); lead=sz*.80
    for i,l in enumerate(lines):
        x=72*S-f.getbbox(l[0])[0]; y=(1570-lead*(len(lines)-1-i))*S
        for c in l: d.text((x,y),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)-.01*f.size
    a=np.asarray(L.resize((W,H),Image.LANCZOS),'f4')[...,None]/255; yy=np.mgrid[0:H,0:W][0][...,None]; top=1570-lead*(len(lines)-1)-sz*.72
    im*=1-.84*np.clip((yy-(top-150))/260,0,1)                                    # the scene falls into its own dark under the title
    im=im*(1-a)+np.array([231,239,242],'f4')*a                                   # bone F2EFE7
    e=cv2.imread(HERE+'/../../assets/brand/ndch_emblem_gold_rgba.png',-1).astype('f4')[...,3]; ys,xs=np.where(e>20); e=e[ys.min():ys.max()+1,xs.min():xs.max()+1]; h=round(e.shape[0]*96/e.shape[1]); e=cv2.resize(e,(96,h),interpolation=cv2.INTER_AREA)[...,None]/255
    r=im[300:300+h,mx:mx+96]; s=np.zeros((H,W),'f4'); s[300:300+h,mx:mx+96]=e[...,0]; s=cv2.GaussianBlur(s,(0,0),26); im*=1-.45*np.clip(s*1.8,0,1)[...,None]; r=im[300:300+h,mx:mx+96]; r[:]=r*(1-e)+np.array([101,163,198],'f4')*e   # C6A365, flat
    cv2.imwrite(out,np.clip(im+.5,0,255).astype('u1'),[1,95]); print(out,'title',sz)
# ---------------------------------------------------------------- the shots
def lights(K,keep=()):
    import bpy
    for o in K.S.objects:
        if o.type=='LIGHT' and o.name not in keep: o.data.energy=0; o.data.keyframe_delete if 0 else None
def night_shift(K,F,v=0):
    from clock import C; f=286; F.LIT.data.color=(1.,.50,.13); X,Y=F.LP[0],0.; cams=[((X-1.72,-.34,3.62),(X-.02,-.22,4.17),25,-.10),((X-1.66,-.02,3.40),(X-.02,-.24,4.12),25,-.13),((X-1.60,-.50,3.62),(X-.02,-.20,4.13),27.5,-.09)]
    F.camera=lambda q:C(cams[v][0],cams[v][1],cams[v][2],cams[v][3]); li=F.lit; F.lit=lambda q:1.; F.CAPS[:]=[]; K.setframe(F,f); F.WO.b.fw=dict(eyeSquint=.35,browInnerUp=.35); F.LIT.data.energy=185; F.SKY.data.energy=70; [setattr(l.data,'energy',0) for l in F.PL]; F.CITY[0].hide_render=True
    for c in list(F.BAG.children)+[F.XST]: c.hide_render=True
    return f
def blue(F):
    """the copy's ink, as saturated as the light allows: this film's one colour"""
    for n in F.COP[0].data.materials[0].node_tree.nodes:
        if n.type=='MIX':
            for i in(6,7):
                if tuple(round(q,3) for q in n.inputs[i].default_value[:3])==(.006,.016,.22): n.inputs[i].default_value=(.010,.045,.62,1)
def carbon(K,F,v=0):
    from clock import C; f=150; ex,ey=.034,F.NY+.002; st=F.stroke; F.stroke=lambda q:(np.array([ex,ey]) if q==f else st(q)); F.epos=lambda q:np.array([ex,ey,.0062])
    r=np.random.default_rng(3); wv=lambda t,k:sum(a*np.sin(t*w+p) for a,w,p in zip((1,.6,.45,.3),(95,170,310,520),r.uniform(0,6,4)))*k
    def tear(gx,gy,q):   # worn right through where the name was; it hangs on at the last letters
        u=np.clip((gx+.071)/.012,0,1)*np.clip((ex-.004-gx)/.010,0,1); up=.0165+wv(gx,.0011); dn=.0195+wv(gx+9,.0013); d=np.where(gy>F.NY,(up-(gy-F.NY)),(dn-(F.NY-gy))); d=np.minimum(d,np.minimum((gx+.073+wv(gy,.0016)),(ex-.001-gx+wv(gy+3,.0012)))); return np.maximum(np.where(d>0,1.9+d*900,np.clip(1.9+d*330,0,None)),.75*(gy<-.022))*14.
    F.ERC=tear; ap=(-.02,.0)
    cams=[((-.066,-.116,.150),(-.0135,-.007,.002),38,-.15),((-.070,-.095,.125),(-.012,-.002,.002),35,-.22),((-.030,-.110,.160),(-.013,-.006,.002),38,-.12),((-.068,-.118,.170),(-.0285,-.014,.002),48,-.15)]; c=cams[v]; d=float(np.linalg.norm(np.array(c[0])-np.array([-.012,F.NY-.004,.004])))
    F.camera=lambda q:C(c[0],c[1],c[2],c[3],d,11.); K.setframe(F,f); F.CAR[0].hide_render=True
    o,gx,gy=F.TOP; V=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); e=tear(gx,gy,0).ravel()/14.; lip=np.exp(-((e-1.75)/.75)**2); V[:,2]+=.0016+.0042*lip*np.where(gy.ravel()<F.NY,.45,1.)*(1+.5*np.sin(gx.ravel()*210+1)*np.sin(gx.ravel()*77)); g_=gy.ravel(); V[:,2]=np.where(g_<-.019,.0068,V[:,2]); o.data.vertices.foreach_set('co',V.ravel()); o.data.update()
    for o,m in((F.CRB['o'],24),(F.FIB['o'],8)):   # nothing floats over the hole
        V=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,m,3); q=V.mean(1); V[:,:,2]+=.0028; e=tear(q[:,0],q[:,1],0)/14.; V[(e>2.0)|(m==8)&(e<.9)]=[0,0,-1]; o.data.vertices.foreach_set('co',V.ravel()); o.data.update()
    lights(K); K.spot('ck',(-.26,.20,.17),(-.016,.010,.004),4.4,(1.,.96,.90),23,.012,.75); K.spot('cr',(.26,.26,.24),(.03,.0,.03),1.6,(.62,.74,1.),36,.03,.6); K.area('cf',(-.1,-.5,.35),(0,0,0),.4,.10,(.8,.88,1.)); K.spot('cb',(-.10,-.06,.22),(-.020,.010,.003),.9,(.80,.88,1.),17,.01,.7); blue(F)
    for n in K.S.world.node_tree.nodes:
        if n.type=='BACKGROUND': n.inputs[1].default_value=.15
    F.look=lambda q,x:dict(ex=.95,bloom=.18,thr=1.3,tint=(.92,.95,1.),ca=.0005,streak=0,grade=(1.,1.,1.02),sharp=.25); F.air=lambda q,x:None; return f
def margin(K,F,v=0):
    """a page torn in two, and the spider standing across the tear, hauling it shut with one red thread"""
    import ll,bpy; from clock import C; f=900; r=np.random.default_rng(5)
    F.SHOTS=[('cov',0,2000)]; F.CAPS[:]=[]; keep=set(F.SP.parts)
    cams=[((-.95,-2.15,1.02),(.02,.22,.30),44,-.13),((.80,-1.92,.92),(.02,.20,.20),46,.13),((-.55,-2.25,1.45),(.02,.20,.22),44,-.18)]
    F.camera=lambda q:C(cams[v][0],cams[v][1],cams[v][2],cams[v][3]); K.setframe(F,f)
    for o in K.S.objects:
        if o.type not in('LIGHT','CAMERA','EMPTY'): o.hide_render=o not in keep
    lights(K)
    for n in K.S.world.node_tree.nodes:
        if n.type=='BACKGROUND': n.inputs[1].default_value=.10
    nz=lambda y,k:sum(a*np.sin(y*w+q) for a,w,q in zip((.030,.022,.014,.010,.007),(5.1,11.7,23.,47.,91.),r.uniform(0,6,5)))*k
    half=lambda y:.010+.30*np.clip((y+.34)/1.22,0,1)**1.15
    ST={}
    for sg in(-1,1):
        nx,ny=70,420; Y=np.linspace(-1.9,2.6,ny); e=half(Y)+nz(Y,1.); t=np.linspace(0,1,nx)**1.7; X=e[:,None]+t[None]*1.9; YY=np.repeat(Y[:,None],nx,1); d=t[None]*1.9; op=np.clip((YY+.5)/1.2,0,1); Z=op*(.17*np.exp(-d/.16)+.05*np.exp(-d/.5))+.012*np.sin(YY*3+X*4)
        V=np.stack([sg*X,YY,Z],-1).reshape(-1,3); o=K.mesh('half',V,[(a*nx+b,a*nx+b+1,(a+1)*nx+b+1,(a+1)*nx+b) for a in range(ny-1) for b in range(nx-1)],bpy.data.materials['strip'],180); a=o.data.attributes.new('uvp','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.stack([np.clip(.78+sg*X*.62,0,F.PW),np.clip((YY+1.9)*.47,0,F.PH),0*X],-1).astype('f4').ravel()); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.010
        ST[sg]=lambda y,k=.085,sg=sg:np.array([sg*(half(y)+k),y,float(np.clip((y+.5)/1.2,0,1)*(.17*exp(-k/.16)+.05*exp(-k/.5)))+.016])
    red=ll.mat(K,'redt',col=(.86,.075,.06),a=(9.,9.,9.),b=(5.,-5.,3.),tone=1.,em=.55)
    ys=[-1.25,-1.05,-.85,-.65,-.45,-.25,-.05,.13]; P=[]
    for n,y in enumerate(ys): P.append(ST[-1 if n%2 else 1](y))
    for n in range(len(P)-1):
        a,b=P[n],P[n+1]; m=(a+b)/2+np.array([0,0,.012]); K.tube('st',[tuple(a+(0,0,-.03)),tuple(a),tuple(m),tuple(b),tuple(b+(0,0,-.03))],.0125,red)
        q=K.mesh('hole',[(P[n][0]+.024*cos(t),P[n][1]+.024*sin(t),P[n][2]-.010) for t in np.linspace(0,2*pi,17)[:-1]],[tuple(range(16))],ll.mat(K,'hol',col=(.02,.02,.02),tone=.01),180)
    SP=F.SP; SP.sc=1.02; gl=ll.mat(K,'gleam',col=(1.,.95,.85),em=2.5,tone=1.); SP.pitch=-.32; SP.show(True); loc=np.array([.03,.50,.47]); fw=np.array([-.20 if v!=1 else .20,-1.,.16]); u=np.array([0,.14,1.]); g=lambda sg,y,k:ST[sg](y,k)-np.array([0,0,.012])
    h1,h2=np.array([.20,.02,.86]),np.array([-.05,-.10,.66])   # the two front feet have the thread
    tips=[h1,g(1,.16,.20),g(1,.62,.26),g(1,1.05,.16),h2,g(-1,.20,.18),g(-1,.66,.26),g(-1,1.08,.16)]
    SP.pose(loc,fw,u,tips,lift=.40,knee=[-.10,.02,.05,0,-.16,.02,.05,0])
    K.tube('pull',[tuple(P[-1]+(0,0,-.02)),tuple(P[-1]),tuple(h2),tuple(h1),(.62,.55,1.32),(1.2,1.0,1.9)],.0125,red)
    K.area('k',(1.5,1.5,2.1),(0,.35,.25),.35,95,(1,1,1)); K.area('f',(-1.7,-1.9,.9),(0,.3,.3),.4,8,(1,1,1)); K.area('low',(.1,-2.3,.35),(0,.5,.4),.25,3.5,(1,1,1))
    def eng(q,path,W_,H_,cap,ca):
        o=ll.load(path); st=dict(ground=(.020,.018,.022),S=7.4,ex=1.55,gam=.80,c1=.74,x0=.55,fill=.10,bloom=.32,bt=.62,wav=.003,vig=.34,ol=.9,olg=1.5); rgb,_,_=ll.draw(o,W_,H_,st); return ll.finish(rgb,W_,H_,q,None,0,st)
    F.engrave=eng; return f
def second_hand(K,F,v=0):
    """the rim going over, and his open hand on its way to it"""
    from clock import C; f=246; F.CAPS[:]=[]
    cams=[((.17,-.42,F.ZW+.335),(-.050,.0,F.ZW+.128),44,.13),((-.24,-.40,F.ZW+.33),(-.030,.0,F.ZW+.120),44,-.14),((.10,-.44,F.ZW+.17),(-.035,.0,F.ZW+.130),44,.12)]; c=cams[v]
    F.camera=lambda q:C(c[0],c[1],c[2],c[3],float(np.linalg.norm(np.array(c[0])-np.array(c[1])))-.05,5.6); K.setframe(F,f)
    for o in K.S.objects:
        if o.type=='LIGHT': o.data.energy*={'win':.30,'win2':0,'bk':.05,'floorb':.20}.get(o.name.split('.')[0],1.)
    K.spot('ck',(-.75,.55,F.ZW+.95),(-.02,0,F.ZW+.12),30,(1.,.90,.80),17,.03,.4); return f
def last_row(K,F,v=0):
    """her, the wrong way up, seeing it"""
    from clock import C; f=(500,500,735)[v]; F.CAPS[:]=[]
    cams=[((.16,.78,.20),(.01,.22,.345),40,.16),((-.18,.74,.30),(.0,.22,.36),38,-.17),((.30,1.02,.22),(.24,.20,.36),33,.13)]; c=cams[v]
    F.camera=lambda q:C(*c); K.setframe(F,f); return f
def grab(K,F,f,dolly=1.,roll=0.,right=0.,up=0.,tr=0.,tu=0.,lens=1.):
    """the film's own camera at frame f, walked in, tipped over and re-aimed. right/up move the camera, tr/tu the aim (shares of its distance)"""
    F.CAPS[:]=[]; c=dict(F.camera(f)); p,t=np.array(c['p'],float),np.array(c['t'],float); D=np.linalg.norm(t-p); d=(t-p)/D; r=np.cross(d,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,d)
    p1=t-d*D*dolly+(r*right+u*up)*D; t1=t+(r*tr+u*tu)*D; c['p'],c['t']=p1,t1; c['roll']=c.get('roll',0)+roll; c['lens']*=lens
    for k in('focus','fd','foc'):
        if c.get(k): c[k]=max(.01,c[k]-D+np.linalg.norm(t1-p1))
    F.camera=(lambda q,c=c:c); old=F.__dict__.setdefault('_cam0',None); K.setframe(F,f); return f
def shots(**k):
    for n,v_ in k.items():
        def fn(K,F,v=0,v_=v_):
            F.camera=F.__dict__.setdefault('_film',F.camera); q=dict(v_[v]); return grab(K,F,q.pop('f'),**q)
        globals()[n]=fn
shots(clearance=[dict(f=752,dolly=.80,roll=.16,tr=-.035,tu=-.035)],
 negative=[dict(f=812,dolly=.80,lens=1.28,roll=.14,tr=-.012,tu=-.020),dict(f=4,dolly=.62,roll=-.12,tr=.05,tu=.02),dict(f=3,dolly=.70,roll=-.12,tr=.0,tu=-.015)],
 fitting=[dict(f=500,dolly=.56,roll=-.12,tr=-.075,tu=-.09),dict(f=846,dolly=.82,roll=-.10,tr=-.02,tu=.0),dict(f=846,dolly=.98,roll=-.07,tr=.02,tu=-.11)],
 overburden=[dict(f=60,dolly=.80,roll=-.18,tu=-.05),dict(f=510,dolly=.72,roll=-.14,tr=.02,tu=-.06),dict(f=334,dolly=.70,roll=.14,tu=.0)],
 night_press_b=[dict(f=619,dolly=1.12,roll=-.10,tu=-.13),dict(f=623,dolly=1.30,roll=-.10,tu=-.12)],
 overburden_b=[dict(f=11,dolly=.78,roll=-.14,tu=-.05),dict(f=14,dolly=.62,roll=.10,tu=.02)],
 backstop_b=[dict(f=36,dolly=.80,roll=-.10,tu=-.10),dict(f=42,dolly=.62,roll=.10,tu=-.06)],
 second_hand_b=[dict(f=224,dolly=.86,roll=-.12,tu=-.09),dict(f=238,dolly=.78,roll=-.12,tu=-.08)],
 night_press_bb=[dict(f=625,dolly=.70,roll=.12,up=.52,tr=-.02,tu=-.155)],
 backstop_bb=[dict(f=47,dolly=.66,roll=-.14,tr=-.045,tu=-.05)],
 second_hand_bb=[dict(f=253,dolly=.70,roll=-.15,tr=.05,tu=-.085)],
 negative_b=[dict(f=7,dolly=.72,roll=-.12,tr=.0,tu=-.015),dict(f=8,dolly=.72,roll=-.12,tr=.0,tu=-.015)],
 second_hand_grab=[dict(f=14,dolly=.78,roll=-.16,tu=-.07),dict(f=70,dolly=.62,roll=.14,tu=-.07)],
 backstop=[dict(f=730,dolly=.62,roll=-.22,tr=-.12,tu=-.04),dict(f=612,dolly=.80,roll=-.18,tr=-.03,tu=-.03),dict(f=616,dolly=.70,roll=.16,tr=-.04,tu=-.05)],
 night_press=[dict(f=216,dolly=.66,roll=-.14,tr=.075,tu=-.21),dict(f=604,dolly=.95,roll=-.14,tu=-.16),dict(f=622,dolly=1.15,roll=-.14,tu=-.20)])
FLIP=('night_shift',)   # the mark is the same both ways round; turned so the corner is clear
if __name__=='__main__':
    if sys.argv[1]=='title': title(*sys.argv[2:5],*[int(q) for q in sys.argv[5:6]],right='right' in sys.argv); sys.exit()
    film,HH,spp,out=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    sys.path[:0]=[HERE,HERE+'/films']; os.environ['NOCAP']='1'; import importlib,kit as K,bpy,cv2
    F=importlib.import_module(film.replace('_grab','').replace('_bb','').replace('_b','')); K.cycles(**getattr(F,'CYC',{})); F.build(K); import comp
    r=K.S.render; r.resolution_x,r.resolution_y,r.resolution_percentage=HH*9//16,HH,100; K.S.cycles.samples=spp; comp.W,comp.H=HH*9//16,HH; os.makedirs('ren_cov',exist_ok=True)
    many=sys.argv[6].split(',') if len(sys.argv)>6 else ['0']      # "0,1,2": several from one build, out.png becomes out_0.png and so on (only for shots that don't change their own lights)
    for q in many:
        f=globals()[film](K,F,int(q)); p=f'ren_cov/{f+100:04d}.exr'; r.filepath=os.path.abspath(p); r.use_motion_blur=False; bpy.ops.render.render(write_still=True); o=comp.frame(F,f,'ren_cov',None); o=o[:,::-1] if film in FLIP else o
        if hasattr(F,'_film'): y,x=np.mgrid[0:HH,0:HH*9//16]/float(HH); q2=np.hypot((x-.281)*1.3,y-.44); o=(o*(1-.62*np.clip((q2-.20)/.42,0,1)**1.3)[...,None]).astype(o.dtype)      # the corners go to near black
        w=out if len(many)==1 else out.replace('.png','_%s.png'%q); cv2.imwrite(w,o[...,::-1]); print('shot',w)

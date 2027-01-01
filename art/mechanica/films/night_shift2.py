"""NIGHT SHIFT II. A boy will not climb a black stairwell. His mother, sewing upstairs under her only bulb, gives him the bulb. He finds her sewing in the dark and brings it back.
Metres. The stair climbs along +y from the street door to a landing at z=ZL; her door is straight ahead at the top, her table just inside it."""
import numpy as np,os
from math import *
from clock import *
NS=17; RI=.182; RU=.262; ZL=NS*RI; Y0=-NS*RU      # steps, rise, run, landing height, foot of the stair
DY=1.25; RY=3.05                                       # door wall, where she sits
SOCK=np.array([.395,.62,ZL+1.78]); PEND=np.array([-.07,RY-.40,ZL+1.52]); TZ=ZL+.73
SHOTS=[('foot',0,84),('up',84,138),('sew',138,210),('hear',210,270),('look',270,318),('box',318,366),('take',366,426),('fit',426,474),('flood',474,540),('run',540,594),('find',594,666),('know',666,714),('fetch',714,774),('give',774,846),('end',846,900)]
CAPS=[]; BLEND=0; SHUT={}
CYC=dict(bounces=5,diffuse=3)
def lit(f):
    """(room bulb, landing bulb)"""
    return (1. if f<396 or f>=812 else 0.),(1. if 456<=f<752 else 0.)
def camera(f):
    s,a,b=shot(SHOTS,f); t=(f-a)/(b-a); w=wob(f)*.004; e=ss(0,1,t)
    if s=='foot': return C((.17+w[0],Y0+.02-.05*t,1.235+w[2]),(.015,Y0-.64,1.085),50,.03,.68,2.8)
    if s=='up': return C((.02+w[0],Y0-1.95+.30*t,1.02+w[2]),(.0,0.,ZL*.60),30,0,0,4.)
    if s=='sew': return C((-.50+.10*t+w[0],RY-1.02,ZL+1.20+w[2]),(.02,RY-.22,ZL+1.02),48,0,.98,3.2)
    if s=='hear': return C((.18-.04*t+w[0],RY-1.06+.05*t,ZL+1.22+w[2]),(.0,RY-.06,ZL+1.205),80,0,.98,2.8)
    if s=='look': return C((-.06+w[0],1.02,ZL+1.82+w[2]),(.02,Y0-.35,.55),30,-.05,0,4.)
    if s=='box': return C((-.26+w[0],RY-1.02,ZL+1.30),(.02,RY-.47,TZ+.17),66,-.05,.70,3.)
    if s=='take': return C((-.46+w[0],RY-1.05,PEND[2]-.20+w[2]),(PEND[0]-.02,PEND[1]+.01,PEND[2]-.06),62,0,.70,3.)
    if s=='fit': return C((-.28+w[0],.02,SOCK[2]-.25+w[2]),(SOCK[0]-.06,SOCK[1]+.02,SOCK[2]-.06),50,.05,.90,3.)
    if s=='flood': return C((.02+w[0],Y0-2.15+.25*t,.78+w[2]),(.0,0.,ZL*.62),27,0,0,4.)
    if s=='run': return C((-.16+w[0],.30,ZL+1.02),(.0,-1.75,ZL*.60+.55),40,.05,2.6,3.2)
    if s=='find': return C((.30+w[0],1.00,ZL+1.10+w[2]),(.0,RY-.15,ZL+1.00),38,0,1.9,3.2)
    if s=='know': return C((.15+w[0],2.16,ZL+1.10+w[2]),(.0,1.40,ZL+1.085),62,0,.77,2.8)
    if s=='fetch': return C((-.28+w[0],.02,SOCK[2]-.25+w[2]),(SOCK[0]-.06,SOCK[1]+.02,SOCK[2]-.06),50,.05,.90,3.)
    if s=='give': return C((.30+w[0],RY-2.02,ZL+1.22+w[2]),(-.07,RY-.30,ZL+1.27),36,0,1.72,3.5)
    return C((.30+w[0],RY-1.12,ZL+1.12+w[2]),(-.03,RY-.16,ZL+1.13),56,0,1.0,3.)
def build(K):
    import bpy
    from cast import Actor,stand,clothmat,eul,rot,BI
    from facekit import faceskin,prep,eyeballs,noeyes
    global HINT,MO,BO,POSE,LR,LL,BR,BL,KK; KK=K
    pl=lambda n,a,b,sc=1.3,ro=.9,bp=.35: K.mat(n,lambda t:(lambda p,q:dict(col=t.mix(t.ramp(t.add(t.mul(q,.7),t.mul(t.noise(p,sc*5,5),.3)),.35,.68),a,b),ro=ro,nor=t.bump(t.add(t.noise(p,22.,5),t.mul(t.noise(p,180.,2),.25)),bp,.004)))(t.pos(True),t.noise(t.pos(True),sc,5)))
    wall=pl('wall',(.085,.095,.088),(.21,.215,.19)); dado=pl('dado',(.030,.048,.046),(.060,.085,.078),2.,.5,.2); tread=pl('tread',(.075,.055,.042),(.17,.125,.090),6.,.6); dirt=pl('dirt',(.05,.045,.040),(.11,.10,.088),4.); rw=pl('rwall',(.16,.115,.085),(.30,.225,.165),1.1); flo=pl('flo',(.065,.042,.028),(.15,.10,.065),5.,.55)
    wood=K.mat('wood',lambda t:(lambda p:dict(col=t.mix(t.noise(t.a('Mapping',{'Vector':p,'Scale':(2.,26.,26.)}).outputs[0],3.,5),(.050,.028,.016),(.17,.100,.055)),ro=.45,nor=t.bump(t.noise(t.a('Mapping',{'Vector':p,'Scale':(2.,40.,40.)}).outputs[0],3.,4),.25,.002)))(t.pos())); iron=K.mat('iron',col=(.030,.030,.032),met=.8,ro=.45); brass=K.gold('brassb',(.52,.36,.16),(.20,.12,.05),.34,age=.5)
    # the stair
    WX=.56
    for i in range(NS): K.box('st',(2*WX,RU+.03,RI),dirt,.004,2,org=(0,(RU+.03)/2,-RI/2)).location=(0,Y0+i*RU,(i+1)*RI-.022); K.box('tr',(2*WX,RU+.045,.026),tread,.008,3,org=(0,(RU+.045)/2-.02,-.013)).location=(0,Y0+i*RU,(i+1)*RI)
    for s in(-1,1):
        K.box('w',(.10,-Y0+3.2,ZL+3.2),wall,0,org=(s*.05,0,0)).location=(s*WX,(Y0-3.2)/2+.6,(ZL+3.)/2)
        K.mesh('dd',[(s*(WX-.006),Y0,-.02),(s*(WX-.006),.0,ZL-.02),(s*(WX-.006),DY,ZL-.02),(s*(WX-.006),DY,ZL+1.02),(s*(WX-.006),.0,ZL+1.02),(s*(WX-.006),Y0,1.02),(s*(WX-.006),Y0-3.,1.02),(s*(WX-.006),Y0-3.,-.02)],[(0,1,4,5),(1,2,3,4),(0,5,6,7)],dado)
        K.tube('ln',[(s*(WX-.008),Y0-3.,1.03),(s*(WX-.008),Y0,1.03),(s*(WX-.008),0,ZL+1.03),(s*(WX-.008),DY,ZL+1.03)],.007,iron)
    K.tube('rail',[(-WX+.065,Y0-.15,.93),(-WX+.065,0,ZL+.90),(-WX+.065,.5,ZL+.90)],.021,wood)
    for y in np.linspace(Y0+.2,.1,6): z=.93+(y-Y0+.15)/(-Y0+.15)*(ZL-.03); K.tube('rb',[(-WX,y,z-.07),(-WX+.065,y,z-.07),(-WX+.065,y,z-.01)],.007,iron)
    K.box('lfl',(2*WX,DY+.1,.1),tread,.004,2,org=(0,(DY+.1)/2,-.05)).location=(0,0,ZL); K.box('gfl',(2*WX,3.4,.1),dirt,0,org=(0,-1.7,-.05)).location=(0,Y0+.02,0)
    K.box('soff',(2*WX,6.2,.1),wall,0).location=(0,-2.,ZL+2.62); K.box('soff2',(2*WX,3.6,.1),wall,0).location=(0,Y0-1.4,3.2)
    # the street door behind him: glass with a cold street in it
    K.box('sdl',(.16,.06,3.2),wood,.004,2).location=(-.48,Y0-3.05,1.6); K.box('sdr',(.16,.06,3.2),wood,.004,2).location=(.48,Y0-3.05,1.6); K.box('sdm',(.9,.06,.9),wood,.006,2).location=(0,Y0-3.05,.45); K.box('sdt',(.9,.06,.95),wood,.006,2).location=(0,Y0-3.05,2.75)
    K.box('sg',(.82,.01,1.4),K.emit('sg',(.30,.46,.72),.55),0).location=(0,Y0-3.10,1.58); [setattr(K.box('mu',(.02,.03,1.4),wood,0),'location',(x,Y0-3.06,1.58)) for x in(0,)]; K.box('mu2',(.82,.03,.02),wood,0).location=(0,Y0-3.06,1.6)
    # wall with her door, standing open into the room
    DW=.41; K.box('dwl',(WX-DW+1.2,.10,2.7),wall,0,org=(-(WX-DW+1.2)/2,0,1.35)).location=(-DW,DY+.05,ZL); K.box('dwr',(WX-DW+1.2,.10,2.7),wall,0,org=((WX-DW+1.2)/2,0,1.35)).location=(DW,DY+.05,ZL); K.box('dwt',(2*DW,.10,.62),wall,0).location=(0,DY+.05,ZL+2.36)
    for s in(-1,1): K.box('jm',(.05,.15,2.07),wood,.004,2,org=(0,0,1.035)).location=(s*(DW-.01),DY+.05,ZL)
    K.box('jt',(2*DW+.06,.15,.05),wood,.004,2).location=(0,DY+.05,ZL+2.07); d=K.box('door',(.80,.04,2.03),wood,.005,2,org=(-.40,0,1.015)); d.location=(DW-.03,DY+.11,ZL+.005); d.rotation_euler=(0,0,radians(-97))
    K.box('num',(.07,.006,.09),brass,.002).location=(-.0,-9,0)
    # her room
    K.box('rfl',(3.4,3.9,.1),flo,0,org=(0,1.95,-.05)).location=(0,DY+.1,ZL); K.box('rce',(3.4,3.9,.1),rw,0,org=(0,1.95,.05)).location=(0,DY+.1,ZL+2.5)
    K.box('rb',(3.4,.1,2.6),rw,0,org=(0,0,1.3)).location=(0,DY+3.3,ZL); K.box('rr',(.1,3.6,2.6),rw,0,org=(0,1.8,1.3)).location=(1.35,DY+.1,ZL)
    for y,l in((DY+.1,1.0),(DY+2.35,1.25)): K.box('rlw',(.1,l,2.6),rw,0,org=(0,l/2,1.3)).location=(-1.45,y,ZL)
    K.box('wls',(.1,1.3,.85),rw,0,org=(0,.65,.425)).location=(-1.45,DY+1.08,ZL); K.box('wlt',(.1,1.3,.55),rw,0,org=(0,.65,.275)).location=(-1.45,DY+1.08,ZL+2.05)
    for z in(.86,1.45,2.05): K.box('wf',(.05,1.3,.045),wood,.004,2).location=(-1.43,DY+1.72,ZL+z)
    for y in(1.10,1.72,2.34): K.box('wf',(.05,.045,1.2),wood,.004,2).location=(-1.43,DY+y,ZL+1.45)
    # table, chair, the coats
    K.box('tt',(1.16,.58,.035),wood,.006,3).location=(0,RY-.46,TZ-.0175)
    for x in(-.53,.53):
        for y in(-.70,-.22): K.box('tl',(.05,.05,.70),wood,.006,2,org=(0,0,.35)).location=(x,RY+y,ZL)
    for y in(-.70,-.22): K.box('ta',(1.06,.022,.08),wood,.003).location=(0,RY+y,TZ-.075)
    K.box('cs',(.42,.42,.035),wood,.008,3).location=(0,RY+.10,ZL+.44); K.box('cb',(.42,.03,.36),wood,.01,3).location=(0,RY+.33,ZL+.78)
    for x in(-.18,.18):
        for y in(-.08,.32): K.box('cl',(.036,.036,.44 if y<0 else .96),wood,.005,2,org=(0,0,.22 if y<0 else .48)).location=(x,RY+y,ZL)
    K.box('hs',(.38,.34,.035),wood,.008,3).location=(-.43,RY-.07,ZL+.42); [setattr(K.box('hl',(.034,.034,.42),wood,.005,2,org=(0,0,.21)),'location',(-.43+x,RY-.07+y,ZL)) for x in(-.16,.16) for y in(-.14,.14)]
    rg=np.random.default_rng(3); cols=[((.030,.040,.060),(.055,.072,.10)),((.10,.050,.028),(.17,.090,.050)),((.055,.058,.050),(.10,.105,.090)),((.032,.028,.030),(.065,.056,.058)),((.13,.10,.065),(.21,.165,.11))]
    wool=[K.mat('wool%d'%i,lambda t,a=a,b=b:(lambda p:dict(col=t.mix(t.noise(p,30.,5),a,b),ro=.95,sh=.35,sr=.5,nor=t.bump(t.add(t.noise(p,420.,3),t.mul(t.noise(p,26.,4),1.4)),.5,.003)))(t.pos())) for i,(a,b) in enumerate(cols)]
    def fold(x,y,z,i,wx=.40,wy=.30,h=.058,an=0.):
        n,m=40,30; V=[]; u=np.linspace(-1,1,n); v=np.linspace(-1,1,m); ph=rg.uniform(0,6,6)
        for top in(1,0):
            for b in v:
                for a in u:
                    e=(1-abs(a)**7)**.5*(1-abs(b)**7)**.5; q=.006*sin(a*5+ph[0])*cos(b*4+ph[1])+.004*sin(a*11+ph[2]+b*6); V.append((a*wx/2*(1+.03*sin(b*3+ph[3])),b*wy/2*(1+.04*sin(a*3+ph[4])),(h*(.5+.5*e)+q*e) if top else h*(.5-.5*e)))
        N=n*m; F_=[(j*n+i_,j*n+i_+1,(j+1)*n+i_+1,(j+1)*n+i_) for j in range(m-1) for i_ in range(n-1)]; F_+=[tuple(N+q for q in f_[::-1]) for f_ in F_]; o=K.mesh('coat',V,F_,wool[i],60); o.location=(x,y,z); o.rotation_euler=(0,0,an); return o
    z=TZ
    for k in range(7): fold(.385+rg.normal()*.008,RY-.50+rg.normal()*.01,z,[0,1,2,3,0,4,2][k],an=rg.normal()*.05); z+=.050
    z=ZL
    for k in range(9): fold(-.86+rg.normal()*.012,RY-.10+rg.normal()*.014,z,[3,1,0,2,4,0,3,1,2][k],.46,.36,.066,an=1.57+rg.normal()*.06); z+=.057
    # the one in her hands, lying over the table's edge into her lap
    n,m=64,54; V=[]
    for j in range(m):
        s=j/(m-1)*.74
        for i in range(n):
            x=(i/(n-1)-.5)*.50; 
            if s<.30: y,zc=RY-.48+s,TZ+.008
            elif s<.36: q=(s-.30)/.06*pi/2; y,zc=RY-.18+.030*sin(q),TZ+.008-.030*(1-cos(q))
            else: y,zc=RY-.150+.16*(s-.36),TZ-.022-.34*(s-.36)
            d=min(1,.25+s*1.6); V.append((x+.010*sin(s*14+x*6),y+.006*sin(x*30+s*5)*d,zc+(.011*sin(x*19+s*9+1)+.006*sin(x*43-s*21))*d+.010*exp(-((x-.02)/.07)**2-((s-.20)/.06)**2)*2))
    o=K.mesh('work',V,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(m-1) for i in range(n-1)],wool[1],180); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.007
    K.lathe('spool',[(0,0),(.016,0),(.016,.004),(.010,.006),(.010,.032),(.016,.034),(.016,.038),(0,.038)],wood,32,.0).location=(-.20,RY-.56,TZ); K.lathe('thr',[(0,.007),(.0145,.008),(.0145,.030),(0,.031)],K.mat('thr',col=(.60,.55,.46),ro=.8),32,0).location=(-.20,RY-.56,TZ)
    global NDL,THR; st_=K.mat('steel',col=(.75,.75,.78),met=1.,ro=.16); NDL=K.tube('ndl',[(0,0,0),(0,0,.046)],.00075,st_,res=3); NDL.rotation_mode='QUATERNION'; THR=K.tube('thrd',[(0,0,k*.01) for k in range(24)],.00075,K.mat('thrm',col=(.80,.76,.66),ro=.7),res=2)
    card=pl('card',(.33,.24,.15),(.47,.35,.23),9.,.85,.2)
    for nm,sz,lc in(('b0',(.062,.002,.105),(0,-.031,.0)),('b1',(.062,.002,.105),(0,.031,.0)),('b2',(.002,.062,.105),(-.031,0,0)),('b3',(.002,.062,.105),(.031,0,0)),('b4',(.062,.040,.002),(0,-.045,.055))): q=K.box('bx'+nm,sz,card,.0005,1); q.location=lc; q.parent=globals().setdefault('BOX',__import__('bpy').data.objects.new('BOX',None)) if 'BOX' in globals() else globals().setdefault('BOX',bpy.data.objects.new('BOX',None))
    ink=K.mat('ink',col=(.045,.035,.030),ro=.8); a_=np.linspace(-.5*pi-.45+2*pi,-.5*pi+.45,40)[::-1]; sh=[(.0175*cos(q),.012+.0175*sin(q)) for q in np.linspace(-.30*pi,1.30*pi,36)]+[(-.0075,-.016),(-.0075,-.030),(.0075,-.030),(.0075,-.016)]; [setattr(K.mesh('bxi',[(x,sy,z) for x,z in sh],[tuple(range(len(sh)))],ink),'parent',BOX) for sy in(-.0325,.0325)]
    K.COL.objects.link(BOX) if BOX.name not in K.COL.objects else None
    # sockets, flex, and one bulb in two places
    K.tube('flex',[tuple(PEND+(0,0,.05)),tuple(PEND+(.004,0,.5)),tuple(PEND+(0,0,1.0))],.0050,K.mat('cord',col=(.50,.40,.27),ro=.9))
    for P in(PEND,): K.lathe('so',[(0,.062),(.010,.060),(.020,.048),(.022,.004),(.017,0),(.017,.020),(0,.020)],K.mat('bak',col=(.42,.30,.15),met=.9,ro=.38),48,.002).location=P
    K.lathe('rose',[(0,0),(.050,0),(.050,.010),(.034,.022),(.028,.050),(.020,.052),(.020,.024),(0,.024)],K.mat('por',col=(.55,.52,.46),ro=.25,coat=.5),64,.003); R=bpy.data.objects['rose']; R.location=(SOCK[0],SOCK[1],SOCK[2]+.052); R.rotation_euler=(pi,0,0); K.tube('arm',[(.56,SOCK[1],SOCK[2]+.055),(SOCK[0],SOCK[1],SOCK[2]+.055)],.011,iron)
    em=K.emit('hotR',(1.,.66,.34),7.); em2=K.emit('hotL',(1.,.66,.34),7.); dead=K.mat('dead',col=(.50,.44,.36),ro=.06,coat=1.,cr=.02); cap=K.mat('cap',col=(.55,.50,.42),met=1.,ro=.30)
    def bulb(nm,m):
        e=bpy.data.objects.new(nm,None); K.COL.objects.link(e); g=K.lathe(nm+'g',[(0,-.108),(.014,-.106),(.026,-.096),(.0305,-.080),(.030,-.066),(.022,-.046),(.0145,-.030),(.0135,-.022)],m,48,.006,180); c=K.lathe(nm+'c',[(.0138,-.024),(.0138,-.018),(.0128,-.016),(.0138,-.013),(.0128,-.010),(.0138,-.007),(.0128,-.004),(.010,.002),(0,.004)],cap,40,0); g.parent=c.parent=e; g.visible_shadow=False; return e,g
    BR=bulb('bulbR',em); BL=bulb('bulbL',em2); BR+=(em,dead); BL+=(em2,dead)
    LR=K.point('LR',tuple(PEND+(0,0,-.075)),60.,(1.,.62,.30),.030); LL=K.point('LL',tuple(SOCK+(0,0,-.075)),36.,(1.,.62,.30),.030)
    for l in(LR,LL): l.visible_camera=False
    K.area('moon',(-3.1,DY+1.0,ZL+3.0),(.1,RY-.4,ZL+.9),.8,70,(.42,.58,1.)); K.area('street',(0,Y0-2.9,1.7),(0,Y0,1.0),.7,12,(.45,.62,1.),sy=1.3)
    HINT=K.area('hint',(.10,Y0+1.5,1.95),(0,Y0-.6,1.08),.34,2.4,(1.,.62,.32))
    global MK,TK,FK,GK; GK=K.area('gk',(.02,RY-.85,ZL+1.42),(-.36,RY-.25,ZL+1.56),.12,0.,(1.,.64,.34)); TK=K.area('tk',(-1.1,RY-1.1,ZL+1.95),(.0,RY-.3,ZL+1.15),.35,0.,(.42,.58,1.)); FK=K.area('fk',(-.45,-.35,ZL+2.0),tuple(SOCK),.35,0.,(.42,.58,1.)); MK=K.area('mk',(-.75,2.35,ZL+1.75),(0,1.42,ZL+1.05),.30,0.,(.46,.60,1.))
    K.area('spill',(0,Y0-1.0,2.9),(0,Y0-.5,.9),.5,1.4,(.40,.55,.95)); K.world(lambda t,x,y,z:((.0035,.0045,.0075,1),(.0035,.0045,.0075,1)))
    # people
    hm=K.mat('coil',col=(.016,.011,.009),ro=.40); gm=K.mat('coilg',col=(.20,.18,.16),ro=.45); wl=clothmat(K,'wl',(.17,.060,.042),(.27,.10,.068),.95,.25); hd=clothmat(K,'hd',(.13,.155,.19),(.21,.245,.29),.95,.25); sk=clothmat(K,'sk',(.045,.048,.060),(.080,.085,.10)); jn=clothmat(K,'jn',(.045,.055,.080),(.085,.10,.14)); lea=K.mat('lea',lambda t:dict(col=(.045,.030,.022),ro=.5,nor=t.bump(t.noise(t.pos(),90.,4),.3,.002)))
    still=lambda b:stand(b,0,0,0,0,w=.1)
    MO=Actor(K,'mother',1.66,'brown',still,iris=(.07,.034,.015),brow=(.016,.011,.009)); MO.skin=faceskin(K,'mskin','brown',age=.85); MO.b.dq=True; MO.garment('shirt',wl,ease=.022,smooth=30,hem=.03,sleeve=.90,stiff=3.); MO.collar(wl,h=.010,flare=.0,thick=.0025); MO.garment('pants',sk,ease=.030,leg=.95,top=.08); MO.belt(sk); MO.boots(lea,shaft=.35); MO.b.browlen=.5; MO.b.browfine=1; MO.body(sub=2,more=noeyes); prep(MO); eyeballs(MO,(.075,.036,.016))
    b=MO.b; u=b.H/1.7; hc=b.h[BI['head']]; top=b.v0[:,2].max(); MO.coils(hm,N=36000,L=.006,r=.0010,line=-.022,wire=.00013,seed=2,puffs=[((0,hc[1]+.060*u,top+.012*u),.066*u)]); MO.coils(gm,N=1500,L=.009,r=.0010,line=-.022,wire=.00015,seed=9)
    BO=Actor(K,'boy',1.28,'brown',still,iris=(.055,.026,.011),brow=(.012,.009,.007)); BO.skin=faceskin(K,'bskin',((.17,.082,.048),(.28,.145,.088)),age=.05); BO.b.dq=True; BO.garment('shirt',hd,ease=.026,smooth=30,hem=.04,sleeve=1.0,stiff=3.); BO.collar(hd,h=.026,flare=.10,fall=.3); BO.garment('pants',jn,ease=.024,leg=.95,top=.08); BO.belt(jn); BO.boots(lea,shaft=.35); BO.b.browlen=.6; BO.b.browfine=1; BO.body(sub=2,more=noeyes); prep(BO); eyeballs(BO,(.055,.026,.011)); BO.coils(hm,N=36000,L=.011,r=.0013,line=-.030,wire=.00012,seed=5)
    # a satchel strap would read as school; he has nothing but the climb
def seat(b,x,y,z0,face,lean,hz=.47,spread=.11,fwd=.40):
    from figure import rot,eul,BI; import dress as D
    R=rot((0,0,1),radians(face)); b.reset((0,0,0),R); b.fk(); hip=(b.j('upperleg01.L')+b.j('upperleg01.R'))/2; b.loc=np.array([x,y,z0+hz+.085])-hip; b.set(spine05=(lean*.25,0,0),spine04=(lean*.2,0,0),spine03=(lean*.3,0,0),spine02=(lean*.25,0,0)); b.fk(); fw=R@np.array([0,-1.,0]); sd=R@np.array([1.,0,0]); an=b.h[BI['foot.L']][2]+D.SOLE*b.H/1.7; o=np.array([x,y,z0])
    for k,s in(('L',1),('R',-1)): b.leg(k,o+fw*fwd+sd*s*spread+[0,0,an],pole=fw*.8+sd*s*.2+np.array([0,0,.6]),foot=R@eul(0,0,s*6))
    return b
def head(b,p,y,r=0.,ex=0.,ez=0.):
    from figure import eul,BI
    b.set(neck01=(p*.25,r*.2,y*.25),neck02=(p*.25,r*.3,y*.25),head=(p*.5,r*.5,y*.5)); b.R[BI['eye.L']]=eul(ex,0,ez); b.R[BI['eye.R']]=eul(ex,0,ez); b.fk()
def grip(b,k,c,ax,pole,side=1.,r=.032):
    """hand round a bulb whose neck is at c, fingers pointing along ax"""
    b.arm(k,c-np.array(ax)*.118-np.array(side)*.034,pole,hand=(tuple(side),tuple(ax))); b.curl(k,(38,40,42,46),spread=4,thumb=(26,-18,16)); b.fk()
SMILE=dict(browInnerUp=1.,browOuterUp=.15,mouthSmile=.34,cheekSquint=.28,eyeSquint=.04,jawOpen=.085,mouthStretch=.12,mouthShrugLower=.10)
def mom(b,s,t):
    if s in('look',): from cast import stand; stand(b,-.0,.9,ZL,0); return 'hide'
    if s in('take','fit'):
        from cast import stand
        P=PEND if s=='take' else SOCK; c=P+(0,0,-.040)
        if s=='take': stand(b,PEND[0]+.02,RY+.02-.0,ZL,0,w=.10,lean=10); head(b,-16,4,0,-8,0); grip(b,'R',c,(0,-.45,.9),(-.6,.5,-.5),(.25,-.95,-.35)) if 0 else b.arm('R',c+(-.045,.085,-.055),(-.7,.5,-.5),hand=((.55,-.80,.0),(.25,.0,.97)))
        else: stand(b,SOCK[0]-.40,SOCK[1]+.13,ZL,62,w=.10,lean=3); head(b,-20,-6,0,-8,0); b.arm('R',c+(-.085,.020,-.060),(-.5,.6,-.6),hand=((.95,-.25,.1),(.15,.10,.98)))
        b.curl('R',(34,38,42,46),spread=4,thumb=(24,-20,14)); b.fw=dict(browDown=.25,eyeSquint=.30,mouthPress=.45,browInnerUp=.25); return
    seat(b,0,RY+.07,ZL,0,13)
    nd=np.array([.015,RY-.335,TZ+.062]); 
    b.arm('L',nd+(.115,.085,.022),(.8,.3,-.5),hand=((-.25,.15,-.95),(-.80,-.55,-.18))); b.curl('L',(24,30,36,42),spread=3,thumb=(18,-14,16))
    b.arm('R',nd+(-.120,.080,.034),(-.8,.3,-.5),hand=((.30,.20,-.92),(.82,-.50,-.22))); b.curl('R',(44,46,50,54),spread=2,thumb=(28,-16,22))
    if s=='sew': head(b,26,0,0,10,0); b.fw=dict(browDown=.40,eyeSquint=.28,mouthPress=.40,eyeLookDown=.4)
    elif s=='hear': head(b,-2,-2,0,2,0); b.fw=dict(browInnerUp=.95,eyeWide=.35,jawOpen=.14,mouthStretch=.25,browOuterUp=.2)
    elif s=='box': head(b,18,0,0,8,0); b.arm('R',np.array([.02,RY-.40,TZ+.16]),(-.8,.3,-.5),hand=((.75,-.45,-.35),(.45,-.25,.85))); b.curl('R',(34,38,42,46),thumb=(24,-14,18))
    elif s=='find': head(b,20,-6,0,-6,0); b.fw=dict(browDown=.45,eyeSquint=.45,mouthPress=.5,browInnerUp=.3)
    elif s in('give','end'): head(b,-10,-12,0,-6,-8) if s=='give' else head(b,-14,-20,0,-8,-10); b.fw=dict(SMILE)
def kid(b,s,t):
    from cast import stand
    from figure import eul,rot
    b.fw={}
    if s in('foot','up','look','flood'):
        stand(b,0,Y0-.62,0,180,w=.085); 
        if s=='foot': head(b,-16,0,0,-10,0); b.fw=dict(browInnerUp=1.,eyeWide=.75,jawOpen=.16,mouthStretch=.35,mouthFrown=.15)
        elif s=='flood': head(b,-18,0)
        else: head(b,-14,0)
        return
    if s=='run':
        k=9; y=Y0+k*RU+.10; z=k*RI; stand(b,0,y,z,180,w=.07,lean=16); an=b.h[__import__('figure').BI['foot.L']][2]+.02; fw=np.array([0,1.,0])
        b.leg('L',np.array([-.075,Y0+(k+1)*RU+.13,(k+2)*RI+an]),pole=(0,1,.3),foot=eul(0,0,180)); b.leg('R',np.array([.075,Y0+(k-1)*RU+.16,k*RI+an+.02]),pole=(0,1,.2),foot=eul(0,0,180)@eul(24,0,0)) ; head(b,-10,0,0,-6,0)
        b.arm('R',b.j('upperarm01.R')+(.05,.26,-.20),(.4,-.6,-.8),hand=((-1,0,.2),(0,.7,.7))); b.arm('L',b.j('upperarm01.L')+(-.06,-.16,-.30),(-.4,-.6,-.3),hand=((1,0,0),(0,-.2,-1))); [b.curl(q,(60,70,70,70),thumb=(30,-10,30)) for q in 'LR']
        b.fw=dict(browInnerUp=.7,eyeWide=.35,jawOpen=.22,mouthSmile=.45,cheekSquint=.2); return
    if s in('find','know'):
        stand(b,0,1.42 if s=='know' else 1.20,ZL,180,w=.085); head(b,-7 if s=='know' else 0,2,0,-12,2); b.fw=dict(browInnerUp=1.,browOuterUp=.10,mouthFrown=.60,mouthPress=.15,mouthShrugLower=.55,eyeWide=.18) if s=='know' else {}; return
    if s=='fetch':
        stand(b,SOCK[0]-.32,SOCK[1]+.13,ZL+.44,62,w=.085,lean=3); head(b,-14,-4,0,-8,0); c=SOCK+(0,0,-.040); b.arm('R',c+(-.072,.018,-.052),(-.5,.6,-.6),hand=((.95,-.25,.1),(.15,.10,.98))); b.curl('R',(34,38,42,46),spread=4,thumb=(24,-20,14)); b.fw=dict(browInnerUp=.45,mouthPress=.45,browDown=.15); return
    # on the chair beside the table, lighting her hands
    stand(b,-.400,RY-.10,ZL+.44,48,w=.08,lean=10); head(b,8,-8,0,8,-6) if s=='give' else head(b,20,-14,0,10,-8); c=PEND+(0,0,-.040); b.arm('L',c+(-.050,.000,-.070),(-.2,-.3,-.9),hand=((.80,.10,.05),(.35,.05,.93))); b.curl('L',(30,34,38,42),spread=4,thumb=(24,-20,14)); b.fw=dict(browInnerUp=.55,mouthSmile=.42,cheekSquint=.40,eyeSquint=.10)
def pose(K,f):
    from facekit import drive,setballs
    s,a,b_=shot(SHOTS,f); t=(f-a)/(b_-a); r,l=lit(f)
    vm=s in('sew','hear','box','take','fit','find','give','end'); vb=s in('foot','up','look','flood','run','find','know','fetch','give','end')
    mom(MO.b,s,t); MO.pose(); drive(MO); MO.show(vm); setballs(MO,vm); kid(BO.b,s,t); BO.pose(); drive(BO); BO.show(vb); setballs(BO,vb)
    who=dict(foot=BO,hear=MO,know=BO,end=MO,give=MO,sew=MO).get(s)
    if who: K.CD.dof.focus_distance=float(np.linalg.norm((who.b.j('eye.L')+who.b.j('eye.R'))/2-camera(f)['p'])-.012*who.b.H/1.7)
    GK.data.energy=1.5 if s=='give' else 0.
    LR.data.energy=17*r*(2.2 if s in('up','foot') else .30 if s=='take' else .62 if s=='hear' else .8 if s=='end' else 1.); LL.data.energy=52*l*(5. if s=='flood' else 2.2 if s=='run' else .16 if s=='fetch' else .18 if s=='fit' else .30 if s=='find' else 1.2); MK.data.energy=15. if s=='know' else 0.; TK.data.energy=3. if s=='take' else 5. if s=='find' else 0.; FK.data.energy=1.6 if s in('fit','fetch') else 0.; HINT.data.energy=11. if s=='foot' else 26.*l if s=='flood' else 0.
    inroom=f<424 or f>=800; inland=474-14<=f<770
    for (e,g,hot,dd),on,vis,P in((BR,r,inroom,PEND),(BL,l,inland,SOCK)):
        e.location=P; g.data.materials[0]=hot if on else dd
        for o in e.children: o.hide_render=not vis
    BOX.location=(.030,RY-.52,TZ+.215); BOX.rotation_euler=(radians(150),radians(-10),radians(-14)); [setattr(o,'hide_render',s!='box') for o in BOX.children]; needle(K,s,f)
def air(f,x):
    r_,l=lit(f); x.fog(.010,.04,0,14,.8,1.1,(.03,.02),(.004,.006,.010),(.030,.042,.065),(0,-1.,-.2),5)
    if r_ and x.s in('up',): x.glow(tuple(PEND+(0,0,-.07)),.05,tuple(np.array([1.,.60,.27])*(.22 if x.s=='up' else .010)*r_),14)
    if l and x.s in('flood','run'): x.glow(tuple(SOCK+(0,0,-.07)),.05,tuple(np.array([1.,.60,.27])*.40*l),14)
    r=np.random.default_rng(5); n=700; a,b=((-.5,Y0-3.,0),(.5,1.2,ZL+2.4)) if x.s in('foot','up','flood','run','look','fit','fetch') else ((-1.4,1.3,ZL),(1.3,4.4,ZL+2.4)); p=r.uniform(a,b,(n,3)); v=r.normal(0,.0006,(n,3)); q=p+v*f; x.dust(q,q-v,np.tile([.95,.80,.62],(n,1))*r.uniform(.01,.10,(n,1))*(.25+.75*max(r_,l)),np.full(n,.0009),x.c['foc'],.006,.02,.12)
def needle(K,s,f):
    from mathutils import Vector
    on=s in('sew','hear','find','give','end'); NDL.hide_render=THR.hide_render=not on
    if not on: return
    b=MO.b; p=(b.tip('R',1)+b.tip('R',2))/2; q=np.array([.015,RY-.350,TZ+.020]); d=q-p; d/=np.linalg.norm(d); NDL.location=p-d*.016; NDL.rotation_quaternion=Vector(d).to_track_quat('Z','Y'); e=p-d*.016; g=q+(-.03,.02,0.); u=np.linspace(0,1,24); P=np.outer((1-u)**2,e)+np.outer(2*u*(1-u),(e+g)/2+np.array([-.05,.01,.045]))+np.outer(u*u,g); THR.data.splines[0].points.foreach_set('co',np.c_[P,np.ones(24)].astype('f4').ravel()); THR.data.update_tag()
def look(f,x):
    return dict(ex=1.55,bloom=.34,thr=1.0,tint=(1.,.80,.60),ca=.0008,streak=.0,sharp=.14)

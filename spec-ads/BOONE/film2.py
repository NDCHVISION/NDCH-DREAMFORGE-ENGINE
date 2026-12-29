"""BOONE v2, "Still on the clock": he works, he drinks, he earns the last line. 12 poses a second.
python3 film2.py out_dir width samples "i,j,k"      (or a-b)"""
import os; os.environ.pop('BOONE_ALT',None)
import film as F0, bpy,sys,time,math,json; import numpy as np, char, dock; from mathutils import Vector,Euler,Matrix,Quaternion; from film import K,blink,wob
from sdf import *; from char import part,empty; from dock import bx,text
CUT=dict(haul=0,tab=6.25,sip=7.75,first=12.5,last=14.5,next=15.75); END=20.5; N=int(END*12); HORN=10.05
A=json.load(open('vo/v2.json')) if os.path.exists('vo/v2.json') else dict(at={},lips={})
def lips(t):
    for n,s in A['at'].items():
        L=A['lips'][n]; i=(t-s)*12+.5
        if 0<=i<len(L['env']): return min(1,max(0,(L['env'][int(i)]-.16)*1.5)),(L['hi'][int(i)]-.30)*2.2
    return 0,0
def dup(e,name,loc,col):
    M={}; 
    def cp(o,par):
        n=o.copy(); col.objects.link(n); n.parent=par; M[o]=n
        for c in o.children: cp(c,n)
        return n
    r=cp(e,None); r.name=name; r.location=loc; return r
class Film(F0.Film):
    def __init__(s):
        super().__init__(); D,R=s.D,s.R; col=bpy.data.collections['DOCK']; char.COL=col; M=D['M']
        D['cc1']=[o for o in D['cart'].children if o.name=='cc1'][0]
        fg=lambda p: clay(p,smin(cap(p,(0,-.20,.10),(.0,-.45,.125),.052),cap(p,(0,-.45,.125),(0,-.63,.095),.045),.03),5,.6,14)
        s.fin=part('fingerB',fg,(-.09,-.72,.0),(.09,-.12,.22),R['M']['skin'],R['fiL'],step=.0095)
        D['joint']=bx('joint',(0,-1.375,.014),(1.0,.035,.022),M['steel'],None,41,.4,.012,.012)
        D['can2']=dup(D['can'],'CAN2',(0,0,0),col)
        D['far']=[dup(D['stack'],'S%d'%i,l,col) for i,l in enumerate([(-1.50,.35,0),(1.62,.55,0),(-1.35,-1.0,0)])]
        tops=lambda e:[o for o in e.children if o.type=='EMPTY'][::-1]; a,b=tops(D['far'][2])+tops(D['far'][0]),tops(D['far'][1])+tops(D['stackR']); D['freight']=[x for p in zip(a,b) for x in p][:10]
        D['carry']=dup(D['cc1'],'CARRY',(0,0,-9),col); D['fly']=dup(D['cc1'],'FLY',(0,0,-9),col)
        # dispatch counter: a flip board bolted over the bay
        c=D['cnt']=empty('COUNTER',None,(.02,3.02,4.62)); bx('cbox',(0,0,0),(.86,.07,.36),M['steel'],c,42,.5,.03,.02); bx('cin',(0,-.062,0),(.77,.02,.27),M['stencil'],c,43,0,.01,.01)
        for q in(-1,1): bx('cst',(q*.55,0,.75),(.02,.02,.42),M['steel'],c,44,0,.005,.01)
        D['num']={k:text('n'+k,k,.50,M['cream'],c,(0,-.092,-.005),ext=.005,track=1.06) for k in ['%02d/12'%q for q in range(13)]}
        for x in(-.52,-.22,.22,.52): pass
        bx('split',(0,-.10,-.0),(.77,.004,.006),M['stencil'],c,45,0,.002,.004)
    def count(s,k):
        for q,o in s.D['num'].items(): o.hide_render=o.hide_viewport=q!=k
    def drink(s,t,U,j,hd,C,mo,roll=0,d0=(.55,-.74,.05),mth=(.05,-.82,-.44)):
        """can rim on the lip: returns fist and can transforms. U: 0 lowered, 1 tipped"""
        R=s.R; char.pose(R,dict(s.base,**{**j,'jaw':mo},**C,head=hd,handL=((.62,-.68,1.6),(0,0,0))))
        m=R['head'].matrix_world@Vector(mth); dr=Vector((d0[0],d0[1],d0[2]+.34*U)).normalized()
        q=(-dr).to_track_quat('Z','Y')@Quaternion((0,0,1),F0.SPIN+roll); c0=m+dr*.685; w=min(1,max(0,(U-.26)/.60)); w=w*w*(3-2*w)
        q0=Euler((-.10,.10,.10)).to_quaternion(); p0=Vector((.60,-.98,1.12)); f=c0.lerp(p0,1-w)+Vector((.10,-.05,0))*math.sin(math.pi*w); q=q0.slerp(q,w); eu=q.to_euler(); return (tuple(f+q@Vector((0,.17,.17+.03*w))),tuple(eu)),tuple(f),tuple(eu)
    def set(s,i):
        t=i/12; R,D=s.R,s.D; shot=[k for k,v in CUT.items() if t>=v-1e-6][-1]; u=t-CUT[shot]; k=lambda *a: float(K(u,*a))
        for n,m in enumerate(s.boil): r=np.random.default_rng((i//2)*31+n); m.inputs['Location'].default_value=tuple(r.normal(0,.006,3))
        for o in R['puff']: o.scale=(0,0,0)
        jaw,wide=lips(t); j=dict(jaw=jaw,wide=wide,jawz=wob(i,1,.012)*jaw); swing=rig=0; doorz=2.93; tl=(0,0,0); can=(.62,-.85,1.06)
        dock.clock(D,4,40); dock.light(D); D['clk'].energy=0; D['sodium'].energy=520; D['key'].data.energy=430; D['eye'].data.energy=26; D['strip'].data.energy=0; D['strip'].location.z=1.75; D['bulbm'].inputs['Emission Strength'].default_value=26; D['fill'].data.energy=95; D['kick'].data.energy=260
        carry=fly=False; on=dict(stack=1,stackR=1,drum=0,can=1,cart=0,cab=1,rear=0,can2=0); far=0; fin=0; s.fin.scale=(1,1,1); num='00/12'
        D['cab'].location=(0,5.4,-.18); D['cart'].rotation_euler=(0,0,0); D['cc1'].location=(.02,.01,.945); D['drum'].location=(.72,-.95,0); D['tabo'].rotation_euler=(0,0,0); D['joint'].hide_render=shot not in('haul',)
        s.base=base=dict(handR=((-.76,-.24,1.03),(.25,.55,.55)),elbowR=(-1,.55,-.15),lid=.50,brow=-.25,anger=.10)
        if shot=='haul':
            on.update(cart=1); R0=.60; S=3.17                                      # the shove
            h=k((0,.34),(.17,0)); hit=max(0,u-.17); b=math.exp(-hit*8)*math.cos(hit*44)*(u>=.17); go=k((S,0),(S+.09,.12),(S+.25,.50),(9,.50)); push=k((.6,0),(.95,1),(2.62,1),(2.85,0)); back=k((2.80,0),(S-.04,1),(S+.10,0)); lean=k((0,.55),(.17,1.05),(.55,.55),(.9,.25),(1.3,1.0),(2.45,1.05),(2.8,.35),(S-.04,-.10),(S+.10,1.5),(S+.35,.95),(S+1.1,.75),(S+1.4,.25),(9,.2))
            vib=.008*push*(1 if i%2 else -1); cy=R0-1.45-go+vib*.6; hop=.075*max(0,math.sin((u-S-.03)/.25*math.pi))*(S+.03<u<S+.28); pit=.055*math.sin((u-S)/.30*2*math.pi)*(S<u<S+.30)
            D['cart'].location=(.004*(i%2)*push,cy,hop+.010*b); D['cart'].rotation_euler=(pit-.012*push,0,vib*.5); D['cc1'].location=(.02,.01,.945+h)
            for w in D['wheels']: w.rotation_euler=(0,math.pi/2,0); w.rotation_euler.rotate_axis('Z',-go/.125)
            # the can: hops on the slam, tips on the shove, is saved, is set straight
            tip=k((S+.06,0),(S+.27,.30),(S+.36,.26),(S+.44,.285),(S+.95,.285),(S+1.20,0)) if u<S+.95 or 1 else 0; hopc=.085*max(0,math.sin((u-.17)/.25*math.pi))*(.17<u<.42); cx,cyy=.47,cy+.07
            Rm=Matrix.Rotation(tip,4,'Y'); piv=Vector((.092,0,0)); base0=piv-(Rm@piv); can=(cx+base0.x+.012*push*(i%2),cyy,1.172+h+hopc+hop-base0.z*-1); tl=(.10*b*(u<.6)+.03*push*(1 if i%2 else -1)*.4,tip,.10)
            root=R0-go*1.0+.10*back-.03*push; rel=lambda w:(w[0],w[1]-root,w[2])
            bar=rel((0,cy+.60+.17,1.36+hop)); top=rel((0,cy+.40,1.17+h+.10)); a=k((0,0),(.42,0),(.72,1),(9,1)); ar=.05*math.sin(math.pi*a)
            hl=np.array([.43,top[1],top[2]])*(1-a)+np.array([.38,bar[1],bar[2]])*a+np.array([0,0,ar]); hr=hl*np.array([-1,1,1]); el=np.array([.5,0,0])*(1-a)+np.array([0,math.pi/2,0])*a; er=el*np.array([1,-1,1])
            c2=k((S+.10,0),(S+.26,1),(S+1.30,1),(S+1.55,0)); fin=c2>.35; mat=Matrix.Translation(can)@Euler(tl).to_matrix().to_4x4(); tipw=mat@Vector((.118,.0,.60)); yaw=-1.38; fw=Vector((math.sin(yaw),-math.cos(yaw),0)); hold=tipw-fw*.655-Vector((0,0,.095)); hold=np.array(rel(hold)); hl=hl*(1-c2)+(hold+np.array([.10*(1-c2),0,0]))*c2; el=el*(1-c2)+np.array([0,0,yaw])*c2
            L=lean; hips=(0,.04-.12*L,-.01-.03*L-.04*back); see=k((2.90,0),(3.00,.8),(3.06,.8),(S+.02,0)); save=.75*k((S+.18,0),(S+.32,1),(S+1.05,1),(S+1.35,0)); cam=k((2.02,0),(2.16,1),(2.84,1),(2.96,0)); talk=k((S+1.05,0),(S+1.35,1)); sn=k((5.62,0),(5.74,-1),(5.88,1.2),(6.05,.2),(6.25,0))
            st=dict(base,**{**j,'jaw':max(j['jaw'],.10*push*(jaw<.05))},root=(0,root,0),hips=hips,hiprot=(.07*L,0,0),chest=(.06+.10*L,.03*push*math.sin(u*9),0),neck=(-.12-.12*L,0,0),
                head=(-.02-.05*L+.16*k((0,1),(.45,.4),(.8,0))+.42*see+.10*save-.06*cam+.10*sn,.05*cam+.10*talk-.05*save,.02+.30*save+.0*cam),look=(.42*save,.30*see+.10*save+.10*k((0,1),(.6,0))),
                lid=max(.50+.16*push*(1-cam)-.30*k((S+.10,0),(S+.20,1),(S+.60,1),(S+.9,.2),(S+1.3,0))-.0*talk,1.15*blink(u,.55,S+1.22),.95*k((S-.10,0),(S,1),(S+.10,1),(S+.17,0))),brow=k((0,-.9),(.4,-.5),(.8,-.3),(1.2,-.75),(1.7,.35),(2.4,.3),(2.7,-.3),(S-.04,-.9),(S+.12,-.9),(S+.25,.95),(S+.75,.8),(S+1.2,-.1),(4.65,.45),(5.4,.35),(5.72,-.6),(6.25,-.35)),anger=.10+.18*push*(1-cam)+.2*back,
                handL=(tuple(hl),tuple(el)),handR=(tuple(hr),tuple(er)),elbowL=(1,.35,-.45+.3*c2),elbowR=(-1,.35,-.45),footL=((.30,-.10-.12*L,.15),(0,0,-.12)),footR=((-.30,.22+.12*L,.15+.02*L),(.18*L,0,.12)),breath=.8*math.sin(u*3)+1.8*max(0,sn),earL=.3*b+.35*blink(u,S+.3),earR=-.3*b-.35*blink(u,S+.3))
            char.pose(R,st); D['key'].data.energy=330; rig=R0-.2; swing=.10*b+.03*math.sin(t*2); p=k((S+.15,0),(4.3,1),(9,1)); sh=.022*b+.030*math.exp(-max(0,u-S-.12)*9)*math.cos((u-S)*46)*(u>S+.12)
            p2=k((4.25,0),(4.7,1),(9,1)); s.camera((.52-.22*p-0.30*p2+.16*p*(1-p2),R0-1.45-5.75+.75*p+.25*p2-.03*u,1.62+.26*p+sh),(.03+.20*p-.15*p2,R0-.8,1.44+.30*p+.06*p2),60+4*p+3*p2,(0,root-.75,1.8),2.4)
        elif shot=='tab':
            on.update(cart=1,stackR=0); cy=-1.45; D['cart'].location=(0,cy,0); CX,CYY=0,0; cx,cyy=.34,cy+.27; lift=k((1.12,0),(1.22,.03),(1.5,.45)); can=(cx,cyy,1.172+lift); tl=(-.12*lift,0,.30); o=k((.30,0),(.40,-1.0),(.56,-1.0),(.68,-.12)); D['tabo'].rotation_euler=(o,0,0)
            yaw=-1.30; fw=Vector((math.sin(yaw),-math.cos(yaw),0)); f=k((0,0),(.24,1),(.60,1),(.95,0)); tab=Vector(can)+Vector((-.004,.028+.02*o,.712-.030*o*0+.045*max(0,-o)*(u<.5))); p0=tab-fw*.50-Vector((0,0,.035)); p0+=Vector((.22,.06,.14))*(1-k((0,0),(.24,1),(9,1))); p1=Vector((cx+.0,cyy+.17,1.172+.27+lift)); a=k((.60,0),(1.02,1),(9,1)); P=p0*(1-a)+p1*a+Vector((.20,.10,0))*math.sin(math.pi*a); fin=a<.45; s.fin.scale=(1,.84,1)
            st=dict(base,**j,handL=(tuple(P),(-.12*lift+.28*(1-a),0,yaw*(1-a))),chest=(.06,0,-.10),hips=(0,-.02,0),head=(.10,.06,-.10),look=(.1,.3),lid=.55)
            char.pose(R,st); D['strip'].data.energy=34; D['strip'].location.z=2.6; D['fill'].data.energy=190; D['kick'].data.energy=620; s.camera((.78-.04*u,-3.05+.05*u,2.52-.03*u),(.43,cyy+.02,1.68),58,(.36,cyy-.08,1.78),3.5)
        elif shot=='sip': # horn at 2.3: eyes open on that pose, then no blink until he is finished
            on.update(stackR=0); H=2.3; hot=u>=H-1e-6; U=k((0,.45),(.17,1),(1.00,1),(1.40,.26),(1.55,.26),(3.05,.26),(3.42,.88),(3.92,.92),(4.08,.90),(4.42,.22),(9,.18)); B=k((0,.3),(.17,1),(1.05,1),(1.55,.14),(2.2,.22),(2.34,-.10),(3.05,-.07),(3.42,.24),(4.08,.24),(4.42,-.02),(9,-.02)); Y=k((0,.14),(.17,.34),(1.05,.34),(1.55,.20),(2.2,.23),(2.34,-.07),(3.05,-.07),(3.42,.10),(4.08,.10),(4.42,-.06),(9,-.06))
            g1=max(0,1-abs(u-.55)/.14); g2=max(0,1-abs(u-3.86)/.12); gl=g1+g2; T=k((0,.06),(1.05,.14),(1.65,-.10),(2.25,-.14),(2.34,0),(3.05,.03),(3.42,.09),(4.08,.09),(4.5,.05),(9,.05)); drop=k((1.10,0),(1.65,1),(2.27,1),(2.36,-.5),(2.6,0),(9,0))
            mo=.88*k((0,.3),(.17,1),(1.17,1),(1.42,0),(3.18,0),(3.40,.92),(4.05,.92),(4.20,0),(9,0))*(1-.55*gl); C=dict(chest=(-.08*B+.05*drop,0,.05),hips=(0,0,-.05*drop)); hd=(.05-.34*B-.03*gl,T,Y); roll=k((3.42,0),(3.70,.22),(4.08,.22),(4.4,0))
            hL,can,tl=s.drink(u,U,j,hd,C,mo,roll)
            lid=k((0,.55),(.17,.93),(2.27,.94)) if not hot else k((H,.08),(H+.17,.10),(H+.36,.35),(9,.37)); br=k((0,-.3),(.2,-.9),(1.0,-.7),(1.6,.55),(2.25,.68)) if not hot else k((H,.95),(H+.16,.95),(H+.38,-.55),(9,-.55)); up1=k((3.05,0),(3.35,1.1),(9,1.1)); an=k((0,.10),(1.0,.05),(1.6,-.22),(2.27,-.22),(2.33,0),(2.7,.26),(9,.26)); e=k((H-.05,0),(H,1),(H+.3,.2),(H+.8,0),(9,0))
            st=dict(base,**{**j,'jaw':mo},**C,handL=hL,elbowL=(1,.1,-.6),head=hd,lid=lid,browR=br,browL=br+up1,anger=an,squint=.25+.30*(hot and u>H+.3),look=(-Y-.08 if hot else 0,.34*B if hot else 0),earL=.3*gl+.45*e,earR=-.3*gl+.45*e,breath=gl*2+1.8*k((1.15,0),(1.5,1),(2.2,0),(9,0)))
            char.pose(R,st); hf=k((H-.05,0),(H,1),(H+.55,.85),(H+.9,0),(9,0)); D['eye'].data.energy=30+210*hf; D['fill'].data.energy=95+120*hf; pz=k((0,0),(H,.55),(4.75,1)); s.camera((-.50,-6.6,2.0),(.30-.10*pz,-.5,2.03),72+9*pz,(.1,-.8,2.0),2.6)
        elif shot in('first','last'):
            on.update(cab=0,rear=1,can=0,stack=0,stackR=1 if shot=='first' else 0); far=shot=='first'
            if shot=='first': # the shift, a pose or two per truck: lift, run, throw, run back
                n=i-int(CUT['first']*12); w=n/23; c=n//3; q=n%3; sd=-1 if c%2==0 else 1; r=np.random.default_rng(n*7+3); jx,jy=r.normal(0,.03,2); num='%02d/12'%min(12,1+int(round(w*11))); gone=c+(1 if q>=0 else 0)
                D['rear'].location=(r.normal(0,.03),5.1+.10*(c%2),-.5+.012*(n%2)); mn=280+138*w; D['mh'].rotation_euler=(0,mn%60*2*math.pi/60,0); D['hh'].rotation_euler=(0,mn/60*2*math.pi/12,0); dock.light(D,float(w**1.4)); D['key'].data.energy=300-90*w; D['sodium'].energy=480-160*w; D['fill'].data.energy=95-25*w; D['eye'].data.energy=0
                src=s.D['freight'][min(c,9)].matrix_world.translation if c<10 else Vector((sd*1.4,.5,.4)); up=(.17 if n%2 else 0)
                fl=((.30,-.34,.15+up*.3),(.1,0,-.1)); fr=((-.30,.30,.15+.17-up),(.45,0,.1))
                if n%2: fl,fr=((.30,.30,.32),(.45,0,-.1)),((-.30,-.34,.15),(.1,0,.1))
                hold=lambda z,o=.0:dict(handL=((.70,-.86-o,z),(0,0,0)),handR=((-.70,-.86-o,z),(0,0,0)),elbowL=(1,.3,-.6),elbowR=(-1,.3,-.6))
                if q==0: x,y,yw=sd*.46+jx,float(src[1])+.05,sd*math.pi/2*.92; hz=min(1.35,max(.75,float(src[2])+.12)); st=dict(hold(hz),chest=(.28,0,0),hips=(0,-.04,-.10),head=(.10,0,.12*sd)); cr=(x,y,yw,hz)
                elif q==1: x,y,yw=sd*.10+jx,1.05+jy,sd*2.35; st=dict(hold(1.42),chest=(.06,.05*sd,0),hips=(0,0,.05),head=(-.05,.08*sd,0),footL=fl,footR=fr); cr=(x,y,yw,1.42)
                else: x,y,yw=-sd*.05+jx,1.72,math.pi+.12*sd; st=dict(hold(1.50,.16),chest=(.24,0,.10*sd),hips=(0,-.05,.02),head=(.05,0,0),footL=fl,footR=fr); cr=None; D['fly'].location=(-sd*.80,3.0,2.02+.12*(c%2)); D['fly'].rotation_euler=(.35,.22*sd,.25*sd)
                char.pose(R,dict(base,yaw=yw,root=(x,y,0),neck=(-.10,0,0),**st,earL=.2*(n%2),earR=-.2*(n%2)))
                if cr: f=Vector((math.sin(cr[2]),-math.cos(cr[2]),0)); D['carry'].location=Vector((cr[0],cr[1],cr[3]-.02))+f*1.02; D['carry'].rotation_euler=(0,0,cr[2]); 
                carry=bool(cr); fly=not cr
                for m_,o in enumerate(D['freight']): o['gone']=m_<=int(c*1.35)
            else:
                num='12/12'; dr=k((0,.6),(1.0,7.5)); D['rear'].location=(0,5.1+dr,-.5+.01*(i%2)); dock.clock(D,6,58); a=np.clip((u-.42)/.38,0,1); hit=max(0,u-.80); b=math.exp(-hit*9)*math.cos(hit*50)*(u>=.80); doorz=max(0,2.93*(1-a*a))+.02*abs(b); dk=float(a**1.5); dock.light(D,1,0,dk); D['key'].data.energy=170; D['sodium'].energy=300; D['fill'].data.energy=60; D['eye'].data.energy=0
                if u>=.99: D['sodium'].energy=0; D['bulbm'].inputs['Emission Strength'].default_value=.1; D['key'].data.energy=2; D['fill'].data.energy=3; D['kick'].data.energy=4
                pull=k((.10,0),(.42,1),(.80,-.6),(1.1,0)); swing=.14*math.exp(-hit*1.2)*math.sin(hit*9)*(u>.80); y=2.42; hz=min(1.95,doorz+.45) if u<.80 else 1.35; hy=-(3.47-y)+.20; reach=k((0,.7),(.17,1),(.72,1),(1.0,0)); z0=1.03
                hh=lambda q:(tuple(np.array([q*.76,-.24,z0])*(1-reach)+np.array([q*.16,max(-.80,hy),hz])*reach),(.25*(1-reach),-q*.55*(1-reach),-q*.55*(1-reach)))
                st=dict(base,yaw=math.pi,root=(0,y,0),hips=(0,0,.03*pull-.10*a*math.exp(-hit*4)),chest=(-.08*pull*(u<.42)+.30*a*math.exp(-hit*3.5),0,0),head=(.05,0,0),handL=hh(1),handR=hh(-1),elbowL=(1,.3,-.4),elbowR=(-1,.3,-.4),earL=.3*b,earR=-.3*b); char.pose(R,st)
            g=t-CUT['first']; ez=1-math.exp(-g*1.1); s.camera((1.35-1.0*ez,-7.9+.55*ez,1.05+.25*ez),(.02,3,2.45-.10*ez),49+2.5*ez,(0,1.3,1.6),4)
            if shot=='last' and u>.8: s.co.location.z+=.03*b
        else:
            num='12/12'; on.update(drum=1,can2=1); L0=.73; lit=1 if u>=L0 and not(L0+.13<u<L0+.21) else 0; dr=float(np.clip((u-2.62)/.55,0,1)); doorz=2.93*dr**.8+(.014*wob(i,6,1) if 0<dr<1 else 0); sweep=k((0,-3.4),(.85,0),(9,0)); D['cab'].location=(sweep,5.4+k((0,1.2),(.85,0),(9,0)),-.18); dock.light(D,0,(4.5 if dr==0 and u<L0+.3 else 1.0)+2.2*math.exp(-max(0,u-2.95)*3)*(dr>.2),1-dr); D['moon'].data.energy=260*dr
            D['sodium'].energy=520*lit; D['bulbm'].inputs['Emission Strength'].default_value=.1+26*lit; D['key'].data.energy=2+(300+130*dr)*lit; D['fill'].data.energy=3+(60+35*dr)*lit; D['eye'].data.energy=26*lit; D['kick'].data.energy=30+230*dr
            # the empty goes down, a full one comes up
            dn=k((1.10,0),(1.28,1),(9,1)); ly=k((1.33,0),(1.50,1),(9,1)); go=k((1.42,0),(1.62,1),(9,1)); up_=k((1.72,0),(1.98,1),(9,1)); up=k((2.62,0),(2.80,.30),(2.98,.50),(3.12,.46),(9,.46)); P=Vector((.93,-1.02,1.06)); Q=Vector((.60,-.86,1.06)); LOW=Vector((1.02,-.42,.42))
            D['can2'].location=(P.x-.10*(1-dn)-.02*ly,P.y-.03*(1-dn)-.02*ly,P.z+.34*(1-dn)+.112*ly); D['can2'].rotation_euler=(-math.pi/2*ly,.10*(1-dn),.5-.35*ly)
            on['can']=1 if u>=1.70 else 0; c_=LOW.lerp(Q,up_)+Vector((0,-.10,.34))*math.sin(math.pi*up_); can=(c_.x+.13*up,c_.y,c_.z+up); tl=(-.35*up,.25*up,0)
            h2=np.array([P.x-.10*(1-dn),P.y-.03*(1-dn)+.17,P.z+.34*(1-dn)+.17]); h1=np.array([can[0],can[1]+.17,can[2]+.17]); lo=np.array([LOW.x,LOW.y+.17,LOW.z+.17]); ff=h2*(1-go)+lo*go if u<1.72 else h1; rel_=go
            sd=k((0,0),(L0+.10,0),(L0+.22,1),(1.40,1),(1.60,0),(9,0)); dnl=k((1.80,0),(1.95,1),(2.14,1),(2.26,0),(9,0)); nd=k((2.24,0),(2.40,.09),(2.62,0),(2.98,-.08),(9,-.08))
            st=dict(base,**j,handL=(tuple(ff),(-.35*up,.25*up,0)),chest=(.05-.26*up,0,.04+.03*up),head=(.06+float(nd)+.10*dnl,.05*sd,.22*sd+.08*dnl+.10*(up/.46)),look=(.42*sd+.25*dnl+.42*k((4.0,0),(4.1,1),(4.45,1),(4.55,0),(9,0)),.45*dnl),lid=max(.48-.06*dnl+.30*((L0+.05<u<L0+.13) or (L0+.30<u<L0+.38)),1.15*blink(u,1.76,3.6)),brow=k((0,-.4),(L0+.2,-.3),(L0+.35,.45),(1.7,.35),(1.95,.6),(2.3,.3),(2.7,-.35),(4,-.4),(4.12,.35),(4.45,.35),(4.6,-.45),(9,-.45)),breath=math.sin(t*2.4)*1.2,earL=.30*blink(u,.6,3.9),earR=-.30*blink(u,.6))
            char.pose(R,st); swing=.05*math.sin(t*2.2); d=7.75-.10*u; s.camera((.05,-d,2.02),(.17,0,1.99),75,(0,-.75,2.0),2.4)
        D['can'].location=can; D['can'].rotation_euler=tl; D['door'].location.z=doorz
        for n in('stack','stackR','drum','can','cart','cab','rear','can2'): s.show(D[n],bool(on[n]))
        for e in D['far']: s.show(e,bool(far))
        s.show(D['carry'],carry); s.show(D['fly'],fly)
        if far:
            for o in D['freight']:
                if o['gone']: s.show(o,False)
        s.fin.hide_render=s.fin.hide_viewport=not fin; s.count(num)
        for n,yy in(('key',-4.0),('fill',-4.4),('eye',-5.4),('kick',1.6)): D[n].location.y=yy+rig
        D['lamp'].rotation_euler=(.25*swing,swing,0); bpy.context.view_layer.update(); return shot
if __name__=='__main__':
    F=Film(); out,W,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.makedirs(out,exist_ok=True); F.setup(W,spp); L=[]
    for q in sys.argv[4].split(','): L+=list(range(int(q.split('-')[0]),int(q.split('-')[1])+1)) if '-' in q else [int(q)]
    for i in L: F.sc.cycles.seed=i; F.set(i); F.sc.render.filepath=os.path.join(os.path.abspath(out),'f%04d.png'%i); t=time.time(); bpy.ops.render.render(write_still=True); print('FRAME',i,round(time.time()-t,1),flush=True)

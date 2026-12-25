"""BOONE, "Still on the clock". 12 poses a second (stop-motion on twos), one function per shot.
python3 film.py out_dir width samples start stop [step]   |   python3 film.py save boone.blend"""
import bpy,sys,time,math,json,os; SPIN=float(os.environ.get('SPIN',1.3)); HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE)
import numpy as np, char, dock; from mathutils import Vector, Euler
from sdf import noise
FPS=12; END=22.5; N=int(END*FPS)
CUT=dict(s1=0,s2a=6.4,s2b=8.6,s2c=10.7,s3a=15.0,s3b=16.92,card=19.9)
VO=dict(a1=1.05,a2=2.75,a3=4.35,b1=6.95,b2=9.05,b3=10.95,b4=13.05,c1=18.15)
ALT=int(os.environ.get('BOONE_ALT') or 0)  # 1, 2: the alternate openings
if ALT==3: VO={}; SIP=1.25
elif ALT==4: VO={}
elif ALT: VO={'x%d'%ALT:1.05}
LIPS=json.load(open('vo/lips.json'))
def K(t,*k):
    if t<=k[0][0]: return np.array(k[0][1],float)
    for (a,u),(b,v) in zip(k,k[1:]):
        if t<=b: x=(t-a)/max(b-a,1e-6); x=x*x*(3-2*x); return np.array(u,float)*(1-x)+np.array(v,float)*x
    return np.array(k[-1][1],float)
def lips(t):
    for n,s in VO.items():
        L=LIPS[n]; i=(t-s)*12+.5
        if 0<=i<len(L['env']): e=L['env'][int(i)]; return min(1,max(0,(e-.10)*1.25)), (L['hi'][int(i)]-.30)*2.2
    return 0,0
def blink(t,*ts): return max([0]+[1-abs(t-b)/.13 for b in ts if abs(t-b)<.13])
def wob(i,s,a): r=np.random.default_rng(i*97+s); return r.normal(0,a)
def puffs(R,t,t0,head,n=0): # breath as cotton wool: two streams, three clumps each
    for j in range(6):
        s=1 if j%2 else -1; u=(t-t0-.10*(j//2))/.95; o=R['puff'][j+n]
        if 0<u<1: p=head@Vector((s*(.13+.30*u),-.90-.42*u,-.10-.10*u+.16*u*u)); k=(.35+1.25*u)*(1 if u<.62 else max(0,1-(u-.62)/.38)); o.location=p; o.scale=(k,)*3; o.rotation_euler=(u*2+j,u+j*2,j)
        else: o.scale=(0,0,0)
class Film:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc=s.sc=bpy.context.scene
        c=bpy.data.collections.new('BOONE'); sc.collection.children.link(c); s.R=char.build(c); d=bpy.data.collections.new('DOCK'); sc.collection.children.link(d); s.D=dock.build(d)
        s.cam=bpy.data.cameras.new('cam'); s.co=bpy.data.objects.new('cam',s.cam); sc.collection.objects.link(s.co); sc.camera=s.co; s.cam.dof.use_dof=True; s.cam.dof.aperture_blades=7; sc.render.fps=12
        s.boil=[m.node_tree.nodes['BOIL'] for m in bpy.data.materials if m.use_nodes and 'BOIL' in m.node_tree.nodes and m.name.startswith('clay_')]
    def show(s,e,v):
        for o in e.children_recursive: o.hide_render=not v; o.hide_viewport=not v
    def camera(s,l,tg,lens,foc,fs):
        s.co.location=l; s.co.rotation_euler=(Vector(tg)-Vector(l)).to_track_quat('-Z','Y').to_euler(); s.cam.lens=lens; s.cam.dof.focus_distance=foc if np.isscalar(foc) else (Vector(foc)-Vector(l)).length; s.cam.dof.aperture_fstop=fs
    def set(s,i):
        t=i/FPS; R,D=s.R,s.D; i0=i
        for k,m in enumerate(s.boil): r=np.random.default_rng((i//2)*31+k); m.inputs['Location'].default_value=tuple(r.normal(0,.006,3))
        for o in R['puff']: o.scale=(0,0,0)
        shot='sip' if ALT==3 else 'sip2' if ALT==4 else [k for k,v in CUT.items() if t>=v-1e-6][-1]
        jaw,wide=lips(t); j=dict(jaw=jaw,wide=wide,jawz=wob(i,1,.012)*jaw)
        dock.clock(D,4,40); swing=0; doorz=2.93; ca=dict(can=(.62,-.85,1.06),tilt=(0,0,0)); D['drum'].location=(.72,-.95,0); 
        for n in('stack','stackR','drum','can','cart','cab','rear'): s.show(D[{'can':'can'}.get(n,n)],n not in('cart','rear'))
        D['cab'].location=(0,5.4,-.18); dock.light(D); D['sodium'].energy=520; D['key'].data.energy=430; D['eye'].data.energy=26; D['strip'].data.energy=0; rig=0; D['bulbm'].inputs['Emission Strength'].default_value=26; D['fill'].data.energy=95
        base=dict(handR=((-.76,-.24,1.03),(.25,.55,.55)),elbowR=(-1,.55,-.15),lid=.50,brow=-.25,anger=.10)
        if shot=='s1':
            u=t; h=K(t,(0,.46),(.09,.40),(.17,0)); hit=max(0,t-.17); sh=math.exp(-hit*7)*math.cos(hit*46)*(t>=.17); D['drum'].location.z=.018*sh; z=float(h)+.018*sh
            ca['can']=(.62+.13*z,-.85,1.06+z); ca['tilt']=(-.35*float(h),.25*float(h),0); swing=.20*math.exp(-hit*.75)*math.sin(hit*4.3)*(t>=.17)
            nod=K(t,(0,-.10),(.17,.24),(.45,.20),(.85,0),(1.05,.02),(1.2,.07),(1.55,0),(2.72,0),(2.95,-.05),(3.6,0),(3.85,-.09),(4.25,-.09),(4.42,.03),(4.9,-.02),(5.35,.05),(6,0)); 
            turn=K(t,(0,.10),(.5,.12),(.85,0),(3.72,0),(3.95,-.30),(4.2,-.30),(4.42,0),(6.4,0)); tilt=K(t,(0,0),(2.7,0),(2.95,.09),(3.7,.07),(4.4,-.05),(5.2,-.07),(6.4,-.04))
            look=(float(K(t,(0,.1),(.55,.15),(.72,0),(3.66,0),(3.78,-.40),(4.2,-.40),(4.34,0),(9,0))),float(K(t,(0,.25),(.6,.25),(.72,0),(3.66,0),(3.78,-.30),(4.2,-.30),(4.34,0),(9,0))))
            bl=blink(t,.62,2.35,4.28,6.15); st=dict(base,**j,handL=((.62+.13*z,-.68,1.23+z),(-.35*float(h),.25*float(h),0)),chest=(.05+float(K(t,(0,-.08),(.17,.10),(.6,.02),(9,0))),0,.04+.4*float(turn)*.3),head=(float(nod),float(tilt),float(turn)),look=look,lid=max(.50-.12*(3.7<t<4.3)-float(K(t,(4.35,0),(4.5,.08),(5.9,0))),bl*1.15),brow=float(K(t,(0,-.6),(.6,-.4),(.9,-.2),(2.7,-.2),(2.9,.45),(3.5,.3),(3.8,.7),(4.3,.1),(4.5,-.3),(5.2,.25),(6,-.2))),breath=math.sin(t*1.9)*.8,earL=.25*math.exp(-hit*3)*math.sin(hit*18)*(t>.17),earR=-.25*blink(t,2.40))
            char.pose(R,st)
            d=float(K(t,(0,8.05),(6.6,7.25))); s.camera((0,-d,2.02+.02*math.sin(t)),(.07,0,1.99),77,(0,-.75,2.0),2.4)
            if .17<=t<.55: s.co.location.z+=.022*sh; s.co.rotation_euler.x+=.0045*sh
        elif shot in('s2a','s2c'):
            tt=t-6.4 if shot=='s2a' else t-10.7; v=.72; y=(1.1 if shot=='s2a' else .25)-v*tt; ram=max(0,t-14.42); y-=5.2*ram*ram*2.6 if shot=='s2c' else 0
            dist=v*tt+(5.2*ram*ram*2.6 if shot=='s2c' else 0)+(.0 if shot=='s2a' else 2.0); ph=dist/1.0*2*math.pi; bob=abs(math.sin(ph))*.05; sway=math.sin(ph)
            s.show(D['cart'],True); s.show(D['drum'],False); s.show(D['can'],False); s.show(D['stackR'],True); D['cart'].location=(.012*sway,y-1.45,.006*(i%2)); D['cart'].rotation_euler=(0,0,.014*sway); s.show(D['can'],True); ca['can']=(.43+.012*sway,y-1.47,1.172+.006*(i%2)); ca['tilt']=(0,.012*math.sin(i*2.1),-.05)
            for w in D['wheels']: w.rotation_euler=(0,math.pi/2,0); w.rotation_euler.rotate_axis('Z',-dist/.125)
            def foot(o,sd):
                q=(dist+o)%1.0
                if q<.6: return ((sd*.27,-.30+.60*q/.6,.15),(0,0,-sd*.1))
                w=(q-.6)/.4; return ((sd*.27,.30-.60*w,.15+.17*math.sin(math.pi*w)),(.35*math.sin(math.pi*w),0,-sd*.1))
            if shot=='s2a': nod=K(tt,(0,.10),(.4,.10),(.62,-.04),(1.0,.05),(1.6,-.02),(2.2,0)); turn=K(tt,(0,-.05),(.5,0),(9,0)); tilt=K(tt,(0,0),(.5,.08),(1.5,.10),(2.2,.04)); br=K(tt,(0,-.5),(.45,-.3),(.62,.8),(1.6,.7),(2.0,-.2)); lid=.52-.18*(.55<tt<1.7); bl=blink(t,6.75,8.35); look=(0,float(K(tt,(0,.3),(.4,.2),(.55,0),(9,0))))
            else: nod=K(tt,(0,0),(.35,.08),(.8,-.03),(1.2,.05),(1.9,0),(2.35,.09),(2.8,.0),(9,0)); turn=K(tt,(0,0),(1.95,0),(2.12,.22),(2.3,.22),(2.45,0),(9,0)); tilt=K(tt,(0,.03),(1.0,-.06),(2.4,-.05),(2.8,.10),(9,.10)); br=K(tt,(0,-.2),(1.0,.3),(1.9,-.3),(2.4,.65),(3.4,.4),(9,.2)); lid=.52-.06*(tt>2.4); bl=blink(t,10.85,12.72,14.35); look=(float(K(tt,(0,0),(1.9,0),(2.05,.38),(2.28,.38),(2.42,0),(9,0))),0)
            hb=(1.36-.0); st=dict(base,**j,root=(0,y,0),hips=(.03*sway,0,-.05+bob),hiprot=(.10,.05*sway,.05*sway),chest=(.13,-.05*sway,-.07*sway),neck=(-.17,0,0),head=(float(nod)+.02*math.cos(ph*2),float(tilt)-.03*sway,float(turn)),look=look,lid=max(lid,bl*1.15),brow=float(br),
                handL=((.36,-1.45+.60+.17,hb),(0,math.pi/2,0)),handR=((-.36,-1.45+.60+.17,hb),(0,-math.pi/2,0)),elbowL=(1,.35,-.45),elbowR=(-1,.35,-.45),footL=foot(0,1),footR=foot(.5,-1),earL=.12*sway,earR=-.12*sway)
            char.pose(R,st); swing=.03*math.sin(t*2); rig=y; D['key'].data.energy=310
            y0=y+(5.2*ram*ram*2.6 if shot=='s2c' else 0)
            if shot=='s2a': s.camera((.55-.1*tt,y0-1.45-6.6,1.62+.012*math.sin(ph*2)),(.02,y0-.7,1.42),60,(0,y0-.8,1.7),2.4)
            else: rk=min(1,ram/.36); rk=rk*rk*(3-2*rk); cz=1.50*(1-rk)+.985*rk; s.camera((-.42+.10*tt+.10*rk,y0-1.45-4.75+.12*tt,cz+.010*math.sin(ph*2)),(-.02-.03*rk,y0-.7,1.55*(1-rk)+.985*rk),58,(0,y0-.75,1.75) if rk<.5 else (0,y-1.9,1.),2.2)
        elif shot=='sip': # he drinks it: head back, two swallows, the smallest nod of approval
            s.show(D['stackR'],False); s.show(D['drum'],False); up=float(K(t,(0,.55),(.17,1),(.88,1),(1.08,.35),(1.25,.15))); gl=max(0,math.sin((t-.25)/.30*math.pi))*(.25<t<.85)
            hd=(.05-.34*up-.03*gl,.04+.10*up,.05+.34*up); char.pose(R,dict(base,**j,head=hd,chest=(-.10*up,0,.05),handL=((.62,-.68,1.6),(0,0,0))))
            m=R['head'].matrix_world@Vector((.09,-.80,-.27)); dr=Vector((.60,-.62,.10+.34*up)).normalized(); 
            if up<1: m=m+Vector((.10,-.16,-.22))*(1-up)
            q=(-dr).to_track_quat('Z','Y'); q=q@__import__('mathutils').Quaternion((0,0,1),SPIN); eu=q.to_euler(); c0=m+dr*.69; hp=c0+q@Vector((0,.17,.20)); ca['can']=tuple(c0); ca['tilt']=tuple(eu)
            st=dict(base,**{**j,'jaw':.16*up},handL=(tuple(hp),tuple(eu)),elbowL=(1,.1,-.6),head=hd,chest=(-.10*up,0,.05),lid=.50+.42*float(K(t,(.05,0),(.22,1),(.92,1),(1.08,0),(9,0))),brow=float(K(t,(0,-.2),(.25,-.95),(.9,-.95),(1.1,-.3),(9,-.3))),earL=.30*gl,earR=-.30*gl,breath=gl*2)
            char.pose(R,st); D['eye'].data.energy=30; s.camera((-.55,-6.6,2.0),(.36,-.5,2.03),74,(.1,-.8,2.0),2.6)
        elif shot=='sip2': # the whole ad in one beat: bliss, the horn at 2.0, he looks straight at the driver, and drinks again anyway
            s.show(D['stackR'],False); s.show(D['drum'],False); k=lambda *a: float(K(t,*a))
            U=k((0,.35),(.22,1),(1.0,1),(1.5,.28),(2.75,.28),(3.17,.86),(3.75,.86),(4,.80)); B=k((0,.2),(.22,1),(1.0,1),(1.5,.16),(1.95,.22),(2.08,-.10),(2.75,-.06),(3.17,.26),(4,.26)); Y=k((0,.10),(.22,.39),(1.0,.39),(1.5,.24),(1.95,.27),(2.08,-.07),(2.75,-.07),(3.17,.14),(4,.12))
            gl=max(0,1-abs(t-.50)/.14)+max(0,1-abs(t-3.50)/.14); R2=k((0,.06),(1.0,.14),(1.6,-.10),(1.95,-.13),(2.08,0),(2.75,.03),(3.17,.10),(4,.10)); drop=k((0,0),(1.05,0),(1.6,1),(1.97,1),(2.08,-.4),(2.3,0),(9,0))
            hd=(.05-.34*B-.03*gl,R2,Y); C=dict(chest=(-.08*B+.05*drop,0,.05),hips=(0,0,-.045*drop),hd=0); C.pop('hd'); char.pose(R,dict(base,**j,**C,head=hd,handL=((.62,-.68,1.6),(0,0,0))))
            m=R['head'].matrix_world@Vector((.09,-.80,-.27)); dr=Vector((.60,-.62,.10+.34*U)).normalized()
            if U<1: m=m+Vector((.10,-.16,-.22))*(1-U)*1.15
            q=(-dr).to_track_quat('Z','Y'); q=q@__import__('mathutils').Quaternion((0,0,1),SPIN); eu=q.to_euler(); c0=m+dr*.69; hp=c0+q@Vector((0,.17,.20)); ca['can']=tuple(c0); ca['tilt']=tuple(eu); hot=t>=2.0
            lid=k((0,.5),(.2,.92),(1.99,.93)) if not hot else k((2.0,.12),(2.17,.14),(2.34,.40),(2.52,.40),(2.60,.92),(2.67,.92),(2.78,.44),(3.2,.52),(4,.52))
            br=k((0,-.3),(.25,-.9),(1.0,-.7),(1.5,.55),(1.97,.65)) if not hot else k((2.0,.9),(2.15,.9),(2.36,-.65),(9,-.65)); up1=k((0,0),(2.75,0),(3.0,1.1),(9,1.1)); an=k((0,.10),(1.0,.05),(1.5,-.22),(1.98,-.22),(2.02,.0),(2.36,.26),(9,.22))
            st=dict(base,**{**j,'jaw':.13*max(0,U-.6)/.4+.10*gl},**C,handL=(tuple(hp),tuple(eu)),elbowL=(1,.1,-.6),head=hd,lid=lid,browR=br,browL=br+up1,anger=an,squint=.25+.35*(hot and t>2.3),look=(-Y-.08 if hot else 0,.34*B if hot else 0),earL=.30*gl+.45*k((1.98,0),(2.02,1),(2.3,.2),(9,0)),earR=-.30*gl+.45*k((1.98,0),(2.02,1),(2.3,.2),(9,0)),breath=gl*2+1.6*k((1.05,0),(1.35,1),(1.95,0)))
            char.pose(R,st); D['eye'].data.energy=30; s.camera((-.55,-6.6,2.0),(.36-.10*k((0,0),(4,1)),-.5,2.03),74+8*k((0,0),(4,1)),(.1,-.8,2.0),2.6)
        elif shot=='s2b':
            tt=t-8.6; ck=max(0,tt-.25); s.show(D['stackR'],False); g=K(tt,(0,0),(1.25,0),(1.55,1),(1.63,1),(2.1,1)) if i!=121 else .60; lift=float(K(tt,(1.62,0),(1.72,.03),(2.1,.62))); ca['can']=(.62,-.85,1.06+lift); ca['tilt']=(-.12*lift,0,.36)
            hz=1.23+lift; ff=np.array([1.12,-.20,1.35])*(1-g)+np.array([.62,-.68,hz])*g; st=dict(base,**j,handL=(tuple(ff),(-.12*lift,0,float(-.7*(1-g)))),chest=(.10,0,-.10),head=(.10,0,.10),look=(.1,.2),lid=.5)
            char.pose(R,st); D['tabo'].rotation_euler=(float(K(tt,(.16,0),(.25,-.95),(.42,-.95),(.52,-.1))),0,0)
            D['strip'].data.energy=20; D['fill'].data.energy=190; D['kick'].data.energy=620; s.camera((1.62-.06*tt,-2.78+.05*tt,1.52-.02*tt),(.60,-.85,1.455),66,(.64,-.95,1.5),3.2)
        elif shot=='s3a':
            tt=t-15.0; dr=float(K(tt,(0,0),(.35,.15),(1.9,7.0))); s.show(D['cab'],False); s.show(D['rear'],True); D['rear'].location=(0,5.1+dr,-.5+.01*(i%2)); dock.clock(D,6,58)
            a=np.clip((tt-.98)/.55,0,1); doorz=2.93*(1-a*a)+(.012*wob(i,5,1) if 0<a<1 else 0); hit=max(0,tt-1.55); b=math.exp(-hit*9)*math.cos(hit*50)*(tt>=1.55); doorz=max(0,doorz)+.02*abs(b); dk=float(a**1.5); dock.light(D,1,0,dk); D['key'].data.energy=130; D['sodium'].energy=240; D['fill'].data.energy=45; D['eye'].data.energy=0
            if tt>1.70: D['sodium'].energy=0; D['bulbm'].inputs['Emission Strength'].default_value=.1; D['key'].data.energy=2; D['fill'].data.energy=3; D['kick'].data.energy=4
            sg=float(K(tt,(0,0),(.45,-.03),(1.0,.035),(9,.03))); s.show(D['can'],True); swing=.14*math.exp(-hit*1.2)*math.sin(hit*9)*(tt>1.55)
            st=dict(base,yaw=math.pi,handL=((.76,-.24,1.03),(.25,-.55,-.55)),elbowL=(1,.55,-.15),hips=(0,0,-sg*.6),chest=(.02+sg*2,0,.0),head=(.05+sg*3-.10*math.exp(-hit*8)*(tt>1.55),0,float(K(tt,(0,.16),(1.1,-.05),(9,-.05)))),breath=-sg*30,earL=.3*b,earR=-.3*b)
            char.pose(R,st); s.camera((0,-8.05,2.02),(.07,0,1.99),77,(0,.2,2.0),2.8)
            if tt>1.55: s.co.location.z+=.02*b
        else:
            tt=t-CUT['s3b']; on=1 if tt>.08 and not(.16<tt<.25) else .05; a=np.clip((tt-.30)/.62,0,1); doorz=2.93*(a**.8)+(.014*wob(i,6,1) if 0<a<1 else 0); o=float(np.clip(a*1.25,0,1)); dock.light(D,0,o*(1+2.2*math.exp(-max(0,tt-.55)*3.2)*(a>.2)),1-o); D['sodium'].energy=520*on; D['bulbm'].inputs['Emission Strength'].default_value=26*on; D['key'].data.energy=(170+260*o)*on; D['fill'].data.energy=30+65*o; D['eye'].data.energy=26*on; swing=.10*math.exp(-tt*.8)*math.sin(tt*4.3+2)
            up=float(K(t,(19.32,0),(19.45,-.0),(19.62,.30),(19.80,.50),(19.95,.46),(99,.46))); g=float(K(t,(19.02,0),(19.28,1),(99,1))); ca['can']=(.62+.13*up,-.85,1.06+up); ca['tilt']=(-.35*up,.25*up,0)
            f0=np.array([.70,-.42,1.06]); f1=np.array([.62+.13*up,-.68,1.23+up]); ff=f0*(1-g)+f1*g+np.array([0,0,.10*math.sin(math.pi*g)])
            nod=K(t,(16.9,.16),(17.7,.16),(17.95,-.02),(18.12,.0),(18.3,.07),(18.7,0),(19.3,.03),(19.8,-.10),(99,-.10)); turn=K(t,(16.9,0),(19.2,0),(19.6,.10),(99,.10)); lid=float(K(t,(16.9,1.12),(17.78,1.12),(17.95,.50),(99,.50)))
            st=dict(base,**j,handL=(tuple(ff),(-.35*up,.25*up,float(-.35*(1-g)))),chest=(.05-.13*up*2,0,.04+.03*up),head=(float(nod),float(K(t,(17,0),(18.1,.05),(19.3,.05),(19.8,0),(99,0))),float(turn)),look=(float(K(t,(19.3,0),(19.7,.1),(20.0,.0),(20.92,0),(21.02,.42),(21.45,.42),(21.55,0),(99,0))),float(K(t,(20.92,0),(21.02,.05),(21.45,.05),(21.55,0),(99,0)))),lid=max(lid,1.15*blink(t,18.95,21.52)),brow=float(K(t,(17,-.5),(17.8,-.5),(18.0,.3),(18.8,.1),(19.8,-.4),(20.95,-.4),(21.1,.35),(21.45,.35),(21.6,-.45),(99,-.45))),breath=math.sin(t*2.4)*1.2,earL=.30*blink(t,20.6,21.9),earR=-.30*blink(t,21.62))
            char.pose(R,st); d=8.05; s.camera((0,-d,2.02),(.07,0,1.99),77,(0,-.75,2.0),2.4)
        if 199<=i<=206 and not ALT: # 6:58 to 4:40 the next night, eased
            u=(i-199)/7; u=u*u*(3-2*u); mn=418+u*(1720-418); D['mh'].rotation_euler=(0,mn%60*2*math.pi/60,0); D['hh'].rotation_euler=(0,mn/60*2*math.pi/12,0); D['clk'].energy=[0,150,260,260,260,200,60,0][i-199]
        else: D['clk'].energy=0
        D['can'].location=ca['can']; D['can'].rotation_euler=ca['tilt']
        D['door'].location.z=doorz
        for n,yy in(('key',-4.0),('fill',-4.4),('eye',-5.4),('kick',1.6)): D[n].location.y=yy+rig
        D['lamp'].rotation_euler=(.25*swing,swing,0); bpy.context.view_layer.update(); return shot
    def setup(s,W,spp):
        sc=s.sc; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=spp; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=4; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=4
        sc.render.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.resolution_x=W; sc.render.resolution_y=W*16//9; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='8'
if __name__=='__main__':
    F=Film()
    if sys.argv[1]=='save':
        # a working file: the character, the dock, every pose keyed and held, all three shots
        import types; D=F.D; vis=[o for n in('stack','stackR','drum','can','cart','cab','rear') for o in D[n].children_recursive]; mv=[D[n] for n in('door','lamp','drum','can','tabo','cart','cab','rear','hh','mh','key','fill','eye','kick')]+D['wheels']+F.R['puff']+[F.co]; li=[D['clk']]+[D[n].data for n in('key','fill','eye','strip','moon','dawn','kick')]+[D['sodium']]+D['hl']; last={}
        for i in range(N):
            F.sc.frame_set(i+1); real=char.pose; char.pose=lambda R,st,frame=None: real(R,st,i+1); F.set(i); char.pose=real
            for o in mv:
                for c in('location','rotation_euler','scale'): o.keyframe_insert(c,frame=i+1)
            for l in li: l.keyframe_insert('energy',frame=i+1)
            for q in(D['sky'].inputs[0],D['skye'].inputs[1],D['hlm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],D['bulbm'].inputs['Emission Strength'],*[m.inputs['Location'] for m in F.boil]): q.keyframe_insert('default_value',frame=i+1)
            for c in('lens','dof.focus_distance','dof.aperture_fstop'): F.cam.keyframe_insert(c,frame=i+1)
            for o in vis:
                if last.get(o.name)!=o.hide_render: o.keyframe_insert('hide_render',frame=i+1); o.keyframe_insert('hide_viewport',frame=i+1); last[o.name]=o.hide_render
        def curves(a):
            for L in a.layers:
                for s in L.strips:
                    for b in s.channelbags: yield from b.fcurves
        for a in bpy.data.actions:
            for c in curves(a):
                for k in c.keyframe_points: k.interpolation='CONSTANT'
        for n,t in CUT.items(): m=F.sc.timeline_markers.new(n,frame=int(t*12+1.001))
        F.setup(1080,40); F.sc.render.fps=12; F.sc.frame_start=1; F.sc.frame_end=N; F.sc.frame_set(1)
        s=F.sc.sequence_editor_create(); 
        for f_ in bpy.data.fonts: 
            if f_.filepath!='<builtin>': f_.pack()
        for im in bpy.data.images: im.pack()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]),compress=True)
    else:
        out,W,spp,a,b=sys.argv[1],*map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(out,exist_ok=True); F.setup(W,spp); L=[int(x) for x in sys.argv[7].split(',')] if len(sys.argv)>7 else range(a,min(b,N),step)
        for i in L:
            F.sc.cycles.seed=i; F.set(i); F.sc.render.filepath=os.path.join(os.path.abspath(out),'f%04d.png'%i); t=time.time(); bpy.ops.render.render(write_still=True); print('FRAME',i,round(time.time()-t,1),flush=True)

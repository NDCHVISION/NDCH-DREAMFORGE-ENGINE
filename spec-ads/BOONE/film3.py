"""BOONE v3, "Is it five yet?": one box left, one can, and he ships the whole dock. 12 poses a second.
python3 film3.py out_dir width samples "a-b,c" """
import os,sys; import film2 as F2, film as F0, bpy,time,math,json; import numpy as np, char, dock; from mathutils import Vector,Euler,Matrix,Quaternion; from film import K,blink,wob
from dock import bx,text; from char import empty
CUT=dict(slump=0,tab=2.5,sip=3.75,load=6.0,slam=12.5,end=14.0); END=18.75; N=int(END*12)
VJ='vo/v3.json'; A=json.load(open(VJ)) if os.path.exists(VJ) else dict(at={},lips={})
PI=math.pi; SG=Vector((-.80,3.15,3.65)); CK=Vector((.80,3.17,3.67)); HDR=Vector((0,3.32,4.95))
def lips(t):
    for n,s in A['at'].items():
        L=A['lips'][n]; i=(t-s)*12+.5
        if 0<=i<len(L['env']): return min(1,max(0,(L['env'][int(i)]-.16)*1.5)),(L['hi'][int(i)]-.30)*2.2
    return 0,0
def plate(name,pts,mat): # a clean patch on the brick, in the wall's own coordinates so the courses line up
    v=[(x,3.193-HDR.y,z-HDR.z) for x,z in pts]; me=bpy.data.meshes.new(name); me.from_pydata([V for V in v],[],[tuple(range(len(v)))]); o=bpy.data.objects.new(name,me); char.COL.objects.link(o); me.materials.append(mat); o.location=HDR; return o
class Film(F2.Film):
    def __init__(s):
        super().__init__(); D,R=s.D,s.R; M=D['M']; col=char.COL; ob=lambda n:[o for o in bpy.data.objects if o.name==n or o.name.startswith(n+'.')][0]
        # the sign becomes a thing that can be carried
        e=D['SIGN']=empty('SIGN',None,tuple(SG))
        for o in [ob('sign16'),ob('signt')]: L=Vector(o.location); o.parent=e; o.location=L-SG
        D['CLK']=ob('CLOCK')
        lite=dock.brick_mat(); lite.name='brick_clean'
        for n in lite.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED': b=n
        l=b.inputs['Base Color'].links[0]; mx=lite.node_tree.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[0].default_value=.55; mx.inputs[7].default_value=(.34,.40,.36,1); lite.node_tree.links.new(l.from_socket,mx.inputs[6]); lite.node_tree.links.new(mx.outputs[2],b.inputs['Base Color'])
        D['pc']=plate('patchC',[(CK.x+.36*math.cos(a),CK.z+.36*math.sin(a)) for a in np.linspace(0,2*PI,48,endpoint=False)][::-1],lite)
        D['ps']=plate('patchS',[(SG.x-.47,SG.z-.27),(SG.x-.47,SG.z+.27),(SG.x+.47,SG.z+.27),(SG.x+.47,SG.z-.27)][::-1],lite)
        for x,z in((CK.x,CK.z+.05),(SG.x-.38,SG.z+.18),(SG.x+.38,SG.z+.18)): bx('peg',(x,3.15,z),(.016,.05,.016),M['metal'],None,3,0,.004,.01)
        # one box on a platform cart
        cc0=[o for o in D['cart'].children if o.name=='cc0'][0]; D['cc0']=cc0; bx('ltop',(0,0,.690),(.60,.44,.026),M['steel'],D['cart'],61,.5,.012,.016)
        bx('ped',(0,0,.46),(.40,.30,.205),M['drum'],D['cart'],62,.5,.03,.02)
        D['rail']=[o for o in D['cart'].children if o.name.split('.')[0] in('post','bar')]
        g=bpy.data.materials['dew'].node_tree.nodes['Principled BSDF'].inputs; g['Base Color'].default_value=(.20,.24,.28,1); g['Roughness'].default_value=.10; g['Specular IOR Level'].default_value=1; g['Coat Weight'].default_value=1
        # the truck, backed up to the dock with its door open
        T=D['TRK']=empty('TRK',None,(0,3.66,-.03)); w=1.40; d=3.1; h=2.62
        bx('tf',(0,d/2,0),(w,d/2,.035),M['steel'],T,63,0,.01,.05); bx('tr',(0,d/2,h),(w,d/2,.04),M['truck'],T,63,0,.01,.05); bx('tb',(0,d,h/2),(w,.04,h/2),M['truck'],T,64,0,.01,.05)
        for q in(-1,1): bx('ts',(q*w,d/2,h/2),(.04,d/2,h/2),M['truck'],T,65,0,.01,.05); bx('te',(q*w,-.02,h/2),(.07,.04,h/2+.04),M['truckred'],T,66,.4,.02,.022)
        l=bpy.data.lights.new('trk','AREA'); l.energy=34; l.size=.7; l.color=(1,.80,.55); o=bpy.data.objects.new('trk',l); col.objects.link(o); o.parent=T; o.location=(0,.8,h-.12); D['tl']=l
        D['fr']=[]
        for n,(x,y,z) in enumerate([(x,y,z) for y in(2.62,1.66) for z in(.32,.88,1.44) for x in(-.66,.66)][:11]): r=np.random.default_rng(n); c=F2.dup(D['cc1'],'F%d'%n,(x+r.normal(0,.02),y+r.normal(0,.03),z),col); c.parent=T; c.rotation_euler=(0,0,r.normal(0,.04)); c.scale=(1.0,1,1.2); D['fr'].append(c)
        c=D['cnt']; 
        for q in(13,14,15): D['num']['%02d/12'%q]=text('n%d'%q,'%02d/12'%q,.50,M['cream'],c,(0,-.092,-.005),ext=.005,track=1.06)
    def set(s,i):
        t=i/12; R,D=s.R,s.D; shot=[k for k,v in CUT.items() if t>=v-1e-6][-1]; u=t-CUT[shot]; n=i-int(round(CUT[shot]*12)); k=lambda *a: float(K(u,*a)); kn=lambda *a: float(K(n,*a)); kv=lambda *a: Vector(K(n,*a))
        # borrow the built can insert; it also puts every v2 prop in a known state
        F2.Film.set(s,75+min(n+3,17) if shot=='tab' else 75); D['far']and None
        for e in ('stack','stackR','cab','rear','can2'): s.show(D[e],False)
        for e in D['far']+[D['carry'],D['fly'],D['cc0']]: s.show(e,False)
        for e in ('TRK','SIGN','CLK','cart','drum','can'): s.show(D[e],True)
        s.show(D['cc0'],False)
        for o in D['rail']: o.hide_render=o.hide_viewport=True
        for o in R['puff']: o.scale=(0,0,0)
        D['joint'].hide_render=True; s.fin.hide_render=s.fin.hide_viewport=True
        D['SIGN'].location=SG; D['SIGN'].rotation_euler=(0,0,0); D['CLK'].location=CK; D['CLK'].rotation_euler=(0,0,0); D['TRK'].location=(0,3.66,-.03); D['clk'].energy=22; D['tl'].energy=34
        for l in D['hl']: l.energy=0
        if shot=='tab': s.fin.hide_render=False if n<4 else True; s.fin.hide_viewport=s.fin.hide_render; s.show(D['cart'],False); D['drum'].location=(.40,-1.20,.112); D['drum'].rotation_euler=(0,0,0); D['strip'].data.energy=46; D['kick'].data.energy=900; s.count('11/12'); bpy.context.view_layer.update(); return shot
        dock.light(D,0,0); dock.clock(D,4,58); D['strip'].data.energy=0; D['sodium'].energy=520; D['key'].data.energy=430; D['eye'].data.energy=26; D['fill'].data.energy=95; D['kick'].data.energy=260; D['bulbm'].inputs['Emission Strength'].default_value=26
        jaw,wide=lips(t); j=dict(jaw=jaw,wide=wide,jawz=wob(i,1,.012)*jaw); swing=0; doorz=2.93; rig=0; lampx=0; num='11/12'; tl=(0,0,0); can=(1.02,-1.08,1.06); canon=True
        D['cart'].location=(0,-1.45,0); D['cart'].rotation_euler=(0,0,0); D['cc1'].location=(.02,.01,.945); D['drum'].location=(1.04,-.95,0); D['drum'].rotation_euler=(0,0,0); D['tabo'].rotation_euler=(0,0,0)
        base=s.base=dict(handR=((-.76,-.24,1.03),(.25,.55,.55)),handL=((.76,-.24,1.03),(.25,-.55,-.55)),elbowR=(-1,.55,-.15),elbowL=(1,.55,-.15),lid=.50,brow=-.25,anger=.10)
        wide_cam=lambda b=0:s.camera((.30,-8.3,1.42+b),(.02,3,2.38),50,(0,.3,1.6),5.6)
        def rs(p,root,yaw): q=Matrix.Rotation(-yaw,3,'Z')@(Vector(p)-Vector(root)); return tuple(q)
        run=lambda n:(dict(footL=((.30,-.36,.33),(.1,0,-.1)),footR=((-.30,.34,.30),(.55,0,.1))) if n%2 else dict(footL=((.30,.34,.30),(.55,0,-.1)),footR=((-.30,-.36,.33),(.1,0,.1))))
        if shot=='slump': # dead weight on the last box; only the fingers still work
            hit=max(0,u-.17); b=math.exp(-hit*7)*math.cos(hit*40)*(u>=.16); fall=k((0,1),(.17,0)); w=k((.75,0),(1.45,1)); hop=.05*abs(math.sin(w*3*PI))*(w<1); up=k((1.9,0),(2.4,1)); br=math.sin(u*3)
            can=Vector((.98,-1.08,1.06+.04*max(0,math.sin((u-.17)/.2*PI))*(.17<u<.37))); h0=Vector((1.30,-.62,1.16)); h1=can+Vector((.02,.17,.17)); hL=h0.lerp(h1,w)+Vector((0,0,hop+.30*fall))
            root=(0,.06,0); jw=min(1,j['jaw']*1.35); j['jaw']=jw*.80; lift=.30*jw; D['cart'].rotation_euler=(.02*b,0,.01*b); D['cc1'].location=(.02,.01,.945-.02*b)
            st=dict(base,**j,root=root,hips=(0,.05,-.02+.10*fall),hiprot=(.17-.16*fall,0,.0),chest=(.37-.42*fall+.012*br-.05*jw,.04,.0),neck=(.03-.18*fall,0,0),head=(-.36-lift-.10*fall-.05*b,.26*(1-fall),.10),handL=(rs(hL,root,0),(.0,0,0)),elbowL=(1,.6,.1),handR=((-.80,-.98,.86+.01*br+.35*fall),(.2,.2,.2)),elbowR=(-1,.1,.2),
                lid=max(.62-.12*k((.5,0),(.7,1)),1.05*blink(u,1.30)),brow=k((0,.2),(.17,-.6),(.5,.6),(1.6,.75),(2.4,.3)),anger=-.10,look=(.50*k((.6,0),(.85,1),(1.35,1),(1.6,.6),(2.0,.8)),.10),breath=2.0*br,earL=-.35+.6*b,earR=-.35-.6*b,squint=.4)
            char.pose(R,st); D['key'].data.energy=430; D['kick'].data.energy=420; swing=.20*math.exp(-hit*1.0)*math.sin(hit*8)*(u>.16); s.camera((.36,-7.15+.12*u,1.95+.03*b),(.17,1.4,2.10),54,(0,-1.1,1.6),4.5)
        elif shot=='sip': # one long pull, dead still, then somebody switches him on
            s.show(D['drum'],False); s.show(D['cart'],False); H=1.37; hot=u>=H-1e-6
            U=k((0,.45),(.17,1),(.66,1),(.95,.26),(9,.26)); B=k((0,.3),(.17,1),(.66,1),(.95,.10),(H-.09,.10),(H,-.12),(9,-.06)); Y=k((0,.14),(.17,.34),(.66,.34),(.95,0),(9,0)); mo=.88*k((0,.3),(.17,1),(.80,1),(.96,0),(9,0)); gl=max(0,1-abs(u-.5)/.14); mo*=1-.55*gl
            e=k((H-.05,0),(H,1),(H+.25,.25),(9,.15)); jt=k((1.55,0),(1.67,1),(2.10,1),(2.25,.3)); vb=(.012*(1 if i%2 else -1))*k((1.60,0),(1.70,1),(9,1)); C=dict(chest=(-.08*B-.05*e,0,.05+vb),hips=(0,0,.05*e)); hd=(.05-.34*B-.03*gl-.05*jt,vb,Y+vb)
            hL,can,tl=s.drink(u,U,j,hd,C,mo)
            st=dict(base,**{**j,'jaw':mo+.30*jt,'wide':1.0*jt},**C,handL=hL,elbowL=(1,.1,-.6),head=hd,lid=k((0,.55),(.17,.93),(.80,.93),(.95,.62)) if not hot else .0,brow=k((0,-.3),(.2,-.9),(.7,-.6),(.95,-.35)) if not hot else k((H,1.35),(H+.25,1.05),(2.25,1.0)),anger=.05 if not hot else -.22,squint=0 if hot else .3,look=(-Y,.34*B),earL=.6*e+2*vb,earR=.6*e-2*vb,breath=gl*2+2.4*jt)
            char.pose(R,st); s.camera((-.42,-6.5+.35*k((H,0),(2.25,1)),2.02),(.16,-.5,2.05),74,(.1,-.8,2.0),2.8)
        elif shot=='load':
            canon=False; CT=lambda y,r=PI:(D['cart'].__setattr__('location',(0,y,0)),D['cart'].__setattr__('rotation_euler',(0,0,r))); inT=lambda x,y,z:(x,y,z); b=0
            num='11/12' if n<10 else '12/12' if n<30 else '13/12' if n<45 else '14/12' if n<72 else '15/12'
            CT(4.25,0); D['drum'].location=(.78,4.30,0) if n>=30 else (.68,-.10,0)
            sg_in=((-.62,4.02,.62),(-.30,.10,.12)); ck_in=((.10,3.98,1.42),(-.25,.2,-.1))
            if n>=45: D['SIGN'].location,D['SIGN'].rotation_euler=sg_in
            if n>=72: D['CLK'].location,D['CLK'].rotation_euler=ck_in
            fast=dict(lid=.04,brow=.75,anger=-.15)
            if n<14: # the job: the last box goes in
                y=[-.95,-.95,-.80,-.35,.25,.85,1.45,1.95,2.20,2.25][min(n,9)]; cz=[.10,.16,1.25,2.12,2.18,2.10,2.18,2.12,1.55,0][min(n,9)]; cdy=[1.05,1.05,.85,.12,.10,.10,.10,.10,1.25,0][min(n,9)]
                CT(4.25,0) if n>=9 else CT(y+cdy,0); D['cart'].location.z=cz if n<9 else 0; D['cart'].rotation_euler=([0,0,-.10,.05,.05,.05,.05,.10,-.25,0][min(n,9)],.05*(-1)**n*(2<=n<8),0)
                if n<10:
                    low=n<2; hh=lambda q:((q*.60,-.95 if low else -.90 if n in(2,8) else -.06,cz+.14),(0,0,0)); st=dict(base,**fast,yaw=PI,root=(0,y,0),hips=(0,.05,-.28*low+.04*(n>2)),hiprot=(.20*low,0,0),chest=(.36*low-.10*(2<n<8)+.30*(n>=8),0,.05*(-1)**n),neck=(-.2*low,0,0),head=(-.1,0,0),handL=hh(1),handR=hh(-1),elbowL=(1,.2,.2),elbowR=(-1,.2,.2),**(run(n) if n>2 else {}))
                    b=.05 if n==9 else 0
                else: a=(n-9)/5; P=Vector((0,2.30,0)).lerp(Vector((.68,.75,0)),a); st=dict(base,**fast,yaw=PI*(1-min(1,a*1.6)),root=tuple(P),hips=(0,0,.04),chest=(.12,0,.1*(-1)**n),handL=((.66,-.45 if n%2 else .2,1.15),(-.6,0,0)),handR=((-.66,.2 if n%2 else -.45,1.15),(-.6,0,0)),**run(n))
            elif n<33: # not the job: the drum
                sq=kn((14,.2),(16,1),(19,1),(20,.35),(22,0),(33,0)); up=kn((19,0),(20,.10),(22,.42),(29,.50)); a=float(np.clip((n-20)/9,0,1)); a=a*a*(3-2*a); yaw=PI*float(np.clip((n-20)/5,0,1)); P=Vector((.68,.55,0)).lerp(Vector((.30,2.35,0)),a) if n<30 else Vector((.35,2.35,0)); rock=.13*(-1)**(n//2)*(20<=n<30); str_=(-1)**n*.012*(16<=n<20)
                f=Vector((math.sin(yaw),-math.cos(yaw),0)); lean=kn((19,0),(22,-.30),(28,-.26),(29,-.36),(30,.42),(33,.1))
                if n<30: dl=P+f*.66; D['drum'].location=(dl.x+str_,dl.y,up); D['drum'].rotation_euler=(0 if n<20 else -.16*math.cos(yaw),rock,0)
                if n==30: D['drum'].location=(.72,3.75,.42); D['drum'].rotation_euler=(-.5,.2,0); num='12/12'
                hz=lambda q:((q*.47+str_,-.60,.62+up-.02),(.0,0,-q*.35)); thr=lambda q:((q*.45,-.95,1.25),(-.3,0,-q*.2))
                st=dict(base,lid=.10,brow=.2,anger=.12,yaw=yaw,root=(P.x,P.y,0),hips=(0,-.02,-.30*sq-.06*(20<=n<30)),hiprot=(.10*sq,0,0),chest=(.42*sq+lean,0,rock*.5),neck=(-.2*sq,0,0),head=(-.12*sq-.4*min(0,lean),rock,0),handL=(hz if n<30 else thr)(1),handR=(hz if n<30 else thr)(-1),elbowL=(1,.4,-.3),elbowR=(-1,.4,-.3),jaw=.25*(16<=n<30),footL=((.36,-.12 if n<20 or n%2 else .10,.15+(.10 if 20<=n<30 and n%2 else 0)),(0,0,-.2)),footR=((-.36,.0,.15+(.10 if 20<=n<30 and n%2==0 else 0)),(0,0,.2)),breath=2*(n<20))
                b=.03 if n in(31,) else 0
            elif n<74: # the sign, then the clock
                c=n>=47; m=n-47 if c else n-33; X=CK.x if c else SG.x; obj=D['CLK'] if c else D['SIGN']; Z=CK.z if c else SG.z; hw=.40 if c else .50
                fr=Vector((-.62,2.0,0)) if c else Vector((.35,2.2,0)); go=min(1,(m+1)/3); P=fr.lerp(Vector((X,2.28,0)),go); jz=[0,0,0,0,0,.55,.90,.94,.90,.42,0,0,0,0][min(m,13)]; cr=[0,0,.3,1,1,0,0,0,0,0,1,.6,.2,0][min(m,13)]
                yaw=PI; root=(P.x,P.y,jz); st=dict(base,**fast,yaw=yaw,root=root,hips=(0,0,-.30*cr),hiprot=(.12*cr,0,0),chest=(.30*cr-.10*(jz>0),0,0),neck=(-.25,0,0),head=(-.35*(1-cr),0,0))
                if m<3: st.update(run(n),yaw=PI+(.7 if c else -.7)*(1-go)*-1)
                hold=False
                if 3<=m<=4: st.update(handL=((.72,.10,.85),(-.8,0,0)),handR=((-.72,.10,.85),(-.8,0,0)))
                elif m==5: st.update(handL=((.42,-.45,2.25),(-.3,0,0)),handR=((-.42,-.45,2.25),(-.3,0,0)))
                elif 6<=m<=8: 
                    q=[0,.10,-.16][m-6]; obj.rotation_euler=(-.10*(m-6),q,0); obj.location=(X,3.15-.06*(m-6),Z-.03*(m-6)); hold=True
                elif 9<=m<=13:
                    oz=[3.05,2.62,2.72,2.70,2.70][m-9]; obj.location=(P.x,P.y+.42,oz); obj.rotation_euler=(-.10,.06*(-1)**m,0); hold=True
                if 5<=m<=9: d=.12*(-1)**m; st.update(footL=((.26,.10+d,.05),(.7,0,-.1)),footR=((-.26,.10-d,.05),(.7,0,.1)))
                if hold:
                    ol=Vector(obj.location)-Vector((0,0,.16 if c else .20))
                    st.update(handL=(rs(ol+Vector((-hw,-.10,-.02)),root,yaw),(0,0,-.4)),handR=(rs(ol+Vector((hw,-.10,-.02)),root,yaw),(0,0,.4)))
                if not c and m>=11: # flung in without looking
                    if m==11: obj.location=(.02,3.0,2.05); obj.rotation_euler=(-.3,.5,0); st.update(yaw=PI-.35,chest=(.30,0,.2),handL=((.50,-1.0,1.7),(-.3,0,0)),handR=((-.50,-1.0,1.7),(-.3,0,0)))
                    else: obj.location,obj.rotation_euler=sg_in; st.update(yaw=PI-.35+.3*(m-11),chest=(.25,0,0),handL=((.55,-.9,1.35),(-.3,0,0)),handR=((-.55,-.9,1.35),(-.3,0,0)))
                if c and m>=11: # he reads it. it is five. he nods. he ships it.
                    dock.clock(D,5 if m>=14 else 4,0 if m>=14 else 59); a=float(np.clip((m-10)/3,0,1)); yaw=PI-(PI-.10)*a; P=Vector((X,2.28,0)).lerp(Vector((-.42,.55,0)),a); root=(P.x,P.y,0); f=Vector((math.sin(yaw),-math.cos(yaw),0)); r_=Vector((math.cos(yaw),math.sin(yaw),0)); us=1 if m in(17,18,19,20,21,22) else 0; nod=[.26,.30,.02,.22,.0][min(max(m-19,0),4)] if 19<=m<23 else 0
                    lw=float(np.clip((m-10)/3,0,1)); ol=(P+f*.42+Vector((0,0,2.70)))*(1-lw)+(P+Vector((1.10,-.50,2.34)))*lw; cyaw=yaw*(1-lw)-.38*lw; hy=.62*lw
                    st=dict(base,lid=.06,brow=.5+.7*(m in(14,15,16))+.4*us,anger=-.12,yaw=yaw,root=root,hips=(0,0,-.02),chest=(.04,0,.22*lw),neck=(.0,0,.25*lw),head=(-.14*lw*(1-us)+nod,.0,hy*(1-us)-.35*us*lw),look=(.30*lw*(1-us),.05),handL=(rs(ol+Vector((.06,.17,-.43)),root,yaw),(-.2,0,0)),handR=(rs(ol+Vector((-.40,.10,-.10)),root,yaw) if lw<.7 else (-.74,-.20,1.0),(0,0,0)),elbowL=(1,.3,-.6),elbowR=(-1,.3,-.6)); obj.location=ol; obj.rotation_euler=(-.05*lw,.08*lw,cyaw)
                    if m>=23: # over the shoulder, into the truck
                        a=min(1,(m-22)/2); yaw=.10+(PI*.92-.10)*a; f=Vector((math.sin(yaw),-math.cos(yaw),0)); st.update(yaw=yaw,lid=.30,brow=-.3,chest=(.05+.25*(m>=24),0,0),handL=((.42,-.86-.12*(m>=24),1.45+.1*(m==23)),(0,0,.2)),handR=((-.42,-.86-.12*(m>=24),1.45+.1*(m==23)),(0,0,-.2)))
                        if m==23: obj.location=P+f*.98+Vector((0,0,1.95)); obj.rotation_euler=(-.2,0,yaw)
                        elif m==24: obj.location=(.45,2.60,2.30); obj.rotation_euler=(-.8,.9,0)
                        else: obj.location,obj.rotation_euler=ck_in
            else: # looks round for more. there is no more
                a=(n-73)/4; st=dict(base,yaw=PI*.92*(1-a)+PI*a,root=tuple(Vector((-.42,.55,0)).lerp(Vector((0,2.2,0)),a)),lid=.3,head=(0,0,[-.7,.0,.7,.3][min(3,n-74)]),**run(n))
            char.pose(R,dict(st)); swing=.05*math.sin(t*3); lampx=float(K(n,(3,0),(4,.35),(5,.75),(7,.95),(9,.80),(11,-.30),(13,.18),(15,-.08),(17,0),(99,0))); wide_cam(b)
            if 36<=n<43: s.camera((1.75,.35,2.75),(-.85,2.95,2.62),33,(-.8,2.4,2.8),5.6)
            if 60<=n<70: s.camera((.30,-6.6,2.0),(.06,.4,2.10),66,(-.2,.0,2.1),4)
        elif shot=='slam':
            canon=False; num='15/12'; CTy=4.25; D['cart'].location=(0,CTy,0); D['cart'].rotation_euler=(0,0,0); D['drum'].location=(.78,4.30,0); D['SIGN'].location,D['SIGN'].rotation_euler=(-.62,4.02,.62),(-.30,.10,.12); D['CLK'].location,D['CLK'].rotation_euler=(.10,3.98,1.42),(-.25,.2,-.1); dock.clock(D,5,0)
            a=np.clip((u-.25)/.34,0,1); hit=max(0,u-.59); b=math.exp(-hit*8)*math.cos(hit*48)*(u>=.59); doorz=max(0,2.93*(1-a*a))+.02*abs(b); swing=.16*math.exp(-hit*1.1)*math.sin(hit*9)*(u>.59); pull=k((0,.3),(.25,1),(.59,-.6),(.85,0)); y=2.30; hz=min(1.98,doorz+.45) if u<.59 else 1.0
            if u<.85: hh=lambda q:((q*.17,-.86,hz),(0,0,0)); st=dict(base,lid=.3,yaw=PI,root=(0,y,0),hips=(0,0,.04*pull-.16*a*math.exp(-hit*5)),chest=(-.10*pull*(u<.25)+.36*a*math.exp(-hit*4),0,0),head=(.05,0,0),handL=hh(1),handR=hh(-1),elbowL=(1,.3,-.4),elbowR=(-1,.3,-.4))
            else: # turns his back on it and dusts his hands: twice, like any other day
                a=min(1,(u-.85)/.42); yaw=PI*(1-a); P=Vector((0,2.30,0)).lerp(Vector((-.34,.10,0)),a); c=[0,.20][n%2] if u>1.2 else .16; dz=.10*(1 if (n//2)%2 else -1)*(u>1.2); st=dict(base,lid=.05,brow=.7,anger=-.1,yaw=yaw,root=tuple(P),handL=((.17+.5*c,-1.0,1.22+1.3*dz),(0,0,1.1)),handR=((-.17-.5*c,-1.0,1.22-1.3*dz),(0,0,-1.1)),elbowL=(1,.1,-.5),elbowR=(-1,.1,-.5),chest=(.05,0,0),head=(.16,0,0),look=(0,.3),**(run(n) if u<1.2 else {}))
            char.pose(R,st); dock.light(D,0,0,float(a) if u<.85 else 1); D['tl'].energy=34*(doorz>.1); (wide_cam(.05*b) if u<.80 else s.camera((.12,-6.6,1.55),(.06,3,3.02),50,(-.2,-.2,2.0),5))
        else: # nothing left. he looks for the time
            canon=False; num='15/12'; doorz=0; s.show(D['TRK'],False); s.show(D['cart'],False); s.show(D['drum'],False); s.show(D['SIGN'],False); s.show(D['CLK'],False); dock.light(D,0,0,1)
            j['jaw']*=.72; tn=k((.40,0),(.72,1),(1.20,1),(1.46,0)); ey=k((.28,0),(.38,1),(1.22,1),(1.34,0)); dn=k((.05,0),(.30,1)); vb=.010*(-1)**i; rb=k((2.45,0),(2.75,1)); ht=k((2.83,0),(3.20,1)); canon=rb>.95; br=math.sin(u*9)
            hp=lambda q:(tuple(np.array([q*.25,-1.0,1.22+.13*q*(-1)**(n//2)])*(1-dn)+np.array([q*.78,-.12,.98])*dn),(-.2*dn,0,q*1.1*(1-dn))); c1=Vector((.56,-.86,1.50)); c0=Vector((.60,.42,.95)); mid=Vector((.98,-.30,1.12)); cp=c0*(1-ht)**2+mid*2*ht*(1-ht)+c1*ht*ht; can=(-.34+cp.x,.10+cp.y,cp.z); tl=(-.06,.06,.12)
            st=dict(base,**j,yaw=.95*tn,root=(-.34,.10,.02*abs(math.sin(u*9))*(tn<.5)),hips=(0,0,.01),chest=(-.03-.20*tn,vb,.25*tn),neck=(-.02-.25*tn,0,.35*tn),head=(.02-.36*tn,vb-.10*tn+.10*k((1.46,0),(1.7,1)),.55*tn),look=(.55*ey*(1-tn)+.25*tn,-.35*ey),handL=(tuple(np.array(hp(1)[0])*(1-rb)+np.array([c0.x+.02,c0.y+.17,c0.z+.09])*rb),(-.1,0,.1)) if rb<=.95 else ((cp.x+.02,cp.y+.17,cp.z+.09),(-.06,.06,.1)),handR=hp(-1),elbowL=(1,.3,-.5),elbowR=(-1,.5,-.3),
                lid=max(.05,1.05*blink(u,1.42)),brow=k((0,.7),(.9,1.1),(1.5,.8),(3.0,.9)),anger=-.16,earL=.35*tn+2*vb,earR=.35*tn-2*vb,breath=1.6*br)
            char.pose(R,st); D['key'].data.energy=430; D['clk'].energy=30; D['kick'].data.energy=380; swing=.10*math.exp(-(u+.9)*.8)*math.sin((u+.9)*8); s.camera((.12-.02*u,-6.6+.05*u,1.55),(.06,3,3.02),50,(-.2,-.6,2.0),5)
        s.show(D['can'],canon); D['can'].location=can; D['can'].rotation_euler=tl; D['door'].location.z=doorz; s.count(num)
        for q,yy in(('key',-4.0),('fill',-4.4),('eye',-5.4),('kick',1.6)): D[q].location.y=yy
        D['lamp'].rotation_euler=(.25*swing+lampx,swing,0); bpy.context.view_layer.update(); return shot
if __name__=='__main__':
    F=Film(); out,W,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.makedirs(out,exist_ok=True); F.setup(W,spp); L=[]
    for q in sys.argv[4].split(','): L+=list(range(int(q.split('-')[0]),int(q.split('-')[1])+1)) if '-' in q else [int(q)]
    for i in L: F.sc.cycles.seed=i; F.set(i); F.sc.render.filepath=os.path.join(os.path.abspath(out),'f%04d.png'%i); t=time.time(); bpy.ops.render.render(write_still=True); print('FRAME',i,round(time.time()-t,1),flush=True)

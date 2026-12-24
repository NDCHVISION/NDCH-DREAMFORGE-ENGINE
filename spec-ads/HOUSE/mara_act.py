from kit2 import *; import bag, mara_times as T
LP=Lips('vo/lips_mara.json',T.VO); CUT=T.CUT; G=9.0
def water(s,t):
    """clear glass beads: a stream out of the jug, bounces off the pack, some stay put"""
    W=T.POUR; U,F=blob_unit(12,8); vv=[];ff=[];n=0; rg=np.random.default_rng(3); S=s.R['surf']; N=430
    t0s=np.sort(rg.uniform(W[0]+.28,W[1]-.12,N))
    for k in range(N):
        a=t-t0s[k]; r1,r2,r3,r4,r5=rg.uniform(-1,1,5); sz=.020+.022*abs(r5)
        if a<0: continue
        p0=V([.10+.05*r1,-.10+.05*r2,2.74]); v0=V([-.42+.12*r3,-.10+.10*r4,-.6]); th=(-.6+math.sqrt(.36+2*G*(2.74-1.72)))/G
        if a<th: p=p0+v0*a+V([0,0,-.5*G*a*a]); st=1+2.4*a
        else:
            b=a-th; h=p0+v0*th+V([0,0,-.5*G*th*th]); ang=r1*3.1; sp=.55+.75*abs(r3); v=V([math.sin(ang)*sp,-abs(math.cos(ang))*sp*1.1-.1,1.1+1.2*abs(r4)]); p=h+v*b+V([0,0,-.5*G*b*b]); st=1+.8*b
            if p[2]<.02:
                q=(v[2]+math.sqrt(v[2]**2+2*G*max(h[2]-.02,0)))/G; p=h+v*q; p[2]=.012; p=p+V([v[0],v[1],0])*.05*min(1,(b-q)*4); 
                if p[1]<-1.28 or t>CUT['s3']: continue
                M=V([sz*1.5,sz*1.5,sz*.45]); vv.append(U[:,[1,2,0]]*M+p); ff+=[tuple(i+n for i in f) for f in F]; n+=len(U); continue
            if abs(p[0])<.6 and p[1]>-.40 and p[2]<1.70: continue
        vv.append(U[:,[1,2,0]]*V([sz/math.sqrt(st),sz/math.sqrt(st),sz*st])+p); ff+=[tuple(i+n for i in f) for f in F]; n+=len(U)
    if vv: remesh(s.D['water'],np.concatenate(vv),ff); s.D['water'].hide_render=False
    else: s.D['water'].hide_render=True
    vv=[];ff=[];n=0
    for p,r,d in s.D['stay']:
        a=t-(W[0]+.55+d*1.0)
        if a<0 or t>T.SHAKE+.05+.25*d: continue
        run=0 if d<.62 else min(.16,.05*a*(d-.55)*3); q=S.on(p[0],p[2]-run,.004); u=min(1,a*8); vv.append(U[:,[1,2,0]]*V([r,r*.62,r*1.12])*u+q); ff+=[tuple(i+n for i in f) for f in F]; n+=len(U)
    if vv: remesh(s.D['bead'],np.concatenate(vv),ff); s.D['bead'].hide_render=False
    else: s.D['bead'].hide_render=True
def act(s,i):
    t=i/12; s.doboil(i); s.D['jug'].location=(9,0,0); water(s,t); o,w=LP(t); shot=[k for k,v in CUT.items() if t>=v-1e-6][-1]; f=lambda *k:float(K(t,*k))
    Z0,Z1=T.ZIPO,T.ZIPC
    sl=f((Z0,0),(Z0+.55,1),(Z1,1),(Z1+.50,0),(99,0)); rest=.10*f((Z0+.2,0),(Z0+.7,1),(Z1,1),(Z1+.3,0)); 
    st=dict(slide=sl,open=max(o*.92,rest),wide=w,smile=f((0,0),(2.9,0),(3.3,.35),(3.9,.1),(9.6,0),(10.6,.25),(13.4,-.25),(14.8,-.1),(16.6,.3),(99,.0)))
    st['pull']=.55*math.exp(-max(0,t-Z0-.5)*2.2)*math.sin(max(0,t-Z0-.5)*13)*(t>Z0+.5)-.75*(Z0<t<Z0+.5)+.75*(Z1<t<Z1+.45)+.45*math.exp(-max(0,t-Z1-.5)*2.4)*math.sin(max(0,t-Z1-.5)*13)*(t>Z1+.5)+.05*o*math.sin(t*21)
    br=.012*math.sin(t*2*math.pi/2.5)
    hx=f((0,0),(1.10,0),(1.25,.035),(1.9,0),(2.45,0),(2.62,-.05),(3.6,0),(4.2,.0),(4.5,.04),(5.6,-.035),(7.0,0),(7.3,.05),(7.8,0),(10.0,0),(10.3,.05),(11.0,.02),(11.7,-.04),(13.2,.03),(13.6,0),(14.6,0),(99,0))
    nod=f((0,0),(1.1,0),(1.3,.04),(2.0,0),(2.45,.05),(3.4,0),(4.3,.03),(6.8,0),(7.15,-.05),(7.8,-.06),(8.05,.07),(9.4,.07),(9.8,0),(11.8,.03),(12.9,0),(13.65,.04),(14.5,0),(99,0))
    shake=0
    if T.SHAKE<t<T.SHAKE+.42: shake=.16*math.sin((t-T.SHAKE)*2*math.pi*5.5+1.2)*(1-(t-T.SHAKE)/.5)
    hit=(T.POUR[0]+.75<t<T.POUR[1]+.2)
    st.update(lean=nod,roll=hx+wob(i,2,.012)*hit,rot=(0,0,shake+f((0,.0),(9.7,.0),(11.7,.06),(14.8,0),(99,0))),squash=br+.03*o-.05*hit+wob(i,3,.010)*hit)
    lid=f((0,.42),(Z0+.05,.42),(Z0+.35,.16),(1.1,.30),(3.9,.30),(7.7,.24),(8.05,.24),(8.2,1.1),(9.62,1.1),(9.9,.62),(10.05,.40),(10.9,.42),(11.7,.36),(13.4,.46),(13.62,.50),(14.8,.40),(16.8,.30),(T.SHAKE,.3),(T.SHAKE+.1,1.0),(T.SHAKE+.45,.30),(Z1+.4,.42),(99,.42)); bl=blink(t,1.02,2.32,4.05,6.0,11.2,13.45,15.1)
    lx=f((0,-.42),(Z0,-.42),(Z0+.55,.42),(.95,.42),(1.08,0),(2.38,0),(2.55,.44),(3.35,.44),(3.55,0),(7.2,0),(7.45,.28),(8,.28),(9.7,0),(12.0,0),(13.4,0),(Z1,.42),(Z1+.5,-.42),(99,-.42)); ly=f((0,.22),(Z0,.22),(.95,.24),(1.08,0),(2.38,0),(2.55,.26),(3.35,.26),(3.55,0),(7.2,0),(7.45,-.42),(8,-.42),(9.7,-.0),(10.0,0),(14.8,.05),(15,.40),(16.8,.40),(17,.0),(Z1,.22),(99,.22))
    bw=f((0,.0),(Z0,.0),(Z0+.3,.8),(1.1,.1),(2.45,.1),(2.7,.7),(3.7,.1),(4.2,.3),(6.9,.0),(7.2,.6),(8.0,.6),(8.15,-1.1),(9.6,-1.1),(9.95,.2),(10.15,.9),(10.8,.7),(11.7,.0),(13.3,.0),(13.6,-.45),(14.8,-.45),(15.1,.4),(17,.2),(Z1,0),(99,0)); 
    st.update(lid=max(lid,bl*1.15),look=(lx,ly),brow=bw,anger=f((0,0),(8,0),(8.15,.25),(9.6,.25),(10,0),(13.4,0),(13.7,-.08),(99,0)),squint=f((0,.15),(8,.1),(8.2,.9),(9.6,.9),(9.95,.3),(99,.15))); st['browL']=bw+f((0,0),(9.9,0),(10.15,.5),(11,.4),(11.7,.0),(13.5,.0),(13.7,.55),(14.8,.5),(15,0)); st['browR']=bw
    # hands: rest, present the canvas, invite, shield nothing, shrug, point at the stitching
    rL=((.82,-.24,.60),(0,.12,0)); rR=((-.82,-.24,.60),(0,-.12,0)); mix=lambda a,b,u:(tuple(V(a[0])*(1-u)+V(b[0])*u),tuple(V(a[1])*(1-u)+V(b[1])*u))
    pres=((-.66,-.74,.98),(.35,.9,.25)); opn=((.98,-.55,1.20),(.4,-1.0,-.2)); opnR=((-.98,-.55,1.20),(.4,1.0,.2)); pt=((.30,-.80,.80),(.15,-2.5,.3))
    uR=f((0,0),(4.2,0),(4.55,1),(6.3,1),(6.7,0)); uO=f((0,0),(7.0,0),(7.3,1),(8.0,1),(8.25,0),(99,0)); uS=f((0,0),(13.45,0),(13.7,1),(14.8,1)); uP=1 if shot=='s4' else 0
    hR=mix(rR,pres,uR); hR=mix(hR,opnR,max(uO*.9,uS*.8)*(t<14.8)); hL=mix(rL,opn,max(uO,uS*.8)*(t<14.8)); 
    if uP: q=f((14.8,0),(15.15,1),(16.9,1)); tr=f((15.1,-.30),(16.7,.26)); hL=((tr+.10,-.86-.25*(1-q),.34),(.15,.62,.12)); st['elbow']=0
    st.update(handL=hL,handR=hR); bag.pose(s.R,st)
    if T.POUR[0]-.75<t<T.POUR[1]+.6:
        u=f((T.POUR[0]-.70,0),(T.POUR[0]-.05,1),(T.POUR[1]+.05,1),(T.POUR[1]+.5,0)); tl=f((T.POUR[0]-.15,0),(T.POUR[0]+.30,1),(T.POUR[1]-.25,1),(T.POUR[1]+.05,.1)); j=s.D['jug']; j.location=(.62+1.6*(1-u),-.05,2.42+.10*tl+.5*(1-u)); j.rotation_euler=(0,-1.62*tl,0)
    fr=s.D.get('front')
    if shot in('s1','s5'):
        a=0 if shot=='s5' else f((0,0),(3.9,1)); s.camera((0,-6.4+.55*a,1.36),(0,-.1,1.345),72+4*a,(0,-.46,1.3),4.2)
    elif shot=='s2': a=f((3.9,0),(9.7,1)); s.camera((.55-.25*a,-7.4+.35*a,1.62),(.02,-.1,1.40),56,(0,-.45,1.3),4.5)
    elif shot=='s3': a=f((9.7,0),(14.8,1)); s.camera((-1.15+.10*a,-5.0+.45*a,1.46),(-.02,-.1,1.24),74,(-.05,-.46,1.32),4.0)
    else: a=f((14.8,0),(17,1)); s.camera((-.55+.5*a,-2.75,.60),(-.10+.16*a,-.55,.44),62,(0+.1*a,-.56,.42),5.0)

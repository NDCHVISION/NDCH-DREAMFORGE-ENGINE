"""pond.py: the pond by the west track. python3 pond.py = patch ghk.blend into ghp.blend. rings(t) = rain rings on the water, one height map per frame"""
import bpy,math,numpy as np,cv2,sys
from mathutils import Vector,Matrix
import ext as E,gh as G
R=G.R_; TILE=3.2
def water(c):
    k=E.N('M_pond'); b=k.b; b.inputs['Base Color'].default_value=(.010,.013,.009,1); b.inputs['Roughness'].default_value=.035; b.inputs['IOR'].default_value=1.33; b.inputs['Specular IOR Level'].default_value=.5
    tc=k.a('ShaderNodeTexCoord'); mp=k.a('ShaderNodeMapping'); mp.inputs[3].default_value=(1/TILE,)*3; k.c(tc.outputs['Object'],mp.inputs[0]); im=bpy.data.images.new('RINGS',768,768,float_buffer=True,is_data=True); im.generated_color=(.5,.5,.5,1); i=k.a('ShaderNodeTexImage'); i.image=im; i.interpolation='Cubic'; k.c(mp.outputs[0],i.inputs[0])
    nz=k.a('ShaderNodeTexNoise'); nz.name='CHOP'; nz.noise_dimensions='4D'; nz.inputs['Scale'].default_value=3.2; nz.inputs['Detail'].default_value=3; k.c(tc.outputs['Object'],nz.inputs[0]); h=k.math('ADD',i.outputs[0],k.math('MULTIPLY',nz.outputs[0],.55)); bp=k.a('ShaderNodeBump'); bp.name='BMP'; bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.012; k.c(h,bp.inputs['Height']); k.c(bp.outputs[0],b.inputs['Normal'])
    L=G.pond_level(); cx,cy,rx,ry=G.POND; v=[]
    for q in range(180):                                               # the sheet ends inside the mud lip, never past the bank
        a=2*math.pi*q/180; lo,hi=.4,2.
        for _ in range(20):
            m=(lo+hi)/2; lo,hi=(m,hi) if G.pond_rho(cx+rx*math.cos(a)*m,cy+ry*math.sin(a)*m)<1.045 else (lo,m)
        v.append((cx+rx*math.cos(a)*lo,cy+ry*math.sin(a)*lo,L))
    return E.me('pond',v,[tuple(range(180))],k,False,c)
_D=None
def rings(t,N=768,k=1.):
    """tileable height field of expanding rain rings at time t"""
    global _D
    if _D is None: r=np.random.default_rng(17); n=150; _D=(r.random((n,2))*N,r.uniform(.55,.95,n),r.uniform(0,1,n),r.uniform(.5,1.,n))
    P,T,ph,A=_D; h=np.zeros((N,N),np.float32); px=N/TILE
    for (x,y),T_,p,a in zip(P,T,ph,A):
        c=t/T_+p; u=c%1.; n=int(c); x=(x+n*211.7)%N; y=(y+n*157.3)%N; rad=u*.20*px; wv=.018*px; R_=int(rad+4*wv)+2; X,Y=np.meshgrid(np.arange(int(x)-R_,int(x)+R_+1),np.arange(int(y)-R_,int(y)+R_+1)); d=np.hypot(X-x,Y-y)-rad; q=a*(1-u)**1.4*np.cos(d/wv*2.2)*np.exp(-(d/(1.5*wv))**2)*min(1,u*8); np.add.at(h,(Y%N,X%N),q)
    return h*k
def set_water(t,rain=1.):
    im=bpy.data.images['RINGS']; h=rings(t,k=rain) if rain>0 else np.zeros((768,768),np.float32); a=np.ones((768,768,4),np.float32); a[...,:3]=(.5+h*.5)[...,None]; im.pixels.foreach_set(a.ravel()); im.update(); n=bpy.data.materials['M_pond'].node_tree.nodes; n['CHOP'].inputs['W'].default_value=t*.35
def reeds(c):
    """bulrush clumps on the far and uphill margins, never between him and the water"""
    r=np.random.default_rng(23); g=E.flat('M_reed',(.085,.095,.030),.7); g2=E.flat('M_reed2',(.22,.16,.070),.8); hd=E.flat('M_mace',(.055,.026,.012),.95); cx,cy,rx,ry=G.POND; L=G.pond_level(); src=[]
    for i in range(6):
        v=[];f=[];mi=[]
        for _ in range(26):
            a=r.uniform(0,6.28); q=.16*math.sqrt(r.random()); h=r.uniform(.8,1.75); ln=r.uniform(.05,.42)*h; w=r.uniform(.006,.011); az=r.uniform(0,6.28); fold=r.random()<.22; b=len(v); n=8; px=np.array([q*math.cos(a),q*math.sin(a)]); sd=np.array([-math.sin(az),math.cos(az)])
            for j in range(n+1):
                u=j/n; bend=ln*u**2.4; z=h*u-.25*ln*u**3; 
                if fold and u>.6: z-=(u-.6)*h*.95; bend+=(u-.6)*h*.5
                p=px+np.array([math.cos(az),math.sin(az)])*bend; ww=w*(1-u**3)+.0008; v+=[(p[0]-sd[0]*ww,p[1]-sd[1]*ww,z-.25),(p[0]+sd[0]*ww,p[1]+sd[1]*ww,z-.25)]
            for j in range(n): f.append((b+2*j,b+2*j+1,b+2*j+3,b+2*j+2)); mi.append(int(r.random()<.45 or fold))
        for _ in range(4):
            a=r.uniform(0,6.28); q=.12*r.random(); h=r.uniform(1.2,1.85); x,y=q*math.cos(a),q*math.sin(a); tx,ty=r.normal(0,.10,2)
            for z0,z1,rd,m in((0,h,.0035,1),(h-.17,h-.02,.0125,2)):
                b=len(v)
                for z in(z0,z1): v+=[(x+tx*(z/h)**2+rd*math.cos(k*1.0472),y+ty*(z/h)**2+rd*math.sin(k*1.0472),z-.25) for k in range(6)]
                for k in range(6): f.append((b+k,b+(k+1)%6,b+6+(k+1)%6,b+6+k)); mi.append(m)
                f.append(tuple(b+6+k for k in range(6))); mi.append(m)
        m=bpy.data.meshes.new(f'reed{i}'); m.from_pydata(v,[],f); [m.materials.append(q.m) for q in(g,g2,hd)]; m.polygons.foreach_set('material_index',mi); src.append(m)
    n=0
    for _ in range(900):
        a=r.uniform(0,6.28); p=r.uniform(.86,1.04); dx,dy=math.cos(a),math.sin(a)
        if not(dy<-.25 or (dx>.55 and dy<.35)) or math.sin(a*3+1.)<-.35 or (dx>.15 and dy>-.45): continue      # far bank and the uphill corner, in clumps
        lo,hi=.4,2.
        for _ in range(18):
            q=(lo+hi)/2; lo,hi=(q,hi) if G.pond_rho(cx+dx*rx*q,cy+dy*ry*q)<p else (lo,q)
        x,y=cx+dx*rx*lo,cy+dy*ry*lo; o=bpy.data.objects.new('reed',src[r.integers(6)]); c.objects.link(o); k=r.uniform(.7,1.1); o.matrix_world=Matrix.Translation((x,y,L-.02))@Matrix.Rotation(r.uniform(0,6.28),4,'Z')@Matrix.Rotation(r.normal(0,.06),4,'X')@Matrix.Scale(k,4); n+=1
        if n>=95: break
    print('reed clumps',n)
def patch():
    bpy.ops.wm.open_mainfile(filepath=R+'/ghk.blend'); o=bpy.data.objects['near']; co=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); p=G.pond_rho(co[:,0],co[:,1]); q=p<1.75; co[q,2]=G.ground(co[q,0],co[q,1]); o.data.vertices.foreach_set('co',co.ravel()); at=o.data.color_attributes['m']; col=np.empty(len(co)*4,np.float32); at.data.foreach_get('color',col); col=col.reshape(-1,4); mud=np.clip(1-G.sm((p-1.05)/.16),0,1)*(p<1.4); col[:,0]=np.maximum(col[:,0],mud); at.data.foreach_set('color',col.ravel()); o.data.update(); k=0
    for g in list(bpy.data.collections['VEG'].objects):
        x,y,z=g.matrix_world.translation
        if -40<x<-20 and -14<y<0:
            pr=float(G.pond_rho(x,y))
            if pr<1.10 or (pr<1.75 and y>-6.2 and -36<x<-26.5 and (int(x*97+y*31)%10)<8) or (pr<1.3 and g.name[:2] in('sh','tr')): bpy.data.objects.remove(g); k+=1
            elif pr<1.75: g.location.z+=float(G.ground(x,y)-G._ground(x,y))
    H=bpy.data.collections['HOUSE']; mt={n:bpy.data.objects[n].data.materials[0] for n in('treads','stairrail')}
    for n in mt: bpy.data.objects.remove(bpy.data.objects[n])
    G.build_stair(H,mt['stairrail'],mt['treads'])
    c=E.coll('POND'); water(c); reeds(c); print('cleared',k,'level',round(G.pond_level(),2),'track',round(float(G.ground(-31,G.track_y(-31))),2)); bpy.ops.wm.save_as_mainfile(filepath=R+'/ghp.blend',compress=False)
if __name__=='__main__': patch()

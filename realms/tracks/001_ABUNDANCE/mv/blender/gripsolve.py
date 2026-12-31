"""gripsolve.py: close each finger on a round bar of radius rr until the skin meets it. Solved once in the hand's own space, saved, and used every frame. python3 gripsolve.py"""
import bpy,math,json,numpy as np,keeper as K,ext as E
from mathutils import Vector,Matrix
def go():
    bpy.ops.wm.open_mainfile(filepath=E.ROOT+'/man0.blend'); rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; rig.animation_data_clear(); vl=bpy.context.view_layer; pb=rig.pose.bones
    for o in bpy.data.objects:
        for m in o.modifiers: m.show_viewport=False
    import move as M, alive as AL
    out={}; body=bpy.data.objects['Human']; gi={g.index:g.name for g in body.vertex_groups}; co=np.array([v.co for v in body.data.vertices])
    dom=[max(((g.weight,gi[g.group]) for g in v.groups if gi[g.group].startswith(K.P)),default=(0,''))[1] for v in body.data.vertices]
    for s in('Left','Right'):
        H=pb[K.P+s+'Hand']; K.fingers(rig,s,0.); vl.update(); rest={}
        F=('Index','Middle','Ring','Pinky'); fr={}
        for f in F:
            r=[]
            for i in(1,2,3):
                b=pb[f'{K.P}{s}Hand{f}{i}']; q=np.array([d==b.name for d in dom]); a=np.array(b.bone.head_local); e=np.array(b.bone.tail_local); d=(e-a)/np.linalg.norm(e-a); v=co[q]-a; r.append(float(np.median(np.linalg.norm(v-(v@d)[:,None]*d,axis=1))))
            fr[f]=r
        y,n=AL.palm(rig,s); I=H.matrix.inverted(); kn=[I@pb[f'{K.P}{s}Hand{f}1'].head for f in F]; ax=(kn[0]-kn[3]).normalized(); y=(y-ax*y.dot(ax)).normalized(); n=(n-ax*n.dot(ax)-y*n.dot(y)).normalized(); mid=sum(kn,Vector())/4; K.fingers(rig,s,.7); vl.update(); I=H.matrix.inverted(); n=n if ((I@pb[f'{K.P}{s}HandMiddle3'].tail)-mid).dot(n)>0 else -n      # palm side is where the fingers close to
        pr=[d==K.P+s+'Hand' for d in dom]; I0=H.bone.matrix_local.inverted(); hp=[I0@Vector(c) for c,q in zip(co,pr) if q]; near=[(p-mid).dot(n) for p in hp if abs((p-mid).dot(y)+.012)<.012 and abs((p-mid).dot(ax))<.03]; palm=float(np.percentile(near,92)); print(s,'finger radii mm',{k:[round(x*1000,1) for x in v] for k,v in fr.items()},'palm skin mm',round(palm*1000,1))
        for nm,rr in(('rope',.0150),('rail',.0215),('wire',.0070)):
            best=None
            for yo in(-.014,-.007,0.,.007,.014):
                c=mid+n*(palm+rr-.0020)+y*yo; res={}; gap=[]; tot=0.
                def dist(p): q=p-c; return (q-ax*q.dot(ax)).length
                for f in F:
                    b=[pb[f'{K.P}{s}Hand{f}{i}'] for i in(1,2,3)]; rg=np.random.default_rng(5)
                    def gp(x):
                        for q in(0,1,2): K.bend(rig,s,f,q+1,float(x[q]))
                        vl.update(); I=H.matrix.inverted(); return [(dist((I@_b.head).lerp(I@_b.tail,.5)) if j<2 else dist((I@_b.head).lerp(I@_b.tail,.8)))-rr-fr[f][j]*.90 for j,_b in enumerate(b)]
                    def ev_(x): g=gp(x); return sum((max(0,-q)*3+max(0,q))*1000*w for q,w in zip(g,(.7,1.,1.)))+1.2*abs(x[0]-x[1])+1.2*abs(x[2]-.7*x[1])
                    xb=np.array([.7,.9,.6]); eb=ev_(xb); sd=.4
                    for k in range(260):
                        x=np.clip(xb+rg.normal(0,sd,3),(-.1,.1,.05),(1.55,1.75,1.3)); e=ev_(x)
                        if e<eb: xb,eb=x,e
                        sd=max(.03,sd*.985)
                    res[f]=[float(q) for q in xb]; gap.append([round(q*1000,1) for q in gp(xb)]); tot+=eb
                if best is None or tot<best[0]: best=(tot,c.copy(),res,gap,yo)
            tot,c,res,gap,yo=best
            for f in F:
                for q in(0,1,2): K.bend(rig,s,f,q+1,res[f][q])
            vl.update(); I=H.matrix.inverted()
            # thumb: across the fingers' nails from the other side
            T=[pb[f'{K.P}{s}HandThumb{i}'] for i in(1,2,3)]; rg=np.random.default_rng(3); I2=[I@pb[f'{K.P}{s}HandIndex{i}'].head for i in(2,3)]+[I@pb[f'{K.P}{s}HandMiddle3'].head]; tr=.0095
            def ev(x):
                for i,t in enumerate(T): t.rotation_mode='XYZ'; t.rotation_euler=tuple(x[i*3:i*3+3])
                vl.update(); I=H.matrix.inverted(); pts=[(I@T[j].head).lerp(I@T[j].tail,q) for j in(1,2) for q in(0,.5,1.)]; e=0
                for p in pts: g=dist(p)-rr-tr; e+=max(0,-g)*420+max(0,g)*12
                tip=pts[-1]; e+=(tip-(c+ax*.016+(n*.95+y*(.35 if rr<.012 else -.05)).normalized()*(rr+tr))).length*70; q0=(I@T[1].head); e+=max(0,.004-(q0-mid).dot(n))*0
                for p in pts:
                    for q in I2: e+=max(0,.0165-(p-q).length)*120
                return e+.10*np.abs(x).sum()+.25*np.abs(x[[4,5,7,8]]).sum()
            b_=np.zeros(9); eb=ev(b_); sd=.5
            for k in range(5000):
                x=np.clip(b_+rg.normal(0,sd,9)*(rg.random(9)<.4),-1.35,1.35); e=ev(x)
                if e<eb: b_,eb=x,e
                sd=max(.03,sd*.9993)
            ev(b_); out[f'{s}_{nm}']=dict(c=list(c),a=list(ax),y=list(y),n=list(n),f=res,t=b_.tolist(),rr=rr); print(s,nm,'offset',yo,'curl',{k:[round(x,2) for x in v] for k,v in res.items()},'skin gaps mm (each joint)',gap,'thumb',round(eb,2),flush=True)
    json.dump(out,open(E.ROOT+'/grip.json','w'))
if __name__=='__main__': go()

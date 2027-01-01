"""armcheck.py BEAT: does an arm go into his own body, does the lantern touch the set, does the rope touch him? Run on every beat (CIRCUIT_QUALITY M27)"""
import bpy,sys,math,numpy as np,ext as E,gh as G,move as M,door as d,sleeves as SL
from mathutils.bvhtree import BVHTree
b=sys.argv[1]; st=int(sys.argv[2]) if len(sys.argv)>2 else 3; P=M.P; d.NF=int(M.LEN[b]*24); NW=d.NF
bpy.ops.wm.open_mainfile(filepath=f'{E.ROOT}/mv_{b}_man.blend'); sc=bpy.context.scene; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; coat=bpy.data.objects['coat']; w=SL.wts(coat); B=rig.data.bones
X0=np.array([v.co for v in coat.data.vertices]); own={}; far=np.zeros(len(X0),bool); tor=sum(w(k) for k in('Hips','Spine','Spine1','Spine2'))>.9
for s in('Left','Right'):
    h=[np.array(B[P+s+k].head_local) for k in('Arm','ForeArm','Hand')]; u=(X0-h[0])@(h[2]-h[0])/((h[2]-h[0])@(h[2]-h[0])); UU=globals().setdefault('UU',{}); UU[s]=u; own[s]=((w(s+'Arm')+w(s+'ForeArm')+w(s+'Hand'))>.85)&(u>.38)
F=[tuple(p.vertices) for p in coat.data.polygons]; fs={s:[f for f in F if all(own[s][i] for i in f)] for s in own}; fa_={s:[f for f in F if all(own[s][i] and UU[s][i]<.90 for i in f)] for s in own}; ft=[f for f in F if all(tor[i] for i in f)]
S=None
if b=='rope': import ropemesh; S=[ropemesh.build(d.NF,36,24,E.flat('rp',(.5,.4,.2),.9).m,sc.collection)]
if b=='stair': c=E.coll('ST'); i=E.flat('i',(.1,.1,.1),.5).m; G.build_stair(c,i,i); S=list(c.objects)
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type in('SUBSURF','SOLIDIFY'): m.show_viewport=False
def bv(o,dg):
    e=o.evaluated_get(dg); m=e.to_mesh(); W=e.matrix_world; V=[W@v.co for v in m.vertices]; f=[tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return BVHTree.FromPolygons(V,f),V
R={'arm in body Left':[],'arm in body Right':[],'lantern on set':[],'sleeve or hand of the lantern arm on set':[],'rope on coat':[],'rail arm through the rail':[]}; n=0; GR={'Left':[], 'Right':[]}
if b=='rope':
    import json; J=json.load(open(E.ROOT+'/mv_ropeline.json')); OF=np.array(J['off'])
    Rr=M.Rope; P0=np.array([0,Rr.Y0,Rr.HP+Rr.LIFT]); dv=np.array([-math.cos(Rr.TH),0,math.sin(Rr.TH)])
for k in range(0,NW,st):
    n+=1; sc.frame_set(37+k); dg=bpy.context.evaluated_depsgraph_get(); _,V=bv(coat,dg); T=BVHTree.FromPolygons(V,ft)
    for s in own:
        q=BVHTree.FromPolygons(V,fs[s]).overlap(T)
        if q: R['arm in body '+s].append((k,len(q)))
    if S:
        for o in S:
            t,_=bv(o,dg)
            if b=='stair':
                for l in bpy.data.objects['LANTERN'].children:
                    if l.type=='MESH' and bv(l,dg)[0].overlap(t): R['lantern on set'].append((k,o.name))
                q=BVHTree.FromPolygons(V,fa_['Right']).overlap(t) if 'rail' in o.name else 0
                if q: R['rail arm through the rail'].append((k,len(q)))
                q=BVHTree.FromPolygons(V,fs['Left']).overlap(t)
                if q: R['sleeve or hand of the lantern arm on set'].append((k,o.name))
            else:
                q=BVHTree.FromPolygons(V,F).overlap(t)
                if q: R['rope on coat'].append((k,len(q)))

for k in range(0,NW):                                          # the grip, measured on the saved poses, not on the solver's own word
    sc.frame_set(37+k); pb=rig.pose.bones
    if b=='rope':
        for h,s in enumerate(('Left','Right')):
            x=(Rr.C0+k/24*Rr.TEMPO)*24
            if OF[int(x):int(x)+2,h].max()<.02: c_=np.array(pb[P+s+'Hand'].matrix@__import__('mathutils').Vector(M.GRIP[s+'_rope']['c'])); q=c_-P0; GR[s].append((float(np.linalg.norm(q-(q@dv)*dv)*1000),k))
    if b=='stair': p=rig.matrix_world@(pb[P+'RightHand'].matrix@__import__('mathutils').Vector(M.GRIP['Right_rail']['c'])); a=math.atan2(p.y-G.ST[1],p.x-G.ST[0]); A=math.radians(G.ANG); j=(a-G.SA(0))/A; j+=round((p.z/G.RISE-1-.95/G.RISE-j)*A/(2*math.pi))*2*math.pi/A; GR['Right'].append((math.hypot(math.hypot(p.x-G.ST[0],p.y-G.ST[1])-1.08,p.z-(G.RISE*(j+1)+.95))*1000,k))
print('GRIP off by mm, worst (frame)',{s:(round(max(v)[0],1),max(v)[1]) for s,v in GR.items() if v}); print('bone scale worst',round(max(abs(x-1) for q in rig.pose.bones for x in q.scale),4))
print('ARMCHECK',b,n,'frames'); [print('  ',a,len(set(x[0] for x in v)),v[:8]) for a,v in R.items() if v or a.startswith('arm')]
if b=='walk':                                                  # does he keep his height over the ground all the way, or wade into the hill?
    import json; h=np.array(json.load(open(E.ROOT+'/mv_walk.json')))[36:36+d.NF]; q=np.array([x[2]-float(G.ground(x[0],x[1])) for x in h]); w_=34; m_=np.array([q[i:i+w_].mean() for i in range(len(q)-w_)]); print('HIP HEIGHT over the ground, one stride average: first',round(m_[0],3),'last',round(m_[-1],3),'spread cm',round(float(np.ptp(m_)*100),1),'OK' if np.ptp(m_)<.05 else 'FAIL: he sinks or floats')

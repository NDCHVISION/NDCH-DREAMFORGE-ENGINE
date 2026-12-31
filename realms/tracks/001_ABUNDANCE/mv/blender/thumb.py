import bpy,numpy as np,keeper as K,ext as E,move as M,json,math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=E.ROOT+'/man0.blend'); rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; rig.animation_data_clear(); vl=bpy.context.view_layer; pb=rig.pose.bones
for o in bpy.data.objects:
    for m in o.modifiers: m.show_viewport=False
out={}; rg=np.random.default_rng(1)
for s in('Left','Right'):
    c,a=M.fist(rig,s); K.fingers(rig,s,M.CURL); vl.update(); H=pb[K.P+s+'Hand']; I=H.matrix.inverted(); h=lambda n,t=0:I@(pb[K.P+s+'Hand'+n].tail if t else pb[K.P+s+'Hand'+n].head); i2=h('Index2'); i3=h('Index3'); m3=h('Middle3'); tg=(i3+i2)/2; d=(tg-c)-a*(tg-c).dot(a); tg=tg+d.normalized()*.017+a*.004; T=[pb[K.P+s+f'HandThumb{i}'] for i in(1,2,3)]
    def ev(x):
        for i,b in enumerate(T): b.rotation_mode='XYZ'; b.rotation_euler=tuple(x[i*3:i*3+3])
        vl.update(); I=H.matrix.inverted(); P=[I@T[1].head,I@T[2].head,I@T[2].tail]; e=(P[2]-tg).length*40
        for p in P[1:]:
            q=p-c; e+=max(0,.027-(q-a*q.dot(a)).length)*120
        return e+.12*np.abs(x[:3]).sum()+.10*np.abs(x[3:]).sum()+.5*np.abs(x[[4,5,7,8]]).sum()*.3
    b=np.zeros(9); eb=ev(b); sg=.5
    for k in range(2600):
        x=np.clip(b+rg.normal(0,sg,9)*(rg.random(9)<.4),-1.1,1.1); e=ev(x)
        if e<eb: b,eb=x,e
        sg=max(.04,sg*.9988)
    ev(b); print(s,round(eb,3),b.round(2),'tip off cm',round(((H.matrix.inverted()@T[2].tail)-tg).length*100,1)); out[s]=b.tolist()
json.dump(out,open(E.ROOT+'/thumb.json','w'))

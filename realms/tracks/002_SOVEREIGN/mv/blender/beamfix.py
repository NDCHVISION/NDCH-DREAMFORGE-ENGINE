"""softer shafts: gaussian-like profile, wider, thinning with distance, finer drifting mist (called on load)"""
import bpy,numpy as np
def fix(p=6.5,r0=.50,sl=.052,fall=4.2,fexp=1.35,gain=.62):
    m=bpy.data.materials.get('M_beam')
    if not m: return
    nt=m.node_tree; P=[n for n in nt.nodes if n.type=='MATH' and n.operation=='POWER']
    for n in P:
        e=n.inputs[1].default_value
        if abs(e-4.6)<.01: n.inputs[1].default_value=p
        elif abs(e-1.12)<.01: n.inputs[1].default_value=fexp; [setattr(l.from_node.inputs[1],'default_value',fall*2.2) for l in n.inputs[0].links if l.from_node.type=='MATH']
    z=nt.nodes['MIST']; z.inputs['Scale'].default_value=.14; z.inputs['Roughness'].default_value=.62
    for l in z.outputs[0].links:
        q=l.to_node
        if q.type=='MAP_RANGE': q.inputs[1].default_value=.30; q.inputs[2].default_value=.72; q.inputs[3].default_value=.10; q.inputs[4].default_value=1.7
    seen=set()
    for o in bpy.data.objects:
        if o.name.startswith('beam') and o.data and o.data.name not in seen:
            seen.add(o.data.name); co=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); r=np.hypot(co[:,1],co[:,2]); k=(r0+sl*co[:,0])/r; co[:,1]*=k; co[:,2]*=k; o.data.vertices.foreach_set('co',co.ravel()); o.data.update()
    return gain

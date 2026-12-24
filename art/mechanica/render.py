"""python3 render.py <film> W H samples outdir "range(0,60)"   |   render.py <film> blend FRAME file.blend"""
import sys,os,time,importlib
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'films')]
import kit as K,bpy
F=importlib.import_module(sys.argv[1]); K.cycles(**getattr(F,'CYC',{})); F.build(K)
if sys.argv[2]=='blend':
    K.setframe(F,int(sys.argv[3])); K.IMG.pack(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[4]),compress=True); sys.exit()
W,H,sp=map(int,sys.argv[2:5]); out=sys.argv[5]; os.makedirs(out,exist_ok=True); r=K.S.render; r.resolution_x,r.resolution_y,r.resolution_percentage=W,H,100
for f in eval(sys.argv[6]):
    p=f'{out}/{f+100:04d}.exr'
    if os.path.exists(p): continue
    t0=time.time(); K.S.cycles.samples=sp if not hasattr(F,'spp') else max(1,round(sp*F.spp(f))); K.S.cycles.seed=f; K.setframe(F,f); t1=time.time(); r.filepath=p[:-4]+'_t.exr'
    bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'_t.exr',p); print('FRAME',f,round(t1-t0,2),round(time.time()-t0,2),flush=True)

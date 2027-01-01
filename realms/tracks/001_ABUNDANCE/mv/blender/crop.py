"""crop.py k x0 y0 x1 y1 spp out : render one region of a frame at 1080 (fractions from the top left)"""
import sys,json,bpy,door as d,comp2 as C,cv2
E=[a.split(',') for a in sys.argv[2:]]; bpy.ops.wm.open_mainfile(filepath=d.R+'/door.blend'); d.setup(1080,int(sys.argv[1])); LV=d.Live(); sc=bpy.context.scene; r=sc.render; r.use_border=True; r.use_crop_to_border=False
for n,q in enumerate(E):
    k=int(q[0]); x0,y0,x1,y1=[float(v) for v in q[1:5]]; r.border_min_x=x0; r.border_max_x=x1; r.border_min_y=1-y1; r.border_max_y=1-y0; t=k/24; sc.frame_set(d.PRE+1+k); LV.set(t); r.filepath=d.R+'/st/crop.exr'; bpy.ops.render.render(write_still=True); x,z=C.exr(d.R+'/st/crop.exr'); m=d.meta(t); m.pop('rays'); o=C.finish(x,z,m,1080,1920,grain=.6); cv2.imwrite(f'{d.R}/out/crop{n}.jpg',o[int(y0*1920):int(y1*1920),int(x0*1080):int(x1*1080)],[1,94]); print('C',n,flush=True)

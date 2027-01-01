import bpy,ext as E,keeper as K,gh as G
bpy.ops.wm.open_mainfile(filepath=G.R_+'/gh.blend'); c=E.coll('KEEPER'); r=K.make(c); print({k:v.name for k,v in r.items()}); bpy.ops.wm.save_as_mainfile(filepath=G.R_+'/ghk.blend')

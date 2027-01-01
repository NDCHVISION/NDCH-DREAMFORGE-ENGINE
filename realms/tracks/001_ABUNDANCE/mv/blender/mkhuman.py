import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
bm=HumanService.create_human(mask_helpers=False,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=0.1)
macro=TargetService.get_default_macro_info_dict()
macro.update(gender=1.0,age=0.6,muscle=0.68,weight=0.55,height=0.62,proportions=0.6, race={'african':0.85,'asian':0.05,'caucasian':0.10})
TargetService.reapply_macro_details(bm,macro)
rig=HumanService.add_builtin_rig(bm,'mixamo',import_weights=True)
print('BM',bm.name,len(bm.data.vertices),'RIG',rig.name,[b.name for b in rig.data.bones][:5],len(bm.vertex_groups),bm.dimensions[:])
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/abn/human.blend')

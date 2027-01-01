import look,bpy,sys
from mathutils import Vector
import keeper as K
for n in sys.argv[1].split(','):
    bpy.ops.wm.open_mainfile(filepath=look.R+'/ghk.blend'); look.S[n](); bpy.context.view_layer.update(); rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; e=bpy.data.objects['LANTERN']; h=rig.matrix_world@rig.pose.bones[K.P+'RightHand'].matrix@Vector((0,.085,0)); g=e.matrix_world@Vector((0,0,.302)); hp=rig.matrix_world@rig.pose.bones[K.P+'Hips'].head
    print('GRIP',n,'handle to fist m',round((g-h).length,4),'hand to hip',round((h-hp).to_2d().length,3))

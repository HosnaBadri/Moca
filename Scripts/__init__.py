bl_info = {
    "name": "Moca",
    "author": "Mat",
    "version": (1, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > MoCa",
    "description": "Real-time facial motion capture",
    "category": "Animation",
}


import sys
sys.path.append(f'D:\Software_Projects\Moca\Scripts')

import subprocess
import bpy
from blender_reciever import BlenderReceiver
from mathutils import Euler


receiver = None

class MOCAP_OT_StartTracking(bpy.types.Operator):
    """Start face tracking"""
    bl_idname = "mocap.start_tracking"
    bl_label = "Start Tracking"
    
    def execute(self, context):
        bpy.context.space_data.shading.type = 'RENDERED'

        subprocess.Popen(r'python "D:\Software_Projects\Moca\Scripts\mocap_stream_cp.py"',shell=True)
        
        global receiver
        
        receiver = BlenderReceiver()
        if receiver.connect():
           
            bpy.app.timers.register(update_character, first_interval=0.01)
            self.report({'INFO'}, "Tracking started")

        
        return {'FINISHED'}

class MOCAP_OT_StopTracking(bpy.types.Operator):

    bl_idname = "mocap.stop_tracking"
    bl_label = "Stop Tracking"
    
    def execute(self, context):
        global  receiver
        
        if bpy.app.timers.is_registered(update_character):
            bpy.app.timers.unregister(update_character)
        
        if receiver:
            receiver.disconnect()

        
        self.report({'INFO'}, "Tracking stopped")
        return {'FINISHED'}
    
class MOCAP_OT_SetIdle(bpy.types.Operator):
    bl_idname = "mocap.set_idle"
    bl_label = "Reset Pose"
    
    def execute(self, context):
        idle()
        return {'FINISHED'}
        
        

class MOCAP_PT_Panel(bpy.types.Panel):
    """UI Panel in 3D View sidebar"""
    bl_label = "Moca"
    bl_idname = "MOCAP_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Moca'
    
    def draw(self, context):
        layout = self.layout
        
        layout.label(text="Tracking Controls:")
        layout.operator("mocap.start_tracking")
        layout.operator("mocap.stop_tracking")
        layout.operator("mocap.set_idle")
        
        layout.separator()

def update_character():

    global receiver
    
    if receiver and receiver.connected:
        
        receiver.apply_to_rig()
        
        return 0.007
    else:
        return None 
    
def idle():
    main_armature = bpy.data.objects.get("Armature")
    
    head_bone = main_armature.pose.bones.get("Head")
    head_bone.rotation_euler = Euler((0, 0, 0), 'XYZ')
    
    body_bone = main_armature.pose.bones.get("Body")
    body_bone.rotation_euler = Euler((0, 0, 0), 'XYZ')
    
    mouth_material = bpy.data.materials["Mouth"].node_tree.nodes["Image Texture"]
    mouth_material.image_user.frame_offset = 0
    
    left_material = bpy.data.materials["LeftEye"].node_tree.nodes["Image Texture"]
    right_material = bpy.data.materials["RightEye"].node_tree.nodes["Image Texture"]
    left_material.image_user.frame_offset = -1
    right_material.image_user.frame_offset = -1
    

def register():

    bpy.utils.register_class(MOCAP_OT_StartTracking)
    bpy.utils.register_class(MOCAP_OT_StopTracking)
    bpy.utils.register_class(MOCAP_OT_SetIdle)
    bpy.utils.register_class(MOCAP_PT_Panel)
    

def unregister():
    global  receiver
    
    if bpy.app.timers.is_registered(update_character):
        bpy.app.timers.unregister(update_character)



    bpy.utils.unregister_class(MOCAP_PT_Panel)
    bpy.utils.unregister_class(MOCAP_OT_StopTracking)
    bpy.utils.unregister_class(MOCAP_OT_StartTracking)
    bpy.utils.register_class(MOCAP_OT_SetIdle)
    

if __name__ == "__main__":
    register()



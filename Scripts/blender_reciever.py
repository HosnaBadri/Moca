import bpy
import socket
import json
import threading
from mathutils import Euler
import math

class BlenderReceiver:
    def __init__(self, host='localhost', port=5555):
        self.host = host
        self.port = port
        self.running = False
        self.sock = None
        self.buffer = ""
        self.latest_data = {}
        self.connected = False

        self.main_armature = bpy.data.objects.get("Armature")
        self.head_bone = self.main_armature.pose.bones.get("Head")
        self.body_bone = self.main_armature.pose.bones.get("Body")

    def bone_setup(self):
        #self.main_armature = bpy.data.objects.get("Armature")
        if self.main_armature is None:
            print("Main armature not found")
        else:
            #self.head_bone = self.main_armature.pose.bones.get("Head")
            if self.head_bone is None:
                print("Error: No 'Head' bone found!")

            #self.body_bone = self.main_armature.pose.bones.get("Body")
            if self.body_bone is None:
                print("Error: No 'Body' Bone found!")
        
    def connect(self):

        self.bone_setup()
        """Connect to face tracker"""
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            self.sock.setblocking(0)  # Non-blocking mode
            self.connected = True
            print(f"Connected to tracker at {self.host}:{self.port}")
            return True
        except Exception as e:
            print(f"Connection failed: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from face tracker"""
        self.connected = False
        if self.sock:
            self.sock.close()
        print("Disconnected from face tracker")
    
    def receive_data(self):
        """Receive and parse data from face tracker"""
        if not self.connected:
            return None
        
        try:
            data = self.sock.recv(4096).decode()
            self.buffer += data
            
            # Process complete messages
            while '\n' in self.buffer:
                line, self.buffer = self.buffer.split('\n', 1)
                if line:
                    self.latest_data = json.loads(line)
                    return self.latest_data
        except BlockingIOError:
            pass  # No data available
        except Exception as e:
            print(f"Error receiving data: {e}")
            self.connected = False
        
        return None
    
    def apply_to_rig(self):
        """Apply received data to character rig"""
        all_data = self.receive_data()

        if all_data is not None:

            if self.main_armature and self.head_bone:
                yaw_rad = math.radians(all_data['yaw'])
                pitch_rad = math.radians(all_data['pitch'])
                roll_rad = math.radians(all_data['roll'])

                self.head_bone.rotation_euler = Euler((roll_rad * 0.75 , yaw_rad *6 ,(pitch_rad - 0.17)*(-5) ), 'XYZ')
                
            if self.main_armature and self.body_bone:
                shoulder_rad = math.radians(all_data['Shoulder'])
                self.body_bone.rotation_euler = Euler((shoulder_rad*(-1), 0, 0), 'XYZ')


            mouth_length = all_data['mouth_open']
            mouth_material = bpy.data.materials["Mouth"].node_tree.nodes["Image Texture"]

            if mouth_length < 1.2 :
                mouth_material.image_user.frame_offset = 0
            elif mouth_length > 5:
                mouth_material.image_user.frame_offset = 2
            else:
                mouth_material.image_user.frame_offset = 1


            left_material = bpy.data.materials["LeftEye"].node_tree.nodes["Image Texture"]
            right_material = bpy.data.materials["RightEye"].node_tree.nodes["Image Texture"]

            if all_data['Left_eye'] == True:
                left_material.image_user.frame_offset = 0
            else:
                left_material.image_user.frame_offset = -1

            if all_data['Right_eye'] == True :
                right_material.image_user.frame_offset = 0
            else:
                right_material.image_user.frame_offset = -1
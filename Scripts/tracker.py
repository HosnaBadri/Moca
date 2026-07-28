import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from utils import *
from pose_solver import *

class Tracker:


    def __init__(self):
        
        base_options = python.BaseOptions(model_asset_path = f"D:\\Software_Projects\\Moca\\Scripts\\pose_landmarker_heavy.task")
        options = vision.PoseLandmarkerOptions( base_options = base_options, output_segmentation_masks = True)
        self.detector = vision.PoseLandmarker.create_from_options(options)
    

        self.yaw_data =[0]
        self.pitch_data =[0]
        self.roll_data =[0]
        self.shoulders_data = [0]

    def process_results(self, image):
          mp_image = mp.Image( image_format=mp.ImageFormat.SRGB, data=image)
          self.detection_result = self.detector.detect(mp_image)
          
    def pose_landmarks_setup(self):

        if self.detection_result.pose_landmarks:
            
            self.pose_landmarks = self.detection_result.pose_landmarks    
            self.pose_landmarks_set = True


        else:
            self.pose_landmarks_set = False
            print("No pose landmarks detected.")


    def pose_landmarks_calculations(self):

        if self.pose_landmarks_set:

            yaw, pitch, roll = calculate_head_pose(self.pose_landmarks)

            self.pitch_data.append(pitch)
            self.yaw_data.append(yaw)
            self.roll_data.append(roll)

            #final values after smoothing
            self.norm_yaw = getAvg(6,self.yaw_data)
            self.norm_pitch = getAvg(6,self.pitch_data)
            self.norm_roll = getAvg(6,self.roll_data)

            shoulders = calculate_shoulders(self.pose_landmarks)
            self.shoulders_data.append(shoulders)
            self.norm_shoulders = getAvg(4, self.shoulders_data)


    def landmarks_set(self):
        return self.pose_landmarks_set

    def all_data(self):
        return {
            'yaw': self.norm_yaw,
            'pitch': self.norm_pitch,
            'roll': self.norm_roll,
            #'mouth_open': self.mouth_open,
            #'Left_eye': self.blink_data['left_closed'],
            #'Right_eye': self.blink_data['right_closed'],
            'Shoulder': self.norm_shoulders
        }



import mediapipe as mp
from utils import *
from pose_solver import *

class Tracker:


    def __init__(self):
        self.mp_holistic = mp.solutions.holistic
        self.holistic =  self.mp_holistic.Holistic(min_detection_confidence = 0.5, min_tracking_confidence=0.5)
        self.blink_detector = BlinkDetector()

        self.yaw_data =[0]
        self.pitch_data =[0]
        self.roll_data =[0]
        self.mouth_open = 0
        self.shoulders = 0

    def process_results(self, image):
          self.results = self.holistic.process(image)
          
    def face_landmarks_setup(self, image):
        if self.results.face_landmarks:
                
            self.face_landmarks_set = True

            self.face_landmarks = self.results.face_landmarks.landmark

            #points to show:
            landmarks_to_show = [
                self.face_landmarks[1], #nose tip
                self.face_landmarks[152], self.face_landmarks[33], self.face_landmarks[263], self.face_landmarks[6],
                self.face_landmarks[13], self.face_landmarks[14], #mouth
                self.face_landmarks[385], self.face_landmarks[380], #right eyes
                self.face_landmarks[57], self.face_landmarks[287] #left eye
                ]

            show_points(landmarks_to_show, image)

        else:
            self.face_landmarks_set = False
            print("No face landmarks detected.")


    def face_landmarks_calculations(self):

        if self.face_landmarks_set:

            yaw, pitch, roll = calculate_head_pose(self.face_landmarks)

            self.pitch_data.append(pitch)
            self.yaw_data.append(yaw)
            self.roll_data.append(roll)

            #final values after smoothing
            self.norm_yaw = getAvg(4,self.yaw_data)
            self.norm_pitch = getAvg(4,self.pitch_data)
            self.norm_roll = getAvg(4,self.roll_data)

            self.mouth_open = calculate_mouth_openness(self.face_landmarks)
            self.blink_data = self.blink_detector.update(self.face_landmarks)

        
    def pose_landmarks_setup(self):

        if self.results.pose_landmarks:
            self.pose_landmarks_set = True
            self.pose_landmarks = self.results.pose_landmarks.landmark

        else:
            self.pose_landmarks_set = False
            print("No pose landmarks detected.")

    def pose_landmarks_calculations(self):

        if self.pose_landmarks_set:
            self.shoulders = calculate_shoulders(self.pose_landmarks)

    def landmarks_set(self):
        return self.face_landmarks_set and self.pose_landmarks_set

    def all_data(self):
        return {
            'yaw': self.norm_yaw,
            'pitch': self.norm_pitch,
            'roll': self.norm_roll,
            'mouth_open': self.mouth_open,
            'Left_eye': self.blink_data['left_closed'],
            'Right_eye': self.blink_data['right_closed'],
            'Shoulder': self.shoulders
        }



import math

class BlinkDetector:
    def __init__(self, ear_threshold=0.27):
        self.EAR_THRESHOLD = ear_threshold
    
    def calculate_ear(self, eye_landmarks, landmarks):
        points = [landmarks[i] for i in eye_landmarks]
        
        vertical1 = math.sqrt((points[1].x - points[5].x)**2 + 
                             (points[1].y - points[5].y)**2)
        vertical2 = math.sqrt((points[2].x - points[4].x)**2 + 
                             (points[2].y - points[4].y)**2)
        horizontal = math.sqrt((points[0].x - points[3].x)**2 + 
                              (points[0].y - points[3].y)**2)
        
        ear = (vertical1 + vertical2) / (2.0 * horizontal)
        return ear
    
    def update(self, landmarks):
        LEFT_EYE = [33, 160, 158, 133, 153, 144]
        RIGHT_EYE = [362, 385, 387, 263, 373, 380]
        
        left_ear = self.calculate_ear(LEFT_EYE, landmarks)
        right_ear = self.calculate_ear(RIGHT_EYE, landmarks)
        
        return {
            'left_closed': left_ear < self.EAR_THRESHOLD,
            'right_closed': right_ear < self.EAR_THRESHOLD,
        }

def calculate_head_pose(landmarks):
    nose_tip = landmarks[1]
    eye_between = landmarks[6]
    chin = landmarks[152]
    left_eye = landmarks[33]
    right_eye = landmarks[263]
    
    eye_distance = abs(right_eye.x - left_eye.x)
    nose_to_left = abs(eye_between.x - left_eye.x)
    nose_to_right = abs(eye_between.x - right_eye.x)
    yaw = (nose_to_right - nose_to_left) * 100
    
    pitch = (nose_tip.y - ((left_eye.y + right_eye.y) / 2)) * 100
    
    eye_angle = math.atan2(right_eye.y - left_eye.y, 
                           right_eye.x - left_eye.x)
    roll = math.degrees(eye_angle) # x rotation
    
    return yaw, pitch , roll

def calculate_mouth_openness(landmarks):
    upper_lip = landmarks[13]
    lower_lip = landmarks[14]
    return abs(upper_lip.y - lower_lip.y) * 100

def calculate_shoulders(pose_landmarks):

    right_shoulder = pose_landmarks[11]
    left_shoulder = pose_landmarks[12]

    shoulder_rotation = math.atan2(left_shoulder.y - right_shoulder.y, 
                                    left_shoulder.x - right_shoulder.x)

    shoulder_rotation_degrees = 180 - math.degrees(shoulder_rotation)

    if math.degrees(shoulder_rotation) < 0:
        shoulder_rotation_degrees = (180 + math.degrees(shoulder_rotation)) * (-1)

    return shoulder_rotation_degrees
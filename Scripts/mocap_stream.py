import cv2
import mediapipe as mp
import socket
import json

from pose_solver import *
from utils import *

HOST = 'localhost'
PORT = 5555
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind((HOST, PORT))
sock.listen(1)

print(f"Waiting for Blender to connect on port {PORT}...")
conn, addr = sock.accept()
print(f"Connected to Blender at {addr}")


yaw_data =[0]
pitch_data =[0]
roll_data =[0]
mouth_open = 0
shoulders = 0

blink_detector = BlinkDetector()
cap = cv2.VideoCapture(0)

mp_holistic = mp.solutions.holistic

try:
    holistic =  mp_holistic.Holistic(min_detection_confidence = 0.5, min_tracking_confidence=0.5)

    while cap.isOpened():
        success, image = cap.read()
        image = cv2.flip(image,1)
        if not success:
            break
        
        #converting from BGR to RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        results = holistic.process(image_rgb)

        #face_landmarks_setup()
        if results.face_landmarks:
            
            landmarks = results.face_landmarks.landmark

            face_landmarks = [
                landmarks[1], #nose tip
                landmarks[152], landmarks[33], landmarks[263], landmarks[6],
                landmarks[13], landmarks[14], #mouth
                landmarks[385], landmarks[380], #right eyes
                landmarks[57], landmarks[287] #left eye
                ]

            show_points(face_landmarks, image)
            
            #face_landmarks_calculations()
            yaw, pitch, roll = calculate_head_pose(landmarks)
            mouth_open = calculate_mouth_openness(landmarks)
            blink_data = blink_detector.update(landmarks)

            pitch_data.append(pitch)
            yaw_data.append(yaw)
            roll_data.append(roll)


            norm_yaw = getAvg(4,yaw_data)
            norm_pitch = getAvg(4,pitch_data)
            norm_roll = getAvg(4,roll_data)
        
        if results.pose_landmarks:
            pose_landmarks = results.pose_landmarks.landmark
            shoulders = calculate_shoulders(pose_landmarks)
            
            
        if results.pose_landmarks and results.face_landmarks:
            data = {
                'yaw': norm_yaw,
                'pitch': norm_pitch,
                'roll': norm_roll,
                'mouth_open': mouth_open,
                'Left_eye' : blink_data['left_closed'],
                'Right_eye' : blink_data['right_closed'],
                'Shoulder' : shoulders
            }
        
            # Send to Blender
            message = json.dumps(data) + '\n'
            conn.sendall(message.encode())

        flipped = cv2.flip(image,1)
        cv2.imshow('Face Tracking', flipped)
        
        if cv2.waitKey(5) & 0xFF == ord('q'):
            break
finally:
    holistic.close()
    cap.release()
    cv2.destroyAllWindows()
    conn.close()
    sock.close()
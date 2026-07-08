import cv2

def show_points(points, image):
    
    height,width, _ = image.shape
    #points = [landmarks[1], landmarks[152], landmarks[33], landmarks[263], landmarks[6]]

    for point in points:
        x = int(point.x * width) 
        y = int(point.y * height)
        cv2.circle(image, (x,y), 3, (100,256,30), -1)

def getAvg(num, data):
    if len(data) == 0:
        return 0
    
    recent = list(data)[-num:]
    return sum(recent) / len(recent)
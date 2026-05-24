import cv2
from utils.config import (
    CAMERA_INDEX,
    CAMERA_BACKEND_DSHOW,
    CAMERA_FRAME_WIDTH,
    CAMERA_FRAME_HEIGHT,
    CAMERA_FPS
)

class Camera:
    def __init__(self, index=CAMERA_INDEX):
        if CAMERA_BACKEND_DSHOW:
            self.cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        else:
            self.cap = cv2.VideoCapture(index)
            
        # Apply requested resolution and FPS
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_FRAME_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
        
        actual_w = self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        actual_h = self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        actual_fps = self.cap.get(cv2.CAP_PROP_FPS)
        
        backend_str = "DSHOW" if CAMERA_BACKEND_DSHOW else "DEFAULT"
        print(f"[Camera] Initialized index {index} using {backend_str} backend.")
        print(f"[Camera] Requested: {CAMERA_FRAME_WIDTH}x{CAMERA_FRAME_HEIGHT} @ {CAMERA_FPS} FPS")
        print(f"[Camera] Actual: {actual_w}x{actual_h} @ {actual_fps} FPS")

    def is_opened(self):
        return self.cap.isOpened()

    def read(self):
        return self.cap.read()

    def release(self):
        self.cap.release()

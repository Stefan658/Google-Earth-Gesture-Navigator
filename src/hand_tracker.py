import cv2
import mediapipe as mp
from utils.config import (
    MEDIAPIPE_MODEL_COMPLEXITY,
    MEDIAPIPE_MAX_NUM_HANDS,
    MEDIAPIPE_DETECTION_CONFIDENCE,
    MEDIAPIPE_TRACKING_CONFIDENCE
)

class HandTracker:
    def __init__(self, static_image_mode=False, 
                 max_num_hands=MEDIAPIPE_MAX_NUM_HANDS, 
                 min_detection_confidence=MEDIAPIPE_DETECTION_CONFIDENCE, 
                 min_tracking_confidence=MEDIAPIPE_TRACKING_CONFIDENCE):
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=static_image_mode,
            max_num_hands=max_num_hands,
            model_complexity=MEDIAPIPE_MODEL_COMPLEXITY,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )

    def process(self, rgb_frame):
        return self.hands.process(rgb_frame)

    def draw_landmarks(self, frame, results):
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )

    def close(self):
        self.hands.close()

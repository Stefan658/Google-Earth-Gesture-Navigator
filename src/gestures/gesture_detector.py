import numpy as np
import math
from utils.config import (
    PALM_MOVEMENT_THRESHOLD, 
    GESTURE_COOLDOWN_FRAMES, 
    SMOOTHING_WINDOW,
    POINT_MOVEMENT_THRESHOLD,
    POINT_SMOOTHING_WINDOW,
    PINCH_DISTANCE_THRESHOLD,
    PINCH_MOVEMENT_THRESHOLD,
    PINCH_SMOOTHING_WINDOW
)

class GestureDetector:
    def __init__(self):
        # Open palm history
        self.center_history = []
        self.prev_smoothed_center = None
        
        # Pointing history
        self.point_history = []
        self.prev_smoothed_point = None

        # Pinch history
        self.pinch_history = []
        self.prev_smoothed_pinch = None
        
        self.last_gesture = None
        self.frame_count = 0
        self.last_trigger_frame = 0

    def get_palm_center(self, hand_landmarks):
        palm_indices = [0, 5, 9, 13, 17]
        points = []
        for idx in palm_indices:
            landmark = hand_landmarks.landmark[idx]
            points.append([landmark.x, landmark.y])
        center = np.mean(points, axis=0)
        return center

    def is_palm_open(self, hand_landmarks):
        extended_fingers = 0
        for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
            if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[pip].y:
                extended_fingers += 1
        thumb_tip = hand_landmarks.landmark[4]
        index_mcp = hand_landmarks.landmark[5]
        if abs(thumb_tip.x - index_mcp.x) > 0.05:
            extended_fingers += 1
        return extended_fingers >= 4

    def is_index_pointing(self, hand_landmarks):
        index_extended = hand_landmarks.landmark[8].y < hand_landmarks.landmark[6].y
        middle_folded = hand_landmarks.landmark[12].y > hand_landmarks.landmark[10].y
        ring_folded = hand_landmarks.landmark[16].y > hand_landmarks.landmark[14].y
        pinky_folded = hand_landmarks.landmark[20].y > hand_landmarks.landmark[18].y
        return index_extended and middle_folded and ring_folded and pinky_folded

    def get_index_tip_position(self, hand_landmarks):
        landmark = hand_landmarks.landmark[8]
        return np.array([landmark.x, landmark.y])

    def detect_pointing_pan(self, hand_landmarks):
        self.frame_count += 1
        if not hand_landmarks or not self.is_index_pointing(hand_landmarks):
            self.point_history = []
            self.prev_smoothed_point = None
            return None, 0, 0

        current_pos = self.get_index_tip_position(hand_landmarks)
        self.point_history.append(current_pos)
        if len(self.point_history) > POINT_SMOOTHING_WINDOW:
            self.point_history.pop(0)
        
        smoothed_point = np.mean(self.point_history, axis=0)
        gesture = "POINT_IDLE"
        dx, dy = 0, 0

        if self.prev_smoothed_point is not None:
            dx = smoothed_point[0] - self.prev_smoothed_point[0]
            dy = smoothed_point[1] - self.prev_smoothed_point[1]
            
            if abs(dx) > POINT_MOVEMENT_THRESHOLD or abs(dy) > POINT_MOVEMENT_THRESHOLD:
                gesture = "POINT_DRAG"

        self.prev_smoothed_point = smoothed_point
        return gesture, dx, dy

    def is_pinch_active(self, hand_landmarks):
        thumb_tip = hand_landmarks.landmark[4]
        index_tip = hand_landmarks.landmark[8]
        distance = math.sqrt((thumb_tip.x - index_tip.x)**2 + (thumb_tip.y - index_tip.y)**2)
        return distance < PINCH_DISTANCE_THRESHOLD

    def get_pinch_center(self, hand_landmarks):
        thumb_tip = hand_landmarks.landmark[4]
        index_tip = hand_landmarks.landmark[8]
        return np.array([(thumb_tip.x + index_tip.x) / 2, (thumb_tip.y + index_tip.y) / 2])

    def detect_pinch_pan(self, hand_landmarks):
        self.frame_count += 1
        if not hand_landmarks or not self.is_pinch_active(hand_landmarks):
            self.pinch_history = []
            self.prev_smoothed_pinch = None
            return None, 0, 0

        current_pinch_center = self.get_pinch_center(hand_landmarks)
        self.pinch_history.append(current_pinch_center)
        if len(self.pinch_history) > PINCH_SMOOTHING_WINDOW:
            self.pinch_history.pop(0)
            
        smoothed_pinch = np.mean(self.pinch_history, axis=0)
        gesture = "PINCH_HOLD"
        dx, dy = 0, 0

        if self.prev_smoothed_pinch is not None:
            dx = smoothed_pinch[0] - self.prev_smoothed_pinch[0]
            dy = smoothed_pinch[1] - self.prev_smoothed_pinch[1]
            
            if abs(dx) > PINCH_MOVEMENT_THRESHOLD or abs(dy) > PINCH_MOVEMENT_THRESHOLD:
                gesture = "PINCH_DRAG"

        self.prev_smoothed_pinch = smoothed_pinch
        return gesture, dx, dy

    def detect_gesture(self, hand_landmarks):
        self.frame_count += 1
        if not hand_landmarks:
            self.center_history = []
            self.prev_smoothed_center = None
            return None, 0, 0

        palm_open = self.is_palm_open(hand_landmarks)
        if not palm_open:
            self.center_history = []
            self.prev_smoothed_center = None
            return None, 0, 0

        current_raw_center = self.get_palm_center(hand_landmarks)
        self.center_history.append(current_raw_center)
        if len(self.center_history) > SMOOTHING_WINDOW:
            self.center_history.pop(0)
            
        smoothed_center = np.mean(self.center_history, axis=0)
        gesture = "OPEN_PALM_IDLE"
        dx, dy = 0, 0

        if self.prev_smoothed_center is not None:
            dx = smoothed_center[0] - self.prev_smoothed_center[0]
            dy = smoothed_center[1] - self.prev_smoothed_center[1]
            
            if abs(dx) > PALM_MOVEMENT_THRESHOLD or abs(dy) > PALM_MOVEMENT_THRESHOLD:
                gesture = "PALM_DRAG"

        self.prev_smoothed_center = smoothed_center
        return gesture, dx, dy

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
    PINCH_SMOOTHING_WINDOW,
    ZOOM_IN_START_PINCH_THRESHOLD,
    ZOOM_IN_CONTINUOUS_THRESHOLD,
    FIST_MIN_FOLDED_FINGERS,
    ZOOM_OUT_HOLD_FRAMES,
    ZOOM_OUT_REPEAT_INTERVAL,
    ZOOM_OUT_COOLDOWN_FRAMES,
    TWO_FINGER_SMOOTHING_WINDOW,
    USE_CURSOR_MOVE_GESTURE,
    USE_TWO_HAND_CURSOR_MOVE,
    CURSOR_MOVE_MIN_ACTIVE_FRAMES,
    CURSOR_MOVE_SMOOTHING_WINDOW,
    OPEN_PALM_MIN_EXTENDED_FINGERS,
    TWO_HAND_CURSOR_PINCH_THRESHOLD,
    USE_OPEN_PALM_ZOOM_IN,
    OPEN_PALM_ZOOM_IN_HOLD_FRAMES,
    OPEN_PALM_ZOOM_IN_REPEAT_FRAMES,
    OPEN_PALM_ZOOM_IN_COOLDOWN_FRAMES,
    USE_TWO_HAND_OPEN_PALM_ROTATE,
    TWO_HAND_OPEN_PALM_MIN_ACTIVE_FRAMES,
    TWO_HAND_OPEN_PALM_INVALID_TOLERANCE_FRAMES,
    TWO_HAND_ROTATE_MOVEMENT_THRESHOLD,
    TWO_HAND_ROTATE_SMOOTHING_WINDOW,
    USE_ENTER_STREET_VIEW_GESTURE,
    THREE_FINGER_STREET_VIEW_HOLD_FRAMES,
    THREE_FINGER_STREET_VIEW_COOLDOWN_FRAMES,
    USE_EXIT_STREET_VIEW_GESTURE,
    EXIT_STREET_VIEW_HOLD_FRAMES,
    EXIT_STREET_VIEW_COOLDOWN_FRAMES,
    USE_INTERACTIVE_STREET_VIEW_DRAG,
    STREET_VIEW_PEGMAN_DRAG_SMOOTHING_WINDOW,
    PEACE_SIGN_DROP_HOLD_FRAMES,
    USE_NORTH_RESET_GESTURE,
    NORTH_RESET_HOLD_FRAMES,
    NORTH_RESET_COOLDOWN_FRAMES,
    OK_SIGN_PINCH_THRESHOLD,
    USE_STREET_VIEW_NAVIGATION_GESTURES,
    STREET_VIEW_LOOK_HOLD_FRAMES,
    STREET_VIEW_LOOK_REPEAT_FRAMES,
    STREET_VIEW_LOOK_COOLDOWN_FRAMES,
    STREET_VIEW_MOVE_HOLD_FRAMES,
    STREET_VIEW_MOVE_REPEAT_FRAMES,
    STREET_VIEW_MOVE_COOLDOWN_FRAMES,
    STREET_VIEW_LOOK_DIRECTION_MIN_DELTA,
    STREET_VIEW_MOVE_HORIZONTAL_MIN_DELTA
)

class GestureDetector:
    def __init__(self):
        # Street View State
        self.enter_street_view_frames = 0
        self.enter_street_view_cooldown = 0
        self.exit_street_view_frames = 0
        self.exit_street_view_cooldown = 0
        
        # Interactive Street View Drag State
        self.street_view_drag_mode = False
        self.peace_sign_drop_frames = 0
        self.street_view_drag_history = []

        # North Reset State
        self.north_reset_frames = 0
        self.north_reset_cooldown = 0
        
        # Street View Navigation State
        self.sv_look_left_frames = 0
        self.sv_look_right_frames = 0
        self.sv_move_fwd_frames = 0
        self.sv_move_bwd_frames = 0
        
        self.sv_look_cooldown = 0
        self.sv_move_cooldown = 0

        # Open palm history (Zoom In)
        self.open_palm_zoom_in_frames = 0
        self.open_palm_zoom_in_cooldown = 0
        
        # Pinch history
        self.pinch_history = []
        self.prev_smoothed_pinch = None
        self.prev_pinch_dist = None
        
        # Zoom Out State
        self.fist_hold_counter = 0
        self.zoom_out_cooldown_active = False
        self.zoom_out_cooldown_counter = 0
        
        # Two Hand Rotate State
        self.two_hand_rotate_active = False
        self.two_hand_rotate_active_frames = 0
        self.two_hand_rotate_invalid_frames = 0
        self.two_hand_rotate_history = []
        self.prev_smoothed_two_hand_rotate = None

        # Cursor Move State
        self.cursor_move_active_frames = 0
        self.cursor_move_history = []
        
        self.frame_count = 0

    def get_pinch_distance(self, hand_landmarks):
        thumb_tip = hand_landmarks.landmark[4]
        index_tip = hand_landmarks.landmark[8]
        return math.sqrt((thumb_tip.x - index_tip.x)**2 + (thumb_tip.y - index_tip.y)**2)

    def is_pinch_pose(self, hand_landmarks):
        return self.get_pinch_distance(hand_landmarks) < TWO_HAND_CURSOR_PINCH_THRESHOLD

    def get_pinch_center(self, hand_landmarks):
        return np.array([
            (hand_landmarks.landmark[4].x + hand_landmarks.landmark[8].x) / 2,
            (hand_landmarks.landmark[4].y + hand_landmarks.landmark[8].y) / 2
        ])

    def get_palm_center(self, hand_landmarks):
        # Media punctelor cheie din palmă: încheietură + bazele degetelor
        landmarks_to_average = [0, 5, 9, 13, 17]
        points = []
        for idx in landmarks_to_average:
            lm = hand_landmarks.landmark[idx]
            points.append([lm.x, lm.y])
        return np.mean(points, axis=0)

    def is_open_palm(self, hand_landmarks):
        extended_fingers = 0
        # Index, Middle, Ring, Pinky extended
        for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
            if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[pip].y:
                extended_fingers += 1
        return extended_fingers >= OPEN_PALM_MIN_EXTENDED_FINGERS

    def is_fist(self, hand_landmarks):
        folded_fingers = 0
        for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
            if hand_landmarks.landmark[tip].y > hand_landmarks.landmark[pip].y:
                folded_fingers += 1
        thumb_tip = hand_landmarks.landmark[4]
        index_mcp = hand_landmarks.landmark[5]
        thumb_dist = math.sqrt((thumb_tip.x - index_mcp.x)**2 + (thumb_tip.y - index_mcp.y)**2)
        if thumb_dist < 0.08:
            folded_fingers += 1
        return folded_fingers >= FIST_MIN_FOLDED_FINGERS

    def is_ok_sign(self, hand_landmarks):
        # Thumb tip (4) close to Index tip (8)
        dist_thumb_index = self.get_pinch_distance(hand_landmarks)
        if dist_thumb_index > OK_SIGN_PINCH_THRESHOLD:
            return False
        
        # Middle, Ring, Pinky extended
        for tip, pip in [(12, 10), (16, 14), (20, 18)]:
            if hand_landmarks.landmark[tip].y > hand_landmarks.landmark[pip].y:
                return False
        return True

    def is_three_finger_street_view(self, hand_landmarks):
        # Index extended
        if hand_landmarks.landmark[8].y >= hand_landmarks.landmark[6].y:
            return False
        # Middle extended
        if hand_landmarks.landmark[12].y >= hand_landmarks.landmark[10].y:
            return False
        # Ring folded
        if hand_landmarks.landmark[16].y < hand_landmarks.landmark[14].y:
            return False
        # Pinky folded
        if hand_landmarks.landmark[20].y < hand_landmarks.landmark[18].y:
            return False
        
        # Thumb extended (lenient check: thumb tip separated from index MCP)
        thumb_tip = hand_landmarks.landmark[4]
        index_mcp = hand_landmarks.landmark[5]
        thumb_dist = math.sqrt((thumb_tip.x - index_mcp.x)**2 + (thumb_tip.y - index_mcp.y)**2)
        if thumb_dist < 0.06: # Lenient separation check
            return False
            
        return True

    def is_l_sign_exit(self, hand_landmarks):
        # Index extended
        if hand_landmarks.landmark[8].y >= hand_landmarks.landmark[6].y:
            return False
        # Middle folded
        if hand_landmarks.landmark[12].y < hand_landmarks.landmark[10].y:
            return False
        # Ring folded
        if hand_landmarks.landmark[16].y < hand_landmarks.landmark[14].y:
            return False
        # Pinky folded
        if hand_landmarks.landmark[20].y < hand_landmarks.landmark[18].y:
            return False
        
        # Thumb extended (lenient check: thumb tip separated from index MCP)
        thumb_tip = hand_landmarks.landmark[4]
        index_mcp = hand_landmarks.landmark[5]
        thumb_dist = math.sqrt((thumb_tip.x - index_mcp.x)**2 + (thumb_tip.y - index_mcp.y)**2)
        if thumb_dist < 0.06: # Lenient separation check
            return False
            
        return True

    def is_peace_sign_drop(self, hand_landmarks):
        # Index extended
        if hand_landmarks.landmark[8].y >= hand_landmarks.landmark[6].y:
            return False
        # Middle extended
        if hand_landmarks.landmark[12].y >= hand_landmarks.landmark[10].y:
            return False
        # Ring folded
        if hand_landmarks.landmark[16].y < hand_landmarks.landmark[14].y:
            return False
        # Pinky folded
        if hand_landmarks.landmark[20].y < hand_landmarks.landmark[18].y:
            return False
        
        # Thumb folded/closed (lenient: thumb tip close to index MCP)
        thumb_tip = hand_landmarks.landmark[4]
        index_mcp = hand_landmarks.landmark[5]
        thumb_dist = math.sqrt((thumb_tip.x - index_mcp.x)**2 + (thumb_tip.y - index_mcp.y)**2)
        if thumb_dist > 0.10: # Thumb is too far away to be considered folded/closed
            return False
            
        return True

    def is_pinky_only(self, hand_landmarks):
        # Pinky extended
        if hand_landmarks.landmark[20].y >= hand_landmarks.landmark[18].y:
            return False
        # Index folded
        if hand_landmarks.landmark[8].y < hand_landmarks.landmark[6].y:
            return False
        # Middle folded
        if hand_landmarks.landmark[12].y < hand_landmarks.landmark[10].y:
            return False
        # Ring folded
        if hand_landmarks.landmark[16].y < hand_landmarks.landmark[14].y:
            return False
        
        # Thumb is ignored for this gesture as per instructions
            
        return True

    def detect_index_direction(self, hand_landmarks):
        """Detectează privitul la stânga sau la dreapta (doar degetul INDEX extins lateral)."""
        wrist = hand_landmarks.landmark[0]
        def dist(p1, p2): return math.hypot(p1.x - p2.x, p1.y - p2.y)
        
        # Middle, Ring, Pinky folded
        for tip_idx, pip_idx in [(12, 10), (16, 14), (20, 18)]:
            if dist(hand_landmarks.landmark[tip_idx], wrist) > dist(hand_landmarks.landmark[pip_idx], wrist):
                return None

        # Index extended
        if dist(hand_landmarks.landmark[8], wrist) < dist(hand_landmarks.landmark[6], wrist):
            return None

        delta_x = hand_landmarks.landmark[8].x - hand_landmarks.landmark[5].x

        if delta_x < -STREET_VIEW_LOOK_DIRECTION_MIN_DELTA:
            return "LEFT"
        elif delta_x > STREET_VIEW_LOOK_DIRECTION_MIN_DELTA:
            return "RIGHT"
        return None

    def detect_peace_sign_direction(self, hand_landmarks):
        """Detectează mișcarea înainte (Peace sign RIGHT) sau înapoi (Peace sign LEFT)."""
        wrist = hand_landmarks.landmark[0]
        def dist(p1, p2): return math.hypot(p1.x - p2.x, p1.y - p2.y)

        # Ring + Pinky folded
        for tip_idx, pip_idx in [(16, 14), (20, 18)]:
            if dist(hand_landmarks.landmark[tip_idx], wrist) > dist(hand_landmarks.landmark[pip_idx], wrist):
                return None

        # Index + Middle extended
        for tip_idx, pip_idx in [(8, 6), (12, 10)]:
            if dist(hand_landmarks.landmark[tip_idx], wrist) < dist(hand_landmarks.landmark[pip_idx], wrist):
                return None

        avg_tip_x = (hand_landmarks.landmark[8].x + hand_landmarks.landmark[12].x) / 2
        avg_mcp_x = (hand_landmarks.landmark[5].x + hand_landmarks.landmark[9].x) / 2

        delta_x = avg_tip_x - avg_mcp_x

        if delta_x > STREET_VIEW_MOVE_HORIZONTAL_MIN_DELTA:
            return "FORWARD"
        elif delta_x < -STREET_VIEW_MOVE_HORIZONTAL_MIN_DELTA:
            return "BACKWARD"
            
        return None

    def detect_pinch_pan(self, multi_hand_landmarks):
        self.frame_count += 1
        
        # Cooldowns update
        if self.zoom_out_cooldown_counter > 0: self.zoom_out_cooldown_counter -= 1
        else: self.zoom_out_cooldown_active = False
        
        if self.open_palm_zoom_in_cooldown > 0: self.open_palm_zoom_in_cooldown -= 1
        
        if self.enter_street_view_cooldown > 0: self.enter_street_view_cooldown -= 1
        
        if self.exit_street_view_cooldown > 0: self.exit_street_view_cooldown -= 1
        
        if self.north_reset_cooldown > 0: self.north_reset_cooldown -= 1
        
        if self.sv_look_cooldown > 0: self.sv_look_cooldown -= 1
        if self.sv_move_cooldown > 0: self.sv_move_cooldown -= 1

        if not multi_hand_landmarks or len(multi_hand_landmarks) == 0:
            self._reset_all_states()
            return None, 0, 0

        hand0 = multi_hand_landmarks[0]

        # Prioritate 0: Interactive Street View Drag Mode
        if USE_INTERACTIVE_STREET_VIEW_DRAG and self.street_view_drag_mode:
            # Check for Peace Sign Drop
            if self.is_peace_sign_drop(hand0):
                self.peace_sign_drop_frames += 1
                if self.peace_sign_drop_frames >= PEACE_SIGN_DROP_HOLD_FRAMES:
                    self.street_view_drag_mode = False
                    self.peace_sign_drop_frames = 0
                    self.street_view_drag_history = []
                    return "STREET_VIEW_DROP_PEGMAN", 0, 0
            else:
                self.peace_sign_drop_frames = 0
            
            # Dragging: control point is midpoint between index and middle tips
            p8 = hand0.landmark[8]
            p12 = hand0.landmark[12]
            control_point = np.array([(p8.x + p12.x) / 2, (p8.y + p12.y) / 2])
            
            self.street_view_drag_history.append(control_point)
            if len(self.street_view_drag_history) > STREET_VIEW_PEGMAN_DRAG_SMOOTHING_WINDOW:
                self.street_view_drag_history.pop(0)
            
            smoothed_point = np.mean(self.street_view_drag_history, axis=0)
            return "STREET_VIEW_DRAG_PEGMAN", smoothed_point[0], smoothed_point[1]

        # Prioritate 1: Active PAN (Pinch-drag)
        dist_thumb_index0 = self.get_pinch_distance(hand0)
        is_pinching0 = dist_thumb_index0 < PINCH_DISTANCE_THRESHOLD
        
        if is_pinching0 or self.prev_smoothed_pinch is not None:
            self._reset_two_hand_rotate_state()
            self.open_palm_zoom_in_frames = 0
            self.fist_hold_counter = 0
            self.enter_street_view_frames = 0
            self.exit_street_view_frames = 0
            self.north_reset_frames = 0
            self.sv_look_left_frames = 0
            self.sv_look_right_frames = 0
            self.sv_move_fwd_frames = 0
            self.sv_move_bwd_frames = 0
            
            if is_pinching0:
                current_pinch_center = self.get_pinch_center(hand0)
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
            else:
                self.pinch_history = []
                self.prev_smoothed_pinch = None
                # Continuăm la restul gesturilor după release

        # Prioritate 2: FIST / ZOOM_OUT (Prima mână)
        if self.is_fist(hand0):
            self._reset_two_hand_rotate_state()
            self.open_palm_zoom_in_frames = 0
            self.enter_street_view_frames = 0
            self.exit_street_view_frames = 0
            self.north_reset_frames = 0
            self.sv_look_left_frames = 0
            self.sv_look_right_frames = 0
            self.sv_move_fwd_frames = 0
            self.sv_move_bwd_frames = 0
            if not self.zoom_out_cooldown_active:
                self.fist_hold_counter += 1
                if self.fist_hold_counter >= ZOOM_OUT_HOLD_FRAMES:
                    relative_frame = self.fist_hold_counter - ZOOM_OUT_HOLD_FRAMES
                    if relative_frame % ZOOM_OUT_REPEAT_INTERVAL == 0:
                        return "ZOOM_OUT", 0, 0
            return "FIST_DETECTED", 0, 0
        else:
            if self.fist_hold_counter >= ZOOM_OUT_HOLD_FRAMES:
                self.zoom_out_cooldown_counter = ZOOM_OUT_COOLDOWN_FRAMES
                self.zoom_out_cooldown_active = True
            self.fist_hold_counter = 0

        # Prioritate 3: TWO_HAND_OPEN_PALM_ROTATE_TILT
        two_hand_rotate_detected = False
        if USE_TWO_HAND_OPEN_PALM_ROTATE and len(multi_hand_landmarks) >= 2:
            h1, h2 = multi_hand_landmarks[0], multi_hand_landmarks[1]
            if self.is_open_palm(h1) and self.is_open_palm(h2):
                two_hand_rotate_detected = True
                self.two_hand_rotate_active_frames += 1
                self.two_hand_rotate_invalid_frames = 0
                self.open_palm_zoom_in_frames = 0
                self.enter_street_view_frames = 0
                self.exit_street_view_frames = 0
                self.north_reset_frames = 0
                self.sv_look_left_frames = 0
                self.sv_look_right_frames = 0
                self.sv_move_fwd_frames = 0
                self.sv_move_bwd_frames = 0
                
                if self.two_hand_rotate_active_frames >= TWO_HAND_OPEN_PALM_MIN_ACTIVE_FRAMES:
                    self.two_hand_rotate_active = True
                    # Control point is the average of both palm centers
                    p1 = self.get_palm_center(h1)
                    p2 = self.get_palm_center(h2)
                    avg_center = (p1 + p2) / 2
                    
                    self.two_hand_rotate_history.append(avg_center)
                    if len(self.two_hand_rotate_history) > TWO_HAND_ROTATE_SMOOTHING_WINDOW:
                        self.two_hand_rotate_history.pop(0)
                        
                    smoothed_point = np.mean(self.two_hand_rotate_history, axis=0)
                    gesture = "ROTATE_TILT_HOLD"
                    dx, dy = 0, 0
                    
                    if self.prev_smoothed_two_hand_rotate is not None:
                        dx = smoothed_point[0] - self.prev_smoothed_two_hand_rotate[0]
                        dy = smoothed_point[1] - self.prev_smoothed_two_hand_rotate[1]
                        if abs(dx) > TWO_HAND_ROTATE_MOVEMENT_THRESHOLD or abs(dy) > TWO_HAND_ROTATE_MOVEMENT_THRESHOLD:
                            gesture = "ROTATE_TILT_DRAG"
                            
                    self.prev_smoothed_two_hand_rotate = smoothed_point
                    return gesture, dx, dy
            else:
                if self.two_hand_rotate_active:
                    self.two_hand_rotate_invalid_frames += 1
                    if self.two_hand_rotate_invalid_frames > TWO_HAND_OPEN_PALM_INVALID_TOLERANCE_FRAMES:
                        self._reset_two_hand_rotate_state()
                else:
                    self._reset_two_hand_rotate_state()
        else:
            if self.two_hand_rotate_active:
                self.two_hand_rotate_invalid_frames += 1
                if self.two_hand_rotate_invalid_frames > TWO_HAND_OPEN_PALM_INVALID_TOLERANCE_FRAMES:
                    self._reset_two_hand_rotate_state()
            else:
                self._reset_two_hand_rotate_state()

        # Prioritate 4: ENTER_STREET_VIEW (Three-finger hold)
        if USE_ENTER_STREET_VIEW_GESTURE and self.is_three_finger_street_view(hand0):
            if not self.two_hand_rotate_active and self.enter_street_view_cooldown == 0:
                self.enter_street_view_frames += 1
                self.open_palm_zoom_in_frames = 0
                self.exit_street_view_frames = 0
                self.north_reset_frames = 0
                if self.enter_street_view_frames >= THREE_FINGER_STREET_VIEW_HOLD_FRAMES:
                    self.enter_street_view_cooldown = THREE_FINGER_STREET_VIEW_COOLDOWN_FRAMES
                    self.enter_street_view_frames = 0
                    if USE_INTERACTIVE_STREET_VIEW_DRAG:
                        self.street_view_drag_mode = True
                        return "STREET_VIEW_GRAB_PEGMAN", 0, 0
                    else:
                        return "ENTER_STREET_VIEW", 0, 0
            return "THREE_FINGER_DETECTED", 0, 0
        else:
            self.enter_street_view_frames = 0

        # Prioritate 5: EXIT_STREET_VIEW (L-sign hold)
        if USE_EXIT_STREET_VIEW_GESTURE and self.is_l_sign_exit(hand0):
            if not self.two_hand_rotate_active and self.exit_street_view_cooldown == 0:
                self.exit_street_view_frames += 1
                self.open_palm_zoom_in_frames = 0
                self.north_reset_frames = 0
                if self.exit_street_view_frames >= EXIT_STREET_VIEW_HOLD_FRAMES:
                    self.exit_street_view_cooldown = EXIT_STREET_VIEW_COOLDOWN_FRAMES
                    self.exit_street_view_frames = 0
                    return "EXIT_STREET_VIEW", 0, 0
            return "L_SIGN_DETECTED", 0, 0
        else:
            self.exit_street_view_frames = 0

        # Prioritate 6: NORTH_RESET (Pinky-only hold)
        if USE_NORTH_RESET_GESTURE and self.is_pinky_only(hand0):
            if not self.two_hand_rotate_active and self.north_reset_cooldown == 0:
                self.north_reset_frames += 1
                self.open_palm_zoom_in_frames = 0
                if self.north_reset_frames >= NORTH_RESET_HOLD_FRAMES:
                    self.north_reset_cooldown = NORTH_RESET_COOLDOWN_FRAMES
                    self.north_reset_frames = 0
                    return "NORTH_RESET", 0, 0
            return "PINKY_ONLY_DETECTED", 0, 0
        else:
            self.north_reset_frames = 0

        # Prioritate 6.5: STREET VIEW NAVIGATION
        if USE_STREET_VIEW_NAVIGATION_GESTURES and not self.two_hand_rotate_active:
            # Check Look gestures
            look_dir = self.detect_index_direction(hand0)
            if look_dir == "LEFT":
                self.sv_look_right_frames = 0
                if self.sv_look_cooldown == 0:
                    self.sv_look_left_frames += 1
                    if self.sv_look_left_frames >= STREET_VIEW_LOOK_HOLD_FRAMES:
                        rel_frame = self.sv_look_left_frames - STREET_VIEW_LOOK_HOLD_FRAMES
                        if rel_frame % STREET_VIEW_LOOK_REPEAT_FRAMES == 0:
                            return "STREET_VIEW_LOOK_LEFT", 0, 0
                return "SV_LOOK_LEFT_DETECTED", 0, 0
            elif look_dir == "RIGHT":
                self.sv_look_left_frames = 0
                if self.sv_look_cooldown == 0:
                    self.sv_look_right_frames += 1
                    if self.sv_look_right_frames >= STREET_VIEW_LOOK_HOLD_FRAMES:
                        rel_frame = self.sv_look_right_frames - STREET_VIEW_LOOK_HOLD_FRAMES
                        if rel_frame % STREET_VIEW_LOOK_REPEAT_FRAMES == 0:
                            return "STREET_VIEW_LOOK_RIGHT", 0, 0
                return "SV_LOOK_RIGHT_DETECTED", 0, 0
            else:
                if self.sv_look_left_frames >= STREET_VIEW_LOOK_HOLD_FRAMES or self.sv_look_right_frames >= STREET_VIEW_LOOK_HOLD_FRAMES:
                    self.sv_look_cooldown = STREET_VIEW_LOOK_COOLDOWN_FRAMES
                self.sv_look_left_frames = 0
                self.sv_look_right_frames = 0

            # Check Move gestures
            move_dir = self.detect_peace_sign_direction(hand0)
            if move_dir == "FORWARD":
                self.sv_move_bwd_frames = 0
                if self.sv_move_cooldown == 0:
                    self.sv_move_fwd_frames += 1
                    if self.sv_move_fwd_frames >= STREET_VIEW_MOVE_HOLD_FRAMES:
                        rel_frame = self.sv_move_fwd_frames - STREET_VIEW_MOVE_HOLD_FRAMES
                        if rel_frame % STREET_VIEW_MOVE_REPEAT_FRAMES == 0:
                            return "STREET_VIEW_MOVE_FORWARD", 0, 0
                return "SV_MOVE_FWD_DETECTED", 0, 0
            elif move_dir == "BACKWARD":
                self.sv_move_fwd_frames = 0
                if self.sv_move_cooldown == 0:
                    self.sv_move_bwd_frames += 1
                    if self.sv_move_bwd_frames >= STREET_VIEW_MOVE_HOLD_FRAMES:
                        rel_frame = self.sv_move_bwd_frames - STREET_VIEW_MOVE_HOLD_FRAMES
                        if rel_frame % STREET_VIEW_MOVE_REPEAT_FRAMES == 0:
                            return "STREET_VIEW_MOVE_BACKWARD", 0, 0
                return "SV_MOVE_BWD_DETECTED", 0, 0
            else:
                if self.sv_move_fwd_frames >= STREET_VIEW_MOVE_HOLD_FRAMES or self.sv_move_bwd_frames >= STREET_VIEW_MOVE_HOLD_FRAMES:
                    self.sv_move_cooldown = STREET_VIEW_MOVE_COOLDOWN_FRAMES
                self.sv_move_fwd_frames = 0
                self.sv_move_bwd_frames = 0

        # Prioritate 7: ONE_HAND_OPEN_PALM / ZOOM_IN
        if USE_OPEN_PALM_ZOOM_IN and self.is_open_palm(hand0):
            if not self.two_hand_rotate_active and self.open_palm_zoom_in_cooldown == 0:
                self.open_palm_zoom_in_frames += 1
                if self.open_palm_zoom_in_frames >= OPEN_PALM_ZOOM_IN_HOLD_FRAMES:
                    relative_frame = self.open_palm_zoom_in_frames - OPEN_PALM_ZOOM_IN_HOLD_FRAMES
                    if relative_frame % OPEN_PALM_ZOOM_IN_REPEAT_FRAMES == 0:
                        return "ZOOM_IN", 0, 0
            return "OPEN_PALM_DETECTED", 0, 0
        else:
            if self.open_palm_zoom_in_frames >= OPEN_PALM_ZOOM_IN_HOLD_FRAMES:
                self.open_palm_zoom_in_cooldown = OPEN_PALM_ZOOM_IN_COOLDOWN_FRAMES
            self.open_palm_zoom_in_frames = 0

        return None, 0, 0

    def _reset_two_hand_rotate_state(self):
        self.two_hand_rotate_active = False
        self.two_hand_rotate_active_frames = 0
        self.two_hand_rotate_invalid_frames = 0
        self.two_hand_rotate_history = []
        self.prev_smoothed_two_hand_rotate = None

    def _reset_cursor_move_state(self):
        self.cursor_move_active_frames = 0
        self.cursor_move_history = []

    def _reset_all_states(self):
        self.pinch_history = []
        self.prev_smoothed_pinch = None
        self.prev_pinch_dist = None
        self.fist_hold_counter = 0
        self.open_palm_zoom_in_frames = 0
        self.enter_street_view_frames = 0
        self.exit_street_view_frames = 0
        self.north_reset_frames = 0
        self.street_view_drag_mode = False
        self.peace_sign_drop_frames = 0
        self.street_view_drag_history = []
        self.sv_look_left_frames = 0
        self.sv_look_right_frames = 0
        self.sv_move_fwd_frames = 0
        self.sv_move_bwd_frames = 0
        self._reset_two_hand_rotate_state()
        self._reset_cursor_move_state()

    def detect_gesture(self, hand_landmarks): return None, 0, 0
    def is_index_pointing(self, hand_landmarks): return False
    def is_two_finger_pose(self, hand_landmarks): return False
    def is_cursor_move_pose(self, hand_landmarks): return False
    def detect_pointing_pan(self, hand_landmarks): return None, 0, 0

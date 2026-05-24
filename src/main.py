import cv2
from camera import Camera
from hand_tracker import HandTracker
from gestures.gesture_detector import GestureDetector
from control.earth_controller import GoogleEarthController
from utils.config import (
    CAMERA_INDEX, 
    DISPLAY_GESTURE_TEXT, 
    USE_POINTING_FOR_PAN, 
    USE_PINCH_FOR_PAN,
    MIRROR_CAMERA_VIEW,
    USE_DYNAMIC_VIEWPORT,
    PEGMAN_DRAG_CALIBRATION_MODE,
    RESIZE_FRAME_FOR_PROCESSING,
    PROCESSING_FRAME_WIDTH,
    PROCESSING_FRAME_HEIGHT,
    SHOW_CAMERA_DEBUG_WINDOW
)

def main():
    camera = Camera(CAMERA_INDEX)

    if not camera.is_opened():
        print(f"Eroare: camera cu index {CAMERA_INDEX} nu poate fi accesată.")
        return

    tracker = HandTracker()
    detector = GestureDetector()
    controller = GoogleEarthController()

    try:
        while True:
            success, frame = camera.read()

            if not success:
                print("Eroare: nu se poate citi frame-ul.")
                break

            # Optimization: Resize frame early if requested
            if RESIZE_FRAME_FOR_PROCESSING:
                frame = cv2.resize(frame, (PROCESSING_FRAME_WIDTH, PROCESSING_FRAME_HEIGHT))

            # Frame flip based on config
            if MIRROR_CAMERA_VIEW:
                frame = cv2.flip(frame, 1)
            
            # Hand processing
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = tracker.process(rgb_frame)

            # Drawing landmarks
            tracker.draw_landmarks(frame, results)

            # Gesture detection
            gesture = None
            dx, dy = 0, 0
            
            # Pasăm toate mâinile detectate pentru suport Two-Hand Cursor
            multi_hand_landmarks = results.multi_hand_landmarks if results.multi_hand_landmarks else []
            gesture, dx, dy = detector.detect_pinch_pan(multi_hand_landmarks)

            # Google Earth Control
            if gesture == "ENTER_STREET_VIEW":
                controller.enter_street_view()
            elif gesture == "EXIT_STREET_VIEW":
                controller.exit_street_view()
            elif gesture == "NORTH_RESET":
                controller.north_reset()
            elif gesture == "STREET_VIEW_GRAB_PEGMAN":
                controller.start_street_view_drag()
            elif gesture == "STREET_VIEW_DRAG_PEGMAN":
                controller.drag_street_view_pegman(dx, dy)
            elif gesture == "STREET_VIEW_DROP_PEGMAN":
                controller.drop_street_view_pegman()
            elif gesture == "STREET_VIEW_LOOK_LEFT":
                controller.street_view_look_left()
            elif gesture == "STREET_VIEW_LOOK_RIGHT":
                controller.street_view_look_right()
            elif gesture == "STREET_VIEW_MOVE_FORWARD":
                controller.street_view_move_forward()
            elif gesture == "STREET_VIEW_MOVE_BACKWARD":
                controller.street_view_move_backward()
            else:
                controller.handle_gesture(gesture, dx, dy)

            # Display gesture text
            if DISPLAY_GESTURE_TEXT:
                display_gesture = gesture
                if gesture == "ROTATE_TILT_HOLD":
                    display_gesture = "TWO_HAND_ROTATE_TILT (READY)"
                elif gesture == "ROTATE_TILT_DRAG":
                    display_gesture = "TWO_HAND_ROTATE_TILT"
                elif gesture == "CURSOR_MOVE":
                    display_gesture = "CURSOR_MOVE"
                elif gesture == "ZOOM_IN":
                    display_gesture = "OPEN_PALM_ZOOM_IN"
                elif gesture == "ZOOM_OUT":
                    display_gesture = "FIST_ZOOM_OUT"
                elif gesture == "PINCH_DRAG" or gesture == "PINCH_HOLD":
                    display_gesture = "PAN_DRAG"
                elif gesture == "FIST_DETECTED":
                    display_gesture = "FIST (HOLD...)"
                elif gesture == "OPEN_PALM_DETECTED":
                    display_gesture = "OPEN_PALM (HOLD...)"
                elif gesture == "ENTER_STREET_VIEW":
                    display_gesture = "ENTER_STREET_VIEW"
                elif gesture == "THREE_FINGER_DETECTED":
                    display_gesture = "THREE_FINGER_STREET_VIEW (HOLD...)"
                elif gesture == "EXIT_STREET_VIEW":
                    display_gesture = "EXIT_STREET_VIEW"
                elif gesture == "L_SIGN_DETECTED":
                    display_gesture = "L_SIGN_EXIT_STREET_VIEW (HOLD...)"
                elif gesture == "NORTH_RESET":
                    display_gesture = "NORTH_RESET"
                elif gesture == "PINKY_ONLY_DETECTED":
                    display_gesture = "PINKY_NORTH_RESET (HOLD...)"
                elif gesture == "STREET_VIEW_GRAB_PEGMAN":
                    display_gesture = "THREE_FINGER_GRAB_PEGMAN"
                elif gesture == "STREET_VIEW_DRAG_PEGMAN":
                    display_gesture = "DRAG_PEGMAN"
                elif gesture == "STREET_VIEW_DROP_PEGMAN":
                    display_gesture = "PEACE_SIGN_DROP"
                elif gesture == "STREET_VIEW_LOOK_LEFT" or gesture == "SV_LOOK_LEFT_DETECTED":
                    display_gesture = "SV_LOOK_LEFT"
                elif gesture == "STREET_VIEW_LOOK_RIGHT" or gesture == "SV_LOOK_RIGHT_DETECTED":
                    display_gesture = "SV_LOOK_RIGHT"
                elif gesture == "STREET_VIEW_MOVE_FORWARD" or gesture == "SV_MOVE_FWD_DETECTED":
                    display_gesture = "SV_MOVE_FORWARD"
                elif gesture == "STREET_VIEW_MOVE_BACKWARD" or gesture == "SV_MOVE_BWD_DETECTED":
                    display_gesture = "SV_MOVE_BACKWARD"
                
                mirror_status = "ON" if MIRROR_CAMERA_VIEW else "OFF"
                viewport_status = "DYNAMIC" if USE_DYNAMIC_VIEWPORT else "FIXED"
                calib_status = "ON" if PEGMAN_DRAG_CALIBRATION_MODE else "OFF"
                text = f"Action: {display_gesture} | Mirror: {mirror_status} | Viewport: {viewport_status} | PegmanCalib: {calib_status}"
                cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1, cv2.LINE_AA)

            # Display window
            if SHOW_CAMERA_DEBUG_WINDOW:
                cv2.imshow("Google Earth Gestures - Hand Tracking", frame)

            # Quit on q
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        # Cleanup pentru taste/mouse blocate
        controller.cleanup()
        camera.release()
        tracker.close()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

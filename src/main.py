import cv2
from camera import Camera
from hand_tracker import HandTracker
from gestures.gesture_detector import GestureDetector
from control.earth_controller import GoogleEarthController
from utils.config import CAMERA_INDEX, DISPLAY_GESTURE_TEXT, USE_POINTING_FOR_PAN, USE_PINCH_FOR_PAN

def main():
    camera = Camera(CAMERA_INDEX)

    if not camera.is_opened():
        print("Eroare: camera nu poate fi accesată.")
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

            # Frame flip
            frame = cv2.flip(frame, 1)
            
            # Hand processing
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = tracker.process(rgb_frame)

            # Drawing landmarks
            tracker.draw_landmarks(frame, results)

            # Gesture detection
            gesture = None
            dx, dy = 0, 0
            if results.multi_hand_landmarks:
                # Use the first hand for gesture detection
                if USE_PINCH_FOR_PAN:
                    gesture, dx, dy = detector.detect_pinch_pan(results.multi_hand_landmarks[0])
                elif USE_POINTING_FOR_PAN:
                    gesture, dx, dy = detector.detect_pointing_pan(results.multi_hand_landmarks[0])
                else:
                    gesture, dx, dy = detector.detect_gesture(results.multi_hand_landmarks[0])
            else:
                # Reset detector state when no hands are detected
                if USE_PINCH_FOR_PAN:
                    gesture, dx, dy = detector.detect_pinch_pan(None)
                elif USE_POINTING_FOR_PAN:
                    gesture, dx, dy = detector.detect_pointing_pan(None)
                else:
                    gesture, dx, dy = detector.detect_gesture(None)

            # Google Earth Control
            controller.handle_gesture(gesture, dx, dy)

            # Display gesture text
            if DISPLAY_GESTURE_TEXT:
                text = f"Gesture: {gesture}"
                cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

            # Display window
            cv2.imshow("Google Earth Gestures - Hand Tracking", frame)

            # Quit on q
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        camera.release()
        tracker.close()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

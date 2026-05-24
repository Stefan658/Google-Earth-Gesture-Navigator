import cv2
import time

def test_cameras():
    print("--- Camera Index Scanner (CAP_DSHOW) ---")
    print("Goal: Identify direct DroidCam USB vs OBS Virtual Camera.")
    print("Press 'q' to skip to next index or wait 3 seconds per camera.\n")

    for index in range(11):
        print(f"Testing Camera Index {index}...")

        # Using CAP_DSHOW for better hardware identification on Windows
        cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)

        if not cap.isOpened():
            print(f"Index {index}: NOT AVAILABLE")
            continue

        # Get metadata
        w = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        h = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        fps = cap.get(cv2.CAP_PROP_FPS)

        print(f"Index {index}: SUCCESS")
        print(f"  > Resolution: {w}x{h}")
        print(f"  > FPS: {fps}")

        start_time = time.time()
        while (time.time() - start_time) < 3.0:
            ret, frame = cap.read()

            if not ret:
                print(f"  > Error: Could not read frame from index {index}")
                break

            # Add index info to frame
            cv2.putText(frame, f"Index: {index} | {w}x{h}", (20, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)

            cv2.imshow(f"Camera Index {index}", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                print("  > Skipped by user")
                break

        cap.release()
        cv2.destroyAllWindows()
        print(f"Index {index}: Preview closed\n")

    print("--- Scan Complete ---")

if __name__ == "__main__":
    test_cameras()
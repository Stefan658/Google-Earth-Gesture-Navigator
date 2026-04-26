import cv2

for index in range(10):
    print(f"Testez camera {index}...")

    cap = cv2.VideoCapture(index)

    if not cap.isOpened():
        print(f"Camera {index}: NU poate fi deschisa")
        continue

    print(f"Camera {index}: OK")

    while True:
        ret, frame = cap.read()

        if not ret:
            print(f"Camera {index}: nu se poate citi frame-ul")
            break

        cv2.imshow(f"Camera {index}", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
# Google Earth Gestures - Gemini Instructions

This is a Python computer vision project for controlling Google Earth Web using hand gestures.

## Tech stack
- Python
- OpenCV
- MediaPipe classic API
- PyAutoGUI
- NumPy
- VS Code
- venv

## Current validated setup
- Camera source is OBS Virtual Camera at OpenCV index 2.
- MediaPipe version must remain compatible with `mp.solutions`.
- The working MediaPipe version is `mediapipe==0.10.14`.

## Development rules
- Modify only the files explicitly mentioned with @filepath.
- Keep changes minimal and incremental.
- Do not rewrite the entire project unless asked.
- Do not introduce new dependencies unless asked.
- Preserve the current working camera + MediaPipe behavior.
- Use modular architecture:
  - camera.py for camera access
  - hand_tracker.py for MediaPipe logic
  - gestures/gesture_detector.py for gesture recognition
  - control/earth_controller.py for Google Earth control
  - utils/config.py for constants/config

## Run command
Use:
python src/main.py
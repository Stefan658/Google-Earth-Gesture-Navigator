import pyautogui
import time
from utils.config import (
    ENABLE_GOOGLE_EARTH_CONTROL,
    MOUSE_DRAG_DURATION,
    MOUSE_HOLD_BEFORE_DRAG,
    MOUSE_HOLD_AFTER_DRAG,
    CONTROL_COOLDOWN_FRAMES,
    EARTH_VIEWPORT_CENTER_X,
    EARTH_VIEWPORT_CENTER_Y,
    PINCH_DRAG_SENSITIVITY
)

class GoogleEarthController:
    def __init__(self):
        self.frame_counter = 0
        self.is_dragging = False
        # PyAutoGUI safety settings
        pyautogui.FAILSAFE = True
        # Set a small pause between pyautogui commands
        pyautogui.PAUSE = 0.001 # Reduced for better performance

    def handle_gesture(self, gesture, dx=0, dy=0):
        if not ENABLE_GOOGLE_EARTH_CONTROL:
            return

        # Consider both hold and drag as active pinch states
        pinch_gestures = ["PINCH_DRAG", "PINCH_HOLD", "POINT_DRAG", "POINT_IDLE", "PALM_DRAG", "OPEN_PALM_IDLE"]
        is_pinching = gesture in pinch_gestures

        if is_pinching:
            # If we just started pinching, move to center and press down
            if not self.is_dragging:
                print(f"DRAG_START gesture={gesture}, pos=({EARTH_VIEWPORT_CENTER_X}, {EARTH_VIEWPORT_CENTER_Y})")
                try:
                    pyautogui.moveTo(EARTH_VIEWPORT_CENTER_X, EARTH_VIEWPORT_CENTER_Y, duration=0.05)
                    pyautogui.mouseDown(button="left")
                    time.sleep(MOUSE_HOLD_BEFORE_DRAG)
                    self.is_dragging = True
                    self.frame_counter = 0
                except Exception as e:
                    print(f"PyAutoGUI error during mouseDown: {e}")
                    return

            # If we are dragging, apply the displacement
            if self.is_dragging:
                # Convert normalized displacement to pixels
                move_x = int(dx * PINCH_DRAG_SENSITIVITY)
                move_y = int(dy * PINCH_DRAG_SENSITIVITY)

                if move_x != 0 or move_y != 0:
                    # Invert movement for intuitive dragging (moving hand left drags map left)
                    # Actually, Google Earth drag moves the map *with* the cursor.
                    # If I move hand left, I move cursor left, map moves left.
                    try:
                        pyautogui.moveRel(move_x, move_y, duration=MOUSE_DRAG_DURATION)
                    except Exception as e:
                        print(f"PyAutoGUI error during moveRel: {e}")
        else:
            # Release if dragging
            if self.is_dragging:
                print("DRAG_RELEASE")
                try:
                    time.sleep(MOUSE_HOLD_AFTER_DRAG)
                    pyautogui.mouseUp(button="left")
                except Exception as e:
                    print(f"PyAutoGUI error during mouseUp: {e}")
                finally:
                    self.is_dragging = False
                    self.frame_counter = 0

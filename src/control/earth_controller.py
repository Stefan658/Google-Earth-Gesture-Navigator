import pyautogui
import time
from utils.config import (
    ENABLE_GOOGLE_EARTH_CONTROL,
    MOUSE_DRAG_DURATION,
    MOUSE_HOLD_BEFORE_DRAG,
    MOUSE_HOLD_AFTER_DRAG,
    EARTH_VIEWPORT_CENTER_X,
    EARTH_VIEWPORT_CENTER_Y,
    PINCH_DRAG_SENSITIVITY,
    ZOOM_IN_SENSITIVITY,
    MOUSE_SCROLL_AMOUNT_ZOOM_IN,
    MOUSE_SCROLL_AMOUNT_ZOOM_OUT,
    TWO_FINGER_ROTATE_TILT_SENSITIVITY,
    SHIFT_DRAG_HOLD_BEFORE_MOVE,
    SHIFT_DRAG_HOLD_AFTER_MOVE,
    CURSOR_SCREEN_MARGIN_X,
    CURSOR_SCREEN_MARGIN_Y,
    PAN_INVERT_X,
    PAN_INVERT_Y,
    ROTATE_INVERT_X,
    ROTATE_INVERT_Y,
    TWO_HAND_ROTATE_TILT_SENSITIVITY,
    PAN_INITIAL_DRAG_FORCE,
    PAN_SAFE_START_X,
    PAN_SAFE_START_Y,
    USE_PAN_SAFE_START_POINT,
    PAN_START_MIN_PIXELS,
    STREET_VIEW_PEGMAN_X,
    STREET_VIEW_PEGMAN_Y,
    STREET_VIEW_DROP_X,
    STREET_VIEW_DROP_Y,
    STREET_VIEW_DRAG_DURATION,
    STREET_VIEW_HOLD_BEFORE_DROP,
    USE_DYNAMIC_VIEWPORT,
    VIEWPORT_MARGIN_LEFT,
    VIEWPORT_MARGIN_RIGHT,
    VIEWPORT_MARGIN_TOP,
    VIEWPORT_MARGIN_BOTTOM,
    PEGMAN_RELATIVE_X,
    PEGMAN_RELATIVE_Y,
    STREET_VIEW_DROP_RELATIVE_X,
    STREET_VIEW_DROP_RELATIVE_Y,
    BACK_BUTTON_RELATIVE_X,
    BACK_BUTTON_RELATIVE_Y,
    USE_INTERACTIVE_STREET_VIEW_DRAG,
    STREET_VIEW_DRAG_SCREEN_MARGIN_X,
    STREET_VIEW_DRAG_SCREEN_MARGIN_Y,
    NORTH_RESET_RELATIVE_X,
    NORTH_RESET_RELATIVE_Y,
    RESET_TO_NORTH_RELATIVE_X,
    RESET_TO_NORTH_RELATIVE_Y,
    RESET_TO_NORTH_CLICK_DELAY,
    NORTH_RESET_CLOSE_PANEL_RELATIVE_X,
    NORTH_RESET_CLOSE_PANEL_RELATIVE_Y,
    NORTH_RESET_CLOSE_PANEL_DELAY
)

class GoogleEarthController:
    def __init__(self):
        self.frame_counter = 0
        self.is_dragging = False
        self.is_rotating = False
        self.is_street_view_dragging = False
        self.screen_width, self.screen_height = pyautogui.size()
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.001

    def exit_street_view(self):
        """Action logic to click the Back button in Street View."""
        if not ENABLE_GOOGLE_EARTH_CONTROL:
            return

        print("Action: EXIT_STREET_VIEW (Back Button Click)")
        # Cleanup any active states first
        self.cleanup()

        try:
            sw, sh = pyautogui.size()
            back_x = int(sw * BACK_BUTTON_RELATIVE_X)
            back_y = int(sh * BACK_BUTTON_RELATIVE_Y)

            # Move to Back button and click
            pyautogui.moveTo(back_x, back_y, duration=0.2)
            pyautogui.click()
            print("Action: EXIT_STREET_VIEW complete")
        except Exception as e:
            print(f"PyAutoGUI error during Street View exit: {e}")
        finally:
            # Emergency safety
            self.cleanup()

    def north_reset(self):
        """Action logic to click the North Reset / Compass button, then Reset to North, and finally close the panel."""
        if not ENABLE_GOOGLE_EARTH_CONTROL:
            return

        print("Action: NORTH_RESET (Compass + Reset to North + Close Panel)")
        # Cleanup any active states first
        self.cleanup()

        try:
            sw, sh = pyautogui.size()
            
            # 1. Click compass button using existing coordinates
            nx = int(sw * NORTH_RESET_RELATIVE_X)
            ny = int(sh * NORTH_RESET_RELATIVE_Y)
            pyautogui.moveTo(nx, ny, duration=0.2)
            pyautogui.click()
            
            # 2. Wait for panel to open
            time.sleep(RESET_TO_NORTH_CLICK_DELAY)
            
            # 3. Click "Reset to north" button inside the panel
            rx = int(sw * RESET_TO_NORTH_RELATIVE_X)
            ry = int(sh * RESET_TO_NORTH_RELATIVE_Y)
            pyautogui.moveTo(rx, ry, duration=0.2)
            pyautogui.click()

            # 4. Wait for reset to finish and click close button
            time.sleep(NORTH_RESET_CLOSE_PANEL_DELAY)
            
            # 5. Click close (X) button
            cx = int(sw * NORTH_RESET_CLOSE_PANEL_RELATIVE_X)
            cy = int(sh * NORTH_RESET_CLOSE_PANEL_RELATIVE_Y)
            pyautogui.moveTo(cx, cy, duration=0.2)
            pyautogui.click()
            
            print("Action: NORTH_RESET complete")
        except Exception as e:
            print(f"PyAutoGUI error during North Reset: {e}")
        finally:
            # Emergency safety
            self.cleanup()

    def start_street_view_drag(self):
        """Action logic to grab Pegman."""
        if not ENABLE_GOOGLE_EARTH_CONTROL:
            return

        print("Action: STREET_VIEW_GRAB_PEGMAN")
        self.cleanup()

        try:
            sw, sh = pyautogui.size()
            pegman_x = int(sw * PEGMAN_RELATIVE_X)
            pegman_y = int(sh * PEGMAN_RELATIVE_Y)

            pyautogui.moveTo(pegman_x, pegman_y, duration=0.2)
            pyautogui.mouseDown(button="left")
            time.sleep(STREET_VIEW_HOLD_BEFORE_DROP)
            self.is_street_view_dragging = True
        except Exception as e:
            print(f"PyAutoGUI error during Street View grab: {e}")
            self.cancel_street_view_drag()

    def drag_street_view_pegman(self, x, y):
        """Action logic to drag Pegman to hand coordinates."""
        if not ENABLE_GOOGLE_EARTH_CONTROL or not self.is_street_view_dragging:
            return

        # Map normalized coordinates (0-1) to screen with margins
        screen_x = STREET_VIEW_DRAG_SCREEN_MARGIN_X + x * (self.screen_width - 2 * STREET_VIEW_DRAG_SCREEN_MARGIN_X)
        screen_y = STREET_VIEW_DRAG_SCREEN_MARGIN_Y + y * (self.screen_height - 2 * STREET_VIEW_DRAG_SCREEN_MARGIN_Y)

        try:
            pyautogui.moveTo(screen_x, screen_y, duration=0.01)
        except Exception as e:
            print(f"PyAutoGUI error during Street View drag: {e}")

    def drop_street_view_pegman(self):
        """Action logic to release Pegman."""
        if not ENABLE_GOOGLE_EARTH_CONTROL:
            return

        if self.is_street_view_dragging:
            print("Action: STREET_VIEW_DROP_PEGMAN")
            try:
                time.sleep(STREET_VIEW_HOLD_BEFORE_DROP)
                pyautogui.mouseUp(button="left")
                print("Action: STREET_VIEW_DROP complete")
            except Exception as e:
                print(f"PyAutoGUI error during Street View drop: {e}")
            finally:
                self.is_street_view_dragging = False

    def cancel_street_view_drag(self):
        """Emergency release of Pegman."""
        if self.is_street_view_dragging:
            print("Action: CANCEL_STREET_VIEW_DRAG")
            try:
                pyautogui.mouseUp(button="left")
            except:
                pass
            finally:
                self.is_street_view_dragging = False

    def get_safe_viewport_rect(self):
        """Calculates the safe navigation area based on viewport margins."""
        sw, sh = pyautogui.size()
        safe_left = int(sw * VIEWPORT_MARGIN_LEFT)
        safe_top = int(sh * VIEWPORT_MARGIN_TOP)
        safe_right = int(sw * (1 - VIEWPORT_MARGIN_RIGHT))
        safe_bottom = int(sh * (1 - VIEWPORT_MARGIN_BOTTOM))
        return safe_left, safe_top, safe_right, safe_bottom

    def get_safe_viewport_center(self):
        """Returns the dynamic center of the safe navigation area."""
        left, top, right, bottom = self.get_safe_viewport_rect()
        center_x = (left + right) // 2
        center_y = (top + bottom) // 2
        return center_x, center_y

    def move_cursor(self, x, y):
        """Mută cursorul bazat pe coordonate normalizate (0-1)."""
        if not ENABLE_GOOGLE_EARTH_CONTROL or self.is_dragging or self.is_rotating:
            return

        # Mapare cu margini
        screen_x = CURSOR_SCREEN_MARGIN_X + x * (self.screen_width - 2 * CURSOR_SCREEN_MARGIN_X)
        screen_y = CURSOR_SCREEN_MARGIN_Y + y * (self.screen_height - 2 * CURSOR_SCREEN_MARGIN_Y)

        try:
            pyautogui.moveTo(screen_x, screen_y, duration=0.01)
        except Exception as e:
            print(f"PyAutoGUI moveTo error: {e}")

    def handle_zoom(self, gesture, delta_speed=0):
        if not ENABLE_GOOGLE_EARTH_CONTROL or self.is_dragging or self.is_rotating:
            return

        if gesture == "ZOOM_IN":
            # New one-hand open palm Zoom In uses a fixed scroll amount
            scroll_amount = MOUSE_SCROLL_AMOUNT_ZOOM_IN
            print(f"Action: ZOOM_IN amount={scroll_amount}")
            try:
                pyautogui.scroll(scroll_amount)
            except Exception as e:
                print(f"PyAutoGUI scroll error: {e}")
        elif gesture == "ZOOM_OUT":
            print("Action: ZOOM_OUT")
            try:
                pyautogui.scroll(MOUSE_SCROLL_AMOUNT_ZOOM_OUT)
            except Exception as e:
                print(f"PyAutoGUI scroll error: {e}")

    def handle_gesture(self, gesture, dx=0, dy=0):
        if not ENABLE_GOOGLE_EARTH_CONTROL:
            return

        # Cursor Move check (Disabled for demo, but keeping the logic)
        if gesture == "CURSOR_MOVE":
            if self.is_rotating: self.stop_rotate_tilt_drag()
            if self.is_dragging: self.stop_pan_drag()
            self.move_cursor(dx, dy)
            return

        # Zoom check
        if gesture in ["ZOOM_IN", "ZOOM_OUT"]:
            self.handle_zoom(gesture, dx)
            return

        # Rotate / Tilt check
        rotate_gestures = ["ROTATE_TILT_DRAG", "ROTATE_TILT_HOLD"]
        is_rotating_gesture = gesture in rotate_gestures

        if is_rotating_gesture:
            if self.is_dragging: # Prioritate PAN
                return
            
            if not self.is_rotating:
                print(f"ROTATE_START gesture={gesture}")
                try:
                    # Dynamic start point
                    if USE_DYNAMIC_VIEWPORT:
                        start_x, start_y = self.get_safe_viewport_center()
                    else:
                        start_x, start_y = EARTH_VIEWPORT_CENTER_X, EARTH_VIEWPORT_CENTER_Y
                    
                    pyautogui.moveTo(start_x, start_y, duration=0.05)
                    pyautogui.keyDown("shift")
                    pyautogui.mouseDown(button="left")
                    time.sleep(SHIFT_DRAG_HOLD_BEFORE_MOVE)
                    self.is_rotating = True
                except Exception as e:
                    print(f"PyAutoGUI error during rotate start: {e}")
                    self.stop_rotate_tilt_drag()
                    return

            if self.is_rotating and gesture == "ROTATE_TILT_DRAG":
                inv_x = -1 if ROTATE_INVERT_X else 1
                inv_y = -1 if ROTATE_INVERT_Y else 1
                # Use two-hand sensitivity
                move_x = int(dx * TWO_HAND_ROTATE_TILT_SENSITIVITY * inv_x)
                move_y = int(dy * TWO_HAND_ROTATE_TILT_SENSITIVITY * inv_y)
                
                # Jitter clamping for rotate
                if abs(move_x) < 2: move_x = 0
                if abs(move_y) < 2: move_y = 0
                
                if move_x != 0 or move_y != 0:
                    try:
                        pyautogui.moveRel(move_x, move_y, duration=0.01)
                    except Exception as e:
                        print(f"PyAutoGUI error during rotate move: {e}")
        else:
            if self.is_rotating:
                self.stop_rotate_tilt_drag()

        # Pinch / PAN check
        pinch_gestures = ["PINCH_DRAG", "PINCH_HOLD"]
        is_pinching = gesture in pinch_gestures

        if is_pinching:
            if self.is_rotating: # Blocăm PAN dacă suntem în Rotate
                return
            
            inv_x = -1 if PAN_INVERT_X else 1
            inv_y = -1 if PAN_INVERT_Y else 1
            move_x = int(dx * PINCH_DRAG_SENSITIVITY * inv_x)
            move_y = int(dy * PINCH_DRAG_SENSITIVITY * inv_y)
                
            if not self.is_dragging:
                # Wait for minimum movement threshold to prevent accidental click-like events
                if abs(move_x) < PAN_START_MIN_PIXELS and abs(move_y) < PAN_START_MIN_PIXELS:
                    return

                print(f"DRAG_START gesture={gesture}")
                try:
                    # Dynamic start point
                    if USE_DYNAMIC_VIEWPORT:
                        start_x, start_y = self.get_safe_viewport_center()
                    else:
                        start_x = PAN_SAFE_START_X if USE_PAN_SAFE_START_POINT else EARTH_VIEWPORT_CENTER_X
                        start_y = PAN_SAFE_START_Y if USE_PAN_SAFE_START_POINT else EARTH_VIEWPORT_CENTER_Y
                    
                    pyautogui.moveTo(start_x, start_y, duration=0.05)
                    pyautogui.mouseDown(button="left")
                    time.sleep(MOUSE_HOLD_BEFORE_DRAG)
                    
                    # Directional initial kick helps Google Earth recognize dragging immediately
                    kick_x = (1 if move_x >= 0 else -1) * PAN_INITIAL_DRAG_FORCE
                    kick_y = (1 if move_y >= 0 else -1) * PAN_INITIAL_DRAG_FORCE
                    
                    # Fallback to a default kick if movement is too small to determine direction
                    if abs(move_x) < 2 and abs(move_y) < 2:
                        kick_x = PAN_INITIAL_DRAG_FORCE
                        kick_y = 0
                        
                    pyautogui.moveRel(kick_x, kick_y, duration=0.01)
                    self.is_dragging = True
                except Exception as e:
                    print(f"PyAutoGUI error during mouseDown: {e}")
                    return

            if self.is_dragging:
                # Jitter clamping: very small movements can trigger selection markers
                if abs(move_x) < 2: move_x = 0
                if abs(move_y) < 2: move_y = 0
                
                if move_x != 0 or move_y != 0:
                    try:
                        pyautogui.moveRel(move_x, move_y, duration=MOUSE_DRAG_DURATION)
                    except Exception as e:
                        print(f"PyAutoGUI error during moveRel: {e}")
        else:
            if self.is_dragging:
                self.stop_pan_drag()

    def stop_pan_drag(self):
        if self.is_dragging:
            print("DRAG_RELEASE")
            try:
                time.sleep(MOUSE_HOLD_AFTER_DRAG)
                pyautogui.mouseUp(button="left")
            except Exception as e:
                print(f"PyAutoGUI error during mouseUp: {e}")
            finally:
                self.is_dragging = False

    def stop_rotate_tilt_drag(self):
        if self.is_rotating:
            print("ROTATE_RELEASE")
            try:
                time.sleep(SHIFT_DRAG_HOLD_AFTER_MOVE)
                pyautogui.mouseUp(button="left")
                pyautogui.keyUp("shift")
            except Exception as e:
                print(f"PyAutoGUI error during rotate release: {e}")
            finally:
                self.is_rotating = False

    def enter_street_view(self):
        """Action logic to drag Pegman to the map."""
        if not ENABLE_GOOGLE_EARTH_CONTROL:
            return

        print("Action: ENTER_STREET_VIEW (Pegman Drag)")
        # Cleanup any active states first
        self.cleanup()

        try:
            sw, sh = pyautogui.size()
            
            if USE_DYNAMIC_VIEWPORT:
                pegman_x = int(sw * PEGMAN_RELATIVE_X)
                pegman_y = int(sh * PEGMAN_RELATIVE_Y)
                drop_x = int(sw * STREET_VIEW_DROP_RELATIVE_X)
                drop_y = int(sh * STREET_VIEW_DROP_RELATIVE_Y)
            else:
                pegman_x, pegman_y = STREET_VIEW_PEGMAN_X, STREET_VIEW_PEGMAN_Y
                drop_x, drop_y = STREET_VIEW_DROP_X, STREET_VIEW_DROP_Y

            # Move to Pegman icon
            pyautogui.moveTo(pegman_x, pegman_y, duration=0.2)
            pyautogui.mouseDown(button="left")
            time.sleep(STREET_VIEW_HOLD_BEFORE_DROP)
            
            # Drag Pegman onto the map
            pyautogui.moveTo(drop_x, drop_y, duration=STREET_VIEW_DRAG_DURATION)
            time.sleep(STREET_VIEW_HOLD_BEFORE_DROP)
            
            # Drop Pegman
            pyautogui.mouseUp(button="left")
            print("Action: STREET_VIEW_DROP complete")
        except Exception as e:
            print(f"PyAutoGUI error during Street View entry: {e}")
        finally:
            # Emergency safety
            try:
                pyautogui.mouseUp(button="left")
                pyautogui.keyUp("shift")
            except:
                pass

    def cleanup(self):
        """Eliberare forțată la ieșire."""
        try:
            if self.is_street_view_dragging:
                self.cancel_street_view_drag()
            pyautogui.mouseUp(button="left")
            pyautogui.keyUp("shift")
        except:
            pass
        finally:
            self.is_dragging = False
            self.is_rotating = False
            self.is_street_view_dragging = False

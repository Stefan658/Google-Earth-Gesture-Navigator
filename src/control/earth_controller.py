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
    PAN_INITIAL_DRAG_DURATION,
    PAN_REQUIRE_MOVEMENT_BEFORE_MOUSE_DOWN,
    PAN_SAFE_START_X,
    PAN_SAFE_START_Y,
    PAN_SAFE_START_USE_DYNAMIC_CENTER,
    PAN_SAFE_START_OFFSET_X,
    PAN_SAFE_START_OFFSET_Y,
    USE_PAN_SAFE_START_POINT,
    PAN_START_MIN_PIXELS,
    PAN_MIN_MOVE_PIXELS,
    PAN_MAX_MOVE_PIXELS,
    PAN_MOVE_DURATION,
    PAN_ACCUMULATE_MOVEMENT,
    PAN_ACCUMULATOR_THRESHOLD_PIXELS,
    PAN_DAMPING_FACTOR,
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
    STREET_VIEW_PANEL_CLOSE_RELATIVE_X,
    STREET_VIEW_PANEL_CLOSE_RELATIVE_Y,
    STREET_VIEW_PANEL_CLOSE_DELAY,
    STREET_VIEW_LOOK_KEY_HOLD_DURATION,
    USE_INTERACTIVE_STREET_VIEW_DRAG,
    STREET_VIEW_DRAG_SCREEN_MARGIN_X,
    STREET_VIEW_DRAG_SCREEN_MARGIN_Y,
    STREET_VIEW_DRAG_MARGIN_LEFT,
    STREET_VIEW_DRAG_MARGIN_RIGHT,
    STREET_VIEW_DRAG_MARGIN_TOP,
    STREET_VIEW_DRAG_MARGIN_BOTTOM,
    PEGMAN_DRAG_CALIBRATION_MODE,
    PEGMAN_DRAG_RECT_LEFT,
    PEGMAN_DRAG_RECT_TOP,
    PEGMAN_DRAG_RECT_RIGHT,
    PEGMAN_DRAG_RECT_BOTTOM,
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
        self.pan_accum_x = 0.0
        self.pan_accum_y = 0.0
        self.screen_width, self.screen_height = pyautogui.size()
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.001

    def exit_street_view(self):
        """Action logic to click the Back button in Street View, then close the Street View info panel."""
        if not ENABLE_GOOGLE_EARTH_CONTROL:
            return

        print("Action: EXIT_STREET_VIEW (Back Button + Close Panel)")
        # Cleanup any active states first
        self.cleanup()

        try:
            sw, sh = pyautogui.size()
            
            # 1. Click Back button
            back_x = int(sw * BACK_BUTTON_RELATIVE_X)
            back_y = int(sh * BACK_BUTTON_RELATIVE_Y)
            pyautogui.moveTo(back_x, back_y, duration=0.2)
            pyautogui.click()
            
            # 2. Wait for Google Earth to exit Street View and show the info panel
            time.sleep(STREET_VIEW_PANEL_CLOSE_DELAY)
            
            # 3. Click the Street View panel X button
            close_x = int(sw * STREET_VIEW_PANEL_CLOSE_RELATIVE_X)
            close_y = int(sh * STREET_VIEW_PANEL_CLOSE_RELATIVE_Y)
            pyautogui.moveTo(close_x, close_y, duration=0.2)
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
        """Action logic to drag Pegman to hand coordinates using specific map area margins or calibration rectangle."""
        if not ENABLE_GOOGLE_EARTH_CONTROL or not self.is_street_view_dragging:
            return

        if PEGMAN_DRAG_CALIBRATION_MODE:
            # Use explicit pixel-based calibration rectangle
            left, top = PEGMAN_DRAG_RECT_LEFT, PEGMAN_DRAG_RECT_TOP
            right, bottom = PEGMAN_DRAG_RECT_RIGHT, PEGMAN_DRAG_RECT_BOTTOM
        else:
            # Compute usable map area based on relative margins
            left = int(self.screen_width * STREET_VIEW_DRAG_MARGIN_LEFT)
            right = int(self.screen_width * (1.0 - STREET_VIEW_DRAG_MARGIN_RIGHT))
            top = int(self.screen_height * STREET_VIEW_DRAG_MARGIN_TOP)
            bottom = int(self.screen_height * (1.0 - STREET_VIEW_DRAG_MARGIN_BOTTOM))

        # Map normalized hand coordinates (0-1) to this area
        screen_x = left + x * (right - left)
        screen_y = top + y * (bottom - top)

        # Clamp to area to prevent dragging over toolbars/panels
        screen_x = max(left, min(right, int(screen_x)))
        screen_y = max(top, min(bottom, int(screen_y)))

        # Increment frame counter for internal throttling
        self.frame_counter += 1
        if self.frame_counter % 20 == 0:
            print(f"PEGMAN DRAG MAP: hand=({x:.2f},{y:.2f}) screen=({screen_x},{screen_y}) rect=({left},{top},{right},{bottom})")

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

    def street_view_look_left(self):
        if not ENABLE_GOOGLE_EARTH_CONTROL: return
        print("Action: STREET_VIEW_LOOK_LEFT")
        try:
            pyautogui.keyDown("left")
            time.sleep(STREET_VIEW_LOOK_KEY_HOLD_DURATION)
        finally:
            pyautogui.keyUp("left")

    def street_view_look_right(self):
        if not ENABLE_GOOGLE_EARTH_CONTROL: return
        print("Action: STREET_VIEW_LOOK_RIGHT")
        try:
            pyautogui.keyDown("right")
            time.sleep(STREET_VIEW_LOOK_KEY_HOLD_DURATION)
        finally:
            pyautogui.keyUp("right")

    def street_view_move_forward(self):
        if not ENABLE_GOOGLE_EARTH_CONTROL: return
        print("Action: STREET_VIEW_MOVE_FORWARD")
        pyautogui.press("up")

    def street_view_move_backward(self):
        if not ENABLE_GOOGLE_EARTH_CONTROL: return
        print("Action: STREET_VIEW_MOVE_BACKWARD")
        pyautogui.press("down")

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
                if PAN_REQUIRE_MOVEMENT_BEFORE_MOUSE_DOWN:
                    if abs(move_x) < PAN_START_MIN_PIXELS and abs(move_y) < PAN_START_MIN_PIXELS:
                        return

                print(f"DRAG_START gesture={gesture}")
                try:
                    # Explicitly stop rotation and release Shift before starting PAN
                    if self.is_rotating:
                        self.stop_rotate_tilt_drag()
                    pyautogui.keyUp("shift")

                    # Calculate safe start point
                    if PAN_SAFE_START_USE_DYNAMIC_CENTER:
                        center_x, center_y = self.get_safe_viewport_center()
                        start_x = center_x + PAN_SAFE_START_OFFSET_X
                        start_y = center_y + PAN_SAFE_START_OFFSET_Y
                    else:
                        start_x = PAN_SAFE_START_X if USE_PAN_SAFE_START_POINT else EARTH_VIEWPORT_CENTER_X
                        start_y = PAN_SAFE_START_Y if USE_PAN_SAFE_START_POINT else EARTH_VIEWPORT_CENTER_Y
                    
                    pyautogui.moveTo(start_x, start_y, duration=0.05)
                    pyautogui.mouseDown(button="left")
                    time.sleep(MOUSE_HOLD_BEFORE_DRAG)
                    
                    # Reset accumulators when PAN starts
                    self.pan_accum_x = 0.0
                    self.pan_accum_y = 0.0

                    # Directional initial kick helps Google Earth recognize dragging immediately.
                    # We kick in the direction of the actual movement.
                    kick_x = 0
                    if move_x != 0:
                        kick_x = (1 if move_x >= 0 else -1) * PAN_INITIAL_DRAG_FORCE
                    
                    kick_y = 0
                    if move_y != 0:
                        kick_y = (1 if move_y >= 0 else -1) * PAN_INITIAL_DRAG_FORCE
                        
                    pyautogui.moveRel(kick_x, kick_y, duration=PAN_INITIAL_DRAG_DURATION)
                    self.is_dragging = True
                except Exception as e:
                    print(f"PyAutoGUI error during mouseDown: {e}")
                    return

            if self.is_dragging:
                if PAN_ACCUMULATE_MOVEMENT:
                    # Apply damping and add to accumulators
                    self.pan_accum_x += move_x * PAN_DAMPING_FACTOR
                    self.pan_accum_y += move_y * PAN_DAMPING_FACTOR
                    
                    # Execute moveRel only if threshold is met
                    if abs(self.pan_accum_x) >= PAN_ACCUMULATOR_THRESHOLD_PIXELS or \
                       abs(self.pan_accum_y) >= PAN_ACCUMULATOR_THRESHOLD_PIXELS:
                        
                        exec_x = int(self.pan_accum_x)
                        exec_y = int(self.pan_accum_y)
                        
                        # Clamp large jumps to keep movement predictable
                        exec_x = max(-PAN_MAX_MOVE_PIXELS, min(PAN_MAX_MOVE_PIXELS, exec_x))
                        exec_y = max(-PAN_MAX_MOVE_PIXELS, min(PAN_MAX_MOVE_PIXELS, exec_y))
                        
                        try:
                            pyautogui.moveRel(exec_x, exec_y, duration=PAN_MOVE_DURATION)
                            # Subtract executed portion, keeping remainder for sub-pixel precision
                            self.pan_accum_x -= exec_x
                            self.pan_accum_y -= exec_y
                        except Exception as e:
                            print(f"PyAutoGUI error during moveRel: {e}")
                else:
                    # Jitter clamping fallback: filter out tiny tremors on each axis individually
                    if abs(move_x) < PAN_MIN_MOVE_PIXELS: move_x = 0
                    if abs(move_y) < PAN_MIN_MOVE_PIXELS: move_y = 0
                    
                    # Clamp large jumps to keep movement predictable
                    move_x = max(-PAN_MAX_MOVE_PIXELS, min(PAN_MAX_MOVE_PIXELS, move_x))
                    move_y = max(-PAN_MAX_MOVE_PIXELS, min(PAN_MAX_MOVE_PIXELS, move_y))
                    
                    # Use strict relative movement during active drag. No moveTo here.
                    if move_x != 0 or move_y != 0:
                        try:
                            pyautogui.moveRel(move_x, move_y, duration=PAN_MOVE_DURATION)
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
                self.pan_accum_x = 0.0
                self.pan_accum_y = 0.0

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
            self.pan_accum_x = 0.0
            self.pan_accum_y = 0.0

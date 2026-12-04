import cv2
import time
import pyautogui

from pathlib import Path

from modules.hand_detector import HandDetector
from modules.cursor_controller import CursorController
from modules.gesture_recognizer import GestureRecognizer
from modules.gesture_stabilizer import GestureStabilizer
from modules.keyboard_controller import KeyboardController
from modules.session_controller import SessionController
from modules.performance_monitor import PerformanceMonitor
from modules.utils import resource_path

class VisionEngine:

    KEYBOARD_MODES = (
        "COPY",
        "PASTE",
        "UNDO",
        "SWITCH_WINDOW"
    )

    COLORS = {
        "MOVE": (255, 0, 0),
        "CLICK_DRAG": (0, 255, 0),
        "SCROLL": (0, 255, 255),
        "COPY": (255, 255, 0),
        "PASTE": (255, 0, 255),
        "UNDO": (0, 165, 255),
        "SWITCH_WINDOW": (255, 255, 255),
        "IDLE": (150, 150, 150)
    }

    def __init__(self):

        # Application state
        self.running = False
        self.shortcuts_enabled = True

        # Camera and detector
        self.cap = None
        self.detector = None

        # Performance monitoring
        self.previous_time = None
        self.previous_mode = "IDLE"
        self.fps = 0.0

        # Last keyboard command
        self.last_command = "None"

        # Model location
        self.model_path = resource_path(
            "hand_landmarker.task"
        )

        # PyAutoGUI configuration
        pyautogui.PAUSE = 0.01
        pyautogui.FAILSAFE = True

        # Initialize controllers
        self.cursor = CursorController(
            smoothing=0.25,
            frame_margin=100
        )

        self.gesture = GestureRecognizer(
            pinch_threshold=0.35,
            release_threshold=0.50
        )

        self.stabilizer = GestureStabilizer(
            required_frames=3
        )

        self.keyboard = KeyboardController(
            cooldown=1.0,
            hold_time=0.7
        )

        self.session = SessionController(
            hold_time=1.0
        )

        self.performance = PerformanceMonitor()

    # ==================================================
    # START CAMERA AND DETECTOR
    # ==================================================

    def start(self):

        if self.running:
            return

        try:

            self.cap = cv2.VideoCapture(0)

            if not self.cap.isOpened():
                raise RuntimeError("Could not open webcam")

            self.cap.set(
                cv2.CAP_PROP_FRAME_WIDTH, 640
            )

            self.cap.set(
                cv2.CAP_PROP_FRAME_HEIGHT, 480
            )

            self.detector = HandDetector(
                max_hands=1,
                model_path=str(self.model_path)
            )

            self.reset_states()

            # Start in monitoring-only mode for safety
            self.session.enabled = False

            self.previous_time = None
            self.fps = 0.0
            self.last_command = "None"

            self.running = True

            print("Vision engine started.")

        except Exception:

            self.stop()
            raise

    # ==================================================
    # RESET APPLICATION STATES
    # ==================================================

    def reset_states(self):

        self.cursor.release_mouse()
        self.cursor.reset_scroll()

        self.gesture.is_pinching = False

        self.stabilizer.reset()
        self.keyboard.reset()
        self.session.reset()

        self.previous_mode = "IDLE"

    # ==================================================
    # PAUSE / RESUME
    # ==================================================

    def toggle_pause(self):

        if not self.running:
            return

        self.reset_states()

        self.session.enabled = not self.session.enabled

    # ==================================================
    # UPDATE USER SETTINGS
    # ==================================================

    def set_scroll_speed(self, value):

        self.cursor.scroll_amount = max(
            1, int(value)
        )

    def set_smoothing(self, value):

        self.cursor.min_smoothing = float(value)

    def set_shortcuts(self, enabled):

        self.shortcuts_enabled = bool(enabled)

        self.keyboard.reset()

    # ==================================================
    # PROCESS ONE CAMERA FRAME
    # ==================================================

    def process_frame(self):

        if not self.running:
            return None, {}

        frame_start = time.perf_counter()

        # Measure camera capture
        capture_start = time.perf_counter()

        success, img = self.cap.read()

        capture_ms = (
            time.perf_counter() - capture_start
        ) * 1000

        if not success:
            raise RuntimeError("Camera frame unavailable")

        img = cv2.flip(img, 1)

        height, width, _ = img.shape

        # Detect hands
        detection_start = time.perf_counter()

        img, hands = self.detector.find_hands(img)

        detection_ms = (
            time.perf_counter() - detection_start
        ) * 1000

        margin = self.cursor.frame_margin

        if width <= 2 * margin or height <= 2 * margin:
            raise ValueError("Invalid camera control area")

        # Draw active control area
        cv2.rectangle(
            img,
            (margin, margin),
            (width - margin, height - margin),
            (255, 0, 255),
            2
        )

        # Default frame state
        raw_mode = "IDLE"
        mode = "IDLE"

        pinch_ratio = 0.0
        recognition_ms = 0.0
        fingers = []

        # ==================================================
        # HAND PROCESSING
        # ==================================================

        if hands:

            hand = hands[0]

            x, y = hand[8][1:]
            middle_x, middle_y = hand[12][1:]
            thumb_x, thumb_y = hand[4][1:]

            # Recognize gesture
            recognition_start = time.perf_counter()

            raw_mode, pinch_ratio, fingers = (
                self.gesture.detect_gesture(hand)
            )

            mode  =self.stabilizer.update(raw_mode)

            recognition_ms = (
                time.perf_counter() - recognition_start
            ) * 1000

            # Stabilize gesture
            mode = self.stabilizer.update(raw_mode)

            # Release mouse immediately when pinch ends
            if (
                raw_mode != "CLICK_DRAG"
                and mode == "CLICK_DRAG"
            ):

                self.cursor.release_mouse()

                self.stabilizer.reset()

                mode = "IDLE"

            # ==============================================
            # SESSION MANAGEMENT
            # ==============================================

            toggle_mode = (
                "TOGGLE"
                if raw_mode == "TOGGLE"
                and mode == "TOGGLE"
                else "IDLE"
            )

            control_enabled = self.session.update(
                toggle_mode
            )

            # Disable actions while paused
            if (
                not control_enabled
                or raw_mode == "TOGGLE"
            ):

                self.cursor.release_mouse()
                self.cursor.reset_scroll()
                self.keyboard.reset()

                mode = "IDLE"

            # ==============================================
            # STATE TRANSITIONS
            # ==============================================

            if mode != self.previous_mode:

                self.cursor.reset_scroll()

                if mode != "CLICK_DRAG":

                    self.cursor.release_mouse()

                if mode in ("MOVE", "CLICK_DRAG"):

                    self.cursor.reset_position()

            # ==============================================
            # CURSOR MOVEMENT
            # ==============================================

            if mode == "MOVE":

                if raw_mode == "MOVE":

                    self.cursor.move_cursor(
                        x, y, width, height
                    )

                cv2.circle(
                    img,
                    (x, y),
                    10,
                    self.COLORS["MOVE"],
                    cv2.FILLED
                )

            # ==============================================
            # CLICK AND DRAG
            # ==============================================

            elif mode == "CLICK_DRAG":

                if raw_mode == "CLICK_DRAG":

                    self.cursor.update_click(True)

                    self.cursor.move_cursor(
                        x, y, width, height
                    )

                cv2.line(
                    img,
                    (thumb_x, thumb_y),
                    (x, y),
                    self.COLORS["CLICK_DRAG"],
                    3
                )

            # ==============================================
            # SCROLLING
            # ==============================================

            elif mode == "SCROLL":

                center_x = (x + middle_x) // 2
                center_y = (y + middle_y) // 2

                if raw_mode == "SCROLL":

                    self.cursor.scroll(center_y)

                else:

                    self.cursor.reset_scroll()

                cv2.circle(
                    img,
                    (center_x, center_y),
                    10,
                    self.COLORS["SCROLL"],
                    cv2.FILLED
                )

                cv2.line(
                    img,
                    (x, y),
                    (middle_x, middle_y),
                    self.COLORS["SCROLL"],
                    2
                )

            # ==============================================
            # KEYBOARD SHORTCUTS
            # ==============================================

            elif mode in self.KEYBOARD_MODES:

                self.cursor.release_mouse()

                if (
                    self.shortcuts_enabled
                    and raw_mode == mode
                ):

                    executed = self.keyboard.execute(mode)

                    if executed:

                        self.last_command = mode

            # ==============================================
            # IDLE MODE
            # ==============================================

            else:

                self.cursor.release_mouse()
                self.cursor.reset_scroll()

            # Reset keyboard confirmation when necessary
            if (
                mode not in self.KEYBOARD_MODES
                or raw_mode != mode
                or not self.shortcuts_enabled
            ):

                self.keyboard.reset()

        # ==================================================
        # NO HAND DETECTED
        # ==================================================

        else:

            self.reset_states()

        # ==================================================
        # PERFORMANCE MONITORING
        # ==================================================

        current_time = time.monotonic()

        if self.previous_time is not None:

            elapsed = current_time - self.previous_time

            if elapsed > 0:

                current_fps = 1 / elapsed

                # Smooth the displayed FPS
                self.fps = (
                    0.8 * self.fps
                    + 0.2 * current_fps
                )

        self.previous_time = current_time
        self.previous_mode = mode

        # ==================================================
        # RETURN FRAME AND APPLICATION DATA
        # ==================================================

        stats = {
            "fps": self.fps,
            "mode": mode,
            "raw_mode": raw_mode,
            "hand_detected": bool(hands),
            "pinch_ratio": pinch_ratio,
            "fingers": fingers,
            "enabled": self.session.enabled,
            "last_command": self.last_command
        }

        # Total vision-engine processing time
        processing_ms = (
            time.perf_counter() - frame_start
        ) * 1000

        # Record benchmark measurements
        self.performance.record_frame(
            capture_ms=capture_ms,
            detection_ms=detection_ms,
            recognition_ms=recognition_ms,
            processing_ms=processing_ms,
            raw_mode=raw_mode,
            stable_mode=mode,
            hand_detected=bool(hands),
            enabled=self.session.enabled
        )

        # Add latency to GUI statistics
        stats["processing_ms"] = processing_ms
        stats["detection_ms"] = detection_ms

        return img, stats

    # ==================================================
    # STOP APPLICATION SAFELY
    # ==================================================

    def stop(self):

        self.running = False
        self.session.enabled = False

        if self.performance.recording:
            self.performance.stop()

        try:

            try:

                self.cursor.release_mouse()

            except pyautogui.FailSafeException:

                # Allow emergency mouse-button release only
                pyautogui.FAILSAFE = False

                try:

                    self.cursor.release_mouse()

                finally:

                    pyautogui.FAILSAFE = True

        finally:

            try:

                if self.cap is not None:

                    self.cap.release()
                    self.cap = None

            finally:

                if self.detector is not None:

                    self.detector.close()
                    self.detector = None

        self.reset_states()

        self.previous_time = None
        self.fps = 0.0

        print("Vision engine stopped.")
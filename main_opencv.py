# ==========================================================
# AI VIRTUAL MOUSE & GESTURE-CONTROLLED COMPUTER
# Real-Time Computer Vision Application
# ==========================================================

import cv2
import time
import pyautogui

# Import project modules
from modules.hand_detector import HandDetector
from modules.cursor_controller import CursorController
from modules.gesture_recognizer import GestureRecognizer
from modules.gesture_stabilizer import GestureStabilizer
from modules.keyboard_controller import KeyboardController
from modules.session_controller import SessionController

def main():

    # ======================================================
    # 1. APPLICATION CONFIGURATION
    # ======================================================

    WINDOW_NAME = "AI Virtual Mouse"

    # Reduce PyAutoGUI's default delay
    pyautogui.PAUSE = 0.01

    # Keep emergency fail-safe enabled
    pyautogui.FAILSAFE = True

    # Available keyboard gesture modes
    keyboard_modes = (
        "COPY",
        "PASTE",
        "UNDO",
        "SWITCH_WINDOW"
    )

    # Colors for each operating mode (BGR)
    colors = {
        "MOVE": (255, 0, 0),
        "CLICK_DRAG": (0, 255, 0),
        "SCROLL": (0, 255, 255),
        "COPY": (255, 255, 0),
        "PASTE": (255, 0, 255),
        "UNDO": (0, 165, 255),
        "SWITCH_WINDOW": (255, 255, 255),
        "IDLE": (150, 150, 150)
    }

    # ======================================================
    # 2. INITIALIZE WEBCAM
    # ======================================================

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():

        cap.release()

        raise RuntimeError("Could not open webcam")

    # Request webcam resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    detector = None
    cursor = None

    try:

        # ==================================================
        # 3. INITIALIZE PROJECT MODULES
        # ==================================================

        detector = HandDetector(
            max_hands=1
        )

        cursor = CursorController(
            smoothing=0.25,
            frame_margin=100
        )

        gesture = GestureRecognizer(
            pinch_threshold=0.35,
            release_threshold=0.50
        )

        stabilizer = GestureStabilizer(
            required_frames=3
        )

        keyboard = KeyboardController(
            cooldown=1.0,
            hold_time=0.7
        )

        session = SessionController(
            hold_time=1.0
        )

        # ==================================================
        # 4. INITIALIZE APPLICATION STATE
        # ==================================================

        previous_time = 0
        previous_mode = "IDLE"

        last_command = ""
        last_command_time = 0

        print("AI Virtual Mouse started successfully.")
        print("Press Q or ESC in the webcam window to exit.")
        print("Move the physical mouse to a screen corner")
        print("to activate the emergency fail-safe.")

        # ==================================================
        # 5. MAIN REAL-TIME PROCESSING LOOP
        # ==================================================

        while True:

            # ----------------------------------------------
            # 5.1 Capture webcam frame
            # ----------------------------------------------

            success, img = cap.read()

            if not success:

                print("Failed to capture webcam frame.")

                break

            # Mirror the webcam image
            img = cv2.flip(img, 1)

            # Get actual frame dimensions
            height, width, _ = img.shape

            # ----------------------------------------------
            # 5.2 Hand detection
            # ----------------------------------------------

            img, hands = detector.find_hands(img)

            # ----------------------------------------------
            # 5.3 Draw active control area
            # ----------------------------------------------

            margin = cursor.frame_margin

            if width <= 2 * margin or height <= 2 * margin:

                raise ValueError(
                    "Frame margin is too large for webcam resolution."
                )

            cv2.rectangle(
                img,
                (margin, margin),
                (width - margin, height - margin),
                (255, 0, 255),
                2
            )

            # ----------------------------------------------
            # 5.4 Default frame state
            # ----------------------------------------------

            raw_mode = "IDLE"
            mode = "IDLE"

            pinch_ratio = 0.0
            fingers = []

            # ----------------------------------------------
            # 5.5 Process detected hand
            # ----------------------------------------------

            if hands:

                # Get the first detected hand
                hand = hands[0]

                # Index fingertip: landmark 8
                x, y = hand[8][1:]

                # Middle fingertip: landmark 12
                middle_x, middle_y = hand[12][1:]

                # Thumb fingertip: landmark 4
                thumb_x, thumb_y = hand[4][1:]

                # ------------------------------------------
                # 5.6 Raw gesture recognition
                # ------------------------------------------

                raw_mode, pinch_ratio, fingers = (
                    gesture.detect_gesture(hand)
                )

                # ------------------------------------------
                # 5.7 Temporal gesture stabilization
                # ------------------------------------------

                mode = stabilizer.update(raw_mode)

                # Immediately release the mouse button
                # when the pinch gesture ends.
                # Do not wait for stabilization.

                if (
                    raw_mode != "CLICK_DRAG"
                    and mode == "CLICK_DRAG"
                ):

                    cursor.release_mouse()

                    stabilizer.reset()

                    mode = "IDLE"

                # Confirm the toggle using both raw and stable modes
                toggle_mode = (
                    "TOGGLE"
                    if raw_mode == "TOGGLE" and mode == "TOGGLE"
                    else "IDLE"
                )

                control_enabled = session.update(toggle_mode)

                # Prevent computer actions while paused
                # or while performing the toggle gesture
                if not control_enabled or raw_mode == "TOGGLE":
                    cursor.release_mouse()
                    cursor.reset_scroll()
                    keyboard.reset()

                    mode = "IDLE"

                # ------------------------------------------
                # 5.8 Handle state transitions
                # ------------------------------------------

                if mode != previous_mode:

                    # Reset scrolling when changing modes
                    cursor.reset_scroll()

                    # Release mouse when leaving drag mode
                    if mode != "CLICK_DRAG":

                        cursor.release_mouse()

                    # Synchronize cursor smoothing
                    # with the real mouse position
                    if mode in ("MOVE", "CLICK_DRAG"):

                        cursor.reset_position()

                # ------------------------------------------
                # 5.9 MODE: Cursor movement
                # ------------------------------------------

                if mode == "MOVE":

                    # Only move if raw and stable modes agree
                    if raw_mode == "MOVE":

                        cursor.move_cursor(
                            x,
                            y,
                            width,
                            height
                        )

                    # Highlight index fingertip
                    cv2.circle(
                        img,
                        (x, y),
                        10,
                        colors["MOVE"],
                        cv2.FILLED
                    )

                # ------------------------------------------
                # 5.10 MODE: Click and drag
                # ------------------------------------------

                elif mode == "CLICK_DRAG":

                    if raw_mode == "CLICK_DRAG":

                        # Press mouse button only once
                        cursor.update_click(True)

                        # Move while holding the button
                        cursor.move_cursor(
                            x,
                            y,
                            width,
                            height
                        )

                    # Draw pinch connection
                    cv2.line(
                        img,
                        (thumb_x, thumb_y),
                        (x, y),
                        colors["CLICK_DRAG"],
                        3
                    )

                    # Highlight pinch fingertips
                    cv2.circle(
                        img,
                        (thumb_x, thumb_y),
                        8,
                        colors["CLICK_DRAG"],
                        cv2.FILLED
                    )

                    cv2.circle(
                        img,
                        (x, y),
                        8,
                        colors["CLICK_DRAG"],
                        cv2.FILLED
                    )

                # ------------------------------------------
                # 5.11 MODE: Two-finger scrolling
                # ------------------------------------------

                elif mode == "SCROLL":

                    # Calculate midpoint between fingertips
                    center_x = (x + middle_x) // 2
                    center_y = (y + middle_y) // 2

                    # Scroll only when the current raw
                    # gesture also indicates scrolling.
                    if raw_mode == "SCROLL":

                        cursor.scroll(center_y)

                    else:

                        # Prevent jumps after a brief
                        # interruption in finger detection.
                        cursor.reset_scroll()

                    # Highlight scrolling midpoint
                    cv2.circle(
                        img,
                        (center_x, center_y),
                        10,
                        colors["SCROLL"],
                        cv2.FILLED
                    )

                    # Draw connection between fingers
                    cv2.line(
                        img,
                        (x, y),
                        (middle_x, middle_y),
                        colors["SCROLL"],
                        2
                    )

                # ------------------------------------------
                # 5.12 MODE: Keyboard shortcuts
                # ------------------------------------------

                elif mode in keyboard_modes:

                    # Ensure the mouse button is released
                    cursor.release_mouse()

                    # Require raw and stable gestures
                    # to agree before executing commands.
                    if raw_mode == mode:

                        executed = keyboard.execute(mode)

                        if executed:

                            last_command = mode

                            last_command_time = (
                                time.monotonic()
                            )

                    # Highlight the current keyboard gesture
                    cv2.putText(
                        img,
                        mode,
                        (margin, height - 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        colors.get(
                            mode,
                            (255, 255, 255)
                        ),
                        2
                    )

                # ------------------------------------------
                # 5.13 MODE: Idle
                # ------------------------------------------

                else:

                    cursor.release_mouse()

                    cursor.reset_scroll()

                # Reset keyboard gesture confirmation
                # when the recognized gesture changes.

                if (
                    mode not in keyboard_modes
                    or raw_mode != mode
                ):

                    keyboard.reset()

            # ----------------------------------------------
            # 5.14 No hand detected
            # ----------------------------------------------

            else:

                # Release mouse immediately
                cursor.release_mouse()

                # Reset scrolling state
                cursor.reset_scroll()

                # Reset gesture stabilization
                stabilizer.reset()

                # Reset keyboard gesture state
                keyboard.reset()

                session.reset()

                # Reset pinch recognition
                gesture.is_pinching = False

            # ==================================================
            # 6. PERFORMANCE MONITORING
            # ==================================================

            current_time = time.monotonic()

            fps = (
                1 / (current_time - previous_time)
                if previous_time else 0
            )

            previous_time = current_time

            # ==================================================
            # 7. VISUAL USER INTERFACE
            # ==================================================

            color = colors.get(
                mode,
                (255, 255, 255)
            )

            # ----------------------------------------------
            # 7.1 Information panel
            # ----------------------------------------------

            overlay = img.copy()

            cv2.rectangle(
                overlay,
                (0, 0),
                (min(320, width - 1), 180),
                (0, 0, 0),
                cv2.FILLED
            )

            # Semi-transparent information panel
            img = cv2.addWeighted(
                overlay,
                0.55,
                img,
                0.45,
                0
            )

            # ----------------------------------------------
            # 7.2 Display FPS
            # ----------------------------------------------

            cv2.putText(
                img,
                f"FPS: {fps:.1f}",
                (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

            # ----------------------------------------------
            # 7.3 Display raw gesture
            # ----------------------------------------------

            cv2.putText(
                img,
                f"Raw: {raw_mode}",
                (10, 55),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (200, 200, 200),
                1
            )

            # ----------------------------------------------
            # 7.4 Display stabilized gesture
            # ----------------------------------------------

            cv2.putText(
                img,
                f"Mode: {mode}",
                (10, 85),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

            # ----------------------------------------------
            # 7.5 Display finger states
            # ----------------------------------------------

            cv2.putText(
                img,
                f"Fingers: {fingers}",
                (10, 115),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                1
            )

            # ----------------------------------------------
            # 7.6 Display pinch ratio
            # ----------------------------------------------

            cv2.putText(
                img,
                f"Pinch: {pinch_ratio:.2f}",
                (10, 145),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                1
            )

            # ----------------------------------------------
            # 7.7 Display hand detection status
            # ----------------------------------------------

            hand_status = (
                "Hand: Detected"
                if hands
                else "Hand: Not detected"
            )

            hand_color = (
                (0, 255, 0)
                if hands
                else (0, 0, 255)
            )

            cv2.putText(
                img,
                hand_status,
                (10, 170),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                hand_color,
                1
            )

            # ----------------------------------------------
            # 7.8 Display last executed keyboard command
            # ----------------------------------------------

            if (
                last_command
                and current_time - last_command_time < 2.0
            ):

                cv2.putText(
                    img,
                    f"Executed: {last_command}",
                    (10, height - 55),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

            # ----------------------------------------------
            # 7.9 Display exit instructions
            # ----------------------------------------------

            cv2.putText(
                img,
                "Q / ESC: Exit",
                (10, height - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

            # Save current mode for the next frame
            previous_mode = mode

            # ==================================================
            # 8. DISPLAY APPLICATION WINDOW
            # ==================================================

            session_status = (
                "CONTROL ACTIVE"
                if session.enabled
                else "CONTROL PAUSED"
            )

            session_color = (
                (0, 255, 0)
                if session.enabled
                else (0, 0, 255)
            )

            cv2.putText(
                img,
                session_status,
                (10, height - 85),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                session_color,
                2
            )

            cv2.imshow(WINDOW_NAME, img)

            key = cv2.waitKey(1) & 0xFF

            # Exit using Q or ESC
            if key == ord("q") or key == 27:

                print("Application stopped by user.")

                break

            # Exit if the webcam window is closed
            if cv2.getWindowProperty(
                WINDOW_NAME,
                cv2.WND_PROP_VISIBLE
            ) < 1:

                break

    # ======================================================
    # 9. ERROR AND EMERGENCY MANAGEMENT
    # ======================================================

    except pyautogui.FailSafeException:

        print("Emergency stop activated.")

    except KeyboardInterrupt:

        print("Application interrupted by user.")

    # ======================================================
    # 10. RESOURCE CLEANUP
    # ======================================================

    finally:

        try:

            if cursor is not None:

                cursor.release_mouse()

        except pyautogui.FailSafeException:

            # Temporarily disable the fail-safe only
            # to release a potentially held mouse button.

            pyautogui.FAILSAFE = False

            try:

                cursor.release_mouse()

            finally:

                pyautogui.FAILSAFE = True

        finally:

            cap.release()

            try:

                if detector is not None:

                    detector.close()

            finally:

                cv2.destroyAllWindows()

            print("Resources released successfully.")
            print("AI Virtual Mouse closed.")


# ==========================================================
# APPLICATION ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    main()
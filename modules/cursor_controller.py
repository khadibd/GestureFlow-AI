import math
import pyautogui


class CursorController:

    def __init__(self, smoothing=0.25, frame_margin=100):

        # Get the computer screen dimensions
        self.screen_width, self.screen_height = pyautogui.size()

        # Smoothing configuration
        self.smoothing = smoothing

        # Margin of the webcam control area
        self.frame_margin = frame_margin

        # Previous cursor position
        self.previous_x,  self.previous_y = pyautogui.position()

        # Track mouse button state
        self.mouse_is_down = False

        # Scrolling configuration
        self.previous_scroll_y = None
        self.smoothed_scroll_y = None

        self.scroll_threshold = 5
        self.scroll_amount = 6
        self.scroll_smoothing = 0.50

        self.scroll_accumulator = 0

        # Adaptive smoothing configuration
        self.min_smoothing=0.12
        self.max_smoothing=0.75
        self.speed_reference = 300


    def calculate_adaptive_smoothing(
        self,
        target_x,
        target_y
    ):

        # Distance between previous position
        # and the new target position
        distance = math.hypot(
            target_x - self.previous_x,
            target_y - self.previous_y
        )

        # Normalize distance between 0 and 1
        normalized_distance = min(
            distance / self.speed_reference,
            1.0
        )

        # Calculate dynamic smoothing factor
        alpha = (
            self.min_smoothing +
            normalized_distance *
            (
                self.max_smoothing -
                self.min_smoothing
            )
        )

        return alpha


    def move_cursor(
        self, x, y, frame_width, frame_height
    ):

        # Define the control area
        x_min = self.frame_margin
        x_max = frame_width - self.frame_margin

        y_min = self.frame_margin
        y_max = frame_height - self.frame_margin

        # Validate control area
        if x_max <= x_min or y_max <= y_min:

            raise ValueError("Invalid control area")

        # Clamp webcam coordinates
        x = max(x_min, min(x, x_max))
        y = max(y_min, min(y, y_max))

        # Map webcam coordinates to screen coordinates
        # Keep a small margin to avoid triggering
        # the emergency fail-safe accidentally.
        target_x = 2 + (
            (x - x_min) / (x_max - x_min)
        ) * (self.screen_width - 5)

        target_y = 2 + (
            (y - y_min) / (y_max - y_min)
        ) * (self.screen_height - 5)

        # Calculate adaptive smoothing
        alpha = self.calculate_adaptive_smoothing(
            target_x,
            target_y
        )

        # Smooth horizontal movement
        smooth_x = (
            self.previous_x +
            alpha * (target_x - self.previous_x)
        )

        # Smooth vertical movement
        smooth_y = (
            self.previous_y +
            alpha * (target_y - self.previous_y)
        )

        # Save the current position
        self.previous_x = smooth_x
        self.previous_y = smooth_y

        # Keep generated cursor positions away
        # from the emergency fail-safe corners.
        final_x = max(
            2,
            min(round(smooth_x), self.screen_width - 3)
        )

        final_y = max(
            2,
            min(round(smooth_y), self.screen_height - 3)
        )

        # Move the computer cursor
        pyautogui.moveTo(final_x, final_y)

        return final_x, final_y

    def update_click(self, is_pinching):

        # Start pressing the left mouse button
        if is_pinching and not self.mouse_is_down:

            pyautogui.mouseDown(button="left")
            self.mouse_is_down = True

        # Release the left mouse button
        elif not is_pinching and self.mouse_is_down:

            pyautogui.mouseUp(button="left")
            self.mouse_is_down = False

    def release_mouse(self):

        # Safety: release the mouse button if still pressed
        if self.mouse_is_down:

            pyautogui.mouseUp(button="left")
            self.mouse_is_down = False


    def scroll(self, current_y):

        # Initialize scrolling
        if self.smoothed_scroll_y is None:

            self.smoothed_scroll_y = current_y
            self.previous_scroll_y = current_y

            return

        # Smooth the detected position
        self.smoothed_scroll_y += (
            self.scroll_smoothing *
            (current_y - self.smoothed_scroll_y)
        )

        # Calculate vertical movement
        delta_y = (
            self.smoothed_scroll_y -
            self.previous_scroll_y
        )

        # Save the current position
        self.previous_scroll_y = self.smoothed_scroll_y

        # Accumulate movement
        self.scroll_accumulator += delta_y

        # Convert movement into scroll steps
        steps = int(
            self.scroll_accumulator /
            self.scroll_threshold
        )

        if steps != 0:

            # Limit sudden large scrolling movements
            steps=max(-3, min(3, steps))

            # Negative steps = upward hand movement
            pyautogui.scroll(
                -steps * self.scroll_amount
            )

            # Preserve remaining movement
            self.scroll_accumulator -= (
                steps * self.scroll_threshold
            )

    def reset_scroll(self):

        self.previous_scroll_y = None
        self.smoothed_scroll_y = None
        self.scroll_accumulator = 0

    def reset_position(self):

        # Synchronize smoothing with actual mouse position
        self.previous_x, self.previous_y = pyautogui.position()
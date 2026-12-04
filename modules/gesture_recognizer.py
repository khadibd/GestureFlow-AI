import math
import numpy as np

class GestureRecognizer:

    def __init__(
        self,
        pinch_threshold=0.35,
        release_threshold=0.50
    ):

        # Thresholds for pinch detection
        self.pinch_threshold = pinch_threshold
        self.release_threshold = release_threshold

        # Current gesture state
        self.is_pinching = False

    def calculate_distance(self, point1, point2):

        x1, y1 = point1
        x2, y2 = point2

        distance = math.hypot(x2 - x1, y2 - y1)

        return distance

    def detect_pinch(self, hand):

        # Get thumb tip (landmark 4)
        thumb_tip = hand[4][1:]

        # Get index fingertip (landmark 8)
        index_tip = hand[8][1:]

        # Get palm reference points
        index_base = hand[5][1:]
        pinky_base = hand[17][1:]

        # Calculate distances
        pinch_distance = self.calculate_distance(
            thumb_tip,
            index_tip
        )

        palm_distance = self.calculate_distance(
            index_base,
            pinky_base
        )

        # Avoid division by zero
        if palm_distance == 0:
            return self.is_pinching, 0

        # Normalize pinch distance
        pinch_ratio = pinch_distance / palm_distance

        # Detect pinch with hysteresis
        if not self.is_pinching:

            if pinch_ratio < self.pinch_threshold:
                self.is_pinching = True

        else:

            if pinch_ratio > self.release_threshold:
                self.is_pinching = False

        return self.is_pinching, pinch_ratio



    def fingers_up(self, hand):

        finger_joints = [
            (5, 6, 7, 8),
            (9, 10, 11, 12),
            (13, 14, 15, 16),
            (17, 18, 19, 20)
        ]

        fingers = []

        for mcp, pip, dip, tip in finger_joints:

            # Extract landmark coordinates
            point_mcp = hand[mcp][1:]
            point_pip = hand[pip][1:]
            point_dip = hand[dip][1:]
            point_tip = hand[tip][1:]

            # Calculate PIP joint angle
            pip_angle = self.calculate_angle(
                point_mcp,
                point_pip,
                point_dip
            )

            # Calculate DIP joint angle
            dip_angle = self.calculate_angle(
                point_pip,
                point_dip,
                point_tip
            )

            # Check whether the finger is extended
            if pip_angle >= 155 and dip_angle >= 150:

                fingers.append(1)

            else:

                fingers.append(0)

        return fingers


    def detect_gesture(self, hand):

        fingers = self.fingers_up(hand)

        is_pinching, pinch_ratio = (
            self.detect_pinch(hand)
        )

        gesture_map = {
            (1, 1, 0, 0): "SCROLL",
            (1, 1, 1, 0): "COPY",
            (1, 1, 1, 1): "PASTE",
            (1, 0, 0, 1): "UNDO",
            (0, 1, 1, 0): "SWITCH_WINDOW"
        }

        finger_state = tuple(fingers)

        # Continue an existing valid pinch
        if is_pinching and finger_state not in gesture_map:

            mode = "CLICK_DRAG"

        # Closed fist without a pinch
        elif finger_state == (0, 0, 0, 0):

            mode = "TOGGLE"

        # Scroll and keyboard gestures
        elif finger_state in gesture_map:

            self.is_pinching = False

            mode = gesture_map[finger_state]

        # Cursor movement
        elif finger_state == (1, 0, 0, 0):

            mode = "MOVE"

        else:

            mode = "IDLE"

        return mode, pinch_ratio, fingers

    def calculate_angle(self, point_a, point_b, point_c):

        # Convert coordinates into NumPy arrays
        a = np.array(point_a, dtype=float)
        b = np.array(point_b, dtype=float)
        c = np.array(point_c, dtype=float)

        # Create two vectors
        vector1 = a - b
        vector2 = c - b

        # Calculate vector magnitudes
        norm1 = np.linalg.norm(vector1)
        norm2 = np.linalg.norm(vector2)

        # Prevent division by zero
        if norm1 < 1e-6 or norm2 < 1e-6:
            return 0.0

        # Calculate cosine of the angle
        cosine_angle = (
            np.dot(vector1, vector2) /
            (norm1 * norm2)
        )

        # Prevent floating-point errors
        cosine_angle = np.clip(
            cosine_angle, -1.0, 1.0
        )

        # Convert radians into degrees
        angle = np.degrees(
            np.arccos(cosine_angle)
        )

        return float(angle)

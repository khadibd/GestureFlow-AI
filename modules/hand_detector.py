import cv2
import mediapipe as mp
import time


class HandDetector:

    def __init__(
        self,
        max_hands=1,
        detection_confidence=0.5,
        tracking_confidence=0.5,
        model_path="hand_landmarker.task"
    ):

        # Configure MediaPipe Tasks API
        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=model_path
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_confidence,
            min_hand_presence_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )

        # Create the hand detector
        self.landmarker = (
            mp.tasks.vision.HandLandmarker.create_from_options(options)
        )

        self.last_timestamp = -1

        # Connections between the 21 hand landmarks
        self.connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (5, 9), (9, 10), (10, 11), (11, 12),
            (9, 13), (13, 14), (14, 15), (15, 16),
            (13, 17), (17, 18), (18, 19), (19, 20),
            (0, 17)
        ]

    def find_hands(self, img, draw=True):

        # Get image dimensions
        height, width, _ = img.shape

        # Convert BGR image to RGB
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # Convert to MediaPipe image
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=img_rgb
        )

        # Generate an increasing timestamp for VIDEO mode
        timestamp = time.monotonic_ns() // 1_000_000
        timestamp = max(timestamp, self.last_timestamp + 1)
        self.last_timestamp = timestamp

        # Detect hands
        results = self.landmarker.detect_for_video(
            mp_image,
            timestamp
        )

        # Store coordinates for each detected hand
        all_hands = []

        if results.hand_landmarks:

            for hand_landmarks in results.hand_landmarks:

                hand_points = []

                for landmark_id, landmark in enumerate(hand_landmarks):

                    x = int(landmark.x * width)
                    y = int(landmark.y * height)

                    hand_points.append([landmark_id, x, y])

                all_hands.append(hand_points)

                # Draw the hand skeleton
                if draw:

                    for start, end in self.connections:
                        point1 = hand_points[start][1:]
                        point2 = hand_points[end][1:]

                        cv2.line(
                            img,
                            tuple(point1),
                            tuple(point2),
                            (255, 0, 255),
                            1
                        )

                    # Draw landmarks
                    for point in hand_points:
                        cv2.circle(
                            img,
                            tuple(point[1:]),
                            5,
                            (0, 255, 0),
                            cv2.FILLED
                        )

        return img, all_hands

    def close(self):
        self.landmarker.close()

import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import math

class HandTracker:
    def __init__(self):
        model_path = "hand_landmarker.task"

        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1
        )

        self.detector = vision.HandLandmarker.create_from_options(options)

    def process(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = self.detector.detect(mp_image)
        return result

    def get_index_finger_tip(self, frame, result):
        if result.hand_landmarks:
            h, w, _ = frame.shape
            hand_landmarks = result.hand_landmarks[0]
            index_tip = hand_landmarks[8]  # landmark ke-8
            cx, cy = int(index_tip.x * w), int(index_tip.y * h)
            return cx, cy
        return None

    def draw_landmarks(self, frame, result):
        if result.hand_landmarks:
            for hand_landmarks in result.hand_landmarks:
                for lm in hand_landmarks:
                    h, w, _ = frame.shape
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    cv2.circle(frame, (cx, cy), 4, (0, 255, 0), -1)
        return frame
    
    def is_pinch(self, frame, result):
        if result.hand_landmarks:
            h, w, _ = frame.shape
            hand_landmarks = result.hand_landmarks[0]

            thumb_tip = hand_landmarks[4]
            index_tip = hand_landmarks[8]

            x1, y1 = int(thumb_tip.x * w), int(thumb_tip.y * h)
            x2, y2 = int(index_tip.x * w), int(index_tip.y * h)

            distance = math.hypot(x2 - x1, y2 - y1)
            return distance < 40
        return False
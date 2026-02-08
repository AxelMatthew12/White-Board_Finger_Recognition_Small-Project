import numpy as np
import cv2
from config import BRUSH_THICKNESS

class Canvas:
    def __init__(self, width, height):
        self.canvas = np.zeros((height, width, 3), dtype=np.uint8)
        self.prev_point = None

    def draw(self, point):
        if self.prev_point is None:
            self.prev_point = point
            return

        cv2.line(self.canvas, self.prev_point, point, (255, 0, 255), BRUSH_THICKNESS)
        self.prev_point = point

    def reset_prev(self):
        self.prev_point = None

    def overlay(self, frame):
        gray = cv2.cvtColor(self.canvas, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)
        mask_inv = cv2.bitwise_not(mask)

        frame_bg = cv2.bitwise_and(frame, frame, mask=mask_inv)
        canvas_fg = cv2.bitwise_and(self.canvas, self.canvas, mask=mask)

        return cv2.add(frame_bg, canvas_fg)
    
    def erase(self, point):
        cv2.circle(self.canvas, point, 30, (0, 0, 0), -1)


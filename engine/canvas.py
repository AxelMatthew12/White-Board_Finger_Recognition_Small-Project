import numpy as np
import cv2
from config import BRUSH_THICKNESS

class Canvas:

    def __init__(self, width, height):
        self.canvas = np.zeros((height, width, 3), dtype=np.uint8)
        self.prev_point = None

    # ================= DRAW =================
    def draw(self, point):
        if point is None:
            self.reset_prev()
            return

        if self.prev_point is None:
            self.prev_point = point
            return

        cv2.line(self.canvas, self.prev_point, point, (255, 0, 255), BRUSH_THICKNESS)
        self.prev_point = point

    # ================= RESET LINE CONNECTION =================
    def reset_prev(self):
        self.prev_point = None

    # ================= OVERLAY KE FRAME KAMERA =================
    def overlay(self, frame):
        gray = cv2.cvtColor(self.canvas, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)
        mask_inv = cv2.bitwise_not(mask)

        frame_bg = cv2.bitwise_and(frame, frame, mask=mask_inv)
        canvas_fg = cv2.bitwise_and(self.canvas, self.canvas, mask=mask)

        return cv2.add(frame_bg, canvas_fg)

    # ================= ERASER  =================
    def erase(self, point, radius=30):
        if point is None:
            return
        cv2.circle(self.canvas, point, radius, (0, 0, 0), -1)
        self.reset_prev() 

    # ================= ERASE ALL BUTTON =================
    def clear_all(self):
        self.canvas[:] = 0
        self.reset_prev()

    # ================= OPTIONAL: CEK ADA GAMBAR ATAU TIDAK =================
    def is_empty(self):
        return not np.any(self.canvas)

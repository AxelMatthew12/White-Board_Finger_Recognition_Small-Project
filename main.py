import tkinter as tk
import threading
import cv2
from tkinter import ttk
from input.camera import Camera
from tracking.hand_tracker import HandTracker
from engine.canvas import Canvas
from engine.stabilization import OneEuroFilter
from engine.gesture_logic import GestureController


class VirtualWhiteboardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Virtual Whiteboard Status")
        self.root.geometry("320x140")
        self.root.resizable(False, False)
        self.running = False
        self.status_hidden = False

        self.btn_x1 = self.btn_y1 = self.btn_x2 = self.btn_y2 = 0
 
        self.erase_x1 = self.erase_y1 = self.erase_x2 = self.erase_y2 = 0

        self.root.protocol("WM_DELETE_WINDOW", lambda: None)

        tk.Label(root, text="Starting Virtual Whiteboard...",
                 font=("Arial", 12)).pack(pady=10)

        self.progress = ttk.Progressbar(root, mode="indeterminate", length=250)
        self.progress.pack(pady=10)
        self.progress.start(10)

        self.status_label = tk.Label(root, text="Initializing camera...",
                                     font=("Arial", 10))
        self.status_label.pack()

    def hide_status_window(self):
        if not self.status_hidden:
            self.status_hidden = True
            self.root.withdraw()

    # ===== MOUSE CLICK =====
    def mouse_callback(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:

            # CLOSE APP
            if self.btn_x1 <= x <= self.btn_x2 and self.btn_y1 <= y <= self.btn_y2:
                self.running = False

            # ERASE ALL
            if self.erase_x1 <= x <= self.erase_x2 and self.erase_y1 <= y <= self.erase_y2:
                self.canvas_engine.clear_all()

    def start_cv(self):
        self.running = True

        self.update_status("Camera starting...")
        cam = Camera().start()

        self.update_status("Hand tracking loading...")
        tracker = HandTracker()

        frame = cam.read()
        if frame is None:
            return

        self.root.after(0, self.hide_status_window)

        h, w, _ = frame.shape
        self.canvas_engine = Canvas(w, h)

        filter_x = OneEuroFilter()
        filter_y = OneEuroFilter()
        gesture_ctrl = GestureController()

        cv2.namedWindow("Virtual Whiteboard")
        cv2.setMouseCallback("Virtual Whiteboard", self.mouse_callback)

        while self.running:
            frame = cam.read()
            if frame is None:
                continue

            frame = cv2.flip(frame, 1)
            result = tracker.process(frame)
            frame = tracker.draw_landmarks(frame, result)

            point = tracker.get_index_finger_tip(frame, result)
            pinch = tracker.is_pinch(frame, result)
            mode = gesture_ctrl.update(pinch)

            if point:
                smooth_x = int(filter_x.filter(point[0]))
                smooth_y = int(filter_y.filter(point[1]))
                point = (smooth_x, smooth_y)

                if mode == "erase":
                    self.canvas_engine.erase(point)
                    cv2.circle(frame, point, 15, (255, 255, 0), -1)
                else:
                    self.canvas_engine.draw(point)
                    cv2.circle(frame, point, 10, (0, 0, 255), -1)
            else:
                self.canvas_engine.reset_prev()

            frame = self.canvas_engine.overlay(frame)

            # ===== BUTTON POSITIONS =====
            h, w, _ = frame.shape

            # CLOSE BUTTON
            self.btn_x1, self.btn_y1 = w - 70, 10
            self.btn_x2, self.btn_y2 = w - 20, 60
            cv2.rectangle(frame, (self.btn_x1, self.btn_y1),
                          (self.btn_x2, self.btn_y2), (0, 0, 255), -1)
            cv2.putText(frame, "X", (self.btn_x1 + 15, self.btn_y1 + 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

            # ERASE ALL BUTTON
            self.erase_x1, self.erase_y1 = w - 150, 10
            self.erase_x2, self.erase_y2 = w - 80, 60
            cv2.rectangle(frame, (self.erase_x1, self.erase_y1),
                          (self.erase_x2, self.erase_y2), (255, 100, 0), -1)
            cv2.putText(frame, "CLR", (self.erase_x1 + 5, self.erase_y1 + 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

            cv2.imshow("Virtual Whiteboard", frame)

            if cv2.waitKey(1) & 0xFF == 27:
                self.running = False

        cam.stop()
        cv2.destroyAllWindows()
        self.root.quit()

    def update_status(self, text):
        self.status_label.config(text=text)
        self.root.update_idletasks()


def main():
    root = tk.Tk()
    app = VirtualWhiteboardApp(root)
    threading.Thread(target=app.start_cv, daemon=True).start()
    root.mainloop()


if __name__ == "__main__":
    main()

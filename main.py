import cv2
from input.camera import Camera
from tracking.hand_tracker import HandTracker
from engine.canvas import Canvas
from engine.stabilization import OneEuroFilter


def main():
    cam = Camera().start()
    tracker = HandTracker()

    frame = cam.read()
    h, w, _ = frame.shape
    canvas_engine = Canvas(w, h)

    filter_x = OneEuroFilter()
    filter_y = OneEuroFilter()

    while True:
        frame = cam.read()
        if frame is None:
            continue

        frame = cv2.flip(frame, 1)

        result = tracker.process(frame)
        frame = tracker.draw_landmarks(frame, result)

        point = tracker.get_index_finger_tip(frame, result)
        pinch = tracker.is_pinch(frame, result)

        if point:
            # Terapkan filter smoothing ke koordinat point
            smooth_x = int(filter_x.filter(point[0]))
            smooth_y = int(filter_y.filter(point[1]))
            point = (smooth_x, smooth_y)

            if pinch:
                canvas_engine.erase(point)
                cv2.circle(frame, point, 15, (255, 255, 0), -1)
            else:
                canvas_engine.draw(point)
                cv2.circle(frame, point, 10, (0, 0, 255), -1)
        else:
            canvas_engine.reset_prev()

        frame = canvas_engine.overlay(frame)

        cv2.imshow("Virtual Whiteboard", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cam.stop()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

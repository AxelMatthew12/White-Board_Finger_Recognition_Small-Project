class GestureController:
    def __init__(self, threshold_frames=5):
        self.mode = "draw"
        self.counter = 0
        self.threshold = threshold_frames

    def update(self, pinch_detected):
        if pinch_detected:
            if self.mode != "erase":
                self.counter += 1
                if self.counter > self.threshold:
                    self.mode = "erase"
                    self.counter = 0
        else:
            if self.mode != "draw":
                self.counter += 1
                if self.counter > self.threshold:
                    self.mode = "draw"
                    self.counter = 0

        return self.mode

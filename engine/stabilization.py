import time
import math

class OneEuroFilter:
    def __init__(self, min_cutoff=1.0, beta=0.01):
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.prev_time = None
        self.prev_x = None
        self.prev_dx = 0

    def alpha(self, cutoff, dt):
        tau = 1.0 / (2 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)

    def filter(self, x):
        now = time.time()
        if self.prev_time is None:
            self.prev_time = now
            self.prev_x = x
            return x

        dt = now - self.prev_time
        dx = (x - self.prev_x) / dt

        a_d = self.alpha(1.0, dt)
        dx_hat = a_d * dx + (1 - a_d) * self.prev_dx

        cutoff = self.min_cutoff + self.beta * abs(dx_hat)
        a = self.alpha(cutoff, dt)
        x_hat = a * x + (1 - a) * self.prev_x

        self.prev_x = x_hat
        self.prev_dx = dx_hat
        self.prev_time = now

        return x_hat

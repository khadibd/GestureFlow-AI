import time

class SessionController:

    def __init__(self, hold_time=1.0):

        self.enabled = True
        self.hold_time = hold_time

        self.gesture_start = None
        self.gesture_triggered = False

    def update(self, mode):

        current_time = time.monotonic()

        # Detect the pause/resume gesture
        if mode == "TOGGLE":

            # Start measuring hold duration
            if self.gesture_start is None:

                self.gesture_start = current_time

            elapsed = current_time - self.gesture_start

            # Toggle only once per held gesture
            if (
                elapsed >= self.hold_time
                and not self.gesture_triggered
            ):

                self.enabled = not self.enabled

                self.gesture_triggered = True

                print(
                    "Control enabled"
                    if self.enabled
                    else "Control paused"
                )

        else:

            self.reset()

        return self.enabled

    def reset(self):

        self.gesture_start = None
        self.gesture_triggered = False
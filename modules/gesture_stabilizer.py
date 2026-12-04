class GestureStabilizer:

    def __init__(self, required_frames=3):

        self.required_frames = required_frames

        self.candidate_mode = None
        self.stable_mode = "IDLE"

        self.counter = 0

    def update(self, mode):

        # Same gesture as previous frame
        if mode == self.candidate_mode:

            self.counter += 1

        # A different gesture is detected
        else:

            self.candidate_mode = mode
            self.counter = 1

        # Confirm gesture after several frames
        if self.counter >= self.required_frames:

            self.stable_mode = self.candidate_mode

        return self.stable_mode

    def reset(self):

        self.candidate_mode = None
        self.stable_mode = "IDLE"
        self.counter = 0

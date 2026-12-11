
class AnimationController:
    def __init__(self, result=None, speed=5):
        self.result = result
        self.current_index = 0
        self.playing = False
        self.speed = speed
        self.time_accumulator = 0.0

    def set_result(self, result):
        self.result = result
        self.current_index = 0
        self.playing = False
        self.time_accumulator = 0.0

    def get_current_step(self):
        if self.result is None or not self.result.trace:
            return None

        if self.current_index >= len(self.result.trace):
            return self.result.trace[-1]

        return self.result.trace[self.current_index]

    def next_step(self):
        if self.result is None:
            return

        if self.current_index < len(self.result.trace) - 1:
            self.current_index += 1

    def previous_step(self):
        if self.current_index > 0:
            self.current_index -= 1

    def reset(self):
        self.current_index = 0
        self.playing = False
        self.time_accumulator = 0.0

    def toggle_playback(self):
        if self.result is None or not self.result.trace:
            return

        if self.current_index >= len(self.result.trace) - 1:
            self.current_index = 0

        self.playing = not self.playing

    def pause(self):
        self.playing = False

    def set_speed(self, speed):
        self.speed = max(1, min(20, speed))

    def update(self, delta_time):
        """
        Advance through the trace according to the selected
        number of steps per second.
        """
        if not self.playing or self.result is None:
            return

        if not self.result.trace:
            self.playing = False
            return

        self.time_accumulator += delta_time
        interval = 1.0 / self.speed

        while self.time_accumulator >= interval:
            self.time_accumulator -= interval

            if self.current_index < len(self.result.trace) - 1:
                self.current_index += 1
            else:
                self.playing = False
                self.time_accumulator = 0.0
                break

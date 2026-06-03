class Gain:
    identifier = "gain"
    def __init__(self, gain):
        if gain < 0 or gain > 2:
            raise ValueError("gain must be between 0.0 and 2.0")
        self.gain = gain

    def process(self, signal):
        return signal * self.gain

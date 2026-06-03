import numpy as np
from .constants import SAMPLE_RATE

SUPPORTED_WAVES = {"sine", "square", "sawtooth"}

class Oscillator:
    identifier = "source"

    def __init__(self, wave_type: str = "sine", gain: float = 1.0):
        self.gain = gain
        if wave_type not in SUPPORTED_WAVES:
            raise ValueError(f"wave_type must be one of {SUPPORTED_WAVES}, got '{wave_type}'")
        self.wave_type = wave_type



    def render(self, frequency: float, duration_seconds: float) -> np.ndarray:
        print(f"Rendering {duration_seconds} seconds of {self.wave_type} at {frequency} Hz")
        n_samples = int(SAMPLE_RATE * duration_seconds)
        t = np.linspace(0, duration_seconds, n_samples, endpoint=False)
        
        wave = None
        
        if self.wave_type == "sine":
            wave = np.sin(2 * np.pi * frequency * t)
        elif self.wave_type == "square":
            wave = np.sign(np.sin(2 * np.pi * frequency * t))
        elif self.wave_type == "sawtooth":
            wave = 2 * (t * frequency % 1) - 1

        else:
            raise ValueError(f"wave_type must be one of {SUPPORTED_WAVES}, got '{self.wave_type}'")

        return wave * self.gain


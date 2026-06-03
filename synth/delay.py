import numpy as np
from .constants import SAMPLE_RATE


class Delay:
    identifier = "effect"

    def __init__(self, wet: float = 0.5, delay_ms: float = 120, feedback: float = 0.6):
        self.wet = wet
        self.delay_ms = delay_ms
        self.feedback = feedback
        self._n = int(self.delay_ms * SAMPLE_RATE / 1000)

    def _delay_line(self, audio: np.ndarray, buf: np.ndarray, pos: int):
        out = np.zeros(len(audio), dtype=np.float64) #zero padding
        for i, sample in enumerate(audio):
            idx = pos % self._n
            out[i] = sample + self.feedback * buf[idx]
            buf[idx] = out[i]
            pos += 1
        return out, pos

    def process(self, audio: np.ndarray) -> np.ndarray:
        dry = audio.astype(np.float64)
        wet_sig, _ = self._delay_line(dry, np.zeros(self._n), 0)
        mixed = (1.0 - self.wet) * dry + self.wet * wet_sig
        return np.clip(mixed, -1.0, 1.0).astype(np.float32)

    def start_stream(self):
        self._buf = np.zeros(self._n)
        self._pos = 0

    def process_block(self, audio: np.ndarray) -> np.ndarray:
        dry = audio.astype(np.float64)
        wet_sig, self._pos = self._delay_line(dry, self._buf, self._pos)
        mixed = (1.0 - self.wet) * dry + self.wet * wet_sig
        return np.clip(mixed, -1.0, 1.0).astype(np.float32)

import itertools
import numpy as np
from .constants import SAMPLE_RATE, resolve_scale


def _apply_envelope(buf: np.ndarray, fade_samples: int) -> np.ndarray:
    n = len(buf)
    fade = min(fade_samples, n // 2)
    buf = buf.copy()
    buf[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
    buf[n - fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    return buf


class Melody:
    identifier = "source"

    def __init__(self, oscillator, scale, note_len_list: list, seed=None):
        self.oscillator = oscillator
        self.scale = scale
        self.note_len_list = note_len_list
        self.seed = seed
        self._fade_samples = int(SAMPLE_RATE * 0.005)  # 5ms

    def render(self, bpm: float, total_beats: float = None) -> np.ndarray:
        rng = np.random.default_rng(self.seed)
        freqs = resolve_scale(self.scale)
        qn_to_sec = 60.0 / bpm

        if total_beats is None:
            # Play through note_len_list once
            beats_to_fill = sum(self.note_len_list)
        else:
            beats_to_fill = total_beats

        segments = []
        beats_used = 0.0
        for note_len in itertools.cycle(self.note_len_list):
            if beats_used >= beats_to_fill:
                break
            actual_len = min(note_len, beats_to_fill - beats_used)
            freq = float(rng.choice(freqs))
            buf = self.oscillator.render(freq, actual_len * qn_to_sec)
            buf = _apply_envelope(buf, self._fade_samples)
            segments.append(buf)
            beats_used += actual_len

        return np.concatenate(segments).astype(np.float32) if segments else np.zeros(0, dtype=np.float32)

    def start_stream(self, bpm: float):
        self._stream_bpm = bpm
        self._stream_rng = np.random.default_rng(self.seed)
        self._stream_freqs = resolve_scale(self.scale)
        self._note_iter = itertools.cycle(self.note_len_list)
        self._current_buf = self._next_note_buf()
        self._buf_pos = 0

    def _next_note_buf(self) -> np.ndarray:
        note_len = next(self._note_iter)
        freq = float(self._stream_rng.choice(self._stream_freqs))
        buf = self.oscillator.render(freq, note_len * (60.0 / self._stream_bpm))
        return _apply_envelope(buf, self._fade_samples)

    def render_block(self, n_samples: int) -> np.ndarray:
        out = np.empty(n_samples, dtype=np.float32)
        filled = 0
        while filled < n_samples:
            available = len(self._current_buf) - self._buf_pos
            if available == 0:
                self._current_buf = self._next_note_buf()
                self._buf_pos = 0
                available = len(self._current_buf)
            take = min(available, n_samples - filled)
            out[filled:filled + take] = self._current_buf[self._buf_pos:self._buf_pos + take]
            self._buf_pos += take
            filled += take
        return out

import itertools
import numpy as np
from .oscillator import Oscillator
from .constants import SAMPLE_RATE, NOTE_TO_MIDI, CHORD_INTERVALS, note_to_freq_from_midi


#Apply a linear amplitude fade-in and fade-out to an audio buffer.
def _apply_envelope(buf: np.ndarray, fade_samples: int) -> np.ndarray:
    n = len(buf)
    fade = min(fade_samples, n // 2)
    buf = buf.copy()
    buf[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
    buf[n - fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    return buf


class Chord:
    identifier = "source"

    def __init__(self, oscillator, arrangement_list: list):
        self.oscillator = oscillator
        self.arrangement_list = arrangement_list
        self._fade_samples = int(SAMPLE_RATE * 0.005)

    def total_beats(self) -> float:
        return sum(length for _, _, length in self.arrangement_list[0])

    def _pick_arrangement(self) -> list:
        #randomly choose one of the available arrangements
        return self.arrangement_list[np.random.randint(len(self.arrangement_list))]

    def render(self, bpm: float) -> np.ndarray:
        quarter_note = 60.0 / bpm
        segments = []

        arrangement = self._pick_arrangement()

        for root_note, chord_type, chord_len in arrangement:
            duration_sec = chord_len * quarter_note
            interval = CHORD_INTERVALS[chord_type]
            root_midi = NOTE_TO_MIDI[root_note] + (3 + 1) * 12

            tones = []
            for semitones in interval:
                freq = note_to_freq_from_midi(root_midi + semitones)
                osc = Oscillator(self.oscillator.wave_type)
                tones.append(osc.render(freq, duration_sec))
    
            chord_buf = np.mean(np.stack(tones), axis=0).astype(np.float32)
            chord_buf = _apply_envelope(chord_buf, self._fade_samples)
            segments.append(chord_buf)

        return np.concatenate(segments).astype(np.float32)

    def start_stream(self, bpm: float):
        self._stream_bpm = bpm
        self._chord_iter = iter(self._pick_arrangement())
        self._current_buf = self._next_chord_buf()
        self._buf_pos = 0

    def _next_chord_buf(self) -> np.ndarray:
        try:
            root_note, chord_type, chord_len = next(self._chord_iter)
        except StopIteration:
            #arrangement finished, randomly choose the next one and continue
            self._chord_iter = iter(self._pick_arrangement())
            root_note, chord_type, chord_len = next(self._chord_iter)
        duration_sec = chord_len * (60.0 / self._stream_bpm)
        interval = CHORD_INTERVALS[chord_type]
        root_midi = NOTE_TO_MIDI[root_note] + (3 + 1) * 12
        tones = []
        for semitones in interval:
            freq = note_to_freq_from_midi(root_midi + semitones)
            osc = Oscillator(self.oscillator.wave_type)
            tones.append(osc.render(freq, duration_sec))
        buf = np.mean(np.stack(tones), axis=0).astype(np.float32)
        return _apply_envelope(buf, self._fade_samples)

    def render_block(self, n_samples: int) -> np.ndarray:
        out = np.empty(n_samples, dtype=np.float32)
        filled = 0
        while filled < n_samples:
            available = len(self._current_buf) - self._buf_pos
            if available == 0:
                self._current_buf = self._next_chord_buf()
                self._buf_pos = 0
                available = len(self._current_buf)
            take = min(available, n_samples - filled)
            out[filled:filled + take] = self._current_buf[self._buf_pos:self._buf_pos + take]
            self._buf_pos += take
            filled += take
        return out

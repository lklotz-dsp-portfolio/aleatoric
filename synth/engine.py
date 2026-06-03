import queue
import threading
import time
import wave

import numpy as np
import sounddevice as sd
from .constants import SAMPLE_RATE


class Engine:
    def __init__(self, bpm: float):
        self.bpm = bpm
        self._sources = []
        self._effects = []
        self.gain = 1.0

    def add(self, module) -> "Engine":
        identifier = getattr(module, "identifier", None)
        if identifier == "source":
            self._sources.append(module)
        elif identifier == "effect":
            self._effects.append(module)
        elif identifier == "gain":
            self.gain = module.gain
            print(f"Gain set to {self.gain}")
        else:
            raise ValueError(f"Module must have identifier 'source' or 'effect', got {identifier!r}")
        return self

    def render(self) -> np.ndarray:
        if not self._sources:
            return np.zeros(0, dtype=np.float32)

        # determine total number of beats so that all sources have the same length
        total_beats = None
        for src in self._sources:
            if hasattr(src, "total_beats"):
                total_beats = src.total_beats()
                break

        buffers = []
        for src in self._sources:
            if hasattr(src, "total_beats"):
                buf = src.render(self.bpm)
            else:
                buf = src.render(self.bpm, total_beats=total_beats)
            buffers.append(buf)

        # Pad shorter buffers to match the longest
        max_len = max(len(b) for b in buffers)
        padded = [np.pad(b, (0, max_len - len(b))) for b in buffers]

        mixed = np.sum(np.stack(padded, axis=0), axis=0, dtype=np.float64)
        mixed = np.clip(mixed / len(self._sources), -1.0, 1.0).astype(np.float32)

        for effect in self._effects:
            mixed = effect.process(mixed)

        print(f"Gain: {self.gain}")
        print(f"Mixed shape: {mixed}")
        print(f"Mixed with gain: {mixed * self.gain}")
        return mixed * self.gain


    def write_audio(self, filename: str, duration_seconds: float):
        audio = self.render()

        target_len = int(round(duration_seconds * SAMPLE_RATE))
        if len(audio) == 0:
            audio = np.zeros(target_len, dtype=np.float32)
        elif len(audio) >= target_len:
            audio = audio[:target_len]
        else:
            repeats = target_len // len(audio) + 1 
            audio = np.tile(audio, repeats)[:target_len]

        # convert to 16 bit pcm
        samples = (np.clip(audio, -1.0, 1.0) * 32767).astype(np.int16)

        with wave.open(filename, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)  # 16-bit
            wav.setframerate(SAMPLE_RATE)
            wav.writeframes(samples.tobytes())
    
    def play(self):
        BLOCK_SIZE = 1024
        Q_MAXSIZE = 32

        for src in self._sources:
            src.start_stream(self.bpm)
        for eff in self._effects:
            eff.start_stream()

        q = queue.Queue(maxsize=Q_MAXSIZE)

        def producer():
            while True:
                if not self._sources:
                    block = np.zeros(BLOCK_SIZE, dtype=np.float32)
                else:
                    blocks = [src.render_block(BLOCK_SIZE) for src in self._sources]
                    mixed = np.sum(np.stack(blocks, axis=0), axis=0, dtype=np.float64)
                    block = np.clip(mixed / len(self._sources), -1.0, 1.0).astype(np.float32)
                for eff in self._effects:
                    block = eff.process_block(block)
                q.put(block * self.gain)

        threading.Thread(target=producer, daemon=True).start()

        def callback(outdata, frames, time_info, status):
            try:
                block = q.get_nowait()
            except queue.Empty:
                outdata.fill(0)
                return
            outdata[:, 0] = block

        print("Enjoy!")
        with sd.OutputStream(samplerate=SAMPLE_RATE, channels=1,
                             blocksize=BLOCK_SIZE, dtype='float32',
                             callback=callback):
            while True:
                time.sleep(0.1)

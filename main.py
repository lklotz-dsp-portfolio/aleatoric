from synth import Engine, Oscillator, Melody, Chord, Delay, C_MAJOR, Gain
from synth.constants import C_PENTATONIC
import numpy as np
import random

sine = Oscillator("sawtooth", 0.1)

#note_len_list = list(np.arange(0.1, 0.2, 0.001)) 

note_len_list = [0.50]
note_len_list2 = [1]
melody = Melody(sine, C_PENTATONIC, note_len_list, seed=random.randint(0, 1000))
gain = Gain(0.8)

arrangement_list = [
    ("C", "min7", 4),
    ("G", "maj7", 4),
    ("C", "min7", 4),
    ("F", "maj7", 4),
]

arrangement_list2 = [
    ("C", "min7", 4),
    ("C", "maj7", 4),
    ("F", "maj7", 4),
    ("F", "dim", 4),
]

chord = Chord(Oscillator("sine"), [arrangement_list, arrangement_list2])

delay = Delay(0.5, delay_ms=135, feedback=0.75)

play = Engine(bpm=120)

play.add(melody).add(chord).add(delay).add(gain)

play.write_audio("ALEATORIC.wav", 20)

while True:
    play.play()

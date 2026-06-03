import numpy as np

SAMPLE_RATE = 44000

NOTE_TO_MIDI = {
    "C": 0, "C#": 1, "Db": 1,
    "D": 2, "D#": 3, "Eb": 3,
    "E": 4,
    "F": 5, "F#": 6, "Gb": 6,
    "G": 7, "G#": 8, "Ab": 8,
    "A": 9, "A#": 10, "Bb": 10,
    "B": 11,
}

SCALES = {
    "major":      [0, 2, 4, 5, 7, 9, 11],
    "minor":      [0, 2, 3, 5, 7, 8, 10],
    "pentatonic": [0, 2, 4, 7, 9],
    "blues":      [0, 3, 5, 6, 7, 10],
}

CHORD_INTERVALS = {
    "major": [0, 4, 7],
    "minor": [0, 3, 7],
    "dim":   [0, 3, 6],
    "aug":   [0, 4, 8],
    "maj7":  [0, 4, 7, 11],
    "min7":  [0, 3, 7, 10],
    "dom7":  [0, 4, 7, 10],
}

# Scale constants: (root_name, octave, scale_name)
C_MAJOR  = ("C",  4, "major")
C_PENTATONIC  = ("C",  4, "pentatonic")

G_MAJOR  = ("G",  4, "major")
D_MAJOR  = ("D",  4, "major")
A_MAJOR  = ("A",  4, "major")
F_MAJOR  = ("F",  4, "major")
A_MINOR  = ("A",  4, "minor")
E_MINOR  = ("E",  4, "minor")
D_MINOR  = ("D",  4, "minor")


def note_to_freq(name: str, octave: int = 4) -> float:
    midi = NOTE_TO_MIDI[name] + (octave + 1) * 12
    return 440.0 * 2 ** ((midi - 69) / 12)


def note_to_freq_from_midi(midi: int) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def resolve_scale(scale_tuple) -> list:
    root_name, octave, scale_name = scale_tuple
    root_midi = NOTE_TO_MIDI[root_name] + (octave + 1) * 12
    intervals = SCALES[scale_name]
    # Two octaves of the scale for melodic range
    freqs = []
    for octave_offset in (0, 12):
        for interval in intervals:
            freqs.append(note_to_freq_from_midi(root_midi + interval + octave_offset))
    return freqs

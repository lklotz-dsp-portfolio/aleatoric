# python-mod-synth

An attempt at a small modular software synthesizer written in Python.

## Requirements

- Python 3.10+

## Setup

From the project root:

```bash
# create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # macOS / Linux

# install dependencies
pip install -r requirements.txt
```

> `sounddevice` depends on PortAudio. On macOS, install it with
> `brew install portaudio` if playback fails to start.

## Running

With the virtual environment active:

```bash
python main.py
```
or

```bash
python3 main.py
```

This renders the arrangement in `main.py` to a `.wav` file and then streams it
live on a loop. Press `Ctrl+C` to stop.

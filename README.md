# sandman-gest-ctl

Play sounds by making hand gestures at your webcam.

Gestures are recognized with MediaPipe and sent as commands over a Windows named pipe to
Sandman, a separate soundboard server that plays the audio.

## Setup

Requires Windows, Python 3.10+, a webcam, and Sandman set up with some sounds.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install mediapipe opencv-python pywin32
```

The gesture model is included in `models/`.

## Usage

Start the Sandman server first. Then, from the root of this repo:

```powershell
python main.py
```

Show a gesture to the camera. Its name is printed and its command is sent to Sandman.
Preview window behavior is defined by FLAGS set in `webcam.py`:
- `FLAG_SHOW_CAM` - preview window with your camera, but without Hand Landmarker connections drawn.
- `FLAG_DRAW_CONNECTIONS` - enable connections drawing.\

Press `q` to stop.

Sandman accepts one client at a time, so close its CLI client before starting this one.

## Gestures

| Gesture | Command |
| --- | --- |
| `Pointing_Up` ☝️ | `playSound 2` |
| `Thumb_Down` 👎 | `playSound 0` |

To change these, edit `GESTURE_COMMANDS` in `main.py`. Any Sandman command works,
such as `playRandomSound` or `stopSound`:

```python
GESTURE_COMMANDS = {
    "Pointing_Up": "playSound 2",
    "Thumb_Down": "playSound 0",
    "Open_Palm": "stopSound",
}
```

The included model recognizes `Closed_Fist`, `Open_Palm`, `Pointing_Up`, `Thumb_Down`,
`Thumb_Up`, `Victory` and `ILoveYou`.

## How it works

| File | Role |
| --- | --- |
| `main.py` | Maps gestures to commands and connects the parts below |
| `src/webcam.py` | Reads webcam frames and passes them to the recognizer |
| `src/my_gesture_recognizer.py` | Runs the MediaPipe model and reports each new gesture |
| `src/pipe_client.py` | Sends commands to `\\.\pipe\Sandman` |

## Limitations

- Holding a gesture sends its command only once. To repeat it, show a different hand pose
  first. Just moving your hand out of view doesn't reset it.
- Only one hand is used at a time, even if two are visible.
- Sandman's replies are not read, so commands like `listSounds` have no visible effect.
- The default camera (index 0) is always used. To change it, pass `camera_index` to
  `stream_webcam` in `main.py`.

## Planned

- Train a custom model to support more gestures, such as numbers and two-handed gestures

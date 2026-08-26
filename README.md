# Hand Gesture Cursor Control

Control your Windows cursor using hand gestures detected through your webcam — no mouse needed.

Built with Python, OpenCV, MediaPipe, and PyAutoGUI.

## Gestures

| Gesture | Action |
|---|---|
| Index finger only | Move cursor |
| Fist (no fingers) — once | Left click |
| Fist (no fingers) — twice fast | Double click |
| Open palm (all fingers up) | Scroll up |
| Index + middle fingers up | Scroll down |
| Pinky finger only | Right click |

## Setup

**Requirements:** Python 3.8–3.11, a webcam

1. Clone the repo
```bash
   git clone https://github.com/Manizz138/hand_gestureControl.git
   cd hand_gestureControl
```

2. Create and activate a virtual environment
```bash
   python -m venv venv
   venv\Scripts\activate
```

3. Install dependencies
```bash
   pip install -r requirements.txt
```

4. Run
```bash
   python cursor_control.py
```
   Press `Q` to quit.

## Tuning

In `cursor_control.py` you can adjust:
- `SENSITIVITY` — how fast the cursor moves (default `2.5`)
- `smooth` — smoothing factor, higher = less jitter (default `5`)
- `DOUBLE_CLICK_THRESHOLD` — seconds between two fists to trigger double click (default `0.5`)

## Requirements

- Windows 10/11
- Python 3.8–3.11
- Webcam (built-in or external)
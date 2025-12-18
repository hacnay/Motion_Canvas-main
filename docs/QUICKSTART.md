# Quick Start Guide - Motion Canvas V-2

## Installation (5 minutes)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/hacnay/Motion_Canvas.git
   cd Motion_Canvas
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python Motioncanvas.py
   ```

## First Steps

1. **Position yourself** in front of your webcam
2. **Show your hand** to the camera
3. **Try the gestures:**
   - Point with **index finger only** → Start drawing!
   - Point with **index + middle fingers** → Hover mode
   - Point with **index + middle + ring** → Erase mode
   - Point with **index + pinky** → Translate mode

## Essential Keyboard Shortcuts

| Key | What it does |
|-----|--------------|
| `q` | Quit |
| `u` | Undo |
| `r` | Redo |
| `s` | Save drawing |
| `l` | Load drawing |
| `e` | Export as image |
| `+` | Bigger brush |
| `-` | Smaller brush |
| `c` | Clear canvas |
| `h` | Toggle help |

## Tips for Best Results

1. **Lighting**: Ensure good lighting on your hand
2. **Background**: Use a contrasting background
3. **Distance**: Stay 1-2 feet from the camera
4. **Calibration**: If gestures aren't detected well, try:
   ```bash
   python Motioncanvas.py --calibrate
   ```

## Common Issues

**Problem**: Webcam not working
- **Solution**: Try `python Motioncanvas.py --webcam 1` or `--webcam 2`

**Problem**: Gestures not detected
- **Solution**: Ensure good lighting and try calibration mode

**Problem**: Drawing is laggy
- **Solution**: Close other applications or reduce brush size

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [CHANGELOG.md](CHANGELOG.md) for what's new in V-2
- Explore all features and keyboard shortcuts

Enjoy drawing with Motion Canvas V-2! 🎨

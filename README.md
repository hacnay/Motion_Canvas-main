# Motion Canvas V-2

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](https://choosealicense.com/licenses/mit/)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Version](https://img.shields.io/badge/version-2.0-orange.svg)](https://github.com/hacnay/Motion_Canvas)

Motion Canvas V-2 is an advanced interactive drawing application that allows you to draw and erase on a canvas using hand gestures. It utilizes computer vision techniques with MediaPipe to detect hand movements and translate them into drawing actions in real-time.

## 🎨 Features

### Core Drawing Features
- **Gesture-Based Drawing**: Draw using natural hand gestures
- **Multiple Colors**: Choose from 10 predefined colors including Blue, Green, Red, Yellow, Black, White, Purple, Orange, Cyan, and Magenta
- **Brush Size Control**: Adjustable brush thickness (1-20 pixels)
- **Line Smoothing**: Optional smoothing for cleaner lines
- **Undo/Redo**: Full history tracking with undo/redo support (up to 50 operations)
- **Save/Load**: Save your drawings as JSON files and load them later
- **Export**: Export drawings as PNG, JPG, or BMP images

### Gesture Modes
- **DRAW Mode**: Extend your index finger to draw lines
- **HOVER Mode**: Extend index and middle fingers to hover (no drawing)
- **ERASE Mode**: Extend index, middle, and ring fingers to erase
- **TRANSLATE Mode**: Extend index and pinky fingers to move drawings

### Advanced Features
- **Multi-Layer Support**: Foundation for layer-based drawing (future enhancement)
- **Calibration Mode**: Calibrate gesture recognition for your hand
- **Help Overlay**: On-screen instructions and help
- **Keyboard Shortcuts**: Full keyboard control for all features
- **Visual Feedback**: Real-time visual feedback for all modes
- **Error Handling**: Robust error handling and recovery
- **Configuration System**: Customizable settings via config file or environment variables

## 📋 Requirements

- Python 3.8 or higher
- Webcam
- OpenCV 4.8+
- NumPy 1.24+
- MediaPipe 0.10+

## 🚀 Installation

### 1. Clone the repository:
```bash
git clone https://github.com/hacnay/Motion_Canvas.git
cd Motion_Canvas
```

### 2. Install dependencies:
```bash
pip install -r requirements.txt
```

### 3. (Optional) Install as package:
```bash
pip install -e .
```

## 💻 Usage

### Basic Usage

Run the application (multiple ways):

**Option 1 - Legacy entry point:**
```bash
python Motioncanvas.py
```

**Option 2 - Package module:**
```bash
python -m motion_canvas
```

**Option 3 - After installation:**
```bash
pip install -e .
motion-canvas
```

### Command-Line Options

```bash
python Motioncanvas.py [OPTIONS]

Options:
  --webcam INDEX        Webcam index (default: 0)
  --no-flip            Disable horizontal flip
  --no-instructions    Hide startup instructions
  --calibrate          Start in calibration mode
  --config PATH         Path to custom config file
```

### Examples

```bash
# Use a different webcam
python Motioncanvas.py --webcam 1

# Start without instructions
python Motioncanvas.py --no-instructions

# Start in calibration mode
python Motioncanvas.py --calibrate
```

## 🎮 Controls

### Hand Gestures

| Gesture | Description |
|---------|-------------|
| **Index finger only** | DRAW mode - Draw on canvas |
| **Index + Middle** | HOVER mode - Move without drawing |
| **Index + Middle + Ring** | ERASE mode - Erase drawings |
| **Index + Pinky** | TRANSLATE mode - Move drawings |

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `q` or `ESC` | Quit application |
| `u` | Undo last operation |
| `r` | Redo last undone operation |
| `s` | Save current drawing |
| `l` | Load saved drawing |
| `e` | Export drawing as image |
| `+` or `=` | Increase brush size |
| `-` | Decrease brush size |
| `c` | Clear canvas |
| `h` | Toggle help overlay |
| `i` | Toggle instructions overlay |

## 📁 Project Structure

```
Motion_Canvas/
├── motion_canvas/       # Main package
│   ├── __init__.py      # Package exports
│   ├── __main__.py      # Module entry point
│   ├── main.py          # Main application
│   ├── canvas.py        # Canvas and drawing logic
│   ├── hands.py         # Hand detection and gestures
│   ├── config.py        # Configuration system
│   └── utils.py         # Utility functions
├── tests/               # Unit tests
│   ├── test_canvas.py
│   └── test_utils.py
├── docs/                # Documentation
│   ├── CHANGELOG.md
│   ├── QUICKSTART.md
│   └── IMPROVEMENTS_V2.md
├── Motioncanvas.py      # Legacy entry point
├── setup.py             # Package setup
├── requirements.txt     # Dependencies
└── README.md            # This file
```

See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for detailed structure documentation.

## ⚙️ Configuration

### Environment Variables

You can configure the application using environment variables:

```bash
# Gesture thresholds
export GESTURE_DRAW_THRESHOLD=0.75
export GESTURE_MAX_HANDS=2

# Webcam
export WEBCAM_INDEX=0
```

### Configuration File

Create a custom configuration by modifying `config.py` or using the `Config` class programmatically.

## 🧪 Testing

Run the test suite:

```bash
python -m pytest tests/
```

Or run individual test files:

```bash
python -m pytest tests/test_canvas.py
python -m pytest tests/test_utils.py
```

## 🐛 Troubleshooting

### Webcam Issues
- **Webcam not detected**: Try different webcam indices (`--webcam 1`, `--webcam 2`, etc.)
- **Permission denied**: Ensure your webcam is not in use by another application
- **Low FPS**: Close other applications using the webcam

### Gesture Recognition Issues
- **Gestures not detected**: Try calibration mode (`--calibrate`)
- **False positives**: Adjust thresholds in `config.py`
- **Poor lighting**: Ensure adequate lighting for hand detection

### Performance Issues
- **Laggy drawing**: Reduce brush size or disable line smoothing
- **High CPU usage**: Close other applications or reduce webcam resolution

## 🔧 Development

### Setting Up Development Environment

```bash
# Clone repository
git clone https://github.com/hacnay/Motion_Canvas.git
cd Motion_Canvas

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install pytest pytest-cov black mypy
```

### Code Style

The project follows PEP 8 style guidelines. Format code with:

```bash
black .
```

### Type Checking

Run type checking:

```bash
mypy .
```

## 📝 Changelog

See [CHANGELOG.md](CHANGELOG.md) for detailed version history.

### Version 2.0 Highlights
- ✅ Undo/Redo system
- ✅ Save/Load functionality
- ✅ Export to images
- ✅ Brush size control
- ✅ Line smoothing
- ✅ Keyboard shortcuts
- ✅ Configuration system
- ✅ Comprehensive error handling
- ✅ Unit tests
- ✅ Type hints throughout
- ✅ Improved documentation

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Authors

- **Subhang** - [@hacnay](https://www.github.com/hacnay)

## 🙏 Acknowledgments

- MediaPipe team for excellent hand tracking
- OpenCV community for computer vision tools
- All contributors and users

## 📞 Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Made with ❤️ using Python, OpenCV, and MediaPipe**

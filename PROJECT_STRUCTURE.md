# Motion Canvas V-2 - Project Structure

This document describes the project structure for Motion Canvas V-2.

## Directory Structure

```
Motion_Canvas/
├── motion_canvas/              # Main package directory
│   ├── __init__.py            # Package initialization and exports
│   ├── __main__.py            # Entry point for `python -m motion_canvas`
│   ├── main.py                # Main application logic
│   ├── canvas.py              # Canvas and drawing operations
│   ├── hands.py               # Hand detection and gesture recognition
│   ├── config.py              # Configuration system
│   └── utils.py                # Utility functions
│
├── tests/                      # Test suite
│   ├── __init__.py
│   ├── test_canvas.py         # Canvas tests
│   └── test_utils.py          # Utility function tests
│
├── docs/                       # Documentation
│   ├── README.md               # Documentation index
│   ├── CHANGELOG.md            # Version history
│   ├── QUICKSTART.md           # Quick start guide
│   └── IMPROVEMENTS_V2.md     # V-2 improvements summary
│
├── Motioncanvas.py             # Legacy entry point (backward compatibility)
├── setup.py                    # Package setup and installation
├── requirements.txt            # Python dependencies
├── README.md                   # Main project documentation
├── LICENSE                     # MIT License
├── VERSION                     # Version file
├── .gitignore                  # Git ignore rules
└── .gitattributes              # Git attributes
```

## Package Structure

### `motion_canvas/` - Main Package

The core package containing all application logic.

- **`__init__.py`**: Package initialization, exports main classes and functions
- **`__main__.py`**: Allows running as `python -m motion_canvas`
- **`main.py`**: Main application entry point with CLI argument parsing
- **`canvas.py`**: Canvas class with drawing, undo/redo, save/load functionality
- **`hands.py`**: HandDetector class for gesture recognition
- **`config.py`**: Configuration system with dataclasses
- **`utils.py`**: Utility functions (distance, vectors, smoothing, etc.)

### `tests/` - Test Suite

Unit tests for the package.

- **`test_canvas.py`**: Tests for Canvas and Line classes
- **`test_utils.py`**: Tests for utility functions

### `docs/` - Documentation

Additional documentation files.

- **`CHANGELOG.md`**: Complete version history
- **`QUICKSTART.md`**: Quick start guide
- **`IMPROVEMENTS_V2.md`**: Detailed improvements list

## Entry Points

The application can be run in multiple ways:

1. **Legacy entry point** (backward compatibility):
   ```bash
   python Motioncanvas.py
   ```

2. **Package module**:
   ```bash
   python -m motion_canvas
   ```

3. **Installed command** (after `pip install -e .`):
   ```bash
   motion-canvas
   # or
   motioncanvas
   ```

## Import Structure

### From Package

```python
from motion_canvas import Canvas, HandDetector, Config
from motion_canvas.canvas import Line
from motion_canvas.utils import euclidean_distance
```

### Internal Imports

Within the package, modules use absolute imports:

```python
from motion_canvas.config import Config
from motion_canvas.utils import smooth_points
```

## File Organization Principles

1. **Separation of Concerns**: Each module has a single responsibility
2. **Package Structure**: Core functionality in `motion_canvas/` package
3. **Test Coverage**: Tests mirror package structure
4. **Documentation**: Centralized in `docs/` directory
5. **Backward Compatibility**: Legacy entry point maintained

## Adding New Features

When adding new features:

1. **Core functionality**: Add to appropriate module in `motion_canvas/`
2. **New modules**: Create new `.py` file in `motion_canvas/`
3. **Exports**: Update `motion_canvas/__init__.py`
4. **Tests**: Add tests in `tests/`
5. **Documentation**: Update relevant docs in `docs/`

## Build and Distribution

- **`setup.py`**: Defines package metadata and entry points
- **`requirements.txt`**: Lists runtime dependencies
- **`.gitignore`**: Excludes build artifacts and cache files

## Data Directories (Created at Runtime)

- **`saved_drawings/`**: JSON files for saved drawings
- **`exports/`**: Exported image files (PNG, JPG, BMP)

These directories are created automatically when needed.

# Changelog

## Version 2.0 - Major Update

### Added Features
- **Undo/Redo System**: Full history tracking with undo/redo support (up to 50 operations)
- **Save/Load Drawings**: Save drawings as JSON and load them later
- **Export Functionality**: Export drawings as PNG, JPG, or BMP images
- **Brush Size Control**: Adjustable brush size with keyboard shortcuts (+/-)
- **Line Smoothing**: Optional smoothing for smoother lines
- **Layer Support**: Multi-layer drawing system (foundation for future enhancements)
- **Configuration System**: Comprehensive config file with environment variable support
- **Keyboard Shortcuts**: Full keyboard control (u=undo, r=redo, s=save, l=load, e=export, etc.)
- **Help Overlay**: On-screen help and instructions
- **Calibration Mode**: Gesture calibration for better recognition
- **Multi-hand Support**: Foundation for detecting multiple hands
- **Error Handling**: Comprehensive error handling throughout
- **Type Hints**: Full type annotations for better code clarity
- **Unit Tests**: Test suite for core functionality
- **CLI Arguments**: Command-line interface for configuration

### Improvements
- **Fixed Critical Bugs**:
  - Fixed invalid RGB value for Purple color (271,92,98 → 128,0,128)
  - Fixed undefined variable issues
  - Removed broken test code
  - Fixed Random color regeneration issue

- **Code Quality**:
  - Refactored all lambda functions to proper utility functions
  - Added comprehensive docstrings
  - Improved code organization and structure
  - Consistent naming conventions
  - Better separation of concerns

- **Performance**:
  - Optimized grid operations
  - Added bounds checking to prevent errors
  - Improved gesture detection algorithms

- **User Experience**:
  - Better visual feedback for all modes
  - Improved dashboard UI
  - Clear button text ("Clear" instead of "CLa")
  - Enhanced mode indicator with color and brush size
  - On-screen instructions

- **Dependencies**:
  - Updated to modern package versions
  - Removed unused dependencies (matplotlib, sounddevice)
  - Removed redundant opencv-contrib-python

### Technical Changes
- Complete rewrite of core modules with type hints
- Configuration-driven architecture
- Proper resource management and cleanup
- Input validation throughout
- Comprehensive error logging
- Modular utility functions

### Documentation
- Updated README with V-2 features
- Added comprehensive docstrings
- Created CHANGELOG
- Added setup.py for packaging
- Created .gitignore file

## Version 1.0 - Initial Release
- Basic drawing functionality
- Hand gesture recognition
- Erase and translate modes
- Color selection
- Simple UI dashboard

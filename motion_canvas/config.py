"""
Configuration file for Motion Canvas V-2
Contains all configurable settings, thresholds, and constants
"""
import os
from typing import Dict, Tuple, Any
from dataclasses import dataclass


@dataclass
class GestureConfig:
    """Configuration for gesture recognition"""
    draw_threshold: float = 0.70
    hover_threshold: float = 0.70
    erase_threshold: float = 0.90
    translate_threshold: float = 0.70
    max_hands: int = 2  # Support for multiple hands
    static_image_mode: bool = False


@dataclass
class UIConfig:
    """Configuration for UI elements"""
    clear_button_width_ratio: float = 0.1
    button_height_ratio: float = 0.1
    button_padding_ratio: float = 0.05
    mode_text_size: float = 2.0
    mode_text_thickness: int = 3
    highlight_thickness: int = 5
    eraser_opacity: float = 0.4
    translate_opacity: float = 0.4
    eraser_radius_multiplier: float = 0.5
    translate_radius_multiplier: float = 0.5
    translate_radius_adjustment: float = 0.8


@dataclass
class DrawingConfig:
    """Configuration for drawing operations"""
    default_color: str = "GREEN"
    brush_size: int = 5
    line_smoothing: bool = True
    smoothing_window: int = 3
    max_undo_history: int = 50
    enable_layers: bool = True
    max_layers: int = 10


@dataclass
class CanvasConfig:
    """Configuration for canvas operations"""
    colors: Dict[str, Tuple[int, int, int]] = None
    
    def __post_init__(self):
        if self.colors is None:
            self.colors = {
                "BLUE": (255, 0, 0),
                "GREEN": (0, 255, 0),
                "RED": (0, 0, 255),
                "YELLOW": (0, 255, 255),
                "BLACK": (0, 0, 0),
                "WHITE": (255, 255, 255),
                "PURPLE": (128, 0, 128),  # Fixed invalid RGB value
                "ORANGE": (0, 165, 255),
                "CYAN": (255, 255, 0),
                "MAGENTA": (255, 0, 255),
            }


@dataclass
class AppConfig:
    """Main application configuration"""
    webcam_index: int = 0
    flip_horizontal: bool = True
    show_instructions: bool = True
    show_fps: bool = False
    calibration_mode: bool = False
    save_auto: bool = False
    save_interval: int = 300  # seconds
    export_formats: list = None
    
    def __post_init__(self):
        if self.export_formats is None:
            self.export_formats = ['png', 'jpg', 'bmp']


class Config:
    """Main configuration class"""
    gesture: GestureConfig = GestureConfig()
    ui: UIConfig = UIConfig()
    drawing: DrawingConfig = DrawingConfig()
    canvas: CanvasConfig = CanvasConfig()
    app: AppConfig = AppConfig()
    
    @classmethod
    def from_env(cls) -> 'Config':
        """Load configuration from environment variables"""
        config = cls()
        
        # Gesture thresholds
        if os.getenv('GESTURE_DRAW_THRESHOLD'):
            config.gesture.draw_threshold = float(os.getenv('GESTURE_DRAW_THRESHOLD'))
        if os.getenv('GESTURE_MAX_HANDS'):
            config.gesture.max_hands = int(os.getenv('GESTURE_MAX_HANDS'))
        
        # Webcam
        if os.getenv('WEBCAM_INDEX'):
            config.app.webcam_index = int(os.getenv('WEBCAM_INDEX'))
        
        return config
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'Config':
        """Load configuration from dictionary"""
        config = cls()
        # Implementation for loading from dict
        return config

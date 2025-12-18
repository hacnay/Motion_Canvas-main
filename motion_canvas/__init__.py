"""
Motion Canvas V-2 - Interactive Drawing Application
A package for gesture-based drawing using computer vision
"""

__version__ = "2.0"
__author__ = "Subhang"
__license__ = "MIT"

from .canvas import Canvas, Line
from .hands import HandDetector
from .config import Config
from .utils import (
    euclidean_distance,
    vectorize,
    cosine_angle,
    smooth_points,
    clamp,
    validate_rgb
)

__all__ = [
    'Canvas',
    'Line',
    'HandDetector',
    'Config',
    'euclidean_distance',
    'vectorize',
    'cosine_angle',
    'smooth_points',
    'clamp',
    'validate_rgb',
    '__version__',
]

"""
Utility functions for Motion Canvas V-2
"""
import numpy as np
from typing import Tuple, List
import math


def euclidean_distance(point1: Tuple[float, ...], point2: Tuple[float, ...]) -> float:
    """
    Calculate Euclidean distance between two points.
    
    Args:
        point1: First point coordinates
        point2: Second point coordinates
    
    Returns:
        Euclidean distance
    """
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(point1, point2)))


def vectorize(point1: List[float], point2: List[float]) -> List[float]:
    """
    Calculate vector from point1 to point2.
    
    Args:
        point1: Starting point
        point2: Ending point
    
    Returns:
        Vector as list
    """
    return [point2[i] - point1[i] for i in range(len(point1))]


def vector_magnitude(vector: List[float]) -> float:
    """
    Calculate magnitude of a vector.
    
    Args:
        vector: Vector as list
    
    Returns:
        Magnitude
    """
    return math.sqrt(sum(dim ** 2 for dim in vector))


def cosine_angle(vector1: List[float], vector2: List[float]) -> float:
    """
    Calculate cosine of angle between two vectors.
    
    Args:
        vector1: First vector
        vector2: Second vector
    
    Returns:
        Cosine of angle (between -1 and 1)
    """
    mag1 = vector_magnitude(vector1)
    mag2 = vector_magnitude(vector2)
    
    if mag1 == 0 or mag2 == 0:
        return 0.0
    
    dot_product = sum(v1 * v2 for v1, v2 in zip(vector1, vector2))
    return dot_product / (mag1 * mag2)


def smooth_points(points: List[Tuple[int, int]], window_size: int = 3) -> List[Tuple[int, int]]:
    """
    Apply moving average smoothing to a list of points.
    
    Args:
        points: List of (x, y) coordinate tuples
        window_size: Size of smoothing window
    
    Returns:
        Smoothed list of points
    """
    if len(points) < window_size:
        return points
    
    smoothed = []
    for i in range(len(points)):
        start = max(0, i - window_size // 2)
        end = min(len(points), i + window_size // 2 + 1)
        window = points[start:end]
        
        avg_x = sum(p[0] for p in window) // len(window)
        avg_y = sum(p[1] for p in window) // len(window)
        smoothed.append((avg_x, avg_y))
    
    return smoothed


def clamp(value: int, min_val: int, max_val: int) -> int:
    """
    Clamp a value between min and max.
    
    Args:
        value: Value to clamp
        min_val: Minimum value
        max_val: Maximum value
    
    Returns:
        Clamped value
    """
    return max(min_val, min(value, max_val))


def validate_rgb(color: Tuple[int, int, int]) -> Tuple[int, int, int]:
    """
    Validate and clamp RGB color values to valid range.
    
    Args:
        color: RGB tuple
    
    Returns:
        Validated RGB tuple
    """
    return tuple(clamp(c, 0, 255) for c in color)

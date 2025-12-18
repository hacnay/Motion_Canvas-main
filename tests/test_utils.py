"""
Unit tests for utility functions
"""
import unittest
from motion_canvas.utils import (
    euclidean_distance,
    vectorize,
    vector_magnitude,
    cosine_angle,
    smooth_points,
    clamp,
    validate_rgb
)


class TestUtils(unittest.TestCase):
    """Test utility functions"""
    
    def test_euclidean_distance(self):
        """Test Euclidean distance calculation"""
        self.assertAlmostEqual(euclidean_distance((0, 0), (3, 4)), 5.0)
        self.assertAlmostEqual(euclidean_distance((1, 1), (1, 1)), 0.0)
    
    def test_vectorize(self):
        """Test vector calculation"""
        vec = vectorize([0, 0], [3, 4])
        self.assertEqual(vec, [3, 4])
    
    def test_vector_magnitude(self):
        """Test vector magnitude"""
        self.assertAlmostEqual(vector_magnitude([3, 4]), 5.0)
        self.assertAlmostEqual(vector_magnitude([0, 0]), 0.0)
    
    def test_cosine_angle(self):
        """Test cosine angle calculation"""
        # Parallel vectors
        angle = cosine_angle([1, 0], [2, 0])
        self.assertAlmostEqual(angle, 1.0, places=5)
        
        # Perpendicular vectors
        angle = cosine_angle([1, 0], [0, 1])
        self.assertAlmostEqual(angle, 0.0, places=5)
    
    def test_smooth_points(self):
        """Test point smoothing"""
        points = [(0, 0), (1, 1), (2, 2), (3, 3)]
        smoothed = smooth_points(points, window_size=3)
        
        self.assertEqual(len(smoothed), len(points))
        # First and last points should be similar
        self.assertAlmostEqual(smoothed[0][0], points[0][0], delta=1)
    
    def test_clamp(self):
        """Test value clamping"""
        self.assertEqual(clamp(5, 0, 10), 5)
        self.assertEqual(clamp(-5, 0, 10), 0)
        self.assertEqual(clamp(15, 0, 10), 10)
    
    def test_validate_rgb(self):
        """Test RGB validation"""
        # Valid RGB
        self.assertEqual(validate_rgb((255, 128, 0)), (255, 128, 0))
        
        # Invalid RGB (out of range)
        self.assertEqual(validate_rgb((300, -10, 128)), (255, 0, 128))
        self.assertEqual(validate_rgb((271, 92, 98)), (255, 92, 98))  # Fix invalid value


if __name__ == '__main__':
    unittest.main()

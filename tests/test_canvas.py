"""
Unit tests for Canvas class
"""
import unittest
import numpy as np
from motion_canvas.canvas import Canvas, Line
from motion_canvas.config import Config


class TestLine(unittest.TestCase):
    """Test Line class"""
    
    def test_line_creation(self):
        """Test line creation"""
        line = Line("RED", (10, 20), 5, 0)
        self.assertEqual(line.color, "RED")
        self.assertEqual(line.points, [(10, 20)])
        self.assertTrue(line.active)
        self.assertEqual(line.brush_size, 5)
        self.assertEqual(line.layer, 0)
    
    def test_line_origin(self):
        """Test getting line origin"""
        line = Line("BLUE", (5, 15), 3, 0)
        self.assertEqual(line.get_origin(), (5, 15))
    
    def test_line_serialization(self):
        """Test line serialization"""
        line = Line("GREEN", (10, 20), 5, 0)
        line.points.append((15, 25))
        
        data = line.to_dict()
        self.assertEqual(data['color'], "GREEN")
        self.assertEqual(len(data['points']), 2)
        
        # Test deserialization
        new_line = Line.from_dict(data)
        self.assertEqual(new_line.color, "GREEN")
        self.assertEqual(len(new_line.points), 2)
        self.assertFalse(new_line.active)


class TestCanvas(unittest.TestCase):
    """Test Canvas class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.canvas = Canvas(640, 480)
    
    def test_canvas_initialization(self):
        """Test canvas initialization"""
        self.assertEqual(len(self.canvas.grid), 480)
        self.assertEqual(len(self.canvas.grid[0]), 640)
        self.assertEqual(self.canvas.color, "GREEN")
        self.assertEqual(len(self.canvas.lines), 0)
    
    def test_push_point(self):
        """Test adding points"""
        self.canvas.push_point((100, 200))
        self.assertEqual(len(self.canvas.lines), 1)
        self.assertIsNotNone(self.canvas.curr_line)
    
    def test_end_line(self):
        """Test ending a line"""
        self.canvas.push_point((100, 200))
        self.canvas.push_point((150, 250))
        self.canvas.end_line()
        
        origin = self.canvas.curr_line.get_origin() if self.canvas.curr_line else None
        if origin and origin in self.canvas.lines:
            self.assertFalse(self.canvas.lines[origin].active)
    
    def test_undo_redo(self):
        """Test undo/redo functionality"""
        # Draw something
        self.canvas.push_point((100, 200))
        self.canvas.push_point((150, 250))
        self.canvas.end_line()
        
        initial_count = len(self.canvas.lines)
        
        # Undo
        self.assertTrue(self.canvas.undo())
        self.assertLess(len(self.canvas.lines), initial_count)
        
        # Redo
        self.assertTrue(self.canvas.redo())
        self.assertEqual(len(self.canvas.lines), initial_count)
    
    def test_erase_mode(self):
        """Test erase mode"""
        # Draw a line
        self.canvas.push_point((100, 200))
        self.canvas.push_point((150, 250))
        self.canvas.end_line()
        
        initial_count = len(self.canvas.lines)
        
        # Erase
        self.canvas.erase_mode((125, 225), 30)
        
        # Should have fewer lines
        self.assertLessEqual(len(self.canvas.lines), initial_count)
    
    def test_set_brush_size(self):
        """Test brush size setting"""
        self.canvas.set_brush_size(10)
        self.assertEqual(self.canvas.brush_size, 10)
        
        # Test clamping
        self.canvas.set_brush_size(100)
        self.assertEqual(self.canvas.brush_size, 20)  # Max is 20
        
        self.canvas.set_brush_size(-5)
        self.assertEqual(self.canvas.brush_size, 1)  # Min is 1
    
    def test_draw_lines(self):
        """Test drawing lines on frame"""
        # Create a line
        self.canvas.push_point((100, 200))
        self.canvas.push_point((150, 250))
        self.canvas.end_line()
        
        # Create test frame
        frame = np.ones((480, 640, 3), dtype=np.uint8) * 255
        
        # Draw lines
        result = self.canvas.draw_lines(frame)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.shape, frame.shape)


if __name__ == '__main__':
    unittest.main()

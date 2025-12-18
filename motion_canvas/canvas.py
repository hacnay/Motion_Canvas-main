"""
Canvas module for Motion Canvas V-2
Handles drawing operations, undo/redo, save/load, and UI dashboard
"""
import random
import json
import os
from typing import Dict, Tuple, Optional, List, Any
from datetime import datetime
import cv2 as cv
import numpy as np

from motion_canvas.config import Config, CanvasConfig, UIConfig, DrawingConfig
from motion_canvas.utils import smooth_points, validate_rgb, clamp


class Line:
    """
    Represents a single line/stroke on the canvas.
    
    Attributes:
        color: Color name for this line
        points: List of (row, col) coordinate tuples
        active: Whether this line is currently being drawn
        brush_size: Thickness of the line
        layer: Layer number this line belongs to
    """
    
    def __init__(self, color: str, origin: Tuple[int, int], brush_size: int = 5, layer: int = 0):
        """
        Initialize a new line.
        
        Args:
            color: Color name
            origin: Starting point (row, col)
            brush_size: Line thickness
            layer: Layer number
        """
        self.color = color
        self.points: List[Tuple[int, int]] = [origin]
        self.active = True
        self.brush_size = brush_size
        self.layer = layer
    
    def get_origin(self) -> Tuple[int, int]:
        """Get the origin point of this line."""
        return self.points[0]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert line to dictionary for serialization."""
        return {
            'color': self.color,
            'points': self.points,
            'brush_size': self.brush_size,
            'layer': self.layer
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Line':
        """Create line from dictionary."""
        line = cls(data['color'], data['points'][0], data.get('brush_size', 5), data.get('layer', 0))
        line.points = data['points']
        line.active = False
        return line
    
    def __repr__(self) -> str:
        return f"Line(color={self.color}, points={len(self.points)}, active={self.active}, layer={self.layer})"


class Canvas:
    """
    Main canvas class that handles drawing operations, UI, and state management.
    
    Features:
    - Drawing with multiple colors
    - Undo/redo functionality
    - Save/load drawings
    - Erase and translate modes
    - Layer support
    - Line smoothing
    """
    
    def __init__(self, columns: int, rows: int, config: Optional[Config] = None):
        """
        Initialize canvas.
        
        Args:
            columns: Width of canvas in pixels
            rows: Height of canvas in pixels
            config: Configuration object (uses default if None)
        """
        if config is None:
            config = Config()
        
        self.config = config
        self.canvas_config: CanvasConfig = config.canvas
        self.ui_config: UIConfig = config.ui
        self.drawing_config: DrawingConfig = config.drawing
        
        # Initialize colors with validation
        self.colors: Dict[str, Tuple[int, int, int]] = {}
        for name, color in self.canvas_config.colors.items():
            self.colors[name] = validate_rgb(color)
        
        # Fix Random color to generate once per session
        if "RANDOM" not in self.colors:
            self.colors["RANDOM"] = (
                random.randint(0, 255),
                random.randint(0, 255),
                random.randint(0, 255)
            )
        
        self.color = self.drawing_config.default_color
        self.brush_size = self.drawing_config.brush_size
        self.lines: Dict[Tuple[int, int], Line] = {}
        self.curr_line: Optional[Line] = None
        self.grid: List[List[Optional[Tuple[int, int]]]] = [[None] * columns for _ in range(rows)]
        
        # Undo/redo system
        self.history: List[Dict[str, Any]] = []
        self.history_index: int = -1
        self.max_history = self.drawing_config.max_undo_history
        
        # Layer system
        self.current_layer = 0
        self.layers: Dict[int, Dict[Tuple[int, int], Line]] = {0: {}}
        
        # Point smoothing buffer
        self.point_buffer: List[Tuple[int, int]] = []
    
    def _save_state(self) -> None:
        """Save current state to history for undo."""
        if len(self.history) >= self.max_history:
            self.history.pop(0)
            self.history_index -= 1
        
        state = {
            'lines': {str(k): v.to_dict() for k, v in self.lines.items()},
            'grid': [[str(cell) if cell else None for cell in row] for row in self.grid],
            'color': self.color,
            'brush_size': self.brush_size,
            'current_layer': self.current_layer
        }
        
        # Remove any states after current index (when redo was used)
        if self.history_index < len(self.history) - 1:
            self.history = self.history[:self.history_index + 1]
        
        self.history.append(state)
        self.history_index = len(self.history) - 1
    
    def undo(self) -> bool:
        """
        Undo last operation.
        
        Returns:
            True if undo was successful, False if nothing to undo
        """
        if self.history_index <= 0:
            return False
        
        self.history_index -= 1
        self._restore_state(self.history[self.history_index])
        return True
    
    def redo(self) -> bool:
        """
        Redo last undone operation.
        
        Returns:
            True if redo was successful, False if nothing to redo
        """
        if self.history_index >= len(self.history) - 1:
            return False
        
        self.history_index += 1
        self._restore_state(self.history[self.history_index])
        return True
    
    def _restore_state(self, state: Dict[str, Any]) -> None:
        """Restore canvas state from history."""
        # Clear current state
        self.lines = {}
        self.grid = [[None] * len(self.grid[0]) for _ in range(len(self.grid))]
        
        # Restore lines
        for k_str, line_dict in state['lines'].items():
            k = eval(k_str)  # Convert string back to tuple
            line = Line.from_dict(line_dict)
            self.lines[k] = line
            
            # Restore grid
            for point in line.points:
                row, col = point
                if 0 <= row < len(self.grid) and 0 <= col < len(self.grid[0]):
                    self.grid[row][col] = line.get_origin()
        
        self.color = state.get('color', self.drawing_config.default_color)
        self.brush_size = state.get('brush_size', self.drawing_config.brush_size)
        self.current_layer = state.get('current_layer', 0)
        self.curr_line = None
    
    def push_point(self, point: Tuple[int, int]) -> None:
        """
        Add a point to the current line being drawn.
        
        Args:
            point: (row, col) coordinate tuple
        """
        row, col = point
        
        # Validate bounds
        if not (0 <= row < len(self.grid) and 0 <= col < len(self.grid[0])):
            return
        
        # Add to smoothing buffer
        self.point_buffer.append(point)
        
        # Apply smoothing if enabled
        if self.drawing_config.line_smoothing and len(self.point_buffer) >= self.drawing_config.smoothing_window:
            smoothed = smooth_points(self.point_buffer, self.drawing_config.smoothing_window)
            point = smoothed[-1]  # Use last smoothed point
            row, col = point
        
        # Start new line if needed
        if (len(self.lines) == 0 or self.curr_line is None or 
            (self.curr_line.get_origin() in self.lines and 
             not self.lines[self.curr_line.get_origin()].active)):
            self._save_state()
            line = Line(self.color, point, self.brush_size, self.current_layer)
            self.curr_line = line
            self.lines[point] = self.curr_line
        else:
            # Add point to current line
            if self.curr_line:
                self.curr_line.points.append(point)
        
        # Update grid
        self.grid[row][col] = self.curr_line.get_origin() if self.curr_line else None
    
    def end_line(self) -> None:
        """Deactivate current line and clear point buffer."""
        if self.curr_line is not None and len(self.lines) > 0:
            origin = self.curr_line.get_origin()
            if origin in self.lines:
                self.lines[origin].active = False
        self.curr_line = None
        self.point_buffer = []
    
    def draw_lines(self, frame: np.ndarray) -> np.ndarray:
        """
        Draw all lines on the frame.
        
        Args:
            frame: Input frame
        
        Returns:
            Frame with lines drawn
        """
        for line in self.lines.values():
            if len(line.points) < 2:
                continue
            
            color = self.colors.get(line.color, self.colors[self.drawing_config.default_color])
            
            for i in range(1, len(line.points)):
                prev_row, prev_col = line.points[i - 1]
                curr_row, curr_col = line.points[i]
                
                # Validate coordinates
                if (0 <= prev_row < frame.shape[0] and 0 <= prev_col < frame.shape[1] and
                    0 <= curr_row < frame.shape[0] and 0 <= curr_col < frame.shape[1]):
                    cv.line(
                        frame,
                        (prev_col, prev_row),
                        (curr_col, curr_row),
                        color,
                        line.brush_size
                    )
        
        return frame
    
    def draw_dashboard(self, frame: np.ndarray, gesture: str = "HOVER", data: Optional[Dict[str, Any]] = None) -> np.ndarray:
        """
        Draw the UI dashboard with color buttons and mode indicator.
        
        Args:
            frame: Input frame
            gesture: Current gesture mode
            data: Additional data dictionary
        
        Returns:
            Frame with dashboard drawn
        """
        if data is None:
            data = {}
        
        try:
            frame_height, frame_width, _ = frame.shape
        except (AttributeError, ValueError) as e:
            print(f"Error getting frame shape: {e}")
            return frame
        
        # Get index finger position
        idx_finger = data.get('idx_finger', (-1, -1, -1))
        _, c, r = idx_finger
        
        # Calculate button dimensions
        clear_button_width = int(frame_width * self.ui_config.clear_button_width_ratio)
        clear_button_height = int(frame_height * self.ui_config.button_height_ratio)
        width_border = int(clear_button_width * self.ui_config.button_padding_ratio)
        height_border = int(clear_button_height * self.ui_config.button_padding_ratio)
        
        # Draw clear button
        cv.rectangle(
            frame,
            (width_border, height_border),
            (clear_button_width - width_border, clear_button_height - height_border),
            (122, 122, 122),
            -1
        )
        cv.putText(
            frame,
            "Clear",
            (int(clear_button_width * 0.2), int(clear_button_height * 0.6)),
            cv.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            2,
            cv.LINE_AA
        )
        
        # Handle clear button click
        if (width_border <= c <= clear_button_width - width_border and
            height_border <= r <= clear_button_height - height_border):
            self._save_state()
            self.lines = {}
            self.grid = [[None] * len(self.grid[0]) for _ in range(len(self.grid))]
            self.curr_line = None
        
        # Draw color buttons
        current_width = frame_width - clear_button_width
        button_width = int(current_width / len(self.colors))
        button_height = clear_button_height
        x_dist = clear_button_width
        
        for name_color, color_arr in self.colors.items():
            # Draw button
            cv.rectangle(
                frame,
                (x_dist + width_border, height_border),
                (x_dist + button_width - width_border, button_height - height_border),
                color_arr,
                -1
            )
            
            # Handle color selection
            if (gesture == "DRAW" and
                height_border <= r <= button_height - height_border and
                x_dist + width_border <= c <= x_dist + button_width - width_border):
                self.end_line()
                self.color = name_color
            
            # Highlight selected color
            if name_color == self.color:
                cv.rectangle(
                    frame,
                    (x_dist + width_border, height_border),
                    (x_dist + button_width - width_border, button_height - height_border),
                    (255, 255, 255),
                    self.ui_config.highlight_thickness
                )
            
            x_dist += button_width
        
        # Draw mode indicator
        mode_color = self.colors.get(self.color, self.colors[self.drawing_config.default_color])
        cv.putText(
            frame,
            f"Mode: {gesture} | Color: {self.color} | Brush: {self.brush_size}",
            (width_border, int(button_height * 2)),
            cv.FONT_HERSHEY_SIMPLEX,
            self.ui_config.mode_text_size,
            mode_color,
            self.ui_config.mode_text_thickness,
            cv.LINE_AA
        )
        
        # Draw visual feedback for erase mode
        if gesture == "ERASE" and 'radius' in data and 'mid_fing_tip' in data:
            try:
                distance = data['radius']
                _, mid_r, mid_c = data['mid_fing_tip']
                
                img = frame.copy()
                cv.circle(
                    img,
                    (int(mid_c), int(mid_r)),
                    int(distance * self.ui_config.eraser_radius_multiplier),
                    (0, 255, 255),
                    -1
                )
                frame = cv.addWeighted(
                    frame,
                    self.ui_config.eraser_opacity,
                    img,
                    1 - self.ui_config.eraser_opacity,
                    0
                )
            except (KeyError, ValueError, TypeError) as e:
                print(f"Error drawing erase feedback: {e}")
        
        # Draw visual feedback for translate mode
        elif gesture == "TRANSLATE" and 'radius' in data and 'idx_finger' in data:
            try:
                distance = data['radius']
                _, c, r = data['idx_finger']
                
                img = frame.copy()
                cv.circle(
                    img,
                    (int(c), int(r)),
                    int(distance * self.ui_config.translate_radius_multiplier),
                    (255, 255, 255),
                    -1
                )
                frame = cv.addWeighted(
                    frame,
                    self.ui_config.translate_opacity,
                    img,
                    1 - self.ui_config.translate_opacity,
                    0
                )
            except (KeyError, ValueError, TypeError) as e:
                print(f"Error drawing translate feedback: {e}")
        
        return frame
    
    def translate_mode(self, position: Tuple[int, int], radius: int, shift: Tuple[int, int]) -> None:
        """
        Translate lines within radius by shift amount.
        
        Args:
            position: Center position (row, col)
            radius: Radius of translation area
            shift: (delta_row, delta_col) shift amount
        """
        r, c = position
        
        # Validate bounds
        if not (0 <= r < len(self.grid) and 0 <= c < len(self.grid[0])):
            return
        
        # Collect unique lines in radius
        unique_lines = set()
        
        for dr in range(max(0, r - radius), min(r + radius + 1, len(self.grid))):
            for dc in range(max(0, c - radius), min(c + radius + 1, len(self.grid[0]))):
                if self.grid[dr][dc] is not None:
                    unique_lines.add(self.grid[dr][dc])
        
        if not unique_lines:
            return
        
        self._save_state()
        
        # Translate each line
        for og_point in unique_lines:
            if og_point not in self.lines:
                continue
            
            line = self.lines.pop(og_point)
            
            # Clear original grid positions
            for point_r, point_c in line.points:
                if 0 <= point_r < len(self.grid) and 0 <= point_c < len(self.grid[0]):
                    self.grid[point_r][point_c] = None
            
            # Calculate translation
            translation = []
            for point_r, point_c in line.points:
                trans_r = point_r + shift[0]
                trans_c = point_c + shift[1]
                
                if (0 <= trans_r < len(self.grid) and 0 <= trans_c < len(self.grid[0])):
                    translation.append((trans_r, trans_c))
                else:
                    break
            
            # Apply translation if all points are valid
            if len(translation) == len(line.points):
                line.points = translation
                
                # Update grid with new positions
                for point_r, point_c in line.points:
                    self.grid[point_r][point_c] = line.get_origin()
                
                # Store line back
                self.lines[line.get_origin()] = line
    
    def erase_mode(self, position: Tuple[int, int], radius: int) -> None:
        """
        Erase lines within radius at position.
        
        Args:
            position: Center position (row, col)
            radius: Erase radius
        """
        row, col = position
        
        # Validate bounds
        if not (0 <= row < len(self.grid) and 0 <= col < len(self.grid[0])):
            return
        
        self._save_state()
        self.curr_line = None
        
        # Find and remove lines in radius
        lines_to_remove = set()
        
        for dr in range(max(0, row - radius), min(row + radius + 1, len(self.grid))):
            for dc in range(max(0, col - radius), min(col + radius + 1, len(self.grid[0]))):
                if self.grid[dr][dc] is not None:
                    lines_to_remove.add(self.grid[dr][dc])
        
        # Remove lines
        for key in lines_to_remove:
            if key in self.lines:
                line = self.lines.pop(key)
                # Clear grid positions
                for point_r, point_c in line.points:
                    if 0 <= point_r < len(self.grid) and 0 <= point_c < len(self.grid[0]):
                        self.grid[point_r][point_c] = None
    
    def set_brush_size(self, size: int) -> None:
        """
        Set brush size.
        
        Args:
            size: New brush size (1-20)
        """
        self.brush_size = clamp(size, 1, 20)
    
    def save_drawing(self, filepath: str) -> bool:
        """
        Save current drawing to file.
        
        Args:
            filepath: Path to save file
        
        Returns:
            True if successful, False otherwise
        """
        try:
            os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
            
            data = {
                'lines': {str(k): v.to_dict() for k, v in self.lines.items()},
                'color': self.color,
                'brush_size': self.brush_size,
                'timestamp': datetime.now().isoformat(),
                'version': '2.0'
            }
            
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving drawing: {e}")
            return False
    
    def load_drawing(self, filepath: str) -> bool:
        """
        Load drawing from file.
        
        Args:
            filepath: Path to load file
        
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            self._save_state()
            
            # Clear current state
            self.lines = {}
            self.grid = [[None] * len(self.grid[0]) for _ in range(len(self.grid))]
            
            # Load lines
            for k_str, line_dict in data.get('lines', {}).items():
                k = eval(k_str)
                line = Line.from_dict(line_dict)
                self.lines[k] = line
                
                # Restore grid
                for point in line.points:
                    point_r, point_c = point
                    if 0 <= point_r < len(self.grid) and 0 <= point_c < len(self.grid[0]):
                        self.grid[point_r][point_c] = line.get_origin()
            
            self.color = data.get('color', self.drawing_config.default_color)
            self.brush_size = data.get('brush_size', self.drawing_config.brush_size)
            
            return True
        except Exception as e:
            print(f"Error loading drawing: {e}")
            return False
    
    def export_image(self, filepath: str, frame: Optional[np.ndarray] = None) -> bool:
        """
        Export drawing as image.
        
        Args:
            filepath: Path to save image
            frame: Optional frame to draw on (creates blank if None)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if frame is None:
                # Create blank canvas
                frame = np.ones((len(self.grid), len(self.grid[0]), 3), dtype=np.uint8) * 255
            
            frame = self.draw_lines(frame.copy())
            cv.imwrite(filepath, frame)
            return True
        except Exception as e:
            print(f"Error exporting image: {e}")
            return False

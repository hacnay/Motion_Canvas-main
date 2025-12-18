"""
Motion Canvas V-2 - Main Application
Interactive drawing application using hand gestures
"""
import sys
import argparse
import os
import datetime
from typing import Optional
import cv2 as cv
import numpy as np

from motion_canvas.hands import HandDetector
from motion_canvas.canvas import Canvas
from motion_canvas.config import Config
from motion_canvas.main import main as app_main

# Version information
VERSION = "2.0"
APP_NAME = "Motion Canvas"


def print_instructions() -> None:
    """Print usage instructions."""
    print("\n" + "="*60)
    print(f"{APP_NAME} V-{VERSION}")
    print("="*60)
    print("\nGESTURES:")
    print("  - Index finger only        → DRAW mode")
    print("  - Index + Middle fingers   → HOVER mode")
    print("  - Index + Middle + Ring    → ERASE mode")
    print("  - Index + Pinky fingers    → TRANSLATE mode")
    print("\nKEYBOARD SHORTCUTS:")
    print("  'q' or ESC                 → Quit")
    print("  'u'                        → Undo")
    print("  'r'                        → Redo")
    print("  's'                        → Save drawing")
    print("  'l'                        → Load drawing")
    print("  'e'                        → Export as image")
    print("  '+' or '='                 → Increase brush size")
    print("  '-'                        → Decrease brush size")
    print("  'c'                        → Clear canvas")
    print("  'h'                        → Toggle help overlay")
    print("  'i'                        → Toggle instructions")
    print("="*60 + "\n")


def draw_help_overlay(frame: np.ndarray, show: bool = True) -> np.ndarray:
    """
    Draw help overlay on frame.
    
    Args:
        frame: Input frame
        show: Whether to show overlay
    
    Returns:
        Frame with overlay
    """
    if not show:
        return frame
    
    overlay = frame.copy()
    cv.rectangle(overlay, (10, 10), (400, 300), (0, 0, 0), -1)
    frame = cv.addWeighted(frame, 0.7, overlay, 0.3, 0)
    
    y_offset = 30
    line_height = 25
    
    instructions = [
        "GESTURES:",
        "Index only = DRAW",
        "Index+Middle = HOVER",
        "Index+Mid+Ring = ERASE",
        "Index+Pinky = TRANSLATE",
        "",
        "KEYS:",
        "u=Undo, r=Redo",
        "s=Save, l=Load",
        "e=Export, c=Clear",
        "+/- = Brush size",
        "h=Hide help"
    ]
    
    for i, text in enumerate(instructions):
        cv.putText(
            frame,
            text,
            (20, y_offset + i * line_height),
            cv.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1,
            cv.LINE_AA
        )
    
    return frame


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(description=f"{APP_NAME} V-{VERSION}")
    parser.add_argument('--webcam', type=int, default=0, help='Webcam index (default: 0)')
    parser.add_argument('--config', type=str, help='Path to config file')
    parser.add_argument('--no-flip', action='store_true', help='Disable horizontal flip')
    parser.add_argument('--no-instructions', action='store_true', help='Hide startup instructions')
    parser.add_argument('--calibrate', action='store_true', help='Start in calibration mode')
    
    args = parser.parse_args()
    
    if not args.no_instructions:
        print_instructions()
    
    # Load configuration
    config = Config.from_env()
    config.app.webcam_index = args.webcam
    config.app.flip_horizontal = not args.no_flip
    config.app.calibration_mode = args.calibrate
    
    # Initialize webcam
    cap = None
    try:
        cap = cv.VideoCapture(config.app.webcam_index)
        
        if not cap.isOpened():
            print(f"Error: Could not open webcam {config.app.webcam_index}")
            print("Please check that your webcam is connected and not in use by another application.")
            return 1
        
        # Get frame dimensions
        width = int(cap.get(cv.CAP_PROP_FRAME_WIDTH) + 0.5)
        height = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT) + 0.5)
        
        if width <= 0 or height <= 0:
            print("Error: Invalid webcam resolution")
            return 1
        
        print(f"Webcam initialized: {width}x{height}")
    
    except Exception as e:
        print(f"Error initializing webcam: {e}")
        return 1
    
    # Initialize canvas and detector
    try:
        canvas = Canvas(width, height, config)
        detector = HandDetector(config)
    except Exception as e:
        print(f"Error initializing components: {e}")
        if cap:
            cap.release()
        return 1
    
    # Application state
    show_help = config.app.show_instructions
    show_instructions_overlay = True
    saved_drawings_dir = "saved_drawings"
    exports_dir = "exports"
    
    # Create directories
    os.makedirs(saved_drawings_dir, exist_ok=True)
    os.makedirs(exports_dir, exist_ok=True)
    
    print("Application started. Press 'q' or ESC to quit, 'h' for help.")
    
    frame_count = 0
    
    try:
        while True:
            # Read frame
            ret, frame = cap.read()
            
            if not ret or frame is None:
                print("Warning: Failed to read frame from webcam")
                break
            
            # Flip horizontally if enabled
            if config.app.flip_horizontal:
                frame = cv.flip(frame, 1)
            
            # Detect gesture
            try:
                request = detector.determine_gesture(frame)
            except Exception as e:
                print(f"Error detecting gesture: {e}")
                request = {}
            
            gesture = request.get('gesture')
            data = {'idx_finger': request.get('idx_finger', (-1, -1, -1))}
            
            # Process gesture
            if gesture is not None:
                try:
                    idx_finger = request.get('idx_fing_tip', request.get('idx_finger', (-1, -1, -1)))
                    
                    if len(idx_finger) >= 3:
                        _, c, r = idx_finger
                        rows, cols, _ = frame.shape
                        
                        # Validate coordinates
                        if 0 < c < cols and 0 < r < rows:
                            if gesture == "DRAW":
                                canvas.push_point((r, c))
                            
                            elif gesture == "ERASE":
                                canvas.end_line()
                                
                                radius = request.get('idx_mid_radius', 50)
                                mid_fing_tip = request.get('mid_fing_tip', (-1, -1, -1))
                                
                                if len(mid_fing_tip) >= 3:
                                    _, mid_r, mid_c = mid_fing_tip
                                    canvas.erase_mode((mid_r, mid_c), int(radius * 0.5))
                                    
                                    data['mid_fing_tip'] = mid_fing_tip
                                    data['radius'] = radius
                            
                            elif gesture == "HOVER":
                                canvas.end_line()
                            
                            elif gesture == "TRANSLATE":
                                canvas.end_line()
                                
                                idx_position = (r, c)
                                shift = request.get('shift', (0, 0))
                                radius = request.get('idx_pinky_radius', 50)
                                radius = int(radius * 0.8)
                                
                                canvas.translate_mode(idx_position, int(radius * 0.5), shift)
                                data['radius'] = radius
                
                except (KeyError, ValueError, TypeError, IndexError) as e:
                    print(f"Error processing gesture: {e}")
            
            # Draw dashboard
            try:
                frame = canvas.draw_dashboard(frame, gesture or "HOVER", data)
            except Exception as e:
                print(f"Error drawing dashboard: {e}")
            
            # Draw lines
            try:
                frame = canvas.draw_lines(frame)
            except Exception as e:
                print(f"Error drawing lines: {e}")
            
            # Draw help overlay
            if show_instructions_overlay:
                frame = draw_help_overlay(frame, show_help)
            
            # Display frame
            cv.imshow(APP_NAME, frame)
            
            # Handle keyboard input
            key = cv.waitKey(1) & 0xFF
            
            if key == ord('q') or key == 27:  # 'q' or ESC
                break
            elif key == ord('u'):  # Undo
                if canvas.undo():
                    print("Undo")
            elif key == ord('r'):  # Redo
                if canvas.redo():
                    print("Redo")
            elif key == ord('s'):  # Save
                filename = os.path.join(
                    saved_drawings_dir,
                    f"drawing_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                )
                if canvas.save_drawing(filename):
                    print(f"Drawing saved to {filename}")
                else:
                    print("Failed to save drawing")
            elif key == ord('l'):  # Load
                import glob
                files = glob.glob(os.path.join(saved_drawings_dir, "*.json"))
                if files:
                    # Load most recent
                    latest = max(files, key=os.path.getctime)
                    if canvas.load_drawing(latest):
                        print(f"Drawing loaded from {latest}")
                    else:
                        print("Failed to load drawing")
                else:
                    print("No saved drawings found")
            elif key == ord('e'):  # Export
                filename = os.path.join(
                    exports_dir,
                    f"export_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                )
                if canvas.export_image(filename, frame):
                    print(f"Drawing exported to {filename}")
                else:
                    print("Failed to export drawing")
            elif key == ord('+') or key == ord('='):  # Increase brush
                canvas.set_brush_size(canvas.brush_size + 1)
                print(f"Brush size: {canvas.brush_size}")
            elif key == ord('-'):  # Decrease brush
                canvas.set_brush_size(canvas.brush_size - 1)
                print(f"Brush size: {canvas.brush_size}")
            elif key == ord('c'):  # Clear
                canvas._save_state()
                canvas.lines = {}
                canvas.grid = [[None] * len(canvas.grid[0]) for _ in range(len(canvas.grid))]
                canvas.curr_line = None
                print("Canvas cleared")
            elif key == ord('h'):  # Toggle help
                show_help = not show_help
                print(f"Help overlay: {'ON' if show_help else 'OFF'}")
            elif key == ord('i'):  # Toggle instructions
                show_instructions_overlay = not show_instructions_overlay
                print(f"Instructions overlay: {'ON' if show_instructions_overlay else 'OFF'}")
            
            frame_count += 1
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        print("\nCleaning up...")
        try:
            if cap:
                cap.release()
            detector.cleanup()
            cv.destroyAllWindows()
        except Exception as e:
            print(f"Error during cleanup: {e}")
    
    print("Application closed.")
    return 0


if __name__ == '__main__':
    sys.exit(app_main())

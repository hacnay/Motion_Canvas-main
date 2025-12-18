"""
Hand detection and gesture recognition module for Motion Canvas V-2
Uses MediaPipe for hand tracking and custom algorithms for gesture recognition
"""
import cv2 as cv
import mediapipe as mp
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import logging

from motion_canvas.config import Config, GestureConfig
from motion_canvas.utils import vectorize, cosine_angle, euclidean_distance

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HandDetector:
    """
    Hand detection and gesture recognition class.
    
    Features:
    - Hand landmark detection using MediaPipe
    - Multiple gesture recognition modes
    - Configurable thresholds
    - Support for multiple hands
    - Calibration mode
    """
    
    def __init__(self, config: Optional[Config] = None, mode: bool = False, max_hands: int = 1):
        """
        Initialize hand detector.
        
        Args:
            config: Configuration object
            mode: Static image mode (False for video)
            max_hands: Maximum number of hands to detect
        """
        if config is None:
            config = Config()
        
        self.config = config
        self.gesture_config: GestureConfig = config.gesture
        
        # Override with provided parameters or config
        self.max_hands = max_hands if max_hands > 0 else self.gesture_config.max_hands
        self.mode = mode if not self.gesture_config.static_image_mode else True
        
        try:
            self.hands = mp.solutions.hands.Hands(
                static_image_mode=self.mode,
                max_num_hands=self.max_hands,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            self.drawing = mp.solutions.drawing_utils
        except Exception as e:
            logger.error(f"Failed to initialize MediaPipe Hands: {e}")
            raise
        
        # Previous position for translation tracking
        self.prev_position: Optional[Tuple[int, int]] = None
        
        # Calibration data
        self.calibration_data: Dict[str, float] = {}
        self.calibration_mode: bool = False
    
    def detect_hands(self, img: np.ndarray, draw: bool = True) -> np.ndarray:
        """
        Detect hands in image and optionally draw landmarks.
        
        Args:
            img: Input image (BGR format)
            draw: Whether to draw hand landmarks
        
        Returns:
            Image with optional annotations
        """
        if img is None or img.size == 0:
            logger.warning("Empty or invalid image provided")
            return img
        
        try:
            # Convert BGR to RGB
            img_rgb = cv.cvtColor(img, cv.COLOR_BGR2RGB)
            img_rgb.flags.writeable = False
            
            # Process image
            self.results = self.hands.process(img_rgb)
            
            # Draw landmarks if requested
            if self.results.multi_hand_landmarks and draw:
                img_rgb.flags.writeable = True
                img_bgr = cv.cvtColor(img_rgb, cv.COLOR_RGB2BGR)
                
                for hand_landmark in self.results.multi_hand_landmarks:
                    self.drawing.draw_landmarks(
                        img_bgr,
                        hand_landmark,
                        mp.solutions.hands.HAND_CONNECTIONS,
                        self.drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                        self.drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
                    )
                return img_bgr
            
            return img
            
        except Exception as e:
            logger.error(f"Error detecting hands: {e}")
            return img
    
    def detect_landmarks(self, shape: Tuple[int, ...]) -> List[List[int]]:
        """
        Extract hand landmarks from detected hands.
        
        Args:
            shape: Image shape tuple (height, width, channels)
        
        Returns:
            List of landmarks, each as [index, x, y]
        """
        landmarks = []
        
        if not hasattr(self, 'results') or self.results is None:
            return landmarks
        
        try:
            if self.results.multi_hand_landmarks:
                # Process first hand (or all hands if multi-hand support)
                for hand_idx, hand_landmark in enumerate(self.results.multi_hand_landmarks):
                    if hand_idx >= self.max_hands:
                        break
                    
                    hand_landmarks = []
                    height, width = shape[0], shape[1]
                    
                    for idx, landmark in enumerate(hand_landmark.landmark):
                        x = int(landmark.x * width)
                        y = int(landmark.y * height)
                        hand_landmarks.append([idx, x, y])
                    
                    landmarks.extend(hand_landmarks)
                    # For now, only process first hand
                    break
        
        except Exception as e:
            logger.error(f"Error detecting landmarks: {e}")
        
        return landmarks
    
    def detect_gesture(
        self,
        landmarks: List[List[int]],
        threshold: Optional[float] = None,
        debug: bool = False
    ) -> str:
        """
        Detect gesture from hand landmarks.
        
        Gestures:
        - DRAW: Index finger extended, others tucked
        - HOVER: Index and middle fingers extended
        - ERASE: Index, middle, ring fingers extended
        - TRANSLATE: Index and pinky fingers extended
        
        Args:
            landmarks: List of landmark points
            threshold: Gesture detection threshold (uses config if None)
            debug: Return debug value instead of gesture
        
        Returns:
            Gesture name string
        """
        if len(landmarks) < 21:
            return "HOVER"
        
        # Use calibrated threshold if available
        if threshold is None:
            threshold = self.calibration_data.get('threshold', self.gesture_config.draw_threshold)
        
        try:
            # Calculate vectors
            palm_index_vector = vectorize(landmarks[0], landmarks[5])
            palm_mid_vector = vectorize(landmarks[0], landmarks[9])
            palm_ring_vector = vectorize(landmarks[0], landmarks[13])
            palm_pinky_vector = vectorize(landmarks[0], landmarks[17])
            
            index_vector = vectorize(landmarks[6], landmarks[8])
            middle_vector = vectorize(landmarks[10], landmarks[12])
            ring_vector = vectorize(landmarks[14], landmarks[16])
            pinky_vector = vectorize(landmarks[18], landmarks[20])
            
            # Calculate angles
            index_angle = cosine_angle(palm_index_vector, index_vector)
            middle_angle = cosine_angle(palm_mid_vector, middle_vector)
            ring_angle = cosine_angle(index_vector, ring_vector)
            pinky_angle = cosine_angle(palm_pinky_vector, pinky_vector)
            index_middle_angle = cosine_angle(index_vector, middle_vector)
            index_ring_angle = cosine_angle(index_vector, ring_vector)
            index_pinky_angle = cosine_angle(index_vector, pinky_vector)
            
            if debug:
                return str(index_angle)
            
            # DRAW: Index extended, others tucked
            if (index_angle > threshold and
                index_middle_angle < 0 and
                index_ring_angle < 0 and
                index_pinky_angle < 0):
                return "DRAW"
            
            # HOVER: Index and middle extended
            if (index_angle > threshold and
                middle_angle > threshold and
                index_ring_angle < 0 and
                index_pinky_angle < 0):
                return "HOVER"
            
            # ERASE: Index, middle, ring extended
            if (index_angle > threshold and
                index_middle_angle > self.gesture_config.erase_threshold and
                index_ring_angle > self.gesture_config.erase_threshold and
                pinky_angle < 0):
                return "ERASE"
            
            # TRANSLATE: Index and pinky extended
            if (index_angle > threshold and
                pinky_angle > threshold and
                index_middle_angle < 0 and
                index_ring_angle < 0):
                return "TRANSLATE"
            
            return "HOVER"
        
        except (IndexError, ValueError, TypeError) as e:
            logger.error(f"Error detecting gesture: {e}")
            return "HOVER"
    
    def determine_gesture(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        Complete gesture determination pipeline.
        
        Args:
            frame: Input frame
        
        Returns:
            Dictionary with gesture information
        """
        result = {}
        
        try:
            # Detect hands
            frame = self.detect_hands(frame, draw=False)
            
            # Get landmarks
            landmark_list = self.detect_landmarks(frame.shape)
            
            if len(landmark_list) == 0:
                return result
            
            # Detect gesture
            gesture = self.detect_gesture(landmark_list)
            result['gesture'] = gesture
            
            # Extract finger positions
            if len(landmark_list) >= 21:
                idx_finger = landmark_list[8]  # Index finger tip
                mid_finger = landmark_list[12]  # Middle finger tip
                pinky_finger = landmark_list[20]  # Pinky finger tip
                
                result['idx_fing_tip'] = idx_finger
                result['idx_finger'] = idx_finger  # For compatibility
                
                # Calculate distances and additional data based on gesture
                if gesture == "ERASE":
                    distance = euclidean_distance(idx_finger[1:], mid_finger[1:])
                    result['mid_fing_tip'] = mid_finger
                    result['idx_mid_radius'] = distance
                    result['radius'] = distance
                
                elif gesture == "TRANSLATE":
                    distance = euclidean_distance(idx_finger[1:], pinky_finger[1:])
                    result['idx_pinky_radius'] = distance
                    result['radius'] = distance
                    
                    # Calculate shift from previous position
                    _, c, r = idx_finger
                    
                    if self.prev_position is None:
                        self.prev_position = (r, c)
                    
                    shift = (r - self.prev_position[0], c - self.prev_position[1])
                    result['shift'] = shift
                    
                    # Update previous position
                    self.prev_position = (r, c)
                else:
                    # Update previous position for other gestures too
                    _, c, r = idx_finger
                    self.prev_position = (r, c)
        
        except Exception as e:
            logger.error(f"Error in determine_gesture: {e}")
        
        return result
    
    def calibrate(self, landmarks_list: List[List[List[int]]], target_gestures: List[str]) -> bool:
        """
        Calibrate gesture thresholds based on user's hand.
        
        Args:
            landmarks_list: List of landmark lists for each calibration sample
            target_gestures: Expected gestures for each sample
        
        Returns:
            True if calibration successful
        """
        try:
            # Simple calibration: adjust thresholds based on samples
            # This is a basic implementation - can be enhanced
            thresholds = []
            
            for landmarks, target in zip(landmarks_list, target_gestures):
                if len(landmarks) < 21:
                    continue
                
                # Calculate angles for this sample
                palm_index_vector = vectorize(landmarks[0], landmarks[5])
                index_vector = vectorize(landmarks[6], landmarks[8])
                angle = cosine_angle(palm_index_vector, index_vector)
                
                if target == "DRAW" and angle > 0:
                    thresholds.append(angle * 0.9)  # Use 90% of detected angle
            
            if thresholds:
                self.calibration_data['threshold'] = min(thresholds)
                logger.info(f"Calibration complete: threshold = {self.calibration_data['threshold']}")
                return True
            
            return False
        
        except Exception as e:
            logger.error(f"Calibration error: {e}")
            return False
    
    def set_calibration_mode(self, enabled: bool) -> None:
        """Enable or disable calibration mode."""
        self.calibration_mode = enabled
    
    def cleanup(self) -> None:
        """Clean up resources."""
        try:
            if hasattr(self, 'hands'):
                self.hands.close()
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

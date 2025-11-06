"""
Person Counter - Main Script
Runs on Raspberry Pi 4 to detect and count people using camera and AI.
Sends count data to VPS server periodically.
"""

import cv2
import numpy as np
import time
from datetime import datetime
from ultralytics import YOLO
from config import Config
from vps_sender import VPSSender


class PersonCounter:
    """Main class for person counting system."""
    
    def __init__(self):
        """Initialize person counter with camera and model."""
        print("Initializing Person Counter...")
        
        # Initialize VPS sender
        self.vps_sender = VPSSender()
        
        # Initialize camera
        self.camera = self._initialize_camera()
        
        # Load YOLO model for person detection
        print("Loading YOLO model...")
        self.model = YOLO('yolov8n.pt')  # Nano version for Raspberry Pi
        
        # Tracking variables
        self.person_count = 0
        self.last_update_time = time.time()
        self.frame_count = 0
        self.fps = 0
        
        print("✓ Person Counter initialized successfully!")
        if Config.DEBUG:
            Config.print_config()
    
    def _initialize_camera(self):
        """Initialize camera based on configuration."""
        camera_source = Config.CAMERA_SOURCE
        
        print(f"Initializing camera: {camera_source}")
        
        # Handle different camera sources
        if camera_source == 'picamera':
            # Raspberry Pi Camera Module
            try:
                from picamera2 import Picamera2
                camera = Picamera2()
                camera_config = camera.create_preview_configuration(
                    main={"size": (Config.CAMERA_WIDTH, Config.CAMERA_HEIGHT)}
                )
                camera.configure(camera_config)
                camera.start()
                print("✓ Pi Camera initialized")
                return camera
            except ImportError:
                print("✗ picamera2 not installed. Install with: pip install picamera2")
                exit(1)
        
        elif camera_source.startswith('rtsp://') or camera_source.startswith('http://'):
            # IP Camera
            camera = cv2.VideoCapture(camera_source)
        else:
            # USB Camera (0, 1, 2, etc.)
            try:
                camera_index = int(camera_source)
                camera = cv2.VideoCapture(camera_index)
            except ValueError:
                print(f"✗ Invalid camera source: {camera_source}")
                exit(1)
        
        # Set camera properties for USB/IP cameras
        if isinstance(camera, cv2.VideoCapture):
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, Config.CAMERA_WIDTH)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.CAMERA_HEIGHT)
            camera.set(cv2.CAP_PROP_FPS, Config.CAMERA_FPS)
            
            if not camera.isOpened():
                print(f"✗ Failed to open camera: {camera_source}")
                exit(1)
            
            print("✓ Camera initialized")
        
        return camera
    
    def _read_frame(self):
        """Read frame from camera based on type."""
        if hasattr(self.camera, 'capture_array'):
            # Pi Camera
            frame = self.camera.capture_array()
            return True, cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        else:
            # USB/IP Camera
            return self.camera.read()
    
    def detect_persons(self, frame):
        """
        Detect persons in frame using YOLO.
        
        Args:
            frame: Input image frame
            
        Returns:
            Tuple of (annotated_frame, person_count, detections)
        """
        # Run YOLO inference
        results = self.model(frame, conf=Config.CONFIDENCE_THRESHOLD, classes=[0], verbose=False)
        # class 0 is 'person' in COCO dataset
        
        # Get detections
        detections = []
        person_count = 0
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                # Get box coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = box.conf[0].cpu().numpy()
                
                detections.append({
                    'bbox': [int(x1), int(y1), int(x2), int(y2)],
                    'confidence': float(confidence)
                })
                person_count += 1
                
                # Draw bounding box
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                
                # Draw label
                label = f"Person {confidence:.2f}"
                cv2.putText(frame, label, (int(x1), int(y1) - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        return frame, person_count, detections
    
    def draw_info(self, frame):
        """Draw information overlay on frame."""
        # Background for text
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (300, 120), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Text information
        info_text = [
            f"Count: {self.person_count}",
            f"FPS: {self.fps:.1f}",
            f"Location: {Config.LOCATION}",
            f"Device: {Config.DEVICE_ID}",
        ]
        
        y_offset = 30
        for text in info_text:
            cv2.putText(frame, text, (20, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            y_offset += 25
        
        return frame
    
    def run(self):
        """Main loop for person counting."""
        print("\n" + "=" * 50)
        print("Starting Person Counter")
        print("Press 'q' to quit, 's' to send data manually")
        print("=" * 50 + "\n")
        
        frame_time = time.time()
        
        try:
            while True:
                # Read frame
                ret, frame = self._read_frame()
                if not ret:
                    print("✗ Failed to read frame from camera")
                    break
                
                # Detect persons
                annotated_frame, count, detections = self.detect_persons(frame)
                self.person_count = count
                
                # Calculate FPS
                self.frame_count += 1
                current_time = time.time()
                elapsed = current_time - frame_time
                if elapsed > 1.0:
                    self.fps = self.frame_count / elapsed
                    self.frame_count = 0
                    frame_time = current_time
                
                # Draw info overlay
                annotated_frame = self.draw_info(annotated_frame)
                
                # Show frame
                cv2.imshow('Person Counter', annotated_frame)
                
                # Send data to VPS at intervals
                if current_time - self.last_update_time >= Config.UPDATE_INTERVAL:
                    additional_data = {
                        'fps': round(self.fps, 2),
                        'detections': len(detections)
                    }
                    
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Sending count: {self.person_count}")
                    self.vps_sender.send_with_retry(self.person_count, additional_data)
                    self.last_update_time = current_time
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("\nQuitting...")
                    break
                elif key == ord('s'):
                    print("\nManual send triggered")
                    self.vps_sender.send_with_retry(self.person_count)
                
        except KeyboardInterrupt:
            print("\n\nInterrupted by user")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources."""
        print("\nCleaning up...")
        
        if hasattr(self.camera, 'stop'):
            self.camera.stop()
        elif isinstance(self.camera, cv2.VideoCapture):
            self.camera.release()
        
        cv2.destroyAllWindows()
        print("✓ Resources released")


def main():
    """Main entry point."""
    try:
        counter = PersonCounter()
        counter.run()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

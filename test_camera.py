"""
Camera Test Script
Simple script to test camera connection and view live stream.
Use this before running the full person counter.
"""

import cv2
import sys

def list_available_cameras():
    """Find all available camera devices."""
    print("\nSearching for available cameras...")
    available = []
    
    for i in range(10):  # Check first 10 camera indices
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                available.append(i)
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                print(f"✓ Camera {i}: {width}x{height}")
            cap.release()
    
    if not available:
        print("✗ No cameras found!")
    
    return available

def test_camera(camera_index=0):
    """Test camera and show live stream."""
    print(f"\nOpening camera {camera_index}...")
    
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f"✗ Failed to open camera {camera_index}")
        return False
    
    # Set camera properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    print("✓ Camera opened successfully!")
    print("\nShowing live stream...")
    print("Press 'q' to quit")
    print("Press 's' to save a screenshot")
    print("-" * 50)
    
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("✗ Failed to read frame")
                break
            
            frame_count += 1
            
            # Add text overlay
            cv2.putText(frame, f"Camera Test - Frame {frame_count}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (0, 255, 0), 2)
            
            cv2.putText(frame, "Press 'q' to quit, 's' to screenshot", 
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (255, 255, 255), 1)
            
            # Show frame
            cv2.imshow('Camera Test', frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print("\nQuitting...")
                break
            elif key == ord('s'):
                filename = f"screenshot_{frame_count}.jpg"
                cv2.imwrite(filename, frame)
                print(f"✓ Screenshot saved: {filename}")
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("✓ Camera released")
    
    return True

def main():
    print("=" * 50)
    print("Camera Test Script")
    print("=" * 50)
    
    # List available cameras
    cameras = list_available_cameras()
    
    if not cameras:
        print("\nTroubleshooting:")
        print("1. Make sure camera is connected")
        print("2. Check camera permissions:")
        print("   sudo usermod -a -G video $USER")
        print("3. List devices:")
        print("   v4l2-ctl --list-devices")
        return 1
    
    # Select camera
    if len(sys.argv) > 1:
        camera_index = int(sys.argv[1])
    else:
        camera_index = cameras[0]
    
    # Test camera
    test_camera(camera_index)
    
    print("\n" + "=" * 50)
    print("Next step: Run the full person counter:")
    print("  python person_counter.py")
    print("=" * 50)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

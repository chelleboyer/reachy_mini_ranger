#!/usr/bin/env python3
"""Debug automatic recognition - see what's happening in the camera worker."""

import time
from pathlib import Path

from reachy_mini import ReachyMini
from reachy_mini_conversation_app.camera_worker import CameraWorker
from reachy_mini_conversation_app.memory import FaceMemoryManager


def main():
    print("\n🔍 Debug Automatic Recognition\n")
    
    # Check database
    db_path = Path("faces.json")
    if not db_path.exists():
        print("✗ No faces.json - run quick_test_recognition.py first")
        return 1
    
    face_memory = FaceMemoryManager(db_path=db_path)
    people = face_memory.get_all_people()
    print(f"✓ Database has {len(people)} person(s)")
    for p in people:
        print(f"  - {p.name}")
    
    # Connect
    print("\n🔌 Connecting to robot...")
    reachy = ReachyMini()
    
    # Check if head tracker is available
    print("\n🎯 Checking head tracker...")
    try:
        from reachy_mini_conversation_app.vision.yolo_head_tracker import HeadTracker
        head_tracker = HeadTracker()
        print("✓ YOLO head tracker loaded")
    except Exception as e:
        print(f"⚠ No head tracker: {e}")
        print("   Recognition requires face detection!")
        print("   Install: pip install '.[yolo_vision]'")
        head_tracker = None
    
    # Start camera worker WITH head tracker
    print("\n📹 Starting camera worker...")
    camera_worker = CameraWorker(
        reachy_mini=reachy,
        head_tracker=head_tracker,
        face_memory=face_memory,
        recognition_enabled=True
    )
    camera_worker.start()
    time.sleep(1)
    
    print("\n" + "="*60)
    print("Monitoring for 30 seconds...")
    print("Stand in front of camera!")
    print("="*60 + "\n")
    
    start_time = time.time()
    
    while time.time() - start_time < 30:
        # Check frame
        frame = camera_worker.get_latest_frame()
        
        # Check tracking state
        is_tracking = camera_worker.is_head_tracking_enabled
        
        # Check if face detected by tracker
        face_detected = False
        if head_tracker and frame is not None:
            eye_center, _ = head_tracker.get_head_position(frame)
            face_detected = eye_center is not None
        
        # Check recognition state
        recognition = camera_worker.get_current_recognition()
        
        # Print status
        status = []
        status.append(f"Frame: {'✓' if frame is not None else '✗'}")
        status.append(f"Tracking: {'✓' if is_tracking else '✗'}")
        status.append(f"Face: {'✓' if face_detected else '✗'}")
        
        if recognition:
            status.append(f"Recognition: ✨ {recognition['name']}")
        else:
            status.append(f"Recognition: ✗")
        
        print(" | ".join(status))
        
        time.sleep(1)
    
    camera_worker.stop()
    
    print("\n✓ Debug complete")
    return 0


if __name__ == "__main__":
    exit(main())

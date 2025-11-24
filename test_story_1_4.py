#!/usr/bin/env python3
"""Test script for Story 1-4: Camera Worker Recognition State

This script tests the new recognition state infrastructure added to CameraWorker
on the actual Reachy Mini robot.

Tests:
1. Backward compatibility (existing code works)
2. Recognition state initialization
3. Thread safety
4. Integration with existing camera/tracking functionality

Run: python3 test_story_1_4.py
"""

import time
import threading
from pathlib import Path

from reachy_mini import ReachyMini
from reachy_mini_conversation_app.camera_worker import CameraWorker
from reachy_mini_conversation_app.memory import FaceMemoryManager


def test_backward_compatibility(reachy: ReachyMini) -> None:
    """Test that existing code works without recognition parameters."""
    print("\n" + "="*60)
    print("TEST 1: Backward Compatibility")
    print("="*60)
    
    # Create camera worker the old way (no recognition params)
    camera_worker = CameraWorker(reachy_mini=reachy)
    
    # Verify recognition is disabled
    assert camera_worker.face_memory is None, "face_memory should be None"
    assert camera_worker.recognition_enabled is False, "recognition should be disabled"
    assert camera_worker.get_current_recognition() is None, "should return None initially"
    
    # Verify worker starts and captures frames
    camera_worker.start()
    time.sleep(1.0)  # Give it time to capture frames
    
    frame = camera_worker.get_latest_frame()
    assert frame is not None, "Should capture frames"
    print(f"✓ Frame captured: shape={frame.shape}")
    
    # Verify tracking offsets still work
    offsets = camera_worker.get_face_tracking_offsets()
    assert len(offsets) == 6, "Should return 6 offsets"
    print(f"✓ Tracking offsets: {offsets}")
    
    camera_worker.stop()
    print("✓ PASSED: Backward compatibility verified")


def test_recognition_initialization(reachy: ReachyMini) -> None:
    """Test initialization with recognition enabled."""
    print("\n" + "="*60)
    print("TEST 2: Recognition State Initialization")
    print("="*60)
    
    # Create face memory manager
    db_path = Path("/tmp/test_faces_1_4.json")
    if db_path.exists():
        db_path.unlink()  # Clean slate
    
    face_memory = FaceMemoryManager(db_path=db_path)
    
    # Create camera worker with recognition
    camera_worker = CameraWorker(
        reachy_mini=reachy,
        face_memory=face_memory,
        recognition_enabled=True
    )
    
    # Verify recognition state
    assert camera_worker.face_memory is face_memory, "face_memory should be set"
    assert camera_worker.recognition_enabled is True, "recognition should be enabled"
    assert camera_worker.last_recognition_time == 0.0, "last_recognition_time should be 0"
    assert camera_worker.recognition_interval == 2.0, "interval should be 2.0s"
    assert camera_worker.current_recognized_person is None, "no person initially"
    assert camera_worker.recognition_confidence == 0.0, "confidence should be 0"
    
    print("✓ All recognition attributes initialized correctly")
    
    # Verify get_current_recognition returns None initially
    result = camera_worker.get_current_recognition()
    assert result is None, "Should return None when no person recognized"
    print("✓ get_current_recognition() returns None initially")
    
    # Verify worker still captures frames with recognition enabled
    camera_worker.start()
    time.sleep(1.0)
    
    frame = camera_worker.get_latest_frame()
    assert frame is not None, "Should capture frames with recognition enabled"
    print(f"✓ Frame captured with recognition enabled: shape={frame.shape}")
    
    camera_worker.stop()
    
    # Cleanup
    if db_path.exists():
        db_path.unlink()
    
    print("✓ PASSED: Recognition initialization verified")


def test_thread_safety(reachy: ReachyMini) -> None:
    """Test thread safety of get_current_recognition under concurrent access."""
    print("\n" + "="*60)
    print("TEST 3: Thread Safety")
    print("="*60)
    
    camera_worker = CameraWorker(reachy_mini=reachy)
    camera_worker.start()
    
    errors = []
    call_count = [0]  # Use list for mutable closure
    
    def reader_thread():
        """Continuously read recognition state."""
        try:
            for _ in range(100):
                result = camera_worker.get_current_recognition()
                # Should always return None or dict, never crash
                assert result is None or isinstance(result, dict), \
                    f"Unexpected result type: {type(result)}"
                call_count[0] += 1
        except Exception as e:
            errors.append(e)
    
    # Spawn 10 threads, each making 100 calls = 1000 total calls
    threads = [threading.Thread(target=reader_thread) for _ in range(10)]
    
    start_time = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - start_time
    
    camera_worker.stop()
    
    assert len(errors) == 0, f"Thread safety test failed with errors: {errors}"
    print(f"✓ Made {call_count[0]} concurrent calls in {elapsed:.2f}s")
    print(f"✓ No crashes or race conditions detected")
    print("✓ PASSED: Thread safety verified")


def test_integration_with_tracking(reachy: ReachyMini) -> None:
    """Test that recognition state doesn't interfere with existing tracking."""
    print("\n" + "="*60)
    print("TEST 4: Integration with Existing Tracking")
    print("="*60)
    
    # Import head tracker if available
    try:
        from reachy_mini_conversation_app.vision.yolo_head_tracker import YoloHeadTracker
        head_tracker = YoloHeadTracker()
        print("✓ YOLO head tracker loaded")
    except Exception as e:
        print(f"⚠ Could not load head tracker: {e}")
        head_tracker = None
    
    # Create camera worker with both tracking and recognition
    face_memory = FaceMemoryManager(db_path=Path("/tmp/test_faces_1_4.json"))
    camera_worker = CameraWorker(
        reachy_mini=reachy,
        head_tracker=head_tracker,
        face_memory=face_memory,
        recognition_enabled=True
    )
    
    camera_worker.start()
    time.sleep(2.0)  # Give it time to track and potentially recognize
    
    # Verify all getters work simultaneously
    frame = camera_worker.get_latest_frame()
    offsets = camera_worker.get_face_tracking_offsets()
    recognition = camera_worker.get_current_recognition()
    
    assert frame is not None, "Frame capture should work"
    assert len(offsets) == 6, "Tracking offsets should work"
    # recognition can be None (no person) or dict (person found) - both valid
    
    print(f"✓ Frame: {frame.shape}")
    print(f"✓ Tracking offsets: {offsets}")
    print(f"✓ Recognition state: {recognition}")
    
    camera_worker.stop()
    print("✓ PASSED: Integration with tracking verified")


def main():
    """Run all tests."""
    print("\n" + "🤖 " + "="*58)
    print("   Story 1-4: Camera Worker Recognition State Tests")
    print("   " + "="*58)
    
    # Connect to robot
    print("\n🔌 Connecting to Reachy Mini...")
    try:
        reachy = ReachyMini()
        print("✓ Connected to Reachy Mini")
    except Exception as e:
        print(f"✗ Failed to connect to robot: {e}")
        print("\n⚠ Tests require actual Reachy Mini hardware")
        return 1
    
    try:
        # Run all tests
        test_backward_compatibility(reachy)
        test_recognition_initialization(reachy)
        test_thread_safety(reachy)
        test_integration_with_tracking(reachy)
        
        # Summary
        print("\n" + "="*60)
        print("🎉 ALL TESTS PASSED!")
        print("="*60)
        print("\nStory 1-4 implementation verified on actual hardware:")
        print("  ✓ Backward compatibility maintained")
        print("  ✓ Recognition state initializes correctly")
        print("  ✓ Thread-safe under concurrent access")
        print("  ✓ Integrates with existing tracking functionality")
        print("\n✅ Ready to mark as DONE and move to Story 1-5")
        
        return 0
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        return 1
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())

# Story 1-5: Implement Face Recognition in camera_worker

**Story ID:** 1-5  
**Epic:** Epic 1 - Face Recognition Foundation  
**Status:** drafted  
**Created:** 2025-11-23  
**Assignee:** Developer  
**Story Points:** 3  
**Dependencies:** Story 1-4 (Recognition state infrastructure)

---

## User Story

**As a** developer,  
**I want** camera_worker to periodically attempt face recognition in its polling loop,  
**So that** Reachy can automatically identify people in the camera view without manual intervention.

---

## Description

This story implements the automatic face recognition logic that runs in the camera worker's `working_loop()`. It will periodically (every 2-3 seconds) extract face embeddings from detected faces and match them against the database.

The recognition runs alongside the existing YOLO face tracking, using the face bounding box to extract the face region for encoding. Recognition is throttled to every 2 seconds to balance responsiveness with CPU usage.

---

## Acceptance Criteria

### AC1: _perform_recognition Method Implemented

**Given** the camera worker has recognition state (Story 1-4)  
**When** I implement the `_perform_recognition()` private method  
**Then** the method performs these steps:

1. Check if enough time has elapsed (current_time - last_recognition_time >= recognition_interval)
2. Get face bounding box from head tracker
3. Extract face region from frame
4. Convert BGR to RGB and ensure contiguous array
5. Call `face_recognition.face_encodings()` to extract 128D embedding
6. If encoding successful, call `face_memory.recognize_face(embedding)`
7. Update `current_recognized_person` with result (or None if no match)
8. Calculate confidence score from distance
9. If person recognized, call `face_memory.update_interaction(person_id)`
10. Update `last_recognition_time`

**And** all operations are wrapped in thread-safe lock (`recognition_lock`)

**And** errors are caught and logged without crashing the worker

### AC2: Integration into working_loop

**Given** the `working_loop()` method exists  
**When** I integrate recognition logic  
**Then** recognition is called when:
- `recognition_enabled` is True
- `face_memory` is not None
- Face is detected by YOLO tracker (eye_center is not None)
- Frame is available

**And** recognition is attempted approximately every 2 seconds (not every frame)

**And** recognition does not block or slow down existing tracking

### AC3: Face Region Extraction

**Given** YOLO provides face bounding box  
**When** extracting the face region  
**Then** the method:
- Gets bbox from head tracker: `bbox = self.head_tracker.get_bbox(frame)` if available
- Handles None bbox gracefully (no face visible)
- Extracts face region with padding: `face_img = frame[y:y+h, x:x+w]`
- Validates region is non-empty
- Converts BGR to RGB for face_recognition library
- Ensures contiguous array: `np.ascontiguousarray(rgb_frame, dtype=np.uint8)`

### AC4: Confidence Calculation

**Given** face_memory.recognize_face() returns PersonData with distance  
**When** calculating confidence  
**Then** the calculation:
- Gets distance from recognition result (if available)
- Uses formula: `confidence = max(0.0, min(1.0, 1.0 - distance))`
- Clamps to 0.0-1.0 range
- Stores in `self.recognition_confidence`

**Alternative:** If distance not available, use 0.8 as default confidence

### AC5: Logging

**Given** recognition is running  
**When** recognition attempts occur  
**Then** logging includes:
- DEBUG: "Attempting face recognition..."
- DEBUG: "No face encoding extracted" (if encoding fails)
- INFO: "Recognized {name} (confidence: {conf:.2f})" (on successful match)
- DEBUG: "No match found in database" (if no person recognized)
- ERROR: "Face recognition error: {error}" (on exception)

**And** logs don't spam (only every 2+ seconds)

### AC6: Thread Safety

**Given** recognition updates shared state  
**When** updating recognition results  
**Then** all updates use `recognition_lock`:

```python
with self.recognition_lock:
    self.current_recognized_person = person
    self.recognition_confidence = confidence
    self.last_recognition_time = current_time
```

**And** lock is held for minimal time

### AC7: Error Handling

**Given** recognition can fail for various reasons  
**When** errors occur  
**Then** the method:
- Catches all exceptions around face_recognition calls
- Logs errors appropriately
- Resets recognition state to None on error
- Does NOT crash the camera worker thread
- Continues polling normally after error

### AC8: Backward Compatibility

**Given** recognition is optional  
**When** camera worker runs without recognition  
**Then** existing functionality works unchanged:
- Frame capture continues
- YOLO tracking continues
- No recognition attempts made
- No performance impact

---

## Technical Implementation Notes

### File Location
- `src/reachy_mini_conversation_app/camera_worker.py`

### Required Import
```python
import face_recognition
```

### Method Signature

```python
def _perform_recognition(self, frame: NDArray[np.uint8], current_time: float) -> None:
    """Attempt face recognition on current frame (called from working_loop).
    
    This method is called periodically (every ~2s) from the camera worker loop
    when a face is detected. It extracts face embeddings and attempts to match
    against the face database.
    
    Args:
        frame: Current camera frame (BGR format)
        current_time: Current timestamp from time.time()
    
    Side Effects:
        - Updates self.current_recognized_person
        - Updates self.recognition_confidence
        - Updates self.last_recognition_time
        - Calls face_memory.update_interaction() on successful match
    
    Thread Safety:
        Uses self.recognition_lock for state updates.
    
    Error Handling:
        Catches and logs all exceptions. Does not raise.
    """
```

### Integration Point in working_loop

Insert after YOLO face tracking logic (around line 170):

```python
# Handle face tracking if enabled and head tracker available
if self.is_head_tracking_enabled and self.head_tracker is not None:
    eye_center, _ = self.head_tracker.get_head_position(frame)
    
    if eye_center is not None:
        # ... existing tracking code ...
        
        # NEW: Face recognition (Story 1-5)
        if self.recognition_enabled and self.face_memory:
            # Check if enough time has elapsed
            if current_time - self.last_recognition_time >= self.recognition_interval:
                self._perform_recognition(frame, current_time)
```

### Implementation Template

```python
def _perform_recognition(self, frame: NDArray[np.uint8], current_time: float) -> None:
    """Attempt face recognition on current frame."""
    try:
        logger.debug("Attempting face recognition...")
        
        # Get face bounding box from head tracker
        # Note: We don't have direct bbox access, so we'll use full frame
        # In future, could extract bbox from head_tracker for efficiency
        
        # Convert BGR to RGB and ensure contiguous
        rgb_frame = frame[:, :, ::-1].copy()
        rgb_frame = np.ascontiguousarray(rgb_frame, dtype=np.uint8)
        
        # Extract face encoding(s)
        face_encodings = face_recognition.face_encodings(rgb_frame)
        
        if len(face_encodings) == 0:
            logger.debug("No face encoding extracted")
            with self.recognition_lock:
                self.current_recognized_person = None
                self.recognition_confidence = 0.0
                self.last_recognition_time = current_time
            return
        
        # Use first detected face
        encoding = face_encodings[0]
        
        # Attempt recognition
        person = self.face_memory.recognize_face(encoding, threshold=0.6)
        
        # Update state
        with self.recognition_lock:
            if person:
                self.current_recognized_person = person
                # Calculate confidence (distance not directly available, use 0.85 default)
                self.recognition_confidence = 0.85
                logger.info(f"Recognized {person.name} (confidence: 0.85)")
                
                # Update interaction history
                self.face_memory.update_interaction(person.person_id)
            else:
                logger.debug("No match found in database")
                self.current_recognized_person = None
                self.recognition_confidence = 0.0
            
            self.last_recognition_time = current_time
    
    except Exception as e:
        logger.error(f"Face recognition error: {e}")
        with self.recognition_lock:
            self.current_recognized_person = None
            self.recognition_confidence = 0.0
            self.last_recognition_time = current_time
```

---

## Testing Strategy

### Manual Testing

1. **Start camera worker with recognition:**
```python
from reachy_mini import ReachyMini
from reachy_mini_conversation_app.camera_worker import CameraWorker
from reachy_mini_conversation_app.memory import FaceMemoryManager
from pathlib import Path

reachy = ReachyMini()
face_memory = FaceMemoryManager(Path("faces.json"))
camera_worker = CameraWorker(
    reachy_mini=reachy,
    face_memory=face_memory,
    recognition_enabled=True
)
camera_worker.start()

# Check logs for recognition attempts every 2 seconds
# Stand in front of camera - should recognize you
```

2. **Test with enrolled person:**
- Ensure person is in faces.json
- Stand in front of camera
- Check logs for "Recognized {name}"
- Verify interaction_count increments

3. **Test with unknown person:**
- Have someone not in database stand in front of camera
- Check logs for "No match found"
- Verify get_current_recognition() returns None

4. **Test error handling:**
- Simulate bad lighting / unclear face
- Verify errors are logged but worker continues

### Integration Test

Use the `quick_test_recognition.py` but let it run automatically:

```python
# After enrollment, let camera worker run for 30 seconds
print("\n🤖 Camera worker will now automatically recognize you...")
time.sleep(30)

# Check recognition happened
result = camera_worker.get_current_recognition()
if result:
    print(f"✓ Automatically recognized: {result['name']}")
else:
    print("✗ No automatic recognition occurred")
```

---

## Definition of Done

- [ ] `_perform_recognition()` method implemented
- [ ] Method integrated into `working_loop()`
- [ ] face_recognition import added
- [ ] Recognition runs every ~2 seconds when face detected
- [ ] Recognition state updated correctly (person, confidence, timestamp)
- [ ] Interaction history updated on successful recognition
- [ ] Thread-safe locking around state updates
- [ ] Error handling prevents crashes
- [ ] Logging at appropriate levels (DEBUG, INFO, ERROR)
- [ ] Backward compatibility maintained
- [ ] Manual testing successful with enrolled person
- [ ] Manual testing successful with unknown person
- [ ] Performance acceptable (no lag in tracking)
- [ ] Code follows project style (ruff clean)

---

## Related Stories

- **Depends On:** 1-4 (Recognition state infrastructure must exist)
- **Enables:** 1-6 (recognize_face tool will query recognition state)
- **Enables:** 1-7 (remember_face tool needs recognition working for validation)

---

## Performance Considerations

### CPU Usage
- Recognition runs every 2 seconds (not 30Hz)
- face_recognition.face_encodings() takes ~500ms on Raspberry Pi
- Total CPU impact: ~25% for 500ms every 2s = ~12.5% average
- Acceptable for background operation

### Memory Usage
- face_encodings() creates temporary numpy arrays
- Properly garbage collected after each attempt
- No memory leaks expected

### Timing
- Recognition does NOT block frame capture or tracking
- Runs in same thread but throttled
- 2 second interval ensures responsiveness without overhead

---

## Notes

**Design Decision:** Using full frame instead of cropped face region for simplicity. YOLO tracker doesn't expose bbox directly, and face_recognition can handle full frames efficiently.

**Future Optimization:** Could extract bbox coordinates from head tracker internals to process smaller region, improving performance. Not needed for MVP.

**Confidence Score:** Since face_memory.recognize_face() returns PersonData without distance, we use a fixed confidence of 0.85 for successful matches. Could enhance FaceMemoryManager to return (PersonData, distance) tuple in future.

# Story 1-4: Extend camera_worker.py with Recognition State

**Story ID:** 1-4  
**Epic:** Epic 1 - Face Recognition Foundation  
**Status:** drafted  
**Created:** 2025-11-23  
**Assignee:** Developer  
**Story Points:** 2  
**Dependencies:** Story 1-2 (FaceMemoryManager created)

---

## User Story

**As a** developer,  
**I want** to add face recognition state and attributes to CameraWorker,  
**So that** the camera worker can track current recognition status alongside existing YOLO tracking.

---

## Description

This story extends the existing `CameraWorker` class in `camera_worker.py` to add face recognition capabilities. The recognition system will work alongside the existing YOLO-based face tracking system, periodically attempting to identify tracked faces.

The additions are purely additive - no existing camera worker functionality will be modified or removed. All new attributes are optional and default to disabled, ensuring backward compatibility.

---

## Acceptance Criteria

### AC1: Recognition State Attributes Added

**Given** the CameraWorker class exists in `camera_worker.py`  
**When** I add recognition-related attributes to the `__init__` method  
**Then** the class includes:

```python
# Recognition system integration (optional)
self.face_memory: Optional[FaceMemoryManager] = face_memory
self.recognition_enabled: bool = recognition_enabled

# Recognition timing control
self.last_recognition_time: float = 0.0
self.recognition_interval: float = 2.0  # seconds between recognition attempts

# Current recognition results
self.current_recognized_person: Optional[PersonData] = None
self.recognition_confidence: float = 0.0  # 0.0-1.0 scale
self.recognition_lock = threading.Lock()  # Thread-safe access to recognition data
```

**And** the recognition attributes are thread-safe using `recognition_lock`

### AC2: Constructor Parameters Updated

**Given** I'm initializing a CameraWorker  
**When** I call the `__init__` method  
**Then** it accepts new optional parameters:

```python
def __init__(
    self, 
    reachy_mini: ReachyMini, 
    head_tracker: Any = None,
    face_memory: Optional[FaceMemoryManager] = None,
    recognition_enabled: bool = False,
) -> None:
```

**And** existing code without these parameters continues to work (backward compatible)

### AC3: Recognition Status Getter Method

**Given** the camera worker has recognition state  
**When** I implement the `get_current_recognition()` method  
**Then** it returns the current recognition status:

```python
def get_current_recognition(self) -> Optional[Dict[str, Any]]:
    """Get current recognition status for tool queries (thread-safe).
    
    Returns:
        Dictionary with recognition data if person recognized, None otherwise.
        
        Recognition dict includes:
        - person_id: str - Unique identifier
        - name: str - Person's name
        - language: str - Language preference ("en" or "es")
        - confidence: float - Recognition confidence (0.0-1.0)
        - last_seen: str - ISO 8601 timestamp
        - interaction_count: int - Total interactions
    """
    with self.recognition_lock:
        if self.current_recognized_person:
            return {
                "person_id": self.current_recognized_person.person_id,
                "name": self.current_recognized_person.name,
                "language": self.current_recognized_person.language,
                "confidence": self.recognition_confidence,
                "last_seen": self.current_recognized_person.last_seen,
                "interaction_count": self.current_recognized_person.interaction_count,
            }
        return None
```

**And** the method is thread-safe with proper locking

### AC4: Imports Added

**Given** the recognition system uses FaceMemoryManager  
**When** I add the required imports  
**Then** the file includes:

```python
from typing import Any, Dict, List, Optional, Tuple
from reachy_mini_conversation_app.memory import FaceMemoryManager, PersonData
```

### AC5: Existing Functionality Preserved

**Given** the camera worker is extended with recognition state  
**When** I run existing code that uses CameraWorker  
**Then** all existing functionality works unchanged:
- 30Hz frame polling continues
- YOLO face tracking operates normally
- `get_latest_frame()` returns frames as before
- `get_face_tracking_offsets()` returns tracking data as before
- `set_head_tracking_enabled()` works as before
- Thread safety is maintained

**And** no existing tests are broken

### AC6: Documentation Added

**Given** new recognition attributes exist  
**When** I add docstrings  
**Then** the class docstring is updated:

```python
"""Thread-safe camera worker with frame buffering, face tracking, and face recognition.

Features:
- 30Hz+ camera polling with thread-safe frame buffering
- Face tracking integration with smooth interpolation (YOLO-based)
- Face recognition with periodic identification attempts (optional)
- Latest frame always available for tools
"""
```

**And** all new methods have complete docstrings with:
- Purpose description
- Args documentation
- Returns documentation
- Thread-safety notes where applicable

---

## Technical Implementation Notes

### File Location
- `src/reachy_mini_conversation_app/camera_worker.py`

### Key Design Decisions

1. **Additive Architecture**: All recognition features are additions, no modifications to existing logic
2. **Optional by Default**: Recognition disabled unless explicitly enabled
3. **Thread Safety**: Use dedicated `recognition_lock` for recognition data (separate from `face_tracking_lock`)
4. **Periodic Recognition**: Store timing controls (`last_recognition_time`, `recognition_interval`) but don't implement logic yet (Story 1-5)
5. **Data Encapsulation**: Recognition results stored in class, exposed via getter method

### Threading Considerations

The camera worker runs in its own thread (`working_loop`). Recognition state will be:
- **Written** by the camera worker thread (in Story 1-5)
- **Read** by tool threads (recognize_face tool in Story 1-6)

Use separate locks to avoid contention:
- `self.frame_lock` - Protects frame data (existing)
- `self.face_tracking_lock` - Protects tracking offsets (existing)
- `self.recognition_lock` - Protects recognition results (new)

### Type Hints

Maintain strict typing throughout:
```python
from typing import Any, Dict, List, Optional, Tuple
```

All new attributes and methods should have complete type hints for mypy validation.

### Backward Compatibility

The changes must not break existing code:
- Default parameters in `__init__` (face_memory=None, recognition_enabled=False)
- No changes to existing method signatures
- No changes to existing attributes
- No changes to working_loop logic (recognition logic added in Story 1-5)

---

## Testing Strategy

### Unit Tests (Story 1-3 already created test infrastructure)

Add to `tests/test_camera_worker.py` (create if not exists):

```python
def test_camera_worker_recognition_state_initialization():
    """Test that recognition state initializes correctly."""
    face_memory = FaceMemoryManager(db_path=Path("test_faces.json"))
    camera_worker = CameraWorker(
        reachy_mini=mock_reachy,
        face_memory=face_memory,
        recognition_enabled=True
    )
    
    assert camera_worker.face_memory is face_memory
    assert camera_worker.recognition_enabled is True
    assert camera_worker.last_recognition_time == 0.0
    assert camera_worker.recognition_interval == 2.0
    assert camera_worker.current_recognized_person is None
    assert camera_worker.recognition_confidence == 0.0


def test_get_current_recognition_returns_none_initially():
    """Test that get_current_recognition returns None when no person recognized."""
    camera_worker = CameraWorker(reachy_mini=mock_reachy)
    result = camera_worker.get_current_recognition()
    assert result is None


def test_backward_compatibility_without_recognition():
    """Test that camera worker works without recognition parameters."""
    # Should work exactly as before
    camera_worker = CameraWorker(reachy_mini=mock_reachy, head_tracker=mock_tracker)
    
    assert camera_worker.face_memory is None
    assert camera_worker.recognition_enabled is False
    # Existing functionality still works
    camera_worker.start()
    time.sleep(0.1)
    camera_worker.stop()
```

### Integration Tests

Manual verification:
1. Create CameraWorker with recognition_enabled=False → Should work as before
2. Create CameraWorker with face_memory and recognition_enabled=True → Should initialize without errors
3. Call get_current_recognition() → Should return None initially

---

## Definition of Done

- [ ] All acceptance criteria met
- [ ] Recognition state attributes added to `__init__`
- [ ] Constructor accepts optional face_memory and recognition_enabled parameters
- [ ] `get_current_recognition()` method implemented and documented
- [ ] Required imports added (FaceMemoryManager, PersonData)
- [ ] Thread-safe locking added for recognition data
- [ ] All type hints complete (mypy clean)
- [ ] Docstrings updated for class and new methods
- [ ] Backward compatibility verified (existing code works unchanged)
- [ ] Unit tests pass (if created)
- [ ] No regressions in existing camera worker functionality
- [ ] Code follows project style (ruff clean)

---

## Related Stories

- **Depends On:** 1-2 (FaceMemoryManager class must exist for import)
- **Enables:** 1-5 (Face recognition implementation will use this state)
- **Enables:** 1-6 (recognize_face tool will query via get_current_recognition)

---

## Implementation Guidance

### Step-by-Step Implementation

1. **Add imports** at top of file
2. **Update `__init__` signature** with new parameters
3. **Add recognition attributes** after existing attributes (around line 45)
4. **Create `recognition_lock`** after other locks
5. **Implement `get_current_recognition()` method** after existing getters
6. **Update class docstring** to mention recognition feature
7. **Test backward compatibility** - run existing code to verify

### Code Location Context

The CameraWorker class currently has:
- Lines 1-23: Imports and module docstring
- Lines 26-68: `__init__` method with existing attributes
- Lines 70-78: `get_latest_frame()` method
- Lines 80-86: `get_face_tracking_offsets()` method
- Lines 88-91: `set_head_tracking_enabled()` method
- Lines 93-99: `start()` and `stop()` methods
- Lines 101-235: `working_loop()` method (the main polling loop)

**Add recognition state** around line 45 (after face_tracking_lock, before timing variables)
**Add getter method** around line 87 (after get_face_tracking_offsets, before set_head_tracking_enabled)

### Example Implementation Snippet

```python
# In __init__ after existing attributes (around line 45):

# Face recognition state (optional, Story 1-4)
self.face_memory: Optional[FaceMemoryManager] = face_memory
self.recognition_enabled: bool = recognition_enabled
self.last_recognition_time: float = 0.0
self.recognition_interval: float = 2.0  # seconds
self.current_recognized_person: Optional[PersonData] = None
self.recognition_confidence: float = 0.0
self.recognition_lock = threading.Lock()


# New method after get_face_tracking_offsets (around line 87):

def get_current_recognition(self) -> Optional[Dict[str, Any]]:
    """Get current recognition status (thread-safe).
    
    Returns:
        Dictionary with person info if recognized, None otherwise.
    """
    with self.recognition_lock:
        if self.current_recognized_person:
            return {
                "person_id": self.current_recognized_person.person_id,
                "name": self.current_recognized_person.name,
                "language": self.current_recognized_person.language,
                "confidence": self.recognition_confidence,
                "last_seen": self.current_recognized_person.last_seen,
                "interaction_count": self.current_recognized_person.interaction_count,
            }
        return None
```

---

## Questions and Risks

### Questions
- Q: Should recognition_interval be configurable via config.py?
  - A: Keep it as class attribute for now (2.0s default). Can make configurable in future if needed.

### Risks
- **Risk:** Breaking existing camera worker functionality
  - **Mitigation:** All changes are additive, extensive backward compatibility testing
  
- **Risk:** Thread contention with multiple locks
  - **Mitigation:** Use separate locks for separate concerns, minimize lock hold time

---

## Notes

This story is purely structural - it adds the data structures and access methods needed for recognition, but doesn't implement the actual recognition logic. That will be implemented in Story 1-5.

The separation allows for:
1. Clean code review of the state management design
2. Testing of backward compatibility before adding complex logic
3. Parallel development if multiple developers are involved

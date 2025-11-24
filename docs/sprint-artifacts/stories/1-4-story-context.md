# Story Context: 1-4 - Extend camera_worker.py with Recognition State

**Generated:** 2025-11-23  
**Story ID:** 1-4  
**Epic:** Epic 1 - Face Recognition Foundation  
**Purpose:** Provide detailed implementation context from epic/architecture/codebase

---

## Epic Context

This story is part of **Epic 1: Face Recognition Foundation**, which establishes the core face recognition capability for Road Ranger Assistant. The epic enables Reachy to remember people by name, track interaction history, and recall preferences.

### Epic Objectives
- Face detection using existing YOLO head tracker
- Face embedding extraction using face_recognition library (128D vectors)
- Persistent face memory with JSON storage (faces.json)
- Face recognition by embedding matching (Euclidean distance, 0.6 threshold)
- Two new LLM tools: recognize_face, remember_face
- Integration with existing camera_worker.py via periodic recognition (2-3s intervals)

### This Story's Role in Epic
Story 1-4 adds the **state infrastructure** to CameraWorker that will enable face recognition. It's a foundational story that prepares the class for the recognition logic that will be implemented in Story 1-5.

**Why split into two stories?**
1. Clean separation of concerns: data structures vs. algorithms
2. Easier code review and testing
3. Validates backward compatibility before adding complex logic
4. Allows parallel development if needed

---

## Architecture Context

### System Integration Points

The CameraWorker is a critical component that bridges:
- **Hardware Layer:** Reachy Mini robot camera (30Hz polling)
- **Vision Layer:** YOLO face tracking (existing)
- **Recognition Layer:** Face recognition system (new)
- **Tool Layer:** recognize_face and remember_face tools (future stories)

### Current CameraWorker Architecture

```
┌─────────────────────────────────────────────────────┐
│              CameraWorker Thread                     │
│                                                      │
│  ┌────────────────────────────────────────────┐    │
│  │ working_loop() - 30Hz Polling              │    │
│  │                                             │    │
│  │  1. Get frame from robot                   │    │
│  │  2. Store in latest_frame (thread-safe)    │    │
│  │  3. YOLO face tracking (if enabled)        │    │
│  │  4. Update face_tracking_offsets           │    │
│  │  5. Smooth interpolation when face lost    │    │
│  │  6. Sleep 0.01s                            │    │
│  └────────────────────────────────────────────┘    │
│                                                      │
│  Thread-Safe Getters:                               │
│  - get_latest_frame() ──> Tools can query           │
│  - get_face_tracking_offsets() ──> Movement system  │
└─────────────────────────────────────────────────────┘
```

### Enhanced Architecture (After This Story)

```
┌─────────────────────────────────────────────────────┐
│              CameraWorker Thread                     │
│                                                      │
│  ┌────────────────────────────────────────────┐    │
│  │ working_loop() - 30Hz Polling              │    │
│  │                                             │    │
│  │  1. Get frame from robot                   │    │
│  │  2. Store in latest_frame (thread-safe)    │    │
│  │  3. YOLO face tracking (if enabled)        │    │
│  │  4. Update face_tracking_offsets           │    │
│  │  5. [Future: Recognition logic - Story 1-5]│    │
│  │  6. Smooth interpolation when face lost    │    │
│  │  7. Sleep 0.01s                            │    │
│  └────────────────────────────────────────────┘    │
│                                                      │
│  Thread-Safe State:                                 │
│  - latest_frame (existing)                          │
│  - face_tracking_offsets (existing)                 │
│  - current_recognized_person (NEW) ◄── Story 1-4    │
│  - recognition_confidence (NEW) ◄── Story 1-4       │
│                                                      │
│  Thread-Safe Getters:                               │
│  - get_latest_frame() ──> Tools                     │
│  - get_face_tracking_offsets() ──> Movement         │
│  - get_current_recognition() ──> Tools (NEW)        │
└─────────────────────────────────────────────────────┘
```

### Threading Model

**Important:** CameraWorker runs in its own daemon thread, started by `start()` method:

```python
self._thread = threading.Thread(target=self.working_loop, daemon=True)
self._thread.start()
```

**Thread Safety Strategy:**
- **Writer:** Camera worker thread (working_loop)
- **Readers:** Tool threads (recognize_face tool, camera tool)
- **Locks:** Separate locks for separate data to minimize contention

```
Existing Locks:
- self.frame_lock → Protects latest_frame
- self.face_tracking_lock → Protects face_tracking_offsets

New Lock (Story 1-4):
- self.recognition_lock → Protects recognition state
```

**Why separate locks?**
- Avoids contention: Tools reading recognition status don't block frame updates
- Clear ownership: Each lock has one responsibility
- Performance: Minimize lock hold time

---

## Existing Code Analysis

### Current CameraWorker Structure

**File:** `src/reachy_mini_conversation_app/camera_worker.py`  
**Lines:** 235 total

**Key Sections:**
```
Lines 1-23:    Module docstring and imports
Lines 26-68:   __init__ method
  - Lines 30-31:  reachy_mini, head_tracker
  - Lines 34-37:  Frame storage (latest_frame, frame_lock)
  - Lines 40-46:  Face tracking state (offsets, lock)
  - Lines 49-54:  Face tracking timing variables
  - Lines 57:     Track state changes
  
Lines 70-78:   get_latest_frame() - Returns frame copy
Lines 80-86:   get_face_tracking_offsets() - Returns offsets tuple
Lines 88-91:   set_head_tracking_enabled() - Toggle tracking
Lines 93-99:   start() and stop() methods
Lines 101-235: working_loop() - Main polling logic
```

### Where to Add Recognition State

**Location 1: Constructor Parameters (Line 26)**
```python
# Current:
def __init__(self, reachy_mini: ReachyMini, head_tracker: Any = None) -> None:

# After Story 1-4:
def __init__(
    self, 
    reachy_mini: ReachyMini, 
    head_tracker: Any = None,
    face_memory: Optional[FaceMemoryManager] = None,  # NEW
    recognition_enabled: bool = False,                 # NEW
) -> None:
```

**Location 2: Attribute Initialization (After line 57)**

Insert recognition state attributes after existing tracking state:
```python
# Track state changes
self.previous_head_tracking_state = self.is_head_tracking_enabled

# Face recognition state (optional, Story 1-4) ← ADD HERE
self.face_memory: Optional[FaceMemoryManager] = face_memory
self.recognition_enabled: bool = recognition_enabled
self.last_recognition_time: float = 0.0
self.recognition_interval: float = 2.0
self.current_recognized_person: Optional[PersonData] = None
self.recognition_confidence: float = 0.0
self.recognition_lock = threading.Lock()
```

**Location 3: New Getter Method (After line 86)**

Insert new getter after `get_face_tracking_offsets`:
```python
def get_face_tracking_offsets(...) -> ...:
    """..."""
    # existing code

def get_current_recognition(self) -> Optional[Dict[str, Any]]:  # ← ADD HERE
    """Get current recognition status (thread-safe)."""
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

### Dependencies Already Available

**FaceMemoryManager and PersonData** - Implemented in Story 1-2:
```python
# File: src/reachy_mini_conversation_app/memory.py

@dataclass
class PersonData:
    person_id: str           # "person_001", "person_002", etc.
    name: str                # Full name
    language: str            # "en" or "es"
    embeddings: List[List[float]]  # 128D vectors
    enrolled_date: str       # ISO 8601 timestamp
    last_seen: str           # ISO 8601 timestamp
    interaction_count: int   # Increments on recognition
    notes: str = ""          # Optional metadata

class FaceMemoryManager:
    def __init__(self, db_path: Union[str, Path] = Path("faces.json"))
    def add_person(name, embeddings, language, notes) -> Optional[str]
    def recognize_face(embedding, threshold=0.6) -> Optional[PersonData]
    def update_interaction(person_id: str) -> None
    def get_person(person_id: str) -> Optional[PersonData]
    # ... more methods
```

**These classes are fully tested (Story 1-3)** and ready to use.

---

## Implementation Details

### Step-by-Step Implementation Plan

#### Step 1: Update Imports (Lines 1-20)

**Current imports:**
```python
from typing import Any, List, Tuple
```

**Add to imports:**
```python
from typing import Any, Dict, List, Optional, Tuple
from reachy_mini_conversation_app.memory import FaceMemoryManager, PersonData
```

**Why Dict?** For the return type of `get_current_recognition()`  
**Why Optional?** For nullable types (face_memory, current_recognized_person)

#### Step 2: Update Constructor Signature (Line 26)

**Current:**
```python
def __init__(self, reachy_mini: ReachyMini, head_tracker: Any = None) -> None:
```

**Updated:**
```python
def __init__(
    self, 
    reachy_mini: ReachyMini, 
    head_tracker: Any = None,
    face_memory: Optional[FaceMemoryManager] = None,
    recognition_enabled: bool = False,
) -> None:
```

**Backward Compatibility:**
- Both new parameters have defaults (None, False)
- Existing code: `CameraWorker(reachy_mini, head_tracker)` still works
- New code: `CameraWorker(reachy_mini, head_tracker, face_memory, True)` enables recognition

#### Step 3: Add Recognition State Attributes (After line 57)

**Insert after:** `self.previous_head_tracking_state = self.is_head_tracking_enabled`

```python
# Face recognition state (optional, Story 1-4)
self.face_memory: Optional[FaceMemoryManager] = face_memory
self.recognition_enabled: bool = recognition_enabled
self.last_recognition_time: float = 0.0
self.recognition_interval: float = 2.0  # seconds between recognition attempts
self.current_recognized_person: Optional[PersonData] = None
self.recognition_confidence: float = 0.0  # 0.0 = no match, 1.0 = perfect match
self.recognition_lock = threading.Lock()
```

**Attribute Design Rationale:**

| Attribute | Type | Purpose | Initial Value |
|-----------|------|---------|---------------|
| `face_memory` | Optional[FaceMemoryManager] | Reference to memory system | None (disabled) |
| `recognition_enabled` | bool | Toggle recognition on/off | False |
| `last_recognition_time` | float | Track timing for interval | 0.0 |
| `recognition_interval` | float | Seconds between attempts | 2.0 |
| `current_recognized_person` | Optional[PersonData] | Latest recognition result | None |
| `recognition_confidence` | float | Match quality (0.0-1.0) | 0.0 |
| `recognition_lock` | Lock | Thread safety | New lock |

**Why 2.0 seconds interval?**
- Balance between responsiveness and CPU usage
- Face embeddings are CPU-intensive (500ms per extraction)
- 2s gives user time to settle in front of camera
- Can be tuned later based on performance testing

#### Step 4: Implement get_current_recognition Method (After line 86)

**Insert after:** `get_face_tracking_offsets()` method

```python
def get_current_recognition(self) -> Optional[Dict[str, Any]]:
    """Get current recognition status for tool queries (thread-safe).
    
    This method is called by the recognize_face tool to query the current
    recognition state. It returns a snapshot of the recognition data at
    the moment of the call.
    
    Returns:
        Dictionary with recognition data if person recognized, None otherwise.
        
        Recognition dict includes:
        - person_id: str - Unique identifier (e.g., "person_001")
        - name: str - Person's full name
        - language: str - Language preference ("en" or "es")
        - confidence: float - Recognition confidence (0.0-1.0)
        - last_seen: str - ISO 8601 timestamp of last interaction
        - interaction_count: int - Total number of interactions
        
    Example:
        >>> result = camera_worker.get_current_recognition()
        >>> if result:
        >>>     print(f"Recognized {result['name']} with {result['confidence']:.2f} confidence")
        >>> else:
        >>>     print("No person recognized")
    
    Thread Safety:
        Uses self.recognition_lock to ensure atomic read of recognition state.
        Safe to call from any thread (typically called from tool threads).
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

**Method Design Notes:**
- Returns None if no person recognized (tools check this)
- Returns dict (not PersonData) to decouple tool from memory module
- Includes only fields tools need (not embeddings, notes)
- Thread-safe: Lock held only during dict creation (minimal hold time)
- Extensive docstring explains usage and thread safety

#### Step 5: Update Class Docstring (Lines 1-7)

**Current:**
```python
"""Camera worker thread with frame buffering and face tracking.

Ported from main_works.py camera_worker() function to provide:
- 30Hz+ camera polling with thread-safe frame buffering
- Face tracking integration with smooth interpolation
- Latest frame always available for tools
"""
```

**Updated:**
```python
"""Camera worker thread with frame buffering, face tracking, and face recognition.

Ported from main_works.py camera_worker() function to provide:
- 30Hz+ camera polling with thread-safe frame buffering
- Face tracking integration with smooth interpolation (YOLO-based)
- Face recognition with periodic identification attempts (optional)
- Latest frame always available for tools

The face recognition capability is optional and disabled by default. When enabled,
the worker periodically attempts to identify faces detected by the YOLO tracker,
storing the current recognition state for tool queries.
"""
```

**Why update?**
- Reflects new capabilities
- Documents optional nature
- Explains integration with existing features

---

## Testing Guidance

### Manual Verification Tests

**Test 1: Backward Compatibility**
```python
# Test that existing code works without changes
from reachy_mini import ReachyMini
from reachy_mini_conversation_app.camera_worker import CameraWorker

reachy = ReachyMini()
camera_worker = CameraWorker(reachy_mini=reachy)

# Should work exactly as before
assert camera_worker.face_memory is None
assert camera_worker.recognition_enabled is False
assert camera_worker.get_current_recognition() is None

camera_worker.start()
time.sleep(0.5)
frame = camera_worker.get_latest_frame()
assert frame is not None
camera_worker.stop()
```

**Test 2: Recognition Initialization**
```python
# Test that recognition parameters initialize correctly
from pathlib import Path
from reachy_mini_conversation_app.memory import FaceMemoryManager

face_memory = FaceMemoryManager(db_path=Path("test_faces.json"))
camera_worker = CameraWorker(
    reachy_mini=reachy,
    face_memory=face_memory,
    recognition_enabled=True
)

assert camera_worker.face_memory is face_memory
assert camera_worker.recognition_enabled is True
assert camera_worker.last_recognition_time == 0.0
assert camera_worker.recognition_interval == 2.0
assert camera_worker.current_recognized_person is None
assert camera_worker.recognition_confidence == 0.0
assert camera_worker.get_current_recognition() is None
```

**Test 3: Thread Safety**
```python
# Test that get_current_recognition is thread-safe
import threading

camera_worker = CameraWorker(reachy_mini=reachy)
camera_worker.start()

def reader_thread():
    for _ in range(100):
        result = camera_worker.get_current_recognition()
        # Should never crash, always returns None or dict

threads = [threading.Thread(target=reader_thread) for _ in range(10)]
for t in threads:
    t.start()
for t in threads:
    t.join()

camera_worker.stop()
# Test passes if no exceptions raised
```

### Unit Tests (Optional for This Story)

If you want comprehensive test coverage, add to `tests/test_camera_worker.py`:

```python
import pytest
from pathlib import Path
from unittest.mock import Mock
from reachy_mini_conversation_app.camera_worker import CameraWorker
from reachy_mini_conversation_app.memory import FaceMemoryManager

@pytest.fixture
def mock_reachy():
    reachy = Mock()
    reachy.media.get_frame.return_value = None
    return reachy

def test_camera_worker_initialization_without_recognition(mock_reachy):
    """Test backward compatibility: init without recognition params."""
    worker = CameraWorker(reachy_mini=mock_reachy)
    
    assert worker.face_memory is None
    assert worker.recognition_enabled is False
    assert worker.last_recognition_time == 0.0
    assert worker.recognition_interval == 2.0
    assert worker.current_recognized_person is None
    assert worker.recognition_confidence == 0.0

def test_camera_worker_initialization_with_recognition(mock_reachy, tmp_path):
    """Test initialization with recognition enabled."""
    db_path = tmp_path / "test_faces.json"
    face_memory = FaceMemoryManager(db_path=db_path)
    
    worker = CameraWorker(
        reachy_mini=mock_reachy,
        face_memory=face_memory,
        recognition_enabled=True
    )
    
    assert worker.face_memory is face_memory
    assert worker.recognition_enabled is True

def test_get_current_recognition_returns_none_initially(mock_reachy):
    """Test that get_current_recognition returns None when no person."""
    worker = CameraWorker(reachy_mini=mock_reachy)
    result = worker.get_current_recognition()
    assert result is None

def test_get_current_recognition_format(mock_reachy):
    """Test that get_current_recognition returns correct format."""
    from reachy_mini_conversation_app.memory import PersonData
    
    worker = CameraWorker(reachy_mini=mock_reachy)
    
    # Manually set recognition state (would normally be set by Story 1-5 logic)
    worker.current_recognized_person = PersonData(
        person_id="person_001",
        name="Test User",
        language="en",
        embeddings=[[0.0] * 128],
        enrolled_date="2025-11-23T10:00:00",
        last_seen="2025-11-23T10:30:00",
        interaction_count=5,
        notes=""
    )
    worker.recognition_confidence = 0.87
    
    result = worker.get_current_recognition()
    
    assert result is not None
    assert result["person_id"] == "person_001"
    assert result["name"] == "Test User"
    assert result["language"] == "en"
    assert result["confidence"] == 0.87
    assert result["last_seen"] == "2025-11-23T10:30:00"
    assert result["interaction_count"] == 5
```

---

## Code Quality Checklist

### Type Hints
- [ ] All new attributes have type hints
- [ ] Optional types properly annotated
- [ ] Dict return type includes key types: `Dict[str, Any]`
- [ ] Import Optional and Dict from typing

### Docstrings
- [ ] Class docstring updated to mention recognition
- [ ] `get_current_recognition()` has comprehensive docstring
- [ ] Docstring includes Returns section
- [ ] Docstring mentions thread safety
- [ ] Docstring includes example usage

### Thread Safety
- [ ] New `recognition_lock` created
- [ ] `get_current_recognition()` uses lock
- [ ] Lock released promptly (minimal hold time)
- [ ] No deadlock risk (lock not held when calling other methods)

### Backward Compatibility
- [ ] New constructor parameters have defaults
- [ ] Existing method signatures unchanged
- [ ] No modifications to working_loop (yet - that's Story 1-5)
- [ ] Existing tests still pass

### Code Style
- [ ] Follows project conventions (existing code style)
- [ ] Consistent indentation (spaces, not tabs)
- [ ] ruff linter passes
- [ ] mypy type checking passes

---

## Common Pitfalls to Avoid

### ❌ Don't: Implement Recognition Logic
**This story only adds state, not logic.** Do not implement:
- Face detection logic (already exists via YOLO)
- Embedding extraction (that's Story 1-5)
- FaceMemoryManager calls (that's Story 1-5)
- Recognition interval checking (that's Story 1-5)

**Why split?** Allows clean code review of state management before adding complex logic.

### ❌ Don't: Modify working_loop
The working_loop should remain unchanged in this story. Recognition logic will be integrated in Story 1-5. This story only prepares the infrastructure.

### ❌ Don't: Change Existing Method Signatures
```python
# ❌ Wrong: Changing existing method
def get_latest_frame(self, include_recognition: bool = False):
    # This breaks existing code!
```

```python
# ✅ Correct: Add new method, keep existing unchanged
def get_latest_frame(self) -> NDArray[np.uint8] | None:
    # Unchanged

def get_current_recognition(self) -> Optional[Dict[str, Any]]:
    # New method
```

### ❌ Don't: Use Single Lock for Everything
```python
# ❌ Wrong: Reusing existing lock
def get_current_recognition(self):
    with self.frame_lock:  # Wrong lock!
        ...
```

```python
# ✅ Correct: Use dedicated lock
def get_current_recognition(self):
    with self.recognition_lock:  # Correct
        ...
```

**Why?** Separate locks prevent contention between different concerns.

### ❌ Don't: Return PersonData Directly
```python
# ❌ Wrong: Exposing internal data structure
def get_current_recognition(self) -> Optional[PersonData]:
    return self.current_recognized_person
```

```python
# ✅ Correct: Return dict with only needed fields
def get_current_recognition(self) -> Optional[Dict[str, Any]]:
    if self.current_recognized_person:
        return {"person_id": ..., "name": ..., ...}
```

**Why?** Decouples tools from internal data structures, allows flexibility.

---

## Integration with Future Stories

### Story 1-5: Face Recognition Implementation
Will add logic to working_loop that:
1. Checks if recognition_enabled and time >= last_recognition_time + interval
2. Extracts face region from YOLO bbox
3. Calls face_recognition.face_encodings()
4. Calls face_memory.recognize_face()
5. Updates current_recognized_person and recognition_confidence

**Uses attributes from Story 1-4:**
- Reads: recognition_enabled, face_memory, last_recognition_time, recognition_interval
- Writes: current_recognized_person, recognition_confidence, last_recognition_time

### Story 1-6: recognize_face Tool
Will implement tool that:
1. Calls camera_worker.get_current_recognition()
2. Formats result for LLM response
3. Returns "Unknown person" if None

**Uses method from Story 1-4:**
- Calls: get_current_recognition()

### Story 1-7: remember_face Tool
Will implement enrollment tool that:
1. Captures multiple frames over 2-3 seconds
2. Extracts face embeddings
3. Calls face_memory.add_person()

**Does NOT use Story 1-4 attributes** (enrollment is separate from recognition)

---

## Performance Considerations

### Memory Usage
- PersonData object: ~2KB per person (including embeddings)
- Recognition state: Negligible (one PersonData reference + floats)
- Lock overhead: Minimal (Python locks are lightweight)

### CPU Usage
This story adds **zero CPU overhead** because no recognition logic is implemented yet. Story 1-5 will add:
- Embedding extraction: ~500ms per attempt
- Distance calculation: ~1ms per person in database
- Total: ~500ms every 2-3 seconds when recognition enabled

### Thread Contention
- Separate locks minimize contention
- Recognition lock held only during dict creation (~1μs)
- No blocking between frame updates and recognition queries

---

## Validation Checklist

Before marking story as complete:

### Functionality
- [ ] CameraWorker initializes without recognition (backward compatible)
- [ ] CameraWorker initializes with face_memory and recognition_enabled=True
- [ ] get_current_recognition() returns None initially
- [ ] get_current_recognition() is thread-safe (no crashes under parallel access)
- [ ] All existing camera worker features work unchanged

### Code Quality
- [ ] All type hints complete (mypy passes)
- [ ] All docstrings complete and accurate
- [ ] Code follows project style (ruff passes)
- [ ] No breaking changes to existing code
- [ ] Thread-safe locking implemented correctly

### Testing
- [ ] Manual tests verify backward compatibility
- [ ] Manual tests verify recognition initialization
- [ ] Unit tests pass (if created)
- [ ] No regressions in existing functionality

### Documentation
- [ ] Class docstring updated
- [ ] Method docstrings complete
- [ ] Implementation notes in story file
- [ ] Definition of done checklist completed

---

## Next Steps After Completion

1. **Update sprint-status.yaml:** Change status from `drafted` to `ready-for-dev`
2. **Implement the code** following this context
3. **Test thoroughly** using manual verification tests
4. **Code review:** Review changes for quality and correctness
5. **Update status to `review`** when ready for SM review
6. **SM reviews code** using code-review workflow
7. **Update status to `done`** after approval
8. **Move to Story 1-5:** Implement face recognition logic

---

## Questions and Clarifications

### Q: Why not implement recognition logic in this story?
**A:** Separation allows:
- Clean review of state management design
- Testing backward compatibility before adding complexity
- Incremental progress with clear checkpoints
- Easier debugging if issues arise

### Q: Should recognition_interval be configurable?
**A:** Not yet. Keep it as class attribute (2.0s) for now. Can make configurable via config.py later if needed based on performance testing.

### Q: What if existing code passes head_tracker parameter?
**A:** Still works! head_tracker is second positional parameter in both old and new signatures. All existing code remains compatible.

### Q: Do I need to handle PersonData serialization?
**A:** No. FaceMemoryManager handles all serialization/deserialization. CameraWorker just holds a reference to PersonData objects returned by FaceMemoryManager.

### Q: What happens if face_memory is None but recognition_enabled is True?
**A:** Safe. Story 1-5 will check `if self.recognition_enabled and self.face_memory:` before attempting recognition. Invalid state, but won't crash.

---

## Summary

This story prepares CameraWorker for face recognition by adding:
- State attributes (face_memory, recognition_enabled, results, timing)
- Thread-safe access (recognition_lock, get_current_recognition method)
- Full backward compatibility (all changes additive, optional)

**Key Principle:** Extend, don't replace. All new features are optional and disabled by default.

**Success Criteria:** Existing code works unchanged, new code can enable recognition.

**Time Estimate:** 1-2 hours (including testing and documentation)

# Epic Technical Specification: Face Recognition Foundation

Date: 2025-11-23  
Author: Michelle  
Epic ID: 1  
Status: Draft

---

## Overview

Epic 1 establishes the foundational face recognition capability for Road Ranger Assistant by integrating face detection, embedding extraction, persistent memory storage, and recognition tools into the existing Reachy Mini conversation application. This epic enables Reachy to remember people by name, track interaction history, and recall preferences - creating the core "compelling moment" where the robot recognizes someone and greets them personally.

The implementation leverages existing infrastructure (YOLO face tracking, tool system, profile management) and adds new components (FaceMemoryManager, recognition tools) in a backward-compatible manner. All face data is stored locally in human-readable JSON format, using embeddings only (no images) for privacy.

---

## Objectives and Scope

### In Scope

**Core Capabilities:**
- Face detection using existing YOLO head tracker (already implemented)
- Face embedding extraction using face_recognition library (dlib-based, 128D vectors)
- Persistent face memory with JSON storage (faces.json)
- Face recognition by embedding matching (Euclidean distance, 0.6 threshold)
- Interaction history tracking (last_seen timestamp, interaction_count)
- Two new LLM tools: recognize_face, remember_face
- Integration with existing camera_worker.py via periodic recognition (2-3s intervals)
- Unit tests and integration tests for memory system
- Documentation for users and developers

**Functional Requirements Covered:**
- FR1-FR13: Face Recognition & Identity Management
- FR44-FR48: Privacy & Data Management
- FR49, FR51-FR53: System Integration & Compatibility

### Out of Scope

- Bilingual language switching (Epic 2)
- Logo detection (Epic 3)
- Road Ranger profile and personalized greetings (Epic 4)
- Cloud storage or remote database
- Real-time recognition every frame (performance constraint)
- Face image storage (privacy by design)
- Multi-user authentication/authorization

---

## System Architecture Alignment

This epic extends the existing Reachy Mini conversation architecture at three integration points:

1. **Camera Worker Extension** - Add periodic face recognition to existing 30Hz YOLO tracking loop
2. **Memory Module** - New `memory.py` module with FaceMemoryManager class for database operations
3. **Tool System** - Two new tools following established ToolDefinition pattern

**Architecture Consistency:**
- Maintains existing camera_worker.py polling pattern (non-blocking)
- Uses existing ToolDependencies for dependency injection
- Follows established project structure (src/reachy_mini_conversation_app/)
- Integrates with OpenAI Realtime API tool calling system
- Preserves backward compatibility (all new features optional)

**Performance Constraints:**
- Recognition interval: 2-3 seconds (not every frame)
- Target latency: <2s from face visible to recognition complete
- CPU-only operation (Raspberry Pi ARM64 compatible)
- Database size: Optimized for 10-100 people (office scale)

---

## Detailed Design

### Services and Modules

| Module | Responsibility | Inputs | Outputs | Owner |
|--------|----------------|--------|---------|-------|
| **memory.py** | Face database CRUD, embedding matching, persistence | PersonData, embeddings, JSON file | PersonData objects, match results | FaceMemoryManager class |
| **camera_worker.py** | Face detection, periodic recognition, state tracking | Video frames, YOLO bboxes | Recognition status, current person | CameraWorker._perform_recognition() |
| **tools/recognize_face.py** | Query current recognition status | ToolDependencies | Text response for LLM | _recognize_face_impl() |
| **tools/remember_face.py** | Enroll new person with samples | name, language, ToolDependencies | Success/error message | _remember_face_impl() |
| **tools/core_tools.py** | Dependency injection for face_memory | FaceMemoryManager instance | Updated ToolDependencies | ToolDependencies dataclass |
| **main.py** | System initialization and wiring | Config, command-line args | Initialized system | main() function |

### Data Models and Contracts

#### PersonData Dataclass

```python
@dataclass
class PersonData:
    """Represents a person in the face database"""
    person_id: str           # Format: "person_001", "person_002", etc.
    name: str                # Full name (e.g., "John Doe")
    language: str            # "en" or "es" (for Epic 2)
    embeddings: List[List[float]]  # Multiple 128D face embeddings
    enrolled_date: str       # ISO 8601 timestamp
    last_seen: str           # ISO 8601 timestamp (updated on each recognition)
    interaction_count: int   # Increments on each recognition
    notes: str               # Optional metadata (default: "")
```

**Field Constraints:**
- `person_id`: Unique, auto-generated, sequential
- `name`: Non-empty string, case-preserved
- `language`: Must be "en" or "es"
- `embeddings`: List of 128-dimensional float arrays (numpy → list conversion for JSON)
- `enrolled_date`: Generated at enrollment time
- `last_seen`: Updated automatically on recognition
- `interaction_count`: Starts at 1, increments on recognition

#### JSON Schema (faces.json)

```json
{
  "faces": {
    "person_001": {
      "name": "John Doe",
      "language": "en",
      "embeddings": [
        [0.123, -0.456, 0.789, ...],  // 128 dimensions
        [0.124, -0.457, 0.788, ...]   // Multiple samples
      ],
      "enrolled_date": "2025-11-23T14:30:00.123456",
      "last_seen": "2025-11-23T15:45:00.654321",
      "interaction_count": 5,
      "notes": "Regular visitor, prefers morning interactions"
    }
  }
}
```

**JSON Storage Design:**
- Human-readable format (indent=2)
- Single file: `faces.json` in project root
- Atomic writes (temp file → rename pattern for safety)
- Corruption handling: Log error, start with empty database
- No file locking needed (single-process robot)

### APIs and Interfaces

#### FaceMemoryManager Class

**Public Methods:**

```python
class FaceMemoryManager:
    def __init__(self, db_path: Path = Path("faces.json")) -> None:
        """Initialize memory manager and load database"""
    
    def add_person(
        self, 
        name: str, 
        language: str, 
        embeddings: List[np.ndarray],
        notes: str = ""
    ) -> str:
        """
        Enroll new person and return person_id
        
        Args:
            name: Person's full name
            language: "en" or "es"
            embeddings: List of face embeddings (numpy arrays)
            notes: Optional metadata
        
        Returns:
            Generated person_id (e.g., "person_003")
        
        Raises:
            ValueError: If name empty or language invalid
        """
    
    def recognize_face(
        self, 
        embedding: np.ndarray, 
        threshold: float = 0.6
    ) -> Optional[PersonData]:
        """
        Match embedding against database
        
        Args:
            embedding: 128D face embedding to match
            threshold: Maximum distance for match (default: 0.6)
        
        Returns:
            PersonData if match found, None otherwise
        
        Algorithm:
            - Calculate Euclidean distance to all stored embeddings
            - Return best match if distance < threshold
            - Distance formula: np.linalg.norm(embedding1 - embedding2)
        """
    
    def update_interaction(self, person_id: str) -> None:
        """
        Update last_seen and increment interaction_count
        Automatically saves to disk
        """
    
    def get_person(self, person_id: str) -> Optional[PersonData]:
        """Retrieve person by ID"""
    
    def get_person_by_name(self, name: str) -> Optional[PersonData]:
        """Retrieve person by name (case-insensitive search)"""
    
    def delete_person(self, person_id: str) -> bool:
        """Remove person from database"""
    
    def get_all_people(self) -> List[PersonData]:
        """Return list of all enrolled people"""
```

#### CameraWorker Extension

**New Attributes:**

```python
class CameraWorker:
    # Existing attributes preserved...
    
    # NEW: Face recognition state
    face_memory: Optional[FaceMemoryManager] = None
    recognition_enabled: bool = False
    last_recognition_time: float = 0
    recognition_interval: float = 2.0  # seconds between checks
    current_recognized_person: Optional[PersonData] = None
    recognition_confidence: float = 0.0
```

**New Methods:**

```python
def _perform_recognition(self, frame: np.ndarray, face_bbox: tuple) -> None:
    """
    Extract face embedding and attempt recognition
    
    Called from poll loop when:
    - recognition_enabled is True
    - face_memory is not None
    - Face detected by YOLO
    - Enough time elapsed since last_recognition_time
    
    Updates:
    - current_recognized_person
    - recognition_confidence
    - last_recognition_time
    
    Side effects:
    - Calls face_memory.update_interaction() on successful match
    """

def get_current_recognition(self) -> Optional[Dict]:
    """
    Return current recognition status for tool queries
    
    Returns:
        Dict with keys: person_id, name, language, confidence,
                       last_seen, interaction_count
        None if no person currently recognized
    """
```

#### Tool APIs

**recognize_face Tool:**

```python
# Tool Definition
{
    "name": "recognize_face",
    "description": "Identify the person currently in front of the camera...",
    "parameters": {
        "type": "object",
        "properties": {},
        "required": []
    }
}

# Return Format (string)
"Recognized: John Doe\nLanguage preference: en\nLast seen: 2025-11-23T14:45:00\nTotal interactions: 5\nConfidence: 0.87"
# OR
"Unknown person - not in database. Use remember_face to enroll them."
```

**remember_face Tool:**

```python
# Tool Definition
{
    "name": "remember_face",
    "description": "Enroll a new person's face with name and language...",
    "parameters": {
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "Person's full name"
            },
            "language": {
                "type": "string",
                "enum": ["en", "es"],
                "description": "Preferred language (en=English, es=Spanish)"
            },
            "notes": {
                "type": "string",
                "description": "Optional notes about the person"
            }
        },
        "required": ["name", "language"]
    }
}

# Return Format (string)
"Successfully enrolled John Doe! Language preference: en. Captured 4 face samples. Person ID: person_003"
# OR
"Error: Could not capture enough face samples (1/5). Please ensure face is clearly visible and well-lit."
```

### Workflows and Sequencing

#### Workflow 1: First-Time Enrollment

```
1. User approaches camera
2. LLM receives camera context via camera tool
3. User says: "Remember me, I'm Sarah, and I prefer English"
4. LLM calls remember_face(name="Sarah", language="en")
5. Tool captures 5 frames over 2.5 seconds (0.5s intervals)
6. Tool extracts face encodings from each frame using face_recognition
7. Tool validates ≥2 successful encodings captured
8. Tool calls face_memory.add_person("Sarah", "en", embeddings)
9. FaceMemoryManager:
   - Generates person_id: "person_001"
   - Creates PersonData with current timestamp
   - Saves to faces.json atomically
10. Tool returns success message to LLM
11. LLM responds: "Great! I'll remember you, Sarah..."
```

#### Workflow 2: Recognition on Return Visit

```
1. Sarah approaches camera (previously enrolled)
2. CameraWorker poll loop detects face via YOLO (existing)
3. CameraWorker checks: 
   - recognition_enabled? Yes
   - face_memory exists? Yes
   - 2+ seconds since last check? Yes
4. CameraWorker._perform_recognition():
   - Extracts face region from YOLO bbox
   - Calls face_recognition.face_encodings(face_region)
   - Gets 128D embedding
   - Calls face_memory.recognize_face(embedding)
5. FaceMemoryManager:
   - Calculates distance to all stored embeddings
   - Finds best match: person_001, distance=0.35
   - Distance < 0.6 threshold → MATCH
   - Returns PersonData for Sarah
6. CameraWorker:
   - Sets current_recognized_person = Sarah's PersonData
   - Calls face_memory.update_interaction("person_001")
7. FaceMemoryManager:
   - Increments interaction_count: 1 → 2
   - Updates last_seen timestamp
   - Saves to faces.json
8. Later, LLM calls recognize_face tool
9. Tool queries camera_worker.get_current_recognition()
10. Tool returns: "Recognized: Sarah\n..."
11. LLM uses info for personalized greeting
```

#### Workflow 3: Unknown Person

```
1. Unknown person approaches camera
2. CameraWorker._perform_recognition():
   - Extracts embedding
   - Calls face_memory.recognize_face(embedding)
   - No match found (all distances > 0.6)
   - Sets current_recognized_person = None
3. LLM calls recognize_face tool
4. Tool returns: "Unknown person - not in database..."
5. LLM responds: "Hi there! I don't think we've met yet. What's your name?"
```

---

## Non-Functional Requirements

### Performance

| Metric | Target | Measurement Method | Rationale |
|--------|--------|-------------------|-----------|
| Recognition Latency | <2s | Time from face visible to recognition complete | User expectation for "instant" recognition |
| Recognition Interval | 2-3s | Configurable (recognition_interval attribute) | Balance accuracy vs CPU usage |
| Database Load Time | <500ms | Startup timing for 100 people | Acceptable startup delay |
| Embedding Extraction | <500ms | face_recognition.face_encodings() timing | Per-frame processing time |
| Recognition Accuracy | 85%+ | Manual testing with various lighting/angles | FR4 requirement |
| False Positive Rate | <5% | Manual testing with similar faces | Privacy/security concern |

**Performance Optimization:**
- Recognition runs every 2-3 seconds (not every frame at 30Hz)
- Single embedding comparison per recognition attempt
- No GPU required (CPU-only dlib operations)
- JSON file I/O minimized (load once on startup, save only on changes)

### Security

**Data Privacy:**
- Embeddings only, no face images stored (FR44)
- All data local to robot, no cloud transmission (FR45)
- Human-readable JSON allows manual review (FR46)
- Manual editing supported for corrections/deletions (FR47)

**Access Control:**
- faces.json file permissions: 644 (read/write for owner)
- No authentication layer (single-user robot context)
- Physical security assumed (robot in controlled environment)

**Data Handling:**
- Embeddings are anonymized numerical vectors (no PII)
- Names stored as plaintext (necessary for functionality)
- No sensitive data in notes field (user responsibility)

### Reliability/Availability

**Error Handling:**
- Corrupted faces.json: Log error, start with empty database (FR48)
- face_recognition import failure: Disable recognition, log warning
- Missing camera: Tools return error messages gracefully
- Embedding extraction failure: Skip frame, retry on next interval
- JSON write failure: Log error, retry on next save

**Degradation Behavior:**
- Recognition disabled → Existing app features continue working
- Database corruption → Start fresh, re-enroll users
- Camera unavailable → Tools return "Camera not available" errors

**Recovery:**
- Automatic recovery on next startup (reload faces.json)
- Manual recovery: Edit/restore faces.json from backup
- No critical failures (all recognition features optional)

### Observability

**Logging Requirements:**

| Level | Event | Message Format | Purpose |
|-------|-------|----------------|---------|
| INFO | Recognition system initialized | "Face recognition system initialized" | Startup confirmation |
| INFO | Database loaded | "Face database loaded: {count} people" | Database status |
| INFO | Successful recognition | "Recognized: {name} (confidence: {conf})" | Recognition tracking |
| DEBUG | Recognition attempt | "Recognition attempt: {success/failure}" | Debugging |
| DEBUG | Embedding extraction | "Extracted embedding: {success/failure}" | Performance analysis |
| WARNING | Recognition disabled | "Face recognition disabled: {reason}" | Feature unavailable |
| ERROR | Database corruption | "Database corrupted, starting fresh" | Data issue alert |

**Metrics to Track:**
- Recognition attempts per minute
- Recognition success rate
- Average recognition latency
- Database size (number of people)
- Failed embedding extractions

**Tracing:**
- Each recognition attempt logged with timestamp
- Tool calls logged (name, parameters, result)
- Database operations logged (add, update, delete)

---

## Dependencies and Integrations

### External Dependencies

**New Dependency:**

```toml
# Add to pyproject.toml [project.dependencies]
"face-recognition>=1.3.0"
```

**Transitive Dependencies:**
- dlib (C++ library, requires cmake for compilation)
- cmake (build-time dependency)
- numpy (already present in project)

**Installation Notes:**
- ARM64 (Raspberry Pi): dlib compilation may take 10-15 minutes
- May require: `apt-get install cmake build-essential`
- Test import: `python -c "import face_recognition; print(face_recognition.__version__)"`

### Internal Integrations

| Component | Integration Point | Changes Required |
|-----------|------------------|------------------|
| **camera_worker.py** | Poll loop | Add _perform_recognition() call |
| **tools/core_tools.py** | ToolDependencies | Add face_memory attribute |
| **tools/__init__.py** | Tool registry | Export recognize_face_tool, remember_face_tool |
| **main.py** | Initialization | Create FaceMemoryManager, wire dependencies |
| **openai_realtime.py** | Tool dispatch | No changes (automatic via tool registry) |

### File System

**New Files Created:**
- `src/reachy_mini_conversation_app/memory.py` - FaceMemoryManager implementation
- `src/reachy_mini_conversation_app/tools/recognize_face.py` - Recognition tool
- `src/reachy_mini_conversation_app/tools/remember_face.py` - Enrollment tool
- `tests/test_memory.py` - Unit tests for FaceMemoryManager
- `tests/test_recognition_integration.py` - Integration tests
- `faces.json` - Face database (created at runtime)

**Files Modified:**
- `src/reachy_mini_conversation_app/camera_worker.py` - Add recognition methods
- `src/reachy_mini_conversation_app/tools/core_tools.py` - Extend ToolDependencies
- `src/reachy_mini_conversation_app/tools/__init__.py` - Register new tools
- `src/reachy_mini_conversation_app/main.py` - Initialize recognition system
- `pyproject.toml` - Add face-recognition dependency
- `README.md` - Document face recognition feature
- `docs/development-guide.md` - Add technical documentation

---

## Acceptance Criteria (Authoritative)

### AC1: Dependency Installation
**Given** the project uses uv for dependency management  
**When** I add face-recognition>=1.3.0 to pyproject.toml and run `uv pip install`  
**Then** the library installs successfully including dlib and cmake dependencies  
**And** I can import face_recognition in Python without errors  
**And** the installation works on ARM64 architecture (Raspberry Pi)

### AC2: FaceMemoryManager CRUD Operations
**Given** the FaceMemoryManager class is implemented  
**When** I create an instance with a test database path  
**Then** the manager loads/creates the database without errors  
**And** I can add a person with name, language, embeddings, and notes  
**And** The manager returns a unique person_id (format: "person_NNN")  
**And** I can retrieve the person by ID or name  
**And** I can update interaction count and last_seen timestamp  
**And** I can delete a person from the database  
**And** All changes persist to faces.json file

### AC3: Embedding Recognition
**Given** multiple people enrolled with face embeddings  
**When** I provide a new embedding to recognize_face()  
**Then** the method calculates Euclidean distance to all stored embeddings  
**And** returns the PersonData for the best match if distance < 0.6  
**And** returns None if no match below threshold  
**And** recognition accuracy is ≥85% with good lighting and frontal faces

### AC4: Camera Worker Integration
**Given** camera_worker has recognition state attributes  
**When** recognition_enabled is True and face_memory is provided  
**Then** _perform_recognition() is called every 2-3 seconds when face detected  
**And** the method extracts face region from YOLO bbox  
**And** calls face_recognition.face_encodings() to get embedding  
**And** calls face_memory.recognize_face() to attempt match  
**And** updates current_recognized_person on successful match  
**And** calls face_memory.update_interaction() to increment count  
**And** existing YOLO tracking continues working normally

### AC5: recognize_face Tool
**Given** someone is in front of the camera  
**When** the LLM calls the recognize_face tool  
**Then** the tool queries camera_worker.get_current_recognition()  
**And** returns person's name, language, last_seen, interaction_count, confidence if recognized  
**And** returns "Unknown person - not in database" message if not recognized  
**And** suggests using remember_face tool for enrollment  
**And** handles camera unavailable gracefully with error message

### AC6: remember_face Tool
**Given** I want to enroll a new person  
**When** the LLM calls remember_face with name and language  
**Then** the tool captures 5 frames over 2.5 seconds (0.5s intervals)  
**And** extracts face encodings from each frame  
**And** requires minimum 2 successful encodings out of 5 attempts  
**And** calls face_memory.add_person() with all data  
**And** returns success message with person_id and sample count  
**And** returns error message if insufficient samples captured  
**And** validates name is non-empty and language is "en" or "es"

### AC7: System Initialization
**Given** all recognition components are implemented  
**When** main.py runs  
**Then** a FaceMemoryManager is created with Path("faces.json")  
**And** face_memory is passed to CameraWorker constructor  
**And** recognition_enabled is set to True on camera_worker  
**And** face_memory is added to ToolDependencies  
**And** recognition tools are registered and available to LLM  
**And** startup logs show "Face recognition system initialized"  
**And** startup logs show "Face database loaded: N people"

### AC8: End-to-End Recognition Flow
**Given** the full recognition system is running  
**When** I enroll a person with remember_face  
**Then** the person is saved to faces.json  
**And** when the same person approaches again  
**Then** they are recognized within 2-3 seconds  
**And** recognize_face tool returns their information  
**And** interaction_count increments on each recognition  
**And** last_seen timestamp updates

### AC9: Privacy and Data Management
**Given** the face database is active  
**When** I examine faces.json  
**Then** only embeddings are stored (no face images)  
**And** the file is human-readable JSON with indent=2  
**And** I can manually edit the file to correct data  
**And** corrupted database logs error and starts with empty database  
**And** all data remains local (no cloud transmission)

### AC10: Backward Compatibility
**Given** the recognition system is implemented  
**When** recognition is disabled or face_memory is None  
**Then** existing conversation app features continue working  
**And** camera tracking works normally  
**And** other tools function without errors  
**And** the app can run in simulation mode without recognition

### AC11: Testing Coverage
**Given** unit tests and integration tests are written  
**When** I run pytest  
**Then** unit tests achieve >90% coverage of memory.py  
**And** integration tests verify enrollment and recognition workflows  
**And** tests can run with mocked camera frames  
**And** all tests pass with `pytest -v`

### AC12: Documentation
**Given** face recognition is fully implemented  
**When** I read README.md and development-guide.md  
**Then** documentation includes overview of face recognition capability  
**And** installation instructions for face-recognition library  
**And** usage examples with conversation snippets  
**And** privacy notes about local storage and embeddings-only  
**And** troubleshooting guide for common issues  
**And** technical architecture overview for developers

---

## Traceability Mapping

| Acceptance Criteria | Spec Section | Components/APIs | Test Strategy |
|---------------------|--------------|-----------------|---------------|
| AC1: Dependency Installation | Dependencies | pyproject.toml, face_recognition | Manual install verification, import test |
| AC2: CRUD Operations | FaceMemoryManager API | memory.py:FaceMemoryManager | Unit tests with temp database |
| AC3: Embedding Recognition | recognize_face() method | memory.py:recognize_face() | Unit tests with known embeddings |
| AC4: Camera Integration | camera_worker extension | camera_worker.py:_perform_recognition() | Integration tests with mocked frames |
| AC5: recognize_face Tool | Tool APIs | tools/recognize_face.py | Integration tests with camera_worker |
| AC6: remember_face Tool | Tool APIs | tools/remember_face.py | Integration tests with frame capture |
| AC7: System Initialization | Workflows | main.py initialization | Integration tests, log verification |
| AC8: End-to-End Flow | Workflows 1 & 2 | Full system | E2E tests with real/mocked camera |
| AC9: Privacy & Data | Data Models, Security | faces.json schema, file permissions | Manual inspection, corruption tests |
| AC10: Backward Compatibility | Architecture | All modifications | Regression tests on existing features |
| AC11: Testing Coverage | Test Strategy | All tests | pytest with coverage plugin |
| AC12: Documentation | N/A | README, dev guide | Manual review for completeness |

---

## Risks, Assumptions, Open Questions

### Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| **dlib compilation failure on ARM64** | High - blocks installation | Medium | Provide pre-compiled wheel, document fallback installation steps |
| **Poor recognition accuracy in varying lighting** | Medium - user frustration | Medium | Require minimum 2 samples during enrollment, test in multiple lighting conditions |
| **JSON file corruption from power loss** | Medium - data loss | Low | Implement atomic writes (temp file + rename), educate users on backups |
| **Performance degradation with >100 people** | Low - outside target scale | Low | Document scale limitations (10-100 people), optimize if needed later |
| **False positives with similar faces** | Medium - privacy concern | Low | Use conservative 0.6 threshold, allow manual deletion |

### Assumptions

1. **Single robot instance** - No concurrent access to faces.json (no file locking needed)
2. **Controlled environment** - Indoor lighting, frontal face views (not outdoor/profile)
3. **User cooperation** - Users willing to face camera during enrollment
4. **ARM64 compatibility** - dlib can compile on Raspberry Pi (may be slow)
5. **Stable camera mount** - Camera position doesn't change drastically during runtime
6. **Network not required** - All processing local, no cloud dependencies
7. **English names** - JSON UTF-8 encoding supports international names

### Open Questions

| Question | Status | Decision Maker | Target Resolution |
|----------|--------|----------------|-------------------|
| Should we implement re-enrollment for improved accuracy? | Open | Product/UX | Epic 4 (future enhancement) |
| What happens with identical twins? | Open | Technical | Accept limitation, document in FAQ |
| Should we add confidence threshold to UI/logs? | Open | UX | Story 1.11 (testing phase) |
| Do we need backup/restore functionality? | Open | Product | Post-MVP (user feedback) |
| Should recognition interval be user-configurable? | Open | Product | Post-MVP (if performance issues) |

---

## Test Strategy Summary

### Unit Testing (tests/test_memory.py)

**Scope:** FaceMemoryManager class isolation

**Test Cases:**
- Database initialization (new file, existing file, corrupted file)
- Person enrollment with valid inputs
- Person enrollment with invalid inputs (empty name, invalid language)
- Embedding recognition with known distances (< threshold, > threshold, boundary)
- Interaction tracking (count increment, timestamp update)
- CRUD operations (get by ID, get by name, delete, get all)
- Edge cases (empty database, duplicate names)
- JSON serialization/deserialization

**Fixtures:**
- tmp_path for test database files
- Sample embeddings with known distances
- Mock PersonData objects

**Coverage Target:** >90% of memory.py

### Integration Testing (tests/test_recognition_integration.py)

**Scope:** Full recognition pipeline with camera_worker

**Test Cases:**
- System startup with recognition enabled
- Enrollment workflow (capture frames, extract embeddings, save to DB)
- Recognition workflow (detect face, extract embedding, match, update interaction)
- Unknown person handling
- Database persistence across restarts
- Multiple people enrolled and recognized separately
- Recognition latency measurement (<2s target)
- Tool calling (recognize_face, remember_face)

**Mocking:**
- Camera frames with test face images
- face_recognition.face_encodings() with pre-computed embeddings
- Time for controlled interval testing

**Coverage Target:** All workflows (AC8)

### End-to-End Testing (Manual)

**Scope:** Real hardware with actual faces

**Test Scenarios:**
1. First-time enrollment with good lighting
2. Recognition after 5 minutes
3. Recognition after restarting app
4. Recognition with varying lighting conditions
5. Multiple people enrolled, each recognized correctly
6. Unknown person handling
7. Poor lighting / profile view (expected failures)

**Success Criteria:**
- 85%+ accuracy in good conditions (AC3)
- <2s recognition latency (Performance NFR)
- No false positives in testing group
- Graceful degradation in poor conditions

### Regression Testing

**Scope:** Ensure existing features unaffected

**Test Cases:**
- Camera tracking works without recognition
- Other tools (camera, move_head, etc.) still function
- Simulation mode runs without recognition
- App starts with recognition disabled
- No errors in logs for existing workflows

---

## Implementation Notes

### Story Sequence (from Epic 1)

1. Story 1.1: Install face_recognition dependency
2. Story 1.2: Create FaceMemoryManager class
3. Story 1.3: Create unit tests for FaceMemoryManager
4. Story 1.4: Extend camera_worker.py with recognition state
5. Story 1.5: Implement face recognition in camera_worker
6. Story 1.6: Create recognize_face tool
7. Story 1.7: Create remember_face tool
8. Story 1.8: Extend ToolDependencies with FaceMemoryManager
9. Story 1.9: Initialize recognition system in main.py
10. Story 1.10: Add recognition tools to tool registry
11. Story 1.11: Test face recognition end-to-end
12. Story 1.12: Document face recognition usage

### Development Environment

- Python ≥3.10
- uv package manager
- pytest for testing
- mypy for type checking
- Raspberry Pi ARM64 for deployment

### Code Quality Standards

- Type hints required (mypy validation)
- Docstrings for all public methods
- pytest coverage >90% for new code
- Follow existing project code style (ruff formatting)
- No breaking changes to existing APIs

---

**Next Steps After This Epic:**

✅ Epic 1 Complete → Face recognition foundation established  
⏭️ Epic 2: Bilingual Conversation (language switching tools, auto-selection)  
⏭️ Epic 3: Logo Detection (visual query integration)  
⏭️ Epic 4: Road Ranger Profile (personality, personalized greetings)

---

_This technical specification is derived from PRD (docs/prd.md), Architecture (docs/road-ranger-architecture.md), and Epic Breakdown (docs/epics.md) documents. All design decisions trace back to functional requirements FR1-FR13, FR44-FR48, FR49, FR51-FR53._

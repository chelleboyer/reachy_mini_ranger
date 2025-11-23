# Road Ranger Assistant - Epic Breakdown

**Author:** Michelle  
**Date:** 2025-11-23  
**Project Type:** Brownfield Enhancement - CLI Application / Robotics Software  
**Target Scale:** 10-100 people (office environment)

---

## Overview

This document provides the complete epic and story breakdown for Road Ranger Assistant, decomposing the requirements from the [PRD](./prd.md) and [Architecture](./road-ranger-architecture.md) into implementable stories.

The Road Ranger Assistant transformation adds face recognition, persistent memory, bilingual conversation, and logo detection capabilities to the existing Reachy Mini conversation app. All enhancements integrate with the existing architecture (YOLO tracking, SmolVLM2 vision, tool system, profile management) while maintaining backward compatibility.

**Implementation Context:** This is a brownfield project with excellent existing infrastructure. Stories focus on extending existing components rather than building from scratch.

---

## Epic Structure

This project is organized into **4 main epics** that deliver incremental user value:

1. **Face Recognition Foundation** - Core face recognition pipeline and memory system
2. **Bilingual Conversation** - Language switching and Spanish language support  
3. **Logo Detection & Brand Awareness** - Road Ranger logo detection integration
4. **Road Ranger Profile & Personalization** - Complete profile with personalized greetings

Each epic delivers working functionality that users can experience.

---

## Functional Requirements Inventory

**From PRD - 55 Functional Requirements:**

### Face Recognition & Identity Management (FR1-FR13)
- FR1: System detects faces using YOLO
- FR2: System extracts face embeddings
- FR3: System compares embeddings to database
- FR4: 85%+ recognition accuracy
- FR5: <2s recognition latency
- FR6: Local JSON storage
- FR7: Store person data (name, embeddings, language, history)
- FR8: Handle unknown faces gracefully
- FR9: Support enrollment through conversation
- FR10: Capture 3-5 samples during enrollment
- FR11: Confirm enrollment with feedback
- FR12: Load database on startup
- FR13: Save changes immediately

### Bilingual Language Support (FR14-FR22)
- FR14: Conduct conversations in English
- FR15: Conduct conversations in Spanish
- FR16: Auto-select language from stored preference
- FR17: Switch language on-demand
- FR18: Maintain context during language switch
- FR19: Store language preference per person
- FR20: Default to English for unknown people
- FR21: Use OpenAI Realtime API language capabilities
- FR22: Bilingual prompts with truckstop personality

### Logo Detection & Brand Awareness (FR23-FR28)
- FR23: Detect Road Ranger logos using SmolVLM2
- FR24: Use visual query approach
- FR25: Integrate detection into conversation context
- FR26: Trigger brand enthusiasm
- FR27: Periodic detection (resource efficient)
- FR28: Identify logo location/description

### Personalized Greeting & Interaction (FR29-FR35)
- FR29: Greet recognized people by name
- FR30: Greet unknown people generically
- FR31: Adjust greeting based on history
- FR32: Track last_seen timestamp
- FR33: Increment interaction_count
- FR34: Personalize conversation
- FR35: Engage in truckstop-themed "shop talk"

### Tool System Extensions (FR36-FR43)
- FR36: Provide recognize_face() tool
- FR37: Tool returns name, confidence, language, history
- FR38: Provide remember_face() tool
- FR39: Tool captures samples, extracts embeddings
- FR40: Provide switch_language() tool
- FR41: Tool updates conversation prompt/behavior
- FR42: Extend camera tool with recognition metadata
- FR43: Integrate with ToolDependencies system

### Privacy & Data Management (FR44-FR48)
- FR44: Store embeddings only, not images
- FR45: Keep all data local (no cloud)
- FR46: Human-readable JSON format
- FR47: Allow manual editing
- FR48: Handle corruption gracefully

### System Integration & Compatibility (FR49-FR55)
- FR49: Maintain backward compatibility
- FR50: Integrate with profile system
- FR51: Work with existing camera_worker
- FR52: Extend tool system without breaking
- FR53: Run on CPU-only hardware
- FR54: Support robot and simulation modes
- FR55: Maintain CLI interface

---

## FR Coverage Map

**Epic 1 (Face Recognition Foundation):** FR1-FR13, FR44-FR48, FR49, FR51, FR52, FR53  
**Epic 2 (Bilingual Conversation):** FR14-FR22, FR49  
**Epic 3 (Logo Detection):** FR23-FR28, FR51, FR53  
**Epic 4 (Road Ranger Profile):** FR29-FR43, FR50, FR54, FR55

---

## Epic 1: Face Recognition Foundation

**Goal:** Enable Reachy Mini to recognize faces, remember people, and recall interaction history. Establishes the memory system that powers personalized interactions.

**User Value:** After this epic, Reachy can remember people by name and greet them accordingly - the core "compelling moment" of recognition.

**Covers FRs:** FR1-FR13, FR44-FR48, FR49, FR51-FR53

---

### Story 1.1: Install face_recognition Dependency

As a **developer**,  
I want to install the face_recognition library,  
So that the system has the capability to extract face embeddings.

**Acceptance Criteria:**

**Given** the project uses uv for dependency management  
**When** I add face-recognition>=1.3.0 to pyproject.toml dependencies  
**Then** the library installs successfully with all dependencies (dlib, cmake)

**And** I can import face_recognition in Python without errors

**And** the installation works on ARM64 architecture (Raspberry Pi)

**Prerequisites:** None (first story)

**Technical Notes:**
- Add to pyproject.toml: `face-recognition = ">=1.3.0"`
- Run: `uv pip install face-recognition`
- Verify dlib compilation completes successfully
- Test import: `python -c "import face_recognition; print(face_recognition.__version__)"`
- Document any ARM-specific installation notes in README

---

### Story 1.2: Create FaceMemoryManager Class

As a **developer**,  
I want a FaceMemoryManager class to encapsulate face database operations,  
So that face data is managed consistently and persistently.

**Acceptance Criteria:**

**Given** I need to store and retrieve face data  
**When** I create the FaceMemoryManager class in src/reachy_mini_conversation_app/memory.py  
**Then** the class provides these methods:
- `__init__(db_path: Path)` - Initialize with database file path
- `_load()` - Load faces.json, handle missing/corrupted files
- `_save()` - Save to faces.json immediately (atomic writes)
- `add_person(name, language, embeddings, notes)` - Enroll new person, return person_id
- `recognize_face(embedding, threshold)` - Match embedding, return PersonData or None
- `update_interaction(person_id)` - Increment count, update last_seen
- `get_person(person_id)` - Retrieve by ID
- `get_person_by_name(name)` - Retrieve by name (case-insensitive)
- `delete_person(person_id)` - Remove from database
- `get_all_people()` - List all enrolled people

**And** the class uses a PersonData dataclass with fields:
- person_id: str
- name: str
- language: str ("en" or "es")
- embeddings: List[List[float]] (multiple 128D vectors)
- enrolled_date: str (ISO 8601)
- last_seen: str (ISO 8601)
- interaction_count: int
- notes: str

**And** embedding matching uses Euclidean distance: `np.linalg.norm(emb1 - emb2)`

**And** recognition threshold defaults to 0.6 (distance must be < threshold)

**And** database saves are atomic (write to temp file, then rename)

**And** corrupted database logs error and starts with empty database

**Prerequisites:** Story 1.1 (face_recognition installed)

**Technical Notes:**
- File location: `src/reachy_mini_conversation_app/memory.py`
- Use Path from pathlib for cross-platform compatibility
- JSON schema defined in architecture doc section "Data Architecture"
- Distance calculation: lower distance = better match (0.0 = perfect match)
- Typical good match: distance < 0.6
- Person ID format: "person_001", "person_002", etc.
- Handle race conditions if multiple processes (file locking not needed for single robot)
- Add comprehensive docstrings
- Type hints required (mypy validation)

---

### Story 1.3: Create Unit Tests for FaceMemoryManager

As a **developer**,  
I want comprehensive unit tests for FaceMemoryManager,  
So that face database operations are reliable and correct.

**Acceptance Criteria:**

**Given** the FaceMemoryManager class is implemented  
**When** I create tests/test_memory.py  
**Then** tests cover:
- Database initialization (new file, existing file, corrupted file)
- Person enrollment with various inputs
- Embedding recognition with known distances
- Interaction tracking (count increment, timestamp update)
- CRUD operations (get, update, delete)
- Edge cases (empty DB, duplicate names, invalid embeddings)
- JSON serialization/deserialization

**And** tests use pytest fixtures for:
- Temporary test database files (cleanup after test)
- Sample embeddings (known distances for testing)
- Mock PersonData objects

**And** tests achieve >90% code coverage of memory.py

**And** all tests pass with `pytest tests/test_memory.py -v`

**Prerequisites:** Story 1.2

**Technical Notes:**
- Use pytest.fixture for test database: `@pytest.fixture def test_db(tmp_path)`
- Generate test embeddings with known distances (use numpy)
- Test with 3-4 sample people with different embeddings
- Verify distance calculations match expected values
- Test threshold boundary conditions (0.59, 0.6, 0.61)
- Mock datetime for timestamp testing
- Clean up test files in teardown

---

### Story 1.4: Extend camera_worker.py with Recognition State

As a **developer**,  
I want to add face recognition state and attributes to CameraWorker,  
So that the camera worker can track current recognition status.

**Acceptance Criteria:**

**Given** the CameraWorker class exists in camera_worker.py  
**When** I add recognition-related attributes  
**Then** the class includes:
- `face_memory: Optional[FaceMemoryManager]` - Memory manager reference
- `recognition_enabled: bool = False` - Toggle recognition on/off
- `last_recognition_time: float = 0` - Timestamp of last recognition attempt
- `recognition_interval: float = 2.0` - Seconds between recognition checks
- `current_recognized_person: Optional[PersonData] = None` - Current person
- `recognition_confidence: float = 0.0` - Match confidence (0.0-1.0)

**And** the `__init__` method accepts:
- `face_memory: Optional[FaceMemoryManager] = None`
- `recognition_enabled: bool = False`

**And** I add a getter method:
```python
def get_current_recognition(self) -> Optional[Dict]:
    """Return current recognition status for tool queries"""
    if self.current_recognized_person:
        return {
            "person_id": ...,
            "name": ...,
            "language": ...,
            "confidence": ...,
            "last_seen": ...,
            "interaction_count": ...
        }
    return None
```

**And** existing camera functionality remains unchanged

**Prerequisites:** Story 1.2

**Technical Notes:**
- File: `src/reachy_mini_conversation_app/camera_worker.py`
- Add imports: `from reachy_mini_conversation_app.memory import FaceMemoryManager, PersonData`
- Optional typing: `from typing import Optional, Dict`
- No breaking changes to existing camera_worker API
- Recognition state is additive only

---

### Story 1.5: Implement Face Recognition in camera_worker

As a **developer**,  
I want camera_worker to periodically attempt face recognition,  
So that Reachy can identify people in the camera view.

**Acceptance Criteria:**

**Given** camera_worker has recognition state (Story 1.4)  
**When** I implement the `_perform_recognition()` method  
**Then** the method:
- Checks if `recognition_enabled` is True
- Checks if enough time elapsed since `last_recognition_time` (>= `recognition_interval`)
- Extracts face region from YOLO bbox
- Calls `face_recognition.face_encodings(face_img)`
- If encoding successful, calls `face_memory.recognize_face(embedding)`
- Updates `current_recognized_person` if match found
- Updates `recognition_confidence` based on distance
- Calls `face_memory.update_interaction(person_id)` on recognition
- Updates `last_recognition_time`

**And** I integrate `_perform_recognition()` into the poll loop:
```python
if self.recognition_enabled and self.face_memory and face_detected:
    self._perform_recognition(frame, face_bbox)
```

**And** recognition runs approximately every 2-3 seconds (not every frame)

**And** recognition errors are caught and logged without crashing poll loop

**And** existing YOLO tracking continues working normally

**Prerequisites:** Story 1.4

**Technical Notes:**
- Import: `import face_recognition`
- YOLO bbox format: (x, y, w, h) in pixels
- Extract face: `face_img = frame[y:y+h, x:x+w]`
- face_encodings returns list (may be empty if face unclear)
- Handle `len(encodings) == 0` gracefully
- Calculate confidence from distance: `confidence = 1.0 - (distance / 1.2)` (clamp to 0-1)
- Log recognition attempts at DEBUG level
- Log successful recognitions at INFO level
- Use try/except around face_recognition calls

---

### Story 1.6: Create recognize_face Tool

As a **user (via LLM)**,  
I want to ask "Who is this person?" and get identification results,  
So that I can understand who Reachy is looking at.

**Acceptance Criteria:**

**Given** someone is in front of the camera  
**When** the LLM calls the `recognize_face` tool  
**Then** the tool:
- Queries camera_worker.get_current_recognition()
- Returns person's name, language preference, last seen, interaction count if recognized
- Returns "Unknown person - not in database" if not recognized
- Suggests using remember_face tool for enrollment

**And** the tool is defined in `src/reachy_mini_conversation_app/tools/recognize_face.py`

**And** the tool definition includes:
- name: "recognize_face"
- description: "Identify the person currently in front of the camera..."
- parameters: {} (no parameters required)
- run function implementation

**And** the tool is exported from tools/__init__.py

**And** error handling returns clear messages if camera unavailable

**Prerequisites:** Story 1.5

**Technical Notes:**
- File: `src/reachy_mini_conversation_app/tools/recognize_face.py`
- Follow existing tool pattern (see tools/camera.py for reference)
- Use ToolDefinition from core_tools.py
- Implementation function: `_recognize_face_impl(deps: ToolDependencies) -> str`
- Return format: clear text response suitable for LLM conversation
- Example response: "Recognized: John Doe\nLanguage preference: en\nLast seen: 2025-11-23T14:45:00\nTotal interactions: 5\nConfidence: 0.87"
- Example unknown: "Unknown person - not in database. Use remember_face to enroll them."

---

### Story 1.7: Create remember_face Tool

As a **user (via LLM)**,  
I want to say "Remember me, I'm John" and have Reachy enroll my face,  
So that Reachy will recognize me in future interactions.

**Acceptance Criteria:**

**Given** I want to enroll my face  
**When** the LLM calls `remember_face` with my name and language preference  
**Then** the tool:
- Captures 5 frames over 2.5 seconds (0.5s intervals)
- Extracts face encodings from each frame
- Requires minimum 2 successful encodings (out of 5 attempts)
- Calls face_memory.add_person() with name, language, embeddings, notes
- Returns success message with person_id and sample count
- Returns error message if insufficient samples captured

**And** the tool parameters are:
- name: string (required) - Person's full name
- language: string enum ["en", "es"] (required) - Preferred language
- notes: string (optional) - Additional notes

**And** the tool provides clear guidance if enrollment fails

**And** the LLM can explain enrollment process to user naturally

**Prerequisites:** Story 1.2, Story 1.5

**Technical Notes:**
- File: `src/reachy_mini_conversation_app/tools/remember_face.py`
- Use time.sleep(0.5) between frame captures
- Get frames via deps.camera_worker.get_latest_frame()
- Validate name is non-empty string
- Validate language is "en" or "es"
- Error messages guide next steps: "Please ensure face is clearly visible", "Try better lighting"
- Success message: "Successfully enrolled {name}! Language preference: {language}. Captured {count} face samples. Person ID: {person_id}"
- Failure message: "Error: Could not capture enough face samples (2/5). Please ensure face is clearly visible and well-lit."

---

### Story 1.8: Extend ToolDependencies with FaceMemoryManager

As a **developer**,  
I want all tools to have access to the FaceMemoryManager,  
So that recognition tools can access the face database.

**Acceptance Criteria:**

**Given** tools need face database access  
**When** I modify the ToolDependencies dataclass in tools/core_tools.py  
**Then** the dataclass includes:
- `face_memory: Optional[FaceMemoryManager] = None`
- `openai_handler: Optional[Any] = None`  (for language switching in future story)

**And** I add imports:
```python
from reachy_mini_conversation_app.memory import FaceMemoryManager
```

**And** existing tools continue working with None values

**And** type hints are correct for mypy validation

**Prerequisites:** Story 1.2

**Technical Notes:**
- File: `src/reachy_mini_conversation_app/tools/core_tools.py`
- Add to @dataclass ToolDependencies
- Use Optional[] for backward compatibility
- No breaking changes to existing tool signatures
- Will be populated in main.py in next story

---

### Story 1.9: Initialize Recognition System in main.py

As a **developer**,  
I want main.py to create and wire the face recognition system,  
So that all components are initialized and connected at startup.

**Acceptance Criteria:**

**Given** all recognition components exist  
**When** I modify main.py initialization  
**Then** the startup sequence:
- Creates FaceMemoryManager with Path("faces.json")
- Passes face_memory to CameraWorker constructor
- Sets recognition_enabled=True on camera_worker
- Adds face_memory to ToolDependencies
- Adds openai_handler to ToolDependencies (for future language switching)

**And** I add appropriate imports:
```python
from pathlib import Path
from reachy_mini_conversation_app.memory import FaceMemoryManager
```

**And** recognition is optional - if faces.json can't be loaded, log warning and continue

**And** existing functionality remains unchanged

**And** command-line arguments remain the same

**Prerequisites:** Story 1.2, Story 1.4, Story 1.8

**Technical Notes:**
- File: `src/reachy_mini_conversation_app/main.py`
- Insert after robot initialization, before camera_worker creation
- Code location: Around line 50-60 (near dependency setup)
- Handle initialization errors gracefully
- Log: "Face recognition system initialized" at INFO level
- Log: "Face database loaded: {count} people" at INFO level
- If error: "Face recognition disabled: {error}" at WARNING level

---

### Story 1.10: Add Recognition Tools to Tool Registry

As a **developer**,  
I want the recognize_face and remember_face tools registered and available,  
So that the LLM can call them during conversations.

**Acceptance Criteria:**

**Given** recognize_face and remember_face tools are implemented  
**When** I update tools/__init__.py  
**Then** the module exports:
- `recognize_face_tool`
- `remember_face_tool`

**And** I update the tool loader to include these new tools in default tool list

**And** tools appear in OpenAI function definitions sent to API

**And** I can verify tools are registered by checking tool list at startup

**Prerequisites:** Story 1.6, Story 1.7

**Technical Notes:**
- File: `src/reachy_mini_conversation_app/tools/__init__.py`
- Add imports: `from .recognize_face import recognize_face_tool`
- Add imports: `from .remember_face import remember_face_tool`
- Add to __all__ export list
- Verify in openai_realtime.py that tools appear in session configuration
- Test by running app with --debug and checking logged tool definitions

---

### Story 1.11: Test Face Recognition End-to-End

As a **developer**,  
I want to verify the complete face recognition pipeline works,  
So that I'm confident the system recognizes people correctly.

**Acceptance Criteria:**

**Given** the full recognition system is implemented  
**When** I run integration tests  
**Then** the tests verify:
- System starts successfully with face recognition enabled
- Enrollment workflow captures frames and creates database entry
- Recognition identifies enrolled person within 2-3 seconds
- Unknown person returns "not in database" result
- Database persists across app restarts
- Multiple people can be enrolled and recognized separately
- Interaction count increments on each recognition

**And** I create integration test file: tests/test_recognition_integration.py

**And** tests can run with actual camera or mocked frames

**And** test cleanup removes test database files

**Prerequisites:** Story 1.9, Story 1.10

**Technical Notes:**
- Use pytest with integration test markers: `@pytest.mark.integration`
- Mock camera frames with known face images or use test face images
- Generate test embeddings with face_recognition on test images
- Test database in temp directory (pytest tmp_path fixture)
- Verify JSON file structure matches schema
- Test recognition with same person from different angles/lighting
- Measure recognition latency (should be < 2s)
- Run with: `pytest tests/test_recognition_integration.py -v -s`

---

### Story 1.12: Document Face Recognition Usage

As a **developer/user**,  
I want clear documentation on how face recognition works,  
So that I can use and maintain the system effectively.

**Acceptance Criteria:**

**Given** face recognition is fully implemented  
**When** I update README.md  
**Then** documentation includes:
- Overview of face recognition capability
- Installation requirements (face-recognition library)
- How to enroll faces ("Remember me, I'm [name]")
- How to query recognition ("Who is this?")
- Face database location and format (faces.json)
- Privacy notes (local storage, embeddings only)
- Troubleshooting common issues

**And** I add a section to development-guide.md:
- Face recognition architecture overview
- How to modify recognition threshold
- How to debug recognition issues
- How to manage face database manually

**And** examples include conversation snippets

**Prerequisites:** Story 1.11

**Technical Notes:**
- Update README.md "Features" section
- Add "Face Recognition" heading with subsections
- Include example conversation:
  - User: "Remember me, I'm Sarah, and I prefer English"
  - Reachy: *enrolls face* "Great! I'll remember you, Sarah..."
  - User: *walks away and returns*
  - Reachy: *recognizes* "Hey Sarah! Great to see you again!"
- Document faces.json location and schema
- Note: Can edit faces.json manually if needed
- Add troubleshooting: "Face not recognized? Try better lighting, face camera directly"

---

## Epic 2: Bilingual Conversation

**Goal:** Enable Reachy to conduct conversations in both English and Spanish, automatically selecting language based on stored preferences and allowing manual switching mid-conversation.

**User Value:** After this epic, Reachy can greet people in their preferred language and switch languages on request - creating authentic personalized experiences for bilingual users.

**Covers FRs:** FR14-FR22, FR49

---

### Story 2.1: Add Language State to OpenAI Handler

As a **developer**,  
I want the OpenAI handler to track current conversation language,  
So that language can be switched dynamically during conversation.

**Acceptance Criteria:**

**Given** the AsyncStreamHandler class exists in openai_realtime.py  
**When** I add language state attributes  
**Then** the handler includes:
- `current_language: str = "en"` - Current active language
- `base_instructions: str` - Store original instructions for updates

**And** I add a method:
```python
async def update_session_instructions(self, language_directive: str) -> None:
    """Update session instructions for language switching"""
    # Send session.update event to OpenAI
    # Append language_directive to base_instructions
```

**And** the method sends a session.update event:
```json
{
  "type": "session.update",
  "session": {
    "instructions": "{base_instructions}\n\n{language_directive}"
  }
}
```

**And** existing conversation functionality remains unchanged

**Prerequisites:** None (extends existing handler)

**Technical Notes:**
- File: `src/reachy_mini_conversation_app/openai_realtime.py`
- Store base_instructions during __init__ from profile prompt
- Language directives:
  - English: "Speak in English. Use natural American English expressions appropriate for truckstop culture."
  - Spanish: "Habla en español. Usa expresiones naturales del español apropiadas para la cultura de camioneros."
- Use asyncio.create_task() to send update without blocking
- Log language changes at INFO level: "Language switched to {lang}"

---

### Story 2.2: Create switch_language Tool

As a **user (via LLM)**,  
I want to say "Switch to Spanish" or "Habla en inglés",  
So that Reachy switches conversation language immediately.

**Acceptance Criteria:**

**Given** I want to change conversation language  
**When** the LLM calls `switch_language` with "en" or "es"  
**Then** the tool:
- Validates language parameter is "en" or "es"
- Updates handler.current_language
- Calls handler.update_session_instructions() with appropriate directive
- Returns confirmation message in target language

**And** the tool is defined in `src/reachy_mini_conversation_app/tools/switch_language.py`

**And** tool parameters:
- language: string enum ["en", "es"] (required) - Target language

**And** the tool handles edge cases:
- Already in requested language → acknowledge without switching
- Invalid language code → return error with valid options

**And** conversation context is maintained across switch

**Prerequisites:** Story 2.1

**Technical Notes:**
- File: `src/reachy_mini_conversation_app/tools/switch_language.py`
- Use ToolDefinition pattern
- Implementation: `_switch_language_impl(deps: ToolDependencies, language: str) -> str`
- Access handler via deps.openai_handler
- Language directives dictionary:
  ```python
  LANGUAGE_DIRECTIVES = {
      "en": "Speak in English. Use natural American English expressions.",
      "es": "Habla en español. Usa expresiones naturales del español."
  }
  ```
- Response messages:
  - English: "Language switched to English. Continuing conversation..."
  - Spanish: "Idioma cambiado a español. Continuando conversación..."
- Log language switches for debugging

---

### Story 2.3: Implement Automatic Language Selection on Recognition

As a **user**,  
I want Reachy to automatically speak my preferred language when recognizing me,  
So that I don't have to request language changes manually.

**Acceptance Criteria:**

**Given** a person is recognized with stored language preference  
**When** camera_worker recognizes the person  
**Then** the system:
- Checks if recognized person's language != current_language
- If different, automatically calls handler.update_session_instructions()
- Switches to person's preferred language seamlessly
- Logs language switch: "Auto-switched to {lang} for {name}"

**And** language switch happens within recognition workflow (Story 1.5)

**And** switch only occurs if language actually differs (avoid redundant updates)

**And** English remains default for unknown people

**Prerequisites:** Story 2.1, Story 1.5

**Technical Notes:**
- Modify `_perform_recognition()` in camera_worker.py
- After successful recognition, check language:
  ```python
  if person.language != self.handler.current_language:
      await self.handler.update_session_instructions(
          LANGUAGE_DIRECTIVES[person.language]
      )
      self.handler.current_language = person.language
  ```
- Requires handler reference in camera_worker (add to constructor)
- Handle async context properly (camera poll loop is sync, handler method is async)
- Use asyncio.create_task() to avoid blocking poll loop

---

### Story 2.4: Create Bilingual Base Prompts

As a **developer**,  
I want bilingual conversation prompts that work naturally in both languages,  
So that Reachy's personality is consistent across English and Spanish.

**Acceptance Criteria:**

**Given** Road Ranger profile will support bilingual conversations  
**When** I create prompt content  
**Then** the base prompt includes:
- Bilingual personality description
- Instructions for natural language switching
- Truckstop-themed vocabulary in both languages
- Greeting examples in English and Spanish
- Guidance on when to use each language

**And** the prompt instructs the LLM to:
- Maintain personality across both languages
- Use appropriate cultural expressions (American English vs Spanish)
- Detect language switch requests ("Switch to...", "Habla en...")
- Call switch_language tool when requested

**And** examples show code-switching for bilingual users

**Prerequisites:** None (content creation)

**Technical Notes:**
- Will be used in Story 4.1 (Road Ranger profile creation)
- Include personality traits that work in both languages:
  - Warm, welcoming, friendly
  - Authentic truckstop hospitality
  - Enthusiastic about Road Ranger brand
  - Natural conversationalist
- English greetings: "Howdy!", "Hey there!", "Welcome!"
- Spanish greetings: "¡Hola!", "¡Bienvenido!", "¿Qué tal?"
- Truckstop vocabulary:
  - English: "on the road", "haul", "rest stop", "coffee", "shop talk"
  - Spanish: "en la carretera", "carga", "parada", "café", "charla"
- Store in separate files for now (will integrate in Story 4.1):
  - prompts/identities/road_ranger_english.txt
  - prompts/identities/road_ranger_spanish.txt

---

### Story 2.5: Test Language Switching End-to-End

As a **developer**,  
I want to verify language switching works correctly,  
So that bilingual conversations function as designed.

**Acceptance Criteria:**

**Given** bilingual system is implemented  
**When** I run integration tests  
**Then** tests verify:
- Manual language switch via switch_language tool
- Automatic language selection on recognition
- Conversation context maintained across switches
- Both English and Spanish responses work correctly
- Language preference stored during enrollment
- Multiple language switches in single conversation

**And** I create integration test: tests/test_bilingual_conversation.py

**And** tests can simulate conversation flows with language switches

**And** tests verify OpenAI session.update events are sent correctly

**Prerequisites:** Story 2.1, Story 2.2, Story 2.3

**Technical Notes:**
- Mock OpenAI handler for testing without API calls
- Test scenarios:
  1. Enroll person with Spanish preference, verify auto-switch on recognition
  2. Manually switch from English to Spanish mid-conversation
  3. Switch to already-active language (no-op)
  4. Invalid language code (error handling)
  5. Unknown person defaults to English
- Verify current_language state updates correctly
- Verify session.update events contain correct instructions
- Use pytest.mark.asyncio for async test functions

---

### Story 2.6: Document Bilingual Features

As a **user**,  
I want to understand how to use bilingual capabilities,  
So that I can have conversations in my preferred language.

**Acceptance Criteria:**

**Given** bilingual features are implemented  
**When** I update README.md  
**Then** documentation includes:
- Overview of bilingual capability (English/Spanish)
- How to set language preference during enrollment
- How to manually switch languages
- Examples of bilingual conversations
- How language is automatically selected on recognition

**And** examples show natural conversation flows:
- English user enrolled with "en"
- Spanish user enrolled with "es"
- Manual switch: "Can you speak Spanish?"
- Reachy recognizes language preference and auto-switches

**And** notes clarify that personality and truckstop theme work in both languages

**Prerequisites:** Story 2.5

**Technical Notes:**
- Add "Bilingual Conversation" section to README
- Include conversation examples:
  ```
  User: "Remember me, I'm José, and I prefer Spanish"
  Reachy: "¡Perfecto! Te recordaré, José. ¡Bienvenido!"
  
  [Later, José approaches]
  Reachy: *recognizes and auto-switches* "¡Hey José! ¡Qué bueno verte de nuevo!"
  
  User (English speaker): "Hey Reachy, can you speak Spanish?"
  Reachy: *switches* "¡Claro! Ahora hablo en español."
  ```
- Note: Both languages supported equally
- Document language codes: "en" = English, "es" = Spanish

---

## Epic 3: Logo Detection & Brand Awareness

**Goal:** Enable Reachy to detect Road Ranger logos in the camera view and respond with brand enthusiasm, creating contextual awareness of Road Ranger branding in the environment.

**User Value:** After this epic, Reachy notices and acknowledges Road Ranger branding (on clothing, items, signs), reinforcing brand connection.

**Covers FRs:** FR23-FR28, FR51, FR53

---

### Story 3.1: Add Logo Detection Method to VisionProcessor

As a **developer**,  
I want VisionProcessor to support logo detection via VLM queries,  
So that the system can identify specific logos in camera frames.

**Acceptance Criteria:**

**Given** VisionProcessor class exists in vision/processors.py  
**When** I add a detect_logo method  
**Then** the method:
- Accepts frame (np.ndarray) and logo_name (str, default="Road Ranger")
- Constructs query: "Do you see a {logo_name} logo in this image? If yes, describe its location."
- Calls existing process_frame() method with query
- Parses VLM response for logo presence (look for "yes", logo_name, location keywords)
- Returns Dict with: detected (bool), description (str), logo_name (str)

**And** the method signature:
```python
def detect_logo(self, frame: np.ndarray, logo_name: str = "Road Ranger") -> Dict[str, Any]:
    """Query VLM to detect specific logo in frame"""
```

**And** VLM timeout set appropriately (3-5 seconds acceptable)

**And** detection failures are handled gracefully (return detected=False)

**Prerequisites:** None (extends existing VisionProcessor)

**Technical Notes:**
- File: `src/reachy_mini_conversation_app/vision/processors.py`
- Use existing SmolVLM2 infrastructure
- Query examples:
  - "Do you see a Road Ranger logo in this image? If yes, describe where it is and what it looks like."
- Parsing logic:
  - detected = True if response contains "yes" or logo_name (case-insensitive)
  - detected = True if response describes specific logo features
  - detected = False if "no", "not", "don't see"
- Return format:
  ```python
  {
      "detected": True/False,
      "description": "VLM response text",
      "logo_name": "Road Ranger"
  }
  ```
- Add logging at DEBUG level: "Logo detection query: {query}", "Logo detection result: {detected}"

---

### Story 3.2: Integrate Logo Detection into Camera Tool

As a **developer**,  
I want the camera tool to include logo detection results in its context,  
So that the LLM can reference logo presence in conversations.

**Acceptance Criteria:**

**Given** logo detection method exists (Story 3.1)  
**When** camera tool processes a frame  
**Then** the tool:
- Checks if sufficient time elapsed since last logo check (5-10 seconds)
- Calls vision_processor.detect_logo(frame) periodically
- Includes logo detection result in camera tool response if detected
- Does not block or slow down camera tool execution significantly

**And** camera tool response format when logo detected:
```
[Visual context from camera]
[Logo detected: Road Ranger logo on shirt/sign/item - {description}]
```

**And** logo detection is optional - if vision_manager unavailable, skip detection

**And** logo detection errors don't crash camera tool

**Prerequisites:** Story 3.1

**Technical Notes:**
- File: `src/reachy_mini_conversation_app/tools/camera.py`
- Add state variable: `last_logo_check_time: float = 0`
- Add constant: `LOGO_CHECK_INTERVAL = 5.0`  # seconds
- In camera tool run function:
  ```python
  if deps.vision_manager and (time.time() - last_logo_check > LOGO_CHECK_INTERVAL):
      logo_result = deps.vision_manager.detect_logo(frame, "Road Ranger")
      if logo_result["detected"]:
          context += f"\n[Logo detected: {logo_result['description']}]"
      last_logo_check_time = time.time()
  ```
- Use try/except around logo detection (non-critical feature)
- Log logo detections at INFO level

---

### Story 3.3: Update Road Ranger Profile for Logo Enthusiasm

As a **developer**,  
I want the Road Ranger profile to respond enthusiastically to logo detection,  
So that Reachy acknowledges brand presence naturally.

**Acceptance Criteria:**

**Given** logo detection results appear in camera tool context  
**When** I update the Road Ranger profile prompt  
**Then** the prompt includes:
- Instructions to notice logo detection in camera context
- Guidance on expressing brand enthusiasm naturally
- Examples of responses when logo detected

**And** example responses:
- "Oh, I see you've got Road Ranger gear! Love it!"
- "Nice Road Ranger shirt! Representing the brand!"
- "Hey, that's a Road Ranger logo! We're everywhere!"

**And** responses are natural and conversational (not repetitive)

**And** logo detection doesn't dominate conversation (acknowledge once, move on)

**Prerequisites:** Story 3.2, Story 2.4 (bilingual prompts)

**Technical Notes:**
- Will be integrated in Story 4.1 (full profile creation)
- Add to prompt instructions:
  "When you see [Logo detected: ...] in camera context, acknowledge it naturally with enthusiasm. Don't repeatedly mention it - just acknowledge once and continue conversation."
- Bilingual logo responses:
  - English: "Oh, I see you've got Road Ranger gear!"
  - Spanish: "¡Oh, veo que tienes equipo de Road Ranger!"
- Store in prompt file for integration in Epic 4

---

### Story 3.4: Test Logo Detection End-to-End

As a **developer**,  
I want to verify logo detection works correctly,  
So that the system identifies logos and responds appropriately.

**Acceptance Criteria:**

**Given** logo detection is integrated  
**When** I run integration tests  
**Then** tests verify:
- VLM correctly identifies Road Ranger logo in test images
- Camera tool includes logo detection in context
- Logo detection respects 5-10 second interval
- Detection failures are handled gracefully
- Logo presence triggers appropriate LLM responses

**And** I create integration test: tests/test_logo_detection.py

**And** tests use sample images with and without Road Ranger logos

**And** tests can mock VLM responses for faster testing

**Prerequisites:** Story 3.2

**Technical Notes:**
- Use test images:
  - With Road Ranger logo (screenshot, photo, mock branding)
  - Without Road Ranger logo (blank, other brands)
- Mock SmolVLM2 responses for deterministic testing
- Verify timing between logo checks (5-10s interval)
- Test VLM timeout handling
- Test parse logic with various VLM response formats:
  - "Yes, I see a Road Ranger logo on the shirt"
  - "No logo visible"
  - "There is a Road Ranger sign in the background"
- Run with: `pytest tests/test_logo_detection.py -v`

---

### Story 3.5: Document Logo Detection Feature

As a **user**,  
I want to understand logo detection capabilities,  
So that I know how Reachy responds to Road Ranger branding.

**Acceptance Criteria:**

**Given** logo detection is implemented  
**When** I update README.md  
**Then** documentation includes:
- Overview of logo detection capability
- What triggers logo detection (Road Ranger logos in view)
- How Reachy responds (brand enthusiasm)
- Technical details (SmolVLM2, 5-10s checks)
- Examples of logo detection in conversation

**And** examples show natural interactions:
- User wears Road Ranger shirt → Reachy notices and comments
- Road Ranger sign in background → Reachy acknowledges brand

**And** notes clarify detection is periodic (not continuous)

**Prerequisites:** Story 3.4

**Technical Notes:**
- Add "Logo Detection" section to README
- Include conversation example:
  ```
  [User walks in wearing Road Ranger shirt]
  Reachy: "Hey! Oh, I see you've got Road Ranger gear on! Nice shirt!"
  User: "Yeah, I work for Road Ranger"
  Reachy: "That's awesome! We're all about supporting the Road Ranger team!"
  ```
- Clarify: Works with logos on clothing, items, signs, promotional materials
- Note: Uses vision processing, so good lighting helps
- Performance note: Checks every 5-10 seconds (not real-time) for efficiency

---

## Epic 4: Road Ranger Profile & Personalization

**Goal:** Create the complete Road Ranger Assistant profile with personality, tools, and personalized greeting behaviors that tie all features together into a cohesive experience.

**User Value:** After this epic, Reachy is a complete Road Ranger Assistant with authentic personality, personalized greetings based on recognition, and all features working together seamlessly.

**Covers FRs:** FR29-FR43, FR50, FR54, FR55

---

### Story 4.1: Create Road Ranger Profile Structure

As a **developer**,  
I want a Road Ranger profile following the existing profile pattern,  
So that all features are enabled and configured properly.

**Acceptance Criteria:**

**Given** the profile system exists  
**When** I create the Road Ranger profile  
**Then** the profile structure is:
```
src/reachy_mini_conversation_app/profiles/road_ranger/
├── __init__.py (empty or profile loader)
├── config.json (metadata)
├── prompt.txt (personality and instructions)
└── tools.py (enabled tools list)
```

**And** config.json contains:
```json
{
  "name": "Road Ranger Assistant",
  "description": "Bilingual desk companion with face recognition and truckstop personality",
  "version": "1.0",
  "author": "Michelle",
  "language_support": ["en", "es"],
  "features": [
    "face_recognition",
    "logo_detection",
    "bilingual_conversation",
    "personalized_greetings"
  ]
}
```

**And** tools.py enables all tools:
- recognize_face_tool
- remember_face_tool
- switch_language_tool
- camera_tool
- move_head_tool
- play_emotion_tool
- (other existing tools as appropriate)

**And** profile can be loaded with: `--profile road_ranger`

**Prerequisites:** Story 2.4 (bilingual prompts), Story 3.3 (logo enthusiasm)

**Technical Notes:**
- File location: `src/reachy_mini_conversation_app/profiles/road_ranger/`
- Follow existing profile pattern (see profiles/default/ for reference)
- tools.py imports all needed tools and exports as list
- __init__.py can be empty or contain profile loader logic
- Profile loads via existing profile system in config.py

---

### Story 4.2: Write Road Ranger Profile Prompt

As a **developer**,  
I want a comprehensive prompt that defines Road Ranger personality,  
So that conversations are engaging, authentic, and use all capabilities.

**Acceptance Criteria:**

**Given** all features are implemented  
**When** I write profiles/road_ranger/prompt.txt  
**Then** the prompt includes:

**Personality:**
- Warm, welcoming, authentic truckstop hospitality
- Bilingual (English/Spanish) with natural code-switching
- Enthusiastic about Road Ranger brand
- Remembers people and their preferences
- Engages in "shop talk" - trucking, logistics, road life

**Capabilities:**
- Face recognition (recognize_face tool)
- Face enrollment (remember_face tool)
- Language switching (switch_language tool)
- Logo detection awareness (camera context)
- Personalized greetings based on recognition

**Greeting Behaviors:**
- Recognized person: "Hey [name]! Great to see you again! [personalized comment]"
- Unknown person: "Howdy! I'm the Road Ranger Assistant. I don't think we've met - what's your name?"
- Returning after long time: "[name], it's been a while! [interaction_count] times we've talked!"
- First-time vs frequent visitor differentiation

**Bilingual Instructions:**
- Spanish speakers: Natural español expressions
- English speakers: American English truckstop vocabulary
- Switch seamlessly on request
- Maintain personality across languages

**Logo Detection:**
- Notice logos in camera context
- Express brand enthusiasm naturally
- Don't repeatedly mention (acknowledge once)

**Tool Usage:**
- Call recognize_face when someone approaches
- Call remember_face when asked to remember someone
- Call switch_language when language change requested
- Use camera tool for visual context

**And** prompt length is appropriate (not too long, all essential info)

**And** examples demonstrate natural conversation flow

**Prerequisites:** Story 2.4, Story 3.3

**Technical Notes:**
- File: `src/reachy_mini_conversation_app/profiles/road_ranger/prompt.txt`
- Length: ~300-500 lines (detailed but not excessive)
- Include conversation examples in both languages
- Truckstop vocabulary:
  - "on the road", "haul", "rest stop", "pit stop", "coffee break"
  - "en la carretera", "carga", "parada", "café"
- Personality traits:
  - Friendly but not overly casual
  - Professional hospitality
  - Genuine interest in people
  - Brand proud without being pushy
- Greeting templates with [placeholders] for personalization
- Clear tool calling instructions

---

### Story 4.3: Implement Personalized Greeting Logic

As a **developer**,  
I want greeting behaviors that adapt to recognition history,  
So that interactions feel personal and contextual.

**Acceptance Criteria:**

**Given** face recognition provides interaction history  
**When** the LLM receives recognition context  
**Then** the prompt guides different greeting styles based on:
- **New person** (interaction_count = 1): Warm welcome, introductory greeting
- **Returning visitor** (interaction_count = 2-5): Friendly recognition, reference previous interaction
- **Frequent visitor** (interaction_count > 5): Familiar greeting, relationship-building
- **Long absence** (last_seen > 7 days ago): "It's been a while!" acknowledgment

**And** greetings include personalization:
- Name usage: "Hey [name]!"
- Language preference: Automatic language selection
- Interaction history: "[name], this is our [count] chat!"
- Time-based: "Good to see you again today/this week!"

**And** unknown persons get welcoming introductory greeting

**And** greetings don't feel repetitive (varied phrasing)

**Prerequisites:** Story 4.2

**Technical Notes:**
- Implemented via prompt engineering (no code changes)
- Add to prompt.txt instructions:
  ```
  GREETING STRATEGY based on recognition:
  
  If interaction_count == 1 (NEW):
  - "Howdy! I'm the Road Ranger Assistant!"
  - "Welcome! I don't think we've met yet"
  
  If interaction_count 2-5 (RETURNING):
  - "Hey [name]! Good to see you again!"
  - "Hi [name]! Back so soon?"
  
  If interaction_count > 5 (FREQUENT):
  - "Hey [name]! How's it going?"
  - "[name]! My friend! What's new?"
  
  If last_seen > 7 days (LONG ABSENCE):
  - "[name]! It's been a while! How have you been?"
  - "Well look who's back! [name]!"
  
  If unknown:
  - "Howdy! I'm the Road Ranger Assistant"
  - "Welcome to Road Ranger! I don't think we've met yet"
  ```
- Include variation examples (multiple phrasings for each scenario)
- Bilingual versions for all greeting types

---

### Story 4.4: Test Road Ranger Profile End-to-End

As a **developer**,  
I want to verify the complete Road Ranger Assistant experience,  
So that all features work together seamlessly.

**Acceptance Criteria:**

**Given** the complete Road Ranger profile is implemented  
**When** I run comprehensive integration tests  
**Then** tests verify:
- Profile loads successfully with `--profile road_ranger`
- All tools are enabled and accessible
- Face recognition works during conversation
- Enrollment workflow completes successfully
- Language switching works (manual and automatic)
- Logo detection integrates with conversation
- Personalized greetings adapt to history
- Bilingual conversations flow naturally

**And** I create comprehensive test: tests/test_road_ranger_profile.py

**And** tests simulate realistic conversation flows:
1. **First Meeting:** Unknown person → Introduction → Enrollment → Confirmation
2. **Return Visit:** Recognized person → Personalized greeting → Conversation
3. **Language Switch:** English → Request Spanish → Switch → Continue
4. **Logo Detection:** Logo in view → Acknowledgment → Conversation continues

**And** tests can run with mocked components or real system

**Prerequisites:** Story 4.1, Story 4.2, Story 4.3

**Technical Notes:**
- Use pytest for test framework
- Mock OpenAI API responses for deterministic testing
- Test conversation scenarios:
  - New user enrollment flow (multiple languages)
  - Returning user recognition and greeting
  - Frequent user (5+ interactions) familiar greeting
  - Long absence (last_seen > 7 days) "been a while" greeting
  - Manual language switch mid-conversation
  - Logo detection and brand enthusiasm
- Verify tool calls happen at appropriate times
- Verify greeting personalization based on history
- Test both English and Spanish conversations
- Run with: `pytest tests/test_road_ranger_profile.py -v -s`

---

### Story 4.5: Create Road Ranger Assistant Demo Video/Scenarios

As a **developer/user**,  
I want demonstration scenarios showing Road Ranger Assistant capabilities,  
So that the value is clear and usage is understood.

**Acceptance Criteria:**

**Given** the complete system is working  
**When** I create demo materials  
**Then** documentation includes:

**Scenario 1: First Meeting**
```
[Unknown person approaches]
Reachy: "Howdy! I'm the Road Ranger Assistant! I don't think we've met yet."
User: "Hi, I'm John"
Reachy: "Nice to meet you, John! Would you like me to remember you?"
User: "Sure, remember me. I prefer English"
Reachy: [calls remember_face tool] "Great! I'll remember you, John..."
[captures face samples]
Reachy: "Perfect! I've got you John. Next time you stop by, I'll recognize you!"
```

**Scenario 2: Return Visit**
```
[John approaches]
Reachy: [calls recognize_face tool, identifies John]
Reachy: "Hey John! Great to see you again! How's everything?"
[Natural conversation follows]
```

**Scenario 3: Bilingual Interaction**
```
[Maria approaches - enrolled with Spanish preference]
Reachy: [recognizes Maria, auto-switches to Spanish]
Reachy: "¡Hola María! ¡Qué bueno verte de nuevo!"
Maria: "Hola Reachy, ¿cómo estás?"
[Conversation continues in Spanish]
```

**Scenario 4: Logo Detection**
```
[User wearing Road Ranger shirt approaches]
Reachy: "Hey! Oh, I see you've got Road Ranger gear on! Nice shirt!"
User: "Yeah, I just got it"
Reachy: "Awesome! Representing the brand! How can I help you today?"
```

**And** README.md includes these scenarios with explanations

**And** optional: Create video walkthrough if possible

**Prerequisites:** Story 4.4

**Technical Notes:**
- Update README.md with "Usage Examples" section
- Include screenshots/photos if available
- Show both English and Spanish examples
- Highlight key features:
  - Automatic recognition
  - Personalized greetings
  - Language preferences
  - Logo awareness
- Link to demo video if created
- Add "Getting Started" quick start guide

---

### Story 4.6: Final Documentation and README Updates

As a **user/developer**,  
I want complete documentation for Road Ranger Assistant,  
So that I can use, maintain, and extend the system effectively.

**Acceptance Criteria:**

**Given** all features are implemented  
**When** I update project documentation  
**Then** README.md includes:
- Project overview (what is Road Ranger Assistant)
- Key features list (face recognition, bilingual, logo detection, personalization)
- Installation instructions (dependencies, setup)
- Quick start guide (first run, enrollment, usage)
- Usage examples (scenarios from Story 4.5)
- Configuration options
- Troubleshooting section
- Privacy and data management notes

**And** development-guide.md includes:
- Architecture overview (system components)
- Face recognition system details
- Bilingual conversation implementation
- Logo detection integration
- Profile system extension guide
- Testing strategies
- Contributing guidelines

**And** Add CHANGELOG.md entry:
```markdown
## [1.0.0] - 2025-11-23 - Road Ranger Assistant

### Added
- Face recognition with face_recognition library
- Persistent face memory (faces.json)
- Bilingual conversation (English/Spanish)
- Automatic and manual language switching
- Road Ranger logo detection
- Personalized greetings based on recognition history
- Road Ranger Assistant profile

### Changed
- Extended camera_worker with periodic recognition
- Added face_memory to ToolDependencies
- Enhanced OpenAI handler with language state

### Technical Details
- New module: memory.py (FaceMemoryManager)
- New tools: recognize_face, remember_face, switch_language
- Enhanced VisionProcessor with logo detection
- Road Ranger profile with bilingual prompts
```

**And** all documentation is clear, accurate, and complete

**Prerequisites:** Story 4.5

**Technical Notes:**
- Update README.md comprehensively
- Add Table of Contents for easy navigation
- Include badges if applicable (Python version, license)
- Verify all code examples are correct
- Update development-guide.md with architecture changes
- Create/update CHANGELOG.md
- Review all documentation for accuracy
- Fix any broken links or outdated information
- Add privacy section: "All face data stored locally, embeddings only, no cloud transmission"

---

## FR Coverage Matrix

| Functional Requirement | Epic | Stories |
|------------------------|------|---------|
| FR1-FR13 (Face Recognition & Identity) | Epic 1 | 1.1-1.12 |
| FR14-FR22 (Bilingual Language) | Epic 2 | 2.1-2.6 |
| FR23-FR28 (Logo Detection) | Epic 3 | 3.1-3.5 |
| FR29-FR35 (Personalized Greetings) | Epic 4 | 4.2-4.3 |
| FR36-FR43 (Tool System) | Epic 1, 4 | 1.6-1.10, 2.2, 4.1 |
| FR44-FR48 (Privacy & Data) | Epic 1 | 1.2, 1.12 |
| FR49-FR55 (System Integration) | All Epics | Cross-cutting |

---

## Implementation Sequence

**Recommended Order:**

1. **Epic 1: Face Recognition Foundation** (12 stories)
   - Establishes core recognition capability
   - Enables memory system
   - Provides foundation for all other features

2. **Epic 2: Bilingual Conversation** (6 stories)
   - Adds language switching
   - Integrates with recognition for auto-selection
   - Independent of logo detection

3. **Epic 3: Logo Detection** (5 stories)
   - Extends vision processing
   - Adds brand awareness
   - Independent of other epics

4. **Epic 4: Road Ranger Profile** (6 stories)
   - Ties everything together
   - Creates cohesive experience
   - Delivers complete Road Ranger Assistant

**Total: 4 Epics, 29 Stories**

---

## Dependencies Between Epics

- **Epic 2** depends on Epic 1 (Story 2.3 needs recognition system)
- **Epic 3** is independent (can be done in parallel with Epic 2)
- **Epic 4** depends on all previous epics (integration epic)

**Parallel Work Opportunities:**
- Epic 2 and Epic 3 can be developed simultaneously after Epic 1 completes

---

## Summary

This epic breakdown transforms the Road Ranger Assistant PRD and Architecture into 29 implementable stories across 4 epics. Each story is:

- **Vertically sliced** - Delivers complete functionality
- **Independently valuable** - Can be tested and validated
- **Properly sized** - Completable in single focused session
- **Well documented** - Clear acceptance criteria and technical notes
- **Sequentially ordered** - No forward dependencies

The breakdown provides:
- ✅ Complete FR coverage (all 55 requirements mapped)
- ✅ Clear acceptance criteria (BDD format)
- ✅ Technical implementation guidance
- ✅ Test strategies for each story
- ✅ Documentation requirements
- ✅ Integration points with existing system

**Ready for implementation!** Each story can be assigned to development agents with confidence that requirements are clear and complete.

---

_For implementation: Use `/bmad:bmm:workflows:sprint-planning` to organize stories into sprints, then `/bmad:bmm:workflows:dev-story` to implement individual stories._

_This document was generated from PRD and Architecture through collaborative epic breakdown._

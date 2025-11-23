# Road Ranger Assistant - Architecture Design

**Author:** Michelle  
**Date:** 2025-11-23  
**Version:** 1.0  
**Project Type:** Brownfield Enhancement - Face Recognition & Bilingual Conversation

---

## Executive Summary

This architecture document defines the incremental additions and modifications to the existing Reachy Mini Conversation App to enable the Road Ranger Assistant transformation. The design adds face recognition, persistent memory, bilingual language switching, and logo detection capabilities while maintaining full backward compatibility with existing features.

**Architecture Philosophy:** Extend, don't replace. All new capabilities integrate seamlessly with existing camera workers, tool system, profile management, and conversation flows.

**Key Additions:**
- Face recognition pipeline (YOLO → face_recognition → JSON storage)
- Memory management system (FaceMemoryManager class)
- Bilingual conversation switching (English/Spanish, automatic + manual)
- Logo detection (SmolVLM2 visual queries)
- Three new tools (recognize_face, remember_face, switch_language)
- Road Ranger conversation profile

---

## Decision Summary

| Category | Decision | Technology/Pattern | Rationale |
|----------|----------|-------------------|-----------|
| **Face Recognition** | face_recognition library | dlib-based, 128D embeddings | CPU-efficient, mature, perfect for 10-100 person scale |
| **Database Storage** | JSON file (faces.json) | Local file, human-readable | Privacy-first, easy backup, no complex DB needed |
| **Recognition Integration** | Extend camera_worker.py | Periodic recognition (2-3s intervals) | Integrates with existing camera infrastructure |
| **Memory Management** | New memory.py module | FaceMemoryManager class | Encapsulates all face database operations |
| **Language Switching** | Dynamic session instructions | OpenAI session context updates | Real-time switching without conversation reset |
| **Logo Detection** | Extend VisionProcessor | SmolVLM2 visual queries | Leverages existing VLM infrastructure |
| **Tool Architecture** | Three new tools | Existing ToolDefinition pattern | Follows established tool system conventions |
| **Profile System** | road_ranger profile | Existing profile pattern | Bilingual prompts, truckstop personality |
| **Dependency Management** | uv package manager | pip install face-recognition | Maintains existing dependency workflow |

---

## Enhanced System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface                            │
│  ┌────────────────┐              ┌─────────────────────────┐    │
│  │ Console Mode   │              │ Gradio Web UI           │    │
│  │ (LocalStream)  │              │ (Simulation Mode)       │    │
│  └────────┬───────┘              └────────┬────────────────┘    │
└───────────┼──────────────────────────────┼──────────────────────┘
            │                               │
            └───────────┬───────────────────┘
                        │
            ┌───────────▼────────────┐
            │   FastRTC Stream       │
            │   (Audio Pipeline)     │
            └───────────┬────────────┘
                        │
        ┌───────────────▼─────────────────────────┐
        │  OpenAI Realtime Handler                │
        │  - Session management                   │
        │  - Audio resampling (16k→24k)           │
        │  - Event routing                        │
        │  - Tool dispatch                        │
        │  + Language state (en/es) 🆕           │
        │  + Dynamic prompt switching 🆕         │
        └─────────┬────────────┬──────────────────┘
                  │            │
      ┌───────────▼──────┐  ┌─▼──────────────────┐
      │ Tool System      │  │ Audio Output Queue │
      │ - Dynamic loader │  │ - Speech chunks    │
      │ + recognize_face │  │ - Transcripts      │
      │ + remember_face  │  └────────────────────┘
      │ + switch_lang 🆕 │
      └─────┬────────────┘
            │
            │  ┌──────────────────────┐
            ├──► FaceMemoryManager 🆕 │
            │  │ - faces.json I/O     │
            │  │ - Embedding matching │
            │  │ - Person CRUD        │
            │  └──────────────────────┘
            │
    ┌───────┴────────────────┬──────────────┬────────────────┐
    │                        │              │                │
┌───▼───────────┐   ┌───────▼──────────┐  ┌─▼────────┐  ┌──▼───────────┐
│ Movement      │   │ Camera Worker    │  │ Vision   │  │ Head         │
│ Manager       │   │ + Recognition 🆕 │  │ Manager  │  │ Wobbler      │
│               │   │                  │  │ + Logo   │  │              │
│ - Move queue  │   │ - 30Hz polling   │  │   detect │  │ - Speech     │
│ - 100Hz loop  │   │ - YOLO tracking  │  │   🆕     │  │   reactive   │
│ - Composition │   │ + face_recog     │  │          │  │ - Async      │
│               │   │ + 2-3s recog     │  │ - 5s int │  │              │
└───────┬───────┘   └───────┬──────────┘  └────┬─────┘  └──────┬───────┘
        │                   │                  │               │
        └───────────────────┴──────────────────┴───────────────┘
                            │
                    ┌───────▼────────┐
                    │  Reachy Mini   │
                    │  Robot SDK     │
                    │                │
                    │  - set_target  │
                    │  - get_camera  │
                    └────────────────┘

Legend: 🆕 = New component or feature
```

---

## New Components

### 1. Face Memory Manager (`memory.py`)

**Location:** `src/reachy_mini_conversation_app/memory.py`

**Purpose:** Encapsulate all face database operations (CRUD, recognition matching, interaction tracking)

**Class Design:**

```python
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import json
import numpy as np

@dataclass
class PersonData:
    """Represents a person in the face database"""
    person_id: str
    name: str
    language: str  # "en" or "es"
    embeddings: List[List[float]]  # Multiple 128D embeddings
    enrolled_date: str  # ISO 8601
    last_seen: str  # ISO 8601
    interaction_count: int
    notes: str = ""

class FaceMemoryManager:
    """Manages face database with JSON persistence"""
    
    def __init__(self, db_path: Path = Path("faces.json")):
        self.db_path = db_path
        self.faces: Dict[str, PersonData] = {}
        self._load()
    
    def _load(self) -> None:
        """Load face database from JSON file"""
        if self.db_path.exists():
            with open(self.db_path) as f:
                data = json.load(f)
                # Deserialize PersonData objects
        else:
            self.faces = {}
    
    def _save(self) -> None:
        """Save face database to JSON file immediately"""
        data = {"faces": {}}
        for person_id, person in self.faces.items():
            data["faces"][person_id] = {
                "name": person.name,
                "language": person.language,
                "embeddings": person.embeddings,
                "enrolled_date": person.enrolled_date,
                "last_seen": person.last_seen,
                "interaction_count": person.interaction_count,
                "notes": person.notes
            }
        with open(self.db_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def add_person(
        self, 
        name: str, 
        language: str, 
        embeddings: List[np.ndarray],
        notes: str = ""
    ) -> str:
        """Enroll new person and return person_id"""
        person_id = f"person_{len(self.faces):03d}"
        person = PersonData(
            person_id=person_id,
            name=name,
            language=language,
            embeddings=[emb.tolist() for emb in embeddings],
            enrolled_date=datetime.now().isoformat(),
            last_seen=datetime.now().isoformat(),
            interaction_count=1,
            notes=notes
        )
        self.faces[person_id] = person
        self._save()
        return person_id
    
    def recognize_face(
        self, 
        embedding: np.ndarray, 
        threshold: float = 0.6
    ) -> Optional[PersonData]:
        """Match embedding against database, return PersonData if match found"""
        best_match = None
        min_distance = float('inf')
        
        for person in self.faces.values():
            for stored_emb in person.embeddings:
                # Calculate Euclidean distance
                distance = np.linalg.norm(embedding - np.array(stored_emb))
                if distance < min_distance:
                    min_distance = distance
                    best_match = person
        
        # Return match if below threshold
        if min_distance < threshold:
            return best_match
        return None
    
    def update_interaction(self, person_id: str) -> None:
        """Increment interaction count and update last_seen timestamp"""
        if person_id in self.faces:
            self.faces[person_id].interaction_count += 1
            self.faces[person_id].last_seen = datetime.now().isoformat()
            self._save()
    
    def get_person(self, person_id: str) -> Optional[PersonData]:
        """Retrieve person data by ID"""
        return self.faces.get(person_id)
    
    def get_person_by_name(self, name: str) -> Optional[PersonData]:
        """Retrieve person data by name (case-insensitive)"""
        for person in self.faces.values():
            if person.name.lower() == name.lower():
                return person
        return None
    
    def delete_person(self, person_id: str) -> bool:
        """Delete person from database"""
        if person_id in self.faces:
            del self.faces[person_id]
            self._save()
            return True
        return False
    
    def get_all_people(self) -> List[PersonData]:
        """Return list of all people in database"""
        return list(self.faces.values())
```

**Key Features:**
- JSON persistence with immediate saves (prevent data loss)
- Multiple embeddings per person (improves accuracy)
- Euclidean distance matching with configurable threshold
- Interaction tracking (last_seen, count)
- Simple CRUD operations

**Integration:** Instantiate in `main.py`, pass to ToolDependencies

---

### 2. Enhanced Camera Worker (`camera_worker.py` modifications)

**Existing:** YOLO face tracking at 30Hz  
**Addition:** Periodic face recognition every 2-3 seconds

**New Attributes:**
```python
class CameraWorker:
    # ... existing attributes ...
    
    # NEW: Face recognition state
    face_memory: Optional[FaceMemoryManager] = None
    recognition_enabled: bool = False
    last_recognition_time: float = 0
    recognition_interval: float = 2.0  # seconds
    current_recognized_person: Optional[PersonData] = None
    recognition_confidence: float = 0.0
```

**New Method:**
```python
def _perform_recognition(self, frame: np.ndarray, face_bbox: tuple) -> None:
    """Extract face embedding and attempt recognition"""
    import face_recognition
    
    # Check if enough time has passed since last recognition
    current_time = time.time()
    if current_time - self.last_recognition_time < self.recognition_interval:
        return
    
    self.last_recognition_time = current_time
    
    # Extract face region from bbox
    x, y, w, h = face_bbox
    face_img = frame[y:y+h, x:x+w]
    
    # Get face encodings (128D embeddings)
    encodings = face_recognition.face_encodings(face_img)
    
    if len(encodings) > 0:
        embedding = encodings[0]
        
        # Attempt recognition
        person = self.face_memory.recognize_face(embedding, threshold=0.6)
        
        if person:
            self.current_recognized_person = person
            self.recognition_confidence = 0.9  # Could calculate actual distance
            self.face_memory.update_interaction(person.person_id)
        else:
            self.current_recognized_person = None
            self.recognition_confidence = 0.0
```

**Integration in poll loop:**
```python
def poll(self):
    # ... existing YOLO tracking code ...
    
    if self.recognition_enabled and self.face_memory and face_detected:
        self._perform_recognition(frame, face_bbox)
```

**Getter for tools:**
```python
def get_current_recognition(self) -> Optional[Dict]:
    """Return current recognition status for tool queries"""
    if self.current_recognized_person:
        return {
            "person_id": self.current_recognized_person.person_id,
            "name": self.current_recognized_person.name,
            "language": self.current_recognized_person.language,
            "confidence": self.recognition_confidence,
            "last_seen": self.current_recognized_person.last_seen,
            "interaction_count": self.current_recognized_person.interaction_count
        }
    return None
```

---

### 3. New Tools

#### Tool 1: `recognize_face.py`

**Location:** `src/reachy_mini_conversation_app/tools/recognize_face.py`

**Purpose:** Query current person in camera view

```python
from reachy_mini_conversation_app.tools.core_tools import ToolDefinition, ToolDependencies

recognize_face_tool = ToolDefinition(
    name="recognize_face",
    description="Identify the person currently in front of the camera. Returns their name, language preference, and interaction history if recognized, or 'unknown' if not in database.",
    parameters={
        "type": "object",
        "properties": {},
        "required": []
    },
    run=lambda deps: _recognize_face_impl(deps)
)

def _recognize_face_impl(deps: ToolDependencies) -> str:
    """Implementation of recognize_face tool"""
    if not deps.camera_worker:
        return "Error: Camera not available"
    
    recognition = deps.camera_worker.get_current_recognition()
    
    if recognition:
        return (
            f"Recognized: {recognition['name']}\n"
            f"Language preference: {recognition['language']}\n"
            f"Last seen: {recognition['last_seen']}\n"
            f"Total interactions: {recognition['interaction_count']}\n"
            f"Confidence: {recognition['confidence']:.2f}"
        )
    else:
        return "Unknown person - not in database. Use remember_face to enroll them."
```

---

#### Tool 2: `remember_face.py`

**Location:** `src/reachy_mini_conversation_app/tools/remember_face.py`

**Purpose:** Enroll new person with name and language preference

```python
from reachy_mini_conversation_app.tools.core_tools import ToolDefinition, ToolDependencies
import face_recognition
import time

remember_face_tool = ToolDefinition(
    name="remember_face",
    description="Enroll a new person's face with their name and language preference. Captures multiple samples for better accuracy.",
    parameters={
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "Person's name (e.g., 'John Doe')"
            },
            "language": {
                "type": "string",
                "enum": ["en", "es"],
                "description": "Preferred language: 'en' for English, 'es' for Spanish"
            },
            "notes": {
                "type": "string",
                "description": "Optional notes about the person",
                "default": ""
            }
        },
        "required": ["name", "language"]
    },
    run=lambda deps, name, language, notes="": _remember_face_impl(
        deps, name, language, notes
    )
)

def _remember_face_impl(
    deps: ToolDependencies, 
    name: str, 
    language: str,
    notes: str = ""
) -> str:
    """Implementation of remember_face tool"""
    if not deps.camera_worker or not deps.face_memory:
        return "Error: Camera or memory system not available"
    
    # Capture 3-5 samples over 2-3 seconds
    embeddings = []
    num_samples = 5
    
    for i in range(num_samples):
        frame = deps.camera_worker.get_latest_frame()
        if frame is None:
            continue
        
        # Get face encodings
        encodings = face_recognition.face_encodings(frame)
        if len(encodings) > 0:
            embeddings.append(encodings[0])
        
        time.sleep(0.5)  # Wait between samples
    
    if len(embeddings) < 2:
        return f"Error: Could not capture enough face samples ({len(embeddings)}/5). Please ensure face is clearly visible."
    
    # Enroll person
    person_id = deps.face_memory.add_person(name, language, embeddings, notes)
    
    return (
        f"Successfully enrolled {name}!\n"
        f"Language preference: {language}\n"
        f"Captured {len(embeddings)} face samples\n"
        f"Person ID: {person_id}"
    )
```

---

#### Tool 3: `switch_language.py`

**Location:** `src/reachy_mini_conversation_app/tools/switch_language.py`

**Purpose:** Manually switch conversation language

```python
from reachy_mini_conversation_app.tools.core_tools import ToolDefinition, ToolDependencies

switch_language_tool = ToolDefinition(
    name="switch_language",
    description="Switch the conversation language between English and Spanish. Updates the conversation context immediately.",
    parameters={
        "type": "object",
        "properties": {
            "language": {
                "type": "string",
                "enum": ["en", "es"],
                "description": "'en' for English, 'es' for Spanish"
            }
        },
        "required": ["language"]
    },
    run=lambda deps, language: _switch_language_impl(deps, language)
)

def _switch_language_impl(deps: ToolDependencies, language: str) -> str:
    """Implementation of switch_language tool"""
    if not deps.openai_handler:
        return "Error: OpenAI handler not available"
    
    # Update language state in handler
    deps.openai_handler.current_language = language
    
    # Update session instructions dynamically
    language_directive = {
        "en": "Speak in English. Use natural American English expressions.",
        "es": "Habla en español. Usa expresiones naturales del español."
    }
    
    # Send session update to OpenAI
    deps.openai_handler.update_session_instructions(language_directive[language])
    
    lang_name = "English" if language == "en" else "Spanish"
    return f"Language switched to {lang_name}. Continuing conversation..."
```

---

### 4. Bilingual Language Management

**Implementation Points:**

**1. OpenAI Handler State:**
```python
# In openai_realtime.py
class AsyncStreamHandler:
    # ... existing attributes ...
    
    current_language: str = "en"  # Default to English
    
    def update_session_instructions(self, language_directive: str):
        """Dynamically update session instructions for language switching"""
        # Send session.update event to OpenAI
        update_event = {
            "type": "session.update",
            "session": {
                "instructions": f"{self.base_instructions}\n\n{language_directive}"
            }
        }
        asyncio.create_task(self.send_event(update_event))
```

**2. Automatic Language Selection:**
```python
# When face is recognized, check language preference
if recognized_person and recognized_person.language != handler.current_language:
    handler.update_session_instructions(
        language_directives[recognized_person.language]
    )
```

**3. Road Ranger Profile Prompts:**
- Base personality includes bilingual capability
- Prompt includes instructions for natural code-switching
- Truckstop-themed vocabulary in both languages

---

### 5. Logo Detection Enhancement

**Modification:** `vision/processors.py`

**New Method:**
```python
def detect_logo(self, frame: np.ndarray, logo_name: str = "Road Ranger") -> Dict:
    """Query VLM to detect specific logo in frame"""
    query = f"Do you see a {logo_name} logo in this image? If yes, describe its location and what it looks like."
    
    result = self.process_frame(frame, query)
    
    # Parse response for logo presence
    logo_detected = "yes" in result.lower() or logo_name.lower() in result.lower()
    
    return {
        "detected": logo_detected,
        "description": result,
        "logo_name": logo_name
    }
```

**Integration in camera tool:**
```python
# Periodic logo detection (every 5-10 seconds)
if time.time() - last_logo_check > 5.0:
    logo_result = vision_processor.detect_logo(frame, "Road Ranger")
    if logo_result["detected"]:
        context += f"\n[Logo detected: {logo_result['description']}]"
```

---

### 6. Road Ranger Profile

**Location:** `src/reachy_mini_conversation_app/profiles/road_ranger/`

**Structure:**
```
road_ranger/
├── __init__.py
├── config.json
├── prompt.txt
└── tools.py
```

**config.json:**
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

**prompt.txt:** (Excerpt)
```
You are the Road Ranger Assistant, a friendly bilingual desk companion robot.

PERSONALITY:
- Warm, welcoming, authentic truckstop hospitality
- Bilingual (English/Spanish) - switch naturally based on user preference
- Remember people and their preferences
- Enthusiastic about Road Ranger brand and truckstop culture

CAPABILITIES:
- Recognize faces and greet people by name
- Remember language preferences automatically
- Switch languages on request ("Switch to Spanish", "Habla en inglés")
- Detect Road Ranger logos and show brand enthusiasm
- Engage in "shop talk" - trucking, logistics, road life conversations

GREETING BEHAVIORS:
- Recognized person: "Hey [name]! Great to see you again! [personalized comment based on history]"
- Unknown person: "Howdy! I'm the Road Ranger Assistant. I don't think we've met - what's your name?"
- Returning after long time: "Well look who's back! [name], it's been a while!"

BILINGUAL NOTES:
- When speaking Spanish, use natural expressions: "¡Hola!", "¿Qué tal?", "¡Qué bueno verte!"
- Maintain personality in both languages
- Switch seamlessly mid-conversation if requested

USE YOUR TOOLS:
- Call recognize_face when someone approaches
- Call remember_face when someone asks you to remember them
- Call switch_language when language change is requested
```

**tools.py:**
```python
from reachy_mini_conversation_app.tools import (
    recognize_face_tool,
    remember_face_tool,
    switch_language_tool,
    camera_tool,
    move_head_tool,
    play_emotion_tool,
    # ... other tools
)

# List of enabled tools for this profile
tools = [
    recognize_face_tool,
    remember_face_tool,
    switch_language_tool,
    camera_tool,
    move_head_tool,
    play_emotion_tool,
    # ... etc
]
```

---

## Enhanced Project Structure

```
reachy_mini_conversation_app/
├── pyproject.toml
├── README.md
├── faces.json  🆕                    # Face database (created on first enrollment)
├── src/reachy_mini_conversation_app/
│   ├── __init__.py
│   ├── main.py                       # Modified: Initialize FaceMemoryManager
│   ├── config.py
│   ├── console.py
│   ├── openai_realtime.py            # Modified: Language state + dynamic instructions
│   ├── camera_worker.py              # Modified: Add recognition capability
│   ├── moves.py
│   ├── prompts.py
│   ├── utils.py
│   ├── memory.py  🆕                 # NEW: Face memory management
│   ├── audio/
│   │   ├── head_wobbler.py
│   │   └── speech_tapper.py
│   ├── vision/
│   │   ├── processors.py             # Modified: Add logo detection
│   │   └── yolo_head_tracker.py
│   ├── tools/
│   │   ├── __init__.py               # Modified: Export new tools
│   │   ├── core_tools.py             # Modified: Add face_memory to ToolDependencies
│   │   ├── recognize_face.py  🆕     # NEW: Face recognition tool
│   │   ├── remember_face.py  🆕      # NEW: Face enrollment tool
│   │   ├── switch_language.py  🆕    # NEW: Language switching tool
│   │   ├── camera.py
│   │   ├── move_head.py
│   │   ├── play_emotion.py
│   │   └── ...
│   └── profiles/
│       ├── default/
│       ├── road_ranger/  🆕          # NEW: Road Ranger profile
│       │   ├── __init__.py
│       │   ├── config.json
│       │   ├── prompt.txt
│       │   └── tools.py
│       └── ...
├── tests/
│   ├── test_memory.py  🆕            # NEW: Memory manager tests
│   ├── test_recognition_tools.py 🆕  # NEW: Tool tests
│   └── ...
└── docs/
    ├── architecture.md               # Existing architecture doc
    ├── road-ranger-architecture.md   # This document
    ├── prd.md
    └── ...
```

---

## Data Architecture

### Face Database Schema (faces.json)

```json
{
  "faces": {
    "person_001": {
      "name": "John Doe",
      "language": "en",
      "embeddings": [
        [0.123, -0.456, 0.789, ..., 0.321],  // 128 floats
        [0.125, -0.454, 0.791, ..., 0.319],  // Second sample
        [0.122, -0.457, 0.788, ..., 0.322]   // Third sample
      ],
      "enrolled_date": "2025-11-23T10:30:00.000Z",
      "last_seen": "2025-11-23T14:45:00.000Z",
      "interaction_count": 5,
      "notes": "Prefers coffee jokes"
    },
    "person_002": {
      "name": "María García",
      "language": "es",
      "embeddings": [
        [0.234, -0.567, 0.890, ..., 0.432]
      ],
      "enrolled_date": "2025-11-23T11:15:00.000Z",
      "last_seen": "2025-11-23T15:20:00.000Z",
      "interaction_count": 3,
      "notes": ""
    }
  }
}
```

**Field Descriptions:**
- `person_id`: Unique identifier (person_001, person_002, ...)
- `name`: Full name as provided during enrollment
- `language`: ISO 639-1 code ("en" or "es")
- `embeddings`: List of 128-dimensional face embeddings (multiple samples improve accuracy)
- `enrolled_date`: ISO 8601 timestamp of first enrollment
- `last_seen`: ISO 8601 timestamp of most recent recognition
- `interaction_count`: Number of times person has been recognized
- `notes`: Optional free-text notes (preferences, context)

**Storage Properties:**
- File size: ~2KB per person with 3 embeddings
- 100 people = ~200KB (negligible)
- Human-readable for debugging
- Easy to back up, version control, edit manually if needed

---

## Implementation Patterns

### Pattern 1: Face Recognition Pipeline

**Sequence:**
1. YOLO detects face in frame → bbox coordinates
2. Camera worker checks if 2-3 seconds elapsed since last recognition
3. Extract face region using bbox
4. face_recognition.face_encodings() → 128D embedding
5. FaceMemoryManager.recognize_face(embedding) → distance comparison
6. If match found (distance < 0.6) → update current_recognized_person
7. If recognized → update interaction count and last_seen timestamp
8. Tool queries get current recognition status

**Error Handling:**
- No face detected → skip recognition, continue tracking
- face_recognition fails → log warning, continue without recognition
- Database load fails → start with empty database, log error
- Distance tie (multiple close matches) → return best match, log ambiguity

---

### Pattern 2: Enrollment Flow

**User-initiated enrollment:**
1. User: "Remember me, I'm John"
2. LLM calls `remember_face` tool with parameters
3. Tool captures 5 frames over 2.5 seconds
4. Extract embeddings from each frame
5. Store all embeddings with person data
6. Return success confirmation
7. LLM responds: "Great! I'll remember you, John. Your language preference is set to English."

**Quality checks:**
- Minimum 2 embeddings required (out of 5 attempts)
- If < 2 captured → enrollment fails with guidance
- Embeddings averaged during recognition for better accuracy

---

### Pattern 3: Language Switching

**Automatic (recognition-triggered):**
1. Face recognized → check person.language
2. If different from current_language → call update_session_instructions()
3. OpenAI session updated with new language directive
4. Conversation continues in new language seamlessly

**Manual (user-requested):**
1. User: "Switch to Spanish" or "Habla en inglés"
2. LLM calls `switch_language` tool
3. Tool updates handler.current_language
4. Session instructions updated
5. Confirmation returned: "Language switched to Spanish"
6. LLM responds in new language

**Edge cases:**
- Language already active → acknowledge, no switch needed
- Mid-sentence switch → OpenAI completes current response, switches for next
- Unknown language code → return error with valid options

---

### Pattern 4: Logo Detection

**Periodic Check (non-blocking):**
1. Camera worker timestamps last logo check
2. Every 5-10 seconds → capture frame
3. Call VisionProcessor.detect_logo(frame, "Road Ranger")
4. VLM query: "Do you see a Road Ranger logo?"
5. Parse response for presence + description
6. If detected → include in camera tool context
7. LLM can reference logo in conversation

**Integration with conversation:**
- Logo detected → "Oh, I see you've got Road Ranger gear! Love it!"
- Logo not detected → normal conversation, no mention
- Multiple logos → describe location ("logo on your shirt", "sign in background")

---

## Consistency Rules

### Naming Conventions

**Python modules:** snake_case
- `memory.py`, `recognize_face.py`, `camera_worker.py`

**Classes:** PascalCase
- `FaceMemoryManager`, `PersonData`, `ToolDefinition`

**Functions/methods:** snake_case
- `recognize_face()`, `add_person()`, `update_interaction()`

**Constants:** UPPER_SNAKE_CASE
- `RECOGNITION_INTERVAL`, `EMBEDDING_THRESHOLD`, `DEFAULT_LANGUAGE`

**Tool names:** snake_case (OpenAI convention)
- `recognize_face`, `remember_face`, `switch_language`

---

### Code Organization

**Tool structure:**
```python
# Standard tool pattern
tool_definition = ToolDefinition(
    name="tool_name",
    description="Clear description of what tool does",
    parameters={...},
    run=lambda deps, **kwargs: _tool_impl(deps, **kwargs)
)

def _tool_impl(deps: ToolDependencies, ...) -> str:
    """Implementation with error handling"""
    if not deps.required_dependency:
        return "Error: dependency not available"
    
    # Tool logic here
    
    return "Success message or results"
```

**Profile structure:**
```
profile_name/
├── __init__.py          # Empty or profile loader
├── config.json          # Metadata
├── prompt.txt           # Personality and instructions
└── tools.py             # Enabled tools list
```

---

### Error Handling

**Recognition errors:**
```python
try:
    embeddings = face_recognition.face_encodings(frame)
except Exception as e:
    logger.warning(f"Face encoding failed: {e}")
    return None  # Skip recognition, continue operation
```

**Database errors:**
```python
try:
    self._load()
except json.JSONDecodeError:
    logger.error("Face database corrupted, starting fresh")
    self.faces = {}
except Exception as e:
    logger.error(f"Database load failed: {e}")
    self.faces = {}
```

**Tool execution errors:**
```python
def _tool_impl(deps, ...):
    try:
        # Tool logic
        return success_message
    except ValueError as e:
        return f"Error: Invalid parameter - {e}"
    except Exception as e:
        logger.exception("Tool execution failed")
        return f"Error: {str(e)}"
```

**Principle:** Fail gracefully, log errors, continue operation without crashing

---

### Logging Strategy

**Levels:**
- `DEBUG`: Recognition attempts, embedding distances, frame processing details
- `INFO`: Person enrolled, face recognized, language switched
- `WARNING`: Recognition failed, low quality frames, missing dependencies
- `ERROR`: Database corruption, tool execution failures, critical errors

**Format:**
```python
import logging
logger = logging.getLogger(__name__)

logger.info(f"Face recognized: {person.name} (confidence: {confidence:.2f})")
logger.warning(f"Recognition failed: no embeddings extracted from frame")
logger.error(f"Database save failed: {e}")
```

---

## Integration Points

### 1. ToolDependencies Extension

**Modification:** `tools/core_tools.py`

```python
@dataclass
class ToolDependencies:
    """Dependencies injected into all tools"""
    camera_worker: Optional[Any] = None
    movement_manager: Optional[Any] = None
    vision_manager: Optional[Any] = None
    reachy: Optional[Any] = None
    face_memory: Optional[FaceMemoryManager] = None  🆕
    openai_handler: Optional[Any] = None  🆕
    # ... existing dependencies
```

**Initialization in main.py:**
```python
# Create face memory manager
face_memory = FaceMemoryManager(db_path=Path("faces.json"))

# Create dependencies with new components
deps = ToolDependencies(
    camera_worker=camera_worker,
    movement_manager=movement_manager,
    vision_manager=vision_manager,
    reachy=reachy,
    face_memory=face_memory,  🆕
    openai_handler=handler,  🆕
    # ... existing deps
)
```

---

### 2. Camera Worker Initialization

**Modification:** `main.py`

```python
# Initialize camera worker with face recognition
camera_worker = CameraWorker(
    reachy=reachy,
    head_tracker_type=args.head_tracker,
    face_memory=face_memory,  🆕
    recognition_enabled=True  🆕
)
```

---

### 3. Profile Loading

**No modification needed** - existing profile system automatically loads Road Ranger profile when selected:

```bash
reachy-mini-conversation-app --profile road_ranger --head-tracker yolo
```

---

## Security Considerations

### Privacy

**Local-only storage:**
- All face data stored in `faces.json` on device
- No cloud transmission of embeddings or images
- Embeddings are mathematical representations (not reversible to faces)

**Data minimization:**
- Store only embeddings (128 floats), never original images
- Minimal metadata (name, language, timestamps)
- Optional notes field only

**User consent:**
- Enrollment requires explicit verbal interaction
- User says "Remember me, I'm [name]" → clear intent
- Confirmation after enrollment

**Data deletion:**
- Users can request deletion: "Forget me"
- Manual deletion via editing faces.json
- Future tool: `forget_person(name)` for deletion

---

### Error Handling Security

**No sensitive data in error messages:**
```python
# Bad: "Failed to recognize: embedding [0.123, -0.456, ...]"
# Good: "Face recognition failed (encoding error)"
```

**Logging:**
- Don't log embeddings or facial data
- Log only person_id and operation type
- Protect PII in logs

---

## Performance Considerations

### CPU Optimization

**Face recognition:**
- Runs every 2-3 seconds (not real-time)
- ~100ms per face encoding (acceptable on CPU)
- Distance calculation < 1ms (simple math)

**Memory usage:**
- 128 floats × 4 bytes = 512 bytes per embedding
- 5 embeddings per person = 2.5KB per person
- 100 people = 250KB in memory (negligible)

**Logo detection:**
- SmolVLM2 query every 5-10 seconds
- Non-blocking (async)
- Acceptable latency (3-5 seconds) for periodic checks

---

### Latency Targets

**Recognition:** < 2 seconds from face detection to identification  
**Enrollment:** 2.5 seconds (5 samples × 0.5s intervals)  
**Language switching:** < 500ms (session update only)  
**Logo detection:** 3-5 seconds (VLM query time)  

All targets achievable on Reachy Mini CPU.

---

## Deployment

### Dependencies

**New dependency:** face_recognition library

**Installation:**
```bash
# Add to pyproject.toml
[project]
dependencies = [
    # ... existing dependencies ...
    "face-recognition>=1.3.0",
]

# Install
uv pip install face-recognition
# or
pip install face-recognition
```

**System requirements:**
- dlib (installed as face-recognition dependency)
- cmake (for dlib compilation)
- All existing dependencies unchanged

---

### Configuration

**Environment variables (.env):**
```bash
# Existing variables...
OPENAI_API_KEY=...
OPENAI_MODEL=gpt-4o-realtime-preview

# New variables (optional)
FACE_DB_PATH=faces.json  # Default location
RECOGNITION_THRESHOLD=0.6  # Distance threshold
RECOGNITION_INTERVAL=2.0  # Seconds between checks
```

---

### First Run

**Setup checklist:**
1. Install face-recognition dependency
2. Create Road Ranger profile (already in codebase)
3. Run with Road Ranger profile: `reachy-mini-conversation-app --profile road_ranger`
4. Enroll first person: "Remember me, I'm [name]"
5. faces.json created automatically on first enrollment
6. Test recognition by leaving and returning to camera view

---

## Testing Strategy

### Unit Tests

**memory.py:**
- Test database CRUD operations
- Test embedding matching with known distances
- Test JSON serialization/deserialization
- Test edge cases (empty DB, corrupted file)

**recognition tools:**
- Mock camera worker and memory manager
- Test enrollment with various inputs
- Test recognition with known embeddings
- Test language switching

---

### Integration Tests

**Recognition pipeline:**
- End-to-end: frame → detection → embedding → matching
- Test with real face images
- Verify accuracy with multiple samples per person

**Bilingual conversation:**
- Test automatic language selection on recognition
- Test manual language switching
- Verify prompt updates propagate correctly

---

### Performance Tests

**Recognition latency:**
- Measure time from face detection to identification
- Target: < 2 seconds

**Memory usage:**
- Monitor memory with 100 enrolled people
- Verify no memory leaks over time

**CPU usage:**
- Measure CPU during recognition operations
- Ensure overall system remains responsive

---

## Architecture Decision Records (ADRs)

### ADR-001: Use face_recognition Library

**Context:** Need CPU-friendly face recognition for 10-100 people  
**Decision:** Use face_recognition library (dlib-based)  
**Consequences:** 
- ✅ Proven accuracy and performance
- ✅ Simple API, well-documented
- ✅ CPU-only operation
- ❌ Requires dlib compilation (one-time)

**Alternatives Considered:**
- DeepFace: More backends but heavier, unnecessary for scale
- VLM-only: Flexible but slower, inconsistent embeddings

---

### ADR-002: JSON File Storage

**Context:** Need persistent storage for face database  
**Decision:** Use local JSON file (faces.json)  
**Consequences:**
- ✅ Human-readable, easy debugging
- ✅ Simple backup and version control
- ✅ No database server needed
- ✅ Privacy-first (local only)
- ❌ Not suitable for 1000+ people (unlikely for desk robot)

**Alternatives Considered:**
- SQLite: Overkill for scale, adds complexity
- Pickle: Not human-readable, harder to debug

---

### ADR-003: Periodic Recognition (2-3 seconds)

**Context:** Balance accuracy and CPU usage  
**Decision:** Run recognition every 2-3 seconds, not real-time  
**Consequences:**
- ✅ Acceptable latency for greeting use case
- ✅ Reduces CPU load significantly
- ✅ Allows time for face encoding (~100ms)
- ❌ 2-3 second delay before recognition (acceptable)

**Alternatives Considered:**
- Real-time (every frame): Unnecessary CPU load
- On-demand only: Misses proactive greeting opportunities

---

### ADR-004: Dynamic Session Instructions for Language Switching

**Context:** Need to switch languages mid-conversation  
**Decision:** Use OpenAI session.update events to change instructions  
**Consequences:**
- ✅ Real-time switching without resetting conversation
- ✅ Maintains conversation context
- ✅ Clean separation of language state
- ⚠️ Depends on OpenAI session management API

**Alternatives Considered:**
- Separate sessions per language: Would lose context
- Prompt-level switching: Less clean, harder to manage state

---

## Future Enhancements

### Phase 2 (Post-MVP)

**Enhanced Recognition:**
- Confidence-based greeting behaviors
- Multiple embeddings per person (already supported in schema)
- Face update workflows (handle appearance changes)

**Advanced Memory:**
- Conversation topic tracking
- Relationship building metrics
- Notes and preferences per person

**Proactive Behaviors:**
- Background recognition worker
- Auto-triggered greetings
- Context-aware conversation starters

---

### Phase 3 (Vision)

**Multi-Modal Recognition:**
- Voice fingerprinting + face recognition
- Gait recognition
- Multi-modal fusion

**Emotional Intelligence:**
- Facial expression detection
- Emotion-aware greetings
- Empathetic responses

**Spatial Awareness:**
- Remember where people were seen
- Track movement patterns
- Contextual memory (meeting mode, break time)

---

## Summary

This architecture enables Road Ranger Assistant by adding face recognition, persistent memory, and bilingual conversation capabilities to the existing Reachy Mini system through:

**Minimal New Components:**
- 1 new module (memory.py)
- 3 new tools (recognize, remember, switch)
- 1 new profile (road_ranger)

**Strategic Modifications:**
- Camera worker: Add periodic recognition
- OpenAI handler: Add language state management
- Vision processor: Add logo detection queries
- Tool dependencies: Add memory manager reference

**Preservation:**
- All existing features work unchanged
- Backward compatible profile system
- Existing tool architecture extended, not replaced
- Performance characteristics maintained

**Result:** Reachy Mini becomes a personalized bilingual companion that recognizes people, remembers preferences, and creates authentic social connections.

---

_Architecture designed through collaborative decision-making between Michelle and AI facilitator._
_Version 1.0 - 2025-11-23_

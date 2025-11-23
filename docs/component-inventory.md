# Component Inventory - Reachy Mini Conversation App

**Generated:** 2025-11-23  
**Purpose:** Detailed catalog of all application components

## Table of Contents

- [Core Application Components](#core-application-components)
- [Motion System Components](#motion-system-components)
- [Vision System Components](#vision-system-components)
- [Audio System Components](#audio-system-components)
- [Tool System Components](#tool-system-components)
- [Profile System Components](#profile-system-components)
- [Utility Components](#utility-components)

---

## Core Application Components

### main.py
**Type:** Entry Point  
**Lines:** ~140  
**Purpose:** Application bootstrap, dependency injection, lifecycle management

**Key Functions:**
- `main()`: Primary entry point
- `update_chatbot()`: Gradio chatbot update handler

**Dependencies:**
- reachy_mini SDK
- fastrtc.Stream
- gradio
- All subsystem managers

**Responsibilities:**
- CLI argument parsing
- Robot initialization
- Service creation and wiring
- Worker thread startup
- Graceful shutdown handling

---

### config.py
**Type:** Configuration Management  
**Lines:** ~50  
**Purpose:** Environment variable loading and validation

**Configuration Class:**
- `Config`: Singleton configuration object

**Required Variables:**
- `OPENAI_API_KEY`: OpenAI API access (raises RuntimeError if missing)

**Optional Variables:**
- `MODEL_NAME`: Realtime model name (default: gpt-realtime)
- `HF_HOME`: Hugging Face cache directory (default: ./cache)
- `HF_TOKEN`: Hugging Face API token
- `LOCAL_VISION_MODEL`: Local VLM path (default: SmolVLM2-2.2B)
- `REACHY_MINI_CUSTOM_PROFILE`: Profile name for customization

---

### openai_realtime.py
**Type:** Integration Layer  
**Lines:** ~390  
**Purpose:** OpenAI realtime API WebSocket management and event routing

**Main Class:**
- `OpenaiRealtimeHandler(AsyncStreamHandler)`: FastRTC integration

**Key Methods:**
- `start_up()`: Connection lifecycle with retry logic
- `resample_audio()`: 16kHz → 24kHz linear interpolation
- `_run_realtime_session()`: Single session management
- Event handlers for audio, transcripts, tool calls

**Connection Features:**
- Max 3 reconnection attempts
- Exponential backoff with jitter
- Session configuration update
- Audio format negotiation

**Event Types Handled:**
- `input_audio_buffer.speech_started`
- `response.audio.delta`
- `response.audio_transcript.delta`
- `response.function_call_arguments.delta`
- `response.done`

---

### console.py
**Type:** Console Interface  
**Lines:** ~100  
**Purpose:** Console mode stream implementation for non-Gradio operation

**Main Class:**
- `LocalStream`: Console-based audio interaction

**Features:**
- Direct microphone/speaker access
- No web UI overhead
- Terminal-based operation

---

### utils.py
**Type:** Utility Functions  
**Lines:** ~150  
**Purpose:** Shared helper functions

**Key Functions:**
- `parse_args()`: CLI argument parsing
- `setup_logger()`: Logging configuration
- `handle_vision_stuff()`: Vision manager initialization based on flags

**CLI Arguments:**
- `--head-tracker {yolo,mediapipe}`: Face tracking backend
- `--no-camera`: Disable camera
- `--local-vision`: Use local VLM instead of gpt-realtime
- `--gradio`: Launch web UI
- `--debug`: Verbose logging

---

### prompts.py
**Type:** Prompt Management  
**Lines:** ~80  
**Purpose:** Load and process conversation prompts with placeholder expansion

**Key Functions:**
- `get_session_instructions()`: Load profile instructions with placeholder resolution
- `expand_placeholders()`: Replace `[filename]` references with content from prompts/

**Features:**
- Recursive placeholder expansion
- Nested path support (e.g., `[identities/witty_identity]`)
- Profile-specific instruction loading

---

## Motion System Components

### moves.py
**Type:** Motion Control System  
**Lines:** 818  
**Purpose:** Sophisticated movement orchestration with queued primary moves and additive offsets

**Main Class:**
- `MovementManager`: Central movement coordinator

**Move Classes:**
- `BreathingMove`: Idle breathing with interpolation to neutral
- `GotoPoseQueueMove`: Move to specific head pose
- (Uses external `Move` class from reachy_mini SDK)

**Key Methods:**
- `queue_move(move)`: Add primary move to queue
- `set_speech_offsets(x, y, z, roll, pitch, yaw)`: Speech wobble
- `set_face_tracking_offsets(x, y, z, roll, pitch, yaw)`: Face tracking
- `mark_activity()`: Reset idle timer
- `set_listening_state(listening)`: Freeze/unfreeze antennas
- `_control_loop()`: 100Hz worker thread

**Architecture:**
- Sequential primary move queue
- Additive secondary offsets (world frame)
- Phase-aligned 100Hz control loop
- Idle behavior after 10s inactivity
- Listening state management for antennas

**Configuration Constants:**
- `CONTROL_LOOP_FREQUENCY_HZ = 100.0`
- `IDLE_DELAY_SECONDS = 10.0`
- `ANTENNA_BLEND_DURATION = 1.0`

---

### dance_emotion_moves.py
**Type:** Move Wrappers  
**Lines:** ~120  
**Purpose:** Wrap external dance and emotion libraries for queue integration

**Classes:**
- `DanceQueueMove(Move)`: Dance library integration
- `EmotionQueueMove(Move)`: Emotion playback integration

**Features:**
- Wraps `reachy_mini_dances_library.collection.dance`
- Loads emotion clips from Hugging Face dataset
- Implements `get_target_at_t()` for queue compatibility

---

## Vision System Components

### camera_worker.py
**Type:** Camera Management  
**Lines:** 235  
**Purpose:** Continuous camera polling, frame buffering, face tracking integration

**Main Class:**
- `CameraWorker`: Thread-safe camera worker

**Key Methods:**
- `get_latest_frame()`: Thread-safe frame retrieval (BGR format)
- `get_face_tracking_offsets()`: Current 6DOF tracking deltas
- `set_head_tracking_enabled(bool)`: Toggle tracking
- `working_loop()`: Main 30Hz+ polling thread

**Threading:**
- Dedicated worker thread
- Thread-safe frame storage with locks
- Independent from main application loop

**Face Tracking Features:**
- Smooth interpolation with 2s delay
- 1s interpolation back to neutral when face lost
- Configurable tracking backends (YOLO, MediaPipe)
- 6DOF offset output (x, y, z, roll, pitch, yaw)

**State Management:**
- `is_head_tracking_enabled`: Toggle flag
- `last_face_detected_time`: Tracking state
- `interpolation_start_time`: Smooth return timing
- `face_tracking_offsets`: Current deltas

---

### vision/processors.py
**Type:** Vision Processing  
**Lines:** 331  
**Purpose:** SmolVLM2 model loading and image inference

**Classes:**
- `VisionConfig`: Configuration dataclass
- `VisionProcessor`: Model inference handler
- `VisionManager`: Background worker thread

**VisionProcessor Methods:**
- `initialize()`: Load model and processor
- `process_image(cv2_image, prompt)`: Run inference with retry logic
- `_determine_device()`: Auto-select CUDA/MPS/CPU

**Device Strategy:**
- CUDA: bfloat16 with flash_attention_2
- MPS (Apple Silicon): float32
- CPU: float32 fallback

**Features:**
- Automatic device selection
- Retry logic with exponential backoff (max 3 attempts)
- JPEG compression for efficient processing
- Configurable max tokens and quality

**VisionManager:**
- Background thread for periodic queries (default 5s interval)
- Latest frame processing
- Async integration with camera worker

---

### vision/yolo_head_tracker.py
**Type:** Face Detection  
**Lines:** ~150  
**Purpose:** YOLOv8 face detection and tracking

**Main Class:**
- `YoloHeadTracker`: Face detection implementation

**Features:**
- YOLOv8 model loading from Ultralytics
- Bounding box to 3D offset conversion
- Smooth filtering and tracking
- CPU-friendly operation

**Methods:**
- `detect_face(frame)`: Returns bounding box
- `calculate_offsets(bbox)`: Converts to 6DOF offsets

---

## Audio System Components

### audio/head_wobbler.py
**Type:** Speech Reactivity  
**Lines:** ~180  
**Purpose:** Speech-synchronized head wobble

**Main Class:**
- `HeadWobbler`: Async worker for audio reactivity

**Key Methods:**
- `start()`: Start worker thread
- `stop()`: Stop worker thread
- `_wobble_loop()`: Main processing loop
- Internal: Speech amplitude → wobble offsets

**Features:**
- Real-time speech energy detection
- Smoothed wobble calculations
- Configurable amplitude and responsiveness
- Offsets applied via `MovementManager.set_speech_offsets()`

**Integration:**
- Receives audio chunks from OpenAI handler
- Calculates wobble based on speech amplitude
- Updates movement manager with offsets

---

### audio/speech_tapper.py
**Type:** Alternative Speech Reactivity  
**Lines:** ~100  
**Purpose:** Tap-based speech reactivity

**Main Class:**
- `SpeechTapper`: Discrete tap-based motion

**Features:**
- Detects speech energy peaks
- Applies discrete tap motions
- Alternative to continuous wobble

---

## Tool System Components

### tools/core_tools.py
**Type:** Plugin Framework  
**Lines:** 225  
**Purpose:** Base tool class, dynamic loading, function calling infrastructure

**Base Class:**
- `Tool(abc.ABC)`: Abstract base for all tools

**Required Attributes:**
- `name: str`: Tool identifier
- `description: str`: LLM description
- `parameters_schema: Dict`: JSON Schema

**Required Method:**
- `async __call__(deps: ToolDependencies, **kwargs)`: Execution entry point

**ToolDependencies Dataclass:**
- `reachy_mini`: Robot instance
- `movement_manager`: Motion control
- `camera_worker`: Camera and tracking (optional)
- `vision_manager`: Vision processing (optional)
- `head_wobbler`: Audio reactivity (optional)
- `motion_duration_s`: Default motion duration

**Dynamic Loading:**
- `_load_profile_tools()`: Load from profile `tools.txt`
- Resolution order: Profile custom tools → Shared library
- `get_tool_specs()`: Generate LLM function calling specs
- `dispatch_tool_call()`: Async tool execution

---

### Built-in Tools

#### tools/camera.py
**Purpose:** Capture frame and vision query  
**Parameters:** `question` (string)  
**Returns:** Image description or base64 encoded frame  
**Dependencies:** CameraWorker, VisionManager (optional)

#### tools/dance.py
**Purpose:** Play choreographed dance move  
**Parameters:** `move` (string, default: random), `repeat` (int, default: 1)  
**Returns:** Queue status  
**Available Moves:** 20+ including simple_nod, headbanger_combo, groovy_sway_and_roll, etc.

#### tools/stop_dance.py
**Purpose:** Clear dance move queue  
**Parameters:** None  
**Returns:** Clear status

#### tools/play_emotion.py
**Purpose:** Play emotion from HF dataset  
**Parameters:** `emotion` (string)  
**Returns:** Queue status  
**Dependencies:** HF_TOKEN, emotions dataset

#### tools/stop_emotion.py
**Purpose:** Clear emotion queue  
**Parameters:** None  
**Returns:** Clear status

#### tools/move_head.py
**Purpose:** Move head to position  
**Parameters:** `direction` (string: left/right/up/down/front)  
**Returns:** Queue status

#### tools/head_tracking.py
**Purpose:** Enable/disable face tracking  
**Parameters:** `enabled` (boolean)  
**Returns:** Tracking state  
**Dependencies:** CameraWorker with head tracker

#### tools/do_nothing.py
**Purpose:** Explicit idle instruction  
**Parameters:** None  
**Returns:** Acknowledgment

#### tools/accent_switcher.py
**Purpose:** Change voice accent (experimental)  
**Parameters:** `accent` (string)  
**Returns:** Status  
**Dependencies:** OpenAI connection

---

## Profile System Components

### profiles/default/
**Type:** Default Profile  
**Files:**
- `instructions.txt`: Standard conversation prompt
- `tools.txt`: All tools enabled

### profiles/emotion_reader/
**Type:** Custom Profile  
**Purpose:** Emotion-focused interactions  
**Files:**
- `instructions.txt`: Emotion-centric prompt
- `tools.txt`: Emotion-specific tool subset

### profiles/accent_switching/
**Type:** Feature Profile  
**Purpose:** Multi-accent voice demonstration  
**Files:**
- `instructions.txt`: Accent-aware prompt
- `tools.txt`: Includes accent_switcher

### profiles/example/
**Type:** Reference Implementation  
**Purpose:** Custom tool example  
**Files:**
- `instructions.txt`: Example prompt with placeholders
- `tools.txt`: Includes custom tool
- `sweep_look.py`: Custom tool implementation (head sweep)

---

## Utility Components

### Shared Prompts Library (`prompts/`)

**Structure:**
```
prompts/
├── default_prompt.txt                 # Base conversation prompt
├── passion_for_lobster_jokes.txt      # Example behavior modifier
├── behaviors/                         # Behavioral instructions
│   └── (behavior prompt files)
└── identities/                        # Character personas
    └── (identity prompt files)
```

**Usage:**
- Referenced via `[filename]` or `[subfolder/filename]` in instructions.txt
- Automatically expanded by prompts.py
- Enables prompt reusability across profiles

### Images (`images/`)

**Files:**
- `user_avatar.png`: User avatar for Gradio chatbot
- `reachymini_avatar.png`: Robot avatar for Gradio chatbot

**Usage:**
- Loaded in main.py for Gradio chatbot configuration
- Provides visual identity in web UI

---

## Component Dependencies

```
main.py
├── config.py
├── openai_realtime.py
│   ├── prompts.py
│   └── tools/core_tools.py
│       └── [All tool modules]
├── moves.py
│   └── dance_emotion_moves.py
├── camera_worker.py
│   └── vision/yolo_head_tracker.py
├── vision/processors.py
└── audio/head_wobbler.py
```

## Component Statistics

| Category | Count | Total Lines |
|----------|-------|-------------|
| **Core Application** | 6 | ~1000 |
| **Motion System** | 2 | ~940 |
| **Vision System** | 3 | ~700 |
| **Audio System** | 2 | ~280 |
| **Tool System** | 11 | ~900 |
| **Profile System** | 4 profiles | ~200 |
| **Utilities** | 2 | ~230 |
| **TOTAL** | ~30 modules | ~4250+ |

---

**Generated by:** BMad Documentation System  
**Version:** 1.0  
**Date:** 2025-11-23

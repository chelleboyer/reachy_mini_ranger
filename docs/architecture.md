# Reachy Mini Conversation App - Architecture Documentation

**Project Type:** Python CLI Application for Robotics  
**Generated:** 2025-11-23  
**Status:** Deep Scan Complete

## Executive Summary

The Reachy Mini Conversation App is a real-time conversational AI system for the Reachy Mini robot, combining OpenAI's realtime API, vision processing, and choreographed motion control. The application enables natural voice conversations with visual perception capabilities while managing complex robot motion through a layered architecture.

**Key Characteristics:**
- Real-time audio streaming with low-latency bidirectional communication
- Multi-modal AI (voice + vision) with optional local processing
- Sophisticated motion control system with primary/secondary move composition
- Plugin architecture for custom conversation profiles and tools
- Async/threaded architecture for concurrent camera, motion, and audio processing

## Technology Stack

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| **Language** | Python | 3.10+ | Primary implementation language |
| **AI/ML** | OpenAI Realtime API | gpt-realtime | Real-time conversation and vision |
| **AI/ML** | SmolVLM2 | 2.2B-Instruct | Local vision processing (optional) |
| **AI/ML** | YOLOv8 | ultralytics | Face detection and tracking |
| **Audio** | FastRTC | 0.0.33+ | Low-latency audio streaming |
| **Audio** | aiortc | 1.13.0+ | WebRTC audio processing |
| **Web UI** | Gradio | 5.49.0+ | Web interface for simulation mode |
| **Vision** | OpenCV | 4.12.0+ | Camera capture and image processing |
| **Vision** | MediaPipe | 0.10.14+ | Alternative face tracking |
| **ML Framework** | PyTorch | - | Local vision model inference |
| **ML Framework** | Transformers | - | Hugging Face model loading |
| **Robotics** | reachy_mini | 1.0.0.rc4+ | Robot control SDK |
| **Robotics** | reachy_mini_dances_library | - | Choreographed dance moves |
| **Robotics** | reachy_mini_toolbox | - | Utility functions and MediaPipe tracker |
| **Data** | numpy | - | Numerical computations and pose math |
| **Data** | scipy | - | Spatial transformations and interpolation |
| **Config** | python-dotenv | - | Environment variable management |
| **Dev Tools** | pytest | - | Testing framework |
| **Dev Tools** | ruff | 0.12.0 | Linting and formatting |
| **Dev Tools** | mypy | 1.18.2 | Static type checking |

## Architecture Pattern

**Pattern:** Layered Event-Driven Architecture with Async Worker Threads

The system follows a layered design separating concerns across:

1. **Application Layer** - Entry point, CLI parsing, service orchestration
2. **Integration Layer** - OpenAI realtime handler, tool dispatch, event routing
3. **Business Logic Layer** - Movement management, vision processing, audio reactivity
4. **Hardware Abstraction Layer** - Robot control, camera capture

**Key Architectural Principles:**

- **Event-Driven:** OpenAI realtime events trigger tool calls and responses
- **Async/Threaded:** Independent worker threads for camera, motion, audio wobble
- **Queued Execution:** Movement queue ensures sequential primary moves
- **Additive Composition:** Secondary offsets (speech, face-tracking) blend with primary poses
- **Plugin System:** Custom profiles with tools and instructions

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface                            │
│  ┌────────────────┐              ┌─────────────────────────┐    │
│  │ Console Mode   │              │ Gradio Web UI           │    │
│  │ (LocalStream)  │              │ (Simulation Required)   │    │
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
        ┌───────────────▼─────────────────┐
        │  OpenAI Realtime Handler        │
        │  - Session management           │
        │  - Audio resampling (16k→24k)   │
        │  - Event routing                │
        │  - Tool dispatch                │
        └─────────┬────────────┬──────────┘
                  │            │
      ┌───────────▼──────┐  ┌─▼──────────────────┐
      │ Tool System      │  │ Audio Output Queue │
      │ - Dynamic loader │  │ - Speech chunks    │
      │ - Profile-based  │  │ - Transcripts      │
      └─────┬────────────┘  └────────────────────┘
            │
    ┌───────┴────────────────┬──────────────┬────────────────┐
    │                        │              │                │
┌───▼───────────┐   ┌───────▼──────┐  ┌───▼──────┐  ┌─────▼────────┐
│ Movement      │   │ Camera       │  │ Vision   │  │ Head         │
│ Manager       │   │ Worker       │  │ Manager  │  │ Wobbler      │
│               │   │              │  │          │  │              │
│ - Move queue  │   │ - 30Hz poll  │  │ - VLM    │  │ - Speech     │
│ - 100Hz loop  │   │ - Tracking   │  │ - 5s int │  │   reactive   │
│ - Composition │   │ - Buffering  │  │          │  │ - Async      │
└───────┬───────┘   └───────┬──────┘  └────┬─────┘  └──────┬───────┘
        │                   │              │               │
        └───────────────────┴──────────────┴───────────────┘
                            │
                    ┌───────▼────────┐
                    │  Reachy Mini   │
                    │  Robot SDK     │
                    │                │
                    │  - set_target  │
                    │  - get_camera  │
                    └────────────────┘
```

## Core Components

### 1. Main Entry Point (`main.py`)

**Responsibility:** Application bootstrap, service initialization, lifecycle management

**Key Functions:**
- Parse CLI arguments (--gradio, --head-tracker, --local-vision, --no-camera, --debug)
- Initialize robot connection (ReachyMini SDK)
- Create and wire dependencies (ToolDependencies dataclass)
- Start async workers (MovementManager, CameraWorker, HeadWobbler, VisionManager)
- Launch stream interface (Gradio UI or LocalStream console)
- Handle graceful shutdown

**Dependencies:**
- `reachy_mini`: Robot control
- `fastrtc.Stream`: Audio streaming setup
- `gradio`: Web UI (optional)
- Service threads: movement, camera, vision, audio

### 2. OpenAI Realtime Handler (`openai_realtime.py`)

**Responsibility:** Manage OpenAI realtime WebSocket connection, event routing, audio processing

**Key Features:**
- AsyncStreamHandler implementation for FastRTC integration
- Audio resampling (16kHz input → 24kHz for OpenAI)
- Event handling: speech_started, audio transcripts, tool calls, responses
- Retry logic with exponential backoff for connection failures
- Base64 image encoding for vision requests

**Event Flow:**
1. User speech → `input_audio_buffer.speech_started` → clear output queue
2. Tool call event → `dispatch_tool_call()` → execute tool async
3. Audio response → chunk to output queue → play through speaker
4. Transcripts → send to Gradio chatbot (if enabled)

**Connection Management:**
- Max 3 reconnection attempts on unexpected closures
- Jittered exponential backoff (1s, 2s, 4s)
- Session update with instructions, audio config, tool specs

### 3. Movement Manager (`moves.py`)

**Responsibility:** Orchestrate robot motion with queued primary moves and additive secondary offsets

**Architecture:**
- **100Hz Control Loop:** Phase-aligned via monotonic clock
- **Primary Move Queue:** Sequential execution (dances, emotions, goto poses, breathing)
- **Secondary Offsets:** Additive blending (speech wobble, face tracking)
- **Idle Behavior:** Automatic breathing after 10s inactivity (unless listening)

**Move Types:**

| Type | Description | Blocking | Examples |
|------|-------------|----------|----------|
| Primary | Main choreography, mutually exclusive | Sequential | Dance, emotion, goto pose, breathing |
| Secondary | Additive offsets applied to primary | Concurrent | Speech wobble, face tracking |

**Key Methods:**
- `queue_move(move)`: Add primary move to queue
- `set_speech_offsets()`: Update speech-reactive wobble (from HeadWobbler)
- `set_face_tracking_offsets()`: Update face-tracking offsets (from CameraWorker)
- `mark_activity()`: Reset idle timer
- `set_listening_state()`: Freeze/unfreeze antennas during user speech

**Safety Features:**
- Interpolation to avoid pose jumps
- Listening state freezes antennas
- Rate-limited error logging for set_target failures
- World-frame offset composition for predictable blending

### 4. Camera Worker (`camera_worker.py`)

**Responsibility:** Continuous camera polling, frame buffering, face tracking integration

**Threading Model:**
- Dedicated worker thread running at 30Hz+
- Thread-safe frame access via locks
- Latest frame always available for tool calls

**Face Tracking:**
- Supports YOLO (local) or MediaPipe (reachy_mini_toolbox) backends
- Smooth interpolation with 2s delay before returning to neutral
- Outputs 6DOF offsets (x, y, z, roll, pitch, yaw) in world frame
- Can be toggled on/off via tool call

**Key Methods:**
- `get_latest_frame()`: Thread-safe frame retrieval (BGR format)
- `get_face_tracking_offsets()`: Current tracking deltas
- `set_head_tracking_enabled(bool)`: Enable/disable tracking
- `working_loop()`: Main polling and tracking logic

**States:**
- Face detected → apply offsets immediately
- Face lost → wait 2s → interpolate back to neutral over 1s

### 5. Tool System (`tools/`)

**Responsibility:** Dynamic tool loading, LLM function calling, extensibility

**Plugin Architecture:**
- Base class: `Tool` (abstract with `name`, `description`, `parameters_schema`, `__call__`)
- Profile-based loading from `tools.txt` (one tool per line, `#` for comments)
- Resolution order: Custom profile tools → shared library tools

**Core Tools:**

| Tool | Purpose | Async | Dependencies |
|------|---------|-------|--------------|
| `camera` | Capture frame, vision query | Yes | CameraWorker, VisionManager |
| `dance` | Queue choreographed moves | Yes | MovementManager, dances_library |
| `stop_dance` | Clear dance queue | Yes | MovementManager |
| `play_emotion` | Play emotion from HF dataset | Yes | MovementManager, HF_TOKEN |
| `stop_emotion` | Clear emotion queue | Yes | MovementManager |
| `move_head` | Queue head pose change | Yes | MovementManager |
| `head_tracking` | Enable/disable face tracking | Yes | CameraWorker |
| `do_nothing` | Explicit idle instruction | Yes | None |
| `accent_switcher` | Change voice accent (experimental) | Yes | OpenAI connection |

**Custom Tools:**
- Implement `Tool` subclass in profile folder (e.g., `profiles/example/sweep_look.py`)
- Automatic discovery and registration
- Access to full `ToolDependencies` for robot control

### 6. Vision System (`vision/`)

**Responsibility:** Image processing, face detection, visual question answering

**Components:**

#### VisionProcessor (`vision/processors.py`)
- SmolVLM2 model loading and inference
- Device selection: CUDA > MPS > CPU
- Periodic vision queries (default 5s interval)
- Retry logic with error handling
- JPEG compression for efficient processing

**Device Strategy:**
- CUDA: bfloat16 with flash_attention_2
- MPS (Apple Silicon): float32
- CPU: float32 fallback

#### Head Trackers (`vision/yolo_head_tracker.py`)
- YOLOv8 face detection model
- Bounding box → 3D offset calculation
- Smooth filtering and tracking

#### VisionManager
- Background thread for periodic queries
- Latest frame processing with configurable interval
- Integration with VisionProcessor

### 7. Audio Reactivity (`audio/`)

**Responsibility:** Speech-synchronized head motion

#### HeadWobbler (`audio/head_wobbler.py`)
- Real-time speech amplitude → head wobble offsets
- Async worker thread
- Smoothed wobble with configurable amplitude
- Offsets applied via `MovementManager.set_speech_offsets()`

#### SpeechTapper (`audio/speech_tapper.py`)
- Alternative: tap-based speech reactivity
- Detects speech energy and applies discrete taps

### 8. Profile System (`profiles/`)

**Responsibility:** Custom conversation personalities and tool sets

**Profile Structure:**
```
profiles/<profile_name>/
├── instructions.txt      # Main prompt with [placeholder] for shared prompts
├── tools.txt            # Enabled tools list (one per line)
└── custom_tool.py       # Optional custom tool implementations
```

**Shared Prompts:** `prompts/` directory
- `behaviors/` - Behavioral instructions
- `identities/` - Character personas
- Plain `.txt` files referenced via `[filename]` or `[subfolder/filename]`

**Activation:**
- Set `REACHY_MINI_CUSTOM_PROFILE=<name>` in `.env`
- Defaults to `default` profile if unset

**Examples:**
- `default/` - Standard conversation
- `emotion_reader/` - Emotion-focused interactions
- `accent_switching/` - Multi-accent voice support
- `example/` - Reference implementation with custom tool

### 9. Configuration (`config.py`)

**Responsibility:** Environment variables, configuration management

**Required:**
- `OPENAI_API_KEY`: OpenAI API access

**Optional:**
- `MODEL_NAME`: Realtime model override (default: gpt-realtime)
- `HF_HOME`: Hugging Face cache directory (default: ./cache)
- `HF_TOKEN`: Hugging Face API token
- `LOCAL_VISION_MODEL`: Local vision model path (default: SmolVLM2-2.2B)
- `REACHY_MINI_CUSTOM_PROFILE`: Profile name

## Data Architecture

### Motion Data Flow

```
Primary Move Queue → Current Move → Pose at t
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │  Pose Composition     │
                          │  compose_world_offset │
                          └───────────────────────┘
                                      │
                          ┌───────────┴───────────┐
                          │                       │
                    Speech Offsets        Face Tracking Offsets
                    (HeadWobbler)        (CameraWorker)
                          │                       │
                          └───────────┬───────────┘
                                      │
                                      ▼
                              Final Target Pose
                                      │
                                      ▼
                          ReachyMini.set_target()
```

### Vision Data Flow

```
Camera (30Hz) → Frame Buffer → Latest Frame
                                      │
                    ┌─────────────────┴─────────────────┐
                    │                                   │
                    ▼                                   ▼
            Tool Call (camera)                  VisionManager
                    │                           (periodic 5s)
                    ▼                                   │
            VisionProcessor                             │
            or gpt-realtime                            │
                    │                                   │
                    └─────────────┬─────────────────────┘
                                  │
                                  ▼
                          Image Description
                                  │
                                  ▼
                         OpenAI Response
```

### Face Tracking Data Flow

```
Camera Frame → Head Tracker (YOLO/MediaPipe)
                      │
                      ▼
            Face Bounding Box / Landmarks
                      │
                      ▼
        Offset Calculation (x,y,z,roll,pitch,yaw)
                      │
                      ▼
          Smooth Filtering & Interpolation
                      │
                      ▼
        CameraWorker.face_tracking_offsets
                      │
                      ▼
    MovementManager.set_face_tracking_offsets()
                      │
                      ▼
          Applied as Secondary Offset
```

## API Design

### Tool Call Interface

All tools follow the OpenAI function calling specification:

```python
{
    "type": "function",
    "name": "tool_name",
    "description": "Tool description for LLM",
    "parameters": {
        "type": "object",
        "properties": {
            "param_name": {
                "type": "string",
                "description": "Parameter description"
            }
        },
        "required": ["param_name"]
    }
}
```

**Execution:**
```python
async def __call__(self, deps: ToolDependencies, **kwargs) -> Dict[str, Any]:
    # Tool logic
    return {"status": "success", "data": "..."}
```

### Movement Queue Interface

```python
# Queue a primary move
movement_manager.queue_move(move: Move)

# Set secondary offsets
movement_manager.set_speech_offsets(x, y, z, roll, pitch, yaw)
movement_manager.set_face_tracking_offsets(x, y, z, roll, pitch, yaw)

# Activity and state management
movement_manager.mark_activity()
movement_manager.set_listening_state(listening: bool)
```

### Camera Worker Interface

```python
# Get latest frame (thread-safe)
frame = camera_worker.get_latest_frame()  # Returns NDArray[np.uint8] in BGR

# Face tracking control
camera_worker.set_head_tracking_enabled(True/False)
offsets = camera_worker.get_face_tracking_offsets()  # Returns (x,y,z,roll,pitch,yaw)
```

## Source Tree Analysis

```
reachy_mini_conversation_app/
├── .env.example                      # Environment variable template
├── pyproject.toml                    # Project metadata and dependencies
├── README.md                         # Main documentation
├── QUICKSTART_ACCENT_SWITCHING.md    # Accent feature guide
├── src/
│   └── reachy_mini_conversation_app/
│       ├── __init__.py
│       ├── main.py                   # ⚙️ Application entry point
│       ├── config.py                 # 🔧 Configuration management
│       ├── openai_realtime.py        # 🤖 OpenAI realtime handler
│       ├── moves.py                  # 🎭 Movement management system (818 lines)
│       ├── camera_worker.py          # 📷 Camera polling and tracking (235 lines)
│       ├── console.py                # 💻 Console mode stream implementation
│       ├── utils.py                  # 🛠️ Utility functions
│       ├── prompts.py                # 📝 Prompt loading and management
│       ├── dance_emotion_moves.py    # 💃 Dance/emotion move wrappers
│       ├── Voice Accent Switching.md # 📄 Accent switching documentation
│       │
│       ├── tools/                    # 🔌 Plugin system for LLM tools
│       │   ├── __init__.py
│       │   ├── core_tools.py         # Base Tool class, dynamic loader
│       │   ├── camera.py             # Camera capture + vision query
│       │   ├── dance.py              # Choreographed dance moves
│       │   ├── stop_dance.py         # Clear dance queue
│       │   ├── play_emotion.py       # Emotion playback from HF
│       │   ├── stop_emotion.py       # Clear emotion queue
│       │   ├── move_head.py          # Head pose changes
│       │   ├── head_tracking.py      # Enable/disable face tracking
│       │   ├── do_nothing.py         # Explicit idle
│       │   └── accent_switcher.py    # Voice accent control
│       │
│       ├── vision/                   # 👁️ Vision processing subsystem
│       │   ├── __init__.py
│       │   ├── processors.py         # SmolVLM2 vision processor
│       │   └── yolo_head_tracker.py  # YOLOv8 face detection
│       │
│       ├── audio/                    # 🔊 Audio reactivity subsystem
│       │   ├── __init__.py
│       │   ├── head_wobbler.py       # Speech-synchronized wobble
│       │   └── speech_tapper.py      # Tap-based speech reactivity
│       │
│       ├── profiles/                 # 🎨 Custom conversation profiles
│       │   ├── __init__.py
│       │   ├── default/              # Default profile
│       │   │   ├── instructions.txt
│       │   │   └── tools.txt
│       │   ├── emotion_reader/       # Emotion-focused profile
│       │   ├── accent_switching/     # Multi-accent profile
│       │   └── example/              # Reference with custom tool
│       │       ├── instructions.txt
│       │       ├── tools.txt
│       │       └── sweep_look.py     # Custom tool example
│       │
│       ├── prompts/                  # 📚 Shared prompt library
│       │   ├── default_prompt.txt
│       │   ├── passion_for_lobster_jokes.txt
│       │   ├── behaviors/            # Behavioral instructions
│       │   └── identities/           # Character personas
│       │
│       └── images/                   # 🖼️ UI assets
│           ├── user_avatar.png
│           └── reachymini_avatar.png
│
├── tests/                            # 🧪 Test suite
│   ├── conftest.py
│   ├── test_openai_realtime.py
│   └── audio/
│       └── test_head_wobbler.py
│
├── cache/                            # 💾 Hugging Face model cache
│   └── hub/
│       └── datasets--pollen-robotics--reachy-mini-emotions-library/
│
└── docs/                             # 📖 Documentation
    ├── assets/
    │   ├── conversation_app_arch.svg
    │   └── reachy_mini_dance.gif
    └── sprint-artifacts/             # BMM workflow tracking
```

## Development Workflow

### Prerequisites

- Python 3.10 or higher
- Reachy Mini robot (physical or simulator)
- OpenAI API key

### Installation

**Using uv (recommended):**
```bash
uv venv --python 3.12.1
source .venv/bin/activate
uv sync --extra all_vision --group dev
```

**Using pip:**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[all_vision,dev]
```

### Configuration

1. Copy `.env.example` to `.env`
2. Set `OPENAI_API_KEY=your_key_here`
3. (Optional) Configure `HF_TOKEN`, `MODEL_NAME`, `REACHY_MINI_CUSTOM_PROFILE`

### Running

**Hardware with face tracking:**
```bash
reachy-mini-conversation-app --head-tracker yolo
```

**Simulation mode (requires Gradio):**
```bash
reachy-mini-conversation-app --gradio
```

**Local vision processing:**
```bash
reachy-mini-conversation-app --local-vision
```

**Audio-only (no camera):**
```bash
reachy-mini-conversation-app --no-camera
```

### Development Commands

**Linting and formatting:**
```bash
ruff check .
ruff format .
```

**Type checking:**
```bash
mypy src/
```

**Testing:**
```bash
pytest
pytest tests/audio/  # Specific module
```

**Pre-commit hooks:**
```bash
pre-commit install
pre-commit run --all-files
```

## Deployment Architecture

### Local Development

- Direct connection to Reachy Mini via SDK
- Console mode for voice interaction
- Local camera and microphone

### Simulation Mode

- Requires `--gradio` flag
- Web UI at http://127.0.0.1:7860/
- Simulated robot via reachy_mini SDK simulation
- Browser-based audio/video

### Hardware Deployment

**Wireless Reachy Mini:**
- Install with `[reachy_mini_wireless]` extra
- GStreamer support for video streaming
- Network communication with robot

**Vision Options:**
- Default: gpt-realtime vision (cloud)
- Local: SmolVLM2 with PyTorch (GPU recommended)
- Tracking: YOLO (local) or MediaPipe (toolbox)

## Testing Strategy

### Unit Tests

- `tests/test_openai_realtime.py`: Handler event processing
- `tests/audio/test_head_wobbler.py`: Audio reactivity logic

### Integration Testing

Manual testing required for:
- Robot hardware connectivity
- Camera capture pipelines
- Motion control safety
- Tool execution flows

### Key Test Scenarios

1. **Audio Pipeline:** Verify bidirectional audio, resampling, transcription
2. **Motion Safety:** Test pose interpolation, offset composition, queue behavior
3. **Tool Execution:** Validate all tools execute without errors
4. **Vision Processing:** Camera capture, face tracking, vision queries
5. **Profile Loading:** Custom profiles and tools load correctly

## Extension Points

### Adding Custom Tools

1. Create tool file in profile directory (e.g., `profiles/myprofile/mytool.py`)
2. Subclass `Tool` from `core_tools.py`
3. Implement `name`, `description`, `parameters_schema`, `__call__`
4. Add tool name to `profiles/myprofile/tools.txt`
5. Tool auto-discovered at runtime

```python
from reachy_mini_conversation_app.tools.core_tools import Tool, ToolDependencies

class MyTool(Tool):
    name = "my_tool"
    description = "My custom tool"
    parameters_schema = {"type": "object", "properties": {}, "required": []}
    
    async def __call__(self, deps: ToolDependencies, **kwargs):
        # Implementation
        return {"status": "success"}
```

### Adding Custom Moves

1. Subclass `Move` from `reachy_mini.motion.move`
2. Implement `get_target_at_t(t)` to return pose at time t
3. Queue via `movement_manager.queue_move(custom_move)`

### Adding Vision Processors

1. Implement processor class with `process_image(frame, prompt)` method
2. Replace VisionProcessor in VisionManager initialization
3. Return string description or error dict

### Custom Profiles

1. Create directory: `profiles/<profile_name>/`
2. Add `instructions.txt` with conversation prompt
3. Add `tools.txt` with enabled tools (one per line)
4. Set `REACHY_MINI_CUSTOM_PROFILE=<profile_name>` in `.env`
5. Add custom tools as Python files in profile directory

## Known Limitations

1. **Windows Support:** Experimental, not extensively tested
2. **Face Recognition:** Tracking only (position), not identity recognition
3. **Concurrent Primary Moves:** Not supported - queue is sequential
4. **Vision Latency:** Local VLM adds 2-5s latency depending on hardware
5. **Audio Resampling:** Simple linear interpolation (not optimal quality)
6. **Connection Resilience:** Max 3 reconnection attempts before failure

## Future Considerations

**For Road Ranger Assistant Project:**
- Face recognition with identity (not just tracking) - requires new component
- Persistent memory storage (JSON or database) for face/name associations
- Logo detection (Road Ranger brand) - custom YOLO training or VLM prompt
- Bilingual support (English/Spanish) - voice switching and prompt management
- Greeting logic - proximity detection, name recall, contextual greetings
- Domain knowledge injection - truckstop terminology, Road Ranger locations

**General Enhancements:**
- Speech synthesis quality improvements
- Multi-user conversation support
- Enhanced error recovery and diagnostics
- Performance monitoring and metrics
- Cloud deployment architecture
- Mobile app integration

## Related Documentation

- [README.md](../README.md) - Main documentation
- [QUICKSTART_ACCENT_SWITCHING.md](../QUICKSTART_ACCENT_SWITCHING.md) - Accent feature guide
- [Voice Accent Switching.md](../src/reachy_mini_conversation_app/Voice%20Accent%20Switching.md) - Technical details
- [bmm-workflow-status.yaml](./bmm-workflow-status.yaml) - Project workflow tracking

---

**Document Version:** 1.0  
**Last Updated:** 2025-11-23  
**Maintained By:** BMad Documentation System

# Reachy Mini Conversation App - Documentation Index

**Project:** reachy_mini_conversation_app  
**Type:** Python CLI Application for Robotics  
**Organization:** Pollen Robotics  
**Branch:** develop  
**Generated:** 2025-11-23  
**Scan Level:** Deep

---

## Project Overview

### Quick Reference

- **Primary Language:** Python 3.10+
- **Architecture:** Layered Event-Driven with Async Workers
- **Repository Type:** Monolith (single cohesive codebase)
- **Entry Point:** `src/reachy_mini_conversation_app/main.py`
- **CLI Command:** `reachy-mini-conversation-app`

### Technology Stack Summary

| Category | Key Technologies |
|----------|-----------------|
| **AI/ML** | OpenAI Realtime API, SmolVLM2, YOLOv8, PyTorch |
| **Audio** | FastRTC, aiortc, WebRTC |
| **Vision** | OpenCV, MediaPipe, Ultralytics |
| **Web** | Gradio, FastAPI |
| **Robotics** | reachy_mini SDK, dances_library |
| **Dev** | pytest, ruff, mypy, pre-commit |

---

## Generated Documentation

### Core Documentation

- **[Project Overview](./project-overview.md)** - Executive summary, features, use cases
- **[Architecture](./architecture.md)** - Comprehensive technical architecture (450+ lines)
- **[Component Inventory](./component-inventory.md)** - Detailed component catalog
- **[Development Guide](./development-guide.md)** - Developer workflows and commands

### Existing Documentation

- **[README.md](../README.md)** - Main user-facing documentation
- **[QUICKSTART_ACCENT_SWITCHING.md](../QUICKSTART_ACCENT_SWITCHING.md)** - Accent feature guide
- **[Voice Accent Switching.md](../src/reachy_mini_conversation_app/Voice%20Accent%20Switching.md)** - Technical accent details

### Project Management

- **[bmm-workflow-status.yaml](./bmm-workflow-status.yaml)** - BMM Method workflow tracking
- **[project-scan-report.json](./project-scan-report.json)** - Documentation workflow state

---

## Architecture Overview

### System Architecture

```
User ↔ FastRTC ↔ OpenAI Realtime Handler ↔ Tool System
                         ↓
        ┌────────────────┼────────────────┐
        ↓                ↓                ↓
  Movement         Camera Worker    Vision Manager
   Manager         + Face Tracking   + VLM Processing
        ↓                ↓                ↓
        └────────────────┼────────────────┘
                         ↓
                   Reachy Mini Robot
```

### Key Subsystems

1. **OpenAI Integration** - Realtime API WebSocket, event routing, tool dispatch
2. **Movement System** - 100Hz control loop, queued primary moves, additive offsets
3. **Vision System** - Camera worker, face tracking (YOLO/MediaPipe), VLM processing
4. **Audio System** - Speech-reactive head wobble, audio streaming
5. **Tool System** - Plugin framework, 11+ built-in tools, custom tool support
6. **Profile System** - Conversation customization, prompt management

---

## Key Components by Function

### Application Bootstrap
- `main.py` - Entry point, dependency injection, lifecycle management
- `config.py` - Environment variables, configuration validation
- `console.py` - Console mode stream implementation
- `utils.py` - CLI parsing, logging, vision setup

### AI Integration
- `openai_realtime.py` - OpenAI WebSocket handler, event processing (390 lines)
- `prompts.py` - Prompt loading with placeholder expansion

### Motion Control
- `moves.py` - Movement manager, control loop (818 lines)
- `dance_emotion_moves.py` - Dance/emotion library wrappers

### Vision Processing
- `camera_worker.py` - Camera polling, frame buffering, face tracking (235 lines)
- `vision/processors.py` - SmolVLM2 model and inference (331 lines)
- `vision/yolo_head_tracker.py` - YOLOv8 face detection

### Audio Reactivity
- `audio/head_wobbler.py` - Speech-synchronized wobble (180 lines)
- `audio/speech_tapper.py` - Tap-based speech reactivity

### Tool System
- `tools/core_tools.py` - Base class, dynamic loading (225 lines)
- `tools/camera.py` - Vision query tool
- `tools/dance.py` - Choreographed moves
- `tools/move_head.py` - Head positioning
- `tools/head_tracking.py` - Tracking toggle
- `tools/play_emotion.py` - Emotion playback
- `tools/accent_switcher.py` - Voice accent control
- `tools/do_nothing.py` - Explicit idle

### Customization
- `profiles/default/` - Standard conversation profile
- `profiles/emotion_reader/` - Emotion-focused profile
- `profiles/accent_switching/` - Multi-accent profile
- `profiles/example/` - Reference with custom tool
- `prompts/` - Shared prompt library

---

## Getting Started

### Quick Start

```bash
# Clone and navigate to project
cd reachy_mini_conversation_app

# Install dependencies
uv venv --python 3.12.1
source .venv/bin/activate
uv sync --extra all_vision --group dev

# Configure
cp .env.example .env
# Edit .env to add OPENAI_API_KEY

# Run with YOLO face tracking
reachy-mini-conversation-app --head-tracker yolo
```

### Common Commands

**Hardware Mode:**
```bash
reachy-mini-conversation-app --head-tracker yolo
```

**Simulation Mode:**
```bash
reachy-mini-conversation-app --gradio
```

**Local Vision:**
```bash
reachy-mini-conversation-app --local-vision
```

**Development:**
```bash
ruff check .           # Lint
pytest                 # Test
mypy src/             # Type check
```

---

## Development Workflows

### For Feature Development

1. **Read:** [Architecture](./architecture.md) for system design
2. **Read:** [Component Inventory](./component-inventory.md) for component details
3. **Follow:** [Development Guide](./development-guide.md) for workflows
4. **Reference:** [README.md](../README.md) for user-facing features

### For Brownfield PRD (Road Ranger Assistant)

**Key Areas to Reference:**

1. **Vision System** ([architecture.md#vision-system](./architecture.md)) - For face recognition extension
2. **Tool System** ([architecture.md#tool-system](./architecture.md)) - For logo detection tool
3. **Profile System** ([architecture.md#profile-system](./architecture.md)) - For bilingual prompts
4. **Motion Control** ([architecture.md#motion-system](./architecture.md)) - For greeting behaviors

**Current Features to Build Upon:**
- Face tracking (YOLO/MediaPipe) → Extend to face recognition
- Camera tool → Add logo detection capability
- Profile system → Create bilingual English/Spanish profile
- Tool plugins → Add persistent memory tool (JSON storage)
- Prompt system → Inject Road Ranger domain knowledge

**New Components Needed:**
- Face recognition model (face_recognition library or custom)
- Persistent storage (JSON file for face/name associations)
- Logo detection (YOLO custom training or VLM-based)
- Bilingual prompt management (language switching logic)
- Greeting state machine (proximity, name recall, context)

---

## Source Tree Navigation

### Critical Directories

```
src/reachy_mini_conversation_app/
├── ⚙️ main.py                     # Application entry point
├── 🤖 openai_realtime.py          # OpenAI handler (390 lines)
├── 🎭 moves.py                    # Movement system (818 lines)
├── 📷 camera_worker.py            # Camera & tracking (235 lines)
├── 🔧 config.py, utils.py         # Configuration & utilities
│
├── tools/                         # 🔌 11 built-in tools + plugin system
├── vision/                        # 👁️ VLM processor, YOLO tracker
├── audio/                         # 🔊 Speech reactivity
├── profiles/                      # 🎨 4 conversation profiles
└── prompts/                       # 📚 Shared prompt library
```

### Source File Counts

- **Total Python Modules:** ~30
- **Total Lines of Code:** ~4250+
- **Core Application:** ~1000 lines
- **Motion System:** ~940 lines
- **Vision System:** ~700 lines
- **Tool System:** ~900 lines

---

## Integration Points

### For Adding Features

**Face Recognition (Road Ranger):**
- Extend: `camera_worker.py` (add recognition pipeline)
- New tool: `tools/recognize_face.py`
- Storage: JSON file managed by new component
- Reference: `vision/yolo_head_tracker.py` for pattern

**Logo Detection:**
- New tool: `tools/detect_logo.py`
- Vision integration: Use VLM or train custom YOLO model
- Reference: `tools/camera.py` for vision query pattern

**Bilingual Support:**
- Profile: Create `profiles/road_ranger_bilingual/`
- Prompts: Separate `instructions_en.txt` and `instructions_es.txt`
- Logic: Add language detection/switching in `openai_realtime.py`
- Tool: Optional `tools/switch_language.py`

**Persistent Memory:**
- New component: `memory.py` for JSON storage
- Integration: ToolDependencies extended with memory manager
- Tools: Access memory via `deps.memory_manager`

**Greeting Logic:**
- Extend: `moves.py` with greeting state machine
- New moves: Greeting gestures (wave, nod, smile)
- Tool: `tools/greet_person.py` with name parameter
- Integration: Proximity detection via camera

---

## API and Extension Points

### Tool Plugin API

```python
from reachy_mini_conversation_app.tools.core_tools import Tool, ToolDependencies

class CustomTool(Tool):
    name = "tool_name"
    description = "LLM description"
    parameters_schema = {...}
    
    async def __call__(self, deps: ToolDependencies, **kwargs):
        # Access robot: deps.reachy_mini
        # Access camera: deps.camera_worker
        # Access motion: deps.movement_manager
        return {"status": "success"}
```

### Movement API

```python
# Queue primary move
movement_manager.queue_move(move)

# Set secondary offsets
movement_manager.set_speech_offsets(x, y, z, roll, pitch, yaw)
movement_manager.set_face_tracking_offsets(x, y, z, roll, pitch, yaw)

# Activity tracking
movement_manager.mark_activity()
movement_manager.set_listening_state(listening)
```

### Camera API

```python
# Get latest frame
frame = camera_worker.get_latest_frame()  # NDArray[np.uint8] BGR

# Face tracking control
camera_worker.set_head_tracking_enabled(True/False)
offsets = camera_worker.get_face_tracking_offsets()  # (x,y,z,roll,pitch,yaw)
```

---

## Testing and Quality

### Test Coverage

- Unit tests: `tests/test_openai_realtime.py`, `tests/audio/test_head_wobbler.py`
- Manual testing required for: hardware, camera, motion, tool execution

### Code Quality Tools

- **Linting:** ruff (119 char line length)
- **Type Checking:** mypy
- **Testing:** pytest with async support
- **Pre-commit:** Automated hooks for quality checks

### Commands

```bash
ruff check .                    # Lint
ruff format .                   # Format
mypy src/                       # Type check
pytest                          # Test
pytest --cov=src/               # Test with coverage
pre-commit run --all-files      # Run all hooks
```

---

## Road Ranger Assistant Context

### Project Goal

Transform Reachy Mini conversation app into Road Ranger Assistant - a desk companion that:
- Greets people who approach
- Recognizes and remembers faces & names
- Detects Road Ranger logo
- Speaks bilingual (English/Spanish)
- Engages in truckstop-themed conversations

### Current Features to Leverage

✅ **Face Tracking** - YOLO/MediaPipe already tracking face position  
✅ **Vision Processing** - Camera capture and VLM integration ready  
✅ **Tool System** - Plugin architecture for new capabilities  
✅ **Profile System** - Conversation customization framework  
✅ **Motion Control** - Sophisticated gesture and movement system  

### New Features Required

🔨 **Face Recognition** - Identify individuals (extend current tracking)  
🔨 **Persistent Memory** - JSON storage for face/name associations  
🔨 **Logo Detection** - Recognize Road Ranger brand  
🔨 **Bilingual Prompts** - English/Spanish switching  
🔨 **Greeting Logic** - Contextual greetings based on recognition  
🔨 **Domain Knowledge** - Truckstop terminology and Road Ranger info  

### Implementation Strategy

1. **Document Project** ✅ - Current step (brownfield documentation)
2. **Brainstorm** - Explore Road Ranger features and interactions
3. **PRD** - Define requirements for new features
4. **Architecture** - Design integration of new components
5. **Epics & Stories** - Break down implementation work
6. **Sprint Planning** - Sequence development tasks

---

## Additional Resources

### External Links

- **Reachy Mini SDK:** https://github.com/pollen-robotics/reachy_mini
- **OpenAI Realtime API:** https://platform.openai.com/docs/guides/realtime
- **FastRTC:** https://github.com/pollen-robotics/fastrtc
- **Gradio:** https://gradio.app/

### Related Projects

- `reachy_mini` - Robot control SDK
- `reachy_mini_dances_library` - Choreographed moves
- `reachy_mini_toolbox` - Utility functions and MediaPipe tracker

---

## Document Maintenance

**Generated by:** BMad Documentation System  
**Workflow:** document-project (Deep Scan)  
**Version:** 1.0  
**Last Updated:** 2025-11-23

**For Updates:**
- Re-run: `/bmad:bmm:workflows:document-project` for full rescan
- Deep-dive: Select specific area for detailed documentation
- Status: Check `bmm-workflow-status.yaml` for workflow progress

---

**This index serves as the primary entry point for AI-assisted development. All documentation is comprehensive, current, and ready for brownfield PRD planning.**

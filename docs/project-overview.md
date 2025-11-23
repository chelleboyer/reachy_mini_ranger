# Reachy Mini Conversation App - Project Overview

**Type:** Python CLI Application for Robotics  
**Language:** Python 3.10+  
**Purpose:** Real-time conversational AI system for Reachy Mini robot  
**Generated:** 2025-11-23

## Executive Summary

The Reachy Mini Conversation App enables natural voice conversations between humans and the Reachy Mini robot, combining OpenAI's realtime API with sophisticated vision processing and choreographed motion control. The application provides multi-modal interaction (voice + vision) while managing complex robot movements through a layered, event-driven architecture.

## Key Features

### 🎙️ Real-Time Conversation
- Low-latency bidirectional audio streaming via FastRTC
- OpenAI realtime API for natural dialogue
- Whisper transcription for user speech
- Configurable voice and model selection

### 👁️ Vision Capabilities
- Camera integration with 30Hz frame capture
- Optional local vision processing (SmolVLM2)
- Face detection and tracking (YOLO or MediaPipe)
- Visual question answering via gpt-realtime or local VLM

### 🎭 Motion Control
- Sophisticated movement system with queued primary moves
- Additive secondary offsets (speech wobble, face tracking)
- Choreographed dances from library (20+ moves)
- Emotion playback from Hugging Face dataset
- 100Hz control loop for smooth motion

### 🔌 Extensible Plugin System
- Custom conversation profiles with tools and instructions
- Dynamic tool loading and LLM function calling
- Shared prompt library for reusable behaviors
- Profile-specific custom tool implementations

### 🖥️ Dual Interface Modes
- Console mode for direct audio interaction
- Gradio web UI for simulation and browser-based access
- Live transcription and conversation history

## Technology Highlights

| Category | Technologies |
|----------|-------------|
| **AI/ML** | OpenAI Realtime API, SmolVLM2, YOLOv8, PyTorch |
| **Audio** | FastRTC, aiortc, WebRTC |
| **Vision** | OpenCV, MediaPipe, Ultralytics |
| **Web** | Gradio, FastAPI |
| **Robotics** | reachy_mini SDK, dances_library, toolbox |
| **Dev Tools** | pytest, ruff, mypy, pre-commit |

## Architecture Type

**Pattern:** Layered Event-Driven Architecture with Async Worker Threads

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

## Project Structure

**Repository Type:** Monolith (single cohesive codebase)

**Source Organization:**
```
src/reachy_mini_conversation_app/
├── Core Application (main.py, config.py, openai_realtime.py)
├── Motion System (moves.py, dance_emotion_moves.py)
├── Camera & Vision (camera_worker.py, vision/, audio/)
├── Tool System (tools/ - 11 built-in tools)
├── Profile System (profiles/ - customization framework)
└── Prompts Library (prompts/ - shared instructions)
```

**Key Entry Points:**
- `main.py`: Application bootstrap and service orchestration
- `openai_realtime.py`: OpenAI WebSocket connection and event routing
- `moves.py`: Movement control system (818 lines)
- `camera_worker.py`: Camera polling and face tracking (235 lines)

## Development Quick Start

### Installation
```bash
uv venv --python 3.12.1
source .venv/bin/activate
uv sync --extra all_vision --group dev
```

### Configuration
```bash
cp .env.example .env
# Edit .env to add OPENAI_API_KEY
```

### Running
```bash
# Hardware with YOLO face tracking
reachy-mini-conversation-app --head-tracker yolo

# Simulation mode with web UI
reachy-mini-conversation-app --gradio

# Local vision processing
reachy-mini-conversation-app --local-vision
```

## Use Cases

### Current
- Voice-controlled robot demonstration
- Interactive robotics education
- Human-robot interaction research
- Multi-modal AI experimentation

### Planned (Road Ranger Assistant)
- Desk companion for office environments
- Face recognition with name recall
- Logo detection (brand awareness)
- Bilingual support (English/Spanish)
- Domain-specific conversations (truckstop, logistics)
- Greeting and social interaction

## Key Statistics

- **Source Files:** ~30 Python modules
- **Lines of Code:** ~3000+ (main application)
- **Built-in Tools:** 11 (extendable via plugins)
- **Dance Moves:** 20+ choreographed sequences
- **Control Loop:** 100Hz (10ms cycle time)
- **Camera Polling:** 30Hz+ for smooth tracking
- **Vision Interval:** 5s (configurable for local VLM)

## Dependencies Overview

**Core Runtime:**
- reachy_mini SDK (robot control)
- OpenAI Python client (realtime API)
- FastRTC (audio streaming)
- Gradio (web UI)
- OpenCV (camera/vision)

**Optional Features:**
- PyTorch + Transformers (local vision)
- Ultralytics (YOLO tracking)
- MediaPipe (alternative tracking)
- Hugging Face Hub (emotions dataset)

## Documentation Structure

- **[architecture.md](./architecture.md)** - Comprehensive technical architecture
- **[component-inventory.md](./component-inventory.md)** - Detailed component catalog
- **[development-guide.md](./development-guide.md)** - Developer workflows and commands
- **[README.md](../README.md)** - User-facing documentation
- **[QUICKSTART_ACCENT_SWITCHING.md](../QUICKSTART_ACCENT_SWITCHING.md)** - Accent feature guide

## Project Status

**Current State:** Production-ready conversation app for Reachy Mini

**Active Development:**
- Road Ranger Assistant transformation (brownfield project)
- Face recognition with persistent memory
- Logo detection capabilities
- Bilingual English/Spanish support
- Domain knowledge integration

**BMM Workflow Tracking:** See [bmm-workflow-status.yaml](./bmm-workflow-status.yaml)

## Contact & Resources

- **Organization:** Pollen Robotics
- **Repository:** pollen-robotics/reachy_mini_conversation_app
- **Branch:** develop
- **License:** Apache 2.0
- **Documentation:** [README.md](../README.md)

---

**Generated by:** BMad Documentation System  
**Version:** 1.0  
**Date:** 2025-11-23

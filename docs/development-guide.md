# Development Guide - Reachy Mini Conversation App

**Generated:** 2025-11-23  
**Purpose:** Developer workflows, commands, and best practices

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Development Workflows](#development-workflows)
- [Testing](#testing)
- [Code Quality](#code-quality)
- [Custom Development](#custom-development)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required

- **Python:** 3.10 or higher (3.12.1 recommended)
- **OpenAI API Key:** For realtime API access
- **Reachy Mini:** Physical robot or simulator

### Recommended

- **uv:** Fast Python package installer (https://docs.astral.sh/uv/)
- **Git:** Version control
- **Pre-commit:** Git hooks for code quality

### Optional (for specific features)

- **CUDA/GPU:** For local vision processing (SmolVLM2)
- **Webcam:** For vision features without robot camera
- **GStreamer:** For wireless Reachy Mini support

---

## Installation

### Method 1: Using uv (Recommended)

```bash
# Create virtual environment with specific Python version
uv venv --python 3.12.1

# Activate virtual environment
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate  # Windows

# Install with all dependencies
uv sync

# Or install with specific extras
uv sync --extra all_vision --group dev
```

### Method 2: Using pip

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate  # Windows

# Install base package
pip install -e .

# Or install with extras
pip install -e .[all_vision,dev]
```

### Optional Dependency Groups

| Extra | Command | Purpose |
|-------|---------|---------|
| `reachy_mini_wireless` | `--extra reachy_mini_wireless` | Wireless Reachy Mini with GStreamer |
| `local_vision` | `--extra local_vision` | PyTorch + Transformers for SmolVLM2 |
| `yolo_vision` | `--extra yolo_vision` | YOLOv8 face tracking |
| `mediapipe_vision` | `--extra mediapipe_vision` | MediaPipe face tracking |
| `all_vision` | `--extra all_vision` | All vision features |
| `dev` | `--group dev` | Development tools (pytest, ruff, mypy) |

### Combining Extras

```bash
# All vision features + development tools
uv sync --extra all_vision --group dev

# YOLO tracking only + development
uv sync --extra yolo_vision --group dev

# Local vision + wireless support
uv sync --extra local_vision --extra reachy_mini_wireless
```

---

## Configuration

### Environment Variables

1. **Copy example configuration:**
```bash
cp .env.example .env
```

2. **Edit `.env` file:**
```bash
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional
MODEL_NAME=gpt-realtime                                    # Realtime model name
HF_HOME=./cache                                            # Hugging Face cache directory
HF_TOKEN=your_hf_token                                     # For emotions dataset
LOCAL_VISION_MODEL=HuggingFaceTB/SmolVLM2-2.2B-Instruct   # Local VLM model
REACHY_MINI_CUSTOM_PROFILE=default                         # Conversation profile
```

### Required Configuration

**OPENAI_API_KEY:**
- Obtain from https://platform.openai.com/api-keys
- Required for realtime API access
- Application will raise RuntimeError if missing

### Optional Configuration

**HF_TOKEN:**
- Required for emotion playback feature
- Obtain from https://huggingface.co/settings/tokens
- Access to `datasets--pollen-robotics--reachy-mini-emotions-library`

**REACHY_MINI_CUSTOM_PROFILE:**
- Set to profile name in `src/reachy_mini_conversation_app/profiles/`
- Defaults to `default` if not set
- Examples: `emotion_reader`, `accent_switching`, `example`

---

## Running the Application

### Basic Commands

**Hardware with console mode:**
```bash
reachy-mini-conversation-app
```

**Simulation with web UI:**
```bash
reachy-mini-conversation-app --gradio
```

### CLI Options

| Option | Default | Description |
|--------|---------|-------------|
| `--head-tracker {yolo,mediapipe}` | None | Enable face tracking with specified backend |
| `--no-camera` | False | Disable camera capture and vision features |
| `--local-vision` | False | Use local SmolVLM2 instead of gpt-realtime vision |
| `--gradio` | False | Launch Gradio web UI (required for simulation) |
| `--debug` | False | Enable verbose debug logging |

### Common Usage Patterns

**Hardware with YOLO face tracking:**
```bash
reachy-mini-conversation-app --head-tracker yolo
```

**Hardware with MediaPipe tracking:**
```bash
reachy-mini-conversation-app --head-tracker mediapipe
```

**Local vision processing (GPU recommended):**
```bash
reachy-mini-conversation-app --local-vision --head-tracker yolo
```

**Audio-only mode (no camera):**
```bash
reachy-mini-conversation-app --no-camera
```

**Simulation mode (requires Gradio):**
```bash
reachy-mini-conversation-app --gradio
```

**Debug mode with all logging:**
```bash
reachy-mini-conversation-app --debug --head-tracker yolo
```

### Web UI Access

When using `--gradio` flag:
- **URL:** http://127.0.0.1:7860/
- **Features:** Voice interaction, live transcripts, conversation history
- **Required:** For simulation mode (robot.client.get_status()["simulation_enabled"])

---

## Development Workflows

### Code Formatting

**Using ruff:**
```bash
# Check formatting
ruff check .

# Auto-format code
ruff format .

# Check specific file
ruff check src/reachy_mini_conversation_app/main.py
```

### Type Checking

**Using mypy:**
```bash
# Check all source files
mypy src/

# Check specific module
mypy src/reachy_mini_conversation_app/moves.py

# With strict mode
mypy --strict src/
```

### Pre-commit Hooks

**Setup:**
```bash
# Install pre-commit
pip install pre-commit  # or included with dev extras

# Install git hooks
pre-commit install

# Run on all files manually
pre-commit run --all-files
```

**Hooks configured:**
- ruff format check
- ruff linting
- mypy type checking
- trailing whitespace removal
- end-of-file fixer

### Hot Reload Development

For rapid iteration on conversation logic:

1. **Keep robot daemon running:**
```bash
# In separate terminal
uv run reachy-mini-daemon
```

2. **Restart conversation app as needed:**
```bash
# Quick restart cycle
reachy-mini-conversation-app --debug
# Ctrl+C to stop, then restart
```

3. **Modify files:**
- Edit `prompts/*.txt` for conversation changes
- Edit `tools/*.py` for tool modifications
- Edit `profiles/*/instructions.txt` for profile tweaks
- Changes take effect on next app restart

---

## Testing

### Running Tests

**All tests:**
```bash
pytest
```

**Specific test file:**
```bash
pytest tests/test_openai_realtime.py
```

**Specific test module:**
```bash
pytest tests/audio/
```

**With coverage:**
```bash
pytest --cov=src/reachy_mini_conversation_app
```

**With verbose output:**
```bash
pytest -v
pytest -vv  # Extra verbose
```

### Test Structure

```
tests/
├── conftest.py                    # Shared fixtures
├── test_openai_realtime.py        # OpenAI handler tests
└── audio/
    └── test_head_wobbler.py       # Audio reactivity tests
```

### Writing Tests

**Example test:**
```python
import pytest
from reachy_mini_conversation_app.tools.core_tools import Tool

def test_tool_spec():
    """Test tool spec generation."""
    class MyTool(Tool):
        name = "my_tool"
        description = "Test tool"
        parameters_schema = {"type": "object", "properties": {}}
        
        async def __call__(self, deps, **kwargs):
            return {"status": "ok"}
    
    tool = MyTool()
    spec = tool.spec()
    
    assert spec["type"] == "function"
    assert spec["name"] == "my_tool"
    assert "description" in spec
```

### Manual Testing Checklist

- [ ] Audio input/output working
- [ ] Camera capture functional
- [ ] Face tracking accurate
- [ ] Tool calls executing correctly
- [ ] Motion control smooth and safe
- [ ] Vision queries returning results
- [ ] Graceful error handling
- [ ] Proper shutdown cleanup

---

## Code Quality

### Linting Rules

**Configured in pyproject.toml:**
```toml
[tool.ruff.lint]
select = [
  "E",   # pycodestyle errors
  "F",   # pyflakes
  "W",   # pycodestyle warnings
  "I",   # isort
  "C4",  # flake8-comprehensions
  "D",   # pydocstyle
]
ignore = [
  "E501",  # handled by formatter
  "D100",  # module docstrings
  "D203",  # blank line before class docstring
  "D213",  # summary on second line
]
```

### Code Style Guidelines

**Docstrings:**
- Use Google-style docstrings
- Document all public functions and classes
- Include parameter and return types

**Type Hints:**
- Use type hints for all function signatures
- Import from `typing` module
- Use `NDArray` from `numpy.typing` for arrays

**Imports:**
- Sorted by length (ruff isort config)
- Standard library → Third-party → Local
- No unused imports (enforced by ruff)

**Line Length:**
- 119 characters max (configured in ruff)
- Automatically formatted by ruff format

---

## Custom Development

### Creating Custom Tools

1. **Create tool file:**
```bash
# In profile directory
touch src/reachy_mini_conversation_app/profiles/myprofile/mytool.py
```

2. **Implement tool:**
```python
from reachy_mini_conversation_app.tools.core_tools import Tool, ToolDependencies

class MyTool(Tool):
    name = "my_tool"
    description = "Description for LLM"
    parameters_schema = {
        "type": "object",
        "properties": {
            "param_name": {
                "type": "string",
                "description": "Parameter description"
            }
        },
        "required": ["param_name"]
    }
    
    async def __call__(self, deps: ToolDependencies, **kwargs):
        param_value = kwargs.get("param_name")
        # Tool logic here
        return {"status": "success", "result": param_value}
```

3. **Enable tool in profile:**
```bash
# Add to profiles/myprofile/tools.txt
my_tool
```

4. **Set profile in .env:**
```bash
REACHY_MINI_CUSTOM_PROFILE=myprofile
```

### Creating Custom Profiles

1. **Create profile directory:**
```bash
mkdir src/reachy_mini_conversation_app/profiles/myprofile
```

2. **Create instructions.txt:**
```
You are a helpful robot assistant.

[passion_for_lobster_jokes]
[identities/witty_identity]

Remember to be friendly and engaging!
```

3. **Create tools.txt:**
```
move_head
dance
camera
# play_emotion  # Commented out
my_custom_tool
```

4. **Activate profile:**
```bash
export REACHY_MINI_CUSTOM_PROFILE=myprofile
reachy-mini-conversation-app
```

### Creating Custom Moves

```python
from reachy_mini.motion.move import Move
import numpy as np

class MyCustomMove(Move):
    def __init__(self, duration=2.0):
        self.duration = duration
    
    def get_target_at_t(self, t):
        # Return (head_pose_4x4, antennas_tuple, body_yaw_float)
        progress = min(t / self.duration, 1.0)
        
        # Example: nod motion
        pitch = 0.2 * np.sin(2 * np.pi * progress)
        head_pose = create_head_pose(pitch=pitch)
        
        return head_pose, (0.0, 0.0), 0.0

# Use in tool or code:
movement_manager.queue_move(MyCustomMove(duration=3.0))
```

---

## Troubleshooting

### Common Issues

**"No OPENAI_API_KEY":**
- Ensure `.env` file exists with valid API key
- Check file is in project root directory
- Verify key is not empty or whitespace-only

**"Simulation mode requires Gradio":**
- Add `--gradio` flag when running in simulation
- Check robot status: `robot.client.get_status()["simulation_enabled"]`

**"No frame available from camera worker":**
- Ensure camera is connected and accessible
- Check permissions (Linux: user in `video` group)
- Try different head tracker: `--head-tracker yolo` vs `--head-tracker mediapipe`
- Use `--no-camera` if camera not needed

**"Vision model not initialized":**
- Install vision extras: `uv sync --extra local_vision`
- Check HF_HOME directory permissions
- Verify sufficient disk space for model download
- Check internet connectivity for first-time download

**"Connection closed unexpectedly":**
- OpenAI realtime API connection issues
- Check internet connectivity
- Verify API key is valid and has credits
- Application will auto-retry (max 3 attempts)

**Import errors:**
- Ensure virtual environment is activated
- Reinstall dependencies: `uv sync` or `pip install -e .`
- Check Python version: `python --version` (should be 3.10+)

### Debug Logging

**Enable verbose logging:**
```bash
reachy-mini-conversation-app --debug
```

**Logs show:**
- Service startup sequence
- OpenAI event stream
- Tool call execution
- Camera/vision status
- Motion control updates
- Error stack traces

### Performance Issues

**High CPU usage:**
- Check vision processing interval (default 5s)
- Consider using gpt-realtime vision instead of local
- Verify camera resolution settings
- Monitor YOLO model overhead

**Motion stuttering:**
- Check control loop frequency (should be 100Hz)
- Monitor system load during operation
- Verify set_target errors in logs
- Test without secondary offsets (face tracking, wobble)

**Audio latency:**
- FastRTC should provide low latency (<100ms)
- Check network connection quality
- Verify microphone/speaker configuration
- Test different audio devices

---

## Additional Resources

- **[architecture.md](./architecture.md)** - Technical architecture details
- **[component-inventory.md](./component-inventory.md)** - Component catalog
- **[README.md](../README.md)** - User-facing documentation
- **[pyproject.toml](../pyproject.toml)** - Dependencies and configuration

---

**Generated by:** BMad Documentation System  
**Version:** 1.0  
**Date:** 2025-11-23

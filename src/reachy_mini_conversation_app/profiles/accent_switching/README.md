# Accent Switching Profile

This profile enables voice-controlled accent and language switching for Reachy Mini.

## Features

- Switch between multiple languages and regional accents on demand
- Supports temporary (one-time) or permanent accent changes
- Natural voice command recognition

## Supported Accents

- **en-US**: American English (default)
- **en-GB**: British English
- **en-AU**: Australian English
- **es-MX**: Mexican Spanish
- **es-ES**: European Spanish / Castilian
- **fr-FR**: French (France)
- **de-DE**: German

## Setup

1. Set the profile in your `.env` file:
```bash
REACHY_MINI_CUSTOM_PROFILE=accent_switching
```

2. Run the app:
```bash
uv run reachy-mini-conversation-app
```

Or with Gradio:
```bash
uv run reachy-mini-conversation-app --gradio
```

## Usage Examples

Just talk to Reachy Mini naturally:

- "From now on, speak with a British accent"
- "Can you answer in Mexican Spanish?"
- "Switch to French"
- "Just for this answer, use an Australian accent"
- "Go back to normal American English"

The robot will automatically detect these commands and switch accents accordingly.

## How It Works

1. The `instructions.txt` file contains system prompts that teach the LLM to recognize accent-switching commands
2. When detected, the LLM calls the `switch_accent` tool
3. The tool logs the change and returns success
4. The LLM then responds in the requested accent/language

## Notes

- Accent switching affects text generation (vocabulary, spelling, idioms)
- The actual voice/pronunciation is handled by OpenAI's TTS system
- Temporary switches revert after one response
- Permanent switches persist until explicitly changed

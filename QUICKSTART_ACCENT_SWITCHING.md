# Quick Start: Accent Switching Profile

## Step 1: Configure Your Environment

Edit your `.env` file and set:

```bash
REACHY_MINI_CUSTOM_PROFILE=accent_switching
```

## Step 2: Run Reachy Mini

```bash
# Standard mode (console/audio only)
uv run reachy-mini-conversation-app

# Or with Gradio web interface
uv run reachy-mini-conversation-app --gradio
```

## Step 3: Try It Out!

Talk to Reachy Mini and say things like:

- **"From now on, speak with a British accent"**
- **"Can you answer in Spanish?"**
- **"Switch to French"**
- **"Just for this answer, use an Australian accent"**
- **"Go back to American English"**

## What Just Happened?

✅ The `accent_switching` profile was loaded
✅ System instructions from `profiles/accent_switching/instructions.txt` were applied
✅ The `switch_accent` tool was registered
✅ Reachy Mini can now understand and respond to accent-switching commands!

## Supported Accents

- `en-US` - American English (default)
- `en-GB` - British English
- `en-AU` - Australian English
- `es-MX` - Mexican Spanish
- `es-ES` - European Spanish
- `fr-FR` - French
- `de-DE` - German

## How It Works

1. **Instructions**: The profile includes specialized prompts that teach the LLM to recognize accent commands
2. **Tool Detection**: When you say "speak in French", the LLM recognizes this and calls the `switch_accent` tool
3. **Response**: The LLM then generates text in the requested language/accent style
4. **TTS**: OpenAI's text-to-speech handles the pronunciation

Enjoy your multilingual Reachy Mini! 🤖🌍

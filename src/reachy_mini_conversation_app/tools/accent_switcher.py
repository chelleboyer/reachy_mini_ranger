import logging
from typing import Any, Dict

from reachy_mini_conversation_app.tools.core_tools import Tool, ToolDependencies


logger = logging.getLogger(__name__)


SUPPORTED_ACCENTS = {
    "en-US": "American English",
    "en-GB": "British English",
    "en-AU": "Australian English",
    "es-MX": "Mexican Spanish",
    "es-ES": "European Spanish / Castilian",
    "fr-FR": "French (France)",
    "de-DE": "German",
}


class SwitchAccent(Tool):
    """Switch the speaking accent/language. Use this when the user explicitly asks to speak in a different language or accent."""

    name = "switch_accent"
    description = (
        "Switch the speaking accent or language. Use when user says things like: "
        "'speak in British English', 'answer in Spanish', 'use a French accent', "
        "'switch to German', 'go back to American English'. "
        f"Supported accents: {', '.join(f'{code} ({name})' for code, name in SUPPORTED_ACCENTS.items())}"
    )
    parameters_schema = {
        "type": "object",
        "properties": {
            "accent_code": {
                "type": "string",
                "description": (
                    "The accent code to switch to. Must be one of: "
                    f"{', '.join(SUPPORTED_ACCENTS.keys())}. "
                    "Examples: en-GB for British English, es-MX for Mexican Spanish, fr-FR for French."
                ),
                "enum": list(SUPPORTED_ACCENTS.keys()),
            },
            "temporary": {
                "type": "boolean",
                "description": (
                    "If true, only use this accent for the current response, then revert. "
                    "Use when user says 'just for this answer' or 'only this time'. "
                    "Default is false (permanent switch)."
                ),
                "default": False,
            },
        },
        "required": ["accent_code"],
    }

    async def __call__(self, deps: ToolDependencies, **kwargs: Any) -> Dict[str, Any]:
        """Switch the accent/language."""
        accent_code = kwargs.get("accent_code")
        temporary = kwargs.get("temporary", False)

        if not accent_code:
            return {"error": "accent_code is required"}

        if accent_code not in SUPPORTED_ACCENTS:
            return {
                "error": f"Unsupported accent: {accent_code}",
                "supported_accents": SUPPORTED_ACCENTS,
            }

        accent_name = SUPPORTED_ACCENTS[accent_code]
        mode = "temporarily" if temporary else "permanently"
        
        logger.info(f"Switching accent {mode} to: {accent_code} ({accent_name})")

        return {
            "status": "success",
            "accent_code": accent_code,
            "accent_name": accent_name,
            "temporary": temporary,
            "message": f"Switched {mode} to {accent_name}",
        }

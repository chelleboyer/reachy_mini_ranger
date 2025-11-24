"""Recognize face tool - identify person in front of camera."""

import logging
from typing import Any, Dict

from reachy_mini_conversation_app.tools.core_tools import Tool, ToolDependencies

logger = logging.getLogger(__name__)


class RecognizeFaceTool(Tool):
    """Tool for identifying the person currently in front of the camera.
    
    Uses face recognition to match detected faces against the enrolled database.
    Returns person's name, language preference, and interaction history.
    """

    name = "recognize_face"
    description = (
        "Identify the person currently in front of the camera using face recognition. "
        "Returns the person's name, language preference, last seen time, and total interactions. "
        "Use this at the start of conversations to greet people by name, or anytime you want to "
        "know who you're talking to. If no one is recognized, suggests enrolling them with remember_face."
    )
    parameters_schema = {
        "type": "object",
        "properties": {},  # No parameters needed
        "required": [],
    }

    async def __call__(self, deps: ToolDependencies, **kwargs: Any) -> Dict[str, Any]:
        """Query current face recognition state.
        
        Args:
            deps: Tool dependencies including camera_worker
            **kwargs: No parameters needed
            
        Returns:
            Dict with status and recognition details
        """
        logger.info("recognize_face tool called")
        
        # Check if camera worker is available
        if deps.camera_worker is None:
            logger.warning("camera_worker is None")
            return {"error": "Camera is not available - I can't see right now."}
        
        # Check if face memory is available
        if deps.face_memory is None:
            logger.warning("face_memory is None")
            return {"error": "Face recognition is not enabled on this robot yet."}
        
        # Query current recognition state
        logger.info("Querying camera_worker.get_current_recognition()")
        recognition = deps.camera_worker.get_current_recognition()
        logger.info(f"Recognition result: {recognition}")
        
        if recognition:
            # Someone is recognized!
            name = recognition["name"]
            language = recognition["language"]
            confidence = recognition["confidence"]
            last_seen = recognition["last_seen"]
            interaction_count = recognition["interaction_count"]
            
            logger.info(f"Recognized {name} with confidence {confidence:.2f}")
            
            return {
                "recognized": True,
                "name": name,
                "language": language,
                "confidence": confidence,
                "last_seen": last_seen,
                "interaction_count": interaction_count,
                "message": f"Recognized {name}! They prefer {language}. This is interaction #{interaction_count}.",
            }
        else:
            # No one recognized - check if anyone is enrolled
            enrolled_count = len(deps.face_memory.get_all_people())
            
            if enrolled_count == 0:
                return {
                    "recognized": False,
                    "enrolled_count": 0,
                    "message": "No one in face database yet. Database is empty.",
                }
            else:
                return {
                    "recognized": False,
                    "enrolled_count": enrolled_count,
                    "message": f"No one recognized right now. {enrolled_count} person(s) in database but none match current view.",
                }

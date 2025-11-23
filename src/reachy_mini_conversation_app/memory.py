"""Face Memory Manager for persistent face recognition database."""

from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Union
import json
import logging
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class PersonData:
    """Represents a person in the face database."""
    
    person_id: str
    name: str
    language: str  # "en" or "es"
    embeddings: List[List[float]]  # Multiple 128D embeddings
    enrolled_date: str  # ISO 8601
    last_seen: str  # ISO 8601
    interaction_count: int
    notes: str = ""


class FaceMemoryManager:
    """Manages face database with JSON persistence."""
    
    def __init__(self, db_path: Union[str, Path] = Path("faces.json")):
        """
        Initialize memory manager and load database.
        
        Args:
            db_path: Path to JSON database file (default: faces.json)
        """
        self.db_path = Path(db_path) if isinstance(db_path, str) else db_path
        self.faces: Dict[str, PersonData] = {}
        self._load()
    
    def _load(self) -> None:
        """Load face database from JSON file."""
        if self.db_path.exists():
            try:
                with open(self.db_path, 'r') as f:
                    data = json.load(f)
                
                # Deserialize PersonData objects
                self.faces = {}
                for person_id, person_dict in data.get("faces", {}).items():
                    self.faces[person_id] = PersonData(
                        person_id=person_id,
                        name=person_dict["name"],
                        language=person_dict["language"],
                        embeddings=person_dict["embeddings"],
                        enrolled_date=person_dict["enrolled_date"],
                        last_seen=person_dict["last_seen"],
                        interaction_count=person_dict["interaction_count"],
                        notes=person_dict.get("notes", "")
                    )
                
                logger.info(f"Loaded face database: {len(self.faces)} people")
            
            except (json.JSONDecodeError, KeyError) as e:
                logger.error(f"Database corrupted, starting fresh: {e}")
                self.faces = {}
        else:
            logger.info("No existing database found, starting fresh")
            self.faces = {}
    
    def _save(self) -> None:
        """Save face database to JSON file immediately (atomic write)."""
        # Serialize to dictionary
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
        
        # Ensure parent directory exists
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Ensure parent directory exists
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Atomic write: write to temp file, then rename
        temp_path = self.db_path.with_suffix('.tmp')
        try:
            with open(temp_path, 'w') as f:
                json.dump(data, f, indent=2)
            
            # Rename is atomic on POSIX systems
            temp_path.replace(self.db_path)
            logger.debug(f"Saved database with {len(self.faces)} people")
        
        except Exception as e:
            logger.error(f"Failed to save database: {e}")
            if temp_path.exists():
                temp_path.unlink()
    
    def add_person(
        self, 
        name: str, 
        embeddings: List[np.ndarray],
        language: str = "en",
        notes: str = ""
    ) -> Optional[str]:
        """
        Enroll new person and return person_id.
        
        Args:
            name: Person's full name (non-empty)
            embeddings: List of face embeddings (numpy arrays, 128D)
            language: Language code "en"/"English" or "es"/"Spanish" (default: "en")
            notes: Optional metadata
        
        Returns:
            Generated person_id (format: "person_001", "person_002", etc.) or None if validation fails
        """
        # Validate inputs
        if not name or not name.strip():
            logger.warning("Cannot add person: name is empty")
            return None
        
        # Normalize language to short code
        lang_map = {"en": "en", "english": "en", "es": "es", "spanish": "es"}
        language = lang_map.get(language.lower(), language.lower())
        if language not in ["en", "es"]:
            logger.warning(f"Invalid language: {language}")
            return None
        
        if not embeddings:
            logger.warning("Cannot add person: no embeddings provided")
            return None
        
        # Validate embedding dimensions
        for i, emb in enumerate(embeddings):
            if len(emb) != 128:
                logger.warning(f"Embedding {i} has wrong dimension: {len(emb)} (expected 128)")
                return None
        
        # Generate unique person_id
        person_id = f"person_{len(self.faces) + 1:03d}"
        
        # Convert embeddings to lists (handle both numpy arrays and Python lists)
        embedding_lists = []
        for emb in embeddings:
            if isinstance(emb, np.ndarray):
                embedding_lists.append(emb.tolist())
            elif isinstance(emb, list):
                embedding_lists.append(emb)
            else:
                embedding_lists.append(list(emb))
        
        # Create PersonData
        person = PersonData(
            person_id=person_id,
            name=name.strip(),
            language=language,
            embeddings=embedding_lists,
            enrolled_date=datetime.now().isoformat(),
            last_seen=datetime.now().isoformat(),
            interaction_count=0,
            notes=notes
        )
        
        # Add to database and save
        self.faces[person_id] = person
        self._save()
        
        logger.info(f"Enrolled new person: {name} (ID: {person_id}, {len(embeddings)} samples)")
        return person_id
    
    def recognize_face(
        self, 
        embedding: np.ndarray, 
        threshold: float = 0.6
    ) -> Optional[PersonData]:
        """
        Match embedding against database.
        
        Args:
            embedding: 128D face embedding to match
            threshold: Maximum distance for match (default: 0.6)
        
        Returns:
            PersonData if match found, None otherwise
        
        Algorithm:
            - Calculate Euclidean distance to all stored embeddings
            - Return best match if distance < threshold
            - Distance formula: np.linalg.norm(embedding1 - embedding2)
            - Lower distance = better match (0.0 = perfect match)
        """
        if not self.faces:
            return None
        
        best_match = None
        min_distance = float('inf')
        
        # Compare against all stored embeddings
        for person in self.faces.values():
            for stored_emb in person.embeddings:
                # Calculate Euclidean distance
                distance = np.linalg.norm(embedding - np.array(stored_emb))
                
                if distance < min_distance:
                    min_distance = distance
                    best_match = person
        
        # Return match if below threshold
        if min_distance < threshold:
            logger.debug(f"Match found: {best_match.name} (distance: {min_distance:.3f})")
            return best_match
        
        logger.debug(f"No match (best distance: {min_distance:.3f} >= {threshold})")
        return None
    
    def update_interaction(self, person_id: str) -> bool:
        """
        Update last_seen and increment interaction_count.
        
        Args:
            person_id: ID of person to update
        
        Returns:
            True if successful, False otherwise
        """
        if person_id in self.faces:
            self.faces[person_id].interaction_count += 1
            self.faces[person_id].last_seen = datetime.now().isoformat()
            self._save()
            logger.debug(f"Updated interaction for {person_id}: count={self.faces[person_id].interaction_count}")
            return True
        else:
            logger.warning(f"Cannot update interaction: person_id {person_id} not found")
            return False
    
    def get_person(self, person_id: str) -> Optional[PersonData]:
        """
        Retrieve person data by ID.
        
        Args:
            person_id: Person ID to retrieve
        
        Returns:
            PersonData if found, None otherwise
        """
        return self.faces.get(person_id)
    
    def get_person_by_name(self, name: str) -> Optional[PersonData]:
        """
        Retrieve person data by name (case-insensitive search).
        
        Args:
            name: Person name to search for
        
        Returns:
            PersonData if found, None otherwise
        """
        name_lower = name.lower().strip()
        for person in self.faces.values():
            if person.name.lower() == name_lower:
                return person
        return None
    
    def delete_person(self, person_id: str) -> bool:
        """
        Remove person from database.
        
        Args:
            person_id: ID of person to delete
        
        Returns:
            True if deleted, False if not found
        """
        if person_id in self.faces:
            person_name = self.faces[person_id].name
            del self.faces[person_id]
            self._save()
            logger.info(f"Deleted person: {person_name} (ID: {person_id})")
            return True
        
        logger.warning(f"Cannot delete: person_id {person_id} not found")
        return False
    
    def get_all_people(self) -> List[PersonData]:
        """
        Return list of all enrolled people.
        
        Returns:
            List of PersonData objects
        """
        return list(self.faces.values())

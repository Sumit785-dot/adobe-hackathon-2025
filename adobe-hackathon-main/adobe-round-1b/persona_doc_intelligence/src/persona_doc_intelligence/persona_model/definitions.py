"""
Persona definitions and loading functionality.
"""
import json
import os
from typing import Dict, List, Any
from dataclasses import dataclass

@dataclass
class ContentPreferences:
    essential_keywords: List[str]
    relevant_sections: List[str]
    avoid_keywords: List[str]
    weight_multipliers: Dict[str, float]

@dataclass
class JobToBeDone:
    primary_goal: str
    success_metrics: List[str]

@dataclass
class Characteristics:
    experience_level: str
    constraints: List[str]
    priorities: List[str]

@dataclass
class Persona:
    name: str
    characteristics: Characteristics
    job_to_be_done: JobToBeDone
    content_preferences: ContentPreferences
    persona_id: str = None

class PersonaLoader:
    """Load and manage persona definitions."""
    
    def __init__(self, config_dir: str = "config/personas"):
        self.config_dir = config_dir
        self.personas = {}
        self._load_all_personas()
    
    def _load_all_personas(self):
        """Load all persona files from config directory."""
        persona_files = [
            "travel_personas.json",
            "acrobat_personas.json", 
            "recipe_personas.json"
        ]
        
        for file in persona_files:
            file_path = os.path.join(self.config_dir, file)
            if os.path.exists(file_path):
                collection_name = file.replace("_personas.json", "")
                self._load_persona_file(file_path, collection_name)
    
    def _load_persona_file(self, file_path: str, collection: str):
        """Load personas from a single JSON file."""
        with open(file_path, 'r') as f:
            persona_data = json.load(f)
        
        for persona_id, data in persona_data.items():
            persona = self._create_persona_from_data(persona_id, data)
            key = f"{collection}_{persona_id}"
            self.personas[key] = persona
    
    def _create_persona_from_data(self, persona_id: str, data: Dict[str, Any]) -> Persona:
        """Create Persona object from JSON data."""
        characteristics = Characteristics(
            experience_level=data["characteristics"]["experience_level"],
            constraints=data["characteristics"]["constraints"],
            priorities=data["characteristics"]["priorities"]
        )
        
        job_to_be_done = JobToBeDone(
            primary_goal=data["job_to_be_done"]["primary_goal"],
            success_metrics=data["job_to_be_done"]["success_metrics"]
        )
        
        content_preferences = ContentPreferences(
            essential_keywords=data["content_preferences"]["essential_keywords"],
            relevant_sections=data["content_preferences"]["relevant_sections"],
            avoid_keywords=data["content_preferences"]["avoid_keywords"],
            weight_multipliers=data["content_preferences"]["weight_multipliers"]
        )
        
        return Persona(
            persona_id=persona_id,
            name=data["name"],
            characteristics=characteristics,
            job_to_be_done=job_to_be_done,
            content_preferences=content_preferences
        )
    
    def get_persona(self, collection: str, persona_id: str) -> Persona:
        """Get specific persona by collection and ID."""
        key = f"{collection}_{persona_id}"
        return self.personas.get(key)
    
    def get_collection_personas(self, collection: str) -> Dict[str, Persona]:
        """Get all personas for a specific collection."""
        return {
            k.split("_", 1)[1]: v 
            for k, v in self.personas.items() 
            if k.startswith(f"{collection}_")
        }
    
    def list_collections(self) -> List[str]:
        """List available collections."""
        collections = set()
        for key in self.personas.keys():
            collection = key.split("_", 1)[0]
            collections.add(collection)
        return list(collections)

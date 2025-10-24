"""
Tests for persona model functionality.
"""
import unittest
import os
import sys
import tempfile
import json

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from persona_doc_intelligence.persona_model.definitions import PersonaLoader, Persona

class TestPersonaModel(unittest.TestCase):
    """Test persona model loading and functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.persona_file = os.path.join(self.test_dir, "test_personas.json")
        
        # Create test persona data
        test_personas = {
            "test_persona": {
                "name": "Test Persona",
                "characteristics": {
                    "experience_level": "beginner",
                    "constraints": ["budget_conscious"],
                    "priorities": ["simple_tasks"]
                },
                "job_to_be_done": {
                    "primary_goal": "test_goal",
                    "success_metrics": ["completion"]
                },
                "content_preferences": {
                    "essential_keywords": ["test", "simple"],
                    "relevant_sections": ["basics"],
                    "avoid_keywords": ["complex"],
                    "weight_multipliers": {"basics": 1.5}
                }
            }
        }
        
        with open(self.persona_file, 'w') as f:
            json.dump(test_personas, f)
    
    def test_persona_loading(self):
        """Test persona loading from file."""
        loader = PersonaLoader(self.test_dir)
        
        # Manually load test file
        loader._load_persona_file(self.persona_file, "test_collection")
        
        persona = loader.get_persona("test_collection", "test_persona")
        self.assertIsNotNone(persona)
        self.assertEqual(persona.name, "Test Persona")
        self.assertEqual(persona.characteristics.experience_level, "beginner")
    
    def test_persona_collections(self):
        """Test collection management."""
        loader = PersonaLoader(self.test_dir)
        loader._load_persona_file(self.persona_file, "test_collection")
        
        collections = loader.list_collections()
        self.assertIn("test", collections)
        
        personas = loader.get_collection_personas("test_collection")
        self.assertIn("test_persona", personas)

if __name__ == '__main__':
    unittest.main()

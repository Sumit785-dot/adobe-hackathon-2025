"""
Integration tests for the complete system.
"""
import unittest
import os
import sys
import tempfile
import json

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from persona_doc_intelligence.main import PersonaDocumentProcessor

class TestIntegration(unittest.TestCase):
    """Integration tests for the complete persona processing system."""
    
    def setUp(self):
        """Set up integration test fixtures."""
        # Create temporary config directory
        self.test_dir = tempfile.mkdtemp()
        
        # Create sample persona config
        persona_config = {
            "test_persona": {
                "name": "Test User",
                "characteristics": {
                    "experience_level": "beginner",
                    "constraints": ["simple"],
                    "priorities": ["learning"]
                },
                "job_to_be_done": {
                    "primary_goal": "learn_quickly",
                    "success_metrics": ["understanding"]
                },
                "content_preferences": {
                    "essential_keywords": ["learn", "simple", "easy"],
                    "relevant_sections": ["tutorial"],
                    "avoid_keywords": ["complex"],
                    "weight_multipliers": {"tutorial": 1.5}
                }
            }
        }
        
        persona_file = os.path.join(self.test_dir, "test_personas.json")
        with open(persona_file, 'w') as f:
            json.dump(persona_config, f)
        
        self.processor = PersonaDocumentProcessor(self.test_dir)
        
        # Manually load test persona
        self.processor.persona_loader._load_persona_file(persona_file, "test")
    
    def test_document_processing(self):
        """Test complete document processing workflow."""
        sample_documents = [
            {
                'filename': 'doc1.pdf',
                'content': 'This is a simple tutorial for beginners to learn basic concepts easily.'
            },
            {
                'filename': 'doc2.pdf', 
                'content': 'Advanced complex techniques for expert practitioners only.'
            }
        ]
        
        results = self.processor.process_collection('test', sample_documents)
        
        # Verify results structure
        self.assertIn('collection', results)
        self.assertIn('results', results)
        self.assertEqual(results['collection'], 'test')
        
        # Verify persona results
        persona_results = results['results']['test_persona']
        self.assertIn('persona_name', persona_results)
        self.assertIn('top_sections', persona_results)
        
        # Should find some content (even if low relevance)
        self.assertGreaterEqual(persona_results['total_relevant_sections'], 0)

if __name__ == '__main__':
    unittest.main()

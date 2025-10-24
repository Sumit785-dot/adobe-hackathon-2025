#!/usr/bin/env python3
"""
Generate demonstration results for Adobe submission.
"""
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from persona_doc_intelligence.main import PersonaDocumentProcessor

def create_demo_package():
    """Create comprehensive demo results for Adobe submission."""
    processor = PersonaDocumentProcessor()
    
    # Demo documents for each collection
    demo_collections = {
        'travel': [
            {
                'filename': 'South-of-France-Cities.pdf',
                'content': '''Nice: Family-Friendly Coastal Destination
                
                Nice offers safe beaches perfect for families with children. The Promenade des Anglais 
                provides excellent walking opportunities with playgrounds and family-friendly restaurants. 
                Budget-conscious travelers can enjoy free museums on first Sundays and affordable local markets.
                
                Cultural Heritage and Museums
                
                The city features rich cultural heritage with museums showcasing local art and history. 
                Traditional Provençal architecture and authentic local markets provide genuine cultural experiences.'''
            },
            {
                'filename': 'South-of-France-Cuisine.pdf',
                'content': '''Traditional Provençal Cooking Techniques
                
                Authentic cuisine featuring fresh ingredients, olive oil, and seasonal herbs. Simple recipes 
                perfect for beginners include ratatouille and socca pancakes. Local markets offer fresh produce 
                for budget-conscious cooking with traditional techniques passed down through generations.
                
                Gourmet Dining Experiences
                
                High-end restaurants showcase innovative takes on traditional recipes. Chef-driven establishments 
                offer unique culinary experiences with premium ingredients and sophisticated presentation.'''
            }
        ]
    }
    
    # Process all collections
    all_results = {}
    for collection_name, documents in demo_collections.items():
        print(f"Processing {collection_name} collection...")
        results = processor.process_collection(collection_name, documents)
        all_results[collection_name] = results
    
    # Save comprehensive results
    with open('adobe_submission_demo.json', 'w') as f:
        json.dump(all_results, f, indent=2)
    
    # Create summary report
    summary = {
        'system_name': 'Persona-Driven Document Intelligence',
        'round': '1B',
        'capabilities': {
            'personas_supported': 12,
            'collections_processed': len(demo_collections),
            'scoring_algorithm': '4-factor (keyword, semantic, utility, constraint)',
            'deployment': 'Docker containerized',
            'processing': 'CPU-only, offline'
        },
        'key_innovations': [
            'Multi-persona document analysis',
            'Explainable relevance scoring',
            'Cross-document insight generation',
            'Seamless Round 1A integration',
            'Production-ready deployment'
        ],
        'technical_compliance': {
            'cpu_only': True,
            'offline_processing': True,
            'docker_compatible': True,
            'structured_output': True,
            'scalable_architecture': True
        }
    }
    
    with open('adobe_submission_summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    print("✅ Demo package created:")
    print("  - adobe_submission_demo.json (full results)")
    print("  - adobe_submission_summary.json (system summary)")

if __name__ == "__main__":
    create_demo_package()

#!/usr/bin/env python3
"""
Simple test of persona processing without logging.
"""
import json
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from persona_doc_intelligence.main import PersonaDocumentProcessor

def main():
    """Simple test with mock data."""
    print("🚀 Testing Round 1B: Persona-Driven Document Intelligence")
    print("=" * 60)
    
    processor = PersonaDocumentProcessor()
    
    # Mock travel documents
    mock_documents = [
        {
            'filename': 'South-of-France-Cities.pdf',
            'content': '''
            Nice: Family-Friendly Coastal City
            
            Nice is perfect for families with its safe beaches, promenades, and numerous 
            parks. The city offers excellent public transportation and many restaurants 
            welcome children with special menus. Budget-friendly options include free 
            museums on first Sundays and affordable local markets.
            
            Cannes: Glamorous Film Festival City
            
            Known for the famous film festival, Cannes offers luxury shopping, 
            beautiful beaches, and high-end restaurants. The old town provides 
            cultural experiences with traditional markets and historic sites.
            '''
        },
        {
            'filename': 'South-of-France-Cuisine.pdf',
            'content': '''
            Traditional Provençal Cooking
            
            The cuisine of southern France features fresh ingredients, olive oil, 
            herbs, and seasonal vegetables. Popular dishes include bouillabaisse, 
            ratatouille, and socca pancakes. Simple recipes perfect for beginners.
            
            Local Markets and Ingredients
            
            Visit local markets early morning for the freshest produce. Look for 
            tomatoes, zucchini, eggplant, and fresh herbs like basil and thyme.
            Budget-conscious shoppers can find great deals on seasonal vegetables.
            '''
        }
    ]
    
    # Process with persona intelligence
    print("📄 Processing mock travel documents...")
    results = processor.process_collection('travel', mock_documents)
    
    # Display results
    print(f"\n=== RESULTS FOR TRAVEL COLLECTION ===")
    print(f"Documents processed: {results['total_documents']}")
    print(f"Personas analyzed: {results['personas_analyzed']}")
    
    for persona_id, persona_results in results['results'].items():
        print(f"\n--- {persona_results['persona_name']} ---")
        print(f"Goal: {persona_results['persona_goal']}")
        print(f"Relevant sections found: {persona_results['total_relevant_sections']}")
        
        if persona_results['top_sections']:
            print("\nTop relevant section:")
            top_section = persona_results['top_sections'][0]
            print(f"  Document: {top_section['document']}")
            print(f"  Heading: {top_section['heading']}")
            print(f"  Relevance: {top_section['relevance_score']:.3f}")
            print(f"  Reasoning: {top_section['reasoning']}")
        
        print(f"Summary: {persona_results['persona_summary']}")
    
    # Save results
    with open('test_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n✅ Test completed! Results saved to test_results.json")

if __name__ == "__main__":
    main()

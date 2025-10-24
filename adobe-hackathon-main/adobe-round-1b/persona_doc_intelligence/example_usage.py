#!/usr/bin/env python3
"""
Example usage of the persona document intelligence system.
"""
import json
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from persona_doc_intelligence.main import PersonaDocumentProcessor

def main():
    """Demonstrate persona processing with sample data."""
    processor = PersonaDocumentProcessor()
    
    # Sample travel documents
    travel_documents = [
        {
            'filename': 'sample-travel-guide.pdf',
            'content': '''
            Family-Friendly Activities in Nice
            
            Nice offers many wonderful activities for families visiting with children. 
            The city has beautiful beaches that are safe for kids, with lifeguards 
            on duty during summer months. The Promenade des Anglais is perfect for 
            family walks and has playgrounds along the way.
            
            For budget-conscious families, many museums offer free admission on 
            the first Sunday of each month. The Natural History Museum is 
            particularly engaging for children with interactive exhibits.
            
            Local restaurants welcome families, with many offering special 
            children's menus. Look for restaurants with outdoor seating where 
            kids can move around more freely.
            '''
        },
        {
            'filename': 'cultural-sites.pdf',
            'content': '''
            Historical and Cultural Sites
            
            The Old Town (Vieille Ville) of Nice is a UNESCO World Heritage site 
            with narrow streets dating back to medieval times. The architecture 
            showcases traditional Provençal style with colorful buildings and 
            historic churches.
            
            The Musée Matisse houses an extensive collection of works by Henri 
            Matisse, who lived in Nice for many years. The museum offers guided 
            tours that provide deep insights into the artist's connection to the 
            region and his evolution as a painter.
            
            For authentic cultural experiences, visit during the Nice Carnival 
            in February, a tradition dating back to 1294. The festival features 
            traditional music, local artisans, and regional cuisine.
            '''
        }
    ]
    
    # Process the collection
    print("Processing travel documents for all personas...")
    results = processor.process_collection('travel', travel_documents)
    
    # Display results
    print(f"\n=== RESULTS FOR {results['collection'].upper()} COLLECTION ===")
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
        
        if persona_results['cross_document_insights']:
            print(f"\nCross-document insights: {len(persona_results['cross_document_insights'])}")
        
        print(f"Summary: {persona_results['persona_summary']}")

if __name__ == "__main__":
    main()

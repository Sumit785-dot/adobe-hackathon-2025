#!/usr/bin/env python3
"""
Integration bridge between Round 1A (PDF structure extraction) 
and Round 1B (Persona intelligence).
"""
import json
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from persona_doc_intelligence.main import PersonaDocumentProcessor

def load_round1a_output(round1a_json_file):
    """Load Round 1A JSON output and convert to Round 1B format."""
    with open(round1a_json_file, 'r') as f:
        round1a_data = json.load(f)
    
    # Convert Round 1A format to Round 1B expected format
    documents = []
    
    if isinstance(round1a_data, list):
        # Multiple documents
        for doc_data in round1a_data:
            documents.append(convert_single_document(doc_data))
    else:
        # Single document
        documents.append(convert_single_document(round1a_data))
    
    return documents

def convert_single_document(doc_data):
    """Convert single Round 1A document to Round 1B format."""
    # Extract content from headings
    content_parts = []
    
    if 'title' in doc_data:
        content_parts.append(doc_data['title'])
    
    if 'headings' in doc_data:
        for heading in doc_data['headings']:
            content_parts.append(f"{heading.get('text', '')}")
    
    # Combine all content
    full_content = '\n\n'.join(content_parts)
    
    return {
        'filename': doc_data.get('filename', 'unknown.pdf'),
        'title': doc_data.get('title', 'Untitled'),
        'content': full_content,
        'headings': doc_data.get('headings', [])
    }

def main():
    """Main integration workflow."""
    print("🔗 Round 1A → Round 1B Integration Bridge")
    print("=" * 50)
    
    # Example usage - replace with your Round 1A output files
    round1a_files = {
        'travel': 'data/travel/round1a_output.json',
        'acrobat': 'data/acrobat/round1a_output.json',
        'recipes': 'data/recipes/round1a_output.json'
    }
    
    processor = PersonaDocumentProcessor()
    
    for collection_name, json_file in round1a_files.items():
        if os.path.exists(json_file):
            print(f"\n📄 Processing {collection_name} from Round 1A output...")
            
            # Load Round 1A output
            documents = load_round1a_output(json_file)
            
            # Process with Round 1B persona intelligence
            results = processor.process_collection(collection_name, documents)
            
            # Save enhanced results
            output_file = f"data/{collection_name}/persona_enhanced_output.json"
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2)
            
            print(f"✅ Enhanced results saved to: {output_file}")
        else:
            print(f"⚠️  Round 1A output not found: {json_file}")
            print(f"   Run your Round 1A system first, then place output here")

if __name__ == "__main__":
    main()

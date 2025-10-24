#!/usr/bin/env python3
"""
Process actual Round 1B document collections with persona intelligence.
Integrates with Round 1A PDF structure extraction.
"""
import json
import os
import sys
from pathlib import Path
import time

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from persona_doc_intelligence.main import PersonaDocumentProcessor
from persona_doc_intelligence.utils.logging import PersonaLogger

def extract_pdf_content(pdf_path):
    """
    Extract content from PDF file.
    This would integrate with your Round 1A system.
    For now, returns basic structure.
    """
    # TODO: Replace this with your Round 1A PDF extraction
    # For demonstration, we'll create mock structure
    filename = os.path.basename(pdf_path)
    
    # Mock content based on filename patterns
    if "Cities" in filename:
        content = """
        Nice: Family-Friendly Coastal City
        
        Nice is perfect for families with its safe beaches, promenades, and numerous 
        parks. The city offers excellent public transportation and many restaurants 
        welcome children with special menus.
        
        Cannes: Glamorous Film Festival City
        
        Known for the famous film festival, Cannes offers luxury shopping, 
        beautiful beaches, and high-end restaurants. The old town provides 
        cultural experiences with traditional markets and historic sites.
        """
    elif "Cuisine" in filename:
        content = """
        Traditional Provençal Cooking
        
        The cuisine of southern France features fresh ingredients, olive oil, 
        herbs, and seasonal vegetables. Popular dishes include bouillabaisse, 
        ratatouille, and socca pancakes.
        
        Local Markets and Ingredients
        
        Visit local markets early morning for the freshest produce. Look for 
        tomatoes, zucchini, eggplant, and fresh herbs like basil and thyme.
        """
    elif "Acrobat" in filename and "Edit" in filename:
        content = """
        Basic PDF Editing
        
        Learn to edit text, images, and pages in your PDF documents. 
        Use the Edit tool to modify content directly or add new elements.
        
        Advanced Editing Features
        
        Professional users can utilize advanced features like OCR text recognition, 
        batch processing, and form creation for complex document workflows.
        """
    elif "Recipe" in filename or "Breakfast" in filename:
        content = """
        Quick Breakfast Ideas
        
        Simple and nutritious breakfast recipes that take less than 15 minutes 
        to prepare. Perfect for busy families and health-conscious individuals.
        
        Healthy Morning Options
        
        Focus on whole grains, fresh fruits, and protein-rich ingredients 
        for sustained energy throughout the day.
        """
    else:
        content = f"Content extracted from {filename}. This would contain the actual PDF text extracted by your Round 1A system."
    
    return {
        'filename': filename,
        'content': content,
        'title': filename.replace('.pdf', '').replace('_', ' '),
        'headings': [
            {
                'text': 'Main Section',
                'level': 'H1',
                'page': 1
            }
        ]
    }

def process_collection_documents(collection_name, input_dir):
    """Process all PDFs in a collection directory."""
    documents = []
    input_path = Path(input_dir)
    
    if not input_path.exists():
        print(f"⚠️  Directory {input_dir} not found. Please add your PDF files.")
        return documents
    
    pdf_files = list(input_path.glob("*.pdf"))
    
    if not pdf_files:
        print(f"⚠️  No PDF files found in {input_dir}")
        return documents
    
    print(f"📄 Processing {len(pdf_files)} PDF files from {collection_name}...")
    
    for pdf_file in pdf_files:
        try:
            doc_data = extract_pdf_content(str(pdf_file))
            documents.append(doc_data)
            print(f"  ✅ Processed: {pdf_file.name}")
        except Exception as e:
            print(f"  ❌ Error processing {pdf_file.name}: {e}")
    
    return documents

def main():
    """Main processing workflow for Round 1B collections."""
    print("🚀 Starting Round 1B: Persona-Driven Document Intelligence")
    print("=" * 60)
    
    # Initialize logger and processor
    logger = PersonaLogger()
    processor = PersonaDocumentProcessor()
    
    # Collections to process
    collections = {
        'travel': 'data/travel/input',
        'acrobat': 'data/acrobat/input', 
        'recipes': 'data/recipes/input'
    }
    
    all_results = {}
    
    for collection_name, input_dir in collections.items():
        print(f"\n📁 Processing {collection_name.upper()} Collection")
        print("-" * 40)
        
        start_time = time.time()
        
        # Load documents
        documents = process_collection_documents(collection_name, input_dir)
        
        if not documents:
            print(f"⏭️  Skipping {collection_name} - no documents found")
            continue
        
        # Process with persona intelligence
        try:
            results = processor.process_collection(collection_name, documents)
            processing_time = time.time() - start_time
            
            # Log results
            logger.log_collection_processing(
                collection_name, 
                len(documents), 
                results['personas_analyzed'], 
                processing_time
            )
            
            # Store results
            all_results[collection_name] = results
            
            # Print summary
            print(f"\n✅ {collection_name.upper()} COLLECTION PROCESSED")
            print(f"   Documents: {results['total_documents']}")
            print(f"   Personas: {results['personas_analyzed']}")
            print(f"   Time: {processing_time:.2f}s")
            
            # Show top insights for each persona
            for persona_id, persona_results in results['results'].items():
                relevant_sections = persona_results['total_relevant_sections']
                if relevant_sections > 0:
                    top_score = persona_results['top_sections'][0]['relevance_score'] if persona_results['top_sections'] else 0
                    print(f"   {persona_results['persona_name']}: {relevant_sections} sections (top: {top_score:.3f})")
                    
                    # Log persona processing
                    avg_score = sum(s['relevance_score'] for s in persona_results['top_sections'][:5]) / min(5, len(persona_results['top_sections'])) if persona_results['top_sections'] else 0
                    logger.log_persona_processing(
                        persona_results['persona_name'],
                        collection_name,
                        relevant_sections,
                        avg_score
                    )
        
        except Exception as e:
            logger.log_error(e, f"processing {collection_name} collection")
            print(f"❌ Error processing {collection_name}: {e}")
    
    # Save comprehensive results
    output_file = "data/persona_intelligence_results.json"
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n🎉 ROUND 1B PROCESSING COMPLETE!")
    print(f"📊 Results saved to: {output_file}")
    print(f"📝 Logs saved to: logs/")
    
    # Print final summary
    if all_results:
        print(f"\n📈 FINAL SUMMARY:")
        total_docs = sum(r['total_documents'] for r in all_results.values())
        total_personas = sum(r['personas_analyzed'] for r in all_results.values())
        print(f"   Total Documents Processed: {total_docs}")
        print(f"   Total Persona Analyses: {total_personas}")
        print(f"   Collections Completed: {len(all_results)}")

if __name__ == "__main__":
    main()

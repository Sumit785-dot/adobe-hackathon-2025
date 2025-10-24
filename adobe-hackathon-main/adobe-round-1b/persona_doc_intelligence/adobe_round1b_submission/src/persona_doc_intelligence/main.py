"""
Main processing engine for persona-driven document intelligence.
"""
import json
import os
from typing import Dict, List, Any, Optional
from .persona_model.definitions import PersonaLoader, Persona
from .scoring.score import RelevanceScorer, CrossDocumentAnalyzer

class PersonaDocumentProcessor:
    """Main processor for persona-driven document analysis."""
    
    def __init__(self, config_dir: str = "config/personas"):
        self.persona_loader = PersonaLoader(config_dir)
        self.relevance_scorer = RelevanceScorer()
        self.cross_doc_analyzer = CrossDocumentAnalyzer()
    
    def process_collection(self, collection_name: str, documents: List[Dict[str, Any]], 
                          min_relevance_threshold: float = 0.3) -> Dict[str, Any]:
        """Process a document collection for all personas."""
        personas = self.persona_loader.get_collection_personas(collection_name)
        results = {}
        
        for persona_id, persona in personas.items():
            persona_results = self._process_persona_collection(
                persona, documents, min_relevance_threshold
            )
            results[persona_id] = persona_results
        
        return {
            'collection': collection_name,
            'total_documents': len(documents),
            'personas_analyzed': len(personas),
            'results': results
        }
    
    def _process_persona_collection(self, persona: Persona, documents: List[Dict[str, Any]], 
                                   min_threshold: float) -> Dict[str, Any]:
        """Process documents for a single persona."""
        all_sections = []
        scored_sections = []
        
        # Extract and score all sections
        for doc in documents:
            doc_sections = self._extract_document_sections(doc)
            for section in doc_sections:
                section['document'] = doc.get('filename', 'unknown')
                all_sections.append(section)
                
                # Score section for this persona
                score_data = self.relevance_scorer.calculate_relevance_score(section, persona)
                
                if score_data['final_score'] >= min_threshold:
                    section_with_score = {
                        **section,
                        'relevance_score': score_data['final_score'],
                        'component_scores': score_data['component_scores'],
                        'reasoning': score_data['reasoning']
                    }
                    scored_sections.append(section_with_score)
        
        # Sort by relevance score
        scored_sections.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        # Find cross-document insights
        cross_insights = self.cross_doc_analyzer.find_complementary_sections(
            scored_sections[:10], persona  # Top 10 for cross-analysis
        )
        
        # Generate persona summary
        summary = self._generate_persona_summary(persona, scored_sections)
        
        return {
            'persona_name': persona.name,
            'persona_goal': persona.job_to_be_done.primary_goal,
            'total_relevant_sections': len(scored_sections),
            'top_sections': scored_sections[:5],  # Top 5 most relevant
            'cross_document_insights': cross_insights,
            'persona_summary': summary
        }
    
    def _extract_document_sections(self, document: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract sections from a document (assumes Round 1A structure output)."""
        sections = []
        
        # Handle Round 1A JSON output format
        if 'headings' in document:
            for heading_data in document['headings']:
                section = {
                    'heading': heading_data.get('text', ''),
                    'level': heading_data.get('level', 'H1'),
                    'page': heading_data.get('page', 1),
                    'text': heading_data.get('text', '')  # This would be expanded content in real implementation
                }
                sections.append(section)
        
        # Handle direct text content
        elif 'content' in document:
            # Split content into logical sections
            content = document['content']
            paragraphs = content.split('\n\n')
            
            for i, paragraph in enumerate(paragraphs):
                if len(paragraph.strip()) > 50:  # Minimum content length
                    section = {
                        'heading': f"Section {i+1}",
                        'level': 'H1',
                        'page': 1,
                        'text': paragraph.strip()
                    }
                    sections.append(section)
        
        return sections
    
    def _generate_persona_summary(self, persona: Persona, sections: List[Dict[str, Any]]) -> str:
        """Generate a summary of findings for this persona."""
        if not sections:
            return f"No highly relevant content found for {persona.name}"
        
        top_score = sections[0]['relevance_score']
        avg_score = sum(s['relevance_score'] for s in sections[:5]) / min(5, len(sections))
        
        summary = f"Found {len(sections)} relevant sections for {persona.name}. "
        summary += f"Top relevance score: {top_score:.2f}, "
        summary += f"Average top-5 score: {avg_score:.2f}. "
        
        # Add key themes
        key_themes = self._extract_key_themes(sections[:5])
        if key_themes:
            summary += f"Key themes: {', '.join(key_themes)}."
        
        return summary
    
    def _extract_key_themes(self, sections: List[Dict[str, Any]]) -> List[str]:
        """Extract key themes from top sections."""
        all_text = " ".join([s.get('text', '') + " " + s.get('heading', '') for s in sections])
        
        # Simple theme extraction based on common words
        import re
        from collections import Counter
        
        words = re.findall(r'\b[a-zA-Z]{4,}\b', all_text.lower())
        common_words = Counter(words).most_common(5)
        
        return [word for word, count in common_words if count > 1]

def main():
    """Main entry point for testing."""
    processor = PersonaDocumentProcessor()
    
    # Example usage
    sample_documents = [
        {
            'filename': 'sample.pdf',
            'content': 'Sample content for testing the persona processing system.'
        }
    ]
    
    results = processor.process_collection('travel', sample_documents)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()

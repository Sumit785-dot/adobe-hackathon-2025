"""
Integration wrapper for your existing Round 1A text.py code.
"""
from pathlib import Path
from typing import Dict, Any
from .round1a_extractor import extract_title_and_outline

class Round1AIntegration:
    """Wrapper to use your existing Round 1A code with Round 1B."""
    
    def extract_pdf_structure(self, pdf_path: str) -> Dict[str, Any]:
        """
        Use your Round 1A extract_title_and_outline function and convert to Round 1B format.
        """
        # Call your Round 1A function
        round1a_result = extract_title_and_outline(pdf_path)
        
        # Convert to Round 1B expected format
        return {
            'filename': Path(pdf_path).name,
            'title': round1a_result.get('title', 'Untitled Document'),
            'content': self._build_full_content(round1a_result),
            'headings': self._convert_headings(round1a_result.get('outline', []))
        }
    
    def _build_full_content(self, round1a_data: Dict) -> str:
        """Build full text content from Round 1A structure."""
        content_parts = []
        
        # Add title
        if round1a_data.get('title'):
            content_parts.append(round1a_data['title'])
        
        # Add headings as content sections
        for heading in round1a_data.get('outline', []):
            content_parts.append(f"{heading['text']}")
        
        return '\n\n'.join(content_parts)
    
    def _convert_headings(self, outline: list) -> list:
        """Convert Round 1A outline format to Round 1B headings format."""
        headings = []
        
        for item in outline:
            headings.append({
                'text': item.get('text', ''),
                'level': item.get('level', 'H1'),
                'page': item.get('page', 1),
                'section_text': item.get('text', '')  # Use heading text as section content
            })
        
        return headings

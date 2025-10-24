"""
Relevance scoring engine for persona-content matching.
"""
import re
from typing import Dict, List, Tuple, Any
from ..persona_model.definitions import Persona
from ..data_processing.semantic import SemanticAnalyzer, ContentAnalyzer

class RelevanceScorer:
    """Calculate relevance scores for content sections against personas."""
    
    def __init__(self):
        self.semantic_analyzer = SemanticAnalyzer()
        self.content_analyzer = ContentAnalyzer()
    
    def calculate_relevance_score(self, section: Dict[str, Any], persona: Persona) -> Dict[str, Any]:
        """Calculate comprehensive relevance score for a section."""
        text = section.get('text', '')
        heading = section.get('heading', '')
        
        # Combined text for analysis
        combined_text = f"{heading} {text}"
        
        # Calculate component scores
        keyword_score = self._calculate_keyword_score(combined_text, persona)
        semantic_score = self._calculate_semantic_score(combined_text, persona)
        utility_score = self._calculate_utility_score(combined_text, persona)
        constraint_score = self._calculate_constraint_score(combined_text, persona)
        
        # Weighted final score
        final_score = (
            keyword_score * 0.3 +
            semantic_score * 0.4 +
            utility_score * 0.2 +
            constraint_score * 0.1
        )
        
        return {
            'final_score': final_score,
            'component_scores': {
                'keyword_score': keyword_score,
                'semantic_score': semantic_score,
                'utility_score': utility_score,
                'constraint_score': constraint_score
            },
            'reasoning': self._generate_reasoning(
                section, persona, keyword_score, semantic_score, utility_score, constraint_score
            )
        }
    
    def _calculate_keyword_score(self, text: str, persona: Persona) -> float:
        """Calculate keyword relevance score."""
        text_lower = text.lower()
        prefs = persona.content_preferences
        
        # Positive keyword matches
        positive_matches = 0
        for keyword in prefs.essential_keywords:
            pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            positive_matches += matches
        
        # Negative keyword penalties
        negative_matches = 0
        for keyword in prefs.avoid_keywords:
            pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
            matches = len(re.findall(pattern, text_lower))
            negative_matches += matches
        
        # Calculate score
        text_length = len(text_lower.split())
        if text_length == 0:
            return 0.0
        
        positive_score = min(positive_matches / text_length * 20, 1.0)
        negative_penalty = min(negative_matches / text_length * 10, 0.5)
        
        return max(positive_score - negative_penalty, 0.0)
    
    def _calculate_semantic_score(self, text: str, persona: Persona) -> float:
        """Calculate semantic similarity score."""
        # Create persona context from JTBD and priorities
        persona_context = f"{persona.job_to_be_done.primary_goal} " + \
                         " ".join(persona.characteristics.priorities) + " " + \
                         " ".join(persona.content_preferences.essential_keywords)
        
        try:
            similarity = self.semantic_analyzer.calculate_semantic_similarity(text, persona_context)
            return float(similarity)
        except:
            return 0.0
    
    def _calculate_utility_score(self, text: str, persona: Persona) -> float:
        """Calculate practical utility score."""
        actionability = self.content_analyzer.assess_actionability(text)
        informativeness = self.content_analyzer.assess_informativeness(text)
        
        # Weight based on persona experience level
        if persona.characteristics.experience_level == "beginner":
            # Beginners need more actionable content
            return actionability * 0.7 + informativeness * 0.3
        elif persona.characteristics.experience_level == "expert":
            # Experts value information more
            return actionability * 0.3 + informativeness * 0.7
        else:
            # Intermediate users need balanced content
            return actionability * 0.5 + informativeness * 0.5
    
    def _calculate_constraint_score(self, text: str, persona: Persona) -> float:
        """Calculate constraint alignment score."""
        text_lower = text.lower()
        constraints = persona.characteristics.constraints
        
        constraint_alignment = 0
        total_constraints = len(constraints)
        
        if total_constraints == 0:
            return 1.0
        
        # Check alignment with each constraint
        for constraint in constraints:
            if self._check_constraint_alignment(text_lower, constraint):
                constraint_alignment += 1
        
        return constraint_alignment / total_constraints
    
    def _check_constraint_alignment(self, text: str, constraint: str) -> bool:
        """Check if text aligns with a specific constraint."""
        constraint_patterns = {
            'budget_conscious': [r'\b(budget|cheap|affordable|inexpensive|free|save|discount)\b'],
            'child_friendly': [r'\b(family|child|kid|children|playground|safe)\b'],
            'safety_focused': [r'\b(safe|secure|safety|recommended|well-lit|popular)\b'],
            'time_limited': [r'\b(quick|fast|easy|simple|nearby|close)\b'],
            'authentic_experiences': [r'\b(authentic|traditional|local|genuine|original)\b'],
            'educational_focus': [r'\b(learn|history|culture|museum|educational|knowledge)\b'],
            'quality_focused': [r'\b(quality|best|top|excellent|premium|recommended)\b'],
            'workflow_efficiency': [r'\b(efficient|workflow|process|streamline|automate)\b'],
            'learning_focused': [r'\b(learn|tutorial|guide|instruction|step|beginner)\b'],
            'simple_techniques': [r'\b(simple|easy|basic|quick|straightforward)\b'],
            'nutritional_value': [r'\b(healthy|nutritious|vitamin|protein|fresh|wholesome)\b']
        }
        
        patterns = constraint_patterns.get(constraint, [])
        for pattern in patterns:
            if re.search(pattern, text):
                return True
        
        return False
    
    def _generate_reasoning(self, section: Dict[str, Any], persona: Persona, 
                          keyword_score: float, semantic_score: float, 
                          utility_score: float, constraint_score: float) -> str:
        """Generate human-readable reasoning for the score."""
        reasons = []
        
        if keyword_score > 0.7:
            reasons.append("Strong keyword matches with persona interests")
        elif keyword_score > 0.4:
            reasons.append("Moderate keyword relevance")
        else:
            reasons.append("Limited keyword matches")
        
        if semantic_score > 0.6:
            reasons.append("High semantic alignment with persona goals")
        elif semantic_score > 0.3:
            reasons.append("Some semantic relevance to persona needs")
        
        if utility_score > 0.7:
            reasons.append("Highly actionable content")
        elif utility_score > 0.4:
            reasons.append("Moderately useful information")
        
        if constraint_score > 0.7:
            reasons.append("Well-aligned with persona constraints")
        elif constraint_score < 0.3:
            reasons.append("May not fully meet persona constraints")
        
        return "; ".join(reasons)

class CrossDocumentAnalyzer:
    """Analyze connections and insights across multiple documents."""
    
    def __init__(self):
        self.semantic_analyzer = SemanticAnalyzer()
    
    def find_complementary_sections(self, sections: List[Dict[str, Any]], 
                                  persona: Persona) -> List[Dict[str, Any]]:
        """Find sections that complement each other across documents."""
        complementary_groups = []
        
        # Group sections by semantic similarity
        for i, section1 in enumerate(sections):
            for j, section2 in enumerate(sections[i+1:], i+1):
                similarity = self.semantic_analyzer.calculate_semantic_similarity(
                    section1.get('text', ''), 
                    section2.get('text', '')
                )
                
                if similarity > 0.3:  # Threshold for complementary content
                    complementary_groups.append({
                        'sections': [section1, section2],
                        'similarity': similarity,
                        'insight': self._generate_cross_document_insight(section1, section2, persona)
                    })
        
        return complementary_groups
    
    def _generate_cross_document_insight(self, section1: Dict[str, Any], 
                                       section2: Dict[str, Any], 
                                       persona: Persona) -> str:
        """Generate insight from complementary sections."""
        doc1 = section1.get('document', 'Document 1')
        doc2 = section2.get('document', 'Document 2')
        
        return f"Complementary information found in {doc1} and {doc2} " + \
               f"relevant to {persona.name}'s goal of {persona.job_to_be_done.primary_goal}"

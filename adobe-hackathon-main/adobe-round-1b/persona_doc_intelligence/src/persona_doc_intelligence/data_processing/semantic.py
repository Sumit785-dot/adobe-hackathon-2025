"""
Semantic content analysis for persona matching.
"""
import re
import numpy as np
from collections import Counter
from typing import List, Dict, Any, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class SemanticAnalyzer:
    """Semantic content analysis for document sections."""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.95
        )
        self.fitted = False
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract key entities from text content."""
        text_lower = text.lower()
        
        entities = {
            'locations': self._extract_locations(text_lower),
            'activities': self._extract_activities(text_lower),
            'features': self._extract_features(text_lower),
            'topics': self._extract_topics(text_lower)
        }
        
        return entities
    
    def _extract_locations(self, text: str) -> List[str]:
        """Extract location-related terms."""
        location_patterns = [
            r'\b(restaurant|hotel|museum|beach|park|market|city|town|village|cafe|bar)\b',
            r'\b(nice|cannes|marseille|lyon|paris|provence|riviera)\b',
            r'\b(downtown|center|centre|district|area|region)\b'
        ]
        
        locations = []
        for pattern in location_patterns:
            matches = re.findall(pattern, text)
            locations.extend(matches)
        
        return list(set(locations))
    
    def _extract_activities(self, text: str) -> List[str]:
        """Extract activity-related terms."""
        activity_patterns = [
            r'\b(visit|explore|enjoy|experience|discover|try|taste|see|do)\b',
            r'\b(swimming|hiking|cooking|dining|shopping|sightseeing)\b',
            r'\b(festival|event|tour|trip|excursion|activity)\b'
        ]
        
        activities = []
        for pattern in activity_patterns:
            matches = re.findall(pattern, text)
            activities.extend(matches)
        
        return list(set(activities))
    
    def _extract_features(self, text: str) -> List[str]:
        """Extract feature/characteristic terms."""
        feature_patterns = [
            r'\b(family|child|kid|adult|senior|group|couple)\b',
            r'\b(budget|cheap|expensive|luxury|premium|affordable)\b',
            r'\b(safe|secure|dangerous|recommended|popular|famous)\b',
            r'\b(traditional|modern|historic|contemporary|authentic)\b'
        ]
        
        features = []
        for pattern in feature_patterns:
            matches = re.findall(pattern, text)
            features.extend(matches)
        
        return list(set(features))
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract topic-related terms."""
        # Extract key phrases and important terms
        words = re.findall(r'\b[a-z]{3,}\b', text)
        word_freq = Counter(words)
        
        # Return most frequent meaningful words
        return [word for word, freq in word_freq.most_common(10) if freq > 1]
    
    def calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts."""
        if not self.fitted:
            # Fit vectorizer on both texts
            corpus = [text1, text2]
            self.vectorizer.fit(corpus)
            self.fitted = True
        
        try:
            # Transform texts to vectors
            vectors = self.vectorizer.transform([text1, text2])
            
            # Calculate cosine similarity
            similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
            return float(similarity)
        except:
            # Fallback to simple word overlap
            return self._simple_word_overlap(text1, text2)
    
    def _simple_word_overlap(self, text1: str, text2: str) -> float:
        """Simple word overlap similarity as fallback."""
        words1 = set(re.findall(r'\b[a-z]{3,}\b', text1.lower()))
        words2 = set(re.findall(r'\b[a-z]{3,}\b', text2.lower()))
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0

class ContentAnalyzer:
    """Analyze content for actionability and utility."""
    
    def assess_actionability(self, text: str) -> float:
        """Assess how actionable/practical the content is."""
        text_lower = text.lower()
        
        # Actionable indicators
        action_patterns = [
            r'\b(how to|step|instruction|guide|tip|advice)\b',
            r'\b(visit|go to|try|book|reserve|call|contact)\b',
            r'\b(address|phone|website|hours|price|cost)\b',
            r'\b(recommended|suggest|should|must|need to)\b'
        ]
        
        action_score = 0
        for pattern in action_patterns:
            matches = len(re.findall(pattern, text_lower))
            action_score += matches
        
        # Normalize by text length
        text_length = len(text_lower.split())
        if text_length == 0:
            return 0.0
        
        return min(action_score / text_length * 10, 1.0)
    
    def assess_informativeness(self, text: str) -> float:
        """Assess information density and usefulness."""
        text_lower = text.lower()
        
        # Information indicators
        info_patterns = [
            r'\b(known for|famous for|featuring|includes|offers)\b',
            r'\b(history|culture|tradition|story|background)\b',
            r'\b(located|situated|found|available|open)\b',
            r'\b(specializes|serves|provides|contains)\b'
        ]
        
        info_score = 0
        for pattern in info_patterns:
            matches = len(re.findall(pattern, text_lower))
            info_score += matches
        
        # Check for specific details (numbers, names, dates)
        specific_patterns = [
            r'\b\d+\b',  # Numbers
            r'\b[A-Z][a-z]+\b',  # Proper nouns
            r'\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
            r'\b(january|february|march|april|may|june|july|august|september|october|november|december)\b'
        ]
        
        for pattern in specific_patterns:
            matches = len(re.findall(pattern, text))
            info_score += matches * 0.5
        
        # Normalize by text length
        text_length = len(text_lower.split())
        if text_length == 0:
            return 0.0
        
        return min(info_score / text_length * 5, 1.0)

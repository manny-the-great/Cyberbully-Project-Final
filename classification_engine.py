"""
Classification Engine - Core AI for Cyberbullying Detection
Analyzes text and classifies as safe or toxic in real-time
"""

import re
import json
from typing import Dict, List, Tuple
from datetime import datetime


class ClassificationEngine:
    """
    AI-powered classification engine for detecting cyberbullying and toxic content
    """
    
    def __init__(self):
        self.toxic_patterns = self._initialize_patterns()
        self.context_analyzers = self._initialize_context_analyzers()
        
    def _initialize_patterns(self) -> Dict:
        """Initialize comprehensive toxic content patterns"""
        return {
            'hate_speech': {
                'keywords': [
                    'hate', 'racist', 'nazi', 'supremacist', 'bigot',
                    'xenophobic', 'homophobic', 'transphobic', 'sexist'
                ],
                'severity': 'high',
                'weight': 10
            },
            'threats': {
                'keywords': [
                    'kill yourself', 'kys', 'hurt you', 'beat you up',
                    'gonna get you', 'watch your back', 'dead meat',
                    'end you', 'destroy you'
                ],
                'severity': 'critical',
                'weight': 15
            },
            'harassment': {
                'keywords': [
                    'worthless', 'pathetic', 'loser', 'nobody likes you',
                    'everyone hates you', 'waste of space', 'kill yourself',
                    'go die', 'unalive yourself', 'neck yourself'
                ],
                'severity': 'high',
                'weight': 12
            },
            'profanity': {
                'keywords': [
                    'f**k', 'sh*t', 'b*tch', 'a**hole', 'damn you',
                    'stupid', 'idiot', 'moron', 'dumb', 'retard'
                ],
                'severity': 'medium',
                'weight': 5
            },
            'sexual_harassment': {
                'keywords': [
                    'pervert', 'creep', 'sexual predator', 'inappropriate',
                    'send nudes', 'sexy pics', 'wanna hook up'
                ],
                'severity': 'high',
                'weight': 11
            },
            'exclusion': {
                'keywords': [
                    'nobody wants you', 'go away', 'not welcome here',
                    'leave us alone', 'get lost', 'we hate you'
                ],
                'severity': 'medium',
                'weight': 6
            },
            'personal_attacks': {
                'keywords': [
                    'ugly', 'fat', 'disgusting', 'gross', 'hideous',
                    'you smell', 'freak', 'weirdo', 'psycho'
                ],
                'severity': 'medium',
                'weight': 7
            }
        }
    
    def _initialize_context_analyzers(self) -> Dict:
        """Initialize context-aware analysis patterns"""
        return {
            'repeated_harassment': r'(.)\1{4,}',  # Excessive character repetition
            'all_caps': r'^[A-Z\s!?]{10,}$',  # Aggressive all caps
            'excessive_punctuation': r'[!?]{3,}',  # Excessive punctuation
            'leetspeak': {
                '0': 'o', '1': 'i', '3': 'e', '4': 'a',
                '5': 's', '7': 't', '8': 'b', '@': 'a',
                '$': 's', '!': 'i', '|': 'l'
            }
        }
    
    def preprocess_text(self, text: str) -> str:
        """Normalize text for better detection"""
        if not text:
            return ""
        
        # Convert to lowercase
        processed = text.lower()
        
        # Handle leetspeak substitutions
        for leet, normal in self.context_analyzers['leetspeak'].items():
            processed = processed.replace(leet, normal)
        
        # Remove extra spaces
        processed = ' '.join(processed.split())
        
        # Remove URLs (toxicity can hide in text around URLs)
        processed = re.sub(r'http\S+|www\.\S+', '', processed)
        
        return processed.strip()
    
    def calculate_toxicity_score(self, text: str) -> Dict:
        """
        Calculate comprehensive toxicity score
        Returns: {
            'is_toxic': bool,
            'confidence': float,
            'categories': list,
            'severity': str,
            'details': dict
        }
        """
        original_text = text
        processed_text = self.preprocess_text(text)
        
        if not processed_text:
            return self._safe_response()
        
        # Initialize scoring
        total_score = 0
        detected_categories = []
        matched_patterns = []
        
        # Check against all toxic patterns
        for category, config in self.toxic_patterns.items():
            for keyword in config['keywords']:
                if keyword.lower() in processed_text:
                    total_score += config['weight']
                    if category not in detected_categories:
                        detected_categories.append(category)
                    matched_patterns.append({
                        'category': category,
                        'pattern': keyword,
                        'severity': config['severity']
                    })
        
        # Context analysis (adds to score)
        context_score = self._analyze_context(original_text)
        total_score += context_score
        
        # Determine if toxic (threshold: 5 points)
        is_toxic = total_score >= 5
        
        # Calculate confidence (0-100%)
        confidence = min(total_score * 6, 100)
        
        # Determine overall severity
        severity = self._determine_severity(total_score, matched_patterns)
        
        return {
            'is_toxic': is_toxic,
            'confidence': confidence,
            'categories': detected_categories,
            'severity': severity,
            'toxicity_score': total_score,
            'matched_patterns': matched_patterns,
            'timestamp': datetime.now().isoformat(),
            'action': 'REJECT' if is_toxic else 'APPROVE'
        }
    
    def _analyze_context(self, text: str) -> int:
        """Analyze contextual indicators of toxicity"""
        score = 0
        
        # Check for all caps (aggressive tone)
        if re.search(self.context_analyzers['all_caps'], text):
            score += 2
        
        # Check for excessive punctuation (aggressive)
        if re.search(self.context_analyzers['excessive_punctuation'], text):
            score += 1
        
        # Check for character flooding (spam/harassment)
        if re.search(self.context_analyzers['repeated_harassment'], text):
            score += 2
        
        return score
    
    def _determine_severity(self, score: int, patterns: List[Dict]) -> str:
        """Determine severity level based on score and patterns"""
        # Check for critical patterns first
        for pattern in patterns:
            if pattern['severity'] == 'critical':
                return 'CRITICAL'
        
        if score >= 15:
            return 'CRITICAL'
        elif score >= 10:
            return 'HIGH'
        elif score >= 5:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def _safe_response(self) -> Dict:
        """Return response for safe/clean content"""
        return {
            'is_toxic': False,
            'confidence': 0,
            'categories': [],
            'severity': 'NONE',
            'toxicity_score': 0,
            'matched_patterns': [],
            'timestamp': datetime.now().isoformat(),
            'action': 'APPROVE'
        }
    
    def classify(self, text: str) -> Dict:
        """
        Main classification method
        Returns classification result with action (APPROVE/REJECT)
        """
        result = self.calculate_toxicity_score(text)
        
        # Add human-readable message
        if result['is_toxic']:
            result['message'] = self._generate_rejection_message(result)
        else:
            result['message'] = "Comment approved - no cyberbullying detected"
        
        return result
    
    def _generate_rejection_message(self, result: Dict) -> str:
        """Generate appropriate rejection message based on detection"""
        categories = result['categories']
        severity = result['severity']
        
        if severity == 'CRITICAL':
            return "This comment contains serious threats or hate speech and has been blocked."
        elif 'harassment' in categories or 'threats' in categories:
            return "This comment contains harassment or threatening language and cannot be posted."
        elif 'hate_speech' in categories:
            return "This comment contains hate speech and violates community guidelines."
        else:
            return "This comment contains inappropriate content and has been flagged."


# Example usage and testing
if __name__ == "__main__":
    engine = ClassificationEngine()
    
    # Test cases
    test_comments = [
        "Hey, great post! I really enjoyed reading this.",
        "You're so stupid and worthless",
        "I HATE YOU!!! Go away nobody wants you here!!!",
        "kys loser",
        "This is amazing work, keep it up!",
        "ur ugly and fat lol",
        "Nice picture! Looking good 😊"
    ]
    
    print("=" * 60)
    print("CLASSIFICATION ENGINE TEST")
    print("=" * 60)
    
    for comment in test_comments:
        result = engine.classify(comment)
        print(f"\nComment: '{comment}'")
        print(f"Action: {result['action']}")
        print(f"Toxic: {result['is_toxic']}")
        print(f"Confidence: {result['confidence']}%")
        print(f"Severity: {result['severity']}")
        if result['categories']:
            print(f"Categories: {', '.join(result['categories'])}")
        print(f"Message: {result['message']}")
        print("-" * 60)

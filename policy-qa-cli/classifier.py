"""
Coverage Classifier Module
Function: classifyText()
Purpose: Classify coverage types in policy documents
"""

from typing import Dict, List


class CoverageClassifier:
    """
    Classify coverage types in policy documents
    """
    
    # Coverage categories and their keywords
    COVERAGE_TYPES = {
        "Health Coverage": [
            "hospitalization", "medical", "surgery", "treatment", 
            "hospital", "doctor", "physician", "healthcare"
        ],
        "Maternity Benefits": [
            "maternity", "pregnancy", "newborn", "delivery", 
            "caesarean", "antenatal", "postnatal"
        ],
        "Emergency Care": [
            "emergency", "ambulance", "urgent", "critical", 
            "accident", "trauma"
        ],
        "Mental Health": [
            "mental", "psychiatric", "psychology", "counseling", 
            "therapy", "depression", "anxiety"
        ],
        "Claims & Billing": [
            "claim", "reimbursement", "cashless", "payment", 
            "premium", "billing", "invoice"
        ],
        "Exclusions": [
            "exclusion", "not covered", "excluded", "limitation", 
            "waiting", "restricted"
        ],
        "Preventive Care": [
            "preventive", "screening", "checkup", "vaccination", 
            "immunization", "wellness"
        ],
        "Chronic Disease": [
            "chronic", "diabetes", "hypertension", "asthma", 
            "arthritis", "kidney", "liver"
        ]
    }
    
    def classify_text(self, text: str) -> Dict[str, int]:
        """
        Classify coverage types in text
        
        Args:
            text: Document text to classify
        
        Returns:
            Dictionary of {category: mention_count}
        """
        text_lower = text.lower()
        classification = {}
        
        for category, keywords in self.COVERAGE_TYPES.items():
            count = self._count_keywords(text_lower, keywords)
            if count > 0:
                classification[category] = count
        
        # Sort by count (descending)
        return dict(sorted(classification.items(), key=lambda x: x[1], reverse=True))
    
    def _count_keywords(self, text: str, keywords: List[str]) -> int:
        """Count occurrences of keywords in text"""
        total = 0
        for keyword in keywords:
            total += text.count(keyword)
        return total
    
    def get_category_details(self, category: str) -> List[str]:
        """Get keywords for a specific category"""
        return self.COVERAGE_TYPES.get(category, [])

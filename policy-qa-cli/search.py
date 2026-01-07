"""
Semantic Search Engine Module
Function: searchText()
Purpose: Search for relevant sections based on user query
"""

from typing import List, Tuple, Dict


class SemanticSearchEngine:
    """
    Search engine for finding relevant policy sections
    """
    
    def __init__(self, sections: Dict[str, str], raw_text: str, config):
        self.sections = sections
        self.raw_text = raw_text
        self.config = config
    
    def search_text(self, query: str, top_k: int = None) -> List[Tuple[str, str, float]]:
        """
        Search for relevant sections
        
        Args:
            query: Search query
            top_k: Number of results to return
        
        Returns:
            List of (section_title, snippet, score) tuples
        """
        if top_k is None:
            top_k = self.config.TOP_K_RESULTS
        
        query_lower = query.lower()
        query_words = [w for w in query_lower.split() if len(w) > 2]
        
        if not query_words:
            return []
        
        results = []
        
        # Search in each section
        for section_title, section_content in self.sections.items():
            content_lower = section_content.lower()
            
            # Calculate relevance score
            score = self._calculate_score(content_lower, query_lower, query_words)
            
            if score > 0:
                snippet = self._extract_snippet(section_content, query_words)
                results.append((section_title, snippet, float(score)))
        
        # Sort by score (descending)
        results.sort(key=lambda x: x[2], reverse=True)
        
        return results[:top_k]
    
    def _calculate_score(self, content: str, query: str, query_words: List[str]) -> float:
        """Calculate relevance score"""
        score = 0.0
        
        # Exact query match (high weight)
        if query in content:
            score += 50
        
        # Individual word matches
        for word in query_words:
            count = content.count(word)
            score += count * 10
        
        # Proximity bonus (words appearing close together)
        if len(query_words) >= 2:
            for i in range(len(query_words) - 1):
                word1 = query_words[i]
                word2 = query_words[i + 1]
                # Check if words appear within 50 characters of each other
                idx1 = content.find(word1)
                if idx1 != -1:
                    idx2 = content.find(word2, idx1)
                    if idx2 != -1 and (idx2 - idx1) < 50:
                        score += 20
        
        return score
    
    def _extract_snippet(self, text: str, query_words: List[str]) -> str:
        """Extract relevant snippet from text"""
        text_lower = text.lower()
        snippet_size = self.config.SNIPPET_SIZE
        
        # Find best position (where most query words appear)
        best_pos = 0
        best_score = 0
        
        for i in range(0, len(text), 50):
            window = text_lower[i:i + snippet_size]
            score = sum(window.count(word) for word in query_words)
            
            if score > best_score:
                best_score = score
                best_pos = i
        
        # Extract snippet
        snippet = text[best_pos:best_pos + snippet_size]
        
        # Add ellipsis if needed
        if best_pos > 0:
            snippet = "..." + snippet
        if best_pos + snippet_size < len(text):
            snippet = snippet + "..."
        
        return snippet.strip()

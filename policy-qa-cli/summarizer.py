"""
Section Summarizer Module
Function: summarizeText()
Purpose: Summarize policy sections using Groq AI
"""

from typing import Dict
from groq_api import GroqAPI


class SectionSummarizer:
    """
    Summarize policy sections using AI
    """
    
    def __init__(self, config):
        self.config = config
        self.groq_api = GroqAPI(config)
    
    def summarize_text(self, text: str, max_words: int = 100, user_language: str = "english") -> str:
        """
        Summarize given text
        
        Args:
            text: Text to summarize
            max_words: Maximum words in summary
            user_language: User's preferred language
        
        Returns:
            Summarized text
        """
        # Limit input text size
        max_input = 2000
        if len(text) > max_input:
            text = text[:max_input] + "..."
        
        system_prompt = (
            f"You are a policy summarizer. Summarize the given text "
            f"in {max_words} words or less. Be concise and clear. "
            f"Focus on key information only."
        )
        
        user_prompt = f"Summarize this policy section:\n\n{text}"
        
        try:
            summary = self.groq_api.chat(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                user_query=user_language,  # Detect language
                max_tokens=200
            )
            return summary
        except Exception as e:
            return f"❌ Summarization error: {str(e)}"
    
    def summarize_multiple(self, sections: Dict[str, str], max_sections: int = 5) -> Dict[str, str]:
        """
        Summarize multiple sections
        """
        summaries = {}
        count = 0
        
        for section_name, content in sections.items():
            if count >= max_sections:
                break
            
            summary = self.summarize_text(content)
            summaries[section_name] = summary
            count += 1
        
        return summaries

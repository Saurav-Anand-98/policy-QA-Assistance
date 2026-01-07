"""
Groq API Module
Purpose: Human-like casual conversations
"""

import requests
from typing import Optional
import re


class GroqAPI:
    """
    Groq API wrapper with human-like responses
    """
    
    def __init__(self, config):
        self.config = config
        self.api_key = config.GROQ_API_KEY
        self.api_url = config.GROQ_API_URL
        self.model = config.GROQ_MODEL
    
    def detect_language_style(self, text: str) -> str:
        """Detect user's language style"""
        text_lower = text.lower()
        
        # Hindi script check
        hindi_pattern = re.compile(r'[\u0900-\u097F]')
        has_hindi_script = bool(hindi_pattern.search(text))
        
        # Hinglish indicators
        hinglish_words = [
            'kya', 'hai', 'hain', 'ka', 'ki', 'ke', 'ko', 'se', 'me', 'mein',
            'aur', 'ya', 'yeh', 'woh', 'kaise', 'kahan', 'kab', 'kyun',
            'batao', 'bataiye', 'yaar', 'bhai', 'dost', 'matlab', 'kitna',
            'kuch', 'sab', 'jo', 'agar', 'toh', 'theek', 'accha', 'samajh'
        ]
        
        words = text_lower.split()
        hinglish_count = sum(1 for word in words if word in hinglish_words)
        
        # Determine language
        if has_hindi_script:
            return 'hindi'
        elif hinglish_count >= 1:
            return 'hinglish'
        else:
            return 'english'
    
    def chat(self, system_prompt: str, user_prompt: str, 
             user_query: str = "",
             max_tokens: Optional[int] = None, 
             temperature: Optional[float] = None) -> str:
        """
        Chat with human-like responses
        """
        # Detect language
        lang_style = self.detect_language_style(user_query) if user_query else 'english'
        
        # Enhanced system prompts for natural conversation
        language_styles = {
            'english': """
Reply in a casual, friendly English tone - like chatting with a friend. 
Use phrases like "Basically...", "You know...", "So here's the thing...", "Let me explain..."
Be warm, conversational, and helpful. Add personality!
""",
            'hindi': """
बिल्कुल आराम से हिंदी में बात करो। दोस्त से बात करने जैसा। 
"देखो...", "असल में...", "बात ये है..." जैसे phrases use करो।
गर्मजोशी से और मददगार तरीके से जवाब दो।
""",
            'hinglish': """
Bilkul casual Hinglish mein baat karo - jaise dost se baat ho rahi ho!
Use phrases like:
- "Dekho yaar...", "Baat ye hai...", "Acha sunao...", "Simple hai..."
- "Basically...", "Matlab...", "Samjhe?", "Theek hai na?"
- Mix Hindi-English naturally, jaise normally bolte hain
- Friendly aur helpful raho, formal mat bano
- Emojis occasionally use karo for friendliness
Keep it conversational, warm, and easy to understand!
"""
        }
        
        # Enhanced system prompt
        enhanced_system_prompt = f"""
{system_prompt}

CONVERSATION STYLE:
{language_styles[lang_style]}

IMPORTANT RULES:
- Don't be formal or robotic
- Talk like a helpful friend explaining things
- Use conversational fillers naturally
- Keep it simple and relatable
- Show empathy and understanding
- Make it feel like a real human conversation
"""
        
        if max_tokens is None:
            max_tokens = self.config.MAX_TOKENS
        if temperature is None:
            temperature = 0.7  # Increased for more natural/varied responses
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": enhanced_system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                return f"❌ API Error (Status {response.status_code})"
            
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
            
        except requests.exceptions.Timeout:
            return "❌ Timeout ho gaya yaar, phir try karo!"
        except Exception as e:
            return f"❌ Error: {str(e)}"

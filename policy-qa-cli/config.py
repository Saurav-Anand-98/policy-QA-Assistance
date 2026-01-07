"""
Configuration Management
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration"""
    
    # API Configuration
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
    
    # LLM Parameters (adjusted for more natural responses)
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))  # Increased for casual tone
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "600"))
    
    # Search Parameters
    TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "3"))
    SNIPPET_SIZE = int(os.getenv("SNIPPET_SIZE", "300"))
    MAX_CONTEXT_SIZE = int(os.getenv("MAX_CONTEXT_SIZE", "2000"))
    
    # Paths
    BASE_DIR = Path(__file__).parent
    DATA_DIR = BASE_DIR / "data"
    
    def __init__(self):
        """Ensure directories exist"""
        self.DATA_DIR.mkdir(exist_ok=True)
    
    def validate(self) -> bool:
        """Validate configuration"""
        if not self.GROQ_API_KEY:
            print("❌ GROQ_API_KEY missing in .env file!")
            return False
        return True

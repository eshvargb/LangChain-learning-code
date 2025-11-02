import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the conversational memory project."""
    
    # Ollama Configuration
    OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the conversational memory project."""
    
    # Ollama Configuration
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "gemma3:12b")
    
    # Metal acceleration for Ollama (macOS with Apple Silicon)
    LLAMA_METAL: str = os.getenv("LLAMA_METAL", "1")
    
    # Memory Configuration
    MEMORY_STORE_PATH: str = os.getenv("MEMORY_STORE_PATH", "./memory_store")
    MAX_MEMORY_TOKENS: int = int(os.getenv("MAX_MEMORY_TOKENS", "4000"))
    MEMORY_SEARCH_K: int = int(os.getenv("MEMORY_SEARCH_K", "5"))
    
    # Conversation Configuration
    MAX_CONVERSATION_HISTORY: int = int(os.getenv("MAX_CONVERSATION_HISTORY", "20"))
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
    
    @classmethod
    def ensure_metal_env(cls):
        """Ensure LLAMA_METAL environment variable is set for the current process."""
        if cls.LLAMA_METAL:
            os.environ["LLAMA_METAL"] = cls.LLAMA_METAL
    
    # Memory Configuration
    MEMORY_STORE_PATH = os.getenv('MEMORY_STORE_PATH', './memory_store')
    MAX_MEMORY_TOKENS = int(os.getenv('MAX_MEMORY_TOKENS', '4000'))
    MEMORY_SEARCH_K = int(os.getenv('MEMORY_SEARCH_K', '5'))
    
    # Conversation Configuration
    MAX_CONVERSATION_HISTORY = int(os.getenv('MAX_CONVERSATION_HISTORY', '20'))
    TEMPERATURE = float(os.getenv('TEMPERATURE', '0.7'))
    
    @classmethod
    def validate(cls):
        """Validate that required configurations are present."""
        if not os.path.exists(cls.MEMORY_STORE_PATH):
            os.makedirs(cls.MEMORY_STORE_PATH, exist_ok=True)
            print(f"Created memory store directory: {cls.MEMORY_STORE_PATH}")
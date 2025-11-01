"""
Configuration management for the backend.
Uses environment variables with sensible defaults.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
BASE_DIR = Path(__file__).parent.parent
load_dotenv(BASE_DIR / '.env')


class Config:
    """Base configuration"""
    
    # Flask
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = FLASK_ENV == 'development'
    HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    PORT = int(os.getenv('FLASK_PORT', 5050))
    
    # Database
    DATABASE_PATH = os.getenv('DATABASE_PATH', str(BASE_DIR / 'queries_responses.db'))
    
    # Session
    SESSION_TYPE = 'filesystem'
    SESSION_FILE_DIR = str(BASE_DIR / 'flask_session')
    
    # Data paths
    DATA_DIR = BASE_DIR / 'backend' / 'data'
    FAISS_INDEX_PATH = DATA_DIR / 'faiss_index.pkl'
    SCRAPED_DATA_PATH = DATA_DIR / 'scraped_data_clean.json'
    
    # Vector Store
    EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
    TOP_K_RETRIEVAL = int(os.getenv('TOP_K_RETRIEVAL', 5))
    TOP_K_RERANK = int(os.getenv('TOP_K_RERANK', 3))
    
    # LLM Configuration
    LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'huggingface')  # huggingface, openai, anthropic, ollama
    
    # HuggingFace
    HUGGINGFACE_API_TOKEN = os.getenv('HUGGINGFACE_API_TOKEN', '')
    HUGGINGFACE_MODEL = os.getenv('HUGGINGFACE_MODEL', 'mistralai/Mistral-7B-Instruct-v0.2')
    HUGGINGFACE_API_URL = os.getenv(
        'HUGGINGFACE_API_URL',
        'https://api-inference.huggingface.co/models/{model}'
    )
    
    # OpenAI
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
    
    # Anthropic
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')
    ANTHROPIC_MODEL = os.getenv('ANTHROPIC_MODEL', 'claude-3-haiku-20240307')
    
    # Ollama (local)
    OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'mistral')
    
    # LLM Parameters
    MAX_TOKENS = int(os.getenv('MAX_TOKENS', 256))
    TEMPERATURE = float(os.getenv('TEMPERATURE', 0.6))
    TOP_P = float(os.getenv('TOP_P', 0.85))
    
    # CORS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')
    
    @classmethod
    def ensure_data_dir(cls):
        """Ensure data directory exists"""
        cls.DATA_DIR.mkdir(parents=True, exist_ok=True)
        return cls.DATA_DIR
    
    @classmethod
    def get_llm_config(cls):
        """Get LLM configuration based on provider"""
        provider = cls.LLM_PROVIDER.lower()
        
        configs = {
            'openai': {
                'api_key': cls.OPENAI_API_KEY,
                'model': cls.OPENAI_MODEL,
            },
            'anthropic': {
                'api_key': cls.ANTHROPIC_API_KEY,
                'model': cls.ANTHROPIC_MODEL,
            },
            'huggingface': {
                'api_token': cls.HUGGINGFACE_API_TOKEN,
                'model': cls.HUGGINGFACE_MODEL,
                'api_url': cls.HUGGINGFACE_API_URL.format(model=cls.HUGGINGFACE_MODEL),
            },
            'ollama': {
                'base_url': cls.OLLAMA_BASE_URL,
                'model': cls.OLLAMA_MODEL,
            }
        }
        
        return configs.get(provider, configs['huggingface'])


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    
    def __init__(self):
        # In production, require SECRET_KEY to be set
        if self.SECRET_KEY == 'dev-secret-key-change-in-production':
            raise ValueError("Must set SECRET_KEY in production environment")


# Config factory
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}


def get_config():
    """Get configuration based on FLASK_ENV"""
    env = os.getenv('FLASK_ENV', 'development')
    return config.get(env, config['default'])


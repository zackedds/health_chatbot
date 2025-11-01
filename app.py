"""
UIUC Chatbot - Flask Application Entry Point
A RAG-based information retrieval system for UIUC resources.
"""

import os
from flask import Flask
from flask_session import Session
from flask_cors import CORS

from backend.config import get_config
from backend.utils.logger import setup_logging
from backend.api.routes import api

# Initialize configuration
config = get_config()

# Setup logging
setup_logging(
    log_level='DEBUG' if config.DEBUG else 'INFO',
    log_file='backend.log' if config.DEBUG else None
)

# Create Flask app
app = Flask(__name__)
app.config.from_object(config)

# Enable CORS for React frontend
CORS(app, resources={r"/*": {"origins": config.CORS_ORIGINS}})

# Configure session
Session(app)

# Register API blueprint
app.register_blueprint(api)

# Ensure data directory exists
config.ensure_data_dir()


@app.route('/')
def index():
    """Root endpoint"""
    return {
        "name": "UIUC Chatbot API",
        "version": "2.0.0",
        "status": "running",
        "endpoints": {
            "/query": "POST - Submit a query",
            "/history": "GET - Get query history",
            "/stats": "GET - Get usage statistics",
            "/health": "GET - Health check"
        }
    }


if __name__ == "__main__":
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 80)
    logger.info("🚀 Starting UIUC Chatbot Server")
    logger.info(f"Environment: {config.FLASK_ENV}")
    logger.info(f"Debug Mode: {config.DEBUG}")
    logger.info(f"LLM Provider: {config.LLM_PROVIDER}")
    logger.info(f"Host: {config.HOST}:{config.PORT}")
    logger.info("=" * 80)
    
    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG
    )

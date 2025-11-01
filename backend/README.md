
# Backend Architecture - V2

Clean, modular backend for the UIUC Chatbot RAG system.

## 📁 Structure

```
backend/
├── __init__.py              # Package initialization
├── config.py                # Configuration management
│
├── api/                     # API Routes
│   ├── __init__.py
│   └── routes.py           # Flask endpoints
│
├── services/                # Core Business Logic
│   ├── __init__.py
│   ├── vector_store.py     # FAISS vector search
│   ├── llm_service.py      # Multi-provider LLM integration
│   └── rag_service.py      # RAG pipeline orchestration
│
├── models/                  # Data Models
│   ├── __init__.py
│   └── database.py         # Database operations
│
├── utils/                   # Utilities
│   ├── __init__.py
│   └── logger.py           # Logging configuration
│
└── data/                    # Data Files
    ├── faiss_index.pkl     # Vector index
    └── scraped_data_clean.json  # Source documents
```

## 🔧 Components

### Configuration (`config.py`)
- Environment-based configuration
- Support for development/production modes
- Multi-provider LLM settings
- Centralized path management

### Vector Store (`services/vector_store.py`)
- FAISS-based semantic search
- Embedding generation with SentenceTransformers
- Cross-encoder re-ranking for relevance
- Lazy initialization for performance

### LLM Service (`services/llm_service.py`)
- **Multi-provider support:**
  - OpenAI (GPT models)
  - Anthropic (Claude models)
  - HuggingFace (Inference API)
  - Ollama (local models)
- Graceful fallback when LLM unavailable
- Unified interface for all providers

### RAG Service (`services/rag_service.py`)
- Orchestrates the full pipeline:
  1. Document retrieval from vector store
  2. Re-ranking for relevance
  3. Prompt generation with context
  4. LLM querying
- Conversation history support
- Error handling and logging

### Database (`models/database.py`)
- Query history storage
- SQLite-based (can be upgraded to PostgreSQL)
- Usage statistics
- Session management

### API Routes (`api/routes.py`)
- `POST /query` - Submit queries
- `GET /history` - Get query history
- `GET /stats` - Usage statistics
- `GET /health` - Health check
- RESTful design, JSON responses

## 🚀 Usage

### Basic Example

```python
from backend.services.rag_service import get_rag_service

# Initialize service
rag = get_rag_service()

# Process a query
result = rag.process_query("What health services are available?")

print(result["model_response"])
print(result["sources"])
```

### Configuration

Set environment variables in `.env`:

```bash
# Flask
FLASK_ENV=development
FLASK_HOST=0.0.0.0
FLASK_PORT=5050

# LLM Provider (openai, anthropic, huggingface, ollama)
LLM_PROVIDER=ollama

# For OpenAI
OPENAI_API_KEY=your-key-here
OPENAI_MODEL=gpt-3.5-turbo

# For local Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral

# Vector Store
TOP_K_RETRIEVAL=5
TOP_K_RERANK=3
```

### Starting the Server

```bash
# Activate environment
conda activate healthbot

# Run server
python app.py
```

Server will start on `http://localhost:5050`

## 🔌 API Endpoints

### Query Endpoint
```bash
curl -X POST http://localhost:5050/query \
  -F "query=How do I refill my prescription?"
```

Response:
```json
{
  "query": "How do I refill my prescription?",
  "model_response": "...",
  "sources": [
    {
      "title": "Pharmacy | McKinley Health Center",
      "url": "https://mckinley.illinois.edu/...",
      "relevance_score": 0.95
    }
  ]
}
```

### Health Check
```bash
curl http://localhost:5050/health
```

Response:
```json
{
  "status": "healthy",
  "services": {
    "vector_store": "ok",
    "llm": "available",
    "database": "ok"
  }
}
```

## 🛠️ Development

### Adding a New LLM Provider

1. Create a new provider class in `services/llm_service.py`:

```python
class MyCustomLLM(LLMProvider):
    def generate(self, prompt: str, **kwargs) -> str:
        # Implement your LLM call
        pass
```

2. Add configuration in `config.py`
3. Update `LLMService._initialize_provider()`

### Adding a New Data Source

For V2 multi-source support:

1. Create source-specific scraper in `/scripts/`
2. Save to `backend/data/{source_name}/`
3. Update `VectorStore` to support multiple indexes
4. Modify `RAGService` to query multiple sources

## 🧪 Testing

```python
# Test individual components
from backend.services.vector_store import get_vector_store

vs = get_vector_store()
vs.initialize()
results = vs.get_context_for_query("health insurance", k=3)
```

## 📊 Logging

Logs are written to `backend.log` in development mode.

Adjust log level in `backend/utils/logger.py` or via environment:

```python
LOG_LEVEL=DEBUG python app.py
```

## 🔐 Security Notes

- **Production:** Set `SECRET_KEY` environment variable
- **API Keys:** Never commit `.env` file
- **Database:** Consider PostgreSQL for production
- **CORS:** Configure `CORS_ORIGINS` for specific domains

## 📈 Performance

- Vector store uses lazy initialization
- Cross-encoder re-ranking improves relevance
- Session-based conversation history
- Efficient pickle-based index storage

## 🔄 Migration from Old Structure

The old `faiss_and_LLM_for_backend/` directory is now deprecated.

All functionality has been moved to the new modular structure:
- `load_FAISS_pkl.py` → `services/vector_store.py`
- `FAISS_LLM_interface.py` → `services/rag_service.py` + `llm_service.py`
- Hard-coded paths → `config.py`
- Monolithic `app.py` → Modular `api/routes.py`

## 🚧 Future Improvements (V3)

- [ ] Migrate to SQLAlchemy ORM
- [ ] Add Redis for session storage
- [ ] Implement caching layer
- [ ] Add rate limiting
- [ ] User authentication
- [ ] GraphQL API option
- [ ] Async/await for better concurrency
- [ ] Comprehensive test suite


# Secure Embeddings System

This directory contains the legacy secure embeddings system that has been integrated into the main [Integrated Assistant System](../../integrated_assistant/README.md).

## Overview

The secure embeddings system provides robust text embedding generation, storage, and similarity search capabilities with the following key features:

- Text embedding generation using sentence-transformers with fallback methods
- Secure embedding storage in both relational and vector databases
- Similarity search for finding related content
- Automatic indexing of existing content
- Caching for improved performance
- Circuit breaker pattern for fault tolerance

## Note

This codebase has been superseded by the integrated assistant system located in the [integrated_assistant](../../integrated_assistant/) directory. The integrated system provides all the functionality of this system plus additional features such as:

- Assistant orchestration (pipeline execution, summarization, task generation)
- Reinforcement learning feedback processing
- Unified API endpoints
- Enhanced configuration management

## Directory Structure

```
secure_Embeddings-main/
├── cache.py                      # Caching system implementation
├── circuit_breaker.py            # Circuit breaker pattern implementation
├── config.py                     # Configuration management
├── database.py                   # Database management for embeddings
├── database_prod.py              # Production database management
├── embedding_service.py          # Core embedding generation and storage service
├── rl_agent.py                   # Reinforcement learning agent for feedback processing
├── vector_db.py                  # Vector database implementation
├── requirements.txt              # Python dependencies
├── requirements_compatible.txt   # Compatible dependencies list
├── requirements_final.txt        # Final dependencies list
├── assistant_demo.db             # SQLite database file
├── test_*.py                     # Various test files
├── debug_*.py                    # Debugging utilities
├── verify_embeddings.py          # Embedding verification utilities
├── inspect_embeddings.py         # Embedding inspection utilities
├── check_stored_embeddings.py    # Stored embedding verification
├── rebuild_embeddings.py         # Embedding rebuilding utilities
├── reindex_embeddings.py         # Embedding reindexing utilities
├── embedding_quality_check.py    # Embedding quality assessment
├── comprehensive_embedding_test.py # Comprehensive embedding tests
└── EMBEDDING_FILES_SUMMARY.md    # Summary of embedding-related files
```

## Migration Notice

For new projects or ongoing development, please use the integrated assistant system which provides:

1. **Enhanced API**: Unified endpoints for all assistant functionality
2. **Improved Configuration**: Environment variable-based configuration with .env file support
3. **Better Error Handling**: More robust error handling and logging
4. **Extended Features**: Assistant orchestration and reinforcement learning capabilities
5. **Maintained Updates**: Active development and bug fixes

To migrate from this legacy system to the integrated assistant:

1. Copy your database file (`assistant_demo.db`) to the integrated_assistant directory
2. Update your API calls to use the new endpoint structure:
   - Old: Direct function calls or simple endpoints
   - New: `/api/v1/orchestrator`, `/api/v1/embeddings`, `/api/v1/rl` prefixed endpoints
3. Update your configuration to use environment variables or the new `.env` file format

## Legacy API Endpoints

This system previously provided the following endpoints (now available in the integrated assistant):

### Embedding Endpoints
- `POST /generate_embedding` - Generate embedding for text
- `POST /store_embedding` - Store embedding for an item
- `POST /search_similar` - Search for similar items
- `POST /index_embeddings` - Index existing content

### Reinforcement Learning Endpoints
- `POST /process_feedback` - Process RL feedback
- `GET /rl_performance` - Get RL agent performance

## Dependencies

The system requires the following Python packages:

- fastapi
- uvicorn
- sentence-transformers
- numpy
- sqlite3
- python-dotenv

Install dependencies with:
```
pip install -r requirements.txt
```

## Usage

For legacy usage, run the individual scripts or import the modules directly:

```python
from embedding_service import embedding_service

# Generate an embedding
embedding = embedding_service.generate_embedding("Hello, world!")

# Store an embedding
success = embedding_service.store_embedding("message", "msg_123", "Hello, world!")

# Search for similar items
similar_items = embedding_service.search_similar_items(query_text="Hello, world!")
```

## Security Features

- Input validation and sanitization
- Circuit breaker pattern for fault tolerance
- Proper error handling and logging
- Secure database operations with parameterized queries

## Testing

The system includes comprehensive test files:
- `test_embedding_generation.py` - Tests for embedding generation
- `test_embeddings.py` - General embedding tests
- `test_enhanced_embeddings.py` - Tests for enhanced embedding features
- `test_fallback_embedding.py` - Tests for fallback embedding methods
- `comprehensive_embedding_test.py` - Comprehensive embedding system tests

Run tests with:
```
python test_embedding_generation.py
```

## Contributing

This legacy system is no longer actively developed. For contributions, please consider the integrated assistant system which is actively maintained.
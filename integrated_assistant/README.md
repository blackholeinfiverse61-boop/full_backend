# Integrated Assistant System

This system combines the functionality of two separate components:

1. **Assistant Live Demo's Core Backend, Orchestrator & RL Feedback Hook** - TypeScript-based system
2. **Secure Embeddings** - Python-based system with embedding generation and RL capabilities

## Architecture

The integrated system is built as a FastAPI backend that provides unified API endpoints for:

- Assistant orchestration (pipeline execution, summarization, feedback processing)
- Secure embeddings generation and storage
- Reinforcement learning feedback processing

## Directory Structure

```
integrated_assistant/
├── api/                 # API route definitions
│   ├── orchestrator_routes.py
│   ├── embeddings_routes.py
│   └── rl_routes.py
├── cache/              # Caching system
├── circuit_breaker/    # Circuit breaker implementation
├── config/             # Configuration management
├── database/           # Database management
├── services/           # Core business logic
│   ├── embedding_service.py
│   └── rl_agent.py
├── vector_db/          # Vector database implementation
├── main.py             # Application entry point
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## API Endpoints

### Orchestrator Endpoints (`/api/v1/orchestrator`)
- `POST /pipeline` - Run the full pipeline
- `POST /summarize` - Summarize a message
- `POST /process_summary` - Process summary to task
- `POST /feedback` - Submit feedback on a summary
- `POST /rl_feedback` - Handle RL feedback hook

### Embeddings Endpoints (`/api/v1/embeddings`)
- `POST /generate` - Generate embedding for text
- `POST /store` - Store embedding for an item
- `POST /search` - Search for similar items
- `POST /index` - Index existing summaries and tasks

### Reinforcement Learning Endpoints (`/api/v1/rl`)
- `POST /process_feedback` - Process feedback loop and update RL agent weights
- `GET /performance` - Get RL agent performance report

## Installation

1. Install Python dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Install sentence-transformers (optional but recommended):
   ```
   pip install sentence-transformers
   ```

## Running the Application

```
python main.py
```

The application will start on `http://localhost:8000`

## Features

### Assistant Orchestration
- Full pipeline execution for message processing
- Message summarization
- Summary-to-task conversion
- Feedback collection and processing
- RL feedback integration

### Secure Embeddings
- Text embedding generation using sentence-transformers or fallback methods
- Embedding storage in both relational and vector databases
- Similarity search for finding related content
- Automatic indexing of existing content
- Caching for improved performance
- Circuit breaker pattern for fault tolerance

### Reinforcement Learning
- Feedback collection from user interactions
- Pattern analysis for improvement identification
- Weight adjustment based on feedback
- Performance reporting and monitoring

## Integration Benefits

1. **Unified API**: Single endpoint for all assistant functionality
2. **Shared Database**: Common data storage for embeddings, summaries, tasks, and feedback
3. **Enhanced Intelligence**: RL feedback improves assistant performance over time
4. **Scalability**: Vector database support for large-scale similarity search
5. **Reliability**: Circuit breaker pattern prevents cascading failures
6. **Performance**: Caching reduces redundant computations

## Security Features

- Secure embedding storage
- Input validation and sanitization
- Circuit breaker for fault tolerance
- Proper error handling and logging

## Future Enhancements

- Integration with external vector databases (Pinecone, Weaviate)
- Advanced RL algorithms for better feedback processing
- Multi-model embedding support
- Enhanced caching strategies
- Monitoring and metrics collection
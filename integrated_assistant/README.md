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

All API endpoints are prefixed with `/api/v1` and organized into three main groups:

### Orchestrator Endpoints (`/api/v1/orchestrator`)

#### `POST /pipeline`
Run the full pipeline to process a message through summarization and task generation.

**Request Body:**
```json
{
  "user_id": "string",
  "platform": "string",
  "message_text": "string",
  "timestamp": "string",
  "conversation_id": "string (optional)",
  "message_id": "string (optional)"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "message_id": "string",
    "summary_id": "string",
    "summary_text": "string",
    "status": "string",
    "processing_time": "number"
  },
  "message": "string"
}
```

#### `POST /summarize`
Summarize a message.

**Request Body:**
```json
{
  "user_id": "string",
  "platform": "string",
  "message_text": "string",
  "timestamp": "string",
  "conversation_id": "string (optional)",
  "message_id": "string (optional)"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "summary_id": "string",
    "summary_text": "string",
    "status": "string"
  },
  "message": "string"
}
```

#### `POST /process_summary`
Process a summary to generate a task.

**Request Body:**
```json
{
  "summary_id": "string"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "task_id": "string",
    "task_text": "string",
    "priority": "string",
    "status": "string"
  },
  "message": "string"
}
```

#### `POST /feedback`
Submit feedback on a summary.

**Request Body:**
```json
{
  "summary_id": "string",
  "rating": "string", // "up" or "down"
  "comment": "string (optional)"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "feedback_id": "string"
  },
  "message": "string"
}
```

#### `POST /rl_feedback`
Handle RL feedback hook.

**Request Body:**
```json
{
  "summary_id": "string",
  "reward": "number",
  "metadata": "object (optional)"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "processed": "boolean"
  },
  "message": "string"
}
```

### Embeddings Endpoints (`/api/v1/embeddings`)

#### `POST /generate`
Generate embedding for text.

**Request Body:**
```json
{
  "text": "string"
}
```

**Response:**
```json
{
  "embedding": ["number"],
  "dimensions": "number"
}
```

#### `POST /store`
Store embedding for an item.

**Request Body:**
```json
{
  "item_type": "string", // "message", "summary", or "task"
  "item_id": "string",
  "text": "string"
}
```

**Response:**
```json
{
  "success": "boolean",
  "message": "string"
}
```

#### `POST /search`
Search for similar items.

**Request Body:**
```json
{
  "query_text": "string (optional)",
  "summary_id": "string (optional)",
  "top_k": "number (default: 3)"
}
```

**Response:**
```json
{
  "results": [
    {
      "item_type": "string",
      "item_id": "string",
      "score": "number",
      "text": "string"
    }
  ]
}
```

#### `POST /index`
Index all existing summaries and tasks that don't have embeddings yet.

**Response:**
```json
{
  "summaries_indexed": "number",
  "tasks_indexed": "number"
}
```

### Reinforcement Learning Endpoints (`/api/v1/rl`)

#### `POST /process_feedback`
Process feedback loop and update RL agent weights.

**Response:**
```json
{
  "feedback_processed": "number",
  "weights": {
    "summarization_quality": "number",
    "task_relevance": "number",
    "response_helpfulness": "number"
  },
  "recommendations": {
    "string": "string"
  },
  "analysis": {
    "string": "any"
  }
}
```

#### `GET /performance`
Get RL agent performance report.

**Response:**
```json
{
  "current_weights": {
    "summarization_quality": "number",
    "task_relevance": "number",
    "response_helpfulness": "number"
  },
  "latest_analysis": {
    "string": "any"
  },
  "total_feedback_cycles": "number",
  "last_updated": "string"
}
```

## Installation

1. Install Python dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Install sentence-transformers (optional but recommended):
   ```
   pip install sentence-transformers
   ```

## Configuration

The application can be configured using environment variables or a `.env` file. The following configuration options are available:

- `MODEL_NAME` - Sentence transformer model name (default: "all-MiniLM-L6-v2")
- `MODEL_CACHE_DIR` - Directory for caching models (default: "./model_cache")
- `DATABASE_PATH` - Path to SQLite database file (default: "assistant_demo.db")
- `API_HOST` - Host address for the API server (default: "127.0.0.1")
- `API_PORT` - Port number for the API server (default: 8001)
- `CACHE_TTL` - Time-to-live for cached items in seconds (default: 3600)
- `VECTOR_DB_ENABLED` - Enable/disable vector database (default: "false")
- `RL_LEARNING_RATE` - Learning rate for RL algorithm (default: 0.1)
- `RL_EPSILON` - Exploration rate for epsilon-greedy strategy (default: 0.1)
- `RL_FEEDBACK_LIMIT` - Maximum number of feedback records to process (default: 100)

## Security Features

### CORS Configuration
The application uses a restrictive CORS policy that only allows specific origins:
- Production domains (configured via environment variables)
- Local development domains (http://localhost:3000, http://127.0.0.1:3000)

### Input Validation
All API endpoints use Pydantic models for comprehensive input validation:
- Field-level validation with min/max length constraints
- Data type validation
- Custom validators for complex fields (timestamps, enums, etc.)
- Regular expression validation for ID fields
- Range validation for numeric fields

### Additional Security Measures
- Secure database operations with parameterized queries
- Proper error handling that doesn't expose internal details
- Input sanitization in all data processing functions
- Circuit breaker pattern for fault tolerance

## Running the Application

```
python main.py
```

The application will start on `http://127.0.0.1:8001` by default.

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
- Weight adjustment based on feedback using Q-learning approach
- Performance reporting and monitoring
- Exploration vs exploitation strategies

## Integration Benefits

1. **Unified API**: Single endpoint for all assistant functionality
2. **Shared Database**: Common data storage for embeddings, summaries, tasks, and feedback
3. **Enhanced Intelligence**: RL feedback improves assistant performance over time
4. **Scalability**: Vector database support for large-scale similarity search
5. **Reliability**: Circuit breaker pattern prevents cascading failures
6. **Performance**: Caching reduces redundant computations

## Future Enhancements

- Integration with external vector databases (Pinecone, Weaviate)
- Advanced RL algorithms for better feedback processing
- Multi-model embedding support
- Enhanced caching strategies
- Monitoring and metrics collection
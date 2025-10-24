# Full Backend - Integrated Assistant System

This repository contains the integrated assistant system that combines:

1. **Assistant Live Demo's Core Backend, Orchestrator & RL Feedback Hook** - TypeScript-based system
2. **Secure Embeddings** - Python-based system with embedding generation and RL capabilities

## Important Note

The `secure_Embeddings-main` directory contains legacy code that has been fully integrated into the main `integrated_assistant` application. This directory is maintained for reference only and should not be used for new development. All functionality has been migrated to the integrated assistant system.

## Directory Structure

```
.
├── integrated_assistant/              # Main Python backend application (ACTIVE DEVELOPMENT)
│   ├── api/                           # API route definitions
│   │   ├── orchestrator_routes.py     # Orchestrator endpoints
│   │   ├── embeddings_routes.py       # Embeddings endpoints
│   │   └── rl_routes.py               # Reinforcement learning endpoints
│   ├── cache/                         # Caching system
│   ├── circuit_breaker/               # Circuit breaker implementation
│   ├── config/                        # Configuration management
│   ├── database/                      # Database management
│   ├── services/                      # Core business logic
│   │   ├── embedding_service.py       # Embedding generation and storage
│   │   └── rl_agent.py                # Reinforcement learning agent
│   ├── vector_db/                     # Vector database implementation
│   ├── main.py                        # Application entry point
│   ├── requirements.txt               # Python dependencies
│   └── README.md                      # Detailed documentation
├── RL_Feedback_Hook_in_Orchestrator-main/  # TypeScript orchestrator
└── secure_Embeddings-main/            # Legacy secure embeddings code (REFERENCE ONLY)
```

## Quick Start

1. Navigate to the integrated assistant directory:
   ```bash
   cd integrated_assistant
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python main.py
   ```

The application will start on `http://localhost:8001` by default.

## API Documentation

The integrated assistant provides a comprehensive REST API with three main endpoint groups:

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

For detailed documentation, please see [integrated_assistant/README.md](./integrated_assistant/README.md).
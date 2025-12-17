# RAG Chatbot Architecture

This document describes the architecture of the RAG Chatbot system for published books.

## Overview

The RAG Chatbot system implements a Retrieval-Augmented Generation architecture that allows readers to ask questions about book content in two modes:
1. General queries answered from the entire book content
2. Selected text queries answered only from user-highlighted text

## Architecture Diagram

```
┌─────────────────┐    HTTP     ┌─────────────────┐    API    ┌─────────────────┐
│   Digital Book  │ ──────────> │  Frontend Web   │ ────────> │   Backend API   │
│   (HTML/EPUB)   │             │    Widget       │           │   (FastAPI)     │
└─────────────────┘             └─────────────────┘           └─────────────────┘
                                        │                              │
                                        │                              │
                                        │                              ▼
                                        │                      ┌─────────────────┐
                                        │                      │  Database Layer │
                                        │                      │   (SQLAlchemy)  │
                                        │                      └─────────────────┘
                                        │                              │
                                        ▼                              ▼
                               ┌─────────────────┐            ┌─────────────────┐
                               │  Text Selection │            │   Services      │
                               │   (Browser)     │            │                 │
                               └─────────────────┘            ├─────────────────┤
                                                              │   RAG Service   │
                                                              ├─────────────────┤
                                                              │  Cohere Client  │
                                                              ├─────────────────┤
                                                              │  Qdrant Client  │
                                                              └─────────────────┘
                                                                 │          │
                                                                 │          │
                                                    ┌─────────────┘          └─────────────┐
                                                    ▼                                      ▼
                                        ┌─────────────────────┐              ┌─────────────────────┐
                                        │   Vector Database   │              │  Metadata Database  │
                                        │     (Qdrant)        │              │    (Neon Postgres)  │
                                        │                     │              │                     │
                                        │ - Book content      │              │ - Book metadata     │
                                        │ - Content chunks    │              │ - User queries      │
                                        │ - Embeddings        │              │ - Responses         │
                                        │ - Semantic search   │              │ - Conversations     │
                                        └─────────────────────┘              └─────────────────────┘
```

## Component Details

### Frontend Components

#### Chat Widget
- **Location**: `frontend/src/components/chat_widget.js`
- **Responsibilities**:
  - Provides embeddable chat interface
  - Handles user input and displays responses
  - Manages text selection integration
  - Communicates with backend API
- **Features**:
  - Configurable positioning (bottom-right, bottom-left, etc.)
  - Light/dark themes
  - Minimize/maximize functionality
  - Session management

#### Selection Service
- **Location**: `frontend/src/services/selection_service.js`
- **Responsibilities**:
  - Detects text selection on the page
  - Provides global `window.askAboutSelection` function
  - Integrates with backend for selected text queries

#### Embedding Utilities
- **Location**: `frontend/src/utils/embedding_utils.js`
- **Responsibilities**:
  - Provides multiple embedding methods (script tag, iframe)
  - Handles widget initialization
  - Manages configuration

### Backend Components

#### API Layer (FastAPI)
- **Location**: `backend/src/api/main.py`, `backend/src/api/query_controller.py`, etc.
- **Responsibilities**:
  - Exposes REST API endpoints
  - Handles request validation
  - Manages authentication and rate limiting
  - Orchestrates service calls

#### Service Layer
- **Location**: `backend/src/services/`
- **Components**:
  - **RAG Service** (`rag_service.py`): Core RAG logic for general queries
  - **Selected Text RAG Service** (`selected_text_rag_service.py`): RAG logic for selected text queries
  - **Book Service** (`book_service.py`): Book content management

#### Data Layer
- **Location**: `backend/src/models/`
- **Components**:
  - **Database Models**: SQLAlchemy models for PostgreSQL
  - **Entity Models**: Pydantic models for data validation
  - **Query Models**: Database query abstractions

#### Utility Layer
- **Location**: `backend/src/utils/`
- **Components**:
  - **Cohere Client**: Interface to Cohere API for embeddings and generation
  - **Qdrant Client**: Interface to Qdrant vector database
  - **Configuration**: Environment and settings management
  - **Logging**: Application logging configuration

### External Services

#### Cohere
- **Purpose**: Text embeddings and language generation
- **Usage**:
  - Generate embeddings for book content chunks
  - Generate answers based on retrieved context
- **API**: Cloud-based service accessed via API key

#### Qdrant Vector Database
- **Purpose**: Store and search vector embeddings
- **Usage**:
  - Store book content chunk embeddings
  - Perform semantic similarity search
- **Type**: Cloud-based vector database

#### Neon Postgres
- **Purpose**: Store structured metadata
- **Usage**:
  - Store book metadata
  - Track user queries and responses
  - Maintain conversation history
- **Type**: Serverless PostgreSQL database

## Data Flow

### General Query Flow
1. User submits general question via frontend widget
2. Frontend sends POST request to `/query` endpoint
3. Backend validates input and creates UserQuery record
4. RAG Service generates embedding for query
5. Qdrant performs semantic search against book content
6. Relevant chunks retrieved and used as context
7. Cohere generates response using context
8. Response saved to database and returned to frontend

### Selected Text Query Flow
1. User selects text and asks question via frontend
2. Frontend sends POST request to `/query-selected-text` endpoint
3. Backend validates input and creates UserQuery record
4. Selected text used directly as context (no vector search)
5. Cohere generates response using provided context
6. Response saved to database and returned to frontend

## Security Considerations

- API keys stored in environment variables, never in client code
- Input validation and sanitization on all endpoints
- Rate limiting to prevent abuse
- CORS configured for safe cross-origin requests
- Content filtering to prevent harmful input

## Performance Optimizations

- Vector database for fast semantic search
- Connection pooling for database operations
- Caching for frequently accessed data
- Asynchronous processing where appropriate
- Efficient chunking strategy for content

## Deployment Architecture

The system is designed for cloud deployment with:
- Backend API deployed to container platform (Render, Fly.io)
- Frontend assets hosted on CDN (Vercel, Netlify, or GitHub Pages)
- Vector database and PostgreSQL on cloud providers
- Separate ingestion pipeline for book content processing
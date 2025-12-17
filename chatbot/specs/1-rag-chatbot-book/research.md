# Research: RAG Chatbot for Published Book

## Overview
This document captures the research and technical decisions for implementing the RAG chatbot for published books. It addresses all unknowns from the technical context and establishes the foundation for the implementation.

## Technology Stack Decisions

### Backend Framework: FastAPI
**Decision**: Use FastAPI for the backend API
**Rationale**: FastAPI provides excellent performance, built-in API documentation, async support, and strong typing with Pydantic. It's ideal for API-heavy applications like RAG systems.
**Alternatives considered**: Flask (slower, less modern), Django (overkill for this use case), Express.js (would require switching to Node.js ecosystem)

### LLM Provider: Cohere
**Decision**: Use Cohere for both embeddings and text generation
**Rationale**: Required by project constraints (no OpenAI), Cohere provides reliable embedding and generation APIs with good performance for RAG applications.
**Alternatives considered**: OpenAI (explicitly disallowed), Hugging Face models (would exceed free tier constraints), Anthropic (not specified in requirements)

### Vector Database: Qdrant Cloud
**Decision**: Use Qdrant Cloud Free Tier for vector storage and similarity search
**Rationale**: Required by project constraints, Qdrant provides excellent performance for similarity search operations needed in RAG systems.
**Alternatives considered**: Pinecone (would require paid tier), Weaviate (would require self-hosting), ChromaDB (local only, not cloud-based)

### Metadata Storage: Neon Serverless Postgres
**Decision**: Use Neon Serverless Postgres for metadata storage
**Rationale**: Required by project constraints, Postgres provides reliable structured storage for metadata while Neon's serverless model fits the cost-efficiency principle.
**Alternatives considered**: SQLite (not cloud-based), MongoDB (would require different free tier), Supabase (different service provider)

## RAG Implementation Approach

### Text Chunking Strategy
**Decision**: Use semantic chunking with overlap
**Rationale**: For book content, semantic boundaries (paragraphs, sections) provide better context than fixed-size chunks. Overlap helps maintain context across chunk boundaries.
**Parameters**:
- Chunk size: 512-1024 tokens
- Overlap: 100-150 tokens
- Delimiters: paragraph breaks, section headers

### Embedding Model
**Decision**: Use Cohere's embed-multilingual-v3.0 model
**Rationale**: Latest Cohere embedding model, handles various text types well, optimized for retrieval tasks.
**Alternatives considered**: Older Cohere models (less performant), other provider models (not allowed per constraints)

### Retrieval Strategy
**Decision**: Use hybrid search with reranking
**Rationale**: Combines semantic similarity with keyword matching for better retrieval accuracy, with reranking to improve results.
**Parameters**:
- Top-k: 5-10 most similar chunks
- Reranking: Use Cohere's rerank functionality

## Selected Text Query Handling

### Approach
**Decision**: Implement context-restricted generation using only selected text
**Rationale**: To fulfill requirement FR-005 (no information from outside selected text), we'll create a separate query path that only uses the user-selected text as context.
**Implementation**:
- General queries: Use full RAG pipeline with Qdrant retrieval
- Selected text queries: Bypass retrieval, use only provided selected text as context
- Separate API endpoints for each mode

## Frontend Widget Architecture

### Technology Choice
**Decision**: Use vanilla JavaScript with minimal dependencies
**Rationale**: To meet the <200KB bundle requirement and ensure compatibility across different book platforms, vanilla JavaScript is optimal.
**Alternatives considered**: React (would increase bundle size), Vue (would increase bundle size), Web Components (good alternative but more complex)

### Embedding Method
**Decision**: Provide both script tag and iframe embedding options
**Rationale**: Different book platforms may support different embedding methods. Script tag for web-based books, iframe for more isolated environments.
**Implementation**:
- Self-contained widget with CSS and JS in single bundle
- Configurable via data attributes or global config object
- Global function for selected text integration: `window.askAboutSelection(text, question)`

## Security & Performance Considerations

### API Key Management
**Decision**: Store API keys in environment variables, never in client-side code
**Rationale**: Meets FR-007 (secure credential management) and security principle from constitution.
**Implementation**: Keys only accessible in backend services, never exposed to frontend.

### Input Validation
**Decision**: Implement comprehensive input sanitization and validation
**Rationale**: Prevents injection attacks and ensures system stability.
**Implementation**:
- Sanitize user queries
- Validate selected text length
- Implement rate limiting
- Set query length limits

### Performance Optimization
**Decision**: Implement caching and connection pooling
**Rationale**: To meet performance goal of <2s response time while staying within free tier limits.
**Implementation**:
- Cache frequently requested information
- Use connection pooling for database connections
- Implement efficient embedding batch processing during ingestion

## Deployment Strategy

### Backend Deployment
**Decision**: Deploy to Render or Fly.io (free tier options)
**Rationale**: Required by FR-008, both platforms offer free tiers suitable for this application.
**Considerations**: Monitor resource usage to stay within free tier limits.

### Frontend Hosting
**Decision**: Host widget files on CDN (Vercel, Netlify, or GitHub Pages)
**Rationale**: Static hosting is cost-effective and provides good performance for frontend assets.
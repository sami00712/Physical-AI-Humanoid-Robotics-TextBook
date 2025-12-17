# Data Model: RAG Chatbot for Published Book

## Overview
This document defines the data models for the RAG chatbot system, based on the entities identified in the feature specification and technical requirements.

## Core Entities

### Book Content
**Description**: The source material from the published book that serves as the knowledge base for the RAG system
**Fields**:
- `id` (UUID): Unique identifier for the book content
- `title` (string): Title of the book
- `author` (string): Author of the book
- `content` (text): Full text content of the book (before chunking)
- `metadata` (JSON): Additional book metadata (publication date, ISBN, etc.)
- `created_at` (timestamp): When the content was ingested
- `updated_at` (timestamp): When the content was last updated

**Relationships**:
- One-to-many with ContentChunk (one book, many chunks)
- Used as source for vector embeddings

### ContentChunk
**Description**: A processed segment of the book content that has been chunked for vector storage
**Fields**:
- `id` (UUID): Unique identifier for the chunk
- `book_id` (UUID): Reference to the parent book
- `content` (text): The text content of this chunk
- `chunk_index` (integer): Sequential position of this chunk in the book
- `semantic_boundary` (string): Type of boundary where chunk was split
- `embedding_id` (string): Reference to the vector embedding in Qdrant
- `metadata` (JSON): Additional metadata for the chunk
- `created_at` (timestamp): When the chunk was created

**Relationships**:
- Many-to-one with BookContent (many chunks, one book)
- Stored as vector in Qdrant with embedding_id

### UserQuery
**Description**: The question or text input provided by the reader that needs to be answered based on book content
**Fields**:
- `id` (UUID): Unique identifier for the query
- `query_text` (text): The actual question asked by the user
- `query_type` (enum): Type of query ('general' or 'selected_text')
- `selected_text` (text, optional): If query_type is 'selected_text', contains the user-selected text
- `book_id` (UUID): Reference to the book being queried
- `session_id` (string, optional): Session identifier for tracking conversation context
- `created_at` (timestamp): When the query was submitted

**Relationships**:
- Many-to-one with BookContent (many queries, one book)
- Used as input for the RAG process

### Response
**Description**: The AI-generated answer provided to the user based on the book content and their query
**Fields**:
- `id` (UUID): Unique identifier for the response
- `query_id` (UUID): Reference to the original user query
- `response_text` (text): The generated response text
- `confidence_score` (float): Confidence level of the response (0.0-1.0)
- `retrieved_chunks` (array of UUIDs): List of chunk IDs used to generate the response
- `processing_time` (integer): Time taken to generate the response in milliseconds
- `is_hallucinated` (boolean): Flag if the response contains hallucinations (for monitoring)
- `created_at` (timestamp): When the response was generated

**Relationships**:
- One-to-one with UserQuery (each query has one response)
- Many-to-many with ContentChunk (response based on multiple chunks)

## Database Schema (Neon Postgres)

### books table
```sql
CREATE TABLE books (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    author VARCHAR(255) NOT NULL,
    content TEXT,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### content_chunks table
```sql
CREATE TABLE content_chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    book_id UUID REFERENCES books(id),
    content TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    semantic_boundary VARCHAR(50),
    embedding_id VARCHAR(255), -- Reference to Qdrant ID
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_content_chunks_book_id ON content_chunks(book_id);
CREATE INDEX idx_content_chunks_embedding_id ON content_chunks(embedding_id);
```

### queries table
```sql
CREATE TABLE queries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    query_text TEXT NOT NULL,
    query_type VARCHAR(20) NOT NULL CHECK (query_type IN ('general', 'selected_text')),
    selected_text TEXT,
    book_id UUID REFERENCES books(id),
    session_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_queries_book_id ON queries(book_id);
CREATE INDEX idx_queries_session_id ON queries(session_id);
```

### responses table
```sql
CREATE TABLE responses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    query_id UUID UNIQUE REFERENCES queries(id),
    response_text TEXT NOT NULL,
    confidence_score DECIMAL(3,2),
    retrieved_chunks UUID[], -- Array of chunk IDs
    processing_time INTEGER, -- in milliseconds
    is_hallucinated BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_responses_query_id ON responses(query_id);
```

## Qdrant Collection Schema

### Vector Collection: "book_content"
**Configuration**:
- Collection name: `book_content`
- Vector size: 1024 (for Cohere embeddings)
- Distance metric: Cosine
- Additional payload fields:
  - `book_id`: UUID of the source book
  - `chunk_id`: UUID of the content chunk
  - `chunk_index`: Position in the original book
  - `semantic_boundary`: Type of boundary

**Payload Structure**:
```json
{
  "book_id": "uuid",
  "chunk_id": "uuid",
  "chunk_index": 0,
  "semantic_boundary": "paragraph|section|chapter",
  "content_preview": "first 100 chars of content"
}
```

## Validation Rules

### Book Content Validation
- Title and author must not be empty
- Content must be at least 1000 characters for meaningful RAG
- Metadata must be valid JSON

### Content Chunk Validation
- Content must not be empty
- chunk_index must be >= 0
- embedding_id must match expected Qdrant ID format
- Each chunk should be between 200-1500 tokens

### User Query Validation
- query_text must be between 10-1000 characters
- query_type must be either 'general' or 'selected_text'
- If query_type is 'selected_text', selected_text must be provided
- selected_text must be between 10-5000 characters

### Response Validation
- response_text must not be empty
- confidence_score must be between 0.0-1.0
- processing_time must be positive
- retrieved_chunks must reference existing chunks when query_type is 'general'
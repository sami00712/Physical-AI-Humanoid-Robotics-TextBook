# RAG Chatbot API Reference

This document provides a complete reference for the RAG Chatbot API endpoints.

## Table of Contents
- [Base URL](#base-url)
- [Authentication](#authentication)
- [Endpoints](#endpoints)
  - [Health Check](#health-check)
  - [General Book Queries](#general-book-queries)
  - [Selected Text Queries](#selected-text-queries)
- [Request/Response Formats](#requestresponse-formats)
- [Error Handling](#error-handling)
- [Rate Limiting](#rate-limiting)

## Base URL

All API endpoints are relative to:
```
https://your-api-domain.com
```

## Authentication

The API does not require authentication for requests from the frontend widget. All sensitive operations (Cohere, Qdrant, Neon) are handled server-side with proper API keys stored in environment variables.

## Endpoints

### Health Check

#### GET /health

Check if the API service is running and healthy.

**Response:**
```json
{
  "status": "healthy",
  "service": "RAG Chatbot API"
}
```

**Status Codes:**
- `200`: Service is healthy

### General Book Queries

#### POST /query

Submit a general question about the book content. The system will search the entire book content to provide an answer.

**Request Body:**
```json
{
  "query": "string (10-1000 characters)",
  "book_id": "string (1-255 characters)",
  "session_id": "string (optional, 1-255 characters)"
}
```

**Parameters:**
- `query`: The question to ask about the book content (required, min 10 chars, max 1000 chars)
- `book_id`: The identifier of the book to query (required, 1-255 chars, alphanumeric, hyphens, underscores)
- `session_id`: Optional session identifier for conversation context (optional, 1-255 chars)

**Response:**
```json
{
  "id": "string",
  "answer": "string",
  "confidence_score": "number (0.0-1.0)",
  "processing_time_ms": "integer",
  "sources": "array of strings"
}
```

**Response Fields:**
- `id`: Unique identifier for the response
- `answer`: The generated answer to the question
- `confidence_score`: Confidence level of the response (0.0-1.0)
- `processing_time_ms`: Time taken to process the query in milliseconds
- `sources`: Array of chunk IDs that contributed to the response

**Status Codes:**
- `200`: Success
- `422`: Validation error (invalid request format)
- `500`: Internal server error

### Selected Text Queries

#### POST /query-selected-text

Submit a question specifically about user-selected text. The system will only use the provided text as context.

**Request Body:**
```json
{
  "query": "string (10-1000 characters)",
  "selected_text": "string (10-5000 characters)",
  "book_id": "string (1-255 characters)",
  "session_id": "string (optional, 1-255 characters)"
}
```

**Parameters:**
- `query`: The question to ask about the selected text (required, min 10 chars, max 1000 chars)
- `selected_text`: The text that was selected by the user (required, min 10 chars, max 5000 chars)
- `book_id`: The identifier of the book to query (required, 1-255 chars)
- `session_id`: Optional session identifier for conversation context (optional, 1-255 chars)

**Response:**
```json
{
  "id": "string",
  "answer": "string",
  "confidence_score": "number (0.0-1.0)",
  "processing_time_ms": "integer",
  "sources": "array of strings (empty for selected text queries)"
}
```

**Note:** For selected text queries, the `sources` array will be empty since no content chunks are retrieved from the vector database.

**Status Codes:**
- `200`: Success
- `422`: Validation error (invalid request format)
- `500`: Internal server error

## Request/Response Formats

### Content Type

All requests and responses use `application/json` content type.

### Validation Rules

#### Query Validation
- Minimum length: 10 characters
- Maximum length: 1000 characters
- Cannot contain potentially harmful content (script tags, JavaScript, etc.)

#### Selected Text Validation
- Minimum length: 10 characters
- Maximum length: 5000 characters
- Cannot contain potentially harmful content

#### Book ID Validation
- Required field
- 1-255 characters
- Only alphanumeric characters, hyphens, and underscores allowed

#### Session ID Validation
- Optional field
- 1-255 characters
- Only alphanumeric characters, hyphens, and underscores allowed

## Error Handling

### Error Response Format

When an error occurs, the API returns a JSON object with an error detail:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common Error Responses

#### 422 Validation Errors
Returned when request parameters don't meet validation requirements:
- Query too short or too long
- Selected text too short or too long
- Book ID missing or invalid format
- Harmful content detected

#### 500 Internal Server Errors
Returned when an unexpected error occurs on the server:
- External API (Cohere, Qdrant) unavailable
- Database connection issues
- Processing errors

## Rate Limiting

The API implements rate limiting to prevent abuse:
- 10 requests per minute per IP address
- Exceeded requests return HTTP 429 (Too Many Requests)

## Examples

### cURL Examples

**General Query:**
```bash
curl -X POST https://your-api-domain.com/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the main themes of this book?",
    "book_id": "my-book-123"
  }'
```

**Selected Text Query:**
```bash
curl -X POST https://your-api-domain.com/query-selected-text \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Explain this concept in simpler terms",
    "selected_text": "The complex concept described in this section...",
    "book_id": "my-book-123"
  }'
```

### JavaScript Examples

**General Query:**
```javascript
fetch('https://your-api-domain.com/query', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    query: 'What are the main themes of this book?',
    book_id: 'my-book-123',
    session_id: 'session-abc-123'
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

**Selected Text Query:**
```javascript
fetch('https://your-api-domain.com/query-selected-text', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    query: 'Explain this concept in simpler terms',
    selected_text: 'The complex concept described in this section...',
    book_id: 'my-book-123',
    session_id: 'session-abc-123'
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

## Security Considerations

- Input is validated and sanitized to prevent injection attacks
- API keys are stored server-side and never exposed to clients
- Content filtering prevents potentially harmful content
- Rate limiting prevents abuse
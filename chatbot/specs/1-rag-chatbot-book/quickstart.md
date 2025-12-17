# Quickstart Guide: RAG Chatbot for Published Book

## Overview
This guide provides a quick setup and usage guide for the RAG chatbot system. It covers the essential steps to get the system running and start querying book content.

## Prerequisites
- Python 3.11+
- Node.js 18+ (for frontend development)
- Access to Cohere API (API key)
- Access to Qdrant Cloud (URL and API key)
- Access to Neon Postgres (connection URL)

## Environment Setup

### Backend Environment
Create a `.env` file in the backend directory with the following variables:

```bash
COHERE_API_KEY=your_cohere_api_key_here
QDRANT_URL=your_qdrant_url_here
QDRANT_API_KEY=your_qdrant_api_key_here
NEON_DATABASE_URL=your_neon_database_url_here
```

### Frontend Environment
The frontend widget doesn't require environment variables as all API calls are handled by the backend.

## Installation

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
```

### Frontend Setup
```bash
cd frontend
npm install  # if using build tools
```

## Book Content Ingestion

### 1. Prepare Book Content
Prepare your book content as a text file or structured format.

### 2. Run Ingestion Pipeline
```bash
cd ingestion
python -m src.loader --book-title "Your Book Title" --author "Author Name"
python -m src.chunker --book-id "generated-book-id"
python -m src.uploader --book-id "generated-book-id"
```

This will:
- Load the book content
- Chunk it into appropriate segments
- Upload embeddings to Qdrant
- Store metadata in Neon Postgres

## Running the Backend

### Development
```bash
cd backend
python -m src.api.main
```

### Production
```bash
cd backend
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

The API will be available at `http://localhost:8000` (development) or your deployed URL.

## Using the API

### General Book Content Query
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the main themes in this book?",
    "book_id": "your-book-id"
  }'
```

### Selected Text Query
```bash
curl -X POST http://localhost:8000/query-selected-text \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Explain this concept in simpler terms",
    "selected_text": "The complex concept described in this section...",
    "book_id": "your-book-id"
  }'
```

## Embedding the Frontend Widget

### Method 1: Script Tag
Add this to your HTML page:
```html
<script src="https://your-hosted-domain/chat-widget.js"></script>
<div id="rag-chatbot-widget"></div>
<script>
  initRAGChatbot({
    apiEndpoint: "https://your-api-domain.com",
    bookId: "your-book-id"
  });
</script>
```

### Method 2: iFrame
```html
<iframe
  src="https://your-hosted-domain/widget.html?bookId=your-book-id"
  width="400" 
  height="600">
</iframe>
```

### Using Selected Text Feature
To use the selected text functionality, call the global function:
```javascript
// When user selects text and clicks a "Ask AI" button
const selectedText = window.getSelection().toString();
window.askAboutSelection(selectedText, "Can you explain this?");
```

## Testing

### Backend Tests
```bash
cd backend
pytest tests/unit/
pytest tests/integration/
```

### Health Check
```bash
curl http://localhost:8000/health
```

## Configuration Options

### API Rate Limiting
The system implements rate limiting (10 requests per minute per IP by default). This can be configured in the backend settings.

### Response Formatting
Responses include confidence scores and processing times to help with debugging and quality assessment.

## Troubleshooting

### Common Issues
1. **API Keys**: Ensure all environment variables are properly set
2. **Qdrant Connection**: Verify Qdrant URL and API key are correct
3. **Database Connection**: Check Neon Postgres connection URL format
4. **Rate Limits**: Monitor usage to stay within free tier limits

### Performance
- Monitor response times to ensure <2s goal is met
- Check that vector queries are efficient
- Verify chunk sizes are appropriate for your content

## Next Steps
1. Customize the frontend widget styling to match your book's design
2. Add additional books to the system
3. Implement usage monitoring and analytics
4. Set up deployment to production environment
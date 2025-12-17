# RAG Chatbot Widget Embedding Guide

This guide explains how to embed the RAG Chatbot widget in your digital book or reading application.

## Table of Contents
- [Overview](#overview)
- [Quick Start](#quick-start)
- [Embedding Methods](#embedding-methods)
  - [Script Tag Embedding](#script-tag-embedding)
  - [Iframe Embedding](#iframe-embedding)
- [Configuration Options](#configuration-options)
- [API Integration](#api-integration)
- [Text Selection Integration](#text-selection-integration)
- [Customization](#customization)
- [Troubleshooting](#troubleshooting)

## Overview

The RAG Chatbot widget allows readers to ask questions about book content directly within the reading interface. It supports both general queries about the entire book and specific queries about selected text.

## Quick Start

To quickly embed the widget, add this script to your HTML:

```html
<!-- Include the widget script -->
<script src="https://your-cdn-domain/chat-widget.js"></script>

<!-- Create a container for the widget -->
<div id="rag-chat-container"
     data-book-id="your-book-id"
     data-api-endpoint="https://your-api-domain.com">
</div>

<!-- Initialize the widget -->
<script>
document.addEventListener('DOMContentLoaded', function() {
    new ChatWidget('rag-chat-container', {
        bookId: 'your-book-id',
        apiEndpoint: 'https://your-api-domain.com',
        position: 'bottom-right',
        theme: 'light'
    });
});
</script>
```

## Embedding Methods

### Script Tag Embedding

The script tag method is the most common approach and provides the most flexibility.

1. **Include the widget script:**
```html
<script src="path/to/chat-widget.js"></script>
```

2. **Create a container element:**
```html
<div id="chat-container"
     data-book-id="book123"
     data-api-endpoint="https://api.example.com">
</div>
```

3. **Initialize the widget:**
```javascript
const widget = new ChatWidget('chat-container', {
    bookId: 'book123',
    apiEndpoint: 'https://api.example.com',
    position: 'bottom-right',
    theme: 'light',
    minimized: false
});
```

### Iframe Embedding

For better isolation, you can embed the widget using an iframe.

```html
<div id="chat-iframe-container"></div>

<script>
const iframeHandler = new IframeHandler();
const iframe = iframeHandler.createIframeWidget({
    containerId: 'chat-iframe-container',
    widgetUrl: 'https://your-domain.com/widget.html',
    bookId: 'book123',
    apiEndpoint: 'https://api.example.com',
    width: '350px',
    height: '500px'
});
</script>
```

## Configuration Options

### Widget Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `apiEndpoint` | string | `'http://localhost:8000'` | The API endpoint URL |
| `bookId` | string | - | Required book identifier |
| `position` | string | `'bottom-right'` | Widget position: `bottom-right`, `bottom-left`, `top-right`, `top-left` |
| `theme` | string | `'light'` | Theme: `light` or `dark` |
| `minimized` | boolean | `false` | Whether widget starts minimized |
| `width` | number | `350` | Widget width in pixels |
| `height` | number | `500` | Widget height in pixels |
| `title` | string | `'Book Assistant'` | Widget title text |
| `enableTextSelection` | boolean | `true` | Enable text selection integration |

### Configuration via Data Attributes

You can also configure the widget using HTML data attributes:

```html
<div id="chat-container"
     data-book-id="book123"
     data-api-endpoint="https://api.example.com"
     data-position="bottom-left"
     data-theme="dark"
     data-minimized="true">
</div>
```

### Configuration via Global Object

Set configuration globally before initializing the widget:

```javascript
window.RAG_CHATBOT_CONFIG = {
    apiEndpoint: 'https://api.example.com',
    bookId: 'book123',
    position: 'bottom-right',
    theme: 'dark'
};
```

## API Integration

### Making Queries

The widget handles API communication automatically, but you can also make direct API calls:

```javascript
// General query
fetch('https://api.example.com/query', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        query: 'What are the main themes?',
        book_id: 'book123',
        session_id: 'session456'
    })
});

// Selected text query
fetch('https://api.example.com/query-selected-text', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        query: 'Explain this concept',
        selected_text: 'The concept of machine learning...',
        book_id: 'book123',
        session_id: 'session456'
    })
});
```

### Response Format

API responses follow this format:

```json
{
    "id": "response-id",
    "answer": "The response text...",
    "confidence_score": 0.85,
    "processing_time_ms": 1200,
    "sources": ["chunk-1", "chunk-2"]
}
```

## Text Selection Integration

The widget automatically detects text selection on the page. You can also manually trigger queries about selected text:

```javascript
// Using the global function (available after widget initialization)
window.askAboutSelection(null, 'Can you explain this?');

// Or with specific text
window.askAboutSelection('The selected text here...', 'What does this mean?');
```

### Manual Selection Integration

To integrate with your own text selection mechanism:

```javascript
// When user selects text and clicks a "Ask AI" button
const selectedText = window.getSelection().toString();
window.askAboutSelection(selectedText, 'Explain this concept');
```

## Customization

### Styling

The widget supports CSS customization through CSS variables:

```css
#chat-container {
    --rag-primary-color: #007bff;
    --rag-secondary-color: #6c757d;
    --rag-background-color: #ffffff;
    --rag-text-color: #212529;
    --rag-user-message-bg: #007bff;
    --rag-user-message-text: #ffffff;
    --rag-bot-message-bg: #e9ecef;
    --rag-bot-message-text: #212529;
}
```

### Event Handling

Listen for widget events:

```javascript
// The widget emits custom events
document.getElementById('chat-container').addEventListener('rag-query-started', (event) => {
    console.log('Query started:', event.detail);
});

document.getElementById('chat-container').addEventListener('rag-query-completed', (event) => {
    console.log('Query completed:', event.detail);
});
```

## Troubleshooting

### Common Issues

1. **Widget not appearing**: Ensure the container element exists in the DOM before initialization.

2. **API calls failing**: Verify that the `apiEndpoint` is correct and accessible, and that the `bookId` is valid.

3. **Text selection not working**: Make sure the page doesn't have conflicting selection event handlers.

4. **CORS errors**: Ensure your API endpoint has proper CORS headers for the domain hosting the widget.

### Debugging

Enable debug mode by adding this to your configuration:

```javascript
window.RAG_CHATBOT_CONFIG = {
    // ... other config
    debug: true
};
```

Check browser console for error messages and network tab for API request details.

### Performance

- The widget is optimized to be under 200KB in size
- API responses include processing time metrics
- Use the `confidence_score` to evaluate response quality

## Support

For support, please check:
- The [API documentation](api-reference.md)
- The [troubleshooting guide](troubleshooting.md)
- Contact information in your service agreement

---

*This guide was last updated on [current date]. For the most current version, please check the documentation repository.*
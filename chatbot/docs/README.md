# Documentation

Welcome to the documentation for the RAG Chatbot system for published books.

## Table of Contents

- [API Reference](api-reference.md) - Complete API endpoint documentation
- [Embedding Guide](embedding-guide.md) - Guide for embedding the chatbot in digital books
- [Architecture](architecture.md) - System architecture and component details
- [Quickstart Guide](../specs/1-rag-chatbot-book/quickstart.md) - Getting started with the system

## Overview

The RAG Chatbot system enables readers to ask questions about book content with two primary modes:
1. **General Queries** - Questions answered from the entire book content
2. **Selected Text Queries** - Questions answered only from user-selected/highlighted text

## Components

The system consists of:
- **Backend API** - FastAPI-based service using Cohere, Qdrant, and Neon Postgres
- **Frontend Widget** - Embeddable chat interface for digital books
- **Ingestion Pipeline** - Process for converting book content to searchable format

## Getting Started

For a complete setup guide, see the [Quickstart Guide](../specs/1-rag-chatbot-book/quickstart.md).

For embedding instructions, see the [Embedding Guide](embedding-guide.md).

For API integration details, see the [API Reference](api-reference.md).

## Architecture

For system architecture details, see [Architecture](architecture.md).
---
id: 2
title: Create RAG Chatbot Spec
stage: spec
date_iso: 2025-12-14
surface: agent
model: Claude Sonnet 4.5
feature: rag-chatbot-book
branch: 1-rag-chatbot-book
user: user
command: /sp.specify
labels: ["spec", "rag", "chatbot", "book"]
links:
  spec: specs/1-rag-chatbot-book/spec.md
  ticket: null
  adr: null
  pr: null
files_yaml:
  - "specs/1-rag-chatbot-book/spec.md"
  - "specs/1-rag-chatbot-book/checklists/requirements.md"
tests_yaml:
  - "spec quality checklist validated"
---

# RAG Chatbot for Published Book Specification

## User Input

```
Integrated RAG Chatbot for Published Book
Target outcome: A fully functional, deployed, and embedded Retrieval-Augmented Generation (RAG) chatbot that allows readers of a published book to ask questions about its content. The chatbot must support two modes: (1) general questions answered from the entire book content, and (2) precise answers based only on user-selected/highlighted text from the book.
Focus:

Accurate, context-grounded responses using Cohere for embeddings and generation (no OpenAI usage)
Seamless integration into the published book (e.g., interactive web embed, iframe, or lightweight JS widget suitable for PDF/ebook platforms)
Support for user-selected text queries (e.g., via highlight → "Ask AI about this selection")
Production-ready code with ingestion pipeline, FastAPI backend, vector search, and secure frontend chat interface

Success criteria:

Chatbot correctly answers 90%+ of 20+ manual test questions about the book content (verified by comparing to source text)
Successfully handles queries restricted to user-selected text passages with no leakage from outside that selection
Book content fully ingested into Qdrant (all chunks stored and searchable)
FastAPI backend deployed and responsive (<2s average latency on queries)
Chat interface embedded and working in the final published book format
All credentials securely managed (never hardcoded in committed code; use environment variables)
End-to-end flow works: text selection → query → retrieval from Qdrant → generation with Cohere → relevant response

Constraints:

LLM provider: Cohere only (use provided Cohere API key for both embeddings and generation)
Vector database: Qdrant Cloud Free Tier only (use provided cluster endpoint and API key)
Metadata storage: Neon Serverless Postgres only (use provided connection URL)
No OpenAI SDK or API calls allowed
Stay within free tier limits of Cohere, Qdrant, and Neon during development and testing
Deployment: Use free hosting options (Render, Vercel, Fly.io, or similar) for FastAPI and frontend
Book format: Assume final book is digital (PDF, web, or EPUB); embedding must be lightweight and not require heavy dependencies
Timeline: Complete working prototype within 3-4 weeks (part-time)

Credentials to use (must be loaded via environment variables in code):

COHERE_API_KEY = "97iDiXHwT0M3nAN77LEz2pXdt9RsI89rMCM7oKtc"
QDRANT_URL = "https://2b9ac3ac-2785-4840-a77a-6b0a681989f4.us-east4-0.gcp.cloud.qdrant.io"
QDRANT_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIiwiZXhwIjoxODUyMTc4MjcyfQ.RzaJslHMOh7uPSRJo856p8rvSsNLP1NgHD7yapW6tMg"
QDRANT_CLUSTER_ID = "2b9ac3ac-2785-4840-a77a-6b0a681989f4"
NEON_DATABASE_URL = "postgresql://neondb_owner:npg_5jflXu4MqmJU@ep-small-unit-aht6a5kl-pooler.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

Not building:

Mobile app version
Multi-language support beyond English
User authentication or chat history persistence
Advanced analytics or logging dashboard
Fine-tuning of any models
Support for images, tables, or non-text book content (text-only RAG)

Deliverables:

Complete repository with clear folder structure
Ingestion script to chunk and upload book text to Qdrant + store metadata in Neon
FastAPI backend with /query and /query-selected-text endpoints
Simple, responsive frontend chat widget (HTML/JS/React) that can be embedded
Comprehensive README with setup, env vars, ingestion steps, deployment guide, and testing instructions
Architecture diagram (text or image)
```

## Response Summary

Successfully created the feature specification for the RAG chatbot in the file `specs/1-rag-chatbot-book/spec.md`. The specification includes:

- 3 prioritized user stories covering general queries, selected text queries, and embedded interface
- 8 functional requirements covering all core functionality
- Key entities definition
- Success criteria with measurable outcomes
- Edge cases identification
- A completed quality checklist with all items validated

The specification is technology-agnostic and focuses on user value and business needs. All validation items pass and there are no remaining clarifications needed.

## Outcome

The RAG chatbot feature specification is complete and ready for the planning phase. The specification addresses all the core requirements from the user input while maintaining focus on user value and business needs without implementation details.

## Evaluation

The specification successfully captures the requirements for an integrated RAG chatbot for a published book. It defines clear user scenarios, functional requirements, and success criteria that align with the original requirements. The specification is ready for the planning phase.
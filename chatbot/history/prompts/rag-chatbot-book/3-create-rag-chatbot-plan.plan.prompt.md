---
id: 3
title: Create RAG Chatbot Plan
stage: plan
date_iso: 2025-12-14
surface: agent
model: Claude Sonnet 4.5
feature: rag-chatbot-book
branch: 1-rag-chatbot-book
user: user
command: /sp.plan
labels: ["plan", "rag", "chatbot", "architecture"]
links:
  spec: specs/1-rag-chatbot-book/spec.md
  plan: specs/1-rag-chatbot-book/plan.md
  research: specs/1-rag-chatbot-book/research.md
  data_model: specs/1-rag-chatbot-book/data-model.md
  ticket: null
  adr: null
  pr: null
files_yaml:
  - "specs/1-rag-chatbot-book/plan.md"
  - "specs/1-rag-chatbot-book/research.md"
  - "specs/1-rag-chatbot-book/data-model.md"
  - "specs/1-rag-chatbot-book/contracts/query-api.yaml"
  - "specs/1-rag-chatbot-book/quickstart.md"
tests_yaml:
  - "plan completeness validated"
  - "constitution check passed"
---

# RAG Chatbot Implementation Plan

## User Input

```
Integrated RAG Chatbot Development Plan
Project Overview: Build and deploy a complete Retrieval-Augmented Generation (RAG) chatbot embedded in a published digital book, using Cohere (not OpenAI), FastAPI backend, Qdrant Cloud Free Tier for vectors, and Neon Serverless Postgres for metadata. The chatbot must answer general questions about the entire book and provide precise answers restricted to user-selected/highlighted text.
Phase 1: Setup & Ingestion Pipeline (Days 1-5)

Set up project repository with clean structure (backend/, frontend/, ingestion/, docs/)
Configure environment variables for all provided credentials (Cohere accuracy, grounding in provided context, and "say I don't know" if irrelevant
Separate prompts for general vs selected-text modes

Add optional streaming response support for better UX
Write unit tests for retrieval accuracy and endpoint responses

Phase 3: Frontend Chat Widget (Days 13-18)

Build lightweight, embeddable chat interface using vanilla HTML/CSS/JS or minimal React
Features:
Chat bubble/widget that opens on click
Input box for questions
Integration hook for selected text (e.g., expose JS function window.askAboutSelection(text, question) that book platform can call on highlight)
Display responses with markdown support and loading states
Switch modes automatically (general vs selected context)

Ensure widget is self-contained (<200KB bundled), no heavy frameworks
Make it customizable via config (book title, colors, welcome message)

Phase 4: Embedding into Published Book (Days 19-22)

Choose embedding method based on book format:
For web-based book: Direct iframe or script tag inclusion
For PDF/ebook: Generate companion HTML page or use PDF.js overlay + widget
Provide clear embedding instructions (script tag + optional JS calls for text selection)

Test integration with a sample book viewer (e.g., static HTML page with book text)
Ensure selected-text feature works via browser selection API or provided hook

Phase 5: Testing, Optimization & Deployment (Days 23-28)

Create 20+ test questions (10 general, 10 selected-text) with expected answers; achieve ≥90% accuracy
Optimize retrieval (tune k, chunk size, embedding model, reranking if Cohere supports)
Deploy backend to free platform (Render, Fly.io, or Railway)
Host frontend widget statically (Vercel, Netlify, or GitHub Pages)
Load test basic performance; ensure stays within free tier limits
Write comprehensive README:
Project overview, architecture diagram
Setup, env vars, ingestion steps
How to embed in book
Testing guide and examples

Final security check: No hardcoded keys, input sanitization

Milestones & Deliverables:

Week 1: Working ingestion + Qdrant/Neon populated
Week 2: Functional backend with both query modes
Week 3: Embeddable chat widget complete
Week 4: Full integration, testing, deployment, documentation

Risks & Mitigations:

Free tier limits hit → Monitor usage closely; use smaller chunks/test set
Cohere latency → Implement timeouts and caching where possible
Selected text accuracy → Enforce strict context-only generation in prompt
Book format compatibility → Provide multiple embedding options
```

## Response Summary

Successfully completed the implementation planning for the RAG chatbot feature, including:

- Implementation plan (plan.md) with technical context, constitution check, and project structure
- Research document (research.md) with technology decisions and approaches
- Data model (data-model.md) with entity definitions and database schema
- API contracts (contracts/query-api.yaml) with OpenAPI specification
- Quickstart guide (quickstart.md) with setup and usage instructions

All constitutional principles were validated and the design aligns with the project requirements.

## Outcome

The implementation plan is complete with all Phase 0 and Phase 1 deliverables created. The system architecture is defined with clear separation of concerns between backend, frontend, and ingestion components. The design satisfies all constitutional requirements including ethical AI usage, cost-efficiency, security, and maintainability.

## Evaluation

The planning phase successfully established the technical foundation for the RAG chatbot implementation. All key components are defined with appropriate technologies that align with the constitutional requirements. The API contracts provide clear interfaces for the frontend to interact with the backend, and the data model supports both general and selected-text query modes as required.
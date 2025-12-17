# Implementation Plan: RAG Chatbot for Published Book

**Branch**: `1-rag-chatbot-book` | **Date**: 2025-12-14 | **Spec**: [link](spec.md)
**Input**: Feature specification from `/specs/1-rag-chatbot-book/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of a Retrieval-Augmented Generation (RAG) chatbot that allows readers to ask questions about book content in two modes: (1) general questions answered from the entire book content, and (2) precise answers based only on user-selected/highlighted text from the book. The system uses Cohere for embeddings and generation, Qdrant for vector storage, and Neon Postgres for metadata, with a FastAPI backend and embeddable frontend widget.

## Technical Context

**Language/Version**: Python 3.11, JavaScript/HTML/CSS for frontend
**Primary Dependencies**: FastAPI, Cohere SDK, Qdrant client, Neon Postgres driver, Pydantic
**Storage**: Qdrant Cloud vector database, Neon Serverless Postgres for metadata
**Testing**: pytest for backend, manual testing for frontend integration
**Target Platform**: Web-based (cloud deployment with embeddable frontend)
**Project Type**: web - backend API with embeddable frontend widget
**Performance Goals**: <2 second average response time for queries
**Constraints**: Must stay within free tier limits of Cohere, Qdrant, and Neon; <200KB frontend bundle size
**Scale/Scope**: Single book RAG system, individual user queries, no concurrent multi-user requirements

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Based on the project constitution, this implementation must:
- Prioritize accurate retrieval and generation based on book content (FR-001, FR-004)
- Ensure user-centric design for seamless integration (FR-003)
- Follow clean, modular code architecture (maintainability principle)
- Use ethical AI practices with no hallucinations (FR-004)
- Leverage free tiers and open-source tools (cost-efficiency principle)
- Securely manage API keys without hardcoding (security principle)
- Stay within free tier limits of Cohere, Qdrant, and Neon (governance)

All requirements align with the constitution - no violations detected.

### Post-Design Constitution Check
After completing Phase 1 design, all constitutional principles continue to be satisfied:
- Technical approach uses Cohere, Qdrant, and Neon as required by constitution
- Architecture follows clean, modular design principles
- Security measures properly handle API keys in backend only
- Performance goals (sub-2s responses) are achievable within free tier constraints
- Frontend remains lightweight (<200KB) as required by constitution
- Ethical AI practices implemented with hallucination prevention measures

## Project Structure

### Documentation (this feature)
```text
specs/1-rag-chatbot-book/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)
```text
backend/
├── src/
│   ├── models/
│   ├── services/
│   ├── api/
│   └── utils/
└── tests/
    ├── unit/
    ├── integration/
    └── contract/

frontend/
├── src/
│   ├── components/
│   ├── services/
│   └── utils/
├── dist/                # Bundled widget files
└── index.html           # Embeddable widget

ingestion/
├── src/
│   ├── chunker.py
│   ├── loader.py
│   └── uploader.py
└── requirements.txt

docs/
├── architecture.md
└── embedding-guide.md
```

**Structure Decision**: Web application structure selected with separate backend and frontend components, plus ingestion pipeline and documentation. This structure supports the requirement for a FastAPI backend with embeddable frontend widget, while keeping the ingestion pipeline separate for maintainability.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
<!--
Sync Impact Report:
Version change: N/A → 1.0.0 (initial version)
List of modified principles: N/A (initial constitution)
Added sections: All principles and sections (initial constitution)
Removed sections: None
Templates requiring updates:
  - .specify/templates/plan-template.md: Constitution Check section (✅ will be dynamically generated)
  - .specify/templates/spec-template.md: No direct references (✅ no update needed)
  - .specify/templates/tasks-template.md: No direct references (✅ no update needed)
Follow-up TODOs: None
-->

# Integrated RAG Chatbot Development for a Published Book Constitution

## Core Principles

### Functionality Focused on Accurate Retrieval and Generation
Functionality focused on accurate retrieval and generation based on book content. All features must prioritize the accuracy and relevance of responses to user queries based on the published book content, ensuring the RAG system delivers precise information from the source material.

### User-Centric Design for Seamless Integration
User-centric design for seamless integration and interaction (e.g., handling selected text queries). All interfaces and interactions must be designed with the end-user in mind, ensuring smooth integration with the published book and intuitive handling of user-selected text queries for contextual answers.

### Maintainability Through Clean, Modular Code Architecture
Maintainability through clean, modular code architecture. Codebase must follow modular design principles with clear separation of concerns, making the system easy to maintain, extend, and debug as requirements evolve.

### Ethical AI Usage
Ethical AI usage (e.g., no hallucinations, respect for copyrights in book content). The system must strictly avoid generating false information or hallucinations, and must respect copyright and intellectual property rights of the book content, ensuring all responses are grounded in actual book content.

### Cost-Efficiency by Leveraging Free Tiers and Open-Source Tools
Cost-efficiency by leveraging free tiers and open-source tools. All technology choices and architectural decisions must prioritize cost-effectiveness by utilizing free tiers of services and open-source tools wherever possible, ensuring sustainable development and deployment.

### Security and API Key Management
Secure handling of API keys and user data with proper validation. All API keys must be managed securely without hardcoding, user inputs must be validated to prevent injection attacks, and security best practices must be followed throughout the system.

## Technology Stack and Standards
Technology stack: Cohere API (using Cohere key for embeddings and generation instead of OpenAI), FastAPI for backend, Neon Serverless Postgres for metadata storage, Qdrant Cloud Free Tier for vector database. Integration: Embed chatbot within the published book (e.g., via web or interactive PDF embedding). Query handling: Support general book queries and context-specific answers from user-selected text; use RAG pipeline with retrieval from Qdrant and generation via Cohere. Code quality: Follow PEP 8 standards for Python; include unit tests for core components (retrieval accuracy, API endpoints). Security: Implement API key management securely; validate user inputs to prevent injection attacks. Documentation: Comprehensive README with setup instructions, architecture diagram, and example queries.

## Development Workflow and Team Guidelines
Development tools: Use Claude AI for code generation and refinement where needed. Timeline: Complete prototype in 2-4 weeks assuming part-time development. Team: Solo or small team; no external paid services beyond free tiers. Integration: Embed chatbot within the published book (e.g., via web or interactive PDF embedding). Query handling: Support general book queries and context-specific answers from user-selected text.

## Governance
All development must comply with the core principles outlined above. Changes to architecture or technology stack must be justified against the cost-efficiency and ethical AI usage principles. Code reviews must verify compliance with security requirements and code quality standards. API usage must respect Cohere's free tier limits and database usage must stay within Neon and Qdrant free tier constraints.

**Version**: 1.0.0 | **Ratified**: 2025-12-14 | **Last Amended**: 2025-12-14

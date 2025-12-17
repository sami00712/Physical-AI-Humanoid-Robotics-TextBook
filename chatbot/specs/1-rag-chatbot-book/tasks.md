---
description: "Task list template for feature implementation"
---

# Tasks: RAG Chatbot for Published Book

**Input**: Design documents from `/specs/1-rag-chatbot-book/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create project structure per implementation plan with backend/, frontend/, ingestion/, docs/ directories
- [X] T002 [P] Initialize Python project with requirements.txt for backend dependencies
- [X] T003 [P] Initialize Node.js project for frontend with package.json
- [X] T004 [P] Configure environment variables setup for Cohere, Qdrant, and Neon credentials

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Set up database schema and migrations framework for Neon Postgres
- [X] T006 [P] Configure Cohere API client with proper error handling
- [X] T007 [P] Configure Qdrant client and connection management
- [X] T008 Create base models/entities that all stories depend on (BookContent, ContentChunk, UserQuery, Response)
- [X] T009 Configure error handling and logging infrastructure
- [X] T010 Setup environment configuration management with validation
- [X] T011 Create database connection pooling for Neon Postgres

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - General Book Content Queries (Priority: P1) 🎯 MVP

**Goal**: Enable readers to ask general questions about book content and receive accurate, context-grounded responses

**Independent Test**: Can be fully tested by asking various questions about book content and verifying that responses are accurate and based on the book's content.

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T012 [P] [US1] Contract test for /query endpoint in tests/contract/test_query_api.py
- [X] T013 [P] [US1] Integration test for general book query user journey in tests/integration/test_general_query.py

### Implementation for User Story 1

- [X] T014 [P] [US1] Create BookContent model in backend/src/models/book_content.py
- [X] T015 [P] [US1] Create ContentChunk model in backend/src/models/content_chunk.py
- [X] T016 [P] [US1] Create UserQuery model in backend/src/models/user_query.py
- [X] T017 [P] [US1] Create Response model in backend/src/models/response.py
- [X] T018 [US1] Implement BookService in backend/src/services/book_service.py (depends on T014)
- [X] T019 [US1] Implement RAGService in backend/src/services/rag_service.py (depends on T015, T016, T017)
- [X] T020 [US1] Implement QueryController in backend/src/api/query_controller.py (depends on T018, T019)
- [X] T021 [US1] Add /query endpoint to FastAPI app in backend/src/api/main.py
- [X] T022 [US1] Add validation and error handling for general queries
- [X] T023 [US1] Add logging for user story 1 operations
- [X] T024 [US1] Implement basic frontend chat interface in frontend/src/components/chat.js

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - User-Selected Text Queries (Priority: P2)

**Goal**: Allow readers to ask questions specifically about user-selected/highlighted text from the book, with responses restricted to only the selected text

**Independent Test**: Can be fully tested by selecting text passages and asking questions that should only be answered based on the selected text, with no information from outside that selection.

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

- [X] T025 [P] [US2] Contract test for /query-selected-text endpoint in tests/contract/test_selected_text_api.py
- [X] T026 [P] [US2] Integration test for selected text query user journey in tests/integration/test_selected_text_query.py

### Implementation for User Story 2

- [X] T027 [P] [US2] Enhance UserQuery model in backend/src/models/user_query.py to support selected_text queries
- [X] T028 [P] [US2] Enhance Response model in backend/src/models/response.py for selected text context
- [X] T029 [US2] Implement SelectedTextRAGService in backend/src/services/selected_text_rag_service.py (depends on T027, T028)
- [X] T030 [US2] Implement SelectedTextQueryController in backend/src/api/selected_text_query_controller.py (depends on T029)
- [X] T031 [US2] Add /query-selected-text endpoint to FastAPI app in backend/src/api/main.py
- [X] T032 [US2] Add validation and error handling for selected text queries
- [X] T033 [US2] Integrate selected text functionality into frontend chat widget

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Embedded Chat Interface Integration (Priority: P3)

**Goal**: Enable seamless integration of the chatbot within the digital book reading experience

**Independent Test**: Can be fully tested by verifying the chat interface appears and functions properly when the book is accessed in its digital format.

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

- [X] T034 [P] [US3] Contract test for /health endpoint in tests/contract/test_health_api.py
- [X] T035 [P] [US3] Integration test for widget embedding in tests/integration/test_widget_integration.py

### Implementation for User Story 3

- [X] T036 [P] [US3] Create ChatWidget component in frontend/src/components/chat_widget.js
- [X] T037 [P] [US3] Create EmbeddingUtils in frontend/src/utils/embedding_utils.js
- [X] T038 [US3] Implement window.askAboutSelection function in frontend/src/services/selection_service.js
- [X] T039 [US3] Create widget bundling system with <200KB target in frontend/webpack.config.js
- [X] T040 [US3] Add customizable configuration options in frontend/src/config/widget_config.js
- [X] T041 [US3] Implement iframe embedding option in frontend/src/embedding/iframe_handler.js
- [X] T042 [US3] Create embedding guide documentation in docs/embedding-guide.md

**Checkpoint**: All user stories should now be independently functional

---

[Add more user story phases as needed, following the same pattern]

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T043 [P] Documentation updates in docs/
- [X] T044 Code cleanup and refactoring
- [X] T045 Performance optimization across all stories (ensure <2s response time)
- [X] T046 [P] Additional unit tests (if requested) in tests/unit/
- [X] T047 Security hardening (input sanitization, rate limiting)
- [X] T048 Run quickstart.md validation
- [X] T049 Create architecture diagram in docs/architecture.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (if tests requested):
Task: "Contract test for /query endpoint in tests/contract/test_query_api.py"
Task: "Integration test for general book query user journey in tests/integration/test_general_query.py"

# Launch all models for User Story 1 together:
Task: "Create BookContent model in backend/src/models/book_content.py"
Task: "Create ContentChunk model in backend/src/models/content_chunk.py"
Task: "Create UserQuery model in backend/src/models/user_query.py"
Task: "Create Response model in backend/src/models/response.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
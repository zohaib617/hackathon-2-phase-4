# Tasks: AI Chatbot Integration

**Feature**: AI Chatbot Integration
**Branch**: `002-ai-chatbot-integration`
**Spec**: [spec.md](./spec.md)
**Plan**: [plan.md](./plan.md)

## Implementation Strategy

Build the AI Chatbot Integration feature following a phased approach, starting with the foundational database models and MCP tools, then implementing the AI agent integration, and finally connecting it to the frontend chat interface. Each user story is developed independently to ensure a working MVP early in the process.

## Phase 1: Setup & Project Initialization

- [X] T001 Create backend/src/models directory structure
- [X] T002 Create backend/src/services directory structure
- [X] T003 Create backend/src/tools directory structure
- [X] T004 Create backend/src/api/v1 directory structure
- [X] T005 Create frontend/src/components directory structure
- [X] T006 Create frontend/src/services directory structure
- [X] T007 Create frontend/src/types directory structure

## Phase 2: Foundational Components

- [X] T008 [P] Set up database connection and session management in backend/src/core/database.py
- [X] T009 [P] Set up security/JWT utilities in backend/src/core/security.py
- [X] T010 [P] Set up configuration in backend/src/core/config.py
- [X] T011 [P] Set up main FastAPI application in backend/src/api/main.py
- [X] T012 [P] Create base API router in backend/src/api/v1/__init__.py
- [X] T013 [P] Install required dependencies for MCP SDK in backend/requirements.txt
- [X] T014 [P] Install required dependencies for OpenAI in backend/requirements.txt

## Phase 3: User Story 1 - Natural Language Task Management (P1)

**Goal**: Enable users to manage their tasks using natural language through a chat interface.

**Independent Test**: Users can successfully add, update, list, and complete tasks by typing natural language requests like "Add a task to buy groceries" or "Show me what I need to do today" and receive appropriate responses with their tasks.

### 3.1 Data Models
- [X] T015 [P] [US1] Create Task model with required fields in backend/src/models/task.py
- [X] T016 [P] [US1] Create Conversation model with required fields in backend/src/models/conversation.py
- [X] T017 [P] [US1] Create Message model with required fields in backend/src/models/message.py

### 3.2 Database Services
- [X] T018 [P] [US1] Create TaskService with CRUD operations in backend/src/services/task_service.py
- [X] T019 [P] [US1] Create ConversationService with CRUD operations in backend/src/services/conversation_service.py
- [X] T020 [P] [US1] Create MessageService with CRUD operations in backend/src/services/message_service.py

### 3.3 MCP Tools Implementation
- [X] T021 [P] [US1] Initialize MCP server in backend/src/services/mcp_server.py
- [X] T022 [P] [US1] Implement add_task MCP tool in backend/src/tools/task_tools.py
- [X] T023 [P] [US1] Implement list_tasks MCP tool in backend/src/tools/task_tools.py
- [X] T024 [P] [US1] Implement complete_task MCP tool in backend/src/tools/task_tools.py
- [X] T025 [P] [US1] Implement delete_task MCP tool in backend/src/tools/task_tools.py
- [X] T026 [P] [US1] Implement update_task MCP tool in backend/src/tools/task_tools.py

### 3.4 AI Agent Logic
- [X] T027 [P] [US1] Create agent logic module in backend/src/services/agent_logic.py
- [X] T028 [P] [US1] Implement OpenAI Agent with MCP tools integration in backend/src/services/agent_logic.py
- [X] T029 [P] [US1] Define system prompt for intent matching and confirmations in backend/src/services/agent_logic.py

### 3.5 API Endpoints
- [X] T030 [P] [US1] Create chat endpoint dependency injection in backend/src/api/v1/deps.py
- [X] T031 [P] [US1] Implement POST /api/{user_id}/chat endpoint in backend/src/api/v1/chat.py
- [X] T032 [P] [US1] Implement stateless request cycle logic in backend/src/api/v1/chat.py

### 3.6 Frontend Components
- [X] T033 [P] [US1] Install openai-chatkit in frontend/package.json
- [X] T034 [P] [US1] Create ChatInterface component in frontend/src/components/ChatInterface/index.tsx
- [X] T035 [P] [US1] Create chat service in frontend/src/services/chat-service.ts
- [X] T036 [P] [US1] Create API client wrapper in frontend/src/services/api-client.ts
- [X] T037 [P] [US1] Define TypeScript types for Task in frontend/src/types/task.ts
- [X] T038 [P] [US1] Define TypeScript types for Conversation in frontend/src/types/conversation.ts
- [X] T039 [P] [US1] Define TypeScript types for Message in frontend/src/types/message.ts

## Phase 4: User Story 2 - Conversational Context Maintenance (P2)

**Goal**: Enable the AI assistant to maintain context during conversations for natural follow-up interactions.

**Independent Test**: Users can have multi-turn conversations where they reference previous statements, such as "Add a task to buy milk" followed by "Set its due date to tomorrow", and the system correctly applies the due date to the milk task.

### 4.1 Context Management
- [X] T040 [P] [US2] Enhance MessageService to properly retrieve conversation history in backend/src/services/message_service.py
- [X] T041 [P] [US2] Update agent logic to maintain context between messages in backend/src/services/agent_logic.py
- [X] T042 [P] [US2] Enhance chat endpoint to pass conversation history to agent in backend/src/api/v1/chat.py

### 4.2 Frontend Enhancement
- [X] T043 [P] [US2] Update ChatInterface to maintain conversation state in frontend/src/components/ChatInterface/index.tsx
- [X] T044 [P] [US2] Enhance chat service to handle conversation context in frontend/src/services/chat-service.ts

## Phase 5: User Story 3 - Secure Multi-Tenant Task Isolation (P1)

**Goal**: Ensure that users' tasks and conversations remain private and isolated from other users.

**Independent Test**: Users can only access, modify, or delete their own tasks and conversations, and cannot view or interact with tasks belonging to other users.

### 5.1 Security Implementation
- [X] T045 [P] [US3] Create authentication dependency with user_id verification in backend/src/api/v1/deps.py
- [X] T046 [P] [US3] Update TaskService to enforce user_id filtering in backend/src/services/task_service.py
- [X] T047 [P] [US3] Update ConversationService to enforce user_id filtering in backend/src/services/conversation_service.py
- [X] T048 [P] [US3] Update MessageService to enforce user_id filtering in backend/src/services/message_service.py
- [X] T049 [P] [US3] Update all MCP tools to verify user_id before operations in backend/src/tools/task_tools.py

### 5.2 API Security
- [X] T050 [P] [US3] Update all traditional task endpoints with user_id verification in backend/src/api/v1/tasks.py
- [X] T051 [P] [US3] Update all conversation endpoints with user_id verification in backend/src/api/v1/conversations.py
- [X] T052 [P] [US3] Add authentication to chat endpoint in backend/src/api/v1/chat.py

### 5.3 Frontend Security
- [X] T053 [P] [US3] Update authentication service in frontend/src/services/auth-service.ts
- [X] T054 [P] [US3] Update API client to pass JWT tokens in frontend/src/services/api-client.ts

## Phase 6: Frontend Integration & UI

- [X] T055 [P] Create Dashboard page with chat interface in frontend/src/pages/Dashboard.tsx
- [X] T056 [P] Create Tasks page to display task list in frontend/src/pages/Tasks.tsx
- [X] T057 [P] Configure NEXT_PUBLIC_OPENAI_DOMAIN_KEY in frontend environment
- [X] T058 [P] Update next.config.js with necessary configurations for ChatKit
- [X] T059 [P] Connect ChatInterface to the FastAPI chat endpoint using user_id from auth

## Phase 7: Polish & Cross-Cutting Concerns

- [X] T060 Create database migration scripts for new models
- [X] T061 Update existing Task model to ensure compatibility with MCP requirements
- [X] T062 Implement error handling and validation across all layers
- [X] T063 Add logging and monitoring to the chat endpoint
- [X] T064 Create comprehensive README updates for the new functionality
- [X] T065 Test the complete flow: user enters natural language → AI processes → tools execute → response returned

## Dependencies

- **User Story 2 (Context Maintenance)** depends on **User Story 1 (Task Management)** being completed first
- **User Story 3 (Security)** can be implemented in parallel but requires all services to be updated for user_id verification
- **Frontend Integration** requires backend endpoints to be functional

## Parallel Execution Opportunities

- All model creation tasks (T015-T017) can run in parallel
- All service creation tasks (T018-T020) can run in parallel
- All MCP tool implementations (T022-T026) can run in parallel
- All frontend type definitions (T037-T039) can run in parallel
- All API endpoint implementations can run in parallel after services are created

## MVP Scope

The MVP includes User Story 1 (Natural Language Task Management) which provides the core functionality for users to interact with tasks via natural language. This includes:
- Task, Conversation, and Message models
- MCP tools for task operations
- AI agent integration
- Chat endpoint
- Basic frontend chat interface
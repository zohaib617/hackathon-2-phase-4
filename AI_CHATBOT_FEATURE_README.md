# TodoApp - AI Chatbot Integration

This feature adds an AI-powered chatbot that allows users to manage their tasks using natural language.

## Features

- **Natural Language Task Management**: Users can add, update, list, and complete tasks using natural language commands
- **Conversational Context**: The AI assistant maintains context during conversations for natural follow-up interactions
- **Secure Multi-Tenant Isolation**: Users' tasks and conversations remain private and isolated from other users

## How to Use

### Via Chat Interface

Simply type your request in natural language, such as:

- "Add a task to buy groceries"
- "Show me my tasks"
- "Mark the grocery task as completed"
- "Set due date for task X to tomorrow"

### Traditional Interface

Continue to use the traditional task management interface for direct control.

## Technical Architecture

- **Backend**: FastAPI with SQLModel ORM
- **AI Integration**: OpenAI API with MCP (Model Context Protocol) tools
- **Frontend**: Next.js with React and TypeScript
- **Authentication**: JWT-based with user isolation

## Files Added

- Backend models: `backend/src/models/{task,conversation,message}.py`
- Backend services: `backend/src/services/{task_service,conversation_service,message_service,agent_logic,mcp_server}.py`
- Backend tools: `backend/src/tools/task_tools.py`
- Backend API: `backend/src/api/v1/{chat,deps}.py`
- Frontend components: `frontend/src/components/ChatInterface/index.tsx`
- Frontend services: `frontend/src/services/{api-client,chat-service,auth-service}.ts`
- Frontend types: `frontend/src/types/{task,conversation,message}.ts`
- Frontend pages: `frontend/src/pages/{Dashboard,Tasks}.tsx`
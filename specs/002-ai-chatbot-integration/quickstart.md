# Quickstart Guide: AI Chatbot Integration

## Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL (or Neon Serverless PostgreSQL connection)
- OpenAI API key
- MCP (Model Context Protocol) SDK
- Git

## Setup Instructions

### 1. Clone and Navigate to Repository
```bash
git clone <repository-url>
cd TodoApp
```

### 2. Backend Setup

#### Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Set Up Environment Variables
Create a `.env` file in the backend directory:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/todoapp
OPENAI_API_KEY=your_openai_api_key_here
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your_domain_verification_key
BETTER_AUTH_SECRET=your_better_auth_secret
SECRET_KEY=your_jwt_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
MCP_SERVER_PORT=8001
```

#### Run Database Migrations
```bash
python -m src.core.database migrate
```

#### Start the MCP Server
```bash
python -m src.services.mcp_server
```

#### Start the Main API Server
```bash
uvicorn src.api.main:app --reload --port 8000
```

### 3. Frontend Setup

#### Install Dependencies
```bash
cd ../frontend
npm install
```

#### Set Up Environment Variables
Create a `.env.local` file in the frontend directory:
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your_domain_verification_key
NEXT_PUBLIC_MCP_SERVER_URL=http://localhost:8001
```

#### Start the Development Server
```bash
npm run dev
```

## Key Components

### Backend Structure
```
backend/
├── src/
│   ├── models/           # SQLModel entity definitions
│   │   ├── task.py       # Task entity
│   │   ├── conversation.py # Conversation entity
│   │   └── message.py    # Message entity
│   ├── services/         # Business logic
│   │   ├── task_service.py
│   │   ├── conversation_service.py
│   │   └── mcp_server.py
│   ├── tools/            # MCP tools
│   │   └── task_tools.py # Tools exposed to AI agent
│   ├── api/              # API routes
│   │   └── v1/
│   │       ├── chat.py   # Chat endpoint
│   │       └── ...
│   └── core/             # Core utilities
│       ├── config.py
│       ├── security.py
│       └── database.py
```

### Frontend Structure
```
frontend/
├── src/
│   ├── components/
│   │   └── ChatInterface/ # OpenAI ChatKit integration
│   ├── pages/
│   │   ├── Dashboard.tsx # Main dashboard with chat
│   │   └── Tasks.tsx     # Task management
│   ├── services/
│   │   ├── api-client.ts # API client wrapper
│   │   └── chat-service.ts # Chat-specific service
│   └── types/
│       ├── task.ts
│       ├── conversation.ts
│       └── message.ts
```

## Running Tests

### Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

## API Endpoints

### Main Chat Endpoint
- `POST /api/{user_id}/chat` - Process natural language and return AI response

### Task Management
- `GET /api/{user_id}/tasks` - List tasks
- `POST /api/{user_id}/tasks` - Create task
- `PUT /api/{user_id}/tasks/{id}` - Update task
- `DELETE /api/{user_id}/tasks/{id}` - Delete task
- `PATCH /api/{user_id}/tasks/{id}/complete` - Toggle completion

### Conversation Management
- `GET /api/{user_id}/conversations` - List conversations
- `POST /api/{user_id}/conversations` - Create conversation
- `GET /api/{user_id}/conversations/{id}` - Get conversation with messages

## Development Workflow

1. **Database Changes**: Update models in `backend/src/models/` and run migrations
2. **MCP Tools**: Add new tools in `backend/src/tools/` following the MCP protocol
3. **API Routes**: Add routes in `backend/src/api/v1/`
4. **Frontend Components**: Add components in `frontend/src/components/`
5. **Types**: Update TypeScript types in `frontend/src/types/`

## Troubleshooting

### Common Issues

1. **MCP Server Not Connecting**:
   - Ensure MCP server is running on the configured port
   - Check that the OpenAI Agent can reach the MCP server

2. **JWT Authentication Errors**:
   - Verify that the JWT secret matches between frontend and backend
   - Ensure tokens are properly passed in headers

3. **Database Connection Issues**:
   - Verify DATABASE_URL is correctly configured
   - Check that PostgreSQL server is running

4. **OpenAI API Errors**:
   - Verify OPENAI_API_KEY is correctly set
   - Check that your OpenAI account has sufficient credits

### Useful Commands

- **Reset Database**: `python -m src.core.database reset`
- **View Logs**: `tail -f logs/app.log`
- **Check API Health**: `curl http://localhost:8000/health`
- **Test Chat Endpoint**:
  ```bash
  curl -X POST http://localhost:8000/api/user123/chat \
    -H "Authorization: Bearer <valid-jwt>" \
    -H "Content-Type: application/json" \
    -d '{"message": "Add a task to buy milk"}'
  ```
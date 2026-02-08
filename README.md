# TodoApp - Multi-User Task Management Application

A modern, full-stack todo application built with Next.js, FastAPI, and TypeScript. This application provides secure, multi-user task management with advanced features like voice input, real-time filtering, and responsive design.

## New Feature: AI Chatbot Integration

This application now includes an AI-powered chatbot that allows users to manage their tasks using natural language. The AI assistant can understand requests like "Add a task to buy groceries" or "Show me my tasks" and perform the appropriate actions.

### Key Capabilities:
- Natural language task management (add, update, list, complete tasks)
- Conversational context maintenance
- Secure multi-tenant isolation
- Seamless integration with existing task management features

## Features

- **Multi-user authentication** with JWT and Better Auth
- **Secure task management** with user isolation
- **Responsive UI** with dark/light mode support
- **Advanced filtering and search** capabilities
- **Voice-to-task** functionality using Web Speech API
- **Framer Motion animations** for smooth interactions
- **Type-safe API** with FastAPI and Pydantic validation
- **Async PostgreSQL database** with SQLModel and Alembic migrations

## Tech Stack

### Frontend
- **Next.js 16+** - React framework with App Router
- **TypeScript 5.x** - Type safety
- **Tailwind CSS 3.x** - Styling and responsive design
- **Framer Motion** - Animations and transitions
- **Better Auth** - Authentication
- **Axios** - API client
- **Lucide React** - Icons

### Backend
- **FastAPI 0.110+** - Modern Python web framework
- **Python 3.11+** - Backend language
- **SQLModel 0.0.14+** - Database modeling with SQLAlchemy and Pydantic
- **AsyncPG** - Async PostgreSQL driver
- **Pydantic 2.x** - Data validation
- **python-jose** - JWT handling
- **passlib** - Password hashing
- **Alembic** - Database migrations
- **structlog** - Structured logging

### Database
- **PostgreSQL** - Primary database
- **Neon** - Serverless PostgreSQL (recommended)

## Architecture

The application follows a monorepo structure with strict separation of concerns:

```
TodoApp/
├── backend/                 # FastAPI backend
│   ├── src/
│   │   ├── api/           # API route handlers
│   │   ├── models/        # SQLModel database models
│   │   ├── schemas/       # Pydantic validation schemas
│   │   ├── services/      # Business logic
│   │   ├── middleware/    # Authentication and other middleware
│   │   └── database.py    # Database connection management
│   ├── alembic/           # Database migrations
│   ├── tests/             # Backend tests
│   ├── requirements.txt   # Python dependencies
│   └── pyproject.toml     # Project configuration
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/          # Next.js App Router pages
│   │   ├── components/   # Reusable UI components
│   │   ├── hooks/        # Custom React hooks
│   │   ├── lib/          # Utility functions and services
│   │   ├── services/     # API service layer
│   │   └── context/      # React context providers
│   ├── package.json       # Node.js dependencies
│   └── tailwind.config.ts # Tailwind CSS configuration
└── specs/                 # Project specifications
    └── 001-multi-user-todo/
        ├── spec.md       # Functional requirements
        ├── plan.md       # Technical architecture
        ├── research.md   # Technology decisions
        ├── data-model.md # Database schema
        ├── contracts/    # API specifications
        └── quickstart.md # Setup guide
```

## API Endpoints

The backend provides a comprehensive REST API with JWT authentication:

- `GET /api/tasks` - Get user's tasks with filtering and pagination
- `POST /api/tasks` - Create a new task
- `GET /api/tasks/{id}` - Get a specific task
- `PUT /api/tasks/{id}` - Update a task completely
- `PATCH /api/tasks/{id}` - Partially update a task
- `DELETE /api/tasks/{id}` - Delete a task
- `POST /api/{user_id}/chat` - AI chat endpoint for natural language task management

All endpoints enforce user isolation - users can only access their own tasks.

## Security

- **JWT Authentication**: Stateless authentication with secure tokens
- **User Isolation**: Database queries always filter by owner_id
- **Input Validation**: Pydantic schemas validate all API inputs
- **Password Security**: Bcrypt hashing for password storage
- **CORS Configuration**: Configurable origins for security
- **Rate Limiting**: Built-in protection against abuse

## Running the Application

### Prerequisites

- Node.js 18+ (for frontend)
- Python 3.11+ (for backend)
- PostgreSQL database (or Neon account)

### Setup

1. Clone the repository
2. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
3. Install frontend dependencies:
   ```bash
   cd frontend
   npm install
   ```
4. Set up environment variables (see `.env.example` files)
5. Run database migrations:
   ```bash
   cd backend
   alembic upgrade head
   ```
6. Start the backend:
   ```bash
   cd backend
   uvicorn src.main:app --reload
   ```
7. Start the frontend:
   ```bash
   cd frontend
   npm run dev
   ```

## Development

The application follows TDD principles where specified, with comprehensive test coverage for backend functionality. The frontend uses a component-based architecture with reusable UI elements.

## Deployment

The application can be deployed in multiple ways:

### Traditional Deployment
- **Frontend**: Vercel (recommended), Netlify, or any static hosting service
- **Backend**: Koyeb, Render, or any Python hosting service
- **Database**: Neon (recommended), AWS RDS, or any PostgreSQL provider

### Kubernetes Deployment (Phase IV)
For containerized deployment with high availability and scalability:

1. **Prerequisites**:
   - Kubernetes cluster (tested with Minikube)
   - Helm 3.x
   - kubectl

2. **Containerization**:
   - Frontend and backend applications are packaged in optimized Docker containers
   - Multi-stage builds ensure minimal image sizes (< 200MB)

3. **Helm Chart Deployment**:
   - Navigate to the helm directory
   - Install the chart:
     ```bash
     helm install todo-app helm/todo-chatbot-stack/
     ```

4. **Architecture**:
   - **Frontend Service**: Next.js application with 2+ replicas for high availability
   - **Backend Service**: FastAPI application with 2+ replicas for high availability
   - **Database**: PostgreSQL StatefulSet with persistent storage (1Gi PVC)
   - **Configuration**: Managed through ConfigMaps and Secrets

5. **Service Configuration**:
   - Frontend: Available via NodePort for external access
   - Backend: ClusterIP service for internal communication
   - Database: ClusterIP service with persistent storage
   - Health checks: Liveness and readiness probes configured for all services

6. **Security & Compliance**:
   - All constitutional principles maintained (security, user isolation, etc.)
   - JWT authentication and user isolation preserved in containerized environment
   - Database credentials stored in Kubernetes Secrets
   - Environment variables managed through ConfigMaps

## Contributing

This project was generated using Spec-Driven Development (SDD) methodology with comprehensive specifications, plans, and task breakdowns in the `specs/` directory.

## License

This project is licensed under the terms specified in the project constitution.
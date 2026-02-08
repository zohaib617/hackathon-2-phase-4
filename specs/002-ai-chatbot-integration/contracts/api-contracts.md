# API Contracts: AI Chatbot Integration

## Base URL
All endpoints are prefixed with `/api/{user_id}/`

## Authentication
All endpoints require a valid JWT token in the Authorization header:
```
Authorization: Bearer <jwt_token>
```

## Endpoints

### Task Management Endpoints

#### GET `/api/{user_id}/tasks`
**Description**: Retrieve all tasks for the specified user

**Request**:
- Headers: Authorization: Bearer `<token>`
- Query Parameters:
  - `status` (optional): Filter by completion status ("all", "pending", "completed"; default: "all")
  - `priority` (optional): Filter by priority ("low", "medium", "high")
  - `limit` (optional): Maximum number of tasks to return
  - `offset` (optional): Number of tasks to skip (for pagination)

**Response**:
- Status: 200 OK
- Body: Array of Task objects
```json
{
  "tasks": [
    {
      "id": "uuid-string",
      "title": "Task title",
      "description": "Optional description",
      "completed": false,
      "priority": "medium",
      "due_date": "2023-12-31T23:59:59Z",
      "created_at": "2023-01-01T00:00:00Z",
      "updated_at": "2023-01-01T00:00:00Z"
    }
  ],
  "total_count": 1
}
```

#### POST `/api/{user_id}/tasks`
**Description**: Create a new task

**Request**:
- Headers: Authorization: Bearer `<token>`
- Body:
```json
{
  "title": "Task title",
  "description": "Optional description",
  "priority": "medium",
  "due_date": "2023-12-31T23:59:59Z"
}
```

**Response**:
- Status: 201 Created
- Body: Created Task object
```json
{
  "id": "uuid-string",
  "title": "Task title",
  "description": "Optional description",
  "completed": false,
  "priority": "medium",
  "due_date": "2023-12-31T23:59:59Z",
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z"
}
```

#### GET `/api/{user_id}/tasks/{id}`
**Description**: Retrieve a specific task

**Request**:
- Headers: Authorization: Bearer `<token>`

**Response**:
- Status: 200 OK
- Body: Task object
```json
{
  "id": "uuid-string",
  "title": "Task title",
  "description": "Optional description",
  "completed": false,
  "priority": "medium",
  "due_date": "2023-12-31T23:59:59Z",
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z"
}
```

#### PUT `/api/{user_id}/tasks/{id}`
**Description**: Update an existing task

**Request**:
- Headers: Authorization: Bearer `<token>`
- Body: Partial Task object
```json
{
  "title": "Updated title",
  "description": "Updated description",
  "priority": "high",
  "due_date": "2023-12-31T23:59:59Z"
}
```

**Response**:
- Status: 200 OK
- Body: Updated Task object
```json
{
  "id": "uuid-string",
  "title": "Updated title",
  "description": "Updated description",
  "completed": false,
  "priority": "high",
  "due_date": "2023-12-31T23:59:59Z",
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z"
}
```

#### DELETE `/api/{user_id}/tasks/{id}`
**Description**: Delete a task

**Request**:
- Headers: Authorization: Bearer `<token>`

**Response**:
- Status: 204 No Content

#### PATCH `/api/{user_id}/tasks/{id}/complete`
**Description**: Toggle task completion status

**Request**:
- Headers: Authorization: Bearer `<token>`
- Body:
```json
{
  "completed": true
}
```

**Response**:
- Status: 200 OK
- Body: Updated Task object
```json
{
  "id": "uuid-string",
  "title": "Task title",
  "description": "Optional description",
  "completed": true,
  "priority": "medium",
  "due_date": "2023-12-31T23:59:59Z",
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z"
}
```

### Conversation Management Endpoints

#### GET `/api/{user_id}/conversations`
**Description**: Retrieve all conversations for the specified user

**Request**:
- Headers: Authorization: Bearer `<token>`
- Query Parameters:
  - `limit` (optional): Maximum number of conversations to return
  - `offset` (optional): Number of conversations to skip (for pagination)

**Response**:
- Status: 200 OK
- Body: Array of Conversation objects
```json
{
  "conversations": [
    {
      "id": "uuid-string",
      "created_at": "2023-01-01T00:00:00Z",
      "updated_at": "2023-01-01T00:00:00Z"
    }
  ],
  "total_count": 1
}
```

#### POST `/api/{user_id}/conversations`
**Description**: Create a new conversation

**Request**:
- Headers: Authorization: Bearer `<token>`

**Response**:
- Status: 201 Created
- Body: Created Conversation object
```json
{
  "id": "uuid-string",
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z"
}
```

#### GET `/api/{user_id}/conversations/{conversation_id}`
**Description**: Retrieve a specific conversation with its messages

**Request**:
- Headers: Authorization: Bearer `<token>`

**Response**:
- Status: 200 OK
- Body: Conversation object with messages
```json
{
  "id": "uuid-string",
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z",
  "messages": [
    {
      "id": "message-uuid",
      "role": "user",
      "content": "Add a task to buy groceries",
      "created_at": "2023-01-01T00:00:00Z"
    },
    {
      "id": "message-uuid",
      "role": "assistant",
      "content": "I've created a task 'buy groceries' for you.",
      "created_at": "2023-01-01T00:00:00Z"
    }
  ]
}
```

### AI Chat Endpoint

#### POST `/api/{user_id}/chat`
**Description**: Process natural language input and return AI-generated response

**Request**:
- Headers: Authorization: Bearer `<token>`
- Body:
```json
{
  "conversation_id": "uuid-string", // Optional - if continuing existing conversation
  "message": "Add a task to buy groceries" // Required - the user's message
}
```

**Response**:
- Status: 200 OK
- Body: Chat response with conversation details
```json
{
  "conversation_id": "uuid-string",
  "response": "I've created a task 'buy groceries' for you.",
  "tool_calls": [
    {
      "name": "add_task",
      "arguments": {
        "user_id": "user-uuid",
        "title": "buy groceries",
        "description": ""
      },
      "result": {
        "success": true,
        "task_id": "new-task-uuid"
      }
    }
  ]
}
```

## Error Responses

All endpoints follow the same error response format:

**400 Bad Request** - Validation error:
```json
{
  "error": "validation_error",
  "message": "Invalid input parameters",
  "details": [
    {
      "field": "title",
      "message": "Title is required"
    }
  ]
}
```

**401 Unauthorized** - Invalid or missing authentication:
```json
{
  "error": "unauthorized",
  "message": "Invalid or missing JWT token"
}
```

**403 Forbidden** - User attempting to access another user's data:
```json
{
  "error": "forbidden",
  "message": "Access denied - insufficient permissions"
}
```

**404 Not Found** - Resource does not exist:
```json
{
  "error": "not_found",
  "message": "Requested resource not found"
}
```

**500 Internal Server Error** - Unexpected server error:
```json
{
  "error": "internal_server_error",
  "message": "An unexpected error occurred"
}
```

## Security Requirements

1. **JWT Validation**: Every request must include a valid JWT token
2. **User ID Matching**: The user_id in the URL path must match the user_id in the JWT token
3. **Data Isolation**: Users can only access their own tasks and conversations
4. **Input Validation**: All inputs must be validated to prevent injection attacks
5. **Rate Limiting**: All endpoints should implement rate limiting to prevent abuse
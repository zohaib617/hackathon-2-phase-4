# Data Model: AI Chatbot Integration

## Entities

### Task
Represents a user's task with all necessary attributes for management through the AI chatbot interface.

**Fields**:
- `id` (UUID/string): Unique identifier for the task
- `user_id` (string): Reference to the user who owns this task (required for user isolation)
- `title` (string): Task title/description (required)
- `description` (string): Extended description (optional)
- `completed` (boolean): Whether the task is completed (default: false)
- `priority` (string): Priority level (values: "low", "medium", "high", default: "medium")
- `due_date` (datetime): Optional deadline for the task
- `created_at` (datetime): Timestamp when task was created
- `updated_at` (datetime): Timestamp when task was last updated

**Relationships**:
- Belongs to one User (via user_id)

**Validation Rules**:
- user_id must match authenticated user
- title must not be empty
- priority must be one of allowed values
- due_date must be in the future if provided

### Conversation
Represents a session of chat interactions between user and AI assistant.

**Fields**:
- `id` (UUID/string): Unique identifier for the conversation
- `user_id` (string): Reference to the user who owns this conversation (required for user isolation)
- `created_at` (datetime): Timestamp when conversation was started
- `updated_at` (datetime): Timestamp when conversation was last updated

**Relationships**:
- Belongs to one User (via user_id)
- Has many Messages (via conversation_id foreign key)

**Validation Rules**:
- user_id must match authenticated user
- created_at must be before updated_at

### Message
Represents an individual message within a conversation, storing the sender role, content, and timestamp.

**Fields**:
- `id` (UUID/string): Unique identifier for the message
- `user_id` (string): Reference to the user who owns this message (required for user isolation)
- `conversation_id` (string): Reference to the conversation this message belongs to
- `role` (string): Sender role (values: "user", "assistant")
- `content` (string): The actual message content
- `created_at` (datetime): Timestamp when message was created

**Relationships**:
- Belongs to one User (via user_id)
- Belongs to one Conversation (via conversation_id)

**Validation Rules**:
- user_id must match authenticated user
- conversation_id must reference an existing conversation owned by the same user
- role must be one of allowed values ("user", "assistant")
- content must not be empty

## State Transitions

### Task States
- **Created**: Task is created with completed = false
- **Updated**: Task details (title, description, priority, due_date) can be modified
- **Completed**: Task is marked as completed (completed = true)
- **Deleted**: Task is removed from the system

### Conversation States
- **Started**: New conversation is created
- **Active**: Messages are being exchanged
- **Inactive**: No new messages for extended period (still accessible)

## Data Relationships

```
User (1) <---> (Many) Task
User (1) <---> (Many) Conversation
Conversation (1) <---> (Many) Message
User (1) <---> (Many) Message
```

## Indexes for Performance

- Task: index on (user_id, completed) for efficient task listing
- Task: index on (user_id, due_date) for due date filtering
- Conversation: index on (user_id, created_at) for chronological ordering
- Message: index on (conversation_id, created_at) for conversation history retrieval
- Message: index on (user_id, conversation_id) for user isolation verification

## Security Constraints

All entities must enforce user isolation:
- Every query must filter by user_id to ensure users only access their own data
- All mutations must verify that the user_id matches the authenticated user
- Foreign key relationships must maintain referential integrity
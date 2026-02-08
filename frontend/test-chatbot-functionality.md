# Chatbot Frontend Testing Guide

## Pre-requisites
- Backend server running on localhost:8000
- MCP server running
- Frontend running on localhost:3000

## Test Cases

### 1. Endpoint & Data Sync Verification
- [ ] Verify frontend API client uses POST `/api/{user_id}/chat`
- [ ] Verify request body includes 'message' and optionally 'conversation_id'
- [ ] Confirm no `/api/v1/...` usage unless explicitly mapped

### 2. Feature-by-Feature Validation

#### TASK CREATION
- [ ] Type "Remember to buy milk"
- [ ] Verify 'add_task' is called
- [ ] Confirm success message appears
- [ ] Check browser console for tool call logs
- [ ] Check backend logs for 'add_task' execution

#### TASK LISTING
- [ ] Type "Show my pending tasks"
- [ ] Verify 'list_tasks' returns correct array
- [ ] Confirm tasks are displayed in response
- [ ] Check browser console for tool call logs
- [ ] Check backend logs for 'list_tasks' execution

#### TASK UPDATE
- [ ] Type "Change task 1 to 'Buy milk and bread'"
- [ ] Verify 'update_task' is called
- [ ] Confirm update success message appears
- [ ] Check browser console for tool call logs
- [ ] Check backend logs for 'update_task' execution

#### TASK COMPLETION/DELETION
- [ ] Type "Mark task 1 as done"
- [ ] Verify 'complete_task' is called
- [ ] Confirm completion message appears
- [ ] Type "Remove task 1"
- [ ] Verify 'delete_task' is called
- [ ] Confirm deletion message appears
- [ ] Check browser console for tool call logs
- [ ] Check backend logs for tool executions

### 3. Stateless Cycle Audit
- [ ] After each tool call, verify assistant provides friendly natural language response
- [ ] Refresh page and verify conversation history is re-fetched from database
- [ ] Verify no state is lost between refreshes

### 4. UI/UX Refinement
- [ ] Verify 'tool_calls' are rendering correctly in chat UI
- [ ] Verify 'assistant responses' are rendering correctly
- [ ] Verify 'user_id' is passed correctly from Auth session to Chat API
- [ ] Check for any rendering issues with tool call information

### 5. Error Handling
- [ ] Test with invalid/malformed requests
- [ ] Verify proper error messages are displayed
- [ ] Check network tab for error responses

## Expected Results
- All tool calls should be visible in the chat interface
- User ID should be correctly passed from auth session
- Conversation state should persist between refreshes
- All MCP tools should execute successfully
- No rendering issues in the UI
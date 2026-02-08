"""MCP server for the AI Chatbot Integration feature."""

import asyncio
from typing import Dict, Any, List
from uuid import UUID

from mcp.server import Server
from mcp.types import TextContent, Prompt, PromptResult, Tool, Completion, CompletionResult

from src.core.database import get_db_context
from src.services.task_service import TaskService
from src.models.task import TaskCreate, TaskUpdate


# Initialize the MCP server
server = Server("todoapp-mcp-server")


@server.list_prompts()
async def list_prompts() -> List[Prompt]:
    """List available prompts for the MCP server."""
    return [
        Prompt(
            name="available-tasks",
            description="Get a list of available tasks for the user",
        ),
        Prompt(
            name="task-management-guidelines",
            description="Guidelines for managing tasks",
        ),
    ]


@server.get_prompt()
async def get_prompt(name: str) -> PromptResult:
    """Get the content of a specific prompt."""
    if name == "available-tasks":
        # Get the database session and fetch tasks
        async with get_db_context() as db_session:
            # Note: We'll need user context to fetch user-specific tasks
            # This is a simplified implementation
            content = "Available tasks will be retrieved based on user context."
        return PromptResult(
            messages=[TextContent(type="text", text=content)]
        )
    elif name == "task-management-guidelines":
        content = """
        Task Management Guidelines:
        1. Always verify user permissions before performing operations
        2. Use appropriate error handling
        3. Maintain data integrity
        4. Respect user privacy and isolation
        """
        return PromptResult(
            messages=[TextContent(type="text", text=content)]
        )
    else:
        raise ValueError(f"Unknown prompt: {name}")


@server.list_tools()
async def list_tools() -> List[Tool]:
    """List available tools for the MCP server."""
    return [
        Tool(
            name="add_task",
            description="Add a new task to the user's list",
            input_schema={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the task"},
                    "description": {"type": "string", "description": "Detailed description of the task"},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"], "description": "Priority of the task"},
                    "due_date": {"type": "string", "format": "date-time", "description": "Due date for the task"},
                    "user_id": {"type": "string", "description": "ID of the user creating the task"}
                },
                "required": ["title", "user_id"]
            }
        ),
        Tool(
            name="list_tasks",
            description="List all tasks for a user",
            input_schema={
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "ID of the user whose tasks to list"},
                    "completed": {"type": "boolean", "description": "Filter by completion status"},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"], "description": "Filter by priority"}
                },
                "required": ["user_id"]
            }
        ),
        Tool(
            name="complete_task",
            description="Mark a task as completed or incomplete",
            input_schema={
                "type": "object",
                "properties": {
                    "task_id": {"type": "string", "description": "ID of the task to update"},
                    "completed": {"type": "boolean", "description": "Whether the task is completed"},
                    "user_id": {"type": "string", "description": "ID of the user who owns the task"}
                },
                "required": ["task_id", "completed", "user_id"]
            }
        ),
        Tool(
            name="update_task",
            description="Update an existing task",
            input_schema={
                "type": "object",
                "properties": {
                    "task_id": {"type": "string", "description": "ID of the task to update"},
                    "title": {"type": "string", "description": "New title for the task"},
                    "description": {"type": "string", "description": "New description for the task"},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"], "description": "New priority for the task"},
                    "due_date": {"type": "string", "format": "date-time", "description": "New due date for the task"},
                    "user_id": {"type": "string", "description": "ID of the user who owns the task"}
                },
                "required": ["task_id", "user_id"]
            }
        ),
        Tool(
            name="delete_task",
            description="Delete a task",
            input_schema={
                "type": "object",
                "properties": {
                    "task_id": {"type": "string", "description": "ID of the task to delete"},
                    "user_id": {"type": "string", "description": "ID of the user who owns the task"}
                },
                "required": ["task_id", "user_id"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> CompletionResult:
    """Handle tool calls from the MCP server."""
    try:
        async with get_db_context() as db_session:
            if name == "add_task":
                return await _handle_add_task(db_session, arguments)
            elif name == "list_tasks":
                return await _handle_list_tasks(db_session, arguments)
            elif name == "complete_task":
                return await _handle_complete_task(db_session, arguments)
            elif name == "update_task":
                return await _handle_update_task(db_session, arguments)
            elif name == "delete_task":
                return await _handle_delete_task(db_session, arguments)
            else:
                raise ValueError(f"Unknown tool: {name}")
    except Exception as e:
        return CompletionResult(
            content=[TextContent(type="text", text=f"Error executing tool: {str(e)}")]
        )


async def _handle_add_task(db_session, arguments: Dict[str, Any]) -> CompletionResult:
    """Handle the add_task tool call."""
    from src.models.task import TaskPriority

    # Extract arguments
    user_id_str = arguments.get("user_id")
    title = arguments.get("title")
    description = arguments.get("description", "")
    priority_str = arguments.get("priority", "medium")
    due_date_str = arguments.get("due_date")

    # Validate required arguments
    if not user_id_str or not title:
        return CompletionResult(
            content=[TextContent(type="text", text="Missing required arguments: user_id and title")]
        )

    # Convert user_id to UUID
    try:
        user_id = UUID(user_id_str)
    except ValueError:
        return CompletionResult(
            content=[TextContent(type="text", text="Invalid user_id format")]
        )

    # Convert priority to enum
    try:
        priority = TaskPriority(priority_str)
    except ValueError:
        return CompletionResult(
            content=[TextContent(type="text", text=f"Invalid priority: {priority_str}")]
        )

    # Convert due_date if provided
    from datetime import datetime
    due_date = None
    if due_date_str:
        try:
            due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
        except ValueError:
            return CompletionResult(
                content=[TextContent(type="text", text=f"Invalid due_date format: {due_date_str}")]
            )

    # Create task using TaskService
    task_service = TaskService(db_session)
    task_create = TaskCreate(
        title=title,
        description=description,
        priority=priority,
        due_date=due_date
    )

    try:
        task = task_service.create_task(task_create, user_id)
        return CompletionResult(
            content=[TextContent(type="text", text=f"Successfully created task '{task.title}' with ID: {task.id}")]
        )
    except ValueError as e:
        return CompletionResult(
            content=[TextContent(type="text", text=f"Failed to create task: {str(e)}")]
        )


async def _handle_list_tasks(db_session, arguments: Dict[str, Any]) -> CompletionResult:
    """Handle the list_tasks tool call."""
    from src.models.task import TaskPriority

    # Extract arguments
    user_id_str = arguments.get("user_id")
    completed = arguments.get("completed")
    priority_str = arguments.get("priority")

    # Validate required arguments
    if not user_id_str:
        return CompletionResult(
            content=[TextContent(type="text", text="Missing required argument: user_id")]
        )

    # Convert user_id to UUID
    try:
        user_id = UUID(user_id_str)
    except ValueError:
        return CompletionResult(
            content=[TextContent(type="text", text="Invalid user_id format")]
        )

    # Convert priority if provided
    priority = None
    if priority_str:
        try:
            priority = TaskPriority(priority_str)
        except ValueError:
            return CompletionResult(
                content=[TextContent(type="text", text=f"Invalid priority: {priority_str}")]
            )

    # Get tasks using TaskService
    task_service = TaskService(db_session)
    tasks = task_service.get_tasks_by_user(user_id, completed, priority.value if priority else None)

    if not tasks:
        return CompletionResult(
            content=[TextContent(type="text", text="No tasks found for this user.")]
        )

    # Format the response
    task_list = []
    for task in tasks:
        status = "completed" if task.completed else "pending"
        task_list.append(f"- [{status}] {task.title} (ID: {task.id})")

    response_text = "Your tasks:\n" + "\n".join(task_list)
    return CompletionResult(
        content=[TextContent(type="text", text=response_text)]
    )


async def _handle_complete_task(db_session, arguments: Dict[str, Any]) -> CompletionResult:
    """Handle the complete_task tool call."""
    # Extract arguments
    task_id_str = arguments.get("task_id")
    completed = arguments.get("completed")
    user_id_str = arguments.get("user_id")

    # Validate required arguments
    if not task_id_str or completed is None or not user_id_str:
        return CompletionResult(
            content=[TextContent(type="text", text="Missing required arguments: task_id, completed, and user_id")]
        )

    # Convert IDs to UUID
    try:
        task_id = UUID(task_id_str)
        user_id = UUID(user_id_str)
    except ValueError:
        return CompletionResult(
            content=[TextContent(type="text", text="Invalid ID format")]
        )

    # Update task using TaskService
    task_service = TaskService(db_session)
    updated_task = task_service.toggle_task_completion(task_id, user_id, completed)

    if updated_task:
        status = "completed" if completed else "marked as incomplete"
        return CompletionResult(
            content=[TextContent(type="text", text=f"Task '{updated_task.title}' has been {status}.")]
        )
    else:
        return CompletionResult(
            content=[TextContent(type="text", text="Task not found or you don't have permission to update it.")]
        )


async def _handle_update_task(db_session, arguments: Dict[str, Any]) -> CompletionResult:
    """Handle the update_task tool call."""
    from src.models.task import TaskPriority

    # Extract arguments
    task_id_str = arguments.get("task_id")
    user_id_str = arguments.get("user_id")
    title = arguments.get("title")
    description = arguments.get("description")
    priority_str = arguments.get("priority")
    due_date_str = arguments.get("due_date")

    # Validate required arguments
    if not task_id_str or not user_id_str:
        return CompletionResult(
            content=[TextContent(type="text", text="Missing required arguments: task_id and user_id")]
        )

    # Convert IDs to UUID
    try:
        task_id = UUID(task_id_str)
        user_id = UUID(user_id_str)
    except ValueError:
        return CompletionResult(
            content=[TextContent(type="text", text="Invalid ID format")]
        )

    # Convert priority if provided
    priority = None
    if priority_str:
        try:
            priority = TaskPriority(priority_str)
        except ValueError:
            return CompletionResult(
                content=[TextContent(type="text", text=f"Invalid priority: {priority_str}")]
            )

    # Convert due_date if provided
    from datetime import datetime
    due_date = None
    if due_date_str:
        try:
            due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
        except ValueError:
            return CompletionResult(
                content=[TextContent(type="text", text=f"Invalid due_date format: {due_date_str}")]
            )

    # Prepare update data
    task_update_data = {}
    if title is not None:
        task_update_data["title"] = title
    if description is not None:
        task_update_data["description"] = description
    if priority is not None:
        task_update_data["priority"] = priority.value
    if due_date is not None:
        task_update_data["due_date"] = due_date

    if not task_update_data:
        return CompletionResult(
            content=[TextContent(type="text", text="No fields to update were provided.")]
        )

    # Update task using TaskService
    from src.models.task import TaskUpdate
    task_update = TaskUpdate(**task_update_data)
    task_service = TaskService(db_session)
    updated_task = task_service.update_task(task_id, task_update, user_id)

    if updated_task:
        return CompletionResult(
            content=[TextContent(type="text", text=f"Task '{updated_task.title}' has been updated successfully.")]
        )
    else:
        return CompletionResult(
            content=[TextContent(type="text", text="Task not found or you don't have permission to update it.")]
        )


async def _handle_delete_task(db_session, arguments: Dict[str, Any]) -> CompletionResult:
    """Handle the delete_task tool call."""
    # Extract arguments
    task_id_str = arguments.get("task_id")
    user_id_str = arguments.get("user_id")

    # Validate required arguments
    if not task_id_str or not user_id_str:
        return CompletionResult(
            content=[TextContent(type="text", text="Missing required arguments: task_id and user_id")]
        )

    # Convert IDs to UUID
    try:
        task_id = UUID(task_id_str)
        user_id = UUID(user_id_str)
    except ValueError:
        return CompletionResult(
            content=[TextContent(type="text", text="Invalid ID format")]
        )

    # Delete task using TaskService
    task_service = TaskService(db_session)
    success = task_service.delete_task(task_id, user_id)

    if success:
        return CompletionResult(
            content=[TextContent(type="text", text="Task has been deleted successfully.")]
        )
    else:
        return CompletionResult(
            content=[TextContent(type="text", text="Task not found or you don't have permission to delete it.")]
        )


async def run_mcp_server(host: str = "127.0.0.1", port: int = 8001):
    """Run the MCP server."""
    from mcp.server.stdio import run_server
    import sys

    # Run the server using stdin/stdout transport
    await run_server(sys.stdin, sys.stdout, server)


if __name__ == "__main__":
    # This allows running the MCP server as a standalone process
    asyncio.run(run_mcp_server())
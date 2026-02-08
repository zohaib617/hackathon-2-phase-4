"""
Task tools for the AI Chatbot Integration feature.

These tools are designed to be used with the OpenAI Agents SDK and MCP server
to enable natural language task management.
"""

import json
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from src.core.database import get_db_context
from src.services.task_service import TaskService
from src.schemas.task import TaskCreate, TaskUpdate
from src.models.task import TaskPriority


class AddTaskInput(BaseModel):
    """Input schema for adding a new task."""
    title: str = Field(..., description="Title of the task")
    description: Optional[str] = Field(None, description="Detailed description of the task")
    priority: str = Field("medium", description="Priority of the task (low, medium, high)")
    due_date: Optional[str] = Field(None, description="Due date for the task in ISO format")
    user_id: str = Field(..., description="ID of the user creating the task")


async def add_task_tool(input_data: AddTaskInput) -> dict:
    """
    Add a new task for the user.

    Args:
        input_data: Input containing task details and user ID

    Returns:
        Dictionary with result of the operation
    """
    try:
        # Convert user_id to UUID
        user_id = UUID(input_data.user_id)

        # Convert priority to enum
        try:
            priority = TaskPriority(input_data.priority)
        except ValueError:
            return {"error": f"Invalid priority: {input_data.priority}. Must be low, medium, or high."}

        # Convert due_date if provided
        from datetime import datetime
        due_date = None
        if input_data.due_date:
            try:
                due_date = datetime.fromisoformat(input_data.due_date.replace('Z', '+00:00'))
            except ValueError:
                return {"error": f"Invalid due_date format: {input_data.due_date}"}

        # Create task using async operations directly
        from src.models.task import Task as TaskModel, TaskPriority as TaskPriorityEnum
        from datetime import datetime

        async with get_db_context() as db_session:
            task = TaskModel(
                title=input_data.title,
                description=input_data.description or "",
                completed=False,  # New tasks are not completed by default
                priority=priority,
                due_date=due_date,
                owner_id=user_id
            )

            db_session.add(task)
            await db_session.commit()
            await db_session.refresh(task)

            return {
                "success": True,
                "task_id": str(task.id),
                "message": f"Successfully created task '{task.title}'"
            }
    except Exception as e:
        return {"error": f"Failed to create task: {str(e)}"}


class ListTasksInput(BaseModel):
    """Input schema for listing tasks."""
    user_id: str = Field(..., description="ID of the user whose tasks to list")
    completed: Optional[bool] = Field(None, description="Filter by completion status")
    priority: Optional[str] = Field(None, description="Filter by priority (low, medium, high)")


async def list_tasks_tool(input_data: ListTasksInput) -> dict:
    """
    List all tasks for a user.

    Args:
        input_data: Input containing user ID and optional filters

    Returns:
        Dictionary with list of tasks
    """
    try:
        # Convert user_id to UUID
        user_id = UUID(input_data.user_id)

        # Convert priority if provided
        priority = None
        if input_data.priority:
            try:
                priority = TaskPriority(input_data.priority)
            except ValueError:
                return {"error": f"Invalid priority: {input_data.priority}. Must be low, medium, or high."}

        # Get tasks using async operations directly
        from sqlmodel import select
        from sqlalchemy import and_
        from src.models.task import Task, TaskPriority as TaskPriorityEnum

        async with get_db_context() as db_session:
            statement = select(Task).where(Task.owner_id == user_id)

            if input_data.completed is not None:
                statement = statement.where(Task.completed == input_data.completed)

            if priority is not None:
                statement = statement.where(Task.priority == priority)

            statement = statement.order_by(Task.created_at.desc())
            result = await db_session.execute(statement)
            tasks = result.scalars().all()

            if not tasks:
                return {
                    "success": True,
                    "tasks": [],
                    "message": "No tasks found for this user."
                }

            # Format the tasks
            task_list = []
            for task in tasks:
                task_dict = {
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "priority": task.priority.value,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat()
                }
                task_list.append(task_dict)

            return {
                "success": True,
                "tasks": task_list,
                "count": len(task_list)
            }
    except Exception as e:
        return {"error": f"Failed to list tasks: {str(e)}"}


class CompleteTaskInput(BaseModel):
    """Input schema for completing a task."""
    task_id: str = Field(..., description="ID of the task to update")
    completed: bool = Field(..., description="Whether the task is completed")
    user_id: str = Field(..., description="ID of the user who owns the task")


async def complete_task_tool(input_data: CompleteTaskInput) -> dict:
    """
    Mark a task as completed or incomplete.

    Args:
        input_data: Input containing task ID, completion status, and user ID

    Returns:
        Dictionary with result of the operation
    """
    try:
        # Convert IDs to UUID
        task_id = UUID(input_data.task_id)
        user_id = UUID(input_data.user_id)

        # Update task using async operations directly
        from sqlmodel import select
        from src.models.task import Task as TaskModel
        from datetime import datetime

        async with get_db_context() as db_session:
            # Find the task that belongs to the user
            statement = select(TaskModel).where(
                TaskModel.id == task_id,
                TaskModel.owner_id == user_id
            )
            result = await db_session.execute(statement)
            task = result.scalar_one_or_none()

            if not task:
                return {
                    "error": "Task not found or you don't have permission to update it."
                }

            # Update the task completion status
            task.completed = input_data.completed
            from datetime import datetime
            task.updated_at = datetime.utcnow()

            db_session.add(task)  # add is sync, not async
            await db_session.commit()
            await db_session.refresh(task)

            status = "completed" if input_data.completed else "marked as incomplete"
            return {
                "success": True,
                "task_id": str(task.id),
                "message": f"Task '{task.title}' has been {status}."
            }
    except Exception as e:
        return {"error": f"Failed to complete task: {str(e)}"}


class UpdateTaskInput(BaseModel):
    """Input schema for updating a task."""
    task_id: str = Field(..., description="ID of the task to update")
    user_id: str = Field(..., description="ID of the user who owns the task")
    title: Optional[str] = Field(None, description="New title for the task")
    description: Optional[str] = Field(None, description="New description for the task")
    priority: Optional[str] = Field(None, description="New priority for the task (low, medium, high)")
    due_date: Optional[str] = Field(None, description="New due date for the task in ISO format")


async def update_task_tool(input_data: UpdateTaskInput) -> dict:
    """
    Update an existing task.

    Args:
        input_data: Input containing task ID, user ID, and fields to update

    Returns:
        Dictionary with result of the operation
    """
    try:
        # Convert IDs to UUID
        task_id = UUID(input_data.task_id)
        user_id = UUID(input_data.user_id)

        # Convert priority if provided
        priority = None
        if input_data.priority:
            try:
                priority = TaskPriority(input_data.priority)
            except ValueError:
                return {"error": f"Invalid priority: {input_data.priority}. Must be low, medium, or high."}

        # Convert due_date if provided
        from datetime import datetime
        due_date = None
        if input_data.due_date:
            try:
                due_date = datetime.fromisoformat(input_data.due_date.replace('Z', '+00:00'))
            except ValueError:
                return {"error": f"Invalid due_date format: {input_data.due_date}"}

        # Prepare update data
        task_update_data = {}
        if input_data.title is not None:
            task_update_data["title"] = input_data.title
        if input_data.description is not None:
            task_update_data["description"] = input_data.description
        if priority is not None:
            task_update_data["priority"] = priority.value
        if due_date is not None:
            task_update_data["due_date"] = due_date

        if not task_update_data:
            return {"error": "No fields to update were provided."}

        # Update task using async operations directly
        from sqlmodel import select
        from src.models.task import Task as TaskModel
        from datetime import datetime

        async with get_db_context() as db_session:
            # Find the task that belongs to the user
            statement = select(TaskModel).where(
                TaskModel.id == task_id,
                TaskModel.owner_id == user_id
            )
            result = await db_session.execute(statement)
            task = result.scalar_one_or_none()

            if not task:
                return {
                    "error": "Task not found or you don't have permission to update it."
                }

            # Update only the fields that are provided in task_update_data
            for field, value in task_update_data.items():
                if hasattr(task, field):
                    setattr(task, field, value)

            # Update the updated_at timestamp
            task.updated_at = datetime.now()

            db_session.add(task)  # add is sync, not async
            await db_session.commit()
            await db_session.refresh(task)

            return {
                "success": True,
                "task_id": str(task.id),
                "message": f"Task '{task.title}' has been updated successfully."
            }
    except Exception as e:
        return {"error": f"Failed to update task: {str(e)}"}


class DeleteTaskInput(BaseModel):
    """Input schema for deleting a task."""
    task_id: str = Field(..., description="ID of the task to delete")
    user_id: str = Field(..., description="ID of the user who owns the task")


async def delete_task_tool(input_data: DeleteTaskInput) -> dict:
    """
    Delete a task.

    Args:
        input_data: Input containing task ID and user ID

    Returns:
        Dictionary with result of the operation
    """
    try:
        # Convert IDs to UUID
        task_id = UUID(input_data.task_id)
        user_id = UUID(input_data.user_id)

        # Delete task using async operations directly
        from sqlmodel import select
        from src.models.task import Task as TaskModel

        async with get_db_context() as db_session:
            # Find the task that belongs to the user
            statement = select(TaskModel).where(
                TaskModel.id == task_id,
                TaskModel.owner_id == user_id
            )
            result = await db_session.execute(statement)
            task = result.scalar_one_or_none()

            if not task:
                return {
                    "error": "Task not found or you don't have permission to delete it."
                }

            # Delete the task
            await db_session.delete(task)
            await db_session.commit()

            return {
                "success": True,
                "message": "Task has been deleted successfully."
            }
    except Exception as e:
        return {"error": f"Failed to delete task: {str(e)}"}
"""Task service for the AI Chatbot Integration feature."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from src.models.task import Task
from src.schemas.task import TaskCreate, TaskUpdate
from src.models.user import User


class TaskService:
    """Service class for managing tasks with proper user isolation."""

    def __init__(self, db_session: Session):
        """
        Initialize the TaskService.

        Args:
            db_session: Database session for performing operations
        """
        self.db_session = db_session

    def create_task(self, task_create: TaskCreate, user_id: UUID) -> Task:
        """
        Create a new task for a specific user.

        Args:
            task_create: Task creation data
            user_id: ID of the user creating the task

        Returns:
            The created Task object

        Raises:
            ValueError: If task creation fails due to invalid data
        """
        # Create the task with the user's ID
        task = Task(
            title=task_create.title,
            description=task_create.description,
            completed=task_create.completed,
            priority=task_create.priority,
            due_date=task_create.due_date,
            owner_id=user_id
        )

        try:
            self.db_session.add(task)
            self.db_session.commit()
            self.db_session.refresh(task)
            return task
        except IntegrityError:
            self.db_session.rollback()
            raise ValueError("Failed to create task due to data integrity issue")

    def get_task_by_id(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """
        Get a specific task by ID for a specific user.

        Args:
            task_id: ID of the task to retrieve
            user_id: ID of the user requesting the task

        Returns:
            The Task object if found and owned by the user, None otherwise
        """
        statement = select(Task).where(Task.id == task_id, Task.owner_id == user_id)
        task = self.db_session.exec(statement).first()
        return task

    def get_tasks_by_user(self, user_id: UUID, completed: Optional[bool] = None,
                         priority: Optional[str] = None) -> List[Task]:
        """
        Get all tasks for a specific user with optional filters.

        Args:
            user_id: ID of the user whose tasks to retrieve
            completed: Filter by completion status (None for all)
            priority: Filter by priority (None for all)

        Returns:
            List of Task objects owned by the user matching the filters
        """
        statement = select(Task).where(Task.owner_id == user_id)

        if completed is not None:
            statement = statement.where(Task.completed == completed)

        if priority is not None:
            statement = statement.where(Task.priority == priority)

        statement = statement.order_by(Task.created_at.desc())
        tasks = self.db_session.exec(statement).all()
        return tasks

    def update_task(self, task_id: UUID, task_update: TaskUpdate, user_id: UUID) -> Optional[Task]:
        """
        Update an existing task for a specific user.

        Args:
            task_id: ID of the task to update
            task_update: Task update data
            user_id: ID of the user requesting the update

        Returns:
            The updated Task object if successful and owned by the user, None otherwise
        """
        statement = select(Task).where(Task.id == task_id, Task.owner_id == user_id)
        task = self.db_session.exec(statement).first()

        if not task:
            return None

        # Update only the fields that are provided in task_update
        for field, value in task_update.dict(exclude_unset=True).items():
            if hasattr(task, field):
                setattr(task, field, value)

        # Update the updated_at timestamp
        task.updated_at = datetime.utcnow()

        try:
            self.db_session.add(task)
            self.db_session.commit()
            self.db_session.refresh(task)
            return task
        except IntegrityError:
            self.db_session.rollback()
            raise ValueError("Failed to update task due to data integrity issue")

    def delete_task(self, task_id: UUID, user_id: UUID) -> bool:
        """
        Delete a task for a specific user.

        Args:
            task_id: ID of the task to delete
            user_id: ID of the user requesting the deletion

        Returns:
            True if the task was deleted, False if not found or not owned by user
        """
        statement = select(Task).where(Task.id == task_id, Task.owner_id == user_id)
        task = self.db_session.exec(statement).first()

        if not task:
            return False

        self.db_session.delete(task)
        self.db_session.commit()
        return True

    def toggle_task_completion(self, task_id: UUID, user_id: UUID, completed: bool) -> Optional[Task]:
        """
        Toggle the completion status of a task for a specific user.

        Args:
            task_id: ID of the task to update
            user_id: ID of the user requesting the update
            completed: New completion status

        Returns:
            The updated Task object if successful and owned by the user, None otherwise
        """
        statement = select(Task).where(Task.id == task_id, Task.owner_id == user_id)
        task = self.db_session.exec(statement).first()

        if not task:
            return None

        task.completed = completed
        task.updated_at = datetime.utcnow()

        try:
            self.db_session.add(task)
            self.db_session.commit()
            self.db_session.refresh(task)
            return task
        except IntegrityError:
            self.db_session.rollback()
            raise ValueError("Failed to update task due to data integrity issue")
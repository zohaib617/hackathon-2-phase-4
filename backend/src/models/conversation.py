"""Conversation model for the AI Chatbot Integration feature."""

from datetime import datetime
from typing import TYPE_CHECKING, Optional
from uuid import UUID, uuid4

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from src.models.user import User


class Conversation(SQLModel, table=True):
    """
    Conversation entity for the AI Chatbot Integration feature.

    Represents a session of chat interactions between user and AI assistant.

    Attributes:
        id: Unique identifier (UUID)
        owner_id: Foreign key to User (indexed for performance)
        created_at: Timestamp when conversation was started
        updated_at: Timestamp when conversation was last updated
        owner: Relationship to User who owns this conversation
    """

    __tablename__ = "conversation"

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        nullable=False,
        description="Unique identifier for the conversation"
    )

    owner_id: UUID = Field(
        foreign_key="user.id",
        nullable=False,
        index=True,  # Critical index for user isolation queries
        description="Foreign key to the user who owns this conversation"
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp when conversation was started"
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp when conversation was last updated"
    )

    # Relationships
    owner: "User" = Relationship()  # Removed back_populates to avoid circular dependency
    messages: list["Message"] = Relationship()  # Removed back_populates to avoid circular dependency
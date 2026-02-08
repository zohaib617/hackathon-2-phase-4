"""Message model for the AI Chatbot Integration feature."""

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Optional
from uuid import UUID, uuid4

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from src.models.conversation import Conversation
    from src.models.user import User


class MessageRole(str, Enum):
    """Message sender roles."""
    USER = "user"
    ASSISTANT = "assistant"


class Message(SQLModel, table=True):
    """
    Message entity for the AI Chatbot Integration feature.

    Represents an individual message within a conversation, storing the sender role,
    content, and timestamp.

    Attributes:
        id: Unique identifier (UUID)
        owner_id: Foreign key to User (indexed for performance)
        conversation_id: Foreign key to Conversation (indexed for performance)
        role: Sender role (user or assistant)
        content: Message content
        created_at: Timestamp when message was created
        owner: Relationship to User who owns this message
        conversation: Relationship to Conversation this message belongs to
    """

    __tablename__ = "message"

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        nullable=False,
        description="Unique identifier for the message"
    )

    owner_id: UUID = Field(
        foreign_key="user.id",
        nullable=False,
        index=True,  # Critical index for user isolation queries
        description="Foreign key to the user who owns this message"
    )

    conversation_id: UUID = Field(
        foreign_key="conversation.id",
        nullable=False,
        index=True,  # Index for efficient conversation history retrieval
        description="Foreign key to the conversation this message belongs to"
    )

    role: MessageRole = Field(
        nullable=False,
        description="Sender role (user or assistant)"
    )

    content: str = Field(
        nullable=False,
        description="Message content"
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp when message was created"
    )

    # Relationships
    owner: "User" = Relationship()  # Removed back_populates to avoid circular dependency
    conversation: "Conversation" = Relationship()  # Removed back_populates to avoid circular dependency
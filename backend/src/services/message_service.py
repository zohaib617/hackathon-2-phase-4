"""Message service for the AI Chatbot Integration feature."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from src.models.message import Message, MessageRole


class MessageService:
    """Service class for managing messages with proper user isolation."""

    def __init__(self, db_session: Session):
        """
        Initialize the MessageService.

        Args:
            db_session: Database session for performing operations
        """
        self.db_session = db_session

    def create_message(self, user_id: UUID, conversation_id: UUID, role: MessageRole, content: str) -> Message:
        """
        Create a new message in a specific conversation for a specific user.

        Args:
            user_id: ID of the user creating the message
            conversation_id: ID of the conversation to add the message to
            role: Role of the message sender (user or assistant)
            content: Content of the message

        Returns:
            The created Message object

        Raises:
            ValueError: If message creation fails due to invalid data
        """
        message = Message(
            owner_id=user_id,
            conversation_id=conversation_id,
            role=role,
            content=content
        )

        try:
            self.db_session.add(message)
            self.db_session.commit()
            self.db_session.refresh(message)
            return message
        except IntegrityError:
            self.db_session.rollback()
            raise ValueError("Failed to create message due to data integrity issue")

    def get_messages_by_conversation(self, conversation_id: UUID, user_id: UUID) -> List[Message]:
        """
        Get all messages for a specific conversation belonging to a specific user.

        Args:
            conversation_id: ID of the conversation to retrieve messages from
            user_id: ID of the user requesting the messages

        Returns:
            List of Message objects in the conversation owned by the user
        """
        statement = select(Message).where(
            Message.conversation_id == conversation_id,
            Message.owner_id == user_id
        )
        statement = statement.order_by(Message.created_at.asc())
        messages = self.db_session.exec(statement).all()
        return messages

    def get_messages_by_user(self, user_id: UUID) -> List[Message]:
        """
        Get all messages for a specific user.

        Args:
            user_id: ID of the user whose messages to retrieve

        Returns:
            List of Message objects owned by the user
        """
        statement = select(Message).where(Message.owner_id == user_id)
        statement = statement.order_by(Message.created_at.desc())
        messages = self.db_session.exec(statement).all()
        return messages

    def delete_message(self, message_id: UUID, user_id: UUID) -> bool:
        """
        Delete a message for a specific user.

        Args:
            message_id: ID of the message to delete
            user_id: ID of the user requesting the deletion

        Returns:
            True if the message was deleted, False if not found or not owned by user
        """
        statement = select(Message).where(
            Message.id == message_id,
            Message.owner_id == user_id
        )
        message = self.db_session.exec(statement).first()

        if not message:
            return False

        self.db_session.delete(message)
        self.db_session.commit()
        return True
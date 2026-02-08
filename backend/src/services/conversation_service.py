"""Conversation service for the AI Chatbot Integration feature."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from src.models.conversation import Conversation


class ConversationService:
    """Service class for managing conversations with proper user isolation."""

    def __init__(self, db_session: Session):
        """
        Initialize the ConversationService.

        Args:
            db_session: Database session for performing operations
        """
        self.db_session = db_session

    def create_conversation(self, user_id: UUID) -> Conversation:
        """
        Create a new conversation for a specific user.

        Args:
            user_id: ID of the user creating the conversation

        Returns:
            The created Conversation object
        """
        conversation = Conversation(
            owner_id=user_id
        )

        try:
            self.db_session.add(conversation)
            self.db_session.commit()
            self.db_session.refresh(conversation)
            return conversation
        except IntegrityError:
            self.db_session.rollback()
            raise ValueError("Failed to create conversation due to data integrity issue")

    def get_conversation_by_id(self, conversation_id: UUID, user_id: UUID) -> Optional[Conversation]:
        """
        Get a specific conversation by ID for a specific user.

        Args:
            conversation_id: ID of the conversation to retrieve
            user_id: ID of the user requesting the conversation

        Returns:
            The Conversation object if found and owned by the user, None otherwise
        """
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.owner_id == user_id
        )
        conversation = self.db_session.exec(statement).first()
        return conversation

    def get_conversations_by_user(self, user_id: UUID) -> List[Conversation]:
        """
        Get all conversations for a specific user.

        Args:
            user_id: ID of the user whose conversations to retrieve

        Returns:
            List of Conversation objects owned by the user
        """
        statement = select(Conversation).where(Conversation.owner_id == user_id)
        statement = statement.order_by(Conversation.created_at.desc())
        conversations = self.db_session.exec(statement).all()
        return conversations

    def delete_conversation(self, conversation_id: UUID, user_id: UUID) -> bool:
        """
        Delete a conversation for a specific user.

        Args:
            conversation_id: ID of the conversation to delete
            user_id: ID of the user requesting the deletion

        Returns:
            True if the conversation was deleted, False if not found or not owned by user
        """
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.owner_id == user_id
        )
        conversation = self.db_session.exec(statement).first()

        if not conversation:
            return False

        self.db_session.delete(conversation)
        self.db_session.commit()
        return True
"""
Conversation API endpoints for the AI Chatbot Integration feature.
"""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from src.api.v1.deps import get_user_id_from_token
from src.database import get_session
from src.models.conversation import Conversation as ConversationModel
from src.models.message import Message as MessageModel

router = APIRouter()


class ConversationBase(BaseModel):
    """Base model for conversation data."""
    pass


class ConversationCreate(ConversationBase):
    """Model for creating a new conversation."""
    pass


class ConversationResponse(ConversationBase):
    """Response model for a conversation."""
    id: str
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    """Response model for a message."""
    id: str
    role: str
    content: str
    created_at: str

    class Config:
        from_attributes = True


class ConversationMessagesResponse(BaseModel):
    """Response model for conversation with messages."""
    id: str
    created_at: str
    updated_at: str
    messages: List[MessageResponse]


class ConversationsListResponse(BaseModel):
    """Response model for list of conversations."""
    conversations: List[ConversationResponse]
    total_count: int


@router.post("/{user_id}/conversations", response_model=ConversationResponse)
async def create_conversation(
    user_id: str,
    current_user_id: UUID = Depends(get_user_id_from_token),
    session: AsyncSession = Depends(get_session)
):
    """
    Create a new conversation for the user.
    """
    # Verify that the user_id in the path matches the authenticated user
    try:
        path_user_id = UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID format"
        )

    if path_user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied - user ID mismatch"
        )

    # Create new conversation
    conversation = ConversationModel(owner_id=current_user_id)
    session.add(conversation)
    await session.commit()
    await session.refresh(conversation)

    return ConversationResponse(
        id=str(conversation.id),
        created_at=conversation.created_at.isoformat(),
        updated_at=conversation.updated_at.isoformat()
    )


@router.get("/{user_id}/conversations", response_model=ConversationsListResponse)
async def get_conversations(
    user_id: str,
    current_user_id: UUID = Depends(get_user_id_from_token),
    session: AsyncSession = Depends(get_session),
    limit: int = 10,
    offset: int = 0
):
    """
    Get all conversations for the user.
    """
    # Verify that the user_id in the path matches the authenticated user
    try:
        path_user_id = UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID format"
        )

    if path_user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied - user ID mismatch"
        )

    # Get conversations for the user
    statement = select(ConversationModel).where(
        ConversationModel.owner_id == current_user_id
    ).order_by(ConversationModel.created_at.desc()).offset(offset).limit(limit)

    result = await session.execute(statement)
    conversations = result.scalars().all()

    # Get total count
    count_statement = select(func.count(ConversationModel.id)).where(
        ConversationModel.owner_id == current_user_id
    )
    count_result = await session.execute(count_statement)
    total_count = count_result.scalar_one()

    return ConversationsListResponse(
        conversations=[
            ConversationResponse(
                id=str(conv.id),
                created_at=conv.created_at.isoformat(),
                updated_at=conv.updated_at.isoformat()
            )
            for conv in conversations
        ],
        total_count=total_count
    )


@router.get("/{user_id}/conversations/{conversation_id}", response_model=ConversationMessagesResponse)
async def get_conversation(
    user_id: str,
    conversation_id: str,
    current_user_id: UUID = Depends(get_user_id_from_token),
    session: AsyncSession = Depends(get_session)
):
    """
    Get a specific conversation and its messages.
    """
    # Verify that the user_id in the path matches the authenticated user
    try:
        path_user_id = UUID(user_id)
        conv_uuid = UUID(conversation_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID or conversation ID format"
        )

    if path_user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied - user ID mismatch"
        )

    # Get the conversation
    statement = select(ConversationModel).where(
        ConversationModel.id == conv_uuid,
        ConversationModel.owner_id == current_user_id
    )
    result = await session.execute(statement)
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    # Get messages for this conversation
    message_statement = select(MessageModel).where(
        MessageModel.conversation_id == conv_uuid,
        MessageModel.owner_id == current_user_id
    ).order_by(MessageModel.created_at.asc())

    message_result = await session.execute(message_statement)
    messages = message_result.scalars().all()

    return ConversationMessagesResponse(
        id=str(conversation.id),
        created_at=conversation.created_at.isoformat(),
        updated_at=conversation.updated_at.isoformat(),
        messages=[
            MessageResponse(
                id=str(msg.id),
                role=msg.role.value,
                content=msg.content,
                created_at=msg.created_at.isoformat()
            )
            for msg in messages
        ]
    )
"""
Chat API endpoint for the AI Chatbot Integration feature.

Implements the POST /api/{user_id}/chat endpoint for processing natural language
requests and returning AI-generated responses.
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.v1.deps import get_user_id_from_token
from src.database import get_session
from src.services.agent_logic import AgentLogic


router = APIRouter()


class ChatRequest(BaseModel):
    """Request model for the chat endpoint."""
    conversation_id: Optional[str] = Field(None, description="ID of the conversation (optional, creates new if not provided)")
    message: str = Field(..., min_length=1, description="The user's message to the AI")


class ChatResponse(BaseModel):
    """Response model for the chat endpoint."""
    conversation_id: str
    response: str
    tool_calls: list = Field(default=[], description="List of tools that were called during processing")


@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat_endpoint(
    user_id: str,
    chat_request: ChatRequest,
    current_user_id: UUID = Depends(get_user_id_from_token),
    session: AsyncSession = Depends(get_session)
) -> ChatResponse:
    """
    Process natural language input and return AI-generated response.

    This endpoint handles chat interactions with the AI assistant, allowing users
    to manage their tasks using natural language. The AI processes the user's
    message and may call various tools to perform task management operations.

    Args:
        user_id: The ID of the user making the request (path parameter)
        chat_request: The chat request containing the user's message
        current_user_id: The ID of the currently authenticated user (from JWT)
        session: Database session dependency

    Returns:
        ChatResponse containing the AI's response and any tool calls executed

    Raises:
        HTTPException: If the user_id doesn't match the authenticated user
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

    # Initialize the agent logic
    agent_logic = AgentLogic()

    # Convert conversation_id to UUID if provided
    conversation_id = None
    if chat_request.conversation_id:
        try:
            conversation_id = UUID(chat_request.conversation_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid conversation ID format"
            )

    # Process the user's message
    result = await agent_logic.process_user_message(
        user_id=current_user_id,
        message_content=chat_request.message,
        conversation_id=conversation_id,
        db_session=session
    )

    # Check if there was an error in processing
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result["error"]
        )

    # Return the response
    return ChatResponse(
        conversation_id=result["conversation_id"],
        response=result["response"],
        tool_calls=result.get("tool_calls", [])
    )
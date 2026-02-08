"""
Agent logic for the AI Chatbot Integration feature.

This module implements the OpenAI Agent with MCP tools integration
and defines the system prompt for intent matching and confirmations.
"""

import asyncio
import json
from typing import Dict, Any, List, Optional
from uuid import UUID

from openai import AsyncOpenAI

from src.config import settings
from src.core.database import get_db_context
from src.services.conversation_service import ConversationService
from src.services.message_service import MessageService, MessageRole
from src.services.task_service import TaskService
from src.models.message import Message


class AgentLogic:
    """Class that handles the AI agent logic and MCP tool integration."""

    def __init__(self):
        """Initialize the AgentLogic with OpenAI client."""
        self.openai_client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def process_user_message(
        self,
        user_id: UUID,
        message_content: str,
        conversation_id: Optional[UUID] = None,
        db_session=None  # Accept session from caller
    ) -> Dict[str, Any]:
        """
        Process a user message and return the AI response.

        Args:
            user_id: ID of the user sending the message
            message_content: The user's message content
            conversation_id: Optional ID of the conversation (creates new if None)
            db_session: Database session passed from the caller

        Returns:
            Dictionary containing the AI response and any tool calls executed
        """
        # Initialize services with the provided async session
        # Need to adapt the services to work with async sessions
        from sqlalchemy import select
        from src.models.conversation import Conversation
        from src.models.message import Message, MessageRole

        # Get or create conversation
        if conversation_id:
            statement = select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.owner_id == user_id
            )
            result = await db_session.execute(statement)
            conversation = result.first()

            if not conversation:
                return {
                    "error": "Conversation not found or you don't have permission to access it."
                }
            else:
                conversation = conversation[0]  # Get the actual conversation object
        else:
            # Create new conversation
            conversation = Conversation(owner_id=user_id)
            db_session.add(conversation)
            await db_session.commit()
            await db_session.refresh(conversation)

        conversation_id = conversation.id

        # Save user message
        user_message = Message(
            owner_id=user_id,
            conversation_id=conversation_id,
            role=MessageRole.USER,
            content=message_content
        )
        db_session.add(user_message)
        await db_session.commit()
        await db_session.refresh(user_message)

        # Get conversation history for context (limit to last 20 messages to improve performance)
        statement = select(Message).where(
            Message.conversation_id == conversation_id,
            Message.owner_id == user_id
        ).order_by(Message.created_at.desc()).limit(20)  # Limit to last 20 messages
        result = await db_session.execute(statement)
        conversation_history = result.scalars().all()
        # Reverse the order to have oldest first (chronological order)
        conversation_history = list(reversed(conversation_history))

        # Prepare the conversation history for the AI
        messages_for_ai = self._prepare_messages_for_ai(conversation_history)

        # Add the user's new message
        messages_for_ai.append({"role": "user", "content": message_content})

        # Define the tools available to the AI (these correspond to our MCP tools)
        # Note: user_id is automatically injected from the authenticated session
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Add a new task to the user's list",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string", "description": "Title of the task"},
                            "description": {"type": "string", "description": "Detailed description of the task"},
                            "priority": {"type": "string", "enum": ["low", "medium", "high"], "description": "Priority of the task"},
                            "due_date": {"type": "string", "format": "date-time", "description": "Due date for the task"}
                        },
                        "required": ["title"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "List all tasks for a user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "completed": {"type": "boolean", "description": "Filter by completion status"},
                            "priority": {"type": "string", "enum": ["low", "medium", "high"], "description": "Filter by priority"}
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "complete_task",
                    "description": "Mark a task as completed or incomplete",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "string", "description": "ID of the task to update"},
                            "completed": {"type": "boolean", "description": "Whether the task is completed"}
                        },
                        "required": ["task_id", "completed"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task",
                    "description": "Update an existing task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "string", "description": "ID of the task to update"},
                            "title": {"type": "string", "description": "New title for the task"},
                            "description": {"type": "string", "description": "New description for the task"},
                            "priority": {"type": "string", "enum": ["low", "medium", "high"], "description": "New priority for the task"},
                            "due_date": {"type": "string", "format": "date-time", "description": "New due date for the task"}
                        },
                        "required": ["task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "description": "Delete a task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "string", "description": "ID of the task to delete"}
                        },
                        "required": ["task_id"]
                    }
                }
            }
        ]

        # Call the OpenAI API with tools
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-4-turbo-preview",  # or another appropriate model
                messages=messages_for_ai,
                tools=tools,
                tool_choice="auto",
                max_tokens=1000,
                temperature=0.7
            )

            # Process the response
            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls

            tool_results = []
            ai_response_content = ""

            if tool_calls:
                # Execute the tool calls
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    # Ensure the user_id in function arguments is the authenticated user's ID
                    function_args["user_id"] = str(user_id)

                    # Execute the appropriate tool function
                    result = await self._execute_tool(function_name, function_args, db_session)
                    tool_results.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "arguments": function_args,
                        "content": json.dumps(result)
                    })

                # Add tool results to messages and get final response from AI
                messages_for_ai.append(response_message)
                messages_for_ai.extend(tool_results)

                # Get final response from AI after processing tool results
                final_response = await self.openai_client.chat.completions.create(
                    model="gpt-4-turbo-preview",
                    messages=messages_for_ai,
                    max_tokens=500,
                    temperature=0.7
                )

                ai_response_content = final_response.choices[0].message.content or "I processed your request and executed the necessary tools."
            else:
                # No tool calls, just return the AI's response
                ai_response_content = response_message.content or "I processed your request but didn't need to use any tools."

            # Save AI message
            ai_message = Message(
                owner_id=user_id,
                conversation_id=conversation_id,
                role=MessageRole.ASSISTANT,
                content=ai_response_content
            )
            db_session.add(ai_message)
            await db_session.commit()
            await db_session.refresh(ai_message)

            # Prepare the response
            result = {
                "conversation_id": str(conversation_id),
                "response": ai_response_content,
                "tool_calls": []
            }

            # Add tool call results to the response
            for tool_result in tool_results:
                result["tool_calls"].append({
                    "name": tool_result["name"],
                    "arguments": tool_result["arguments"],
                    "result": json.loads(tool_result["content"])
                })

            return result

        except Exception as e:
            # Log the error and return a user-friendly message
            print(f"Error processing user message: {str(e)}")

            # Save error message
            error_message = Message(
                owner_id=user_id,
                conversation_id=conversation_id,
                role=MessageRole.ASSISTANT,
                content="Sorry, I encountered an error processing your request. Please try again."
            )
            db_session.add(error_message)
            await db_session.commit()
            await db_session.refresh(error_message)

            return {
                "conversation_id": str(conversation_id),
                "response": "Sorry, I encountered an error processing your request. Please try again.",
                "error": str(e)
            }

    def _prepare_messages_for_ai(self, conversation_history: List[Message]) -> List[Dict[str, str]]:
        """Prepare conversation history for the AI model."""
        messages = []

        for message in conversation_history:
            role = "assistant" if message.role == MessageRole.ASSISTANT else "user"
            messages.append({
                "role": role,
                "content": message.content
            })

        return messages

    async def _execute_tool(self, function_name: str, function_args: Dict[str, Any], db_session) -> Dict[str, Any]:
        """Execute the appropriate tool function using the MCP server tools."""
        # Import the task tools that are properly implemented with MCP
        from src.tools.task_tools import (
            add_task_tool, list_tasks_tool, complete_task_tool,
            update_task_tool, delete_task_tool
        )
        from src.tools.task_tools import AddTaskInput, ListTasksInput, CompleteTaskInput, UpdateTaskInput, DeleteTaskInput

        try:
            if function_name == "add_task":
                input_data = AddTaskInput(**function_args)
                result = await add_task_tool(input_data)
                return result

            elif function_name == "list_tasks":
                input_data = ListTasksInput(**function_args)
                result = await list_tasks_tool(input_data)
                return result

            elif function_name == "complete_task":
                input_data = CompleteTaskInput(**function_args)
                result = await complete_task_tool(input_data)
                return result

            elif function_name == "update_task":
                input_data = UpdateTaskInput(**function_args)
                result = await update_task_tool(input_data)
                return result

            elif function_name == "delete_task":
                input_data = DeleteTaskInput(**function_args)
                result = await delete_task_tool(input_data)
                return result

            else:
                return {"error": f"Unknown tool: {function_name}"}
        except Exception as e:
            return {"error": f"Error executing {function_name}: {str(e)}"}
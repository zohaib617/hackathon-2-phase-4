/**
 * Chat service for the AI Chatbot Integration feature.
 *
 * Provides methods to handle chat-specific operations and interactions
 * with the chat endpoint.
 */

import { apiClient } from '../lib/api';
import { ChatRequest, ChatApiResponse, Message } from '../types/message';
import { Conversation } from '../types/conversation';

class ChatService {
  /**
   * Send a message to the AI chat endpoint and return the response.
   *
   * @param userId - The ID of the user sending the message
   * @param request - The chat request containing the message and optional conversation ID
   * @returns The chat response from the AI
   */
  async sendMessage(userId: string, request: ChatRequest): Promise<ChatApiResponse> {
    try {
      const response = await apiClient.post<ChatApiResponse>(`/api/${userId}/chat`, request);
      return response.data;
    } catch (error) {
      console.error('Error sending message:', error);
      throw error;
    }
  }

  /**
   * Format a conversation history for display in the chat interface.
   *
   * @param messages - Array of messages in the conversation
   * @returns Formatted messages for the chat UI
   */
  formatConversationHistory(messages: Message[]): { id: string; role: 'user' | 'assistant'; content: string; timestamp: string }[] {
    return messages.map((message) => ({
      id: message.id,
      role: message.role,
      content: message.content,
      timestamp: new Date(message.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }));
  }

  /**
   * Process the AI response and extract any relevant information for UI updates.
   *
   * @param response - The response from the AI chat endpoint
   * @returns Processed response data with additional UI-relevant information
   */
  processAiResponse(response: ChatApiResponse): {
    conversationId: string;
    responseText: string;
    hasToolCalls: boolean;
    toolCallCount: number;
    toolCalls: any[];
  } {
    return {
      conversationId: response.conversation_id,
      responseText: response.response,
      hasToolCalls: response.tool_calls.length > 0,
      toolCallCount: response.tool_calls.length,
      toolCalls: response.tool_calls
    };
  }

  /**
   * Create a new conversation and return its ID.
   *
   * @param userId - The ID of the user creating the conversation
   * @returns The newly created conversation
   */
async createNewConversation(userId: string): Promise<Conversation> {
  try {
    const response = await apiClient.post<Conversation>(`/api/v1/${userId}/conversations`);
    return response.data; // ✅ no '.conversation', just return the object
  } catch (error) {
    console.error('Error creating conversation:', error);
    throw error;
  }
}


  /**
   * Load a specific conversation by its ID.
   *
   * @param userId - The ID of the user requesting the conversation
   * @param conversationId - The ID of the conversation to load
   * @returns The conversation with its messages
   */
  async loadConversation(userId: string, conversationId: string): Promise<any> {
    try {
      const response = await apiClient.get<any>(`/api/v1/${userId}/conversations/${conversationId}`);
      return response.data;
    } catch (error) {
      console.error('Error loading conversation:', error);
      throw error;
    }
  }
}

// Create a singleton instance
const chatService = new ChatService();

export default chatService;
/**
 * Message type definitions for the AI Chatbot Integration feature.
 */

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  created_at: string; // ISO string format
}

export interface ChatRequest {
  conversation_id?: string;
  message: string;
}

export interface ToolCall {
  name: string;
  arguments: Record<string, any>;
  result: {
    success: boolean;
    [key: string]: any;
  };
}

export interface ChatResponse {
  conversation_id: string;
  response: string;
  tool_calls: ToolCall[];
}

export interface ChatApiResponse {
  conversation_id: string;
  response: string;
  tool_calls: ToolCall[];
}
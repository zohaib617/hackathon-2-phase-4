/**
 * Conversation type definitions for the AI Chatbot Integration feature.
 */

import { Message } from './message';

export interface Conversation {
  id: string;
  title: string; // replaces the recursive 'conversation'
  created_at: string;
  updated_at: string;
}
export interface ConversationWithMessages extends Conversation {
  messages: Message[];
}

export interface ConversationApiResponse {
  conversation: Conversation;
}

export interface ConversationsApiResponse {
  conversations: Conversation[];
  total_count: number;
}

export interface ConversationMessagesApiResponse {
  id: string;
  created_at: string;
  updated_at: string;
  messages: Message[];
}
/**
 * ChatInterface component for the AI Chatbot Integration feature.
 *
 * Implements a chat interface that connects to the AI backend endpoint
 * and allows users to manage their tasks using natural language.
 */

import React, { useState, useEffect, useRef } from 'react';

import chatService from '../../services/chat-service';
import { ChatRequest, Message as MessageType } from '../../types/message';
import { Conversation } from '../../types/conversation';

interface ChatInterfaceProps {
  userId: string;
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({ userId }) => {
  const [inputValue, setInputValue] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [messages, setMessages] = useState<MessageType[]>([]);
  const [currentConversation, setCurrentConversation] = useState<Conversation | null>(null);
  const [error, setError] = useState<string | null>(null);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Initialize with a welcome message without requiring separate conversation creation
  useEffect(() => {
    // Add a welcome message directly
    const welcomeMessage: MessageType = {
      id: 'welcome-' + Date.now(),
      role: 'assistant',
      content: 'Hello! I\'m your AI assistant. You can ask me to add, update, list, or complete tasks. For example, try saying "Add a task to buy groceries".',
      created_at: new Date().toISOString()
    };

    setMessages([welcomeMessage]);
  }, [userId]);

  // Scroll to bottom of messages when they change
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!inputValue.trim() || isLoading) {
      return;
    }

    try {
      setIsLoading(true);
      setError(null);

      // Add user message to UI immediately
      const userMessage: MessageType = {
        id: 'temp-' + Date.now(),
        role: 'user',
        content: inputValue,
        created_at: new Date().toISOString()
      };

      setMessages(prev => [...prev, userMessage]);
      const userInput = inputValue;
      setInputValue('');

      // Prepare the chat request
      const chatRequest: ChatRequest = {
        message: userInput
      };

      // Pass conversation_id only if we have one, otherwise let backend create new
      if (currentConversation?.id) {
        chatRequest.conversation_id = currentConversation.id;
      }

      // Send the message to the backend
      const response = await chatService.sendMessage(userId, chatRequest);

      // Add AI response to messages
      const aiMessage: MessageType = {
        id: response.conversation_id + '-ai-' + Date.now(),
        role: 'assistant',
        content: response.response,
        created_at: new Date().toISOString()
      };

      setMessages(prev => {
        const newMessages = [...prev, aiMessage];

        // Add tool call information if any tool calls were made
        if (response.tool_calls && Array.isArray(response.tool_calls) && response.tool_calls.length > 0) {
          const toolCallInfoMessage: MessageType = {
            id: response.conversation_id + '-tool-info-' + Date.now(),
            role: 'assistant',
            content: `Tools executed: ${response.tool_calls.map(tc => tc.name).join(', ')}`,
            created_at: new Date().toISOString()
          };
          newMessages.push(toolCallInfoMessage);
        }

        return newMessages;
      });

      // Update current conversation ID if we have a conversation to update
      if (response.conversation_id && (!currentConversation || response.conversation_id !== currentConversation.id)) {
        // Set or update the conversation with the ID from the response
        setCurrentConversation({
          id: response.conversation_id,
          created_at: new Date().toISOString(), // This is a placeholder
          updated_at: new Date().toISOString()  // This is a placeholder
        });
      }
    } catch (err) {
      setError('Failed to send message. Please try again.');
      console.error('Error sending message:', err);

      // Add error message to UI
      const errorMessage: MessageType = {
        id: 'error-' + Date.now(),
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your request. Please try again.',
        created_at: new Date().toISOString()
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const formatTime = (dateString: string) => {
    return new Date(dateString).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="flex flex-col h-full bg-white rounded-lg shadow-md overflow-hidden">
      {/* Chat Header */}
      <div className="bg-blue-600 text-white p-4">
        <h2 className="text-xl font-semibold">AI Task Assistant</h2>
        <p className="text-sm opacity-80">Manage your tasks with natural language</p>
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] rounded-lg px-4 py-2 ${
                message.role === 'user'
                  ? 'bg-blue-500 text-white rounded-br-none'
                  : 'bg-gray-200 text-gray-800 rounded-bl-none'
              }`}
            >
              <div className="whitespace-pre-wrap">{message.content}</div>
              <div className={`text-xs mt-1 ${message.role === 'user' ? 'text-blue-200' : 'text-gray-500'}`}>
                {formatTime(message.created_at)}
              </div>
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-gray-200 text-gray-800 rounded-lg rounded-bl-none px-4 py-2 max-w-[80%]">
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce delay-100"></div>
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce delay-200"></div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Error Message */}
      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 text-sm">
          {error}
        </div>
      )}

      {/* Input Area */}
      <form onSubmit={handleSubmit} className="border-t border-gray-200 p-4 bg-white">
        <div className="flex">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Type your message here (e.g., 'Add a task to buy groceries')"
            className="flex-1 border border-gray-300 rounded-l-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!inputValue.trim() || isLoading}
            className="bg-blue-600 text-white px-6 py-2 rounded-r-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Send
          </button>
        </div>
        <p className="text-xs text-gray-500 mt-2">
          Examples: "Add a task to buy groceries", "Show me my tasks", "Mark the grocery task as completed"
        </p>
      </form>
    </div>
  );
};

export default ChatInterface;
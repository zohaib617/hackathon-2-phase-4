/**
 * Chat context provider for the AI Chatbot Integration feature.
 *
 * Manages global chat state and provides chat functionality to all components.
 */

import React, { createContext, useContext, useState, ReactNode } from 'react';
import { useAuth } from '@/context/AuthProvider';
import FloatingChatWidget from '@/components/FloatingChatWidget';

interface ChatContextType {
  isChatOpen: boolean;
  openChat: () => void;
  closeChat: () => void;
  toggleChat: () => void;  
}

const ChatContext = createContext<ChatContextType | undefined>(undefined);

export const ChatProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [isChatOpen, setIsChatOpen] = useState(false);
  const { user } = useAuth();

  const openChat = () => setIsChatOpen(true);
  const closeChat = () => setIsChatOpen(false);
  const toggleChat = () => setIsChatOpen(prev => !prev);

  return (
    <ChatContext.Provider value={{ isChatOpen, openChat, closeChat, toggleChat }}>
      {children}
      {user && (
        <FloatingChatWidget
          userId={user.id}
          userName={user.name || user.email || 'User'}
        />
      )}
    </ChatContext.Provider>
  );
};

export const useChat = (): ChatContextType => {
  const context = useContext(ChatContext);
  if (!context) {
    throw new Error('useChat must be used within a ChatProvider');
  }
  return context;
};
import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { MessageCircle, X, Bot, Send, Minus, Maximize2, AlertCircle } from 'lucide-react';
import chatService from '@/services/chat-service';
import { ChatRequest, Message as MessageType } from '@/types/message';
import { Conversation } from '@/types/conversation';

interface FloatingChatWidgetProps {
  userId: string;
  userName?: string;
}

const FloatingChatWidget: React.FC<FloatingChatWidgetProps> = ({ userId, userName = 'User' }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [isVisible, setIsVisible] = useState(true);
  const [minimized, setMinimized] = useState(false);
  const [messages, setMessages] = useState<MessageType[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [currentConversation, setCurrentConversation] = useState<Conversation | null>(null);
  const [error, setError] = useState<string | null>(null); // Fixed: Now being used below
  
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isLoading, error]);

  useEffect(() => {
    let lastScrollY = window.scrollY;
    const handleScroll = () => {
      if (window.scrollY > lastScrollY && window.scrollY > 100) {
        setIsVisible(false);
      } else {
        setIsVisible(true);
      }
      lastScrollY = window.scrollY;
    };
    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  useEffect(() => {
    if (isOpen && messages.length === 0) {
      const welcomeMessage: MessageType = {
        id: 'welcome-' + Date.now(),
        role: 'assistant',
        content: `Hello ${userName}! I'm your Todo App AI assistant. How can I help you today?`,
        created_at: new Date().toISOString()
      };
      setMessages([welcomeMessage]);
    }
  }, [isOpen, userName, messages.length]);

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    try {
      setIsLoading(true);
      setError(null);

      const userMessage: MessageType = {
        id: 'temp-' + Date.now(),
        role: 'user',
        content: inputValue,
        created_at: new Date().toISOString()
      };

      setMessages(prev => [...prev, userMessage]);
      const userInput = inputValue;
      setInputValue('');

      const chatRequest: ChatRequest = { message: userInput };
      if (currentConversation?.id) {
        chatRequest.conversation_id = currentConversation.id;
      }

      const response = await chatService.sendMessage(userId, chatRequest);

      const aiMessage: MessageType = {
        id: response.conversation_id + '-ai-' + Date.now(),
        role: 'assistant',
        content: response.response,
        created_at: new Date().toISOString()
      };

      setMessages(prev => {
        const newMessages = [...prev, aiMessage];
        if (response.tool_calls && response.tool_calls.length > 0) {
          newMessages.push({
            id: 'tool-' + Date.now(),
            role: 'assistant',
            content: `🔧 Executed: ${response.tool_calls.map(tc => tc.name).join(', ')}`,
            created_at: new Date().toISOString()
          });
        }
        return newMessages;
      });

      if (response.conversation_id && (!currentConversation || response.conversation_id !== currentConversation.id)) {
        setCurrentConversation({
          id: response.conversation_id,
          title: "New Chat",
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        });
      }
    } catch (err) {
      setError('Connection failed. Please try again.'); // error is now read!
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className={`fixed bottom-6 right-6 z-50 transition-all duration-500 ease-in-out ${isVisible ? 'translate-y-0 opacity-100' : 'translate-y-20 opacity-0 pointer-events-none'}`}>
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 40, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 40, scale: 0.95 }}
            className={`w-[300px] sm:w-[380px] flex flex-col bg-white dark:bg-slate-900 rounded-3xl shadow-2xl border border-gray-200 dark:border-slate-800 overflow-hidden mb-4 transition-all duration-300 ${minimized ? 'h-[72px]' : 'h-[450px] sm:h-[500px]'}`}
          >

            {/* Premium Header */}
            <div className="bg-blue-600 dark:bg-blue-700 p-4 flex justify-between items-center shadow-md relative z-10">
              <div className="flex items-center space-x-3">
                <div className="bg-white/20 p-2 rounded-xl backdrop-blur-md">
                  <Bot className="h-5 w-5 text-white" />
                </div>
                <div>
                  <h3 className="text-white font-bold text-sm">AI Assistant</h3>
                  <div className="flex items-center space-x-1">
                    <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></span>
                    <span className="text-[10px] text-blue-100 font-medium">ONLINE</span>
                  </div>
                </div>
              </div>
              <div className="flex items-center space-x-1">
                <button onClick={() => setMinimized(!minimized)} className="p-2 rounded-lg hover:bg-white/10 text-white transition-colors">
                  {minimized ? <Maximize2 className="h-4 w-4" /> : <Minus className="h-4 w-4" />}
                </button>
                <button onClick={() => setIsOpen(false)} className="p-2 rounded-lg hover:bg-white/10 text-white transition-colors">
                  <X className="h-4 w-4" />
                </button>
              </div>
            </div>

            {/* Chat Content */}
            {!minimized && (
              <>
                <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50 dark:bg-slate-950/50">
                  {messages.map((message) => (
                    <div key={message.id} className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                      <div className={`max-w-[85%] rounded-2xl px-4 py-3 ${
                        message.role === 'user' 
                          ? 'bg-blue-600 text-white rounded-tr-none shadow-blue-500/10 shadow-lg' 
                          : 'bg-white dark:bg-slate-800 text-slate-800 dark:text-slate-100 border border-gray-100 dark:border-slate-700 rounded-tl-none shadow-sm'
                      }`}>
                        <div className="text-[14px] leading-relaxed whitespace-pre-wrap">{message.content}</div>
                        <div className={`text-[10px] mt-2 opacity-50 ${message.role === 'user' ? 'text-blue-50' : ''}`}>
                          {new Date(message.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </div>
                      </div>
                    </div>
                  ))}

                  {/* Loading State */}
                  {isLoading && (
                    <div className="flex justify-start">
                      <div className="bg-white dark:bg-slate-800 rounded-2xl rounded-tl-none px-4 py-4 shadow-sm border border-gray-100 dark:border-slate-700">
                        <div className="flex space-x-1.5">
                          <div className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
                          <div className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
                          <div className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce"></div>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Fix: Error is now used here! */}
                  {error && (
                    <div className="flex justify-center animate-in fade-in zoom-in">
                      <div className="flex items-center space-x-2 bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 px-3 py-2 rounded-xl border border-red-100 dark:border-red-900/30 text-xs font-medium">
                        <AlertCircle className="h-4 w-4" />
                        <span>{error}</span>
                      </div>
                    </div>
                  )}
                </div>

                {/* Input Section */}
                <div className="p-4 bg-white dark:bg-slate-900 border-t border-gray-100 dark:border-slate-800">
                  <div className="relative flex items-center space-x-2">
                    <textarea
                      value={inputValue}
                      onChange={(e) => setInputValue(e.target.value)}
                      onKeyDown={handleKeyPress}
                      placeholder="Ask me anything..."
                      className="flex-1 bg-gray-100 dark:bg-slate-800 text-slate-900 dark:text-slate-100 text-sm rounded-2xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500/50 resize-none min-h-[46px] max-h-32 transition-all"
                      rows={1}
                      disabled={isLoading}
                    />
                    <button
                      onClick={handleSendMessage}
                      disabled={!inputValue.trim() || isLoading}
                      className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-200 dark:disabled:bg-slate-800 text-white p-3 rounded-xl transition-all active:scale-95 shadow-md shadow-blue-500/20"
                    >
                      <Send className="h-5 w-5" />
                    </button>
                  </div>
                </div>
              </>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Floating Action Button */}
      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.9 }}
        onClick={() => {
          setIsOpen(!isOpen);
          if (minimized) setMinimized(false);
        }}
        className={`w-14 h-14 rounded-2xl shadow-2xl flex items-center justify-center transition-all duration-300 ${
          isOpen 
          ? 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300' 
          : 'bg-blue-600 text-white hover:bg-blue-700'
        }`}
      >
        {isOpen ? <X className="h-7 w-7" /> : <MessageCircle className="h-7 w-7" />}
      </motion.button>
    </div>
  );
};

export default FloatingChatWidget;
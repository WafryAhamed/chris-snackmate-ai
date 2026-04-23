import React, { useCallback, useState, useEffect } from 'react';
import { Toaster } from 'sonner';
import { toast } from 'sonner';
import { AnimatedBackground } from '../components/AnimatedBackground';
import { ChatHeader } from '../components/ChatHeader';
import { QuickPanels } from '../components/QuickPanels';
import { MessageList } from '../components/MessageList';
import { SuggestionChips } from '../components/SuggestionChips';
import { ChatInput } from '../components/ChatInput';
import { CartDrawer } from '../components/CartDrawer';
import { Message, Product } from '../types';
import { streamChat } from '../api/chat';
import { getHistory } from '../api/history';

const SESSION_STORAGE_KEY = 'snackmate_session_id';

export function Chat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isCartOpen, setIsCartOpen] = useState(false);
  const [isLoadingHistory, setIsLoadingHistory] = useState(true);

  // Load session and chat history on mount
  useEffect(() => {
    const initializeChat = async () => {
      try {
        // Check for existing session
        const savedSessionId = localStorage.getItem(SESSION_STORAGE_KEY);

        if (savedSessionId) {
          setSessionId(savedSessionId);
          // Load conversation history
          try {
            const historyMessages = await getHistory(savedSessionId);
            setMessages(historyMessages);
          } catch (err) {
            console.error('Failed to load history:', err);
            setMessages([]);
          }
        } else {
          // New session, sessionId will be set when we receive first response
          setMessages([]);
        }
      } catch (err) {
        console.error('Failed to initialize chat:', err);
        setMessages([]);
      } finally {
        setIsLoadingHistory(false);
      }
    };

    initializeChat();
  }, []);

  const handleSend = useCallback(
    async (text: string) => {
      const userMsg: Message = {
        id: `u-${Date.now()}`,
        role: 'user',
        text,
        timestamp: Date.now()
      };

      setMessages((prev) => [...prev, userMsg]);
      setIsTyping(true);

      try {
        let currentSessionId = sessionId;

        // Create bot message placeholder
        const botMsgId = `b-${Date.now()}`;
        const botMsg: Message = {
          id: botMsgId,
          role: 'bot',
          text: '',
          timestamp: Date.now(),
          products: []
        };

        setMessages((prev) => [...prev, botMsg]);

        // Stream response from API
        let fullResponse = '';
        let receivedProducts: Product[] = [];

        for await (const chunk of streamChat(text, currentSessionId || undefined)) {
          if (chunk.error) {
            console.error('Chat error:', chunk.error);
            toast.error('Failed to get response');
            break;
          }

          // Store session ID if received
          if (chunk.sessionId && !currentSessionId) {
            currentSessionId = chunk.sessionId;
            setSessionId(currentSessionId);
            localStorage.setItem(SESSION_STORAGE_KEY, currentSessionId);
          }

          // Accumulate response text
          if (chunk.chunk) {
            fullResponse += chunk.chunk;
            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === botMsgId ? { ...msg, text: fullResponse } : msg
              )
            );
          }

          // Handle products
          if (chunk.products && chunk.products.length > 0) {
            receivedProducts = chunk.products;
            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === botMsgId ? { ...msg, products: chunk.products } : msg
              )
            );
          }

          // Mark as done
          if (chunk.done) {
            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === botMsgId
                  ? { ...msg, text: fullResponse, products: receivedProducts }
                  : msg
              )
            );
          }
        }
      } catch (err) {
        console.error('Failed to send message:', err);
        toast.error(
          err instanceof Error ? err.message : 'Failed to send message'
        );
      } finally {
        setIsTyping(false);
      }
    },
    [sessionId]
  );

  return (
    <div className="app-bg relative min-h-screen w-full flex flex-col overflow-hidden">
      <AnimatedBackground />

      <div className="relative z-10 flex flex-col flex-1 min-h-screen">
        <ChatHeader onCartClick={() => setIsCartOpen(true)} />
        <QuickPanels />

        <main className="flex-1 flex flex-col max-w-6xl w-full mx-auto px-4 md:px-6 pb-4 min-h-0">
          <div className="glass-strong rounded-3xl flex-1 flex flex-col overflow-hidden glow-red-soft min-h-[60vh]">
            {isLoadingHistory ? (
              <div className="flex-1 flex items-center justify-center">
                <div className="text-white/60">Loading chat...</div>
              </div>
            ) : (
              <>
                <MessageList messages={messages} isTyping={isTyping} />

                <div className="border-t border-white/5 bg-black/20 pt-3">
                  <SuggestionChips onSelect={handleSend} />
                  <div className="px-4 md:px-6 pb-4 pt-1">
                    <ChatInput onSend={handleSend} disabled={isTyping} />
                  </div>
                </div>
              </>
            )}
          </div>
        </main>
      </div>

      {/* Cart Drawer */}
      <CartDrawer
        isOpen={isCartOpen}
        onClose={() => setIsCartOpen(false)}
        sessionId={sessionId}
      />

      <Toaster
        theme="dark"
        position="bottom-right"
        toastOptions={{
          style: {
            background: 'rgba(20, 10, 10, 0.85)',
            border: '1px solid rgba(255, 59, 59, 0.3)',
            backdropFilter: 'blur(20px)',
            color: '#fff'
          }
        }}
      />
    </div>
  );
}
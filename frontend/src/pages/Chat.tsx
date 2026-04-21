import React, { useCallback, useState } from 'react';
import { Toaster } from 'sonner';
import { AnimatedBackground } from '../components/AnimatedBackground';
import { ChatHeader } from '../components/ChatHeader';
import { QuickPanels } from '../components/QuickPanels';
import { MessageList } from '../components/MessageList';
import { SuggestionChips } from '../components/SuggestionChips';
import { ChatInput } from '../components/ChatInput';
import { Message } from '../types';
import { INITIAL_MESSAGES, getReply } from '../data/mockReplies';
export function Chat() {
  const [messages, setMessages] = useState<Message[]>(INITIAL_MESSAGES);
  const [isTyping, setIsTyping] = useState(false);
  const handleSend = useCallback((text: string) => {
    const userMsg: Message = {
      id: `u-${Date.now()}`,
      role: 'user',
      text,
      timestamp: Date.now()
    };
    setMessages((prev) => [...prev, userMsg]);
    setIsTyping(true);
    window.setTimeout(() => {
      const reply = getReply(text);
      const botMsg: Message = {
        id: `b-${Date.now()}`,
        role: 'bot',
        text: reply.text,
        products: reply.products,
        followUp: reply.followUp,
        timestamp: Date.now()
      };
      setMessages((prev) => [...prev, botMsg]);
      setIsTyping(false);
    }, 850);
  }, []);
  return (
    <div className="app-bg relative min-h-screen w-full flex flex-col overflow-hidden">
      <AnimatedBackground />

      <div className="relative z-10 flex flex-col flex-1 min-h-screen">
        <ChatHeader />
        <QuickPanels />

        <main className="flex-1 flex flex-col max-w-6xl w-full mx-auto px-4 md:px-6 pb-4 min-h-0">
          <div className="glass-strong rounded-3xl flex-1 flex flex-col overflow-hidden glow-red-soft min-h-[60vh]">
            <MessageList messages={messages} isTyping={isTyping} />

            <div className="border-t border-white/5 bg-black/20 pt-3">
              <SuggestionChips onSelect={handleSend} />
              <div className="px-4 md:px-6 pb-4 pt-1">
                <ChatInput onSend={handleSend} disabled={isTyping} />
              </div>
            </div>
          </div>
        </main>
      </div>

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
        }} />
      
    </div>);

}
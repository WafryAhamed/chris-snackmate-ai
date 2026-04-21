import React, { useEffect, useRef } from 'react';
import { AnimatePresence } from 'framer-motion';
import { Message } from '../types';
import { MessageBubble } from './MessageBubble';
import { TypingIndicator } from './TypingIndicator';
interface Props {
  messages: Message[];
  isTyping: boolean;
}
export function MessageList({ messages, isTyping }: Props) {
  const endRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    endRef.current?.scrollIntoView({
      behavior: 'smooth'
    });
  }, [messages, isTyping]);
  return (
    <div className="flex-1 overflow-y-auto scrollbar-thin px-4 md:px-6 py-6">
      <div className="flex flex-col gap-5 max-w-3xl mx-auto">
        <AnimatePresence initial={false}>
          {messages.map((m) =>
          <MessageBubble key={m.id} message={m} />
          )}
          {isTyping && <TypingIndicator key="typing" />}
        </AnimatePresence>
        <div ref={endRef} />
      </div>
    </div>);

}
import React from 'react';
import { motion } from 'framer-motion';
import { Message } from '../types';
import { ProductCard } from './ProductCard';
export function MessageBubble({ message }: {message: Message;}) {
  const isUser = message.role === 'user';
  return (
    <motion.div
      initial={{
        opacity: 0,
        y: 10
      }}
      animate={{
        opacity: 1,
        y: 0
      }}
      transition={{
        duration: 0.3,
        ease: 'easeOut'
      }}
      className={`flex items-end gap-2 ${isUser ? 'justify-end' : 'justify-start'}`}>
      
      {!isUser &&
      <div className="w-8 h-8 rounded-full red-gradient flex items-center justify-center text-base shrink-0 glow-red-soft">
          🍔
        </div>
      }

      <div
        className={`max-w-[82%] md:max-w-[70%] flex flex-col gap-2 ${isUser ? 'items-end' : 'items-start'}`}>
        
        {!isUser &&
        <span className="text-[11px] text-white/50 pl-1">Chris</span>
        }

        <div
          className={
          isUser ?
          'red-gradient text-white rounded-2xl rounded-br-sm px-4 py-2.5 text-sm leading-relaxed shadow-lg shadow-red-900/30' :
          'glass rounded-2xl rounded-bl-sm px-4 py-2.5 text-sm leading-relaxed text-white/90'
          }>
          
          {message.text}
        </div>

        {message.products && message.products.length > 0 &&
        <div className="w-full flex flex-col gap-2 mt-1">
            {message.products.map((p) =>
          <ProductCard key={p.id} product={p} />
          )}
          </div>
        }

        {message.followUp && !isUser &&
        <div className="glass rounded-2xl px-3 py-2 text-xs text-white/75 mt-1 border-red-500/20">
            {message.followUp}
          </div>
        }
      </div>

      {isUser &&
      <div className="w-8 h-8 rounded-full bg-white/10 border border-white/15 flex items-center justify-center text-xs shrink-0">
          🙂
        </div>
      }
    </motion.div>);

}
import React from 'react';
import { motion } from 'framer-motion';
export function TypingIndicator() {
  return (
    <motion.div
      initial={{
        opacity: 0,
        y: 6
      }}
      animate={{
        opacity: 1,
        y: 0
      }}
      exit={{
        opacity: 0
      }}
      className="flex items-end gap-2">
      
      <div className="w-8 h-8 rounded-full red-gradient flex items-center justify-center text-base shrink-0 glow-red-soft">
        🍔
      </div>
      <div className="glass rounded-2xl rounded-bl-sm px-4 py-3 flex items-center gap-1.5 glow-red-soft">
        <span className="typing-dot w-1.5 h-1.5 rounded-full bg-red-400" />
        <span className="typing-dot w-1.5 h-1.5 rounded-full bg-red-400" />
        <span className="typing-dot w-1.5 h-1.5 rounded-full bg-red-400" />
        <span className="text-xs text-white/60 ml-2">Chris is thinking…</span>
      </div>
    </motion.div>);

}
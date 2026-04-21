import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Camera, Mic, Send } from 'lucide-react';
interface Props {
  onSend: (text: string) => void;
  disabled?: boolean;
}
export function ChatInput({ onSend, disabled }: Props) {
  const [value, setValue] = useState('');
  const submit = (e?: React.FormEvent) => {
    e?.preventDefault();
    const v = value.trim();
    if (!v || disabled) return;
    onSend(v);
    setValue('');
  };
  return (
    <form
      onSubmit={submit}
      className="focus-glow glass rounded-full flex items-center gap-2 px-3 py-2 max-w-3xl mx-auto w-full transition-shadow">
      
      <button
        type="button"
        title="Upload food image"
        className="w-9 h-9 rounded-full flex items-center justify-center text-white/70 hover:text-white hover:bg-white/5 transition-colors">
        
        <Camera className="w-4 h-4" />
      </button>
      <button
        type="button"
        title="Voice"
        className="w-9 h-9 rounded-full flex items-center justify-center text-white/70 hover:text-white hover:bg-white/5 transition-colors">
        
        <Mic className="w-4 h-4" />
      </button>

      <input
        value={value}
        onChange={(e) => setValue(e.target.value)}
        placeholder="Ask Chris about food..."
        className="flex-1 bg-transparent outline-none text-sm text-white placeholder:text-white/40 px-2" />
      

      <motion.button
        type="submit"
        disabled={disabled || !value.trim()}
        whileHover={{
          scale: 1.05
        }}
        whileTap={{
          scale: 0.95
        }}
        className="w-10 h-10 rounded-full red-gradient flex items-center justify-center text-white glow-red-soft disabled:opacity-40 disabled:cursor-not-allowed hover:glow-red transition-shadow">
        
        <Send className="w-4 h-4" />
      </motion.button>
    </form>);

}
import React from 'react';
import { motion } from 'framer-motion';
import { TrendingUp, Tag, Sparkles, ShoppingCart } from 'lucide-react';
import { useCart } from '../store/cartStore';

interface ChatHeaderProps {
  onCartClick?: () => void;
}

export function ChatHeader({ onCartClick }: ChatHeaderProps) {
  const { items } = useCart();
  const itemCount = items.reduce((sum, item) => sum + item.quantity, 0);

  return (
    <header className="relative z-10 w-full">
      <div className="max-w-6xl mx-auto px-4 md:px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <motion.div
            initial={{
              scale: 0.8,
              opacity: 0
            }}
            animate={{
              scale: 1,
              opacity: 1
            }}
            className="relative w-10 h-10 rounded-xl red-gradient flex items-center justify-center glow-red-soft"
          >
            <svg viewBox="0 0 24 24" className="w-5 h-5 text-white">
              <polygon points="12,3 22,20 2,20" fill="currentColor" />
            </svg>
          </motion.div>
          <div className="flex flex-col">
            <span className="font-display text-lg font-semibold tracking-tight">
              Snack<span className="text-red-gradient">Mate</span>
            </span>
            <div className="flex items-center gap-2 text-xs text-white/60">
              <span className="relative w-1.5 h-1.5 rounded-full bg-green-400 online-dot" />
              <span>Chris · AI food assistant</span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2 md:gap-4">
          <div className="hidden md:flex items-center gap-2">
            <HeaderChip
              icon={<TrendingUp className="w-3.5 h-3.5" />}
              label="Trending"
            />

            <HeaderChip icon={<Tag className="w-3.5 h-3.5" />} label="Deals" />
            <HeaderChip
              icon={<Sparkles className="w-3.5 h-3.5" />}
              label="For You"
            />
          </div>

          {/* Cart Button */}
          <motion.button
            whileHover={{ y: -1 }}
            whileTap={{ scale: 0.97 }}
            onClick={onCartClick}
            className="relative glass rounded-full p-2 text-white/80 hover:text-white transition-colors hover:glow-red-soft"
          >
            <ShoppingCart className="w-5 h-5" />
            {itemCount > 0 && (
              <motion.span
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                className="absolute -top-1 -right-1 bg-red-500 text-white text-xs font-bold rounded-full w-5 h-5 flex items-center justify-center"
              >
                {itemCount}
              </motion.span>
            )}
          </motion.button>
        </div>
      </div>
    </header>
  );
}

function HeaderChip({
  icon,
  label
}: {
  icon: React.ReactNode;
  label: string;
}) {
  return (
    <motion.button
      whileHover={{
        y: -1
      }}
      whileTap={{
        scale: 0.97
      }}
      className="glass rounded-full px-3 py-1.5 text-xs text-white/80 hover:text-white flex items-center gap-1.5 transition-shadow hover:glow-red-soft"
    >
      {icon}
      {label}
    </motion.button>
  );
}
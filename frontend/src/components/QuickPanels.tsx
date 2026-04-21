import React from 'react';
import { motion } from 'framer-motion';
import { Flame, DollarSign, Sparkles } from 'lucide-react';
const PANELS = [
{
  icon: Flame,
  title: 'Trending Foods',
  subtitle: '🔥 Hottest picks today',
  accent: 'from-red-500 to-orange-500'
},
{
  icon: DollarSign,
  title: "Today's Deals",
  subtitle: '💸 Up to 40% off',
  accent: 'from-orange-500 to-red-600'
},
{
  icon: Sparkles,
  title: 'Recommended',
  subtitle: '🤖 Picked for you',
  accent: 'from-red-600 to-rose-700'
}];

export function QuickPanels() {
  return (
    <div className="relative z-10 max-w-6xl mx-auto w-full px-4 md:px-6 pb-2">
      <div className="flex gap-3 overflow-x-auto scrollbar-thin pb-1">
        {PANELS.map((p, i) => {
          const Icon = p.icon;
          return (
            <motion.button
              key={p.title}
              initial={{
                opacity: 0,
                y: 10
              }}
              animate={{
                opacity: 1,
                y: 0
              }}
              transition={{
                delay: i * 0.08
              }}
              whileHover={{
                y: -2
              }}
              whileTap={{
                scale: 0.98
              }}
              className="glass rounded-2xl px-4 py-3 min-w-[200px] flex items-center gap-3 text-left hover:glow-red transition-shadow">
              
              <div
                className={`w-9 h-9 rounded-xl bg-gradient-to-br ${p.accent} flex items-center justify-center`}>
                
                <Icon className="w-4 h-4 text-white" />
              </div>
              <div>
                <div className="text-sm font-semibold text-white">
                  {p.title}
                </div>
                <div className="text-xs text-white/55">{p.subtitle}</div>
              </div>
            </motion.button>);

        })}
      </div>
    </div>);

}
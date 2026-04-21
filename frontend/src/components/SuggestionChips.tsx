import React from 'react';
import { motion } from 'framer-motion';
import {
  Flame,
  DollarSign,
  Leaf,
  Drumstick,
  Utensils,
  AlertTriangle } from
'lucide-react';
const CHIPS = [
{
  icon: Flame,
  label: 'Spicy',
  query: 'Show me something spicy'
},
{
  icon: DollarSign,
  label: 'Cheap',
  query: 'I want something cheap'
},
{
  icon: Leaf,
  label: 'Vegan',
  query: 'Vegan options please'
},
{
  icon: Drumstick,
  label: 'High Protein',
  query: 'High protein meals'
},
{
  icon: Utensils,
  label: 'Dinner Ideas',
  query: 'Suggest dinner'
},
{
  icon: AlertTriangle,
  label: 'Allergy Check',
  query: 'Does this have nuts?'
}];

export function SuggestionChips({
  onSelect


}: {onSelect: (q: string) => void;}) {
  return (
    <div className="flex gap-2 overflow-x-auto scrollbar-thin px-4 md:px-6 pb-2">
      {CHIPS.map((c, i) => {
        const Icon = c.icon;
        return (
          <motion.button
            key={c.label}
            initial={{
              opacity: 0,
              y: 6
            }}
            animate={{
              opacity: 1,
              y: 0
            }}
            transition={{
              delay: i * 0.04
            }}
            whileHover={{
              y: -2
            }}
            whileTap={{
              scale: 0.96
            }}
            onClick={() => onSelect(c.query)}
            className="glass rounded-full px-3.5 py-1.5 text-xs text-white/85 hover:text-white flex items-center gap-1.5 whitespace-nowrap hover:glow-red transition-shadow shrink-0">
            
            <Icon className="w-3.5 h-3.5 text-red-400" />
            {c.label}
          </motion.button>);

      })}
    </div>);

}
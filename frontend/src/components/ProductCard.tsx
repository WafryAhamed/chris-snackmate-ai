import React from 'react';
import { motion } from 'framer-motion';
import { toast } from 'sonner';
import { Product } from '../types';
import { useCart } from '../store/cartStore';

export function ProductCard({ product }: { product: Product }) {
  const { addItem } = useCart();

  const handleAdd = () => {
    addItem(product);
    toast.success(`${product.name} added to cart 🛒`, {
      description: `$${product.price.toFixed(2)}`
    });
  };

  const handleView = () => {
    toast(`${product.image_emoji} ${product.name}`, {
      description: product.tags.join(' · ')
    });
  };

  return (
    <motion.div
      initial={{
        opacity: 0,
        y: 8
      }}
      animate={{
        opacity: 1,
        y: 0
      }}
      whileHover={{
        y: -2
      }}
      className="glass rounded-2xl p-3 flex gap-3 items-center hover:glow-red transition-shadow"
    >
      <div className="w-14 h-14 shrink-0 rounded-xl red-gradient flex items-center justify-center text-3xl">
        {product.image_emoji}
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="font-semibold text-sm text-white truncate">
            {product.name}
          </span>
          {product.spice_level > 0 && (
            <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-red-500/15 text-red-300 border border-red-500/30">
              {'🌶️'.repeat(product.spice_level)}
            </span>
          )}
        </div>
        <div className="flex items-center gap-2 mt-1 text-xs text-white/60">
          <span className="text-red-gradient font-semibold text-sm">
            ${product.price.toFixed(2)}
          </span>
          <span className="flex items-center gap-1">
            <span
              className={`w-1.5 h-1.5 rounded-full ${
                product.available ? 'bg-green-400' : 'bg-white/30'
              }`}
            />
            {product.available ? 'Available' : 'Sold out'}
          </span>
        </div>
        <div className="flex gap-2 mt-2">
          <button
            onClick={handleAdd}
            disabled={!product.available}
            className="red-gradient text-white text-xs font-semibold px-3 py-1.5 rounded-full hover:glow-red transition-shadow disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Add to Cart
          </button>
          <button
            onClick={handleView}
            className="text-xs text-white/80 px-3 py-1.5 rounded-full border border-white/10 hover:border-red-500/40 hover:text-white transition-colors"
          >
            View Details
          </button>
        </div>
      </div>
    </motion.div>
  );
}
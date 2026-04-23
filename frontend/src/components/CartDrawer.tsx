import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Trash2, Plus, Minus, X } from 'lucide-react';
import { useCart } from '../store/cartStore';
import { toast } from 'sonner';
import { API_BASE } from '../api/config';

interface CartDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  sessionId: string | null;
}

export function CartDrawer({ isOpen, onClose, sessionId }: CartDrawerProps) {
  const { items, removeItem, updateQuantity, clearCart, total } = useCart();
  const [isLoading, setIsLoading] = useState(false);

  const handlePlaceOrder = async () => {
    if (!sessionId) {
      toast.error('No session found. Please start chatting first.');
      return;
    }

    if (items.length === 0) {
      toast.error('Your cart is empty');
      return;
    }

    setIsLoading(true);
    try {
      const response = await fetch(`${API_BASE}/api/orders`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          session_id: sessionId,
          items: items.map((item) => ({
            product_id: item.id,
            quantity: item.quantity,
          })),
        }),
      });

      if (!response.ok) {
        throw new Error(`Order failed: ${response.statusText}`);
      }

      const orderResponse = await response.json();
      toast.success(`Order placed! Order ID: ${orderResponse.id}`);
      clearCart();
      onClose();
    } catch (err) {
      console.error('Failed to place order:', err);
      toast.error(err instanceof Error ? err.message : 'Failed to place order');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-black/50 z-40"
          />

          {/* Drawer */}
          <motion.div
            initial={{ x: '100%' }}
            animate={{ x: 0 }}
            exit={{ x: '100%' }}
            transition={{ type: 'spring', damping: 20 }}
            className="fixed right-0 top-0 h-full w-full max-w-sm bg-gray-900 text-white shadow-lg z-50 flex flex-col"
          >
            {/* Header */}
            <div className="flex items-center justify-between p-6 border-b border-gray-800">
              <h2 className="text-xl font-bold">Your Cart</h2>
              <button
                onClick={onClose}
                className="p-1 hover:bg-gray-800 rounded-lg transition"
              >
                <X size={20} />
              </button>
            </div>

            {/* Items */}
            <div className="flex-1 overflow-y-auto p-4">
              {items.length === 0 ? (
                <div className="flex items-center justify-center h-full text-gray-400">
                  <p>Your cart is empty</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {items.map((item) => (
                    <div
                      key={item.id}
                      className="bg-gray-800 rounded-lg p-4 flex items-start gap-4"
                    >
                      {/* Emoji */}
                      <div className="text-4xl flex-shrink-0">{item.image_emoji}</div>

                      {/* Details */}
                      <div className="flex-1 min-w-0">
                        <h3 className="font-semibold text-white truncate">
                          {item.name}
                        </h3>
                        <p className="text-orange-400 font-bold">
                          ${item.price.toFixed(2)}
                        </p>

                        {/* Quantity Controls */}
                        <div className="flex items-center gap-2 mt-3">
                          <button
                            onClick={() =>
                              updateQuantity(item.id, item.quantity - 1)
                            }
                            className="p-1 hover:bg-gray-700 rounded transition"
                          >
                            <Minus size={16} className="text-gray-300" />
                          </button>

                          <span className="text-sm font-semibold w-6 text-center">
                            {item.quantity}
                          </span>

                          <button
                            onClick={() =>
                              updateQuantity(item.id, item.quantity + 1)
                            }
                            className="p-1 hover:bg-gray-700 rounded transition"
                          >
                            <Plus size={16} className="text-gray-300" />
                          </button>
                        </div>
                      </div>

                      {/* Delete Button */}
                      <button
                        onClick={() => removeItem(item.id)}
                        className="p-1 hover:bg-red-900/30 rounded transition flex-shrink-0"
                      >
                        <Trash2 size={18} className="text-red-400" />
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Footer */}
            {items.length > 0 && (
              <div className="border-t border-gray-800 p-6 space-y-4">
                {/* Subtotals */}
                <div className="space-y-2">
                  <div className="flex justify-between text-gray-300">
                    <span>Subtotal</span>
                    <span>${total.toFixed(2)}</span>
                  </div>
                  <div className="flex justify-between text-orange-400 font-bold text-lg">
                    <span>Total</span>
                    <span>${total.toFixed(2)}</span>
                  </div>
                </div>

                {/* Order Button */}
                <button
                  onClick={handlePlaceOrder}
                  disabled={isLoading || items.length === 0}
                  className="w-full bg-orange-500 hover:bg-orange-600 disabled:opacity-50 disabled:cursor-not-allowed text-white font-bold py-3 rounded-lg transition"
                >
                  {isLoading ? 'Placing Order...' : 'Place Order'}
                </button>

                {/* Continue Shopping */}
                <button
                  onClick={onClose}
                  className="w-full border border-gray-600 hover:bg-gray-800 text-white py-2 rounded-lg transition"
                >
                  Continue Shopping
                </button>
              </div>
            )}
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}

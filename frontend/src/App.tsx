import React from 'react';
import { Chat } from './pages/Chat';
import { CartProvider } from './store/cartStore';

export function App() {
  return (
    <CartProvider>
      <Chat />
    </CartProvider>
  );
}
export type SpiceLevel = 0 | 1 | 2 | 3;

export interface Product {
  id: string;
  name: string;
  emoji: string;
  price: number;
  spice: SpiceLevel;
  tags: string[];
  available: boolean;
  description?: string;
}

export interface Message {
  id: string;
  role: 'user' | 'bot';
  text: string;
  products?: Product[];
  followUp?: string;
  timestamp: number;
}
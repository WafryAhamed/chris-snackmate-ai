export type SpiceLevel = 0 | 1 | 2 | 3;

export interface Product {
  id: number;
  name: string;
  description: string;
  price: number;
  spice_level: SpiceLevel;
  tags: string[];
  image_emoji: string;
  available: boolean;
}

export interface CartItem extends Product {
  quantity: number;
}

export interface Message {
  id: string;
  role: 'user' | 'bot';
  text: string;
  products?: Product[];
  followUp?: string;
  timestamp: number;
}
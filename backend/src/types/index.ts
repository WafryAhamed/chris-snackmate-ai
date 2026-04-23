/**
 * Types directory
 * 
 * TypeScript type definitions and interfaces for your application.
 * Organize by domain:
 * - Product types
 * - Conversation/Chat types
 * - Order types
 * - Session types
 */

export interface Product {
  id: number;
  name: string;
  description: string;
  price: number;
  spice_level: number; // 0-3
  tags: string[];
  image_emoji?: string;
  available: boolean;
  created_at: Date;
}

export interface ProductEmbedding {
  id: number;
  product_id: number;
  embedding: number[];
  model_name: string;
  created_at: Date;
}

export interface Session {
  id: number;
  token: string;
  created_at: Date;
  expires_at: Date;
}

export interface Conversation {
  id: number;
  session_id: number;
  role: 'user' | 'assistant';
  content: string;
  created_at: Date;
}

export interface Order {
  id: number;
  session_id: number;
  items: any;
  total: number;
  status: string;
  created_at: Date;
}

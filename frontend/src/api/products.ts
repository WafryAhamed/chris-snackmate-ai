/**
 * Products API - Fetch product catalog
 */

import { API_BASE } from './config';
import { Product } from '../types';

export interface ProductFilters {
  max_price?: number;
  spice_level?: number;
  tags?: string;
  search?: string;
}

export interface ProductResponse {
  id: number;
  name: string;
  description: string;
  price: number;
  spice_level: number;
  tags: string[];
  image_emoji: string;
  available: boolean;
  created_at: string;
}

/**
 * Fetch products from the backend
 *
 * @param filters - Optional query filters
 * @returns Array of products
 */
export async function getProducts(filters?: ProductFilters): Promise<Product[]> {
  const params = new URLSearchParams();

  if (filters?.max_price !== undefined) {
    params.append('max_price', filters.max_price.toString());
  }
  if (filters?.spice_level !== undefined) {
    params.append('spice_level', filters.spice_level.toString());
  }
  if (filters?.tags) {
    params.append('tags', filters.tags);
  }
  if (filters?.search) {
    params.append('search', filters.search);
  }

  const url = `${API_BASE}/api/products${params.toString() ? '?' + params.toString() : ''}`;

  const response = await fetch(url);

  if (!response.ok) {
    throw new Error(`Failed to fetch products: ${response.statusText}`);
  }

  const apiProducts: ProductResponse[] = await response.json();

  // Map API response to frontend Product type
  return apiProducts.map(p => ({
    id: p.id,
    name: p.name,
    description: p.description,
    price: p.price,
    spice_level: (p.spice_level as 0 | 1 | 2 | 3) || 0,
    tags: p.tags,
    image_emoji: p.image_emoji || '🍽️',
    available: p.available
  }));
}

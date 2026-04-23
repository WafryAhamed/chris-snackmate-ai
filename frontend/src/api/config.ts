/**
 * API Configuration
 * Loads API base URL from environment or defaults to localhost
 */

export const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * History API - Fetch conversation history
 */

import { API_BASE } from './config';
import { Message } from '../types';

export interface ConversationMessage {
  role: 'user' | 'assistant';
  content: string;
  created_at: string;
}

export interface HistoryResponse {
  session_id: string;
  messages: ConversationMessage[];
  count: number;
}

/**
 * Fetch conversation history for a session
 *
 * @param sessionId - Session UUID token
 * @returns Array of messages and session info
 */
export async function getHistory(sessionId: string): Promise<Message[]> {
  const response = await fetch(`${API_BASE}/api/chat/history/${sessionId}`);

  if (!response.ok) {
    throw new Error(`Failed to fetch history: ${response.statusText}`);
  }

  const data: HistoryResponse = await response.json();

  // Map API response to frontend Message type
  return data.messages.map((msg, idx) => ({
    id: `${msg.role}-${idx}`,
    role: msg.role === 'assistant' ? 'bot' : 'user',
    text: msg.content,
    timestamp: new Date(msg.created_at).getTime()
  }));
}

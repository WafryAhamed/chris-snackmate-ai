/**
 * Chat API - Streaming chat with Server-Sent Events (SSE)
 */

import { API_BASE } from './config';

export interface StreamChunk {
  chunk?: string;
  done?: boolean;
  sessionId?: string;
  products?: any[];
  error?: string;
}

/**
 * Stream chat response from the backend via SSE
 * Yields chunks as they arrive for real-time UI updates
 *
 * @param message - User message
 * @param sessionId - Optional existing session ID
 * @returns Async generator yielding stream chunks
 */
export async function* streamChat(
  message: string,
  sessionId: string | null | undefined
): AsyncGenerator<StreamChunk> {
  const body: any = { message };
  if (sessionId) {
    body.session_id = sessionId;
  }
  
  const response = await fetch(`${API_BASE}/api/chat/send`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(body)
  });
  });

  if (!response.ok) {
    throw new Error(`Chat request failed: ${response.statusText}`);
  }

  const reader = response.body?.getReader();
  if (!reader) {
    throw new Error('Response body is not readable');
  }

  const decoder = new TextDecoder();
  let buffer = '';

  try {
    while (true) {
      const { done, value } = await reader.read();

      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      // Process complete lines
      const lines = buffer.split('\n');
      buffer = lines[lines.length - 1]; // Keep incomplete line in buffer

      for (let i = 0; i < lines.length - 1; i++) {
        const line = lines[i].trim();

        // SSE format: "data: {...}"
        if (line.startsWith('data: ')) {
          const jsonStr = line.slice(6); // Remove "data: " prefix
          try {
            const chunk: StreamChunk = JSON.parse(jsonStr);
            yield chunk;
          } catch (e) {
            console.error('Failed to parse SSE chunk:', jsonStr, e);
          }
        }
      }
    }

    // Process any remaining buffer
    if (buffer.trim().startsWith('data: ')) {
      const jsonStr = buffer.trim().slice(6);
      try {
        const chunk: StreamChunk = JSON.parse(jsonStr);
        yield chunk;
      } catch (e) {
        console.error('Failed to parse final SSE chunk:', jsonStr, e);
      }
    }
  } finally {
    reader.releaseLock();
  }
}

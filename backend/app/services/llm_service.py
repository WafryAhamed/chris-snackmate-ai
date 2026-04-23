"""LLM service for chat using either Ollama (local) or Groq (cloud)."""

import httpx
import json
import logging
from typing import List, Dict, AsyncGenerator
from app.config import Settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for communicating with LLM providers (Ollama or Groq)."""
    
    def __init__(self, settings: Settings):
        """
        Initialize LLM service with provider configuration.
        
        Args:
            settings: Application settings with LLM configuration
        """
        self.use_groq = settings.USE_GROQ
        self.ollama_url = settings.OLLAMA_BASE_URL
        self.ollama_model = settings.OLLAMA_MODEL
        self.groq_api_key = settings.GROQ_API_KEY
        self.groq_model = settings.GROQ_MODEL
        
        provider = "Groq" if self.use_groq else "Ollama"
        model = self.groq_model if self.use_groq else self.ollama_model
        print(f"✓ LLM Service initialized: {provider} ({model})")
    
    async def chat(self, messages: List[Dict[str, str]], stream: bool = False) -> str:
        """
        Send messages to LLM and get a response.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            stream: Whether to stream the response (unused in non-streaming version)
            
        Returns:
            The LLM's response text
        """
        if self.use_groq:
            return await self._groq_chat(messages)
        else:
            return await self._ollama_chat(messages)
    
    async def _ollama_chat(self, messages: List[Dict[str, str]]) -> str:
        """
        Chat with Ollama (local LLM).
        
        Args:
            messages: List of message dicts
            
        Returns:
            The LLM's response text
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                payload = {
                    "model": self.ollama_model,
                    "messages": messages,
                    "stream": False
                }
                
                response = await client.post(
                    f"{self.ollama_url}/api/chat",
                    json=payload
                )
                response.raise_for_status()
                
                data = response.json()
                content = data.get("message", {}).get("content", "")
                
                if not content:
                    logger.warning("Empty response from Ollama")
                    return "I'm unable to respond right now. Please try again."
                
                return content
        
        except httpx.ConnectError:
            logger.error(f"Failed to connect to Ollama at {self.ollama_url}")
            return "I'm unable to connect to the local AI service. Please ensure Ollama is running."
        except httpx.HTTPError as e:
            logger.error(f"Ollama HTTP error: {e}")
            return "I encountered an error while processing your request."
        except Exception as e:
            logger.error(f"Ollama error: {e}")
            return "An unexpected error occurred."
    
    async def _groq_chat(self, messages: List[Dict[str, str]]) -> str:
        """
        Chat with Groq (cloud LLM).
        
        Args:
            messages: List of message dicts
            
        Returns:
            The LLM's response text
        """
        try:
            if not self.groq_api_key:
                logger.error("Groq API key not configured")
                return "Groq API key is not configured. Please set GROQ_API_KEY in .env"
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                headers = {
                    "Authorization": f"Bearer {self.groq_api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "model": self.groq_model,
                    "messages": messages,
                    "stream": False,
                    "max_tokens": 1024
                }
                
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    json=payload,
                    headers=headers
                )
                response.raise_for_status()
                
                data = response.json()
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                if not content:
                    logger.warning("Empty response from Groq")
                    return "I'm unable to respond right now. Please try again."
                
                return content
        
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                logger.error("Invalid Groq API key")
                return "Groq authentication failed. Please check your API key."
            logger.error(f"Groq HTTP error: {e}")
            return "I encountered an error while processing your request."
        except httpx.ConnectError:
            logger.error("Failed to connect to Groq API")
            return "I'm unable to connect to the AI service. Please check your internet connection."
        except Exception as e:
            logger.error(f"Groq error: {e}")
            return "An unexpected error occurred."
    
    async def chat_stream(self, messages: List[Dict[str, str]]) -> AsyncGenerator[str, None]:
        """
        Stream chat responses from LLM.
        
        Args:
            messages: List of message dicts
            
        Yields:
            Text chunks from the LLM response
        """
        if self.use_groq:
            async for chunk in self._groq_chat_stream(messages):
                yield chunk
        else:
            async for chunk in self._ollama_chat_stream(messages):
                yield chunk
    
    async def _ollama_chat_stream(self, messages: List[Dict[str, str]]) -> AsyncGenerator[str, None]:
        """
        Stream response from Ollama (JSON lines format).
        
        Args:
            messages: List of message dicts
            
        Yields:
            Text chunks from the response
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                payload = {
                    "model": self.ollama_model,
                    "messages": messages,
                    "stream": True
                }
                
                async with client.stream(
                    "POST",
                    f"{self.ollama_url}/api/chat",
                    json=payload
                ) as response:
                    response.raise_for_status()
                    
                    async for line in response.aiter_lines():
                        if line:
                            try:
                                data = json.loads(line)
                                content = data.get("message", {}).get("content", "")
                                if content:
                                    yield content
                            except json.JSONDecodeError:
                                logger.warning(f"Failed to parse JSON from Ollama: {line}")
                                continue
        
        except Exception as e:
            logger.error(f"Ollama streaming error: {e}")
            yield f"Error: {str(e)}"
    
    async def _groq_chat_stream(self, messages: List[Dict[str, str]]) -> AsyncGenerator[str, None]:
        """
        Stream response from Groq (SSE format).
        
        Args:
            messages: List of message dicts
            
        Yields:
            Text chunks from the response
        """
        try:
            if not self.groq_api_key:
                logger.error("Groq API key not configured")
                yield "Groq API key is not configured."
                return
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                headers = {
                    "Authorization": f"Bearer {self.groq_api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "model": self.groq_model,
                    "messages": messages,
                    "stream": True,
                    "max_tokens": 1024
                }
                
                async with client.stream(
                    "POST",
                    "https://api.groq.com/openai/v1/chat/completions",
                    json=payload,
                    headers=headers
                ) as response:
                    response.raise_for_status()
                    
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]  # Remove "data: " prefix
                            
                            if data_str == "[DONE]":
                                break
                            
                            try:
                                data = json.loads(data_str)
                                choices = data.get("choices", [])
                                if choices:
                                    delta = choices[0].get("delta", {})
                                    content = delta.get("content", "")
                                    if content:
                                        yield content
                            except json.JSONDecodeError:
                                logger.warning(f"Failed to parse JSON from Groq: {data_str}")
                                continue
        
        except Exception as e:
            logger.error(f"Groq streaming error: {e}")
            yield f"Error: {str(e)}"

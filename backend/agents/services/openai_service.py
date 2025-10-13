"""
OpenAI Service for Chat Completions
"""
import logging
from typing import List, Dict, Any

from openai import OpenAI
from django.conf import settings

logger = logging.getLogger(__name__)


class OpenAIService:
    """
    Service for handling OpenAI chat completions
    """
    
    def __init__(self):
        """Initialize the OpenAI service"""
        self.api_key = settings.OPENAI_API_KEY
        
        if not self.api_key:
            raise ValueError("OpenAI API key not configured. Please set OPENAI_API_KEY in settings.")
        
        self.client = OpenAI(api_key=self.api_key)
        logger.info("OpenAIService initialized")
    
    def get_chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        model: str = "gpt-4o-mini",
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> Dict[str, Any]:
        """
        Get chat completion from OpenAI
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: OpenAI model to use
            temperature: Response randomness (0-2)
            max_tokens: Maximum tokens in response
            
        Returns:
            Dict with completion result
        """
        try:
            logger.info(f"Requesting chat completion with {len(messages)} messages")
            
            # Call OpenAI Chat Completions API
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # Extract response
            assistant_message = response.choices[0].message.content
            
            result = {
                'success': True,
                'content': assistant_message,
                'model': response.model,
                'usage': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                }
            }
            
            logger.info(f"Chat completion successful: {len(assistant_message)} characters")
            return result
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"OpenAI chat completion error: {error_msg}")
            
            # Provide helpful error messages
            if "API key" in error_msg or "authentication" in error_msg.lower():
                error_msg = "OpenAI API authentication error. Please check your API key."
            elif "quota" in error_msg.lower() or "limit" in error_msg.lower():
                error_msg = "OpenAI API quota exceeded. Please try again later."
            elif "rate" in error_msg.lower():
                error_msg = "OpenAI API rate limit exceeded. Please try again in a moment."
            
            return {
                'success': False,
                'error': error_msg,
                'content': None
            }
    
    def prepare_messages_for_api(
        self, 
        system_prompt: str, 
        conversation_history: List[Dict[str, str]]
    ) -> List[Dict[str, str]]:
        """
        Prepare messages in OpenAI format
        
        Args:
            system_prompt: System message that defines agent behavior
            conversation_history: List of previous messages
            
        Returns:
            List of formatted messages
        """
        messages = []
        
        # Add system message
        if system_prompt:
            messages.append({
                'role': 'system',
                'content': system_prompt
            })
        
        # Add conversation history
        messages.extend(conversation_history)
        
        return messages


# Singleton instance
_openai_service_instance = None


def get_openai_service() -> OpenAIService:
    """Get or create OpenAI service singleton instance"""
    global _openai_service_instance
    if _openai_service_instance is None:
        _openai_service_instance = OpenAIService()
    return _openai_service_instance


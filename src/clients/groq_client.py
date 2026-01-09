"""
Groq API client with retry logic
"""
import os
import time
from typing import Optional, Dict, Any
from groq import Groq
from config.settings import settings
from config.logging_config import get_logger

logger = get_logger(__name__)

class GroqClient:
    """Wrapper for Groq API with error handling and retry logic"""
    
    def __init__(self):
        os.environ["GROQ_API_KEY"] = settings.api.groq_api_key
        self.client = Groq()
        self.model = settings.api.groq_model
        self.temperature = settings.api.groq_temperature
        self.max_retries = settings.api.groq_max_retries
    
    def chat_completion(
        self, 
        prompt: str, 
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None
    ) -> Optional[str]:
        """
        Make a chat completion request with retry logic
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Override default temperature
            
        Returns:
            Response text or None if failed
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        temp = temperature if temperature is not None else self.temperature
        
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Groq API request (attempt {attempt + 1}/{self.max_retries})")
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temp
                )
                
                result = response.choices[0].message.content.strip()
                logger.debug(f"Groq API response received: {result[:100]}...")
                return result
                
            except Exception as e:
                logger.error(f"Groq API error (attempt {attempt + 1}): {str(e)}")
                
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    logger.error("Max retries reached for Groq API")
                    return None
        
        return None
    
    def extract_json(self, prompt: str) -> Optional[Dict[str, Any]]:
        """
        Make a request expecting JSON response
        
        Args:
            prompt: User prompt
            
        Returns:
            Parsed JSON dict or None if failed
        """
        import json
        
        response = self.chat_completion(prompt)
        
        if not response:
            return None
        
        try:
            # Try to extract JSON from response
            # Sometimes LLMs wrap JSON in markdown code blocks
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].split("```")[0].strip()
            
            return json.loads(response)
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from Groq response: {e}")
            logger.debug(f"Raw response: {response}")
            return None

# Global client instance
groq_client = GroqClient()
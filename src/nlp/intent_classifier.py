"""
Intent classification using both ML model and LLM
"""
import os
from pathlib import Path
from typing import Optional
from src.clients.groq_client import groq_client
from config.logging_config import get_logger

logger = get_logger(__name__)

class IntentClassifier:
    """Classify user intent using hybrid approach"""
    
    # Available intents
    INTENTS = [
        "PROPERTY_INQUIRY",      # User wants to search for property
        "GREETING",              # Hello, hi, etc.
        "AFFIRMATIVE",          # Yes, sure, okay
        "NEGATIVE",             # No, not interested
        "CLARIFICATION_REQUEST", # What? Can you repeat?
        "CLOSING",              # Thanks, bye, that's all
        "OUT_OF_SCOPE",         # Unrelated queries
        "COMPLAINT",            # Negative feedback
        "PRICE_NEGOTIATION",    # Discuss pricing
    ]
    
    def __init__(self):
        self.ml_model = None
        self._load_ml_model()
    
    def _load_ml_model(self):
        """Load the trained ML model if available"""
        try:
            import joblib
            model_path = Path("models/intent_classifier.pkl")
            
            if model_path.exists():
                self.ml_model = joblib.load(model_path)
                logger.info("ML intent model loaded successfully")
            else:
                logger.warning("ML intent model not found, using LLM-only classification")
        except Exception as e:
            logger.error(f"Failed to load ML model: {e}")
            self.ml_model = None
    
    def classify(self, text: str, context: Optional[dict] = None) -> str:
        """
        Classify intent using hybrid approach
        
        Args:
            text: User input text
            context: Optional context (memory, conversation state)
            
        Returns:
            Intent string
        """
        # Try ML model first
        if self.ml_model:
            try:
                ml_intent = self.ml_model.predict([text])[0]
                logger.debug(f"ML model predicted: {ml_intent}")
                
                # If context suggests property inquiry, override
                if context and any(context.get(k) for k in ['location', 'property_type', 'budget']):
                    return "PROPERTY_INQUIRY"
                
                return ml_intent
            except Exception as e:
                logger.error(f"ML model prediction failed: {e}")
        
        # Fallback to LLM classification
        return self._classify_with_llm(text, context)
    
    def _classify_with_llm(self, text: str, context: Optional[dict] = None) -> str:
        """Classify intent using LLM"""
        
        context_info = ""
        if context:
            context_info = f"\n\nConversation context: {context}"
        
        prompt = f"""You are an intent classifier for a real-estate voice assistant.

Classify the user's message into ONE of these intents:
- PROPERTY_INQUIRY: User wants to search for property or discussing requirements
- GREETING: Hello, hi, good morning, etc.
- AFFIRMATIVE: Yes, sure, okay, correct, right
- NEGATIVE: No, not interested, don't want
- CLARIFICATION_REQUEST: What? Can you repeat? Didn't understand
- CLOSING: Thanks, bye, that's all, goodbye
- OUT_OF_SCOPE: Unrelated queries (weather, jokes, general questions)
- COMPLAINT: Negative feedback, dissatisfaction
- PRICE_NEGOTIATION: Discussing price, discount, budget concerns

User message: "{text}"{context_info}

Return ONLY the intent name in JSON format:
{{"intent": "INTENT_NAME"}}
"""
        
        result = groq_client.extract_json(prompt)
        
        if result and result.get("intent") in self.INTENTS:
            intent = result["intent"]
            logger.debug(f"LLM classified intent: {intent}")
            return intent
        
        logger.warning("LLM intent classification failed, defaulting to PROPERTY_INQUIRY")
        return "PROPERTY_INQUIRY"
    
    def is_closing_intent(self, text: str) -> bool:
        """
        Check if user wants to end the conversation
        
        Args:
            text: User input text
            
        Returns:
            True if user wants to close conversation
        """
        prompt = f"""You are a voice AI assistant on a real-estate phone call.

Decide if the user wants to END the call or CLOSE the conversation.

Signs of wanting to end:
- Thanking and saying goodbye
- Confirming to send details
- "That's all", "Nothing else"
- "Call me later", "I'll get back"
- "Send me the information"

User message: "{text}"

Return ONLY JSON:
{{"close": true}} if user wants to end
{{"close": false}} otherwise
"""
        
        result = groq_client.extract_json(prompt)
        
        if result:
            is_closing = bool(result.get("close", False))
            logger.debug(f"Closing intent: {is_closing}")
            return is_closing
        
        return False

# Global classifier instance
intent_classifier = IntentClassifier()
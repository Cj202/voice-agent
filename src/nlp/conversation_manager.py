"""
Manages conversation flow and response generation
"""
from typing import Optional
from src.models.memory_manager import ConversationMemory
from src.nlp.entity_extractor import entity_extractor
from src.nlp.intent_classifier import intent_classifier
from config.settings import settings
from config.logging_config import get_logger

logger = get_logger(__name__)

class ConversationManager:
    """Manages the conversation flow and generates appropriate responses"""
    
    def __init__(self):
        self.company_name = settings.company_name
        self.agent_name = settings.agent_name
    
    def get_greeting(self) -> str:
        """Generate initial greeting"""
        return (
            f"Hello! I'm {self.agent_name} calling from {self.company_name}. "
            f"We received your enquiry about properties. "
            f"Are you currently looking for a property?"
        )
    
    def process_user_input(
        self, 
        user_text: str, 
        memory: ConversationMemory
    ) -> tuple[str, bool]:
        """
        Process user input and generate response
        
        Args:
            user_text: User's spoken text
            memory: Conversation memory
            
        Returns:
            Tuple of (response_text, should_end_call)
        """
        logger.info(f"Processing: {user_text}")
        
        # Add to transcript
        memory.add_to_transcript("user", user_text)
        
        # Extract entities
        entities = entity_extractor.extract_entities(user_text)
        updated = memory.update_entities(entities)
        
        if updated:
            logger.info(f"Updated entities: {updated}")
        
        # Classify intent
        context = {
            "location": memory.location,
            "property_type": memory.property_type,
            "budget": memory.budget
        }
        intent = intent_classifier.classify(user_text, context)
        
        logger.info(f"Intent: {intent} | Memory: {memory.get_summary()}")
        
        # Check if ready to close after all info collected
        should_end = False
        
        # If all info collected AND (user confirms OR wants to close)
        if memory.is_complete() and memory.conversation_stage == "ready_to_close":
            if intent in ["AFFIRMATIVE", "CLOSING"] or intent_classifier.is_closing_intent(user_text):
                response = self._generate_closing_response(memory)
                should_end = True
            else:
                # User said something else after we asked to send details
                response = self._generate_response(intent, memory, user_text)
        else:
            # Normal conversation flow
            response = self._generate_response(intent, memory, user_text)
        
        # Add to transcript
        memory.add_to_transcript("assistant", response)
        
        return response, should_end
    
    def _generate_response(
        self, 
        intent: str, 
        memory: ConversationMemory,
        user_text: str
    ) -> str:
        """Generate response based on intent and conversation state"""
        
        # Handle different intents
        if intent == "GREETING":
            return self._handle_greeting(memory)
        
        elif intent == "AFFIRMATIVE":
            return self._handle_affirmative(memory)
        
        elif intent == "NEGATIVE":
            return self._handle_negative(memory)
        
        elif intent == "CLARIFICATION_REQUEST":
            return self._handle_clarification(memory)
        
        elif intent == "OUT_OF_SCOPE":
            return self._handle_out_of_scope()
        
        elif intent == "COMPLAINT":
            return self._handle_complaint()
        
        elif intent == "PRICE_NEGOTIATION":
            return self._handle_price_negotiation(memory)
        
        elif intent == "PROPERTY_INQUIRY":
            return self._handle_property_inquiry(memory)
        
        else:
            # Default fallback
            return self._handle_property_inquiry(memory)
    
    def _handle_greeting(self, memory: ConversationMemory) -> str:
        """Handle greeting intent"""
        if not memory.name:
            return "Hello! May I know your name please?"
        return f"Hello {memory.name}! How can I help you today?"
    
    def _handle_affirmative(self, memory: ConversationMemory) -> str:
        """Handle affirmative response"""
        # If all info collected and user confirms, prepare for closing
        if memory.is_complete():
            return (
                "Wonderful! I'll send you the complete property details shortly. "
                "Is there anything else you'd like to know?"
            )
        # Otherwise continue with inquiry
        return self._handle_property_inquiry(memory)
    
    def _handle_negative(self, memory: ConversationMemory) -> str:
        """Handle negative response"""
        return (
            "I understand. May I know what made you change your mind? "
            "Your feedback is valuable to us."
        )
    
    def _handle_clarification(self, memory: ConversationMemory) -> str:
        """Handle clarification request"""
        memory.clarification_attempts += 1
        
        if memory.clarification_attempts > settings.conversation.max_clarification_attempts:
            return (
                "I apologize for the confusion. "
                "Let me connect you with one of our property specialists who can better assist you. "
                "Thank you for your patience."
            )
        
        if memory.last_question_asked:
            return f"Let me repeat that. {memory.last_question_asked}"
        
        return "I'm sorry, could you please tell me what you're looking for?"
    
    def _handle_out_of_scope(self) -> str:
        """Handle out of scope queries"""
        return (
            "I'd love to help with that, but I specialize in property queries. "
            "Can we discuss your property requirements?"
        )
    
    def _handle_complaint(self) -> str:
        """Handle complaints"""
        return (
            "I sincerely apologize for any inconvenience. "
            "Your feedback is important to us. "
            "Let me connect you with our customer care team who can address this better. "
            "Is there anything specific about properties I can help with right now?"
        )
    
    def _handle_price_negotiation(self, memory: ConversationMemory) -> str:
        """Handle price negotiation"""
        return (
            "I understand budget is an important consideration. "
            "Our properties are competitively priced, and we do have special offers available. "
            "What is your comfortable budget range?"
        )
    
    def _handle_property_inquiry(self, memory: ConversationMemory) -> str:
        """Handle property inquiry - main conversation flow"""
        
        # Check what information is missing
        missing = memory.get_missing_fields()
        
        if not memory.location:
            response = "Which location or area are you looking for?"
            memory.last_question_asked = response
            return response
        
        if not memory.property_type:
            response = (
                f"Great! Looking at properties in {memory.location}. "
                f"What type of property interests you? Apartment, villa, or independent house?"
            )
            memory.last_question_asked = response
            return response
        
        if not memory.budget:
            response = "What is your budget range for this property?"
            memory.last_question_asked = response
            return response
        
        # All information collected - this is FINAL response before asking to send details
        budget_str = memory.format_indian_currency(memory.budget)
        
        response = (
            f"Perfect! I have found {memory.property_type} options in {memory.location} "
            f"within your budget of {budget_str}. "
        )
        
        if memory.bedrooms:
            response += f"We have excellent {memory.bedrooms} options available. "
        
        response += "Would you like me to send you the complete property details?"
        
        memory.last_question_asked = response
        memory.conversation_stage = "ready_to_close"  # Mark as ready to close
        return response
    
    def _generate_closing_response(self, memory: ConversationMemory) -> str:
        """Generate closing response"""
        
        if memory.phone_number:
            return (
                f"Thank you so much, {memory.name or 'sir/madam'}! "
                f"I will send the complete property details to your registered number. "
                f"Our property specialist will also call you within 24 hours to schedule a site visit. "
                f"Looking forward to helping you find your dream home. Have a great day!"
            )
        else:
            return (
                "Thank you for your interest! "
                "We will contact you shortly with complete property details. "
                "Our team will reach out within 24 hours. "
                "Have a wonderful day!"
            )
    
    def handle_silence(self, memory: ConversationMemory) -> str:
        """Handle user silence/timeout"""
        return "Hello? Are you still there? I'm here to help with your property search."
    
    def handle_error(self) -> str:
        """Handle errors gracefully"""
        return (
            "I apologize, I'm having some technical difficulty. "
            "Could you please repeat what you said?"
        )

# Global conversation manager instance
conversation_manager = ConversationManager()
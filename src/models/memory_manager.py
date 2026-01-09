"""
Memory management for conversation context
"""
from dataclasses import dataclass, field, asdict
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid

@dataclass
class ConversationMemory:
    """Stores conversation context and extracted entities"""
    
    # Session info
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    start_time: datetime = field(default_factory=datetime.now)
    
    # User details
    name: Optional[str] = None
    phone_number: Optional[str] = None
    
    # Property requirements
    location: Optional[str] = None
    property_type: Optional[str] = None
    budget: Optional[int] = None
    bedrooms: Optional[str] = None
    possession_date: Optional[str] = None
    amenities: List[str] = field(default_factory=list)
    
    # Conversation state
    clarification_attempts: int = 0
    last_question_asked: Optional[str] = None
    conversation_stage: str = "greeting"  # greeting, inquiry, ready_to_close, closing
    user_sentiment: str = "neutral"  # positive, neutral, negative
    
    # Metadata
    transcript: List[Dict[str, str]] = field(default_factory=list)
    entities_history: List[Dict[str, Any]] = field(default_factory=list)
    
    def update_entity(self, key: str, value: Any) -> bool:
        """Update a single entity"""
        if value is not None:
            setattr(self, key, value)
            self.entities_history.append({
                "timestamp": datetime.now().isoformat(),
                "entity": key,
                "value": value
            })
            return True
        return False
    
    def update_entities(self, entities: Dict[str, Any]) -> List[str]:
        """Update multiple entities, returns list of updated keys"""
        updated = []
        for key, value in entities.items():
            if hasattr(self, key) and value is not None:
                if self.update_entity(key, value):
                    updated.append(key)
        return updated
    
    def add_to_transcript(self, speaker: str, text: str):
        """Add message to conversation transcript"""
        self.transcript.append({
            "timestamp": datetime.now().isoformat(),
            "speaker": speaker,
            "text": text
        })
    
    def get_missing_fields(self) -> List[str]:
        """Get list of required fields that are still None"""
        required_fields = ["location", "property_type", "budget"]
        return [field for field in required_fields if getattr(self, field) is None]
    
    def is_complete(self) -> bool:
        """Check if all required information is collected"""
        return len(self.get_missing_fields()) == 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert memory to dictionary"""
        data = asdict(self)
        data['start_time'] = self.start_time.isoformat()
        return data
    
    def get_summary(self) -> str:
        """Get human-readable summary of collected information"""
        summary_parts = []
        
        if self.name:
            summary_parts.append(f"Name: {self.name}")
        if self.location:
            summary_parts.append(f"Location: {self.location}")
        if self.property_type:
            summary_parts.append(f"Property Type: {self.property_type}")
        if self.budget:
            summary_parts.append(f"Budget: ₹{self.format_indian_currency(self.budget)}")
        if self.bedrooms:
            summary_parts.append(f"Bedrooms: {self.bedrooms}")
        
        return " | ".join(summary_parts) if summary_parts else "No information collected yet"
    
    @staticmethod
    def format_indian_currency(amount: int) -> str:
        """Format number in Indian currency format"""
        if amount >= 10000000:  # 1 crore
            crores = amount / 10000000
            return f"{crores:.2f} Crores"
        elif amount >= 100000:  # 1 lakh
            lakhs = amount / 100000
            return f"{lakhs:.2f} Lakhs"
        else:
            return f"{amount:,}"
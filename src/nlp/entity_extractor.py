"""
Entity extraction using Groq LLM with fallback to regex
"""
import re
from typing import Dict, Optional, Any
from src.clients.groq_client import groq_client
from config.logging_config import get_logger

logger = get_logger(__name__)

class EntityExtractor:
    """Extract property-related entities from user text"""
    
    # Indian number word mappings
    NUMBER_WORDS = {
        'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
        'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
        'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50,
        'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90,
        'hundred': 100, 'thousand': 1000, 'lakh': 100000, 'lac': 100000,
        'crore': 10000000, 'cr': 10000000
    }
    
    def extract_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract entities from text using LLM with regex fallback
        
        Args:
            text: User input text
            
        Returns:
            Dictionary with extracted entities
        """
        # First try LLM extraction
        entities = self._extract_with_llm(text)
        
        # If LLM fails, use regex fallback
        if not any(entities.values()):
            logger.warning("LLM extraction returned empty, using regex fallback")
            entities = self._extract_with_regex(text)
        
        # Validate and clean entities
        entities = self._validate_entities(entities)
        
        logger.info(f"Extracted entities: {entities}")
        return entities
    
    def _extract_with_llm(self, text: str) -> Dict[str, Any]:
        """Extract entities using Groq LLM"""
        
        prompt = f"""You are an entity extraction system for a real-estate voice assistant in India.

From the user's text, extract these fields:
- location: (string or null) - neighborhood, area, or city name
- property_type: (apartment | villa | independent house | flat | plot | null)
- budget: (integer in INR or null) - convert crores/lakhs to numeric value
- bedrooms: (string or null) - e.g., "1BHK", "2BHK", "3BHK", "4BHK"
- name: (string or null) - if user mentions their name

Budget conversion rules:
- 1 crore = 10,000,000 INR
- 1 lakh = 100,000 INR
- 1 thousand = 1,000 INR
- Handle spoken numbers like "fifty lakhs", "one crore twenty lakhs"
- Examples: "80 lakhs" → 8000000, "1.5 crores" → 15000000

Property type mapping:
- apartment = apartment, flat
- villa = villa, bungalow
- independent house = independent house, standalone house

User text: "{text}"

Return ONLY valid JSON with NO explanation, preamble, or markdown.

Example output:
{{"location": "Koramangala", "property_type": "apartment", "budget": 8000000, "bedrooms": "2BHK", "name": null}}
"""
        
        result = groq_client.extract_json(prompt)
        
        if result:
            return {
                "location": result.get("location"),
                "property_type": result.get("property_type"),
                "budget": result.get("budget"),
                "bedrooms": result.get("bedrooms"),
                "name": result.get("name")
            }
        
        return {
            "location": None,
            "property_type": None,
            "budget": None,
            "bedrooms": None,
            "name": None
        }
    
    def _extract_with_regex(self, text: str) -> Dict[str, Any]:
        """Fallback regex-based extraction"""
        
        text_lower = text.lower()
        entities = {
            "location": None,
            "property_type": None,
            "budget": None,
            "bedrooms": None,
            "name": None
        }
        
        # Extract property type
        property_patterns = {
            "apartment": r'\b(apartment|flat)\b',
            "villa": r'\b(villa|bungalow)\b',
            "independent house": r'\b(independent\s+house|standalone\s+house)\b'
        }
        
        for prop_type, pattern in property_patterns.items():
            if re.search(pattern, text_lower):
                entities["property_type"] = prop_type
                break
        
        # Extract bedrooms (BHK)
        bhk_match = re.search(r'(\d+)\s*bhk', text_lower)
        if bhk_match:
            entities["bedrooms"] = f"{bhk_match.group(1)}BHK"
        
        # Extract budget
        entities["budget"] = self._extract_budget_regex(text_lower)
        
        return entities
    
    def _extract_budget_regex(self, text: str) -> Optional[int]:
        """Extract budget using regex"""
        
        # Pattern for "X crores" or "X lakhs"
        crore_pattern = r'(\d+\.?\d*)\s*(crore|cr)'
        lakh_pattern = r'(\d+\.?\d*)\s*(lakh|lac)'
        
        crore_match = re.search(crore_pattern, text)
        if crore_match:
            amount = float(crore_match.group(1))
            return int(amount * 10000000)
        
        lakh_match = re.search(lakh_pattern, text)
        if lakh_match:
            amount = float(lakh_match.group(1))
            return int(amount * 100000)
        
        return None
    
    def _validate_entities(self, entities: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and clean extracted entities"""
        
        # Validate property type
        valid_types = ["apartment", "villa", "independent house", "flat", "plot"]
        if entities.get("property_type") and entities["property_type"].lower() not in valid_types:
            logger.warning(f"Invalid property type: {entities['property_type']}")
            entities["property_type"] = None
        
        # Validate budget (reasonable range)
        if entities.get("budget"):
            if not isinstance(entities["budget"], int):
                try:
                    entities["budget"] = int(entities["budget"])
                except (ValueError, TypeError):
                    entities["budget"] = None
            
            # Check if budget is in reasonable range (1 lakh to 100 crores)
            if entities["budget"]:
                if entities["budget"] < 100000 or entities["budget"] > 1000000000:
                    logger.warning(f"Budget outside reasonable range: {entities['budget']}")
                    entities["budget"] = None
        
        return entities

# Global extractor instance
entity_extractor = EntityExtractor()
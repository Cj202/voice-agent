"""
Configuration settings for the voice assistant
"""
import os
from dataclasses import dataclass

@dataclass
class VoiceSettings:
    """Voice recognition settings"""
    energy_threshold: int = 300
    pause_threshold: float = 0.8
    non_speaking_duration: float = 0.5
    ambient_noise_duration: float = 0.5
    listen_timeout: float = 5.0
    phrase_time_limit: float = 15.0
    max_silence_duration: float = 8.0

@dataclass
class TTSSettings:
    """Text-to-speech settings"""
    language_code: str = "en-IN"
    voice_name: str = "en-IN-Chirp3-HD-Aoede"  # Maya voice - same as original
    speaking_rate: float = 1.0
    pitch: float = 0.0
    silence_padding: float = 0.3  # seconds

@dataclass
class APISettings:
    """API credentials and settings"""
    groq_api_key: str = os.getenv("GROQ_API_KEY")
    groq_model: str = "llama-3.1-8b-instant"
    groq_temperature: float = 0.0
    groq_max_retries: int = 3
    google_credentials_path: str = r"C:\Users\Homes247\Desktop\voice-assistant\credentials\google-tts-key.json"

@dataclass
class ConversationSettings:
    """Conversation flow settings"""
    max_clarification_attempts: int = 3
    confidence_threshold: float = 0.7
    barge_in_sensitivity: float = 0.1  # Lower = more sensitive

@dataclass
class Settings:
    """Main settings container"""
    voice: VoiceSettings = VoiceSettings()
    tts: TTSSettings = TTSSettings()
    api: APISettings = APISettings()
    conversation: ConversationSettings = ConversationSettings()
    
    # Company details
    company_name: str = "GR Constructions"
    agent_name: str = "Maya"
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Global settings instance
settings = Settings()
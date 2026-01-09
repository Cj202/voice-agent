"""
Google Text-to-Speech client
"""
import os
import io
import numpy as np
from google.cloud import texttospeech
from config.settings import settings
from config.logging_config import get_logger

logger = get_logger(__name__)

class GoogleTTSClient:
    """Wrapper for Google Text-to-Speech API"""
    
    def __init__(self):
        # Set credentials
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = settings.api.google_credentials_path
        
        try:
            self.client = texttospeech.TextToSpeechClient()
            logger.info("Google TTS client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Google TTS client: {e}")
            raise
        
        # Configure voice settings
        self.voice = texttospeech.VoiceSelectionParams(
            language_code=settings.tts.language_code,
            name=settings.tts.voice_name
        )
        
        self.audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.LINEAR16,
            speaking_rate=settings.tts.speaking_rate,
            pitch=settings.tts.pitch
        )
    
    def synthesize(self, text: str) -> tuple[np.ndarray, int]:
        """
        Synthesize speech from text
        
        Args:
            text: Text to synthesize
            
        Returns:
            Tuple of (audio_data as numpy array, sample_rate)
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for synthesis")
            return None, None
        
        try:
            logger.debug(f"Synthesizing text: {text[:50]}...")
            
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            response = self.client.synthesize_speech(
                input=synthesis_input,
                voice=self.voice,
                audio_config=self.audio_config
            )
            
            # Load audio from response
            import soundfile as sf
            audio_buffer = io.BytesIO(response.audio_content)
            audio_data, samplerate = sf.read(audio_buffer, dtype="float32")
            
            # Add silence padding to prevent cutoff
            silence_duration = settings.tts.silence_padding
            silence_samples = int(samplerate * silence_duration)
            silence = np.zeros(silence_samples, dtype=np.float32)
            
            audio_data = np.concatenate([audio_data, silence])
            
            logger.debug(f"Audio synthesized: {len(audio_data)} samples at {samplerate}Hz")
            return audio_data, samplerate
            
        except Exception as e:
            logger.error(f"Text-to-speech synthesis failed: {e}")
            return None, None

# Global client instance
tts_client = GoogleTTSClient()
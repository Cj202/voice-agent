"""
Speech recognition with barge-in detection
"""
import speech_recognition as sr
from typing import Optional, Tuple
from config.settings import settings
from config.logging_config import get_logger
from src.audio.audio_manager import audio_manager

logger = get_logger(__name__)

class SpeechRecognizer:
    """Handles speech recognition with barge-in support"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = settings.voice.energy_threshold
        self.recognizer.pause_threshold = settings.voice.pause_threshold
        self.recognizer.non_speaking_duration = settings.voice.non_speaking_duration
        
        logger.info("Speech recognizer initialized")
    
    def calibrate(self, source: sr.Microphone):
        """Calibrate for ambient noise"""
        try:
            logger.info("Calibrating for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(
                source, 
                duration=settings.voice.ambient_noise_duration
            )
            logger.info(f"Calibration complete. Energy threshold: {self.recognizer.energy_threshold}")
        except Exception as e:
            logger.error(f"Error during calibration: {e}")
    
    def listen_with_barge_in(self, source: sr.Microphone) -> Optional[Tuple[str, float]]:
        """
        Listen for speech with barge-in detection
        
        Args:
            source: Microphone source
            
        Returns:
            Tuple of (recognized_text, confidence) or None if failed
        """
        try:
            # Continuous listening with barge-in check
            while True:
                try:
                    # Listen with short timeout to check for barge-in
                    audio = self.recognizer.listen(
                        source, 
                        timeout=0.1,  # Very short timeout for responsive barge-in
                        phrase_time_limit=settings.voice.phrase_time_limit
                    )
                    
                    # If audio detected while AI is speaking, trigger barge-in
                    if audio_manager.is_currently_playing():
                        logger.info("🛑 Barge-in detected - User started speaking")
                        audio_manager.stop()
                    
                    # Recognize speech
                    text = self.recognizer.recognize_google(audio)
                    
                    # Google doesn't provide confidence in free tier
                    # We'll use a default high confidence
                    confidence = 0.9
                    
                    logger.info(f"Recognized: {text} (confidence: {confidence})")
                    return text, confidence
                    
                except sr.WaitTimeoutError:
                    # No speech detected in this interval, continue listening
                    continue
                    
        except sr.UnknownValueError:
            logger.warning("Speech was unintelligible")
            return None
        except sr.RequestError as e:
            logger.error(f"Could not request results from speech recognition service: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error during speech recognition: {e}")
            return None
    
    def listen(self, source: sr.Microphone) -> Optional[Tuple[str, float]]:
        """
        Standard listening without barge-in (for simple use cases)
        
        Args:
            source: Microphone source
            
        Returns:
            Tuple of (recognized_text, confidence) or None if failed
        """
        try:
            logger.debug("Listening for speech...")
            
            audio = self.recognizer.listen(
                source,
                timeout=settings.voice.listen_timeout,
                phrase_time_limit=settings.voice.phrase_time_limit
            )
            
            text = self.recognizer.recognize_google(audio)
            confidence = 0.9  # Default confidence
            
            logger.info(f"Recognized: {text}")
            return text, confidence
            
        except sr.WaitTimeoutError:
            logger.warning("Listening timed out")
            return None
        except sr.UnknownValueError:
            logger.warning("Speech was unintelligible")
            return None
        except sr.RequestError as e:
            logger.error(f"Speech recognition service error: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error during speech recognition: {e}")
            return None

# Global recognizer instance
speech_recognizer = SpeechRecognizer()
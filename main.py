"""
Main application entry point for the voice assistant
"""
import speech_recognition as sr
import time
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import settings
from config.logging_config import setup_logging, get_logger
from src.models.memory_manager import ConversationMemory
from src.audio.audio_manager import audio_manager
from src.audio.speech_recognizer import speech_recognizer
from src.clients.google_tts_client import tts_client
from src.nlp.conversation_manager import conversation_manager

# Setup logging
setup_logging(settings.log_level)
logger = get_logger(__name__)

class VoiceAssistant:
    """Main voice assistant application"""
    
    def __init__(self):
        self.memory = ConversationMemory()
        self.silence_counter = 0
        self.max_silence_attempts = 3
        
        logger.info(f"Voice Assistant initialized - Session: {self.memory.session_id}")
    
    def speak(self, text: str):
        """
        Speak text using TTS
        
        Args:
            text: Text to speak
        """
        if not text:
            return
        
        logger.info(f"AI: {text}")
        
        # Synthesize speech
        audio_data, samplerate = tts_client.synthesize(text)
        
        if audio_data is not None:
            # Play with barge-in support
            audio_manager.play(audio_data, samplerate, blocking=False)
            
            # Wait for playback to complete or be interrupted
            while audio_manager.is_currently_playing():
                time.sleep(0.1)
        else:
            logger.error("Failed to synthesize speech")
    
    def listen(self, source: sr.Microphone) -> tuple[str, float]:
        """
        Listen for user input with barge-in support
        
        Args:
            source: Microphone source
            
        Returns:
            Tuple of (user_text, confidence) or (None, 0.0) if failed
        """
        logger.info("🎤 Listening...")
        
        result = speech_recognizer.listen_with_barge_in(source)
        
        if result:
            user_text, confidence = result
            logger.info(f"User: {user_text} (confidence: {confidence:.2f})")
            
            # Check confidence threshold
            if confidence < settings.conversation.confidence_threshold:
                logger.warning(f"Low confidence: {confidence:.2f}")
                self.speak("I'm sorry, I didn't catch that clearly. Could you please repeat?")
                return None, 0.0
            
            return user_text, confidence
        
        return None, 0.0
    
    def run(self):
        """Main application loop"""
        
        try:
            # Initial greeting
            greeting = conversation_manager.get_greeting()
            self.speak(greeting)
            
            time.sleep(0.5)  # Brief pause
            
            # Start listening
            with sr.Microphone() as source:
                # Calibrate for ambient noise
                speech_recognizer.calibrate(source)
                
                logger.info("Voice assistant ready - conversation started")
                
                # Main conversation loop
                while True:
                    try:
                        # Listen for user input
                        user_text, confidence = self.listen(source)
                        
                        if not user_text:
                            self.silence_counter += 1
                            
                            if self.silence_counter >= self.max_silence_attempts:
                                logger.warning("Max silence attempts reached")
                                self.speak(conversation_manager.handle_silence(self.memory))
                                self.silence_counter = 0
                            
                            continue
                        
                        # Reset silence counter
                        self.silence_counter = 0
                        
                        # Process user input and get response
                        response, should_end = conversation_manager.process_user_input(
                            user_text, 
                            self.memory
                        )
                        
                        # Speak response
                        self.speak(response)
                        
                        # Check if conversation should end
                        if should_end:
                            logger.info("📞 Call ended gracefully")
                            break
                        
                    except KeyboardInterrupt:
                        logger.info("Keyboard interrupt received")
                        break
                    
                    except Exception as e:
                        logger.error(f"Error in conversation loop: {e}", exc_info=True)
                        self.speak(conversation_manager.handle_error())
        
        except KeyboardInterrupt:
            logger.info("Application interrupted by user")
        
        except Exception as e:
            logger.error(f"Fatal error in application: {e}", exc_info=True)
        
        finally:
            self._cleanup()
    
    def _cleanup(self):
        """Cleanup resources"""
        logger.info("Cleaning up resources...")
        
        # Stop any playing audio
        audio_manager.stop()
        
        # Log conversation summary
        logger.info(f"Session ended: {self.memory.session_id}")
        logger.info(f"Conversation summary: {self.memory.get_summary()}")
        logger.info(f"Total messages: {len(self.memory.transcript)}")
        
        # Optionally save conversation to database here
        # db.save_conversation(self.memory.to_dict())
        
        logger.info("👋 Voice assistant shutdown complete")

def main():
    """Application entry point"""
    
    logger.info("="*60)
    logger.info("Starting Voice Assistant Application")
    logger.info(f"Company: {settings.company_name}")
    logger.info(f"Agent: {settings.agent_name}")
    logger.info("="*60)
    
    try:
        assistant = VoiceAssistant()
        assistant.run()
    
    except Exception as e:
        logger.error(f"Failed to start voice assistant: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
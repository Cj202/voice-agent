"""
Audio management with barge-in support
"""
import threading
import sounddevice as sd
import numpy as np
from typing import Optional
from config.logging_config import get_logger

logger = get_logger(__name__)

class AudioManager:
    """Manages audio playback with barge-in support"""
    
    def __init__(self):
        self.is_playing = False
        self.playback_thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()
        self._lock = threading.Lock()
    
    def play(self, audio_data: np.ndarray, samplerate: int, blocking: bool = False):
        """
        Play audio with barge-in support
        
        Args:
            audio_data: Audio data as numpy array
            samplerate: Sample rate in Hz
            blocking: If True, wait for playback to complete
        """
        if audio_data is None or samplerate is None:
            logger.warning("Invalid audio data provided")
            return
        
        # Stop any currently playing audio
        self.stop()
        
        with self._lock:
            self.is_playing = True
            self.stop_event.clear()
        
        if blocking:
            self._play_audio(audio_data, samplerate)
        else:
            self.playback_thread = threading.Thread(
                target=self._play_audio,
                args=(audio_data, samplerate),
                daemon=True
            )
            self.playback_thread.start()
    
    def _play_audio(self, audio_data: np.ndarray, samplerate: int):
        """Internal method to play audio"""
        try:
            logger.debug(f"Starting audio playback: {len(audio_data)} samples")
            
            # Ensure previous streams are stopped
            sd.stop()
            
            # Play audio
            sd.play(audio_data, samplerate)
            
            # Wait for completion or stop event
            while sd.get_stream().active and not self.stop_event.is_set():
                sd.sleep(50)  # Check every 50ms
            
            if self.stop_event.is_set():
                logger.debug("Audio playback interrupted by barge-in")
            else:
                logger.debug("Audio playback completed")
                
        except Exception as e:
            logger.error(f"Error during audio playback: {e}")
        finally:
            sd.stop()
            with self._lock:
                self.is_playing = False
    
    def stop(self):
        """Stop currently playing audio (for barge-in)"""
        if self.is_playing:
            logger.debug("Stopping audio playback")
            self.stop_event.set()
            sd.stop()
            
            # Wait for playback thread to finish
            if self.playback_thread and self.playback_thread.is_alive():
                self.playback_thread.join(timeout=1.0)
            
            with self._lock:
                self.is_playing = False
    
    def is_currently_playing(self) -> bool:
        """Check if audio is currently playing"""
        with self._lock:
            return self.is_playing

# Global audio manager instance
audio_manager = AudioManager()
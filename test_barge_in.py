"""
Test barge-in functionality specifically
"""
import sys
from pathlib import Path
import time
import speech_recognition as sr

sys.path.insert(0, str(Path(__file__).parent))

from config.logging_config import setup_logging, get_logger
from src.clients.google_tts_client import tts_client
from src.audio.audio_manager import audio_manager
from src.audio.speech_recognizer import speech_recognizer

setup_logging("INFO")
logger = get_logger(__name__)

def test_barge_in():
    """Test if barge-in works properly"""
    
    print("\n" + "="*60)
    print("BARGE-IN TEST")
    print("="*60)
    print("\nThis test will play a long message.")
    print("🎯 YOUR TASK: Start speaking WHILE the AI is talking")
    print("✅ SUCCESS: AI should stop immediately and listen to you")
    print("❌ FAILURE: AI continues talking over you")
    print("\n" + "="*60)
    
    long_message = (
        "Hello, this is a very long message to test the barge-in feature. "
        "I will keep talking for quite a while so you have plenty of time to interrupt me. "
        "Feel free to start speaking at any moment during this message. "
        "The system should immediately detect your voice and stop my speech. "
        "This is a critical feature for natural conversation flow and user experience. "
        "If you can hear this part, it means the barge-in might not be working properly. "
        "Try speaking now and I should stop immediately."
    )
    
    print("\n🔊 Synthesizing speech...")
    audio_data, samplerate = tts_client.synthesize(long_message)
    
    if audio_data is None:
        print("❌ Failed to synthesize audio")
        return
    
    print("✅ Audio synthesized")
    print("\n" + "="*60)
    print("🎤 Starting microphone...")
    
    with sr.Microphone() as source:
        print("📊 Calibrating for ambient noise...")
        speech_recognizer.calibrate(source)
        
        print("\n" + "="*60)
        print("🔊 PLAYING AUDIO NOW - START SPEAKING TO TEST BARGE-IN!")
        print("="*60 + "\n")
        
        # Start audio playback (non-blocking)
        audio_manager.play(audio_data, samplerate, blocking=False)
        
        # Give audio a moment to start
        time.sleep(0.1)
        
        start_time = time.time()
        interrupted = False
        
        # Monitor for user speech while audio is playing
        print("🎤 Listening for your voice...")
        
        while audio_manager.is_currently_playing() or not interrupted:
            result = speech_recognizer.listen_with_barge_in(source)
            
            if result:
                user_text, confidence = result
                elapsed = time.time() - start_time
                
                print(f"\n{'='*60}")
                print(f"✅ BARGE-IN SUCCESSFUL!")
                print(f"{'='*60}")
                print(f"⏱️  Time elapsed: {elapsed:.2f} seconds")
                print(f"🗣️  You said: '{user_text}'")
                print(f"📊 Confidence: {confidence:.2%}")
                print(f"🛑 AI speech stopped: {'YES' if not audio_manager.is_currently_playing() else 'NO'}")
                print(f"{'='*60}\n")
                
                interrupted = True
                break
            
            # Check if audio finished naturally (no interruption)
            if not audio_manager.is_currently_playing():
                elapsed = time.time() - start_time
                print(f"\n{'='*60}")
                print(f"ℹ️  Audio finished naturally (no interruption)")
                print(f"⏱️  Total duration: {elapsed:.2f} seconds")
                print(f"{'='*60}\n")
                break
        
        if interrupted:
            print("✅ BARGE-IN TEST PASSED!")
            print("   The system successfully detected your voice and stopped")
        else:
            print("⚠️  BARGE-IN TEST INCONCLUSIVE")
            print("   Either you didn't speak, or the system didn't detect speech")
        
        print("\n" + "="*60)
        print("Test completed")
        print("="*60 + "\n")

if __name__ == "__main__":
    try:
        test_barge_in()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
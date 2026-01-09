"""
Test individual components of the voice assistant
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

def test_tts():
    """Test Text-to-Speech"""
    print("\n" + "="*60)
    print("Testing Text-to-Speech")
    print("="*60)
    
    try:
        from src.clients.google_tts_client import tts_client
        from src.audio.audio_manager import audio_manager
        
        test_texts = [
            "Hello! I'm Maya from GR Constructions.",
            "मैं आपकी कैसे मदद कर सकती हूं?",  # Hindi test
            "Which location are you looking for?"
        ]
        
        for text in test_texts:
            print(f"\nSynthesizing: {text}")
            audio_data, samplerate = tts_client.synthesize(text)
            
            if audio_data is not None:
                print("✅ Synthesis successful")
                print("Playing audio...")
                audio_manager.play(audio_data, samplerate, blocking=True)
            else:
                print("❌ Synthesis failed")
        
        print("\n✅ TTS test completed")
        
    except Exception as e:
        print(f"❌ TTS test failed: {e}")
        import traceback
        traceback.print_exc()

def test_entity_extraction():
    """Test Entity Extractor"""
    print("\n" + "="*60)
    print("Testing Entity Extraction")
    print("="*60)
    
    try:
        from src.nlp.entity_extractor import entity_extractor
        
        test_inputs = [
            "I want 2BHK apartment in Koramangala under 80 lakhs",
            "Looking for villa in Whitefield, budget is 2 crores",
            "Independent house in HSR Layout for 1.5 crore",
            "3BHK flat in Marathahalli around 60 lakh",
            "My name is Rajesh and I need property in Indiranagar"
        ]
        
        for text in test_inputs:
            print(f"\nInput: {text}")
            entities = entity_extractor.extract_entities(text)
            print(f"Extracted: {entities}")
        
        print("\n✅ Entity extraction test completed")
        
    except Exception as e:
        print(f"❌ Entity extraction test failed: {e}")
        import traceback
        traceback.print_exc()

def test_intent_classification():
    """Test Intent Classifier"""
    print("\n" + "="*60)
    print("Testing Intent Classification")
    print("="*60)
    
    try:
        from src.nlp.intent_classifier import intent_classifier
        
        test_inputs = [
            ("Hello, good morning", "GREETING"),
            ("Yes, I'm interested", "AFFIRMATIVE"),
            ("No, not interested", "NEGATIVE"),
            ("I want to buy a house", "PROPERTY_INQUIRY"),
            ("Thank you, bye", "CLOSING"),
            ("What's the weather today?", "OUT_OF_SCOPE"),
            ("Can you reduce the price?", "PRICE_NEGOTIATION"),
        ]
        
        for text, expected in test_inputs:
            intent = intent_classifier.classify(text)
            status = "✅" if intent == expected else "⚠️ "
            print(f"{status} '{text}' -> {intent} (expected: {expected})")
        
        print("\n✅ Intent classification test completed")
        
    except Exception as e:
        print(f"❌ Intent classification test failed: {e}")
        import traceback
        traceback.print_exc()

def test_conversation_flow():
    """Test Conversation Manager"""
    print("\n" + "="*60)
    print("Testing Conversation Flow")
    print("="*60)
    
    try:
        from src.nlp.conversation_manager import conversation_manager
        from src.models.memory_manager import ConversationMemory
        
        memory = ConversationMemory()
        
        test_conversation = [
            "Yes, I'm looking for a property",
            "Koramangala",
            "I want a 2BHK apartment",
            "My budget is 80 lakhs",
            "Yes, please share the details"
        ]
        
        print("\nSimulating conversation:")
        print("-" * 40)
        
        # Initial greeting
        greeting = conversation_manager.get_greeting()
        print(f"AI: {greeting}\n")
        
        for user_input in test_conversation:
            print(f"User: {user_input}")
            response, should_end = conversation_manager.process_user_input(
                user_input, 
                memory
            )
            print(f"AI: {response}")
            print(f"Memory: {memory.get_summary()}\n")
            
            if should_end:
                print("(Conversation ended)")
                break
        
        print("\n✅ Conversation flow test completed")
        
    except Exception as e:
        print(f"❌ Conversation flow test failed: {e}")
        import traceback
        traceback.print_exc()

def test_barge_in():
    """Test Barge-in Feature"""
    print("\n" + "="*60)
    print("Testing Barge-in Feature")
    print("="*60)
    
    try:
        from src.clients.google_tts_client import tts_client
        from src.audio.audio_manager import audio_manager
        import time
        
        long_text = (
            "This is a long message to test the barge-in feature. "
            "I will keep talking for a while so you can interrupt me. "
            "Feel free to start speaking at any time during this message. "
            "The system should detect your voice and stop my speech immediately. "
            "This is an important feature for natural conversation flow."
        )
        
        print("\nSynthesizing long message...")
        audio_data, samplerate = tts_client.synthesize(long_text)
        
        print("\nPlaying audio (speak to test barge-in)...")
        audio_manager.play(audio_data, samplerate, blocking=False)
        
        # Wait for playback
        start_time = time.time()
        while audio_manager.is_currently_playing():
            elapsed = time.time() - start_time
            print(f"\rPlaying... {elapsed:.1f}s (say something to interrupt)", end="")
            time.sleep(0.1)
        
        print("\n✅ Barge-in test completed")
        
    except Exception as e:
        print(f"❌ Barge-in test failed: {e}")
        import traceback
        traceback.print_exc()

def test_memory_manager():
    """Test Memory Manager"""
    print("\n" + "="*60)
    print("Testing Memory Manager")
    print("="*60)
    
    try:
        from src.models.memory_manager import ConversationMemory
        
        memory = ConversationMemory()
        
        print(f"Session ID: {memory.session_id}")
        print(f"Initial state: {memory.get_summary()}")
        
        # Update entities
        entities = {
            "location": "Koramangala",
            "property_type": "apartment",
            "budget": 8000000,
            "bedrooms": "2BHK"
        }
        
        updated = memory.update_entities(entities)
        print(f"\nUpdated fields: {updated}")
        print(f"Current state: {memory.get_summary()}")
        
        # Add to transcript
        memory.add_to_transcript("user", "I want 2BHK in Koramangala")
        memory.add_to_transcript("assistant", "What is your budget?")
        
        print(f"\nTranscript length: {len(memory.transcript)}")
        print(f"Is complete: {memory.is_complete()}")
        print(f"Missing fields: {memory.get_missing_fields()}")
        
        # Test currency formatting
        test_amounts = [5000000, 75000000, 15000000]
        for amount in test_amounts:
            formatted = memory.format_indian_currency(amount)
            print(f"₹{amount:,} = {formatted}")
        
        print("\n✅ Memory manager test completed")
        
    except Exception as e:
        print(f"❌ Memory manager test failed: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("Voice Assistant - Component Testing")
    print("="*60)
    
    tests = [
        ("Memory Manager", test_memory_manager),
        ("Entity Extraction", test_entity_extraction),
        ("Intent Classification", test_intent_classification),
        ("Conversation Flow", test_conversation_flow),
        ("Text-to-Speech", test_tts),
        ("Barge-in Feature", test_barge_in),
    ]
    
    print("\nAvailable tests:")
    for i, (name, _) in enumerate(tests, 1):
        print(f"{i}. {name}")
    print("0. Run all tests")
    
    try:
        choice = input("\nSelect test to run (0-6): ").strip()
        
        if choice == "0":
            for name, test_func in tests:
                test_func()
        elif choice.isdigit() and 1 <= int(choice) <= len(tests):
            name, test_func = tests[int(choice) - 1]
            test_func()
        else:
            print("Invalid choice")
    
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
    
    print("\n" + "="*60)
    print("Testing completed")
    print("="*60)

if __name__ == "__main__":
    main()
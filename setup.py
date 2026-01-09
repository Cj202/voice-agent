"""
Setup script to verify installation and configuration
"""
import os
import sys
from pathlib import Path

def check_python_version():
    """Check Python version"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    required = [
        'speech_recognition',
        'sounddevice',
        'soundfile',
        'numpy',
        'google.cloud.texttospeech',
        'groq',
        'joblib'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - Not installed")
            missing.append(package)
    
    if missing:
        print("\n⚠️  Install missing packages:")
        print("pip install -r requirements.txt")
        return False
    
    return True

def check_directory_structure():
    """Check if directory structure is correct"""
    required_dirs = [
        'config',
        'src',
        'src/audio',
        'src/clients',
        'src/models',
        'src/nlp',
        'models',
        'credentials',
        'logs'
    ]
    
    for directory in required_dirs:
        dir_path = Path(directory)
        if not dir_path.exists():
            print(f"⚠️  Creating directory: {directory}")
            dir_path.mkdir(parents=True, exist_ok=True)
        else:
            print(f"✅ {directory}")
    
    return True

def check_credentials():
    """Check if credentials exist"""
    creds_path = Path("credentials/google-tts-key.json")
    
    if not creds_path.exists():
        print(f"❌ Google TTS credentials not found at: {creds_path}")
        print("   Please download your service account key and place it there.")
        return False
    
    print(f"✅ Google TTS credentials found")
    return True

def check_init_files():
    """Create __init__.py files if they don't exist"""
    init_dirs = [
        'config',
        'src',
        'src/audio',
        'src/clients',
        'src/models',
        'src/nlp'
    ]
    
    for directory in init_dirs:
        init_file = Path(directory) / "__init__.py"
        if not init_file.exists():
            print(f"⚠️  Creating {init_file}")
            init_file.write_text(f'"""{"."  in directory}"""\n')
        else:
            print(f"✅ {init_file}")
    
    return True

def test_microphone():
    """Test microphone availability"""
    try:
        import speech_recognition as sr
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            print("✅ Microphone detected")
            return True
    except Exception as e:
        print(f"❌ Microphone test failed: {e}")
        return False

def test_audio_output():
    """Test audio output"""
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        print(f"✅ Audio output devices detected: {len(devices)}")
        return True
    except Exception as e:
        print(f"❌ Audio output test failed: {e}")
        return False

def main():
    """Run all checks"""
    print("="*60)
    print("Voice Assistant - Setup Verification")
    print("="*60)
    print()
    
    all_checks = []
    
    print("1. Checking Python version...")
    all_checks.append(check_python_version())
    print()
    
    print("2. Checking dependencies...")
    all_checks.append(check_dependencies())
    print()
    
    print("3. Checking directory structure...")
    all_checks.append(check_directory_structure())
    print()
    
    print("4. Creating __init__.py files...")
    all_checks.append(check_init_files())
    print()
    
    print("5. Checking credentials...")
    all_checks.append(check_credentials())
    print()
    
    print("6. Testing microphone...")
    all_checks.append(test_microphone())
    print()
    
    print("7. Testing audio output...")
    all_checks.append(test_audio_output())
    print()
    
    print("="*60)
    if all(all_checks):
        print("✅ All checks passed! You're ready to run the assistant.")
        print("\nRun: python main.py")
    else:
        print("❌ Some checks failed. Please fix the issues above.")
    print("="*60)

if __name__ == "__main__":
    main()
# AI Voice Assistant for Real Estate

Production-grade voice assistant with Indian accent support for GR Constructions.

## Features

✅ **Natural conversation flow** with context awareness  
✅ **Barge-in support** - User can interrupt AI anytime  
✅ **Indian English accent** - Localized for Indian market  
✅ **Entity extraction** - Location, property type, budget, bedrooms  
✅ **Intent classification** - Understands user intentions  
✅ **Comprehensive logging** - Track all conversations  
✅ **Error handling** - Graceful fallbacks and retries  
✅ **Memory management** - Maintains conversation context  

## Project Structure

```
voice-assistant/
├── config/
│   ├── __init__.py
│   ├── settings.py              # Configuration settings
│   └── logging_config.py        # Logging setup
├── src/
│   ├── __init__.py
│   ├── audio/
│   │   ├── __init__.py
│   │   ├── audio_manager.py     # Audio playback with barge-in
│   │   └── speech_recognizer.py # Speech recognition
│   ├── clients/
│   │   ├── __init__.py
│   │   ├── groq_client.py       # Groq API client
│   │   └── google_tts_client.py # Google TTS client
│   ├── models/
│   │   ├── __init__.py
│   │   └── memory_manager.py    # Conversation memory
│   └── nlp/
│       ├── __init__.py
│       ├── entity_extractor.py  # Entity extraction
│       ├── intent_classifier.py # Intent classification
│       └── conversation_manager.py # Conversation flow
├── models/
│   └── intent_classifier.pkl    # Pre-trained ML model (optional)
├── logs/                        # Auto-generated log files
├── credentials/
│   └── google-tts-key.json     # Google credentials
├── main.py                      # Application entry point
├── requirements.txt
└── README.md
```

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup Google Cloud Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable **Text-to-Speech API**
4. Create a service account and download JSON key
5. Place the key at: `credentials/google-tts-key.json`

### 3. Get Groq API Key

1. Sign up at [Groq Console](https://console.groq.com/)
2. Generate API key
3. Update in `config/settings.py`

### 4. Configure Settings

Edit `config/settings.py`:

```python
# Update these paths
google_credentials_path: str = "path/to/your/google-tts-key.json"
groq_api_key: str = "your_groq_api_key_here"

# Adjust voice settings
voice_name: str = "en-IN-Neural2-A"  # Female voice
# Or use "en-IN-Neural2-C" for male voice
```

## Usage

### Run the Voice Assistant

```bash
python main.py
```

### Test Individual Components

```python
# Test TTS
from src.clients.google_tts_client import tts_client
audio, sr = tts_client.synthesize("Hello, this is a test")

# Test Entity Extraction
from src.nlp.entity_extractor import entity_extractor
entities = entity_extractor.extract_entities("I want 2BHK in Koramangala under 80 lakhs")
print(entities)

# Test Intent Classification
from src.nlp.intent_classifier import intent_classifier
intent = intent_classifier.classify("Hello, good morning")
print(intent)
```

## Configuration Options

### Voice Settings (`config/settings.py`)

```python
energy_threshold: int = 300           # Microphone sensitivity
pause_threshold: float = 0.8          # Pause detection
speaking_rate: float = 1.0            # TTS speed (0.5 - 2.0)
pitch: float = 0.0                    # Voice pitch (-20 to 20)
```

### Available Indian Voices

- `en-IN-Neural2-A` - Female (Recommended)
- `en-IN-Neural2-B` - Male
- `en-IN-Neural2-C` - Male
- `en-IN-Neural2-D` - Female
- `en-IN-Wavenet-A` - Female
- `en-IN-Wavenet-B` - Male
- `en-IN-Wavenet-C` - Male
- `en-IN-Wavenet-D` - Female

## Barge-in Feature

The assistant supports **barge-in** - users can interrupt the AI at any time:

- AI detects speech while talking
- Immediately stops current audio
- Processes user's new input
- Continues conversation naturally

This creates a more natural, human-like conversation experience.

## Conversation Flow

1. **Greeting** - AI introduces itself
2. **Entity Collection** - Asks for location, property type, budget
3. **Clarification** - Handles unclear responses
4. **Information Sharing** - Provides property details
5. **Closing** - Confirms and ends call gracefully

## Logging

Logs are automatically saved to `logs/` directory:

- `assistant_YYYYMMDD.log` - All logs
- `errors_YYYYMMDD.log` - Error logs only

Each conversation includes:
- Session ID for tracking
- Full transcript
- Extracted entities
- Intent classifications
- Timing information

## Error Handling

The assistant handles:
- Network failures (with retries)
- API timeouts
- Speech recognition errors
- Low confidence responses
- User silence/timeout
- Unexpected disconnections

## Customization

### Add New Intents

Edit `src/nlp/intent_classifier.py`:

```python
INTENTS = [
    "PROPERTY_INQUIRY",
    "YOUR_NEW_INTENT",  # Add here
    ...
]
```

### Add New Entities

Edit `src/models/memory_manager.py`:

```python
@dataclass
class ConversationMemory:
    # Add new fields
    preferred_floor: Optional[int] = None
    parking_required: Optional[bool] = None
```

### Modify Response Templates

Edit `src/nlp/conversation_manager.py`:

```python
def _handle_property_inquiry(self, memory: ConversationMemory) -> str:
    # Customize response logic
    return "Your custom response"
```

## Production Deployment

### Recommended Setup

1. **Use Docker** for containerization
2. **Add Database** - Store conversation history
3. **Set up Monitoring** - Prometheus + Grafana
4. **Enable HTTPS** - For secure API calls
5. **Add Load Balancer** - Handle multiple concurrent calls
6. **Implement Queue** - RabbitMQ or Redis for call queuing
7. **Add Analytics** - Track conversion metrics

### Environment Variables (Production)

```bash
export GROQ_API_KEY="your_key"
export GOOGLE_CREDENTIALS="/path/to/credentials.json"
export LOG_LEVEL="INFO"
export COMPANY_NAME="GR Constructions"
export AGENT_NAME="Maya"
```

### Docker Setup (Optional)

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

## Performance Optimization

- **Response Time**: Target < 500ms for TTS
- **Latency**: Use edge servers near users
- **Caching**: Cache common responses
- **Concurrent Calls**: Use async/await for scaling

## Troubleshooting

### No audio output
- Check `sounddevice` installation
- Verify audio drivers
- Try `python -m sounddevice` to test

### Speech recognition not working
- Check microphone permissions
- Adjust `energy_threshold` in settings
- Test with: `python -m speech_recognition`

### Google TTS errors
- Verify credentials path
- Check API is enabled
- Ensure billing is set up

### Groq API errors
- Verify API key is valid
- Check rate limits
- Ensure internet connectivity

## Support

For issues and questions:
- Check logs in `logs/` directory
- Review error messages carefully
- Ensure all dependencies are installed
- Verify API credentials are correct

## License

Proprietary - GR Constructions

## Version

**v1.0.0** - Production Ready
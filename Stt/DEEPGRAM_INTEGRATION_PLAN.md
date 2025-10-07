# Deepgram API Integration Plan

**Status**: Planning Phase
**Target**: Production-ready integration
**Date**: October 6, 2025

---

## 📚 Deepgram API Overview

### Products
1. **Pre-recorded Audio** (Batch transcription)
2. **Live Streaming** (Real-time transcription)
3. **Text-to-Speech** (not needed for this project)

### Key Features
- **Nova-2 Model**: Latest, most accurate model
- **Multi-language**: 30+ languages including EN, ZH, MS
- **Smart Formatting**: Automatic punctuation, capitalization
- **Speaker Diarization**: Identify different speakers
- **Search & Redaction**: Find/remove sensitive terms
- **Summarization**: AI-generated summaries

---

## 🔑 Authentication

### API Key Management
```python
# Environment variable (recommended for development)
DEEPGRAM_API_KEY=your_api_key_here

# Or programmatic
from deepgram import DeepgramClient
client = DeepgramClient(api_key="your_api_key")
```

### Best Practices
- **Never hardcode** API keys in source code
- Store in environment variables or encrypted config
- Use separate keys for dev/staging/production
- Rotate keys periodically

---

## 🐍 Python SDK (Latest: v3.x)

### Installation
```bash
pip install deepgram-sdk
```

### Basic Usage Pattern

#### Pre-recorded (Batch)
```python
from deepgram import DeepgramClient, PrerecordedOptions

client = DeepgramClient(api_key="YOUR_KEY")

with open("audio.mp3", "rb") as audio:
    source = {"buffer": audio.read()}

options = PrerecordedOptions(
    model="nova-2",
    language="en",
    smart_format=True,
    punctuate=True,
    diarize=False,
)

response = client.listen.prerecorded.v("1").transcribe_file(
    source, options
)

transcript = response["results"]["channels"][0]["alternatives"][0]["transcript"]
```

#### Live Streaming
```python
from deepgram import DeepgramClient, LiveOptions, LiveTranscriptionEvents

client = DeepgramClient(api_key="YOUR_KEY")

dg_connection = client.listen.live.v("1")

def on_message(self, result, **kwargs):
    transcript = result.channel.alternatives[0].transcript
    print(f"Transcript: {transcript}")

dg_connection.on(LiveTranscriptionEvents.Transcript, on_message)

options = LiveOptions(
    model="nova-2",
    language="en",
    smart_format=True,
    interim_results=True,
)

dg_connection.start(options)

# Send audio chunks
for chunk in audio_stream:
    dg_connection.send(chunk)

dg_connection.finish()
```

---

## 🌍 Language Support

### Supported Languages (Relevant)
| Language | Code | Nova-2 Support |
|----------|------|----------------|
| English (US) | `en-US` | ✅ Excellent |
| English (UK) | `en-GB` | ✅ Excellent |
| Chinese (Mandarin) | `zh-CN` | ✅ Excellent |
| Chinese (Traditional) | `zh-TW` | ✅ Good |
| Malay | `ms` | ✅ Good |

### Language Auto-detection
```python
options = PrerecordedOptions(
    model="nova-2",
    detect_language=True,  # Auto-detect
    smart_format=True,
)
```

---

## 💰 Pricing Model

### Free Tier
- **$200 credit** for new signups
- Equivalent to ~16,000 minutes of transcription
- No credit card required initially
- Expires after 3 months or $200 used

### Pay-as-you-go Pricing
| Feature | Cost |
|---------|------|
| Nova-2 Pre-recorded | $0.0125/min (~$0.75/hour) |
| Nova-2 Streaming | $0.0125/min (~$0.75/hour) |
| Base Model | $0.0043/min (~$0.26/hour) |

### Cost Calculation
```python
# Example: 10 hours of transcription per month
hours = 10
minutes = hours * 60  # 600 minutes
cost_nova2 = minutes * 0.0125  # $7.50/month
```

### Enterprise Plans
- Custom pricing for high volume
- Dedicated infrastructure
- SLA guarantees
- Priority support

---

## 📡 API Endpoints

### 1. Pre-recorded Transcription
```
POST https://api.deepgram.com/v1/listen
```

**Request:**
```python
{
    "url": "https://example.com/audio.mp3"  # Or buffer
}
```

**Parameters:**
- `model`: "nova-2" (recommended), "base", "enhanced"
- `language`: "en", "zh", "ms", etc.
- `smart_format`: true/false
- `punctuate`: true/false
- `diarize`: true/false
- `utterances`: true/false
- `detect_language`: true/false

**Response:**
```json
{
  "metadata": {
    "request_id": "...",
    "duration": 12.5,
    "channels": 1
  },
  "results": {
    "channels": [
      {
        "alternatives": [
          {
            "transcript": "Full transcript here...",
            "confidence": 0.95,
            "words": [
              {
                "word": "hello",
                "start": 0.0,
                "end": 0.5,
                "confidence": 0.98
              }
            ]
          }
        ]
      }
    ]
  }
}
```

### 2. Live Streaming
```
WSS wss://api.deepgram.com/v1/listen
```

**WebSocket Flow:**
1. Connect to WebSocket
2. Send configuration
3. Stream audio chunks (binary)
4. Receive real-time transcripts
5. Close connection

**Message Format:**
```json
// Partial result (interim)
{
  "channel": {
    "alternatives": [{
      "transcript": "Hello",
      "confidence": 0.8
    }]
  },
  "is_final": false
}

// Final result
{
  "channel": {
    "alternatives": [{
      "transcript": "Hello world",
      "confidence": 0.95
    }]
  },
  "is_final": true
}
```

---

## 🔧 Key Parameters Explained

### Model Selection
```python
model="nova-2"  # Recommended: Best accuracy
model="nova"    # Previous version
model="base"    # Faster, less accurate
model="enhanced"  # Older, being deprecated
```

### Smart Formatting
```python
smart_format=True  # Automatic punctuation, capitalization, number formatting
# Input: "hello world the price is ten dollars"
# Output: "Hello world. The price is $10."
```

### Diarization (Speaker Identification)
```python
diarize=True
# Identifies different speakers
# Output includes speaker labels: "Speaker 0:", "Speaker 1:"
```

### Utterances
```python
utterances=True
# Splits transcript into natural sentences/phrases
# Useful for subtitles or segmented output
```

### Interim Results (Streaming Only)
```python
interim_results=True
# Get partial results before final
# Good for real-time UI updates
```

---

## 📊 Response Format Details

### Confidence Scores
- Range: 0.0 to 1.0
- > 0.9: Very confident
- 0.7-0.9: Confident
- < 0.7: Less confident (may need review)

### Word-level Timestamps
```python
{
  "word": "hello",
  "start": 0.0,    # seconds
  "end": 0.5,      # seconds
  "confidence": 0.98
}
```

### Channel Support
- Mono: 1 channel
- Stereo: 2 channels (transcribed separately)
- Multi-channel: Up to 32 channels

---

## 🎯 Best Practices

### 1. Audio Quality
**Recommended:**
- Format: WAV, FLAC (lossless)
- Sample Rate: 16 kHz or higher
- Bit Depth: 16-bit or higher
- Channels: Mono (stereo if needed)

**Accepted:**
- MP3, M4A, OGG, WebM, MP4
- Sample Rate: 8 kHz minimum
- Will auto-convert internally

### 2. File Size Limits
- **Pre-recorded**: Up to 2 GB per file
- **Streaming**: Unlimited (keep connection alive)

### 3. Rate Limits
- **Pre-recorded**: 200 requests/minute
- **Streaming**: 500 concurrent connections
- Implement exponential backoff for retries

### 4. Error Handling
```python
from deepgram import DeepgramError

try:
    response = client.listen.prerecorded.v("1").transcribe_file(...)
except DeepgramError as e:
    if e.status == 401:
        # Invalid API key
    elif e.status == 429:
        # Rate limit exceeded
    elif e.status == 402:
        # Insufficient credits
    else:
        # Other error
```

### 5. Optimize Costs
- Use `model="base"` for less critical tasks
- Batch process audio files
- Cache results to avoid re-transcription
- Monitor usage via Deepgram console

### 6. Latency Optimization (Streaming)
- Send audio in small chunks (100-200ms)
- Use `interim_results=True` for faster feedback
- Keep WebSocket connection alive
- Handle reconnection gracefully

---

## 🔐 Account Management

### Get Account Balance
```python
import requests

headers = {
    "Authorization": f"Token {api_key}"
}

response = requests.get(
    "https://api.deepgram.com/v1/projects",
    headers=headers
)

projects = response.json()["projects"]
project_id = projects[0]["project_id"]

balance_response = requests.get(
    f"https://api.deepgram.com/v1/projects/{project_id}/balances",
    headers=headers
)

balance = balance_response.json()["balances"][0]["amount"]
print(f"Balance: ${balance:.2f}")
```

### Usage Tracking
```python
# Get usage for current month
usage_response = requests.get(
    f"https://api.deepgram.com/v1/projects/{project_id}/usage",
    headers=headers,
    params={
        "start": "2025-10-01",
        "end": "2025-10-31"
    }
)

usage = usage_response.json()
total_minutes = sum([req["duration"] for req in usage["requests"]]) / 60
total_cost = total_minutes * 0.0125  # Nova-2 pricing
```

---

## 🛠️ Integration Plan for UniqGuru STT

### Phase 1: Basic Integration
1. **API Key Management**
   - Add key input in Settings tab
   - Validate key on save
   - Store encrypted in config

2. **Batch Transcription**
   - Implement file upload
   - Show progress bar
   - Display results in GUI

3. **Error Handling**
   - Invalid key detection
   - Rate limit handling
   - Insufficient credits warning

### Phase 2: Advanced Features
4. **Live Streaming**
   - WebSocket connection
   - Real-time transcript updates
   - Interim results display

5. **Usage Tracking**
   - Show account balance
   - Track session usage
   - Estimate costs

6. **Multi-language**
   - Language selector
   - Auto-detection option
   - Validation for supported languages

### Phase 3: Optimization
7. **Caching**
   - Cache results (hash-based)
   - Avoid re-transcription
   - Local storage of past results

8. **Performance**
   - Async operations
   - Background processing
   - Progress callbacks

9. **User Experience**
   - Clear status indicators
   - Estimated time remaining
   - Cancel/retry options

---

## 📝 Sample Implementation Checklist

### Setup
- [ ] Sign up for Deepgram account
- [ ] Get API key ($200 free credit)
- [ ] Install SDK: `pip install deepgram-sdk`
- [ ] Test basic transcription

### Code Integration
- [ ] Create `deepgram_client.py` wrapper
- [ ] Implement batch transcription
- [ ] Implement streaming transcription
- [ ] Add error handling
- [ ] Add progress tracking

### GUI Integration
- [ ] Add API key input field
- [ ] Add key validation button
- [ ] Display account balance
- [ ] Show usage statistics
- [ ] Add language selector
- [ ] Implement file upload
- [ ] Add start/stop streaming buttons

### Testing
- [ ] Test with English audio
- [ ] Test with Chinese audio
- [ ] Test with Malay audio
- [ ] Test error scenarios (invalid key, no credits)
- [ ] Test large files (> 1 hour)
- [ ] Test streaming with live mic

### Documentation
- [ ] Update README with Deepgram setup
- [ ] Add API key security notes
- [ ] Document cost estimates
- [ ] Add troubleshooting guide

---

## 🚀 Quick Start Guide

### For Developers

1. **Get API Key**
   ```bash
   # Sign up at https://console.deepgram.com
   # Copy API key from dashboard
   ```

2. **Install SDK**
   ```bash
   pip install deepgram-sdk
   ```

3. **Test Connection**
   ```python
   from deepgram import DeepgramClient

   client = DeepgramClient(api_key="YOUR_KEY")

   # Test with URL
   source = {"url": "https://dpgr.am/spacewalk.wav"}
   response = client.listen.prerecorded.v("1").transcribe_url(
       source,
       {"model": "nova-2", "smart_format": True}
   )

   print(response["results"]["channels"][0]["alternatives"][0]["transcript"])
   ```

### For Users

1. **Sign Up**
   - Visit https://console.deepgram.com
   - Create account (no credit card needed for $200 credit)

2. **Get API Key**
   - Go to dashboard
   - Click "Create API Key"
   - Copy key to clipboard

3. **Configure in UniqGuru STT**
   - Open Settings tab
   - Paste API key
   - Click "Validate"
   - Start using online transcription

---

## 📚 Resources

- **Official Docs**: https://developers.deepgram.com
- **Python SDK**: https://github.com/deepgram/deepgram-python-sdk
- **API Reference**: https://developers.deepgram.com/reference
- **Pricing**: https://deepgram.com/pricing
- **Community**: https://discord.gg/deepgram

---

## 🎯 Success Criteria

- [ ] API integration works for all 3 languages
- [ ] Balance display updates in real-time
- [ ] Usage tracking shows accurate costs
- [ ] Streaming has < 500ms latency
- [ ] Error handling is graceful and informative
- [ ] Users can easily configure API key
- [ ] Documentation is clear and complete

---

**Status**: ✅ Plan Complete - Ready for Implementation

**Next Steps**:
1. Review this plan
2. Approve implementation approach
3. Begin Phase 1 (Basic Integration)
4. Test with free credit
5. Deploy to production

---

*Last Updated: October 6, 2025*

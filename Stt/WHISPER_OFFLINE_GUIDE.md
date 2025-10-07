# Whisper Offline Speech-to-Text Guide

## Overview
The `whisper_offline.py` module provides high-accuracy offline speech-to-text transcription using the faster-whisper library. No internet connection or API keys required after initial model download.

## Installation

```bash
pip install faster-whisper torch numpy
```

Or install all dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

```python
from src.whisper_offline import WhisperOfflineClient

# Initialize client (auto-detects GPU/CPU)
client = WhisperOfflineClient(model_size="large-v3")

# Transcribe a file
result = client.transcribe_file("path/to/audio.wav", language="en")

if result["success"]:
    print(f"Transcript: {result['text']}")
    print(f"Confidence: {result['confidence']:.2%}")
    print(f"Duration: {result['duration']:.2f}s")
else:
    print(f"Error: {result['error']}")
```

### Advanced Usage

#### 1. With Progress Callback

```python
def progress_callback(percent):
    print(f"Progress: {percent}%")

result = client.transcribe_file(
    "long_audio.mp3",
    language="en",
    progress_callback=progress_callback
)
```

#### 2. Transcribe Audio Data from Memory

```python
# From recorded audio bytes
result = client.transcribe_audio_data(
    audio_bytes=audio_data,
    sample_rate=16000,
    language="zh"
)
```

#### 3. Custom Configuration

```python
# Force CPU usage with int8
client = WhisperOfflineClient(
    model_size="large-v3",
    device="cpu",
    compute_type="int8",
    download_root="/custom/path/models"
)
```

## Supported Features

### Languages
- English (`en`)
- Chinese (`zh`)
- Malay (`ms`)

### Audio Formats
- WAV, MP3, M4A, FLAC, OGG
- OPUS, WebM, MP4, AAC, WMA

### Hardware Auto-Detection
- **GPU Available**: Uses CUDA with float16 for maximum speed
- **CPU Only**: Uses int8 quantization for efficiency

## API Reference

### WhisperOfflineClient

#### `__init__(model_size, device, compute_type, download_root, num_workers)`
Initialize the client.

**Parameters:**
- `model_size` (str): Model size, default "large-v3"
- `device` (str): "cuda", "cpu", or None for auto-detect
- `compute_type` (str): "int8", "float16", or None for auto-detect
- `download_root` (str): Custom model directory
- `num_workers` (int): Parallel processing workers

#### `transcribe_file(file_path, language, progress_callback)`
Transcribe an audio file.

**Returns:**
```python
{
    "text": str,           # Full transcript
    "confidence": float,   # Average confidence (0.0-1.0)
    "duration": float,     # Audio duration in seconds
    "language": str,       # Language code
    "success": bool,       # True if successful
    "error": str|None      # Error message if failed
}
```

#### `transcribe_audio_data(audio_bytes, sample_rate, language, progress_callback)`
Transcribe audio from memory.

**Parameters:**
- `audio_bytes`: Audio data in WAV format or raw PCM
- `sample_rate`: Sample rate (e.g., 16000, 44100)
- `language`: Language code
- `progress_callback`: Optional progress function

#### `is_model_downloaded()`
Check if model is already downloaded.

#### `download_model()`
Download model if not present (happens automatically on first use).

#### `get_model_info()`
Get current model configuration details.

## Command-Line Usage

```bash
# Basic transcription
python3 src/whisper_offline.py samples/english_sample.wav

# With language specification
python3 src/whisper_offline.py samples/chinese_sample.mp3 zh

# Malay transcription
python3 src/whisper_offline.py samples/malay_sample.m4a ms
```

## Performance Optimization

### GPU Acceleration
If CUDA is available, the model automatically uses GPU with float16 precision for 4-8x faster transcription.

### CPU Optimization
On CPU, int8 quantization provides 2-3x speedup with minimal accuracy loss.

### Model Size Trade-offs
- `large-v3`: Best accuracy, slower (recommended for production)
- `medium`: Good balance, 2x faster
- `small`: Fast, suitable for real-time applications
- `tiny`: Very fast, lower accuracy

## Error Handling

All methods return a standardized dict with `success` and `error` fields:

```python
result = client.transcribe_file("audio.wav", "en")

if not result["success"]:
    if "not found" in result["error"]:
        print("File doesn't exist")
    elif "Unsupported" in result["error"]:
        print("Format or language not supported")
    else:
        print(f"Transcription failed: {result['error']}")
```

## Thread Safety

The client is thread-safe. Multiple threads can share a single instance:

```python
import threading

client = WhisperOfflineClient()

def transcribe_task(file_path):
    result = client.transcribe_file(file_path, "en")
    # Process result...

threads = [
    threading.Thread(target=transcribe_task, args=(f,))
    for f in audio_files
]

for t in threads:
    t.start()
```

## Best Practices

1. **Reuse Client Instance**: Initialize once, transcribe many times
2. **Check Format**: Use `is_supported_format()` before transcription
3. **Handle Errors**: Always check `result["success"]`
4. **Progress Tracking**: Use callbacks for long files
5. **Language Detection**: Specify language for better accuracy
6. **Model Caching**: First run downloads model (~3GB), subsequent runs are instant

## Troubleshooting

### Model Download Fails
```python
# Specify custom download location
client = WhisperOfflineClient(download_root="/path/with/space")
```

### Out of Memory (GPU)
```python
# Force CPU usage
client = WhisperOfflineClient(device="cpu")
```

### Slow Transcription
```python
# Use smaller model
client = WhisperOfflineClient(model_size="medium")
```

## Comparison with Deepgram

| Feature | Whisper Offline | Deepgram Batch |
|---------|----------------|----------------|
| Internet Required | No (after download) | Yes |
| API Key Required | No | Yes |
| Cost | Free | Pay per usage |
| Languages | 3 (en, zh, ms) | 30+ |
| Accuracy | Very High | Very High |
| Speed (GPU) | Fast | Very Fast |
| Privacy | 100% Local | Cloud-based |

## Integration Example

```python
# Fallback pattern: Try Deepgram, fallback to Whisper
from src.deepgram_batch import DeepgramBatchClient
from src.whisper_offline import WhisperOfflineClient

def transcribe_with_fallback(file_path, language="en"):
    # Try Deepgram first (faster if available)
    try:
        deepgram = DeepgramBatchClient(api_key)
        result = deepgram.transcribe_file(file_path, language)
        if result["success"]:
            return result
    except:
        pass

    # Fallback to offline Whisper
    whisper = WhisperOfflineClient()
    return whisper.transcribe_file(file_path, language)
```

## License
This implementation uses faster-whisper (MIT License) and OpenAI Whisper models (MIT License).

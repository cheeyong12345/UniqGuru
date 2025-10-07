# UniqGuru STT Dual-Engine Architecture

**Version:** 1.0
**Last Updated:** 2025-10-06
**Status:** Production-Grade Design

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [System Architecture Diagram](#system-architecture-diagram)
3. [Engine Abstraction Layer](#engine-abstraction-layer)
4. [Unified API Interface](#unified-api-interface)
5. [Performance Considerations](#performance-considerations)
6. [User Experience Flow](#user-experience-flow)
7. [Error Handling Strategy](#error-handling-strategy)
8. [Caching Strategy](#caching-strategy)
9. [Memory Management](#memory-management)
10. [Threading Model](#threading-model)
11. [GPU Acceleration Detection](#gpu-acceleration-detection)
12. [Implementation Guide](#implementation-guide)

---

## Architecture Overview

### Design Goals

1. **Dual-Engine Support**: Seamless switching between offline (faster-whisper) and online (Deepgram) STT
2. **Production-Grade Performance**: Handle large files (up to 1 hour) with real-time progress updates
3. **Resource Efficiency**: Intelligent memory management for large models (Whisper large-v3)
4. **Graceful Degradation**: Fallback mechanisms when primary engine unavailable
5. **Non-Blocking UI**: Threading model ensures responsive user interface
6. **Extensibility**: Easy to add new STT engines in the future

### Key Components

- **STT Engine Base**: Abstract interface for all engines
- **Offline Engine**: faster-whisper with large-v3 model
- **Online Engine**: Deepgram API client
- **Engine Manager**: Orchestrates engine selection and lifecycle
- **Progress Tracker**: Real-time transcription progress
- **Resource Manager**: GPU detection and memory optimization
- **Cache Manager**: Model caching and result caching

---

## System Architecture Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        UI[User Interface / CLI]
        API[Unified STT API]
    end

    subgraph "Engine Management Layer"
        EM[Engine Manager]
        RT[Resource Tracker]
        CM[Cache Manager]
        PM[Progress Monitor]
    end

    subgraph "Engine Abstraction Layer"
        BASE[STTEngineBase - Abstract Class]
    end

    subgraph "Engine Implementations"
        WHISPER[WhisperEngine - Offline]
        DEEPGRAM[DeepgramEngine - Online]
        FUTURE[Future Engines...]
    end

    subgraph "Infrastructure"
        GPU[GPU Detection]
        MEM[Memory Manager]
        THR[Thread Pool]
        CACHE[(Model Cache)]
    end

    subgraph "External Resources"
        MODEL[faster-whisper Model Files]
        DGAPI[Deepgram API]
    end

    UI --> API
    API --> EM
    EM --> RT
    EM --> CM
    EM --> PM
    EM --> BASE

    BASE --> WHISPER
    BASE --> DEEPGRAM
    BASE --> FUTURE

    WHISPER --> GPU
    WHISPER --> MEM
    WHISPER --> THR
    WHISPER --> MODEL
    WHISPER --> CACHE

    DEEPGRAM --> THR
    DEEPGRAM --> DGAPI

    RT --> GPU
    RT --> MEM

    style BASE fill:#f9f,stroke:#333,stroke-width:3px
    style EM fill:#bbf,stroke:#333,stroke-width:2px
    style WHISPER fill:#bfb,stroke:#333,stroke-width:2px
    style DEEPGRAM fill:#bfb,stroke:#333,stroke-width:2px
```

### Component Interactions

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant EngineManager
    participant WhisperEngine
    participant DeepgramEngine
    participant GPU

    User->>UI: Select Engine & Upload File
    UI->>EngineManager: request_transcription(file, engine_type)

    alt Offline Selected
        EngineManager->>GPU: detect_gpu()
        GPU-->>EngineManager: gpu_info
        EngineManager->>WhisperEngine: initialize(use_gpu=True)
        WhisperEngine->>WhisperEngine: load_model_cached()
        WhisperEngine-->>EngineManager: status=READY
        EngineManager->>WhisperEngine: transcribe_file(progress_callback)
        loop Every 5 seconds processed
            WhisperEngine->>UI: progress_update(40%)
        end
        WhisperEngine-->>EngineManager: TranscriptionResult
    else Online Selected
        EngineManager->>DeepgramEngine: initialize()
        DeepgramEngine->>DeepgramEngine: validate_api_key()
        DeepgramEngine-->>EngineManager: status=READY
        EngineManager->>DeepgramEngine: transcribe_file()
        DeepgramEngine->>DeepgramEngine: upload_and_process()
        DeepgramEngine-->>EngineManager: TranscriptionResult
    end

    EngineManager-->>UI: display_result()
    UI-->>User: Show Transcript
```

---

## Engine Abstraction Layer

### Design Pattern: Strategy + Template Method

The `STTEngineBase` abstract class defines the contract that all engines must implement:

```python
# Located at: /home/amd/UniqGuru/Stt/src/stt_engine_base.py

class STTEngineBase(ABC):
    """
    Abstract base class ensuring consistent interface across engines

    Key Methods:
    - initialize() -> bool
    - transcribe_file(...) -> TranscriptionResult
    - is_available() -> bool
    - get_supported_formats() -> List[str]
    - get_estimated_memory_usage() -> int
    - cleanup()
    """
```

### Key Design Decisions

1. **Unified Result Type**: `TranscriptionResult` dataclass standardizes output
2. **Progress Callbacks**: All engines support real-time progress updates
3. **Thread Safety**: Built-in locking mechanisms for concurrent operations
4. **Cancellation Support**: Graceful cancellation via threading.Event
5. **Resource Awareness**: Engines report memory requirements upfront

### Engine Lifecycle States

```
UNINITIALIZED -> INITIALIZING -> READY -> PROCESSING -> READY
                      |                        |
                      v                        v
                    ERROR                  ERROR
                      |                        |
                      v                        v
                 UNAVAILABLE              UNAVAILABLE
```

---

## Unified API Interface

### Engine Manager Design

The `EngineManager` provides a single entry point for all transcription operations:

```python
# File: /home/amd/UniqGuru/Stt/src/engine_manager.py (to be created)

class EngineManager:
    """
    Centralized manager for all STT engines

    Responsibilities:
    - Engine selection and initialization
    - Resource allocation and monitoring
    - Automatic fallback on failure
    - Progress aggregation
    """

    def __init__(self, config: Dict):
        self.engines = {}
        self.active_engine = None
        self.config = config
        self.resource_tracker = ResourceTracker()
        self.cache_manager = CacheManager()

    def get_engine(self, engine_type: EngineType) -> STTEngineBase:
        """Get or create engine instance"""

    def transcribe(
        self,
        file_path: str,
        engine_preference: EngineType,
        language: str = "en",
        auto_fallback: bool = True,
        progress_callback: Optional[Callable] = None
    ) -> TranscriptionResult:
        """
        Main transcription method with automatic fallback

        Flow:
        1. Validate file exists and format supported
        2. Check if preferred engine is available
        3. Initialize engine if needed
        4. Start transcription in background thread
        5. Monitor progress and update UI
        6. On failure, try fallback engine if enabled
        7. Return standardized result
        """
```

### API Usage Examples

#### Example 1: Simple Transcription (Offline)

```python
from src.engine_manager import EngineManager
from src.stt_engine_base import EngineType

# Initialize manager
manager = EngineManager({
    "whisper_model": "large-v3",
    "whisper_device": "cuda",
    "deepgram_api_key": "your-key-here"
})

# Transcribe with offline engine
result = manager.transcribe(
    file_path="/path/to/audio.wav",
    engine_preference=EngineType.OFFLINE,
    language="en"
)

if result.success:
    print(f"Transcript: {result.text}")
    print(f"Duration: {result.duration:.2f}s")
    print(f"Processing time: {result.processing_time:.2f}s")
    print(f"Real-time factor: {result.real_time_factor:.2f}x")
else:
    print(f"Error: {result.error}")
```

#### Example 2: With Progress Callback

```python
def on_progress(progress: TranscriptionProgress):
    print(f"Progress: {progress.percentage:.1f}% - {progress.status_message}")

result = manager.transcribe(
    file_path="/path/to/long_audio.mp3",
    engine_preference=EngineType.OFFLINE,
    language="en",
    progress_callback=on_progress
)
```

#### Example 3: With Automatic Fallback

```python
# Try offline first, fallback to online if unavailable
result = manager.transcribe(
    file_path="/path/to/audio.wav",
    engine_preference=EngineType.OFFLINE,
    auto_fallback=True  # Will use Deepgram if Whisper unavailable
)

print(f"Used engine: {result.engine_name}")
```

#### Example 4: Batch Processing

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

files = ["audio1.wav", "audio2.wav", "audio3.wav"]

def transcribe_file(file_path):
    return manager.transcribe(
        file_path=file_path,
        engine_preference=EngineType.ONLINE  # Faster for batch
    )

with ThreadPoolExecutor(max_workers=3) as executor:
    results = list(executor.map(transcribe_file, files))

for file, result in zip(files, results):
    print(f"{file}: {result.text[:50]}...")
```

---

## Performance Considerations

### Challenge: Whisper Large-v3 is Slow

The large-v3 model is powerful but computationally expensive:

- **Model Size**: ~3 GB
- **VRAM Usage**: 4-10 GB (depending on audio length)
- **CPU Processing**: 10-30x real-time (1 min audio = 10-30 min processing)
- **GPU Processing**: 0.2-1.5x real-time with CUDA

### Optimization Strategies

#### 1. GPU Acceleration (Primary Optimization)

```python
# Automatic GPU detection and utilization
class WhisperEngine(STTEngineBase):
    def __init__(self, model_size="large-v3", device="auto"):
        if device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"

        # Use compute_type for optimal performance
        if device == "cuda":
            compute_type = "float16"  # 2x faster, minimal accuracy loss
        else:
            compute_type = "int8"  # Quantized for CPU
```

**Expected Performance**:
- GPU (RTX 3060+): 0.3-0.8x real-time
- GPU (GTX 1660+): 1.0-2.0x real-time
- CPU (8-core): 15-25x real-time

#### 2. Model Quantization

```python
# Use smaller precision for faster inference
compute_types = {
    "cuda": "float16",      # Best for GPU
    "cpu": "int8",          # Best for CPU
    "cpu_high_quality": "int8_float16"  # Slower but better quality
}
```

**Impact**:
- float16: 40-50% faster, negligible quality loss
- int8: 60-70% faster, minimal quality loss

#### 3. Batch Size Optimization

```python
# Process audio in optimal chunks
class WhisperEngine:
    def transcribe_file(self, file_path, ...):
        # Load audio in 30-second chunks for progress updates
        # but process with optimal batch size
        batch_seconds = 30
        beam_size = 1  # Faster, beam_size=5 for better quality
```

#### 4. VAD (Voice Activity Detection) Pre-filtering

```python
# Skip silence to reduce processing time
from faster_whisper import WhisperModel

model = WhisperModel(
    model_size,
    device=device,
    compute_type=compute_type,
    vad_filter=True,  # Automatically skip silence
    vad_parameters=dict(
        min_silence_duration_ms=500,
        speech_pad_ms=400
    )
)
```

**Impact**: 30-50% faster on audio with significant silence

#### 5. Lazy Model Loading

```python
# Don't load model until first transcription
class WhisperEngine:
    def initialize(self):
        # Only validate model files exist
        self.model = None
        return True

    def _ensure_model_loaded(self):
        if self.model is None:
            self.model = self._load_model_cached()
```

### Performance Benchmarks (Expected)

| Audio Length | GPU (RTX 3060) | GPU (GTX 1660) | CPU (8-core) | Deepgram API |
|--------------|----------------|----------------|--------------|--------------|
| 1 minute     | 20-40s         | 60-120s        | 10-15 min    | 2-5s         |
| 10 minutes   | 3-7 min        | 10-20 min      | 1.5-2.5 hrs  | 5-15s        |
| 30 minutes   | 10-25 min      | 30-60 min      | 5-8 hrs      | 10-30s       |
| 60 minutes   | 20-50 min      | 1-2 hrs        | 10-16 hrs    | 20-60s       |

### Recommendation: Hybrid Strategy

```python
# Intelligent engine selection based on file length and hardware
def auto_select_engine(file_path: str, available_engines: List[str]) -> str:
    duration = get_audio_duration(file_path)
    has_gpu = torch.cuda.is_available()

    if duration > 600 and not has_gpu:  # >10 min on CPU
        return "deepgram"  # Use online for long files on CPU
    elif duration < 180 and has_gpu:  # <3 min on GPU
        return "whisper"   # Use offline for short files on GPU
    else:
        return user_preference  # Let user decide
```

---

## User Experience Flow

### Engine Selection Workflow

```mermaid
flowchart TD
    Start[User Opens App] --> CheckEngines[Check Available Engines]
    CheckEngines --> GPUCheck{GPU Available?}

    GPUCheck -->|Yes| OfflinePrimary[Recommend Offline - Fast]
    GPUCheck -->|No| CheckDuration{Audio Duration?}

    CheckDuration -->|< 5 min| OfflineOK[Offline OK - Slower]
    CheckDuration -->|> 5 min| OnlinePrimary[Recommend Online - Fast]

    OfflinePrimary --> UserChoice[User Selects Engine]
    OfflineOK --> UserChoice
    OnlinePrimary --> UserChoice

    UserChoice --> OfflineSelected{Selected Offline?}

    OfflineSelected -->|Yes| CheckModel{Model Downloaded?}
    OfflineSelected -->|No| CheckAPIKey{API Key Valid?}

    CheckModel -->|Yes| StartOffline[Start Whisper]
    CheckModel -->|No| DownloadPrompt[Prompt: Download Model]

    DownloadPrompt --> DownloadChoice{Download?}
    DownloadChoice -->|Yes| Download[Download large-v3]
    DownloadChoice -->|No| FallbackOnline[Use Deepgram Instead]

    Download --> StartOffline

    CheckAPIKey -->|Yes| StartOnline[Start Deepgram]
    CheckAPIKey -->|No| KeyPrompt[Prompt: Enter API Key]

    KeyPrompt --> KeyEntered{Key Entered?}
    KeyEntered -->|Yes| StartOnline
    KeyEntered -->|No| FallbackOffline[Use Whisper Instead]

    StartOffline --> ShowProgress[Show Progress Bar]
    StartOnline --> ShowProgress
    FallbackOnline --> ShowProgress
    FallbackOffline --> ShowProgress

    ShowProgress --> Complete[Display Transcript]
    Complete --> SaveOption[Option to Save/Export]
    SaveOption --> End[Done]
```

### UI States and Messages

#### 1. Initial State
```
┌─────────────────────────────────────┐
│  UniqGuru Speech-to-Text            │
├─────────────────────────────────────┤
│  Engine Status:                     │
│  ● Offline (Whisper large-v3)       │
│    Status: Ready ✓                  │
│    GPU: CUDA (RTX 3060)             │
│    Speed: ~0.5x real-time           │
│                                      │
│  ● Online (Deepgram API)            │
│    Status: Ready ✓                  │
│    Speed: ~0.1x real-time           │
│                                      │
│  [Select Engine: ▼ Auto-Select]     │
│  [Choose File...]                   │
└─────────────────────────────────────┘
```

#### 2. Processing State (Offline)
```
┌─────────────────────────────────────┐
│  Transcribing with Whisper...       │
├─────────────────────────────────────┤
│  File: meeting_recording.wav        │
│  Duration: 15:23                    │
│  Language: English                  │
│                                      │
│  Progress: ████████░░░░░░░ 52%      │
│  Processed: 8:01 / 15:23            │
│  Time elapsed: 4m 12s               │
│  Estimated remaining: 3m 48s        │
│                                      │
│  Current segment:                   │
│  "...and that's why I believe we    │
│   should proceed with the proposal" │
│                                      │
│  [Cancel]                           │
└─────────────────────────────────────┘
```

#### 3. Processing State (Online)
```
┌─────────────────────────────────────┐
│  Transcribing with Deepgram...      │
├─────────────────────────────────────┤
│  File: interview.mp3                │
│  Duration: 45:12                    │
│  Language: English                  │
│                                      │
│  Status: Uploading to Deepgram...   │
│  Progress: ████████████░ 85%        │
│                                      │
│  [Cancel]                           │
└─────────────────────────────────────┘
```

#### 4. Completion State
```
┌─────────────────────────────────────┐
│  Transcription Complete ✓           │
├─────────────────────────────────────┤
│  Engine: Whisper large-v3 (GPU)     │
│  Duration: 15:23                    │
│  Processing Time: 7m 54s            │
│  Real-time Factor: 0.51x            │
│  Confidence: 94%                    │
│                                      │
│  Transcript (2,847 words):          │
│  ┌───────────────────────────────┐  │
│  │ Hello everyone, welcome to... │  │
│  │ [Full transcript here]        │  │
│  └───────────────────────────────┘  │
│                                      │
│  [Copy to Clipboard] [Save as TXT]  │
│  [Save as SRT] [New Transcription]  │
└─────────────────────────────────────┘
```

#### 5. Error State with Fallback
```
┌─────────────────────────────────────┐
│  Whisper Engine Unavailable         │
├─────────────────────────────────────┤
│  Error: Model files not found       │
│                                      │
│  The large-v3 model needs to be     │
│  downloaded (2.9 GB).               │
│                                      │
│  Options:                           │
│  1. Download model now (10-15 min)  │
│  2. Use Deepgram API instead        │
│                                      │
│  [Download Model] [Use Deepgram]    │
│  [Cancel]                           │
└─────────────────────────────────────┘
```

### User Preference Configuration

```yaml
# config.yaml
stt:
  default_engine: "auto"  # auto, whisper, deepgram

  auto_selection:
    short_audio_threshold: 300  # seconds
    use_offline_if_gpu: true
    use_online_for_long_cpu: true

  whisper:
    model_size: "large-v3"
    device: "auto"  # auto, cuda, cpu
    compute_type: "auto"  # auto, float16, int8
    language: "en"
    beam_size: 5  # 1-10, higher = better quality but slower
    vad_filter: true

  deepgram:
    model: "nova-2"
    smart_format: true
    punctuate: true
    diarize: false

  ui:
    show_live_segments: true
    update_interval_seconds: 2
    show_performance_metrics: true
```

---

## Error Handling Strategy

### Error Categories

#### 1. Initialization Errors

```python
class EngineInitializationError(Exception):
    """Raised when engine cannot be initialized"""
    pass

# Handling
try:
    engine.initialize()
except EngineInitializationError as e:
    if auto_fallback:
        fallback_engine = get_fallback_engine()
        result = fallback_engine.transcribe(...)
    else:
        show_error_dialog(str(e))
```

#### 2. Resource Errors (Memory, GPU)

```python
class InsufficientResourceError(Exception):
    """Raised when insufficient memory/GPU resources"""
    pass

# Pre-flight check
def pre_flight_check(engine: STTEngineBase, file_path: str):
    estimated_memory = engine.get_estimated_memory_usage()
    available_memory = get_available_memory()

    if estimated_memory > available_memory * 0.8:  # 80% threshold
        raise InsufficientResourceError(
            f"Insufficient memory: need {estimated_memory/1e9:.1f}GB, "
            f"have {available_memory/1e9:.1f}GB available"
        )
```

#### 3. File Errors

```python
class FileProcessingError(Exception):
    """Raised when file cannot be processed"""
    pass

# Validation chain
def validate_file(file_path: str, engine: STTEngineBase):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not engine._check_supported_format(file_path):
        supported = ", ".join(engine.get_supported_formats())
        raise FileProcessingError(
            f"Unsupported format. Supported: {supported}"
        )

    file_size = os.path.getsize(file_path)
    if file_size > 2 * 1024**3:  # 2 GB limit
        raise FileProcessingError(
            f"File too large: {file_size/1e9:.1f}GB (max 2GB)"
        )
```

#### 4. Network Errors (Online Engine)

```python
import requests
from requests.exceptions import Timeout, ConnectionError

def transcribe_online(file_path: str):
    try:
        result = deepgram_client.transcribe_file(file_path)
        return result
    except Timeout:
        return TranscriptionResult(
            text="", success=False,
            error="Request timed out. Check your internet connection."
        )
    except ConnectionError:
        return TranscriptionResult(
            text="", success=False,
            error="Connection failed. Check network and API endpoint."
        )
    except Exception as e:
        return TranscriptionResult(
            text="", success=False,
            error=f"API error: {str(e)}"
        )
```

### Error Recovery Flow

```mermaid
flowchart TD
    Start[Start Transcription] --> TryPrimary[Try Primary Engine]
    TryPrimary --> Success{Success?}

    Success -->|Yes| Return[Return Result]
    Success -->|No| CheckError{Error Type?}

    CheckError -->|Initialization| CheckFallback{Fallback Enabled?}
    CheckError -->|Resource| ReduceQuality[Try Lower Quality]
    CheckError -->|Network| Retry{Retry Count < 3?}
    CheckError -->|File| ShowError[Show Error to User]

    CheckFallback -->|Yes| UseFallback[Use Fallback Engine]
    CheckFallback -->|No| ShowError

    ReduceQuality --> TryAgain[Try Again]
    TryAgain --> Success2{Success?}
    Success2 -->|Yes| Return
    Success2 -->|No| CheckFallback

    Retry -->|Yes| Wait[Wait 2s]
    Retry -->|No| CheckFallback
    Wait --> TryPrimary

    UseFallback --> FallbackSuccess{Success?}
    FallbackSuccess -->|Yes| Return
    FallbackSuccess -->|No| ShowError

    ShowError --> End[End with Error]
    Return --> End
```

### Graceful Degradation Table

| Failure Scenario | Primary Action | Fallback Action | User Message |
|------------------|----------------|-----------------|--------------|
| Whisper model missing | Prompt download | Use Deepgram | "Model not found. Download or use online?" |
| GPU unavailable | Use CPU | User Deepgram for long files | "Using CPU (slower). Consider online for faster processing." |
| Insufficient memory | Reduce model size | Use Deepgram | "Insufficient memory. Using online engine." |
| Deepgram API key invalid | Prompt for key | Use Whisper | "API key invalid. Using offline engine." |
| Network timeout | Retry 3x | Use Whisper | "Network error. Switching to offline engine." |
| File format unsupported | Convert audio | Show error | "Unsupported format. Please convert to WAV/MP3." |

---

## Caching Strategy

### Multi-Level Caching

#### Level 1: Model Caching (Offline Engine)

```python
# Global model cache to avoid reloading
_MODEL_CACHE = {}
_CACHE_LOCK = threading.Lock()

class WhisperEngine(STTEngineBase):
    def _load_model_cached(self):
        """Load model from cache or disk"""
        cache_key = f"{self.model_size}_{self.device}_{self.compute_type}"

        with _CACHE_LOCK:
            if cache_key in _MODEL_CACHE:
                logger.info(f"Using cached model: {cache_key}")
                return _MODEL_CACHE[cache_key]

            logger.info(f"Loading model from disk: {cache_key}")
            model = WhisperModel(
                model_size_or_path=self.model_size,
                device=self.device,
                compute_type=self.compute_type,
                download_root=self.model_cache_dir
            )

            _MODEL_CACHE[cache_key] = model
            return model

    def cleanup(self):
        """Keep model in cache for next use"""
        # Don't delete from cache, just mark as inactive
        self.model = None  # Release reference
```

**Benefits**:
- First load: 10-30 seconds
- Subsequent loads: <1 second
- Persist across application restarts (disk cache)

#### Level 2: Result Caching

```python
import hashlib
import json
from pathlib import Path

class CacheManager:
    def __init__(self, cache_dir: str = ".cache/transcriptions"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def get_cache_key(self, file_path: str, language: str, engine: str) -> str:
        """Generate cache key from file hash + params"""
        with open(file_path, 'rb') as f:
            # Hash first and last 1MB to avoid full file read
            first_mb = f.read(1024 * 1024)
            f.seek(-1024 * 1024, 2)
            last_mb = f.read(1024 * 1024)

        content_hash = hashlib.sha256(first_mb + last_mb).hexdigest()[:16]
        return f"{content_hash}_{language}_{engine}.json"

    def get_cached_result(self, file_path: str, language: str, engine: str) -> Optional[TranscriptionResult]:
        """Retrieve cached result if exists"""
        cache_key = self.get_cache_key(file_path, language, engine)
        cache_file = self.cache_dir / cache_key

        if cache_file.exists():
            try:
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                return TranscriptionResult(**data)
            except Exception as e:
                logger.warning(f"Failed to load cache: {e}")
                return None
        return None

    def save_result(self, file_path: str, language: str, engine: str, result: TranscriptionResult):
        """Save transcription result to cache"""
        if not result.success:
            return  # Don't cache errors

        cache_key = self.get_cache_key(file_path, language, engine)
        cache_file = self.cache_dir / cache_key

        try:
            with open(cache_file, 'w') as f:
                json.dump(result.to_dict(), f, indent=2)
        except Exception as e:
            logger.warning(f"Failed to save cache: {e}")
```

**Usage in Engine Manager**:

```python
def transcribe(self, file_path: str, ...):
    # Check cache first
    cached = self.cache_manager.get_cached_result(
        file_path, language, engine_type.value
    )

    if cached:
        logger.info("Using cached transcription")
        return cached

    # Transcribe
    result = engine.transcribe_file(file_path, language, progress_callback)

    # Save to cache
    if result.success:
        self.cache_manager.save_result(
            file_path, language, engine_type.value, result
        )

    return result
```

#### Level 3: Audio Preprocessing Cache

```python
# Cache preprocessed audio (resampled, VAD applied)
class AudioPreprocessor:
    def __init__(self, cache_dir: str = ".cache/audio"):
        self.cache_dir = Path(cache_dir)

    def get_preprocessed(self, file_path: str) -> str:
        """
        Get preprocessed audio:
        - Resample to 16kHz
        - Convert to mono
        - Apply VAD to remove silence

        Returns path to preprocessed file
        """
        cache_key = self._get_cache_key(file_path)
        cached_path = self.cache_dir / f"{cache_key}.wav"

        if cached_path.exists():
            return str(cached_path)

        # Preprocess
        audio = self._load_and_preprocess(file_path)
        self._save(audio, cached_path)

        return str(cached_path)
```

**Benefits**:
- Faster repeated transcriptions of same file
- Reduced memory usage during processing

### Cache Maintenance

```python
class CacheManager:
    def cleanup_old_cache(self, days: int = 30):
        """Remove cache entries older than N days"""
        cutoff = time.time() - (days * 86400)

        for cache_file in self.cache_dir.glob("*.json"):
            if cache_file.stat().st_mtime < cutoff:
                cache_file.unlink()

    def get_cache_size(self) -> int:
        """Get total cache size in bytes"""
        return sum(f.stat().st_size for f in self.cache_dir.glob("*"))

    def clear_cache(self):
        """Clear all cache"""
        for cache_file in self.cache_dir.glob("*"):
            cache_file.unlink()
```

---

## Memory Management

### Challenge: Large Model Memory Requirements

| Component | GPU Memory | System RAM |
|-----------|------------|------------|
| Whisper large-v3 model | 3.1 GB | 6.2 GB |
| Audio buffer (60 min) | 0.5 GB | 0.5 GB |
| Intermediate tensors | 1-4 GB | 2-8 GB |
| **Total** | **5-8 GB** | **9-15 GB** |

### Memory Management Strategies

#### 1. Lazy Loading

```python
class WhisperEngine(STTEngineBase):
    def __init__(self, ...):
        self.model = None  # Don't load until needed
        self.last_used = None

    def _ensure_model_loaded(self):
        """Load model only when needed"""
        if self.model is None:
            self.model = self._load_model_cached()
        self.last_used = time.time()

    def transcribe_file(self, ...):
        self._ensure_model_loaded()
        # ... transcription logic
```

#### 2. Automatic Unloading

```python
class ResourceManager:
    def __init__(self, idle_timeout: int = 300):  # 5 minutes
        self.idle_timeout = idle_timeout
        self._monitor_thread = threading.Thread(target=self._monitor_memory)
        self._monitor_thread.daemon = True
        self._monitor_thread.start()

    def _monitor_memory(self):
        """Monitor and unload idle models"""
        while True:
            time.sleep(60)  # Check every minute

            for engine in self.engines:
                if not engine.is_processing():
                    idle_time = time.time() - engine.last_used

                    if idle_time > self.idle_timeout:
                        logger.info(f"Unloading idle engine: {engine.name}")
                        engine.cleanup()
```

#### 3. Chunked Processing for Large Files

```python
class WhisperEngine(STTEngineBase):
    def transcribe_file(self, file_path: str, ...):
        """Process large files in chunks to limit memory usage"""
        audio_duration = get_audio_duration(file_path)

        if audio_duration > 1800:  # > 30 minutes
            # Process in 10-minute chunks
            return self._transcribe_chunked(file_path, chunk_duration=600)
        else:
            # Process entire file at once
            return self._transcribe_whole(file_path)

    def _transcribe_chunked(self, file_path: str, chunk_duration: int):
        """Split audio and transcribe in chunks"""
        chunks = split_audio(file_path, chunk_duration)
        segments = []

        for i, chunk_path in enumerate(chunks):
            # Process chunk
            result = self._transcribe_whole(chunk_path)
            segments.append(result.text)

            # Update progress
            progress = (i + 1) / len(chunks) * 100
            if progress_callback:
                progress_callback(TranscriptionProgress(
                    current_second=i * chunk_duration,
                    total_duration=get_audio_duration(file_path),
                    percentage=progress,
                    status_message=f"Processing chunk {i+1}/{len(chunks)}"
                ))

            # Clean up chunk file
            os.unlink(chunk_path)

        # Combine segments
        full_text = " ".join(segments)
        return TranscriptionResult(text=full_text, ...)
```

#### 4. GPU Memory Monitoring

```python
import torch

class GPUManager:
    @staticmethod
    def get_gpu_memory_info() -> Dict:
        """Get current GPU memory usage"""
        if not torch.cuda.is_available():
            return {"available": False}

        device = torch.cuda.current_device()
        total = torch.cuda.get_device_properties(device).total_memory
        allocated = torch.cuda.memory_allocated(device)
        cached = torch.cuda.memory_reserved(device)

        return {
            "available": True,
            "device": torch.cuda.get_device_name(device),
            "total_gb": total / 1e9,
            "allocated_gb": allocated / 1e9,
            "cached_gb": cached / 1e9,
            "free_gb": (total - cached) / 1e9,
        }

    @staticmethod
    def clear_gpu_cache():
        """Clear GPU cache"""
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    @staticmethod
    def can_fit_model(model_size_gb: float) -> bool:
        """Check if model can fit in GPU memory"""
        info = GPUManager.get_gpu_memory_info()
        if not info["available"]:
            return False

        # Need model size + ~2GB working memory
        required = model_size_gb + 2
        return info["free_gb"] >= required
```

#### 5. Pre-Flight Memory Check

```python
def pre_flight_memory_check(engine: WhisperEngine, file_path: str):
    """Check if sufficient memory is available"""

    # Estimate memory requirements
    model_memory = 3.1  # GB for large-v3
    audio_duration = get_audio_duration(file_path)
    audio_memory = audio_duration * 0.008  # ~8MB per minute
    working_memory = 2.0  # GB for intermediate tensors

    total_required = model_memory + audio_memory + working_memory

    if engine.device == "cuda":
        gpu_info = GPUManager.get_gpu_memory_info()
        available = gpu_info["free_gb"]

        if total_required > available:
            raise InsufficientResourceError(
                f"Insufficient GPU memory: need {total_required:.1f}GB, "
                f"have {available:.1f}GB. Try using CPU or smaller model."
            )
    else:
        # Check system RAM
        import psutil
        available = psutil.virtual_memory().available / 1e9

        if total_required > available:
            raise InsufficientResourceError(
                f"Insufficient RAM: need {total_required:.1f}GB, "
                f"have {available:.1f}GB."
            )
```

---

## Threading Model

### Non-Blocking UI Architecture

```mermaid
graph TB
    subgraph "Main Thread (UI)"
        UI[User Interface]
        EM[Engine Manager]
    end

    subgraph "Worker Thread Pool"
        W1[Worker 1: Transcription]
        W2[Worker 2: Progress Monitor]
        W3[Worker 3: Model Loading]
    end

    subgraph "Background Services"
        CM[Cache Manager]
        RM[Resource Monitor]
    end

    UI -->|Submit Task| EM
    EM -->|Dispatch| W1
    EM -->|Monitor| W2

    W1 -->|Process| Engine
    W2 -->|Update| UI
    W3 -->|Load Model| Engine

    CM -.->|Async| W1
    RM -.->|Periodic| EM
```

### Implementation

#### 1. Thread-Safe Engine Manager

```python
from concurrent.futures import ThreadPoolExecutor, Future
import threading
import queue

class EngineManager:
    def __init__(self, max_workers: int = 2):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self._active_tasks: Dict[str, Future] = {}
        self._lock = threading.Lock()
        self._progress_queue = queue.Queue()

    def transcribe_async(
        self,
        file_path: str,
        engine_type: EngineType,
        language: str = "en",
        on_progress: Optional[Callable] = None,
        on_complete: Optional[Callable] = None,
        on_error: Optional[Callable] = None
    ) -> str:
        """
        Start asynchronous transcription

        Returns:
            task_id for monitoring/cancellation
        """
        task_id = self._generate_task_id()

        def _transcribe():
            try:
                # Progress callback wrapper
                def progress_wrapper(progress: TranscriptionProgress):
                    if on_progress:
                        # Queue progress update for main thread
                        self._progress_queue.put((task_id, progress))

                # Perform transcription
                result = self.transcribe(
                    file_path=file_path,
                    engine_preference=engine_type,
                    language=language,
                    progress_callback=progress_wrapper
                )

                # Notify completion
                if on_complete:
                    on_complete(result)

                return result

            except Exception as e:
                logger.error(f"Transcription error: {e}")
                if on_error:
                    on_error(e)
                raise
            finally:
                # Clean up task
                with self._lock:
                    self._active_tasks.pop(task_id, None)

        # Submit to thread pool
        future = self.executor.submit(_transcribe)

        with self._lock:
            self._active_tasks[task_id] = future

        return task_id

    def cancel_task(self, task_id: str) -> bool:
        """Cancel a running transcription task"""
        with self._lock:
            future = self._active_tasks.get(task_id)
            if future:
                return future.cancel()
        return False

    def get_progress_updates(self) -> List[Tuple[str, TranscriptionProgress]]:
        """Get all pending progress updates (call from main thread)"""
        updates = []
        while not self._progress_queue.empty():
            try:
                updates.append(self._progress_queue.get_nowait())
            except queue.Empty:
                break
        return updates
```

#### 2. Progress Monitoring in UI

```python
# Example with Tkinter
import tkinter as tk
from tkinter import ttk

class TranscriptionUI:
    def __init__(self):
        self.root = tk.Tk()
        self.manager = EngineManager()
        self.current_task_id = None

        # UI elements
        self.progress_bar = ttk.Progressbar(self.root, mode='determinate')
        self.status_label = tk.Label(self.root, text="Ready")

        # Start progress monitoring
        self._monitor_progress()

    def start_transcription(self):
        """Start transcription in background"""
        file_path = self.file_entry.get()

        self.current_task_id = self.manager.transcribe_async(
            file_path=file_path,
            engine_type=EngineType.OFFLINE,
            on_progress=None,  # Use polling instead
            on_complete=self.on_transcription_complete,
            on_error=self.on_transcription_error
        )

        self.start_button.config(state='disabled')
        self.cancel_button.config(state='normal')

    def _monitor_progress(self):
        """Poll for progress updates (runs in main thread)"""
        updates = self.manager.get_progress_updates()

        for task_id, progress in updates:
            if task_id == self.current_task_id:
                # Update UI
                self.progress_bar['value'] = progress.percentage
                self.status_label.config(text=progress.status_message)

        # Schedule next poll
        self.root.after(100, self._monitor_progress)  # 100ms polling

    def on_transcription_complete(self, result: TranscriptionResult):
        """Called when transcription completes"""
        self.result_text.delete('1.0', tk.END)
        self.result_text.insert('1.0', result.text)

        self.start_button.config(state='normal')
        self.cancel_button.config(state='disabled')

        messagebox.showinfo(
            "Complete",
            f"Transcription complete!\n"
            f"Duration: {result.duration:.1f}s\n"
            f"Processing time: {result.processing_time:.1f}s"
        )

    def on_transcription_error(self, error: Exception):
        """Called on error"""
        messagebox.showerror("Error", str(error))
        self.start_button.config(state='normal')
```

#### 3. CLI with Progress Bar

```python
# Example with rich library for beautiful CLI
from rich.console import Console
from rich.progress import Progress, TextColumn, BarColumn, TaskProgressColumn

console = Console()

def transcribe_cli(file_path: str, engine_type: str):
    """CLI transcription with progress bar"""
    manager = EngineManager()

    with Progress(
        TextColumn("[bold blue]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console
    ) as progress:

        task = progress.add_task("Transcribing...", total=100)

        def on_progress(prog: TranscriptionProgress):
            progress.update(
                task,
                completed=prog.percentage,
                description=prog.status_message
            )

        # Transcribe (blocking in CLI is OK)
        result = manager.transcribe(
            file_path=file_path,
            engine_preference=EngineType(engine_type),
            progress_callback=on_progress
        )

        if result.success:
            console.print("\n[bold green]Transcription Complete![/bold green]")
            console.print(f"Duration: {result.duration:.1f}s")
            console.print(f"Processing time: {result.processing_time:.1f}s")
            console.print(f"\n{result.text}")
        else:
            console.print(f"[bold red]Error:[/bold red] {result.error}")
```

### Threading Best Practices

1. **Never block main thread**: All long-running operations in worker threads
2. **Thread-safe callbacks**: Use queues to communicate with main thread
3. **Proper cleanup**: Always cleanup resources in finally blocks
4. **Cancellation support**: Check cancellation flags periodically
5. **Progress granularity**: Update progress every 2-5 seconds for smooth UI

---

## GPU Acceleration Detection

### Multi-Level Detection Strategy

```python
import torch
import subprocess
import platform

class GPUDetector:
    """Detect and configure GPU acceleration"""

    @staticmethod
    def detect_cuda() -> Dict:
        """Detect NVIDIA CUDA GPU"""
        if not torch.cuda.is_available():
            return {"available": False, "reason": "CUDA not available"}

        try:
            device_count = torch.cuda.device_count()
            devices = []

            for i in range(device_count):
                props = torch.cuda.get_device_properties(i)
                devices.append({
                    "id": i,
                    "name": props.name,
                    "compute_capability": f"{props.major}.{props.minor}",
                    "total_memory_gb": props.total_memory / 1e9,
                    "multi_processor_count": props.multi_processor_count,
                })

            return {
                "available": True,
                "backend": "CUDA",
                "device_count": device_count,
                "devices": devices,
                "cuda_version": torch.version.cuda,
            }
        except Exception as e:
            return {"available": False, "reason": str(e)}

    @staticmethod
    def detect_rocm() -> Dict:
        """Detect AMD ROCm GPU"""
        try:
            # Check if ROCm is installed
            result = subprocess.run(
                ['rocm-smi', '--showproductname'],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                return {
                    "available": True,
                    "backend": "ROCm",
                    "info": result.stdout.strip()
                }
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        return {"available": False, "reason": "ROCm not detected"}

    @staticmethod
    def detect_metal() -> Dict:
        """Detect Apple Metal GPU (M1/M2/M3)"""
        if platform.system() != "Darwin":
            return {"available": False, "reason": "Not macOS"}

        try:
            if hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                return {
                    "available": True,
                    "backend": "Metal",
                    "device": "Apple Silicon"
                }
        except Exception as e:
            return {"available": False, "reason": str(e)}

        return {"available": False, "reason": "Metal not available"}

    @staticmethod
    def get_best_device() -> str:
        """
        Get best available device for inference

        Returns:
            "cuda", "cpu", "mps" (Metal), or "rocm"
        """
        # Priority: CUDA > Metal > ROCm > CPU

        cuda_info = GPUDetector.detect_cuda()
        if cuda_info["available"]:
            return "cuda"

        metal_info = GPUDetector.detect_metal()
        if metal_info["available"]:
            return "mps"

        rocm_info = GPUDetector.detect_rocm()
        if rocm_info["available"]:
            return "cuda"  # ROCm uses CUDA interface

        return "cpu"

    @staticmethod
    def get_optimal_compute_type(device: str) -> str:
        """
        Get optimal compute type for device

        Args:
            device: Device name (cuda, cpu, mps)

        Returns:
            Compute type (float16, int8, etc.)
        """
        if device == "cuda":
            # Check compute capability
            cuda_info = GPUDetector.detect_cuda()
            if cuda_info["available"]:
                # Get first device
                first_device = cuda_info["devices"][0]
                cc = first_device["compute_capability"]

                # Ampere (8.x) and newer support TF32
                if float(cc) >= 8.0:
                    return "float16"  # or "int8_float16" for best quality
                else:
                    return "float16"
            return "float16"

        elif device == "mps":
            return "float16"  # Metal supports float16

        elif device == "cpu":
            # CPU: use quantization
            return "int8"

        return "float32"  # Fallback

    @staticmethod
    def get_recommendation() -> Dict:
        """
        Get GPU recommendation with user-friendly message

        Returns:
            Dictionary with device, compute_type, and message
        """
        device = GPUDetector.get_best_device()
        compute_type = GPUDetector.get_optimal_compute_type(device)

        if device == "cuda":
            cuda_info = GPUDetector.detect_cuda()
            gpu_name = cuda_info["devices"][0]["name"]
            memory_gb = cuda_info["devices"][0]["total_memory_gb"]

            if memory_gb < 6:
                message = (
                    f"GPU detected: {gpu_name} ({memory_gb:.1f}GB)\n"
                    f"WARNING: Limited GPU memory. Consider using smaller model "
                    f"or online engine for long files."
                )
                recommend_online_threshold = 300  # 5 minutes
            else:
                message = (
                    f"GPU detected: {gpu_name} ({memory_gb:.1f}GB)\n"
                    f"Offline mode will be fast! "
                    f"Expected speed: 0.3-0.8x real-time"
                )
                recommend_online_threshold = 1800  # 30 minutes

            return {
                "device": device,
                "compute_type": compute_type,
                "message": message,
                "recommend_online_threshold": recommend_online_threshold,
                "estimated_speed": "0.3-0.8x real-time"
            }

        elif device == "mps":
            message = (
                "Apple Silicon GPU detected\n"
                "Offline mode will be reasonably fast.\n"
                "Expected speed: 0.8-2x real-time"
            )
            return {
                "device": device,
                "compute_type": compute_type,
                "message": message,
                "recommend_online_threshold": 600,  # 10 minutes
                "estimated_speed": "0.8-2x real-time"
            }

        else:  # CPU
            import psutil
            cpu_count = psutil.cpu_count(logical=False)

            message = (
                f"No GPU detected. Using CPU ({cpu_count} cores)\n"
                f"WARNING: Offline mode will be SLOW (15-25x real-time).\n"
                f"Recommended: Use online engine for files > 2 minutes."
            )

            return {
                "device": device,
                "compute_type": compute_type,
                "message": message,
                "recommend_online_threshold": 120,  # 2 minutes
                "estimated_speed": "15-25x real-time"
            }
```

### Auto-Configuration

```python
class WhisperEngine(STTEngineBase):
    def __init__(
        self,
        model_size: str = "large-v3",
        device: str = "auto",
        compute_type: str = "auto"
    ):
        super().__init__("faster-whisper", EngineType.OFFLINE)

        self.model_size = model_size

        # Auto-detect device
        if device == "auto":
            self.device = GPUDetector.get_best_device()
            logger.info(f"Auto-detected device: {self.device}")
        else:
            self.device = device

        # Auto-select compute type
        if compute_type == "auto":
            self.compute_type = GPUDetector.get_optimal_compute_type(self.device)
            logger.info(f"Auto-selected compute type: {self.compute_type}")
        else:
            self.compute_type = compute_type

        # Get performance expectations
        self.perf_info = GPUDetector.get_recommendation()
        logger.info(self.perf_info["message"])
```

### Startup Diagnostic

```python
def print_system_info():
    """Print GPU and system info at startup"""
    from rich.console import Console
    from rich.table import Table

    console = Console()

    console.print("\n[bold]UniqGuru STT - System Information[/bold]\n")

    # GPU Information
    table = Table(title="GPU Detection")
    table.add_column("Backend", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Details")

    cuda = GPUDetector.detect_cuda()
    if cuda["available"]:
        details = f"{cuda['devices'][0]['name']} ({cuda['devices'][0]['total_memory_gb']:.1f}GB)"
        table.add_row("NVIDIA CUDA", "✓ Available", details)
    else:
        table.add_row("NVIDIA CUDA", "✗ Not Available", cuda.get("reason", ""))

    metal = GPUDetector.detect_metal()
    if metal["available"]:
        table.add_row("Apple Metal", "✓ Available", metal["device"])
    else:
        table.add_row("Apple Metal", "✗ Not Available", metal.get("reason", ""))

    console.print(table)

    # Recommendation
    rec = GPUDetector.get_recommendation()
    console.print(f"\n[bold cyan]Recommendation:[/bold cyan]")
    console.print(rec["message"])
    console.print(f"\nOptimal device: [green]{rec['device']}[/green]")
    console.print(f"Compute type: [green]{rec['compute_type']}[/green]")
    console.print(f"Estimated speed: [yellow]{rec['estimated_speed']}[/yellow]")

if __name__ == "__main__":
    print_system_info()
```

---

## Implementation Guide

### Phase 1: Core Infrastructure (Week 1)

1. **Implement base classes**
   - `/home/amd/UniqGuru/Stt/src/stt_engine_base.py` (✓ Created)
   - `/home/amd/UniqGuru/Stt/src/gpu_detector.py`
   - `/home/amd/UniqGuru/Stt/src/cache_manager.py`

2. **Create resource management**
   - `/home/amd/UniqGuru/Stt/src/resource_manager.py`
   - Memory monitoring
   - GPU monitoring

### Phase 2: Engine Implementations (Week 2)

3. **Implement Deepgram engine**
   - `/home/amd/UniqGuru/Stt/src/deepgram_engine.py`
   - Adapt existing `deepgram_batch.py` to use `STTEngineBase`

4. **Implement Whisper engine**
   - `/home/amd/UniqGuru/Stt/src/whisper_engine.py`
   - Integrate faster-whisper library
   - Add progress tracking
   - Add chunked processing

### Phase 3: Engine Manager (Week 3)

5. **Create engine manager**
   - `/home/amd/UniqGuru/Stt/src/engine_manager.py`
   - Engine selection logic
   - Automatic fallback
   - Progress aggregation

6. **Add threading support**
   - Async transcription
   - Progress monitoring
   - Cancellation

### Phase 4: User Interface (Week 4)

7. **CLI interface**
   - `/home/amd/UniqGuru/Stt/src/cli.py`
   - Rich progress bars
   - Interactive engine selection

8. **GUI interface (optional)**
   - `/home/amd/UniqGuru/Stt/src/gui.py`
   - Tkinter or PyQt
   - Real-time progress

### Project Structure

```
/home/amd/UniqGuru/Stt/
├── ARCHITECTURE.md                 (✓ This file)
├── requirements.txt
├── config.yaml
├── .env.example
├── src/
│   ├── __init__.py
│   ├── stt_engine_base.py         (✓ Created)
│   ├── whisper_engine.py          (TODO)
│   ├── deepgram_engine.py         (TODO)
│   ├── engine_manager.py          (TODO)
│   ├── gpu_detector.py            (TODO)
│   ├── cache_manager.py           (TODO)
│   ├── resource_manager.py        (TODO)
│   ├── cli.py                     (TODO)
│   ├── audio_capture.py           (✓ Exists)
│   └── deepgram_batch.py          (✓ Exists - to be adapted)
├── tests/
│   ├── test_whisper_engine.py
│   ├── test_deepgram_engine.py
│   └── test_engine_manager.py
├── .cache/
│   ├── models/                    (Whisper model files)
│   ├── transcriptions/            (Result cache)
│   └── audio/                     (Preprocessed audio)
└── samples/
    └── test_audio.wav
```

### Dependencies

Update `/home/amd/UniqGuru/Stt/requirements.txt`:

```txt
# Existing
deepgram-sdk>=3.0.0
sounddevice>=0.4.6
python-dotenv>=1.0.0
numpy>=1.24.0

# New dependencies
faster-whisper>=1.0.0
torch>=2.0.0
pydub>=0.25.1
rich>=13.0.0
psutil>=5.9.0
pyyaml>=6.0
```

---

## Summary

This architecture provides:

1. **Flexible dual-engine support** with seamless switching
2. **Production-grade performance** through GPU acceleration and optimization
3. **Robust error handling** with graceful degradation
4. **Efficient resource management** for large models
5. **Non-blocking UI** through proper threading
6. **Extensible design** for future engines

### Key Files Created

- `/home/amd/UniqGuru/Stt/src/stt_engine_base.py` - Abstract base class
- `/home/amd/UniqGuru/Stt/ARCHITECTURE.md` - This document

### Next Steps

1. Implement `WhisperEngine` class
2. Refactor `DeepgramBatchClient` to `DeepgramEngine`
3. Create `EngineManager` with fallback logic
4. Add GPU detection utilities
5. Build CLI with progress tracking
6. Test with real audio files (1-60 minutes)

---

**End of Architecture Document**

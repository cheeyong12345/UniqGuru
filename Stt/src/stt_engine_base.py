"""
STT Engine Base Class
Abstract base class for all Speech-to-Text engines (Deepgram, faster-whisper, etc.)
Ensures consistent interface across online and offline engines.
"""

from abc import ABC, abstractmethod
from typing import Dict, Optional, Callable, List, Any
from dataclasses import dataclass
from enum import Enum
import threading
from pathlib import Path


class EngineType(Enum):
    """Enumeration of supported STT engine types"""
    ONLINE = "online"
    OFFLINE = "offline"


class EngineStatus(Enum):
    """Engine initialization and runtime status"""
    UNINITIALIZED = "uninitialized"
    INITIALIZING = "initializing"
    READY = "ready"
    PROCESSING = "processing"
    ERROR = "error"
    UNAVAILABLE = "unavailable"


@dataclass
class TranscriptionProgress:
    """Progress information for ongoing transcription"""
    current_second: float
    total_duration: float
    percentage: float
    status_message: str
    engine_type: EngineType


@dataclass
class TranscriptionResult:
    """Standardized transcription result across all engines"""
    # Core results
    text: str
    success: bool

    # Metadata
    duration: float  # Audio duration in seconds
    language: str
    confidence: Optional[float] = None

    # Engine information
    engine_type: EngineType = EngineType.OFFLINE
    engine_name: str = ""

    # Processing metrics
    processing_time: float = 0.0  # Time taken to transcribe
    real_time_factor: float = 0.0  # processing_time / duration

    # Error handling
    error: Optional[str] = None

    # Additional data (segments, word-level timing, etc.)
    segments: Optional[List[Dict]] = None
    metadata: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict:
        """Convert result to dictionary for serialization"""
        return {
            "text": self.text,
            "success": self.success,
            "duration": self.duration,
            "language": self.language,
            "confidence": self.confidence,
            "engine_type": self.engine_type.value,
            "engine_name": self.engine_name,
            "processing_time": self.processing_time,
            "real_time_factor": self.real_time_factor,
            "error": self.error,
            "segments": self.segments,
            "metadata": self.metadata,
        }


class STTEngineBase(ABC):
    """
    Abstract base class for all STT engines.

    Design Principles:
    1. Consistent interface for both online and offline engines
    2. Thread-safe operations with progress callbacks
    3. Graceful error handling and status reporting
    4. Resource management (memory, GPU, network)
    5. Support for long-form audio (up to 1 hour)
    """

    def __init__(self, engine_name: str, engine_type: EngineType):
        """
        Initialize base engine

        Args:
            engine_name: Human-readable name of the engine
            engine_type: Online or offline engine type
        """
        self.engine_name = engine_name
        self.engine_type = engine_type
        self.status = EngineStatus.UNINITIALIZED
        self._lock = threading.Lock()
        self._current_task: Optional[threading.Thread] = None
        self._cancel_flag = threading.Event()

    @abstractmethod
    def initialize(self) -> bool:
        """
        Initialize the engine (load models, connect to API, etc.)

        Returns:
            True if initialization successful, False otherwise

        Note:
            Should set self.status to READY or ERROR
            Offline engines: Load model into memory/GPU
            Online engines: Validate API credentials
        """
        pass

    @abstractmethod
    def transcribe_file(
        self,
        file_path: str,
        language: str = "en",
        progress_callback: Optional[Callable[[TranscriptionProgress], None]] = None
    ) -> TranscriptionResult:
        """
        Transcribe an audio file

        Args:
            file_path: Path to audio file
            language: Language code (en, zh, ms, etc.)
            progress_callback: Optional callback for progress updates

        Returns:
            TranscriptionResult with text and metadata

        Note:
            Should be thread-safe and support cancellation via cancel_transcription()
            For large files (>5 min), progress_callback should be called periodically
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if engine is available and ready to use

        Returns:
            True if engine can be used, False otherwise

        Note:
            Offline: Check if model files exist and can be loaded
            Online: Check network connectivity and API credentials
        """
        pass

    @abstractmethod
    def get_supported_formats(self) -> List[str]:
        """
        Get list of supported audio formats

        Returns:
            List of file extensions (e.g., ['.wav', '.mp3', '.m4a'])
        """
        pass

    @abstractmethod
    def get_estimated_memory_usage(self) -> int:
        """
        Get estimated memory usage in bytes

        Returns:
            Estimated memory usage in bytes

        Note:
            Offline engines: Model size + working memory
            Online engines: Minimal (buffer for file upload)
        """
        pass

    @abstractmethod
    def cleanup(self):
        """
        Cleanup resources (unload model, close connections, etc.)

        Note:
            Should release GPU memory, close network connections, etc.
            Should be idempotent (safe to call multiple times)
        """
        pass

    def cancel_transcription(self):
        """
        Cancel ongoing transcription (if any)

        Note:
            Sets cancellation flag that transcribe_file() should check periodically
        """
        with self._lock:
            self._cancel_flag.set()

    def is_processing(self) -> bool:
        """Check if engine is currently processing"""
        return self.status == EngineStatus.PROCESSING

    def get_status(self) -> EngineStatus:
        """Get current engine status"""
        return self.status

    def get_info(self) -> Dict[str, Any]:
        """
        Get engine information and capabilities

        Returns:
            Dictionary with engine metadata
        """
        return {
            "name": self.engine_name,
            "type": self.engine_type.value,
            "status": self.status.value,
            "available": self.is_available(),
            "supported_formats": self.get_supported_formats(),
            "estimated_memory_mb": self.get_estimated_memory_usage() / (1024 * 1024),
        }

    def _check_file_exists(self, file_path: str) -> bool:
        """Validate that file exists"""
        return Path(file_path).is_file()

    def _check_supported_format(self, file_path: str) -> bool:
        """Check if file format is supported"""
        ext = Path(file_path).suffix.lower()
        return ext in self.get_supported_formats()

    def _validate_language(self, language: str) -> bool:
        """
        Validate language code (override in subclass for engine-specific validation)

        Args:
            language: Language code

        Returns:
            True if language is supported
        """
        # Common language codes
        common_languages = [
            "en", "zh", "ms", "ta", "hi", "es", "fr", "de", "ja", "ko"
        ]
        return language in common_languages

    def _create_error_result(
        self,
        error_message: str,
        duration: float = 0.0,
        language: str = "en"
    ) -> TranscriptionResult:
        """Helper to create standardized error result"""
        return TranscriptionResult(
            text="",
            success=False,
            duration=duration,
            language=language,
            engine_type=self.engine_type,
            engine_name=self.engine_name,
            error=error_message
        )

    def __enter__(self):
        """Context manager entry"""
        self.initialize()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.cleanup()
        return False

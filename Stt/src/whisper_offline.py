"""
Offline Speech-to-Text using Faster-Whisper
High-accuracy local transcription without API dependencies
"""

import os
import sys
import threading
from pathlib import Path
from typing import Dict, Optional, Callable
import warnings

# Suppress specific warnings
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

try:
    from faster_whisper import WhisperModel
    import torch
    import numpy as np
except ImportError as e:
    raise ImportError(
        "Required libraries not installed. Run: "
        "pip install faster-whisper torch numpy"
    ) from e


class WhisperOfflineClient:
    """Offline speech-to-text client using faster-whisper"""

    # Supported languages with their codes
    SUPPORTED_LANGUAGES = {
        "en": "english",
        "zh": "chinese",
        "ms": "malay"
    }

    # Supported audio formats
    SUPPORTED_FORMATS = [
        '.wav', '.mp3', '.m4a', '.flac', '.ogg',
        '.opus', '.webm', '.mp4', '.aac', '.wma'
    ]

    def __init__(
        self,
        model_size: str = "large-v3",
        device: Optional[str] = None,
        compute_type: Optional[str] = None,
        download_root: Optional[str] = None,
        num_workers: int = 1
    ):
        """
        Initialize Whisper offline client

        Args:
            model_size: Model size (large-v3 for best accuracy)
            device: Device to use ("cuda", "cpu", or None for auto-detect)
            compute_type: Compute type (None for auto-detect, "int8", "float16", etc.)
            download_root: Directory to store model files (default: ~/.cache/huggingface)
            num_workers: Number of workers for parallel processing

        Note:
            Auto-detection logic:
            - GPU available: use CUDA with float16
            - CPU only: use CPU with int8 for efficiency
        """
        self.model_size = model_size
        self.num_workers = num_workers
        self.download_root = download_root

        # Thread safety
        self._lock = threading.Lock()
        self._model = None

        # Auto-detect device and compute type if not specified
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        if compute_type is None:
            # Auto-select based on device
            if self.device == "cuda":
                self.compute_type = "float16"
            else:
                self.compute_type = "int8"
        else:
            self.compute_type = compute_type

        # Initialize model
        self._initialize_model()

    def _initialize_model(self) -> None:
        """Initialize the Whisper model with error handling"""
        try:
            with self._lock:
                if self._model is None:
                    self._model = WhisperModel(
                        self.model_size,
                        device=self.device,
                        compute_type=self.compute_type,
                        download_root=self.download_root,
                        num_workers=self.num_workers
                    )
        except Exception as e:
            raise RuntimeError(f"Failed to initialize Whisper model: {e}") from e

    def is_model_downloaded(self) -> bool:
        """
        Check if the model is already downloaded

        Returns:
            True if model files exist locally, False otherwise
        """
        if self.download_root:
            model_path = Path(self.download_root) / f"models--Systran--faster-whisper-{self.model_size}"
        else:
            # Default huggingface cache location
            cache_home = Path.home() / ".cache" / "huggingface" / "hub"
            model_path = cache_home / f"models--Systran--faster-whisper-{self.model_size}"

        return model_path.exists() and any(model_path.iterdir())

    def download_model(self) -> None:
        """
        Download the model if not already present
        This is called automatically on first transcription

        Raises:
            RuntimeError: If download fails
        """
        if self.is_model_downloaded():
            print(f"Model {self.model_size} is already downloaded")
            return

        print(f"Downloading model {self.model_size}... This may take a few minutes.")
        try:
            self._initialize_model()
            print(f"Model {self.model_size} downloaded successfully")
        except Exception as e:
            raise RuntimeError(f"Failed to download model: {e}") from e

    def transcribe_file(
        self,
        file_path: str,
        language: str = "en",
        progress_callback: Optional[Callable[[int], None]] = None
    ) -> Dict:
        """
        Transcribe an audio file

        Args:
            file_path: Path to audio file
            language: Language code (en, zh, ms)
            progress_callback: Optional callback function(progress_percent) for progress updates

        Returns:
            Dictionary with:
                - text: Full transcript
                - confidence: Average confidence score
                - duration: Audio duration in seconds
                - language: Detected/specified language
                - success: True if successful, False otherwise
                - error: Error message if failed, None otherwise

        Raises:
            FileNotFoundError: If file doesn't exist
        """
        if not os.path.exists(file_path):
            return {
                "text": "",
                "confidence": 0.0,
                "duration": 0.0,
                "language": language,
                "success": False,
                "error": f"Audio file not found: {file_path}"
            }

        # Validate format
        if not self.is_supported_format(file_path):
            ext = os.path.splitext(file_path)[1].lower()
            return {
                "text": "",
                "confidence": 0.0,
                "duration": 0.0,
                "language": language,
                "success": False,
                "error": f"Unsupported audio format: {ext}"
            }

        # Validate language
        if language not in self.SUPPORTED_LANGUAGES:
            return {
                "text": "",
                "confidence": 0.0,
                "duration": 0.0,
                "language": language,
                "success": False,
                "error": f"Unsupported language: {language}. Supported: {list(self.SUPPORTED_LANGUAGES.keys())}"
            }

        try:
            # Ensure model is initialized
            if self._model is None:
                self._initialize_model()

            # Transcribe with thread safety
            with self._lock:
                segments, info = self._model.transcribe(
                    file_path,
                    language=language,
                    vad_filter=True,  # Voice activity detection
                    vad_parameters=dict(
                        min_silence_duration_ms=500
                    ),
                    beam_size=5,  # Balance between speed and accuracy
                    best_of=5,
                    temperature=0.0,  # Deterministic output
                    compression_ratio_threshold=2.4,
                    log_prob_threshold=-1.0,
                    no_speech_threshold=0.6
                )

            # Process segments and collect results
            transcript_parts = []
            confidences = []
            total_segments = 0

            for segment in segments:
                transcript_parts.append(segment.text.strip())
                # avg_logprob is log probability, convert to confidence
                confidence = np.exp(segment.avg_logprob)
                confidences.append(confidence)
                total_segments += 1

                # Progress callback
                if progress_callback and total_segments % 10 == 0:
                    # Estimate progress (rough approximation)
                    estimated_progress = min(95, int(segment.end / info.duration * 100))
                    progress_callback(estimated_progress)

            if progress_callback:
                progress_callback(100)

            # Combine results
            full_transcript = " ".join(transcript_parts)
            avg_confidence = float(np.mean(confidences)) if confidences else 0.0
            duration = info.duration

            return {
                "text": full_transcript,
                "confidence": avg_confidence,
                "duration": duration,
                "language": language,
                "success": True,
                "error": None
            }

        except Exception as e:
            return {
                "text": "",
                "confidence": 0.0,
                "duration": 0.0,
                "language": language,
                "success": False,
                "error": str(e)
            }

    def transcribe_audio_data(
        self,
        audio_bytes: bytes,
        sample_rate: int,
        language: str = "en",
        progress_callback: Optional[Callable[[int], None]] = None
    ) -> Dict:
        """
        Transcribe audio data from memory (bytes)

        Args:
            audio_bytes: Raw audio data in bytes
            sample_rate: Sample rate of the audio (e.g., 16000, 44100)
            language: Language code (en, zh, ms)
            progress_callback: Optional callback function(progress_percent) for progress updates

        Returns:
            Dictionary with same format as transcribe_file()

        Note:
            Audio bytes should be in WAV format or raw PCM data
            For raw PCM, the data will be converted to numpy array
        """
        # Validate language
        if language not in self.SUPPORTED_LANGUAGES:
            return {
                "text": "",
                "confidence": 0.0,
                "duration": 0.0,
                "language": language,
                "success": False,
                "error": f"Unsupported language: {language}. Supported: {list(self.SUPPORTED_LANGUAGES.keys())}"
            }

        try:
            import tempfile
            import io

            # Ensure model is initialized
            if self._model is None:
                self._initialize_model()

            # Try to determine if it's WAV or raw PCM
            # WAV files start with "RIFF"
            is_wav = audio_bytes[:4] == b'RIFF'

            if is_wav:
                # Save to temporary file for WAV format
                with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                    tmp_file.write(audio_bytes)
                    tmp_path = tmp_file.name

                try:
                    result = self.transcribe_file(tmp_path, language, progress_callback)
                finally:
                    # Clean up temp file
                    if os.path.exists(tmp_path):
                        os.unlink(tmp_path)

                return result
            else:
                # Assume raw PCM data - convert to numpy array
                # Assuming 16-bit PCM (int16)
                audio_array = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0

                # Transcribe directly from numpy array
                with self._lock:
                    segments, info = self._model.transcribe(
                        audio_array,
                        language=language,
                        vad_filter=True,
                        vad_parameters=dict(
                            min_silence_duration_ms=500
                        ),
                        beam_size=5,
                        best_of=5,
                        temperature=0.0,
                        compression_ratio_threshold=2.4,
                        log_prob_threshold=-1.0,
                        no_speech_threshold=0.6
                    )

                # Process segments
                transcript_parts = []
                confidences = []
                total_segments = 0

                for segment in segments:
                    transcript_parts.append(segment.text.strip())
                    confidence = np.exp(segment.avg_logprob)
                    confidences.append(confidence)
                    total_segments += 1

                    if progress_callback and total_segments % 10 == 0:
                        estimated_progress = min(95, int(segment.end / info.duration * 100))
                        progress_callback(estimated_progress)

                if progress_callback:
                    progress_callback(100)

                full_transcript = " ".join(transcript_parts)
                avg_confidence = float(np.mean(confidences)) if confidences else 0.0
                duration = info.duration

                return {
                    "text": full_transcript,
                    "confidence": avg_confidence,
                    "duration": duration,
                    "language": language,
                    "success": True,
                    "error": None
                }

        except Exception as e:
            return {
                "text": "",
                "confidence": 0.0,
                "duration": 0.0,
                "language": language,
                "success": False,
                "error": str(e)
            }

    def is_supported_format(self, file_path: str) -> bool:
        """
        Check if file format is supported

        Args:
            file_path: Path to audio file

        Returns:
            True if format is supported, False otherwise
        """
        ext = os.path.splitext(file_path)[1].lower()
        return ext in self.SUPPORTED_FORMATS

    def get_model_info(self) -> Dict:
        """
        Get information about the current model configuration

        Returns:
            Dictionary with model details
        """
        return {
            "model_size": self.model_size,
            "device": self.device,
            "compute_type": self.compute_type,
            "is_downloaded": self.is_model_downloaded(),
            "supported_languages": list(self.SUPPORTED_LANGUAGES.keys()),
            "num_workers": self.num_workers
        }


if __name__ == "__main__":
    """Test the offline whisper client"""

    print("=" * 60)
    print("Faster-Whisper Offline Speech-to-Text Test")
    print("=" * 60)

    # Initialize client
    print("\n[1] Initializing Whisper client...")
    print(f"    - Detecting hardware...")

    client = WhisperOfflineClient(model_size="large-v3")

    info = client.get_model_info()
    print(f"    - Device: {info['device'].upper()}")
    print(f"    - Compute type: {info['compute_type']}")
    print(f"    - Model: {info['model_size']}")
    print(f"    - Supported languages: {', '.join(info['supported_languages'])}")

    # Check if model is downloaded
    print(f"\n[2] Checking model status...")
    if client.is_model_downloaded():
        print(f"    - Model already downloaded")
    else:
        print(f"    - Model not found, downloading...")
        client.download_model()

    # Test with sample file if provided
    if len(sys.argv) > 1:
        test_file = sys.argv[1]
        lang = sys.argv[2] if len(sys.argv) > 2 else "en"

        print(f"\n[3] Transcribing file: {test_file}")
        print(f"    - Language: {lang}")
        print(f"    - Processing...")

        # Progress callback
        def progress_update(percent):
            print(f"    - Progress: {percent}%")

        result = client.transcribe_file(test_file, language=lang, progress_callback=progress_update)

        print("\n" + "=" * 60)
        print("RESULTS")
        print("=" * 60)

        if result["success"]:
            print(f"\nTranscript:\n{result['text']}\n")
            print(f"Confidence: {result['confidence']:.2%}")
            print(f"Duration: {result['duration']:.2f}s")
            print(f"Language: {result['language']}")
        else:
            print(f"\nError: {result['error']}")
    else:
        print("\n[3] No test file provided")
        print("\nUsage:")
        print("  python whisper_offline.py <audio_file> [language]")
        print("\nExample:")
        print("  python whisper_offline.py samples/english_sample.wav en")
        print("  python whisper_offline.py samples/chinese_sample.mp3 zh")
        print("  python whisper_offline.py samples/malay_sample.m4a ms")

    print("\n" + "=" * 60)
    print("Test completed")
    print("=" * 60)

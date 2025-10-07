"""
Deepgram Batch Transcription Client
Handles file upload and batch transcription via Deepgram REST API
"""

import os
from typing import Dict, Optional
from deepgram import DeepgramClient


class DeepgramBatchClient:
    """Client for batch transcription using Deepgram API"""

    def __init__(self, api_key: str):
        """
        Initialize Deepgram client

        Args:
            api_key: Deepgram API key
        """
        self.api_key = api_key
        self.client = DeepgramClient(api_key)

    def transcribe_file(self,
                       file_path: str,
                       language: str = "en") -> Dict:
        """
        Transcribe an audio file

        Args:
            file_path: Path to audio file (WAV, MP3, M4A, etc.)
            language: Language code (en, zh, ms)

        Returns:
            Dictionary with:
                - text: Full transcript
                - confidence: Average confidence score
                - duration: Audio duration in seconds
                - language: Detected/specified language

        Raises:
            FileNotFoundError: If file doesn't exist
            Exception: If transcription fails
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Audio file not found: {file_path}")

        try:
            # Read audio file
            with open(file_path, "rb") as audio_file:
                buffer_data = audio_file.read()

            # Send request to Deepgram with options
            response = self.client.listen.v1.media.transcribe_file(
                request=buffer_data,
                model="nova-2",
                language=language,
                smart_format=True,
                utterances=True,
                punctuate=True,
                diarize=False,
                request_options={"timeout_in_seconds": 60}
            )

            # Extract results - response is already a structured object
            # Convert to dict for easier handling
            if hasattr(response, '__dict__'):
                result = {
                    "results": {
                        "channels": [
                            {
                                "alternatives": [
                                    {
                                        "transcript": response.results.channels[0].alternatives[0].transcript if response.results and response.results.channels else "",
                                        "confidence": response.results.channels[0].alternatives[0].confidence if response.results and response.results.channels else 0.0
                                    }
                                ]
                            }
                        ]
                    },
                    "metadata": {
                        "duration": response.metadata.duration if hasattr(response, 'metadata') and hasattr(response.metadata, 'duration') else 0.0
                    }
                }
            else:
                result = {}

            # Parse response
            if "results" in result and "channels" in result["results"]:
                channel = result["results"]["channels"][0]
                alternatives = channel["alternatives"][0]

                transcript = alternatives.get("transcript", "")
                confidence = alternatives.get("confidence", 0.0)

                # Get duration from metadata
                duration = result.get("metadata", {}).get("duration", 0.0)

                return {
                    "text": transcript,
                    "confidence": confidence,
                    "duration": duration,
                    "language": language,
                    "success": True,
                    "error": None
                }
            else:
                return {
                    "text": "",
                    "confidence": 0.0,
                    "duration": 0.0,
                    "language": language,
                    "success": False,
                    "error": "No transcription results returned"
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
        supported_extensions = [
            '.wav', '.mp3', '.m4a', '.flac', '.ogg',
            '.opus', '.webm', '.mp4', '.aac'
        ]
        ext = os.path.splitext(file_path)[1].lower()
        return ext in supported_extensions


if __name__ == "__main__":
    # Test the client
    import sys
    from dotenv import load_dotenv

    load_dotenv()
    api_key = os.getenv("DEEPGRAM_API_KEY")

    if not api_key:
        print("Error: DEEPGRAM_API_KEY not found in environment")
        sys.exit(1)

    client = DeepgramBatchClient(api_key)

    # Test with a sample file (if provided)
    if len(sys.argv) > 1:
        test_file = sys.argv[1]
        lang = sys.argv[2] if len(sys.argv) > 2 else "en"

        print(f"Transcribing: {test_file} (language: {lang})")
        result = client.transcribe_file(test_file, language=lang)

        if result["success"]:
            print(f"\nTranscript: {result['text']}")
            print(f"Confidence: {result['confidence']:.2%}")
            print(f"Duration: {result['duration']:.2f}s")
        else:
            print(f"\nError: {result['error']}")
    else:
        print("Usage: python deepgram_batch.py <audio_file> [language]")
        print("Example: python deepgram_batch.py samples/english_sample.wav en")

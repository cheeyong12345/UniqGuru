#!/usr/bin/env python3
"""Test transcription with sample audio files"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from whisper_offline import WhisperOfflineClient


def test_transcription():
    """Test transcription with all sample files"""
    print("=" * 60)
    print("UniqGuru STT - Transcription Test")
    print("=" * 60)

    # Initialize Whisper client
    print("\nInitializing Whisper large-v3 model...")
    client = WhisperOfflineClient(model_size="large-v3", compute_type="int8")
    print("✓ Model initialized")

    # Test files
    test_files = [
        ("samples/english_sample.wav", "en", "English"),
        ("samples/chinese_sample.wav", "zh", "Chinese"),
        ("samples/malay_sample.wav", "ms", "Malay"),
    ]

    # Test each file
    for file_path, lang_code, lang_name in test_files:
        print(f"\n[{lang_name}] Testing {file_path}...")

        if not os.path.exists(file_path):
            print(f"  ✗ File not found: {file_path}")
            continue

        # Transcribe
        result = client.transcribe_file(file_path, language=lang_code)

        if result['success']:
            print(f"  ✓ Transcription successful!")
            print(f"  Text: {result['text'][:100]}..." if len(result['text']) > 100 else f"  Text: {result['text']}")
            print(f"  Confidence: {result.get('confidence', 'N/A')}")
            print(f"  Duration: {result.get('duration', 0):.2f}s")
        else:
            print(f"  ✗ Transcription failed: {result.get('error', 'Unknown error')}")

    print("\n" + "=" * 60)
    print("✓ Test complete!")
    print("=" * 60)


if __name__ == "__main__":
    test_transcription()
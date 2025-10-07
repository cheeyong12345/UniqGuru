#!/usr/bin/env python3
"""
Generate sample audio files for UniqGuru STT demo testing.

This script creates sample audio files in multiple languages using gTTS
(Google Text-to-Speech) and converts them to WAV format compatible with Whisper.

Requirements:
    - gTTS: pip install gtts
    - pydub: pip install pydub
    - ffmpeg or libav: system package for audio conversion

Installation:
    Linux (Ubuntu/Debian):
        sudo apt-get update
        sudo apt-get install -y ffmpeg
        pip install gtts pydub

    MacOS:
        brew install ffmpeg
        pip install gtts pydub

    Windows:
        # Download ffmpeg from https://ffmpeg.org/download.html
        # Add to PATH
        pip install gtts pydub
"""

import os
import sys
from pathlib import Path
from typing import Dict, Tuple

try:
    from gtts import gTTS
    from pydub import AudioSegment
except ImportError as e:
    print(f"Error: Missing required dependencies - {e}")
    print("\nPlease install required packages:")
    print("  pip install gtts pydub")
    print("\nAnd ensure ffmpeg is installed on your system:")
    print("  Linux: sudo apt-get install ffmpeg")
    print("  MacOS: brew install ffmpeg")
    print("  Windows: Download from https://ffmpeg.org/download.html")
    sys.exit(1)


class SampleAudioGenerator:
    """Generate sample audio files for STT testing."""

    # Sample texts in different languages
    SAMPLES: Dict[str, Tuple[str, str, str]] = {
        "english_sample.wav": (
            "Hello, this is UniqGuru voice-to-text system. "
            "It accurately transcribes speech in multiple languages "
            "using advanced AI technology.",
            "en",
            "English"
        ),
        "chinese_sample.wav": (
            "你好，这是UniqGuru语音转文字系统。"
            "它使用先进的人工智能技术准确转录多种语言的语音。",
            "zh-CN",
            "Chinese (Mandarin)"
        ),
        "malay_sample.wav": (
            "Selamat datang ke UniqGuru. "
            "Sistem ini boleh menukar suara kepada teks dengan tepat "
            "menggunakan teknologi AI yang canggih.",
            "ms",
            "Malay"
        ),
    }

    def __init__(self, output_dir: str = "samples"):
        """
        Initialize the audio generator.

        Args:
            output_dir: Directory to save generated audio files
        """
        self.output_dir = Path(output_dir)
        self.temp_dir = self.output_dir / "temp"

    def create_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        print(f"✓ Created/verified directory: {self.output_dir.absolute()}")

    def generate_audio(
        self,
        text: str,
        lang: str,
        output_file: str,
        lang_name: str
    ) -> bool:
        """
        Generate audio file from text using gTTS.

        Args:
            text: Text to convert to speech
            lang: Language code (e.g., 'en', 'zh-CN', 'ms')
            output_file: Output filename
            lang_name: Human-readable language name

        Returns:
            True if successful, False otherwise
        """
        try:
            print(f"\n[{lang_name}] Generating {output_file}...")
            print(f"  Text: {text[:50]}..." if len(text) > 50 else f"  Text: {text}")

            # Generate speech using gTTS
            temp_mp3 = self.temp_dir / f"{Path(output_file).stem}.mp3"
            tts = gTTS(text=text, lang=lang, slow=False)
            tts.save(str(temp_mp3))
            print(f"  ✓ Generated temporary MP3")

            # Convert to WAV format (16kHz, mono) for Whisper compatibility
            audio = AudioSegment.from_mp3(str(temp_mp3))
            audio = audio.set_frame_rate(16000)  # 16kHz sample rate
            audio = audio.set_channels(1)  # Mono

            output_path = self.output_dir / output_file
            audio.export(
                str(output_path),
                format="wav",
                parameters=["-ar", "16000", "-ac", "1"]
            )

            # Get file size
            file_size = output_path.stat().st_size / 1024  # KB
            print(f"  ✓ Converted to WAV (16kHz, mono)")
            print(f"  ✓ Saved: {output_path.absolute()} ({file_size:.1f} KB)")

            # Clean up temporary file
            temp_mp3.unlink()

            return True

        except Exception as e:
            print(f"  ✗ Error generating {output_file}: {e}")
            return False

    def cleanup_temp(self) -> None:
        """Remove temporary directory."""
        try:
            if self.temp_dir.exists():
                for file in self.temp_dir.iterdir():
                    file.unlink()
                self.temp_dir.rmdir()
                print(f"\n✓ Cleaned up temporary files")
        except Exception as e:
            print(f"\n⚠ Warning: Could not clean up temp directory: {e}")

    def generate_all(self) -> None:
        """Generate all sample audio files."""
        print("=" * 70)
        print("UniqGuru STT - Sample Audio Generator")
        print("=" * 70)

        # Create directories
        self.create_directories()

        # Generate each sample
        success_count = 0
        total_count = len(self.SAMPLES)

        for filename, (text, lang, lang_name) in self.SAMPLES.items():
            if self.generate_audio(text, lang, filename, lang_name):
                success_count += 1

        # Cleanup
        self.cleanup_temp()

        # Summary
        print("\n" + "=" * 70)
        print(f"Summary: Generated {success_count}/{total_count} sample files")
        print("=" * 70)

        if success_count == total_count:
            print("\n✓ All sample audio files generated successfully!")
            print(f"\nSample files are available in: {self.output_dir.absolute()}")
            print("\nYou can now test the STT system with these samples:")
            print("  python main.py")
        else:
            print(f"\n⚠ Warning: Only {success_count} out of {total_count} files generated")
            sys.exit(1)


def check_dependencies() -> bool:
    """
    Check if all required dependencies are available.

    Returns:
        True if all dependencies are available, False otherwise
    """
    missing = []

    # Check Python packages
    try:
        import gtts
    except ImportError:
        missing.append("gtts (pip install gtts)")

    try:
        import pydub
    except ImportError:
        missing.append("pydub (pip install pydub)")

    # Check ffmpeg
    try:
        from pydub.utils import which
        if not which("ffmpeg") and not which("avconv"):
            missing.append("ffmpeg (system package)")
    except:
        pass

    if missing:
        print("Error: Missing dependencies:")
        for dep in missing:
            print(f"  - {dep}")
        return False

    return True


def main() -> None:
    """Main entry point."""
    # Check dependencies
    if not check_dependencies():
        print("\nPlease install missing dependencies and try again.")
        sys.exit(1)

    # Generate samples
    generator = SampleAudioGenerator()
    generator.generate_all()


if __name__ == "__main__":
    main()

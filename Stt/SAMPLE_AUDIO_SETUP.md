# Sample Audio Generator - Setup Guide

## Overview

The `create_sample_audio.py` script generates sample audio files in multiple languages for testing the UniqGuru STT system.

## Generated Files

The script creates 3 WAV files in the `samples/` directory:

1. **english_sample.wav** - English demo text
2. **chinese_sample.wav** - Chinese (Mandarin) demo text
3. **malay_sample.wav** - Malay demo text

All files are formatted for Whisper compatibility:
- Format: WAV
- Sample Rate: 16kHz
- Channels: Mono (1 channel)

## Installation

### Step 1: Install System Dependencies (ffmpeg)

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install -y ffmpeg
```

**MacOS:**
```bash
brew install ffmpeg
```

**Windows:**
1. Download ffmpeg from https://ffmpeg.org/download.html
2. Extract and add to system PATH
3. Restart terminal

### Step 2: Install Python Dependencies

**Activate your virtual environment:**
```bash
# Linux/MacOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

**Install required packages:**
```bash
pip install gtts pydub
```

Or add to `requirements.txt`:
```
gtts>=2.3.0
pydub>=0.25.0
```

Then install:
```bash
pip install -r requirements.txt
```

## Usage

### Generate All Sample Files

```bash
python create_sample_audio.py
```

### Expected Output

```
======================================================================
UniqGuru STT - Sample Audio Generator
======================================================================
✓ Created/verified directory: /path/to/samples

[English] Generating english_sample.wav...
  Text: Hello, this is UniqGuru voice-to-text system...
  ✓ Generated temporary MP3
  ✓ Converted to WAV (16kHz, mono)
  ✓ Saved: /path/to/samples/english_sample.wav (45.2 KB)

[Chinese (Mandarin)] Generating chinese_sample.wav...
  Text: 你好，这是UniqGuru语音转文字系统...
  ✓ Generated temporary MP3
  ✓ Converted to WAV (16kHz, mono)
  ✓ Saved: /path/to/samples/chinese_sample.wav (38.7 KB)

[Malay] Generating malay_sample.wav...
  Text: Selamat datang ke UniqGuru...
  ✓ Generated temporary MP3
  ✓ Converted to WAV (16kHz, mono)
  ✓ Saved: /path/to/samples/malay_sample.wav (42.1 KB)

✓ Cleaned up temporary files

======================================================================
Summary: Generated 3/3 sample files
======================================================================

✓ All sample audio files generated successfully!

Sample files are available in: /path/to/samples

You can now test the STT system with these samples:
  python main.py
```

## Troubleshooting

### Error: ModuleNotFoundError: No module named 'gtts'

**Solution:** Install missing dependencies
```bash
pip install gtts pydub
```

### Error: ffmpeg not found

**Solution:** Install ffmpeg system package (see Step 1 above)

### Error: Permission denied

**Solution:** Make script executable
```bash
chmod +x create_sample_audio.py
```

### Error: Cannot connect to Google TTS

**Solution:** Check internet connection. gTTS requires internet access to generate audio.

### Alternative: Offline Generation with pyttsx3

If you need offline audio generation, you can use `pyttsx3` instead. However, note that:
- pyttsx3 has limited language support
- Audio quality may vary by platform
- Requires platform-specific TTS engines

## Testing the Generated Samples

After generating the samples, test them with your STT system:

```bash
# Run the main application
python main.py

# The application will detect the sample files in the samples/ directory
# You can use them for testing transcription accuracy
```

## Script Features

- **Multi-language support**: English, Chinese, Malay (easily extensible)
- **Whisper-compatible format**: 16kHz, mono WAV files
- **Progress tracking**: Real-time status updates
- **Error handling**: Graceful failure with clear error messages
- **Automatic cleanup**: Removes temporary files
- **Dependency checking**: Validates requirements before running

## Customization

To add more languages or modify sample texts, edit the `SAMPLES` dictionary in `create_sample_audio.py`:

```python
SAMPLES: Dict[str, Tuple[str, str, str]] = {
    "filename.wav": (
        "Text to speak",
        "language-code",  # See gTTS docs for codes
        "Language Name"
    ),
    # Add more samples here
}
```

## Language Codes

Common gTTS language codes:
- English: `en`
- Chinese (Mandarin): `zh-CN`
- Malay: `ms`
- Spanish: `es`
- French: `fr`
- German: `de`
- Japanese: `ja`
- Korean: `ko`
- Hindi: `hi`
- Arabic: `ar`

Full list: https://gtts.readthedocs.io/en/latest/module.html#languages

## License

Part of the UniqGuru STT system.

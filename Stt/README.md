# UniqGuru AI ToolBox - Voice-to-Text

Professional speech-to-text transcription tool with dual-engine support (Offline Whisper + Online Deepgram) for English, Chinese, and Bahasa Melayu.

## 🎯 Features

### Dual-Engine Support
- **Offline STT**: faster-whisper (large-v3 model) - Best accuracy, runs locally, no API costs
- **Online STT**: Deepgram API - Fastest transcription, real-time streaming

### Multi-Language
- 🇬🇧 English
- 🇨🇳 Chinese (中文)
- 🇲🇾 Bahasa Melayu

### Dual Mode Operation
- **File Upload**: Transcribe audio files (WAV, MP3, M4A, FLAC, OGG, etc.)
- **Live Recording**: Real-time transcription from microphone

### Export Options
- Plain text (TXT)
- JSON with metadata (timestamps, confidence, language)

### API Management (Deepgram)
- API key validation
- Account balance display
- Usage tracking (characters, requests, estimated cost)

---

## 📋 Requirements

### System Requirements
- **OS**: Windows 10/11, Linux, macOS
- **Python**: 3.10 or higher
- **RAM**: 8GB minimum (16GB recommended for Whisper large model)
- **Disk**: 5GB free space (for Whisper large-v3 model ~3GB)
- **GPU** (optional but recommended):
  - NVIDIA GPU with CUDA support (RTX 2060 or better)
  - OR AMD GPU with ROCm support
  - OR Apple Silicon (M1/M2/M3)

### Performance Expectations

#### Offline STT (Whisper large-v3)
| Hardware | 1-min audio | 10-min audio |
|----------|-------------|--------------|
| RTX 3060 GPU | 20-40s | 3-7 min |
| GTX 1660 GPU | 60-120s | 10-20 min |
| 8-core CPU | 10-15 min | 1.5-2.5 hrs |

#### Online STT (Deepgram)
| Hardware | 1-min audio | 10-min audio |
|----------|-------------|--------------|
| Any | 2-5s | 5-15s |

---

## 🚀 Quick Start

### 1. Clone Repository
```bash
cd /home/amd/UniqGuru/Stt
```

### 2. Create Virtual Environment
```bash
# Linux/macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**For GPU support (NVIDIA CUDA):**
```bash
# Install PyTorch with CUDA support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### 4. Configure Deepgram (Optional)
If you want to use online transcription:

1. Sign up at [Deepgram](https://console.deepgram.com)
2. Get your API key
3. Create `.env` file:
   ```bash
   cp .env.example .env
   nano .env  # or use any text editor
   ```
4. Add your key:
   ```
   DEEPGRAM_API_KEY=your_api_key_here
   ```

### 5. Launch Application
```bash
python main.py
```

On first run, the Whisper large-v3 model (~3GB) will be downloaded automatically.

---

## 📖 Usage Guide

### Offline STT (Whisper)

#### File Upload Mode
1. Open **Offline STT** tab
2. Select **File Upload** mode
3. Choose language (English / 中文 / Bahasa Melayu)
4. Click **Upload Audio File**
5. Select your audio file
6. Click **Start Transcription**
7. Wait for progress bar to complete
8. Export as TXT or JSON

#### Live Microphone Mode
1. Open **Offline STT** tab
2. Select **Live Microphone** mode
3. Choose language
4. Click **Start Recording**
5. Speak into your microphone
6. Click **Stop Recording** when done
7. Transcription will process automatically
8. Export results

### Online STT (Deepgram)

#### Setup API Key
1. Open **Online STT** tab
2. Paste your Deepgram API key in the text field
3. Click **Validate Key**
4. If valid, click **Save Key**
5. Click **Refresh Balance** to see your account balance

#### File Upload Mode
1. Select **File Upload** mode
2. Choose language
3. Upload and transcribe (same as offline mode)
4. Results appear faster than offline mode

#### Live Streaming Mode
1. Select **Live Streaming** mode
2. Choose language
3. Click **Start Streaming**
4. Speak into microphone
5. See **real-time** transcript updates
6. Click **Stop Streaming** when done

### Settings

#### Offline Settings
- **Model Size**: Select Whisper model (large-v3 for best accuracy)
- **Compute Type**:
  - Auto (recommended): Automatically detects GPU/CPU
  - GPU (float16): Best quality + speed, requires NVIDIA GPU
  - CPU (int8): Slower but works on any CPU
- **Download Model**: Manually download model if needed

#### General Settings
- **Default Engine**: Choose which engine to use by default
- **Auto-save**: Automatically save transcripts after completion
- **Export Folder**: Choose where to save exported files

---

## 🎹 Keyboard Shortcuts

- `Ctrl+O`: Open file
- `Ctrl+S`: Save transcript
- `Ctrl+Q`: Quit application

---

## 🛠️ Troubleshooting

### "tkinter not found" error
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# Fedora
sudo dnf install python3-tkinter

# macOS
# tkinter comes with Python installation
```

### Whisper model download fails
```bash
# Manually download model
python -c "from faster_whisper import WhisperModel; WhisperModel('large-v3')"
```

### GPU not detected
```bash
# Check CUDA availability
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"

# If False, reinstall PyTorch with CUDA:
pip uninstall torch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### Microphone not working
1. Check system audio permissions
2. Run device test:
   ```bash
   python src/audio_capture.py
   ```
3. Select correct device in system settings

### Deepgram API errors
- **401 Unauthorized**: Invalid API key
- **429 Too Many Requests**: Rate limit exceeded
- **402 Payment Required**: Insufficient balance

---

## 📁 Project Structure

```
Stt/
├── src/
│   ├── gui.py                  # Main Tkinter GUI
│   ├── whisper_offline.py      # Offline STT engine
│   ├── deepgram_batch.py       # Deepgram file upload
│   ├── deepgram_stream.py      # Deepgram live streaming
│   ├── audio_capture.py        # Microphone input
│   ├── stt_engine_base.py      # Base class for engines
│   └── config.py               # Configuration manager
├── samples/                    # Sample audio files (optional)
├── exports/                    # Exported transcripts (auto-created)
├── main.py                     # Application entry point
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template
├── README.md                   # This file
└── ARCHITECTURE.md             # Technical architecture docs
```

---

## 🧪 Testing

### Test Offline Engine
```bash
# Transcribe a file
python src/whisper_offline.py samples/english_sample.wav en

# Test microphone capture
python src/audio_capture.py
```

### Test Online Engine
```bash
# Requires DEEPGRAM_API_KEY in .env
python src/deepgram_batch.py samples/english_sample.wav en
```

### Run Full Application
```bash
python main.py
```

---

## 💰 Cost Comparison

### Offline (Whisper)
- **Cost**: $0 (one-time model download ~3GB)
- **Privacy**: 100% local processing
- **Speed**: Slower (but improving with GPU)
- **Best for**: Long files, privacy-sensitive content

### Online (Deepgram)
- **Cost**: ~$0.0125 per minute ($0.75/hour)
- **Privacy**: Audio sent to cloud
- **Speed**: Very fast (real-time or better)
- **Best for**: Quick transcriptions, real-time streaming

---

## 📊 Supported Audio Formats

### Offline (Whisper)
WAV, MP3, M4A, FLAC, OGG, OPUS, WebM, MP4, AAC, WMA

### Online (Deepgram)
WAV, MP3, M4A, FLAC, OGG, OPUS, WebM, MP4, AAC

---

## 🔐 Privacy & Security

- **Offline mode**: All processing happens locally, no data leaves your device
- **Online mode**: Audio is sent to Deepgram servers (see [Deepgram Privacy Policy](https://deepgram.com/privacy))
- **API Keys**: Stored locally in config file (not in code/repo)
- **Config location**:
  - Windows: `%APPDATA%/UniqGuru/config.json`
  - Linux: `~/.config/uniqguru/config.json`
  - macOS: `~/Library/Application Support/UniqGuru/config.json`

---

## 📝 License

Copyright © 2025 UniqGuru. All rights reserved.

---

## 🙋 Support

### Get Help
- Check this README's troubleshooting section
- Review [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
- Review [WHISPER_OFFLINE_GUIDE.md](WHISPER_OFFLINE_GUIDE.md) for Whisper-specific help

### Report Issues
- Provide:
  - OS and Python version (`python --version`)
  - Error messages (full traceback)
  - Steps to reproduce
  - Hardware specs (CPU/GPU)

---

## 🚧 Roadmap

### Phase 1 (Current - Proto Demo)
- [x] Dual-engine support (Whisper + Deepgram)
- [x] Multi-language (EN, ZH, MS)
- [x] File upload + live mic modes
- [x] Export TXT/JSON
- [x] API key management + usage tracking

### Phase 2 (Post-Demo)
- [ ] Bluetooth headset support
- [ ] VAD (Voice Activity Detection)
- [ ] SRT subtitle export
- [ ] Batch processing (multiple files)
- [ ] WER/CER evaluation tools

### Phase 3 (Future)
- [ ] PyInstaller EXE packaging
- [ ] Windows installer (MSI)
- [ ] Desktop notifications
- [ ] Auto-update mechanism
- [ ] Tauri migration (Rust + Web UI)

---

## 🎉 Quick Demo for Thursday

### Recommended Flow:

1. **Launch app**: `python main.py`

2. **Demo Offline STT (Whisper)**:
   - Upload a 10-second English audio file
   - Show high accuracy transcript
   - Export as JSON

3. **Demo Multi-Language**:
   - Upload Chinese audio → show Chinese transcript
   - Upload Malay audio → show Malay transcript

4. **Demo Online STT (Deepgram)**:
   - Show API key validation
   - Show account balance
   - Upload same files → compare speed vs Whisper
   - Show usage tracking (characters, cost)

5. **Demo Live Recording**:
   - Use either Offline or Online mode
   - Speak in Malay: "Selamat pagi, saya akan tunjukkan sistem transkripsi..."
   - Show real-time or near-real-time results

**Total demo time**: ~10-15 minutes

---

**Made with ❤️ for UniqGuru**

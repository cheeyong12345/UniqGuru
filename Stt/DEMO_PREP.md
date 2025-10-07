# UniqGuru STT - Demo Preparation for Thursday

## 📅 Demo Date: Thursday, Oct 9, 2025

---

## ✅ Completed Features

### Core Engines
- [x] **Offline STT**: faster-whisper with large-v3 model (best accuracy)
- [x] **Online STT**: Deepgram API integration (fastest speed)
- [x] **Dual-engine architecture** with unified interface

### Supported Languages
- [x] English
- [x] Chinese (中文)
- [x] Bahasa Melayu

### Modes
- [x] **File Upload**: Transcribe audio files (WAV, MP3, M4A, FLAC, etc.)
- [x] **Live Microphone**: Real-time recording and transcription

### GUI Features
- [x] 3-tab interface (Offline STT, Online STT, Settings)
- [x] Language selector
- [x] Progress bars for transcription
- [x] Export to TXT and JSON
- [x] **Deepgram API management**:
  - API key input with validation
  - Account balance display
  - Usage tracking (characters, requests, estimated cost)
- [x] Status indicators and error messages
- [x] Thread-safe background processing

### Export Options
- [x] Plain text (TXT)
- [x] JSON with metadata (language, confidence, duration, timestamps)

---

## 🚀 Quick Start Guide

### Installation (Already Done!)
```bash
cd /home/amd/UniqGuru/Stt

# Virtual environment already created and activated
# Dependencies already installed

# Verify installation
source venv/bin/activate
python main.py --version
```

### Launch Application
**Linux/macOS:**
```bash
./run.sh
```

**Windows:**
```batch
run.bat
```

**Or manually:**
```bash
source venv/bin/activate  # Windows: venv\Scripts\activate
python main.py
```

---

## 📋 Pre-Demo Checklist

### 1. Prepare Sample Audio Files (REQUIRED)

You need 3 sample audio files for the demo:

#### Option A: Record Your Own (Recommended)
Use your phone or computer to record 10-second audio clips:

**English sample** (`samples/english_sample.wav`):
> "Hello, welcome to the UniqGuru voice-to-text demonstration. This tool uses artificial intelligence to transcribe speech accurately in multiple languages."

**Chinese sample** (`samples/chinese_sample.wav`):
> "你好，欢迎使用UniqGuru语音转文字工具。这个系统可以准确地将语音转换成文字，支持多种语言。"

**Malay sample** (`samples/malay_sample.wav`):
> "Selamat datang ke UniqGuru. Sistem ini boleh menukarkan suara kepada teks dengan tepat dalam pelbagai bahasa termasuk Bahasa Melayu."

**How to record:**
1. Use Voice Recorder app (Windows) or QuickTime (Mac)
2. Speak clearly, 10 seconds each
3. Save as WAV or MP3
4. Place in `samples/` folder

#### Option B: Download Free Samples
Use free TTS services or public domain audio:
- [Natural Readers](https://www.naturalreaders.com/)
- [Google Cloud TTS](https://cloud.google.com/text-to-speech) (free trial)
- [TTSMaker](https://ttsmaker.com/)

### 2. Set Up Deepgram API Key (Optional but Recommended)

1. Sign up at [Deepgram Console](https://console.deepgram.com/)
2. Create a new project
3. Copy your API key
4. Either:
   - **Option A**: Create `.env` file:
     ```
     DEEPGRAM_API_KEY=your_api_key_here
     ```
   - **Option B**: Enter it in the GUI (Online STT tab)

**Note**: Deepgram offers $200 free credit for new signups!

### 3. Download Whisper Large Model (First Run)

On first launch, the Whisper large-v3 model (~3GB) will download automatically.

**To pre-download manually:**
```bash
source venv/bin/activate
python -c "from faster_whisper import WhisperModel; WhisperModel('large-v3')"
```

This takes 5-10 minutes on first run.

### 4. Test Before Demo

Run a complete test the day before:

```bash
# Launch GUI
python main.py

# Test each mode:
# 1. Offline File Upload (English)
# 2. Offline File Upload (Chinese)
# 3. Offline File Upload (Malay)
# 4. Online File Upload (with API key)
# 5. Live microphone (test with your voice)
```

---

## 🎬 Demo Script (15 minutes)

### Part 1: Introduction (2 min)

**Script:**
> "Welcome! Today I'm demonstrating UniqGuru AI ToolBox - Voice-to-Text.
>
> This tool offers two powerful engines:
> - **Offline STT** using OpenAI Whisper (large-v3 model) - best accuracy, 100% private
> - **Online STT** using Deepgram API - fastest speed, real-time streaming
>
> It supports 3 languages: English, Chinese, and Bahasa Melayu.
>
> Let me show you how it works."

### Part 2: Offline STT Demo (5 min)

**Steps:**
1. Launch application
2. Select **Offline STT** tab
3. Choose **File Upload** mode
4. Select language: **English**
5. Click **Upload Audio File**
6. Select `samples/english_sample.wav`
7. Click **Start Transcription**
8. *Show progress bar*
9. *Transcript appears* - "See how accurate it is!"
10. Click **Save as JSON**
11. Show exported file with metadata

**Repeat for Chinese:**
12. Change language to **中文 (Chinese)**
13. Upload `samples/chinese_sample.wav`
14. Show accurate Chinese transcription

**Repeat for Malay:**
15. Change language to **Bahasa Melayu**
16. Upload `samples/malay_sample.wav`
17. Show accurate Malay transcription

### Part 3: Online STT with Deepgram (4 min)

**Steps:**
1. Switch to **Online STT** tab
2. *If API key not set:*
   - Paste Deepgram API key
   - Click **Validate Key** (shows ✓)
   - Click **Save Key**
3. Click **Refresh Balance**
4. Show account balance: "$200.00" (if new account)
5. Upload the same English file
6. Show **much faster** transcription (2-5 seconds vs 30-60 seconds)
7. Show usage stats:
   - Characters processed
   - Estimated cost

### Part 4: Live Microphone Demo (3 min)

**Steps:**
1. Stay on **Online STT** tab (faster for demo)
2. Select **Live Streaming** mode
3. Choose language: **Bahasa Melayu**
4. Click **Start Streaming**
5. Speak clearly into mic:
   > "Selamat pagi semua. Saya akan tunjukkan sistem transkripsi secara langsung. UniqGuru boleh menukar suara kepada teks dengan cepat dan tepat."
6. Show real-time transcript appearing
7. Click **Stop Streaming**
8. Click **Save as TXT**
9. Show saved file

### Part 5: Comparison & Q&A (1 min)

**Talking points:**
- **Offline**: Best for privacy, long files, no API costs
- **Online**: Best for speed, real-time streaming
- **Both**: High accuracy across all 3 languages
- **Export**: Multiple formats for different use cases

---

## 🎯 Key Demo Highlights

### Unique Features to Emphasize

1. **Dual-Engine Flexibility**
   - Users choose based on needs (privacy vs speed)
   - Seamless switching between engines

2. **Enterprise-Grade Accuracy**
   - Whisper large-v3: State-of-the-art accuracy
   - Deepgram: Real-time with high accuracy

3. **True Multilingual**
   - Not just English - genuine support for Chinese & Malay
   - Accurate handling of mixed languages

4. **API Cost Transparency**
   - Shows balance and usage in real-time
   - Users know exactly what they're spending

5. **Production-Ready**
   - Professional GUI
   - Error handling
   - Export options
   - Background processing

---

## ⚠️ Potential Issues & Solutions

### Issue: Model download takes too long
**Solution:** Pre-download the model before demo (see step 3 above)

### Issue: Microphone not detected
**Solution:**
```bash
# Test microphone first
source venv/bin/activate
python src/audio_capture.py
```
Select correct device in system settings

### Issue: Deepgram API key invalid
**Solution:**
- Check for typos (copy-paste recommended)
- Ensure no extra spaces
- Try creating a new key

### Issue: Transcription seems slow (Offline mode)
**Expected behavior:**
- **No GPU**: 10-15 minutes for 1-minute audio (large-v3 model)
- **With GPU**: 20-40 seconds for 1-minute audio

**Demo tip:** Use shorter files (10-15 seconds) for faster demo

### Issue: GUI won't launch
**Solution:**
```bash
# Check tkinter installation
python -c "import tkinter"

# Ubuntu/Debian
sudo apt-get install python3-tk
```

---

## 📊 Performance Expectations

### Offline STT (Whisper large-v3)
| Hardware | 10-sec audio | 1-min audio |
|----------|--------------|-------------|
| RTX 3060 | 3-5s | 20-40s |
| CPU only | 1-2 min | 10-15 min |

### Online STT (Deepgram)
| Hardware | 10-sec audio | 1-min audio |
|----------|--------------|-------------|
| Any | <2s | 2-5s |

**Demo Recommendation**:
- Use **10-second files** for offline mode (faster demo)
- Use **online mode** for live mic demo (real-time)

---

## 🎤 Backup Plan

If live demo fails:

1. **Pre-record a screen capture** showing:
   - File upload working
   - All 3 languages working
   - Live mic working
   - Export working

2. **Prepare screenshots** of:
   - Successful transcriptions
   - API balance display
   - Export files

Tools for screen recording:
- **Windows**: Xbox Game Bar (Win+G)
- **Mac**: QuickTime Screen Recording
- **Linux**: OBS Studio or SimpleScreenRecorder

---

## 📁 Demo Files Checklist

Before demo, ensure these exist:

```
Stt/
├── samples/
│   ├── english_sample.wav    ✓ (10-15 sec)
│   ├── chinese_sample.wav    ✓ (10-15 sec)
│   └── malay_sample.wav      ✓ (10-15 sec)
├── .env                      ✓ (with DEEPGRAM_API_KEY)
└── exports/                  ✓ (auto-created)
```

---

## 🔧 Last-Minute Preparation (Day Before)

### Wednesday, Oct 8

1. **Test complete flow** (30 min)
2. **Record backup video** (15 min)
3. **Prepare demo script notes** (15 min)
4. **Check Deepgram balance** (2 min)
5. **Test on demo laptop** (if different from development)

### Thursday Morning (Before Demo)

1. **Launch app to verify it works** (2 min)
2. **Test microphone** (1 min)
3. **Check sample files are in place** (1 min)
4. **Review talking points** (5 min)

---

## 📞 Emergency Contacts

If you encounter issues:
- Check `README.md` Troubleshooting section
- Check `ARCHITECTURE.md` for technical details
- Check application logs (if errors occur)

---

## 🎉 Demo Success Checklist

- [ ] Sample audio files created (EN, ZH, MS)
- [ ] Whisper large-v3 model downloaded
- [ ] Deepgram API key set up and validated
- [ ] Complete test run successful
- [ ] Backup screen recording prepared
- [ ] Demo script reviewed
- [ ] Demo laptop tested (if applicable)
- [ ] Microphone tested
- [ ] Confident and ready!

---

## 💡 Pro Tips

1. **Use headphones** during mic demo to avoid feedback
2. **Speak clearly** and at normal pace
3. **Show the JSON export** - it's impressive with metadata
4. **Emphasize the API cost tracking** - unique feature
5. **Keep files short** (10-15 sec) for faster demo
6. **Practice the flow** at least once

---

**Good luck with your demo! You've got this! 🚀**

---

**Last updated**: Oct 6, 2025
**Demo date**: Thursday, Oct 9, 2025

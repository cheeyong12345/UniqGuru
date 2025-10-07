# Creating Sample Audio Files for Demo

## Quick Options

### Option 1: Record on Your Phone (Easiest)

1. **Record** using Voice Recorder app (3 clips, 10 seconds each)
2. **Transfer** to `samples/` folder via USB or cloud
3. **Rename** files:
   - `english_sample.wav` (or .m4a, .mp3)
   - `chinese_sample.wav`
   - `malay_sample.wav`

**Scripts to read:**

**English:**
> "Hello, this is a test of the UniqGuru voice to text system. It can accurately transcribe speech in multiple languages including English."

**Chinese:**
> "你好，这是UniqGuru语音转文字系统的测试。它可以准确地转录多种语言的语音。"

**Malay:**
> "Selamat datang. Ini adalah ujian sistem transkripsi UniqGuru. Sistem ini boleh menukar suara kepada teks dengan tepat."

---

### Option 2: Use Free Online TTS (Text-to-Speech)

#### [TTSMaker](https://ttsmaker.com/) - FREE, No Signup
1. Go to https://ttsmaker.com/
2. Paste text (see scripts above)
3. Select language:
   - English: Select "English (US)" or "English (UK)"
   - Chinese: Select "Chinese (Mandarin)"
   - Malay: Select "Malay"
4. Click "Convert to Speech"
5. Download as MP3
6. Move to `samples/` folder

#### [Natural Readers](https://www.naturalreaders.com/online/) - FREE
1. Go to https://www.naturalreaders.com/online/
2. Paste text
3. Select voice (English, Chinese, Malay available)
4. Click "Play" then download
5. Move to `samples/` folder

---

### Option 3: Use Google Cloud TTS (High Quality)

#### Setup (One-time):
1. Go to [Google Cloud TTS](https://cloud.google.com/text-to-speech)
2. Click "Try it"
3. Enable the API (free trial: $300 credit)

#### Generate Audio:
1. Select language:
   - English (US) - `en-US`
   - Chinese (Mandarin) - `cmn-CN`
   - Malay - `ms-MY`
2. Paste text
3. Click "Speak it"
4. Download WAV file
5. Move to `samples/` folder

---

### Option 4: Use Windows Voice Recorder (Windows Only)

1. Open **Voice Recorder** app (built-in to Windows)
2. Click record button (red circle)
3. Speak the script clearly
4. Click stop button (square)
5. Right-click → "Open file location"
6. Copy file to `samples/` folder
7. Rename appropriately

**Tips:**
- Speak clearly and at normal pace
- Quiet environment (close windows, turn off fans)
- 2-3 feet from microphone
- Don't speak too loudly

---

### Option 5: Use macOS QuickTime (Mac Only)

1. Open **QuickTime Player**
2. File → New Audio Recording
3. Click red record button
4. Speak the script
5. Click stop button
6. File → Save As...
7. Save to `samples/` folder
8. Rename appropriately

---

## Sample Text Scripts (Copy & Paste)

### English (10 seconds)
```
Hello, welcome to the UniqGuru voice-to-text demonstration. This tool uses artificial intelligence to transcribe speech accurately in multiple languages.
```

### Chinese (10 seconds)
```
你好，欢迎使用UniqGuru语音转文字工具。这个系统可以准确地将语音转换成文字，支持多种语言。
```

### Malay (10 seconds)
```
Selamat datang ke UniqGuru. Sistem ini boleh menukarkan suara kepada teks dengan tepat dalam pelbagai bahasa termasuk Bahasa Melayu.
```

---

## Alternative: Longer Scripts (30 seconds)

If you want more impressive demos with longer audio:

### English (30 seconds)
```
Welcome to UniqGuru AI ToolBox. This is a demonstration of our advanced voice-to-text transcription system. The tool supports two powerful engines: an offline mode using Whisper AI for maximum privacy and accuracy, and an online mode using Deepgram API for real-time transcription. Both engines deliver exceptional results across English, Chinese, and Bahasa Melayu.
```

### Chinese (30 seconds)
```
欢迎使用UniqGuru人工智能工具箱。这是我们先进的语音转文字系统的演示。该工具支持两个强大的引擎：离线模式使用Whisper AI，提供最大的隐私和准确性；在线模式使用Deepgram API，实现实时转录。两种引擎都能在英语、中文和马来语中提供出色的结果。
```

### Malay (30 seconds)
```
Selamat datang ke UniqGuru AI ToolBox. Ini adalah demonstrasi sistem transkripsi suara ke teks kami yang canggih. Alat ini menyokong dua enjin yang kuat: mod luar talian menggunakan Whisper AI untuk privasi dan ketepatan maksimum, dan mod dalam talian menggunakan Deepgram API untuk transkripsi masa nyata. Kedua-dua enjin memberikan hasil yang luar biasa dalam bahasa Inggeris, Cina, dan Melayu.
```

---

## File Format Recommendations

**Best formats (in order of preference):**
1. **WAV** (16-bit, 16kHz, mono) - Best quality, works everywhere
2. **MP3** (128kbps or higher) - Good quality, smaller file
3. **M4A** (AAC) - Good quality, smaller file
4. **FLAC** - Lossless quality (larger files)

**To convert:**
- Use [CloudConvert](https://cloudconvert.com/) (free online converter)
- Or use [Audacity](https://www.audacityteam.org/) (free desktop app)

---

## Quick Test

After creating samples, test them:

```bash
cd /home/amd/UniqGuru/Stt
source venv/bin/activate

# Test offline engine
python src/whisper_offline.py samples/english_sample.wav en

# Test online engine (requires API key in .env)
python src/deepgram_batch.py samples/english_sample.wav en
```

---

## Troubleshooting

### "File not found" error
- Check file is in `samples/` folder
- Check filename matches exactly
- Check file extension (.wav, .mp3, etc.)

### "Unsupported format" error
- Convert to WAV or MP3 using CloudConvert
- Ensure file isn't corrupted (try playing it first)

### Poor transcription quality
- Re-record with clearer speech
- Use quieter environment
- Speak at normal pace (not too fast/slow)
- Check audio volume (not too quiet/loud)

---

**Estimated time:** 10-15 minutes to create all 3 samples

**Recommended:** Option 1 (record on phone) or Option 2 (TTSMaker) for fastest results.

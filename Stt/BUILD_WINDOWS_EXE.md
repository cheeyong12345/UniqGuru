# How to Build Windows Executable

## Quick Steps (Windows Machine)

### 1. Install PyInstaller
```bash
pip install pyinstaller
```

### 2. Create the Executable (Simple Method)
```bash
# Navigate to project directory
cd C:\path\to\UniqGuru\Stt

# Create executable with bundled model
pyinstaller --onedir --windowed --name UniqGuruSTT main.py

# OR use the spec file (recommended)
pyinstaller uniqguru_stt.spec
```

### 3. Build with Automation Script (Easiest)
```bash
python build_windows_installer.py --version 1.0.0
```

## Detailed Steps

### Option A: Quick Build (No Installer)

1. **On Windows machine, open Command Prompt**:
```batch
# Install PyInstaller
pip install pyinstaller

# Navigate to project
cd C:\Users\cheeytan\UniqGuru\Stt

# Build executable
pyinstaller --onedir ^
  --windowed ^
  --name UniqGuruSTT ^
  --add-data "src;src" ^
  --add-data "samples;samples" ^
  --hidden-import faster_whisper ^
  --hidden-import torch ^
  --hidden-import sounddevice ^
  main.py
```

2. **Find executable in**:
```
dist\UniqGuruSTT\UniqGuruSTT.exe
```

3. **Copy entire `dist\UniqGuruSTT\` folder to demo machine**

### Option B: Full Installer (Professional)

1. **Install requirements**:
```batch
pip install pyinstaller
# Download Inno Setup from: https://jrsoftware.org/isdl.php
```

2. **Build using automation script**:
```batch
python build_windows_installer.py --version 1.0.0
```

3. **Output**:
```
dist\installer\UniqGuru_STT_Setup_v1.0.0.exe
```

### Option C: Manual Step-by-Step

1. **Prepare icon** (optional):
```batch
# Convert logo to ICO format
# Use online converter or PIL
```

2. **Edit spec file** (`uniqguru_stt.spec`):
```python
# Change icon path if you have one
icon='assets/uniqguru_logo.ico'
```

3. **Build with spec**:
```batch
pyinstaller uniqguru_stt.spec --clean
```

4. **Create installer** (optional):
```batch
# Install Inno Setup first
iscc installer.iss
```

## For Demo (Simplest Method)

If you just need it working for the demo:

### On Windows Demo Machine:

```batch
# 1. Copy entire project folder to Windows machine
# 2. Install Python 3.12+
# 3. Install dependencies
pip install -r requirements.txt

# 4. Run directly from source
python main.py
```

## Troubleshooting

### If "Module not found" errors:
```batch
# Add hidden imports
pyinstaller --hidden-import=whisper_offline ^
  --hidden-import=audio_capture ^
  --hidden-import=faster_whisper ^
  main.py
```

### If model not found:
```batch
# Include model folder
pyinstaller --add-data "models;models" main.py
```

### If GUI doesn't show:
```batch
# Use --windowed flag
pyinstaller --windowed main.py
```

## File Size Expectations

- Without model: ~100MB
- With large-v3 model: ~3.5GB
- Compressed installer: ~2GB

## Quick Test

After building, test:
```batch
cd dist\UniqGuruSTT
UniqGuruSTT.exe
```

---

**For Thursday's demo, the simplest option is to run from source on the demo machine!**
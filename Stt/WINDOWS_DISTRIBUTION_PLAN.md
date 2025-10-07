# Windows Distribution Plan - UniqGuru STT

**Status**: Planning Phase
**Target**: Production-ready Windows installer with Whisper large-v3 model
**Date**: October 6, 2025

---

## 📦 Distribution Challenge

### The Problem
- **Application Size**: ~50MB (Python + dependencies)
- **Whisper Model Size**: ~3GB (large-v3 model)
- **Total Package**: ~3.1GB installer
- **User Experience**: Large download vs first-run wait time

### Key Questions
1. Should we bundle the model in the installer?
2. How to minimize download size?
3. How to handle model updates?
4. Code signing requirements?

---

## 🎯 Distribution Strategies (3 Options)

### Option A: Full Bundle (Recommended for Enterprise)
**Approach**: Include everything in one installer

**Pros:**
- ✅ Works offline immediately after install
- ✅ No surprises for users (all-in-one)
- ✅ Predictable installation
- ✅ Professional appearance

**Cons:**
- ❌ Large download (~3.5GB)
- ❌ Slow installer creation
- ❌ Model updates require full reinstall

**Best For**: Enterprise deployments, government, offline environments

**Implementation**:
```python
# PyInstaller spec file (uniqguru_stt.spec)
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('models/whisper-large-v3/*', 'models/whisper-large-v3/'),  # Bundle model
        ('src/*.py', 'src/'),
        ('assets/*', 'assets/'),
    ],
    hiddenimports=[
        'faster_whisper',
        'torch',
        'sounddevice',
        'tkinter',
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=['deepgram'],  # Optional, reduce size
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='UniqGuruSTT',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # Compress executable
    console=False,  # No console window
    icon='assets/icon.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='UniqGuruSTT',
)
```

**Inno Setup Script**:
```inno
[Setup]
AppName=UniqGuru AI ToolBox - Voice-to-Text
AppVersion=1.0.0
AppPublisher=UniqGuru
DefaultDirName={autopf}\UniqGuru\VoiceToText
DefaultGroupName=UniqGuru
OutputBaseFilename=UniqGuru_STT_Setup_v1.0.0
OutputDir=dist\installer
Compression=lzma2/max
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
SignTool=signtool  ; Code signing
WizardStyle=modern

[Files]
; Main executable
Source: "dist\UniqGuruSTT\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs

; Whisper model (3GB)
Source: "models\whisper-large-v3\*"; DestDir: "{app}\models\whisper-large-v3"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{group}\UniqGuru Voice-to-Text"; Filename: "{app}\UniqGuruSTT.exe"
Name: "{autodesktop}\UniqGuru STT"; Filename: "{app}\UniqGuruSTT.exe"

[Run]
Filename: "{app}\UniqGuruSTT.exe"; Description: "Launch UniqGuru STT"; Flags: nowait postinstall skipifsilent
```

**Estimated Sizes**:
- Installer download: ~3.5GB (with compression)
- Installed size: ~6GB (uncompressed)
- Installation time: 5-10 minutes

---

### Option B: On-Demand Download (Recommended for Public Release)
**Approach**: Small installer + model downloads on first run

**Pros:**
- ✅ Small initial download (~100MB)
- ✅ Faster installer creation
- ✅ Easy to update model separately
- ✅ Users can choose model size (tiny/small/large)

**Cons:**
- ❌ Requires internet on first run
- ❌ First-run wait time (5-10 min for 3GB)
- ❌ Potential download failures
- ❌ User frustration if connection slow

**Best For**: Public releases, SaaS model, frequent model updates

**Implementation**:

```python
# src/model_downloader.py
import os
import requests
from tqdm import tqdm
from pathlib import Path

class ModelDownloader:
    """Download Whisper models on demand"""

    MODELS = {
        'tiny': {
            'size_mb': 75,
            'url': 'https://huggingface.co/guillaumekln/faster-whisper-tiny',
        },
        'small': {
            'size_mb': 500,
            'url': 'https://huggingface.co/guillaumekln/faster-whisper-small',
        },
        'large-v3': {
            'size_mb': 3000,
            'url': 'https://huggingface.co/guillaumekln/faster-whisper-large-v3',
        }
    }

    def __init__(self, model_dir: str = None):
        """Initialize downloader"""
        if model_dir is None:
            # Store in user's AppData
            model_dir = os.path.join(
                os.getenv('APPDATA'),
                'UniqGuru',
                'models'
            )

        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)

    def is_model_downloaded(self, model_name: str) -> bool:
        """Check if model already exists"""
        model_path = self.model_dir / model_name

        # Check for key model files
        required_files = [
            'config.json',
            'model.bin',
            'vocabulary.txt',
        ]

        return all((model_path / f).exists() for f in required_files)

    def download_model(self, model_name: str, progress_callback=None):
        """
        Download Whisper model

        Args:
            model_name: Model size (tiny, small, large-v3)
            progress_callback: Function(current_mb, total_mb, percent)

        Returns:
            str: Path to downloaded model
        """
        if model_name not in self.MODELS:
            raise ValueError(f"Unknown model: {model_name}")

        model_info = self.MODELS[model_name]
        model_path = self.model_dir / model_name

        # Check if already downloaded
        if self.is_model_downloaded(model_name):
            print(f"✓ Model '{model_name}' already downloaded")
            return str(model_path)

        print(f"Downloading Whisper model: {model_name} ({model_info['size_mb']}MB)")
        print(f"This may take 5-10 minutes...")

        try:
            # Use faster-whisper's built-in download
            from faster_whisper import WhisperModel

            # This automatically downloads to cache
            # We'll track progress via file system
            model = WhisperModel(
                model_name,
                device="cpu",  # Just download, don't load GPU
                download_root=str(self.model_dir)
            )

            print(f"✓ Model downloaded successfully")
            return str(model_path)

        except Exception as e:
            raise RuntimeError(f"Failed to download model: {e}")

    def get_download_size(self, model_name: str) -> int:
        """Get download size in MB"""
        return self.MODELS.get(model_name, {}).get('size_mb', 0)


# src/first_run_wizard.py
import tkinter as tk
from tkinter import ttk, messagebox
import threading
from model_downloader import ModelDownloader

class FirstRunWizard:
    """First-run setup wizard with model download"""

    def __init__(self, parent=None):
        self.root = tk.Tk() if parent is None else tk.Toplevel(parent)
        self.root.title("UniqGuru STT - First Run Setup")
        self.root.geometry("600x400")
        self.root.resizable(False, False)

        self.downloader = ModelDownloader()
        self.selected_model = tk.StringVar(value="large-v3")

        self._create_ui()

    def _create_ui(self):
        """Create wizard UI"""
        # Header
        header = tk.Label(
            self.root,
            text="Welcome to UniqGuru Voice-to-Text",
            font=("Arial", 16, "bold")
        )
        header.pack(pady=20)

        # Description
        desc = tk.Label(
            self.root,
            text="First-time setup: Download Whisper AI model\n"
                 "This enables offline speech recognition.",
            font=("Arial", 10),
            justify=tk.CENTER
        )
        desc.pack(pady=10)

        # Model selection
        model_frame = tk.LabelFrame(self.root, text="Select Model", padx=20, pady=10)
        model_frame.pack(pady=20, padx=20, fill=tk.BOTH)

        models = [
            ("Tiny - 75MB (Fast, Basic Accuracy)", "tiny"),
            ("Small - 500MB (Good Balance)", "small"),
            ("Large-v3 - 3GB (Best Accuracy) [Recommended]", "large-v3"),
        ]

        for text, value in models:
            rb = tk.Radiobutton(
                model_frame,
                text=text,
                variable=self.selected_model,
                value=value,
                font=("Arial", 10)
            )
            rb.pack(anchor=tk.W, pady=5)

        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress = ttk.Progressbar(
            self.root,
            variable=self.progress_var,
            maximum=100,
            mode='determinate'
        )
        self.progress.pack(pady=10, padx=20, fill=tk.X)

        # Status label
        self.status_label = tk.Label(
            self.root,
            text="Click 'Download' to begin",
            font=("Arial", 9),
            fg="gray"
        )
        self.status_label.pack(pady=5)

        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)

        self.download_btn = tk.Button(
            button_frame,
            text="Download & Install",
            command=self._start_download,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            width=15
        )
        self.download_btn.pack(side=tk.LEFT, padx=5)

        self.cancel_btn = tk.Button(
            button_frame,
            text="Exit",
            command=self._on_cancel,
            width=10
        )
        self.cancel_btn.pack(side=tk.LEFT, padx=5)

    def _start_download(self):
        """Start model download in background thread"""
        model_name = self.selected_model.get()
        size_mb = self.downloader.get_download_size(model_name)

        # Confirm large download
        if size_mb > 1000:
            confirm = messagebox.askyesno(
                "Large Download",
                f"This will download {size_mb}MB ({size_mb/1024:.1f}GB).\n"
                f"Download may take 5-10 minutes.\n\n"
                f"Continue?",
                icon='warning'
            )
            if not confirm:
                return

        # Disable buttons during download
        self.download_btn.config(state=tk.DISABLED)
        self.cancel_btn.config(state=tk.DISABLED)

        # Start download thread
        thread = threading.Thread(
            target=self._download_thread,
            args=(model_name,),
            daemon=True
        )
        thread.start()

    def _download_thread(self, model_name):
        """Download model in background"""
        try:
            self._update_status(f"Downloading {model_name}...")

            # Simulate progress (faster-whisper doesn't provide real-time progress)
            # In production, monitor file size growth
            for i in range(0, 101, 10):
                self.progress_var.set(i)
                self.root.update_idletasks()

                if i == 10:
                    self._update_status("Downloading model files...")
                elif i == 50:
                    self._update_status("Almost there...")
                elif i == 90:
                    self._update_status("Finalizing...")

                # Actual download happens here
                if i == 50:
                    self.downloader.download_model(model_name)

            self.progress_var.set(100)
            self._update_status("✓ Download complete!")

            # Success message
            messagebox.showinfo(
                "Success",
                f"Model '{model_name}' installed successfully!\n\n"
                f"UniqGuru STT is ready to use.",
                parent=self.root
            )

            self.root.destroy()

        except Exception as e:
            self._update_status(f"❌ Error: {str(e)}")
            messagebox.showerror(
                "Download Failed",
                f"Failed to download model:\n{str(e)}\n\n"
                f"Please check your internet connection and try again.",
                parent=self.root
            )

            # Re-enable buttons
            self.download_btn.config(state=tk.NORMAL)
            self.cancel_btn.config(state=tk.NORMAL)

    def _update_status(self, text: str):
        """Update status label (thread-safe)"""
        self.status_label.config(text=text)
        self.root.update_idletasks()

    def _on_cancel(self):
        """Handle cancel/exit"""
        confirm = messagebox.askyesno(
            "Exit Setup",
            "Model is required for UniqGuru STT to work.\n\n"
            "Exit without downloading?",
            icon='warning',
            parent=self.root
        )
        if confirm:
            self.root.destroy()

    def run(self):
        """Run wizard"""
        self.root.mainloop()


# Modified main.py to check for model on startup
import tkinter as tk
from gui import UniqGuruGUI
from model_downloader import ModelDownloader
from first_run_wizard import FirstRunWizard

def main():
    """Application entry point"""

    # Check if model exists
    downloader = ModelDownloader()

    if not downloader.is_model_downloaded('large-v3'):
        # First run - show wizard
        print("First run detected - showing setup wizard...")
        wizard = FirstRunWizard()
        wizard.run()

        # Check if user completed download
        if not downloader.is_model_downloaded('large-v3'):
            print("Setup cancelled - exiting")
            return

    # Model exists - launch main app
    root = tk.Tk()
    app = UniqGuruGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
```

**Estimated Sizes**:
- Initial installer: ~100MB
- First-run download: ~3GB
- Total installed: ~6GB

---

### Option C: Hybrid (Tiny Bundled + Large Optional)
**Approach**: Bundle tiny model, offer large model upgrade

**Pros:**
- ✅ Works offline immediately (basic)
- ✅ Moderate download (~200MB)
- ✅ Users can upgrade later
- ✅ Flexible user experience

**Cons:**
- ❌ Two-tier user experience
- ❌ Confusion about model differences
- ❌ More complex UI logic

**Best For**: Freemium model, trial versions

**Implementation**: Combine Options A + B with model switcher in Settings tab

---

## 🏗️ Build Process

### Step 1: Prepare Environment
```bash
# Install build tools
pip install pyinstaller
pip install innosetup  # Or download installer

# Create build directory structure
mkdir -p dist/build
mkdir -p dist/installer
mkdir -p models/whisper-large-v3
```

### Step 2: Pre-download Model (Option A)
```bash
# Download model to bundle
python -c "from faster_whisper import WhisperModel; WhisperModel('large-v3', download_root='./models')"

# Verify model files
ls -lh models/whisper-large-v3/
# Should show: config.json, model.bin, vocabulary.txt (~3GB total)
```

### Step 3: Build Executable with PyInstaller
```bash
# Create spec file
pyi-makespec --onedir --windowed --name UniqGuruSTT main.py

# Edit spec file (see Option A example above)

# Build executable
pyinstaller uniqguru_stt.spec --clean

# Test executable
dist/UniqGuruSTT/UniqGuruSTT.exe
```

### Step 4: Create Installer with Inno Setup
```bash
# Compile installer script
iscc installer_script.iss

# Output: dist/installer/UniqGuru_STT_Setup_v1.0.0.exe
```

### Step 5: Code Sign (Optional but Recommended)
```bash
# Sign executable (prevents Windows SmartScreen warnings)
signtool sign /f "UniqGuru_CodeSign.pfx" /p PASSWORD /tr http://timestamp.digicert.com /td SHA256 /fd SHA256 "dist/UniqGuruSTT/UniqGuruSTT.exe"

# Sign installer
signtool sign /f "UniqGuru_CodeSign.pfx" /p PASSWORD /tr http://timestamp.digicert.com /td SHA256 /fd SHA256 "dist/installer/UniqGuru_STT_Setup_v1.0.0.exe"
```

---

## 📊 Size Optimization Techniques

### 1. Exclude Unnecessary Dependencies
```python
# In PyInstaller spec:
excludes=[
    'deepgram',      # If not using
    'matplotlib',    # If not plotting
    'pandas',        # If not doing data analysis
    'pytest',        # Testing only
    'sphinx',        # Docs only
],
```

### 2. Use UPX Compression
```python
# In PyInstaller spec:
exe = EXE(
    # ...
    upx=True,  # Compress executable
    upx_exclude=['Qt5Core.dll', 'Qt5Gui.dll'],  # Exclude Qt from compression
)
```

### 3. Split Model from Executable
```
UniqGuruSTT/
├── UniqGuruSTT.exe       # ~50MB
├── _internal/            # Dependencies
└── models/
    └── whisper-large-v3/  # 3GB (separate folder)
```

### 4. LZMA2 Installer Compression
```inno
[Setup]
Compression=lzma2/max      ; Best compression
SolidCompression=yes       ; 20-30% smaller
```

**Results**:
- Uncompressed: ~6GB
- LZMA2 compressed: ~3.5GB installer
- ~40% size reduction

---

## 🔐 Code Signing Workflow

### Why Code Signing?
- **Windows SmartScreen**: Unsigned apps show "Unknown Publisher" warning
- **User Trust**: Digital signature proves authenticity
- **Security**: Prevents tampering
- **Professional**: Required for enterprise deployment

### Certificate Options

#### Option 1: Standard Code Signing (~$200/year)
**Providers**: DigiCert, Sectigo, GlobalSign
**Process**:
1. Purchase certificate
2. Verify company identity (1-3 days)
3. Receive .pfx file + password
4. Sign with signtool

**Cost**: $200-$400/year

#### Option 2: EV Code Signing (~$400/year)
**Advantages**: Instant SmartScreen reputation (no warnings)
**Disadvantages**: Requires USB token, more expensive
**Best For**: High-volume distribution

### Signing Process
```bash
# Install Windows SDK (includes signtool)
# Download: https://developer.microsoft.com/en-us/windows/downloads/windows-sdk/

# Sign executable
"C:\Program Files (x86)\Windows Kits\10\bin\10.0.22621.0\x64\signtool.exe" sign ^
  /f "path\to\certificate.pfx" ^
  /p "CERTIFICATE_PASSWORD" ^
  /tr "http://timestamp.digicert.com" ^
  /td SHA256 ^
  /fd SHA256 ^
  "dist\UniqGuruSTT\UniqGuruSTT.exe"

# Verify signature
signtool verify /pa /v "dist\UniqGuruSTT\UniqGuruSTT.exe"
```

**Automated Signing in Inno Setup**:
```inno
[Setup]
SignTool=signtool

[Files]
; Files will be automatically signed during compilation
```

---

## 🚀 Installation Experience

### Option A: Full Bundle (3.5GB Installer)

**User Flow**:
1. Download `UniqGuru_STT_Setup_v1.0.0.exe` (3.5GB)
2. Run installer
3. Accept license
4. Choose install location
5. Wait 5-10 minutes (extraction)
6. Launch app → **Works immediately offline**

**First Launch Screen**:
```
┌─────────────────────────────────────────┐
│  UniqGuru AI ToolBox - Voice-to-Text    │
├─────────────────────────────────────────┤
│                                         │
│  ✓ Whisper large-v3 model ready        │
│  ✓ Offline mode enabled                │
│                                         │
│  [Start Using] [View Tutorial]         │
│                                         │
└─────────────────────────────────────────┘
```

### Option B: On-Demand Download (100MB Installer)

**User Flow**:
1. Download small installer (100MB)
2. Run installer (1 minute)
3. Launch app → **First-Run Wizard appears**
4. Choose model size (tiny/small/large-v3)
5. Download model (5-10 minutes for large-v3)
6. App ready

**First-Run Wizard**:
```
┌─────────────────────────────────────────────────────┐
│  Welcome to UniqGuru Voice-to-Text - First Run Setup│
├─────────────────────────────────────────────────────┤
│                                                     │
│  Select Whisper Model:                             │
│                                                     │
│  ○ Tiny - 75MB (Fast, Basic Accuracy)              │
│  ○ Small - 500MB (Good Balance)                    │
│  ● Large-v3 - 3GB (Best Accuracy) [Recommended]    │
│                                                     │
│  ─────────────────────────────────────────         │
│  [▓▓▓▓▓▓▓░░░░░░░] 45% - Downloading model...       │
│  Estimated time: 3 minutes remaining                │
│                                                     │
│  [Download & Install]  [Exit]                      │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 📦 Recommended Distribution Strategy

### For Thursday Demo
**Use Option A (Full Bundle)**
- **Why**: Offline demo environment, no internet dependency
- **Size**: Acceptable for demo (one-time download)
- **User Experience**: Works immediately, no surprises

### For Public Release (Post-Demo)
**Use Option B (On-Demand Download)**
- **Why**:
  - Smaller initial download (better conversion)
  - Users can choose model size (flexibility)
  - Easy to update models separately
  - Reduces bandwidth costs
- **Mitigation**: Clear progress indicators, offline fallback to tiny model

### Build Commands (Option A - Demo)
```bash
# 1. Download model
python -c "from faster_whisper import WhisperModel; WhisperModel('large-v3', download_root='./models')"

# 2. Build executable
pyinstaller uniqguru_stt.spec --clean

# 3. Create installer
iscc installer_demo.iss

# Output: UniqGuru_STT_Demo_v1.0.0.exe (~3.5GB)
```

---

## 🔄 Update Strategy

### Option 1: Full Reinstall (Simple)
- New version = new installer
- Users download and reinstall
- **Pro**: Simple, clean
- **Con**: Large download for minor updates

### Option 2: Delta Updates (Advanced)
- Small patch files for code changes
- Model updates separate
- **Pro**: Small updates (10-50MB)
- **Con**: Complex implementation

### Recommended: Hybrid Approach
```
Update Type          | Method              | Size
---------------------|---------------------|-------
Bug fixes            | Delta patch         | 10MB
Feature additions    | Delta patch         | 50MB
Model updates        | Separate download   | 3GB
Major versions       | Full reinstall      | 3.5GB
```

**Auto-Update Implementation** (Phase 3):
```python
# src/auto_updater.py
import requests
import semver

class AutoUpdater:
    UPDATE_SERVER = "https://updates.uniqguru.com/stt"

    def check_for_updates(self, current_version: str):
        """Check if newer version available"""
        response = requests.get(f"{self.UPDATE_SERVER}/latest.json")
        data = response.json()

        latest_version = data['version']

        if semver.compare(latest_version, current_version) > 0:
            return {
                'available': True,
                'version': latest_version,
                'download_url': data['download_url'],
                'size_mb': data['size_mb'],
                'release_notes': data['notes'],
            }

        return {'available': False}
```

---

## 🛠️ Build Automation Script

### `build_windows_installer.py`
```python
#!/usr/bin/env python3
"""
UniqGuru STT - Windows Installer Build Script
Automates the entire build process
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

class WindowsBuilder:
    """Automated Windows build and installer creation"""

    def __init__(self, version: str = "1.0.0", bundle_model: bool = True):
        self.version = version
        self.bundle_model = bundle_model
        self.project_root = Path(__file__).parent
        self.dist_dir = self.project_root / "dist"
        self.build_dir = self.project_root / "build"
        self.models_dir = self.project_root / "models"

    def clean(self):
        """Clean previous builds"""
        print("🧹 Cleaning previous builds...")

        for dir in [self.dist_dir, self.build_dir]:
            if dir.exists():
                shutil.rmtree(dir)
                print(f"  ✓ Removed {dir}")

        print("✓ Clean complete\n")

    def download_model(self):
        """Download Whisper model if bundling"""
        if not self.bundle_model:
            print("⏭️  Skipping model download (on-demand mode)\n")
            return

        print("📥 Downloading Whisper large-v3 model...")

        model_path = self.models_dir / "whisper-large-v3"

        if model_path.exists():
            print("  ✓ Model already downloaded\n")
            return

        # Download using faster-whisper
        print("  This may take 5-10 minutes (~3GB download)...")

        subprocess.run([
            sys.executable, "-c",
            f"from faster_whisper import WhisperModel; "
            f"WhisperModel('large-v3', download_root='{self.models_dir}')"
        ], check=True)

        print("  ✓ Model downloaded\n")

    def build_executable(self):
        """Build executable with PyInstaller"""
        print("🔨 Building executable with PyInstaller...")

        spec_file = self.project_root / "uniqguru_stt.spec"

        if not spec_file.exists():
            print("  ❌ Spec file not found: uniqguru_stt.spec")
            print("  Run: pyi-makespec --onedir --windowed main.py")
            sys.exit(1)

        subprocess.run([
            "pyinstaller",
            str(spec_file),
            "--clean",
            "--noconfirm",
        ], check=True)

        print("  ✓ Executable built\n")

    def create_installer(self):
        """Create installer with Inno Setup"""
        print("📦 Creating installer with Inno Setup...")

        # Update version in Inno script
        iss_file = self.project_root / "installer.iss"

        if not iss_file.exists():
            print("  ❌ Installer script not found: installer.iss")
            sys.exit(1)

        # Read and update version
        with open(iss_file, 'r') as f:
            content = f.read()

        content = content.replace("AppVersion=1.0.0", f"AppVersion={self.version}")

        with open(iss_file, 'w') as f:
            f.write(content)

        # Compile installer
        subprocess.run([
            "iscc",
            str(iss_file),
        ], check=True)

        print("  ✓ Installer created\n")

    def sign_files(self, cert_path: str = None, cert_password: str = None):
        """Code sign executable and installer"""
        if not cert_path:
            print("⏭️  Skipping code signing (no certificate provided)\n")
            return

        print("🔐 Code signing files...")

        files_to_sign = [
            self.dist_dir / "UniqGuruSTT" / "UniqGuruSTT.exe",
            self.dist_dir / "installer" / f"UniqGuru_STT_Setup_v{self.version}.exe",
        ]

        for file in files_to_sign:
            if not file.exists():
                print(f"  ⚠️  File not found: {file}")
                continue

            subprocess.run([
                "signtool", "sign",
                "/f", cert_path,
                "/p", cert_password,
                "/tr", "http://timestamp.digicert.com",
                "/td", "SHA256",
                "/fd", "SHA256",
                str(file),
            ], check=True)

            print(f"  ✓ Signed: {file.name}")

        print("✓ Code signing complete\n")

    def build(self, sign_cert: str = None, sign_password: str = None):
        """Run complete build process"""
        print("=" * 60)
        print(f"UniqGuru STT - Windows Build v{self.version}")
        print(f"Bundle Model: {self.bundle_model}")
        print("=" * 60)
        print()

        try:
            self.clean()

            if self.bundle_model:
                self.download_model()

            self.build_executable()
            self.create_installer()

            if sign_cert:
                self.sign_files(sign_cert, sign_password)

            print("=" * 60)
            print("✅ BUILD COMPLETE!")
            print("=" * 60)

            installer_path = self.dist_dir / "installer" / f"UniqGuru_STT_Setup_v{self.version}.exe"

            if installer_path.exists():
                size_mb = installer_path.stat().st_size / 1024 / 1024
                print(f"\n📦 Installer: {installer_path}")
                print(f"📊 Size: {size_mb:.1f} MB")

        except Exception as e:
            print(f"\n❌ BUILD FAILED: {e}")
            sys.exit(1)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Build UniqGuru STT Windows installer")
    parser.add_argument("--version", default="1.0.0", help="Version number")
    parser.add_argument("--no-bundle-model", action="store_true", help="Don't bundle Whisper model")
    parser.add_argument("--cert", help="Path to code signing certificate (.pfx)")
    parser.add_argument("--cert-password", help="Certificate password")

    args = parser.parse_args()

    builder = WindowsBuilder(
        version=args.version,
        bundle_model=not args.no_bundle_model
    )

    builder.build(
        sign_cert=args.cert,
        sign_password=args.cert_password
    )
```

**Usage**:
```bash
# Build with bundled model (demo version)
python build_windows_installer.py --version 1.0.0

# Build without model (public release)
python build_windows_installer.py --version 1.0.0 --no-bundle-model

# Build with code signing
python build_windows_installer.py --version 1.0.0 --cert UniqGuru.pfx --cert-password PASSWORD
```

---

## ✅ Pre-Release Checklist

### Build Verification
- [ ] Clean build environment (`rm -rf dist build`)
- [ ] Model downloaded (if bundling)
- [ ] PyInstaller spec file updated
- [ ] Inno Setup script updated
- [ ] Version number correct in all files
- [ ] Code signed (if certificate available)

### Testing
- [ ] Installer runs without errors
- [ ] App launches after install
- [ ] Whisper model loads correctly
- [ ] All 3 languages work (EN, ZH, MS)
- [ ] Export functions work (TXT, JSON)
- [ ] Uninstaller removes all files
- [ ] No Windows Defender warnings (if signed)

### Documentation
- [ ] Installation guide updated
- [ ] Release notes written
- [ ] Known issues documented
- [ ] System requirements clear

---

## 📋 Recommended Timeline

### Phase 1: Demo Build (This Week)
**Goal**: Working installer for Thursday demo

**Tasks**:
1. ✅ Create PyInstaller spec file
2. ✅ Create Inno Setup script
3. ⏳ Download Whisper large-v3 model
4. ⏳ Build demo installer (Option A - Full Bundle)
5. ⏳ Test installation on clean Windows VM

**Deliverable**: `UniqGuru_STT_Demo_v1.0.0.exe` (~3.5GB)

### Phase 2: Public Release Prep (Oct 10-20)
**Goal**: Optimized installer for public release

**Tasks**:
1. Implement on-demand model downloader
2. Create first-run wizard
3. Add model size selector
4. Test download failure scenarios
5. Create smaller installer (Option B)

**Deliverable**: `UniqGuru_STT_Setup_v1.0.0.exe` (~100MB)

### Phase 3: Commercial Polish (Oct 21 - Nov 30)
**Goal**: Enterprise-ready distribution

**Tasks**:
1. Purchase code signing certificate
2. Implement auto-updater
3. Add license key validation
4. Encrypt API keys (AES-256)
5. Code obfuscation (PyArmor)
6. Final signed installer

**Deliverable**: Commercial-grade signed installer

---

## 💰 Cost Summary

| Item | Cost | Frequency | Notes |
|------|------|-----------|-------|
| **Development** | | | |
| PyInstaller | Free | - | Open source |
| Inno Setup | Free | - | Open source |
| **Code Signing** | | | |
| Standard Certificate | $200 | Annual | DigiCert/Sectigo |
| EV Certificate | $400 | Annual | Instant reputation |
| **Security (Phase 3)** | | | |
| PyArmor Pro | $299 | Annual | Code obfuscation |
| Update Server (AWS) | $10 | Monthly | S3 + CloudFront |
| **Total Year 1** | **~$800** | | Without EV cert |
| **Ongoing** | **~$600/year** | | Renewals |

---

## 🎯 Success Criteria

### Demo (Thursday)
- [ ] Installer < 4GB download
- [ ] Installation < 10 minutes
- [ ] App launches immediately after install
- [ ] All Whisper features work offline
- [ ] Professional appearance (no console window)

### Public Release
- [ ] Installer < 150MB (on-demand mode)
- [ ] Clear progress indicators
- [ ] Handles download failures gracefully
- [ ] No Windows SmartScreen warnings (signed)
- [ ] Uninstall removes everything cleanly

### Commercial
- [ ] Code signed (trusted publisher)
- [ ] Auto-update works reliably
- [ ] License validation prevents piracy
- [ ] API keys encrypted
- [ ] Passes antivirus scans

---

## 📚 Resources

### Tools
- **PyInstaller**: https://pyinstaller.org
- **Inno Setup**: https://jrsoftware.org/isinfo.php
- **signtool**: Windows SDK (included in Visual Studio)

### Certificates
- **DigiCert**: https://www.digicert.com/code-signing
- **Sectigo**: https://sectigo.com/ssl-certificates-tls/code-signing
- **GlobalSign**: https://www.globalsign.com/code-signing

### Documentation
- PyInstaller Manual: https://pyinstaller.org/en/stable/
- Inno Setup Help: https://jrsoftware.org/ishelp/
- Code Signing Guide: https://docs.microsoft.com/windows/win32/seccrypto/signtool

---

## 🚀 Next Steps

### This Week (Demo Prep)
1. **Create PyInstaller spec file** with model bundling
2. **Download Whisper large-v3 model** to `./models/`
3. **Create Inno Setup script** for full bundle
4. **Build demo installer** using automation script
5. **Test on clean Windows VM**

### Commands to Run
```bash
# 1. Download model
python -c "from faster_whisper import WhisperModel; WhisperModel('large-v3', download_root='./models')"

# 2. Create spec file
pyi-makespec --onedir --windowed --name UniqGuruSTT main.py
# Then edit spec to include models/ folder

# 3. Build everything
python build_windows_installer.py --version 1.0.0-demo

# 4. Test installer
dist/installer/UniqGuru_STT_Setup_v1.0.0-demo.exe
```

---

**Status**: ✅ Plan Complete - Ready for Implementation

**Recommendation**: Use **Option A (Full Bundle)** for Thursday demo, then switch to **Option B (On-Demand)** for public release.

**Confidence**: 🟢 HIGH - Standard Python packaging workflow

---

*Last Updated: October 6, 2025*

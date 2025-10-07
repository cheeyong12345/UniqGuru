"""
UniqGuru AI ToolBox - Voice-to-Text GUI
Production-ready Tkinter interface for speech-to-text transcription
Supports both offline (Whisper) and online (Deepgram) engines
"""

import os
import sys
import json
import threading
import queue
from pathlib import Path
from typing import Optional, Dict, Callable
from datetime import datetime
import platform

# Tkinter imports
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext

# Import required STT engines
try:
    from whisper_offline import WhisperOfflineClient
    from audio_capture import AudioCapture
except ImportError as e:
    print(f"Error importing required modules: {e}")
    print("Make sure whisper_offline.py and audio_capture.py are in the same directory")
    sys.exit(1)

# Import optional Deepgram engines (for online STT)
DEEPGRAM_AVAILABLE = False
DeepgramBatchClient = None
DeepgramStreamSync = None

try:
    from deepgram_batch import DeepgramBatchClient
    from deepgram_stream import DeepgramStreamSync
    DEEPGRAM_AVAILABLE = True
    print("✓ Deepgram SDK loaded - Online STT available")
except ImportError:
    print("ℹ Deepgram SDK not available - Online STT disabled")
    print("  To enable: pip install deepgram-sdk>=3.0.0")


class ConfigManager:
    """Manages application configuration with JSON persistence"""

    def __init__(self):
        """Initialize config manager with platform-specific paths"""
        self.config_dir = self._get_config_dir()
        self.config_file = self.config_dir / "config.json"
        self.default_config = {
            "deepgram_api_key": "",
            "default_engine": "offline",
            "default_language": "en",
            "whisper_model": "large-v3",
            "compute_type": "auto",
            "auto_save": False,
            "export_folder": str(Path.home() / "UniqGuru" / "exports"),
            "theme": "light"
        }
        self.config = self.load()

    def _get_config_dir(self) -> Path:
        """Get platform-specific configuration directory"""
        system = platform.system()

        if system == "Windows":
            # Windows: %APPDATA%/UniqGuru
            appdata = os.getenv("APPDATA")
            if appdata:
                config_dir = Path(appdata) / "UniqGuru"
            else:
                config_dir = Path.home() / "UniqGuru"
        else:
            # Linux/Mac: ~/.config/uniqguru
            config_dir = Path.home() / ".config" / "uniqguru"

        # Create directory if it doesn't exist
        config_dir.mkdir(parents=True, exist_ok=True)
        return config_dir

    def load(self) -> Dict:
        """Load configuration from file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    # Merge with defaults for any missing keys
                    return {**self.default_config, **config}
            except Exception as e:
                print(f"Error loading config: {e}")
                return self.default_config.copy()
        return self.default_config.copy()

    def save(self, config: Dict) -> bool:
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False

    def get(self, key: str, default=None):
        """Get configuration value"""
        return self.config.get(key, default)

    def set(self, key: str, value):
        """Set configuration value and save"""
        self.config[key] = value
        return self.save(self.config)


class UniqGuruGUI:
    """Main GUI application for UniqGuru STT"""

    def __init__(self, root: tk.Tk):
        """Initialize the GUI application"""
        self.root = root
        self.root.title("UniqGuru AI ToolBox - Voice-to-Text")
        self.root.geometry("800x700")

        # Configuration
        self.config_manager = ConfigManager()

        # STT engines (initialized on demand)
        self.whisper_client: Optional[WhisperOfflineClient] = None
        self.deepgram_batch_client: Optional[DeepgramBatchClient] = None
        self.deepgram_stream_client: Optional[DeepgramStreamSync] = None
        self.audio_capture: Optional[AudioCapture] = None

        # State management
        self.is_recording = False
        self.current_transcript = ""
        self.current_engine = "offline"  # offline or online

        # Thread-safe queue for UI updates
        self.ui_queue = queue.Queue()

        # Language mapping
        self.language_map = {
            "English": "en",
            "中文 (Chinese)": "zh",
            "Bahasa Melayu": "ms"
        }

        # Model sizes
        self.model_sizes = ["tiny", "small", "medium", "large-v3"]
        self.compute_types = ["auto", "GPU (float16)", "CPU (int8)"]

        # Setup GUI
        self._setup_ui()
        self._setup_keyboard_shortcuts()

        # Start UI update loop
        self._process_ui_queue()

        # Initialize default engine
        self._init_default_engine()

    def _setup_ui(self):
        """Setup the main UI structure"""
        # Top bar
        self._create_top_bar()

        # Tabbed interface
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Create tabs
        self.offline_tab = ttk.Frame(self.notebook)
        self.online_tab = ttk.Frame(self.notebook)
        self.settings_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.offline_tab, text="Offline STT (Whisper)")
        self.notebook.add(self.online_tab, text="Online STT (Deepgram)")
        self.notebook.add(self.settings_tab, text="Settings")

        # Build tabs
        self._build_offline_tab()
        self._build_online_tab()
        self._build_settings_tab()

        # Bottom status bar
        self._create_status_bar()

    def _create_top_bar(self):
        """Create top bar with logo and engine indicator"""
        top_frame = ttk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=5, pady=5)

        # Try to load UniqGuru logo
        self.logo_label = None
        try:
            from PIL import Image, ImageTk
            logo_path = Path(__file__).parent.parent / "assets" / "uniqguru_logo_small.png"

            if logo_path.exists():
                logo_img = Image.open(logo_path)
                # Resize if needed
                logo_img.thumbnail((180, 50), Image.Resampling.LANCZOS)
                self.logo_photo = ImageTk.PhotoImage(logo_img)

                self.logo_label = tk.Label(top_frame, image=self.logo_photo, bg='white')
                self.logo_label.pack(side=tk.LEFT, padx=10)
            else:
                # Fallback to text logo
                self.logo_label = ttk.Label(
                    top_frame,
                    text="UniqGuru AI ToolBox",
                    font=("Arial", 14, "bold"),
                    foreground="#2196F3"
                )
                self.logo_label.pack(side=tk.LEFT, padx=10)
        except Exception as e:
            # Fallback to text logo if image loading fails
            self.logo_label = ttk.Label(
                top_frame,
                text="UniqGuru AI ToolBox",
                font=("Arial", 14, "bold"),
                foreground="#2196F3"
            )
            self.logo_label.pack(side=tk.LEFT, padx=10)

        # Separator
        ttk.Separator(top_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)

        # Engine indicator
        self.engine_label = ttk.Label(
            top_frame,
            text="🟢 Offline (Whisper)",
            font=("Arial", 10, "bold")
        )
        self.engine_label.pack(side=tk.LEFT, padx=10)

        # Connection status (for online mode)
        self.connection_label = ttk.Label(
            top_frame,
            text="",
            font=("Arial", 9)
        )
        self.connection_label.pack(side=tk.LEFT, padx=10)

    def _create_status_bar(self):
        """Create bottom status bar"""
        status_frame = ttk.Frame(self.root, relief=tk.SUNKEN, borderwidth=1)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)

        self.status_label = ttk.Label(
            status_frame,
            text="Ready",
            anchor=tk.W
        )
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        self.timestamp_label = ttk.Label(
            status_frame,
            text="",
            anchor=tk.E
        )
        self.timestamp_label.pack(side=tk.RIGHT, padx=5)

    def _build_offline_tab(self):
        """Build the Offline STT tab"""
        # Mode selector
        mode_frame = ttk.LabelFrame(self.offline_tab, text="Mode", padding=10)
        mode_frame.pack(fill=tk.X, padx=10, pady=5)

        self.offline_mode = tk.StringVar(value="file")
        ttk.Radiobutton(
            mode_frame,
            text="File Upload",
            variable=self.offline_mode,
            value="file",
            command=self._on_offline_mode_change
        ).pack(side=tk.LEFT, padx=10)

        ttk.Radiobutton(
            mode_frame,
            text="Live Microphone",
            variable=self.offline_mode,
            value="mic",
            command=self._on_offline_mode_change
        ).pack(side=tk.LEFT, padx=10)

        # Language selector
        lang_frame = ttk.Frame(self.offline_tab)
        lang_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(lang_frame, text="Language:").pack(side=tk.LEFT, padx=5)
        self.offline_language = ttk.Combobox(
            lang_frame,
            values=list(self.language_map.keys()),
            state="readonly",
            width=20
        )
        self.offline_language.set("English")
        self.offline_language.pack(side=tk.LEFT, padx=5)

        # Control buttons frame
        control_frame = ttk.Frame(self.offline_tab)
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        # File upload button (shown in file mode)
        self.offline_file_btn = ttk.Button(
            control_frame,
            text="Select Audio File",
            command=self._offline_select_file
        )
        self.offline_file_btn.pack(side=tk.LEFT, padx=5)

        # Recording button (shown in mic mode, initially hidden)
        self.offline_record_btn = ttk.Button(
            control_frame,
            text="Start Recording",
            command=self._offline_toggle_recording
        )

        # Progress bar
        progress_frame = ttk.Frame(self.offline_tab)
        progress_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(progress_frame, text="Progress:").pack(side=tk.LEFT, padx=5)
        self.offline_progress = ttk.Progressbar(
            progress_frame,
            mode='determinate',
            length=400
        )
        self.offline_progress.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        # Transcript display
        transcript_frame = ttk.LabelFrame(
            self.offline_tab,
            text="Transcript",
            padding=10
        )
        transcript_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.offline_transcript = scrolledtext.ScrolledText(
            transcript_frame,
            height=15,
            wrap=tk.WORD,
            font=("Arial", 10)
        )
        self.offline_transcript.pack(fill=tk.BOTH, expand=True)

        # Export buttons
        export_frame = ttk.Frame(self.offline_tab)
        export_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(
            export_frame,
            text="Save as TXT",
            command=lambda: self._export_transcript("txt", "offline")
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            export_frame,
            text="Save as JSON",
            command=lambda: self._export_transcript("json", "offline")
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            export_frame,
            text="Clear",
            command=lambda: self._clear_transcript("offline")
        ).pack(side=tk.LEFT, padx=5)

        # Status info
        self.offline_status = ttk.Label(
            self.offline_tab,
            text="Model: Not loaded | Language: en | Processing time: -",
            anchor=tk.W,
            relief=tk.SUNKEN
        )
        self.offline_status.pack(fill=tk.X, padx=10, pady=5)

    def _build_online_tab(self):
        """Build the Online STT tab"""
        # API Key section
        api_frame = ttk.LabelFrame(self.online_tab, text="API Configuration", padding=10)
        api_frame.pack(fill=tk.X, padx=10, pady=5)

        # API Key entry
        key_row = ttk.Frame(api_frame)
        key_row.pack(fill=tk.X, pady=5)

        ttk.Label(key_row, text="Deepgram API Key:", width=18).pack(side=tk.LEFT, padx=5)

        self.api_key_var = tk.StringVar()
        self.api_key_entry = ttk.Entry(
            key_row,
            textvariable=self.api_key_var,
            show="*",
            width=40
        )
        self.api_key_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        # Show/Hide toggle
        self.show_key = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            key_row,
            text="Show",
            variable=self.show_key,
            command=self._toggle_api_key_visibility
        ).pack(side=tk.LEFT, padx=5)

        # API Key buttons
        btn_row = ttk.Frame(api_frame)
        btn_row.pack(fill=tk.X, pady=5)

        ttk.Button(
            btn_row,
            text="Validate Key",
            command=self._validate_api_key
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            btn_row,
            text="Save Key",
            command=self._save_api_key
        ).pack(side=tk.LEFT, padx=5)

        # Validation status
        self.api_validation_label = ttk.Label(
            api_frame,
            text="",
            font=("Arial", 9)
        )
        self.api_validation_label.pack(pady=5)

        # Balance section
        balance_frame = ttk.LabelFrame(self.online_tab, text="Account Information", padding=10)
        balance_frame.pack(fill=tk.X, padx=10, pady=5)

        balance_row = ttk.Frame(balance_frame)
        balance_row.pack(fill=tk.X, pady=5)

        ttk.Label(balance_row, text="Account Balance:", width=18).pack(side=tk.LEFT, padx=5)

        self.balance_label = ttk.Label(
            balance_row,
            text="$-.--",
            font=("Arial", 10, "bold")
        )
        self.balance_label.pack(side=tk.LEFT, padx=5)

        ttk.Button(
            balance_row,
            text="Refresh Balance",
            command=self._refresh_balance
        ).pack(side=tk.LEFT, padx=5)

        # Usage stats
        usage_frame = ttk.LabelFrame(self.online_tab, text="Usage Statistics", padding=10)
        usage_frame.pack(fill=tk.X, padx=10, pady=5)

        self.usage_stats_label = ttk.Label(
            usage_frame,
            text="Characters: 0 | Requests: 0 | Est. Cost: $0.00",
            anchor=tk.W
        )
        self.usage_stats_label.pack(fill=tk.X)

        # Mode selector
        mode_frame = ttk.LabelFrame(self.online_tab, text="Mode", padding=10)
        mode_frame.pack(fill=tk.X, padx=10, pady=5)

        self.online_mode = tk.StringVar(value="file")
        ttk.Radiobutton(
            mode_frame,
            text="File Upload",
            variable=self.online_mode,
            value="file",
            command=self._on_online_mode_change
        ).pack(side=tk.LEFT, padx=10)

        ttk.Radiobutton(
            mode_frame,
            text="Live Streaming",
            variable=self.online_mode,
            value="stream",
            command=self._on_online_mode_change
        ).pack(side=tk.LEFT, padx=10)

        # Language selector
        lang_frame = ttk.Frame(self.online_tab)
        lang_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(lang_frame, text="Language:").pack(side=tk.LEFT, padx=5)
        self.online_language = ttk.Combobox(
            lang_frame,
            values=list(self.language_map.keys()),
            state="readonly",
            width=20
        )
        self.online_language.set("English")
        self.online_language.pack(side=tk.LEFT, padx=5)

        # Control buttons
        control_frame = ttk.Frame(self.online_tab)
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        self.online_file_btn = ttk.Button(
            control_frame,
            text="Select Audio File",
            command=self._online_select_file
        )
        self.online_file_btn.pack(side=tk.LEFT, padx=5)

        self.online_stream_btn = ttk.Button(
            control_frame,
            text="Start Streaming",
            command=self._online_toggle_streaming
        )

        # Transcript display
        transcript_frame = ttk.LabelFrame(
            self.online_tab,
            text="Transcript",
            padding=10
        )
        transcript_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.online_transcript = scrolledtext.ScrolledText(
            transcript_frame,
            height=10,
            wrap=tk.WORD,
            font=("Arial", 10)
        )
        self.online_transcript.pack(fill=tk.BOTH, expand=True)

        # Export buttons
        export_frame = ttk.Frame(self.online_tab)
        export_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(
            export_frame,
            text="Save as TXT",
            command=lambda: self._export_transcript("txt", "online")
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            export_frame,
            text="Save as JSON",
            command=lambda: self._export_transcript("json", "online")
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            export_frame,
            text="Clear",
            command=lambda: self._clear_transcript("online")
        ).pack(side=tk.LEFT, padx=5)

        # Load saved API key
        saved_key = self.config_manager.get("deepgram_api_key", "")
        if saved_key:
            self.api_key_var.set(saved_key)

    def _build_settings_tab(self):
        """Build the Settings tab"""
        # Offline section
        offline_settings = ttk.LabelFrame(
            self.settings_tab,
            text="Offline STT Settings",
            padding=10
        )
        offline_settings.pack(fill=tk.X, padx=10, pady=5)

        # Model size
        model_row = ttk.Frame(offline_settings)
        model_row.pack(fill=tk.X, pady=5)

        ttk.Label(model_row, text="Whisper Model:", width=20).pack(side=tk.LEFT, padx=5)
        self.model_size_var = ttk.Combobox(
            model_row,
            values=self.model_sizes,
            state="readonly",
            width=15
        )
        self.model_size_var.set(self.config_manager.get("whisper_model", "large-v3"))
        self.model_size_var.pack(side=tk.LEFT, padx=5)

        # Compute type
        compute_row = ttk.Frame(offline_settings)
        compute_row.pack(fill=tk.X, pady=5)

        ttk.Label(compute_row, text="Compute Type:", width=20).pack(side=tk.LEFT, padx=5)
        self.compute_type_var = ttk.Combobox(
            compute_row,
            values=self.compute_types,
            state="readonly",
            width=15
        )
        self.compute_type_var.set(self.config_manager.get("compute_type", "auto"))
        self.compute_type_var.pack(side=tk.LEFT, padx=5)

        # Model download
        download_row = ttk.Frame(offline_settings)
        download_row.pack(fill=tk.X, pady=5)

        ttk.Button(
            download_row,
            text="Download Model",
            command=self._download_whisper_model
        ).pack(side=tk.LEFT, padx=5)

        self.model_status_label = ttk.Label(
            download_row,
            text="Status: Unknown",
            font=("Arial", 9)
        )
        self.model_status_label.pack(side=tk.LEFT, padx=10)

        # Download progress
        self.download_progress = ttk.Progressbar(
            offline_settings,
            mode='indeterminate',
            length=400
        )
        self.download_progress.pack(fill=tk.X, pady=5)

        # Online section
        online_settings = ttk.LabelFrame(
            self.settings_tab,
            text="Online STT Settings",
            padding=10
        )
        online_settings.pack(fill=tk.X, padx=10, pady=5)

        # Default engine
        engine_row = ttk.Frame(online_settings)
        engine_row.pack(fill=tk.X, pady=5)

        ttk.Label(engine_row, text="Default Engine:", width=20).pack(side=tk.LEFT, padx=5)
        self.default_engine_var = ttk.Combobox(
            engine_row,
            values=["Offline", "Online"],
            state="readonly",
            width=15
        )
        default_engine = self.config_manager.get("default_engine", "offline")
        self.default_engine_var.set("Offline" if default_engine == "offline" else "Online")
        self.default_engine_var.pack(side=tk.LEFT, padx=5)

        # Application settings
        app_settings = ttk.LabelFrame(
            self.settings_tab,
            text="Application Settings",
            padding=10
        )
        app_settings.pack(fill=tk.X, padx=10, pady=5)

        # Auto-save
        self.auto_save_var = tk.BooleanVar(
            value=self.config_manager.get("auto_save", False)
        )
        ttk.Checkbutton(
            app_settings,
            text="Auto-save transcripts",
            variable=self.auto_save_var
        ).pack(anchor=tk.W, pady=5)

        # Export folder
        export_row = ttk.Frame(app_settings)
        export_row.pack(fill=tk.X, pady=5)

        ttk.Label(export_row, text="Export Folder:", width=20).pack(side=tk.LEFT, padx=5)

        self.export_folder_var = tk.StringVar(
            value=self.config_manager.get("export_folder", str(Path.home() / "UniqGuru" / "exports"))
        )
        ttk.Entry(
            export_row,
            textvariable=self.export_folder_var,
            width=40
        ).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        ttk.Button(
            export_row,
            text="Browse",
            command=self._select_export_folder
        ).pack(side=tk.LEFT, padx=5)

        # Save settings button
        ttk.Button(
            self.settings_tab,
            text="Save Settings",
            command=self._save_settings
        ).pack(pady=10)

        # Check model status
        self._check_model_status()

    def _setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts"""
        self.root.bind('<Control-o>', lambda e: self._open_file_shortcut())
        self.root.bind('<Control-s>', lambda e: self._save_transcript_shortcut())
        self.root.bind('<Control-q>', lambda e: self.root.quit())

    def _init_default_engine(self):
        """Initialize the default engine"""
        default = self.config_manager.get("default_engine", "offline")

        if default == "offline":
            self._init_whisper_client()
        else:
            # Initialize online engine if API key exists
            api_key = self.config_manager.get("deepgram_api_key", "")
            if api_key:
                self._init_deepgram_clients(api_key)

    def _init_whisper_client(self, force_reinit=False):
        """Initialize Whisper offline client"""
        if self.whisper_client is not None and not force_reinit:
            return

        try:
            self._update_status("Initializing Whisper client...")

            model_size = self.config_manager.get("whisper_model", "large-v3")
            compute_type = self.config_manager.get("compute_type", "auto")

            # Map compute type
            compute_map = {
                "auto": None,
                "GPU (float16)": "float16",
                "CPU (int8)": "int8"
            }
            compute = compute_map.get(compute_type, None)

            # Clean up old client if reinitializing
            if force_reinit and self.whisper_client is not None:
                del self.whisper_client
                self.whisper_client = None

            self.whisper_client = WhisperOfflineClient(
                model_size=model_size,
                compute_type=compute
            )

            info = self.whisper_client.get_model_info()
            status_text = f"Model: {info['model_size']} | Device: {info['device']} | Compute: {info['compute_type']}"
            self._update_offline_status(status_text)
            self._update_status(f"Whisper client initialized with {model_size}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to initialize Whisper: {str(e)}")
            self._update_status(f"Error: {str(e)}")

    def _init_deepgram_clients(self, api_key: str):
        """Initialize Deepgram clients"""
        try:
            self.deepgram_batch_client = DeepgramBatchClient(api_key)
            self.deepgram_stream_client = DeepgramStreamSync(api_key)
            self._update_status("Deepgram clients initialized")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to initialize Deepgram: {str(e)}")
            self._update_status(f"Error: {str(e)}")

    # ========== Offline Tab Handlers ==========

    def _on_offline_mode_change(self):
        """Handle offline mode change"""
        mode = self.offline_mode.get()

        if mode == "file":
            self.offline_file_btn.pack(side=tk.LEFT, padx=5)
            self.offline_record_btn.pack_forget()
        else:  # mic
            self.offline_file_btn.pack_forget()
            self.offline_record_btn.pack(side=tk.LEFT, padx=5)

    def _offline_select_file(self):
        """Handle file selection for offline transcription"""
        file_path = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=[
                ("Audio Files", "*.wav *.mp3 *.m4a *.flac *.ogg *.opus *.webm *.mp4 *.aac"),
                ("All Files", "*.*")
            ]
        )

        if file_path:
            self._transcribe_file_offline(file_path)

    def _offline_toggle_recording(self):
        """Toggle offline microphone recording"""
        if not self.is_recording:
            self._start_offline_recording()
        else:
            self._stop_offline_recording()

    def _start_offline_recording(self):
        """Start offline microphone recording"""
        try:
            # Initialize audio capture if needed
            if self.audio_capture is None:
                self.audio_capture = AudioCapture()

            # Initialize Whisper client if needed
            self._init_whisper_client()

            self.is_recording = True
            self.offline_record_btn.config(text="Stop Recording")
            self._update_status("Recording... Speak into your microphone")

            # Start capturing audio
            self.recorded_audio_chunks = []

            def audio_callback(audio_data: bytes):
                self.recorded_audio_chunks.append(audio_data)

            self.audio_capture.start_capture(callback=audio_callback)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to start recording: {str(e)}")
            self.is_recording = False
            self.offline_record_btn.config(text="Start Recording")

    def _stop_offline_recording(self):
        """Stop offline recording and transcribe"""
        try:
            if self.audio_capture:
                self.audio_capture.stop_capture()

            self.is_recording = False
            self.offline_record_btn.config(text="Start Recording")
            self._update_status("Processing recording...")

            # Combine audio chunks
            audio_data = b''.join(self.recorded_audio_chunks)

            if len(audio_data) == 0:
                messagebox.showwarning("Warning", "No audio recorded")
                return

            # Transcribe in background thread
            threading.Thread(
                target=self._transcribe_audio_offline,
                args=(audio_data,),
                daemon=True
            ).start()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to stop recording: {str(e)}")

    def _transcribe_file_offline(self, file_path: str):
        """Transcribe audio file with Whisper"""
        # Initialize client if needed
        self._init_whisper_client()

        if self.whisper_client is None:
            messagebox.showerror("Error", "Whisper client not initialized")
            return

        # Get language
        lang_display = self.offline_language.get()
        language = self.language_map[lang_display]

        # Start transcription in background thread
        threading.Thread(
            target=self._transcribe_file_offline_thread,
            args=(file_path, language),
            daemon=True
        ).start()

    def _transcribe_file_offline_thread(self, file_path: str, language: str):
        """Background thread for offline file transcription"""
        try:
            start_time = datetime.now()

            # Progress callback
            def progress_callback(percent: int):
                self.ui_queue.put(("offline_progress", percent))

            self.ui_queue.put(("status", f"Transcribing {Path(file_path).name}..."))
            self.ui_queue.put(("offline_progress", 0))

            # Transcribe
            result = self.whisper_client.transcribe_file(
                file_path,
                language=language,
                progress_callback=progress_callback
            )

            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds()

            if result["success"]:
                self.ui_queue.put(("offline_transcript", result["text"]))

                status = f"Model: {self.whisper_client.model_size} | Language: {language} | Time: {processing_time:.2f}s | Confidence: {result['confidence']:.2%}"
                self.ui_queue.put(("offline_status", status))
                self.ui_queue.put(("status", f"Transcription completed in {processing_time:.2f}s"))

                # Auto-save if enabled
                if self.config_manager.get("auto_save", False):
                    self._auto_save_transcript(result["text"], "offline")
            else:
                self.ui_queue.put(("error", f"Transcription failed: {result['error']}"))

            self.ui_queue.put(("offline_progress", 0))

        except Exception as e:
            self.ui_queue.put(("error", f"Transcription error: {str(e)}"))
            self.ui_queue.put(("offline_progress", 0))

    def _transcribe_audio_offline(self, audio_data: bytes):
        """Transcribe recorded audio with Whisper"""
        try:
            start_time = datetime.now()

            lang_display = self.offline_language.get()
            language = self.language_map[lang_display]

            # Progress callback
            def progress_callback(percent: int):
                self.ui_queue.put(("offline_progress", percent))

            self.ui_queue.put(("status", "Transcribing recording..."))
            self.ui_queue.put(("offline_progress", 0))

            # Transcribe
            result = self.whisper_client.transcribe_audio_data(
                audio_data,
                sample_rate=16000,
                language=language,
                progress_callback=progress_callback
            )

            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds()

            if result["success"]:
                self.ui_queue.put(("offline_transcript", result["text"]))

                status = f"Model: {self.whisper_client.model_size} | Language: {language} | Time: {processing_time:.2f}s | Confidence: {result['confidence']:.2%}"
                self.ui_queue.put(("offline_status", status))
                self.ui_queue.put(("status", f"Transcription completed in {processing_time:.2f}s"))

                # Auto-save if enabled
                if self.config_manager.get("auto_save", False):
                    self._auto_save_transcript(result["text"], "offline")
            else:
                self.ui_queue.put(("error", f"Transcription failed: {result['error']}"))

            self.ui_queue.put(("offline_progress", 0))

        except Exception as e:
            self.ui_queue.put(("error", f"Transcription error: {str(e)}"))
            self.ui_queue.put(("offline_progress", 0))

    # ========== Online Tab Handlers ==========

    def _toggle_api_key_visibility(self):
        """Toggle API key visibility"""
        if self.show_key.get():
            self.api_key_entry.config(show="")
        else:
            self.api_key_entry.config(show="*")

    def _validate_api_key(self):
        """Validate Deepgram API key"""
        api_key = self.api_key_var.get().strip()

        if not api_key:
            messagebox.showwarning("Warning", "Please enter an API key")
            return

        self._update_status("Validating API key...")

        # Run validation in background thread
        threading.Thread(
            target=self._validate_api_key_thread,
            args=(api_key,),
            daemon=True
        ).start()

    def _validate_api_key_thread(self, api_key: str):
        """Background thread for API key validation"""
        try:
            from deepgram_stream import DeepgramStreamSync

            client = DeepgramStreamSync(api_key)
            result = client.validate_key()

            if result["valid"]:
                self.ui_queue.put(("api_validation", "✓ Valid API Key"))
                self.ui_queue.put(("status", "API key is valid"))
            else:
                self.ui_queue.put(("api_validation", f"✗ {result['message']}"))
                self.ui_queue.put(("status", f"Validation failed: {result['message']}"))

        except Exception as e:
            self.ui_queue.put(("api_validation", f"✗ Error: {str(e)}"))
            self.ui_queue.put(("status", f"Validation error: {str(e)}"))

    def _save_api_key(self):
        """Save API key to config"""
        api_key = self.api_key_var.get().strip()

        if not api_key:
            messagebox.showwarning("Warning", "Please enter an API key")
            return

        if self.config_manager.set("deepgram_api_key", api_key):
            messagebox.showinfo("Success", "API key saved successfully")
            self._update_status("API key saved")

            # Initialize Deepgram clients
            self._init_deepgram_clients(api_key)
        else:
            messagebox.showerror("Error", "Failed to save API key")

    def _refresh_balance(self):
        """Refresh Deepgram account balance"""
        api_key = self.api_key_var.get().strip()

        if not api_key:
            messagebox.showwarning("Warning", "Please enter and validate your API key first")
            return

        self._update_status("Fetching account balance...")

        threading.Thread(
            target=self._refresh_balance_thread,
            args=(api_key,),
            daemon=True
        ).start()

    def _refresh_balance_thread(self, api_key: str):
        """Background thread for balance refresh"""
        try:
            from deepgram_stream import DeepgramStreamSync

            client = DeepgramStreamSync(api_key)
            balance = client.get_balance()

            if balance["success"]:
                self.ui_queue.put(("balance", balance["balance_formatted"]))
                self.ui_queue.put(("status", "Balance updated"))
            else:
                self.ui_queue.put(("error", f"Failed to fetch balance: {balance['error']}"))

        except Exception as e:
            self.ui_queue.put(("error", f"Balance error: {str(e)}"))

    def _on_online_mode_change(self):
        """Handle online mode change"""
        mode = self.online_mode.get()

        if mode == "file":
            self.online_file_btn.pack(side=tk.LEFT, padx=5)
            self.online_stream_btn.pack_forget()
        else:  # stream
            self.online_file_btn.pack_forget()
            self.online_stream_btn.pack(side=tk.LEFT, padx=5)

    def _online_select_file(self):
        """Handle file selection for online transcription"""
        file_path = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=[
                ("Audio Files", "*.wav *.mp3 *.m4a *.flac *.ogg *.opus *.webm *.mp4 *.aac"),
                ("All Files", "*.*")
            ]
        )

        if file_path:
            self._transcribe_file_online(file_path)

    def _transcribe_file_online(self, file_path: str):
        """Transcribe file with Deepgram batch API"""
        api_key = self.api_key_var.get().strip()

        if not api_key:
            messagebox.showwarning("Warning", "Please enter and save your API key first")
            return

        # Initialize client if needed
        if self.deepgram_batch_client is None:
            self._init_deepgram_clients(api_key)

        lang_display = self.online_language.get()
        language = self.language_map[lang_display]

        # Start transcription in background
        threading.Thread(
            target=self._transcribe_file_online_thread,
            args=(file_path, language),
            daemon=True
        ).start()

    def _transcribe_file_online_thread(self, file_path: str, language: str):
        """Background thread for online file transcription"""
        try:
            start_time = datetime.now()

            self.ui_queue.put(("status", f"Transcribing {Path(file_path).name} with Deepgram..."))

            result = self.deepgram_batch_client.transcribe_file(file_path, language)

            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds()

            if result["success"]:
                self.ui_queue.put(("online_transcript", result["text"]))
                self.ui_queue.put(("status", f"Transcription completed in {processing_time:.2f}s"))

                # Update usage stats
                if self.deepgram_stream_client:
                    usage = self.deepgram_stream_client.get_usage()
                    self.ui_queue.put(("usage_stats", usage))

                # Auto-save if enabled
                if self.config_manager.get("auto_save", False):
                    self._auto_save_transcript(result["text"], "online")
            else:
                self.ui_queue.put(("error", f"Transcription failed: {result['error']}"))

        except Exception as e:
            self.ui_queue.put(("error", f"Transcription error: {str(e)}"))

    def _online_toggle_streaming(self):
        """Toggle online streaming"""
        if not self.is_recording:
            self._start_online_streaming()
        else:
            self._stop_online_streaming()

    def _start_online_streaming(self):
        """Start online streaming with Deepgram"""
        api_key = self.api_key_var.get().strip()

        if not api_key:
            messagebox.showwarning("Warning", "Please enter and save your API key first")
            return

        try:
            # Initialize clients if needed
            if self.deepgram_stream_client is None:
                self._init_deepgram_clients(api_key)

            if self.audio_capture is None:
                self.audio_capture = AudioCapture()

            lang_display = self.online_language.get()
            language = self.language_map[lang_display]

            # Start streaming
            def transcript_callback(data: Dict):
                text = data.get("text", "")
                is_final = data.get("is_final", False)

                if is_final:
                    self.ui_queue.put(("online_transcript_append", text + " "))
                else:
                    # Show interim results in status
                    self.ui_queue.put(("status", f"Interim: {text}"))

            def error_callback(error: str):
                self.ui_queue.put(("error", f"Stream error: {error}"))

            # Start Deepgram stream
            self.deepgram_stream_client.start_stream(
                language=language,
                transcript_callback=transcript_callback,
                error_callback=error_callback
            )

            # Start audio capture
            def audio_callback(audio_data: bytes):
                if self.deepgram_stream_client:
                    self.deepgram_stream_client.send_audio(audio_data)

            self.audio_capture.start_capture(callback=audio_callback)

            self.is_recording = True
            self.online_stream_btn.config(text="Stop Streaming")
            self._update_status("Streaming... Speak into your microphone")
            self.connection_label.config(text="Connected")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to start streaming: {str(e)}")

    def _stop_online_streaming(self):
        """Stop online streaming"""
        try:
            if self.audio_capture:
                self.audio_capture.stop_capture()

            if self.deepgram_stream_client:
                self.deepgram_stream_client.stop_stream()

                # Update usage stats
                usage = self.deepgram_stream_client.get_usage()
                self.ui_queue.put(("usage_stats", usage))

            self.is_recording = False
            self.online_stream_btn.config(text="Start Streaming")
            self._update_status("Streaming stopped")
            self.connection_label.config(text="Disconnected")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to stop streaming: {str(e)}")

    # ========== Settings Tab Handlers ==========

    def _check_model_status(self):
        """Check if Whisper model is downloaded"""
        try:
            model_size = self.model_size_var.get()
            compute_type = self.compute_type_var.get()

            # Map compute type
            compute_map = {
                "auto": None,
                "GPU (float16)": "float16",
                "CPU (int8)": "int8"
            }
            compute = compute_map.get(compute_type, None)

            # Create temporary client to check
            temp_client = WhisperOfflineClient(
                model_size=model_size,
                compute_type=compute
            )

            if temp_client.is_model_downloaded():
                self.model_status_label.config(text="Status: Downloaded")
            else:
                self.model_status_label.config(text="Status: Not downloaded")

        except Exception as e:
            self.model_status_label.config(text=f"Status: Error - {str(e)}")

    def _download_whisper_model(self):
        """Download Whisper model"""
        model_size = self.model_size_var.get()

        result = messagebox.askyesno(
            "Download Model",
            f"Download Whisper model '{model_size}'?\n\nThis may take several minutes depending on your internet connection."
        )

        if not result:
            return

        # Start download in background thread
        threading.Thread(
            target=self._download_whisper_model_thread,
            daemon=True
        ).start()

    def _download_whisper_model_thread(self):
        """Background thread for model download"""
        try:
            self.ui_queue.put(("download_progress_start", None))
            self.ui_queue.put(("status", "Downloading model..."))

            model_size = self.model_size_var.get()
            compute_type = self.compute_type_var.get()

            compute_map = {
                "auto": None,
                "GPU (float16)": "float16",
                "CPU (int8)": "int8"
            }
            compute = compute_map.get(compute_type, None)

            client = WhisperOfflineClient(
                model_size=model_size,
                compute_type=compute
            )

            client.download_model()

            self.ui_queue.put(("download_progress_stop", None))
            self.ui_queue.put(("model_status", "Status: Downloaded"))
            self.ui_queue.put(("status", "Model downloaded successfully"))

        except Exception as e:
            self.ui_queue.put(("download_progress_stop", None))
            self.ui_queue.put(("error", f"Download failed: {str(e)}"))

    def _select_export_folder(self):
        """Select export folder"""
        folder = filedialog.askdirectory(
            title="Select Export Folder",
            initialdir=self.export_folder_var.get()
        )

        if folder:
            self.export_folder_var.set(folder)

    def _save_settings(self):
        """Save all settings to config"""
        try:
            # Check if model changed
            old_model = self.config_manager.config.get("whisper_model", "large-v3")
            new_model = self.model_size_var.get()
            model_changed = (old_model != new_model)

            # Update config
            self.config_manager.config["whisper_model"] = new_model
            self.config_manager.config["compute_type"] = self.compute_type_var.get()

            default_engine = self.default_engine_var.get().lower()
            self.config_manager.config["default_engine"] = default_engine

            self.config_manager.config["auto_save"] = self.auto_save_var.get()
            self.config_manager.config["export_folder"] = self.export_folder_var.get()

            # Save to file
            if self.config_manager.save(self.config_manager.config):
                # Reinitialize Whisper client if model changed
                if model_changed:
                    response = messagebox.askyesno(
                        "Model Changed",
                        f"Whisper model changed to '{new_model}'.\n\n"
                        "Do you want to load the new model now?\n"
                        "(This may take a moment)"
                    )
                    if response:
                        self._init_whisper_client(force_reinit=True)

                messagebox.showinfo("Success", "Settings saved successfully")
                self._update_status("Settings saved")
            else:
                messagebox.showerror("Error", "Failed to save settings")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {str(e)}")

    # ========== Utility Methods ==========

    def _export_transcript(self, format_type: str, tab: str):
        """Export transcript to file"""
        # Get transcript text
        if tab == "offline":
            transcript = self.offline_transcript.get("1.0", tk.END).strip()
        else:
            transcript = self.online_transcript.get("1.0", tk.END).strip()

        if not transcript:
            messagebox.showwarning("Warning", "No transcript to export")
            return

        # Get export folder
        export_folder = Path(self.export_folder_var.get())
        export_folder.mkdir(parents=True, exist_ok=True)

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if format_type == "txt":
            filename = f"transcript_{timestamp}.txt"
            file_path = export_folder / filename

            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(transcript)

                messagebox.showinfo("Success", f"Transcript saved to:\n{file_path}")
                self._update_status(f"Exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {str(e)}")

        elif format_type == "json":
            filename = f"transcript_{timestamp}.json"
            file_path = export_folder / filename

            try:
                data = {
                    "timestamp": datetime.now().isoformat(),
                    "engine": tab,
                    "transcript": transcript
                }

                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)

                messagebox.showinfo("Success", f"Transcript saved to:\n{file_path}")
                self._update_status(f"Exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {str(e)}")

    def _clear_transcript(self, tab: str):
        """Clear transcript text"""
        if tab == "offline":
            self.offline_transcript.delete("1.0", tk.END)
        else:
            self.online_transcript.delete("1.0", tk.END)

        self._update_status("Transcript cleared")

    def _auto_save_transcript(self, text: str, engine: str):
        """Auto-save transcript"""
        try:
            export_folder = Path(self.export_folder_var.get())
            export_folder.mkdir(parents=True, exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"transcript_{engine}_{timestamp}.txt"
            file_path = export_folder / filename

            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(text)

            self._update_status(f"Auto-saved to {filename}")
        except Exception as e:
            print(f"Auto-save failed: {e}")

    def _open_file_shortcut(self):
        """Handle Ctrl+O shortcut"""
        current_tab = self.notebook.index(self.notebook.select())

        if current_tab == 0:  # Offline tab
            self._offline_select_file()
        elif current_tab == 1:  # Online tab
            self._online_select_file()

    def _save_transcript_shortcut(self):
        """Handle Ctrl+S shortcut"""
        current_tab = self.notebook.index(self.notebook.select())

        if current_tab == 0:  # Offline tab
            self._export_transcript("txt", "offline")
        elif current_tab == 1:  # Online tab
            self._export_transcript("txt", "online")

    def _update_status(self, message: str):
        """Update status bar"""
        self.status_label.config(text=message)
        self.timestamp_label.config(text=datetime.now().strftime("%H:%M:%S"))

    def _update_offline_status(self, message: str):
        """Update offline status label"""
        self.offline_status.config(text=message)

    def _process_ui_queue(self):
        """Process UI update queue"""
        try:
            while True:
                msg_type, data = self.ui_queue.get_nowait()

                if msg_type == "status":
                    self._update_status(data)

                elif msg_type == "offline_progress":
                    self.offline_progress['value'] = data
                    self.root.update_idletasks()  # Force GUI update

                elif msg_type == "offline_transcript":
                    self.offline_transcript.delete("1.0", tk.END)
                    self.offline_transcript.insert("1.0", data)

                elif msg_type == "offline_status":
                    self._update_offline_status(data)

                elif msg_type == "online_transcript":
                    self.online_transcript.delete("1.0", tk.END)
                    self.online_transcript.insert("1.0", data)

                elif msg_type == "online_transcript_append":
                    self.online_transcript.insert(tk.END, data)
                    self.online_transcript.see(tk.END)

                elif msg_type == "api_validation":
                    self.api_validation_label.config(text=data)

                elif msg_type == "balance":
                    self.balance_label.config(text=data)

                elif msg_type == "usage_stats":
                    stats = data
                    text = f"Characters: {stats['characters_processed']} | Requests: {stats['requests_made']} | Est. Cost: {stats['estimated_cost_formatted']}"
                    self.usage_stats_label.config(text=text)

                elif msg_type == "download_progress_start":
                    self.download_progress.start()

                elif msg_type == "download_progress_stop":
                    self.download_progress.stop()

                elif msg_type == "model_status":
                    self.model_status_label.config(text=data)

                elif msg_type == "error":
                    messagebox.showerror("Error", data)
                    self._update_status(f"Error: {data}")

        except queue.Empty:
            pass

        # Schedule next check
        self.root.after(100, self._process_ui_queue)


def main():
    """Main entry point"""
    root = tk.Tk()

    # Set window icon (if available)
    # Uncomment and provide icon path
    # try:
    #     root.iconbitmap("path/to/icon.ico")
    # except:
    #     pass

    app = UniqGuruGUI(root)
    root.mainloop()


# Alias for backward compatibility
UniqGuruSTTApp = UniqGuruGUI

if __name__ == "__main__":
    main()

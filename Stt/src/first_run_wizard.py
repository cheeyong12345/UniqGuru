"""
First-Run Setup Wizard for UniqGuru Voice-to-Text
Professional Tkinter-based setup wizard for initial model download
"""

import os
import sys
import threading
import queue
from pathlib import Path
from typing import Optional, Dict, Callable
import tkinter as tk
from tkinter import ttk, messagebox

try:
    from whisper_offline import WhisperOfflineClient
except ImportError as e:
    print(f"Error importing whisper_offline: {e}")
    print("Make sure whisper_offline.py is in the same directory")
    sys.exit(1)


class ModelDownloader:
    """
    Handles Whisper model downloads with progress tracking.

    This class wraps WhisperOfflineClient to provide download functionality
    with progress callbacks for UI integration.
    """

    # Model information with sizes and descriptions
    MODEL_INFO = {
        "tiny": {
            "size": "75 MB",
            "description": "Fastest, lowest accuracy",
            "model_name": "tiny"
        },
        "small": {
            "size": "500 MB",
            "description": "Balanced speed and accuracy",
            "model_name": "small"
        },
        "large-v3": {
            "size": "3 GB",
            "description": "Best accuracy (Recommended)",
            "model_name": "large-v3"
        }
    }

    def __init__(self, model_size: str = "large-v3"):
        """
        Initialize model downloader.

        Args:
            model_size: Model size to download (tiny, small, large-v3)
        """
        self.model_size = model_size
        self.client: Optional[WhisperOfflineClient] = None
        self._download_thread: Optional[threading.Thread] = None
        self._is_downloading = False
        self._download_error: Optional[str] = None

    def is_model_downloaded(self) -> bool:
        """
        Check if the model is already downloaded.

        Returns:
            True if model exists locally, False otherwise
        """
        try:
            # Create temporary client to check model status
            temp_client = WhisperOfflineClient(model_size=self.model_size)
            return temp_client.is_model_downloaded()
        except Exception as e:
            print(f"Error checking model status: {e}")
            return False

    def download_model(
        self,
        progress_callback: Optional[Callable[[str], None]] = None,
        complete_callback: Optional[Callable[[bool, Optional[str]], None]] = None
    ) -> None:
        """
        Download the model in a background thread.

        Args:
            progress_callback: Called with status messages during download
            complete_callback: Called when download completes with (success, error_message)
        """
        if self._is_downloading:
            if progress_callback:
                progress_callback("Download already in progress")
            return

        self._is_downloading = True
        self._download_error = None

        def download_thread():
            """Background thread for model download"""
            try:
                if progress_callback:
                    progress_callback(f"Initializing {self.model_size} model download...")

                # Create client - this will trigger download if model not present
                self.client = WhisperOfflineClient(model_size=self.model_size)

                if progress_callback:
                    progress_callback("Downloading model files...")
                    progress_callback("This may take several minutes depending on your connection...")

                # Trigger download
                self.client.download_model()

                if progress_callback:
                    progress_callback("Download complete!")

                self._is_downloading = False

                if complete_callback:
                    complete_callback(True, None)

            except Exception as e:
                error_msg = f"Download failed: {str(e)}"
                self._download_error = error_msg
                self._is_downloading = False

                if progress_callback:
                    progress_callback(error_msg)

                if complete_callback:
                    complete_callback(False, error_msg)

        self._download_thread = threading.Thread(target=download_thread, daemon=True)
        self._download_thread.start()

    def is_downloading(self) -> bool:
        """Check if download is currently in progress"""
        return self._is_downloading

    def get_error(self) -> Optional[str]:
        """Get last download error if any"""
        return self._download_error


class FirstRunWizard:
    """
    First-run setup wizard for UniqGuru Voice-to-Text.

    Guides users through initial setup including:
    - Welcome message
    - Model selection
    - Model download with progress tracking
    - Error handling and retry options
    """

    def __init__(self):
        """Initialize the first-run wizard"""
        self.root = tk.Tk()
        self.root.title("UniqGuru Voice-to-Text - First Run Setup")
        self.root.geometry("600x500")
        self.root.resizable(False, False)

        # Center window on screen
        self._center_window()

        # State management
        self.selected_model = tk.StringVar(value="large-v3")
        self.downloader: Optional[ModelDownloader] = None
        self.ui_queue = queue.Queue()

        # Build UI
        self._build_ui()

        # Start UI update loop
        self._process_ui_queue()

    def _center_window(self) -> None:
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def _build_ui(self) -> None:
        """Build the wizard UI"""
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')

        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Welcome section
        self._build_welcome_section(main_frame)

        # Separator
        ttk.Separator(main_frame, orient='horizontal').pack(fill='x', pady=15)

        # Model selection section
        self._build_model_selection_section(main_frame)

        # Separator
        ttk.Separator(main_frame, orient='horizontal').pack(fill='x', pady=15)

        # Progress section
        self._build_progress_section(main_frame)

        # Separator
        ttk.Separator(main_frame, orient='horizontal').pack(fill='x', pady=15)

        # Action buttons
        self._build_action_buttons(main_frame)

    def _build_welcome_section(self, parent: ttk.Frame) -> None:
        """Build welcome message section"""
        welcome_frame = ttk.Frame(parent)
        welcome_frame.pack(fill='x', pady=(0, 10))

        # Title
        title_label = ttk.Label(
            welcome_frame,
            text="Welcome to UniqGuru Voice-to-Text",
            font=('Arial', 16, 'bold')
        )
        title_label.pack(pady=(0, 10))

        # Description
        desc_text = (
            "This wizard will help you set up offline speech-to-text capabilities.\n\n"
            "UniqGuru uses Whisper AI for accurate transcription without requiring "
            "an internet connection. First, we need to download a language model."
        )
        desc_label = ttk.Label(
            welcome_frame,
            text=desc_text,
            wraplength=550,
            justify='center',
            font=('Arial', 10)
        )
        desc_label.pack()

    def _build_model_selection_section(self, parent: ttk.Frame) -> None:
        """Build model selection section"""
        model_frame = ttk.LabelFrame(parent, text="Select Whisper Model", padding="15")
        model_frame.pack(fill='x', pady=(0, 10))

        # Instructions
        instruction_label = ttk.Label(
            model_frame,
            text="Choose a model size based on your needs and available disk space:",
            font=('Arial', 10, 'bold')
        )
        instruction_label.pack(anchor='w', pady=(0, 10))

        # Model options with radio buttons
        for model_key, info in ModelDownloader.MODEL_INFO.items():
            radio_frame = ttk.Frame(model_frame)
            radio_frame.pack(fill='x', pady=5)

            # Radio button
            radio = ttk.Radiobutton(
                radio_frame,
                text=f"{model_key.upper()} - {info['size']}",
                variable=self.selected_model,
                value=model_key
            )
            radio.pack(side='left')

            # Description
            desc_label = ttk.Label(
                radio_frame,
                text=f"({info['description']})",
                font=('Arial', 9, 'italic'),
                foreground='gray'
            )
            desc_label.pack(side='left', padx=(10, 0))

        # Recommendation note
        recommend_label = ttk.Label(
            model_frame,
            text="Note: large-v3 is recommended for best accuracy but requires 3 GB of disk space.",
            font=('Arial', 9),
            foreground='blue'
        )
        recommend_label.pack(anchor='w', pady=(10, 0))

    def _build_progress_section(self, parent: ttk.Frame) -> None:
        """Build download progress section"""
        progress_frame = ttk.LabelFrame(parent, text="Download Progress", padding="15")
        progress_frame.pack(fill='both', expand=True, pady=(0, 10))

        # Status label
        self.status_label = ttk.Label(
            progress_frame,
            text="Ready to download",
            font=('Arial', 10)
        )
        self.status_label.pack(pady=(0, 10))

        # Progress bar (indeterminate mode)
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            mode='indeterminate',
            length=500
        )
        self.progress_bar.pack(pady=(0, 10))

        # Detailed status text area
        self.status_text = tk.Text(
            progress_frame,
            height=6,
            width=70,
            wrap=tk.WORD,
            font=('Courier', 9),
            state='disabled',
            bg='#f0f0f0'
        )
        self.status_text.pack(fill='both', expand=True)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(self.status_text, command=self.status_text.yview)
        scrollbar.pack(side='right', fill='y')
        self.status_text.config(yscrollcommand=scrollbar.set)

    def _build_action_buttons(self, parent: ttk.Frame) -> None:
        """Build action buttons section"""
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill='x')

        # Download button
        self.download_button = ttk.Button(
            button_frame,
            text="Download Model",
            command=self._start_download,
            style='Accent.TButton'
        )
        self.download_button.pack(side='left', padx=(0, 10))

        # Skip button (for users who already have model)
        self.skip_button = ttk.Button(
            button_frame,
            text="Skip (Already Have Model)",
            command=self._skip_wizard
        )
        self.skip_button.pack(side='left', padx=(0, 10))

        # Close button (disabled until download complete)
        self.close_button = ttk.Button(
            button_frame,
            text="Close",
            command=self._close_wizard,
            state='disabled'
        )
        self.close_button.pack(side='right')

    def _add_status_message(self, message: str) -> None:
        """Add a message to the status text area"""
        self.status_text.config(state='normal')
        self.status_text.insert(tk.END, f"{message}\n")
        self.status_text.see(tk.END)
        self.status_text.config(state='disabled')

    def _start_download(self) -> None:
        """Start the model download process"""
        model_size = self.selected_model.get()

        # Check if model already downloaded
        downloader = ModelDownloader(model_size)
        if downloader.is_model_downloaded():
            response = messagebox.askyesno(
                "Model Already Downloaded",
                f"The {model_size} model is already downloaded.\n\n"
                "Do you want to re-download it?"
            )
            if not response:
                self._add_status_message(f"Skipped: {model_size} model already available")
                self._enable_close_button()
                return

        # Confirm download
        model_info = ModelDownloader.MODEL_INFO[model_size]
        response = messagebox.askyesno(
            "Confirm Download",
            f"Download {model_size.upper()} model ({model_info['size']})?\n\n"
            f"{model_info['description']}\n\n"
            "This may take several minutes depending on your internet connection."
        )

        if not response:
            return

        # Disable buttons during download
        self.download_button.config(state='disabled')
        self.skip_button.config(state='disabled')

        # Start progress bar
        self.progress_bar.start(10)

        # Clear previous messages
        self.status_text.config(state='normal')
        self.status_text.delete(1.0, tk.END)
        self.status_text.config(state='disabled')

        # Initialize downloader
        self.downloader = ModelDownloader(model_size)

        # Start download
        self.downloader.download_model(
            progress_callback=self._on_download_progress,
            complete_callback=self._on_download_complete
        )

    def _on_download_progress(self, message: str) -> None:
        """Handle download progress updates"""
        # Use queue for thread-safe UI updates
        self.ui_queue.put(("progress", message))

    def _on_download_complete(self, success: bool, error: Optional[str]) -> None:
        """Handle download completion"""
        # Use queue for thread-safe UI updates
        self.ui_queue.put(("complete", success, error))

    def _process_ui_queue(self) -> None:
        """Process UI updates from background threads"""
        try:
            while True:
                item = self.ui_queue.get_nowait()

                if item[0] == "progress":
                    message = item[1]
                    self.status_label.config(text="Downloading...")
                    self._add_status_message(message)

                elif item[0] == "complete":
                    success = item[1]
                    error = item[2]

                    # Stop progress bar
                    self.progress_bar.stop()

                    if success:
                        self.status_label.config(text="Download completed successfully!")
                        self._add_status_message("\nSUCCESS: Model downloaded successfully!")
                        self._add_status_message("You can now close this wizard and start using UniqGuru.")
                        self._enable_close_button()

                        messagebox.showinfo(
                            "Download Complete",
                            "Model downloaded successfully!\n\n"
                            "You can now close this wizard and start transcribing audio."
                        )
                    else:
                        self.status_label.config(text="Download failed")
                        self._add_status_message(f"\nERROR: {error}")
                        self._handle_download_error(error)

        except queue.Empty:
            pass

        # Schedule next check
        self.root.after(100, self._process_ui_queue)

    def _handle_download_error(self, error: Optional[str]) -> None:
        """Handle download errors with retry option"""
        # Re-enable buttons
        self.download_button.config(state='normal')
        self.skip_button.config(state='normal')

        # Ask user if they want to retry
        response = messagebox.askyesnocancel(
            "Download Failed",
            f"Failed to download model:\n\n{error}\n\n"
            "Would you like to:\n"
            "- Yes: Retry download\n"
            "- No: Skip and continue\n"
            "- Cancel: Close wizard"
        )

        if response is True:  # Retry
            self._add_status_message("\nRetrying download...")
            self._start_download()
        elif response is False:  # Skip
            self._skip_wizard()
        else:  # Cancel
            self._close_wizard()

    def _enable_close_button(self) -> None:
        """Enable close button and re-enable other buttons"""
        self.close_button.config(state='normal')
        self.download_button.config(state='normal')
        self.skip_button.config(state='normal')

    def _skip_wizard(self) -> None:
        """Skip the wizard (for users who already have model)"""
        response = messagebox.askyesno(
            "Skip Setup",
            "Skip model download?\n\n"
            "Make sure you have a Whisper model already downloaded, "
            "or you can download it later from the application settings."
        )

        if response:
            self._close_wizard()

    def _close_wizard(self) -> None:
        """Close the wizard window"""
        self.root.quit()
        self.root.destroy()

    def run(self) -> None:
        """Run the wizard"""
        self.root.mainloop()


def main():
    """Main entry point for the first-run wizard"""
    print("=" * 60)
    print("UniqGuru Voice-to-Text - First Run Setup Wizard")
    print("=" * 60)

    # Create and run wizard
    wizard = FirstRunWizard()
    wizard.run()

    print("\nSetup wizard closed")


if __name__ == "__main__":
    main()

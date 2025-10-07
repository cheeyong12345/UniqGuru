#!/usr/bin/env python3
"""
UniqGuru AI ToolBox - Voice-to-Text
Main entry point for the application

Usage:
    python main.py              # Launch GUI
    python main.py --cli        # Command-line mode (future)
    python main.py --version    # Show version
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def check_dependencies():
    """Check if all required dependencies are installed"""
    missing = []

    try:
        import tkinter
    except ImportError:
        missing.append("tkinter")

    try:
        import sounddevice
    except ImportError:
        missing.append("sounddevice")

    try:
        import deepgram
    except ImportError:
        missing.append("deepgram-sdk")

    try:
        import faster_whisper
    except ImportError:
        missing.append("faster-whisper")

    try:
        import torch
    except ImportError:
        missing.append("torch")

    if missing:
        print("❌ Missing required dependencies:")
        for dep in missing:
            print(f"   - {dep}")
        print("\nPlease install dependencies:")
        print("   pip install -r requirements.txt")
        return False

    return True


def show_version():
    """Show application version"""
    print("UniqGuru AI ToolBox - Voice-to-Text")
    print("Version: 1.0.0-proto")
    print("Python:", sys.version.split()[0])

    try:
        import faster_whisper
        print("faster-whisper:", faster_whisper.__version__)
    except:
        print("faster-whisper: Not installed")

    try:
        import torch
        print("PyTorch:", torch.__version__)
        print("CUDA available:", torch.cuda.is_available())
        if torch.cuda.is_available():
            print("CUDA version:", torch.version.cuda)
            print("GPU:", torch.cuda.get_device_name(0))
    except:
        print("PyTorch: Not installed")


def main():
    """Main entry point"""
    # Parse command-line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "--version" or sys.argv[1] == "-v":
            show_version()
            return 0
        elif sys.argv[1] == "--help" or sys.argv[1] == "-h":
            print(__doc__)
            return 0
        elif sys.argv[1] == "--cli":
            print("❌ CLI mode not yet implemented")
            print("Use GUI mode: python main.py")
            return 1

    # Check dependencies
    print("Checking dependencies...")
    if not check_dependencies():
        return 1

    print("✓ All dependencies installed")
    print()

    # Launch GUI
    try:
        import tkinter as tk
        from gui import UniqGuruGUI

        print("Launching UniqGuru STT...")
        print("=" * 60)
        print()

        # Create Tkinter root window
        root = tk.Tk()

        # Create and run application
        app = UniqGuruGUI(root)
        root.mainloop()

        return 0

    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        return 130

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

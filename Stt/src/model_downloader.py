"""
Model Downloader for UniqGuru STT Project
Downloads and manages Whisper models on-demand from Hugging Face
"""

import os
import platform
import threading
from pathlib import Path
from typing import Optional, Callable, Dict, List
from enum import Enum


class ModelSize(Enum):
    """Available Whisper model sizes"""
    TINY = "tiny"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE_V3 = "large-v3"


class ModelDownloadError(Exception):
    """Custom exception for model download errors"""
    pass


class ModelDownloader:
    """
    Downloads and manages Whisper models for offline speech recognition.

    Features:
    - Downloads faster-whisper models from Hugging Face
    - Stores models in user's AppData folder on Windows
    - Checks if model exists before downloading
    - Provides progress callbacks for UI updates
    - Handles download errors gracefully
    - Uses faster-whisper's built-in download mechanism
    """

    # Hugging Face repository for faster-whisper models
    HF_REPO = "Systran/faster-whisper"

    # Model size to approximate download size (MB)
    MODEL_SIZES = {
        ModelSize.TINY: 75,
        ModelSize.SMALL: 244,
        ModelSize.MEDIUM: 769,
        ModelSize.LARGE_V3: 1550
    }

    def __init__(self, custom_cache_dir: Optional[str] = None):
        """
        Initialize the model downloader.

        Args:
            custom_cache_dir: Optional custom directory for model storage.
                            If None, uses platform-appropriate default location.
        """
        self._lock = threading.Lock()
        self._cache_dir = custom_cache_dir or self._get_default_cache_dir()
        self._ensure_cache_dir_exists()

    def _get_default_cache_dir(self) -> str:
        """
        Get the default cache directory based on the operating system.

        Returns:
            Path to the cache directory as a string.

        Platform-specific paths:
        - Windows: %APPDATA%/UniqGuru/models
        - Linux: ~/.cache/uniqguru/models
        - macOS: ~/Library/Caches/uniqguru/models
        """
        system = platform.system()

        if system == "Windows":
            # Use APPDATA on Windows
            appdata = os.environ.get("APPDATA")
            if appdata:
                return os.path.join(appdata, "UniqGuru", "models")
            # Fallback to user profile
            return os.path.join(os.path.expanduser("~"), "AppData", "Roaming", "UniqGuru", "models")

        elif system == "Darwin":  # macOS
            return os.path.join(os.path.expanduser("~"), "Library", "Caches", "uniqguru", "models")

        else:  # Linux and others
            # Use XDG_CACHE_HOME if set, otherwise ~/.cache
            xdg_cache = os.environ.get("XDG_CACHE_HOME")
            if xdg_cache:
                return os.path.join(xdg_cache, "uniqguru", "models")
            return os.path.join(os.path.expanduser("~"), ".cache", "uniqguru", "models")

    def _ensure_cache_dir_exists(self) -> None:
        """Create cache directory if it doesn't exist."""
        Path(self._cache_dir).mkdir(parents=True, exist_ok=True)

    def get_cache_dir(self) -> str:
        """
        Get the current cache directory path.

        Returns:
            Absolute path to the cache directory.
        """
        return os.path.abspath(self._cache_dir)

    def is_model_downloaded(self, model_size: ModelSize) -> bool:
        """
        Check if a specific model is already downloaded.

        Args:
            model_size: The model size to check (from ModelSize enum).

        Returns:
            True if model files exist locally, False otherwise.
        """
        model_name = model_size.value

        # Check Hugging Face cache format
        # Format: models--Systran--faster-whisper-{model_name}
        hf_model_dir = Path(self._cache_dir) / f"models--Systran--faster-whisper-{model_name}"

        # Model is considered downloaded if directory exists and contains files
        if hf_model_dir.exists():
            # Check if there are actual model files (snapshots directory)
            snapshots_dir = hf_model_dir / "snapshots"
            if snapshots_dir.exists():
                # Check if any snapshot directory exists and contains files
                for snapshot in snapshots_dir.iterdir():
                    if snapshot.is_dir() and any(snapshot.iterdir()):
                        return True

        return False

    def get_downloaded_models(self) -> List[ModelSize]:
        """
        Get list of all downloaded models.

        Returns:
            List of ModelSize enums representing downloaded models.
        """
        downloaded = []
        for model_size in ModelSize:
            if self.is_model_downloaded(model_size):
                downloaded.append(model_size)
        return downloaded

    def get_model_path(self, model_size: ModelSize) -> Optional[str]:
        """
        Get the path to a downloaded model.

        Args:
            model_size: The model size to get path for.

        Returns:
            Path to model directory if downloaded, None otherwise.
        """
        if not self.is_model_downloaded(model_size):
            return None

        model_name = model_size.value
        hf_model_dir = Path(self._cache_dir) / f"models--Systran--faster-whisper-{model_name}"

        # Return the most recent snapshot directory
        snapshots_dir = hf_model_dir / "snapshots"
        if snapshots_dir.exists():
            snapshots = sorted(snapshots_dir.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True)
            if snapshots:
                return str(snapshots[0])

        return str(hf_model_dir)

    def download_model(
        self,
        model_size: ModelSize,
        progress_callback: Optional[Callable[[int, str], None]] = None,
        force_redownload: bool = False
    ) -> bool:
        """
        Download a Whisper model if not already present.

        Args:
            model_size: The model size to download (from ModelSize enum).
            progress_callback: Optional callback function(progress_percent, status_message)
                             for progress updates during download.
            force_redownload: If True, download even if model exists.

        Returns:
            True if download successful or model already exists, False otherwise.

        Raises:
            ModelDownloadError: If download fails.
        """
        model_name = model_size.value

        # Check if already downloaded
        if not force_redownload and self.is_model_downloaded(model_size):
            if progress_callback:
                progress_callback(100, f"Model {model_name} already downloaded")
            return True

        try:
            with self._lock:
                if progress_callback:
                    progress_callback(0, f"Initializing download for {model_name}")

                # Import faster-whisper here to avoid import errors if not installed
                try:
                    from faster_whisper import WhisperModel
                except ImportError as e:
                    raise ModelDownloadError(
                        "faster-whisper not installed. Please install it with: "
                        "pip install faster-whisper"
                    ) from e

                if progress_callback:
                    progress_callback(10, f"Connecting to Hugging Face")

                # Use faster-whisper's built-in download mechanism
                # This automatically downloads the model to the cache directory
                # We just need to instantiate the model, which triggers the download

                if progress_callback:
                    progress_callback(20, f"Downloading {model_name} model...")
                    estimated_size = self.MODEL_SIZES.get(model_size, 500)
                    progress_callback(25, f"Downloading ~{estimated_size}MB (this may take several minutes)")

                # Initialize model - this triggers download if not present
                # We use CPU and int8 for lightweight initialization
                _ = WhisperModel(
                    model_name,
                    device="cpu",
                    compute_type="int8",
                    download_root=self._cache_dir,
                    num_workers=1
                )

                if progress_callback:
                    progress_callback(90, f"Verifying model files")

                # Verify download
                if not self.is_model_downloaded(model_size):
                    raise ModelDownloadError(f"Model download completed but files not found")

                if progress_callback:
                    progress_callback(100, f"Model {model_name} downloaded successfully")

                return True

        except Exception as e:
            error_msg = f"Failed to download model {model_name}: {str(e)}"
            if progress_callback:
                progress_callback(-1, error_msg)
            raise ModelDownloadError(error_msg) from e

    def delete_model(self, model_size: ModelSize) -> bool:
        """
        Delete a downloaded model to free up disk space.

        Args:
            model_size: The model size to delete.

        Returns:
            True if deletion successful, False if model not found or deletion failed.
        """
        if not self.is_model_downloaded(model_size):
            return False

        try:
            import shutil
            model_name = model_size.value
            hf_model_dir = Path(self._cache_dir) / f"models--Systran--faster-whisper-{model_name}"

            if hf_model_dir.exists():
                shutil.rmtree(hf_model_dir)
                return True

            return False

        except Exception:
            return False

    def get_model_info(self, model_size: ModelSize) -> Dict:
        """
        Get information about a specific model.

        Args:
            model_size: The model size to get information for.

        Returns:
            Dictionary containing:
            - name: Model name
            - size_mb: Approximate download size in MB
            - downloaded: Whether model is downloaded
            - path: Path to model if downloaded, None otherwise
            - repo: Hugging Face repository
        """
        return {
            "name": model_size.value,
            "size_mb": self.MODEL_SIZES.get(model_size, 0),
            "downloaded": self.is_model_downloaded(model_size),
            "path": self.get_model_path(model_size),
            "repo": self.HF_REPO
        }

    def get_all_models_info(self) -> Dict[str, Dict]:
        """
        Get information about all available models.

        Returns:
            Dictionary mapping model names to their info dictionaries.
        """
        return {
            model_size.value: self.get_model_info(model_size)
            for model_size in ModelSize
        }

    def get_cache_size(self) -> int:
        """
        Calculate total size of downloaded models in bytes.

        Returns:
            Total size in bytes of all downloaded models.
        """
        total_size = 0
        cache_path = Path(self._cache_dir)

        if not cache_path.exists():
            return 0

        try:
            for item in cache_path.rglob("*"):
                if item.is_file():
                    total_size += item.stat().st_size
        except Exception:
            pass

        return total_size

    def clear_cache(self) -> bool:
        """
        Delete all downloaded models and clear the cache directory.

        Returns:
            True if successful, False otherwise.
        """
        try:
            import shutil
            cache_path = Path(self._cache_dir)

            if cache_path.exists():
                shutil.rmtree(cache_path)
                self._ensure_cache_dir_exists()
                return True

            return True

        except Exception:
            return False


def format_bytes(bytes_size: int) -> str:
    """
    Format bytes into human-readable string.

    Args:
        bytes_size: Size in bytes.

    Returns:
        Formatted string (e.g., "1.5 GB", "234 MB").
    """
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} PB"


if __name__ == "__main__":
    """Test the model downloader"""
    import sys

    print("=" * 70)
    print("UniqGuru STT - Model Downloader Test")
    print("=" * 70)

    # Initialize downloader
    print("\n[1] Initializing model downloader...")
    downloader = ModelDownloader()
    print(f"    Cache directory: {downloader.get_cache_dir()}")

    # Get cache size
    cache_size = downloader.get_cache_size()
    print(f"    Current cache size: {format_bytes(cache_size)}")

    # Check downloaded models
    print("\n[2] Checking downloaded models...")
    downloaded = downloader.get_downloaded_models()
    if downloaded:
        print(f"    Found {len(downloaded)} downloaded model(s):")
        for model in downloaded:
            info = downloader.get_model_info(model)
            print(f"      - {info['name']}: {info['path']}")
    else:
        print("    No models downloaded yet")

    # Show all available models
    print("\n[3] Available models:")
    all_models = downloader.get_all_models_info()
    for name, info in all_models.items():
        status = "DOWNLOADED" if info["downloaded"] else "Not downloaded"
        print(f"    - {name:12} (~{info['size_mb']:4d} MB) [{status}]")

    # Download test if argument provided
    if len(sys.argv) > 1:
        model_name = sys.argv[1].lower()

        # Find matching model size
        model_size = None
        for ms in ModelSize:
            if ms.value == model_name:
                model_size = ms
                break

        if model_size:
            print(f"\n[4] Downloading model: {model_name}")

            def progress_callback(percent: int, message: str):
                if percent >= 0:
                    print(f"    [{percent:3d}%] {message}")
                else:
                    print(f"    [ERROR] {message}")

            try:
                success = downloader.download_model(
                    model_size,
                    progress_callback=progress_callback,
                    force_redownload=False
                )

                if success:
                    print(f"\n    Model {model_name} ready for use!")
                    info = downloader.get_model_info(model_size)
                    print(f"    Location: {info['path']}")
                else:
                    print(f"\n    Failed to download model {model_name}")

            except ModelDownloadError as e:
                print(f"\n    Download error: {e}")
        else:
            print(f"\n[4] Invalid model name: {model_name}")
            print(f"    Available: {', '.join([ms.value for ms in ModelSize])}")
    else:
        print("\n[4] No model specified for download")
        print("\nUsage:")
        print(f"  python {sys.argv[0]} <model_name>")
        print("\nExample:")
        print(f"  python {sys.argv[0]} tiny")
        print(f"  python {sys.argv[0]} small")
        print(f"  python {sys.argv[0]} large-v3")

    print("\n" + "=" * 70)
    print("Test completed")
    print("=" * 70)

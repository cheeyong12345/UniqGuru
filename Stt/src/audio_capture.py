"""
Audio Capture Module
Handles microphone input using sounddevice
"""

import sounddevice as sd
import numpy as np
from typing import Callable, Optional
import queue
import threading


class AudioCapture:
    """Captures audio from microphone using sounddevice"""

    def __init__(self,
                 sample_rate: int = 16000,
                 channels: int = 1,
                 blocksize: int = 3200):  # 200ms at 16kHz
        """
        Initialize audio capture

        Args:
            sample_rate: Sample rate in Hz (default: 16000)
            channels: Number of audio channels (default: 1 = mono)
            blocksize: Number of frames per block (default: 3200 = 200ms at 16kHz)
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.blocksize = blocksize
        self.stream: Optional[sd.InputStream] = None
        self.is_recording = False
        self.audio_queue = queue.Queue()
        self.callback_func: Optional[Callable] = None

    def list_devices(self):
        """List all available audio input devices"""
        devices = sd.query_devices()
        print("\nAvailable Audio Devices:")
        print("-" * 60)
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                print(f"{i}: {device['name']}")
                print(f"   Channels: {device['max_input_channels']}")
                print(f"   Sample Rate: {device['default_samplerate']} Hz")
        print("-" * 60)
        return devices

    def _audio_callback(self, indata, frames, time_info, status):
        """
        Internal callback for sounddevice stream

        Args:
            indata: Input audio data
            frames: Number of frames
            time_info: Time information
            status: Stream status
        """
        if status:
            print(f"Audio callback status: {status}")

        # Convert to bytes (16-bit PCM)
        audio_bytes = (indata * 32767).astype(np.int16).tobytes()

        # Put in queue for processing
        self.audio_queue.put(audio_bytes)

        # Call user callback if provided
        if self.callback_func:
            self.callback_func(audio_bytes)

    def start_capture(self,
                     callback: Optional[Callable] = None,
                     device: Optional[int] = None):
        """
        Start capturing audio from microphone

        Args:
            callback: Optional callback function to receive audio data
            device: Optional device index (None = default device)
        """
        if self.is_recording:
            print("Already recording!")
            return

        self.callback_func = callback
        self.is_recording = True

        try:
            self.stream = sd.InputStream(
                device=device,
                channels=self.channels,
                samplerate=self.sample_rate,
                blocksize=self.blocksize,
                dtype=np.float32,
                callback=self._audio_callback
            )
            self.stream.start()
            print(f"Started recording (SR: {self.sample_rate}Hz, Channels: {self.channels})")
        except Exception as e:
            print(f"Error starting audio capture: {e}")
            self.is_recording = False
            raise

    def stop_capture(self):
        """Stop capturing audio"""
        if not self.is_recording:
            return

        self.is_recording = False

        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None

        # Clear the queue
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break

        print("Stopped recording")

    def get_audio_data(self, timeout: float = 0.1) -> Optional[bytes]:
        """
        Get audio data from queue (non-blocking)

        Args:
            timeout: Timeout in seconds

        Returns:
            Audio bytes or None if queue is empty
        """
        try:
            return self.audio_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def get_default_device(self) -> dict:
        """Get default input device info"""
        return sd.query_devices(kind='input')


if __name__ == "__main__":
    # Test audio capture
    import time

    print("Audio Capture Test")
    print("=" * 60)

    capture = AudioCapture()

    # List devices
    capture.list_devices()

    # Get default device
    default = capture.get_default_device()
    print(f"\nDefault Input Device: {default['name']}")

    # Test capture for 5 seconds
    print("\nRecording for 5 seconds...")
    print("Speak into your microphone...")

    byte_count = 0

    def audio_callback(data: bytes):
        global byte_count
        byte_count += len(data)

    try:
        capture.start_capture(callback=audio_callback)
        time.sleep(5)
        capture.stop_capture()

        print(f"\nCaptured {byte_count:,} bytes")
        print(f"Duration: ~{byte_count / (16000 * 2):.2f} seconds")
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        capture.stop_capture()

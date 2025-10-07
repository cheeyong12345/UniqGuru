"""
Deepgram Streaming Client
Handles real-time transcription via Deepgram WebSocket API
Includes API key management, credit tracking, and usage monitoring
"""

import os
import asyncio
import json
from typing import Callable, Optional, Dict
from deepgram import DeepgramClient
from deepgram.core.events import EventType
import requests


class DeepgramStreamClient:
    """Client for real-time transcription using Deepgram WebSocket API"""

    def __init__(self, api_key: str):
        """
        Initialize Deepgram streaming client

        Args:
            api_key: Deepgram API key
        """
        self.api_key = api_key
        self.client = DeepgramClient(api_key=api_key)
        self.connection = None
        self.is_streaming = False
        self.transcript_callback: Optional[Callable] = None
        self.error_callback: Optional[Callable] = None

        # Usage tracking
        self.characters_processed = 0
        self.requests_made = 0

    def get_account_balance(self) -> Dict:
        """
        Get Deepgram account balance and credit information

        Returns:
            Dictionary with:
                - success: bool
                - balance: float (in USD)
                - balance_formatted: str (e.g., "$10.50")
                - requests_this_month: int
                - error: str or None
        """
        try:
            headers = {
                "Authorization": f"Token {self.api_key}",
                "Content-Type": "application/json"
            }

            response = requests.get(
                "https://api.deepgram.com/v1/projects",
                headers=headers,
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()

                # Get first project (most users have one)
                if "projects" in data and len(data["projects"]) > 0:
                    project = data["projects"][0]
                    project_id = project["project_id"]

                    # Get balance for this project
                    balance_response = requests.get(
                        f"https://api.deepgram.com/v1/projects/{project_id}/balances",
                        headers=headers,
                        timeout=10
                    )

                    if balance_response.status_code == 200:
                        balance_data = balance_response.json()

                        # Extract balance (in USD)
                        balances = balance_data.get("balances", [])
                        total_balance = sum([b.get("amount", 0) for b in balances])

                        return {
                            "success": True,
                            "balance": total_balance,
                            "balance_formatted": f"${total_balance:.2f}",
                            "requests_this_month": self.requests_made,
                            "error": None
                        }

                return {
                    "success": False,
                    "balance": 0.0,
                    "balance_formatted": "$0.00",
                    "requests_this_month": 0,
                    "error": "No projects found"
                }
            else:
                return {
                    "success": False,
                    "balance": 0.0,
                    "balance_formatted": "$0.00",
                    "requests_this_month": 0,
                    "error": f"API returned status {response.status_code}"
                }

        except Exception as e:
            return {
                "success": False,
                "balance": 0.0,
                "balance_formatted": "$0.00",
                "requests_this_month": 0,
                "error": str(e)
            }

    def validate_api_key(self) -> Dict:
        """
        Validate if API key is valid

        Returns:
            Dictionary with:
                - valid: bool
                - message: str
        """
        try:
            headers = {
                "Authorization": f"Token {self.api_key}",
            }

            response = requests.get(
                "https://api.deepgram.com/v1/projects",
                headers=headers,
                timeout=10
            )

            if response.status_code == 200:
                return {
                    "valid": True,
                    "message": "API key is valid"
                }
            elif response.status_code == 401:
                return {
                    "valid": False,
                    "message": "Invalid API key"
                }
            else:
                return {
                    "valid": False,
                    "message": f"Validation failed (status {response.status_code})"
                }
        except Exception as e:
            return {
                "valid": False,
                "message": f"Validation error: {str(e)}"
            }

    def get_usage_stats(self) -> Dict:
        """
        Get current session usage statistics

        Returns:
            Dictionary with:
                - characters_processed: int
                - requests_made: int
                - estimated_cost: float (in USD, approximate)
        """
        # Deepgram pricing: ~$0.0125 per minute of audio
        # Approximate: 150 characters = 1 second of audio
        estimated_minutes = self.characters_processed / (150 * 60)
        estimated_cost = estimated_minutes * 0.0125

        return {
            "characters_processed": self.characters_processed,
            "requests_made": self.requests_made,
            "estimated_cost": estimated_cost,
            "estimated_cost_formatted": f"${estimated_cost:.4f}"
        }

    async def start_stream(self,
                          language: str = "en",
                          transcript_callback: Optional[Callable] = None,
                          error_callback: Optional[Callable] = None):
        """
        Start streaming transcription

        Args:
            language: Language code (en, zh, ms)
            transcript_callback: Callback for transcript updates (receives dict with text, is_final)
            error_callback: Callback for errors (receives error message str)
        """
        if self.is_streaming:
            if error_callback:
                error_callback("Already streaming")
            return

        self.transcript_callback = transcript_callback
        self.error_callback = error_callback

        try:
            # Create connection with v2 API
            self.connection = self.client.listen.v2.connect(
                model="nova-2",
                language=language,
                smart_format=True,
                interim_results=True,
                utterance_end_ms=1000,
                vad_events=True,
                punctuate=True,
            )

            # Set up event handlers using new EventType
            self.connection.on(EventType.OPEN, self._on_open)
            self.connection.on(EventType.MESSAGE, self._on_message)
            self.connection.on(EventType.ERROR, self._on_error)
            self.connection.on(EventType.CLOSE, self._on_close)

            # Start listening
            await self.connection.start_listening()
            self.is_streaming = True
            self.requests_made += 1
            print(f"Deepgram streaming started (language: {language})")

        except Exception as e:
            self.is_streaming = False
            if error_callback:
                error_callback(f"Stream start error: {str(e)}")

    async def send_audio(self, audio_data: bytes):
        """
        Send audio data to Deepgram

        Args:
            audio_data: Raw audio bytes (16-bit PCM, 16kHz mono)
        """
        if not self.is_streaming or not self.connection:
            return

        try:
            await self.connection.send(audio_data)
        except Exception as e:
            if self.error_callback:
                self.error_callback(f"Send audio error: {str(e)}")

    async def stop_stream(self):
        """Stop streaming transcription"""
        if not self.is_streaming:
            return

        self.is_streaming = False

        try:
            if self.connection:
                await self.connection.stop_listening()
                self.connection = None
            print("Deepgram streaming stopped")
        except Exception as e:
            if self.error_callback:
                self.error_callback(f"Stop stream error: {str(e)}")

    def _on_open(self, *args, **kwargs):
        """Handle connection open event"""
        print("Deepgram connection opened")

    def _on_message(self, *args, **kwargs):
        """Handle message/transcript event"""
        # In v5 SDK, message data comes differently
        message = args[0] if args else kwargs.get("message")

        if message and hasattr(message, 'channel'):
            # Extract transcript from message
            channel = message.channel
            if channel and hasattr(channel, 'alternatives') and channel.alternatives:
                transcript = channel.alternatives[0].transcript
                is_final = getattr(message, 'is_final', False)
                confidence = getattr(channel.alternatives[0], 'confidence', 0.0)

                # Track characters
                if is_final:
                    self.characters_processed += len(transcript)

                # Call user callback
                if self.transcript_callback and transcript:
                    self.transcript_callback({
                        "text": transcript,
                        "is_final": is_final,
                        "confidence": confidence
                    })

    def _on_error(self, *args, **kwargs):
        """Handle error event"""
        error = kwargs.get("error")
        error_msg = str(error) if error else "Unknown error"

        print(f"Deepgram error: {error_msg}")

        if self.error_callback:
            self.error_callback(error_msg)

    def _on_close(self, *args, **kwargs):
        """Handle connection close event"""
        print("Deepgram connection closed")
        self.is_streaming = False


# Synchronous wrapper for easier integration with Tkinter
class DeepgramStreamSync:
    """Synchronous wrapper for DeepgramStreamClient"""

    def __init__(self, api_key: str):
        self.client = DeepgramStreamClient(api_key)
        self.loop = None
        self.thread = None

    def start_stream(self, language: str, transcript_callback, error_callback):
        """Start stream in background thread"""
        import threading

        def run_async():
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)

            self.loop.run_until_complete(
                self.client.start_stream(language, transcript_callback, error_callback)
            )

            # Keep loop running
            self.loop.run_forever()

        self.thread = threading.Thread(target=run_async, daemon=True)
        self.thread.start()

    def send_audio(self, audio_data: bytes):
        """Send audio data"""
        if self.loop and self.client.is_streaming:
            asyncio.run_coroutine_threadsafe(
                self.client.send_audio(audio_data),
                self.loop
            )

    def stop_stream(self):
        """Stop stream"""
        if self.loop:
            asyncio.run_coroutine_threadsafe(
                self.client.stop_stream(),
                self.loop
            )

            # Stop loop
            self.loop.call_soon_threadsafe(self.loop.stop)

    def get_balance(self) -> Dict:
        """Get account balance (synchronous)"""
        return self.client.get_account_balance()

    def validate_key(self) -> Dict:
        """Validate API key (synchronous)"""
        return self.client.validate_api_key()

    def get_usage(self) -> Dict:
        """Get usage stats (synchronous)"""
        return self.client.get_usage_stats()


if __name__ == "__main__":
    # Test streaming client
    import sys
    from dotenv import load_dotenv

    load_dotenv()
    api_key = os.getenv("DEEPGRAM_API_KEY")

    if not api_key:
        print("Error: DEEPGRAM_API_KEY not found in environment")
        sys.exit(1)

    client = DeepgramStreamSync(api_key)

    # Validate key
    print("\n=== API Key Validation ===")
    validation = client.validate_key()
    print(f"Valid: {validation['valid']}")
    print(f"Message: {validation['message']}")

    if validation['valid']:
        # Get balance
        print("\n=== Account Balance ===")
        balance = client.get_balance()
        if balance['success']:
            print(f"Balance: {balance['balance_formatted']}")
        else:
            print(f"Error: {balance['error']}")

        # Get usage
        print("\n=== Usage Statistics ===")
        usage = client.get_usage()
        print(f"Characters: {usage['characters_processed']}")
        print(f"Requests: {usage['requests_made']}")
        print(f"Est. Cost: {usage['estimated_cost_formatted']}")

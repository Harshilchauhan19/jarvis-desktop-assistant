import threading
from typing import Optional, Callable
import config


class Listener:
    """Microphone listener module using SpeechRecognition with fallback support."""

    def __init__(self, language: str = config.SPEECH_LANGUAGE):
        self.language = language
        self.is_listening = False
        self.recognizer = None
        self.microphone = None
        self._check_availability()

    def _check_availability(self) -> None:
        """Checks if SpeechRecognition and PyAudio are installed and accessible."""
        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 300
            self.recognizer.dynamic_energy_threshold = True
            try:
                # Test microphone access
                with sr.Microphone() as source:
                    pass
                self.available = True
            except Exception:
                self.available = False
        except ImportError:
            self.available = False
            self.recognizer = None

    def listen(self, callback: Callable[[Optional[str]], None], status_callback: Optional[Callable[[str], None]] = None) -> None:
        """Starts listening in a background thread and invokes callback with transcribed text."""
        thread = threading.Thread(
            target=self._listen_worker,
            args=(callback, status_callback),
            daemon=True
        )
        thread.start()

    def _listen_worker(self, callback: Callable[[Optional[str]], None], status_callback: Optional[Callable[[str], None]] = None) -> None:
        """Worker thread logic for microphone capturing."""
        if not self.available or not self.recognizer:
            if status_callback:
                status_callback("Microphone / SpeechRecognition not available. Please use text input.")
            callback(None)
            return

        import speech_recognition as sr
        self.is_listening = True
        if status_callback:
            status_callback("Listening...")

        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.8)
                audio = self.recognizer.listen(
                    source,
                    timeout=config.SPEECH_LISTEN_TIMEOUT,
                    phrase_time_limit=config.SPEECH_PHRASE_LIMIT
                )

            if status_callback:
                status_callback("Processing speech...")

            text = self.recognizer.recognize_google(audio, language=self.language)
            self.is_listening = False
            if status_callback:
                status_callback("Idle")
            callback(text)

        except sr.WaitTimeoutError:
            self.is_listening = False
            if status_callback:
                status_callback("Listening timed out.")
            callback(None)
        except sr.UnknownValueError:
            self.is_listening = False
            if status_callback:
                status_callback("Could not understand audio.")
            callback(None)
        except Exception as e:
            self.is_listening = False
            if status_callback:
                status_callback(f"Listening error: {e}")
            callback(None)

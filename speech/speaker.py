import threading
import sys
import queue
from typing import Optional, Callable
import config


class Speaker:
    """Text-to-Speech Engine for JARVIS using pyttsx3, SAPI5, or console fallback."""

    def __init__(self, rate: int = config.TTS_RATE, volume: float = config.TTS_VOLUME):
        self.rate = rate
        self.volume = volume
        self.is_speaking = False
        self.speech_queue = queue.Queue()
        self._on_start_callback: Optional[Callable[[], None]] = None
        self._on_end_callback: Optional[Callable[[], None]] = None
        
        # Initialize engine
        self.engine_type = self._init_tts_engine()
        
        # Start worker thread
        self.thread = threading.Thread(target=self._speech_worker, daemon=True)
        self.thread.start()

    def set_callbacks(self, on_start: Optional[Callable[[], None]] = None, on_end: Optional[Callable[[], None]] = None):
        """Sets callbacks for speech start and end events."""
        self._on_start_callback = on_start
        self._on_end_callback = on_end

    def _init_tts_engine(self) -> str:
        """Determines best available TTS driver."""
        try:
            import pyttsx3
            # Test engine initialization
            engine = pyttsx3.init()
            engine.setProperty('rate', self.rate)
            engine.setProperty('volume', self.volume)
            del engine
            return "pyttsx3"
        except Exception:
            pass

        if sys.platform == "win32":
            try:
                import win32com.client
                speaker = win32com.client.Dispatch("SAPI.SpVoice")
                del speaker
                return "sapi5"
            except Exception:
                pass

        return "console"

    def speak(self, text: str) -> None:
        """Enqueues text to be spoken asynchronously."""
        if text and text.strip():
            self.speech_queue.put(text.strip())

    def _speech_worker(self) -> None:
        """Background thread worker processing speech queue."""
        while True:
            text = self.speech_queue.get()
            if text is None:
                break

            self.is_speaking = True
            if self._on_start_callback:
                try:
                    self._on_start_callback()
                except Exception:
                    pass

            self._speak_text(text)

            self.is_speaking = False
            if self._on_end_callback:
                try:
                    self._on_end_callback()
                except Exception:
                    pass

            self.speech_queue.task_done()

    def _speak_text(self, text: str) -> None:
        """Performs actual speech output based on available engine."""
        if self.engine_type == "pyttsx3":
            try:
                import pyttsx3
                engine = pyttsx3.init()
                engine.setProperty('rate', self.rate)
                engine.setProperty('volume', self.volume)
                
                # Set voice gender if possible
                voices = engine.getProperty('voices')
                for voice in voices:
                    if config.TTS_VOICE_GENDER.lower() in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
                        
                engine.say(text)
                engine.runAndWait()
                return
            except Exception as e:
                print(f"[Speaker Error] pyttsx3 failed: {e}")

        if self.engine_type == "sapi5" or sys.platform == "win32":
            try:
                import win32com.client
                speaker = win32com.client.Dispatch("SAPI.SpVoice")
                speaker.Rate = int((self.rate - 150) / 10)  # SAPI rate scaling
                speaker.Volume = int(self.volume * 100)
                speaker.Speak(text)
                return
            except Exception as e:
                print(f"[Speaker Error] SAPI5 failed: {e}")

        # Fallback to standard console output
        print(f"[JARVIS Voice]: {text}")

    def stop() -> None:
        """Stops current speech output."""
        self.is_speaking = False

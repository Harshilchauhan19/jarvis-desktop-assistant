from typing import Optional, Callable, Dict, Any
from database.database import Database
from speech.speaker import Speaker
from speech.listener import Listener
from assistant.commands import CommandRegistry
from assistant.actions import ActionHandler
from assistant.responses import ResponseGenerator


class JarvisAssistant:
    """Central Orchestrator for the JARVIS Desktop Assistant."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()
        self.speaker = Speaker()
        self.listener = Listener()
        self.command_registry = CommandRegistry(db=self.db)
        self.action_handler = ActionHandler()

        # GUI Observers / Callbacks
        self._on_response_callback: Optional[Callable[[str, str], None]] = None
        self._on_status_callback: Optional[Callable[[str], None]] = None

    def register_gui_callbacks(
        self,
        on_response: Optional[Callable[[str, str], None]] = None,
        on_status: Optional[Callable[[str], None]] = None
    ) -> None:
        """Connects GUI callbacks for updating chat UI and status indicators."""
        self._on_response_callback = on_response
        self._on_status_callback = on_status
        
        # Wire speaker status to GUI callback
        self.speaker.set_callbacks(
            on_start=lambda: self._notify_status("Speaking..."),
            on_end=lambda: self._notify_status("Idle")
        )

    def _notify_status(self, status: str) -> None:
        if self._on_status_callback:
            try:
                self._on_status_callback(status)
            except Exception:
                pass

    def process_query(self, query: str, speak_output: bool = True) -> str:
        """
        Main processing method for user text or voice queries.
        Returns the JARVIS response string.
        """
        if not query or not query.strip():
            return ""

        raw_query = query.strip()
        self._notify_status("Processing query...")

        # Parse intent
        intent, params = self.command_registry.parse_command(raw_query)

        # Execute action
        if intent == "unknown":
            response = ResponseGenerator.get_unknown_response(raw_query)
            status_flag = "unrecognized"
        else:
            try:
                response = self.action_handler.execute_action(intent, params)
                status_flag = "success"
            except Exception as e:
                response = ResponseGenerator.get_error_response(str(e))
                status_flag = "error"

        # Log to Database
        self.db.log_command(query=raw_query, response=response, status=status_flag)

        # Trigger GUI response callback
        if self._on_response_callback:
            try:
                self._on_response_callback(raw_query, response)
            except Exception:
                pass

        # Speak output if requested
        if speak_output:
            self.speaker.speak(response)

        return response

    def listen_and_process(self) -> None:
        """Triggers microphone speech listener and feeds output to process_query."""
        def handle_speech_result(recognized_text: Optional[str]) -> None:
            if recognized_text:
                self.process_query(recognized_text, speak_output=True)
            else:
                self._notify_status("Idle")

        self.listener.listen(
            callback=handle_speech_result,
            status_callback=self._on_status_callback
        )

    def speak(self, text: str) -> None:
        """Direct text-to-speech request."""
        self.speaker.speak(text)

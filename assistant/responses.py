import random
from typing import List


class ResponseGenerator:
    """Generates natural JARVIS assistant responses and conversational feedback."""

    GREETINGS = [
        "At your service, sir.",
        "Online and ready, sir.",
        "How can I assist you today, sir?",
        "JARVIS systems active. What is your command, sir?",
        "Greetings, sir. All core protocols running at peak efficiency."
    ]

    CONFIRMATIONS = [
        "Right away, sir.",
        "Executing command now.",
        "Processing your request, sir.",
        "Consider it done, sir.",
        "Working on it, sir."
    ]

    UNKNOWN_COMMANDS = [
        "I am not sure how to handle that request yet, sir.",
        "Pardon me, sir, but I didn't recognize that command. Could you please rephrase?",
        "Command not found in my database. Would you like me to perform a web search?",
        "I am unable to process that specific command, sir."
    ]

    ERROR_RESPONSES = [
        "An unexpected error occurred while executing that operation, sir.",
        "I encountered a system issue while processing your request.",
        "Unable to complete the action due to an internal error."
    ]

    @classmethod
    def get_greeting(cls) -> str:
        """Returns a random greeting response."""
        return random.choice(cls.GREETINGS)

    @classmethod
    def get_confirmation(cls) -> str:
        """Returns a random action confirmation response."""
        return random.choice(cls.CONFIRMATIONS)

    @classmethod
    def get_unknown_response(cls, query: str) -> str:
        """Returns response for unrecognized commands."""
        return f"{random.choice(cls.UNKNOWN_COMMANDS)} (Query: '{query}')"

    @classmethod
    def get_error_response(cls, detail: str = "") -> str:
        """Returns formatted error message."""
        base = random.choice(cls.ERROR_RESPONSES)
        return f"{base} Details: {detail}" if detail else base

import datetime
import time


class TimeService:
    """Service providing date, time, and greeting information."""

    @staticmethod
    def get_current_time() -> str:
        """Returns current formatted time (e.g. 08:30 PM)."""
        now = datetime.datetime.now()
        return now.strftime("%I:%M %p")

    @staticmethod
    def get_current_date() -> str:
        """Returns current formatted date (e.g. Sunday, August 23, 2026)."""
        now = datetime.datetime.now()
        return now.strftime("%A, %B %d, %Y")

    @staticmethod
    def get_greeting() -> str:
        """Returns appropriate time-of-day greeting."""
        hour = datetime.datetime.now().hour
        if 5 <= hour < 12:
            return "Good morning, sir."
        elif 12 <= hour < 18:
            return "Good afternoon, sir."
        elif 18 <= hour < 22:
            return "Good evening, sir."
        else:
            return "Good night, sir. Systems are online."

    @staticmethod
    def get_time_and_date_summary() -> str:
        """Returns a combined human-readable time and date string."""
        now = datetime.datetime.now()
        time_str = now.strftime("%I:%M %p")
        date_str = now.strftime("%A, %B %d, %Y")
        return f"It is currently {time_str} on {date_str}."

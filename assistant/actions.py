from typing import Dict, Any
from services.time_service import TimeService
from services.weather import WeatherService
from services.system import SystemService
from services.browser import BrowserService


class ActionHandler:
    """Executes actions dispatched by JARVIS commands."""

    def __init__(self):
        self.time_service = TimeService()
        self.weather_service = WeatherService()
        self.system_service = SystemService()
        self.browser_service = BrowserService()

    def execute_action(self, intent: str, params: Dict[str, Any]) -> str:
        """Dispatches and executes the requested action intent."""
        if intent == "get_time":
            return self.time_service.get_time_and_date_summary()

        elif intent == "get_date":
            return f"Today is {self.time_service.get_current_date()}."

        elif intent == "get_greeting":
            return self.time_service.get_greeting()

        elif intent == "get_weather":
            city = params.get("city", "")
            return self.weather_service.get_weather(city)

        elif intent == "get_system_stats":
            return self.system_service.get_status_summary()

        elif intent == "launch_app":
            app_name = params.get("app_name", "")
            if app_name:
                return self.system_service.launch_app(app_name)
            return "Please specify which application you wish to open, sir."

        elif intent == "open_website":
            site_name = params.get("site_name", "")
            if site_name:
                return self.browser_service.open_website(site_name)
            return "Please specify a website name, sir."

        elif intent == "open_url":
            url = params.get("url", "")
            if url:
                return self.browser_service.open_url(url)
            return "Please provide a valid web URL, sir."

        elif intent == "search_web":
            query = params.get("query", "")
            if query:
                return self.browser_service.search_google(query)
            return "What would you like me to search for, sir?"

        elif intent == "search_youtube":
            query = params.get("query", "")
            if query:
                return self.browser_service.search_youtube(query)
            return "What video or channel would you like me to search for on YouTube, sir?"

        elif intent == "search_wikipedia":
            query = params.get("query", "")
            if query:
                return self.browser_service.search_wikipedia(query)
            return "What topic would you like me to search on Wikipedia, sir?"

        elif intent == "custom_response":
            return params.get("response", "Custom command executed.")

        return "Action execution handler not found for intent: " + intent

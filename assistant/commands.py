import re
import json
from typing import Tuple, Dict, Any, List, Optional
import config
from database.database import Database


class CommandRegistry:
    """Parses text/voice queries and maps them to intents and parameters."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db
        self.json_commands: List[Dict[str, Any]] = []
        self.load_json_commands()

    def load_json_commands(self) -> None:
        """Loads predefined commands from data/commands.json."""
        if config.COMMANDS_JSON_PATH.exists():
            try:
                with open(config.COMMANDS_JSON_PATH, "r", encoding="utf-8") as f:
                    self.json_commands = json.load(f)
            except Exception as e:
                print(f"[CommandRegistry] Error loading commands.json: {e}")

    def parse_command(self, query: str) -> Tuple[str, Dict[str, Any]]:
        """
        Parses raw text query and returns tuple of (intent, params).
        """
        text = query.lower().strip()

        if not text:
            return "unknown", {}

        # 1. Custom JSON commands match
        for item in self.json_commands:
            keywords = item.get("keywords", [])
            for kw in keywords:
                if kw in text or text == kw:
                    return "custom_response", {"response": item.get("response", "")}

        # 2. Custom Database commands match
        if self.db:
            custom_cmds = self.db.get_custom_commands()
            for cmd in custom_cmds:
                trig = cmd["trigger"].lower()
                if trig in text or text == trig:
                    return "custom_response", {"response": cmd["response"]}

        # 3. Time & Date intent rules
        if re.search(r"\b(time|what time|current time|clock)\b", text):
            return "get_time", {}
        if re.search(r"\b(date|today's date|what date|day is it)\b", text):
            return "get_date", {}

        # 4. Weather intent rules
        weather_match = re.search(r"\bweather\b(?:\s+(?:in|for|at)\s+([a-zA-Z\s]+))?", text)
        if weather_match or "temperature" in text or "forecast" in text:
            city = weather_match.group(1).strip() if weather_match and weather_match.group(1) else ""
            return "get_weather", {"city": city}

        # 5. System status & metrics rules
        if re.search(r"\b(system|system status|cpu|ram|battery|specs|system info)\b", text):
            return "get_system_stats", {}

        # 6. Application Launching rules
        app_match = re.search(r"\b(open|launch|start|run)\s+(notepad|calculator|calc|cmd|command prompt|explorer|task manager|paint)\b", text)
        if app_match:
            return "launch_app", {"app_name": app_match.group(2)}

        # 7. Specific Website Launching rules
        site_match = re.search(r"\b(open|go to|launch)\s+(youtube|google|github|wikipedia|reddit|stackoverflow|chatgpt|gmail)\b", text)
        if site_match:
            return "open_website", {"site_name": site_match.group(2)}

        # 8. Web Search rules
        yt_search = re.search(r"\b(search youtube for|youtube search|play|search youtube)\s+(.+)", text)
        if yt_search:
            return "search_youtube", {"query": yt_search.group(2)}

        wiki_search = re.search(r"\b(search wikipedia for|wiki search|wikipedia)\s+(.+)", text)
        if wiki_search:
            return "search_wikipedia", {"query": wiki_search.group(2)}

        web_search = re.search(r"\b(search for|search|google|look up|find|search web for)\s+(.+)", text)
        if web_search:
            return "search_web", {"query": web_search.group(2)}

        # 9. Generic Open URL rule
        if text.startswith("open http://") or text.startswith("open https://") or text.startswith("open www."):
            url_target = text.replace("open ", "", 1).strip()
            return "open_url", {"url": url_target}

        # Fallback to web search if query starts with "what is", "who is", "how to"
        if re.match(r"^(what is|who is|how to|where is|why is)\b", text):
            return "search_web", {"query": text}

        return "unknown", {}

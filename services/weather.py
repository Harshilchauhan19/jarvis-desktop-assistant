import requests
from typing import Dict, Any, Optional
import config


class WeatherService:
    """Service to fetch weather conditions for a city using free open weather APIs."""

    def __init__(self, default_city: str = config.DEFAULT_CITY):
        self.default_city = default_city

    def get_weather(self, city: Optional[str] = None) -> str:
        """Fetches current weather summary for a given city."""
        target_city = (city or self.default_city).strip()
        if not target_city:
            target_city = self.default_city

        # Attempt wttr.in format=j1 first for structured JSON
        try:
            url = f"https://wttr.in/{target_city}?format=j1"
            headers = {"User-Agent": "JarvisDesktopAssistant/1.0"}
            response = requests.get(url, headers=headers, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                current_condition = data.get("current_condition", [{}])[0]
                temp_c = current_condition.get("temp_C", "N/A")
                temp_f = current_condition.get("temp_F", "N/A")
                desc = current_condition.get("weatherDesc", [{}])[0].get("value", "Clear")
                humidity = current_condition.get("humidity", "N/A")
                wind_speed = current_condition.get("windspeedKmph", "N/A")

                return (
                    f"Current weather in {target_city.capitalize()}: {desc}, "
                    f"Temperature: {temp_c}°C ({temp_f}°F), "
                    f"Humidity: {humidity}%, Wind: {wind_speed} km/h."
                )
        except Exception:
            pass

        # Fallback to plain text wttr.in format
        try:
            url_text = f"https://wttr.in/{target_city}?format=%C+%t+%h"
            resp_text = requests.get(url_text, timeout=5)
            if resp_text.status_code == 200 and resp_text.text.strip():
                return f"Weather in {target_city.capitalize()}: {resp_text.text.strip()}."
        except Exception:
            pass

        return f"Unable to retrieve live weather data for {target_city} at the moment. Please check your network connection."

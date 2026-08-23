"""Services module initialization."""
from services.time_service import TimeService
from services.weather import WeatherService
from services.system import SystemService
from services.browser import BrowserService

__all__ = ["TimeService", "WeatherService", "SystemService", "BrowserService"]

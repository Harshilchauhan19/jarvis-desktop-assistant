import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "gui" / "assets"
DB_DIR = BASE_DIR / "database"

# Ensure directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
DB_DIR.mkdir(parents=True, exist_ok=True)

# App Info
APP_NAME = "JARVIS Desktop Assistant"
APP_VERSION = "1.0.0"
ASSISTANT_NAME = "JARVIS"

# Database Configuration
DATABASE_PATH = DB_DIR / "jarvis.db"

# Data Files
COMMANDS_JSON_PATH = DATA_DIR / "commands.json"
JARVIS_ICON_PATH = ASSETS_DIR / "jarvis.png"

# Speech Settings
TTS_RATE = 175        # Words per minute
TTS_VOLUME = 0.9      # Volume (0.0 to 1.0)
TTS_VOICE_GENDER = "male"  # 'male' or 'female'

# Speech Recognition Settings
SPEECH_LISTEN_TIMEOUT = 5     # Seconds to wait for speech to start
SPEECH_PHRASE_LIMIT = 10     # Max seconds for a single phrase
SPEECH_LANGUAGE = "en-US"

# GUI Theme Colors
COLOR_BG_DARK = "#0d1117"
COLOR_BG_CARD = "#161b22"
COLOR_TEXT_PRIMARY = "#c9d1d9"
COLOR_ACCENT = "#58a6ff"
COLOR_ACCENT_GLOW = "#1f6feb"
COLOR_CYAN = "#00f0ff"
COLOR_MUTED = "#8b949e"
COLOR_SUCCESS = "#2ea043"
COLOR_WARNING = "#d29922"
COLOR_DANGER = "#f85149"

# External API Defaults
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"
DEFAULT_CITY = "New York"

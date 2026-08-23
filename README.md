# JARVIS Desktop Assistant

A modular, intelligent, futuristic desktop assistant inspired by Iron Man's J.A.R.V.I.S., built with Python, PySide6 (Qt GUI), SQLite, Text-to-Speech, Speech Recognition, and automated desktop services.

![JARVIS Core HUD](gui/assets/jarvis.png)

---

## 📁 Project Directory Architecture

```
jarvis_desktop_assistant/
│
├── main.py                    # Main entry point (GUI & CLI launcher)
├── config.py                  # Configuration & app settings
├── requirements.txt           # Python dependencies
├── README.md                  # Documentation
│
├── assistant/
│   ├── __init__.py
│   ├── assistant.py           # Main JARVIS central engine
│   ├── commands.py            # Command parsing & intent registry
│   ├── responses.py           # Dialogue response generator
│   └── actions.py             # Action execution (browser, system, weather, time)
│
├── speech/
│   ├── __init__.py
│   ├── listener.py            # Microphone speech recognition & listener
│   └── speaker.py             # Asynchronous Text-To-Speech engine
│
├── gui/
│   ├── __init__.py
│   ├── window.py              # Futuristic PySide6 Desktop Interface
│   └── assets/
│       └── jarvis.png         # JARVIS HUD logo asset
│
├── services/
│   ├── __init__.py
│   ├── browser.py             # Web navigation & search engine integration
│   ├── system.py              # Desktop app launching & system metrics
│   ├── weather.py             # Live weather info service
│   └── time_service.py        # Time, date, and greeting utilities
│
├── database/
│   ├── __init__.py
│   └── database.py            # SQLite log history, settings, and custom commands
│
└── data/
    └── commands.json          # Pre-configured custom commands JSON
```

---

## ✨ Features

- 🖥️ **Futuristic PySide6 GUI**: Neon cyan & dark HUD theme with active status indicator rings (`IDLE`, `LISTENING`, `PROCESSING`, `SPEAKING`).
- 🔊 **Non-Blocking Text-To-Speech**: Speaks responses asynchronously using `pyttsx3` / Windows `SAPI5` without freezing the interface.
- 🎤 **Speech Recognition**: Voice command listening with automatic text fallback.
- ⚙️ **System Control & App Launcher**: Launch Windows desktop apps (Notepad, Calculator, File Explorer, Command Prompt, Task Manager) and report CPU, RAM, and OS status.
- 🌐 **Web Navigation & Search**: Open websites (Google, YouTube, GitHub, Wikipedia, StackOverflow) or search web queries instantly.
- 🌤️ **Live Weather Updates**: Live weather information fetching via Open-Meteo & wttr.in.
- ⏰ **Time & Date Service**: Time-of-day greetings, time lookups, and formatted date reports.
- 🗄️ **SQLite Persistence**: Automatic history logging, search, and custom user trigger-response registration.

---

## 🚀 Quick Start Guide

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Launch Desktop GUI Application
```bash
python main.py
```

### 3. CLI Interactive Mode
To run without GUI:
```bash
python main.py --cli
```

### 4. Headless Automated Test
```bash
python main.py --test "what time is it"
```

---

## 💬 Example Commands

| Command | Action |
|---|---|
| `"what time is it"` | Reports formatted current time and date |
| `"weather in Tokyo"` | Retrieves current temperature & forecast |
| `"system status"` | Displays CPU, RAM, OS, and battery metrics |
| `"open notepad"` | Launches Windows Notepad |
| `"open youtube"` | Opens YouTube in default web browser |
| `"search google for quantum physics"` | Performs a Google web search |
| `"who are you"` | Triggers JARVIS custom identity response |

---

## 🛠️ Adding Custom Commands
You can register custom command triggers either via the GUI **Custom Commands** tab or by editing `data/commands.json`.

Example custom command entry:
```json
{
  "keywords": ["protocol omega"],
  "response": "Initiating high performance mode. All systems green, sir.",
  "category": "custom"
}
```

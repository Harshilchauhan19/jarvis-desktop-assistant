import os
import sys
import platform
import subprocess
import shutil
from typing import Dict, Any


class SystemService:
    """Service to handle system operations and monitor system stats."""

    @staticmethod
    def get_system_stats() -> Dict[str, Any]:
        """Returns dictionary of system specifications and metrics."""
        stats = {
            "os": f"{platform.system()} {platform.release()}",
            "architecture": platform.architecture()[0],
            "processor": platform.processor() or "x86_64 Compatible",
            "node_name": platform.node(),
            "python_version": platform.python_version()
        }

        # Try psutil if installed, otherwise fallback to system commands
        try:
            import psutil
            stats["cpu_usage"] = f"{psutil.cpu_percent(interval=0.1)}%"
            memory = psutil.virtual_memory()
            stats["ram_usage"] = f"{memory.percent}% ({round(memory.used / (1024**3), 2)} GB / {round(memory.total / (1024**3), 2)} GB)"
            battery = psutil.sensors_battery()
            if battery:
                stats["battery"] = f"{battery.percent}% ({'Plugged in' if battery.power_plugged else 'On battery'})"
        except ImportError:
            stats["cpu_usage"] = "N/A (psutil not installed)"
            stats["ram_usage"] = "N/A (psutil not installed)"

        return stats

    @staticmethod
    def get_status_summary() -> str:
        """Returns a human-readable system summary for JARVIS to report."""
        stats = SystemService.get_system_stats()
        summary = (
            f"System Status: Operating on {stats['os']} ({stats['architecture']}). "
            f"CPU Usage: {stats.get('cpu_usage', 'N/A')}. "
            f"RAM Usage: {stats.get('ram_usage', 'N/A')}."
        )
        if "battery" in stats:
            summary += f" Battery: {stats['battery']}."
        return summary

    @staticmethod
    def launch_app(app_name: str) -> str:
        """Launches a desktop application by name or executable."""
        name_lower = app_name.lower().strip()
        system_os = platform.system()

        app_map_win = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "calc": "calc.exe",
            "explorer": "explorer.exe",
            "file explorer": "explorer.exe",
            "cmd": "cmd.exe",
            "command prompt": "cmd.exe",
            "task manager": "taskmgr.exe",
            "paint": "mspaint.exe"
        }

        if system_os == "Windows":
            exec_name = app_map_win.get(name_lower, name_lower)
            try:
                subprocess.Popen(exec_name, shell=True)
                return f"Launching {app_name}, sir."
            except Exception as e:
                return f"Failed to launch {app_name}: {str(e)}"
        else:
            try:
                subprocess.Popen([name_lower])
                return f"Launching {app_name}, sir."
            except Exception as e:
                return f"Could not launch application {app_name}: {str(e)}"

    @staticmethod
    def open_folder(folder_path: str) -> str:
        """Opens a folder path in system file explorer."""
        try:
            if platform.system() == "Windows":
                os.startfile(folder_path)
            elif platform.system() == "Darwin":
                subprocess.Popen(["open", folder_path])
            else:
                subprocess.Popen(["xdg-open", folder_path])
            return f"Opening directory {folder_path}."
        except Exception as e:
            return f"Failed to open folder: {str(e)}"
